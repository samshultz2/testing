import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { api, clearToken, forgetSchool, loadSaved, saveSession, School, setSignedOutHandler, Student } from './api';

type AuthState = {
  ready: boolean;
  baseUrl: string;
  school: School | null;
  student: Student | null;
  signIn: (base: string, token: string, school: School, student: Student) => Promise<void>;
  signOut: () => Promise<void>;
  changeSchool: () => Promise<void>;
  setSchool: (s: School | null, base?: string) => void;
};

const Ctx = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [baseUrl, setBase] = useState('');
  const [school, setSchoolState] = useState<School | null>(null);
  const [student, setStudent] = useState<Student | null>(null);

  useEffect(() => {
    setSignedOutHandler(() => setStudent(null));
    (async () => {
      const saved = await loadSaved();
      setBase(saved.baseUrl);
      if (saved.baseUrl) {
        try {
          if (saved.token) {
            const me = await api.get('/me');
            setSchoolState(me.school); setStudent(me.student);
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
    })();
  }, []);

  const signIn = useCallback(async (base: string, token: string, s: School, st: Student) => {
    await saveSession(base, token);
    setBase(base); setSchoolState(s); setStudent(st);
  }, []);

  const signOut = useCallback(async () => {
    try { await api.post('/auth/logout'); } catch { /* token may already be dead */ }
    await clearToken();
    setStudent(null);
  }, []);

  const changeSchool = useCallback(async () => {
    try { await api.post('/auth/logout'); } catch { /* ignore */ }
    await forgetSchool();
    setBase(''); setSchoolState(null); setStudent(null);
  }, []);

  const setSchool = useCallback((s: School | null, base?: string) => {
    setSchoolState(s);
    if (base !== undefined) setBase(base);
  }, []);

  const value = useMemo(() => ({ ready, baseUrl, school, student, signIn, signOut, changeSchool, setSchool }),
    [ready, baseUrl, school, student, signIn, signOut, changeSchool, setSchool]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth outside AuthProvider');
  return v;
}
