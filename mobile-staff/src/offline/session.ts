// Opening the app with no connection. After an online sign-in the phone keeps
// the account's details (sealed in the vault) so it can open offline for up to
// 30 days since it was last online. Opening offline needs the phone's own lock
// (fingerprint, face or screen lock) or, on a phone without one, an app PIN.
import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import * as LocalAuthentication from 'expo-local-authentication';
import * as Crypto from 'expo-crypto';
import { pbkdf2 } from '@noble/hashes/pbkdf2';
import { sha256 } from '@noble/hashes/sha2';
import { utf8ToBytes } from '@noble/hashes/utils';
import { b64, unb64, vault } from './vault';
import type { Features, School, StaffUser } from '../api';

export const OFFLINE_DAYS = 30;
const DAY = 86400000;
const K_PIN = 'ess_offline_pin';
const K_TRIES = 'ess_offline_tries';
const MAX_TRIES = 5;
const web = Platform.OS === 'web';

type Saved = { school: School; user: StaffUser; features: Features; online_at: number };

const sget = (k: string) => (web ? Promise.resolve(globalThis.localStorage?.getItem(k) ?? null) : SecureStore.getItemAsync(k));
const sset = (k: string, v: string) => (web ? Promise.resolve(globalThis.localStorage?.setItem(k, v)) : SecureStore.setItemAsync(k, v));
const sdel = (k: string) => (web ? Promise.resolve(globalThis.localStorage?.removeItem(k)) : SecureStore.deleteItemAsync(k));

/** Called after every successful contact with the school. */
export async function rememberOnline(school: School, user: StaffUser, features: Features) {
  await vault.set('me', { school, user, features, online_at: Date.now() });
}

/** The saved account, how many days of offline use are left, and whether it ran out. */
export async function savedSession() {
  const s = await vault.get<Saved>('me');
  if (!s) return null;
  const left = Math.max(0, OFFLINE_DAYS - Math.floor((Date.now() - s.online_at) / DAY));
  return { ...s, days_left: left, expired: Date.now() - s.online_at > OFFLINE_DAYS * DAY };
}

/** How this phone can be unlocked for offline use. */
export async function unlockKind(): Promise<'device' | 'pin' | 'none'> {
  if (!web) {
    try {
      const level = await LocalAuthentication.getEnrolledLevelAsync();
      if (level !== LocalAuthentication.SecurityLevel.NONE) return 'device';
    } catch { /* fall through */ }
  }
  return (await sget(K_PIN)) ? 'pin' : 'none';
}

export async function unlockWithDevice() {
  const r = await LocalAuthentication.authenticateAsync({
    promptMessage: 'Unlock EduSyncra Staff', cancelLabel: 'Cancel', disableDeviceFallback: false });
  return r.success;
}

const hash = (salt: Uint8Array, pin: string) => b64(pbkdf2(sha256, utf8ToBytes(pin), salt, { c: 4000, dkLen: 32 }));

export async function hasPin() { return !!(await sget(K_PIN)); }
export async function setPin(pin: string) {
  const salt = Crypto.getRandomBytes(16);
  await sset(K_PIN, b64(salt) + ':' + hash(salt, pin));
  await sdel(K_TRIES);
}
export async function clearPin() { await sdel(K_PIN); await sdel(K_TRIES); }

/** 'ok', 'wrong' (with tries left) or 'locked' after too many wrong PINs
 *  (then only an online sign-in opens the app). */
export async function checkPin(pin: string): Promise<{ result: 'ok' | 'wrong' | 'locked'; left: number }> {
  const v = await sget(K_PIN);
  const tries = Number((await sget(K_TRIES)) || 0);
  if (!v || tries >= MAX_TRIES) return { result: 'locked', left: 0 };
  const [salt, h] = v.split(':');
  if (hash(unb64(salt), pin) === h) { await sdel(K_TRIES); return { result: 'ok', left: MAX_TRIES }; }
  await sset(K_TRIES, String(tries + 1));
  return tries + 1 >= MAX_TRIES ? { result: 'locked', left: 0 } : { result: 'wrong', left: MAX_TRIES - tries - 1 };
}

/** Sign-out and changing school: nothing of this account stays on the phone. */
export async function forgetOffline() {
  await vault.wipe();
  await clearPin();
}
