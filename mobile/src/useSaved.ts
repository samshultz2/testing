// Screens that open at once: the last copy saved on this phone is shown
// straight away and the school is asked for a fresh one at the same time.
// Copies are kept in the encrypted vault (wiped at sign-out), one per page.
import { useCallback, useEffect, useRef, useState } from 'react';
import { sha256 } from '@noble/hashes/sha2';
import { bytesToHex, utf8ToBytes } from '@noble/hashes/utils';
import { api, etagOf, seedCopy } from './api';
import { vault } from './offline/vault';
import { isOnline } from './offline/net';

const name = (path: string) => 'sv_' + bytesToHex(sha256(utf8ToBytes(path))).slice(0, 24);
const keep = (path: string, d: any) => vault.set(name(path), { d, at: Date.now(), e: etagOf(path) }).catch(() => {});

const warming = new Map<string, number>();

/** GET a page and keep a copy for next time (it also counts as warming it). */
export async function getAndKeep<T = any>(path: string): Promise<T> {
  warming.set(path, Date.now());
  if (!etagOf(path)) {                         // the saved copy's fingerprint, for a "no change" answer
    const k = await vault.get<{ d: T; e?: string }>(name(path)).catch(() => null);
    if (k) seedCopy(path, k.e, k.d);
  }
  const d = await api.get<T>(path);
  keep(path, d);
  return d;
}

/** Load a page ahead of time (e.g. Study while Home is open), quietly. */
export function warm(path: string) {
  const last = warming.get(path) || 0;
  if (Date.now() - last < 10 * 60_000 || !isOnline()) return;     // at most every 10 minutes
  warming.set(path, Date.now());
  getAndKeep(path).catch(() => {});
}

/** Like useLoad for one GET path: shows the saved copy first (``saved`` true
 *  until the fresh one arrives), then the school's answer. With no connection
 *  the saved copy stays on screen; with none saved, the error shows. */
export function useSavedLoad<T = any>(path: string) {
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState('');
  const [code, setCode] = useState('');
  const [loading, setLoading] = useState(true);
  const [saved, setSaved] = useState(false);
  const alive = useRef(true);
  const has = useRef(false);
  const run = useCallback(async () => {
    setLoading(true); setError(''); setCode('');
    if (!has.current) {
      const k = await vault.get<{ d: T; at: number; e?: string }>(name(path)).catch(() => null);
      if (k) seedCopy(path, k.e, k.d);          // so the school can answer "no change"
      if (k && alive.current && !has.current) { setData(k.d); setSaved(true); has.current = true; }
    }
    try {
      const d = await api.get<T>(path);
      keep(path, d);
      if (alive.current) { setData(d); setSaved(false); has.current = true; }
    } catch (e: any) {
      // a saved copy on screen stays there; the error shows only when there's nothing to show
      if (alive.current && !has.current) { setError(e?.message || 'Something went wrong.'); setCode(e?.code || ''); }
      else if (alive.current && e?.code !== 'offline') { setError(e?.message || 'Something went wrong.'); setCode(e?.code || ''); }
    } finally {
      if (alive.current) setLoading(false);
    }
  }, [path]);
  useEffect(() => { alive.current = true; has.current = false; run(); return () => { alive.current = false; }; }, [run]);
  return { data, error, code, loading, saved, reload: run, setData };
}

// ---- a practice set fetched while the student is still choosing ------------
// Kept in memory only (never on disk) and for two minutes, used once.
const ahead = new Map<string, { at: number; p: Promise<any> }>();
const AHEAD_FOR = 120_000;

export function fetchAhead(path: string) {
  if (!isOnline()) return;
  const k = ahead.get(path);
  if (k && Date.now() - k.at < AHEAD_FOR) return;
  const p = api.get(path);
  p.catch(() => ahead.delete(path));
  ahead.set(path, { at: Date.now(), p });
  for (const [key, v] of ahead) if (Date.now() - v.at >= AHEAD_FOR) ahead.delete(key);
}

/** The set fetched ahead for this path (and forget it), else a fresh GET. */
export function takeAhead<T = any>(path: string): Promise<T> {
  const k = ahead.get(path);
  ahead.delete(path);
  if (k && Date.now() - k.at < AHEAD_FOR) return k.p.catch(() => api.get<T>(path));
  return api.get<T>(path);
}
