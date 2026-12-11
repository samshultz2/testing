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
  if (error && !data) {
    return (
      <Screen>
        <ErrorBox message={error} onRetry={reload} />
        <Button title="Open offline sets" kind="ghost" onPress={() => navigation.navigate('Offline')} />
      </Screen>
    );
  }
  const d = data, ov = d.overview || {};
  const reasons = d.report_reasons;
  const go = (screen: string, params: any = {}) => navigation.navigate(screen, { reasons, ...params });
  const work = (d.work || []).filter((w: any) => !w.done);
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {d.countdown ? (
        <Card style={{ backgroundColor: C.brand, borderColor: C.brand }}>
          <Text style={{ color: '#fff', fontSize: 18, fontWeight: '700' }}>{d.countdown.days} days to JAMB</Text>
          {d.target ? <Text style={{ color: '#d8f3ea' }}>Target {d.target.score}{d.target.course ? ' · ' + d.target.course : ''}</Text> : null}
        </Card>
      ) : null}

      {work.length ? (
        <>
          <H2>From your teacher</H2>
          <Card style={{ paddingVertical: 4 }}>
            {work.map((w: any) => (
              <Row key={w.id} title={w.title}
                sub={`${w.subject} · ${w.total} questions${w.due ? (w.overdue ? ' · overdue' : w.days_left === 0 ? ' · due today' : ` · due in ${w.days_left} day${w.days_left === 1 ? '' : 's'}`) : ''}${w.note ? '\n' + w.note : ''}`}
                right={w.overdue ? <Pill text="Late" color={C.bad} /> : undefined}
                onPress={() => go('Practice', { source: `/study/work/${w.id}`, workId: w.id, title: w.title })} />
            ))}
          </Card>
        </>
      ) : null}

      <Card>
        <H2>Daily mix</H2>
        <P muted style={{ marginBottom: 10 }}>
          {d.daily.done ? `Done today — ${d.daily.correct ?? 0}/${d.daily.size} correct.` : `${d.daily.size} questions picked for you today.`}
          {d.daily.streak ? `  🔥 ${d.daily.streak}-day streak` : ''}
        </P>
        <Button title={d.daily.done ? 'Do it again' : 'Start Daily mix'} onPress={() => go('Practice', { daily: true, title: 'Daily mix' })} />
      </Card>

      {(d.plan_today || []).length ? (
        <Card>
          <H2>Today’s plan</H2>
          {d.plan_today.map((b: any, k: number) => (
            <Text key={k} style={{ color: b.complete ? C.good : C.ink, paddingVertical: 3 }}>
              {b.complete ? '✓ ' : '• '}{b.topic || b.subject}{b.kind === 'topic' ? ` (${b.subject})` : ''} — {b.done}/{b.need}
            </Text>
          ))}
          <Text style={{ color: C.brand, fontWeight: '700', marginTop: 6 }} onPress={() => go('Plan')}>See the week ›</Text>
        </Card>
      ) : null}

      {d.fix && d.fix.left ? (
        <Card style={{ borderColor: C.warn }}>
          <H2>Fix your mock</H2>
          <P muted style={{ marginBottom: 10 }}>{d.fix.left} of {d.fix.total} questions you missed in {d.fix.name} still to put right.</P>
          <Button title="Fix them" onPress={() => go('Practice', { source: '/study/fix', title: 'Fix your mock' })} />
        </Card>
      ) : null}

      <View style={{ flexDirection: 'row', gap: 10 }}>
        <Card style={{ flex: 1 }}>
          <Text style={{ color: C.muted, fontSize: 12 }}>Answered</Text>
          <Text style={{ fontSize: 22, fontWeight: '700' }}>{ov.answered ?? 0}</Text>
          <Text style={{ color: C.muted, fontSize: 12 }}>{ov.accuracy != null ? ov.accuracy + '% right' : ''}</Text>
        </Card>
        <Card style={{ flex: 1 }}>
          <Text style={{ color: C.muted, fontSize: 12 }}>Flashcards due</Text>
          <Text style={{ fontSize: 22, fontWeight: '700' }}>{d.cards?.due ?? 0}</Text>
          <Text style={{ color: C.brand, fontSize: 13, fontWeight: '700' }} onPress={() => go('Cards')}>Open cards ›</Text>
        </Card>
      </View>

      {d.projection?.total != null ? (
        <Card>
          <H2>Projected JAMB score</H2>
          <Text style={{ fontSize: 28, fontWeight: '800', color: C.brandDark }}>{d.projection.total}</Text>
          <Text style={{ color: C.brand, fontWeight: '700', marginTop: 6 }} onPress={() => go('Progress')}>See progress ›</Text>
        </Card>
      ) : null}

      <H2>More ways to study</H2>
      <Card style={{ paddingVertical: 4 }}>
        <Row title={d.paper_open ? 'Practice paper — carry on' : 'Practice paper'}
          sub={d.past_papers?.length ? `Last: ${d.past_papers[0].total}/${d.past_papers[0].out_of}` : 'A full timed paper on your own'}
          onPress={() => (d.paper_open ? go('PaperSit', { id: d.paper_open }) : go('PaperHome'))} />
        {d.novel ? <Row title="The JAMB novel" sub={d.novel.split(' — ')[0]} onPress={() => go('Novel')} /> : null}
        {d.sprint ? <Row title="English sprint" sub="Quick lexis and structure questions" onPress={() => go('Sprint')} /> : null}
        <Row title="This week’s plan" onPress={() => go('Plan')} />
        {d.leaderboard ? <Row title="Class leaderboard" sub={d.leaderboard.me ? `You: #${d.leaderboard.me.rank} of ${d.leaderboard.size}` : undefined} onPress={() => go('Leaderboard')} /> : null}
        <Row title="Study with no data" sub="Save question sets to this phone" onPress={() => go('Offline')} />
      </Card>

      <H2>Practise by subject</H2>
      <Card style={{ paddingVertical: 4 }}>
        {!d.subjects.length ? <P muted>No past questions yet. Ask your school to add them.</P> : null}
        {d.subjects.map((s: any) => (
          <Row key={s.id} title={s.name}
            sub={`${s.questions} questions${s.tried ? ` · ${s.tried} tried` : ''}${s.accuracy != null ? ` · ${s.accuracy}% right` : ''}`}
            right={s.mine ? <Pill text="Mine" /> : undefined}
            onPress={() => go('StudySubject', { subjectId: s.id, name: s.name })} />
        ))}
      </Card>
    </Screen>
  );
}
