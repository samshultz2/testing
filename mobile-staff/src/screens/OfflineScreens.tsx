// Working without a connection: the unlock screen when the app opens offline,
// and the "Offline registers" page (what's on the phone, sync, PIN, remove).
import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Image, Pressable, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { haptic } from '../native';
import { Banner, Check, Head, Sheet } from '../kit';
import { Button, C, Card, Empty, F, Field, Icon, IconName, Loading, Row, Screen, Stats, Text } from '../ui';
import { checkPin, clearPin, hasPin, setPin, unlockKind, unlockWithDevice, OFFLINE_DAYS } from '../offline/session';
import { classStats, ClassDoc, Meta } from '../offline/attMath';
import { niceDate } from './attendance/common';
import { clearNotes, getClass, getMeta, localToday, offlineClassIds, onAttStatus, setKept, Status, syncAttendance, wipeAttendance } from '../offline/attendance';
import { vault } from '../offline/vault';
import { clearLibNotes, LibStatus, onLibStatus, syncLibrary, wipeLibrary } from '../offline/library';
import { clearClockNotes, ClockStatus, onClockStatus, syncClock, wipeClock } from '../offline/clock';
import { clearScoreNotes, getScoreMeta, offlineKeys, onScoreStatus, ScoreMeta, ScoreStatus, setSheetKept, syncScores, wipeScores } from '../offline/scores';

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
  if (!kind) return <Loading page />;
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

const Label = ({ children }: { children: string }) => (
  <Text style={{ fontFamily: F.semi, color: C.muted, fontSize: 12, letterSpacing: 0.6, marginTop: 18, marginBottom: 6, marginLeft: 4 }}>{children}</Text>
);

/** One kind of offline work: what's on the phone, what's waiting, last sync. */
function StatusCard({ icon, title, ready, pending, unit, kept, keptUnit, last, error, empty }: {
  icon: IconName; title: string; ready: boolean; pending: number; unit: string; kept: number; keptUnit: string; last: number; error: string; empty: string;
}) {
  const tone = pending ? '#b45309' : ready ? '#15803d' : C.muted;
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }}>
      <View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }}>
        <Icon name={icon} size={20} color={C.brand} />
      </View>
      <View style={{ flex: 1, marginLeft: 12 }}>
        <Text style={{ fontFamily: F.bold, color: C.ink, fontSize: 15 }}>{title}</Text>
        <Text style={{ color: tone, marginTop: 2, fontSize: 13 }}>
          {pending ? `${pending} ${unit}${pending === 1 ? '' : 's'} waiting to send` : ready ? `${kept} ${keptUnit}${kept === 1 ? '' : 's'} on this phone · synced ${ago(last)}` : empty}
        </Text>
        {error && error !== 'offline' ? <Text style={{ color: '#b91c1c', marginTop: 2, fontSize: 12.5 }}>{error}</Text> : null}
      </View>
      <Icon name={pending ? 'cloud-upload-outline' : ready ? 'cloud-done-outline' : 'cloud-download-outline'} size={20} color={tone} />
    </View>
  );
}

export function useScoreStatus() {
  const [s, setS] = useState<ScoreStatus | null>(null);
  useEffect(() => onScoreStatus(setS), []);
  return s;
}

