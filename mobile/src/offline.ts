// Offline study: question sets kept on the phone, and answers given with no
// data, sent to the school when the phone is back online.
import { Platform } from 'react-native';
import * as FileSystem from 'expo-file-system';
import { api } from './api';

export type Pack = {
  key: string; subject: string; subject_id: number; topic: string; pick: string;
  saved_at: string; items: any[]; school: string;
};
type QueuedAnswer = { qid: number; selected: string; at: string };

const DIR = (FileSystem.documentDirectory || '') + 'offline/';

async function read<T>(name: string, fallback: T): Promise<T> {
  try {
    if (Platform.OS === 'web') {
      const v = globalThis.localStorage?.getItem('esa_' + name);
      return v ? JSON.parse(v) : fallback;
    }
    const info = await FileSystem.getInfoAsync(DIR + name);
    if (!info.exists) return fallback;
    return JSON.parse(await FileSystem.readAsStringAsync(DIR + name));
  } catch { return fallback; }
}

async function write(name: string, value: unknown) {
  const s = JSON.stringify(value);
  if (Platform.OS === 'web') { try { globalThis.localStorage?.setItem('esa_' + name, s); } catch { /* full */ } return; }
  await FileSystem.makeDirectoryAsync(DIR, { intermediates: true }).catch(() => {});
  await FileSystem.writeAsStringAsync(DIR + name, s);
}

export const MAX_PACKS = 12;

export async function listPacks(school: string): Promise<Pack[]> {
  return (await read<Pack[]>('packs.json', [])).filter((p) => p.school === school);
}

export async function getPack(key: string): Promise<Pack | null> {
  return (await read<Pack[]>('packs.json', [])).find((p) => p.key === key) || null;
}

export async function savePack(p: Omit<Pack, 'key'>) {
  const all = await read<Pack[]>('packs.json', []);
  const pack: Pack = { ...p, key: `${p.subject_id}-${Date.now()}` };
  const mine = all.filter((x) => x.school === p.school);
  const others = all.filter((x) => x.school !== p.school);
  await write('packs.json', [...others, pack, ...mine].slice(0, MAX_PACKS + others.length));
  return pack;
}

export async function deletePack(key: string) {
  await write('packs.json', (await read<Pack[]>('packs.json', [])).filter((p) => p.key !== key));
}

function queueName(school: string) { return 'queue-' + school.replace(/[^a-z0-9]+/gi, '_') + '.json'; }

export async function queueAnswer(school: string, a: QueuedAnswer) {
  const q = await read<QueuedAnswer[]>(queueName(school), []);
  q.push(a);
  await write(queueName(school), q.slice(-2000));
}

export async function pendingCount(school: string) {
  return (await read<QueuedAnswer[]>(queueName(school), [])).length;
}

/** Send queued answers (in batches of 500). Returns how many were sent;
 *  anything not sent stays queued for next time. */
export async function syncAnswers(school: string): Promise<number> {
  let q = await read<QueuedAnswer[]>(queueName(school), []);
  let sent = 0;
  while (q.length) {
    const batch = q.slice(0, 500);
    await api.post('/study/sync', { answers: batch });
    sent += batch.length;
    q = q.slice(batch.length);
    await write(queueName(school), q);
  }
  return sent;
}
