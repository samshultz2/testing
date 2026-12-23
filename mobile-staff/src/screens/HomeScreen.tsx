import React, { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, AppState, Image, Pressable, ScrollView, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { api, ApiError, Form } from '../api';
import { clockLocal, loadClock, onClockStatus } from '../offline/clock';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { confirm } from '../confirm';
import AppUpdateBar from '../components/AppUpdateBar';
import BranchSwitcher from '../components/BranchSwitcher';
import { StudentPhoto } from './students/common';
import { C, Card, F, Icon, IconBox, IconName, naira, nairaShort, Row, Screen, Text, TINT, Tint } from '../ui';
import { tbg, tfg, DARK } from '../theme';
import { haptic } from '../native';
import { onUnread } from '../push';
import { scanAnything } from '../scanActions';
import { useKeptLoad } from '../offline/kept';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const WD = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const mins = (hm?: string | null) => { const [h, m] = String(hm || '').split(':').map(Number); return isNaN(h) ? null : h * 60 + (m || 0); };
const weekday = () => (new Date().getDay() + 6) % 7;      // Monday = 0

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
}

/** My timetable: today's periods, and the next school day's (for evenings and weekends).
 *  The last copy shows at once; today and the time then come from the phone's clock. */
function shapeToday(t: any) {
  const now = new Date();
  const day = t._kept ? weekday() : t.clock?.weekday ?? weekday();
  const on = (d: number) => (t.slots || []).map((s: any) => ({ ...s, cell: t.grid?.[`${d}_${s.id}`] })).filter((s: any) => s.cell);
  let nextDay = (day + 1) % 7; let next: any[] = [];
  for (let i = 1; i <= 7; i++) {
    const d = (day + i) % 7; const p = on(d);
    if (p.length) { nextDay = d; next = p; break; }
  }
  return { day, periods: on(day), minutes: t._kept ? now.getHours() * 60 + now.getMinutes() : t.clock?.minutes ?? 0, total: t.period_count || 0, nextDay, next };
}
function useToday(enabled: boolean) {
  return useKeptLoad<any, ReturnType<typeof shapeToday>>(enabled ? 'tt_mine' : null,
    async () => (enabled ? api.web('timetable/mine') : null), [enabled], shapeToday);
}

function useOverview(enabled: boolean, fees: boolean) {
  return useKeptLoad<any>(enabled ? 'home_over' + (fees ? '_f' : '') : null, async () => {
    if (!enabled) return null;
    const [stats, fin] = await Promise.all([
      api.web('stats'), fees ? api.web('finance').catch(() => null) : Promise.resolve(null)]);
    return { stats, fin };
  }, [enabled, fees]);
}

/** Students' birthdays today and this week (the website dashboard's own widget). */
function useBirthdays(enabled: boolean) {
  return useKeptLoad<any>(enabled ? 'home_bdays' : null, async () => {
    if (!enabled) return null;
    const d = await api.site('/api/dashboard/widget/people');
    return { today: (d.birthdays_today || []) as any[], week: (d.birthdays_week || []) as any[] };
  }, [enabled]);
}

function HeaderIcon({ icon, label, onPress, badge }: { icon: IconName; label: string; onPress: () => void; badge?: number }) {
  return (
    <Pressable onPress={() => { haptic.tap(); onPress(); }} hitSlop={6} accessibilityLabel={label}
      style={({ pressed }) => [{ width: 42, height: 42, borderRadius: 21, backgroundColor: C.card, alignItems: 'center', justifyContent: 'center', marginLeft: 8,
        shadowColor: '#0f172a', shadowOpacity: 0.06, shadowRadius: 10, shadowOffset: { width: 0, height: 3 }, elevation: 1 }, pressed && { opacity: 0.6 }]}>
      <Icon name={icon} size={20} color={C.ink} />
      {badge ? (
        <View style={{ position: 'absolute', top: -5, right: -5, minWidth: 19, height: 19, borderRadius: 10, backgroundColor: '#e11d48', alignItems: 'center', justifyContent: 'center',
          paddingHorizontal: 4, borderWidth: 2, borderColor: C.bg }}>
          <Text style={{ color: '#fff', fontSize: 10, fontFamily: F.bold }}>{badge > 99 ? '99+' : badge}</Text>
        </View>
      ) : null}
    </Pressable>
  );
}

function Head({ title, action, onAction }: { title: string; action?: string; onAction?: () => void }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 20, marginBottom: 10, paddingHorizontal: 2 }}>
      <Text style={{ color: C.ink, fontFamily: F.headSemi, fontSize: 17, letterSpacing: -0.2 }}>{title}</Text>
      {action ? (
        <Text onPress={onAction} suppressHighlighting style={{ color: C.brand, fontFamily: F.bold, fontSize: 13, backgroundColor: C.soft, paddingHorizontal: 12, paddingVertical: 5, borderRadius: 99, overflow: 'hidden' }}>{action}</Text>
      ) : null}
    </View>
  );
}

