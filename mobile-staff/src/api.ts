import { Platform } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import * as Network from 'expo-network';
import { APP_VERSION, PLATFORM_DOMAIN } from './config';

const K_BASE = 'ess_base_url';
const K_TOKEN = 'ess_token';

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

/** Small per-device preferences (e.g. the last class a teacher marked). */
export const prefs = {
  get: (k: string) => store.get('ess_pref_' + k).catch(() => null),
  set: (k: string, v: string) => store.set('ess_pref_' + k, v).catch(() => undefined),
};

export class ApiError extends Error {
  status: number;
  code: string;
  data?: any;
  constructor(message: string, status: number, code: string, data?: any) {
    super(message);
    this.data = data;
    this.status = status;
    this.code = code;
  }
}

export function setSignedOutHandler(fn: () => void) { onSignedOut = fn; }
export function getBaseUrl() { return baseUrl; }
export function getToken() { return token; }

// The branch a central user is viewing (blank = all branches). Sent with
// every request; the server ignores it for anyone who isn't central staff.
let viewBranch = '';
export function getViewBranch() { return viewBranch; }
export async function setViewBranch(id: string | number | null) {
  viewBranch = id ? String(id) : '';
  await prefs.set('view_branch', viewBranch);
}
/** The headers every signed-in request carries. */
export function authHeaders(): Record<string, string> {
  const h: Record<string, string> = { Authorization: 'Bearer ' + token };
  if (viewBranch) h['X-View-Branch'] = viewBranch;
  return h;
}

export async function loadSaved() {
  baseUrl = (await store.get(K_BASE)) || '';
  token = (await store.get(K_TOKEN)) || '';
  viewBranch = (await prefs.get('view_branch')) || '';
  return { baseUrl, token };
}

export async function saveSession(base: string, tok: string) {
  baseUrl = base; token = tok;
  await store.set(K_BASE, base);
  await store.set(K_TOKEN, tok);
}

// ---- "nothing changed" replies ---------------------------------------------
// A page read in full comes with a fingerprint (ETag). Asking for it again,
// the app quotes it; when the school's page is the same it answers 304 with no
// body and the copy here is used. The school builds the page every time, so the
// copy is never out of date; only the download is saved. In memory only (the
// last 80 pages), tied to the sign-in and the branch being viewed, gone at
// sign-out; kept pages on the phone keep their fingerprint in the vault.
type Memo = { etag: string; text?: string; data?: unknown; tok: string };
const memo = new Map<string, Memo>();
const MEMO_MAX = 80;
const memoKey = (path: string) => (viewBranch || '') + '|' + path;
function remember(k: string, m: Memo) {
  memo.delete(k);
  memo.set(k, m);
  if (memo.size > MEMO_MAX) memo.delete(memo.keys().next().value as string);
}
/** The fingerprint of the copy of ``path`` this app holds ('' if none). */
export function etagOf(path: string) { const m = memo.get(memoKey(path)); return m && m.tok === token ? m.etag : ''; }
/** A kept copy from the phone (with its fingerprint) for the next read of ``path``. */
export function seedCopy(path: string, etag: string | undefined, data: unknown) {
  const k = memoKey(path);
  if (etag && data != null && !memo.has(k)) remember(k, { etag, data, tok: token });
}

export async function clearToken() {
  token = '';
  memo.clear(); primed.clear();
  await store.del(K_TOKEN);
}

