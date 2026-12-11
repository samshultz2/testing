import React, { useCallback, useMemo, useRef, useState } from 'react';
import { Text, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import Palette from '../components/Palette';
import QuestionView from '../components/QuestionView';
import { useCountdown } from '../useAnswers';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, H1, Loading, P, Screen, fmtClock } from '../ui';

type Item = {
  id: number; theory: boolean; html: string; options: [string, string][]; correct: string | null;
  answer: string; passage: { title: string; html: string } | null; image: string | null;
  explain: string; topic: string; year: string; body: string; bookmarked: boolean; subject: string;
};
type Mark = { picked: string | null; correct: boolean | null; key?: string; explain?: string };

export default function PracticeScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const { daily, subjectId, query, mode: m0, title } = route.params;
  const mode: 'practice' | 'quiz' | 'drill' | 'daily' = daily ? 'daily' : m0;
  const quiz = mode === 'quiz';
  const { data, error, loading, reload } = useLoad(
    () => api.get(daily ? '/study/daily' : `/study/subjects/${subjectId}/questions?${query}`), []);
  const items: Item[] = data?.items || [];
  const [i, setI] = useState(0);
  const [marks, setMarks] = useState<Record<number, Mark>>({});
  const [picks, setPicks] = useState<Record<number, string>>({});   // quiz: chosen, not yet marked
  const [handedIn, setHandedIn] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [pal, setPal] = useState(false);
  const [marked, setMarked] = useState<Record<number, boolean>>({});
  const shown = useRef(Date.now());
  const reported = useRef(false);

  const q = items[i];
  const secs = () => Math.round((Date.now() - shown.current) / 1000);
  const goto = (k: number) => { setI(k); shown.current = Date.now(); };

  const answer = async (key: string) => {
    if (!q) return;
    if (quiz) { if (!handedIn) setPicks((p) => ({ ...p, [q.id]: key })); return; }
    if (marks[q.id]) return;
    const right = key === q.correct;
    setMarks((mm) => ({ ...mm, [q.id]: { picked: key, correct: right, key: q.correct || '' } }));
    try {
      await api.post('/study/answer', { qid: q.id, selected: key, correct: right, mode: mode === 'daily' ? 'daily' : mode === 'drill' ? 'drill' : 'practice', seconds: secs() });
    } catch (e: any) { setErr(e.message); }
  };

  const theory = async (how: 'yes' | 'partly' | 'no') => {
    setMarks((mm) => ({ ...mm, [q.id]: { picked: null, correct: how === 'yes' } }));
    try { await api.post('/study/answer', { qid: q.id, correct: how === 'partly' ? 'partly' : how === 'yes', seconds: secs() }); }
    catch (e: any) { setErr(e.message); }
  };

  const handIn = useCallback(async () => {
    if (handedIn) return;
    setBusy(true);
    try {
      const r = await api.post('/study/submit', { answers: items.filter((x) => !x.theory).map((x) => ({ qid: x.id, selected: picks[x.id] || null })) });
      const mm: Record<number, Mark> = {};
      for (const x of items) {
        const res = r.results[String(x.id)];
        if (res) mm[x.id] = { picked: picks[x.id] || null, correct: res.correct, key: res.key, explain: res.explain };
      }
      setMarks(mm); setHandedIn(true); goto(0);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }, [handedIn, items, picks]);

  const left = useCountdown(quiz && data ? (data.minutes || 10) * 60 : null, () => { handIn(); });

  const score = useMemo(() => Object.values(marks).filter((x) => x.correct).length, [marks]);
  const finishedAll = items.length > 0 && (quiz ? handedIn : items.every((x) => marks[x.id]));

  const done = async () => {
    if (daily && !reported.current) {
      reported.current = true;
      try { await api.post('/study/daily/done', { correct: score }); } catch { /* not critical */ }
    }
    navigation.goBack();
  };

  const bookmark = async () => {
    try {
      const r = await api.post('/study/bookmark', { qid: q.id });
      setMarked((b) => ({ ...b, [q.id]: r.bookmarked }));
    } catch (e: any) { setErr(e.message); }
  };

  if (loading) return <Loading text="Picking questions…" />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (!q) return <Screen><Card><P muted>No questions.</P></Card></Screen>;

  const mk = marks[q.id];
  const reveal = !!mk;
  const sel = quiz && !handedIn ? (picks[q.id] || null) : (mk?.picked || null);
  const key = mk?.key || q.correct || '';
  const explain = mk?.explain || q.explain;
  const extra = reveal ? (q.theory
    ? (q.answer ? `<b>Answer:</b> ${q.answer}` : '')
    : `<b>${mk.correct ? 'Correct!' : `Answer: ${'ABCDE'['ABCDE'.indexOf(key)] || key}`}</b>${explain ? '<br>' + explain : ''}`) : '';
  const isBookmarked = marked[q.id] ?? q.bookmarked;

  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{title} · {i + 1}/{items.length}</Text>
        {quiz && !handedIn ? <Text style={{ fontWeight: '700', fontSize: 17, color: left < 60 ? C.bad : C.brandDark }}>{fmtClock(left)}</Text>
          : <Text style={{ color: C.brandDark, fontWeight: '700' }}>{score} right</Text>}
      </View>
      {err ? <Text style={{ backgroundColor: '#fff6f5', color: C.bad, padding: 8 }} onPress={() => setErr('')}>{err}</Text> : null}
      <QuestionView base={baseUrl} onPick={answer}
        q={{
          num: [q.subject, q.body, q.year, q.topic].filter(Boolean).join(' · '), html: q.html, image: q.image,
          passage: q.passage, selected: sel, locked: reveal,
          options: q.options.map(([L, h]) => ({ key: L, label: L, html: h,
            state: reveal && !q.theory ? (L === key ? 'right' : L === mk?.picked ? 'wrong' : null) : null })),
          extra,
        }} />
      {q.theory && !reveal ? (
        <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
          <P muted style={{ marginBottom: 8 }}>Work it out, then mark yourself:</P>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button title="Got it" style={{ flex: 1 }} onPress={() => theory('yes')} />
            <Button title="Partly" kind="ghost" style={{ flex: 1 }} onPress={() => theory('partly')} />
            <Button title="Missed" kind="ghost" style={{ flex: 1 }} onPress={() => theory('no')} />
          </View>
        </View>
      ) : null}
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="‹" kind="ghost" onPress={() => goto(Math.max(0, i - 1))} disabled={i === 0} style={{ width: 56 }} />
        <Button title={isBookmarked ? '★ Saved' : '☆ Save'} kind="ghost" onPress={bookmark} style={{ flex: 1 }} />
        {quiz && !handedIn ? <Button title="…" kind="ghost" onPress={() => setPal(true)} style={{ width: 56 }} /> : null}
        {i < items.length - 1
          ? <Button title="Next ›" onPress={() => goto(i + 1)} style={{ flex: 1 }} />
          : quiz && !handedIn
            ? <Button title="Hand in" busy={busy} style={{ flex: 1 }} onPress={async () => {
                const missing = items.filter((x) => !x.theory && !picks[x.id]).length;
                if (await confirm('Hand in?', missing ? `${missing} question(s) not answered — they count as wrong.` : 'Mark your quiz now?', 'Hand in')) handIn();
              }} />
            : <Button title={finishedAll ? 'Finish' : 'Done'} onPress={done} style={{ flex: 1 }} />}
      </View>
      {finishedAll && i === items.length - 1 ? (
        <View style={{ padding: 12, backgroundColor: C.soft }}>
          <Text style={{ textAlign: 'center', fontWeight: '700', color: C.brandDark }}>You got {score} of {items.length} right.</Text>
        </View>
      ) : null}
      <Palette visible={pal} count={items.length} current={i} onClose={() => setPal(false)} onPick={goto}
        answered={(k) => !!picks[items[k].id]} />
    </View>
  );
}
