import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { AppState, Linking } from 'react-native';
import { api, clearToken, forgetSchool, loadSaved, prime, saveSession, School, schoolUrlFrom, setSignedOutHandler, Student } from './api';
import { PLATFORM_DOMAIN } from './config';
import { vault } from './offline/vault';
import { wipeStudy } from './offline/study';
import { clearPin, hasPin, RELOCK_MS } from './offline/lock';
import { clearReminders } from './remind';

/** What an "Open the app" link from the school's page filled in for the student. */
export type Prefill = { schoolText: string; studentId: string };

/** edusyncra://school?u=<school web address>&id=<Student ID>. Returns null for
 *  anything else. The Student ID is only a convenience (never a password). */
export function parseSchoolLink(url: string | null): { base: string; text: string; trusted: boolean; studentId: string } | null {
  const m = (url || '').match(/^edusyncra:\/\/school\/?\?(.*)$/i);
  if (!m) return null;
  const q: Record<string, string> = {};
  for (const part of m[1].split('#')[0].split('&')) {
    const [k, v = ''] = part.split('=');
    try { q[decodeURIComponent(k)] = decodeURIComponent(v.replace(/\+/g, ' ')); } catch { /* skip */ }
  }
  const base = schoolUrlFrom(q.u || '');
  if (!base) return null;
  const own = new RegExp('^https://([a-z0-9-]+)\\.' + PLATFORM_DOMAIN.replace(/\./g, '\\.') + '$', 'i');
  const code = (base.match(own) || [])[1];
  const sid = (q.id || '').trim();
  return { base, text: code || base, trusted: !!code, studentId: /^[A-Za-z0-9/_.-]{1,40}$/.test(sid) ? sid : '' };
}

type AuthState = {
  ready: boolean;
  baseUrl: string;
  school: School | null;
  student: Student | null;
  signIn: (base: string, token: string, school: School, student: Student) => Promise<void>;
  signOut: () => Promise<void>;
  changeSchool: () => Promise<void>;
  setSchool: (s: School | null, base?: string) => void;
  prefill: Prefill;
  /** Opened offline after 30 days without the school: must connect first. */
  stale: boolean;
  retry: () => Promise<void>;
  /** The student's app PIN is being asked for. */
  locked: boolean;
  unlock: () => void;
};

const Ctx = createContext<AuthState | null>(null);

