import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { formatSteps } from '../components/steps';
import { Modal, Pressable, ScrollView, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { getPack, queueAnswer } from '../offline';
import { answerLocal, buildSet, dailyDoneLocal, dailyFor, lessonFor, noteDailyDone, todayIso } from '../offline/study';
import { isOnline } from '../offline/net';
import { remindAfterStudy } from '../remind';
import Palette from '../components/Palette';
import LessonSheet from '../components/LessonSheet';
import QuestionTools from '../components/QuestionTools';
import QuestionView from '../components/QuestionView';
import { useCountdown } from '../useAnswers';
import { useLoad } from '../useLoad';
import { takeAhead } from '../useSaved';
import { LinearGradient } from 'expo-linear-gradient';
import { Button, C, CalcButton, Card, ErrorBox, Icon, Loading, P, Screen, fmtClock, Text } from '../ui';
import { isCalcSubject } from '../calc';
import OralListen from '../components/OralListen';
import { tbd, tbg, tfg } from '../theme';
import CalcFloat from '../components/CalcFloat';

type Item = {
  id: number; theory: boolean; html: string; options: [string, string][]; correct: string | null;
  answer: string; passage: { title: string; html: string } | null; image: string | null;
  explain: string; topic: string; year: string; body: string; bookmarked: boolean; subject: string;
  variant?: number; variant_note?: string;
  note?: string; novel?: boolean; why?: string; calc?: boolean; oral?: string; subject_id?: number; has_notes?: boolean; notes_topic?: string;
};
type Mark = { picked: string | null; correct: boolean | null; key?: string; explain?: string };

export const DEFAULT_REASONS: [string, string][] = [
  ['wrong_answer', 'The marked answer is wrong'], ['broken_text', 'The question is poorly formatted'],
  ['broken_options', 'The options are poorly formatted'], ['missing_picture', 'A picture or diagram is missing'],
  ['broken_picture', "The picture won't load"], ['unclear_picture', 'The picture is unclear'],
  ['typo', 'Spelling or wording mistake'], ['other', 'Something else'],
];

/** Any set of study questions. Where they come from (route params):
 *  daily | subjectId+query | source (an API path) | packKey (an older saved set)
 *  | local {sid, set, topic, year, n} (a subject kept on the phone); doneUrl:
 *  where to send the score at the end (the weekend review). The Daily
 *  mix falls back to the one saved ahead when there is no connection.
 *  mode: practice (answers as you go) | quiz (timed, marked at the end) | drill. */
export default function PracticeScreen({ route, navigation }: any) {
  const [calc, setCalc] = useState(false);   // the floating calculator
  const { baseUrl } = useAuth();
  const { daily, subjectId, query, source, packKey, workId, mode: m0, title, local, doneUrl } = route.params;
  const weekly = doneUrl === '/study/review/done';   // the weekend review
  const reasons: [string, string][] = route.params.reasons || DEFAULT_REASONS;
  const mode: 'practice' | 'quiz' | 'drill' | 'daily' = daily ? 'daily' : (m0 || 'practice');
  const quiz = mode === 'quiz';
  const { data, error, code, loading, reload } = useLoad(async () => {
    if (packKey) {
      const p = await getPack(packKey);
      if (!p) throw new Error('That offline set is no longer on this phone.');
      return { items: p.items, legacy: true };
    }
    if (local) {
      const list = await buildSet(local.sid, local.set, local);
      if (!list.length) throw new Error(local.set === 'mistakes' ? 'No mistakes to go over — well done.' : 'No questions on this phone for that choice.');
      const lesson = local.topic ? await lessonFor(local.sid, local.topic) : '';
      const sheet_html = local.quiz ? '' : await lessonFor(local.sid, '__sheet__');
      return { items: list, local: true, minutes: local.minutes, lesson, lesson_topic: local.topic, sheet_html };
    }
    if (daily) {
      const saved = async () => {
        const d = await dailyFor();
        if (!d) throw new Error('No Daily mix saved on this phone for today. Save a subject on the "Study with no data" page while you have data.');
        return { items: d.items, done: d.done, local: true };
      };
      if (!isOnline()) return saved();
      try { return await api.get('/study/daily'); } catch (e: any) { if (e?.code === 'offline') return saved(); throw e; }
    }
    if (source) return api.get(source);
    return takeAhead(`/study/subjects/${subjectId}/questions?${query}`);   // fetched while choosing, if it was
  }, []);
  const legacy = !!data?.legacy;
  const offline = legacy || !!data?.local;
  // Options in a new order every time a set starts (also for questions saved on
  // the phone), so students learn the answer, not its position. Each option keeps
  // its real letter for marking; the page labels them A, B, C… by position.
  const items: Item[] = useMemo(() => (data?.items || []).map((x: Item) => (
    !x.theory && x.options && x.options.length > 1 ? { ...x, options: mix([...x.options]) } : x)), [data]);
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
  const [sheetHtml, setSheetHtml] = useState('');
  const openSheet = async () => {
    if (sheetHtml || data?.sheet_html) { setSheetHtml(sheetHtml || data.sheet_html); return; }
    try { setSheetHtml((await api.get(`/study/subjects/${subjectId}/sheet`)).html); }
    catch { const saved = subjectId ? await lessonFor(subjectId, '__sheet__') : ''; if (saved) setSheetHtml(saved); }
  };
  const [marked, setMarked] = useState<Record<number, boolean>>({});
  const [notes, setNotes] = useState<Record<number, string>>({});
  const [why, setWhy] = useState<Record<number, string>>({});
  const [whyBusy, setWhyBusy] = useState(false);
  const [showRes, setShowRes] = useState(false);   // the results card, as on the website
  const [onlyWrong, setOnlyWrong] = useState(false); // going through the mistakes only
  const resShown = useRef(false);
  const shown = useRef(Date.now());
  const reported = useRef(false);

  // fixes a student accepted while studying, shown on the question straight away
  const [fixed, setFixed] = useState<Record<number, { html?: string; options?: { letter: string; html: string }[]; image?: string }>>({});
  const q: Item = useMemo(() => {
    const x = items[i], f = x ? fixed[x.id] : undefined;
    if (!x || !f) return x;
    const opts = f.options ? x.options.map(([L, h]) => [L, f.options!.find((o) => o.letter === L)?.html ?? h] as [string, string]) : x.options;
    return { ...x, html: f.html ?? x.html, options: opts, image: f.image ?? x.image };
  }, [items, i, fixed]);
  const secs = () => Math.round((Date.now() - shown.current) / 1000);
  const goto = (k: number) => { setI(k); shown.current = Date.now(); };

  const answer = async (key: string) => {
    if (!q) return;
    if (quiz) { if (!handedIn) setPicks((p) => ({ ...p, [q.id]: key })); return; }
    if (marks[q.id]) return;
    const right = key === q.correct;
    setMarks((mm) => ({ ...mm, [q.id]: { picked: key, correct: right, key: q.correct || '' } }));
    const m = mode === 'daily' ? 'daily' : weekly ? 'review' : mode === 'drill' ? 'drill' : 'practice';
    try {
      if (legacy) await queueAnswer(baseUrl, { qid: q.id, selected: key, at: localIso() });
      else if (offline) await answerLocal(q as any, key, m);
      else await api.post('/study/answer', { qid: q.id, selected: key, correct: right, mode: m, seconds: secs(), variant: q.variant || undefined });
    } catch (e: any) {
      if (e?.code === 'offline') { try { await answerLocal({ ...(q as any), subject_id: subjectId }, key, m); } catch (e2: any) { setErr(e2.message); } }
      else setErr(e.message);
    }
  };

  const theory = async (how: 'yes' | 'partly' | 'no') => {
    setMarks((mm) => ({ ...mm, [q.id]: { picked: null, correct: how === 'yes' } }));
    try { await api.post('/study/answer', { qid: q.id, correct: how === 'partly' ? 'partly' : how === 'yes', seconds: secs() }); }
    catch (e: any) { setErr(e.message); }
  };

  const handIn = useCallback(async () => {
    if (handedIn) return;
    setBusy(true);
    if (offline) {                               // marked on the phone
      const mm: Record<number, Mark> = {};
      for (const x of items) {
        if (x.theory) continue;
        const p = picks[x.id] || '';
        mm[x.id] = { picked: p || null, correct: !!p && p === x.correct, key: x.correct || '', explain: x.explain };
        if (p && !legacy) await answerLocal(x as any, p, 'quiz').catch(() => {});
        else if (p) await queueAnswer(baseUrl, { qid: x.id, selected: p, at: localIso() }).catch(() => {});
      }
      setMarks(mm); setHandedIn(true); goto(0); resShown.current = true; setShowRes(true); setBusy(false);
      return;
    }
    try {
      const r = await api.post('/study/submit', { answers: items.filter((x) => !x.theory).map((x) => ({ qid: x.id, selected: picks[x.id] || null, variant: x.variant || undefined })) });
      const mm: Record<number, Mark> = {};
      for (const x of items) {
        const res = r.results[String(x.id)];
        if (res) mm[x.id] = { picked: picks[x.id] || null, correct: res.correct, key: res.key, explain: res.explain };
      }
      setMarks(mm); setHandedIn(true); goto(0); resShown.current = true; setShowRes(true);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  }, [handedIn, items, picks, offline, legacy, baseUrl]);

  // stops once handed in, so the screen isn't redrawn every second while reviewing
  const left = useCountdown(quiz && data && !handedIn ? (data.minutes || 10) * 60 : null, () => { handIn(); });

  const score = useMemo(() => Object.values(marks).filter((x) => x.correct).length, [marks]);
  // Learn in steps: review questions (answered twice already) count neither way
  const revN = useMemo(() => items.filter((x: any) => x.review).length, [items]);
  const countRight = useMemo(() => items.filter((x: any) => !x.review && marks[x.id]?.correct).length, [items, marks]);
  const finishedAll = items.length > 0 && (quiz ? handedIn : items.every((x) => marks[x.id]));

  // practice: show the results card once the last question is answered
  useEffect(() => {
    if (finishedAll && !resShown.current) { resShown.current = true; const t = setTimeout(() => setShowRes(true), 900); return () => clearTimeout(t); }
  }, [finishedAll]);

  // The score for the whole set (practice, timed quiz, quick drill, Learn in
  // steps), saved once when the results card first shows, for "Your recent scores".
  const roundSaved = useRef(false);
  const [roundMsg, setRoundMsg] = useState('');
  // Learn in steps: the server's word on the step after this round (undefined while
  // it's being saved, null when it couldn't say), so the card matches the steps page.
  const [stepRes, setStepRes] = useState<any>(undefined);
  const answeredN = items.filter((x) => marks[x.id]).length;
  const resSeen = useRef(false);
  useEffect(() => {
    if (showRes) resSeen.current = true;
    if (!showRes || roundSaved.current || daily || workId || legacy || !answeredN) return;
    roundSaved.current = true;
    const sid = subjectId || data?.subject_id || local?.sid || items[0]?.subject_id;
    if (!sid) return;
    api.post('/study/round', { subject_id: sid, mode: data?.step ? 'steps' : mode, correct: score, answered: answeredN,
      asked: items.length, topic: data?.topic || local?.topic || '', step: data?.step?.label || '',
      step_key: data?.step?.key || '', qids: items.filter((x) => marks[x.id]).map((x) => x.id) })
      .then((r: any) => { if (r?.ok) setRoundMsg('Score saved to your recent scores.'); setStepRes(r?.step || null); })
      .catch(() => { setRoundMsg(''); setStepRes(null); });
  }, [showRes]);

  const done = async () => {
    // Finishing shows the score first (also when some questions were skipped);
    // the results card's own button then leaves.
    if (!showRes && answeredN > 0 && !resSeen.current) { resShown.current = true; setShowRes(true); return; }
    if (!reported.current && finishedAll) {
      reported.current = true;
      const day = todayIso();
      try {
        if (daily && offline) await dailyDoneLocal(day, score);
        else if (daily) { await api.post('/study/daily/done', { correct: score }); await noteDailyDone(day, score); }
        else if (workId) await api.post(`/study/work/${workId}/done`, { correct: score });
        else if (doneUrl && !offline) await api.post(doneUrl, { correct: score });
      } catch (e: any) { if (daily && e?.code === 'offline') await dailyDoneLocal(day, score).catch(() => {}); }
      if (daily || weekly) remindAfterStudy(true);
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

  if (loading) return <Loading page text="Picking questions…" />;
  if (error) {
    // Nothing matched (a topic or year with no questions yet): offer the whole subject instead.
    const narrowed = !!subjectId && !!query && /(topic|year|body|step)=/.test(query);
    const actions = code === 'empty' && narrowed ? [{
      title: `Practise all of ${title || 'this subject'}`, icon: 'play' as const,
      onPress: () => navigation.replace('Practice', { subjectId, title, mode: 'practice', query: 'mode=practice&pick=all&n=20' }),
    }] : undefined;
    return (
      <Screen>
        <ErrorBox message={code === 'empty' && narrowed ? 'There are no questions for that choice yet. Your school adds more all the time.' : error}
          code={code} title={code === 'empty' ? 'No questions here yet' : undefined}
          actions={actions} onRetry={offline ? undefined : reload} />
      </Screen>
    );
  }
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
    else parts.push(`<b>${mk.correct ? 'Correct!' : `Answer: ${labelOf(key)}`}</b>${explain ? '<br>' + formatSteps(explain) : ''}`);
  }
  if (note) parts.push(`<b>My note:</b> ${esc(note)}`);
  const canWhy = reveal && !offline && !q.theory && !q.novel && !explain;
  const isBookmarked = marked[q.id] ?? q.bookmarked;
  const tag = q.why === 'review' ? 'Review' : q.why === 'new' ? 'New' : '';

  // ---- results card (as on the website): %, message, topics, next steps ----
  const results = () => {
    const doneN = items.filter((x) => marks[x.id]).length;
    const pct = doneN ? Math.round((100 * score) / doneN) : 0;
    const tone = (p: number) => (p >= 70 ? C.good : p >= 50 ? tfg('#b45309') : C.bad);
    const tops: Record<string, [number, number]> = {};
    items.forEach((x: any) => { const mk2 = marks[x.id]; if (!mk2 || !x.topic) return; const t = tops[x.topic] = tops[x.topic] || [0, 0]; t[1]++; if (mk2.correct) t[0]++; });
    const tk = Object.keys(tops).sort((a, b) => tops[a][0] / tops[a][1] - tops[b][0] / tops[b][1]);
    // under 65% in a topic: push to that topic's notes (mixed: the weakest, preferring
    // topics with published notes and at least two questions)
    const byT: Record<string, { sid: number; topic: string; ok: number; n: number; notes: boolean }> = {};
    items.forEach((x) => { const mk2 = marks[x.id]; const sid = x.subject_id || data?.subject_id;
      if (!mk2 || !x.topic || !sid) return;
      const nt = x.notes_topic || x.topic;
      const t = byT[sid + '|' + nt] = byT[sid + '|' + nt] || { sid, topic: nt, ok: 0, n: 0, notes: !!x.has_notes };
      t.n++; if (mk2.correct) t.ok++; });
    const allT = Object.values(byT);
    const weakT = allT.filter((t) => t.ok / t.n < 0.65).sort((a, b) =>
      (+b.notes - +a.notes) || (+(b.n >= 2) - +(a.n >= 2)) || (a.ok / a.n - b.ok / b.n) || (b.n - a.n));
    const step = data?.step;            // Learn in steps: did this round open the next step?
    const sr = step ? stepRes : null;           // what the server says counted
    const checking = !!step && stepRes === undefined;
    const passed = !!step && (sr ? !!sr.done : countRight >= step.want && doneN - revN >= step.need);
    const stepWhy = !sr || passed ? '' : sr.review_of > 0
      ? `Your last ${sr.of} counting answers: ${sr.right} right, you need ${sr.want}. Review questions (ones you had already answered twice) are practice only: they don't count for or against the step. `
        + 'Read the step again, then try a new round. Questions you missed keep coming back.'
      : sr.repeats > 0
      ? `${sr.repeats} of your right answers ${sr.repeats === 1 ? 'was on a question' : 'were on questions'} you had already answered twice, so ${sr.repeats === 1 ? "it was" : "they were"} left out: you may remember the answer rather than know the rule. The step looks at your last ${sr.need} answers that count.`
        + (sr.fresh_left > 0 ? ' Your next round starts with questions you haven\'t answered twice yet.' : ' You have now answered every question in this step twice, so from your next round every right answer counts.')
      : '';
    const focus = step ? null : weakT[0] || null;
    const wrong = doneN - score;
    const wrongIdx = items.map((x, k) => (marks[x.id] && marks[x.id].correct === false ? k : -1)).filter((k) => k >= 0);
    const peek = (h: string) => h.replace(/<[^>]+>/g, ' ').replace(/&nbsp;/g, ' ').replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim().slice(0, 70);
    const reviewWrong = (k?: number) => { setShowRes(false); setOnlyWrong(true); goto(k ?? wrongIdx[0]); };
    const again = !daily && !workId && !packKey && !source;
    const mistakes = again && wrong > 0 && (local || query);
    const goMistakes = () => { setShowRes(false); navigation.replace('Practice', local ? { ...route.params, local: { ...local, set: 'mistakes' } }
      : { ...route.params, mode: 'practice', query: setParam(setParam(query || '', 'pick', 'mistakes'), 'mode', 'practice') }); };
    return (
      // Its own window above the page: on Android the question page (a web view)
      // could paint over a card layered on it. It closes only from its buttons
      // (or the phone's back button, which goes to the review).
      <Modal visible animationType="fade" onRequestClose={() => { setShowRes(false); setOnlyWrong(false); goto(0); }}>
      <View style={{ flex: 1, backgroundColor: C.bg }}>
        <ScrollView contentContainerStyle={{ padding: 16, paddingTop: 28, paddingBottom: 40 }}>
          <Card style={{ alignItems: 'stretch' }}>
            <Text style={{ textAlign: 'center', fontSize: 56, fontWeight: '800', color: tone(pct) }}>{pct}%</Text>
            <Text style={{ textAlign: 'center', color: C.slate, fontSize: 16 }}>{score} of {doneN} correct{doneN < items.length ? ` · ${items.length - doneN} skipped` : ''}</Text>
            <Text style={{ textAlign: 'center', color: C.ink, fontWeight: '700', marginTop: 10, fontSize: 16 }}>
              {pct >= 70 ? 'Great work — keep it up!' : pct >= 50 ? 'Good effort — review the ones you missed.' : 'Keep going — practise the topics below.'}</Text>
            {roundMsg ? <P muted style={{ textAlign: 'center', marginTop: 6 }}>✓ {roundMsg}</P> : null}
            {offline ? <P muted style={{ textAlign: 'center', marginTop: 6 }}>Kept on this phone and sent to your school when you're back online.</P> : null}
            {tk.length ? (
              <View style={{ marginTop: 14, borderTopWidth: 1, borderTopColor: C.line }}>
                {tk.map((t) => { const [a, n] = tops[t]; return (
                  <View key={t} style={{ flexDirection: 'row', paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
                    <Text style={{ flex: 1, color: C.ink }}>{t}</Text>
                    <Text style={{ fontWeight: '800', color: tone(Math.round((100 * a) / n)) }}>{a}/{n}</Text>
                  </View>); })}
              </View>
            ) : null}
            {wrongIdx.length ? (
              <View style={{ marginTop: 16 }}>
                <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15, marginBottom: 6 }}>What you got wrong ({wrongIdx.length})</Text>
                {wrongIdx.map((k) => (
                  <Pressable key={k} onPress={() => reviewWrong(k)} accessibilityRole="button" accessibilityLabel={`See question ${k + 1}, its answer and why`}
                    style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, paddingHorizontal: 10, borderRadius: 12, backgroundColor: tbg('#fef2f2'), marginBottom: 6 }, pressed && { opacity: 0.7 }]}>
                    <Text style={{ fontWeight: '800', color: C.bad, width: 30 }}>{k + 1}.</Text>
                    <Text style={{ flex: 1, color: C.ink, fontSize: 13.5 }} numberOfLines={2}>{peek(items[k].html)}</Text>
                    <Icon name="chevron-forward" size={16} color={C.muted} />
                  </Pressable>
                ))}
                <Button title={`Go through my ${wrongIdx.length === 1 ? 'mistake' : `${wrongIdx.length} mistakes`}`} icon="eye-outline" onPress={() => reviewWrong()} style={{ marginTop: 4 }} />
                <P muted style={{ marginTop: 6, fontSize: 12.5 }}>See what you picked, the right answer and why. Tap "Why is that the answer?" on any that has no explanation.</P>
              </View>
            ) : null}
            {focus ? (
              <Pressable onPress={() => { setShowRes(false); navigation.navigate('TopicNotes', { subjectId: focus.sid, topic: focus.topic }); }}
                accessibilityRole="button" accessibilityLabel={`Study the notes on ${focus.topic}`}
                style={({ pressed }) => [{ marginTop: 16, borderRadius: 18, overflow: 'hidden' }, pressed && { opacity: 0.85 }]}>
                <LinearGradient colors={['#f97316', '#ec4899', '#8b5cf6']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }}
                  style={{ padding: 14, flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ width: 46, height: 46, borderRadius: 14, backgroundColor: 'rgba(255,255,255,0.22)', alignItems: 'center', justifyContent: 'center' }}>
                    <Icon name="book" size={24} color="#fff" />
                  </View>
                  <View style={{ flex: 1, marginLeft: 12 }}>
                    <Text style={{ color: tfg('#fff'), fontWeight: '800', fontSize: 15.5, lineHeight: 20 }}>
                      {allT.length === 1 ? 'Boost your score: study the notes on ' : 'Your next step: study the notes on '}{focus.topic}</Text>
                    <Text style={{ color: 'rgba(255,255,255,0.92)', fontSize: 12.5, marginTop: 3, lineHeight: 17 }}>
                      You got {Math.round((100 * focus.ok) / focus.n)}% {allT.length === 1 ? 'in this topic' : 'in it'}. Read the notes, then try again, and watch your score climb!</Text>
                    <View style={{ alignSelf: 'flex-start', backgroundColor: tbg('#fff'), borderRadius: 999, paddingHorizontal: 12, paddingVertical: 6, marginTop: 8, flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ color: tfg('#be185d'), fontWeight: '800', fontSize: 13 }}>Study notes</Text>
                      <Icon name="arrow-forward" size={14} color="#be185d" style={{ marginLeft: 4 }} />
                    </View>
                  </View>
                </LinearGradient>
              </Pressable>
            ) : null}
            {step ? (
              <View style={{ marginTop: 16, borderRadius: 16, padding: 14, borderWidth: 1,
                backgroundColor: tbg(passed ? '#ecfdf5' : '#fff7ed'), borderColor: tbd(passed ? '#a7f3d0' : '#fed7aa') }}>
                <Text style={{ fontWeight: '800', fontSize: 16, color: tfg(passed ? '#065f46' : '#9a3412') }}>
                  {checking ? 'Checking your step…' : passed ? (step.last ? '🎉 Topic mastered!' : '🎉 Step mastered! The next step is open.')
                    : sr && sr.review_of > 0 ? `${sr.counting_right} of ${sr.counting_of} counting questions right, plus ${sr.review_right} of ${sr.review_of} review.`
                    : sr && sr.repeats > 0 ? `${score} right, but ${sr.repeats} ${sr.repeats === 1 ? 'was a repeat' : 'were repeats'}. Counting: ${sr.right} of ${sr.of}, you need ${sr.want}.`
                    : `Almost there: you need ${step.want} of ${step.need} right.`}</Text>
                {checking ? null : <Text style={{ marginTop: 4, fontSize: 13.5, lineHeight: 19, color: tfg(passed ? '#065f46' : '#9a3412') }}>
                  {passed ? (step.last ? 'You can answer every kind of question on this topic. Come back in a few days to keep it fresh.' : 'Well done. Go back to your steps for the next small piece.')
                    : stepWhy || 'Read the step again (check the ones you missed), then try a new round. Questions you missed come back.'}</Text>}
              </View>
            ) : null}
            {step ? (
              <View style={{ gap: 10, marginTop: 16 }}>
                <Button title={passed ? 'Back to my steps' : 'Read the step again'} icon="footsteps-outline" onPress={() => { setShowRes(false);
                  if (passed && route.params.stepBack) navigation.navigate('TopicSteps', route.params.stepBack); else navigation.goBack(); }} />
                {!passed ? <Button title="Try a new round" icon="refresh" kind="ghost" onPress={() => { setShowRes(false); navigation.replace('Practice', { ...route.params }); }} /> : null}
                <Button title="Review my answers" icon="list-outline" kind="ghost" onPress={() => { setShowRes(false); goto(0); }} />
                <Button title="Back to study" icon="home-outline" kind="ghost" onPress={() => { setShowRes(false); navigation.navigate('Main', { screen: 'Study' }); }} />
              </View>
            ) : (
            <View style={{ gap: 10, marginTop: 16 }}>
              <Button title="Go through all my answers" icon="list-outline" kind={wrongIdx.length ? 'ghost' : undefined} onPress={() => { setShowRes(false); setOnlyWrong(false); goto(0); }} />
              {mistakes ? <Button title="Practise my mistakes" icon="refresh" kind="ghost" onPress={goMistakes} /> : null}
              {again ? <Button title="Another set like this" icon="shuffle" kind="ghost" onPress={() => { setShowRes(false); navigation.replace('Practice', { ...route.params }); }} /> : null}
              <Button title={again ? 'Choose something else' : 'Done'} icon="options-outline" kind="ghost" onPress={() => { setShowRes(false); done(); }} />
            </View>
            )}
          </Card>
        </ScrollView>
      </View>
      </Modal>
    );
  };

  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, fontWeight: '700', color: C.ink }} numberOfLines={1}>{data?.title || title}</Text>
        <Text style={{ fontWeight: '700', color: C.ink, marginLeft: 6, marginRight: 8 }}>{i + 1}/{items.length}</Text>
        {q.calc || data?.calculator || isCalcSubject(q.subject) ? <CalcButton onPress={() => setCalc((v) => !v)} /> : null}
        {quiz && !handedIn ? <Text style={{ fontWeight: '700', fontSize: 17, color: left < 60 ? C.bad : C.brandDark }}>{fmtClock(left)}</Text>
          : <Pressable onPress={() => finishedAll && setShowRes(true)} hitSlop={8} accessibilityRole={finishedAll ? 'button' : undefined}>
              <Text style={{ color: C.brandDark, fontWeight: '700' }}>{score} right{finishedAll ? ' ›' : ''}</Text></Pressable>}
      </View>
      {data?.step ? (
        <View style={{ backgroundColor: tbg('#f5f3ff'), paddingVertical: 8, paddingHorizontal: 10 }}>
          <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center' }}>
            <Text style={{ fontWeight: '800', color: tfg('#4c1d95'), fontSize: 13 }}>
              {finishedAll ? `All ${items.length} answered` : `Question ${i + 1} of ${items.length} · ${items.length - items.filter((x) => marks[x.id]).length} left`}</Text>
            <Text style={{ color: tfg('#047857'), fontWeight: '700', fontSize: 12.5 }}>{revN ? `${countRight} of ${items.length - revN} counting right` : `${score} right · need ${data.step.want}`}</Text>
          </View>
          <View style={{ flexDirection: 'row', gap: 3, marginTop: 6 }}>
            {items.map((x, n) => {
              const m = marks[x.id];
              return <View key={x.id} style={{ flex: 1, height: 6, borderRadius: 3,
                backgroundColor: tbg(m ? (m.correct ? '#10b981' : '#ef4444') : n === i ? '#7c3aed' : '#ddd6fe'),
                opacity: (x as any).review && !m && n !== i ? 0.5 : 1 }} />;
            })}
          </View>
          <Text style={{ color: tfg('#4c1d95'), fontSize: 12, marginTop: 6 }} numberOfLines={2}>
            <Text style={{ fontWeight: '800', color: tfg('#4c1d95') }}>{data.step.label}</Text> · get {data.step.want} of your last {data.step.need} counting answers right to {data.step.last ? 'finish the topic' : 'open the next step'}{revN ? ` · ${revN} review` : ''}</Text>
          {(q as any).review ? <Text style={{ color: tfg('#92400e'), backgroundColor: tbg('#fef3c7'), alignSelf: 'flex-start', marginTop: 6, paddingHorizontal: 8,
            paddingVertical: 2, borderRadius: 8, fontSize: 12, fontWeight: '700' }}>Review question: practice only, doesn't count for or against this step</Text> : null}
        </View>) : null}
      {offline ? <Text style={{ backgroundColor: C.soft, color: C.brandDark, padding: 6, fontSize: 12, textAlign: 'center' }}>Kept on this phone — marked here, sent to your school when you are online</Text> : null}
      {err ? <Text style={{ backgroundColor: tbg('#fff6f5'), color: C.bad, padding: 8 }} onPress={() => setErr('')}>{err}</Text> : null}
      <QuestionView base={baseUrl} onPick={answer} local={offline}
        q={{
          num: [tag, q.subject, q.body, q.year, q.topic, q.variant_note].filter(Boolean).join(' · '), html: q.html, image: q.image,
          passage: q.passage, selected: sel, locked: reveal,
          options: q.options.map(([L, h], n) => ({ key: L, label: 'ABCDEFGH'.charAt(n), html: h,
            state: reveal && !q.theory ? (L === key ? 'right' : L === mk?.picked ? 'wrong' : null) : null })),
          extra: parts.join('<br><br>'),
        }} />
      {q.oral && !q.theory ? <OralListen kind={q.oral} html={q.html}
        options={q.options.map(([, h], n) => ({ label: 'ABCDEFGH'.charAt(n), html: h }))} /> : null}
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
      {reveal && !mk.correct && !q.theory && !q.novel && q.has_notes && (q.subject_id || subjectId) ? (
        <View style={{ paddingHorizontal: 10, paddingTop: 8 }}>
          {/* the line in the notes that answers this question */}
          <Button title="Read this in the notes" icon="book-outline" kind="ghost"
            onPress={() => navigation.navigate('TopicNotes', { subjectId: q.subject_id || subjectId, topic: q.notes_topic || q.topic, q: q.id })} />
        </View>
      ) : null}
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="" label="Back" icon="chevron-back" kind="ghost" onPress={() => goto(Math.max(0, i - 1))} disabled={i === 0} style={{ width: 52 }} />
        {!offline ? <Button title="" label={isBookmarked ? 'Remove bookmark' : 'Bookmark'} icon={isBookmarked ? 'star' : 'star-outline'} kind="ghost" onPress={bookmark} style={{ width: 52 }} /> : null}
        {!legacy ? <Button title="" label={offline ? 'Report a problem' : 'Note or report'} icon={offline ? 'flag-outline' : 'create-outline'} kind="ghost" onPress={() => setTools(true)} style={{ width: 52 }} /> : null}
        {data?.lesson ? <Button title="" label={`Notes on ${data.lesson_topic}`} icon="book-outline" kind="ghost" onPress={() => setLessonOpen(true)} style={{ width: 52 }} /> : null}
        {(data?.sheet || data?.sheet_html) && !quiz ? <Button title="" label="Formula sheet" icon="calculator-outline" kind="ghost" onPress={openSheet} style={{ width: 52 }} /> : null}
        {quiz && !handedIn ? <Button title="…" kind="ghost" onPress={() => setPal(true)} style={{ width: 52 }} /> : null}
        {onlyWrong && finishedAll
          ? (() => { const nx = items.findIndex((x, k) => k > i && marks[x.id]?.correct === false);
              return nx >= 0 ? <Button title="Next mistake" iconRight="chevron-forward" onPress={() => goto(nx)} style={{ flex: 1 }} />
                : <Button title="Back to my results" icon="stats-chart-outline" onPress={() => { setOnlyWrong(false); setShowRes(true); }} style={{ flex: 1 }} />; })()
          : i < items.length - 1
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
      {showRes ? results() : null}
      <Palette visible={pal} count={items.length} current={i} onClose={() => setPal(false)} onPick={goto}
        answered={(k) => !!picks[items[k].id]} />
      {data?.lesson ? <LessonSheet visible={lessonOpen} onClose={() => setLessonOpen(false)} topic={data.lesson_topic}
        html={data.lesson} base={baseUrl} local={offline} /> : null}
      <LessonSheet visible={!!sheetHtml} onClose={() => setSheetHtml('')} topic="Formula sheet" html={sheetHtml} base={baseUrl} local={offline} />
      <QuestionTools visible={tools} onClose={() => setTools(false)} qid={q.id} note={note} reasons={reasons} local={offline} picture={!!q.image}
        onNote={(t) => setNotes((n) => ({ ...n, [q.id]: t }))}
        onFixed={(f) => setFixed((m) => ({ ...m, [q.id]: { ...m[q.id], ...f } }))} />
      <CalcFloat open={calc} onClose={() => setCalc(false)} />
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

/** A query string with one parameter set (added or replaced). */
function setParam(qs: string, k: string, v: string) {
  const parts = qs.split('&').filter((x) => x && !x.startsWith(k + '='));
  return [...parts, `${k}=${encodeURIComponent(v)}`].join('&');
}

function mix<T>(a: T[]) {
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
