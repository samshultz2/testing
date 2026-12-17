import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, Choices, Empty, ErrorBox, Icon, Loading, Screen, Text } from '../ui';

const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
const nice = (s: string) => new Date(s + 'T12:00:00').toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'short' });

function Tick({ on, label, onPress }: { on: boolean; label: string; onPress: () => void }) {
  return (
    <Pressable accessibilityRole="checkbox" accessibilityState={{ checked: on }} accessibilityLabel={label} onPress={onPress} hitSlop={4}
      style={{ width: 54, height: 38, borderRadius: 10, marginLeft: 8, alignItems: 'center', justifyContent: 'center',
        backgroundColor: on ? '#dcfce7' : '#fee2e2', borderWidth: 1.5, borderColor: on ? '#86efac' : '#fca5a5' }}>
      <Text style={{ color: on ? '#15803d' : '#b91c1c', fontWeight: '700', fontSize: 13 }}>{on ? '✓' : 'Abs'}</Text>
    </Pressable>
  );
}

export default function AttendanceScreen() {
  const ctx = useLoad(() => api.web('attendance/context'));
  const [cls, setCls] = useState<number | null>(null);
  const [date, setDate] = useState(iso(new Date()));
  const [am, setAm] = useState<Record<number, boolean>>({});
  const [pm, setPm] = useState<Record<number, boolean>>({});
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');

  useEffect(() => {
    if (ctx.data && cls === null) setCls(ctx.data.default_class || ctx.data.classes?.[0]?.id || null);
  }, [ctx.data, cls]);

  const roster = useLoad(async () => {
    if (!cls) return null;
    const r = await api.web('attendance/roster', { assignment_id: cls, date });
    const a: Record<number, boolean> = {}; const p: Record<number, boolean> = {};
    r.students.forEach((s: any) => { a[s.enrollment_id] = !!s.morning_present; p[s.enrollment_id] = !!s.afternoon_present; });
    setAm(a); setPm(p); setMsg(''); setErr('');
    return r;
  }, [cls, date]);

  const shift = (days: number) => { const d = new Date(date + 'T12:00:00'); d.setDate(d.getDate() + days); setDate(iso(d)); };
  const counts = useMemo(() => {
    const ids = (roster.data?.students || []).map((s: any) => s.enrollment_id);
    return { total: ids.length, am: ids.filter((i: number) => am[i]).length, pm: ids.filter((i: number) => pm[i]).length };
  }, [roster.data, am, pm]);

  const save = async () => {
    setBusy(true); setErr(''); setMsg('');
    try {
      const ids = (roster.data?.students || []).map((s: any) => s.enrollment_id);
      const r = await api.webPost('attendance/mark', { assignment_id: cls, date, mode: 'dual',
        am: ids.filter((i: number) => am[i]), pm: ids.filter((i: number) => pm[i]) });
      setMsg(`Saved for ${r.count} student${r.count === 1 ? '' : 's'}.`);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  if (ctx.loading && !ctx.data) return <Loading />;
  if (ctx.error) return <Screen><ErrorBox message={ctx.error} onRetry={ctx.reload} /></Screen>;
  const classes = ctx.data?.classes || [];
  if (!classes.length) return <Screen><Card><Empty icon="people-outline" text="You aren't a form teacher of any class this term, so there's no register to mark." /></Card></Screen>;
  const r = roster.data;
  const closed = r && (!r.school_day || r.weekend || r.holiday);
  return (
    <Screen refreshing={roster.loading && !!r} onRefresh={roster.reload}>
      {classes.length > 1 ? <Choices items={classes.map((c: any) => ({ value: c.id, label: c.name }))} value={cls} onChange={setCls} /> : null}
      <Card style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }}>
        <Pressable accessibilityLabel="Previous day" onPress={() => shift(-1)} hitSlop={8} style={{ padding: 6 }}>
          <Icon name="chevron-back" size={22} color={C.brand} />
        </Pressable>
        <View style={{ flex: 1, alignItems: 'center' }}>
          <Text style={{ fontWeight: '700', color: C.ink, fontSize: 16 }}>{nice(date)}</Text>
          <Text style={{ color: C.muted, fontSize: 13 }}>{r?.class_name || ''}</Text>
        </View>
        <Pressable accessibilityLabel="Next day" onPress={() => shift(1)} hitSlop={8} style={{ padding: 6 }}
          disabled={date >= iso(new Date())}>
          <Icon name="chevron-forward" size={22} color={date >= iso(new Date()) ? C.line : C.brand} />
        </Pressable>
      </Card>
      {roster.error ? <ErrorBox message={roster.error} onRetry={roster.reload} /> : null}
      {roster.loading && !r ? <Loading /> : null}
      {r && closed ? (
        <Card><Empty icon="sunny-outline" text={r.holiday ? `No school: ${r.holiday.reason}.` : r.weekend ? 'It’s the weekend.' : 'This isn’t a school day.'} /></Card>
      ) : null}
      {r && !closed ? (
        <>
          <Card style={{ paddingVertical: 6 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }}>
              <Text style={{ flex: 1, color: C.muted, fontSize: 13 }}>{counts.total} students</Text>
              <Text style={{ width: 62, textAlign: 'center', color: C.muted, fontSize: 12.5 }}>AM {counts.am}</Text>
              <Text style={{ width: 62, textAlign: 'center', color: C.muted, fontSize: 12.5 }}>PM {counts.pm}</Text>
            </View>
            {r.students.map((s: any, i: number) => (
              <View key={s.enrollment_id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8,
                borderTopWidth: 1, borderTopColor: '#f1f5f9' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '600' }} numberOfLines={1}>{i + 1}. {s.name}</Text>
                  {s.medical ? <Text style={{ color: C.warn, fontSize: 12 }} numberOfLines={1}>⚕ {String(s.medical.summary || s.medical)}</Text> : null}
                </View>
                <Tick on={!!am[s.enrollment_id]} label={`${s.name} morning`} onPress={() => setAm({ ...am, [s.enrollment_id]: !am[s.enrollment_id] })} />
                <Tick on={!!pm[s.enrollment_id]} label={`${s.name} afternoon`} onPress={() => setPm({ ...pm, [s.enrollment_id]: !pm[s.enrollment_id] })} />
              </View>
            ))}
          </Card>
          <View style={{ flexDirection: 'row', marginBottom: 12 }}>
            <Button title="All present" icon="checkmark-done" kind="ghost" style={{ flex: 1, marginRight: 8 }} onPress={() => {
              const a: Record<number, boolean> = {}; r.students.forEach((s: any) => { a[s.enrollment_id] = true; });
              setAm(a); setPm({ ...a });
            }} />
            <Button title="Copy AM to PM" icon="copy-outline" kind="ghost" style={{ flex: 1 }} onPress={() => setPm({ ...am })} />
          </View>
          {err ? <ErrorBox message={err} /> : null}
          {msg ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontWeight: '600' }}>{msg}</Text> : null}
          <Button title="Save register" icon="save-outline" busy={busy} onPress={save} disabled={!counts.total} />
        </>
      ) : null}
    </Screen>
  );
}
