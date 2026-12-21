// Optional app PIN. When the student turns it on, the app asks for the PIN when
// it opens and when it comes back after a minute away, so a brother or a friend
// holding the phone can't open the student's results or study. Five wrong PINs
// sign the student out (and wipe what this phone saved for them).
import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import * as Crypto from 'expo-crypto';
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

export async function clearPin() { await sdel(K_PIN).catch(() => {}); await sdel(K_TRIES).catch(() => {}); }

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
