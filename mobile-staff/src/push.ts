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
import { api, prefs } from './api';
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

export async function forgetPush() {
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
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') checkBell(); });
  const t = setInterval(() => { if (AppState.currentState === 'active') checkBell(); }, 60000);
  return () => { subs.forEach((s) => s.remove()); a.remove(); clearInterval(t); };
}
