/** Challenge a friend: both answer the same 10 questions, then compare. */
import React, { useEffect, useMemo, useRef, useState } from 'react';
import { formatSteps } from '../components/steps';
import { View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import QuestionView from '../components/QuestionView';
import { useLoad } from '../useLoad';
import { useSavedLoad } from '../useSaved';
import { Chips } from './StudyMoreScreens';
import { Button, C, Card, Empty, ErrorBox, Field, Hero, HeroChips, HeroText, HeroTitle, Loading, P, Pill, Row, Screen, Section, Text } from '../ui';
import { tbg } from '../theme';

const STATUS: Record<string, [string, any]> = {
  your_turn: ['Your turn', 'amber'], waiting: ['Waiting for them', 'slate'], done: ['Finished', 'indigo'],
  expired: ['Ended', 'slate'], declined: ['Turned down', 'slate'],
};

function line(c: any) {
  if (c.status === 'done') {
    const r = c.result === 'win' ? 'You won' : c.result === 'lose' ? `${c.friend} won` : 'Draw';
    return `${r} · you ${c.my_score}, ${c.friend} ${c.friend_score}`;
  }
  if (c.status === 'waiting') return `You got ${c.my_score}/${c.questions}. Waiting for ${c.friend}.`;
  if (c.status === 'your_turn') return c.friend_done ? `${c.friend} has played. Your turn!` : `${c.questions} questions`;
  return c.status === 'declined' ? 'Turned down' : 'Ended before both played';
}

export function ChallengesScreen({ navigation }: any) {
  const { data, error, loading, reload } = useSavedLoad<any>('/study/challenges');
  const [friend, setFriend] = useState<number | null>(null);
  const [subject, setSubject] = useState<number | null>(null);
  const [q, setQ] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const [all, setAll] = useState(false);
  useEffect(() => navigation.addListener('focus', () => reload()), [navigation]); // eslint-disable-line react-hooks/exhaustive-deps

  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const mates = (data.classmates as any[]).filter((m) => !q || m.name.toLowerCase().includes(q.toLowerCase()));
  // a short list (the chosen classmate first); "Show all" or a search for more
  const SHORT = 6;
  const shown = all || q ? mates.slice(0, 60)
    : [...mates.filter((m) => m.id === friend), ...mates.filter((m) => m.id !== friend)].slice(0, SHORT);
  const chosen = data.classmates.find((m: any) => m.id === friend);
  const groups: [string, any[]][] = [
    ['Your turn', data.challenges.filter((c: any) => c.status === 'your_turn')],
    ['Waiting for a friend', data.challenges.filter((c: any) => c.status === 'waiting')],
    ['Finished', data.challenges.filter((c: any) => !['your_turn', 'waiting'].includes(c.status))],
  ];

  const start = async () => {
    if (!friend || !subject) return;
    setBusy(true); setMsg('');
    try {
      const r = await api.post('/study/challenges', { friend_id: friend, subject_id: subject });
      setFriend(null);
      navigation.navigate('Challenge', { id: r.challenge.id, start: r });
    } catch (e: any) { setMsg(e.message); } finally { setBusy(false); }
  };

  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Hero compact>
        <HeroTitle>Challenge a friend</HeroTitle>
        <HeroText>You both answer the same {data.questions} past questions. Most right wins; if it's a tie, the faster one wins.</HeroText>
        <HeroChips items={[[data.wins, 'won'], [data.played, 'played']]} />
      </Hero>

      {groups.map(([title, list]) => list.length ? (
        <React.Fragment key={title}>
          <Section title={title} />
          <Card style={{ paddingVertical: 4 }}>
            {list.map((c: any) => (
              <Row key={c.id} icon={c.status === 'done' ? (c.result === 'win' ? 'trophy' : 'flag-outline') : 'flash'}
                tint={c.status === 'your_turn' ? 'amber' : c.result === 'win' ? 'green' : 'indigo'}
                title={`${c.sent_by_me ? 'You → ' : ''}${c.friend} · ${c.subject}`} sub={line(c)}
                right={<Pill text={STATUS[c.status]?.[0] || c.status} tint={STATUS[c.status]?.[1]} />}
                onPress={() => navigation.navigate('Challenge', { id: c.id })} />
            ))}
          </Card>
        </React.Fragment>
      ) : null)}

      <Section title="New challenge" />
      <Card>
        {!data.classmates.length ? <P muted>You need to be in a class this term to challenge classmates.</P> : !data.subjects.length
          ? <P muted>There aren't enough questions yet for a challenge.</P> : (
          <>
            <Text style={{ fontWeight: '700', marginBottom: 6 }}>1. Pick a subject</Text>
            <Chips items={data.subjects.map((s: any) => [String(s.id), s.name] as [string, string])} value={subject ? String(subject) : ''}
              onChange={(v) => setSubject(Number(v))} />
            <Text style={{ fontWeight: '700', marginVertical: 6 }}>2. Pick a classmate{chosen ? `: ${chosen.name}` : ''}</Text>
            {data.classmates.length > 8 ? <Field label="Find a classmate" icon="search" value={q} onChangeText={setQ} autoCorrect={false} /> : null}
            {shown.map((m: any) => (
              <Row key={m.id} icon={friend === m.id ? 'checkmark-circle' : 'person-outline'} tint={friend === m.id ? 'green' : 'slate'}
                title={m.name} onPress={() => setFriend(m.id)} />
            ))}
            {!mates.length ? <P muted>No classmate matches “{q}”.</P> : null}
            {!q && mates.length > SHORT ? (
              <Button title={all ? 'Show fewer' : `Show all ${mates.length} classmates`} kind="soft"
                onPress={() => setAll((x) => !x)} style={{ marginTop: 4 }} />
            ) : null}
            {msg ? <P style={{ color: C.bad, marginTop: 6 }}>{msg}</P> : null}
            <Button title={chosen && subject ? `Challenge ${chosen.name}` : 'Challenge'} icon="flash" busy={busy}
              disabled={!friend || !subject} style={{ marginTop: 10 }} onPress={start} />
            <P muted style={{ marginTop: 6 }}>You play first. They get a notification and have {data.days_open} days to play.</P>
          </>
        )}
      </Card>
      <View style={{ height: 20 }} />
    </Screen>
  );
}