const ME = 'me';
/** The app opens without the school for this long after it was last online. */
export const OFFLINE_DAYS = 30;
const DAY = 86400000;
/** Everything kept on the phone for this student goes at sign-out. */
async function forgetOffline() {
  const { stopBackground } = await import('./updates');
  await stopBackground();
  await clearReminders();
  await wipeStudy();
  await clearPin();
}
const remember = (base: string, school: School, student: Student) =>
  vault.set(ME, { base, school, student, checked: Date.now() }).catch(() => {});

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [baseUrl, setBase] = useState('');
  const [school, setSchoolState] = useState<School | null>(null);
  const [student, setStudent] = useState<Student | null>(null);
  const [prefill, setPrefill] = useState<Prefill>({ schoolText: '', studentId: '' });
  const [stale, setStale] = useState(false);
  const [locked, setLocked] = useState(false);
  const signedIn = useRef(false);
  signedIn.current = !!student;
  const awayAt = useRef(0);

  // A link from the school's Get-the-app page. Ignored while signed in. A
  // school on the EduSyncra domain is opened straight away (the student just
  // types their password); any other address is only filled in, so the
  // student sees it and taps Continue themselves.
  const handleLink = useCallback(async (url: string | null) => {
    const link = parseSchoolLink(url);
    if (!link || signedIn.current) return;
    setPrefill({ schoolText: link.text, studentId: link.studentId });
    if (!link.trusted) return;
    try {
      const r = await api.probe<{ school: School }>(link.base, '/school');
      setBase(link.base); setSchoolState(r.school);
    } catch { /* offline or not found: the school box stays filled in */ }
  }, []);

  // Signed in with the token saved on this phone. With no connection, open with
  // what the phone saved last time, for up to 30 days since it last reached
  // the school (then it must connect once, so a removed student or a changed
  // password takes effect).
  const openSaved = useCallback(async (base: string, quiet = false) => {
    try {
      // Home and the Study page go out with the sign-in check, not after it
      prime(['/home', '/study?part=1', '/study/more', '/study/rhythm']);
      const me = await api.get('/me');
      setSchoolState(me.school); setStudent(me.student); setStale(false);
      remember(base, me.school, me.student);
    } catch (e: any) {
      const last = e?.code === 'offline' ? await vault.get<any>(ME).catch(() => null) : null;
      if (!last || last.base !== base) throw e;
      setSchoolState(last.school);
      // Saved before this rule: counts from now.
      if (!last.checked) remember(base, last.school, last.student);
      if (last.checked && Date.now() - last.checked > OFFLINE_DAYS * DAY) { setStale(true); return; }
      setStudent(last.student);
    }
    if (!quiet && await hasPin()) setLocked(true);
  }, []);

  const retry = useCallback(async () => {
    const saved = await loadSaved();
    if (!saved.baseUrl || !saved.token) { setStale(false); return; }
    try { await openSaved(saved.baseUrl); } catch (e: any) {
      if (e?.code !== 'offline') { setStale(false); setStudent(null); }
      throw e;
    }
  }, [openSaved]);

  // Ask for the PIN again after a minute away from the app.
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => {
      if (st === 'background') awayAt.current = Date.now();
      else if (st === 'active' && awayAt.current && Date.now() - awayAt.current > RELOCK_MS && signedIn.current) {
        awayAt.current = 0;
        hasPin().then((on) => { if (on) setLocked(true); });
      }
    });
    return () => sub.remove();
  }, []);

  useEffect(() => {
    setSignedOutHandler(() => { forgetOffline(); setStudent(null); setLocked(false); setStale(false); });
    (async () => {
      const saved = await loadSaved();
      setBase(saved.baseUrl);
      if (saved.baseUrl) {
        try {
          if (saved.token) {
            // Open at once with the sign-in saved on this phone (checked with the
            // school within the last 30 days); the school is asked in the
            // background. A refused sign-in (student removed, password changed)
            // still signs out and wipes the phone's copies when the answer comes.
            const last = await vault.get<any>(ME).catch(() => null);
            if (last && last.base === saved.baseUrl && last.checked && Date.now() - last.checked < OFFLINE_DAYS * DAY) {
              setSchoolState(last.school); setStudent(last.student);
              if (await hasPin()) setLocked(true);
              setReady(true);
              openSaved(saved.baseUrl, true).catch(() => { /* offline or refused: handled there and by the sign-out handler */ });
              return;
            }
            await openSaved(saved.baseUrl);
          } else {
            const s = await api.probe(saved.baseUrl, '/school');
            setSchoolState(s.school);
          }
        } catch {
          // Offline or signed out: show the sign-in screen for the saved school.
          try { const s = await api.probe(saved.baseUrl, '/school'); setSchoolState(s.school); } catch { /* offline */ }
        }
      }
      setReady(true);
      if (!saved.token) await handleLink(await Linking.getInitialURL().catch(() => null));
    })();
    const sub = Linking.addEventListener('url', (e) => { handleLink(e.url); });
    return () => sub.remove();
  }, [handleLink, openSaved]);

  const signIn = useCallback(async (base: string, token: string, s: School, st: Student) => {
    await saveSession(base, token);
    setBase(base); setSchoolState(s); setStudent(st); setStale(false);
    remember(base, s, st);
  }, []);

  const signOut = useCallback(async () => {
    try { await api.post('/auth/logout'); } catch { /* token may already be dead */ }
    await clearToken();
    await forgetOffline();
    setStudent(null); setLocked(false); setStale(false);
  }, []);

  const changeSchool = useCallback(async () => {
    try { await api.post('/auth/logout'); } catch { /* ignore */ }
    await forgetSchool();
    await forgetOffline();
    setBase(''); setSchoolState(null); setStudent(null); setLocked(false); setStale(false);
  }, []);

  const setSchool = useCallback((s: School | null, base?: string) => {
    setSchoolState(s);
    if (base !== undefined) setBase(base);
  }, []);

  const unlock = useCallback(() => setLocked(false), []);
  const value = useMemo(() => ({ ready, baseUrl, school, student, signIn, signOut, changeSchool, setSchool, prefill, stale, retry, locked, unlock }),
    [ready, baseUrl, school, student, signIn, signOut, changeSchool, setSchool, prefill, stale, retry, locked, unlock]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth outside AuthProvider');
  return v;
}
