// Practice papers saved to sit with no data. Kept in the encrypted vault
// (wiped at sign-out): the paper as the school drew it (pictures kept as
// data: links), the answers as they are given, and a finished paper waiting
// to be sent. Its clock starts when the student opens it.
import * as FileSystem from 'expo-file-system';
import { Platform } from 'react-native';
import { api, getBaseUrl, getToken } from '../api';
import { vault } from './vault';

const LIST = 'paper_off_list';
export type OffPaper = {
  id: number; look: any; minutes: number; savedAt: number; payload: any;
  startedAt?: number; answers?: Record<string, string>; flags?: Record<string, boolean>;
  first?: Record<string, string>; times?: Record<string, number>; done?: boolean; usedSeconds?: number;
};

async function ids(): Promise<number[]> { return (await vault.get<number[]>(LIST)) || []; }
async function setIds(v: number[]) { await vault.set(LIST, v); }
const key = (id: number) => `paper_off_${id}`;

export async function listOffline(): Promise<OffPaper[]> {
  const out: OffPaper[] = [];
  for (const id of await ids()) { const p = await vault.get<OffPaper>(key(id)); if (p) out.push(p); }
  return out;
}
export async function getOffline(id: number) { return vault.get<OffPaper>(key(id)); }
export async function putOffline(p: OffPaper) {
  await vault.set(key(p.id), p);
  const l = await ids();
  if (!l.includes(p.id)) await setIds([...l, p.id]);
}
export async function dropOffline(id: number) {
  await vault.del(key(id));
  await setIds((await ids()).filter((x) => x !== id));
}

/** A picture as a data: link (the school's own pictures carry the sign-in token). */
async function inline(url: string): Promise<string> {
  if (!url || !/^https?:\/\//.test(url) || Platform.OS === 'web') return url;
  const tmp = (FileSystem.cacheDirectory || '') + 'offpaper_' + Math.random().toString(36).slice(2) + '.bin';
  const base = getBaseUrl();
  try {
    const r = await FileSystem.downloadAsync(url, tmp, base && url.startsWith(base + '/') ? { headers: { Authorization: 'Bearer ' + getToken() } } : {});
    const type = (r.headers['Content-Type'] || r.headers['content-type'] || 'image/png').split(';')[0];
    if (r.status !== 200 || !type.startsWith('image/')) return url;
    return `data:${type};base64,` + (await FileSystem.readAsStringAsync(tmp, { encoding: FileSystem.EncodingType.Base64 }));
  } catch { return url; } finally { FileSystem.deleteAsync(tmp, { idempotent: true }).catch(() => {}); }
}
async function inlineHtml(html: string) {
  const urls = Array.from(new Set((html || '').match(/<img[^>]+src="(https?:[^"]+)"/g)?.map((m) => m.replace(/.*src="/, '').replace(/"$/, '')) || []));
  let out = html;
  for (const u of urls) { const d = await inline(u); if (d !== u) out = out.split(u).join(d); }
  return out;
}

/** Ask the school to draw a paper for the phone, fetch it and keep it. */
export async function downloadPaper(subjectIds: number[], kind: string) {
  const r: any = await api.post('/study/papers', { subject_ids: subjectIds, kind: kind || undefined, offline: true });
  return keepPaper(r.id);
}
export async function keepPaper(id: number) {
  const p: any = await api.get(`/study/papers/${id}`);
  for (const s of p.subjects || []) for (const g of s.groups || []) {
    if (g.passage) { g.passage.image = await inline(g.passage.image); g.passage.html = await inlineHtml(g.passage.html); }
    for (const q of g.questions || []) {
      q.image = await inline(q.image); q.html = await inlineHtml(q.html);
      q.options = await Promise.all((q.options || []).map(async ([L, h]: [string, string]) => [L, await inlineHtml(h)]));
    }
  }
  const off: OffPaper = { id, look: p.look, minutes: p.minutes || Math.round((p.remaining || 0) / 60), savedAt: Date.now(), payload: p };
  await putOffline(off);
  return off;
}

/** Seconds left on a paper being sat offline (its clock started when first opened). */
export function offlineLeft(p: OffPaper, now = Date.now()) {
  if (!p.startedAt) return p.minutes * 60;
  return Math.max(0, Math.round(p.minutes * 60 - (now - p.startedAt) / 1000));
}

/** Send a finished paper. True when the school has marked it. */
export async function sendPaper(p: OffPaper): Promise<boolean> {
  try {
    await api.post(`/study/papers/${p.id}/submit`, { answers: p.answers || {}, times: p.times || {}, flags: p.flags || {},
      first: p.first || {}, seconds_used: p.usedSeconds ?? (p.startedAt ? Math.round((Date.now() - p.startedAt) / 1000) : 0) });
    await dropOffline(p.id);
    return true;
  } catch (e: any) {
    if (e?.code === 'none') { await dropOffline(p.id); }     // gone from the school: nothing to send
    return false;
  }
}

/** Send every finished paper waiting on the phone (when back online). */
export async function sendWaiting(): Promise<number> {
  let n = 0;
  for (const p of await listOffline()) if (p.done && (await sendPaper(p))) n++;
  return n;
}
