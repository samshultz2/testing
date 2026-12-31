// Where the student stopped in the novel, how far through each chapter they
// are, their bookmarks, saved words, reading time (daily goal and streak) and
// their reading settings. Saved on the school's server (shared with the
// website, so reading carries on there) with a copy in the encrypted vault on
// this phone for reading with no data (gone at sign-out with everything
// else). Keyed by the book, so next year's novel starts fresh. Reading
// settings stay on this phone.
import { api } from '../api';
import { vault } from './vault';
import { DARK } from '../theme';

export type Spot = { para: number; pct: number; at: number };
export type ReadPrefs = { size: number; theme: 'light' | 'sepia' | 'dark'; guide: boolean; rate?: number };
export type Bookmark = { id: string; chapter: number; para: number; text: string; at: number };
export type Word = { word: string; meaning: string; chapter: number; at: number; source?: string };   // source: ai, teacher, dict, pending
export type Stats = {
  today_minutes: number; goal: number; streak: number; goal_met: boolean;
  week: { date: string; day: string; minutes: number }[]; week_minutes: number;
};
export type Reading = {
  book: string;
  last: ({ chapter: number } & Spot) | null;
  chapters: Record<string, Spot & { done?: boolean }>;
  prefs: ReadPrefs;
  bookmarks: Bookmark[];
  words: Word[];
  gone: { bookmarks: Record<string, number>; words: Record<string, number> };   // removed here, not sent yet
  pendingSecs: Record<string, number>;      // reading time not yet sent
  pendingCh?: Record<string, number>;       // the same, per chapter (for their reading pace)
  goal: number;
  goalAt: number;
  stats: Stats | null;                       // from the school, as of the last sync
  seen?: { chapter: number; at: number } | null;   // the last chapter summary read (teachers see it)
};

const KEY = 'novel_reading';
export const DEFAULT_PREFS: ReadPrefs = { size: 18, theme: DARK ? 'dark' : 'light', guide: true, rate: 1 };
export const GOALS = [5, 10, 15, 20, 30];

function fresh(book: string, prefs?: ReadPrefs): Reading {
  return { book, last: null, chapters: {}, prefs: { ...DEFAULT_PREFS, ...(prefs || {}) }, bookmarks: [], words: [],
           gone: { bookmarks: {}, words: {} }, pendingSecs: {}, goal: 10, goalAt: 0, stats: null };
}

export async function getReading(book: string): Promise<Reading> {
  const r = await vault.get<Reading>(KEY).catch(() => null);
  if (r && r.book === book) {
    const f = fresh(book, r.prefs);
    return { ...f, ...r, prefs: f.prefs, gone: { ...f.gone, ...(r.gone || {}) } };
  }
  return fresh(book, r?.prefs);
}

export function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

/** Today's minutes, counting time read on this phone that isn't sent yet. */
export function todayMinutes(r: Reading) {
  const base = r.stats && r.stats.week.length && r.stats.week[r.stats.week.length - 1].date === today() ? r.stats.today_minutes * 60 : 0;
  return Math.floor((base + (r.pendingSecs[today()] || 0)) / 60);
}

/** Newer entry wins per chapter; a finished chapter stays finished. */
function mergeInto(r: Reading, server: any) {
  if (!server) return r;
  for (const [k, v] of Object.entries<any>(server.chapters || {})) {
    const old = r.chapters[k];
    const done = !!(v.done || old?.done);
    if (!old || (v.at || 0) >= (old.at || 0)) r.chapters[k] = { para: v.para || 0, pct: v.pct || 0, at: v.at || 0, done };
    else if (done) old.done = true;
  }
  const sl = server.last;
  if (sl && (!r.last || (sl.at || 0) >= (r.last.at || 0))) r.last = { chapter: sl.chapter, para: sl.para || 0, pct: sl.pct || 0, at: sl.at || 0 };
  // the school's lists already include what this phone sent
  if (Array.isArray(server.bookmarks)) r.bookmarks = server.bookmarks.filter((b: Bookmark) => !r.gone.bookmarks[b.id]);
  if (Array.isArray(server.words)) r.words = server.words.filter((w: Word) => !r.gone.words[w.word.toLowerCase()]);
  if (server.stats) { r.stats = server.stats; r.goal = server.stats.goal || r.goal; }
  return r;
}

function payload(r: Reading, extra?: any) {
  const body: any = { chapters: r.chapters, last: r.last, bookmarks: r.bookmarks, words: r.words,
                      bookmarks_gone: r.gone.bookmarks, words_gone: r.gone.words, ...(extra || {}) };
  if (r.seen) body.seen = r.seen;
  if (Object.keys(r.pendingSecs).length) body.add_seconds = r.pendingSecs;
  if (r.pendingCh && Object.keys(r.pendingCh).length) body.add_chapter_seconds = r.pendingCh;
  if (r.goalAt) { body.goal = r.goal; body.goal_at = r.goalAt; }
  return body;
}

let busy: Promise<Reading> | null = null;
/** Send what this phone has and take back the merged record (website reading
 *  included). Quietly keeps the phone's copy with no connection. */
