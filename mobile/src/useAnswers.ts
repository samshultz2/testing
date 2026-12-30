import { useCallback, useEffect, useRef, useState } from 'react';
import { api } from './api';

/** Answers kept on the phone and sent in batches (every few seconds and before
 *  submitting), like the website's autosave. */
export function useAnswers(path: string, initial: Record<string, string> = {}) {
  const [answers, setAnswers] = useState<Record<string, string>>(initial);
  const pending = useRef<Record<string, string>>({});
  const [unsaved, setUnsaved] = useState(0);
  const [lastError, setLastError] = useState('');
  const busy = useRef(false);

  const flush = useCallback(async () => {
    if (busy.current || !path) return;          // no path: kept on the phone only (a paper sat offline)
    const batch = pending.current;
    if (!Object.keys(batch).length) return;
    pending.current = {};
    busy.current = true;
    try {
      await api.post(path, { answers: batch });
      setLastError('');
      setUnsaved(Object.keys(pending.current).length);
    } catch (e: any) {
      if (e.code === 'expired' || e.code === 'submitted') throw e;
      pending.current = { ...batch, ...pending.current };     // retry later
      setUnsaved(Object.keys(pending.current).length);
      setLastError(e.code === 'offline' ? 'Offline — answers are kept on this phone.' : e.message);
    } finally { busy.current = false; }
  }, [path]);

  const set = useCallback((qid: string | number, value: string) => {
    const k = String(qid);
    setAnswers((a) => ({ ...a, [k]: value }));
    pending.current[k] = value;
    setUnsaved(Object.keys(pending.current).length);
  }, []);

  useEffect(() => {
    const t = setInterval(() => { flush().catch(() => { /* handled by screen on submit */ }); }, 8000);
    return () => clearInterval(t);
  }, [flush]);

  return { answers, setAnswers, set, flush, unsaved, lastError };
}

/** Seconds left, counted from the server's figure on a monotonic clock. */
export function useCountdown(seconds: number | null, onZero?: () => void) {
  const end = useRef<number | null>(null);
  const [left, setLeft] = useState<number>(seconds ?? 0);
  const fired = useRef(false);
  const cb = useRef(onZero);
  cb.current = onZero;
  useEffect(() => {
    if (seconds == null) return;
    end.current = Date.now() + seconds * 1000;
    fired.current = false;
    setLeft(seconds);
    const t = setInterval(() => {
      const l = Math.max(0, Math.round(((end.current || 0) - Date.now()) / 1000));
      setLeft(l);
      if (l <= 0 && !fired.current) { fired.current = true; cb.current && cb.current(); }
    }, 1000);
    return () => clearInterval(t);
  }, [seconds]);
  return left;
}
