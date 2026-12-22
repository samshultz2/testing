// Knows when a finger is on the screen, so a search that reloads a list never
// swaps the rows while someone is tapping one (the tap would be lost).
// App.tsx wraps everything in a View that reports touches here.
import type { GestureResponderEvent } from 'react-native';

let down = 0;
let since = 0;
let waiting: (() => void)[] = [];
let guard: any = null;

function flush() {
  const run = waiting;
  waiting = [];
  clearTimeout(guard); guard = null;
  // A little later than the finger lifting, so the tap's own action runs first.
  if (run.length) setTimeout(() => run.forEach((f) => { try { f(); } catch { /* the screen handles its own errors */ } }), 220);
}

export const touchWatch = {
  onTouchStart: (e: GestureResponderEvent) => { down = e.nativeEvent.touches?.length || 1; since = Date.now(); },
  onTouchEnd: (e: GestureResponderEvent) => { down = e.nativeEvent.touches?.length || 0; if (!down) flush(); },
  onTouchCancel: () => { down = 0; flush(); },
};

export function touching() { return down > 0 && Date.now() - since < 5000; }

/** Run fn now, or as soon as the finger lifts (at most 5 s later). */
export function afterTouch(fn: () => void) {
  if (!touching()) { fn(); return; }
  waiting.push(fn);
  if (!guard) guard = setTimeout(() => { down = 0; flush(); }, Math.max(0, 5000 - (Date.now() - since)));
}

/** Resolves when no finger is on the screen (for results that arrive mid-tap). */
export function untilUntouched(): Promise<void> {
  return new Promise((ok) => afterTouch(ok));
}
