// Practice papers: a full JAMB-style paper the student sits on their own
// (30 minutes a subject, up to four subjects). Never counts as a school mock.
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { useKeepAwake } from 'expo-keep-awake';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import Palette from '../components/Palette';
import QuestionView from '../components/QuestionView';
import WebDoc from '../components/WebDoc';
import { reviewHtml } from '../components/review';
import { useAnswers, useCountdown } from '../useAnswers';
import { useLoad } from '../useLoad';
import { Button, C, CalcButton, Card, ErrorBox, H1, H2, Loading, P, Row, Screen, fmtClock, Text } from '../ui';
import { isCalcSubject } from '../calc';

export function PaperHomeScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/papers'));
  useFocusEffect(React.useCallback(() => { reload(); }, [reload]));
  const [chosen, setChosen] = useState<number[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  if (loading && !data) return <Loading page />;
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const pick = chosen ?? data.chosen;
  const toggle = (id: number) => setChosen(pick.includes(id) ? pick.filter((x: number) => x !== id)
    : pick.length >= data.max_subjects ? pick : [...pick, id]);
  const start = async () => {
    setBusy(true); setErr('');
    try {
      const r = await api.post('/study/papers', { subject_ids: pick });
      navigation.navigate('PaperSit', { id: r.id });
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <P muted style={{ marginBottom: 10 }}>A full paper on your own, timed like JAMB ({data.minutes_per_subject} minutes a subject). It doesn't count towards school mocks.</P>
      {data.current ? (
        <Card style={{ borderColor: C.brand }}>
          <H2>You have a paper in progress</H2>
          <Button title="Carry on" onPress={() => navigation.navigate('PaperSit', { id: data.current })} />
        </Card>
      ) : (
        <Card>
          <H2>Choose up to {data.max_subjects} subjects</H2>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
            {data.subjects.map((s: any) => {
              const on = pick.includes(s.id);
              return (
                <Pressable key={s.id} onPress={() => toggle(s.id)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
                  <Text style={{ color: on ? '#fff' : C.brandDark, fontWeight: '600' }}>{s.name}</Text>
                </Pressable>
              );
            })}
          </View>
          <P muted style={{ marginBottom: 10 }}>{pick.length} chosen · {pick.length * data.minutes_per_subject} minutes</P>
          <Button title="Start paper" busy={busy} disabled={!pick.length} onPress={start} />
          {err ? <Text style={{ color: C.bad, marginTop: 8 }}>{err}</Text> : null}
        </Card>
      )}
      {data.past.length ? (
        <>
          <H2>Past papers</H2>
          <Card style={{ paddingVertical: 4 }}>
            {data.past.map((p: any) => (
              <Row key={p.id} title={`${p.total} / ${p.out_of}`} sub={`${p.subjects.join(', ')}${p.submitted_at ? ' · ' + p.submitted_at.slice(0, 10) : ''}`}
                onPress={() => navigation.navigate('PaperResult', { id: p.id })} />
            ))}
          </Card>
        </>
      ) : null}
    </Screen>
  );
}

type Flat = { id: number; html: string; image: string; options: [string, string][]; passage: any };

export function PaperSitScreen({ route, navigation }: any) {
  useKeepAwake();
  const { baseUrl } = useAuth();
  const id = route.params.id;
  const [paper, setPaper] = useState<any>(null);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [sub, setSub] = useState(0);
  const [pos, setPos] = useState<number[]>([]);
  const [pal, setPal] = useState(false);
  const sync = useAnswers(`/study/papers/${id}/answers`);
  const submitted = useRef(false);

  const subjects: { id: number; name: string; qs: Flat[] }[] = useMemo(() => (paper?.subjects || []).map((s: any) => ({
    id: s.id, name: s.name,
    qs: s.groups.flatMap((g: any) => g.questions.map((q: any) => ({ ...q, passage: g.passage || null }))),
  })), [paper]);

  const load = useCallback(async () => {
    setErr('');
    try {
      const p = await api.get(`/study/papers/${id}`);
      if (p.status === 'submitted') { submitted.current = true; navigation.replace('PaperResult', { id }); return; }
      setPaper(p); sync.setAnswers(p.answers || {}); setPos(p.subjects.map(() => 0));
    } catch (e: any) { setErr(e.message); }
  }, [id, navigation, sync]);
  useEffect(() => { load(); }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  const finish = useCallback(async () => {
    if (submitted.current) return;
    submitted.current = true; setBusy(true);
    try {
      try { await sync.flush(); } catch { /* sent with the submit */ }
      await api.post(`/study/papers/${id}/submit`, { answers: sync.answers });
      navigation.replace('PaperResult', { id });
    } catch (e: any) {
      submitted.current = false; setBusy(false);
      setErr(e.message + ' Your answers are kept — tap Submit again when you are online.');
    }
  }, [id, navigation, sync]);
  const left = useCountdown(paper ? paper.remaining : null, () => finish());

  useEffect(() => navigation.addListener('beforeRemove', (e: any) => {
    if (!paper || submitted.current) return;
    e.preventDefault();
    confirm('Leave the paper?', 'Your answers are saved and the timer keeps running.', 'Leave').then((ok) => {
      if (ok) { sync.flush().catch(() => {}); navigation.dispatch(e.data.action); }
    });
  }), [navigation, paper, sync]);

  if (!paper) return err ? <Screen><ErrorBox message={err} onRetry={load} /></Screen> : <Loading page text="Preparing your paper…" />;
  const S = subjects[sub];
  const i = pos[sub] || 0;
  const q = S.qs[i];
  const total = subjects.reduce((n, s) => n + s.qs.length, 0);
  const answered = subjects.reduce((n, s) => n + s.qs.filter((x) => sync.answers[String(x.id)]).length, 0);
  const go = (k: number) => setPos(pos.map((p, j) => (j === sub ? k : p)));
  const lastOfAll = sub === subjects.length - 1 && i === S.qs.length - 1;
  if (!q) return <Screen><P muted>No questions in {S.name}.</P></Screen>;
  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, color: C.muted }}>{answered}/{total} answered</Text>
        {isCalcSubject(S.name) ? <CalcButton onPress={() => navigation.navigate('Calculator')} /> : null}
        <Text style={{ fontWeight: '700', fontSize: 17, color: left < 300 ? C.bad : C.brandDark }}>{fmtClock(left)}</Text>
      </View>
      <View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ padding: 8, gap: 6 }}>
          {subjects.map((s, j) => (
            <Pressable key={s.id} onPress={() => setSub(j)} style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: j === sub ? C.brand : C.soft }}>
              <Text style={{ color: j === sub ? '#fff' : C.brandDark, fontWeight: '700' }}>{s.name}</Text>
            </Pressable>
          ))}
        </ScrollView>
      </View>
      {err ? <Text style={{ backgroundColor: '#fff6f5', color: C.bad, padding: 10 }}>{err}</Text> : null}
      {sync.lastError ? <Text style={{ backgroundColor: '#f2f2f2', color: C.muted, padding: 8, fontSize: 13 }}>{sync.lastError}</Text> : null}
      <QuestionView base={baseUrl} onPick={(k) => sync.set(q.id, k)}
        q={{ num: `${S.name} · Question ${i + 1} of ${S.qs.length}`, html: q.html, image: q.image || null, passage: q.passage,
             selected: sync.answers[String(q.id)] || null,
             // options arrive shuffled as [letter, html]; show them A–D in that order
             options: q.options.map(([L, h], k) => ({ key: L, label: 'ABCDE'[k], html: h })) }} />
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="Back" icon="chevron-back" kind="ghost" style={{ flex: 1 }} disabled={i === 0 && sub === 0}
          onPress={() => (i > 0 ? go(i - 1) : setSub(sub - 1))} />
        <Button title={`${i + 1}/${S.qs.length}`} kind="ghost" style={{ flex: 1 }} onPress={() => setPal(true)} />
        {!lastOfAll
          ? <Button title="Next" iconRight="chevron-forward" style={{ flex: 1 }} onPress={() => (i < S.qs.length - 1 ? go(i + 1) : setSub(sub + 1))} />
          : <Button title="Submit" busy={busy} style={{ flex: 1 }} onPress={async () => {
              const missing = total - answered;
              if (await confirm('Submit your paper?', missing ? `You have ${missing} unanswered question(s) — they count as wrong.` : 'Mark your paper now?', 'Submit')) finish();
            }} />}
      </View>
      <Palette visible={pal} title={S.name} count={S.qs.length} current={i} onClose={() => setPal(false)} onPick={go}
        answered={(k) => !!sync.answers[String(S.qs[k].id)]} />
    </View>
  );
}

