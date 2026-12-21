// The library desk with no connection. The phone keeps the branch's
// catalogue (titles, barcodes, free copies), the books that are out and the
// borrowers, so books can be lent and taken back offline. Each lend or
// return is saved here with its time and sent when the internet is back;
// the school applies the website's rules and works out fines from the day
// the book really came back.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError } from '../api';
import { vault } from './vault';
import type { Note } from './attendance';

export type LBook = { id: number; title: string; author: string; isbn: string; barcode: string; total: number; free: number; ref: boolean; withdrawn: boolean };
export type LLoan = { id: number | null; key: string | null; book_id: number; type: 'student' | 'staff'; who: number; out: string; due: string | null; waiting?: boolean };
export type LPerson = { id: number; name: string; ref: string };
export type LibPack = { books: LBook[]; loans: LLoan[]; students: LPerson[]; staff: LPerson[];
  settings: { loan_days: number; fine_per_day: number }; can_issue: boolean; can_return: boolean;
  server_time: number; user_id: number; fetched_at: number };
export type LibAction =
  | { kind: 'issue'; key: string; book_id: number; type: 'student' | 'staff'; who: number; due: string; at: number }
  | { kind: 'return'; loan_id?: number; key?: string; waive?: boolean; at: number };
export type LibStatus = { ready: boolean; books: number; pending: number; syncing: boolean; last_ok: number; error: string; notes: Note[] };

const K = { pack: 'lib_pack', pending: 'lib_pending', sync: 'lib_sync' };
let userId = 0;
let status: LibStatus = { ready: false, books: 0, pending: 0, syncing: false, last_ok: 0, error: '', notes: [] };
const listeners = new Set<(s: LibStatus) => void>();
const emit = (p: Partial<LibStatus>) => { status = { ...status, ...p }; listeners.forEach((f) => f(status)); };
export function onLibStatus(f: (s: LibStatus) => void) { listeners.add(f); f(status); return () => { listeners.delete(f); }; }
export const libStatus = () => status;
type Sync = { last_ok: number; notes: Note[] };

async function pending() { return (await vault.get<LibAction[]>(K.pending)) || []; }
async function syncDoc(): Promise<Sync> { return (await vault.get<Sync>(K.sync)) || { last_ok: 0, notes: [] }; }
const ymd = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
export const addDays = (iso: string, n: number) => { const d = new Date(iso + 'T12:00:00'); d.setDate(d.getDate() + n); return ymd(d); };
export const todayIso = () => ymd(new Date());

/** The pack as it stands on this phone: the school's copy with the lends and
 * returns still waiting applied on top. */
export async function deskView(): Promise<LibPack | null> {
  const pack = await vault.get<LibPack>(K.pack);
  if (!pack || pack.user_id !== userId) return null;
  const books = new Map(pack.books.map((b) => [b.id, { ...b }]));
  let loans = pack.loans.map((l) => ({ ...l }));
  for (const a of await pending()) {
    if (a.kind === 'issue') {
      const b = books.get(a.book_id); if (b) b.free -= 1;
      loans.push({ id: null, key: a.key, book_id: a.book_id, type: a.type, who: a.who, out: ymd(new Date(a.at)), due: a.due, waiting: true });
    } else {
      const l = loans.find((x) => (a.loan_id && x.id === a.loan_id) || (a.key && x.key === a.key));
      if (l) { loans = loans.filter((x) => x !== l); const b = books.get(l.book_id); if (b) b.free = Math.min(b.total, b.free + 1); }
    }
  }
  return { ...pack, books: [...books.values()], loans };
}

