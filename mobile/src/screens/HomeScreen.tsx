import React, { useEffect, useState } from 'react';
import { Image, Pressable, ScrollView, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useFocusEffect } from '@react-navigation/native';
import { api, getBaseUrl, getToken } from '../api';
import { useAuth } from '../auth';
import { useSavedFn, warm, warmSaved } from '../useSaved';
import AppUpdateBar from '../components/AppUpdateBar';
import { vault } from '../offline/vault';
import { aheadDays, doneToday, streak } from '../offline/study';
import { useOnline, useStudyStatus } from './OfflineStudyScreen';
import { unreadUpdates } from './UpdatesScreen';
import {
  Avatar, C, Card, Empty, ErrorBox, F, Group, Icon, IconBox, IconName, Loading, Row, Screen, Section, Text, TINT, Tint,
} from '../ui';
import { tbd, tbg, tfg } from '../theme';

const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const HOME = 'home_cache';

function greeting() {
  const h = new Date().getHours();
  return h < 12 ? 'Good morning' : h < 17 ? 'Good afternoon' : 'Good evening';
}

/** Home, kept on the phone so it still opens with no data. */
function useHome() {
  const online = useOnline();
  // the copy saved on the phone shows at once; the school's answer replaces it
  const s = useSavedFn<any>('home', async () => {
    try {
      const d = await api.get<any>('/home');
      vault.set(HOME, { ...d, saved_at: Date.now() }).catch(() => {});
      return d;
    } catch (e: any) {
      if (e?.code !== 'offline') throw e;
      const saved = await vault.get<any>(HOME);       // the copy kept before this version
      if (!saved) throw e;
      return { ...saved, offline: true };
    }
  });
  const data = s.data ? (s.offline && !s.data.offline ? { ...s.data, offline: true } : s.data) : null;
  const r = { ...s, data, loading: s.loading && !s.data };
  useEffect(() => { if (online && data?.offline) s.reload(); }, [online]);  // eslint-disable-line react-hooks/exhaustive-deps
  return r;
}

