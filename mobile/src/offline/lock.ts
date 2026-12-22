// Optional app PIN. When the student turns it on, the app asks for the PIN when
// it opens and when it comes back after a minute away, so a brother or a friend
// holding the phone can't open the student's results or study. Five wrong PINs
// sign the student out (and wipe what this phone saved for them).
import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import * as Crypto from 'expo-crypto';
import * as LocalAuthentication from 'expo-local-authentication';
import { pbkdf2 } from '@noble/hashes/pbkdf2';
import { sha256 } from '@noble/hashes/sha2';
import { utf8ToBytes } from '@noble/hashes/utils';
import { b64, unb64 } from './vault';

const K_PIN = 'esa_pin';
const K_TRIES = 'esa_pin_tries';
export const MAX_TRIES = 5;
/** Away from the app for longer than this: ask again. */
export const RELOCK_MS = 60 * 1000;
const web = Platform.OS === 'web';

const sget = (k: string) => (web ? Promise.resolve(globalThis.localStorage?.getItem(k) ?? null) : SecureStore.getItemAsync(k));
const sset = (k: string, v: string) => (web ? Promise.resolve(globalThis.localStorage?.setItem(k, v)) : SecureStore.setItemAsync(k, v));
const sdel = (k: string) => (web ? Promise.resolve(globalThis.localStorage?.removeItem(k)) : SecureStore.deleteItemAsync(k));

const hash = (salt: Uint8Array, pin: string) => b64(pbkdf2(sha256, utf8ToBytes(pin), salt, { c: 4000, dkLen: 32 }));

export const goodPin = (pin: string) => /^\d{4,6}$/.test(pin);

export async function hasPin() { return !!(await sget(K_PIN).catch(() => null)); }

export async function setPin(pin: string) {
  const salt = Crypto.getRandomBytes(16);
  await sset(K_PIN, b64(salt) + ':' + hash(salt, pin));
  await sdel(K_TRIES);
}

export async function clearPin() { await sdel(K_PIN).catch(() => {}); await sdel(K_TRIES).catch(() => {}); await sdel(K_BIO).catch(() => {}); }

/** 'ok', 'wrong' (with tries left) or 'out' after too many wrong PINs. */
export async function checkPin(pin: string): Promise<{ result: 'ok' | 'wrong' | 'out'; left: number }> {
  const v = await sget(K_PIN);
  if (!v) return { result: 'ok', left: MAX_TRIES };
  const tries = Number((await sget(K_TRIES)) || 0);
  if (tries >= MAX_TRIES) return { result: 'out', left: 0 };
  const [salt, h] = v.split(':');
  if (hash(unb64(salt), pin) === h) { await sdel(K_TRIES); return { result: 'ok', left: MAX_TRIES }; }
  await sset(K_TRIES, String(tries + 1));
  return tries + 1 >= MAX_TRIES ? { result: 'out', left: 0 } : { result: 'wrong', left: MAX_TRIES - tries - 1 };
}

// ---- fingerprint / face unlock (with the PIN as the fallback) ---------------------
const K_BIO = 'esa_pin_bio';

/** Can this phone unlock with a fingerprint (or face)? And what to call it. */
export async function bioReady(): Promise<{ ok: boolean; label: string }> {
  if (web) return { ok: false, label: 'Fingerprint' };
  try {
    const [hw, enrolled, types] = await Promise.all([
      LocalAuthentication.hasHardwareAsync(), LocalAuthentication.isEnrolledAsync(),
      LocalAuthentication.supportedAuthenticationTypesAsync()]);
    const T = LocalAuthentication.AuthenticationType;
    const face = types.includes(T.FACIAL_RECOGNITION) && !types.includes(T.FINGERPRINT);
    return { ok: hw && enrolled, label: face ? 'Face unlock' : 'Fingerprint' };
  } catch { return { ok: false, label: 'Fingerprint' }; }
}
export async function bioOn() { return (await sget(K_BIO).catch(() => null)) === '1'; }
export async function setBio(on: boolean) { if (on) await sset(K_BIO, '1'); else await sdel(K_BIO); }
export async function bioUnlock(): Promise<boolean> {
  try {
    const r = await LocalAuthentication.authenticateAsync({
      promptMessage: 'Unlock EduSyncra', cancelLabel: 'Use PIN', disableDeviceFallback: true });
    if (r.success) await sdel(K_TRIES);
    return r.success;
  } catch { return false; }
}
