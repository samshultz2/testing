import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useSavedFn } from '../useSaved';
import { C, Card, Empty, ErrorBox, Icon, Loading, P, Screen, Section, Text } from '../ui';
import { tbd, tbg } from '../theme';

export default function TimetableScreen() {
  const { data, error, loading, reload } = useSavedFn<any>('/timetable', () => api.get('/timetable'));
  const today = new Date().getDay();               // 0 Sunday … 6 Saturday
  const [day, setDay] = useState(today >= 1 && today <= 5 ? today - 1 : 0);
  if (loading && !data) return <Loading page />;
  const tt = data?.timetable;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {!tt ? <Card><Empty icon="calendar-outline" text={data?.message || 'No timetable yet.'} /></Card> : (
        <>
          <Section title={tt.class} />
          <View style={{ flexDirection: 'row', marginBottom: 14, backgroundColor: tbg('#e2e8f0'), borderRadius: 16, padding: 4 }}>
            {tt.days.map((d: any) => (
              <Pressable key={d.day} onPress={() => setDay(d.day)} style={{
                flex: 1, paddingVertical: 10, borderRadius: 12, alignItems: 'center',
                backgroundColor: tbg(day === d.day ? '#fff' : 'transparent'),
                ...(day === d.day ? { shadowColor: '#0f172a', shadowOpacity: 0.08, shadowRadius: 6, shadowOffset: { width: 0, height: 2 }, elevation: 1 } : {}),
              }}>
                <Text style={{ color: day === d.day ? C.brand : C.muted, fontWeight: '700' }}>{d.name.slice(0, 3)}</Text>
              </Pressable>
            ))}
          </View>
          <Card style={{ paddingVertical: 8 }}>
            {!tt.has_entries ? <P muted>Your class timetable has not been set yet.</P> : null}
            {tt.days[day].periods.map((p: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderBottomWidth: i < tt.days[day].periods.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9') }}>
                <Text style={{ width: 100, color: C.muted, fontSize: 13, fontWeight: '600' }}>{p.start}–{p.end}</Text>
                {p.is_break ? <Icon name="cafe-outline" size={16} color={C.faint} style={{ marginRight: 8 }} />
                  : <View style={{ width: 4, alignSelf: 'stretch', borderRadius: 2, backgroundColor: p.subject ? C.brand : C.line, marginRight: 10, opacity: 0.8 }} />}
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: p.is_break ? '400' : '700', color: p.is_break ? C.muted : C.ink }}>
                    {p.is_break ? (p.slot || 'Break') : (p.subject || 'Free')}
                  </Text>
                  {p.teacher ? <Text style={{ color: C.muted, fontSize: 13 }}>{p.teacher}{p.room ? ' · ' + p.room : ''}</Text> : null}
                </View>
              </View>
            ))}
          </Card>
        </>
      )}
    </Screen>
  );
}