export default function HomeScreen({ navigation }: any) {
  const { student, school } = useAuth();
  const { data, error, loading, reload } = useHome();
  // get the Study page ready while Home is open, so the Study tab opens at once
  useEffect(() => {
    if (!data || data.offline) return;
    warm('/study?part=1'); warm('/study/more');
    // then the other tabs, a moment later so Home itself comes first
    const t = setTimeout(() => {
      warmSaved('/cbt/exams', () => api.get('/cbt/exams'));
      warmSaved('/mock/exams', () => api.get('/mock/exams'));
      warmSaved('/timetable', () => api.get('/timetable'));
      warmSaved('/notices', () => api.get('/notices'));     // the list only: pictures load when opened
    }, 2500);
    return () => clearTimeout(t);
  }, [data]);
  const online = useOnline();
  const ost = useStudyStatus();
  const [local, setLocal] = useState<{ streak: number; done: boolean; ahead: number }>({ streak: 0, done: false, ahead: 0 });
  const loadLocal = React.useCallback(async () => {
    setLocal({ streak: await streak(), done: await doneToday(), ahead: await aheadDays() });
  }, []);
  const [unread, setUnread] = useState(0);
  useFocusEffect(React.useCallback(() => { loadLocal(); if (online) unreadUpdates().then(setUnread); }, [loadLocal, online]));
  useEffect(() => { loadLocal(); }, [ost?.last_ok, ost?.pending, loadLocal]);

  const st = data?.student || student;
  const periods = (data?.today?.periods || []).filter((p: any) => p.subject || p.is_break);
  const lessons = periods.filter((p: any) => !p.is_break);
  const sch = data?.school || school;
  const d = new Date();
  const go = (screen: string, params?: any) => navigation.navigate(screen, params);

  const actions: [string, IconName, Tint, () => void][] = [
    ['Daily mix', 'flash', 'orange', () => go('Practice', { daily: true, title: 'Daily mix' })],
    ['Study', 'book', 'indigo', () => go('Study')],
    ['Tests', 'create', 'rose', () => go('Exams')],
    ['Flash\ncards', 'albums', 'violet', () => go('Cards')],
    ['Results', 'ribbon', 'green', () => go('Results')],
    ['Timetable', 'calendar', 'cyan', () => go('Timetable')],
    ['No-data\nstudy', 'cloud-download', 'slate', () => go('Offline')],
    ['Notices', 'megaphone', 'amber', () => go('Notices')],
  ];

  return (
    <Screen top refreshing={loading && !!data} onRefresh={() => { reload(); loadLocal(); }}>
      {student?.is_test ? (
        <View accessibilityRole="text" style={{ flexDirection: 'row', alignItems: 'center', gap: 8, backgroundColor: TINT.amber[0], borderRadius: 12,
          paddingHorizontal: 12, paddingVertical: 8, marginBottom: 12 }}>
          <Icon name="flask-outline" size={17} color={TINT.amber[1]} />
          <Text style={{ flex: 1, color: TINT.amber[1], fontSize: 12.5, fontWeight: '700' }}>Test student: everything works, but nothing here shows up in the school's data.</Text>
        </View>
      ) : null}
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 16 }}>
        {sch?.logo_url && online ? (
          <Image source={{ uri: sch.logo_url }} style={{ width: 42, height: 42, borderRadius: 12, backgroundColor: tbg('#fff'), marginRight: 10 }} resizeMode="contain" />
        ) : <View style={{ marginRight: 10 }}><IconBox name="school" tint="slate" size={42} /></View>}
        <Text style={{ flex: 1, fontFamily: F.head, fontSize: 17, color: C.ink }} numberOfLines={1}>{sch?.name || 'My school'}</Text>
        <Pressable onPress={() => go('Updates')} accessibilityRole="button" hitSlop={6}
          accessibilityLabel={unread ? `Updates, ${unread} new` : 'Updates'}
          style={{ width: 40, height: 40, borderRadius: 20, alignItems: 'center', justifyContent: 'center', marginRight: 8, backgroundColor: TINT.amber[0] }}>
          <Icon name={unread ? 'notifications' : 'notifications-outline'} size={21} color={TINT.amber[1]} />
          {unread ? (
            <View style={{ position: 'absolute', top: -2, right: -2, minWidth: 18, height: 18, borderRadius: 9, paddingHorizontal: 4,
              backgroundColor: tbg('#e11d48'), alignItems: 'center', justifyContent: 'center', borderWidth: 2, borderColor: tbd('#fff') }}>
              <Text style={{ color: tfg('#fff'), fontSize: 10.5, fontWeight: '800' }}>{unread > 9 ? '9+' : unread}</Text>
            </View>
          ) : null}
        </Pressable>
        <Pressable onPress={() => go('Me')} accessibilityLabel="Me" hitSlop={6}>
          {st?.has_photo && online ? (
            <Image source={{ uri: getBaseUrl() + '/api/v1/me/photo', headers: { Authorization: 'Bearer ' + getToken() } }}
              style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: tbg('#e2e8f0') }} />
          ) : <Avatar name={`${st?.first_name || ''} ${st?.surname || ''}`} />}
        </Pressable>
      </View>

      <View style={{ marginBottom: 14, paddingHorizontal: 2 }}>
        <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 12, letterSpacing: 1 }}>
          {`${DAYS[d.getDay()]}, ${d.getDate()} ${MONTHS[d.getMonth()]}`.toUpperCase()}
        </Text>
        <Text style={{ color: C.ink, fontFamily: F.head, fontSize: 27, letterSpacing: -0.5, marginTop: 4 }} numberOfLines={2}>{greeting()}, {st?.first_name || 'there'}</Text>
        <Text style={{ color: C.muted, fontSize: 14, marginTop: 3 }} numberOfLines={1}>
          {[st?.class, st?.student_id, data?.term?.name].filter(Boolean).join(' · ') || 'Welcome back'}
        </Text>
      </View>

      <NowCard data={data} lessons={lessons} local={local} online={online} go={go} />
      {data?.admission ? <AdmissionCard adm={data.admission} go={go} /> : null}

      <AppUpdateBar school={sch} />
      {error && !data ? <ErrorBox message={error} onRetry={reload} /> : null}

      <SectionHead title="Quick actions" />
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -16 }} contentContainerStyle={{ paddingHorizontal: 12 }}>
        {actions.map(([label, icon, tint, fn]) => (
          <Pressable key={label} onPress={fn} accessibilityRole="button" accessibilityLabel={label.replace('\n', ' ')}
            style={({ pressed }) => [{ width: 80, alignItems: 'center', paddingVertical: 2 }, pressed && { opacity: 0.6 }]}>
            <View style={{ width: 58, height: 58, borderRadius: 19, backgroundColor: tbg(TINT[tint][0]), alignItems: 'center', justifyContent: 'center' }}>
              <Icon name={icon} size={25} color={TINT[tint][1]} />
            </View>
            <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 11.5, lineHeight: 15, textAlign: 'center', marginTop: 7 }}>{label}</Text>
          </Pressable>
        ))}
      </ScrollView>

      {loading && !data ? <Loading /> : null}

      {data?.today ? (
        <>
          <Section title={`Today · ${data.today.name}`} action="Full week" onAction={() => go('Timetable')} />
          <Card style={{ paddingVertical: 8 }}>
            {periods.length ? periods.map((p: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9,
                borderBottomWidth: i < periods.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9') }}>
                <View style={{ width: 96 }}>
                  <Text style={{ color: C.muted, fontSize: 13, fontWeight: '600' }}>{p.start}–{p.end}</Text>
                </View>
                {p.is_break ? (
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Icon name="cafe-outline" size={16} color={C.faint} style={{ marginRight: 6 }} />
                    <Text style={{ color: C.muted }}>{p.slot || 'Break'}</Text>
                  </View>
                ) : (
                  <View style={{ flexDirection: 'row', alignItems: 'center', flex: 1 }}>
                    <View style={{ width: 4, height: 22, borderRadius: 2, backgroundColor: C.brand, marginRight: 10, opacity: 0.8 }} />
                    <Text style={{ fontWeight: '700', color: C.ink, flex: 1 }}>{p.subject}</Text>
                  </View>
                )}
              </View>
            )) : <Empty icon="sunny-outline" text="No lessons on the timetable today." />}
          </Card>
        </>
      ) : null}

      {data?.notices?.length ? (
        <>
          <Section title="Notices" action="See all" onAction={() => go('Notices')} />
          <Group>
            {data.notices.map((n: any) => (
              <Row key={n.id} icon={n.pinned ? 'pin' : 'megaphone'} tint={n.pinned ? 'rose' : 'amber'} title={n.title}
                sub={n.body ? (n.body.length > 110 ? n.body.slice(0, 110) + '…' : n.body) : undefined}
                onPress={() => go('Notices')} />
            ))}
          </Group>
        </>
      ) : null}
      {data?.term ? <Text style={{ color: C.faint, textAlign: 'center', fontSize: 12.5, marginTop: 6 }}>{data.term.full_name}</Text> : null}
    </Screen>
  );
}

