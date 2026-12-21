// Working without a connection: the unlock screen when the app opens offline,
// and the "Offline registers" page (what's on the phone, sync, PIN, remove).
import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Image, Pressable, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { haptic } from '../native';
import { Banner, Check, Head, Sheet } from '../kit';
import { Button, C, Card, Empty, F, Field, Icon, Loading, Row, Screen, Stats, Text } from '../ui';
import { checkPin, clearPin, hasPin, setPin, unlockKind, unlockWithDevice, OFFLINE_DAYS } from '../offline/session';
import { classStats, ClassDoc, Meta } from '../offline/attMath';
import { niceDate } from './attendance/common';
import { clearNotes, getClass, getMeta, keptClasses, localToday, onAttStatus, setKept, Status, syncAttendance, wipeAttendance } from '../offline/attendance';
import { vault } from '../offline/vault';

export function ago(ms: number) {
  if (!ms) return 'never';
  const m = Math.round((Date.now() - ms) / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return `${m} min ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h} hour${h === 1 ? '' : 's'} ago`;
  const d = Math.round(h / 24);
  return `${d} day${d === 1 ? '' : 's'} ago`;
}

export function useAttStatus() {
  const [s, setS] = useState<Status | null>(null);
  useEffect(() => onAttStatus(setS), []);
  return s;
}

/** Shown over the app when it opens with no connection. */
export function OfflineLockScreen() {
  const { school, user, daysLeft, unlock, signOut } = useAuth();
  const insets = useSafeAreaInsets();
  const [kind, setKind] = useState<'device' | 'pin' | 'none' | null>(null);
  const [pin, setPinText] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const tryDevice = useCallback(async () => {
    if (await unlockWithDevice()) { haptic.success(); unlock(); }
  }, [unlock]);
  useEffect(() => {
    unlockKind().then((k) => { setKind(k); if (k === 'device') tryDevice(); });
  }, [tryDevice]);
  const submit = async () => {
    setBusy(true); setErr('');
    const r = await checkPin(pin);
    setBusy(false); setPinText('');
    if (r.result === 'ok') { haptic.success(); unlock(); return; }
    haptic.error();
    setErr(r.result === 'locked' ? 'Too many wrong PINs. Connect to the internet and sign in with your password.'
      : `That PIN isn't right. ${r.left} tr${r.left === 1 ? 'y' : 'ies'} left.`);
    if (r.result === 'locked') setKind('none');
  };
  if (!kind) return <Loading />;
  return (
    <View style={{ flex: 1, backgroundColor: C.bg, paddingTop: insets.top + 40, paddingHorizontal: 24 }}>
      <View style={{ alignItems: 'center' }}>
        {school?.logo_url ? <Image source={{ uri: school.logo_url }} style={{ width: 64, height: 64, borderRadius: 16 }} /> : (
          <View style={{ width: 64, height: 64, borderRadius: 20, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="cloud-offline-outline" size={30} color={C.brand} />
          </View>
        )}
        <Text style={{ fontFamily: F.head, fontSize: 22, color: C.ink, marginTop: 16, textAlign: 'center' }}>You're offline</Text>
        <Text style={{ color: C.muted, textAlign: 'center', marginTop: 6, lineHeight: 20 }}>
          {user?.name ? `${user.name} · ` : ''}{school?.name}{'\n'}Unlock to take registers on this phone. They're sent when the internet is back.
        </Text>
        <Text style={{ color: daysLeft <= 5 ? '#b45309' : C.faint, marginTop: 10, fontSize: 12.5 }}>
          {daysLeft} of {OFFLINE_DAYS} offline days left. Connecting resets this.
        </Text>
      </View>
      <View style={{ marginTop: 28 }}>
        {err ? <Banner tone="error" text={err} /> : null}
        {kind === 'device' ? (
          <Button title="Unlock" icon="finger-print" onPress={tryDevice} />
        ) : kind === 'pin' ? (
          <>
            <Field label="App PIN" value={pin} onChangeText={(t) => setPinText(t.replace(/\D/g, '').slice(0, 8))} keyboardType="number-pad"
              secureTextEntry autoFocus onSubmitEditing={submit} placeholder="Your offline PIN" />
            <Button title="Unlock" icon="lock-open-outline" busy={busy} disabled={pin.length < 4} onPress={submit} />
          </>
        ) : (
          <Text style={{ color: C.muted, textAlign: 'center', lineHeight: 20 }}>
            This phone has no screen lock or app PIN, so it can't open offline. Connect to the internet to sign in.
          </Text>
        )}
        <Button title="Sign out" kind="ghost" style={{ marginTop: 18 }} onPress={async () => {
          if (await confirm('Sign out?', 'Registers on this phone that haven\'t been sent will be lost.', 'Sign out')) signOut();
        }} />
      </View>
    </View>
  );
}

/** What this phone keeps for offline use, and the controls for it. */
export function OfflineScreen({ navigation }: any) {
  const { features, offline } = useAuth();
  const st = useAttStatus();
  const [meta, setMeta] = useState<any>(null);
  const [keep, setKeep] = useState<number[] | null>(null);
  const [lock, setLock] = useState<'device' | 'pin' | 'none' | null>(null);
  const [pinOpen, setPinOpen] = useState(false);
  const [size, setSize] = useState(0);
  const load = useCallback(async () => {
    const [m, k, l, z] = await Promise.all([getMeta(), keptClasses(), unlockKind(), vault.size()]);
    setMeta(m); setKeep(k); setLock(l); setSize(z);
  }, []);
  useEffect(() => { load(); }, [load, st?.last_ok, st?.classes]);
  if (!st) return <Loading />;
  if (!features.attendance) return <Screen><Empty icon="cloud-offline-outline" text="Offline registers are for staff who take attendance." /></Screen>;
  const classes: { id: number; name: string }[] = meta?.classes || [];
  const on = (id: number) => (keep ? keep.includes(id) : classes.length <= 6);
  return (
    <Screen refreshing={st.syncing} onRefresh={() => syncAttendance()}>
      <Head title="Offline registers" sub="Take attendance with no internet for up to 30 days" />
      {st.notes.map((n, i) => <Banner key={i} tone={n.tone} text={n.text} onClose={i === 0 ? clearNotes : undefined} />)}
      <Card>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Icon name={st.pending ? 'cloud-upload-outline' : st.ready ? 'cloud-done-outline' : 'cloud-download-outline'} size={26}
            color={st.pending ? '#b45309' : st.ready ? '#15803d' : C.muted} />
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={{ fontFamily: F.bold, color: C.ink, fontSize: 15.5 }}>
              {st.pending ? `${st.pending} mark${st.pending === 1 ? '' : 's'} waiting to send` : st.ready ? 'Ready to work offline' : 'Not downloaded yet'}
            </Text>
            <Text style={{ color: C.muted, marginTop: 2, fontSize: 13 }}>
              {st.ready ? `${st.classes} class${st.classes === 1 ? '' : 'es'} on this phone · synced ${ago(st.last_ok)}` : 'Connect to the internet to download your registers.'}
              {size ? ` · ${(size / 1024).toFixed(0)} KB` : ''}
            </Text>
          </View>
        </View>
        {st.error && st.error !== 'offline' ? <Text style={{ color: '#b91c1c', marginTop: 10 }}>{st.error}</Text> : null}
        <Button title={st.syncing ? 'Syncing…' : offline || st.error === 'offline' ? 'Try to sync' : 'Sync now'} icon="sync" busy={st.syncing}
          style={{ marginTop: 14 }} onPress={async () => { if (await syncAttendance()) haptic.success(); }} />
      </Card>

      {classes.length ? (
        <>
          <Text style={{ fontFamily: F.semi, color: C.muted, fontSize: 12, letterSpacing: 0.6, marginTop: 18, marginBottom: 6, marginLeft: 4 }}>
            CLASSES KEPT ON THIS PHONE
          </Text>
          <Card style={{ paddingVertical: 4 }}>
            {classes.map((c) => (
              <View key={c.id} style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Check label={c.name} value={on(c.id)} onChange={async (v) => { await setKept(c.id, v); load(); }}
                    sub={on(c.id) ? 'Works offline' : 'Online only'} />
                </View>
                {on(c.id) ? (
                  <Pressable hitSlop={8} accessibilityLabel={`${c.name} figures`} onPress={() => navigation.navigate('AttOfflineStats', { assignment_id: c.id })}
                    style={{ padding: 8 }}><Icon name="stats-chart-outline" size={19} color={C.brand} /></Pressable>
                ) : null}
              </View>
            ))}
          </Card>
        </>
      ) : null}

      <Text style={{ fontFamily: F.semi, color: C.muted, fontSize: 12, letterSpacing: 0.6, marginTop: 18, marginBottom: 6, marginLeft: 4 }}>
        OPENING THE APP OFFLINE
      </Text>
      <Card style={{ paddingVertical: 4 }}>
        {lock === 'device' ? (
          <Row icon="finger-print" tint="green" title="Uses your phone's lock" sub="Fingerprint, face or screen lock opens the app offline." />
        ) : lock === 'pin' ? (
          <Row icon="keypad-outline" tint="green" title="App PIN is set" sub="Change or remove it"
            onPress={() => setPinOpen(true)} />
        ) : (
          <Row icon="warning-outline" tint="amber" title="Set an app PIN" sub="This phone has no screen lock. A PIN lets the app open offline."
            onPress={() => setPinOpen(true)} />
        )}
      </Card>
      <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 10, marginHorizontal: 4, lineHeight: 18 }}>
        Registers are kept encrypted on this phone and removed when you sign out. If you and someone else change the same
        student's day, the most recent change is kept and the other person is told. Connect at least once every {OFFLINE_DAYS} days.
      </Text>

      {st.ready ? (
        <Button title="Remove registers from this phone" kind="ghost" icon="trash-outline" style={{ marginTop: 16 }} onPress={async () => {
          const msg = st.pending ? `${st.pending} marks haven't been sent yet and will be lost.` : 'You can download them again any time.';
          if (await confirm('Remove offline registers?', msg, 'Remove')) { await wipeAttendance(); load(); }
        }} />
      ) : null}
      <PinSheet open={pinOpen} has={lock === 'pin'} onClose={() => { setPinOpen(false); load(); }} />
    </Screen>
  );
}

function PinSheet({ open, has, onClose }: { open: boolean; has: boolean; onClose: () => void }) {
  const [a, setA] = useState('');
  const [b, setB] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (open) { setA(''); setB(''); } }, [open]);
  const weak = /^(\d)\1+$/.test(a) || ['1234', '12345', '123456', '0000', '4321'].includes(a);
  return (
    <Sheet open={open} title={has ? 'App PIN' : 'Set an app PIN'} onClose={onClose}>
      <Text style={{ color: C.muted, marginBottom: 10, lineHeight: 19 }}>4 to 8 digits. You'll need it to open the app when there's no internet. After 5 wrong tries only a password sign-in opens it.</Text>
      <Field label="New PIN" value={a} onChangeText={(t) => setA(t.replace(/\D/g, '').slice(0, 8))} keyboardType="number-pad" secureTextEntry />
      <Field label="Type it again" value={b} onChangeText={(t) => setB(t.replace(/\D/g, '').slice(0, 8))} keyboardType="number-pad" secureTextEntry />
      {weak && a.length >= 4 ? <Text style={{ color: '#b45309', marginBottom: 8 }}>Choose a PIN that's harder to guess.</Text> : null}
      <Button title="Save PIN" busy={busy} disabled={a.length < 4 || a !== b || weak} onPress={async () => {
        setBusy(true); await setPin(a); setBusy(false); haptic.success(); onClose();
      }} />
      {has ? <Button title="Remove the PIN" kind="ghost" style={{ marginTop: 8 }} onPress={async () => { await clearPin(); onClose(); }} /> : null}
    </Sheet>
  );
}

