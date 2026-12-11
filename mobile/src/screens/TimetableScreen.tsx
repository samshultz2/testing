import React, { useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { C, Card, ErrorBox, H2, Loading, P, Screen } from '../ui';

export default function TimetableScreen() {
  const { data, error, loading, reload } = useLoad(() => api.get('/timetable'));
  const today = new Date().getDay();               // 0 Sunday … 6 Saturday
  const [day, setDay] = useState(today >= 1 && today <= 5 ? today - 1 : 0);
  if (loading && !data) return <Loading />;
  const tt = data?.timetable;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {!tt ? <Card><P muted>{data?.message || 'No timetable yet.'}</P></Card> : (
        <>
          <H2>{tt.class}</H2>
          <View style={{ flexDirection: 'row', marginBottom: 12 }}>
            {tt.days.map((d: any) => (
              <Pressable key={d.day} onPress={() => setDay(d.day)} style={{
                flex: 1, paddingVertical: 10, marginHorizontal: 2, borderRadius: 10, alignItems: 'center',
                backgroundColor: day === d.day ? C.brand : '#fff', borderWidth: 1, borderColor: day === d.day ? C.brand : C.line,
              }}>
                <Text style={{ color: day === d.day ? '#fff' : C.ink, fontWeight: '700' }}>{d.name.slice(0, 3)}</Text>
              </Pressable>
            ))}
          </View>
          <Card>
            {!tt.has_entries ? <P muted>Your class timetable has not been set yet.</P> : null}
            {tt.days[day].periods.map((p: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
                <Text style={{ width: 112, color: C.muted }}>{p.start}–{p.end}</Text>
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
