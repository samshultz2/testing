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

export async function clearToken() {
  token = '';
  await store.del(K_TOKEN);
}

export async function forgetSchool() {
  baseUrl = ''; token = '';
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

async function request<T>(method: string, path: string, body?: unknown, base?: string): Promise<T> {
  const root = base || baseUrl;
  if (!root) throw new ApiError('Choose your school first.', 0, 'no_school');
  const headers: Record<string, string> = { Accept: 'application/json', 'X-App-Version': APP_VERSION, 'X-Study-Variants': '1' };
  if (token && !base) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';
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
  let data: any = null;
  try { data = await res.json(); } catch { data = null; }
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