export default function HomeScreen({ navigation }: any) {
  const [bell, setBell] = useState(0);
  useEffect(() => onUnread(setBell), []);
  const { user, school, features: f, offline, daysLeft } = useAuth();
  const today = useToday(!!f.timetable);
  const noFeesHere = !!user?.is_teacher && !user?.is_admin;      // teachers see no fee figures
  const over = useOverview(!!f.dashboard, !!f.fees && !noFeesHere);
  const clock = useLoad(() => loadClock().catch(() => null), []);
  // A clock tap saved offline has reached the school: show the school's record.
  const ckPending = useRef(0);
  useEffect(() => onClockStatus((s) => { if (ckPending.current && !s.pending) clock.reload(); ckPending.current = s.pending; }), []); // eslint-disable-line react-hooks/exhaustive-deps
  const pulse = useKeptLoad<any>('home_pulse', () => api.get('/staff/home/pulse'), []);
  const bdays = useBirthdays(!!(f.students || f.dashboard));
  const first = (user?.name || '').split(' ')[0] || 'there';
  const reload = () => { today.reload(); over.reload(); clock.reload(); bdays.reload(); pulse.reload(); };
  // Fresh figures when coming back (e.g. after recording a payment or marking the register).
  const ref = useRef(reload); ref.current = reload;
  useEffect(() => {
    let first = true;
    return navigation.addListener('focus', () => { if (first) { first = false; return; } ref.current(); });
  }, [navigation]);
  // Opening the app again (e.g. the next morning) brings today's clock-in and lessons up to date.
  const cref = useRef(() => {}); cref.current = () => { clock.reload(); today.reload(); };
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => { if (st === 'active') cref.current(); });
    return () => sub.remove();
  }, []);

  const st = over.data?.stats; const fin = over.data?.fin;
  const d = new Date();
  const attention: { key: string; title: string; sub: string; count: number; icon: IconName; tint: Tint; go: () => void }[] = [];
  if (fin && Number(fin.defaulter_count)) {
    attention.push({ key: 'fees', title: 'Fees owing', sub: `${fin.defaulter_count} students · ${nairaShort(fin.outstanding)} outstanding`, count: Number(fin.defaulter_count),
      icon: 'wallet-outline', tint: 'amber', go: () => navigation.navigate('FinDefaulters') });
  }
  const LOOK: Record<string, [IconName, Tint]> = {
    absent: ['warning-outline', 'rose'], reports: ['flag-outline', 'indigo'], scores: ['create-outline', 'orange'],
    staff_clock: ['time-outline', 'cyan'], library: ['library-outline', 'amber'], applicants: ['person-add-outline', 'green'],
  };
  for (const a of (pulse.data?.attention || []) as any[]) {
    const [icon, tint] = LOOK[a.key] || ['alert-circle-outline', 'violet'];
    attention.push({ key: a.key, title: a.title, sub: a.sub, count: a.count, icon, tint,
      go: () => navigation.navigate(a.screen, a.params || {}) });
  }

  // Teachers (who are not also admins) see no fee shortcuts.
  const teacherOnly = !!user?.is_teacher && !user?.is_admin;
  const actions: [boolean | undefined, string, IconName, Tint, () => void][] = [
    [f.attendance && user?.is_teacher, 'My\nclass', 'school-outline', 'violet', () => navigation.navigate('MyClass')],
    [f.attendance, 'Take\nattendance', 'checkbox-outline', 'green', () => navigation.navigate('AttMark')],
    [f.scores, 'Enter\nscores', 'create-outline', 'indigo', () => navigation.navigate('Scores')],
    [f.record_payment && !teacherOnly, 'Record\npayment', 'wallet-outline', 'amber', () => navigation.navigate('FinRecord')],
    [f.fees && !f.record_payment && !teacherOnly, 'Fees and\nbalances', 'wallet-outline', 'amber', () => navigation.navigate('Fees')],
    [f.post_notice, 'Send\nnotice', 'megaphone-outline', 'rose', () => navigation.navigate('NewNotice')],
    [f.notices, 'Notices', 'newspaper-outline', 'orange', () => navigation.navigate('Notices')],
    [f.messages, 'Message\nparents', 'chatbubbles-outline', 'sky', () => navigation.navigate('Compose')],
    [f.results, 'Results', 'ribbon-outline', 'violet', () => navigation.navigate(offline ? 'ResOffline' : 'ResultsWorkflow')],
    [f.timetable, 'Timetable', 'calendar-outline', 'cyan', () => navigation.navigate('Timetable')],
    [f.attendance, 'Attendance\nreports', 'stats-chart-outline', 'green', () => navigation.navigate('Attendance')],
    [true, 'Scan a\ncode', 'scan-outline', 'slate', () => scanAnything(navigation)],
  ];

  const tt = today.data;
  const schoolDay = clock.data?.can_clock ? !!clock.data.school_day : weekday() < 5;
  const showTomorrow = !!tt && (!schoolDay || (!!tt.periods.length && tt.minutes >= tt.periods[tt.periods.length - 1].m1));
  const slots: any[] = tt ? (showTomorrow ? tt.next : tt.periods) : [];
  const nothing = !Object.entries(f).some(([k, v]) => v && !['self_service', 'dashboard'].includes(k));

  return (
    <Screen top refreshing={(today.loading && !!today.data) || (over.loading && !!over.data) || (clock.loading && !!clock.data)} onRefresh={reload}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 18 }}>
        {school?.logo_url ? (
          <Image source={{ uri: school.logo_url }} style={{ width: 42, height: 42, borderRadius: 13, backgroundColor: tbg('#fff'), marginRight: 10 }} resizeMode="contain" />
        ) : <View style={{ marginRight: 10 }}><IconBox name="school" tint="indigo" size={42} /></View>}
        <View style={{ flex: 1, minWidth: 0 }}>
          <Text style={{ fontFamily: F.bold, fontSize: 15, color: C.ink }} numberOfLines={1}>{school?.name || 'My school'}</Text>
          <BranchSwitcher navigation={navigation} compact />
        </View>
        <HeaderIcon icon="search" label="Search everything" onPress={() => navigation.navigate('Search')} />
        <HeaderIcon icon="notifications-outline" label="Notifications" badge={bell} onPress={() => navigation.navigate('Notifications')} />
      </View>

      {offline ? (
        <View style={{ backgroundColor: tbg('#1e293b'), borderRadius: 18, padding: 16, marginBottom: 16 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
            <Icon name="cloud-offline-outline" size={20} color="#fff" />
            <Text style={{ color: '#fff', fontFamily: F.bold, fontSize: 15.5, marginLeft: 8, flex: 1 }}>You're offline</Text>
            <Text style={{ color: '#cbd5e1', fontSize: 12 }}>{daysLeft} day{daysLeft === 1 ? '' : 's'} left</Text>
          </View>
          <Text style={{ color: '#cbd5e1', marginTop: 6, lineHeight: 19 }}>
            {f.attendance || f.scores || f.library_desk ? `${[f.attendance && 'Registers', f.scores && 'score sheets', f.library_desk && 'the library desk'].filter(Boolean).join(', ').replace(/^./, (c) => c.toUpperCase())} kept on this phone still work. Everything is sent when the internet is back.` : 'Some pages need the internet. The app reconnects by itself.'}
          </Text>
          {f.attendance ? (
            <Pressable onPress={() => navigation.navigate('AttMark')} accessibilityRole="button"
              style={{ backgroundColor: '#fff', borderRadius: 12, paddingVertical: 10, alignItems: 'center', marginTop: 12 }}>
              <Text style={{ color: '#0f172a', fontFamily: F.bold }}>Take the register</Text>
            </Pressable>
          ) : f.library_desk ? (
            <Pressable onPress={() => navigation.navigate('LibDesk')} accessibilityRole="button"
              style={{ backgroundColor: '#fff', borderRadius: 12, paddingVertical: 10, alignItems: 'center', marginTop: 12 }}>
              <Text style={{ color: '#0f172a', fontFamily: F.bold }}>Open the library desk</Text>
            </Pressable>
          ) : null}
        </View>
      ) : null}

      <View style={{ marginBottom: 16, paddingHorizontal: 2 }}>
        <Text style={{ color: C.muted, fontFamily: F.medium, fontSize: 13.5 }}>
          {`${DAYS[weekday()]}, ${d.getDate()} ${MONTHS[d.getMonth()]}`}
        </Text>
        <Text style={{ color: C.ink, fontFamily: F.head, fontSize: 28, letterSpacing: -0.8, marginTop: 2 }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.7}>{greeting()}, {first}</Text>
        <Text style={{ color: C.muted, fontSize: 14, marginTop: 3 }} numberOfLines={1}>
          {[user?.role_label, fin?.selected_term].filter(Boolean).join(' · ')}
        </Text>
      </View>

      <NowCard clock={clock.data} reloadClock={clock.reload} tt={tt} schoolDay={schoolDay} f={f} navigation={navigation}
        mini={f.dashboard && st ? [[String(st.total_students ?? 0), 'students'], [Math.round(st.average_attendance || 0) + '%', 'attendance'],
          [String(attention.length), 'to check']] : null} />

      <AppUpdateBar school={school} />

      {!nothing ? (
        <>
          <Head title="Quick actions" action="Menu" onAction={() => navigation.navigate('All')} />
          <Tile style={{ flexDirection: 'row', flexWrap: 'wrap', paddingHorizontal: 6, paddingVertical: 10 }}>
            {actions.filter((a) => a[0]).slice(0, 8).map(([, label, icon, tint, go]) => (
              <Pressable key={label} onPress={() => { haptic.tap(); go(); }} accessibilityRole="button" accessibilityLabel={label.replace('\n', ' ')}
                style={({ pressed }) => [{ width: '25%', alignItems: 'center', paddingVertical: 8 }, pressed && { opacity: 0.6 }]}>
                <View style={{ width: 50, height: 50, borderRadius: 17, backgroundColor: tbg(TINT[tint][0]), alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name={icon} size={23} color={tfg(TINT[tint][1])} />
                </View>
                <Text style={{ color: C.slate, fontFamily: F.medium, fontSize: 11.5, lineHeight: 15, textAlign: 'center', marginTop: 6 }} numberOfLines={2}>{label}</Text>
              </Pressable>
            ))}
          </Tile>
        </>
      ) : null}

      {f.dashboard && st ? (
        <>
          <Head title="School at a glance" action={f.attendance ? 'Insights' : undefined} onAction={() => navigation.navigate('AttAnalytics')} />
          <View style={{ flexDirection: 'row', gap: 10, marginBottom: 10 }}>
            <StudentsTile st={st} onPress={f.students ? () => navigation.navigate(navigation.getState()?.routeNames?.includes('Students') ? 'Students' : 'StudentsList') : undefined} />
            <AttendanceTile st={st} pulse={pulse.data} onPress={f.attendance ? () => navigation.navigate('Attendance') : undefined} />
          </View>
          {fin ? <FeesCard fin={fin} onOpen={() => navigation.navigate('FinHome')} onOwing={() => navigation.navigate('FinDefaulters')} /> : null}
          {pulse.data?.week ? <WeekChart week={pulse.data.week} /> : null}
        </>
      ) : null}

      {attention.length ? (
        <>
          <Head title="Needs your attention" />
          <Tile style={{ paddingVertical: 0, paddingHorizontal: 0, overflow: 'hidden' }}>
            {attention.map((a, i) => (
              <Pressable key={a.key} onPress={() => { haptic.tap(); a.go(); }} accessibilityRole="button" accessibilityLabel={`${a.title}: ${a.count}. ${a.sub}`}
                style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', padding: 14, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }, pressed && { opacity: 0.6 }]}>
                <IconBox name={a.icon} tint={a.tint} size={40} />
                <View style={{ flex: 1, marginLeft: 12, minWidth: 0 }}>
                  <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 14.5 }} numberOfLines={1}>{a.title}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={1}>{a.sub}</Text>
                </View>
                <View style={{ minWidth: 28, height: 26, borderRadius: 9, paddingHorizontal: 7, backgroundColor: tbg(TINT[a.tint][0]), alignItems: 'center', justifyContent: 'center', marginLeft: 8 }}>
                  <Text style={{ color: tfg(TINT[a.tint][1]), fontFamily: F.head, fontSize: 13 }}>{a.count}</Text>
                </View>
                <Icon name="chevron-forward" size={17} color={C.faint} style={{ marginLeft: 6 }} />
              </Pressable>
            ))}
          </Tile>
        </>
      ) : null}

      {tt && tt.total && (slots.length || !showTomorrow) ? (
        <>
          <Head title={showTomorrow ? `${DAYS[tt.nextDay]}’s classes` : 'Your day'} action="Full week" onAction={() => navigation.navigate('Timetable')} />
          {slots.length ? (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -16, marginBottom: 4 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 10 }}>
              {slots.map((p: any) => {
                const now = !showTomorrow && tt.minutes >= p.m0 && tt.minutes < p.m1;
                const done = !showTomorrow && tt.minutes >= p.m1;
                return (
                  <View key={p.id} style={{ width: 150, borderRadius: 18, padding: 12, opacity: done ? 0.55 : 1,
                    backgroundColor: now ? C.soft : C.card, borderWidth: DARK ? 1 : 0, borderColor: C.line }}>
                    <Text style={{ color: now ? C.brand : C.muted, fontFamily: F.semi, fontSize: 11.5 }} numberOfLines={1}>{now ? 'NOW · ' : ''}{p.start} – {p.end}</Text>
                    <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 14.5, marginTop: 6 }} numberOfLines={1}>{p.cell.name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={1}>{p.cell.klass}</Text>
                  </View>
                );
              })}
            </ScrollView>
          ) : <Tile><Text style={{ color: C.muted }}>No periods today.</Text></Tile>}
        </>
      ) : null}

      {bdays.data && (bdays.data.today.length || bdays.data.week.length) ? <Birthdays data={bdays.data} navigation={navigation} /> : null}

      {nothing ? (
        <Card>
          <Row title="Nothing to show yet" sub="Your account has no school areas turned on. Ask your administrator to give you access."
            icon="lock-closed" tint="slate" />
        </Card>
      ) : null}
    </Screen>
  );
}

