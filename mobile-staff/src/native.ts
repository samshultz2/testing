// Phone features: a little vibration on taps, the barcode/QR scanner, and
// unlocking the app with a fingerprint or face. Each one quietly does nothing
// where the phone (or the web preview) can't do it.
import { Platform } from 'react-native';
import * as Haptics from 'expo-haptics';
import * as LocalAuthentication from 'expo-local-authentication';
import { prefs } from './api';
import { rootNav } from './push';

// ---- haptics --------------------------------------------------------------
const can = Platform.OS !== 'web';
export const haptic = {
  tap: () => { if (can) Haptics.selectionAsync().catch(() => {}); },
  press: () => { if (can) Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Light).catch(() => {}); },
  success: () => { if (can) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {}); },
  warn: () => { if (can) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning).catch(() => {}); },
  error: () => { if (can) Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error).catch(() => {}); },
};

// ---- scanner --------------------------------------------------------------
export type ScanKind = 'qr' | 'barcode' | 'any';
export type ScanOptions = { title?: string; hint?: string; kind?: ScanKind };
let pending: ((code: string | null) => void) | null = null;

/** Open the camera scanner and wait for one code (null when closed). */
export function scanCode(navigation: any = rootNav, opts: ScanOptions = {}): Promise<string | null> {
  if (pending) pending(null);
  return new Promise((resolve) => {
    pending = resolve;
    navigation.navigate('Scan', opts);
  });
}

/** Scan straight into a text field. */
export const scanInto = (set: (v: string) => void, opts: ScanOptions = {}) => async () => {
  const c = await scanCode(rootNav, { kind: 'barcode', title: 'Scan a barcode', ...opts });
  if (c) set(c);
  return c;
};

/** Called by the scanner screen with what it read (or null when it closes). */
export function finishScan(code: string | null) {
  const p = pending;
  pending = null;
  if (p) p(code);
}

// ---- app lock -------------------------------------------------------------
export async function biometricsReady(): Promise<{ ok: boolean; label: string }> {
  if (Platform.OS === 'web') return { ok: false, label: 'Fingerprint' };
  try {
    const [hw, enrolled, types] = await Promise.all([
      LocalAuthentication.hasHardwareAsync(), LocalAuthentication.isEnrolledAsync(),
      LocalAuthentication.supportedAuthenticationTypesAsync()]);
    const face = types.includes(LocalAuthentication.AuthenticationType.FACIAL_RECOGNITION);
    return { ok: hw && enrolled, label: face && !types.includes(LocalAuthentication.AuthenticationType.FINGERPRINT) ? 'Face unlock' : 'Fingerprint' };
  } catch { return { ok: false, label: 'Fingerprint' }; }
}

export async function unlockWithBiometrics(): Promise<boolean> {
  try {
    const r = await LocalAuthentication.authenticateAsync({
      promptMessage: 'Unlock EduSyncra Staff', cancelLabel: 'Cancel', disableDeviceFallback: false });
    return r.success;
  } catch { return false; }
}

export const lockPref = {
  get: async () => (await prefs.get('bio_lock')) === '1',
  set: (on: boolean) => prefs.set('bio_lock', on ? '1' : ''),
};

// ---- what a scanned code means ---------------------------------------------
/** The check-in code inside a gate QR (".../hr/checkin?c=CODE") or a bare code. */
export function checkinCodeFrom(raw: string): string {
  const m = String(raw || '').match(/[?&]c=([^&#\s]+)/);
  return m ? decodeURIComponent(m[1]) : '';
}

/** A path on this school's site from a scanned link ("https://x.site/students/4" → "/students/4"). */
export function sitePathFrom(raw: string, base: string): string {
  const s = String(raw || '').trim();
  if (!/^https?:\/\//i.test(s) || !base) return '';
  try {
    const host = (u: string) => u.replace(/^https?:\/\//i, '').split('/')[0].toLowerCase();
    if (host(s) !== host(base)) return '';
    const rest = s.replace(/^https?:\/\/[^/]+/i, '');
    return rest.startsWith('/') ? rest : '/' + rest;
  } catch { return ''; }
}
