// Pages kept on the phone after they are read once (or saved on purpose), so
// they open again with no data: topic notes and the JAMB novel. Kept in the
// encrypted vault, so they go at sign-out with everything else.
import { sha256 } from '@noble/hashes/sha2';
import { bytesToHex, utf8ToBytes } from '@noble/hashes/utils';
import { api } from '../api';
import { vault } from './vault';

const doc = (path: string) => 'kd_' + bytesToHex(sha256(utf8ToBytes(path))).slice(0, 24);

/** GET from the school and keep a copy; with no connection, the kept copy
 *  (``_kept_at`` says when it was saved). Other errors are passed on. */
export async function keptGet<T = any>(path: string): Promise<T & { _kept_at?: number }> {
  try {
    const d: any = await api.get(path);
    vault.set(doc(path), { d, at: Date.now() }).catch(() => {});
    return d;
  } catch (e: any) {
    if (e?.code !== 'offline') throw e;
    const k = await vault.get<{ d: any; at: number }>(doc(path)).catch(() => null);
    if (!k) throw e;
    return { ...k.d, _kept_at: k.at };
  }
}

/** Is there a kept copy? */
export async function isKept(path: string) { return !!(await vault.get(doc(path)).catch(() => null)); }

/** Save several pages now (e.g. a whole novel). */
export async function keepAll(paths: string[], onStep?: (done: number, total: number) => void) {
  let n = 0;
  for (const p of paths) {
    const d = await api.get(p);
    await vault.set(doc(p), { d, at: Date.now() });
    n++; onStep && onStep(n, paths.length);
  }
}

/** The kept copy, if any (to show at once while a fresh one loads). */
export async function peekKept<T = any>(path: string): Promise<T | null> {
  const k = await vault.get<{ d: T; at: number }>(doc(path)).catch(() => null);
  return k ? k.d : null;
}
