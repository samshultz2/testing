// The last copy of a few read-only screens (Menu, my timetable, notices, the
// dashboard figures), so they still open with no connection. Kept in the
// encrypted vault, wiped on sign-out.
import { useEffect, useState } from 'react';
import { useLoad } from '../useLoad';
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

/** Like useLoad, but the last saved copy shows at once (no blank wait on a
 *  slow network) while a fresh one loads; with no connection the saved copy
 *  stays. `shape` turns the raw answer into what the screen shows. */
export function useKeptLoad<R, T = R>(key: string | null, load: () => Promise<R>, deps: unknown[], shape?: (raw: R) => T) {
  const fit = (r: any) => (r == null ? null : shape ? shape(r) : r) as T | null;
  const live = useLoad<T | null>(async () => fit(key ? await kept(key, load) : await load()), [key, ...deps]);
  const [early, setEarly] = useState<T | null>(null);
  useEffect(() => {
    let on = true;
    setEarly(null);
    if (key) vault.get<{ at: number; v: R }>('kp_' + key).then((s) => {
      if (on && s && s.v != null) { try { setEarly(fit(typeof s.v === 'object' && !Array.isArray(s.v) ? { ...(s.v as any), _kept: s.at } : s.v)); } catch { /* old shape */ } }
    }).catch(() => {});
    return () => { on = false; };
  }, [key]); // eslint-disable-line react-hooks/exhaustive-deps
  const data = live.data ?? early;
  return { ...live, data, loading: live.loading && data == null, refreshing: live.loading && data != null };
}
