import React, { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from 'react';
import { Linking } from 'react-native';
import { api, clearToken, forgetSchool, loadSaved, saveSession, School, schoolUrlFrom, setSignedOutHandler, Student } from './api';
import { PLATFORM_DOMAIN } from './config';
import { vault } from './offline/vault';
import { wipeStudy } from './offline/study';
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
};

const Ctx = createContext<AuthState | null>(null);

const ME = 'me';
/** Everything kept on the phone for this student goes at sign-out. */
async function forgetOffline() {
  await clearReminders();
  await wipeStudy();
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [baseUrl, setBase] = useState('');
  const [school, setSchoolState] = useState<School | null>(null);
  const [student, setStudent] = useState<Student | null>(null);
  const [prefill, setPrefill] = useState<Prefill>({ schoolText: '', studentId: '' });
  const signedIn = useRef(false);
  signedIn.current = !!student;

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

  useEffect(() => {
    setSignedOutHandler(() => { forgetOffline(); setStudent(null); });
    (async () => {
      const saved = await loadSaved();
      setBase(saved.baseUrl);
      if (saved.baseUrl) {
        try {
          if (saved.token) {
            try {
              const me = await api.get('/me');
              setSchoolState(me.school); setStudent(me.student);
              vault.set(ME, { base: saved.baseUrl, school: me.school, student: me.student }).catch(() => {});
            } catch (e: any) {
              // No connection: open with what this phone saved last time, so
              // offline study works for as long as needed.
              const last = e?.code === 'offline' ? await vault.get<any>(ME).catch(() => null) : null;
              if (!last || last.base !== saved.baseUrl) throw e;
              setSchoolState(last.school); setStudent(last.student);
            }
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
  }, [handleLink]);

  const signIn = useCallback(async (base: string, token: string, s: School, st: Student) => {
    await saveSession(base, token);
    setBase(base); setSchoolState(s); setStudent(st);
    vault.set(ME, { base, school: s, student: st }).catch(() => {});
  }, []);

  const signOut = useCallback(async () => {
    try { await api.post('/auth/logout'); } catch { /* token may already be dead */ }
    await clearToken();
    await forgetOffline();
    setStudent(null);
  }, []);

  const changeSchool = useCallback(async () => {
    try { await api.post('/auth/logout'); } catch { /* ignore */ }
    await forgetSchool();
    await forgetOffline();
    setBase(''); setSchoolState(null); setStudent(null);
  }, []);

  const setSchool = useCallback((s: School | null, base?: string) => {
    setSchoolState(s);
    if (base !== undefined) setBase(base);
  }, []);

  const value = useMemo(() => ({ ready, baseUrl, school, student, signIn, signOut, changeSchool, setSchool, prefill }),
    [ready, baseUrl, school, student, signIn, signOut, changeSchool, setSchool, prefill]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth outside AuthProvider');
  return v;
}
