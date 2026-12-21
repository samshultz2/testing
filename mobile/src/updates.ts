// School news as phone notifications: results released, a new test or Mock
// JAMB, study work from a teacher, and notices.
//
// The app asks the school what's new when it opens, when it comes back to the
// front and every 5 minutes while it is open, and shows a notification for each
// new item (the first check on a phone only remembers what is there, so old
// news isn't replayed). Tapping one opens the right screen. Only a title, a
// short line and a screen name travel, never a password or sign-in token.
import { AppState, Platform } from 'react-native';
import * as Notifications from 'expo-notifications';
import { createNavigationContainerRef } from '@react-navigation/native';
import { api } from './api';
import { vault } from './offline/vault';
import { isOnline } from './offline/net';

export const navRef = createNavigationContainerRef<any>();
const web = Platform.OS === 'web';
const SEEN = 'upd_seen';
const PREF = 'upd_on';
const TABS = new Set(['Home', 'Exams', 'Study', 'Results', 'Me']);
const STACK = new Set(['Notices', 'Offline', 'Timetable', 'Progress']);

type Item = { key: string; kind: string; title: string; body: string; screen: string; params?: any };

/** Open a screen named in a notification (only screens of this app). */
export function openScreen(screen: string, params?: any) {
  if (!navRef.isReady()) return;
  if (TABS.has(screen)) navRef.navigate('Main', { screen });
  else if (STACK.has(screen)) navRef.navigate(screen, params || {});
}

export async function updatesOn() { return (await vault.get<boolean>(PREF).catch(() => null)) !== false; }
export async function setUpdatesOn(on: boolean) { await vault.set(PREF, on); }

async function allowed() {
  if (web) return false;
  try {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('school', { name: 'School updates', importance: Notifications.AndroidImportance.HIGH });
    }
    const cur = await Notifications.getPermissionsAsync();
    if (cur.granted) return true;
    if (!cur.canAskAgain) return false;
    return (await Notifications.requestPermissionsAsync()).granted;
  } catch { return false; }
}

let checking = false;
export async function checkUpdates() {
  if (checking || !isOnline()) return;
  checking = true;
  try {
    const r: any = await api.get('/updates');
    const items: Item[] = r?.items || [];
    const seen = await vault.get<string[]>(SEEN).catch(() => null);
    const keys = items.map((x) => x.key);
    if (!seen) { await vault.set(SEEN, keys); return; }        // first run on this phone: just remember
    const had = new Set(seen);
    const fresh = items.filter((x) => !had.has(x.key));
    if (!fresh.length) return;
    await vault.set(SEEN, [...seen, ...fresh.map((x) => x.key)].slice(-500));
    if (web || !(await updatesOn()) || !(await allowed())) return;
    const show = fresh.length > 3
      ? [...fresh.slice(0, 2), { key: 'more', kind: 'more', title: `${fresh.length - 2} more updates from school`, body: 'Open the app to see them.', screen: 'Home' }]
      : fresh;
    for (const x of show) {
      await Notifications.scheduleNotificationAsync({
        content: { title: x.title, body: x.body, data: { screen: x.screen } },
        trigger: Platform.OS === 'android' ? ({ channelId: 'school' } as any) : null,
      }).catch(() => {});
    }
  } catch { /* offline or signed out: next time */ } finally { checking = false; }
}

/** Taps on notifications (school news and study reminders) open their screen. */
function onTap(data: any) {
  if (data?.screen) openScreen(String(data.screen));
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
  checkUpdates();
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') checkUpdates(); });
  const t = setInterval(() => { if (AppState.currentState === 'active') checkUpdates(); }, 5 * 60000);
  return () => { subs.forEach((s) => s.remove()); a.remove(); clearInterval(t); };
}