// My admission target, at a glance: each choice's aggregate against its target
// (the cut-off plus a safety margin). The phone remembers the last aggregate it
// showed, so a change since then (a new mock, practice) shows as up / down.
const ADM_SEEN = 'adm_seen';
const LABEL_TINT: Record<string, [string, string]> = { safe: [tbg('#dcfce7'), tfg('#166534')], borderline: [tbg('#fef3c7'), tfg('#92400e')], risky: [tbg('#fee2e2'), tfg('#991b1b')] };
const fmt = (x: number) => (Math.round(x * 10) / 10).toFixed(1);

function AdmissionCard({ adm, go }: { adm: any; go: (s: string, p?: any) => void }) {
  const [moved, setMoved] = useState<Record<string, { d: number; since: number }>>({});
  const rows: any[] = adm.choices || [];
  useEffect(() => {
    (async () => {
      const seen = (await vault.get<any>(ADM_SEEN)) || {};
      const out: Record<string, { d: number; since: number }> = {};
      for (const t of rows) {
        if (t.aggregate == null) continue;
        const k = `${t.abbreviation || t.university}|${t.course}`, was = seen[k];
        if (!was) { seen[k] = { agg: t.aggregate }; continue; }
        if (Math.abs(was.agg - t.aggregate) >= 0.05) { seen[k] = { agg: t.aggregate, prev: was.agg, since: Date.now() }; }
        const s = seen[k];
        if (s.prev != null && Date.now() - s.since < 14 * 864e5) out[k] = { d: s.agg - s.prev, since: s.since };
      }
      vault.set(ADM_SEEN, seen).catch(() => {});
      setMoved(out);
    })().catch(() => {});
  }, [adm]);  // eslint-disable-line react-hooks/exhaustive-deps
  if (!rows.length) return null;
  const j = adm.jamb;
  return (
    <Pressable onPress={() => go('AdmissionTarget')} accessibilityRole="button" accessibilityLabel="My admission target"
      style={({ pressed }) => [pressed && { opacity: 0.85 }]}>
      <Card>
        <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
          <IconBox name="school" tint="indigo" size={34} />
          <Text style={{ flex: 1, marginLeft: 10, fontFamily: F.bold, fontSize: 15, color: C.ink }}>My admission target</Text>
          <Icon name="chevron-forward" size={18} color={C.faint} />
        </View>
        {rows.map((t, i) => {
          const k = `${t.abbreviation || t.university}|${t.course}`, mv = moved[k];
          const tint = LABEL_TINT[t.label] || null;
          const above = t.to_target != null && t.to_target >= 0;
          return (
            <View key={k} style={{ paddingTop: 10, marginTop: i ? 8 : 0, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{t.head} · {t.abbreviation || t.university} {t.course}</Text>
                {tint ? <View style={{ backgroundColor: tint[0], borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 }}>
                  <Text style={{ color: tint[1], fontSize: 11.5, fontFamily: F.bold }}>{t.label_text}</Text></View> : null}
              </View>
              {t.status === 'no_jamb' ? (
                <Text style={{ color: C.muted, marginTop: 4 }}>Sit a Mock JAMB or practise past questions to see your aggregate.</Text>
              ) : (
                <>
                  <View style={{ flexDirection: 'row', alignItems: 'flex-end', marginTop: 4 }}>
                    <Text style={{ fontFamily: F.head, fontSize: 26, color: C.ink }}>{fmt(t.aggregate)}</Text>
                    <Text style={{ color: C.muted, marginLeft: 6, marginBottom: 4 }}>
                      {t.target != null ? `of ${fmt(t.target)} target` : 'aggregate · no cut-off set yet'}
                    </Text>
                    {mv ? <Text style={{ marginLeft: 'auto', marginBottom: 4, fontFamily: F.bold, color: mv.d >= 0 ? C.good : C.bad }}>
                      {mv.d >= 0 ? '▲' : '▼'} {fmt(Math.abs(mv.d))}</Text> : null}
                  </View>
                  {t.progress != null ? (
                    <View style={{ height: 8, borderRadius: 4, backgroundColor: tbg('#eef2f7'), marginTop: 6, overflow: 'hidden' }}>
                      <View style={{ width: `${Math.min(100, t.progress)}%`, height: 8, borderRadius: 4, backgroundColor: above ? C.good : C.brand }} />
                    </View>
                  ) : null}
                  {t.to_target != null ? (
                    <Text style={{ color: above ? C.good : C.ink, fontSize: 13, marginTop: 5, fontFamily: F.semi }}>
                      {above ? `${fmt(t.to_target)} above your target. Keep it there.` : `${fmt(-t.to_target)} to go to reach your target.`}
                      {mv ? <Text style={{ color: C.muted, fontFamily: F.regular }}>{`  ${mv.d >= 0 ? 'Up' : 'Down'} since ${new Date(mv.since).getDate()} ${MONTHS[new Date(mv.since).getMonth()].slice(0, 3)}.`}</Text> : null}
                    </Text>
                  ) : null}
                  {!t.eligible && t.reason ? <Text style={{ color: C.warn, fontSize: 12.5, marginTop: 4 }}>{t.reason}</Text> : null}
                </>
              )}
            </View>
          );
        })}
        {j ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 10 }}>JAMB used: {j.score} ({j.label}{j.detail ? `: ${j.detail}` : ''})</Text> : null}
      </Card>
    </Pressable>
  );
}

