import React, { useState } from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { C, Card, Choices, Empty, ErrorBox, Loading, Screen, Text } from '../ui';

export default function TimetableScreen() {
  const t = useLoad(() => api.web('timetable/mine'));
  const [day, setDay] = useState<number | null>(null);
  if (t.loading && !t.data) return <Loading />;
  if (t.error) return <Screen><ErrorBox message={t.error} onRetry={t.reload} /></Screen>;
  const d = t.data;
  const days: [number, string][] = (d.days || []).filter(([i]: [number, string]) => i < 5 || d.by_day?.[i]);
  const today = d.clock?.weekday ?? 0;
  const cur = day ?? (days.some(([i]) => i === today) ? today : days[0]?.[0] ?? 0);
  const rows = (d.slots || []).map((s: any) => ({ ...s, cell: d.grid?.[`${cur}_${s.id}`] }));
  return (
    <Screen refreshing={t.loading} onRefresh={t.reload}>
      <Choices items={days.map(([i, n]) => ({ value: i, label: n.slice(0, 3) + (d.by_day?.[i] ? ` · ${d.by_day[i]}` : '') }))}
        value={cur} onChange={setDay} />
      {!d.period_count ? <Card><Empty icon="calendar-outline" text={d.empty_message || 'No periods yet.'} /></Card> : (
        <Card style={{ paddingVertical: 6 }}>
          {rows.map((p: any, i: number) => (
            <View key={p.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10,
              borderBottomWidth: i < rows.length - 1 ? 1 : 0, borderBottomColor: '#f1f5f9', opacity: p.cell || p.is_break ? 1 : 0.55 }}>
              <Text style={{ width: 96, color: C.muted, fontSize: 13, fontWeight: '600' }}>{p.start}–{p.end}</Text>
              <View style={{ flex: 1 }}>
                <Text style={{ color: C.ink, fontWeight: p.cell ? '600' : '400' }}>{p.cell ? p.cell.name : p.is_break ? p.name : 'Free'}</Text>
                {p.cell ? <Text style={{ color: C.muted, fontSize: 13 }}>{p.cell.klass}</Text> : null}
              </View>
            </View>
          ))}
        </Card>
      )}
      {d.classes?.length ? <Text style={{ color: C.muted, fontSize: 13, textAlign: 'center' }}>You teach {d.classes.join(', ')}</Text> : null}
    </Screen>
  );
}
