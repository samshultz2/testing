import React from 'react';
import { Text, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, H1, H2, Loading, P, Screen } from '../ui';

export default function ProgressScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/progress'));
  if (loading && !data) return <Loading />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const p = data.projection || {};
  const ov = data.overview || {};
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Card style={{ alignItems: 'center' }}>
        <P muted>Projected JAMB score</P>
        {p.ready ? <H1>{p.total} / {p.out_of}</H1> : <P>Answer {p.need ?? 'a few'} more questions to see your projection.</P>}
        {data.target ? <P muted>Your target: {data.target.score}</P> : null}
        {p.tip ? <P muted style={{ textAlign: 'center', marginTop: 6 }}>Biggest gain: {p.tip.topic} in {p.tip.subject} (+{p.tip.points})</P> : null}
      </Card>
      <Card>
        <H2>By subject</H2>
        {(p.subjects || []).map((s: any) => (
          <View key={s.id} style={{ paddingVertical: 8 }}>
            <View style={{ flexDirection: 'row' }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{s.name}</Text>
              <Text style={{ color: C.ink, fontWeight: '700' }}>{s.score ?? '—'}</Text>
            </View>
            <View style={{ height: 6, backgroundColor: C.soft, borderRadius: 3, marginTop: 6 }}>
              <View style={{ height: 6, width: `${Math.min(100, s.score || 0)}%`, backgroundColor: C.brand, borderRadius: 3 }} />
            </View>
            <Text style={{ color: C.muted, fontSize: 12, marginTop: 3 }}>{s.answered} answered</Text>
          </View>
        ))}
      </Card>
      <Card>
        <H2>Your practice</H2>
        <P>{ov.answered ?? 0} answered · {ov.accuracy != null ? ov.accuracy + '% right' : 'no score yet'}</P>
        <P muted>{ov.this_week ?? 0} this week · {ov.streak ?? 0}-day streak · {ov.due ?? 0} due for review · {ov.mistakes ?? 0} mistakes to fix</P>
      </Card>
      {data.confidence?.misconception_ids?.length ? (
        <Card style={{ borderColor: C.warn }}>
          <H2>Sure, but wrong</H2>
          <P muted style={{ marginBottom: 10 }}>{data.confidence.misconception_ids.length} question(s) you were sure of but got wrong. Fix these first.</P>
          <Button title="Practise them" onPress={() => navigation.navigate('Practice', { source: '/study/surewrong', title: 'Sure, but wrong' })} />
        </Card>
      ) : null}
    </Screen>
  );
}
