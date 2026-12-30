import React from 'react';
import { View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { useSavedFn } from '../useSaved';
import {
  Button, C, Card, Empty, ErrorBox, F, Group, Hero, HeroChips, HeroText, HeroTitle, IconBox, Loading, Meta, PageHead,
  Pill, Row, Screen, Section, Text,
} from '../ui';
import { tbd } from '../theme';

function ExamCard({ e, onOpen }: { e: any; onOpen?: () => void }) {
  const done = e.status === 'Submitted';
  const live = e.status === 'In progress';
  const open = e.state === 'open';
  return (
    <Card style={open || live ? { borderWidth: 1.5, borderColor: tbd('#c7d2fe') } : undefined}>
      <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
        <IconBox name={done ? 'checkmark-done' : 'create'} tint={done ? 'green' : 'indigo'} size={46} />
        <View style={{ flex: 1, marginLeft: 14 }}>
          <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
            <Text style={{ flex: 1, fontSize: 17, fontWeight: '700', color: C.ink, marginRight: 8 }}>{e.title}</Text>
            {done ? <Pill text={`${e.score ?? ''}/${e.total ?? ''}`} tint="green" />
              : live ? <Pill text="IN PROGRESS" tint="amber" />
              : open ? <Pill text="OPEN NOW" tint="green" />
              : <Pill text={e.message || 'Closed'} tint="slate" />}
          </View>
          {e.subject ? <Text style={{ color: C.muted, marginTop: 2 }}>{e.subject}</Text> : null}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 4 }}>
            <Meta icon="list" text={`${e.questions} questions`} />
            <Meta icon="timer-outline" text={`${e.duration_minutes} min`} />
            {e.window ? <Meta icon="time-outline" text={e.window} /> : null}
          </View>
        </View>
      </View>
      {onOpen ? (
        <Button title={done ? 'See result' : live ? 'Continue' : 'Start'} icon={done ? 'stats-chart' : 'arrow-forward'}
          kind={done ? 'soft' : 'primary'} onPress={onOpen} style={{ marginTop: 16 }} />
      ) : null}
    </Card>
  );
}

export default function ExamsScreen({ navigation }: any) {
  const cbt = useSavedFn<any>('/cbt/exams', () => api.get('/cbt/exams'));
  const mock = useSavedFn<any>('/mock/exams', () => api.get('/mock/exams'));
  const reload = () => { cbt.reload(); mock.reload(); };
  useFocusEffect(React.useCallback(() => { reload(); }, []));   // eslint-disable-line react-hooks/exhaustive-deps
  const exams = cbt.data?.exams || [];
  const openN = exams.filter((e: any) => e.state === 'open' && e.status !== 'Submitted').length;
  const doneN = exams.filter((e: any) => e.status === 'Submitted').length;
  const rec = mock.data?.record;
  return (
    <Screen top refreshing={cbt.loading || mock.loading} onRefresh={reload}>
      <PageHead title="Tests" sub="Class tests and Mock JAMB" />
      <Hero compact>
        <HeroTitle>{openN ? `${openN} test${openN === 1 ? '' : 's'} open now` : 'No test open right now'}</HeroTitle>
        <HeroText>You’ll need each test’s password from your teacher. Good luck!</HeroText>
        <HeroChips items={[[exams.length, 'today'], [openN, 'open now'], [doneN, 'done']]} />
      </Hero>

      <Section title="Today’s tests" />
      {cbt.error ? <ErrorBox message={cbt.error} onRetry={cbt.reload} /> : null}
      {cbt.loading && !cbt.data ? <Loading /> : null}
      {cbt.data && !exams.length ? (
        <Card><Empty icon="cafe-outline" text={cbt.data.has_class ? 'No tests for your class today.' : 'You are not in a class for this term yet.'} /></Card>
      ) : null}
      {exams.map((e: any) => {
        const done = e.status === 'Submitted', live = e.status === 'In progress';
        const go = done ? () => navigation.navigate('CbtResult', { examId: e.id })
          : (e.state === 'open' || live) ? () => navigation.navigate('CbtSit', { exam: e }) : undefined;
        return <ExamCard key={e.id} e={e} onOpen={go} />;
      })}

      <Section title="Mock JAMB" />
      {mock.error ? <ErrorBox message={mock.error} onRetry={mock.reload} /> : null}
      {mock.loading && !mock.data ? <Loading /> : null}
      <Group>
        {mock.data && !mock.data.exams.length ? <Empty icon="document-text-outline" text="No Mock JAMB is open for you right now." /> : null}
        {mock.data?.exams.map((e: any) => (
          <Row key={e.id} icon="document-text" tint="slate" title={e.name}
            sub={`${e.subjects} subjects · ${e.duration_minutes} min${e.date ? ' · ' + e.date : ''}`}
            right={e.submitted ? <Pill text={`${e.score}/400`} tint="green" /> : e.in_progress ? <Pill text="Continue" tint="amber" /> : <Pill text="Start" tint="indigo" />}
            onPress={() => e.submitted ? navigation.navigate('MockResult', { examId: e.id })
              : navigation.navigate('MockSit', { exam: e })} />
        ))}
      </Group>
      {rec ? (
        <>
          <Section title="Your Mock JAMB record" />
          <Card>
            <View style={{ flexDirection: 'row', marginBottom: 6 }}>
              {[['Best', rec.best], ['Last', rec.last], ['Change', rec.change != null ? `${rec.change >= 0 ? '+' : ''}${rec.change}` : '—']].map(([l, v]: any) => (
                <View key={l} style={{ flex: 1, alignItems: 'center' }}>
                  <Text style={{ fontFamily: F.head, fontSize: 24, color: l === 'Change' && rec.change < 0 ? C.bad : C.ink }}>{v}</Text>
                  <Text style={{ color: C.muted, fontSize: 12 }}>{l}</Text>
                </View>
              ))}
            </View>
            {rec.items.slice().reverse().map((it: any, i: number) => (
              <Row key={i} title={it.name} sub={it.subjects.map((s: any) => `${s.name} ${s.score}`).join(' · ')}
                right={<Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink }}>{it.total}</Text>}
                onPress={it.online ? () => navigation.navigate('MockResult', { examId: it.exam_id }) : undefined} />
            ))}
          </Card>
        </>
      ) : null}
    </Screen>
  );
}
