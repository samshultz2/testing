// Website pages inside the app. Every native screen is built on the same page
// data the website shows (fetched through /api/v1/staff/site/<website path>),
// so filters, permissions and actions match the website exactly.
import { useCallback, useEffect, useRef, useState } from 'react';
import { Alert, Linking, Platform } from 'react-native';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import * as SecureStore from 'expo-secure-store';
import * as Print from 'expo-print';
import { api, getBaseUrl, getToken, toForm, withParams, authHeaders, etagOf, seedCopy } from './api';
import { keepPage, keptPage } from './offline/pages';
import { isOfflineErr } from './offline/students';

/** Add query parameters to a website URL (keeps any it already has). */
export const withQuery = withParams;

/** May this user make changes here? Mirrors the website's canWrite(d, sub):
 *  the page's `perms` block (module level, view-only, sub-sections). */
export function canWrite(d: any, sub?: string) {
  const p = d && d.perms;
  if (!p) return true;
  if (sub && p.subs && p.subs[sub]) return !!p.subs[sub].write;
  return p.write !== false;
}

export type SitePage<T = any> = {
  data: T | null; error: string; loading: boolean; url: string;
  /** Re-open this page with these filters (merged into its current query). */
  go: (params: Record<string, any>) => void;
  /** Open another website URL in place (e.g. a link from the page data). */
  goUrl: (url: string) => void;
  refresh: () => Promise<void>;
  setData: (d: T) => void;
  /** When the page shown is the copy kept on the phone (no connection), when it was saved. */
  keptAt: number;
  /** The copy from last time is showing for a moment while the page loads. */
  early: boolean;
};

/** Load a website page and keep it in step with its filters. */
export function useSite<T = any>(initialUrl: string): SitePage<T> {
  const [url, setUrl] = useState(initialUrl);
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [keptAt, setKeptAt] = useState(0);
  const [early, setEarly] = useState(false);   // the saved copy is on screen while the page loads
  const seq = useRef(0);
  // Focus listeners keep the first refresh they were given, so refresh must
  // always reload the page as it is now (filters included), not as it was.
  const urlRef = useRef(initialUrl);
  urlRef.current = url;
  const shown = useRef('');           // the url whose data is on screen
  const load = useCallback(async (u: string) => {
    const n = ++seq.current;
    setLoading(true); setError('');
    // A page not on screen yet: its copy from last time at once (this exact
    // page and filters), while the school's answer comes; that replaces it.
    // Its fingerprint goes with the request, so an unchanged page comes back
    // as a short "no change" instead of in full.
    if (shown.current !== u) {
      const k = await keptPage<T>(u, true).catch(() => null);
      if (k) {
        seedCopy('/staff/site' + withParams(u, {}), k.etag, k.data);
        if (n === seq.current && shown.current !== u) { setData(k.data); setKeptAt(0); setEarly(true); }
      }
    }
    try {
      const d = await api.site<T>(u);
      if (n === seq.current) { setData(d); setKeptAt(0); setEarly(false); shown.current = u; }
      keepPage(u, d, etagOf('/staff/site' + withParams(u, {}))).catch(() => {});
    } catch (e: any) {
      // No connection: the copy kept the last time this page opened, to read.
      const k = isOfflineErr(e) ? await keptPage<T>(u).catch(() => null) : null;
      if (n === seq.current) {
        if (k) { setData(k.data); setKeptAt(k.at); setEarly(false); shown.current = u; } else setError(e?.message || 'Something went wrong.');
      }
    } finally {
      if (n === seq.current) setLoading(false);
    }
  }, []);
  useEffect(() => { load(url); }, [url, load]);
  return {
    data, error, loading, url, setData, keptAt, early,
    go: (params) => setUrl((u) => withParams((data as any)?.self_url || u, { ...queryOf(u), ...params })),
    goUrl: (u) => setUrl(u),
    refresh: () => load(urlRef.current),
  };
}