function SectionHead({ title }: { title: string }) {
  return <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 16, marginTop: 16, marginBottom: 10, paddingHorizontal: 2 }}>{title}</Text>;
}

/** The "right now" card: the lesson on now (or next), else today's tests,
 *  else the Daily mix — with the streak and the next mock underneath. */
function NowCard({ data, lessons, local, online, go }:
  { data: any; lessons: any[]; local: { streak: number; done: boolean; ahead: number }; online: boolean; go: (s: string, p?: any) => void }) {
  const now = data?.now || {};
  const study = now.study || {};
  const done = !!study.done || local.done;
  const run = Math.max(study.streak || 0, local.streak || 0);
  const size = study.size || 0;
  const tests = data?.offline ? 0 : (now.tests_today || 0);
  const mock = now.next_mock;
  const d = new Date();
  const m = d.getHours() * 60 + d.getMinutes();
  const cur = lessons.find((p) => p.m0 != null && m >= p.m0 && m < p.m1);
  const next = lessons.find((p) => p.m0 != null && p.m0 > m);
  const mixReady = (study.has_mix ?? true) && (online ? !data?.offline : local.ahead > 0);

  let label = '', icon: IconName | 'dot' = 'dot', title = '', sub = '';
  let progress: [number, string, string, string] | null = null;
  const buttons: { text: string; icon: IconName; go: () => void; primary?: boolean }[] = [];
  const mixButton = { text: done ? 'Daily mix again' : 'Start Daily mix', icon: 'flash' as IconName, go: () => go('Practice', { daily: true, title: 'Daily mix' }) };
  if (!online || data?.offline) {
    label = 'Offline · study with no data'; icon = 'cloud-offline-outline';
    title = local.ahead ? (done ? 'Daily mix done ✓' : 'Your Daily mix is saved on this phone') : 'Save subjects to study with no data';
    sub = local.ahead ? `${local.ahead} day${local.ahead === 1 ? '' : 's'} of Daily mixes saved · answers are sent when you're back online` : 'Do this once while you have data.';
    if (local.ahead) buttons.push({ ...mixButton, primary: true });
    buttons.push({ text: 'No-data study', icon: 'cloud-download-outline', go: () => go('Offline'), primary: !local.ahead });
  } else if (cur) {
    label = 'In class now'; title = cur.subject;
    sub = `Until ${cur.end}${next ? ` · then ${next.subject} at ${next.start}` : ''}`;
    progress = [Math.min(1, (m - cur.m0) / Math.max(1, cur.m1 - cur.m0)), cur.start, `${Math.max(0, cur.m1 - m)} min left`, cur.end];
    if (tests) buttons.push({ text: `${tests} test${tests === 1 ? '' : 's'} today`, icon: 'create-outline', go: () => go('Exams'), primary: true });
    buttons.push({ text: 'Timetable', icon: 'calendar-outline', go: () => go('Timetable') });
  } else if (tests) {
    label = 'Tests today'; icon = 'create-outline';
    title = `${tests} test${tests === 1 ? '' : 's'} open for you today`;
    sub = next ? `Next lesson: ${next.subject} at ${next.start}` : 'Open it when your teacher says so.';
    buttons.push({ text: 'Open tests', icon: 'create-outline', go: () => go('Exams'), primary: true });
    if (mixReady) buttons.push(mixButton);
  } else if (next) {
    label = 'Next lesson'; icon = 'time-outline';
    title = next.subject; sub = `${next.start} – ${next.end} · in ${next.m0 - m} min`;
    if (mixReady) buttons.push({ ...mixButton, primary: true });
    buttons.push({ text: 'Timetable', icon: 'calendar-outline', go: () => go('Timetable') });
  } else {
    label = done ? 'Daily mix done' : 'Study time'; icon = done ? 'checkmark-circle-outline' : 'flash-outline';
    title = done ? `Well done${run > 1 ? ` · ${run}-day streak` : ''} ✓` : (mixReady ? 'Your Daily mix is ready' : 'Practise past questions');
    sub = done ? 'Come back tomorrow for a new mix — or practise a weak topic.' : size ? `${size} questions · about ${Math.max(1, Math.round(size * 0.75))} minutes` : 'JAMB and WAEC past questions, marked as you go.';
    if (mixReady) buttons.push({ ...mixButton, primary: !done });
    buttons.push({ text: 'Study', icon: 'book-outline', go: () => go('Study'), primary: !mixReady || done });
  }
  const mini: [string, string][] = [
    [String(run), run === 1 ? 'day streak' : 'day streak'],
    [mock ? (mock.days === 0 ? 'Today' : `${mock.days}d`) : '—', mock ? 'to next mock' : 'no mock set'],
    [done ? '✓' : String(size || '—'), done ? 'mix done' : 'in today’s mix'],
  ];
  return (
    <LinearGradient colors={['#7c3aed', '#4f46e5', '#3730a3']} start={{ x: 1, y: 0 }} end={{ x: 0, y: 1 }}
      style={{ borderRadius: 24, padding: 18, marginBottom: 6, overflow: 'hidden' }}>
      <View style={{ position: 'absolute', right: -60, top: -60, width: 200, height: 200, borderRadius: 100, borderWidth: 28, borderColor: 'rgba(255,255,255,0.07)' }} />
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {icon === 'dot'
          ? <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: tbg('#4ade80'), marginRight: 7 }} />
          : <Icon name={icon} size={15} color="#fff" style={{ marginRight: 6, opacity: 0.85 }} />}
        <Text style={{ color: 'rgba(255,255,255,0.85)', fontFamily: F.semi, fontSize: 11.5, letterSpacing: 0.6, flexShrink: 1 }} numberOfLines={1}>{label.toUpperCase()}</Text>
      </View>
      <Text style={{ color: tfg('#fff'), fontFamily: F.head, fontSize: 21, marginTop: 8 }} numberOfLines={2}>{title}</Text>
      {sub ? <Text style={{ color: 'rgba(255,255,255,0.85)', fontSize: 13.5, marginTop: 3 }} numberOfLines={2}>{sub}</Text> : null}
      {progress ? (
        <>
          <View style={{ height: 6, borderRadius: 6, backgroundColor: 'rgba(255,255,255,0.2)', marginTop: 14, overflow: 'hidden' }}>
            <View style={{ width: `${progress[0] * 100}%`, height: '100%', borderRadius: 6, backgroundColor: '#fff' }} />
          </View>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: 6 }}>
            {progress.slice(1).map((x, i) => <Text key={i} style={{ color: 'rgba(255,255,255,0.8)', fontSize: 12 }}>{x as string}</Text>)}
          </View>
        </>
      ) : null}
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 14 }}>
        {mini.map(([v, l], i) => (
          <Pressable key={i} disabled={i !== 1 || !mock} onPress={() => go('Exams')}
            style={{ flex: 1, backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.18)', borderRadius: 14, paddingVertical: 9, paddingHorizontal: 11 }}>
            <Text style={{ color: tfg('#fff'), fontFamily: F.head, fontSize: 18 }}>{v}</Text>
            <Text style={{ color: 'rgba(255,255,255,0.8)', fontSize: 11.5 }} numberOfLines={1}>{l}</Text>
          </Pressable>
        ))}
      </View>
      {buttons.length ? (
        <View style={{ flexDirection: 'row', gap: 8, marginTop: 14 }}>
          {buttons.slice(0, 2).map((b) => (
            <Pressable key={b.text} onPress={b.go} accessibilityRole="button" accessibilityLabel={b.text}
              style={({ pressed }) => [{ flex: 1, minHeight: 46, borderRadius: 14, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 8 },
                b.primary ? { backgroundColor: tbg('#fff') } : { backgroundColor: 'rgba(255,255,255,0.14)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.25)' },
                pressed && { opacity: 0.8 }]}>
              <Icon name={b.icon} size={18} color={tfg(b.primary ? '#3730a3' : '#fff')} />
              <Text style={{ color: tfg(b.primary ? '#3730a3' : '#fff'), fontFamily: F.bold, fontSize: 14.5, marginLeft: 7 }} numberOfLines={1}>{b.text}</Text>
            </Pressable>
          ))}
        </View>
      ) : null}
      {mock ? <Text style={{ color: 'rgba(255,255,255,0.75)', fontSize: 12, marginTop: 10 }} numberOfLines={1}>Next mock: {mock.name}</Text> : null}
    </LinearGradient>
  );
}
