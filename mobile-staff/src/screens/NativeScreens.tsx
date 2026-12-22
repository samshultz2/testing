// Phone-only extras: the camera scanner, search across everything, the
// notification bell, saves waiting to send, the offline bar, the fingerprint
// lock and rows that swipe to reveal actions.
import { onAttStatus } from '../offline/attendance';
import { afterTouch } from '../touch';
import { onScoreStatus } from '../offline/scores';
import { onClockStatus } from '../offline/clock';
import { onLibStatus } from '../offline/library';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Animated, AppState, PanResponder, Platform, Pressable, StyleSheet, TextInput, View } from 'react-native';
import { CameraView, useCameraPermissions, BarcodeType } from 'expo-camera';
import { useNetworkState } from 'expo-network';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { api } from '../api';
import { Button, C, Card, Empty, F, Icon, IconName, Loading, Screen, Text } from '../ui';
import { Badge, Blank, Head, Search } from '../kit';
import { finishScan, haptic, ScanKind, unlockWithBiometrics } from '../native';
import { clearOutbox, discard, flush, Job, onOutbox, retry } from '../outbox';
import { checkBell, openPath, setUnread } from '../push';
import { openUrl } from '../site';
import { tbg, tfg } from '../theme';
import { kept } from '../offline/kept';
import { isOfflineErr, localStudents } from '../offline/students';
import { useAuth } from '../auth';
import { noFees } from './MenuScreen';

// ---------------------------------------------------------------- scanner
const BARS: BarcodeType[] = ['ean13', 'ean8', 'upc_a', 'upc_e', 'code128', 'code39', 'code93', 'itf14', 'codabar'];
const TYPES: Record<ScanKind, BarcodeType[]> = { qr: ['qr'], barcode: BARS, any: ['qr', 'datamatrix', 'pdf417', ...BARS] };

export function ScanScreen({ navigation, route }: any) {
  const { title = 'Scan', hint, kind = 'any' } = (route.params || {}) as { title?: string; hint?: string; kind?: ScanKind };
  const [perm, ask] = useCameraPermissions();
  const [torch, setTorch] = useState(false);
  const [typed, setTyped] = useState('');
  const done = useRef(false);
  const insets = useSafeAreaInsets();
  useEffect(() => { navigation.setOptions({ title }); }, [navigation, title]);
  useEffect(() => () => { if (!done.current) finishScan(null); }, []);
  const give = (code: string) => {
    if (done.current || !code.trim()) return;
    done.current = true;
    haptic.success();
    finishScan(code.trim());
    navigation.goBack();
  };
  const manual = (
    <Card style={{ marginTop: 14 }}>
      <Text style={{ color: C.muted, marginBottom: 8 }}>Or type it</Text>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <TextInput value={typed} onChangeText={setTyped} placeholder={kind === 'qr' ? 'Code' : 'Barcode or ISBN'} placeholderTextColor={C.faint}
          autoCapitalize="characters" onSubmitEditing={() => give(typed)} returnKeyType="done"
          style={{ flex: 1, borderWidth: 1, borderColor: C.line, borderRadius: 12, paddingHorizontal: 12, minHeight: 46, color: C.ink, fontFamily: F.regular, fontSize: 16 }} />
        <Button title="Use" onPress={() => give(typed)} disabled={!typed.trim()} style={{ marginLeft: 8, minHeight: 46 }} />
      </View>
    </Card>
  );
  if (!perm) return <Loading page />;
  if (!perm.granted) {
    return (
      <Screen>
        <Blank icon="camera-outline" title="Camera is off" text="Allow the camera to scan QR codes and barcodes.">
          <Button title={perm.canAskAgain ? 'Allow the camera' : 'Open settings'} icon="camera"
            onPress={() => { perm.canAskAgain ? ask() : require('react-native').Linking.openSettings(); }} />
        </Blank>
        {manual}
      </Screen>
    );
  }
  return (
    <View style={{ flex: 1, backgroundColor: '#000' }}>
      <CameraView style={StyleSheet.absoluteFill} facing="back" enableTorch={torch}
        barcodeScannerSettings={{ barcodeTypes: TYPES[kind] || TYPES.any }}
        onBarcodeScanned={(r) => give(String(r?.data || ''))} />
      <View pointerEvents="none" style={{ flex: 1, alignItems: 'center', justifyContent: 'center' }}>
        <View style={{ width: kind === 'barcode' ? 280 : 240, height: kind === 'barcode' ? 150 : 240, borderRadius: 22, borderWidth: 3, borderColor: '#fff', opacity: 0.9 }} />
        <Text style={{ color: '#fff', marginTop: 18, fontSize: 15, textAlign: 'center', paddingHorizontal: 30 }}>
          {hint || (kind === 'qr' ? 'Point at the QR code' : kind === 'barcode' ? 'Point at the barcode' : 'Point at the code')}
        </Text>
      </View>
      <View style={{ position: 'absolute', left: 16, right: 16, bottom: insets.bottom + 16 }}>
        <View style={{ flexDirection: 'row', justifyContent: 'center', marginBottom: 10 }}>
          <Pressable onPress={() => { haptic.tap(); setTorch((t) => !t); }}
            style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: 'rgba(0,0,0,0.55)', borderRadius: 99, paddingHorizontal: 16, paddingVertical: 10 }}>
            <Icon name={torch ? 'flash' : 'flash-outline'} color="#fff" size={18} />
            <Text style={{ color: '#fff', marginLeft: 6, fontWeight: '700' }}>{torch ? 'Light on' : 'Light'}</Text>
          </Pressable>
        </View>
        {manual}
      </View>
    </View>
  );
}

