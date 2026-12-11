import React from 'react';
import { Text, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, H2, Loading, P, Pill, Row, Screen } from '../ui';

export default function StudyScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study'));
  useFocusEffect(React.useCallback(() => { reload(); }, [reload]));
  if (loading && !data) return <Loading />;
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const d = data, ov = d.overview || {};
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {d.countdown ? (
        <Card style={{ backgroundColor: C.brand, borderColor: C.brand }}>
          <Text style={{ color: '#fff', fontSize: 18, fontWeight: '700' }}>{d.countdown.days} days to JAMB</Text>
          {d.target ? <Text style={{ color: '#d8f3ea' }}>Target {d.target.score}{d.target.course ? ' · ' + d.target.course : ''}</Text> : null}
        </Card>
      ) : null}
      <Card>
        <H2>Daily mix</H2>
        <P muted style={{ marginBottom: 10 }}>
          {d.daily.done ? `Done today — ${d.daily.correct ?? 0}/${d.daily.size} correct.` : `${d.daily.size} questions picked for you today.`}
          {d.daily.streak ? `  🔥 ${d.daily.streak}-day streak` : ''}
        </P>
        <Button title={d.daily.done ? 'Do it again' : 'Start Daily mix'} onPress={() => navigation.navigate('Practice', { daily: true, title: 'Daily mix' })} />
      </Card>
      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Card style={{ flex: 1 }}>
          <Text style={{ color: C.muted, fontSize: 12 }}>Answered</Text>
          <Text style={{ fontSize: 22, fontWeight: '700' }}>{ov.answered ?? 0}</Text>
          <Text style={{ color: C.muted, fontSize: 12 }}>{ov.accuracy != null ? ov.accuracy + '% right' : ''}</Text>
        </Card>
        <Card style={{ flex: 1 }}>
          <Text style={{ color: C.muted, fontSize: 12 }}>Flashcards due</Text>
          <Text style={{ fontSize: 22, fontWeight: '700' }}>{d.cards?.due ?? 0}</Text>
          <Text style={{ color: C.brand, fontSize: 13, fontWeight: '700' }} onPress={() => navigation.navigate('Cards')}>Open cards ›</Text>
        </Card>
      </View>
      {d.projection?.total != null ? (
        <Card>
          <H2>Projected JAMB score</H2>
          <Text style={{ fontSize: 28, fontWeight: '800', color: C.brandDark }}>{d.projection.total}</Text>
          <Text style={{ color: C.brand, fontWeight: '700', marginTop: 6 }} onPress={() => navigation.navigate('Progress')}>See progress ›</Text>
        </Card>
      ) : null}
      <H2>Practise by subject</H2>
      <Card style={{ paddingVertical: 4 }}>
        {!d.subjects.length ? <P muted>No past questions yet. Ask your school to add them.</P> : null}
        {d.subjects.map((s: any) => (
          <Row key={s.id} title={s.name}
            sub={`${s.questions} questions${s.tried ? ` · ${s.tried} tried` : ''}${s.accuracy != null ? ` · ${s.accuracy}% right` : ''}`}
            right={s.mine ? <Pill text="Mine" /> : undefined}
            onPress={() => navigation.navigate('StudySubject', { subjectId: s.id, name: s.name })} />
        ))}
      </Card>
    </Screen>
  );
}
