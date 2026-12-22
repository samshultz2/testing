// "My class" for form teachers: today's register, who is absent, attendance to
// watch, missed register days, birthdays this week and parents to call.
// Built from the registers and the students list kept on the phone, so it opens
// at once and works with no connection. No fee information is shown here.
import React, { useCallback, useEffect, useState } from 'react';
import { Linking, Pressable, View } from 'react-native';
import { haptic } from '../native';
import { Button, C, Card, Empty, F, Icon, Loading, Row, Screen, Stats, Text } from '../ui';
import { classStats, ClassDoc, dayInfo, Meta } from '../offline/attMath';
import { getClass, getMeta, localToday, syncAttendance } from '../offline/attendance';
import { DirStudent, studentDir, syncStudents } from '../offline/students';
import { niceDate } from './attendance/common';
import { lastCalls } from '../offline/calls';

/** Days in a row this student was marked absent, up to the latest register taken. */
function absentStreak(doc: ClassDoc, enrollmentId: number, today: string) {
  const takenDays = new Set<string>();
  Object.values(doc.marks).forEach((m) => Object.keys(m || {}).forEach((d) => { if (d <= today) takenDays.add(d); }));
  const days = [...takenDays].sort().reverse();
  const mine = doc.marks[String(enrollmentId)] || {};
  let n = 0;
  for (const d of days) {
    const r = mine[d];
    if (!r) continue;                                // not marked that day: skip, don't break the run
    if (!r[0] && !r[1]) n++; else break;
  }
  return n;
}
const daysSince = (stamp: string) => (stamp ? Math.floor((Date.now() - new Date(stamp.replace(' ', 'T')).getTime()) / 864e5) : 999);

const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];

/** Days from today to this student's next birthday (0 = today), from "05 Mar 2012". */
function daysToBirthday(dob: string, today = new Date()) {
  const m = /^(\d{1,2}) (\w{3})/.exec(dob || '');
  if (!m) return null;
  const mon = MONTHS.indexOf(m[2].toLowerCase());
  if (mon < 0) return null;
  const t = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  let next = new Date(t.getFullYear(), mon, Number(m[1]));
  if (next < t) next = new Date(t.getFullYear() + 1, mon, Number(m[1]));
  return Math.round((next.getTime() - t.getTime()) / 864e5);
}

type One = { doc: ClassDoc; meta: Meta };

