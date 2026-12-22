// This term's results (each class's ranked totals, subject by subject) kept on
// the phone to read with no connection: the classes this person may see (a
// form teacher their own class, admins every class). Read-only. A class that
// hasn't changed costs a few bytes to check.
import { AppState } from 'react-native';
import { api } from '../api';
import { vault } from './vault';

export type ResRow = { id: number; student_id: string; name: string; gender: string; position: number; total: number;
  average: number; passed: number; failed: number; scores: Record<string, [number, string]> };
export type ResClass = { id: number; name: string; v: string; term: { id: number; name: string }; pass_mark: number;
  subjects: { id: number; name: string }[]; rows: ResRow[]; kept_at?: number };
export type ResMeta = { term: { id: number; name: string } | null; classes: { id: number; name: string }[]; at: number };

const K = { meta: 'rs_meta', cls: (id: number) => `rs_c${id}` };
let userId = 0;
let last = 0;
let running: Promise<void> | null = null;

export const resultsMeta = () => vault.get<ResMeta>(K.meta);
export const resultsClass = (id: number) => vault.get<ResClass>(K.cls(id));
/** Where a student stands in the kept results (for their report offline). */
export async function resultsForStudent(studentId: number) {
  const m = await resultsMeta();
  for (const c of m?.classes || []) {
    const d = await resultsClass(c.id);
    const r = d?.rows.find((x) => x.id === studentId);
    if (d && r) return { cls: d, row: r };
  }
  return null;
}

async function pull() {
  const m: any = await api.get('/staff/offline/results');
  const old = await resultsMeta();
  if (old && old.term?.id !== m.term?.id) for (const c of old.classes) await vault.del(K.cls(c.id));
  const ids = new Set((m.classes || []).map((c: any) => c.id));
  for (const c of old?.classes || []) if (!ids.has(c.id)) await vault.del(K.cls(c.id));
  await vault.set(K.meta, { term: m.term, classes: m.classes || [], at: Date.now() });
  for (const c of m.classes || []) {
    const have = await resultsClass(c.id);
    try {
      const d: any = await api.get(`/staff/offline/results/${c.id}` + (have?.v ? `?v=${have.v}` : ''));
      if (d.same && have) { await vault.set(K.cls(c.id), { ...have, kept_at: Date.now() }); continue; }
      await vault.set(K.cls(c.id), { ...d, kept_at: Date.now() });
    } catch (e: any) { if (e?.status === 403) await vault.del(K.cls(c.id)); else throw e; }
  }
}

export function syncResults(force = false) {
  if (!userId || running) return running || Promise.resolve();
  if (!force && Date.now() - last < 3 * 3600 * 1000) return Promise.resolve();
  running = pull().then(() => { last = Date.now(); }).catch(() => {}).finally(() => { running = null; });
  return running;
}

export function startResultsSync(uid: number) {
  userId = uid; last = 0;
  const t0 = setTimeout(() => syncResults(), 15000);
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') syncResults(); });
  return () => { clearTimeout(t0); a.remove(); userId = 0; };
}

export async function wipeResults() {
  const m = await resultsMeta();
  for (const c of m?.classes || []) await vault.del(K.cls(c.id));
  await vault.del(K.meta);
}
