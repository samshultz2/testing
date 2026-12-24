// School news as phone notifications: results released, a new test or Mock
// JAMB, study work from a teacher, and notices.
//
// The app asks the school what's new when it opens, when it comes back to the
// front and every 5 minutes while it is open, and about every 15 minutes in the
// background even when it is closed (Android decides the exact time, and waits
// for a connection), and shows a notification for each new item (the first check on a phone only remembers what is there, so old
// news isn't replayed). Tapping one opens the right screen. Only a title, a
// short line and a screen name travel, never a password or sign-in token.
//
// Instant push: when the school has push set up, the phone gives the school its
// push address (tied to this sign-in; signing out ends it) and the school sends
// new items straight away. The phone's own checks then only keep track of what
// it has seen, so nothing shows twice; without push they show items as before.
import { AppState, Platform } from 'react-native';
import * as Notifications from 'expo-notifications';
import Constants from 'expo-constants';
import * as Device from 'expo-device';
import { createNavigationContainerRef } from '@react-navigation/native';
import * as TaskManager from 'expo-task-manager';
import * as BackgroundTask from 'expo-background-task';
import { api, loadSaved } from './api';
import { vault } from './offline/vault';
import { isOnline } from './offline/net';

export const navRef = createNavigationContainerRef<any>();
const web = Platform.OS === 'web';
const SEEN = 'upd_seen';
const PREF = 'upd_on';
const PUSH = 'upd_push';
const TABS = new Set(['Home', 'Exams', 'Study', 'Results', 'Me']);
const STACK = new Set(['Notices', 'Offline', 'Timetable', 'Progress', 'Challenge', 'Challenges', 'Plan', 'TopicNotes', 'TopicSteps', 'PaperHome', 'Updates', 'MyReports']);

type Item = { key: string; kind: string; title: string; body: string; screen: string; params?: any };

/** Open a screen named in a notification (only screens of this app). */
/** Open a screen from a notification tap. When the app is still starting, signed
 *  out or locked, the tap waits (up to 2 minutes) until that screen can open,
 *  instead of being lost. */
let waiting: ReturnType<typeof setInterval> | null = null;
function canOpen(screen: string) {
  if (!navRef.isReady()) return false;
  const names: string[] = (navRef.getRootState() as any)?.routeNames || [];
  return names.includes(TABS.has(screen) ? 'Main' : screen);
}
export function openScreen(screen: string, params?: any) {
  if (!TABS.has(screen) && !STACK.has(screen)) return;
  const go = () => {
    if (TABS.has(screen)) navRef.navigate('Main', { screen });
    else navRef.navigate(screen, params || {});
  };
  if (waiting) { clearInterval(waiting); waiting = null; }
  if (canOpen(screen)) return go();
  const until = Date.now() + 120000;
  waiting = setInterval(() => {
    if (canOpen(screen)) { clearInterval(waiting!); waiting = null; setTimeout(go, 300); }
    else if (Date.now() > until) { clearInterval(waiting!); waiting = null; }
  }, 400);
}

export async function updatesOn() { return (await vault.get<boolean>(PREF).catch(() => null)) !== false; }
export async function setUpdatesOn(on: boolean) { await vault.set(PREF, on); }

async function allowed(ask = true) {
  if (web) return false;
  try {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('school', { name: 'School updates', importance: Notifications.AndroidImportance.HIGH });
    }
    const cur = await Notifications.getPermissionsAsync();
    if (cur.granted) return true;
    if (!ask || !cur.canAskAgain) return false;
    return (await Notifications.requestPermissionsAsync()).granted;
  } catch { return false; }
}

let checking = false;
const PENDING = 'upd_pending';
const WAIT_MS = 10 * 60000;      // news the school's push hasn't confirmed by then is shown by the phone itself