/** A plain rounded panel (card colour, thin border, soft shadow in light mode). */
function Tile({ children, style, onPress, label }: { children: React.ReactNode; style?: any; onPress?: () => void; label?: string }) {
  const base = { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 10,
    ...(DARK ? { borderWidth: 1, borderColor: C.line } : { shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 14, shadowOffset: { width: 0, height: 4 }, elevation: 1 }) };
  if (!onPress) return <View style={[base, style]}>{children}</View>;
  return (
    <Pressable onPress={() => { haptic.tap(); onPress(); }} accessibilityRole="button" accessibilityLabel={label}
      style={({ pressed }) => [base, style, pressed && { opacity: 0.7 }]}>{children}</Pressable>
  );
}

function TileHead({ icon, tint, title }: { icon: IconName; tint: Tint; title: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
      <View style={{ width: 26, height: 26, borderRadius: 9, backgroundColor: tbg(TINT[tint][0]), alignItems: 'center', justifyContent: 'center', marginRight: 7 }}>
        <Icon name={icon} size={15} color={tfg(TINT[tint][1])} />
      </View>
      <Text style={{ color: C.muted, fontFamily: F.semi, fontSize: 12.5, flexShrink: 1 }} numberOfLines={1}>{title}</Text>
    </View>
  );
}

