// Score sheets that work with no connection. The phone keeps the sheets a
// teacher fills in (one class, one subject: students, columns and maximums,
// and the scores already saved). Typed scores are saved here first and sent
// whenever the internet is there. The school applies the website's rules
// (maximums, published terms, enter-only teachers) and, where someone else
// changed the same score more recently, keeps theirs and says so.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError } from '../api';
import { vault } from './vault';
import type { Note } from './attendance';

export type Column = { id: number; name: string; max: number };
export type SheetInfo = { key: string; assignment_id: number; class_subject_id: number; class_name: string; subject: string;
  columns: Column[]; may_edit: boolean; mine?: boolean };
export type ScoreMeta = { term: { id: number; name: string } | null; locked: boolean; sheets: SheetInfo[];
  server_time: number; user_id: number; fetched_at: number };
/** scores[student_id][assessment_type_id] = [score or null (cleared), edited ms] */
export type SheetDoc = { key: string; assignment_id: number; class_subject_id: number; term_id: number;
  students: { id: number; student_id: string; name: string; gender: string }[];
  scores: Record<string, Record<string, [number | null, number]>>; server_time: number };
export type ScoreChange = { assignment_id: number; class_subject_id: number; assessment_type_id: number; student_id: number;
  score: number | null; at: number };
export type ScoreStatus = { ready: boolean; sheets: number; pending: number; syncing: boolean; last_ok: number; error: string; notes: Note[] };

let userId = 0;
let status: ScoreStatus = { ready: false, sheets: 0, pending: 0, syncing: false, last_ok: 0, error: '', notes: [] };
const listeners = new Set<(s: ScoreStatus) => void>();
const emit = (p: Partial<ScoreStatus>) => { status = { ...status, ...p }; listeners.forEach((f) => f(status)); };
export function onScoreStatus(f: (s: ScoreStatus) => void) { listeners.add(f); f(status); return () => { listeners.delete(f); }; }
export const scoreStatus = () => status;

const K = { meta: 'sc_meta', pending: 'sc_pending', sync: 'sc_sync', keep: 'sc_keep', dropped: 'sc_dropped', sheet: (k: string) => `sc_sheet_${k}` };
export const sheetKey = (aid: number | string, csid: number | string) => `${aid}-${csid}`;
const ckey = (c: ScoreChange) => `${c.assignment_id}|${c.class_subject_id}|${c.assessment_type_id}|${c.student_id}`;
type Sync = { last_ok: number; notes: Note[] };

export async function getScoreMeta() { return vault.get<ScoreMeta>(K.meta); }
export async function getSheet(k: string) { return vault.get<SheetDoc>(K.sheet(k)); }
async function pending() { return (await vault.get<ScoreChange[]>(K.pending)) || []; }
async function syncDoc(): Promise<Sync> { return (await vault.get<Sync>(K.sync)) || { last_ok: 0, notes: [] }; }
export async function keptSheets(): Promise<string[] | null> { return vault.get<string[]>(K.keep); }

export async function initScores(uid: number) {
  userId = uid;
  const meta = await getScoreMeta();
  if (meta && meta.user_id !== uid) { await wipeScores(); return; }
  const [p, s] = await Promise.all([pending(), syncDoc()]);
  emit({ ready: !!meta, sheets: meta ? (await offlineKeys(meta)).length : 0, pending: p.length, last_ok: s.last_ok, notes: s.notes });
}

/** Sheets kept on the phone: every sheet this person may fill in (the school
 *  sends only those), unless they turned one off. A sheet that hasn't changed
 *  costs a few bytes to check, so many sheets stay light. */
export async function offlineKeys(meta: ScoreMeta) {
  const dropped = (await vault.get<string[]>(K.dropped)) || [];
  return meta.sheets.map((x) => x.key).filter((k) => !dropped.includes(k));
}

export async function setSheetKept(k: string, on: boolean) {
  const meta = await getScoreMeta();
  const cur = (await keptSheets()) || (meta ? await offlineKeys(meta) : []);
  const next = on ? [...new Set([...cur, k])] : cur.filter((x) => x !== k);
  await vault.set(K.keep, next);
  const dropped = (await vault.get<string[]>(K.dropped)) || [];
  await vault.set(K.dropped, on ? dropped.filter((x) => x !== k) : [...new Set([...dropped, k])]);
  if (!on && !(await pending()).some((c) => sheetKey(c.assignment_id, c.class_subject_id) === k)) await vault.del(K.sheet(k));
  if (on) await syncScores({ full: true }); else emit({ sheets: next.length });
}

