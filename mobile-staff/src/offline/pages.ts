// Website-backed screens keep their last copy on the phone, so a page opened
// before (and the class timetables and school calendar, fetched ahead) still
// opens with no connection, to read. Changes still need the internet: buttons
// on a kept page try the school and say so when there is no connection.
// Kept in the encrypted vault (wiped on sign-out); the oldest copies go first
// once there are many. Money pages are never kept: payments are online only.
import { AppState } from 'react-native';
import { api, etagOf, withParams } from '../api';
import { vault } from './vault';

const MAX = 300;
const SKIP = /\/(finance|fees?|payments?|bursary|billing|payroll|payslips?)(\/|\?|$)/i;
const IDX = 'sp_index';
type Index = Record<string, number>;                       // normalised url -> saved at

function norm(url: string) {
  const [path, q = ''] = url.split('#')[0].split('?');
  const qs = q.split('&').filter((kv) => kv && !/=$/.test(kv) && !/^_=/.test(kv)).sort().join('&');
  return path.replace(/\/+$/, '/') + (qs ? '?' + qs : '');
}
function hash(s: string) {                                  // short, stable file name
  let h = 5381;
  for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0;
  return (h >>> 0).toString(36) + s.length.toString(36);
}
const name = (k: string) => 'sp_' + hash(k);
let idx: Index | null = null;
async function index() { if (!idx) idx = (await vault.get<Index>(IDX)) || {}; return idx; }

export async function keepPage(url: string, data: unknown, etag = '') {
  if (!url || SKIP.test(url) || data == null) return;
  const k = norm(url);
  const i = await index();
  i[k] = Date.now();
  await vault.set(name(k), { url: k, data, e: etag || undefined });
  const keys = Object.keys(i);
  if (keys.length > MAX) {
    keys.sort((a, b) => i[a] - i[b]).slice(0, keys.length - MAX).forEach((old) => { delete i[old]; vault.del(name(old)).catch(() => {}); });
  }
  await vault.set(IDX, i);
}

/** The kept copy of a page: exactly this one, else the same page with fewer
 *  filters that all match (e.g. a class picked with a term in the link). */
export async function keptPage<T = any>(url: string, exact = false): Promise<{ data: T; at: number; etag?: string } | null> {
  const k = norm(url);
  const i = await index();
  let pick = i[k] ? k : '';
  if (!pick && !exact) {
    const [path, q = ''] = k.split('?');
    const want = new Set(q.split('&').filter(Boolean));
    const fits = Object.keys(i).filter((x) => {
      const [p2, q2 = ''] = x.split('?');
      return p2 === path && q2.split('&').filter(Boolean).every((kv) => want.has(kv));
    }).sort((a, b) => b.length - a.length || i[b] - i[a]);
    pick = fits[0] || '';
  }
  if (!pick) return null;
  const v = await vault.get<{ url: string; data: T; e?: string }>(name(pick)).catch(() => null);
  // the fingerprint only for this exact page (a page with fewer filters is a different one)
  return v ? { data: v.data, at: i[pick], etag: pick === k ? v.e : undefined } : null;
}

export async function keptPageCount() { return Object.keys(await index()).length; }
export async function wipePages() {
  const i = await index();
  await Promise.all(Object.keys(i).map((k) => vault.del(name(k)).catch(() => {})));
  idx = {}; await vault.del(IDX);
}

// ---- fetched ahead: class timetables and the school calendar ----------------
let last = 0;
let running = false;
async function fetchAhead() {
  if (running || Date.now() - last < 12 * 3600 * 1000) return;
  running = true;
  try {
    const get = async (u: string) => { try { const d = await api.site(u); await keepPage(u, d, etagOf('/staff/site' + withParams(u, {}))); return d as any; } catch { return null; } };
    const tt = await get('/timetable/');
    for (const a of (tt?.assignments || []).slice(0, 120)) await get(`/timetable/?assignment_id=${a.id}`);
    await get('/events/');
    await get('/timetable/mine');
    last = Date.now();
  } finally { running = false; }
}

export function startPageSync(features: Record<string, any>) {
  last = 0;
  const go = () => { if (features.timetable !== false) fetchAhead(); };
  const t0 = setTimeout(go, 20000);                          // after the first screens have loaded
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') go(); });
  return () => { clearTimeout(t0); a.remove(); };
}