/** A slim line in the register: is this class offline-ready, and what's waiting. */
export function OfflineStrip({ kept, onOpen }: { kept: boolean; onOpen: () => void }) {
  const st = useAttStatus();
  if (!st || !kept) return null;
  const waiting = st.pending;
  const tone = st.syncing ? C.muted : waiting ? '#b45309' : '#15803d';
  return (
    <Pressable onPress={onOpen} accessibilityRole="button" accessibilityLabel="Offline registers"
      style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10, paddingHorizontal: 4 }}>
      <Icon name={st.syncing ? 'sync' : waiting ? 'cloud-upload-outline' : 'cloud-done-outline'} size={15} color={tone} />
      <Text style={{ color: tone, fontSize: 12.5, marginLeft: 6, flex: 1 }} numberOfLines={1}>
        {st.syncing ? 'Syncing…' : waiting ? `Works offline · ${waiting} mark${waiting === 1 ? '' : 's'} waiting to send`
          : `Works offline · synced ${ago(st.last_ok)}`}
      </Text>
      <Icon name="chevron-forward" size={14} color={C.faint} />
    </Pressable>
  );
}

/** A class's term figures worked out on the phone from its kept register, so
 *  they're there without a connection (same rules as the website). */
export function AttOfflineStatsScreen({ route, navigation }: any) {
  const id = route?.params?.assignment_id;
  const st = useAttStatus();
  const [data, setData] = useState<{ doc: ClassDoc; meta: Meta } | null | undefined>(undefined);
  useEffect(() => {
    Promise.all([getClass(id), getMeta()]).then(([doc, meta]) => setData(doc && meta ? { doc, meta } : null)).catch(() => setData(null));
  }, [id, st?.last_ok]);
  const stats = useMemo(() => (data ? classStats(data.doc, data.meta, localToday()) : null), [data]);
  if (data === undefined) return <Loading />;
  if (!data || !stats) return <Screen><Empty icon="cloud-offline-outline" text="This class isn't kept on this phone." /></Screen>;
  const { meta, doc } = data;
  const band = (p: number) => (p >= 90 ? '#15803d' : p >= 75 ? C.brand : p >= 50 ? '#b45309' : '#b91c1c');
  const recentUntaken = stats.untaken.slice(-5).reverse();
  return (
    <Screen>
      <Head title={doc.name} sub={`${meta.term?.name || ''} · ${stats.days} school day${stats.days === 1 ? '' : 's'} so far`} />
      {!stats.marked ? (
        <Empty icon="clipboard-outline" text="The register hasn't been taken yet this term, so there are no figures." />
      ) : (
        <>
          <Card>
            <Stats items={[[`${stats.overall}%`, 'Class attendance'], [stats.below.length, `Below ${meta.threshold}%`], [stats.critical.length, `Below ${meta.critical}%`]]} />
            {stats.dist ? (
              <View style={{ flexDirection: 'row', marginTop: 14, height: 10, borderRadius: 99, overflow: 'hidden', backgroundColor: C.soft }}>
                {([['excellent', '#15803d'], ['good', C.brand], ['fair', '#d97706'], ['poor', '#b91c1c']] as const).map(([k, c]) =>
                  stats.dist![k] ? <View key={k} style={{ flex: stats.dist![k], backgroundColor: c }} /> : null)}
              </View>
            ) : null}
            {stats.dist ? (
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>
                {stats.dist.excellent} excellent · {stats.dist.good} good · {stats.dist.fair} fair · {stats.dist.poor} poor
              </Text>
            ) : null}
          </Card>
          {recentUntaken.length ? (
            <Banner tone="warn" text={`Register not taken on ${stats.untaken.length} school day${stats.untaken.length === 1 ? '' : 's'}, most recently ${recentUntaken.map((d) => niceDate(d)).join(', ')}.`} />
          ) : null}
          <Text style={{ fontFamily: F.semi, color: C.muted, fontSize: 12, letterSpacing: 0.6, marginTop: 14, marginBottom: 6, marginLeft: 4 }}>
            STUDENTS, LOWEST FIRST
          </Text>
          <Card style={{ paddingVertical: 4 }}>
            {stats.students.map((x) => (
              <View key={x.enrollment_id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: C.line }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.bold, color: C.ink }} numberOfLines={1}>{x.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12 }}>{x.present} of {x.opened} sessions{x.absent_days ? ` · absent ${x.absent_days} day${x.absent_days === 1 ? '' : 's'}` : ''}</Text>
                </View>
                <Text style={{ fontFamily: F.head, fontSize: 16, color: band(x.pct) }}>{x.pct}%</Text>
              </View>
            ))}
          </Card>
        </>
      )}
      <Button title="Take the register" icon="checkbox-outline" kind="soft" style={{ marginTop: 14 }}
        onPress={() => navigation.navigate('AttMark', { assignment_id: id })} />
    </Screen>
  );
}
