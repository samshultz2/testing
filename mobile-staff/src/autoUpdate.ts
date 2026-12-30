// Coming back to the app after a while picks up a new update by itself, even on
// phones (Xiaomi and others) that keep the app alive after it is swiped away and
// so never really "reopen" it. It restarts only on a main tab with nothing open
// on top (never during a test, a paper or unsaved work), and only if the update
// is ready at once; otherwise it starts the next time the app opens.
import { AppState, Platform } from 'react-native';
import * as Updates from 'expo-updates';

const AWAY_MS = 15 * 60000;      // away at least this long
const QUICK_MS = 8000;           // a download slower than this waits for the next open

// A short "Getting the new version…" screen before the restart, so it is clearly
// the app updating, not the app glitching.
let showing = false;
const watchers = new Set<(on: boolean) => void>();
export function onUpdating(f: (on: boolean) => void) { watchers.add(f); f(showing); return () => { watchers.delete(f); }; }
const setShowing = (on: boolean) => { showing = on; watchers.forEach((f) => f(on)); };

export function startAutoUpdate(nav: any, safeTabs: string[]) {
  if (Platform.OS === 'web' || !Updates.isEnabled) return () => {};
  let leftAt = 0, running = false;
  const where = () => {
    try {
      const root = nav.getRootState?.();
      if (!root || root.routes.length !== 1 || root.routes[0]?.name !== 'Main') return '';
      const name = nav.getCurrentRoute?.()?.name || '';
      return safeTabs.includes(name) ? name : '';
    } catch { return ''; }
  };
  const run = async () => {
    if (running) return;
    const at = where();
    if (!at) return;
    running = true;
    const t0 = Date.now();
    try {
      const r = await Updates.checkForUpdateAsync();
      if (!r.isAvailable) return;
      await Updates.fetchUpdateAsync();
      if (Date.now() - t0 > QUICK_MS || where() !== at || AppState.currentState !== 'active') return;  // they've moved on
      setShowing(true);
      await new Promise((r) => setTimeout(r, 1200));
      await Updates.reloadAsync();
    } catch { setShowing(false); /* offline or server down: try again next time */ } finally { running = false; }
  };
  const sub = AppState.addEventListener('change', (s) => {
    if (s === 'background') leftAt = Date.now();
    else if (s === 'active' && leftAt && Date.now() - leftAt >= AWAY_MS) { leftAt = 0; run(); }
  });
  return () => sub.remove();
}