const big = { fontFamily: F.head, fontSize: 27, color: C.ink, letterSpacing: -0.5, marginTop: 10 } as const;

function StudentsTile({ st, onPress }: { st: any; onPress?: () => void }) {
  const boys = Number(st.male_students || 0); const girls = Number(st.female_students || 0);
  const all = boys + girls || 1;
  return (
    <Tile style={{ flex: 1, marginBottom: 0 }} onPress={onPress} label={`${st.total_students} students: ${boys} boys, ${girls} girls`}>
      <TileHead icon="people-outline" tint="violet" title="Students" />
      <Text style={big}>{st.total_students ?? 0}</Text>
      <View style={{ flexDirection: 'row', height: 8, borderRadius: 8, overflow: 'hidden', marginTop: 10, backgroundColor: C.line }}>
        <View style={{ width: `${(boys / all) * 100}%`, backgroundColor: '#60a5fa' }} />
        <View style={{ width: `${(girls / all) * 100}%`, backgroundColor: '#f472b6' }} />
      </View>
      <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }} numberOfLines={1}>
        <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 12 }}>{boys}</Text> boys   <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 12 }}>{girls}</Text> girls
      </Text>
    </Tile>
  );
}

function AttendanceTile({ st, pulse, onPress }: { st: any; pulse: any; onPress?: () => void }) {
  const marked = ((pulse?.week || []) as any[]).filter((w) => w.pct != null);
  const thisWeek = marked.length ? marked.reduce((n, w) => n + w.pct, 0) / marked.length : null;
  const last = pulse?.last_week;
  const delta = thisWeek != null && last != null ? Math.round(thisWeek - last) : null;
  return (
    <Tile style={{ flex: 1, marginBottom: 0 }} onPress={onPress} label={`Attendance ${Math.round(st.average_attendance || 0)}% this term`}>
      <TileHead icon="checkbox-outline" tint="green" title="Attendance" />
      <Text style={big}>{Math.round(st.average_attendance || 0)}%</Text>
      <View style={{ height: 8, borderRadius: 8, overflow: 'hidden', marginTop: 10, backgroundColor: C.line }}>
        <LinearGradient colors={['#34d399', '#059669']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={{ width: `${Math.min(100, Math.round(st.average_attendance || 0))}%`, height: '100%' }} />
      </View>
      <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }} numberOfLines={1}>this term</Text>
      {thisWeek != null ? (
        <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }} numberOfLines={1}>
          {delta != null ? (
            <Text style={{ color: delta >= 0 ? C.good : C.bad, fontFamily: F.bold, fontSize: 12 }}>{delta >= 0 ? '▲' : '▼'} {Math.abs(delta)}% </Text>
          ) : null}
          {delta != null ? 'vs last week' : `${Math.round(thisWeek)}% this week`}
        </Text>
      ) : null}
    </Tile>
  );
}

