// Study reminders made on the phone itself (no internet needed to show them).
// On by default; the student can turn them off (Me → Study reminders), and the
// switch is shared with the school so its study nudges stop too.
//
// Days take turns (the school works out the next 7): the Daily mix, the notes
// on the student's weakest topic, and carrying on with Learn in steps.
//
// Once turned on, the phone sets one reminder a day for the next 7 days at the
// time this student usually starts studying (worked out by the school from
// when their answers come in; the time they chose on the website wins if they
// set one). Finishing the Daily mix takes today's reminder off, so a student
// who has already studied is left alone. Nothing personal is in a reminder.
import { Platform } from 'react-native';
import * as Notifications from 'expo-notifications';
import { vault } from './offline/vault';
import { api } from './api';
import { doneToday, streak, todayIso, usualTime } from './offline/study';

const web = Platform.OS === 'web';
const PREF = 'rm_prefs';
type PlanDay = { day: string; kind: string; title: string; body: string; screen: string; params?: any };
type Prefs = { on: boolean; chosen: string | null; size: number; plan?: PlanDay[]; fetched?: number };
const DEFAULT_TIME = '18:00';

if (!web) {
  Notifications.setNotificationHandler({
    handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: false }),
  });
}

async function prefs(): Promise<Prefs> { return (await vault.get<Prefs>(PREF).catch(() => null)) || { on: true, chosen: null, size: 0 }; }

export async function remindersOn() { return (await prefs()).on; }

/** The time reminders come at ("HH:MM"). */
export async function remindTime() {
  const p = await prefs();
  return p.chosen || (await usualTime()) || DEFAULT_TIME;
}

async function allowed(ask: boolean) {
  if (web) return false;
  try {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('study', { name: 'Study reminders', importance: Notifications.AndroidImportance.DEFAULT });
    }
    const cur = await Notifications.getPermissionsAsync();
    if (cur.granted) return true;
    if (!ask || !cur.canAskAgain) return false;
    return (await Notifications.requestPermissionsAsync()).granted;
  } catch { return false; }
}

/** Turn reminders on or off. Returns false if the phone won't allow them. */
export async function setReminders(on: boolean) {
  const p = await prefs();
  if (on && !(await allowed(true))) return false;
  await vault.set(PREF, { ...p, on });
  api.post('/study/reminders', { on }).catch(() => {});   // the school's nudges follow this switch
  await schedule();
  return true;
}

/** Get the next 7 days' reminders and the switch from the school, then set
 *  them on the phone. At most every 3 hours unless forced (after studying). */
export async function refreshReminders(force = false) {
  if (web) return;
  const p = await prefs();
  if (!force && p.fetched && Date.now() - p.fetched < 3 * 3600000) { await schedule(); return; }
  try {
    const r: any = await api.get('/study/rhythm');
    await vault.set(PREF, { ...p, on: r?.reminders !== false,
      chosen: r?.chosen ?? null, plan: Array.isArray(r?.plan) ? r.plan.slice(0, 7) : p.plan, fetched: Date.now() });
  } catch { /* offline: keep what we have */ }
  await schedule();
}

/** What the school says (time chosen on the website, Daily mix size). */
export async function rememberRhythm(r: { chosen?: string | null; size?: number }) {
  const p = await prefs();
  await vault.set(PREF, { ...p, chosen: r.chosen ?? p.chosen, size: r.size ?? p.size });
}

const fmt = (hhmm: string) => {
  const [h, m] = hhmm.split(':').map(Number);
  return `${((h + 11) % 12) + 1}:${String(m).padStart(2, '0')} ${h < 12 ? 'am' : 'pm'}`;
};
export const prettyTime = fmt;

/** Set the next 7 days of reminders again (call after studying, syncing or
 *  changing the setting). */
export async function schedule() {
  if (web) return;
  try {
    const all = await Notifications.getAllScheduledNotificationsAsync();
    await Promise.all(all.filter((n) => n.identifier.startsWith('study-')).map((n) => Notifications.cancelScheduledNotificationAsync(n.identifier)));
    const p = await prefs();
    if (!p.on || !(await allowed(false))) return;
    const [h, m] = (await remindTime()).split(':').map(Number);
    const skipToday = await doneToday();
    const run = await streak();
    for (let k = 0; k < 7; k++) {
      const at = new Date(); at.setDate(at.getDate() + k); at.setHours(h, m, 0, 0);
      if (at.getTime() <= Date.now() + 60000) continue;
      if (k === 0 && skipToday) continue;
      const plan = (p.plan || []).find((x) => x.day === todayIso(at));
      const mix = !plan || plan.kind === 'mix';
      const body = mix
        ? (plan?.body || (p.size ? `${p.size} questions, about ${Math.max(1, Math.round(p.size * 0.75))} minutes.` : 'A few questions picked for you.'))
          + (run && k <= 1 ? ` Keep your ${run}-day streak going.` : '') + ' Works with no data.'
        : plan!.body;
      await Notifications.scheduleNotificationAsync({
        identifier: 'study-' + todayIso(at),
        content: { title: mix ? 'Your Daily mix is ready' : plan!.title, body,
          data: mix ? { path: '/study' } : { screen: plan!.screen, params: plan!.params || {} } },
        trigger: { type: Notifications.SchedulableTriggerInputTypes.DATE, date: at, channelId: 'study' } as any,
      });
    }
  } catch { /* reminders are a nicety */ }
}

/** After studying: today's reminder is no longer needed once the mix is done. */
export function remindAfterStudy(_done: boolean) { refreshReminders(true); }

export async function clearReminders() {
  if (web) return;
  try {
    const all = await Notifications.getAllScheduledNotificationsAsync();
    await Promise.all(all.filter((n) => n.identifier.startsWith('study-')).map((n) => Notifications.cancelScheduledNotificationAsync(n.identifier)));
  } catch { /* nothing set */ }
}

/** "Send a test reminder in 1 minute": checks this phone really shows them.
 *  'ok', 'blocked' (notifications are off for the app) or 'web'. */
export async function testReminder(): Promise<'ok' | 'blocked' | 'web'> {
  if (web) return 'web';
  if (!(await allowed(true))) return 'blocked';
  try {
    await Notifications.cancelScheduledNotificationAsync('test-reminder').catch(() => {});
    await Notifications.scheduleNotificationAsync({
      identifier: 'test-reminder',
      content: { title: 'Test reminder ✅', body: 'Reminders work on this phone. Your Daily mix reminder will look like this.', data: { path: '/study' } },
      trigger: { type: Notifications.SchedulableTriggerInputTypes.TIME_INTERVAL, seconds: 60, channelId: 'study' } as any,
    });
    return 'ok';
  } catch { return 'blocked'; }
}