/** Save one column of a sheet on the phone. Returns how many scores changed. */
export async function saveScoresLocal(k: string, atid: number, entries: { student_id: number; score: number | null }[]) {
  const [meta, doc] = await Promise.all([getScoreMeta(), getSheet(k)]);
  const info = meta?.sheets.find((x) => x.key === k);
  if (!doc || !info) throw new Error('This score sheet is not kept on the phone.');
  if (meta!.locked) throw new Error('Results for this term are published. Ask an admin to unlock them.');
  const col = info.columns.find((c) => c.id === atid);
  if (!col) throw new Error("This subject doesn't use that column.");
  const at = Date.now();
  const scores = { ...doc.scores };
  const byKey = new Map((await pending()).map((c) => [ckey(c), c]));
  let n = 0;
  for (const e of entries) {
    const was = scores[String(e.student_id)]?.[String(atid)];
    const old = was ? was[0] : null;
    if (old === e.score) continue;
    if (e.score !== null && (e.score < 0 || e.score > col.max)) throw new Error(`Scores must be between 0 and ${col.max}.`);
    if (old !== null && !info.may_edit) throw new Error("You can enter new scores but not change saved ones.");
    scores[String(e.student_id)] = { ...(scores[String(e.student_id)] || {}), [String(atid)]: [e.score, at] };
    const c: ScoreChange = { assignment_id: info.assignment_id, class_subject_id: info.class_subject_id, assessment_type_id: atid,
      student_id: e.student_id, score: e.score, at };
    byKey.set(ckey(c), c); n++;
  }
  if (!n) return 0;
  const next = [...byKey.values()];
  await vault.set(K.sheet(k), { ...doc, scores });
  await vault.set(K.pending, next);
  emit({ pending: next.length });
  syncScores().catch(() => {});
  return n;
}

const offlineErr = (e: any) => (e instanceof ApiError ? e.code === 'offline' : true);
let running: Promise<boolean> | null = null;

let lastPull = 0;
const PULL_EVERY = 10 * 60 * 1000;   // sheets are fetched whole, so not on every tick

/** Send waiting scores, then refresh the kept sheets (always when asked or
 *  when something was sent; otherwise at most every 10 minutes). */