export function queryOf(url: string): Record<string, string> {
  const out: Record<string, string> = {};
  ((url || '').split('?')[1] || '').split('&').filter(Boolean).forEach((kv) => {
    const [k, v = ''] = kv.split('=').map((x) => decodeURIComponent(x.replace(/\+/g, ' ')));
    out[k] = v;
  });
  return out;
}

/** Website paths the app has a native screen for → that screen. */
const ROUTES: [RegExp, string][] = [];
export function registerRoutes(list: [RegExp, string][]) { ROUTES.push(...list); }

/** Open a website link from page data on its native screen. Files download;
 *  anything not in the app yet says so (and offers the website). */
export async function openUrl(navigation: any, url: string, title?: string) {
  if (!url || url === '#') return;
  const path = url.split('?')[0].split('#')[0];
  const full = url.split('#')[0];
  // Screens first (a route's pattern sees the path and query), then files.
  for (const [re, screen] of ROUTES) {
    if (re.test(full)) return navigation.push(screen, { url, title });
  }
  if (/\.(pdf|csv|xlsx|docx|pptx|png|zip)$/i.test(path) || /\/(export|download|pdf)(\/|$)|\/export\.|\bformat=/.test(url)) {
    return download(url, title);
  }
  Alert.alert('Not in the app yet', 'This part of the website comes to the app in a later update.', [
    { text: 'OK', style: 'cancel' },
    { text: 'Open the website', onPress: () => Linking.openURL(getBaseUrl() + url) },
  ]);
}

const EXT: Record<string, string> = {
  'application/pdf': '.pdf', 'text/csv': '.csv', 'text/calendar': '.ics', 'application/zip': '.zip', 'image/png': '.png', 'image/jpeg': '.jpg',
  'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': '.xlsx',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
  'application/vnd.ms-excel': '.xls', 'application/msword': '.doc',
};

/** Download a file the website makes (PDF, Excel, Word, image…) and open the
 *  phone's share sheet to view or save it. */
export async function download(url: string, title = 'File'): Promise<{ ok: boolean; pages?: number }> {
  const full = `${getBaseUrl()}/api/v1/staff/site${url}`;
  const headers = authHeaders();
  try {
    if (Platform.OS === 'web') {
      const r = await fetch(full, { headers });
      if (!r.ok) throw new Error();
      window.open(URL.createObjectURL(await r.blob()));
      return { ok: true, pages: Number(r.headers.get('X-Total-Pages')) || undefined };
    }
    const name = (url.split('?')[0].split('/').pop() || 'file').replace(/[^\w.-]/g, '_');
    const r = await FileSystem.downloadAsync(full, (FileSystem.cacheDirectory || "") + Date.now() + '-' + name, { headers });
    if (r.status !== 200) throw new Error();
    const type = (r.headers['Content-Type'] || r.headers['content-type'] || '').split(';')[0].trim();
    const disp = r.headers['Content-Disposition'] || r.headers['content-disposition'] || '';
    const given = (/filename\*?=(?:UTF-8'')?"?([^";]+)/i.exec(disp) || [])[1];
    const ext = EXT[type] || '';
    let want = given ? decodeURIComponent(given).replace(/[^\w.-]/g, '_') : name;
    if (ext && !/\.[a-z0-9]{2,5}$/i.test(want)) want += ext;
    let uri = r.uri;
    if (!uri.endsWith('-' + want)) {
      uri = (FileSystem.cacheDirectory || "") + Date.now() + '-' + want;
      await FileSystem.moveAsync({ from: r.uri, to: uri });
    }
    await Sharing.shareAsync(uri, { mimeType: type || undefined, dialogTitle: title });
    return { ok: true, pages: Number(r.headers['X-Total-Pages'] || r.headers['x-total-pages']) || undefined };
  } catch {
    Alert.alert('Download failed', `Could not get the ${title.toLowerCase()}. Check your connection and try again.`);
    return { ok: false };
  }
}

/** Post a website form that answers with a file (e.g. ID cards for a
 *  selection) and open the share sheet for it. */
