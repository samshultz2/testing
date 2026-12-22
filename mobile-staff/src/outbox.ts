// Attendance, scores and welfare records saved without a connection wait on the phone and are
// sent, in order, as soon as the internet is back. Anything the school turns
// down (e.g. the term closed meanwhile) stays listed with the reason, to retry
// or discard under Me > Waiting to send.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError, Form, prefs } from './api';
import { vault } from './offline/vault';

export type Job = {
  id: string; label: string; at: number;
  kind: 'json' | 'form' | 'web';          // siteJson / sitePost / webPost
  url: string; body: any;                   // web: [key, value][] pairs
  error?: string;
};

let jobs: Job[] = [];
let loaded = false;
let flushing = false;
const listeners = new Set<(j: Job[]) => void>();

// Kept in the encrypted vault (no size limit; wiped on sign-out). Jobs saved
// by an older version in the small settings store move across once.
async function load() {
  if (loaded) return;
  loaded = true;
  try { jobs = (await vault.get<Job[]>('outbox')) || []; } catch { jobs = []; }
  try {
    const old = JSON.parse((await prefs.get('outbox')) || '[]') || [];
    if (old.length) { jobs = [...old, ...jobs]; await vault.set('outbox', jobs); await prefs.set('outbox', '[]'); }
  } catch { /* nothing to move */ }
  emit();
}
function save() { vault.set('outbox', jobs).catch(() => {}); emit(); }
function emit() { listeners.forEach((f) => f([...jobs])); }

export function onOutbox(f: (j: Job[]) => void) {
  listeners.add(f);
  load().then(() => f([...jobs]));
  return () => { listeners.delete(f); };
}

function send(j: Job) {
  if (j.kind === 'json') return api.siteJson(j.url, j.body);
  if (j.kind === 'form') return api.sitePost(j.url, j.body);
  const f = new Form();
  (j.body as [string, string][]).forEach(([k, v]) => f.add(k, v));
  return api.webPost(j.url, f);
}

const offline = (e: any) => e instanceof ApiError ? e.code === 'offline' : true;

/** Send now; when there is no connection keep it to send later.
 *  Returns the school's reply, or { ok:true, queued:true }. */
export async function sendOrQueue(job: Omit<Job, 'id' | 'at'>): Promise<any> {
  await load();
  try {
    const r: any = await send(job as Job);
    if (r && r.ok === false) return { ok: false, error: r.error || 'Something went wrong.' };
    flush();
    return { ...(r || {}), ok: true };
  } catch (e: any) {
    if (!offline(e)) return { ok: false, error: e?.message || 'Something went wrong.' };
    // A newer save of the same thing replaces the waiting one.
    jobs = jobs.filter((x) => !(x.url === job.url && x.label === job.label));
    jobs.push({ ...job, id: String(Date.now()) + Math.random().toString(36).slice(2, 6), at: Date.now() });
    save();
    return { ok: true, queued: true, message: 'Saved on this phone. It will be sent when you are back online.' };
  }
}

/** Try every waiting job, oldest first; stops at the first connection failure. */
export async function flush(): Promise<number> {
  await load();
  if (flushing || !jobs.length) return 0;
  flushing = true;
  let sent = 0;
  try {
    for (const j of [...jobs]) {
      if (j.error) continue;
      try {
        const r: any = await send(j);
        if (r && r.ok === false) { j.error = r.error || 'Turned down by the school.'; }
        else { jobs = jobs.filter((x) => x.id !== j.id); sent++; }
      } catch (e: any) {
        if (offline(e)) break;
        j.error = e?.message || 'Turned down by the school.';
      }
      save();
    }
  } finally { flushing = false; }
  return sent;
}

export async function retry(id: string) {
  const j = jobs.find((x) => x.id === id);
  if (j) { delete j.error; save(); }
  return flush();
}
export function discard(id: string) { jobs = jobs.filter((x) => x.id !== id); save(); }
export function clearOutbox() { jobs = []; save(); }

/** Send waiting jobs whenever the app comes back or the connection returns. */
export function startOutbox() {
  load().then(() => flush());
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') flush(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) flush(); }); } catch { n = null; }
  const t = setInterval(() => { if (jobs.length) flush(); }, 60000);
  return () => { a.remove(); n?.remove(); clearInterval(t); };
}
