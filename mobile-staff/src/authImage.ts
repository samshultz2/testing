import { useEffect, useMemo, useState } from 'react';
import { Platform } from 'react-native';
import { authImage } from './api';

/** An image source for an API path that needs the sign-in token. The same
 *  object is kept while the path is unchanged, so the image is not fetched
 *  again on every render. The phone app sends the token as a header; the
 *  browser build cannot, so there the image is fetched and shown from memory.
 *  null while that fetch is under way. */
export function useAuthSource(path: string | null) {
  const src = useMemo(() => (path ? authImage(path) : null), [path]);
  const [web, setWeb] = useState<{ path: string; uri: string } | null>(null);
  useEffect(() => {
    if (Platform.OS !== 'web' || !src || !path) return;
    let off = false; let obj = '';
    fetch(src.uri, { headers: src.headers })
      .then((r) => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status)))))
      .then((b) => { if (!off) { obj = URL.createObjectURL(b); setWeb({ path, uri: obj }); } })
      .catch(() => { if (!off) setWeb({ path, uri: 'data:,' }); });
    return () => { off = true; if (obj) URL.revokeObjectURL(obj); };
  }, [src, path]);
  const webSrc = useMemo(() => (web ? { uri: web.uri } : null), [web]);
  if (Platform.OS !== 'web') return src;
  return web && web.path === path ? webSrc : null;
}