export async function downloadPost(url: string, fields: Record<string, any>, title = 'File'): Promise<{ ok: boolean; error?: string }> {
  const full = `${getBaseUrl()}/api/v1/staff/site${url}`;
  const headers = { ...authHeaders(), 'Content-Type': 'application/x-www-form-urlencoded', 'X-Requested-With': 'fetch' };
  try {
    const r = await fetch(full, { method: 'POST', headers, body: toForm(fields).encode() });
    const type = (r.headers.get('Content-Type') || '').split(';')[0].trim();
    if (!r.ok || type === 'application/json') {
      let err = `Could not get the ${title.toLowerCase()}.`;
      try { const j = await r.json(); if (j.error) err = j.error; } catch { /* not json */ }
      return { ok: false, error: err };
    }
    const blob = await r.blob();
    if (Platform.OS === 'web') { window.open(URL.createObjectURL(blob)); return { ok: true }; }
    const disp = r.headers.get('Content-Disposition') || '';
    const given = (/filename\*?=(?:UTF-8'')?"?([^";]+)/i.exec(disp) || [])[1];
    const name = (given ? decodeURIComponent(given) : 'file' + (EXT[type] || '')).replace(/[^\w.-]/g, '_');
    const b64: string = await new Promise((res, rej) => {
      const fr = new FileReader();
      fr.onload = () => res(String(fr.result).split(',')[1] || '');
      fr.onerror = rej;
      fr.readAsDataURL(blob);
    });
    const uri = (FileSystem.cacheDirectory || '') + Date.now() + '-' + name;
    await FileSystem.writeAsStringAsync(uri, b64, { encoding: FileSystem.EncodingType.Base64 });
    await Sharing.shareAsync(uri, { mimeType: type || undefined, dialogTitle: title });
    return { ok: true };
  } catch {
    return { ok: false, error: 'No connection. Check your internet and try again.' };
  }
}

/** A printable website page (e.g. scratch cards to cut out): opens the phone's
 *  print screen, where it can also be saved as a PDF. */
export async function printPage(url: string, title = 'Page') {
  try {
    const r = await fetch(`${getBaseUrl()}/api/v1/staff/site${url}`, { headers: { ...authHeaders(), 'X-Requested-With': 'fetch' } });
    if (!r.ok) throw new Error();
    const html = await r.text();
    if (Platform.OS === 'web') { const w = window.open(''); w?.document.write(html); w?.document.close(); return true; }
    await Print.printAsync({ html });
    return true;
  } catch {
    Alert.alert('Could not print', `Could not get the ${title.toLowerCase()}. Check your connection and try again.`);
    return false;
  }
}

/** Upload a file to a website form (e.g. a spreadsheet of students). */
export async function upload(url: string, file: { uri: string; name: string; mimeType?: string; file?: any }, fields: Record<string, any> = {}, field = 'file') {
  const fd = new FormData();
  if (Platform.OS === 'web' && file.file) fd.append(field, file.file);
  else fd.append(field, { uri: file.uri, name: file.name, type: file.mimeType || 'application/octet-stream' } as any);
  Object.entries(fields).forEach(([k, v]) => { if (v !== undefined && v !== null) fd.append(k, String(v)); });
  try {
    const r = await fetch(`${getBaseUrl()}/api/v1/staff/site${url}`, { method: 'POST', body: fd,
      headers: { ...authHeaders(), 'X-Requested-With': 'fetch', Accept: 'application/json' } });
    let data: any = null;
    try { data = await r.json(); } catch { data = null; }
    if (!r.ok || !data || data.ok === false) return { ok: false, error: (data && data.error) || `Upload failed (${r.status}).` } as any;
    return { ...data, ok: true } as any;
  } catch {
    return { ok: false, error: 'No connection. Check your internet and try again.' } as any;
  }
}

/** Several files under one field name (e.g. a batch of result scans), plus
 *  form fields. Same reply shape as upload(). */
