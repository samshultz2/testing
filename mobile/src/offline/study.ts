// Offline study: whole subjects kept on the phone, with no data needed.
//
// A subject is downloaded once (every question the school lets students study,
// with its answer and explanation, the passages, topics and published topic
// lessons), together with the Daily mixes for the next 7 days. Practice by
// topic or past paper, timed practice papers, flash cards and the Daily mix
// then work with no connection: marking, accuracy, weak topics and the streak
// are worked out on the phone. Answers, question reports and finished Daily
// mixes wait here and go to the school in the background when the phone is
// online. At each sync the school says which downloaded questions are no
// longer used (reported, waiting for a picture, removed) and they are dropped.
//
// Everything is in the encrypted vault (vault.ts) and is wiped on sign-out.
// Optional pictures are kept as files in the app's private storage and are
// wiped too.
import { AppState, Platform } from 'react-native';
import * as FileSystem from 'expo-file-system';
import { api, getBaseUrl, getToken } from '../api';
import { vault } from './vault';
import { sha256 } from '@noble/hashes/sha2';
import { bytesToHex, utf8ToBytes } from '@noble/hashes/utils';
import { isOnline, onNet, onWifi } from './net';
import { saveLocalMath } from './maths';

export type Item = {
  id: number; html: string; options: [string, string][]; correct: string | null;
  passage: { title: string; html: string } | null; image: string | null; explain: string;
  topic: string; year: string; body: string; subject: string; subject_id?: number; note?: string;
  novel?: boolean; why?: string; calc?: boolean; repeat?: number; variant?: number;
  /** The school's fingerprint of this question: changes when it is edited. */
  v?: string;
};
type SubjectMeta = { id: number; name: string; count: number; saved_at: number; pages: number;
  topics: string[]; years: string[]; pictures: boolean; checked_at?: number };
type Day = { day: string; ids: number[]; done: boolean; correct: number | null };
type Meta = {
  uid: number; subjects: Record<string, SubjectMeta>;
  ahead: { saved_at: number; days: Day[] } | null;
  done_days: string[];                 // Daily mixes finished (school's record + this phone)
  usual: string | null; last_ok: number; overview: any;
};
type Answer = { qid: number; selected: string; at: number; mode: string; variant?: number };
type Report = { qid: number; reason: string; note: string };
type DailyDone = { day: string; correct: number; at: number };
type Queue = { answers: Answer[]; reports: Report[]; daily: DailyDone[] };
type Log = { q: number; s: number; t: string; ok: 0 | 1; at: number };

export type StudyStatus = {
  ready: boolean; subjects: number; questions: number; pending: number; syncing: boolean;
  last_ok: number; error: string; downloading: string;
};

const META = 'st_meta', QUEUE = 'st_queue', LOG = 'st_log', AHEAD = 'st_ahead_items';
const page = (sid: number, k: number) => `st_pack_${sid}_${k}`;
const lessonsDoc = (sid: number) => `st_lessons_${sid}`;
const IMG = (FileSystem.documentDirectory || '') + 'qimg/';
const web = Platform.OS === 'web';
const DAY = 86400000;

let uid = 0;
let meta: Meta | null = null;
let status: StudyStatus = { ready: false, subjects: 0, questions: 0, pending: 0, syncing: false, last_ok: 0, error: '', downloading: '' };
const subs = new Set<(s: StudyStatus) => void>();
function emit(p: Partial<StudyStatus>) { status = { ...status, ...p }; subs.forEach((f) => f(status)); }
export function onStudyStatus(f: (s: StudyStatus) => void) { subs.add(f); f(status); return () => { subs.delete(f); }; }
export function studyStatus() { return status; }

export function todayIso(d = new Date()) {
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}
const addDays = (iso: string, n: number) => { const d = new Date(iso + 'T12:00:00'); d.setDate(d.getDate() + n); return todayIso(d); };

async function getMeta(): Promise<Meta> {
  if (meta && meta.uid === uid) return meta;
  const m = await vault.get<Meta>(META);
  meta = m && m.uid === uid ? m : { uid, subjects: {}, ahead: null, done_days: [], usual: null, last_ok: 0, overview: null };
  return meta;
}
async function putMeta(m: Meta) { meta = m; await vault.set(META, m); await refreshStatus(); }
async function getQueue(): Promise<Queue> { return (await vault.get<Queue>(QUEUE)) || { answers: [], reports: [], daily: [] }; }
async function getLog(): Promise<Log[]> { return (await vault.get<Log[]>(LOG)) || []; }

