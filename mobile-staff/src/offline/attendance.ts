// Registers that work with no connection. The phone keeps the term's
// registers for the classes it marks; saving a register writes it here first
// and the edits are sent whenever the internet is there (or on "Sync now").
// When someone else changed the same student's day, the most recent edit wins
// on the server and the phone is told which of its edits were replaced.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError } from '../api';
import { vault } from './vault';
import type { ClassDoc, Marks, Meta } from './attMath';

export type Change = { assignment_id: number; enrollment_id: number; date: string; am: number; pm: number; at: number };
export type Note = { tone: 'warn' | 'error'; text: string; at: number };
export type MetaDoc = Meta & { user_id: number; server_time: number; fetched_at: number };
type Sync = { last_ok: number; since: Record<string, number>; notes: Note[] };

export type Status = {
  ready: boolean;            // a register pack is on this phone
  classes: number;
  pending: number;
  syncing: boolean;
  last_ok: number;           // last time the phone and the school agreed
  error: string;
  notes: Note[];
};

let userId = 0;
let status: Status = { ready: false, classes: 0, pending: 0, syncing: false, last_ok: 0, error: '', notes: [] };
const listeners = new Set<(s: Status) => void>();
const emit = (p: Partial<Status>) => { status = { ...status, ...p }; listeners.forEach((f) => f(status)); };

export function onAttStatus(f: (s: Status) => void) {
  listeners.add(f); f(status);
  return () => { listeners.delete(f); };
}
export const attStatus = () => status;

const K = { meta: 'att_meta', pending: 'att_pending', sync: 'att_sync', keep: 'att_keep', dropped: 'att_dropped', cls: (id: number | string) => `att_cls_${id}` };
const key = (c: { assignment_id: number; enrollment_id: number; date: string }) => `${c.assignment_id}|${c.enrollment_id}|${c.date}`;

export async function getMeta() { return vault.get<MetaDoc>(K.meta); }
export async function getClass(id: number | string) { return vault.get<ClassDoc & { server_time: number }>(K.cls(id)); }
async function pending() { return (await vault.get<Change[]>(K.pending)) || []; }
async function syncDoc(): Promise<Sync> { return (await vault.get<Sync>(K.sync)) || { last_ok: 0, since: {}, notes: [] }; }
export async function keptClasses(): Promise<number[] | null> { return vault.get<number[]>(K.keep); }

/** Load what's on the phone for this account (on start and after sign-in). */
export async function initAttendance(uid: number) {
  userId = uid;
  const meta = await getMeta();
  if (meta && meta.user_id !== uid) { await wipeAttendance(); return; }   // someone else's registers
  const [p, s] = await Promise.all([pending(), syncDoc()]);
  emit({ ready: !!meta, classes: meta ? (await offlineClassIds(meta)).length : 0, pending: p.length, last_ok: s.last_ok, notes: s.notes });
}

/** Classes kept on the phone: every class this person may mark or view
 *  (the school sends only those), unless they turned one off. After the first
 *  download only changes come down, so even many classes stay light. */
export async function offlineClassIds(meta: MetaDoc) {
  const dropped = (await vault.get<number[]>(K.dropped)) || [];
  return meta.classes.map((c) => c.id).filter((id) => !dropped.includes(id));
}

/** Is this class's register kept on the phone? */
export async function isOffline(id: number | string) { return !!(await getClass(id)); }

/** Keep (or stop keeping) a class on this phone. Admins with many classes choose. */
export async function setKept(id: number, on: boolean) {
  const meta = await getMeta();
  const cur = (await keptClasses()) || (meta ? await offlineClassIds(meta) : []);
  const next = on ? [...new Set([...cur, id])] : cur.filter((x) => x !== id);
  await vault.set(K.keep, next);
  const dropped = (await vault.get<number[]>(K.dropped)) || [];
  await vault.set(K.dropped, on ? dropped.filter((x) => x !== id) : [...new Set([...dropped, id])]);
  if (!on) {
    const p = await pending();
    if (!p.some((c) => c.assignment_id === id)) await vault.del(K.cls(id));
  }
  if (on) await syncAttendance({ now: true });
  else emit({ classes: next.length });
}

