import React, { useEffect, useRef, useState } from 'react';
import { AppState, Image, Pressable, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import AppUpdateBar from '../components/AppUpdateBar';
import ClockCard from '../components/ClockCard';
import BranchSwitcher from '../components/BranchSwitcher';
import {
  Avatar, C, Card, F, Grid, Hero, HeroChips, HeroText, HeroTitle, Icon, IconBox, IconName, naira, nairaShort, Row, Screen, Section, Stats, Text, Tile,
} from '../ui';
import { tbg, tfg, tbd } from '../theme';
import { haptic } from '../native';
import { onUnread } from '../push';
import { scanAnything } from '../scanActions';

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
}

/** Today's periods from "My timetable" (only when the person teaches). */
function useToday(enabled: boolean) {
  return useLoad(async () => {
    if (!enabled) return null;
    const t = await api.web('timetable/mine');
    const day = t.clock?.weekday ?? ((new Date().getDay() + 6) % 7);
    const periods = (t.slots || []).map((s: any) => ({ ...s, cell: t.grid?.[`${day}_${s.id}`] }))
      .filter((s: any) => s.cell);
    return { day, periods, minutes: t.clock?.minutes ?? 0, total: t.period_count || 0 };
  }, [enabled]);
}

function useOverview(enabled: boolean, fees: boolean) {
  return useLoad(async () => {
    if (!enabled) return null;
    const [stats, fin] = await Promise.all([
      api.web('stats'), fees ? api.web('finance').catch(() => null) : Promise.resolve(null)]);
    return { stats, fin };
  }, [enabled, fees]);
}

/** Students' birthdays today and this week (the website dashboard's own widget). */
function useBirthdays(enabled: boolean) {
  return useLoad(async () => {
    if (!enabled) return null;
    const d = await api.site('/api/dashboard/widget/people').catch(() => null);
    if (!d) return null;
    return { today: (d.birthdays_today || []) as any[], week: (d.birthdays_week || []) as any[] };
  }, [enabled]);
}

function HeaderIcon({ icon, label, onPress, badge }: { icon: IconName; label: string; onPress: () => void; badge?: number }) {
  return (
    <Pressable onPress={() => { haptic.tap(); onPress(); }} hitSlop={6} accessibilityLabel={label}
      style={({ pressed }) => [{ width: 40, height: 40, borderRadius: 12, backgroundColor: C.card, alignItems: 'center', justifyContent: 'center', marginLeft: 8,
        borderWidth: 1, borderColor: C.line }, pressed && { opacity: 0.6 }]}>
      <Icon name={icon} size={20} color={C.ink} />
      {badge ? (
        <View style={{ position: 'absolute', top: -4, right: -4, minWidth: 18, height: 18, borderRadius: 9, backgroundColor: '#dc2626', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 4 }}>
          <Text style={{ color: '#fff', fontSize: 10.5, fontWeight: '800' }}>{badge > 99 ? '99+' : badge}</Text>
        </View>
      ) : null}
    </Pressable>
  );
}