export async function checkUpdates(background = false) {
  if (checking || (!background && !isOnline())) return;
  checking = true;
  try {
    const r: any = await api.get('/updates');
    const items: Item[] = r?.items || [];
    const seen = await vault.get<string[]>(SEEN).catch(() => null);
    const keys = items.map((x) => x.key);
    if (!seen) { await vault.set(SEEN, keys); return; }        // first run on this phone: just remember
    const had = new Set(seen);
    const fresh = items.filter((x) => !had.has(x.key));
    if (fresh.length) await vault.set(SEEN, [...seen, ...fresh.map((x) => x.key)].slice(-500));
    let show: Item[] = fresh;
    if (await vault.get<boolean>(PUSH).catch(() => false)) {
      // The school pushes these. Only what Google confirmed for this phone counts as
      // sent; anything else waits a few minutes, then the phone shows it itself, so a
      // push that failed still reaches the student.
      const pushed = new Set<string>(r?.pushed || []);
      const byKey = new Map(items.map((x) => [x.key, x] as [string, Item]));
      const pend = (await vault.get<Record<string, number>>(PENDING).catch(() => null)) || {};
      const now = Date.now();
      for (const x of fresh) if (!pushed.has(x.key)) pend[x.key] = pend[x.key] || now;
      show = [];
      for (const [k, t] of Object.entries(pend)) {
        if (pushed.has(k) || !byKey.has(k) || now - t > 7 * 86400000) { delete pend[k]; continue; }
        if (now - t >= WAIT_MS) { show.push(byKey.get(k)!); delete pend[k]; }
      }
      await vault.set(PENDING, pend);
    }
    if (!show.length) return;
    if (web || !(await updatesOn()) || !(await allowed(!background))) return;
    const list = show.length > 3
      ? [...show.slice(0, 2), { key: 'more', kind: 'more', title: `${show.length - 2} more updates from school`, body: 'Tap to see them all.', screen: 'Updates' }]
      : show;
    for (const x of list) {
      await Notifications.scheduleNotificationAsync({
        content: { title: x.title, body: x.body, data: { screen: x.screen, params: x.params || {} } },
        trigger: Platform.OS === 'android' ? ({ channelId: 'school' } as any) : null,
      }).catch(() => {});
    }
  } catch { /* offline or signed out: next time */ } finally { checking = false; }
}

/** Taps on notifications (school news and study reminders) open their screen. */
function onTap(data: any) {
  if (data?.screen) openScreen(String(data.screen), data.params && typeof data.params === 'object' ? data.params : undefined);
  else if (data?.path === '/study') openScreen('Study');
}

export function startUpdates() {
  const subs: { remove: () => void }[] = [];
  if (!web) {
    subs.push(Notifications.addNotificationResponseReceivedListener((resp) => onTap(resp.notification.request.content.data)));
    Notifications.getLastNotificationResponseAsync().then((resp) => {
      if (resp) setTimeout(() => onTap(resp.notification.request.content.data), 700);
    }).catch(() => {});
  }
  registerPush().finally(() => { checkUpdates(); import('./remind').then((m) => m.refreshReminders()).catch(() => {}); });
  startBackground();
  const a = AppState.addEventListener('change', (s) => {
    if (s === 'active') { checkUpdates(); import('./remind').then((m) => m.refreshReminders()).catch(() => {}); }
  });
  const t = setInterval(() => { if (AppState.currentState === 'active') checkUpdates(); }, 5 * 60000);
  return () => { subs.forEach((s) => s.remove()); a.remove(); clearInterval(t); };
}

// ---- in the background, with the app closed ------------------------------------
export const BG_TASK = 'esa-school-updates';
if (!web) {
  try {
    TaskManager.defineTask(BG_TASK, async () => {
      try {
        const s = await loadSaved();
        if (s.baseUrl && s.token) {
          await checkUpdates(true);
          const { refreshReminders } = await import('./remind');
          await refreshReminders();            // keep the next week of study reminders set
        }
      } catch { /* try again next time */ }
      return BackgroundTask.BackgroundTaskResult.Success;
    });
  } catch { /* defined already */ }
}

/** Ask Android to run the check about every 15 minutes (signed in only). */
export async function startBackground() {
  if (web) return;
  try {
    if ((await BackgroundTask.getStatusAsync()) !== BackgroundTask.BackgroundTaskStatus.Available) return;
    if (!(await TaskManager.isTaskRegisteredAsync(BG_TASK))) await BackgroundTask.registerTaskAsync(BG_TASK, { minimumInterval: 15 });
  } catch { /* not on this phone */ }
}
export async function stopBackground() {
  if (web) return;
  try { if (await TaskManager.isTaskRegisteredAsync(BG_TASK)) await BackgroundTask.unregisterTaskAsync(BG_TASK); } catch { /* none */ }
}

