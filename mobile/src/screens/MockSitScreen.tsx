import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { useKeepAwake } from 'expo-keep-awake';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import Palette from '../components/Palette';
import QuestionView from '../components/QuestionView';
import { useAnswers, useCountdown } from '../useAnswers';
import { Button, C, CalcButton, Card, ErrorBox, H1, Loading, P, Screen, fmtClock, Text } from '../ui';
import { tbg, tfg } from '../theme';
import CalcFloat from '../components/CalcFloat';

type Flat = { id: number; html: string; image: string | null; options: any[]; passage: any };

export default function MockSitScreen({ route, navigation }: any) {
  const [calc, setCalc] = useState(false);   // the floating calculator
  useKeepAwake();
  const { baseUrl } = useAuth();
  const exam = route.params.exam;
  const [paper, setPaper] = useState<any>(null);
  const [stage, setStage] = useState<'intro' | 'loading' | 'sitting'>(exam.in_progress ? 'loading' : 'intro');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [sub, setSub] = useState(0);
  const [pos, setPos] = useState<number[]>([]);
  const [pal, setPal] = useState(false);
  const sync = useAnswers(`/mock/${exam.id}/answers`);
  const submitted = useRef(false);

  const subjects: { id: number; name: string; calculator: boolean; qs: Flat[] }[] = useMemo(() => (paper?.subjects || []).map((s: any) => ({
    id: s.id, name: s.name, calculator: s.calculator,
    qs: s.items.flatMap((it: any) => it.questions.map((q: any) => ({ ...q, passage: it.passage }))),
  })), [paper]);

  const finish = useCallback(async (auto = false) => {
    if (submitted.current) return;
    submitted.current = true; setBusy(true);
    try {
      try { await sync.flush(); } catch { /* time up */ }
      await api.post(`/mock/${exam.id}/submit`, { answers: sync.answers });
    } catch (e: any) {
      if (e.code !== 'submitted' && e.code !== 'expired') {
        submitted.current = false; setBusy(false);
        setErr(e.message + (auto ? ' Your answers are safe — tap Submit when you are back online.' : ''));
        return;
      }
    }
    navigation.replace('MockResult', { examId: exam.id });
  }, [exam.id, navigation, sync]);

  const start = useCallback(async () => {
    setStage('loading'); setErr('');
    try {
      const p = await api.post(`/mock/${exam.id}/start`);
      if (p.status === 'submitted') { navigation.replace('MockResult', { examId: exam.id }); return; }
      setPaper(p); sync.setAnswers(p.saved || {}); setPos(p.subjects.map(() => 0)); setStage('sitting');
    } catch (e: any) { setErr(e.message); setStage('intro'); }
  }, [exam.id, navigation, sync]);

  useEffect(() => { if (exam.in_progress) start(); }, []);   // eslint-disable-line react-hooks/exhaustive-deps
  const left = useCountdown(paper ? paper.remaining : null, () => finish(true));

  useEffect(() => navigation.addListener('beforeRemove', (e: any) => {
    if (stage !== 'sitting' || submitted.current) return;
    e.preventDefault();
    confirm('Leave the mock?', 'Your answers are saved and the timer keeps running.', 'Leave').then((ok) => {
      if (ok) { sync.flush().catch(() => {}); navigation.dispatch(e.data.action); }
    });
  }), [navigation, stage, sync]);

  if (stage === 'loading') return <Loading page text="Preparing your paper…" />;
  if (stage === 'intro') {
    return (
      <Screen>
        <H1>{exam.name}</H1>
        <P muted>{exam.subjects} subjects · {exam.duration_minutes} minutes</P>
        {exam.description ? <Card><P>{exam.description}</P></Card> : null}
        <Card>
          <P muted style={{ marginBottom: 12 }}>The timer starts as soon as you begin and keeps running if you leave the app. Your answers are saved as you go.</P>
          <Button title="Begin" onPress={start} />
        </Card>
        {err ? <ErrorBox message={err} /> : null}
      </Screen>
    );
  }

  const S = subjects[sub];
  const i = pos[sub] || 0;
  const q = S.qs[i];
  const total = subjects.reduce((n, s) => n + s.qs.length, 0);
  const answered = subjects.reduce((n, s) => n + s.qs.filter((x) => sync.answers[String(x.id)]).length, 0);
  const go = (k: number) => setPos(pos.map((p, j) => (j === sub ? k : p)));
  const lastOfAll = sub === subjects.length - 1 && i === S.qs.length - 1;
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, color: C.muted }}>{answered}/{total} answered</Text>
        {S.calculator ? <CalcButton onPress={() => setCalc((v) => !v)} /> : null}
        <Text style={{ fontWeight: '700', fontSize: 17, color: left < 300 ? C.bad : C.brandDark }}>{fmtClock(left)}</Text>
      </View>
      <View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ padding: 8, gap: 6 }}>
          {subjects.map((s, j) => (
            <Pressable key={s.id} onPress={() => setSub(j)} style={{
              paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999,
              backgroundColor: j === sub ? C.brand : C.soft,
            }}>
              <Text style={{ color: tfg(j === sub ? '#fff' : C.brandDark), fontWeight: '700' }}>{s.name}</Text>
            </Pressable>
          ))}
        </ScrollView>
      </View>
      {err ? <Text style={{ backgroundColor: tbg('#fff6f5'), color: C.bad, padding: 10 }}>{err}</Text> : null}
      {sync.lastError ? <Text style={{ backgroundColor: tbg('#f2f2f2'), color: C.muted, padding: 8, fontSize: 13 }}>{sync.lastError}</Text> : null}
      <QuestionView base={baseUrl} onPick={(k) => sync.set(q.id, k)}
        q={{ num: `${S.name} · Question ${i + 1} of ${S.qs.length}`, html: q.html, image: q.image, passage: q.passage,
             selected: sync.answers[String(q.id)] || null,
             options: q.options.map((o: any) => ({ key: o.value, label: o.label, html: o.html })) }} />
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="Back" icon="chevron-back" kind="ghost" style={{ flex: 1 }} disabled={i === 0 && sub === 0}
          onPress={() => (i > 0 ? go(i - 1) : setSub(sub - 1))} />
        <Button title={`${i + 1}/${S.qs.length}`} kind="ghost" style={{ flex: 1 }} onPress={() => setPal(true)} />
        {!lastOfAll
          ? <Button title="Next" iconRight="chevron-forward" style={{ flex: 1 }} onPress={() => (i < S.qs.length - 1 ? go(i + 1) : setSub(sub + 1))} />
          : <Button title="Submit" busy={busy} style={{ flex: 1 }} onPress={async () => {
              const missing = total - answered;
              if (await confirm('Submit your mock?', missing ? `You have ${missing} unanswered question(s).` : 'You cannot change answers after submitting.', 'Submit')) finish();
            }} />}
      </View>
      <Palette visible={pal} title={S.name} count={S.qs.length} current={i} onClose={() => setPal(false)} onPick={go}
        answered={(k) => !!sync.answers[String(S.qs[k].id)]} />
      <CalcFloat open={calc} onClose={() => setCalc(false)} />
    </View>
  );
}