export async function uploadMany(url: string, files: { uri: string; name: string; mimeType?: string; file?: any }[], fields: Record<string, any> = {}, field = 'files') {
  const fd = new FormData();
  for (const file of files) {
    if (Platform.OS === 'web' && file.file) fd.append(field, file.file);
    else fd.append(field, { uri: file.uri, name: file.name, type: file.mimeType || 'application/octet-stream' } as any);
  }
  Object.entries(fields).forEach(([k, v]) => { if (v !== undefined && v !== null) fd.append(k, String(v)); });
  try {
    const r = await fetch(`${getBaseUrl()}/api/v1/staff/site${url}`, { method: 'POST', body: fd,
      headers: { ...authHeaders(), 'X-Requested-With': 'fetch', Accept: 'application/json' } });
    let data: any = null;
    try { data = await r.json(); } catch { data = null; }
    if (!r.ok || !data || data.ok === false) return { ok: false, error: (data && data.error) || `Upload failed (${r.status}).` } as any;
    return { ...data, ok: true } as any;
  } catch {
    return { ok: false, error: 'No connection. Check your internet and try again.' } as any;
  }
}

/** Post a website form as multipart, with an optional picture given as
 *  base64 (from the maths editor page). Same reply shape as act(). */
export async function postForm(url: string, fields: Record<string, any>, image?: { name: string; type: string; data: string } | null, field = 'image') {
  const fd = new FormData();
  Object.entries(fields).forEach(([k, v]) => { if (v !== undefined && v !== null) fd.append(k, String(v)); });
  try {
    if (image && image.data) {
      const safe = (image.name || 'figure.jpg').replace(/[^\w.-]/g, '_');
      const uri = (FileSystem.cacheDirectory || '') + Date.now() + '-' + safe;
      await FileSystem.writeAsStringAsync(uri, image.data, { encoding: FileSystem.EncodingType.Base64 });
      fd.append(field, { uri, name: safe, type: image.type || 'image/jpeg' } as any);
    }
    const r = await fetch(`${getBaseUrl()}/api/v1/staff/site${url}`, { method: 'POST', body: fd,
      headers: { ...authHeaders(), 'X-Requested-With': 'fetch', Accept: 'application/json' } });
    let data: any = null;
    try { data = await r.json(); } catch { data = null; }
    if (!r.ok || !data || data.ok === false) return { ok: false, error: (data && data.error) || `Could not save (${r.status}).` } as any;
    return { ...data, ok: true } as any;
  } catch {
    return { ok: false, error: 'No connection. Check your internet and try again.' } as any;
  }
}

/** Post a website action; returns its reply ({ok, message, redirect…}).
 *  Errors come back as { ok:false, error } instead of throwing. */
export async function act(url: string, fields: Record<string, any> = {}) {
  try {
    const r: any = await api.sitePost(url, fields);
    return { ...r, ok: true } as any;
  } catch (e: any) {
    return { ok: false, error: e?.message || 'Something went wrong.', redirect: e?.data?.redirect || '' };
  }
}

/** Post JSON to a website endpoint; same reply shape as act(). */
export async function actJson(url: string, body: Record<string, any> = {}) {
  try {
    const r: any = await api.siteJson(url, body);
    if (r && r.ok === false) return { ok: false, error: r.error || 'Something went wrong.' };
    return { ...(r || {}), ok: true } as any;
  } catch (e: any) {
    return { ok: false, error: e?.message || 'Something went wrong.' };
  }
}

/** Whole numbers without ".0"; decimals to two places (as the website). */
export function fmtNum(v: any) {
  if (v === null || v === undefined || v === '') return v;
  const n = Number(v);
  if (!Number.isFinite(n)) return v;
  return Number.isInteger(n) ? String(n) : n.toFixed(2);
}
export const pct = (a: number, b: number) => (b ? Math.round((a / b) * 100) : 0);
/** good / mid / bad against the pass mark (70+ is good), as the website colours scores. */
export function tone(v: any, pm = 50): 'good' | 'mid' | 'bad' | '' {
  if (v === null || v === undefined || v === '') return '';
  const n = Number(v);
  return n >= 70 ? 'good' : n >= pm ? 'mid' : 'bad';
}

/** Save a question's picture: download it and open the phone's share sheet
 *  (Save to gallery / Files, WhatsApp…). The sign-in token only goes to the
 *  school's own server, never to another site the picture may come from. */