export function ChallengeScreen({ route, navigation }: any) {
  const { id, start } = route.params || {};
  const { baseUrl } = useAuth();
  const { data: loaded, error, loading, reload } = useLoad(() => (start ? Promise.resolve(start) : api.get(`/study/challenges/${id}`)));
  const [data, setData] = useState<any>(null);
  useEffect(() => { if (loaded) setData(loaded); }, [loaded]);
  const [i, setI] = useState(0);
  const [picks, setPicks] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const began = useRef(Date.now());

  const items: any[] = data?.items || data?.review || [];
  const reviewing = !!data?.review;
  const c = data?.challenge;
  const q = items[i];
  const view = useMemo(() => {
    if (!q) return null;
    const right = reviewing ? q.correct : null;
    const label = (k: string | null) => (k ? 'ABCDEFGH'.charAt(q.options.findIndex(([L]: any) => L === k)) : '—');
    const extra = reviewing ? [
      `<b>${q.mine === right ? 'You got it right' : `Answer: ${label(right)}`}</b> · you picked ${label(q.mine)}`
        + (c.friend_done && c.friend_score != null ? ` · ${c.friend} picked ${label(q.friend)}` : ''),
      formatSteps(q.explain || ''),
    ].filter(Boolean).join('<br><br>') : '';
    return {
      num: `${c?.subject || ''} · ${q.year || ''}`.replace(/ · $/, ''), html: q.html, image: q.image, passage: q.passage,
      selected: reviewing ? q.mine : picks[q.id] || null, locked: reviewing,
      options: q.options.map(([L, h]: any, n: number) => ({ key: L, label: 'ABCDEFGH'.charAt(n), html: h,
        state: reviewing ? (L === right ? 'right' : L === q.mine ? 'wrong' : null) : null })),
      extra,
    };
  }, [q, picks, reviewing, c]);

  if (loading && !data) return <Loading page text="Getting the questions…" />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (!c) return <Loading page />;

  const handIn = async () => {
    const missing = items.filter((x) => !picks[x.id]).length;
    if (!(await confirm('Hand in?', missing ? `${missing} not answered — they count as wrong. You can't play again.` : 'You can only play once.', 'Hand in'))) return;
    setBusy(true); setErr('');
    try {
      const r = await api.post(`/study/challenges/${c.id}/submit`, { answers: picks, seconds: Math.round((Date.now() - began.current) / 1000) });
      setData(r); setI(0);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  if (!items.length) {
    const decline = async () => {
      if (!(await confirm('Turn down this challenge?', `${c.friend} will see that you turned it down.`, 'Turn down'))) return;
      try { await api.post(`/study/challenges/${c.id}/decline`); navigation.goBack(); } catch (e: any) { setErr(e.message); }
    };
    return (
      <Screen>
        <Card>
          <Text style={{ fontWeight: '800', fontSize: 18, marginBottom: 6 }}>{c.friend} · {c.subject}</Text>
          <P muted>{line(c)}</P>
          {err ? <P style={{ color: C.bad }}>{err}</P> : null}
          {c.status === 'your_turn' && !c.sent_by_me ? <Button title="Turn down" kind="ghost" style={{ marginTop: 10 }} onPress={decline} /> : null}
        </Card>
        {!c.items ? <Empty icon="hourglass-outline" text="Nothing to play here." /> : null}
      </Screen>
    );
  }

  const header = reviewing ? (
    <View style={{ padding: 12, backgroundColor: tbg(c.result === 'win' ? '#ecfdf5' : C.soft) }}>
      <Text style={{ textAlign: 'center', fontWeight: '800', fontSize: 16, color: C.ink }}>
        {c.status === 'done' ? (c.result === 'win' ? '🏆 You won!' : c.result === 'lose' ? `${c.friend} won this one` : "It's a draw")
          : `You got ${c.my_score} of ${c.questions}`}
      </Text>
      <Text style={{ textAlign: 'center', color: C.muted, marginTop: 2 }}>
        {c.status === 'done' ? `You ${c.my_score} · ${c.friend} ${c.friend_score}` : `Waiting for ${c.friend} to play. You'll get a notification.`}
      </Text>
    </View>
  ) : null;

  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, fontWeight: '700', color: C.ink }} numberOfLines={1}>vs {c.friend} · {i + 1}/{items.length}</Text>
        {!reviewing ? <Text style={{ color: C.brandDark, fontWeight: '700' }}>{Object.keys(picks).length} answered</Text> : null}
      </View>
      {header}
      {err ? <Text style={{ backgroundColor: tbg('#fff6f5'), color: C.bad, padding: 8 }} onPress={() => setErr('')}>{err}</Text> : null}
      <QuestionView base={baseUrl} q={view} onPick={(k) => { if (!reviewing) setPicks((p) => ({ ...p, [q.id]: k })); }} />
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="" label="Back" icon="chevron-back" kind="ghost" onPress={() => setI(Math.max(0, i - 1))} disabled={i === 0} style={{ width: 52 }} />
        {i < items.length - 1
          ? <Button title="Next" iconRight="chevron-forward" onPress={() => setI(i + 1)} style={{ flex: 1 }} />
          : reviewing ? <Button title="Done" onPress={() => navigation.goBack()} style={{ flex: 1 }} />
            : <Button title="Hand in" busy={busy} onPress={handIn} style={{ flex: 1 }} />}
      </View>
    </View>
  );
}
