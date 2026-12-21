// Clocking in and out with no connection. The tap is saved on the phone with
// the phone's time and sent when the internet is back; the school records it
// at the time of the tap (the gap between the phone's clock and the school's
// is worked out when it is sent), so lateness is fair. The last "today" card
// from the school is kept too, so Home still knows the resumption time.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError } from '../api';
import { vault } from './vault';
import { getMeta, localToday, type Note } from './attendance';
import { dayInfo } from './attMath';

export type ClockEvent = { kind: 'in' | 'out'; at: number };
export type ClockStatus = { pending: number; syncing: boolean; notes: Note[] };
type TodayDoc = { data: any; user_id: number; fetched_at: number };

const K = { today: 'ck_today', pending: 'ck_pending', notes: 'ck_notes' };
let userId = 0;
let status: ClockStatus = { pending: 0, syncing: false, notes: [] };
const listeners = new Set<(s: ClockStatus) => void>();
const emit = (p: Partial<ClockStatus>) => { status = { ...status, ...p }; listeners.forEach((f) => f(status)); };
export function onClockStatus(f: (s: ClockStatus) => void) { listeners.add(f); f(status); return () => { listeners.delete(f); }; }
export const clockStatus = () => status;

async function pending() { return (await vault.get<ClockEvent[]>(K.pending)) || []; }
const hhmm = (ms: number) => { const d = new Date(ms); return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`; };
const dayOf = (ms: number) => { const d = new Date(ms); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const minsOf = (s?: string | null) => { if (!s) return null; const [h, m] = s.split(':').map(Number); return h * 60 + m; };

/** Today's clock card: from the school when it can be reached (and kept for
 * later), otherwise worked out on the phone from the last copy and any taps
 * still waiting. Taps waiting to be sent are always shown. */
export async function loadClock(): Promise<any> {
  try {
    const d = await api.get('/staff/me/today');
    if (userId) await vault.set(K.today, { data: d, user_id: userId, fetched_at: Date.now() } as TodayDoc);
    return withPending(d, true);
  } catch (e) {
    if (!(e instanceof ApiError) || e.code !== 'offline') return null;
    const doc = await vault.get<TodayDoc>(K.today);
    if (!doc || doc.user_id !== userId || !doc.data?.can_clock) return null;
    const today = localToday();
    let d = { ...doc.data, now: hhmm(Date.now()), offline: true };
    if (d.date !== today) {
      // A new day since the school was last reached: start it fresh, using the
      // register pack's term weeks and holidays when this phone has them.
      const meta = await getMeta().catch(() => null);
      const info = meta ? dayInfo(meta, today) : null;
      const wd = (new Date().getDay() + 6) % 7;
      const school_day = info ? info.school_day && !!info.week_id : wd < 5;
      d = { ...d, date: today, today: null, clock_action: 'in', school_day,
        reason: school_day ? null : wd >= 5 ? 'Weekend' : info?.holiday?.reason || 'Holiday' };
    }
    return withPending(d, false);
  }
}

async function withPending(d: any, online: boolean) {
  if (!d?.can_clock) return d;
  const evs = (await pending()).filter((e) => dayOf(e.at) === d.date);
  if (!evs.length) return d;
  const t = { ...(d.today || { status: 'Present', minutes_late: 0 }) };
  for (const e of evs) {
    if (e.kind === 'in' && !t.clock_in) {
      t.clock_in = hhmm(e.at);
      const late = (minsOf(t.clock_in) ?? 0) - (minsOf(d.late_time) ?? 99999);
      t.status = late > 0 ? 'Late' : 'Present'; t.minutes_late = Math.max(0, late);
    }
    if (e.kind === 'out' && t.clock_in && !t.clock_out) t.clock_out = hhmm(e.at);
  }
  return { ...d, today: t, waiting: true, offline: !online || d.offline,
    clock_action: !t.clock_in ? 'in' : !t.clock_out ? 'out' : 'done' };
}

/** Save a tap on the phone. Returns the time shown to the person. */
export async function clockLocal(kind: 'in' | 'out') {
  const at = Date.now();
  const evs = [...(await pending()), { kind, at }];
  await vault.set(K.pending, evs);
  emit({ pending: evs.length });
  return hhmm(at);
}

let busy: Promise<boolean> | null = null;
let retryTimer: ReturnType<typeof setTimeout> | null = null;
let retryDelay = 30_000;

export function syncClock(): Promise<boolean> {
  if (busy) return busy;
  busy = (async () => {
    const evs = await pending();
    if (!evs.length || !userId) return true;
    emit({ syncing: true });
    try {
      const r = await api.post('/staff/offline/clock/sync', { sent_at: Date.now(), events: evs });
      const done = new Set([...r.applied, ...r.kept, ...r.rejected].map((x: any) => `${x.kind}|${x.at}`));
      const left = (await pending()).filter((e) => !done.has(`${e.kind}|${e.at}`));
      await vault.set(K.pending, left);
      const notes: Note[] = [
        ...r.rejected.map((x: any) => ({ tone: 'error' as const, at: Date.now(),
          text: `Clock-${x.kind === 'out' ? 'out' : 'in'} at ${hhmm(Number(x.at))} on ${dayOf(Number(x.at))} not recorded: ${x.reason}` })),
        ...r.kept.map((x: any) => ({ tone: 'warn' as const, at: Date.now(), text: `${x.reason} (${x.date})` })),
      ];
      const all = [...notes, ...((await vault.get<Note[]>(K.notes)) || [])].slice(0, 20);
      await vault.set(K.notes, all);
      emit({ pending: left.length, notes: all });
      retryDelay = 30_000;
      return true;
    } catch (e) {
      if (e instanceof ApiError && e.status === 403) {   // no longer allowed to clock in: the taps can't be sent
        await vault.set(K.pending, []);
        emit({ pending: 0, notes: [{ tone: 'error', at: Date.now(), text: `Clock taps not recorded: ${e.message}` }, ...status.notes] });
        return false;
      }
      if (retryTimer) clearTimeout(retryTimer);
      retryTimer = setTimeout(() => { retryTimer = null; syncClock(); }, retryDelay);
      retryDelay = Math.min(retryDelay * 2, 5 * 60_000);
      return false;
    } finally { emit({ syncing: false }); }
  })().finally(() => { busy = null; });
  return busy;
}

export async function clearClockNotes() { await vault.set(K.notes, []); emit({ notes: [] }); }

export function startClockSync(uid: number) {
  userId = uid;
  (async () => {
    const doc = await vault.get<TodayDoc>(K.today);
    if (doc && doc.user_id !== uid) { await vault.del(K.today); await vault.del(K.pending); await vault.del(K.notes); }
    emit({ pending: (await pending()).length, notes: (await vault.get<Note[]>(K.notes)) || [] });
    syncClock();
  })();
  const a = AppState.addEventListener('change', (st) => { if (st === 'active') syncClock(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) syncClock(); }); } catch { n = null; }
  return () => { a.remove(); n?.remove(); if (retryTimer) clearTimeout(retryTimer); retryTimer = null; userId = 0; };
}

export async function wipeClock() {
  await Promise.all([vault.del(K.today), vault.del(K.pending), vault.del(K.notes)]);
  emit({ pending: 0, notes: [] });
}