function WeekChart({ week }: { week: { label: string; pct: number | null; today: boolean }[] }) {
  if (!week.some((w) => w.pct != null)) return null;
  return (
    <Tile>
      <TileHead icon="trending-up" tint="indigo" title="Attendance this week" />
      <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 104, marginTop: 12, gap: 10 }}>
        {week.map((w) => (
          <View key={w.label} style={{ flex: 1, alignItems: 'center', justifyContent: 'flex-end', height: '100%' }}
            accessibilityLabel={`${w.label}: ${w.pct == null ? 'not marked' : Math.round(w.pct) + '%'}`}>
            <Text style={{ color: w.today ? C.brand : C.muted, fontFamily: F.semi, fontSize: 10.5, marginBottom: 4 }}>
              {w.pct == null ? '–' : `${Math.round(w.pct)}%`}
            </Text>
            <View style={{ width: '100%', height: w.pct == null ? 4 : Math.max(6, (w.pct / 100) * 64), borderTopLeftRadius: 8, borderTopRightRadius: 8,
              borderBottomLeftRadius: 4, borderBottomRightRadius: 4, overflow: 'hidden', backgroundColor: w.today && w.pct != null ? 'transparent' : C.soft }}>
              {w.today && w.pct != null ? <LinearGradient colors={['#818cf8', '#4f46e5']} style={{ flex: 1 }} /> : null}
            </View>
            <Text style={{ color: w.today ? C.brand : C.muted, fontFamily: w.today ? F.bold : F.regular, fontSize: 11.5, marginTop: 6 }}>{w.label}</Text>
          </View>
        ))}
      </View>
    </Tile>
  );
}

/** The card at the top: clock in first thing on a school day, then the lesson
 *  you're teaching (or the next one), and a calm summary when there's no school. */
