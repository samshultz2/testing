// Attendance home: take today's register in one tap, then reports and insights
// — the same sections as the website, hidden when the account can't use them.
import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { Select } from '../kit';
import { C, ErrorBox, F, Hero, Icon, IconName, Loading, Screen, Text } from '../ui';
import { LIFT } from './comms/NoticeCard';
import { niceDate, useAttCtx } from './attendance/common';
import { tbg, tfg, tbd } from '../theme';

type Item = { key: string; title: string; sub: string; icon: IconName; screen: string; mark?: boolean };
const GROUPS: { title: string; items: Item[] }[] = [
  { title: 'Mark', items: [
    { key: 'mark', title: 'Mark daily', sub: "Take a day's register, morning and afternoon", icon: 'checkmark-done-circle-outline', screen: 'AttMark', mark: true },
    { key: 'week', title: 'Week grid', sub: 'Mark or fix a whole week', icon: 'grid-outline', screen: 'AttWeek', mark: true },
  ] },
  { title: 'Reports', items: [
    { key: 'daily', title: 'Daily summary', sub: 'Who was present on a day, and absentees’ parents', icon: 'today-outline', screen: 'AttDaily' },
    { key: 'weekly', title: 'Weekly report', sub: 'A week at a glance, Excel and printable register', icon: 'calendar-outline', screen: 'AttWeekly' },
    { key: 'termly', title: 'Termly report', sub: 'Term totals and every student’s weeks', icon: 'calendar-number-outline', screen: 'AttTermly' },
  ] },
  { title: 'Insights', items: [
    { key: 'analytics', title: 'Analytics', sub: 'Trends, weekdays, classes and students to watch', icon: 'analytics-outline', screen: 'AttAnalytics' },
    { key: 'interventions', title: 'Interventions', sub: 'Follow up students who keep missing school', icon: 'medkit-outline', screen: 'AttInterventions' },
    { key: 'student', title: 'Student record', sub: 'One student’s attendance across terms', icon: 'person-circle-outline', screen: 'AttStudent' },
    { key: 'alerts', title: 'Alerts', sub: 'Students below a threshold', icon: 'notifications-outline', screen: 'AttAlerts' },
    { key: 'followup', title: 'Follow-up and calls', sub: 'Who is below the line and whether parents were called', icon: 'call-outline', screen: 'AttFollowUp' },
  ] },
];

export default function AttendanceScreen({ navigation }: any) {
  const [termId, setTermId] = useState<number | null>(null);
  const ctx = useAttCtx(termId);
  const d = ctx.data;
  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  const tid = termId || d.term?.id || null;
  const open = (screen: string, extra: Record<string, any> = {}) => navigation.push(screen, { term_id: tid, ...extra });
  const mine = d.default_class ? d.classes.find((c) => c.id === d.default_class) : null;

  return (
    <Screen refreshing={ctx.loading} onRefresh={ctx.refresh}>
      <Text style={{ fontFamily: F.head, fontSize: 24, color: C.ink, letterSpacing: -0.4 }}>{niceDate(d.today, true)}</Text>
      <Text style={{ color: C.muted, marginTop: 2, marginBottom: 14 }}>{d.term?.name || 'No active term'}</Text>
      {d.terms.length > 1 ? (
        <Select label="Term" value={tid ?? ''} onChange={(v) => setTermId(Number(v))}
          options={d.terms.map((t) => ({ value: t.id, label: t.name + (t.active ? ' (active)' : '') }))} />
      ) : null}
      {d.can_mark ? (
        <Pressable onPress={() => open('AttMark', mine ? { assignment_id: mine.id } : {})} accessibilityRole="button"
          style={({ pressed }) => [pressed && { opacity: 0.9 }]}>
          <Hero compact>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ width: 54, height: 54, borderRadius: 18, backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)', alignItems: 'center', justifyContent: 'center', marginRight: 14 }}>
                <Icon name="clipboard-outline" size={26} color="#fff" />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontFamily: F.head, fontSize: 19, color: '#fff' }}>Take today's register</Text>
                <Text style={{ color: 'rgba(255,255,255,0.75)', marginTop: 2 }}>{mine ? mine.name : `${d.classes.length} class${d.classes.length === 1 ? '' : 'es'} · ${d.term?.name || ''}`}</Text>
              </View>
              <View style={{ width: 38, height: 38, borderRadius: 19, backgroundColor: '#fff', alignItems: 'center', justifyContent: 'center' }}>
                <Icon name="arrow-forward" size={20} color="#1c1a3a" />
              </View>
            </View>
          </Hero>
        </Pressable>
      ) : null}
      {GROUPS.map((g) => {
        const items = g.items.filter((it) => !it.mark || d.can_mark);
        if (!items.length) return null;
        return (
          <View key={g.title}>
            <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 17, letterSpacing: -0.2, marginBottom: 10, marginLeft: 2, marginTop: 4 }}>{g.title}</Text>
            <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, paddingHorizontal: 16, paddingVertical: 4, marginBottom: 16 }]}>
              {items.map((it, i) => (
                <Pressable key={it.key} onPress={() => open(it.screen)}
                  style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, i > 0 && { borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                  <View style={{ width: 42, height: 42, borderRadius: 13, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center', marginRight: 14 }}>
                    <Icon name={it.icon} size={21} color={C.brand} />
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15.5 }}>{it.title}</Text>
                    <Text style={{ color: C.muted, fontSize: 13, marginTop: 1 }}>{it.sub}</Text>
                  </View>
                  <Icon name="chevron-forward" size={18} color={C.faint} />
                </Pressable>
              ))}
            </View>
          </View>
        );
      })}
      {!d.can_mark ? <Text style={{ color: C.muted, textAlign: 'center', marginTop: 4 }}>Your account can view attendance but not mark registers.</Text> : null}
    </Screen>
  );
}