export function PaperResultScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const id = route.params.id;
  const { data, error, loading, reload } = useLoad(() => api.get(`/study/papers/${id}`), [id]);
  const [sub, setSub] = useState(0);
  const [show, setShow] = useState<'score' | 'review'>('score');
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (data.status !== 'submitted') return <Screen><P>This paper is still in progress.</P></Screen>;
  const chip = (label: string, on: boolean, press: () => void, key?: any) => (
    <Pressable key={key ?? label} onPress={press} style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
      <Text style={{ color: on ? '#fff' : C.brandDark, fontWeight: '700' }}>{label}</Text>
    </Pressable>
  );
  if (show === 'review') {
    const S = data.review[sub];
    const rows = (S?.rows || []).map((r: any, k: number) => ({
      n: k + 1, html: r.html, image: r.image || null, passage: r.passage ? { title: r.passage, html: '' } : null,
      state: r.ok ? 'correct' : r.mine ? 'wrong' : 'skipped',
      options: [
        ...(r.mine && !r.ok ? [{ label: r.mine, html: r.mine_text, pick: true, right: false }] : []),
        { label: r.key, html: r.key_text, pick: r.mine === r.key, right: true },
      ],
      explanation: r.explain,
    }));
    return (
      <View style={{ flex: 1, backgroundColor: '#fff' }}>
        <View>
          <ScrollView horizontal contentContainerStyle={{ padding: 8, gap: 6 }} showsHorizontalScrollIndicator={false}>
            {chip('‹ Scores', false, () => setShow('score'))}
            {data.review.map((s: any, j: number) => chip(s.name, j === sub, () => setSub(j), s.id))}
          </ScrollView>
        </View>
        <WebDoc base={baseUrl} body={reviewHtml(rows.map((r: any) => ({ ...r, passage: null })))} />
      </View>
    );
  }
  return (
    <Screen>
      <Card style={{ alignItems: 'center' }}>
        <P muted>Your score</P>
        <H1>{data.total} / {data.out_of}</H1>
      </Card>
      <Card>
        {data.subjects.map((s: any) => (
          <View key={s.subject_id} style={{ paddingVertical: 8 }}>
            <View style={{ flexDirection: 'row' }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{s.name}</Text>
              <Text style={{ fontWeight: '700', color: C.ink }}>{s.score}</Text>
            </View>
            <Text style={{ color: C.muted, fontSize: 12 }}>{s.correct} of {s.total} right · {s.answered} answered</Text>
          </View>
        ))}
      </Card>
      <Button title="See the answers" onPress={() => setShow('review')} />
      {data.wrong ? (
        <Button title={`Practise the ${data.wrong} you missed`} kind="ghost" style={{ marginTop: 10 }}
          onPress={() => navigation.navigate('Practice', { source: `/study/papers/${id}/mistakes`, title: 'Paper mistakes' })} />
      ) : null}
      <Button title="Back to practice papers" kind="ghost" style={{ marginTop: 10 }} onPress={() => navigation.navigate('PaperHome')} />
    </Screen>
  );
}