/** ``sendOnly``: in the background with the app closed, only send what waits. */
export function syncScores(opts: { full?: boolean; sendOnly?: boolean } = {}): Promise<boolean> {
  if (!userId) return Promise.resolve(false);
  if (running) return running;
  running = (async () => {
    emit({ syncing: true, error: '' });
    try {
      const sent = await push();
      if (!opts.sendOnly && (opts.full || sent || Date.now() - lastPull > PULL_EVERY)) { await pull(); lastPull = Date.now(); }
      const s = await syncDoc();
      s.last_ok = Date.now();
      await vault.set(K.sync, s);
      emit({ last_ok: s.last_ok, error: '' });
      return true;
    } catch (e: any) {
      if (e instanceof ApiError && e.status === 403) { emit({ error: '' }); return false; }   // doesn't enter scores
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

let retryTimer: ReturnType<typeof setTimeout> | null = null;
let retryDelay = 30000;
function retrySoon() {
  if (retryTimer || !userId) return;
  retryTimer = setTimeout(() => { retryTimer = null; syncScores().then((ok) => { if (ok) retryDelay = 30000; }); }, retryDelay);
  retryDelay = Math.min(retryDelay * 2, 5 * 60 * 1000);
}

async function push(): Promise<boolean> {
  const sent = await pending();
  if (!sent.length) return false;
  const r: any = await api.post('/staff/offline/scores/sync', { sent_at: Date.now(), changes: sent });
  const gone = new Set(sent.map((c) => ckey(c) + '@' + c.at));
  const left = (await pending()).filter((c) => !gone.has(ckey(c) + '@' + c.at));
  await vault.set(K.pending, left);
  emit({ pending: left.length });
  // The sheets are fetched whole after this, so the phone shows what the
  // school kept; here we only explain what happened.
  const meta = await getScoreMeta();
  const label = (aid: number, csid: number) => {
    const x = meta?.sheets.find((s) => s.assignment_id === aid && s.class_subject_id === csid);
    return x ? `${x.subject} (${x.class_name})` : 'A subject';
  };
  const notes: Note[] = [];
  const kept: any[] = r.kept || [];
  const groups = new Map<string, any[]>();
  kept.forEach((k) => { const g = `${k.assignment_id}-${k.class_subject_id}`; groups.set(g, [...(groups.get(g) || []), k]); });
  groups.forEach((list) => {
    const by = [...new Set(list.map((k) => k.by).filter(Boolean))].join(', ');
    notes.push({ tone: 'warn', at: Date.now(), text: `${label(list[0].assignment_id, list[0].class_subject_id)}: ${list.length} score${list.length === 1 ? ' was' : 's were'} `
      + `changed more recently${by ? ' by ' + by : ''}, so the newer score${list.length === 1 ? ' was' : 's were'} kept.` });
  });
  const rej: any[] = r.rejected || [];
  if (rej.length) {
    const why = [...new Set(rej.map((x) => x.reason))].join(' ');
    notes.push({ tone: 'error', at: Date.now(), text: `${rej.length} score${rej.length === 1 ? ' was' : 's were'} not saved by the school: ${why}` });
  }
  if (notes.length) {
    const s = await syncDoc();
    s.notes = [...notes, ...s.notes].slice(0, 8);
    await vault.set(K.sync, s);
    emit({ notes: s.notes });
  }
  return true;
}

async function pull() {
  const m: any = await api.get('/staff/offline/scores');
  const old = await getScoreMeta();
  const meta: ScoreMeta = { ...m, user_id: userId, fetched_at: Date.now() };
  if (old && old.term?.id !== m.term?.id) for (const x of old.sheets) await vault.del(K.sheet(x.key));
  await vault.set(K.meta, meta);
  if (!m.term) { emit({ ready: true, sheets: 0 }); return; }
  const keys = await offlineKeys(meta);
  const queued = await pending();
  const waiting = new Map(queued.map((c) => [ckey(c), c]));
  for (const k of keys) {
    const info = meta.sheets.find((x) => x.key === k)!;
    const have: any = await getSheet(k);
    const d: any = await api.get(`/staff/offline/scores/sheet/${info.assignment_id}/${info.class_subject_id}` + (have?.v ? `?v=${have.v}` : ''));
    if (d.same && have) continue;                     // unchanged since our copy (our unsent scores are already on it)
    const scores: SheetDoc['scores'] = d.scores;
    // unsent scores stay on top of the fresh copy
    waiting.forEach((c) => {
      if (c.assignment_id !== info.assignment_id || c.class_subject_id !== info.class_subject_id) return;
      scores[String(c.student_id)] = { ...(scores[String(c.student_id)] || {}), [String(c.assessment_type_id)]: [c.score, c.at] };
    });
    await vault.set(K.sheet(k), { ...d, scores });
  }
  const waitingSheets = new Set(queued.map((c) => sheetKey(c.assignment_id, c.class_subject_id)));
  for (const x of old?.sheets || []) if (!keys.includes(x.key) && !waitingSheets.has(x.key)) await vault.del(K.sheet(x.key));
  emit({ ready: true, sheets: keys.length });
}

export async function clearScoreNotes() {
  const s = await syncDoc(); s.notes = []; await vault.set(K.sync, s); emit({ notes: [] });
}

export async function wipeScores() {
  const meta = await getScoreMeta();
  for (const x of meta?.sheets || []) await vault.del(K.sheet(x.key));
  await Promise.all([vault.del(K.meta), vault.del(K.pending), vault.del(K.sync), vault.del(K.keep), vault.del(K.dropped)]);
  emit({ ready: false, sheets: 0, pending: 0, last_ok: 0, notes: [], error: '' });
}

export function startScoreSync(uid: number) {
  lastPull = 0;
  initScores(uid).then(() => syncScores({ full: true }));
  const a = AppState.addEventListener('change', (st) => { if (st === 'active') syncScores(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) syncScores(); }); } catch { n = null; }
  const t = setInterval(() => syncScores(), 5 * 60 * 1000);
  return () => { a.remove(); n?.remove(); clearInterval(t); if (retryTimer) clearTimeout(retryTimer); retryTimer = null; userId = 0; };
}