/** What this phone keeps for offline use, and the controls for it. */
export function OfflineScreen({ navigation }: any) {
  const { features, offline } = useAuth();
  const st = useAttStatus();
  const sc = useScoreStatus();
  const [ck, setCk] = useState<ClockStatus | null>(null);
  useEffect(() => onClockStatus(setCk), []);
  const [lb, setLb] = useState<LibStatus | null>(null);
  useEffect(() => onLibStatus(setLb), []);
  const [meta, setMeta] = useState<any>(null);
  const [keep, setKeep] = useState<number[] | null>(null);
  const [smeta, setSmeta] = useState<ScoreMeta | null>(null);
  const [skeep, setSkeep] = useState<string[] | null>(null);
  const [lock, setLock] = useState<'device' | 'pin' | 'none' | null>(null);
  const [pinOpen, setPinOpen] = useState(false);
  const [size, setSize] = useState(0);
  const [showAll, setShowAll] = useState(false);
  const load = useCallback(async () => {
    const [m, sm, l, z] = await Promise.all([getMeta(), getScoreMeta(), unlockKind(), vault.size()]);
    // the same rule the sync uses: your own classes and subjects, plus any you chose
    const [k, sk] = await Promise.all([m ? offlineClassIds(m) : null, sm ? offlineKeys(sm) : null]);
    setMeta(m); setKeep(k); setSmeta(sm); setSkeep(sk); setLock(l); setSize(z);
  }, []);
  useEffect(() => { load(); }, [load, st?.last_ok, st?.classes, sc?.last_ok, sc?.sheets]);
  if (!st || !sc) return <Loading page />;
  const doAtt = !!features.attendance, doSc = !!features.scores, doLib = !!features.library_desk;
  if (!doAtt && !doSc && !doLib) return <Screen><Empty icon="cloud-offline-outline" text="Nothing in your work runs offline yet." /></Screen>;
  const classes: { id: number; name: string; mine?: boolean }[] = meta?.classes || [];
  const on = (id: number) => (keep ? keep.includes(id) : classes.length <= 6);
  const sheets = smeta?.sheets || [];
  const son = (k: string) => (skeep ? skeep.includes(k) : sheets.length <= 12);
  const shownSheets = showAll || sheets.length <= 8 ? sheets : sheets.filter((x) => son(x.key)).concat(sheets.filter((x) => !son(x.key)).slice(0, Math.max(0, 8 - sheets.filter((x) => son(x.key)).length)));
  const syncing = st.syncing || sc.syncing || !!lb?.syncing;
  const notes = [...(doAtt ? st.notes : []), ...(doSc ? sc.notes : []), ...(ck?.notes || []), ...(doLib && lb ? lb.notes : [])].sort((a, b) => b.at - a.at);
  const waiting = (doAtt ? st.pending : 0) + (doSc ? sc.pending : 0) + (ck?.pending || 0) + (doLib && lb ? lb.pending : 0);
  const syncAll = async () => {
    const r = await Promise.all([doAtt ? syncAttendance() : true, doSc ? syncScores({ full: true }) : true, syncClock(), doLib ? syncLibrary({ full: true }) : true]);
    if (r.every(Boolean)) haptic.success();
  };
  return (
    <Screen refreshing={syncing} onRefresh={syncAll}>
      <Head title="Working offline" sub={`Keep working with no internet for up to ${OFFLINE_DAYS} days`} />
      {notes.map((n, i) => <Banner key={i} tone={n.tone} text={n.text} onClose={i === 0 ? () => { clearNotes(); clearScoreNotes(); clearClockNotes(); clearLibNotes(); } : undefined} />)}
      <Card style={{ paddingVertical: 4 }}>
        {doAtt ? <StatusCard icon="checkbox-outline" title="Registers" ready={st.ready} pending={st.pending} unit="mark" kept={st.classes} keptUnit="class"
          last={st.last_ok} error={st.error} empty="Connect to the internet to download your registers." /> : null}
        {doSc ? <StatusCard icon="create-outline" title="Score sheets" ready={sc.ready} pending={sc.pending} unit="score" kept={sc.sheets} keptUnit="sheet"
          last={sc.last_ok} error={sc.error} empty="Connect to the internet to download your score sheets." /> : null}
        {doLib && lb ? <StatusCard icon="library-outline" title="Library desk" ready={lb.ready} pending={lb.pending} unit="change" kept={lb.books} keptUnit="book"
          last={lb.last_ok} error={lb.error} empty="Connect to the internet to download the library." /> : null}
        {ck?.pending ? (
          <Row icon="time-outline" tint="cyan" title={`${ck.pending} clock ${ck.pending === 1 ? 'tap' : 'taps'} waiting`}
            sub="Recorded at the time you tapped, once it reaches the school." />
        ) : null}
        <Button title={syncing ? 'Syncing…' : offline || st.error === 'offline' || sc.error === 'offline' ? 'Try to sync' : 'Sync now'} icon="sync" busy={syncing}
          style={{ marginTop: 6, marginBottom: 10 }} onPress={syncAll} />
        {size ? <Text style={{ color: C.faint, fontSize: 12, textAlign: 'center', marginBottom: 8 }}>{(size / 1024).toFixed(0)} KB on this phone</Text> : null}
      </Card>

      {doLib && lb?.ready ? (
        <Card style={{ paddingVertical: 4, marginBottom: 4 }}>
          <Row icon="library-outline" tint="amber" title="Open the library desk" sub="Lend and take back books, online or not" onPress={() => navigation.navigate('LibDesk')} />
        </Card>
      ) : null}

      {doAtt && classes.length ? (
        <>
          <Label>REGISTERS KEPT ON THIS PHONE</Label>
          <Card style={{ paddingVertical: 4 }}>
            {classes.map((c) => (
              <View key={c.id} style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Check label={c.name} value={on(c.id)} onChange={async (v) => { await setKept(c.id, v); load(); }}
                    sub={`${c.mine ? 'Your class · ' : ''}${on(c.id) ? 'Works offline' : 'Online only'}`} />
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

      {doSc && sheets.length ? (
        <>
          <Label>SCORE SHEETS KEPT ON THIS PHONE</Label>
          <Card style={{ paddingVertical: 4 }}>
            {shownSheets.map((x) => (
              <Check key={x.key} label={`${x.subject} · ${x.class_name}`} value={son(x.key)}
                onChange={async (v) => { await setSheetKept(x.key, v); load(); }}
                sub={`${x.mine ? 'Your subject · ' : ''}${x.columns.length} column${x.columns.length === 1 ? '' : 's'} · ${son(x.key) ? 'works offline' : 'online only'}`} />
            ))}
            {shownSheets.length < sheets.length ? (
              <Pressable onPress={() => setShowAll(true)} style={{ paddingVertical: 12, alignItems: 'center' }}>
                <Text style={{ color: C.brand, fontFamily: F.semi }}>Show all {sheets.length} sheets</Text>
              </Pressable>
            ) : null}
          </Card>
          {smeta?.locked ? <Text style={{ color: C.bad, fontSize: 12.5, marginTop: 6, marginHorizontal: 4 }}>This term's results are published, so scores can't be changed.</Text> : null}
        </>
      ) : null}

      <Label>OPENING THE APP OFFLINE</Label>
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
        Everything is kept encrypted on this phone and removed when you sign out. If you and someone else change the same
        mark or score, the most recent change is kept and the other person is told. Connect at least once every {OFFLINE_DAYS} days.
      </Text>

      {st.ready || sc.ready || lb?.ready ? (
        <Button title="Remove offline work from this phone" kind="ghost" icon="trash-outline" style={{ marginTop: 16 }} onPress={async () => {
          const msg = waiting ? `${waiting} change${waiting === 1 ? " hasn't" : "s haven't"} been sent yet and will be lost.` : 'You can download it again any time.';
          if (await confirm('Remove offline work?', msg, 'Remove')) { await Promise.all([wipeAttendance(), wipeScores(), wipeClock(), wipeLibrary()]); load(); }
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

/** The same strip for a score sheet. */
export function ScoreStrip({ kept, onOpen }: { kept: boolean; onOpen: () => void }) {
  const st = useScoreStatus();
  if (!st || !kept) return null;
  const waiting = st.pending;
  const tone = st.syncing ? C.muted : waiting ? '#b45309' : '#15803d';
  return (
    <Pressable onPress={onOpen} accessibilityRole="button" accessibilityLabel="Offline score sheets"
      style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10, paddingHorizontal: 4 }}>
      <Icon name={st.syncing ? 'sync' : waiting ? 'cloud-upload-outline' : 'cloud-done-outline'} size={15} color={tone} />
      <Text style={{ color: tone, fontSize: 12.5, marginLeft: 6, flex: 1 }} numberOfLines={1}>
        {st.syncing ? 'Syncing…' : waiting ? `Works offline · ${waiting} score${waiting === 1 ? '' : 's'} waiting to send`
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
  if (data === undefined) return <Loading page />;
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