function NowCard({ clock, reloadClock, tt, schoolDay, f, navigation, mini }:
  { clock: any; reloadClock: () => any; tt: any; schoolDay: boolean; f: any; navigation: any; mini: [string, string][] | null }) {
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const a = clock?.can_clock ? clock.clock_action : null;
  const t = clock?.today;
  const tap = async () => {
    if (a === 'out' && !(await confirm('Clock out now?', `It's ${clock.now}. You can't clock back in today after this.`, 'Clock out'))) return;
    setBusy(true); setMsg(null);
    const saveHere = async () => {
      const at = await clockLocal(a === 'out' ? 'out' : 'in');
      setMsg({ ok: true, text: `Clocked ${a === 'out' ? 'out' : 'in'} at ${at} on this phone. It will be sent to the school when you're back online.` });
      await reloadClock();
    };
    try {
      // Taps already waiting go first, so this one follows them in order.
      if (clock?.waiting || clock?.offline) await saveHere();
      else { const r = await api.webPost('me/clock', new Form({})); setMsg({ ok: true, text: r.message || 'Done.' }); await reloadClock(); }
    } catch (e: any) {
      if (e instanceof ApiError && e.code === 'offline') await saveHere();
      else setMsg({ ok: false, text: e.message || 'Could not reach the school. Try again.' });
    } finally { setBusy(false); }
  };
  const periods: any[] = tt?.periods || [];
  const m = tt?.minutes ?? 0;
  const cur = periods.find((p) => m >= p.m0 && m < p.m1);
  const next = periods.find((p) => p.m0 > m);
  const status = (t?.status === 'Late' ? `late${t.minutes_late ? ` · ${t.minutes_late} min` : ''}` : 'on time')
    + (clock?.waiting ? ' · not sent yet' : '');

  let label: string; let labelIcon: IconName | 'dot' = 'dot'; let title: string; let sub = ''; let progress: [number, string, string, string] | null = null;
  const buttons: { text: string; icon: IconName; go: () => void; primary?: boolean; busy?: boolean }[] = [];
  if (a === 'in' && schoolDay) {
    const late = (mins(clock.now) ?? 0) - (mins(clock.late_time) ?? 99999);
    label = "You haven't clocked in"; labelIcon = 'finger-print';
    title = 'Clock in to start your day';
    sub = clock.late_time ? (late > 0 ? `It's ${clock.now} · ${late} min past resumption (${clock.late_time})` : `It's ${clock.now} · resumption is ${clock.late_time}`) : `It's ${clock.now}`;
    buttons.push({ text: 'Clock in now', icon: 'time-outline', go: tap, primary: true, busy });
  } else if (schoolDay) {
    label = a === 'out' ? `Clocked in at ${t?.clock_in} · ${status}` : a === 'done' ? `Done · in ${t?.clock_in}, out ${t?.clock_out}` : 'School day';
    if (cur) {
      title = `${cur.cell.name} · ${cur.cell.klass}`;
      sub = `Now until ${cur.end}${next ? ` · then ${next.cell.name}, ${next.cell.klass}` : ''}`;
      progress = [Math.min(1, (m - cur.m0) / Math.max(1, cur.m1 - cur.m0)), cur.start, `${Math.max(0, cur.m1 - m)} min left`, cur.end];
    } else if (next) {
      title = `Next: ${next.cell.name} · ${next.cell.klass}`;
      sub = `${next.start} – ${next.end} · in ${next.m0 - m} min`;
    } else if (periods.length) {
      title = 'No more classes today'; sub = `You had ${periods.length} ${periods.length === 1 ? 'period' : 'periods'} today`;
    } else {
      title = 'Have a good day'; sub = tt?.total ? 'No classes on your timetable today' : '';
    }
    if (f.attendance) buttons.push({ text: 'Take register', icon: 'checkbox-outline', go: () => navigation.navigate('AttMark'), primary: true });
    if (a === 'out') buttons.push({ text: 'Clock out', icon: 'log-out-outline', go: tap, busy });
    else if (f.timetable) buttons.push({ text: 'My week', icon: 'calendar-outline', go: () => navigation.navigate('Timetable') });
  } else {
    const wkend = weekday() >= 5;
    label = clock?.reason && !wkend ? `No school today · ${clock.reason}` : 'No school today'; labelIcon = 'moon-outline';
    title = wkend ? `Enjoy your ${DAYS[weekday()]}` : 'Enjoy the break';
    if (tt?.next?.length) {
      const p = tt.next[0];
      sub = `${DAYS[tt.nextDay]}: ${tt.next.length} ${tt.next.length === 1 ? 'period' : 'periods'} · first at ${p.start}, ${p.cell.name} ${p.cell.klass}`;
    }
    if (a === 'out') buttons.push({ text: 'Clock out', icon: 'log-out-outline', go: tap, busy, primary: true });
  }
  const showMini = !schoolDay && !!mini;
  return (
    <LinearGradient colors={['#1c1a3a', '#0d0c1d']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }}
      style={{ borderRadius: 26, padding: 20, marginBottom: 6, overflow: 'hidden' }}>
      {/* the logo's glow: violet top-right, cyan bottom-left */}
      <LinearGradient colors={['rgba(109,93,252,0.55)', 'rgba(109,93,252,0)']} start={{ x: 1, y: 0 }} end={{ x: 0.35, y: 0.75 }}
        style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />
      <LinearGradient colors={['rgba(34,211,238,0.22)', 'rgba(34,211,238,0)']} start={{ x: 0, y: 1 }} end={{ x: 0.45, y: 0.45 }}
        style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0 }} />
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {labelIcon === 'dot'
          ? <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: a === 'out' || a === 'done' ? '#4ade80' : 'rgba(255,255,255,0.6)', marginRight: 7 }} />
          : <Icon name={labelIcon} size={15} color="#fff" style={{ marginRight: 6, opacity: 0.85 }} />}
        <Text style={{ color: 'rgba(255,255,255,0.85)', fontFamily: F.semi, fontSize: 11.5, letterSpacing: 0.6, flexShrink: 1 }} numberOfLines={1}>{label.toUpperCase()}</Text>
      </View>
      <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 21, marginTop: 8 }} numberOfLines={2}>{title}</Text>
      {sub ? <Text style={{ color: 'rgba(255,255,255,0.85)', fontSize: 13.5, marginTop: 3 }} numberOfLines={2}>{sub}</Text> : null}
      {progress ? (
        <>
          <View style={{ height: 6, borderRadius: 6, backgroundColor: 'rgba(255,255,255,0.2)', marginTop: 14, overflow: 'hidden' }}>
            <LinearGradient colors={['#8B7CFF', '#22D3EE']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={{ width: `${progress[0] * 100}%`, height: '100%', borderRadius: 6 }} />
          </View>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: 6 }}>
            {progress.slice(1).map((x, i) => <Text key={i} style={{ color: 'rgba(255,255,255,0.8)', fontSize: 12 }}>{x as string}</Text>)}
          </View>
        </>
      ) : null}
      {showMini ? (
        <View style={{ flexDirection: 'row', gap: 10, marginTop: 14 }}>
          {mini!.map(([v, l]) => (
            <View key={l} style={{ flex: 1, backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.18)', borderRadius: 14, paddingVertical: 9, paddingHorizontal: 11 }}>
              <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 18 }}>{v}</Text>
              <Text style={{ color: 'rgba(255,255,255,0.8)', fontSize: 11.5 }} numberOfLines={1}>{l}</Text>
            </View>
          ))}
        </View>
      ) : null}
      {buttons.length ? (
        <View style={{ flexDirection: 'row', gap: 8, marginTop: 14 }}>
          {buttons.map((b) => (
            <Pressable key={b.text} onPress={() => { haptic.tap(); b.go(); }} disabled={b.busy} accessibilityRole="button" accessibilityLabel={b.text}
              style={({ pressed }) => [{ flex: 1, minHeight: 48, borderRadius: 16, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 8 },
                b.primary ? { backgroundColor: '#fff' } : { backgroundColor: 'rgba(255,255,255,0.10)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)' },
                (pressed || b.busy) && { opacity: 0.8 }]}>
              {b.busy ? <ActivityIndicator color={b.primary ? '#15132b' : '#fff'} /> : (
                <>
                  <Icon name={b.icon} size={18} color={b.primary ? '#15132b' : '#fff'} />
                  <Text style={{ color: b.primary ? '#15132b' : '#fff', fontFamily: F.bold, fontSize: 14.5, marginLeft: 7 }} numberOfLines={1}>{b.text}</Text>
                </>
              )}
            </Pressable>
          ))}
        </View>
      ) : null}
      {msg ? <Text style={{ color: msg.ok ? '#fff' : '#fecaca', fontSize: 13, marginTop: 10, fontFamily: F.semi }}>{msg.text}</Text> : null}
    </LinearGradient>
  );
}

