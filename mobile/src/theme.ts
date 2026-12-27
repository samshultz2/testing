// Light or dark look. Picked once when the app starts (the phone's setting,
// unless the person chose Light or Dark under Me > Appearance), so every
// stylesheet below is built with the right colours. Changing it reloads the app.
//
// Screens keep their light colours in the code; tbg / tfg / tbd turn them into
// their dark equivalents (light backgrounds become dark tinted surfaces, dark
// text becomes light) and hand them back unchanged in light mode.
import { Appearance, Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';

export type ThemeChoice = 'system' | 'light' | 'dark';
const KEY = 'ess_pref_theme';

function readChoice(): ThemeChoice {
  try {
    const v = Platform.OS === 'web' ? globalThis.localStorage?.getItem(KEY) : SecureStore.getItem(KEY);
    return v === 'light' || v === 'dark' ? v : 'system';
  } catch { return 'system'; }
}

export const themeChoice: ThemeChoice = readChoice();
export const DARK: boolean = themeChoice === 'dark'
  || (themeChoice === 'system' && Appearance.getColorScheme() === 'dark');

export async function saveThemeChoice(v: ThemeChoice) {
  try {
    if (Platform.OS === 'web') globalThis.localStorage?.setItem(KEY, v);
    else await SecureStore.setItemAsync(KEY, v);
  } catch { /* keep the current look */ }
}

// ---- colour maths -------------------------------------------------------
type HSL = [number, number, number];
const cache = new Map<string, string>();

function parse(hex: string): [number, number, number] | null {
  let h = hex.slice(1);
  if (h.length === 3 || h.length === 4) h = h.split('').map(c => c + c).join('');
  if (h.length !== 6 && h.length !== 8) return null;
  const n = parseInt(h.slice(0, 6), 16);
  if (Number.isNaN(n)) return null;
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

function toHsl([r, g, b]: [number, number, number]): HSL {
  r /= 255; g /= 255; b /= 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b), l = (max + min) / 2;
  if (max === min) return [0, 0, l];
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  const h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, s, l];
}

function fromHsl([h, s, l]: HSL): string {
  const k = (n: number) => (n + h / 30) % 12;
  const a = s * Math.min(l, 1 - l);
  const f = (n: number) => Math.round(255 * (l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)))));
  return '#' + [f(0), f(8), f(4)].map(x => x.toString(16).padStart(2, '0')).join('');
}

function shift(v: any, kind: 'bg' | 'fg' | 'bd'): any {
  if (!DARK || typeof v !== 'string' || v[0] !== '#') return v;
  const key = kind + v;
  const hit = cache.get(key);
  if (hit) return hit;
  const rgb = parse(v);
  if (!rgb) return v;
  const alpha = v.length === 9 ? v.slice(7) : v.length === 5 ? v.slice(4).repeat(2) : '';
  const [h, s, l] = toHsl(rgb);
  const neutral = s < 0.2;
  let out: HSL | null = null;
  // Greys and white turn into the app's navy (not flat charcoal), so converted
  // surfaces match the dark palette's cards and inputs.
  if (kind === 'bg' && l > 0.8) {
    out = neutral ? [218, 0.36, 0.12 + (1 - l) * 0.75] : [h, Math.min(s, 0.5), 0.17];
  } else if (kind === 'bd' && l > 0.7) {
    out = neutral ? [218, 0.3, 0.22] : [h, Math.min(s, 0.45), 0.3];
  } else if (kind === 'fg' && l < 0.42) {
    out = neutral ? [h, Math.min(s, 0.2), Math.min(0.92, 1 - l * 0.85)] : [h, Math.min(s, 0.85), 0.72];
  }
  const res = out ? fromHsl(out) + alpha : v;
  cache.set(key, res);
  return res;
}

/** A background colour for the current look. */
export const tbg = (v: any) => shift(v, 'bg');
/** A text or icon colour for the current look. */
export const tfg = (v: any) => shift(v, 'fg');
/** A border or divider colour for the current look. */
export const tbd = (v: any) => shift(v, 'bd');
