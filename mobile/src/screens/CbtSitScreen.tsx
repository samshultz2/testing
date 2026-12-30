import React, { useCallback, useEffect, useRef, useState } from 'react';
import { AppState, View } from 'react-native';
import { useKeepAwake } from 'expo-keep-awake';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import Palette from '../components/Palette';
import QuestionView from '../components/QuestionView';
import { useAnswers, useCountdown } from '../useAnswers';
import { Button, C, CalcButton, Card, ErrorBox, Field, H1, Loading, P, Screen, fmtClock, Text } from '../ui';
import { isCalcSubject } from '../calc';
import { tbg } from '../theme';
import CalcFloat from '../components/CalcFloat';

export default function CbtSitScreen({ route, navigation }: any) {
  const [calc, setCalc] = useState(false);   // the floating calculator
  useKeepAwake();
  const { baseUrl } = useAuth();
  const exam = route.params.exam;
  const [paper, setPaper] = useState<any>(null);
  const [stage, setStage] = useState<'intro' | 'loading' | 'sitting'>(exam.status === 'In progress' ? 'loading' : 'intro');
  const [pw, setPw] = useState('');
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [i, setI] = useState(0);
  const [pal, setPal] = useState(false);
  const [warn, setWarn] = useState('');
  const sync = useAnswers(`/cbt/${exam.id}/answers`);
  const submitted = useRef(false);

  const finish = useCallback(async (auto = false) => {
    if (submitted.current) return;
    submitted.current = true;
    setBusy(true);
    try {
      try { await sync.flush(); } catch { /* time up: server grades what it has */ }
      await api.post(`/cbt/${exam.id}/submit`, { answers: sync.answers });
    } catch (e: any) {
      if (e.code !== 'submitted' && e.code !== 'expired') {
        submitted.current = false; setBusy(false);
        setErr(e.message + (auto ? ' Your answers are safe — tap Submit when you are back online.' : ''));
        return;
      }
    }
    navigation.replace('CbtResult', { examId: exam.id });
  }, [exam.id, navigation, sync]);

  const load = useCallback(async () => {
    setStage('loading'); setErr('');
    try {
      const p = await api.get(`/cbt/${exam.id}/paper`);
      if (p.status === 'submitted') { navigation.replace('CbtResult', { examId: exam.id }); return; }
      setPaper(p); sync.setAnswers(p.saved || {}); setStage('sitting');
    } catch (e: any) { setErr(e.message); setStage('intro'); }
  }, [exam.id, navigation, sync]);

  useEffect(() => { if (exam.status === 'In progress') load(); }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  const start = async () => {
    setBusy(true); setErr('');
    try {
      const r = await api.post(`/cbt/${exam.id}/start`, { password: pw.trim() });
      if (r.status === 'submitted') { navigation.replace('CbtResult', { examId: exam.id }); return; }
      await load();
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  const left = useCountdown(paper ? paper.remaining : null, () => finish(true));

  // Leaving the app during a strict test counts like switching tabs on the website.
  const awayAt = useRef<number | null>(null);
  useEffect(() => {
    if (stage !== 'sitting' || !paper?.strict) return;
    const sub = AppState.addEventListener('change', async (st) => {
      if (st === 'background' || st === 'inactive') { if (awayAt.current == null) awayAt.current = Date.now(); return; }
      if (st === 'active' && awayAt.current != null) {
        const away = Math.round((Date.now() - awayAt.current) / 1000);
        awayAt.current = null;
        try {
          const r = await api.post(`/cbt/${exam.id}/flag`, { type: 'tab_switch', away, detail: 'left the app' });
          if (r.autosubmit) { submitted.current = true; navigation.replace('CbtResult', { examId: exam.id }); return; }
          if (r.counted) setWarn(`You left the test (${r.violations} of ${r.max}). Leaving again may submit your test.`);
        } catch { /* offline: nothing to report */ }
      }
    });
    return () => sub.remove();
  }, [stage, paper, exam.id, navigation]);

  // Back button: ask first, and save before leaving.
  useEffect(() => navigation.addListener('beforeRemove', (e: any) => {
    if (stage !== 'sitting' || submitted.current) return;
    e.preventDefault();
    confirm('Leave the test?', 'Your answers are saved and the timer keeps running.', 'Leave').then((ok) => {
      if (ok) { sync.flush().catch(() => {}); navigation.dispatch(e.data.action); }
    });
  }), [navigation, stage, sync]);

  if (stage === 'loading') return <Loading page text="Loading your test…" />;
  if (stage === 'intro') {
    return (
      <Screen>
        <H1>{exam.title}</H1>
        <P muted>{exam.questions} questions · {exam.duration_minutes} minutes</P>
        {exam.instructions ? <Card><P>{exam.instructions}</P></Card> : null}
        <Card>
          <P muted style={{ marginBottom: 10 }}>Stay in the app until you submit. Leaving the app during the test is recorded and may submit it.</P>
          {exam.needs_password ? <Field label="Exam password (from your teacher)" value={pw} onChangeText={setPw}
            autoCapitalize="none" autoCorrect={false} secureTextEntry /> : null}
          <Button title="Start test" onPress={start} busy={busy} disabled={exam.needs_password && !pw.trim()} />
        </Card>
        {err ? <ErrorBox message={err} /> : null}
      </Screen>
    );
  }

  const qs = paper.questions;
  const q = qs[i];
  const answered = Object.keys(sync.answers).filter((k) => sync.answers[k]).length;
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>Question {i + 1} of {qs.length}</Text>
        {/* Opening it stays inside the app, so it does not count as leaving the test. */}
        {exam.calculator || isCalcSubject(exam.subject) ? <CalcButton onPress={() => setCalc((v) => !v)} /> : null}
        <Text style={{ fontWeight: '700', fontSize: 17, color: left < 60 ? C.bad : C.brandDark }}>{fmtClock(left)}</Text>
      </View>
      {warn ? <Text style={{ backgroundColor: tbg('#fff4e0'), color: C.warn, padding: 10 }} onPress={() => setWarn('')}>{warn}</Text> : null}
      {err ? <Text style={{ backgroundColor: tbg('#fff6f5'), color: C.bad, padding: 10 }}>{err}</Text> : null}
      {sync.lastError ? <Text style={{ backgroundColor: tbg('#f2f2f2'), color: C.muted, padding: 8, fontSize: 13 }}>{sync.lastError}</Text> : null}
      <QuestionView base={baseUrl} dollars onPick={(k) => sync.set(q.id, k)}
        q={{ num: `Question ${i + 1}`, html: q.html, image: q.image, selected: sync.answers[String(q.id)] || null,
             options: q.options.map((o: any) => ({ key: o.value, label: o.label, html: o.html })) }} />
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="Back" icon="chevron-back" kind="ghost" onPress={() => setI(Math.max(0, i - 1))} disabled={i === 0} style={{ flex: 1 }} />
        <Button title={`${answered}/${qs.length}`} kind="ghost" onPress={() => setPal(true)} style={{ flex: 1 }} />
        {i < qs.length - 1
          ? <Button title="Next" iconRight="chevron-forward" onPress={() => setI(i + 1)} style={{ flex: 1 }} />
          : <Button title="Submit" busy={busy} style={{ flex: 1 }} onPress={async () => {
              const missing = qs.length - answered;
              if (await confirm('Submit your test?', missing ? `You have ${missing} unanswered question(s).` : 'You cannot change answers after submitting.', 'Submit')) finish();
            }} />}
      </View>
      <Palette visible={pal} count={qs.length} current={i} onClose={() => setPal(false)} onPick={setI}
        answered={(k) => !!sync.answers[String(qs[k].id)]} />
      <CalcFloat open={calc} onClose={() => setCalc(false)} />
    </View>
  );
}