/** Give the school this phone's push address, where push is set up (the app
 *  build has an Expo project and the school's server accepts it). Any failure
 *  leaves the phone checking for news itself, as before. */
let pushProblem = '';
export async function registerPush() {
  if (web || !Device.isDevice) { pushProblem = 'not_device'; return false; }
  try {
    if (!(await updatesOn())) { pushProblem = 'off'; await vault.set(PUSH, false); return false; }
    if (!(await allowed(true))) { pushProblem = 'blocked'; await vault.set(PUSH, false); return false; }
    const projectId = (Constants.expoConfig as any)?.extra?.eas?.projectId || (Constants as any).easConfig?.projectId;
    if (!projectId) { pushProblem = 'no_project'; await vault.set(PUSH, false); return false; }
    let token = '';
    try { token = (await Notifications.getExpoPushTokenAsync({ projectId })).data; }
    catch (e: any) { pushProblem = 'token:' + String(e?.message || e).slice(0, 160); throw e; }
    pushProblem = '';
    const r: any = await api.post('/push', { token });
    await vault.set(PUSH, !!r?.push);
    return !!r?.push;
  } catch (e: any) {
    if (!pushProblem) pushProblem = 'server:' + String(e?.message || e).slice(0, 160);
    await vault.set(PUSH, false).catch(() => {});
    return false;
  }
}

/** "Test notifications": shows one from the phone itself, then asks the school
 *  to push one, and says in plain words how far it got. */
export async function testNotifications(): Promise<{ title: string; message: string; settings?: boolean }> {
  if (web) return { title: 'Not on the web', message: 'Notifications work in the phone app.' };
  if (!(await allowed(true))) {
    return { title: 'Notifications are blocked', settings: true,
      message: 'Allow notifications for this app in your phone settings (Apps → EduSyncra → Notifications), then try again.' };
  }
  await Notifications.scheduleNotificationAsync({
    content: { title: 'This phone can show notifications ✅', body: 'Now checking the school can reach it too…', data: {} },
    trigger: Platform.OS === 'android' ? ({ channelId: 'school' } as any) : null,
  }).catch(() => {});
  if (!(await updatesOn())) await setUpdatesOn(true);
  const ok = await registerPush();
  if (!ok) {
    const p = pushProblem;
    if (p.startsWith('token:') && /firebase/i.test(p)) {
      return { title: 'This copy of the app is too old for instant news',
        message: 'Install the latest app from the school website (it keeps your sign-in). Until then the app still checks for news itself when it can.' };
    }
    if (p.startsWith('token:')) {
      return { title: "Couldn't sign this phone up for instant news",
        message: `Google Play services said: ${p.slice(6)}. Check the phone has Google Play services and the date and time are right, then try again.` };
    }
    if (p.startsWith('server:')) return { title: "Couldn't reach your school", message: 'Check your data or Wi-Fi and try again.' };
    if (p === 'no_project') return { title: 'Instant news is not set up in this app', message: 'Install the latest app from the school website.' };
    return { title: "Instant news isn't on", message: 'The app still checks for news itself when it can.' };
  }
  const pid = String((Constants.expoConfig as any)?.extra?.eas?.projectId || (Constants as any).easConfig?.projectId || '').slice(0, 8);
  try {
    const r: any = await api.post('/push/test', {});
    const good = r?.code === 'ok';
    return { title: good ? 'Sent ✅' : r?.code === 'pending' ? 'Sent — waiting for Google' : 'The school could not reach this phone',
      message: (r?.message || '') + (good ? '' : `\n\n(App project: ${pid || 'none'})`) + (good ? '\n\nIf nothing shows within a minute, turn off battery saving for this app (Settings → Battery → app launch / background) and try again.' : ''),
      settings: good };
  } catch (e: any) {
    return { title: "Couldn't reach your school", message: String(e?.message || 'Check your data or Wi-Fi and try again.') };
  }
}

/** Turning school news off on the phone also stops the school's pushes. */
export async function setPushOff() {
  try { await api.post('/push', { token: '' }); } catch { /* offline: signing out ends it anyway */ }
  await vault.set(PUSH, false).catch(() => {});
}