export async function forgetSchool() {
  baseUrl = ''; token = ''; viewBranch = ''; memo.clear(); primed.clear();
  prefs.set('view_branch', '');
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

/** A form post (the website's own forms take these, e.g. scores and payments). */
/** url with params set (replacing ones already in its query); blank values dropped. */
export function withParams(url: string, params: Record<string, any> = {}) {
  const [path, query = ''] = url.split('#')[0].split('?');
  const m = new Map<string, string[]>();
  query.split('&').filter(Boolean).forEach((kv) => {
    const [k, v = ''] = kv.split('=').map((x) => decodeURIComponent(x.replace(/\+/g, ' ')));
    m.set(k, [...(m.get(k) || []), v]);
  });
  Object.entries(params).forEach(([k, v]) => {
    if (v === undefined || v === null || v === '' || v === false) m.delete(k);
    else m.set(k, Array.isArray(v) ? v.map(String) : [String(v)]);
  });
  const q = [...m.entries()].flatMap(([k, vs]) => vs.filter((v) => v !== '').map((v) => encodeURIComponent(k) + '=' + encodeURIComponent(v))).join('&');
  return (path.startsWith('/') ? path : '/' + path) + (q ? '?' + q : '');
}

/** Form fields like the website sends them: arrays repeat the key; false/empty dropped. */
export function toForm(fields: Record<string, any>) {
  const f = new Form();
  Object.entries(fields).forEach(([k, v]) => {
    if (Array.isArray(v)) v.forEach((x) => f.add(k, x));
    else if (v === true) f.add(k, 'on');
    else if (v !== undefined && v !== null && v !== false) f.add(k, v);
  });
  return f;
}

export class Form {
  pairs: [string, string][] = [];
  constructor(fields: Record<string, string | number | null | undefined> = {}) {
    Object.entries(fields).forEach(([k, v]) => { if (v !== null && v !== undefined && v !== '') this.add(k, v); });
  }
  add(k: string, v: string | number) { this.pairs.push([k, String(v)]); return this; }
  encode() { return this.pairs.map(([k, v]) => encodeURIComponent(k) + '=' + encodeURIComponent(v)).join('&'); }
}

// ---- knowing quickly that there is no connection ---------------------------------
// With no signal (or Wi-Fi with no internet) a request can hang for a long time
// before failing, so screens that have a copy on the phone were slow to show it.
// When the phone says it has no network, requests fail at once; when it can't
// reach the internet, or a request just failed for want of a connection, reads
// give up after a few seconds. Any answer from the school clears it.
let netDown = false;            // the phone reports no network at all
let netDoubt = false;           // connected, but the internet isn't reachable
let failedAt = 0;               // last time a request failed for want of a connection
const DOUBT_MS = 4000, READ_MS = 15000, RECENT_MS = 20000;
try {
  const take = (st: any) => { netDown = st?.isConnected === false; netDoubt = st?.isInternetReachable === false; };
  Network.getNetworkStateAsync().then(take).catch(() => {});
  Network.addNetworkStateListener(take);
} catch { /* not available (e.g. some web builds) */ }
/** True when the app should expect no connection right now. */
export function seemsOffline() { return netDown || netDoubt || Date.now() - failedAt < RECENT_MS; }

async function fetchWithin(url: string, init: RequestInit, ms: number) {
  if (!ms || typeof AbortController === 'undefined') return fetch(url, init);
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), ms);
  try { return await fetch(url, { ...init, signal: ctl.signal }); }
  catch (e) { if (ctl.signal.aborted) throw new Error('timeout'); throw e; }
  finally { clearTimeout(t); }
}

// ---- start-up pages asked for at once ----------------------------------------
// When the app opens it asks for the pages its first screens need at the same
// moment as the sign-in check, not one after another; the screen that asks
// next (within 20 s) gets that answer. Memory only, used once.
const primed = new Map<string, { at: number; p: Promise<any>; tok: string }>();
const PRIMED_FOR = 20_000;
/** Start these GETs now, for the screens about to open. */
export function prime(paths: string[]) {
  if (!token || netDown) return;
  for (const path of paths) {
    const k = memoKey(path);
    const had = primed.get(k);
    if (had && Date.now() - had.at < PRIMED_FOR) continue;
    const p = send<any>('GET', path);
    p.catch(() => {});
    primed.set(k, { at: Date.now(), p, tok: token });
  }
}

async function request<T>(method: string, path: string, body?: unknown, base?: string, within?: number): Promise<T> {
  if (method === 'GET' && !base) {
    const k = memoKey(path);
    const had = primed.get(k);
    if (had) {
      primed.delete(k);
      if (had.tok === token && Date.now() - had.at < PRIMED_FOR) return had.p.catch(() => send<T>(method, path, body, base, within));
    }
  }
  return send<T>(method, path, body, base, within);
}

