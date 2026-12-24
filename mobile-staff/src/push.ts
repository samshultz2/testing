// Notifications on the phone.
//
// With push set up for the app (an Expo project id in the build), the school
// sends a push whenever something lands in a staff member's bell, even with the
// app closed. Without it, the app still checks the bell every minute while it is
// open and shows new items as phone notifications. Tapping one opens the page
// it is about. Only a site path travels in a notification, never a password or
// sign-in token.
import { AppState, Platform } from 'react-native';
import * as Notifications from 'expo-notifications';
import * as Device from 'expo-device';
import Constants from 'expo-constants';
import { createNavigationContainerRef, StackActions } from '@react-navigation/native';
import * as TaskManager from 'expo-task-manager';
import * as BackgroundTask from 'expo-background-task';
import { api, loadSaved, prefs } from './api';
import { openUrl } from './site';

export const navRef = createNavigationContainerRef<any>();
/** openUrl() wants something with push(); the container ref dispatches instead. */
export const rootNav = {
  push: (screen: string, params?: any) => { if (navRef.isReady()) navRef.dispatch(StackActions.push(screen, params)); },
  navigate: (screen: string, params?: any) => { if (navRef.isReady()) navRef.navigate(screen, params); },
};

const web = Platform.OS === 'web';
if (!web) {
  Notifications.setNotificationHandler({
    handleNotification: async () => ({ shouldShowBanner: true, shouldShowList: true, shouldPlaySound: false, shouldSetBadge: true }),
  });
}

let pushToken: string | null = null;
const badgeListeners = new Set<(n: number) => void>();
let unread = 0;
export function onUnread(f: (n: number) => void) { badgeListeners.add(f); f(unread); return () => { badgeListeners.delete(f); }; }
export function setUnread(n: number) {
  unread = n; badgeListeners.forEach((f) => f(n));
  if (!web) Notifications.setBadgeCountAsync(n).catch(() => {});
}

/** A safe in-app path from a notification or link: "/something", same site. */
export function safePath(u: any): string {
  const s = String(u || '');
  return /^\/(?!\/)[^\s]*$/.test(s) && s.length < 400 ? s : '';
}

export function openPath(path: string, title?: string) {
  const p = safePath(path);
  if (p) openUrl(rootNav, p, title);
}

async function askPermission(): Promise<boolean> {
  if (web) return false;
  try {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('default', {
        name: 'School updates', importance: Notifications.AndroidImportance.HIGH, lightColor: '#4f46e5' });
    }
    const cur = await Notifications.getPermissionsAsync();
    if (cur.granted) return true;
    if (!cur.canAskAgain) return false;
    return (await Notifications.requestPermissionsAsync()).granted;
  } catch { return false; }
}

/** Ask for notifications and, where push is set up, tell the school this phone's token. */
export async function registerPush(): Promise<{ allowed: boolean; push: boolean }> {
  const allowed = await askPermission();
  if (!allowed || !Device.isDevice) return { allowed, push: false };
  const projectId = (Constants.expoConfig as any)?.extra?.eas?.projectId || (Constants as any).easConfig?.projectId;
  if (!projectId) return { allowed, push: false };
  try {
    const t = (await Notifications.getExpoPushTokenAsync({ projectId })).data;
    if (t && t !== pushToken) { await api.post('/staff/push', { token: t }); pushToken = t; }
    return { allowed, push: !!pushToken };
  } catch { return { allowed, push: false }; }
}

/** "Test notifications": one from the phone itself, then one pushed by the
 *  school, and a plain-words answer on how far it got. */
