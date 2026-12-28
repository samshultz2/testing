// School notices kept on the phone, so they still open with no data: the last
// list from the school, and small copies of the newest pictures (data: links).
// Kept in the encrypted vault, so they go at sign-out with everything else.
import { Platform } from 'react-native';
import * as FileSystem from 'expo-file-system';
import { api, getBaseUrl } from '../api';
import { vault } from './vault';

const DOC = 'notices_v1';
const PICS = 'notice_pics_v1';
const MAX_PICS = 8;
const MAX_BYTES = 650 * 1024;

type Pic = { id: number; name?: string; url: string };

function withKept(list: any[], pics: Record<string, string>) {
  return list.map((n) => ({ ...n, pictures: (n.pictures || []).map((p: Pic) => (pics[String(p.id)] ? { ...p, url: pics[String(p.id)] } : p)) }));
}

/** The notices from the school (and keep a copy); with no connection, the
 *  kept copy, its pictures from the phone (``_kept_at`` says when). */
export async function loadNotices(): Promise<any> {
  try {
    const d: any = await api.get('/notices');
    vault.set(DOC, { d, at: Date.now() }).catch(() => {});
    keepPictures(d.notices || []).catch(() => {});
    return d;
  } catch (e: any) {
    if (e?.code !== 'offline') throw e;
    const k = await vault.get<{ d: any; at: number }>(DOC).catch(() => null);
    if (!k) throw e;
    const pics = (await vault.get<Record<string, string>>(PICS).catch(() => null)) || {};
    return { ...k.d, notices: withKept(k.d.notices || [], pics), _kept_at: k.at };
  }
}

async function keepPictures(list: any[]) {
  if (Platform.OS === 'web') return;
  const base = getBaseUrl();
  if (!base) return;
  const have = (await vault.get<Record<string, string>>(PICS).catch(() => null)) || {};
  const want: Pic[] = [];
  for (const n of list) for (const p of n.pictures || []) if (want.length < MAX_PICS) want.push(p);
  const next: Record<string, string> = {};
  let changed = Object.keys(have).length !== want.length;
  for (const p of want) {
    const key = String(p.id);
    if (have[key]) { next[key] = have[key]; continue; }
    changed = true;
    const tmp = (FileSystem.cacheDirectory || '') + 'np_' + key;
    try {
      const url = /^https?:/.test(p.url) ? p.url : base + p.url;
      const r = await FileSystem.downloadAsync(url, tmp);
      const info: any = await FileSystem.getInfoAsync(tmp);
      if (r.status === 200 && info.exists && (info.size || 0) <= MAX_BYTES) {
        const kind = /\.png$/i.test(p.name || '') ? 'png' : 'jpeg';
        next[key] = `data:image/${kind};base64,` + (await FileSystem.readAsStringAsync(tmp, { encoding: FileSystem.EncodingType.Base64 }));
      }
    } catch { /* keep the link instead */ }
    FileSystem.deleteAsync(tmp, { idempotent: true }).catch(() => {});
  }
  if (changed) await vault.set(PICS, next);
}
