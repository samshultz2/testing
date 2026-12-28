import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import { APP_VERSION, PLATFORM_DOMAIN } from './config';
import { sawOffline, sawOnline } from './offline/net';

const K_BASE = 'esa_base_url';
const K_TOKEN = 'esa_token';

let baseUrl = '';
let token = '';
let onSignedOut: (() => void) | null = null;

// SecureStore has no web build; the web preview (used only for testing) keeps
// values in memory/localStorage instead.
const store = {
  async get(k: string) {
    if (Platform.OS === 'web') { try { return globalThis.localStorage?.getItem(k) ?? null; } catch { return null; } }
    return SecureStore.getItemAsync(k);
  },
  async set(k: string, v: string) {
    if (Platform.OS === 'web') { try { globalThis.localStorage?.setItem(k, v); } catch { /* ignore */ } return; }
    await SecureStore.setItemAsync(k, v);
  },
  async del(k: string) {
    if (Platform.OS === 'web') { try { globalThis.localStorage?.removeItem(k); } catch { /* ignore */ } return; }
    await SecureStore.deleteItemAsync(k);
  },
};

export class ApiError extends Error {
  status: number;
  code: string;
  constructor(message: string, status: number, code: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export function setSignedOutHandler(fn: () => void) { onSignedOut = fn; }
export function getBaseUrl() { return baseUrl; }
export function getToken() { return token; }

export async function loadSaved() {
  baseUrl = (await store.get(K_BASE)) || '';
  token = (await store.get(K_TOKEN)) || '';
  return { baseUrl, token };
}

export async function saveSession(base: string, tok: string) {
  baseUrl = base; token = tok;
  await store.set(K_BASE, base);
  await store.set(K_TOKEN, tok);
}

// ---- "nothing changed" replies ---------------------------------------------
// A page read in full comes with a fingerprint (ETag). Asking for it again,
// the app quotes the fingerprint; when the school's page is the same it answers
// 304 with no body and the copy here is used. The school builds the page every
// time, so the copy is never out of date; only the download is saved. Kept in
// memory (the last 80 pages), tied to the sign-in, gone at sign-out; saved
// copies on the phone keep their fingerprint in the encrypted vault.
type Memo = { etag: string; text?: string; data?: unknown; tok: string };
const memo = new Map<string, Memo>();
const MEMO_MAX = 80;
function remember(path: string, m: Memo) {
  memo.delete(path);
  memo.set(path, m);
  if (memo.size > MEMO_MAX) memo.delete(memo.keys().next().value as string);
}
/** The fingerprint of the copy of ``path`` this app holds ('' if none). */
export function etagOf(path: string) { const m = memo.get(path); return m && m.tok === token ? m.etag : ''; }
/** A saved copy from the phone (with its fingerprint) for the next read of ``path``. */
export function seedCopy(path: string, etag: string | undefined, data: unknown) {
  if (etag && data != null && !memo.has(path)) remember(path, { etag, data, tok: token });
}

export async function clearToken() {
  token = '';
  memo.clear(); primed.clear();
  await store.del(K_TOKEN);
}

export async function forgetSchool() {
  baseUrl = ''; token = ''; memo.clear(); primed.clear();
  await store.del(K_BASE);
  await store.del(K_TOKEN);
}

function isLocalHost(host: string) {
  return /^(localhost|127\.|10\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.)/.test(host) || host.endsWith('.local');
}

/** Turn what the user typed (a school code, web address or full URL) into a
 *  base URL. Plain http is only allowed on a local network address. */
export function schoolUrlFrom(input: string): string | null {
  let s = (input || '').trim().toLowerCase().replace(/\/+$/, '');
  if (!s) return null;
  if (/^[a-z0-9][a-z0-9-]{0,62}$/.test(s)) return `https://${s}.${PLATFORM_DOMAIN}`;
  if (!/^https?:\/\//.test(s)) s = (isLocalHost(s) ? 'http://' : 'https://') + s;
  const m = s.match(/^(https?):\/\/([a-z0-9.-]+)(:\d+)?/);
  if (!m) return null;
  if (m[1] === 'http' && !isLocalHost(m[2])) return null;
  return `${m[1]}://${m[2]}${m[3] || ''}`;
}

// ---- start-up pages asked for at once ----------------------------------------
// When the app opens it asks for the pages its first screens need at the same
// moment as the sign-in check, not one after another; the screen that asks
// next (within 20 s) gets that answer. Memory only, used once.
const primed = new Map<string, { at: number; p: Promise<any>; tok: string }>();
const PRIMED_FOR = 20_000;
/** Start these GETs now, for the screens about to open. */
export function prime(paths: string[]) {
  if (!token) return;
  for (const path of paths) {
    const had = primed.get(path);
    if (had && Date.now() - had.at < PRIMED_FOR) continue;
    const p = send<any>('GET', path);
    p.catch(() => {});
    primed.set(path, { at: Date.now(), p, tok: token });
  }
}

async function request<T>(method: string, path: string, body?: unknown, base?: string): Promise<T> {
  if (method === 'GET' && !base) {
    const had = primed.get(path);
    if (had) {
      primed.delete(path);
      if (had.tok === token && Date.now() - had.at < PRIMED_FOR) return had.p.catch(() => send<T>(method, path, body, base));
    }
  }
  return send<T>(method, path, body, base);
}

async function send<T>(method: string, path: string, body?: unknown, base?: string): Promise<T> {
  const root = base || baseUrl;
  if (!root) throw new ApiError('Choose your school first.', 0, 'no_school');
  const headers: Record<string, string> = { Accept: 'application/json', 'X-App-Version': APP_VERSION, 'X-Study-Variants': '1' };
  if (token && !base) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  const mine = method === 'GET' && !base && token ? memo.get(path) : undefined;
  if (mine && mine.tok === token) headers['If-None-Match'] = mine.etag;
  let res: Response;
  try {
    res = await fetch(root + '/api/v1' + path, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body),
      credentials: 'omit',
    });
  } catch {
    sawOffline();
    throw new ApiError('No connection. Check your internet and try again.', 0, 'offline');
  }
  sawOnline();
  if (res.status === 304 && mine) {           // nothing changed: the copy here (a fresh object each time)
    remember(path, mine);
    return (mine.text != null ? JSON.parse(mine.text) : JSON.parse(JSON.stringify(mine.data))) as T;
  }
  let data: any = null;
  let text = '';
  try { text = await res.text(); data = text ? JSON.parse(text) : null; } catch { data = null; }
  const tag = res.headers.get('ETag');
  if (method === 'GET' && !base && token && res.ok && tag && text) remember(path, { etag: tag, text, tok: token });
  if (!res.ok) {
    const msg = (data && data.error) || (res.status === 402
      ? 'Your school’s subscription needs attention. Please tell your school.'
      : `Something went wrong (${res.status}).`);
    const code = (data && data.code) || String(res.status);
    if (res.status === 401 && code === 'auth' && token) {
      await clearToken();
      onSignedOut && onSignedOut();
    }
    throw new ApiError(msg, res.status, code);
  }
  return data as T;
}

export const api = {
  get: <T = any>(path: string) => request<T>('GET', path),
  post: <T = any>(path: string, body: unknown = {}) => request<T>('POST', path, body),
  /** Unauthenticated call against a school that isn't saved yet. */
  probe: <T = any>(base: string, path: string, body?: unknown) =>
    request<T>(body === undefined ? 'GET' : 'POST', path, body, base),
};

export type School = {
  name: string; code: string; motto: string; logo_url: string; base_url: string;
  address?: string; phone?: string; email?: string;
  app?: { latest?: string; runtime?: string; download_url?: string };
};
export type Student = {
  id: number; student_id: string; first_name: string; surname: string; name: string;
  gender: string; class: string; stream: string; has_photo: boolean;
  is_test?: boolean;            // the school's test student (an admin trying the app)
};