export async function testNotifications(): Promise<{ title: string; message: string; settings?: boolean }> {
  if (web) return { title: 'Not on the web', message: 'Notifications work in the phone app.' };
  const allowed = await askPermission();
  if (!allowed) return { title: 'Notifications are blocked', settings: true,
    message: 'Allow notifications for this app in your phone settings (Apps → EduSyncra Staff → Notifications), then try again.' };
  await Notifications.scheduleNotificationAsync({
    content: { title: 'This phone can show notifications ✅', body: 'Now checking the school can reach it too…', data: {} }, trigger: null,
  }).catch(() => {});
  const projectId = (Constants.expoConfig as any)?.extra?.eas?.projectId || (Constants as any).easConfig?.projectId;
  if (!Device.isDevice) return { title: 'Not a real phone', message: 'Push works on a real phone only.' };
  if (!projectId) return { title: 'Instant news is not set up in this app', message: 'Install the latest staff app from the school website.' };
  let t = '';
  try { t = (await Notifications.getExpoPushTokenAsync({ projectId })).data; }
  catch (e: any) {
    const m = String(e?.message || e).slice(0, 160);
    return /firebase/i.test(m)
      ? { title: 'This copy of the app is too old for instant news', message: 'Install the latest staff app from the school website (it keeps your sign-in).' }
      : { title: "Couldn't sign this phone up for instant news", message: `Google Play services said: ${m}. Check the phone has Google Play services and the date and time are right.` };
  }
  try { await api.post('/staff/push', { token: t }); pushToken = t; }
  catch { return { title: "Couldn't reach your school", message: 'Check your data or Wi-Fi and try again.' }; }
  try {
    const r: any = await api.post('/staff/push/test', {});
    const good = r?.code === 'ok';
    return { title: good ? 'Sent ✅' : r?.code === 'pending' ? 'Sent — waiting for Google' : 'The school could not reach this phone',
      message: (r?.message || '') + (good ? '\n\nIf nothing shows within a minute, turn off battery saving for this app (Settings → Battery → app launch / background) and try again.'
        : `\n\n(App project: ${String(projectId).slice(0, 8)})`),
      settings: good };
  } catch (e: any) {
    return { title: "Couldn't reach your school", message: String(e?.message || 'Check your data or Wi-Fi and try again.') };
  }
}

export async function forgetPush() {
  await stopBackground();
  try { if (pushToken) await api.post('/staff/push', { token: '' }); } catch { /* signed out anyway */ }
  pushToken = null;
}

/** Check the bell; while push isn't set up, show new items as notifications. */
export async function checkBell(showNew = true) {
  let r: any;
  try { r = await api.site('/api/notifications'); } catch { return; }
  setUnread(Number(r?.count) || 0);
  const items: any[] = r?.items || [];
  const last = Number(await prefs.get('bell_seen')) || 0;
  const top = items.reduce((m, x) => Math.max(m, Number(x.id) || 0), 0);
  if (top > last) prefs.set('bell_seen', String(top));
  if (!showNew || pushToken || web || !last) return;   // first run: don't replay old items
  const fresh = items.filter((x) => Number(x.id) > last && !x.is_read).slice(0, 3);
  for (const x of fresh) {
    Notifications.scheduleNotificationAsync({
      content: { title: x.title || 'EduSyncra', body: x.body || '', data: { url: safePath(x.url) } }, trigger: null,
    }).catch(() => {});
  }
}

/** Start listening: taps on notifications open their page; the bell is checked
 *  every minute while the app is open. Returns a stop function. */
export function startNotifications() {
  const subs: { remove: () => void }[] = [];
  if (!web) {
    subs.push(Notifications.addNotificationResponseReceivedListener((resp) => {
      const url = (resp.notification.request.content.data as any)?.url;
      openPath(url, resp.notification.request.content.title || undefined);
      checkBell(false);
    }));
    // Opened from a notification while the app was closed.
    Notifications.getLastNotificationResponseAsync().then((resp) => {
      const url = (resp?.notification.request.content.data as any)?.url;
      if (url) setTimeout(() => openPath(url), 600);
    }).catch(() => {});
  }
  registerPush().finally(() => checkBell());
  startBackground();
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') checkBell(); });
  const t = setInterval(() => { if (AppState.currentState === 'active') checkBell(); }, 60000);
  return () => { subs.forEach((s) => s.remove()); a.remove(); clearInterval(t); };
}

// ---- in the background, with the app closed ------------------------------------
// About every 15 minutes (Android picks the time and waits for a connection):
// new bell items become phone notifications, and work saved offline (registers,
// scores, other waiting changes) is sent to the school.
export const BG_TASK = 'ess-bell-and-sync';
if (!web) {
  try {
    TaskManager.defineTask(BG_TASK, async () => {
      try {
        const s = await loadSaved();
        if (!s.baseUrl || !s.token) return BackgroundTask.BackgroundTaskResult.Success;
        await checkBell(true);
        const { savedSession } = await import('./offline/session');
        const me = await savedSession();
        const uid = me?.user?.id;
        if (uid) {
          const att = await import('./offline/attendance');
          await att.initAttendance(uid); await att.syncAttendance({ sendOnly: true });
          const sc = await import('./offline/scores');
          await sc.initScores(uid); await sc.syncScores({ sendOnly: true });
        }
        const { flush } = await import('./outbox');
        await flush();
      } catch { /* try again next time */ }
      return BackgroundTask.BackgroundTaskResult.Success;
    });
  } catch { /* defined already */ }
}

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