const PIC_DIR_KEY = 'edusyncra.pictureFolder';

/** A readable name for a picked Android folder ("Pictures", "Download/EduSyncra"). */
function folderName(uri: string) {
  const tail = decodeURIComponent(uri.split('/tree/')[1] || '').split('/document/')[0];
  return (tail.split(':')[1] || tail || 'the folder you chose');
}

/** Ask once (Android) for the folder pictures are saved into; remembered after that. */
async function pictureFolder(ask: boolean): Promise<string | null> {
  const SAF = FileSystem.StorageAccessFramework;
  if (!ask) { try { const v = await SecureStore.getItemAsync(PIC_DIR_KEY); if (v) return v; } catch { /* ask below */ } }
  const ok = await new Promise<boolean>((done) => Alert.alert(
    'Where should pictures go?',
    'Pick a folder on your phone, such as Pictures or Download, and tap "Use this folder". You only do this once: after that, pictures save straight there and show in your gallery.',
    [{ text: 'Not now', style: 'cancel', onPress: () => done(false) }, { text: 'Choose folder', onPress: () => done(true) }],
    { cancelable: true, onDismiss: () => done(false) },
  ));
  if (!ok) return null;
  const r = await SAF.requestDirectoryPermissionsAsync(SAF.getUriForDirectoryInRoot('Pictures'));
  if (!r.granted) return null;
  try { await SecureStore.setItemAsync(PIC_DIR_KEY, r.directoryUri); } catch { /* still save this one */ }
  return r.directoryUri;
}

/**
 * Save a question picture to the phone. Android: straight into the folder the
 * user picked once (it shows in the gallery). iPhone: the share sheet, whose
 * "Save Image" puts it in Photos. Web: opens it.
 */
export async function saveImage(src: string, name = 'question'): Promise<boolean> {
  const base = getBaseUrl();
  const full = src.startsWith('http') ? src : base + src;
  const own = full.startsWith(base + '/');   // the sign-in token only ever goes to the school's server
  try {
    if (Platform.OS === 'web') { window.open(full); return true; }
    const safe = name.replace(/[^\w.-]/g, '_');
    const guess = ((/\.(png|jpe?g|gif|webp|svg)(?:[?#]|$)/i.exec(full) || [])[1] || 'png').toLowerCase();
    const to = (FileSystem.cacheDirectory || '') + `${Date.now()}-${safe}.${guess}`;
    const r = await FileSystem.downloadAsync(full, to, own ? { headers: authHeaders() } : {});
    if (r.status !== 200) throw new Error();
    const type = (r.headers['Content-Type'] || r.headers['content-type'] || '').split(';')[0].trim()
      || `image/${guess === 'jpg' ? 'jpeg' : guess === 'svg' ? 'svg+xml' : guess}`;
    if (Platform.OS !== 'android') {
      await Sharing.shareAsync(r.uri, { mimeType: type, dialogTitle: 'Save the picture', UTI: 'public.image' });
      return true;
    }
    const data = await FileSystem.readAsStringAsync(r.uri, { encoding: FileSystem.EncodingType.Base64 });
    FileSystem.deleteAsync(r.uri, { idempotent: true }).catch(() => {});
    const SAF = FileSystem.StorageAccessFramework;
    for (const ask of [false, true]) {
      const dir = await pictureFolder(ask);
      if (!dir) return false;
      try {
        // Android adds the right extension from the type.
        const file = await SAF.createFileAsync(dir, safe, type);
        await FileSystem.writeAsStringAsync(file, data, { encoding: FileSystem.EncodingType.Base64 });
        Alert.alert('Picture saved', `Saved to ${folderName(dir)}. You'll find it in your gallery or Files app.`);
        return true;
      } catch {
        // The folder was removed or its permission taken back: forget it and ask again once.
        try { await SecureStore.deleteItemAsync(PIC_DIR_KEY); } catch { /* ignore */ }
      }
    }
    throw new Error();
  } catch {
    Alert.alert('Could not save the picture', 'Check your connection and try again.');
    return false;
  }
}
