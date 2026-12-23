// Where the student stopped in the novel, how far through each chapter they
// are, and their reading settings. The place is saved on the school's server
// (shared with the website, so reading carries on there) with a copy in the
// encrypted vault on this phone for reading with no data (gone at sign-out
// with everything else). Keyed by the book, so next year's novel starts fresh.
// Reading settings stay on this phone.
import { api } from '../api';
import { vault } from './vault';

export type Spot = { para: number; pct: number; at: number };
export type ReadPrefs = { size: number; theme: 'light' | 'sepia' | 'dark'; guide: boolean };
export type Reading = {
  book: string;
  last: ({ chapter: number } & Spot) | null;
  chapters: Record<string, Spot & { done?: boolean }>;
  prefs: ReadPrefs;
};

const KEY = 'novel_reading';
export const DEFAULT_PREFS: ReadPrefs = { size: 18, theme: 'light', guide: false };

export async function getReading(book: string): Promise<Reading> {
  const r = await vault.get<Reading>(KEY).catch(() => null);
  if (r && r.book === book) return { ...r, prefs: { ...DEFAULT_PREFS, ...(r.prefs || {}) } };
  return { book, last: null, chapters: {}, prefs: { ...(r?.prefs ? { ...DEFAULT_PREFS, ...r.prefs } : DEFAULT_PREFS) } };
}

/** Newer entry wins per chapter; a finished chapter stays finished. */
function mergeInto(r: Reading, server: any) {
  for (const [k, v] of Object.entries<any>(server?.chapters || {})) {
    const old = r.chapters[k];
    const done = !!(v.done || old?.done);
    if (!old || (v.at || 0) >= (old.at || 0)) r.chapters[k] = { para: v.para || 0, pct: v.pct || 0, at: v.at || 0, done };
    else if (done) old.done = true;
  }
  const sl = server?.last;
  if (sl && (!r.last || (sl.at || 0) >= (r.last.at || 0))) r.last = { chapter: sl.chapter, para: sl.para || 0, pct: sl.pct || 0, at: sl.at || 0 };
  return r;
}

/** Send what this phone has and take back the merged place (website reading
 *  included). Quietly keeps the phone's copy with no connection. */
export async function syncReading(book: string): Promise<Reading> {
  const r = await getReading(book);
  try {
    const res: any = await api.post('/study/novel/reading', { chapters: r.chapters, last: r.last });
    if (res?.book && res.book !== book) return r;
    mergeInto(r, res?.reading);
    await vault.set(KEY, r);
  } catch { /* offline: the phone's copy */ }
  return r;
}

let pushT: any = null;
/** Remember the spot in a chapter (and that it is the last place read). */
export async function saveSpot(book: string, chapter: number, para: number, pct: number) {
  const r = await getReading(book);
  const prev = r.chapters[String(chapter)];
  const done = !!prev?.done || pct >= 0.97;
  const at = Date.now();
  r.chapters[String(chapter)] = { para, pct: Math.max(0, Math.min(1, pct)), at, done };
  r.last = { chapter, para, pct, at };
  await vault.set(KEY, r);
  // up to the school a moment after they stop scrolling
  clearTimeout(pushT);
  pushT = setTimeout(() => {
    api.post('/study/novel/reading', { chapters: { [String(chapter)]: r.chapters[String(chapter)] }, last: r.last }).catch(() => {});
  }, 1500);
}

export async function savePrefs(book: string, prefs: ReadPrefs) {
  const r = await getReading(book);
  r.prefs = prefs;
  await vault.set(KEY, r);
}

/** Start a chapter again from the top (keeps it marked finished if it was). */
export async function restartChapter(book: string, chapter: number) {
  const r = await getReading(book);
  const prev = r.chapters[String(chapter)];
  r.chapters[String(chapter)] = { para: 0, pct: 0, at: Date.now(), done: !!prev?.done };
  if (r.last?.chapter === chapter) r.last = { chapter, para: 0, pct: 0, at: Date.now() };
  await vault.set(KEY, r);
  api.post('/study/novel/reading', { chapters: { [String(chapter)]: r.chapters[String(chapter)] }, last: r.last }).catch(() => {});
}