// ---------------------------------------------------------------- search
type Hit = { key: string; title: string; sub?: string; icon: IconName; open: () => void };
type Group = { title: string; hits: Hit[] };

export function SearchScreen({ navigation, route }: any) {
  const { user } = useAuth();
  const [q, setQ] = useState<string>(route?.params?.q || '');
  useEffect(() => { if (route?.params?.q) setQ(route.params.q); }, [route?.params?.q]);
  const [groups, setGroups] = useState<Group[]>([]);
  const [busy, setBusy] = useState(false);
  const menu = useRef<any[] | null>(null);
  const seq = useRef(0);
  useEffect(() => {
    kept('menu', () => api.get('/staff/menu')).then((raw: any) => { const m = user?.is_teacher && !user?.is_admin ? noFees(raw) : raw; menu.current = (m.sections || []).flatMap((s: any) => s.items.map((i: any) => ({ ...i, section: s.title }))); })
      .catch(() => { menu.current = []; });
  }, []);
  const run = useCallback(async (text: string) => {
    const t = text.trim();
    const n = ++seq.current;
    if (t.length < 2) { setGroups([]); setBusy(false); return; }
    setBusy(true);
    const lc = t.toLowerCase();
    const pages: Hit[] = (menu.current || []).filter((i) => (i.title + ' ' + i.sub + ' ' + i.section).toLowerCase().includes(lc)).slice(0, 6)
      .map((i) => ({ key: 'm' + i.key, title: i.title, sub: i.section, icon: 'apps-outline', open: () => openUrl(navigation, i.url, i.title) }));
    if (n === seq.current) setGroups(pages.length ? [{ title: 'Features', hits: pages }] : []);
    const ask = (url: string, params: any) => api.site(url, params).catch(() => null as any);
    // students: the list kept on the phone answers when there is no connection
    const askStudents = () => api.site('/api/students', { search: t, per_page: 6, page: 1 })
      .catch((e) => (isOfflineErr(e) ? localStudents({ search: t }, 1, 6) : null) as any);
    const [stu, staff, books, prods, apps] = await Promise.all([
      askStudents(), ask('/hr/staff', { q: t }), ask('/library/books', { q: t }),
      ask('/sales/products', { q: t }), ask('/admissions/applicants', { q: t })]);
    if (n !== seq.current) return;
    const out: Group[] = pages.length ? [{ title: 'Features', hits: pages }] : [];
    const add = (title: string, hits: Hit[]) => { if (hits.length) out.push({ title, hits }); };
    add('Students', (stu?.students || []).slice(0, 6).map((x: any) => ({ key: 's' + x.id, title: x.name, icon: 'person-outline' as IconName,
      sub: [x.student_id, x.current_class].filter(Boolean).join(' · '), open: () => navigation.push('Student', { id: x.id, name: x.name }) })));
    add('Staff', (staff?.staff || []).filter((x: any) => (x.full_name + ' ' + x.staff_id).toLowerCase().includes(lc)).slice(0, 6)
      .map((x: any) => ({ key: 'h' + x.id, title: x.full_name, icon: 'id-card-outline' as IconName,
        sub: [x.designation, x.department].filter(Boolean).join(' · '), open: () => openUrl(navigation, x.url, x.full_name) })));
    add('Applicants', (Array.isArray(apps?.rows) ? apps.rows : []).slice(0, 5).map((x: any) => ({ key: 'a' + x.id, title: x.full_name,
      icon: 'people-circle-outline' as IconName, sub: [x.application_no, x.status].filter(Boolean).join(' · '), open: () => openUrl(navigation, x.detail_url, x.full_name) })));
    add('Library books', (books?.books || []).slice(0, 5).map((x: any) => ({ key: 'b' + x.id, title: x.title, icon: 'book-outline' as IconName,
      sub: [x.author, `${x.copies_available ?? 0} of ${x.copies_total ?? 0} in`].filter(Boolean).join(' · '),
      open: () => openUrl(navigation, '/library/books?q=' + encodeURIComponent(x.title), 'Books') })));
    add('Products', (prods?.products || []).slice(0, 5).map((x: any) => ({ key: 'p' + x.id, title: x.name, icon: 'cube-outline' as IconName,
      sub: [x.category, x.stock != null ? `${x.stock} in stock` : ''].filter(Boolean).join(' · '),
      open: () => openUrl(navigation, '/sales/products?q=' + encodeURIComponent(x.name), 'Products') })));
    setGroups(out);
    setBusy(false);
  }, [navigation]);
  useEffect(() => { const h = setTimeout(() => afterTouch(() => run(q)), 350); return () => clearTimeout(h); }, [q, run]);
  return (
    <Screen>
      <Search value={q} onChange={setQ} placeholder="Students, staff, books, products, features…" scan="any" />
      {busy && !groups.length ? <Loading text="Searching…" /> : null}
      {groups.map((g) => (
        <View key={g.title} style={{ marginBottom: 8 }}>
          <Text style={{ fontWeight: '800', color: C.muted, fontSize: 12.5, letterSpacing: 0.6, marginBottom: 6, marginLeft: 4 }}>{g.title.toUpperCase()}</Text>
          <Card style={{ paddingVertical: 2 }}>
            {g.hits.map((h, i) => (
              <Pressable key={h.key} onPress={() => { haptic.tap(); h.open(); }}
                style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }, pressed && { opacity: 0.6 }]}>
                <View style={{ width: 36, height: 36, borderRadius: 11, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                  <Icon name={h.icon} size={18} color={C.brand} />
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }} numberOfLines={1}>{h.title}</Text>
                  {h.sub ? <Text style={{ color: C.muted, fontSize: 13 }} numberOfLines={1}>{h.sub}</Text> : null}
                </View>
                <Icon name="chevron-forward" size={16} color={C.faint} />
              </Pressable>
            ))}
          </Card>
        </View>
      ))}
      {!busy && q.trim().length >= 2 && !groups.length ? <Empty icon="search" text="Nothing found. Try a shorter name or a number." /> : null}
      {q.trim().length < 2 ? <Empty icon="search" text="Type at least two letters. Only what your account may open is searched." /> : null}
    </Screen>
  );
}

