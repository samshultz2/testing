import React, { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import { forgetPush } from './push';
import { clearOutbox } from './outbox';
import { clearMenuPrefs } from './menuAreas';
import { api, ApiError, clearToken, Features, forgetSchool, getToken, loadSaved, prime, saveSession, School, setSignedOutHandler, StaffUser, withParams } from './api';
import { forgetOffline, rememberOnline, savedSession } from './offline/session';

/** The dashboard's figures, asked for together with the sign-in check (the
 *  same requests Home makes, for what this person can see). */
function primeHome(f: Features, user?: StaffUser) {
  const ff = (f || {}) as any;
  const u = (user || {}) as any;
  const paths = ['/staff/home/pulse'];
  if (ff.timetable) paths.push('/staff/w/timetable/mine');
  if (ff.dashboard) paths.push('/staff/w/stats');
  if (ff.dashboard && ff.fees && !(u.is_teacher && !u.is_admin)) paths.push('/staff/w/finance');
  if (ff.students || ff.dashboard) paths.push('/staff/site' + withParams('/api/dashboard/widget/people', {}));
  prime(paths);
}

type AuthState = {
  ready: boolean;
  baseUrl: string;
  school: School | null;
  user: StaffUser | null;
  features: Features;
  /** Opened without a connection from the saved account (registers still work). */
  offline: boolean;
  /** Offline and waiting for the fingerprint, phone lock or app PIN. */
  locked: boolean;
  /** Why the sign-in screen shows instead of offline use ('' when it doesn't apply). */
  offlineNote: string;
  daysLeft: number;
  unlock: () => void;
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
  const [offline, setOffline] = useState(false);
  const [locked, setLocked] = useState(false);
  const [offlineNote, setOfflineNote] = useState('');
  const [daysLeft, setDaysLeft] = useState(0);

  const online = useCallback((me: any) => {
    setSchoolState(me.school); setUser(me.user); setFeatures(me.features || {});
    setOffline(false); setLocked(false); setOfflineNote('');
    rememberOnline(me.school, me.user, me.features || {}).catch(() => {});
  }, []);

  useEffect(() => {
    // The school ended this sign-in (signed out elsewhere, account stopped):
    // nothing of it stays on the phone.
    setSignedOutHandler(() => { setUser(null); setOffline(false); setLocked(false); forgetOffline().catch(() => {}); });
    (async () => {
      const saved = await loadSaved();
      setBase(saved.baseUrl);
      if (saved.baseUrl) {
        try {
          if (!saved.token) throw new Error('no token');
          // With a session saved on the phone, don't keep the person waiting on
          // a bad connection: after 5 s the app opens on what's saved.
          const kept = await savedSession().catch(() => null);
          // the dashboard's figures go out with the sign-in check, not after it
          if (kept && !kept.expired) primeHome(kept.features || {}, kept.user);
          if (kept && !kept.expired && kept.school && kept.user) {
            // Open at once on the saved account; the school checks the sign-in
            // in the background. A refused sign-in signs out (and wipes the
            // phone) through the sign-out handler; no connection at all locks
            // the app for offline use, as before.
            setSchoolState(kept.school); setUser(kept.user); setFeatures(kept.features || {});
            setReady(true);
            api.get('/staff/me').then(online).catch((e: any) => {
              if (e instanceof ApiError && e.code === 'offline') {
                setOffline(true); setLocked(true); setDaysLeft(kept.days_left);
              }
            });
            return;
          }
          online(await api.get('/staff/me'));
        } catch (e: any) {
          const noNet = e instanceof ApiError && e.code === 'offline';
          const s = noNet && saved.token ? await savedSession().catch(() => null) : null;
          if (s && !s.expired) {
            setSchoolState(s.school); setUser(s.user); setFeatures(s.features || {});
            setOffline(true); setLocked(true); setDaysLeft(s.days_left);
          } else {
            if (s?.expired) {
              setSchoolState(s.school);
              setOfflineNote(`This phone has been offline for over 30 days. Connect to the internet and sign in to keep working. Registers saved on the phone are kept and will be sent.`);
            }
            // Offline or signed out: show the sign-in screen for the saved school.
            try { const r = await api.probe(saved.baseUrl, '/school'); setSchoolState(r.school); } catch { /* offline */ }
          }
        }
      }
      setReady(true);
    })();
  }, [online]);

  // While working offline, look for the connection every 30 seconds.
  useEffect(() => {
    if (!offline) return;
    const t = setInterval(() => {
      if (!getToken()) return;
      api.get('/staff/me').then(online).catch(() => {});
    }, 30000);
    return () => clearInterval(t);
  }, [offline, online]);

  const signIn = useCallback(async (base: string, token: string, s: School, u: StaffUser, f: Features) => {
    await saveSession(base, token);
    setBase(base);
    online({ school: s, user: u, features: f || {} });
  }, [online]);

  const refresh = useCallback(async () => { online(await api.get('/staff/me')); }, [online]);

  const signOut = useCallback(async () => {
    await forgetPush();
    try { await api.post('/staff/logout'); } catch { /* token may already be dead */ }
    await clearToken();
    await forgetOffline().catch(() => {});
    setUser(null); setOffline(false); setLocked(false);
  }, []);

  const changeSchool = useCallback(async () => {
    await forgetPush();
    clearOutbox();
    clearMenuPrefs();
    try { await api.post('/staff/logout'); } catch { /* ignore */ }
    await forgetSchool();
    await forgetOffline().catch(() => {});
    setBase(''); setSchoolState(null); setUser(null); setOffline(false); setLocked(false); setOfflineNote('');
  }, []);

  const setSchool = useCallback((s: School | null, base?: string) => {
    setSchoolState(s);
    if (base !== undefined) setBase(base);
  }, []);

  const unlock = useCallback(() => setLocked(false), []);

  const value = useMemo(() => ({ ready, baseUrl, school, user, features, offline, locked, offlineNote, daysLeft, unlock,
    signIn, refresh, setUser, signOut, changeSchool, setSchool }),
    [ready, baseUrl, school, user, features, offline, locked, offlineNote, daysLeft, unlock, signIn, refresh, signOut, changeSchool, setSchool]);
  return <Ctx.Provider value={value}>{children}</Ctx.Provider>;
}

export function useAuth() {
  const v = useContext(Ctx);
  if (!v) throw new Error('useAuth outside AuthProvider');
  return v;
}