async function refreshStatus() {
  const m = await getMeta(), q = await getQueue();
  const list = Object.values(m.subjects);
  emit({ ready: true, subjects: list.length, questions: list.reduce((n, s) => n + s.count, 0),
    pending: q.answers.length + q.reports.length + q.daily.length, last_ok: m.last_ok });
}

// ---- reading what's on the phone ---------------------------------------------
const items = new Map<number, Item[]>();      // per subject, decrypted once per run
export async function subjectList(): Promise<SubjectMeta[]> {
  return Object.values((await getMeta()).subjects).sort((a, b) => a.name.localeCompare(b.name));
}
export async function subjectItems(sid: number): Promise<Item[]> {
  if (items.has(sid)) return items.get(sid)!;
  const sm = (await getMeta()).subjects[String(sid)];
  if (!sm) return [];
  const out: Item[] = [];
  for (let k = 0; k < sm.pages; k++) out.push(...((await vault.get<Item[]>(page(sid, k))) || []));
  items.set(sid, out);
  return out;
}
export async function lessonFor(sid: number, topic: string): Promise<string> {
  return ((await vault.get<Record<string, string>>(lessonsDoc(sid))) || {})[topic] || '';
}

/** A topic's notes page made from a saved subject (same shape as the school's
 *  page): the lesson, then what was asked with the answers. Null if the
 *  subject isn't on this phone. */
export async function notesFromPack(sid: number, topic: string) {
  const m = await getMeta();
  if (!m.subjects[String(sid)]) return null;
  const qs = (await subjectItems(sid)).filter((x) => x.topic === topic);
  const shown = await withPictures(qs.slice(0, 40));
  return {
    topic, lesson: await lessonFor(sid, topic), total: qs.length, from_phone: true,
    facts: shown.map((x) => ({
      body: x.body, year: x.year, html: x.html, image: x.image, letter: x.correct || '',
      answer: (x.options.find((o) => o[0] === x.correct) || ['', ''])[1], why: x.explain,
    })),
  };
}

