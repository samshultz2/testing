// Highlights and notes on the novel. Saved to the school straight away; with
// no connection they wait in the encrypted vault (gone at sign-out with
// everything else) and go up the next time a chapter opens online.
import { api } from '../api';
import { vault } from './vault';

export type Mark = { id: number | string; chapter: number; view: string; quote: string; prefix: string; color: string; note: string };
type Op = { op: 'add'; tmp: string; data: any } | { op: 'edit'; id: number | string; data: any } | { op: 'del'; id: number | string };

const KEY = 'novel_marks_pending';
const pending = async () => (await vault.get<Op[]>(KEY).catch(() => null)) || [];
const keep = (ops: Op[]) => vault.set(KEY, ops).catch(() => {});

/** Send what waited offline. Quietly stops at the first failure. */
export async function flushMarks() {
  let ops = await pending();
  if (!ops.length) return;
  const real: Record<string, number> = {};
  while (ops.length) {
    const o = ops[0];
    try {
      if (o.op === 'add') {
        const r: any = await api.post('/study/novel/marks', o.data);
        real[o.tmp] = r.mark.id;
      } else {
        const id = real[String(o.id)] ?? o.id;
        if (typeof id === 'string') { ops.shift(); continue; }        // an offline add that never went up
        if (o.op === 'edit') await api.post('/study/novel/marks', { ...o.data, id });
        else await api.post(`/study/novel/marks/${id}/delete`, {});
      }
    } catch (e: any) {
      if (e?.code === 'offline') break;
      // refused (e.g. removed meanwhile): drop it
    }
    ops.shift();
    ops = ops.map((x) => (x.op !== 'add' && real[String(x.id)] ? { ...x, id: real[String(x.id)] } : x));
  }
  await keep(ops);
}

/** The marks to draw: the chapter's (as the school last sent them) with what
 *  is still waiting applied on top. */
export async function marksWithPending(chapter: number, marks: Mark[]): Promise<Mark[]> {
  let out = [...(marks || [])];
  for (const o of await pending()) {
    if (o.op === 'add' && (chapter < 0 || o.data.chapter === chapter)) out.push({ ...o.data, id: o.tmp });
    else if (o.op === 'edit') out = out.map((m) => (String(m.id) === String(o.id) ? { ...m, ...o.data } : m));
    else if (o.op === 'del') out = out.filter((m) => String(m.id) !== String(o.id));
  }
  return out;
}

/** Add a mark, or change one (data.id). Returns the mark, or an error. */
export async function saveMark(data: any): Promise<{ mark?: Mark; error?: string }> {
  try {
    const r: any = await api.post('/study/novel/marks', data);
    return { mark: r.mark };
  } catch (e: any) {
    if (e?.code !== 'offline') return { error: e?.message || 'Could not save.' };
  }
  const ops = await pending();
  if (data.id == null) {
    const tmp = 't' + Date.now() + Math.floor(Math.random() * 1000);
    ops.push({ op: 'add', tmp, data });
    await keep(ops);
    return { mark: { ...data, id: tmp, note: data.note || '' } };
  }
  const add = ops.find((o) => o.op === 'add' && o.tmp === String(data.id)) as any;
  if (add) add.data = { ...add.data, color: data.color, note: data.note };
  else ops.push({ op: 'edit', id: data.id, data: { color: data.color, note: data.note } });
  await keep(ops);
  return { mark: { ...(add ? add.data : {}), ...data } };
}

export async function removeMark(id: number | string): Promise<boolean> {
  if (typeof id === 'number' || /^\d+$/.test(String(id))) {
    try { await api.post(`/study/novel/marks/${id}/delete`, {}); return true; } catch (e: any) {
      if (e?.code !== 'offline') return false;
    }
  }
  let ops = await pending();
  if (ops.some((o) => o.op === 'add' && o.tmp === String(id))) ops = ops.filter((o) => !(o.op === 'add' && o.tmp === String(id)) && !(o.op !== 'add' && String(o.id) === String(id)));
  else ops.push({ op: 'del', id });
  await keep(ops);
  return true;
}