export default function MyClassScreen({ navigation }: any) {
  const [mine, setMine] = useState<One[] | null>(null);
  const [dir, setDir] = useState<Map<string, DirStudent>>(new Map());
  const [busy, setBusy] = useState(false);
  const [called, setCalled] = useState<Record<string, string>>({});
  const load = useCallback(async () => {
    const meta = await getMeta();
    const out: One[] = [];
    for (const c of meta?.classes || []) {
      if (!c.mine) continue;
      const doc = await getClass(c.id);
      if (doc && meta) out.push({ doc, meta });
    }
    setMine(out);
    const d = await studentDir();
    const map = new Map((d?.students || []).map((s) => [s.student_id, s]));
    setDir(map);
    const ids = out.flatMap((o) => o.doc.students.map((s) => map.get(s.student_id)?.id)).filter(Boolean) as number[];
    lastCalls(ids).then(setCalled).catch(() => {});
  }, []);
  useEffect(() => { load(); }, [load]);
  useEffect(() => navigation.addListener('focus', load), [navigation, load]);
  const refresh = async () => { setBusy(true); await Promise.all([syncAttendance(), syncStudents(true)]); await load(); setBusy(false); };

  if (!mine) return <Loading page />;
  if (!mine.length) {
    return (
      <Screen refreshing={busy} onRefresh={refresh}>
        <Empty icon="school-outline" text="You are not the form teacher of a class this term. When you are, your class shows here, even with no connection." />
        <Button title="Check again" kind="soft" onPress={refresh} busy={busy} />
      </Screen>
    );
  }
  const today = localToday();
  return (
    <Screen refreshing={busy} onRefresh={refresh}>
      {mine.map(({ doc, meta }) => {
        const stats = classStats(doc, meta, today);
        const info = dayInfo(meta, today);
        const todayRows = doc.students.map((s) => ({ s, r: doc.marks[String(s.enrollment_id)]?.[today] }));
        const taken = todayRows.some((x) => x.r);
        const absent = todayRows.filter((x) => x.r && !x.r[0] && !x.r[1]);
        const half = todayRows.filter((x) => x.r && (!x.r[0] !== !x.r[1]));
        const missed = stats.untaken.filter((d) => d < today).slice(-5).reverse();
        const bdays = doc.students.map((s) => ({ s, d: dir.get(s.student_id) }))
          .map((x) => ({ ...x, n: x.d ? daysToBirthday(x.d.dob) : null }))
          .filter((x) => x.n != null && x.n <= 7).sort((a, b) => (a.n as number) - (b.n as number));
        const open = (code: string) => { const d = dir.get(code); if (d) { haptic.tap(); navigation.navigate('Student', { id: d.id, name: d.name }); } };
        const parent = (code: string) => {
          const c = dir.get(code)?.contacts || [];
          return c.find((x) => x.is_primary) || c[0];
        };
        // Ring the parent; the student's page opens with the call form ready to note how it went.
        const call = (code: string) => {
          const p = parent(code); const d = dir.get(code);
          if (!p?.phone_number) return;
          Linking.openURL('tel:' + p.phone_number.replace(/\s+/g, ''));
          if (d) setTimeout(() => navigation.navigate('Student', { id: d.id, name: d.name, tab: 'contacts', logCall: Date.now() }), 400);
        };
        return (
          <View key={doc.id} style={{ marginBottom: 8 }}>
            <Text style={{ fontFamily: F.head, fontSize: 26, color: C.ink, letterSpacing: -0.3 }}>{doc.name}</Text>
            <Text style={{ color: C.muted, marginBottom: 12 }}>{doc.students.length} students · {meta.term?.name || ''}</Text>
            <Card>
              <Stats items={[[stats.overall == null ? '—' : `${Math.round(stats.overall)}%`, 'attendance'],
                [taken ? absent.length : '—', 'absent today'], [stats.below.length, 'to watch']]} />
            </Card>

            <Card style={{ paddingVertical: 4 }}>
              <Row icon={taken ? 'checkmark-circle' : 'alert-circle'} tint={taken ? 'green' : info.school_day ? 'amber' : 'slate'}
                title={taken ? "Today's register is taken" : info.school_day ? "Today's register isn't taken yet" : info.holiday ? `Holiday: ${info.holiday.reason || 'no school'}` : 'No school today'}
                sub={taken ? `${absent.length} absent${half.length ? ` · ${half.length} half day` : ''}` : info.school_day ? 'Tap to take it now' : undefined}
                onPress={() => navigation.navigate('AttMark', { assignment_id: doc.id, date: today })} />
              {missed.length ? (
                <Row icon="calendar-outline" tint="rose" title={`${missed.length} day${missed.length === 1 ? '' : 's'} with no register`}
                  sub={missed.map((d) => niceDate(d)).join(', ')}
                  onPress={() => navigation.navigate('AttMark', { assignment_id: doc.id, date: missed[0] })} />
              ) : null}
            </Card>

            {(() => {
              // Suggested calls: away 3 or more days running, or below the line,
              // and no call to the parent in the last week.
              const belowIds = new Set(stats.below.map((r) => r.enrollment_id));
              const sugg = doc.students.map((s) => {
                const sid = dir.get(s.student_id)?.id;
                const streak = absentStreak(doc, s.enrollment_id, today);
                const low = belowIds.has(s.enrollment_id);
                const recent = sid ? daysSince(called[String(sid)] || '') < 7 : false;
                return { s, streak, low, recent, pct: stats.below.find((r) => r.enrollment_id === s.enrollment_id)?.pct };
              }).filter((x) => (x.streak >= 3 || x.low) && !x.recent)
                .sort((a, b) => b.streak - a.streak || (a.pct ?? 100) - (b.pct ?? 100)).slice(0, 8);
              if (!sugg.length) return null;
              return (
                <>
                  <SectionTitle title="Suggested calls" />
                  <Card style={{ paddingVertical: 4 }}>
                    {sugg.map(({ s, streak, pct }) => (
                      <Row key={s.enrollment_id} icon="call-outline" tint="amber" title={s.name}
                        sub={[streak >= 3 ? `Absent ${streak} days in a row` : '', pct != null ? `${Math.round(pct)}% attendance` : '', 'no call this week'].filter(Boolean).join(' · ')}
                        right={parent(s.student_id) ? <CallButton onPress={() => call(s.student_id)} /> : undefined}
                        onPress={() => open(s.student_id)} />
                    ))}
                  </Card>
                </>
              );
            })()}

            {absent.length ? (
              <>
                <SectionTitle title="Absent today" />
                <Card style={{ paddingVertical: 4 }}>
                  {absent.map(({ s }) => (
                    <Row key={s.enrollment_id} icon="person-outline" tint="rose" title={s.name}
                      sub={parent(s.student_id) ? `${parent(s.student_id)!.relationship || 'Parent'}: ${parent(s.student_id)!.phone_number}` : 'No parent phone saved'}
                      right={parent(s.student_id) ? <CallButton onPress={() => call(s.student_id)} /> : undefined}
                      onPress={() => open(s.student_id)} />
                  ))}
                </Card>
              </>
            ) : null}

            {stats.below.length ? (
              <>
                <SectionTitle title={`Attendance below ${meta.threshold}%`} />
                <Card style={{ paddingVertical: 4 }}>
                  {stats.below.slice(0, 10).map((r) => (
                    <Row key={r.enrollment_id} icon="trending-down" tint={r.pct < meta.critical ? 'rose' : 'amber'} title={r.name}
                      sub={`${Math.round(r.pct)}% · ${r.absent_days} day${r.absent_days === 1 ? '' : 's'} absent`}
                      right={parent(r.student_id) ? <CallButton onPress={() => call(r.student_id)} /> : undefined}
                      onPress={() => open(r.student_id)} />
                  ))}
                </Card>
              </>
            ) : null}

            {bdays.length ? (
              <>
                <SectionTitle title="Birthdays this week" />
                <Card style={{ paddingVertical: 4 }}>
                  {bdays.map(({ s, n }) => (
                    <Row key={s.enrollment_id} icon="gift-outline" tint="violet" title={s.name}
                      sub={n === 0 ? 'Today 🎉' : n === 1 ? 'Tomorrow' : `In ${n} days`} onPress={() => open(s.student_id)} />
                  ))}
                </Card>
              </>
            ) : null}
          </View>
        );
      })}
      <Text style={{ color: C.faint, textAlign: 'center', fontSize: 12, marginVertical: 10 }}>Kept on this phone · works with no connection · pull down to refresh</Text>
    </Screen>
  );
}

function SectionTitle({ title }: { title: string }) {
  return <Text style={{ fontFamily: F.bold, color: C.muted, fontSize: 12.5, letterSpacing: 0.6, marginBottom: 8, marginLeft: 4, marginTop: 6 }}>{title.toUpperCase()}</Text>;
}

function CallButton({ onPress }: { onPress: () => void }) {
  return (
    <Pressable onPress={onPress} hitSlop={8} accessibilityLabel="Call parent"
      style={({ pressed }) => [{ width: 38, height: 38, borderRadius: 12, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }, pressed && { opacity: 0.6 }]}>
      <Icon name="call-outline" size={18} color={C.brand} />
    </Pressable>
  );
}