const newKey = () => `${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;

export async function lendLocal(book_id: number, type: 'student' | 'staff', who: number, due: string) {
  const v = await deskView();
  if (!v) throw new Error('The library is not kept on this phone yet. Connect to the internet once to download it.');
  const b = v.books.find((x) => x.id === book_id);
  if (!b) throw new Error('That book is not in the catalogue.');
  if (b.ref) throw new Error(`"${b.title}" is reference-only and cannot be borrowed.`);
  if (b.withdrawn) throw new Error(`"${b.title}" has been withdrawn.`);
  if (b.free <= 0) throw new Error(`No copy of "${b.title}" is free.`);
  const acts = [...(await pending()), { kind: 'issue' as const, key: newKey(), book_id, type, who, due, at: Date.now() }];
  await vault.set(K.pending, acts); emit({ pending: acts.length });
  syncLibrary();
}

export async function returnLocal(l: LLoan, waive: boolean) {
  const acts = await pending();
  // Lent and returned before either reached the school: nothing to send.
  if (!l.id && l.key && acts.some((a) => a.kind === 'issue' && a.key === l.key)) {
    const left = acts.filter((a) => !(a.kind === 'issue' && a.key === l.key));
    await vault.set(K.pending, left); emit({ pending: left.length });
    return;
  }
  const next = [...acts, { kind: 'return' as const, ...(l.id ? { loan_id: l.id } : { key: l.key! }), waive, at: Date.now() }];
  await vault.set(K.pending, next); emit({ pending: next.length });
  syncLibrary();
}

export function fineFor(l: LLoan, perDay: number, on = todayIso()) {
  if (!l.due || on <= l.due) return { days: 0, fine: 0 };
  const days = Math.round((new Date(on + 'T12:00:00').getTime() - new Date(l.due + 'T12:00:00').getTime()) / 86400000);
  return { days, fine: Math.round(days * perDay * 100) / 100 };
}

let busy: Promise<boolean> | null = null;
let retryTimer: ReturnType<typeof setTimeout> | null = null;
let retryDelay = 30_000;

export function syncLibrary(opts: { full?: boolean } = {}): Promise<boolean> {
  if (busy) return busy;
  busy = (async () => {
    if (!userId) return false;
    emit({ syncing: true, error: '' });
    try {
      const acts = await pending();
      const notes: Note[] = [];
      if (acts.length) {
        const r = await api.post('/staff/offline/library/sync', { sent_at: Date.now(), actions: acts });
        const done = new Set<string>([
          ...[...r.applied, ...r.kept, ...r.rejected].map((x: any) => (x.kind === 'issue' ? `i|${x.key}` : `r|${x.ref}`)),
        ]);
        const left = (await pending()).filter((a) => !done.has(a.kind === 'issue' ? `i|${a.key}` : `r|${a.loan_id || a.key}`));
        await vault.set(K.pending, left);
        for (const x of r.rejected) notes.push({ tone: 'error', at: Date.now(), text: `${x.kind === 'issue' ? 'Lend' : 'Return'} not recorded: ${x.reason}` });
        for (const x of r.applied) if (x.fine) notes.push({ tone: 'warn', at: Date.now(), text: `A late book came back: fine ₦${Number(x.fine).toLocaleString()}.` });
      }
      const s = await syncDoc();
      if (acts.length || opts.full || !s.last_ok || Date.now() - s.last_ok > 10 * 60_000) {
        const pack = await api.get('/staff/offline/library');
        await vault.set(K.pack, { ...pack, user_id: userId, fetched_at: Date.now() });
        emit({ books: pack.books.length });
      }
      const all = [...notes, ...s.notes].slice(0, 20);
      await vault.set(K.sync, { last_ok: Date.now(), notes: all });
      emit({ ready: true, pending: (await pending()).length, last_ok: Date.now(), notes: all });
      retryDelay = 30_000;
      return true;
    } catch (e) {
      const offline = e instanceof ApiError && e.code === 'offline';
      emit({ error: offline ? 'offline' : (e as any)?.message || 'Could not sync.' });
      if ((await pending()).length) {
        if (retryTimer) clearTimeout(retryTimer);
        retryTimer = setTimeout(() => { retryTimer = null; syncLibrary(); }, retryDelay);
        retryDelay = Math.min(retryDelay * 2, 5 * 60_000);
      }
      return false;
    } finally { emit({ syncing: false }); }
  })().finally(() => { busy = null; });
  return busy;
}

export async function clearLibNotes() { const s = await syncDoc(); await vault.set(K.sync, { ...s, notes: [] }); emit({ notes: [] }); }

export async function wipeLibrary() {
  await Promise.all([vault.del(K.pack), vault.del(K.pending), vault.del(K.sync)]);
  emit({ ready: false, books: 0, pending: 0, last_ok: 0, notes: [] });
}

export function startLibrarySync(uid: number) {
  userId = uid;
  (async () => {
    const pack = await vault.get<LibPack>(K.pack);
    if (pack && pack.user_id !== uid) await wipeLibrary();
    const [p, s] = await Promise.all([pending(), syncDoc()]);
    emit({ ready: !!pack && pack.user_id === uid, books: pack && pack.user_id === uid ? pack.books.length : 0, pending: p.length, last_ok: s.last_ok, notes: s.notes });
    syncLibrary();
  })();
  const a = AppState.addEventListener('change', (st) => { if (st === 'active') syncLibrary(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) syncLibrary(); }); } catch { n = null; }
  const t = setInterval(() => syncLibrary(), 5 * 60 * 1000);
  return () => { a.remove(); n?.remove(); clearInterval(t); if (retryTimer) clearTimeout(retryTimer); retryTimer = null; userId = 0; };
}