export function syncReading(book: string): Promise<Reading> {
  if (busy) return busy;
  busy = (async () => {
    const r = await getReading(book);
    const sent = { ...r.pendingSecs };
    const sentCh = { ...(r.pendingCh || {}) };
    const started = Date.now();
    try {
      const res: any = await api.post('/study/novel/reading', payload(r));
      if (res?.book && res.book !== book) return r;
      const now = await getReading(book);           // time read while the request was out stays pending
      for (const [d, s] of Object.entries(sent)) {
        const left = (now.pendingSecs[d] || 0) - s;
        if (left > 0) now.pendingSecs[d] = left; else delete now.pendingSecs[d];
      }
      const ch = now.pendingCh || {};
      for (const [c, s] of Object.entries(sentCh)) {
        const left = (ch[c] || 0) - s;
        if (left > 0) ch[c] = left; else delete ch[c];
      }
      now.pendingCh = ch;
      if (now.goalAt <= started) now.goalAt = 0;
      const newB = now.bookmarks.filter(b => b.at >= started), newW = now.words.filter(w => w.at >= started);
      const goneB = now.gone.bookmarks, goneW = now.gone.words;
      now.gone = { bookmarks: {}, words: {} };
      mergeInto(now, res?.reading);
      // added or removed while the request was out: keep for the next sync
      for (const b of newB) if (!now.bookmarks.some(x => x.id === b.id)) now.bookmarks.unshift(b);
      for (const w of newW) if (!now.words.some(x => x.word.toLowerCase() === w.word.toLowerCase())) now.words.unshift(w);
      for (const [k, t] of Object.entries(goneB)) if (t >= started) { now.gone.bookmarks[k] = t; now.bookmarks = now.bookmarks.filter(b => b.id !== k); }
      for (const [k, t] of Object.entries(goneW)) if (t >= started) { now.gone.words[k] = t; now.words = now.words.filter(w => w.word.toLowerCase() !== k); }
      await vault.set(KEY, now);
      return now;
    } catch { return r; /* offline: the phone's copy */ }
  })().finally(() => { busy = null; });
  return busy;
}

let pushT: any = null;
function pushSoon(book: string, ms = 1500) {
  clearTimeout(pushT);
  pushT = setTimeout(() => { syncReading(book).catch(() => {}); }, ms);
}

/** Remember the spot in a chapter (and that it is the last place read). */
export async function saveSpot(book: string, chapter: number, para: number, pct: number) {
  const r = await getReading(book);
  const prev = r.chapters[String(chapter)];
  const done = !!prev?.done || pct >= 0.99;
  const at = Date.now();
  r.chapters[String(chapter)] = { para, pct: Math.max(0, Math.min(1, pct)), at, done };
  r.last = { chapter, para, pct, at };
  await vault.set(KEY, r);
  pushSoon(book);          // up to the school a moment after they stop scrolling
}

/** Add reading time (seconds) to today; sent with the next sync. Reading a
 *  summary (no chapter) also notes which summary, so teachers see it. */
export async function addSeconds(book: string, secs: number, chapter?: number, summaryOf?: number) {
  const r = await getReading(book);
  if (summaryOf) {
    const first = !r.seen || r.seen.chapter !== summaryOf;
    r.seen = { chapter: summaryOf, at: Date.now() };
    if (first) { await vault.set(KEY, r); pushSoon(book, 500); }
  }
  const d = today();
  r.pendingSecs[d] = (r.pendingSecs[d] || 0) + secs;
  if (chapter) { r.pendingCh = r.pendingCh || {}; r.pendingCh[String(chapter)] = (r.pendingCh[String(chapter)] || 0) + secs; }
  await vault.set(KEY, r);
  if (r.pendingSecs[d] % 120 < secs) pushSoon(book, 500);
  return r;
}

export async function savePrefs(book: string, prefs: ReadPrefs) {
  const r = await getReading(book);
  r.prefs = prefs;
  await vault.set(KEY, r);
}

export async function setGoal(book: string, goal: number) {
  const r = await getReading(book);
  r.goal = goal; r.goalAt = Date.now();
  if (r.stats) r.stats = { ...r.stats, goal };
  await vault.set(KEY, r);
  return syncReading(book);
}

/** Pin or unpin a paragraph. Returns true when it is now bookmarked. */
export async function toggleBookmark(book: string, chapter: number, para: number, text: string) {
  const r = await getReading(book);
  const have = r.bookmarks.find(b => b.chapter === chapter && b.para === para);
  if (have) {
    r.bookmarks = r.bookmarks.filter(b => b !== have);
    r.gone.bookmarks[have.id] = Date.now();
  } else {
    r.bookmarks.unshift({ id: 'b' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6), chapter, para,
                          text: text.replace(/\s+/g, ' ').trim().slice(0, 140), at: Date.now() });
  }
  await vault.set(KEY, r);
  pushSoon(book, 300);
  return !have;
}

export async function removeBookmark(book: string, id: string) {
  const r = await getReading(book);
  r.bookmarks = r.bookmarks.filter(b => b.id !== id);
  r.gone.bookmarks[id] = Date.now();
  await vault.set(KEY, r);
  pushSoon(book, 300);
}

export async function saveWord(book: string, word: string, meaning: string, chapter: number) {
  const r = await getReading(book);
  const k = word.toLowerCase();
  r.words = [{ word, meaning, chapter, at: Date.now() }, ...r.words.filter(w => w.word.toLowerCase() !== k)];
  delete r.gone.words[k];
  await vault.set(KEY, r);
  pushSoon(book, 300);
}

export async function removeWord(book: string, word: string) {
  const r = await getReading(book);
  const k = word.toLowerCase();
  r.words = r.words.filter(w => w.word.toLowerCase() !== k);
  r.gone.words[k] = Date.now();
  await vault.set(KEY, r);
  pushSoon(book, 300);
}

/** Start a chapter again from the top (keeps it marked finished if it was). */
export async function restartChapter(book: string, chapter: number) {
  const r = await getReading(book);
  const prev = r.chapters[String(chapter)];
  r.chapters[String(chapter)] = { para: 0, pct: 0, at: Date.now(), done: !!prev?.done };
  if (r.last?.chapter === chapter) r.last = { chapter, para: 0, pct: 0, at: Date.now() };
  await vault.set(KEY, r);
  pushSoon(book, 300);
}