// ---------------------------------------------------------------- swipe row
/** A row that slides left to show buttons (e.g. Mark read, Discard). */
export function SwipeRow({ children, actions }: { children: React.ReactNode; actions: { label: string; icon: IconName; color: string; onPress: () => void }[] }) {
  const W = actions.length * 84;
  const x = useRef(new Animated.Value(0)).current;
  const open = useRef(false);
  const to = (v: number) => { open.current = v !== 0; Animated.spring(x, { toValue: v, useNativeDriver: Platform.OS !== 'web', bounciness: 4 }).start(); };
  const pan = useRef(PanResponder.create({
    onMoveShouldSetPanResponder: (_e, g) => Math.abs(g.dx) > 12 && Math.abs(g.dx) > Math.abs(g.dy) * 1.5,
    onPanResponderMove: (_e, g) => x.setValue(Math.max(-W, Math.min(0, (open.current ? -W : 0) + g.dx))),
    onPanResponderRelease: (_e, g) => { const end = (open.current ? -W : 0) + g.dx; if (end < -W / 2) { haptic.tap(); to(-W); } else to(0); },
    onPanResponderTerminate: () => to(open.current ? -W : 0),
  })).current;
  return (
    <View style={{ overflow: 'hidden' }}>
      <View style={{ position: 'absolute', right: 0, top: 0, bottom: 0, flexDirection: 'row' }}>
        {actions.map((a) => (
          <Pressable key={a.label} onPress={() => { to(0); a.onPress(); }}
            style={{ width: 84, backgroundColor: a.color, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name={a.icon} color="#fff" size={20} />
            <Text style={{ color: '#fff', fontSize: 12, fontWeight: '700', marginTop: 3 }}>{a.label}</Text>
          </Pressable>
        ))}
      </View>
      <Animated.View {...pan.panHandlers} style={{ transform: [{ translateX: x }], backgroundColor: C.card }}>{children}</Animated.View>
    </View>
  );
}

// ---------------------------------------------------------------- notifications
const CAT: Record<string, { icon: IconName; tint: string; fg: string }> = {
  success: { icon: 'checkmark-circle', tint: '#ecfdf5', fg: '#047857' },
  warning: { icon: 'alert-circle', tint: '#fffbeb', fg: '#b45309' },
  error: { icon: 'close-circle', tint: '#fff1f2', fg: '#be123c' },
  info: { icon: 'notifications', tint: '#eef2ff', fg: '#4338ca' },
};

export function NotificationsScreen({ navigation }: any) {
  const [d, setD] = useState<any>(null);
  const [err, setErr] = useState('');
  const [loading, setLoading] = useState(false);
  const load = useCallback(async () => {
    setLoading(true); setErr('');
    try { const r: any = await api.site('/api/notifications'); setD(r); setUnread(Number(r.count) || 0); }
    catch (e: any) { setErr(e?.message || 'Could not load notifications.'); } finally { setLoading(false); }
  }, []);
  useEffect(() => { load(); return navigation.addListener('focus', load); }, [navigation, load]);
  const read = async (id: number) => {
    setD((o: any) => o && { ...o, count: Math.max(0, (o.count || 0) - 1), items: o.items.map((x: any) => x.id === id ? { ...x, is_read: true } : x) });
    try { await api.sitePost(`/api/notifications/${id}/read`); } catch { /* shown read anyway */ }
    checkBell(false);
  };
  const readAll = async () => {
    haptic.success();
    try { await api.sitePost('/api/notifications/read-all'); } catch { /* ignore */ }
    load();
  };
  if (!d) return err ? <Screen><Blank icon="cloud-offline-outline" title="Couldn't load" text={err}><Button title="Try again" onPress={load} /></Blank></Screen> : <Loading page />;
  const items: any[] = d.items || [];
  return (
    <Screen refreshing={loading} onRefresh={load}>
      <Head title="Notifications" sub={d.count ? `${d.count} unread · swipe left to mark one read` : 'All caught up'}
        right={d.count ? <Button title="Mark all read" kind="soft" icon="checkmark-done" onPress={readAll} /> : undefined} />
      {!items.length ? <Empty icon="notifications-off-outline" text="No notifications yet." /> : (
        <Card style={{ paddingVertical: 0, paddingHorizontal: 0, overflow: 'hidden' }}>
          {items.map((x, i) => {
            const c = CAT[x.category] || CAT.info;
            return (
              <SwipeRow key={x.id} actions={x.is_read ? [] : [{ label: 'Read', icon: 'checkmark', color: '#059669', onPress: () => read(x.id) }]}>
                <Pressable onPress={() => { if (!x.is_read) read(x.id); if (x.url) openPath(x.url, x.title); }}
                  style={({ pressed }) => [{ flexDirection: 'row', padding: 14, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }, pressed && { opacity: 0.6 }]}>
                  <View style={{ width: 36, height: 36, borderRadius: 11, backgroundColor: tbg(c.tint), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                    <Icon name={c.icon} size={19} color={tfg(c.fg)} />
                  </View>
                  <View style={{ flex: 1 }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: x.is_read ? '500' : '800' }} numberOfLines={2}>{x.title}</Text>
                      {!x.is_read ? <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: C.brand, marginLeft: 8 }} /> : null}
                    </View>
                    {x.body ? <Text style={{ color: C.muted, fontSize: 13.5, marginTop: 2 }} numberOfLines={3}>{x.body}</Text> : null}
                    <Text style={{ color: C.faint, fontSize: 12, marginTop: 4 }}>{x.when}</Text>
                  </View>
                </Pressable>
              </SwipeRow>
            );
          })}
        </Card>
      )}
    </Screen>
  );
}

// ---------------------------------------------------------------- outbox
export function OutboxScreen() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [busy, setBusy] = useState(false);
  useEffect(() => onOutbox(setJobs), []);
  const sendNow = async () => { setBusy(true); const n = await flush(); setBusy(false); if (n) haptic.success(); };
  return (
    <Screen>
      <Head title="Waiting to send" sub="Attendance and scores saved while offline" />
      {!jobs.length ? <Empty icon="cloud-done-outline" text="Everything has been sent." /> : (
        <>
          <Card style={{ paddingVertical: 0, paddingHorizontal: 0, overflow: 'hidden' }}>
            {jobs.map((j, i) => (
              <SwipeRow key={j.id} actions={[
                ...(j.error ? [{ label: 'Retry', icon: 'refresh' as IconName, color: C.brand, onPress: () => retry(j.id) }] : []),
                { label: 'Discard', icon: 'trash-outline' as IconName, color: '#dc2626', onPress: () => discard(j.id) }]}>
                <View style={{ padding: 14, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{j.label}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>Saved {new Date(j.at).toLocaleString()}</Text>
                  {j.error ? <Text style={{ color: C.bad, fontSize: 13, marginTop: 4 }}>Not accepted: {j.error} (swipe left to retry or discard)</Text> : null}
                </View>
              </SwipeRow>
            ))}
          </Card>
          <Button title="Send now" icon="cloud-upload-outline" busy={busy} onPress={sendNow} style={{ marginTop: 6 }} />
          <Button title="Discard all" kind="ghost" onPress={() => clearOutbox()} style={{ marginTop: 8 }} />
        </>
      )}
    </Screen>
  );
}

// ---------------------------------------------------------------- offline bar
/** A thin bar under the status bar: offline, or saves waiting to send. */
export function OfflineBar({ onOpen, onRegisters }: { onOpen: () => void; onRegisters?: () => void }) {
  const net = useNetworkState();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [att, setAtt] = useState(0);
  const insets = useSafeAreaInsets();
  useEffect(() => onOutbox(setJobs), []);
  const [sc, setSc] = useState(0);
  useEffect(() => onAttStatus((s) => setAtt(s.pending)), []);
  useEffect(() => onScoreStatus((s) => setSc(s.pending)), []);
  const [ck, setCk] = useState(0);
  useEffect(() => onClockStatus((s) => setCk(s.pending)), []);
  const [lb, setLb] = useState(0);
  useEffect(() => onLibStatus((s) => setLb(s.pending)), []);
  const off = net.isConnected === false || net.isInternetReachable === false;
  const waiting = jobs.length + att + sc + ck + lb;
  if (!off && !waiting) return null;
  const failed = jobs.some((j) => j.error);
  // Register marks sync by themselves; the outbox screen is for other saves.
  const open = !jobs.length && att + sc + ck + lb && onRegisters ? onRegisters : onOpen;
  return (
    <Pressable onPress={open} style={{ position: 'absolute', left: 16, right: 16, bottom: insets.bottom + 74, zIndex: 50,
      paddingVertical: 9, paddingHorizontal: 14, borderRadius: 14, elevation: 6, shadowColor: '#000', shadowOpacity: 0.2, shadowRadius: 8,
      backgroundColor: off ? '#334155' : failed ? '#b91c1c' : '#b45309', flexDirection: 'row', alignItems: 'center' }}>
      <Icon name={off ? 'cloud-offline-outline' : failed ? 'alert-circle-outline' : 'cloud-upload-outline'} size={16} color="#fff" />
      <Text style={{ color: '#fff', marginLeft: 8, flex: 1, fontSize: 13 }} numberOfLines={1}>
        {off ? `You're offline${waiting ? ` \u00b7 ${waiting} waiting to send` : ' \u00b7 students, registers and scores still work'}`
          : failed ? 'A save was not accepted. Tap to see it.' : `${waiting} change${waiting === 1 ? '' : 's'} waiting to send \u00b7 tap to see`}
      </Text>
      {!off && waiting ? <Badge text={waiting} /> : null}
    </Pressable>
  );
}

// ---------------------------------------------------------------- app lock
const RELOCK_MS = 60000;

/** Covers the app until the fingerprint (or phone PIN) unlocks it; locks again
 *  after a minute in the background. */
export function AppLock({ enabled, label, unlocked }: { enabled: boolean; label: string; unlocked?: boolean }) {
  // `unlocked`: the person just unlocked the offline screen, so don't ask twice.
  const [locked, setLocked] = useState(enabled && !unlocked);
  const away = useRef(0);
  const tryUnlock = useCallback(async () => { if (await unlockWithBiometrics()) { haptic.success(); setLocked(false); } }, []);
  useEffect(() => { if (unlocked) return; setLocked(enabled); if (enabled) tryUnlock(); }, [enabled, tryUnlock]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!enabled) return;
    const sub = AppState.addEventListener('change', (s) => {
      if (s === 'background') away.current = Date.now();
      if (s === 'active' && away.current && Date.now() - away.current > RELOCK_MS) { setLocked(true); tryUnlock(); }
    });
    return () => sub.remove();
  }, [enabled, tryUnlock]);
  if (!locked) return null;
  return (
    <View style={[StyleSheet.absoluteFill, { backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center', padding: 30, zIndex: 99 }]}>
      <View style={{ width: 84, height: 84, borderRadius: 26, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginBottom: 18 }}>
        <Icon name="finger-print" size={44} color={C.brand} />
      </View>
      <Text style={{ fontFamily: F.head, fontSize: 22, color: C.ink, marginBottom: 6 }}>EduSyncra Staff is locked</Text>
      <Text style={{ color: C.muted, textAlign: 'center', marginBottom: 22 }}>Unlock with {label.toLowerCase()} or your phone's PIN.</Text>
      <Button title="Unlock" icon="lock-open-outline" onPress={tryUnlock} style={{ minWidth: 200 }} />
    </View>
  );
}