/** Birthdays today (ringed) and in the next six days, as a row of photos; tap for the profile. */
function Birthdays({ data, navigation }: { data: { today: any[]; week: any[] }; navigation: any }) {
  const now = new Date();
  const dayOf = (label: string) => {
    const [dd, mon] = String(label || '').split(' ');
    const mi = SHORT.indexOf(mon);
    if (mi < 0) return label;
    let y = now.getFullYear();
    if (mi < now.getMonth() - 6) y += 1;      // late December, looking at early January
    return WD[new Date(y, mi, Number(dd)).getDay()];
  };
  const rows = [...data.today.map((s) => ({ ...s, now: true })), ...data.week.map((s) => ({ ...s, now: false }))];
  return (
    <>
      <Head title={data.today.length ? `🎂 Birthdays · ${data.today.length} today` : '🎂 Birthdays this week'} />
      <Tile style={{ paddingHorizontal: 0 }}>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 12, gap: 8 }}>
          {rows.map((s, i) => {
            const age = s.age != null ? Number(s.age) + (s.now ? 0 : 1) : null;
            return (
              <Pressable key={`${s.id}-${i}`} accessibilityRole="button"
                accessibilityLabel={`${s.full_name}${s.class_name ? ', ' + s.class_name : ''}, ${s.now ? 'today' : s.date_label}${age ? `, turns ${age}` : ''}`}
                onPress={() => { haptic.tap(); if (s.id) navigation.navigate('Student', { id: s.id, name: s.full_name }); }}
                style={({ pressed }) => [{ width: 136, alignItems: 'center', paddingVertical: 12, paddingHorizontal: 8, borderRadius: 18,
                  backgroundColor: s.now ? tbg('#fdf2f8') : tbg('#f6f7fb') }, pressed && { opacity: 0.6 }]}>
                <View style={{ padding: 3, borderRadius: 34, borderWidth: 2, borderColor: s.now ? '#f472b6' : 'transparent' }}>
                  <StudentPhoto id={s.id} photo={s.photo_url} name={s.full_name} gender={s.gender} size={52} />
                  {s.now ? <Text style={{ position: 'absolute', right: -4, bottom: -4, fontSize: 16 }}>🎉</Text> : null}
                </View>
                <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 13, marginTop: 7, textAlign: 'center', lineHeight: 17 }} numberOfLines={2}>{s.full_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12, marginTop: 2, textAlign: 'center' }} numberOfLines={1}>{s.class_name || 'No class'}</Text>
                <View style={{ marginTop: 7, paddingHorizontal: 9, paddingVertical: 3, borderRadius: 99, backgroundColor: s.now ? tbg('#fce7f3') : C.card }}>
                  <Text style={{ color: s.now ? tfg('#db2777') : C.slate, fontSize: 11.5, fontFamily: F.bold }} numberOfLines={1}>
                    {s.now ? 'Today' : `${dayOf(s.date_label)} ${s.date_label}`}
                  </Text>
                </View>
                {/* The age on its own line, so a long date never cuts it off */}
                {age ? <Text style={{ color: s.now ? tfg('#db2777') : C.muted, fontSize: 12, fontFamily: F.semi, marginTop: 4 }} numberOfLines={1}>turns {age}</Text> : null}
              </Pressable>
            );
          })}
        </ScrollView>
      </Tile>
    </>
  );
}

