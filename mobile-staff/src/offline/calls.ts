// Calls to parents, logged from a student's profile. A call is saved on the
// phone first (works with no connection) and sent to the school when the
// internet is back; each call has its own key, so a resend is saved once.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError } from '../api';
import { vault } from './vault';

export type CallLog = {
  key: string; student_id: number; contact_name: string; contact_phone: string; relationship: string;
  outcome: 'spoke' | 'no_answer' | 'busy' | 'wrong_number' | 'message'; reason: string; note: string;
  called_at: string;            // local "YYYY-MM-DDTHH:MM"
  by?: string; mine?: boolean; waiting?: boolean; problem?: string;
};

export const OUTCOMES: [CallLog['outcome'], string][] = [
  ['spoke', 'Spoke to them'], ['no_answer', 'No answer'], ['busy', 'Busy / call back'],
  ['message', 'Left a message'], ['wrong_number', 'Wrong number'],
];
export const REASONS: [string, string][] = [
  ['absence', 'Absence'], ['lateness', 'Lateness'], ['behaviour', 'Behaviour'],
  ['academics', 'Schoolwork'], ['health', 'Health'], ['other', 'Other'],
];
export const outcomeLabel = (o: string) => OUTCOMES.find((x) => x[0] === o)?.[1] || o;
export const reasonLabel = (r: string) => REASONS.find((x) => x[0] === r)?.[1] || '';

const K = { pending: 'pc_pending', failed: 'pc_failed', seen: (sid: number) => `pc_s${userId}_${sid}` };
let userId = 0;
const listeners = new Set<(n: number) => void>();
let count = 0;
const emit = (n: number) => { count = n; listeners.forEach((f) => f(n)); };
export function onCallsWaiting(f: (n: number) => void) { listeners.add(f); f(count); return () => { listeners.delete(f); }; }

async function pending() { return (await vault.get<CallLog[]>(K.pending)) || []; }

export function localStamp(d = new Date()) {
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}`;
}
const newKey = () => `c${Date.now().toString(36)}${Math.random().toString(36).slice(2, 10)}`;

/** Save a call on this phone and try to send it. */
export async function logCall(c: Omit<CallLog, 'key'>) {
  const row: CallLog = { ...c, key: newKey() };
  const all = [...(await pending()), row];
  await vault.set(K.pending, all);
  emit(all.length);
  syncCalls();
  return row;
}

/** A student's calls: the school's list (kept for offline) with calls still
 *  waiting to be sent on top, and any the school refused. */
export async function callsFor(studentId: number): Promise<{ calls: CallLog[]; offline: boolean }> {
  let fromSchool: CallLog[] | null = null; let offline = false;
  try {
    fromSchool = (await api.get<{ calls: CallLog[] }>(`/staff/students/${studentId}/calls`)).calls;
    await vault.set(K.seen(studentId), fromSchool.slice(0, 20));
  } catch (e) {
    if (e instanceof ApiError && e.code === 'offline') offline = true;
    else if (e instanceof ApiError && e.status === 403) return { calls: [], offline: false };
    fromSchool = (await vault.get<CallLog[]>(K.seen(studentId))) || [];
  }
  const keys = new Set(fromSchool.map((c) => c.key));
  const waiting = (await pending()).filter((c) => c.student_id === studentId && !keys.has(c.key)).map((c) => ({ ...c, waiting: true, mine: true }));
  const failed = ((await vault.get<CallLog[]>(K.failed)) || []).filter((c) => c.student_id === studentId);
  const all = [...waiting, ...failed, ...fromSchool].sort((a, b) => (a.called_at < b.called_at ? 1 : -1));
  return { calls: all, offline };
}

let busy: Promise<boolean> | null = null;
let retryTimer: ReturnType<typeof setTimeout> | null = null;
let retryDelay = 30_000;

export function syncCalls(): Promise<boolean> {
  if (busy) return busy;
  busy = (async () => {
    const all = await pending();
    if (!all.length || !userId) return true;
    try {
      const send = all.slice(0, 100).map(({ waiting, problem, by, mine, ...c }) => c);  // eslint-disable-line @typescript-eslint/no-unused-vars
      const r = await api.post<{ saved: string[]; rejected: { key: string; reason: string }[] }>('/staff/calls/sync', { calls: send });
      const done = new Set([...r.saved, ...r.rejected.map((x) => x.key)]);
      const bad = new Map(r.rejected.map((x) => [x.key, x.reason]));
      if (bad.size) {
        const failed = [...all.filter((c) => bad.has(c.key)).map((c) => ({ ...c, problem: bad.get(c.key) })),
          ...((await vault.get<CallLog[]>(K.failed)) || [])].slice(0, 30);
        await vault.set(K.failed, failed);
      }
      const left = (await pending()).filter((c) => !done.has(c.key));
      await vault.set(K.pending, left);
      emit(left.length);
      retryDelay = 30_000;
      if (left.length) setTimeout(syncCalls, 1000);
      return true;
    } catch (e) {
      if (retryTimer) clearTimeout(retryTimer);
      retryTimer = setTimeout(() => { retryTimer = null; syncCalls(); }, retryDelay);
      retryDelay = Math.min(retryDelay * 2, 5 * 60_000);
      return false;
    }
  })().finally(() => { busy = null; });
  return busy;
}

/** Remove a refused call from this phone. */
export async function dismissFailed(key: string) {
  await vault.set(K.failed, ((await vault.get<CallLog[]>(K.failed)) || []).filter((c) => c.key !== key));
}

export function startCallSync(uid: number) {
  (async () => {
    const owner = await vault.get<number>('pc_owner');
    if (owner && owner !== uid) await wipeCalls();
    await vault.set('pc_owner', uid);
    userId = uid;
    emit((await pending()).length);
    syncCalls();
  })();
  const a = AppState.addEventListener('change', (st) => { if (st === 'active') syncCalls(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) syncCalls(); }); } catch { n = null; }
  return () => { a.remove(); n?.remove(); if (retryTimer) clearTimeout(retryTimer); retryTimer = null; userId = 0; };
}

export async function wipeCalls() {
  await Promise.all([vault.del(K.pending), vault.del(K.failed)]);
  emit(0);
}

/** When each student's parent was last called: from the school when online
 *  (and kept), else the kept answer; calls waiting on this phone count too. */
export async function lastCalls(ids: number[]): Promise<Record<string, string>> {
  const out: Record<string, string> = {};
  if (!ids.length) return out;
  const key = 'pc_last';
  let got: Record<string, { called_at: string }> = {};
  try {
    got = (await api.get<{ last: Record<string, { called_at: string }> }>('/staff/calls/last?ids=' + ids.join(','))).last;
    const old = (await vault.get<Record<string, { called_at: string }>>(key)) || {};
    await vault.set(key, { ...old, ...got });
  } catch {
    got = (await vault.get<Record<string, { called_at: string }>>(key)) || {};
  }
  ids.forEach((i) => { if (got[String(i)]) out[String(i)] = got[String(i)].called_at; });
  for (const c of await pending()) {
    const k = String(c.student_id);
    if (ids.includes(c.student_id) && (!out[k] || out[k] < c.called_at)) out[k] = c.called_at;
  }
  return out;
}