export default function HomeScreen({ navigation }: any) {
  const [bell, setBell] = useState(0);
  useEffect(() => onUnread(setBell), []);
  const { user, school, features: f } = useAuth();
  const today = useToday(!!f.timetable);
  const over = useOverview(!!f.dashboard, !!f.fees);
  const clock = useLoad(() => api.get('/staff/me/today').catch(() => null), []);
  const bdays = useBirthdays(!!(f.students || f.dashboard));
  const first = (user?.name || '').split(' ')[0] || 'there';
  const reload = () => { today.reload(); over.reload(); clock.reload(); bdays.reload(); };
  // Fresh figures when coming back (e.g. after recording a payment or marking the register).
  const ref = useRef(reload); ref.current = reload;
  useEffect(() => {
    let first = true;
    return navigation.addListener('focus', () => { if (first) { first = false; return; } ref.current(); });
  }, [navigation]);
  // Opening the app again (e.g. the next morning) brings today's clock-in up to date.
  const cref = useRef(clock.reload); cref.current = clock.reload;
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => { if (st === 'active') cref.current(); });
    return () => sub.remove();
  }, []);
  const tiles: [boolean | undefined, string, any, any, string, string][] = [
    [f.attendance, 'Attendance', 'checkbox', 'green', 'Registers, reports and follow-ups', 'Attendance'],
    [f.scores, 'Scores', 'create', 'indigo', 'Enter CA and exam scores', 'Scores'],
    [f.results, 'Results', 'ribbon', 'rose', 'Broadsheets, comments, report cards', 'ResultsWorkflow'],
    [f.timetable, 'Timetable', 'calendar', 'cyan', 'Your periods this week', 'Timetable'],
    [f.students, 'Students', 'people', 'violet', 'Profiles, filters, imports and ID cards', 'Students'],
    [f.fees, 'Fees', 'wallet', 'amber', f.record_payment ? 'Balances and payments' : 'Balances', 'Fees'],
    [f.notices, 'Notices', 'megaphone', 'orange', 'School announcements', 'Notices'],
    [f.messages, 'Messages', 'chatbubbles', 'sky', 'Message parents', 'Messages'],
  ];
  const st = over.data?.stats; const fin = over.data?.fin;
  return (
    <Screen top refreshing={(today.loading && !!today.data) || (over.loading && !!over.data) || (clock.loading && !!clock.data)} onRefresh={reload}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 18 }}>
        {school?.logo_url ? (
          <Image source={{ uri: school.logo_url }} style={{ width: 42, height: 42, borderRadius: 12, backgroundColor: tbg('#fff'), marginRight: 10 }} resizeMode="contain" />
        ) : <View style={{ marginRight: 10 }}><IconBox name="school" tint="slate" size={42} /></View>}
        <Text style={{ flex: 1, fontFamily: F.head, fontSize: 17, color: C.ink }} numberOfLines={1}>{school?.name || 'My school'}</Text>
        <HeaderIcon icon="search" label="Search everything" onPress={() => navigation.navigate('Search')} />
        <HeaderIcon icon="scan" label="Scan a code" onPress={() => scanAnything(navigation)} />
        <HeaderIcon icon="notifications-outline" label="Notifications" badge={bell} onPress={() => navigation.navigate('Notifications')} />
      </View>
      <BranchSwitcher navigation={navigation} />

      <ClockCard data={clock.data} reload={clock.reload} />

      <Hero>
        <HeroTitle>{greeting()}, {first} 👋</HeroTitle>
        <HeroText>{user?.role_label}{school?.name ? ' · ' + school.name : ''}</HeroText>
        <HeroChips items={[
          ...(today.data ? [[today.data.periods.length, today.data.periods.length === 1 ? 'period today' : 'periods today'] as [number, string]] : []),
          [new Date().getDate(), `${new Date().toLocaleString('en-GB', { month: 'short' })} · ${DAYS[today.data?.day ?? ((new Date().getDay() + 6) % 7)]}`],
        ]} />
      </Hero>

      <AppUpdateBar school={school} />

      {f.dashboard && st ? (
        <>
          <Section title="School today" />
          <Card>
            <Stats items={[[st.total_students ?? 0, 'students'], [Math.round(st.average_attendance || 0) + '%', 'attendance'],
              [st.male_students ?? 0, 'boys'], [st.female_students ?? 0, 'girls']]} />
          </Card>
          {fin ? <FeesCard fin={fin} onOpen={() => navigation.navigate('FinHome')} onOwing={() => navigation.navigate('FinDefaulters')} /> : null}
        </>
      ) : null}

      {bdays.data ? <BirthdaysCard data={bdays.data} navigation={navigation} /> : null}

      <Grid>
        {tiles.filter((t) => t[0]).map(([, title, icon, tint, sub, screen]) => (
          <Tile key={title} icon={icon} tint={tint} title={title} sub={sub} onPress={() => navigation.navigate(screen)} />
        ))}
      </Grid>

      {today.data && today.data.total ? (
        <>
          <Section title={`Today · ${DAYS[today.data.day]}`} action="Full week" onAction={() => navigation.navigate('Timetable')} />
          <Card style={{ paddingVertical: 6 }}>
            {today.data.periods.length ? today.data.periods.map((p: any, i: number) => {
              const now = today.data!.minutes >= p.m0 && today.data!.minutes < p.m1;
              return (
                <View key={p.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10,
                  borderBottomWidth: i < today.data!.periods.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9') }}>
                  <Text style={{ width: 96, color: tfg(now ? C.brand : C.muted), fontSize: 13, fontWeight: '600' }}>{p.start}–{p.end}</Text>
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink, fontWeight: '600' }}>{p.cell.name}</Text>
                    <Text style={{ color: C.muted, fontSize: 13 }}>{p.cell.klass}</Text>
                  </View>
                  {now ? <Text style={{ color: C.brand, fontSize: 12, fontWeight: '700' }}>NOW</Text> : null}
                </View>
              );
            }) : <Text style={{ color: C.muted, paddingVertical: 10 }}>No periods today.</Text>}
          </Card>
        </>
      ) : null}

      <Row title="Menu" sub="Every area your account can use" icon="grid" tint="indigo" onPress={() => navigation.navigate('All')} />

      {!Object.entries(f).some(([k, v]) => v && !['self_service', 'dashboard'].includes(k)) ? (
        <Card>
          <Row title="Nothing to show yet" sub="Your account has no school areas turned on. Ask your administrator to give you access."
            icon="lock-closed" tint="slate" />
        </Card>
      ) : null}
    </Screen>
  );
}

