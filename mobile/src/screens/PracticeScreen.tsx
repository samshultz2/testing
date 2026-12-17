import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { getPack, queueAnswer } from '../offline';
import Palette from '../components/Palette';
import LessonSheet from '../components/LessonSheet';
import QuestionTools from '../components/QuestionTools';
import QuestionView from '../components/QuestionView';
import { useCountdown } from '../useAnswers';
import { useLoad } from '../useLoad';
import { Button, C, CalcButton, Card, ErrorBox, Loading, P, Screen, fmtClock, Text } from '../ui';
import { isCalcSubject } from '../calc';

type Item = {
  id: number; theory: boolean; html: string; options: [string, string][]; correct: string | null;
  answer: string; passage: { title: string; html: string } | null; image: string | null;
  explain: string; topic: string; year: string; body: string; bookmarked: boolean; subject: string;
  note?: string; novel?: boolean; why?: string; calc?: boolean;
};
type Mark = { picked: string | null; correct: boolean | null; key?: string; explain?: string };

export const DEFAULT_REASONS: [string, string][] = [
  ['wrong_answer', 'The marked answer is wrong'], ['missing_picture', 'A picture or diagram is missing'],
  ['broken_text', 'The question or table looks broken'], ['typo', 'Spelling or wording mistake'], ['other', 'Something else'],
];

/** Any set of study questions. Where they come from (route params):
 *  daily | subjectId+query | source (an API path) | packKey (kept on the phone).
 *  mode: practice (answers as you go) | quiz (timed, marked at the end) | drill. */