// ---- local edits ------------------------------------------------------------------
/** Save marks for a register on the phone; they go to the school on the next sync. */
export async function saveLocal(assignment_id: number, entries: { enrollment_id: number; date: string; am: boolean; pm: boolean }[]) {
  const cls = await getClass(assignment_id);
  if (!cls) throw new Error('This class is not kept on the phone.');
  const at = Date.now();
  const marks: Marks = { ...cls.marks };
  const queue = await pending();
  const byKey = new Map(queue.map((c) => [key(c), c]));
  for (const e of entries) {
    // Only what changed goes to the school (an untaken day counts as changed).
    const was = marks[String(e.enrollment_id)]?.[e.date];
    if (was && was[0] === (e.am ? 1 : 0) && was[1] === (e.pm ? 1 : 0)) continue;
    const m = { ...(marks[String(e.enrollment_id)] || {}) };
    m[e.date] = [e.am ? 1 : 0, e.pm ? 1 : 0, at];
    marks[String(e.enrollment_id)] = m;
    const c = { assignment_id, enrollment_id: e.enrollment_id, date: e.date, am: e.am ? 1 : 0, pm: e.pm ? 1 : 0, at };
    byKey.set(key(c), c);
  }
  const next = [...byKey.values()];
  await vault.set(K.cls(assignment_id), { ...cls, marks });
  await vault.set(K.pending, next);
  emit({ pending: next.length });
  syncAttendance().catch(() => {});
}

// ---- talking to the school -------------------------------------------------------
const offlineErr = (e: any) => e instanceof ApiError ? e.code === 'offline' : true;
let running: Promise<boolean> | null = null;
let lastPull = 0;
const PULL_EVERY = 10 * 60 * 1000;   // fetching every register is work for the phone: not on every tick

/** Send waiting edits, then bring every kept register up to date.
 *  Resolves true when the phone and the school agree. */
/** ``now``: someone asked (pull to refresh, Sync now), so fetch even if it was done lately. */
export function syncAttendance(opts: { full?: boolean; now?: boolean; sendOnly?: boolean } = {}): Promise<boolean> {
  if (!userId) return Promise.resolve(false);
  if (running) return running;
  running = (async () => {
    emit({ syncing: true, error: '' });
    try {
      const sent = (await pending()).length > 0;
      await push();
      if (!opts.sendOnly && (opts.full || opts.now || sent || Date.now() - lastPull > PULL_EVERY)) { await pull(!!opts.full); lastPull = Date.now(); }
      const s = await syncDoc();
      s.last_ok = Date.now();
      await vault.set(K.sync, s);
      emit({ last_ok: s.last_ok, error: '' });
      return true;
    } catch (e: any) {
      if (e instanceof ApiError && e.status === 403) { emit({ error: '' }); return false; }   // can't take registers
      emit({ error: offlineErr(e) ? 'offline' : (e?.message || 'Could not sync.') });
      if (status.pending) retrySoon();
      return false;
    } finally {
      emit({ syncing: false });
      running = null;
    }
  })();
  return running;
}

// Marks are waiting and the school couldn't be reached: try again shortly,
// backing off to every 5 minutes (the regular sync) so a dead network isn't hammered.
let retryTimer: ReturnType<typeof setTimeout> | null = null;
let retryDelay = 30000;
function retrySoon() {
  if (retryTimer || !userId) return;
  retryTimer = setTimeout(() => { retryTimer = null; syncAttendance().then((ok) => { if (ok) retryDelay = 30000; }); }, retryDelay);
  retryDelay = Math.min(retryDelay * 2, 5 * 60 * 1000);
}

async function push() {
  const sent = await pending();
  if (!sent.length) return;
  const r: any = await api.post('/staff/offline/attendance/sync', { sent_at: Date.now(), changes: sent });
  // edits made while this was in flight stay waiting
  const now = await pending();
  const gone = new Set(sent.map((c) => key(c) + '@' + c.at));
  const left = now.filter((c) => !gone.has(key(c) + '@' + c.at));
  await vault.set(K.pending, left);
  emit({ pending: left.length });
  const s = await syncDoc();
  const notes: Note[] = [];
  const names = new Map<number, string>();
  const meta = await getMeta();
  meta?.classes.forEach((c) => names.set(c.id, c.name));
  // the school kept a newer edit: show it on the phone too
  const fix = new Map<number, Change[]>();
  for (const k of r.kept || []) {
    fix.set(k.assignment_id, [...(fix.get(k.assignment_id) || []), { ...k, at: k.at }]);
  }
  for (const [cid, list] of fix) {
    const cls = await getClass(cid);
    if (cls) {
      const marks: Marks = { ...cls.marks };
      list.forEach((k) => { marks[String(k.enrollment_id)] = { ...(marks[String(k.enrollment_id)] || {}), [k.date]: [k.am, k.pm, k.at] }; });
      await vault.set(K.cls(cid), { ...cls, marks });
    }
    const days = [...new Set(list.map((k) => k.date))].sort();
    const by = [...new Set((r.kept || []).filter((k: any) => k.assignment_id === cid).map((k: any) => k.by).filter(Boolean))].join(', ');
    notes.push({ tone: 'warn', at: Date.now(), text: `${names.get(cid) || 'A class'}: ${list.length} mark${list.length === 1 ? '' : 's'} on ${days.join(', ')} `
      + `were changed more recently${by ? ' by ' + by : ''}, so the newer marks were kept.` });
  }
  const rej = r.rejected || [];
  if (rej.length) {
    const why = [...new Set(rej.map((x: any) => x.reason))].join(' ');
    notes.push({ tone: 'error', at: Date.now(), text: `${rej.length} mark${rej.length === 1 ? ' was' : 's were'} not saved by the school: ${why}` });
    // bring those registers back in line with the school
    [...new Set(rej.map((x: any) => Number(x.assignment_id)))].forEach((cid) => { delete s.since[String(cid)]; });
  }
  if (notes.length) s.notes = [...notes, ...s.notes].slice(0, 8);
  await vault.set(K.sync, s);
  emit({ notes: s.notes });
}

