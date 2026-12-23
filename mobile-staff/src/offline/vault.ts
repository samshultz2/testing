// The phone's encrypted store for work done offline (registers and the
// account details needed to open the app without a connection).
//
// Each record is a JSON document sealed with AES-256-GCM. The key is made on
// the phone, kept in the Android Keystore (SecureStore) and never leaves it;
// the sealed files live in the app's private storage, which Android backups
// skip (allowBackup is off). Everything is wiped on sign-out.
import { InteractionManager, Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import * as FileSystem from 'expo-file-system';
import * as Crypto from 'expo-crypto';
import { gcm } from '@noble/ciphers/aes';
import { bytesToUtf8, utf8ToBytes } from '@noble/ciphers/utils';

const K_KEY = 'ess_vkey';
const DIR = (FileSystem.documentDirectory || '') + 'vault/';
const web = Platform.OS === 'web';

// ---- base64 (no dependency on atob/btoa being present) ---------------------
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
const R = new Uint8Array(128); for (let i = 0; i < 64; i++) R[A.charCodeAt(i)] = i;
export function b64(b: Uint8Array) {
  let s = '';
  for (let i = 0; i < b.length; i += 3) {
    const n = (b[i] << 16) | ((b[i + 1] || 0) << 8) | (b[i + 2] || 0);
    s += A[(n >> 18) & 63] + A[(n >> 12) & 63] + (i + 1 < b.length ? A[(n >> 6) & 63] : '=') + (i + 2 < b.length ? A[n & 63] : '=');
  }
  return s;
}
export function unb64(s: string) {
  const clean = s.replace(/[^A-Za-z0-9+/]/g, '');
  const out = new Uint8Array(Math.floor((clean.length * 3) / 4));
  let o = 0;
  for (let i = 0; i < clean.length; i += 4) {
    const n = (R[clean.charCodeAt(i)] << 18) | (R[clean.charCodeAt(i + 1)] << 12)
      | ((R[clean.charCodeAt(i + 2)] || 0) << 6) | (R[clean.charCodeAt(i + 3)] || 0);
    if (o < out.length) out[o++] = (n >> 16) & 255;
    if (o < out.length) out[o++] = (n >> 8) & 255;
    if (o < out.length) out[o++] = n & 255;
  }
  return out;
}

// ---- the key -----------------------------------------------------------------
let key: Uint8Array | null = null;
async function keyGet(): Promise<Uint8Array> {
  if (key) return key;
  let k = web ? globalThis.localStorage?.getItem(K_KEY) ?? null : await SecureStore.getItemAsync(K_KEY);
  if (!k) {
    k = b64(Crypto.getRandomBytes(32));
    if (web) globalThis.localStorage?.setItem(K_KEY, k);
    else await SecureStore.setItemAsync(K_KEY, k, { keychainAccessible: SecureStore.WHEN_UNLOCKED_THIS_DEVICE_ONLY });
  }
  key = unb64(k);
  return key;
}

// ---- raw sealed storage ------------------------------------------------------
const safe = (name: string) => name.replace(/[^a-z0-9_.-]/gi, '_');
async function readRaw(name: string): Promise<string | null> {
  if (web) return globalThis.localStorage?.getItem('ess_vault_' + name) ?? null;
  try { return await FileSystem.readAsStringAsync(DIR + safe(name)); } catch { return null; }
}
let dirMade = false;
async function writeRaw(name: string, v: string) {
  if (web) { globalThis.localStorage?.setItem('ess_vault_' + name, v); return; }
  if (!dirMade) { await FileSystem.makeDirectoryAsync(DIR, { intermediates: true }).catch(() => {}); dirMade = true; }
  await FileSystem.writeAsStringAsync(DIR + safe(name), v);
}
async function delRaw(name: string) {
  if (web) { globalThis.localStorage?.removeItem('ess_vault_' + name); return; }
  await FileSystem.deleteAsync(DIR + safe(name), { idempotent: true }).catch(() => {});
}

function seal(k: Uint8Array, name: string, json: string) {
  const iv = Crypto.getRandomBytes(12);
  const ct = gcm(k, iv, utf8ToBytes(name)).encrypt(utf8ToBytes(json));
  const out = new Uint8Array(12 + ct.length); out.set(iv, 0); out.set(ct, 12);
  return b64(out);
}
function open<T>(k: Uint8Array, name: string, raw: string): T | null {
  try {
    const b = unb64(raw);
    return JSON.parse(bytesToUtf8(gcm(k, b.subarray(0, 12), utf8ToBytes(name)).decrypt(b.subarray(12)))) as T;
  } catch { return null; }      // tampered, or sealed with a key that's gone
}

// ---- the store -----------------------------------------------------------------
const cache = new Map<string, unknown>();
const writes = new Map<string, Promise<void>>();
// A fingerprint of what each record last held on disk, so saving the same
// content again (most background syncs) skips the encryption and the write.
const saved = new Map<string, string>();
function print(json: string) {
  let h = 0x811c9dc5;
  for (let i = 0; i < json.length; i++) { h ^= json.charCodeAt(i); h = Math.imul(h, 0x01000193); }
  return json.length + ':' + (h >>> 0).toString(36);
}
// Encryption runs on the same thread as the screen: wait for scrolling and
// animations to finish first, so the app doesn't stutter.
const idle = () => new Promise<void>((r) => { InteractionManager.runAfterInteractions(() => r()); });

export const vault = {
  async get<T>(name: string): Promise<T | null> {
    if (cache.has(name)) return cache.get(name) as T;
    const raw = await readRaw(name);
    if (!raw) return null;
    const v = open<T>(await keyGet(), name, raw);
    if (v !== null) { cache.set(name, v); saved.set(name, print(JSON.stringify(v))); }
    return v;
  },
  /** Saves in order per name; resolves once it is on disk. */
  async set(name: string, value: unknown) {
    cache.set(name, value);
    const prev = writes.get(name) || Promise.resolve();
    const p = prev.then(async () => {
      const json = JSON.stringify(cache.get(name));
      const fp = print(json);
      if (saved.get(name) === fp) return;                 // unchanged: nothing to do
      if (!web) await idle();
      await writeRaw(name, seal(await keyGet(), name, json));
      saved.set(name, fp);
    }).catch(() => {});
    writes.set(name, p);
    await p;
  },
  async del(name: string) { cache.delete(name); saved.delete(name); await delRaw(name); },
  /** Every sealed record and the key itself. */
  async wipe() {
    cache.clear(); saved.clear();
    if (web) {
      Object.keys(globalThis.localStorage || {}).filter((k) => k.startsWith('ess_vault_')).forEach((k) => globalThis.localStorage?.removeItem(k));
      globalThis.localStorage?.removeItem(K_KEY);
    } else {
      await FileSystem.deleteAsync(DIR, { idempotent: true }).catch(() => {});
      await SecureStore.deleteItemAsync(K_KEY).catch(() => {});
      dirMade = false;
    }
    key = null;
  },
  /** Sealed bytes on this phone (for the "space used" line). */
  async size(): Promise<number> {
    if (web) return Object.keys(globalThis.localStorage || {}).filter((k) => k.startsWith('ess_vault_'))
      .reduce((n, k) => n + (globalThis.localStorage?.getItem(k)?.length || 0), 0);
    try {
      const names = await FileSystem.readDirectoryAsync(DIR);
      let n = 0;
      for (const f of names) { const i: any = await FileSystem.getInfoAsync(DIR + f); n += i.size || 0; }
      return n;
    } catch { return 0; }
  },
};