export default function PracticeScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const { daily, subjectId, query, source, packKey, workId, mode: m0, title } = route.params;
  const reasons: [string, string][] = route.params.reasons || DEFAULT_REASONS;
  const offline = !!packKey;
  const mode: 'practice' | 'quiz' | 'drill' | 'daily' = daily ? 'daily' : (m0 || 'practice');
  const quiz = mode === 'quiz';
  const { data, error, loading, reload } = useLoad(async () => {
    if (packKey) {
      const p = await getPack(packKey);
      if (!p) throw new Error('That offline set is no longer on this phone.');
      return { items: p.items };
    }
    if (daily) return api.get('/study/daily');
    if (source) return api.get(source);
    return api.get(`/study/subjects/${subjectId}/questions?${query}`);
  }, []);
  const items: Item[] = data?.items || [];
  useEffect(() => { if (data?.title) navigation.setOptions({ title: data.title }); }, [data, navigation]);
  const [i, setI] = useState(0);
  const [marks, setMarks] = useState<Record<number, Mark>>({});
  const [picks, setPicks] = useState<Record<number, string>>({});   // quiz: chosen, not yet marked
  const [handedIn, setHandedIn] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [pal, setPal] = useState(false);
  const [tools, setTools] = useState(false);
  const [lessonOpen, setLessonOpen] = useState(false);
  const [marked, setMarked] = useState<Record<number, boolean>>({});
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [why, setWhy] = useState<Record<number, string>>({});
  const [whyBusy, setWhyBusy] = useState(false);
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
      if (offline) await queueAnswer(baseUrl, { qid: q.id, selected: key, at: localIso() });
      else await api.post('/study/answer', { qid: q.id, selected: key, correct: right, mode: mode === 'daily' ? 'daily' : mode === 'drill' ? 'drill' : 'practice', seconds: secs() });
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
    if (!reported.current && finishedAll) {
      reported.current = true;
      try {
        if (daily) await api.post('/study/daily/done', { correct: score });
        else if (workId) await api.post(`/study/work/${workId}/done`, { correct: score });
      } catch { /* not critical */ }
    }
    navigation.goBack();
  };

  const bookmark = async () => {
    try {
      const r = await api.post('/study/bookmark', { qid: q.id });
      setMarked((b) => ({ ...b, [q.id]: r.bookmarked }));
    } catch (e: any) { setErr(e.message); }
  };

  const askWhy = async () => {
    setWhyBusy(true);
    try {
      const r = await api.post('/study/explain', { qid: q.id });
      setWhy((w) => ({ ...w, [q.id]: r.html }));
    } catch (e: any) { setWhy((w) => ({ ...w, [q.id]: '<i>' + esc(e.message) + '</i>' })); }
    finally { setWhyBusy(false); }
  };

  if (loading) return <Loading text="Picking questions…" />;
  if (error) return <Screen><ErrorBox message={error} onRetry={offline ? undefined : reload} /></Screen>;
  if (!q) return <Screen><Card><P muted>No questions.</P></Card></Screen>;

  const mk = marks[q.id];
  const reveal = !!mk;
  const sel = quiz && !handedIn ? (picks[q.id] || null) : (mk?.picked || null);
  const key = mk?.key || q.correct || '';
  // Options are labelled A, B, C… by position: novel sets list them in a new
  // order each time, and each option keeps its real letter (L) for marking.
  const labelOf = (L: string) => { const n = q.options.findIndex(([k]) => k === L); return n < 0 ? L : 'ABCDEFGH'.charAt(n); };
  const explain = why[q.id] || mk?.explain || q.explain;
  const note = notes[q.id] ?? q.note ?? '';
  const parts: string[] = [];
  if (reveal) {
    if (q.theory) { if (q.answer) parts.push(`<b>Answer:</b> ${q.answer}`); }
    else parts.push(`<b>${mk.correct ? 'Correct!' : `Answer: ${labelOf(key)}`}</b>${explain ? '<br>' + explain : ''}`);
  }
  if (note) parts.push(`<b>My note:</b> ${esc(note)}`);
  const canWhy = reveal && !offline && !q.theory && !q.novel && !explain;
  const isBookmarked = marked[q.id] ?? q.bookmarked;
  const tag = q.why === 'review' ? 'Review' : q.why === 'new' ? 'New' : '';

  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, fontWeight: '700', color: C.ink }} numberOfLines={1}>{data?.title || title} · {i + 1}/{items.length}</Text>
        {q.calc || data?.calculator || isCalcSubject(q.subject) ? <CalcButton onPress={() => navigation.navigate('Calculator')} /> : null}
        {quiz && !handedIn ? <Text style={{ fontWeight: '700', fontSize: 17, color: left < 60 ? C.bad : C.brandDark }}>{fmtClock(left)}</Text>
          : <Text style={{ color: C.brandDark, fontWeight: '700' }}>{score} right</Text>}
      </View>
      {offline ? <Text style={{ backgroundColor: C.soft, color: C.brandDark, padding: 6, fontSize: 12, textAlign: 'center' }}>Offline set — answers are sent next time you sync</Text> : null}
      {err ? <Text style={{ backgroundColor: '#fff6f5', color: C.bad, padding: 8 }} onPress={() => setErr('')}>{err}</Text> : null}
      <QuestionView base={baseUrl} onPick={answer}
        q={{
          num: [tag, q.subject, q.body, q.year, q.topic].filter(Boolean).join(' · '), html: q.html, image: q.image,
          passage: q.passage, selected: sel, locked: reveal,
          options: q.options.map(([L, h], n) => ({ key: L, label: 'ABCDEFGH'.charAt(n), html: h,
            state: reveal && !q.theory ? (L === key ? 'right' : L === mk?.picked ? 'wrong' : null) : null })),
          extra: parts.join('<br><br>'),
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
      {canWhy ? (
        <View style={{ paddingHorizontal: 10, paddingTop: 8 }}>
          <Button title="Why is that the answer?" kind="ghost" busy={whyBusy} onPress={askWhy} />
        </View>
      ) : null}
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="" label="Back" icon="chevron-back" kind="ghost" onPress={() => goto(Math.max(0, i - 1))} disabled={i === 0} style={{ width: 52 }} />
        {!offline ? <Button title="" label={isBookmarked ? 'Remove bookmark' : 'Bookmark'} icon={isBookmarked ? 'star' : 'star-outline'} kind="ghost" onPress={bookmark} style={{ width: 52 }} /> : null}
        {!offline ? <Button title="" label="Note or report" icon="create-outline" kind="ghost" onPress={() => setTools(true)} style={{ width: 52 }} /> : null}
        {data?.lesson ? <Button title="" label={`Notes on ${data.lesson_topic}`} icon="book-outline" kind="ghost" onPress={() => setLessonOpen(true)} style={{ width: 52 }} /> : null}
        {quiz && !handedIn ? <Button title="…" kind="ghost" onPress={() => setPal(true)} style={{ width: 52 }} /> : null}
        {i < items.length - 1
          ? <Button title="Next" iconRight="chevron-forward" onPress={() => goto(i + 1)} style={{ flex: 1 }} />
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
      {data?.lesson ? <LessonSheet visible={lessonOpen} onClose={() => setLessonOpen(false)} topic={data.lesson_topic}
        html={data.lesson} base={baseUrl} /> : null}
      <QuestionTools visible={tools} onClose={() => setTools(false)} qid={q.id} note={note} reasons={reasons}
        onNote={(t) => setNotes((n) => ({ ...n, [q.id]: t }))} />
    </View>
  );
}

function esc(t: string) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
}

/** Local time as YYYY-MM-DDTHH:MM:SS — the school keeps local times too. */
function localIso() {
  const d = new Date(), p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}T${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}