/** Term fees at a glance: short amounts that never wrap, a progress bar, tap for exact figures. */
function FeesCard({ fin, onOpen, onOwing }: { fin: any; onOpen: () => void; onOwing: () => void }) {
  const [exact, setExact] = useState(false);
  const collected = Number(fin.collected || 0);
  const outstanding = Number(fin.outstanding || 0);
  const total = Number(fin.payable_total || 0) || collected + outstanding;
  const rate = Math.max(0, Math.min(100, Number(fin.rate ?? (total ? (collected / total) * 100 : 0))));
  const money = exact ? naira : nairaShort;
  return (
    <Tile>
      <Pressable onPress={() => { haptic.tap(); setExact((x) => !x); }} accessibilityRole="button"
        accessibilityLabel={`Fees: ${naira(collected)} collected of ${naira(total)}, ${Math.round(rate)}% paid. Tap for ${exact ? 'short' : 'exact'} amounts`}>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <View style={{ flex: 1 }}><TileHead icon="wallet-outline" tint="amber" title={`Fees · ${fin.selected_term || 'this term'}`} /></View>
          <View style={{ backgroundColor: C.soft, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3 }}>
            <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 12 }}>{Math.round(rate)}% paid</Text>
          </View>
        </View>
        <View style={{ flexDirection: 'row', alignItems: 'baseline', marginTop: 8, flexWrap: 'wrap' }}>
          <Text style={{ fontFamily: F.head, fontSize: 27, color: C.ink, letterSpacing: -0.5, marginRight: 6 }}
            numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{money(collected)}</Text>
          <Text style={{ color: C.muted, fontSize: 13 }} numberOfLines={1}>collected of {money(total)}</Text>
        </View>
        <View style={{ height: 10, borderRadius: 999, backgroundColor: C.line, marginTop: 10, overflow: 'hidden' }}>
          <LinearGradient colors={['#10b981', '#059669']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={{ width: `${rate}%`, height: '100%', borderRadius: 999 }} />
        </View>
      </Pressable>
      <View style={{ height: 1, backgroundColor: C.line, marginVertical: 12 }} />
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Pressable onPress={onOpen} style={{ flex: 1 }} accessibilityRole="button" accessibilityLabel="Open finance overview">
          <Text style={{ color: C.muted, fontSize: 12 }}>Outstanding</Text>
          <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink, marginTop: 2 }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{money(outstanding)}</Text>
        </Pressable>
        <View style={{ width: 1, alignSelf: 'stretch', backgroundColor: C.line, marginHorizontal: 12 }} />
        <Pressable onPress={onOwing} style={{ flex: 1 }} accessibilityRole="button" accessibilityLabel="Open who owes">
          <Text style={{ color: C.muted, fontSize: 12 }}>Students owing</Text>
          <Text style={{ fontFamily: F.head, fontSize: 18, color: fin.defaulter_count ? C.warn : C.good, marginTop: 2 }}>{fin.defaulter_count ?? 0} ›</Text>
        </Pressable>
      </View>
    </Tile>
  );
}
