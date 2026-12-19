import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { forgetPush } from './push';
import { clearOutbox } from './outbox';
import { clearMenuPrefs } from './menuAreas';
import { api, clearToken, Features, forgetSchool, loadSaved, saveSession, School, setSignedOutHandler, StaffUser } from './api';

type AuthState = {
  ready: boolean;
  baseUrl: string;
  school: School | null;
  user: StaffUser | null;
  features: Features;
  signIn: (base: string, token: string, school: School, user: StaffUser, features: Features) => Promise<void>;
  refresh: () => Promise<void>;
  setUser: (u: StaffUser) => void;
  signOut: () => Promise<void>;
  changeSchool: () => Promise<void>;
  setSchool: (s: School | null, base?: string) => void;
};

const Ctx = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [ready, setReady] = useState(false);
  const [baseUrl, setBase] = useState('');
  const [school, setSchoolState] = useState<School | null>(null);
  const [user, setUser] = useState<StaffUser | null>(null);
  const [features, setFeatures] = useState<Features>({});

  useEffect(() => {
    setSignedOutHandler(() => setUser(null));
    (async () => {
      const saved = await loadSaved();
      setBase(saved.baseUrl);
      if (saved.baseUrl) {
        try {
          if (!saved.token) throw new Error('no token');
          const me = await api.get('/staff/me');
          setSchoolState(me.school); setUser(me.user); setFeatures(me.features || {});
        } catch {
          // Offline or signed out: show the sign-in screen for the saved school.
          try { const s = await api.probe(saved.baseUrl, '/school'); setSchoolState(s.school); } catch { /* offline */ }
        }
      }
      setReady(true);
    })();
  }, []);

  const signIn = useCallback(async (base: string, token: string, s: School, u: StaffUser, f: Features) => {
    await saveSession(base, token);
    setBase(base); setSchoolState(s); setUser(u); setFeatures(f || {});
  }, []);

  const refresh = useCallback(async () => {
    const me = await api.get('/staff/me');
    setSchoolState(me.school); setUser(me.user); setFeatures(me.features || {});
  }, []);

  const signOut = useCallback(async () => {
    await forgetPush();
    try { await api.post('/staff/logout'); } catch { /* token may already be dead */ }
    await clearToken();
    setUser(null);
  }, []);

  const changeSchool = useCallback(async () => {
    await forgetPush();
    clearOutbox();
    clearMenuPrefs();
    try { await api.post('/staff/logout'); } catch { /* ignore */ }
    await forgetSchool();
    setBase(''); setSchoolState(null); setUser(null);
  }, []);

  const setSchool = useCallback((s: School | null, base?: string) => {
    setSchoolState(s);
    if (base !== undefined) setBase(base);
  }, []);

  const value = useMemo(() => ({ ready, baseUrl, school, user, features, signIn, refresh, setUser, signOut, changeSchool, setSchool }),
    [ready, baseUrl, school, user, features, signIn, refresh, signOut, changeSchool, setSchool]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth outside AuthProvider');
  return v;
}
