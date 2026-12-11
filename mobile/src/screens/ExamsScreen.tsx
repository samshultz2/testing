import React from 'react';
import { Text } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { C, Card, ErrorBox, H2, Loading, P, Pill, Row, Screen } from '../ui';

export default function ExamsScreen({ navigation }: any) {
  const cbt = useLoad(() => api.get('/cbt/exams'));
  const mock = useLoad(() => api.get('/mock/exams'));
  const reload = () => { cbt.reload(); mock.reload(); };
  useFocusEffect(React.useCallback(() => { reload(); }, []));   // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <Screen refreshing={cbt.loading || mock.loading} onRefresh={reload}>
      <H2>Today’s tests</H2>
      {cbt.error ? <ErrorBox message={cbt.error} onRetry={cbt.reload} /> : null}
      {cbt.loading && !cbt.data ? <Loading /> : null}
      <Card style={{ paddingVertical: 4 }}>
        {cbt.data && !cbt.data.exams.length ? (
          <P muted>{cbt.data.has_class ? 'No tests for your class today.' : 'You are not in a class for this term yet.'}</P>
        ) : null}
        {cbt.data?.exams.map((e: any) => {
          const done = e.status === 'Submitted';
          const live = e.status === 'In progress';
          return (
            <Row key={e.id} title={e.title} sub={`${e.subject ? e.subject + ' · ' : ''}${e.questions} questions · ${e.duration_minutes} min${e.window ? ' · ' + e.window : ''}`}
              right={done ? <Pill text={`${e.score ?? ''}/${e.total ?? ''}`} /> : live ? <Pill text="Continue" color={C.warn} />
                : e.state === 'open' ? <Pill text="Open" /> : <Pill text={e.message || 'Closed'} color={C.muted} />}
              onPress={() => done ? navigation.navigate('CbtResult', { examId: e.id })
                : (e.state === 'open' || live) ? navigation.navigate('CbtSit', { exam: e }) : undefined} />
          );
        })}
      </Card>
      <H2>Mock JAMB</H2>
      {mock.error ? <ErrorBox message={mock.error} onRetry={mock.reload} /> : null}
      {mock.loading && !mock.data ? <Loading /> : null}
      <Card style={{ paddingVertical: 4 }}>
        {mock.data && !mock.data.exams.length ? <P muted>No Mock JAMB is open for you right now.</P> : null}
        {mock.data?.exams.map((e: any) => (
          <Row key={e.id} title={e.name}
            sub={`${e.subjects} subjects · ${e.duration_minutes} min${e.date ? ' · ' + e.date : ''}`}
            right={e.submitted ? <Pill text={`${e.score}/400`} /> : e.in_progress ? <Pill text="Continue" color={C.warn} /> : <Pill text="Start" />}
            onPress={() => e.submitted ? navigation.navigate('MockResult', { examId: e.id })
              : navigation.navigate('MockSit', { exam: e })} />
        ))}
      </Card>
      {mock.data?.record ? (
        <Card>
          <H2>Your Mock JAMB record</H2>
          <P>Best: <Text style={{ fontWeight: '700' }}>{mock.data.record.best}</Text> · Last: <Text style={{ fontWeight: '700' }}>{mock.data.record.last}</Text>
            {mock.data.record.change != null ? `  (${mock.data.record.change >= 0 ? '+' : ''}${mock.data.record.change})` : ''}</P>
          {mock.data.record.items.slice().reverse().map((it: any, i: number) => (
            <Row key={i} title={it.name} sub={it.subjects.map((s: any) => `${s.name} ${s.score}`).join(' · ')}
              right={<Text style={{ fontWeight: '700', color: C.ink }}>{it.total}</Text>}
              onPress={it.online ? () => navigation.navigate('MockResult', { examId: it.exam_id }) : undefined} />
          ))}
        </Card>
      ) : null}
    </Screen>
  );
}
