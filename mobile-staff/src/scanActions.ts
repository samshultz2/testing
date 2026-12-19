// What the app does with a scanned code.
import { Alert } from 'react-native';
import { getBaseUrl } from './api';
import { checkinCodeFrom, haptic, scanCode, sitePathFrom } from './native';
import { act, openUrl } from './site';

/** Scan the gate's check-in QR and clock in with it. */
export async function scanAndCheckIn(navigation: any, raw?: string | null) {
  const got = raw ?? await scanCode(navigation, { kind: 'qr', title: 'Check in', hint: "Scan today's check-in QR code at the gate" });
  if (!got) return null;
  const code = checkinCodeFrom(got) || got.trim();
  const r: any = await act('/hr/checkin/self', { method: 'qr', code });
  if (r.ok) haptic.success(); else haptic.error();
  Alert.alert(r.ok ? 'Checked in' : 'Not checked in', r.ok ? (r.message || 'Done.') : (r.error || 'That code did not work.'));
  return r;
}

/** Scan anything: a check-in QR clocks in, a link to this school opens its
 *  page, anything else (ISBN, product barcode, admission number…) is searched. */
export async function scanAnything(navigation: any) {
  const raw = await scanCode(navigation, { kind: 'any', title: 'Scan', hint: 'A QR code, ISBN or barcode' });
  if (!raw) return;
  if (checkinCodeFrom(raw) && /\/hr\/checkin/.test(raw)) { await scanAndCheckIn(navigation, raw); return; }
  const path = sitePathFrom(raw, getBaseUrl());
  if (path) { openUrl(navigation, path); return; }
  navigation.navigate('Search', { q: raw.trim() });
}