// Pictures inside the question text, options, passage or explanation
// (<img src="…">). Each is saved once, named after its address.
const IMG_SRC = /<img\b[^>]*?\bsrc\s*=\s*(["'])(.*?)\1/gi;
const absUrl = (src: string, base: string) =>
  /^https?:\/\//i.test(src) ? src : src.startsWith('//') ? 'https:' + src : src.startsWith('/') && base ? base + src : '';
const inlineFile = (url: string) => IMG + 'u' + bytesToHex(sha256(utf8ToBytes(url))).slice(0, 24) + '.txt';
const htmlParts = (it: Item) => [it.html, it.explain, it.passage?.html || '', ...(it.options || []).map((o) => o[1] || '')];
function inlineUrls(it: Item, base: string) {
  const out = new Set<string>();
  for (const h of htmlParts(it)) {
    if (!h || h.indexOf('<img') < 0) continue;
    for (const m of h.matchAll(IMG_SRC)) { const u = absUrl(m[2].replace(/&amp;/g, '&'), base); if (u) out.add(u); }
  }
  return [...out];
}
/** Swap the saved copies into a piece of question HTML. */
async function swapInline(h: string, base: string, cache: Map<string, string | null>) {
  if (!h || h.indexOf('<img') < 0) return h;
  const found = [...h.matchAll(IMG_SRC)];
  let out = h;
  for (const m of found) {
    const u = absUrl(m[2].replace(/&amp;/g, '&'), base);
    if (!u) continue;
    if (!cache.has(u)) {
      const f = inlineFile(u);
      cache.set(u, (await FileSystem.getInfoAsync(f)).exists ? await FileSystem.readAsStringAsync(f) : null);
    }
    const data = cache.get(u);
    if (data) out = out.split(m[0]).join(m[0].replace(m[2], data));
  }
  return out;
}

/** The pictures of a question kept on the phone, as data: links. */
async function withPicture(it: Item): Promise<Item> {
  if (web) return it;
  let out = it;
  try {
    if (it.image) {
      const f = IMG + it.id + '.txt';
      if ((await FileSystem.getInfoAsync(f)).exists) out = { ...out, image: await FileSystem.readAsStringAsync(f) };
    }
    if (htmlParts(it).some((h) => h && h.indexOf('<img') >= 0)) {
      const base = getBaseUrl();
      const cache = new Map<string, string | null>();
      out = {
        ...out,
        html: await swapInline(it.html, base, cache),
        explain: await swapInline(it.explain, base, cache),
        passage: it.passage ? { ...it.passage, html: await swapInline(it.passage.html, base, cache) } : it.passage,
        options: await Promise.all((it.options || []).map(async (o) => [o[0], await swapInline(o[1], base, cache)] as [string, string])),
      };
    }
  } catch { /* fall back to the links */ }
  return out;
}
export async function withPictures(list: Item[]) { return Promise.all(list.map(withPicture)); }

function shuffle<T>(a: T[]) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

/** n items, one topic at a time in turn, so a small topic comes up as often as a big one. */
function takeTurns(pool: Item[], n: number, order: (l: Item[]) => Item[]) {
  const by = new Map<string, Item[]>();
  for (const x of pool) { const k = x.topic || ''; if (!by.has(k)) by.set(k, []); by.get(k)!.push(x); }
  const queues = shuffle([...by.values()].map(order));
  const out: Item[] = [];
  while (out.length < n && queues.some((q) => q.length)) {
    for (const q of queues) if (q.length && out.length < n) out.push(q.shift()!);
  }
  return shuffle(out);
}

export type SetKind = 'topic' | 'year' | 'mixed' | 'mistakes' | 'weak' | 'new';
/** A practice set from the subject on the phone. */
export async function buildSet(sid: number, kind: SetKind, opt: { topic?: string; year?: string; n?: number } = {}) {
  const all = await subjectItems(sid);
  const n = opt.n || 20;
  const log = await getLog();
  const last = new Map<number, Log>();
  for (const l of log) if (l.s === sid) last.set(l.q, l);
  let pool = all;
  if (kind === 'topic') pool = all.filter((x) => x.topic === opt.topic);
  else if (kind === 'year') pool = all.filter((x) => String(x.year) === String(opt.year));
  else if (kind === 'mistakes') pool = all.filter((x) => last.get(x.id)?.ok === 0);
  else if (kind === 'new') pool = all.filter((x) => !last.has(x.id));
  else if (kind === 'weak') {
    const weak = new Set((await stats(sid)).weak.map((w) => w.topic));
    pool = all.filter((x) => weak.has(x.topic));
  }
  // a past paper keeps the paper's order; everything else is shuffled, new questions first
  const fresh = (list: Item[]) => shuffle([...list]).sort((a, b) => Number(last.has(a.id)) - Number(last.has(b.id)));
  const picked = kind === 'year' ? pool.slice(0, Math.max(n, 60))
    : kind === 'mixed' || kind === 'weak' ? takeTurns(pool, n, fresh)
    : fresh(pool).slice(0, n);
  return withPictures(picked.map((x) => ({ ...x, subject_id: sid })));
}

/** Flash cards: questions missed on this phone first, then ones not tried. */
export async function cardSet(sid: number, n = 20) {
  const miss = await buildSet(sid, 'mistakes', { n });
  if (miss.length >= n) return miss;
  const more = (await buildSet(sid, 'new', { n })).filter((x) => !miss.some((m) => m.id === x.id));
  return [...miss, ...more].slice(0, n);
}

/** Today's Daily mix from the ones saved ahead. */
export async function dailyFor(day = todayIso()): Promise<{ items: Item[]; done: boolean; day: string } | null> {
  const m = await getMeta();
  const d = m.ahead?.days.find((x) => x.day === day);
  if (!d || !d.ids.length) return null;
  const saved = (await vault.get<Item[]>(AHEAD)) || [];
  const by = new Map(saved.map((x) => [x.id, x]));
  const list = d.ids.map((i) => by.get(i)).filter(Boolean) as Item[];
  if (!list.length) return null;
  return { items: await withPictures(list), done: d.done || m.done_days.includes(day), day };
}
export async function aheadDays() {
  const m = await getMeta(), t = todayIso();
  return (m.ahead?.days || []).filter((d) => d.day >= t).length;
}

// ---- local marking and stats ---------------------------------------------------
/** An answer given on the phone: marked here, kept for the school. */
export async function answerLocal(it: Item, selected: string, mode: string) {
  const ok = !!selected && selected === (it.correct || '');
  const q = await getQueue();
  const at = Date.now();
  q.answers.push(it.variant ? { qid: it.id, selected, at, mode, variant: it.variant } : { qid: it.id, selected, at, mode });
  await vault.set(QUEUE, q);
  const sid = it.subject_id || 0;
  const log = await getLog();
  log.push({ q: it.id, s: sid, t: it.topic || '', ok: ok ? 1 : 0, at });
  await vault.set(LOG, log.slice(-20000));
  await refreshStatus();
  kick();
  return ok;
}

export async function reportLocal(qid: number, reason: string, note: string) {
  const q = await getQueue();
  q.reports = q.reports.filter((r) => r.qid !== qid);
  q.reports.push({ qid, reason, note: note.slice(0, 500) });
  await vault.set(QUEUE, q);
  await dropIds([qid]);                         // held back here too, as on the website
  await refreshStatus();
  kick();
}

export async function dailyDoneLocal(day: string, correct: number) {
  const q = await getQueue();
  if (!q.daily.some((d) => d.day === day)) q.daily.push({ day, correct, at: Date.now() });
  await vault.set(QUEUE, q);
  const m = await getMeta();
  if (!m.done_days.includes(day)) m.done_days = [...m.done_days, day].sort().slice(-400);
  if (m.ahead) m.ahead.days = m.ahead.days.map((d) => d.day === day ? { ...d, done: true, correct } : d);
  await putMeta(m);
  kick();
  return streakNow(m);
}

/** A Daily mix finished online: noted here too (for the streak and reminders). */
export async function noteDailyDone(day: string, correct: number) {
  if (!uid) return;
  const m = await getMeta();
  if (!m.done_days.includes(day)) m.done_days = [...m.done_days, day].sort().slice(-400);
  if (m.ahead) m.ahead.days = m.ahead.days.map((d) => d.day === day ? { ...d, done: true, correct } : d);
  await putMeta(m);
}

function streakNow(m: Meta, today = todayIso()) {
  const done = new Set(m.done_days);
  let day = done.has(today) ? today : addDays(today, -1), n = 0;
  while (done.has(day)) { n++; day = addDays(day, -1); }
  return n;
}
export async function streak() { return streakNow(await getMeta()); }
export async function doneToday() { return (await getMeta()).done_days.includes(todayIso()); }
export async function usualTime() { return (await getMeta()).usual; }

export type SubjectStats = { answered: number; accuracy: number | null; weak: { topic: string; accuracy: number; tried: number }[];
  topics: { topic: string; accuracy: number | null; tried: number; questions: number }[] };
/** Accuracy and weak topics from the answers given on this phone. A topic is
 *  weak once tried 3 times with under 60% right (as on the website). */
export async function stats(sid: number): Promise<SubjectStats> {
  const log = (await getLog()).filter((l) => l.s === sid);
  const byTopic = new Map<string, [number, number]>();
  let right = 0;
  for (const l of log) {
    right += l.ok;
    const a = byTopic.get(l.t) || [0, 0];
    a[0] += l.ok; a[1] += 1; byTopic.set(l.t, a);
  }
  const counts = new Map<string, number>();
  for (const it of await subjectItems(sid)) if (it.topic) counts.set(it.topic, (counts.get(it.topic) || 0) + 1);
  const topics = [...counts.entries()].map(([topic, questions]) => {
    const [c, k] = byTopic.get(topic) || [0, 0];
    return { topic, questions, tried: k, accuracy: k ? Math.round((100 * c) / k) : null };
  }).sort((a, b) => (a.accuracy ?? 101) - (b.accuracy ?? 101) || a.topic.localeCompare(b.topic));
  const weak = topics.filter((t) => t.tried >= 3 && (t.accuracy ?? 100) < 60).map((t) => ({ topic: t.topic, accuracy: t.accuracy!, tried: t.tried }));
  return { answered: log.length, accuracy: log.length ? Math.round((100 * right) / log.length) : null, weak, topics };
}

// ---- downloading -----------------------------------------------------------------
/** Save a whole subject on the phone (in pages). ``pictures`` also keeps the
 *  question pictures, which take more space. */
export async function downloadSubject(sid: number, name: string, pictures: boolean, onStep?: (done: number, total: number) => void) {
  emit({ downloading: name, error: '' });
  try {
    const got: Item[] = [];
    let offset: number | null = 0, k = 0, first: any = null;
    while (offset !== null) {
      const d: any = await api.get(`/study/offline/pack/${sid}?offset=${offset}`);
      if (!first) first = d;
      const list = (d.items as Item[]).map((x) => ({ ...x, subject_id: sid }));
      await vault.set(page(sid, k), list);
      got.push(...list);
      k++; offset = d.next;
      onStep && onStep(got.length, d.total);
    }
    const m = await getMeta();
    const old = m.subjects[String(sid)];
    for (let j = k; j < (old?.pages || 0); j++) await vault.del(page(sid, j));
    await vault.set(lessonsDoc(sid), first.lessons || {});
    items.set(sid, got);
    m.subjects[String(sid)] = { id: sid, name: first.subject || name, count: got.length, saved_at: Date.now(), pages: k,
      topics: first.topics || [], years: (first.years || []).map(String), pictures };
    await putMeta(m);
    if (pictures) await savePictures(got, onStep);
    const base = getBaseUrl();
    if (base) await saveLocalMath(base);
    await refreshAhead(true);
  } finally { emit({ downloading: '' }); }
}

/** Fetch one picture into ``f`` as a data: link. */
async function savePicture(url: string, f: string) {
  if ((await FileSystem.getInfoAsync(f)).exists) return;
  const base = getBaseUrl();
  const tmp = f.replace(/\.txt$/, '.bin');
  // only the school's own pictures carry the sign-in token
  const own = !!base && url.startsWith(base + '/');
  try {
    const r = await FileSystem.downloadAsync(url, tmp, own ? { headers: { Authorization: 'Bearer ' + getToken() } } : {});
    const type = (r.headers['Content-Type'] || r.headers['content-type'] || 'image/png').split(';')[0];
    if (r.status === 200 && type.startsWith('image/')) {
      const b64 = await FileSystem.readAsStringAsync(tmp, { encoding: FileSystem.EncodingType.Base64 });
      await FileSystem.writeAsStringAsync(f, `data:${type};base64,${b64}`);
    }
  } finally { await FileSystem.deleteAsync(tmp, { idempotent: true }).catch(() => {}); }
}

async function savePictures(list: Item[], onStep?: (done: number, total: number) => void) {
  if (web) return;
  await FileSystem.makeDirectoryAsync(IMG, { intermediates: true }).catch(() => {});
  const base = getBaseUrl();
  const jobs: [string, string][] = [];
  const seen = new Set<string>();
  for (const it of list) {
    if (it.image && /^https?:\/\//.test(it.image)) jobs.push([it.image, IMG + it.id + '.txt']);
    for (const u of inlineUrls(it, base)) if (!seen.has(u)) { seen.add(u); jobs.push([u, inlineFile(u)]); }
  }
  let n = 0;
  for (const [url, f] of jobs) {
    n++;
    try { await savePicture(url, f); } catch { /* that one stays a link */ }
    if (onStep && n % 10 === 0) onStep(n, jobs.length);
  }
}

const PAGE = 300;
const UPDATE_EVERY = 7 * DAY;

/** Bring a saved subject up to date: fetch only the questions that are new or
 *  were edited at school, drop the ones that are gone. Returns how many came. */
export async function updateSubject(sid: number): Promise<{ added: number; changed: number; removed: number }> {
  const m = await getMeta();
  const sm = m.subjects[String(sid)];
  if (!sm) return { added: 0, changed: 0, removed: 0 };
  const v: any = await api.get(`/study/offline/versions/${sid}`);
  const mine = await subjectItems(sid);
  const byId = new Map(mine.map((x) => [x.id, x]));
  const want: number[] = [];
  let added = 0, changed = 0;
  for (const [id, h] of v.versions as [number, string][]) {
    const had = byId.get(id);
    if (!had) { want.push(id); added++; } else if (had.v !== h) { want.push(id); changed++; }
  }
  const keep = new Set((v.versions as [number, string][]).map((x) => x[0]));
  const removed = mine.filter((x) => !keep.has(x.id)).length;
  const fresh = new Map<number, Item>();
  let extra: any = null;
  for (let i = 0; i < want.length; i += PAGE) {
    const d: any = await api.post(`/study/offline/items/${sid}`, { ids: want.slice(i, i + PAGE) });
    extra = d;
    for (const x of d.items as Item[]) fresh.set(x.id, { ...x, subject_id: sid });
  }
  if (!want.length && !removed) {
    sm.checked_at = Date.now(); await putMeta(m);
    return { added: 0, changed: 0, removed: 0 };
  }
  const list: Item[] = [];
  for (const [id] of v.versions as [number, string][]) { const it = fresh.get(id) || byId.get(id); if (it) list.push(it); }
  let k = 0;
  for (let i = 0; i < list.length; i += PAGE, k++) await vault.set(page(sid, k), list.slice(i, i + PAGE));
  for (let j = k; j < sm.pages; j++) await vault.del(page(sid, j));
  if (extra) await vault.set(lessonsDoc(sid), extra.lessons || {});
  items.set(sid, list);
  const m2 = await getMeta();
  m2.subjects[String(sid)] = { ...sm, count: list.length, pages: k, checked_at: Date.now(),
    topics: extra?.topics || sm.topics, years: extra ? (extra.years || []).map(String) : sm.years };
  await putMeta(m2);
  if (sm.pictures && !web) {
    // an edited question may have a new picture: fetch it again
    for (const id of fresh.keys()) await FileSystem.deleteAsync(IMG + id + '.txt', { idempotent: true }).catch(() => {});
    await savePictures([...fresh.values()]);
  }
  return { added, changed, removed };
}

/** Once a week, on Wi-Fi only, bring every saved subject up to date. */
async function updateSaved() {
  const m = await getMeta();
  const due = Object.values(m.subjects).filter((sm) => Date.now() - (sm.checked_at || sm.saved_at) > UPDATE_EVERY);
  if (!due.length || !(await onWifi())) return;
  for (const sm of due) { try { await updateSubject(sm.id); } catch { /* next time */ } }
}

export async function removeSubject(sid: number) {
  const m = await getMeta();
  const sm = m.subjects[String(sid)];
  if (!sm) return;
  if (!web) {
    const base = getBaseUrl();
    for (const it of await subjectItems(sid)) {
      await FileSystem.deleteAsync(IMG + it.id + '.txt', { idempotent: true }).catch(() => {});
      for (const u of inlineUrls(it, base)) await FileSystem.deleteAsync(inlineFile(u), { idempotent: true }).catch(() => {});
    }
  }
  for (let k = 0; k < sm.pages; k++) await vault.del(page(sid, k));
  await vault.del(lessonsDoc(sid));
  items.delete(sid);
  delete m.subjects[String(sid)];
  await putMeta(m);
}

/** Take questions out of the subjects on the phone (reported or removed). */
async function dropIds(ids: number[]) {
  if (!ids.length) return;
  const gone = new Set(ids);
  const m = await getMeta();
  for (const sm of Object.values(m.subjects)) {
    let changed = false;
    for (let k = 0; k < sm.pages; k++) {
      const pg = (await vault.get<Item[]>(page(sm.id, k))) || [];
      const kept = pg.filter((x) => !gone.has(x.id));
      if (kept.length !== pg.length) { await vault.set(page(sm.id, k), kept); changed = true; }
    }
    if (changed) {
      items.delete(sm.id);
      sm.count = (await subjectItems(sm.id)).length;
    }
  }
  const ah = (await vault.get<Item[]>(AHEAD)) || [];
  if (ah.some((x) => gone.has(x.id))) await vault.set(AHEAD, ah.filter((x) => !gone.has(x.id)));
  if (m.ahead) m.ahead.days = m.ahead.days.map((d) => ({ ...d, ids: d.ids.filter((i) => !gone.has(i)) }));
  await putMeta(m);
}

/** The Daily mixes for the next 7 days (fetched again once a day). */
async function refreshAhead(force = false) {
  const m = await getMeta();
  if (!Object.keys(m.subjects).length) return;
  const fresh = m.ahead && todayIso(new Date(m.ahead.saved_at)) === todayIso();
  if (fresh && !force) return;
  try {
    const d: any = await api.get('/study/offline/ahead?days=7');
    await vault.set(AHEAD, d.items || []);
    const m2 = await getMeta();
    const localDone = new Set(m2.done_days);
    m2.ahead = { saved_at: Date.now(), days: (d.days || []).map((x: Day) => ({ ...x, done: x.done || localDone.has(x.day) })) };
    for (const x of d.days || []) if (x.done && !localDone.has(x.day)) m2.done_days.push(x.day);
    await putMeta(m2);
  } catch { /* no Daily mix for this student, or offline */ }
}

// ---- sync ------------------------------------------------------------------------
let busy: Promise<boolean> | null = null;
let wait = 30000, nextTry = 0;
let timer: any = null;

/** Send what's waiting and refresh what's saved. Safe to call often. */
export function syncStudy(force = false): Promise<boolean> {
  if (busy) return busy;
  if (!force && Date.now() < nextTry) return Promise.resolve(false);
  busy = (async () => {
    if (!uid) return true;
    emit({ syncing: true });
    try {
      const q = await getQueue();
      const m = await getMeta();
      const have: Record<string, number[]> = {};
      for (const sm of Object.values(m.subjects)) have[String(sm.id)] = (await subjectItems(sm.id)).map((x) => x.id);
      const sent = { answers: q.answers.slice(0, 1000), reports: q.reports.slice(0, 200), daily: q.daily.slice(0, 30) };
      const r: any = await api.post('/study/offline/sync', { sent_at: Date.now(), ...sent, have });
      // take off only what was sent (more may have been added meanwhile)
      const q2 = await getQueue();
      q2.answers = q2.answers.slice(sent.answers.length);
      q2.reports = q2.reports.filter((x) => !sent.reports.includes(x));
      q2.daily = q2.daily.filter((x) => !sent.daily.includes(x));
      await vault.set(QUEUE, q2);
      const ids = Object.values(r.removed || {}).flat() as number[];
      await dropIds(ids);
      const m2 = await getMeta();
      m2.usual = r.usual ?? m2.usual;
      m2.overview = r.overview ?? m2.overview;
      // the days the school has as finished, merged with the days finished here
      m2.done_days = [...new Set([...m2.done_days, ...((r.done_days || []) as string[])])].sort().slice(-400);
      m2.last_ok = Date.now();
      await putMeta(m2);
      await refreshAhead();
      await updateSaved();
      wait = 30000; nextTry = 0;
      emit({ error: '' });
      if (q2.answers.length > 0) setTimeout(() => { syncStudy(true); }, 500);    // more than one batch
      return true;
    } catch (e: any) {
      nextTry = Date.now() + wait; wait = Math.min(wait * 2, 5 * 60000);
      emit({ error: e?.code === 'offline' ? '' : (e?.message || 'Could not sync.') });
      return false;
    } finally { emit({ syncing: false }); }
  })().finally(() => { busy = null; });
  return busy;
}

function kick() { if (isOnline()) setTimeout(() => { syncStudy(); }, 1500); }

/** Start for the signed-in student: sync now, when the app comes back to the
 *  front, when the connection returns and every 5 minutes. */
export function startStudySync(studentId: number) {
  if (uid !== studentId) { uid = studentId; meta = null; items.clear(); }
  refreshStatus().then(() => syncStudy(true));
  const a = AppState.addEventListener('change', (s) => { if (s === 'active') syncStudy(); });
  const n = onNet((on) => { if (on) syncStudy(true); });
  timer = setInterval(() => { syncStudy(); }, 5 * 60000);
  return () => { a.remove(); n(); clearInterval(timer); };
}

/** Sign-out: everything on the phone goes. */
export async function wipeStudy() {
  uid = 0; meta = null; items.clear();
  if (!web) await FileSystem.deleteAsync(IMG, { idempotent: true }).catch(() => {});
  await vault.wipe();
  emit({ ready: false, subjects: 0, questions: 0, pending: 0, last_ok: 0, error: '' });
}

export async function spaceUsed() {
  let n = await vault.size();
  if (!web) {
    try { for (const f of await FileSystem.readDirectoryAsync(IMG)) { const i: any = await FileSystem.getInfoAsync(IMG + f); n += i.size || 0; } } catch { /* none */ }
  }
  return n;
}