async function send<T>(method: string, path: string, body?: unknown, base?: string, within?: number): Promise<T> {
  const root = base || baseUrl;
  if (!root) throw new ApiError('Choose your school first.', 0, 'no_school');
  // X-Requested-With: the website's pages answer in JSON for their own app shell.
  const headers: Record<string, string> = { Accept: 'application/json', 'X-App-Version': APP_VERSION,
    'X-Requested-With': 'fetch' };
  if (token && !base) Object.assign(headers, authHeaders());
  let payload: string | undefined;
  if (body instanceof Form) {
    headers['Content-Type'] = 'application/x-www-form-urlencoded';
    payload = body.encode();
  } else if (body !== undefined) {
    headers['Content-Type'] = 'application/json';
    payload = JSON.stringify(body);
  }
  const mk = memoKey(path);
  const mine = method === 'GET' && !base && token ? memo.get(mk) : undefined;
  if (mine && mine.tok === token) headers['If-None-Match'] = mine.etag;
  let res: Response;
  const NO_NET = 'No connection. Check your internet and try again.';
  if (netDown && !base) { failedAt = Date.now(); throw new ApiError(NO_NET, 0, 'offline'); }
  // Reads give up quickly when the connection is in doubt; saves and uploads
  // are never cut short (they may be slow on a weak connection).
  const wait = within || (method !== 'GET' ? 0 : (netDoubt || Date.now() - failedAt < RECENT_MS) ? DOUBT_MS : READ_MS);
  try {
    res = await fetchWithin(root + '/api/v1' + path, { method, headers, body: payload, credentials: 'omit' }, wait);
  } catch (e: any) {
    // A network failure, or a read with no answer in 15 s, starts the
    // quick-give-up spell. A quick give-up doesn't extend it, so a slow but
    // working connection gets full-length tries again 20 s later.
    if (e?.message !== 'timeout' || wait >= 5000) failedAt = Date.now();
    throw new ApiError(NO_NET, 0, 'offline');
  }
  failedAt = 0; netDoubt = false;
  if (res.status === 304 && mine) {           // nothing changed: the copy here (a fresh object each time)
    remember(mk, mine);
    return (mine.text != null ? JSON.parse(mine.text) : JSON.parse(JSON.stringify(mine.data))) as T;
  }
  let data: any = null;
  let text = '';
  try { text = await res.text(); data = text ? JSON.parse(text) : null; } catch { data = null; }
  const tag = res.headers.get('ETag');
  if (method === 'GET' && !base && token && res.ok && tag && text && !(data && data.ok === false)) {
    remember(mk, { etag: tag, text, tok: token });
  }
  if (!res.ok || (data && data.ok === false)) {
    const msg = (data && data.error) || (res.status === 402
      ? 'Your school’s subscription needs attention. Please tell your school.'
      : `Something went wrong (${res.status}).`);
    const code = (data && data.code) || String(res.status);
    if (res.status === 401 && code === 'auth' && token) {
      await clearToken();
      onSignedOut && onSignedOut();
    }
    throw new ApiError(msg, res.status, code, data);
  }
  return data as T;
}

/** Query string from an object (empty values left out). */
export function qs(params: Record<string, string | number | null | undefined>) {
  const p = Object.entries(params).filter(([, v]) => v !== null && v !== undefined && v !== '')
    .map(([k, v]) => encodeURIComponent(k) + '=' + encodeURIComponent(String(v)));
  return p.length ? '?' + p.join('&') : '';
}

export const api = {
  get: <T = any>(path: string) => request<T>('GET', path),
  /** A read that gives up after ``ms`` (e.g. at start-up, when a saved copy can stand in). */
  getWithin: <T = any>(path: string, ms: number) => request<T>('GET', path, undefined, undefined, ms),
  post: <T = any>(path: string, body: unknown = {}) => request<T>('POST', path, body),
  /** A website page the staff app reuses (see routes/api_v1/staff.py PROXY). */
  web: <T = any>(path: string, params: Record<string, any> = {}) => request<T>('GET', '/staff/w/' + path + qs(params)),
  webPost: <T = any>(path: string, body: unknown) => request<T>('POST', '/staff/w/' + path, body),
  /** A website page by its own path ("/subjects/broadsheet?term_id=1"), as JSON. */
  site: <T = any>(url: string, params: Record<string, any> = {}) => request<T>('GET', '/staff/site' + withParams(url, params)),
  /** A website action (form post) by its own path. */
  sitePost: <T = any>(url: string, fields: Record<string, any> | Form = {}) =>
    request<T>('POST', '/staff/site' + url.split('#')[0], fields instanceof Form ? fields : toForm(fields)),
  /** A website JSON endpoint posted with a JSON body (e.g. /attendance/api/mark). */
  siteJson: <T = any>(url: string, body: unknown = {}) => request<T>('POST', '/staff/site' + url, body),
  /** Unauthenticated call against a school that isn't saved yet. */
  probe: <T = any>(base: string, path: string, body?: unknown) =>
    request<T>(body === undefined ? 'GET' : 'POST', path, body, base),
};

export type School = {
  name: string; code: string; motto: string; logo_url: string; base_url: string;
  address?: string; phone?: string; email?: string;
  staff_app?: { latest?: string; runtime?: string; download_url?: string };
};
export type StaffUser = {
  id: number; username: string; name: string; email: string; phone: string; role: string; role_label: string;
  is_admin: boolean; is_teacher: boolean; must_change_password: boolean; modules: string[];
  /** Branch picker data (missing on older servers). */
  branches?: { central: boolean; list: { id: number; name: string; code: string }[]; viewing: number | null; own: string | null };
};
export type Features = Partial<Record<'attendance' | 'scores' | 'results' | 'timetable' | 'students' | 'fees' | 'record_payment' | 'add_student'
  | 'notices' | 'post_notice' | 'messages' | 'dashboard' | 'self_service' | 'library_desk', boolean>>;

/** An image from the API (photos need the sign-in token). */
export function authImage(path: string) {
  return { uri: baseUrl + '/api/v1' + path, headers: authHeaders() };
}