async function pull(full: boolean) {
  const m: any = await api.get('/staff/offline/attendance');
  const old = await getMeta();
  const meta: MetaDoc = { ...m, user_id: userId, fetched_at: Date.now() };
  const s = await syncDoc();
  if (!m.term) { await vault.set(K.meta, meta); emit({ ready: true, classes: 0 }); return; }
  if (old && old.term?.id !== m.term.id) {         // a new term: start its registers afresh
    for (const c of old.classes) await vault.del(K.cls(c.id));
    s.since = {};
  }
  await vault.set(K.meta, meta);
  const ids = await offlineClassIds(meta);
  const queued = await pending();
  const waiting = new Set(queued.map((c) => key(c)));
  const waitingCls = new Set(queued.map((c) => c.assignment_id));
  for (const id of ids) {
    const have = await getClass(id);
    const since = !full && have ? s.since[String(id)] : undefined;
    const d: any = await api.get(`/staff/offline/attendance/class/${id}` + (since ? `?since=${since}` : ''));
    let marks: Marks = d.marks;
    if (since && have) {
      marks = { ...have.marks };
      Object.entries(d.marks as Marks).forEach(([eid, days]) => {
        const cur = { ...(marks[eid] || {}) };
        Object.entries(days).forEach(([date, v]) => {
          if (!waiting.has(`${id}|${eid}|${date}`)) cur[date] = v;    // our unsent edit stays on top
        });
        marks[eid] = cur;
      });
    } else if (have) {
      // keep unsent edits over the fresh copy
      Object.entries(have.marks).forEach(([eid, days]) => Object.entries(days).forEach(([date, v]) => {
        if (waiting.has(`${id}|${eid}|${date}`)) marks[eid] = { ...(marks[eid] || {}), [date]: v };
      }));
    }
    // (server_time lives in the sync doc only, so an unchanged register isn't rewritten)
    await vault.set(K.cls(id), { id: d.id, name: d.name, term_id: d.term_id, students: d.students, marks });
    s.since[String(id)] = d.server_time;
  }
  // registers no longer kept or no longer allowed
  for (const c of old?.classes || []) {
    if (!ids.includes(c.id) && !waitingCls.has(c.id)) await vault.del(K.cls(c.id));
  }
  await vault.set(K.sync, s);
  emit({ ready: true, classes: ids.length });
}

export async function clearNotes() {
  const s = await syncDoc(); s.notes = []; await vault.set(K.sync, s); emit({ notes: [] });
}

/** Forget every register on this phone (sign-out, or "Remove from this phone"). */
export async function wipeAttendance() {
  const meta = await getMeta();
  for (const c of meta?.classes || []) await vault.del(K.cls(c.id));
  await Promise.all([vault.del(K.meta), vault.del(K.pending), vault.del(K.sync), vault.del(K.keep), vault.del(K.dropped)]);
  emit({ ready: false, classes: 0, pending: 0, last_ok: 0, notes: [], error: '' });
}

/** Sync when the app comes back, when the connection returns and every 5 minutes. */
export function startAttendanceSync(uid: number) {
  lastPull = 0;
  initAttendance(uid).then(() => syncAttendance());
  const a = AppState.addEventListener('change', (st) => { if (st === 'active') syncAttendance(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) syncAttendance(); }); } catch { n = null; }
  const t = setInterval(() => syncAttendance(), 5 * 60 * 1000);
  return () => { a.remove(); n?.remove(); clearInterval(t); if (retryTimer) clearTimeout(retryTimer); retryTimer = null; userId = 0; };
}

/** Today on this phone's clock (the server's "today" can be weeks old offline). */
export function localToday() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}
