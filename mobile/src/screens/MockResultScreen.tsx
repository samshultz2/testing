import React, { useEffect } from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useSavedFn } from '../useSaved';
import { Button, C, Card, ErrorBox, H1, H2, Loading, P, Screen, Text } from '../ui';

export default function MockResultScreen({ route, navigation }: any) {
  const examId = route.params.examId;
  const { data, error, loading, reload } = useSavedFn<any>(`/mock/${examId}/result`, () => api.get(`/mock/${examId}/result`));
  useEffect(() => {
    if (data?.status === 'grading') { const t = setTimeout(reload, 5000); return () => clearTimeout(t); }
  }, [data, reload]);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading && !data) return <Loading page />;
  if (data.status === 'grading') return <Loading page text="Marking your paper…" />;
  return (
    <Screen>
      <H1>{data.exam.name}</H1>
      <Card style={{ alignItems: 'center' }}>
        <P muted>Your score</P>
        <Text style={{ fontSize: 40, fontWeight: '800', color: C.brandDark }}>{data.total}<Text style={{ fontSize: 18, color: C.muted }}> / 400</Text></Text>
        {data.previous ? <P muted>Last mock: {data.previous.total} ({data.total - data.previous.total >= 0 ? '+' : ''}{data.total - data.previous.total})</P> : null}
      </Card>
      <Card>
        <H2>By subject</H2>
        {data.subjects.map((s: any, i: number) => {
          const st = data.stats?.[s.name];
          return (
            <View key={i} style={{ paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: C.line }}>
              <View style={{ flexDirection: 'row' }}>
                <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{s.name}</Text>
                <Text style={{ fontWeight: '700', color: C.ink }}>{s.score}</Text>
              </View>
              {st ? <Text style={{ color: C.muted, fontSize: 13 }}>{st.correct} correct of {st.total} · {st.answered} answered</Text> : null}
              <View style={{ height: 6, backgroundColor: C.soft, borderRadius: 3, marginTop: 6 }}>
                <View style={{ height: 6, width: `${Math.min(100, s.score)}%`, backgroundColor: C.brand, borderRadius: 3 }} />
              </View>
            </View>
          );
        })}
      </Card>
      {data.can_review
        ? <Button title="See answers and explanations" onPress={() => navigation.navigate('MockReview', { examId })} />
        : <P muted>Your teacher will open the answers for this mock later.</P>}
    </Screen>
  );
}