/** Birthdays today (highlighted) and in the next six days; tap a name for the profile. */
function BirthdaysCard({ data, navigation }: { data: { today: any[]; week: any[] }; navigation: any }) {
  const [all, setAll] = useState(false);
  const rows = [...data.today.map((s) => ({ ...s, now: true })), ...data.week.map((s) => ({ ...s, now: false }))];
  const shown = all ? rows : rows.slice(0, 5);
  return (
    <>
      <Section title={data.today.length ? `🎂 Birthdays · ${data.today.length} today` : '🎂 Birthdays this week'} />
      <Card style={{ paddingVertical: 4 }}>
        {rows.length ? shown.map((s, i) => {
          const age = s.age != null ? Number(s.age) + (s.now ? 0 : 1) : null;
          return (
            <Pressable key={`${s.id}-${i}`} accessibilityRole="button"
              onPress={() => { haptic.tap(); if (s.id) navigation.navigate('Student', { url: `/students/${s.id}` }); }}
              style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, paddingHorizontal: s.now ? 8 : 0,
                marginHorizontal: s.now ? -8 : 0, borderRadius: s.now ? 10 : 0, backgroundColor: s.now ? tbg('#fef3c7') : 'transparent',
                borderBottomWidth: !s.now && i < shown.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
              <Avatar name={s.full_name} size={34} />
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={{ color: C.ink, fontWeight: '600' }} numberOfLines={1}>{s.full_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>
                  {s.now ? 'Today' : s.date_label}{age ? ` · turns ${age}` : ''}
                </Text>
              </View>
              {s.now ? <Text style={{ fontSize: 18 }}>🎉</Text> : <Icon name="chevron-forward" size={16} color={C.muted} />}
            </Pressable>
          );
        }) : <Text style={{ color: C.muted, paddingVertical: 10 }}>No birthdays in the next 7 days.</Text>}
        {rows.length > 5 ? (
          <Pressable onPress={() => setAll((x) => !x)} style={{ paddingVertical: 10, alignItems: 'center' }}>
            <Text style={{ color: C.brand, fontWeight: '700' }}>{all ? 'Show fewer' : `Show all ${rows.length}`}</Text>
          </Pressable>
        ) : null}
      </Card>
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
    <Card>
      <Pressable onPress={() => { haptic.tap(); setExact((x) => !x); }} accessibilityRole="button"
        accessibilityLabel={`Fees: ${naira(collected)} collected of ${naira(total)}, ${Math.round(rate)}% paid. Tap for ${exact ? 'short' : 'exact'} amounts`}>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Text style={{ flex: 1, color: C.muted, fontSize: 13 }} numberOfLines={1}>Fees · {fin.selected_term}</Text>
          <View style={{ backgroundColor: C.soft, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 3 }}>
            <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 12 }}>{Math.round(rate)}% paid</Text>
          </View>
        </View>
        <View style={{ flexDirection: 'row', alignItems: 'baseline', marginTop: 8, flexWrap: 'wrap' }}>
          <Text style={{ fontFamily: F.head, fontSize: 28, color: C.ink, letterSpacing: -0.3, marginRight: 6 }}
            numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{money(collected)}</Text>
          <Text style={{ color: C.muted, fontSize: 13 }} numberOfLines={1}>collected of {money(total)}</Text>
        </View>
        <View style={{ height: 10, borderRadius: 999, backgroundColor: C.line, marginTop: 12, overflow: 'hidden' }}>
          <View style={{ width: `${rate}%`, height: '100%', borderRadius: 999, backgroundColor: C.good }} />
        </View>
        <Text style={{ color: C.faint, fontSize: 11, marginTop: 6 }}>{exact ? 'Tap for short amounts' : 'Tap for exact amounts'}</Text>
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
          <Text style={{ fontFamily: F.head, fontSize: 18, color: fin.defaulter_count ? C.warn : C.good, marginTop: 2 }}>{fin.defaulter_count ?? 0}</Text>
        </Pressable>
        <Pressable onPress={onOpen} hitSlop={10} accessibilityLabel="Open finance">
          <Icon name="chevron-forward" size={18} color={C.faint} />
        </Pressable>
      </View>
    </Card>
  );
}
