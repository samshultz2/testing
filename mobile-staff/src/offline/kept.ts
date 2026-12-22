// The last copy of a few read-only screens (Menu, my timetable, notices, the
// dashboard figures), so they still open with no connection. Kept in the
// encrypted vault, wiped on sign-out.
import { vault } from './vault';
import { isOfflineErr } from './students';

/** Run ``load``; keep what it returns. With no connection, give the kept copy
 *  instead (marked with ``_kept`` = when it was saved), or the error if none. */
export async function kept<T>(key: string, load: () => Promise<T>): Promise<T> {
  try {
    const v = await load();
    if (v != null) vault.set('kp_' + key, { at: Date.now(), v }).catch(() => {});
    return v;
  } catch (e) {
    if (!isOfflineErr(e)) throw e;
    const s = await vault.get<{ at: number; v: T }>('kp_' + key).catch(() => null);
    if (!s || s.v == null) throw e;
    return (typeof s.v === 'object' && !Array.isArray(s.v) ? { ...(s.v as any), _kept: s.at } : s.v) as T;
  }
}
