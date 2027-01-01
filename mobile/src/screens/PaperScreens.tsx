// Practice papers: a full JAMB-style paper the student sits on their own
// timed like the UTME: Use of English plus three subjects, 180 questions in
// 2 hours on one clock (a shorter paper keeps the pace: 30 minutes a subject).
// Never counts as a school mock.
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { formatSteps } from '../components/steps';
import { AppState, Pressable, ScrollView, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { useKeepAwake } from 'expo-keep-awake';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import Palette from '../components/Palette';
import QuestionView from '../components/QuestionView';
import WebDoc from '../components/WebDoc';
import { reviewHtml, whyButton } from '../components/review';
import { useAnswers, useCountdown } from '../useAnswers';
import { useLoad } from '../useLoad';
import { useSavedFn, useSavedLoad } from '../useSaved';
import { Button, C, CalcButton, Card, ErrorBox, H1, H2, Icon, Loading, P, Row, Screen, Seg, fmtClock, Text } from '../ui';

// Each kind of paper has its own colour and icon everywhere, so a student can't sit the wrong one.
const FULL_LOOK = { kind: 'full', name: 'Full UTME paper', color: '#4f46e5', ion: 'school-outline', tag: '2 hours · 180 questions' };
export function PaperBadge({ look, big }: { look: any; big?: boolean }) {
  const l = look || FULL_LOOK;
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(l.color), borderRadius: 12, paddingHorizontal: 12, paddingVertical: big ? 10 : 6 }}>
      <Icon name={l.ion} size={big ? 20 : 16} color="#fff" style={{ marginRight: 8 }} />
      <Text style={{ color: '#fff', fontWeight: '800', flex: 1, fontSize: big ? 16 : 14 }}>{l.name}</Text>
      {l.tag ? <Text style={{ color: '#fff', opacity: 0.9, fontSize: 12.5 }}>{l.tag}</Text> : null}
    </View>
  );
}
import { isCalcSubject } from '../calc';
import { tbg, tfg } from '../theme';
import CalcFloat from '../components/CalcFloat';
import TrendChart from '../components/TrendChart';
import { OffPaper, getOffline, keepPaper, downloadPaper, listOffline, offlineLeft, putOffline, sendPaper, sendWaiting } from '../offline/papers';

export function PaperHomeScreen({ navigation }: any) {
  const { data, error, loading, reload } = useSavedLoad<any>('/study/papers');
  useFocusEffect(React.useCallback(() => { reload(); }, [reload]));
  const [chosen, setChosen] = useState<number[] | null>(null);
  const [busy, setBusy] = useState<string>('');
  const [err, setErr] = useState('');
  const [tab, setTab] = useState<'start' | 'history'>('start');
  const [off, setOff] = useState<OffPaper[]>([]);
  const [offMsg, setOffMsg] = useState('');
  const loadOff = useCallback(async () => { setOff(await listOffline().catch(() => [])); }, []);
  useFocusEffect(React.useCallback(() => {
    loadOff();
    sendWaiting().then((n) => { if (n) { setOffMsg(`${n} paper${n === 1 ? '' : 's'} you sat offline ${n === 1 ? 'has' : 'have'} been marked — see History.`); loadOff(); reload(); } }).catch(() => {});
  }, [loadOff, reload]));
  if (loading && !data) return <Loading page />;
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const eng = data.english_id;
  const base: number[] = chosen ?? data.chosen;
  const pick: number[] = eng && !base.includes(eng) ? [eng, ...base].slice(0, data.max_subjects) : base;
  const toggle = (id: number) => id === eng ? undefined : setChosen(pick.includes(id) ? pick.filter((x: number) => x !== id)
    : pick.length >= data.max_subjects ? pick : [...pick, id]);
  const full = pick.length >= data.max_subjects;
  const mins = full ? data.full_minutes : pick.length * data.minutes_per_subject;
  const shorts: any[] = data.short || (data.quick ? [{ ...data.quick, kind: 'quick', questions: data.quick.english + 3 * data.quick.other, use: 'A quick daily check' }] : []);
  const label = (m: number) => m === 60 ? '1-hour' : `${m}-minute`;
  const start = async (kind = '') => {
    setBusy(kind || 'full'); setErr('');
    try {
      const r = await api.post('/study/papers', kind ? { subject_ids: pick, kind } : { subject_ids: pick });
      navigation.navigate('PaperSit', { id: r.id });
    } catch (e: any) { setErr(e.message); } finally { setBusy(''); }
  };
  const save = async (kind = '') => {
    setBusy('off-' + (kind || 'full')); setErr(''); setOffMsg('');
    try {
      await downloadPaper(pick, kind);
      setOffMsg('Saved. You can sit it with no data — the clock starts when you open it.');
      await loadOff(); reload();
    } catch (e: any) { setErr(e.message); } finally { setBusy(''); }
  };
  const fetchAgain = async (id: number) => {
    setBusy('again-' + id); setErr('');
    try { await keepPaper(id); await loadOff(); } catch (e: any) { setErr(e.message); } finally { setBusy(''); }
  };
  const sendNow = async (p: OffPaper) => {
    setBusy('send-' + p.id);
    const ok = await sendPaper(p);
    setBusy('');
    if (ok) { await loadOff(); reload(); navigation.navigate('PaperResult', { id: p.id }); }
    else setErr("Couldn't send it yet — it will be sent when you're online.");
  };
  const here = new Set(off.map((p) => p.id));
  const elsewhere = (data.downloaded || []).filter((p: any) => !here.has(p.id));
  const room = (data.downloaded || []).length < (data.max_downloaded || 3);
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Seg value={tab} onChange={setTab} options={[{ value: 'start', label: 'Start a paper' }, { value: 'history', label: `History (${data.past.length})` }]} />
      {offMsg ? <Text style={{ color: C.good, fontWeight: '600', marginVertical: 6 }}>{offMsg}</Text> : null}
      {tab === 'history' && (data.trend || []).length >= 2 ? (
        <Card><H2>Your scores over time</H2><TrendChart rows={data.trend} /></Card>
      ) : null}
      {tab === 'history' ? (
        data.past.length ? data.past.map((p: any) => {
          const l = p.look || FULL_LOOK;
          return (
            <Pressable key={p.id} onPress={() => navigation.navigate('PaperResult', { id: p.id })} accessibilityRole="button"
              style={{ backgroundColor: C.card, borderRadius: 16, padding: 12, marginBottom: 10, borderLeftWidth: 5, borderLeftColor: tbg(l.color) }}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Icon name={l.ion} size={18} color={tfg(l.color)} style={{ marginRight: 8 }} />
                <Text style={{ flex: 1, color: tfg(l.color), fontWeight: '800' }}>{l.name}</Text>
                <Text style={{ color: C.ink, fontWeight: '800', fontSize: 16 }}>{p.total} / {p.out_of}</Text>
              </View>
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{p.submitted_at ? p.submitted_at.slice(0, 16).replace('T', ' ') : ''}</Text>
              <Text style={{ color: C.ink, fontSize: 13, marginTop: 4 }}>{(p.scores || []).map((x: any) => `${x.name} ${x.score}`).join(' · ')}</Text>
              <Text style={{ color: C.brand, fontSize: 12.5, marginTop: 4, fontWeight: '600' }}>See errors and topics to work on</Text>
            </Pressable>
          );
        }) : <P muted>No papers yet. Every paper you finish is kept here with its errors.</P>
      ) : null}
      {tab === 'start' ? <>
      <P muted style={{ marginBottom: 10 }}>Use of English plus three subjects. Move between subjects whenever you like. Papers don't count towards school mocks.</P>
      {data.current ? (
        <Card style={{ borderColor: C.brand }}>
          <H2>You have a paper in progress</H2>
          <Button title="Carry on" onPress={() => navigation.navigate('PaperSit', { id: data.current })} />
        </Card>
      ) : (
        <Card>
          <H2>Your {data.max_subjects} UTME subjects</H2>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
            {data.subjects.map((s: any) => {
              const on = pick.includes(s.id);
              return (
                <Pressable key={s.id} onPress={() => toggle(s.id)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
                  <Text style={{ color: tfg(on ? '#fff' : C.brandDark), fontWeight: '600' }}>{s.name}{s.id === eng ? ' · compulsory' : ''}</Text>
                </Pressable>
              );
            })}
          </View>
          <P muted style={{ marginBottom: 10 }}>{pick.length} chosen · {mins >= 60 ? `${Math.floor(mins / 60)} h${mins % 60 ? ` ${mins % 60} min` : ''}` : `${mins} min`} · {full ? 'full UTME' : 'short paper'}</P>
          <Button title={full ? 'Start full UTME paper' : 'Start paper'} icon="school-outline" busy={busy === 'full'} disabled={!pick.length || !!busy} onPress={() => start()} style={{ backgroundColor: tbg(FULL_LOOK.color) }} />
          <P muted style={{ marginTop: 4 }}>{full ? '2 hours · 180 questions, like the real UTME' : 'Fewer than four subjects: 30 minutes a subject'}</P>
          {shorts.length ? (
            <View style={{ marginTop: 14, paddingTop: 12, borderTopWidth: 1, borderTopColor: C.line }}>
              <Text style={{ color: C.ink, fontWeight: '700', marginBottom: 2 }}>Shorter papers</Text>
              <P muted style={{ marginBottom: 8 }}>Still out of 400, with questions you haven't seen from topics you've studied.</P>
              {shorts.map((k) => (
                <View key={k.kind} style={{ marginBottom: 8 }}>
                  <Button title={`Start ${label(k.minutes)} paper`} icon={k.ion || 'stopwatch-outline'} busy={busy === k.kind} disabled={!full || !!busy} onPress={() => start(k.kind)} style={{ backgroundColor: tbg(k.color || C.brand) }} />
                  <P muted style={{ marginTop: 4 }}>{`${k.use}: ${k.questions} questions (Use of English ${k.english}, ${k.other} from each other subject)`}</P>
                </View>
              ))}
              {!full ? <P muted>Choose all four subjects first.</P> : null}
            </View>
          ) : null}
          {err ? <Text style={{ color: C.bad, marginTop: 8 }}>{err}</Text> : null}
        </Card>
      )}
      <Card>
        <H2>Sit with no data</H2>
        <P muted style={{ marginBottom: 8 }}>Save a paper now while you're online, sit it later anywhere. The clock starts when you open it, and it's marked as soon as you're back online.</P>
        {off.map((p) => {
          const l = p.look || FULL_LOOK;
          const left = offlineLeft(p);
          return (
            <View key={p.id} style={{ borderLeftWidth: 4, borderLeftColor: tbg(l.color), paddingLeft: 10, marginBottom: 10 }}>
              <Text style={{ color: tfg(l.color), fontWeight: '800' }}>{l.name}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 4 }}>
                {p.done ? 'Finished — waiting to be marked when you are online'
                  : p.startedAt ? `Started · ${Math.ceil(left / 60)} min left` : `Saved ${new Date(p.savedAt).toDateString().slice(4)} · ${p.minutes} min`}</Text>
              {p.done
                ? <Button title="Send for marking" icon="cloud-upload-outline" kind="ghost" busy={busy === 'send-' + p.id} onPress={() => sendNow(p)} />
                : <Button title={p.startedAt ? 'Carry on' : 'Sit now'} icon={l.ion} style={{ backgroundColor: tbg(l.color) }}
                    onPress={() => navigation.navigate('PaperSit', { id: p.id, offline: true })} />}
            </View>
          );
        })}
        {elsewhere.map((p: any) => (
          <View key={p.id} style={{ marginBottom: 10 }}>
            <Text style={{ color: C.ink, fontWeight: '700' }}>{(p.look || FULL_LOOK).name} — saved, but not on this phone</Text>
            <Button title="Download it again" kind="ghost" busy={busy === 'again-' + p.id} onPress={() => fetchAgain(p.id)} />
          </View>
        ))}
        {room ? (
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            {shorts.map((k) => (
              <Button key={k.kind} title={`Save ${label(k.minutes)}`} icon="download-outline" kind="ghost" busy={busy === 'off-' + k.kind}
                disabled={!full || !!busy} onPress={() => save(k.kind)} />
            ))}
            <Button title={full ? 'Save full UTME' : 'Save paper'} icon="download-outline" kind="ghost" busy={busy === 'off-full'}
              disabled={!pick.length || !!busy} onPress={() => save('')} />
          </View>
        ) : <P muted>You have {data.max_downloaded || 3} papers saved. Sit one to save another.</P>}
      </Card>
      </> : null}
    </Screen>
  );
}

type Flat = { id: number; html: string; image: string; options: [string, string][]; passage: any };

export function PaperSitScreen({ route, navigation }: any) {
  const [calc, setCalc] = useState(false);   // the floating calculator
  useKeepAwake();
  const { baseUrl } = useAuth();
  const id = route.params.id;
  const offline = !!route.params.offline;       // a paper saved on the phone, sat with no data
  const [paper, setPaper] = useState<any>(null);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const [sub, setSub] = useState(0);
  const [pos, setPos] = useState<number[]>([]);
  const [pal, setPal] = useState(false);
  const sync = useAnswers(offline ? '' : `/study/papers/${id}/answers`);
  // flagged as unsure (or to come back to), and each question's first answer (to spot changed answers)
  const [flags, setFlags] = useState<Record<string, boolean>>({});
  const first = useRef<Record<string, string>>({});
  const off = useRef<OffPaper | null>(null);
  const submitted = useRef(false);
  // seconds on each question, for the "where your time went" report
  const times = useRef<Record<string, number>>({});
  const onQ = useRef<{ q: number | null; since: number | null }>({ q: null, since: null });
  const clock = useCallback((next?: number | null, away = false) => {
    const now = Date.now(), c = onQ.current;
    if (c.q != null && c.since != null) times.current[c.q] = (times.current[c.q] || 0) + Math.min(now - c.since, 600000) / 1000;
    onQ.current = { q: next === undefined ? c.q : next, since: away ? null : now };
  }, []);
  const timesOut = () => Object.fromEntries(Object.entries(times.current).filter(([, v]) => v >= 1).map(([k, v]) => [k, Math.round(v)]));
  useEffect(() => {
    const sub = AppState.addEventListener('change', (st) => clock(undefined, st !== 'active'));
    const t = setInterval(() => {
      if (submitted.current || offline) return;
      clock(); api.post(`/study/papers/${id}/answers`, { answers: {}, times: timesOut(), first: first.current }).catch(() => {});
    }, 30000);
    return () => { sub.remove(); clearInterval(t); };
  }, [clock, id, offline]);
  // a paper sat offline: everything is kept on the phone as it changes
  useEffect(() => {
    if (!offline || !off.current || submitted.current) return;
    clock();
    off.current = { ...off.current, answers: sync.answers, flags, first: first.current, times: timesOut() };
    putOffline(off.current).catch(() => {});
  }, [offline, sync.answers, flags]);   // eslint-disable-line react-hooks/exhaustive-deps
  const toggleFlag = (qid: number) => {
    const next = { ...flags, [String(qid)]: !flags[String(qid)] };
    setFlags(next);
    if (!offline) api.post(`/study/papers/${id}/answers`, { answers: {}, flags: next }).catch(() => {});
  };

  const subjects: { id: number; name: string; qs: Flat[] }[] = useMemo(() => (paper?.subjects || []).map((s: any) => ({
    id: s.id, name: s.name,
    qs: s.groups.flatMap((g: any) => g.questions.map((q: any) => ({ ...q, passage: g.passage || null }))),
  })), [paper]);

  const load = useCallback(async () => {
    setErr('');
    try {
      if (offline) {
        const o = await getOffline(id);
        if (!o) { setErr('This paper is no longer on this phone.'); return; }
        if (o.done) { submitted.current = true; navigation.goBack(); return; }
        if (!o.startedAt) { o.startedAt = Date.now(); await putOffline(o); }
        off.current = o;
        first.current = o.first || {}; times.current = { ...(o.times || {}) };
        setFlags(o.flags || {});
        setPaper({ ...o.payload, look: o.look, minutes: o.minutes, remaining: offlineLeft(o) });
        sync.setAnswers(o.answers || {}); setPos(o.payload.subjects.map(() => 0));
        return;
      }
      const p = await api.get(`/study/papers/${id}`);
      if (p.status === 'submitted') { submitted.current = true; navigation.replace('PaperResult', { id }); return; }
      setPaper(p); sync.setAnswers(p.answers || {}); setPos(p.subjects.map(() => 0));
    } catch (e: any) { setErr(e.message); }
  }, [id, navigation, sync]);
  useEffect(() => { load(); }, []);   // eslint-disable-line react-hooks/exhaustive-deps

  const finish = useCallback(async () => {
    if (submitted.current) return;
    submitted.current = true; setBusy(true);
    if (offline && off.current) {
      clock(undefined, true);
      const o: OffPaper = { ...off.current, answers: sync.answers, flags, first: first.current, times: timesOut(), done: true,
        usedSeconds: Math.min(off.current.minutes * 60, Math.round((Date.now() - (off.current.startedAt || Date.now())) / 1000)) };
      await putOffline(o).catch(() => {});
      if (await sendPaper(o)) { navigation.replace('PaperResult', { id }); return; }
      await confirm('Paper finished', "Your answers are kept on this phone. It will be marked as soon as you're online — open Practice paper then.", 'OK');
      navigation.goBack();
      return;
    }
    try {
      try { await sync.flush(); } catch { /* sent with the submit */ }
      clock(undefined, true);
      await api.post(`/study/papers/${id}/submit`, { answers: sync.answers, times: timesOut(), flags, first: first.current });
      navigation.replace('PaperResult', { id });
    } catch (e: any) {
      submitted.current = false; setBusy(false);
      setErr(e.message + ' Your answers are kept — tap Submit again when you are online.');
    }
  }, [id, navigation, sync, flags, offline]);   // eslint-disable-line react-hooks/exhaustive-deps
  const left = useCountdown(paper ? paper.remaining : null, () => finish());

  useEffect(() => navigation.addListener('beforeRemove', (e: any) => {
    if (!paper || submitted.current) return;
    e.preventDefault();
    confirm('Leave the paper?', offline ? 'Your answers are kept on this phone and the clock keeps running.' : 'Your answers are saved and the timer keeps running.', 'Leave').then((ok) => {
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
  if (q && onQ.current.q !== q.id) clock(q.id);
  // quietly amber when more than 3 minutes behind an even pace (no pop-ups)
  const allSecs = (paper.minutes || Math.round((paper.remaining || 0) / 60) || 120) * 60;
  const perQ = allSecs / Math.max(1, total);
  const behind = ((allSecs - left) / perQ - answered) * perQ;
  const slow = left >= 300 && behind > 180;
  const askSubmit = async () => {
    const missing = total - answered;
    if (await confirm('Submit your paper?', missing ? `You have ${missing} unanswered question(s) — they count as wrong.` : 'Mark your paper now?', 'Submit')) finish();
  };
  if (!q) return <Screen><P muted>No questions in {S.name}.</P></Screen>;
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ paddingHorizontal: 10, paddingTop: 8 }}><PaperBadge look={paper.look} /></View>
      <View style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderBottomWidth: 3, borderBottomColor: tbg((paper.look || FULL_LOOK).color) }}>
        <Text style={{ flex: 1, color: C.muted }}>{answered}/{total} answered</Text>
        <Pressable onPress={() => toggleFlag(q.id)} accessibilityRole="button" accessibilityState={{ selected: !!flags[String(q.id)] }}
          accessibilityLabel="Flag if you're unsure or want to come back" hitSlop={8} style={{ marginRight: 10 }}>
          <Icon name={flags[String(q.id)] ? 'flag' : 'flag-outline'} size={20} color={flags[String(q.id)] ? tfg('#d97706') : C.muted} />
        </Pressable>
        {isCalcSubject(S.name) ? <CalcButton onPress={() => setCalc((v) => !v)} /> : null}
        <Text accessibilityLabel={slow ? `${fmtClock(left)} left, about ${Math.round(behind / 60)} minutes behind an even pace` : undefined}
          style={{ fontWeight: '700', fontSize: 17, color: left < 300 ? C.bad : slow ? tfg('#d97706') : C.brandDark }}>{fmtClock(left)}</Text>
        <Pressable onPress={askSubmit} disabled={busy} accessibilityRole="button" accessibilityLabel="Submit paper"
          style={{ marginLeft: 10, backgroundColor: C.brand, borderRadius: 10, paddingHorizontal: 12, paddingVertical: 7 }}>
          <Text style={{ color: tfg('#fff'), fontWeight: '700' }}>Submit</Text>
        </Pressable>
      </View>
      <View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ padding: 8, gap: 6 }}>
          {subjects.map((s, j) => (
            <Pressable key={s.id} onPress={() => setSub(j)} style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: j === sub ? C.brand : C.soft }}>
              <Text style={{ color: tfg(j === sub ? '#fff' : C.brandDark), fontWeight: '700' }}>{s.name}</Text>
            </Pressable>
          ))}
        </ScrollView>
      </View>
      {err ? <Text style={{ backgroundColor: tbg('#fff6f5'), color: C.bad, padding: 10 }}>{err}</Text> : null}
      {sync.lastError ? <Text style={{ backgroundColor: tbg('#f2f2f2'), color: C.muted, padding: 8, fontSize: 13 }}>{sync.lastError}</Text> : null}
      {offline ? <Text style={{ backgroundColor: tbg('#f0fdfa'), color: tfg('#0f766e'), padding: 8, fontSize: 13 }}>Sitting with no data — everything is kept on this phone.</Text> : null}
      <QuestionView base={baseUrl} local={offline} onPick={(k) => { if (!first.current[String(q.id)]) first.current[String(q.id)] = k; sync.set(q.id, k); }}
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
          : <Button title="Submit" busy={busy} style={{ flex: 1 }} onPress={askSubmit} />}
      </View>
      <Palette visible={pal} title={S.name} count={S.qs.length} current={i} onClose={() => setPal(false)} onPick={go}
        answered={(k) => !!sync.answers[String(S.qs[k].id)]} flagged={(k) => !!flags[String(S.qs[k].id)]} />
      <CalcFloat open={calc} onClose={() => setCalc(false)} />
    </View>
  );
}

export function PaperResultScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const id = route.params.id;
  // The score first (small, kept on the phone: a marked paper never changes), the
  // questions and answers separately, so the score shows at once.
  const { data, error, loading, reload } = useSavedFn(`paper-score:${id}`, () => api.get(`/study/papers/${id}?part=score`), [id]);
  const [rv, setRv] = useState<any[] | null>(null);
  const [rvErr, setRvErr] = useState('');
  const loadRv = useCallback(() => {
    setRvErr('');
    api.get<any>(`/study/papers/${id}?part=review`).then((r) => setRv(r.review || [])).catch((e: any) => setRvErr(e?.message || 'Could not load the answers.'));
  }, [id]);
  useEffect(() => { if (data?.status === 'submitted' && !rv) { const t = setTimeout(loadRv, 250); return () => clearTimeout(t); } }, [data?.status, rv, loadRv]);
  const [sub, setSub] = useState(0);
  const [show, setShow] = useState<'score' | 'review'>('score');
  const [onlyWrong, setOnlyWrong] = useState(true);
  const [lucky, setLucky] = useState(false);   // only the right-but-unsure ones
  const doc = useRef<any>(null);
  const askWhy = async (qid: number) => {
    const put = (html: string) => doc.current?.run(`(function(){var b=document.querySelector('#rv${qid} .whyb');if(b){b.outerHTML=${JSON.stringify(html)};window.__typeset&&window.__typeset();}})()`);
    try {
      const r = await api.post('/study/explain', { qid });
      if (r.html) {
        (rv || []).forEach((S: any) => S.rows.forEach((x: any) => { if (x.id === qid) x.explain = r.html; }));   // kept when switching subjects
        put(`<div class="extra"><b>Why:</b> ${formatSteps(r.html)}</div>`);
      } else put(`<p class="extra">${r.error === 'disputed' ? 'The marked answer to this question may be wrong — your teachers have been asked to check it.'
        : r.error === 'limit' ? "You've asked for a lot of explanations today — try again tomorrow, or ask your teacher."
        : r.error === 'novel' || r.error === 'needs_text' ? "This one depends on the set text, so it can't be explained automatically — ask your teacher."
        : "Couldn't get an explanation just now — try again later."}</p>`);
    } catch { put(`<p class="extra">Explanations need a connection — try again when you're online.</p>${whyButton(qid)}`); }
  };
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (data.status !== 'submitted') return <Screen><P>This paper is still in progress.</P></Screen>;
  const chip = (label: string, on: boolean, press: () => void, key?: any) => (
    <Pressable key={key ?? label} onPress={press} style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
      <Text style={{ color: tfg(on ? '#fff' : C.brandDark), fontWeight: '700' }}>{label}</Text>
    </Pressable>
  );
  if (show === 'review' && !rv) {
    return rvErr ? <Screen><ErrorBox message={rvErr} onRetry={loadRv} /><Button title="Back to scores" kind="ghost" onPress={() => setShow('score')} /></Screen>
      : <Loading page text="Loading your answers…" />;
  }
  if (show === 'review' && rv) {
    const S = rv[sub];
    const all = (S?.rows || []).map((r: any, k: number) => ({ ...r, n: k + 1 }));
    const nBad = all.filter((r: any) => !r.ok).length;
    const nLucky = all.filter((r: any) => r.ok && r.unsure).length;
    const shown = lucky && nLucky ? all.filter((r: any) => r.ok && r.unsure) : onlyWrong && nBad ? all.filter((r: any) => !r.ok) : all;
    const rows = shown.map((r: any) => ({
      note: [r.unsure ? (r.ok ? 'Right, but unsure' : 'Unsure') : '', r.changed === 'rw' ? 'Changed from right to wrong' : r.changed === 'wr' ? 'Changed from wrong to right' : ''].filter(Boolean).join(' · '),
      n: r.n, html: r.html, image: r.image || null, why: r.id, passage: r.passage ? { title: r.passage, html: '' } : null,
      state: r.ok ? 'correct' : r.mine ? 'wrong' : 'skipped',
      options: [
        ...(r.mine && !r.ok ? [{ label: r.mine, html: r.mine_text, pick: true, right: false }] : []),
        { label: r.key, html: r.key_text, pick: r.mine === r.key, right: true },
      ],
      explanation: r.explain,
      notes: r.notes_topic ? { sid: r.subject_id || S?.id, topic: r.notes_topic, qid: r.id } : null,
    }));
    return (
      <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
        <View>
          <ScrollView horizontal contentContainerStyle={{ padding: 8, gap: 6 }} showsHorizontalScrollIndicator={false}>
            {chip('‹ Scores', false, () => setShow('score'))}
            {rv.map((s: any, j: number) => { const b = s.rows.filter((r: any) => !r.ok).length;
              return chip(b ? `${s.name} · ${b} wrong` : `${s.name} ✓`, j === sub, () => setSub(j), s.id); })}
          </ScrollView>
          {nBad || nLucky ? (
            <ScrollView horizontal contentContainerStyle={{ gap: 6, paddingHorizontal: 8, paddingBottom: 8 }} showsHorizontalScrollIndicator={false}>
              {nBad ? chip(`What I got wrong (${nBad})`, onlyWrong && !lucky, () => { setLucky(false); setOnlyWrong(true); }) : null}
              {nLucky ? chip(`Right, but unsure (${nLucky})`, lucky, () => setLucky(true)) : null}
              {chip(`All ${all.length}`, !onlyWrong && !lucky, () => { setLucky(false); setOnlyWrong(false); })}
            </ScrollView>
          ) : <Text style={{ paddingHorizontal: 14, paddingBottom: 8, color: C.good, fontWeight: '700' }}>Every answer right in {S?.name} 🎉</Text>}
        </View>
        <WebDoc ref={doc} key={`${sub}-${onlyWrong}-${lucky}`} base={baseUrl} body={reviewHtml(rows.map((r: any) => ({ ...r, passage: null })))}
          onMessage={(m: any) => { if (m?.type === 'why' && m.qid) askWhy(Number(m.qid));
            if (m?.type === 'notes' && m.sid && m.qid) navigation.navigate('TopicNotes', { subjectId: Number(m.sid), topic: String(m.topic || ''), q: Number(m.qid) }); }} />
      </View>
    );
  }
  return (
    <Screen>
      <PaperBadge look={data.look} big />
      <Card style={{ alignItems: 'center', marginTop: 10 }}>
        <P muted>Your score</P>
        <H1>{data.total} / {data.out_of}</H1>
      </Card>
      {(() => { const bad = data.wrong || 0;
        const first = (data.subjects || []).findIndex((x: any) => (x.correct || 0) < (x.total || 0));
        return <Button title={bad ? `See the ${bad} you got wrong, with explanations` : 'See the answers'} icon="eye-outline" style={{ marginBottom: 10 }}
          onPress={() => { setSub(Math.max(0, first)); setLucky(false); setOnlyWrong(true); setShow('review'); }} />; })()}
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
      {(() => {
        const weak = data.subjects.map((s: any) => ({ name: s.name, sid: s.subject_id, rows: (s.topics || []).filter((t: any) => t.pct < (data.weak_pct ?? 50)) })).filter((x: any) => x.rows.length);
        return weak.length ? (
          <Card>
            <H2>Topics to work on</H2>
            {weak.map((x: any) => (
              <View key={x.name} style={{ marginBottom: 8 }}>
                <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 2 }}>{x.name}</Text>
                {x.rows.map((t: any) => (
                  <View key={t.topic} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 3 }}>
                    <Text style={{ flex: 1, color: C.ink }}>{t.topic}</Text>
                    <Text style={{ color: tfg(t.pct < 30 ? C.bad : C.warn), fontWeight: '700', marginRight: 8 }}>{t.right} of {t.total}</Text>
                    <KeyPoints onPress={() => navigation.navigate('TopicNotes', { subjectId: x.sid, topic: t.topic })} topic={t.topic} />
                  </View>
                ))}
              </View>
            ))}
            <P muted>Under {data.weak_pct ?? 50}% right in this paper. Read each topic's key points first, then practise it.</P>
            {data.weak_n ? <Button title="Practise these topics · new questions" icon="locate-outline" style={{ marginTop: 8 }}
              onPress={() => navigation.navigate('Practice', { source: `/study/papers/${id}/weak`, title: 'Weak topics' })} /> : null}
          </Card>
        ) : (() => {
          // no weak topic: still point to the notes for every topic where marks were lost
          const slips = data.subjects.flatMap((s: any) => (s.topics || []).filter((t: any) => t.right < t.total)
            .map((t: any) => ({ ...t, sid: s.subject_id, subject: s.name, lost: t.total - t.right })))
            .sort((a: any, b: any) => b.lost - a.lost).slice(0, 8);
          return slips.length ? (
            <Card>
              <H2>Topics to revise</H2>
              {slips.map((t: any) => (
                <View key={`${t.sid}-${t.topic}`} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 3 }}>
                  <Text style={{ flex: 1, color: C.ink }}>{t.topic} <Text style={{ color: C.muted }}>({t.subject})</Text></Text>
                  <Text style={{ color: tfg(C.warn), fontWeight: '700', marginRight: 8 }}>{t.right} of {t.total}</Text>
                  <KeyPoints onPress={() => navigation.navigate('TopicNotes', { subjectId: t.sid, topic: t.topic })} topic={t.topic} />
                </View>
              ))}
              <P muted>No weak topics — well done. You still lost marks here: a quick read of the key points fixes most slips.</P>
            </Card>
          ) : null;
        })();
      })()}
      {(() => {
        const h = data.habits?.counts;
        if (!data.habits?.tracked || !h || !(h.unsure_right || h.unsure_wrong || h.right_to_wrong || h.wrong_to_right)) return null;
        return (
          <Card>
            <H2>How sure you were</H2>
            {h.unsure_right ? <P><Text style={{ fontWeight: '700', color: tfg('#b45309') }}>{h.unsure_right} right, but you weren't sure.</Text> Lucky guesses are tomorrow's mistakes — look at them again.</P> : null}
            {h.unsure_wrong ? <P><Text style={{ fontWeight: '700', color: C.ink }}>{h.unsure_wrong} flagged as unsure and wrong.</Text> Good instinct — read up those topics.</P> : null}
            {h.right_to_wrong || h.wrong_to_right ? (
              <P>You changed <Text style={{ fontWeight: '700', color: C.bad }}>{h.right_to_wrong} right to wrong</Text> and <Text style={{ fontWeight: '700', color: C.good }}>{h.wrong_to_right} wrong to right</Text>.
                {h.right_to_wrong > h.wrong_to_right ? ' Your first answer is usually better — change it only when you find a real mistake.' : h.wrong_to_right ? ' Checking is paying off for you.' : ''}</P>
            ) : null}
            {h.unsure_right ? <Button title="See the lucky ones" kind="ghost" icon="flag-outline"
              onPress={() => { if (rv) setSub(Math.max(0, rv.findIndex((S: any) => S.rows.some((r: any) => r.ok && r.unsure)))); setLucky(true); setShow('review'); }} /> : null}
          </Card>
        );
      })()}
      {data.timing ? <TimeCard t={data.timing} notes={(sid: number, topic: string) => navigation.navigate('TopicNotes', { subjectId: sid, topic })} /> : null}
      {data.wrong ? (
        <Button title={`Practise the ${data.wrong} you missed`} kind="ghost" style={{ marginTop: 10 }}
          onPress={() => navigation.navigate('Practice', { source: `/study/papers/${id}/mistakes`, title: 'Paper mistakes' })} />
      ) : null}
      <Button title="Back to practice papers" kind="ghost" style={{ marginTop: 10 }} onPress={() => navigation.navigate('PaperHome')} />
    </Screen>
  );
}

/** The small "Key points" chip that opens a topic's notes. */
function KeyPoints({ onPress, topic }: { onPress: () => void; topic: string }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" accessibilityLabel={`Key points for ${topic}`} hitSlop={6}
      style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: C.soft, borderRadius: 999, paddingHorizontal: 9, paddingVertical: 4 }}>
      <Icon name="book-outline" size={13} color={C.brandDark} style={{ marginRight: 4 }} />
      <Text style={{ color: C.brandDark, fontWeight: '700', fontSize: 12 }}>Key points</Text>
    </Pressable>
  );
}

function TimeCard({ t, notes }: { t: any; notes?: (sid: number, topic: string) => void }) {
  const tone = (a: number) => (a > 1.5 * t.pace ? C.bad : a > t.pace ? tfg('#b45309') : C.good);
  return (
    <Card>
      <H2>Where your time went</H2>
      <P muted>JAMB gives you about {t.pace} seconds a question (180 in 2 hours). You averaged <Text style={{ fontWeight: '700', color: tone(t.average) }}>{t.average} s</Text>.</P>
      {t.subjects.map((s: any) => (
        <View key={s.subject_id} style={{ paddingVertical: 6 }}>
          <View style={{ flexDirection: 'row' }}>
            <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{s.name}</Text>
            <Text style={{ fontWeight: '700', color: tone(s.average) }}>{s.average} s</Text>
          </View>
          <Text style={{ color: C.muted, fontSize: 12 }}>{Math.round(s.seconds / 60)} min on {s.questions} questions{s.average > t.pace ? ' · slower than JAMB pace' : ''}</Text>
        </View>
      ))}
      {t.slow_topics.length ? (
        <View style={{ marginTop: 8 }}>
          <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 4 }}>Topics that slowed you down</Text>
          {t.slow_topics.map((x: any, k: number) => (
            <View key={k} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 5 }}>
              <Text style={{ flex: 1, color: C.ink, fontSize: 13 }}>• {x.topic} <Text style={{ color: C.muted }}>({x.subject})</Text> · {x.average} s a question · {x.right} of {x.questions} right</Text>
              {notes && x.subject_id ? <View style={{ marginLeft: 8 }}><KeyPoints onPress={() => notes(x.subject_id, x.topic)} topic={x.topic} /></View> : null}
            </View>
          ))}
          <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>Read the key points for the quick methods, then practise with short timed quizzes.</Text>
        </View>
      ) : null}
    </Card>
  );
}

/** One of "Your recent scores" again: the score, what was got wrong and why.
 *  Open while the score is on the list (an hour after the set). Options are
 *  shown by their text, not a letter: the set showed them in a shuffled order. */
export function RoundReviewScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const id = route.params.id;
  const { data, error, loading, reload } = useLoad(() => api.get<any>(`/study/round/${id}`), [id]);
  const [onlyWrong, setOnlyWrong] = useState(true);
  const doc = useRef<any>(null);
  const askWhy = async (qid: number) => {
    const put = (html: string) => doc.current?.run(`(function(){var b=document.querySelector('#rv${qid} .whyb');if(b){b.outerHTML=${JSON.stringify(html)};window.__typeset&&window.__typeset();}})()`);
    try {
      const r: any = await api.post('/study/explain', { qid });
      if (r.html) {
        (data.rows || []).forEach((x: any) => { if (x.id === qid) x.explain = r.html; });
        put(`<div class="extra"><b>Why:</b> ${formatSteps(r.html)}</div>`);
      } else put(`<p class="extra">${r.error === 'disputed' ? 'The marked answer to this question may be wrong — your teachers have been asked to check it.'
        : r.error === 'limit' ? "You've asked for a lot of explanations today — try again tomorrow, or ask your teacher."
        : r.error === 'novel' || r.error === 'needs_text' ? "This one depends on the set text, so it can't be explained automatically — ask your teacher."
        : "Couldn't get an explanation just now — try again later."}</p>`);
    } catch { put(`<p class="extra">Explanations need a connection — try again when you're online.</p>${whyButton(qid)}`); }
  };
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const all: any[] = data.rows || [];
  const nBad = all.filter((r) => !r.ok).length;
  const shown = onlyWrong && nBad ? all.filter((r) => !r.ok) : all;
  const rows = shown.map((r: any) => ({
    n: r.n,
    html: (r.variant_note ? `<p style="color:#6366f1;font-size:12px;font-weight:700;margin:0 0 4px">${r.variant_note}</p>` : '') + r.html
      + (r.theory ? `<p style="font-weight:700;color:${r.ok ? '#15803d' : '#b91c1c'}">${r.ok ? 'You marked it right.' : r.partly ? 'You marked it partly right.' : 'You marked it wrong.'}</p>`
        + (r.answer ? `<div class="extra"><b>Model answer:</b> ${r.answer}</div>` : '') : ''),
    image: r.image || null, passage: r.passage || null,
    state: (r.ok ? 'correct' : r.mine || r.theory ? 'wrong' : 'skipped') as any,
    options: r.theory ? [] : [
      ...(r.mine && !r.ok ? [{ label: '✗', html: r.mine_text, pick: true, right: false }] : []),
      { label: '✓', html: r.key_text, pick: r.ok, right: true },
    ],
    explanation: r.theory ? '' : r.explain,
    why: !r.theory && !r.explain && !r.variant_note && !r.novel ? r.id : undefined,
    notes: r.notes_topic && r.subject_id ? { sid: r.subject_id, topic: r.notes_topic, qid: r.id } : null,
  }));
  const chip = (label: string, on: boolean, press: () => void) => (
    <Pressable key={label} onPress={press} accessibilityRole="button" accessibilityState={{ selected: on }}
      style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
      <Text style={{ color: tfg(on ? '#fff' : C.brandDark), fontWeight: '700' }}>{label}</Text>
    </Pressable>
  );
  const col = data.pct >= 70 ? C.good : data.pct >= 50 ? '#b45309' : C.bad;
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ padding: 12, paddingBottom: 6, flexDirection: 'row', alignItems: 'center' }}>
        <Text style={{ fontSize: 30, fontWeight: '800', color: tfg(col), marginRight: 12 }}>{data.pct}%</Text>
        <View style={{ flex: 1 }}>
          <Text style={{ fontWeight: '700', color: C.ink }}>{data.correct} of {data.answered} right{data.answered < data.asked ? ` · ${data.asked - data.answered} skipped` : ''}</Text>
          <Text style={{ color: C.slate, fontSize: 12.5 }} numberOfLines={2}>{[data.label, data.topic, data.step].filter(Boolean).join(' · ')} · {String(data.at || '').replace('T', ' ')}</Text>
        </View>
      </View>
      {all.length ? (nBad ? (
        <View style={{ flexDirection: 'row', gap: 6, paddingHorizontal: 12, paddingBottom: 8 }}>
          {chip(`What I got wrong (${nBad})`, onlyWrong, () => setOnlyWrong(true))}
          {chip(`All ${all.length}`, !onlyWrong, () => setOnlyWrong(false))}
        </View>
      ) : <Text style={{ paddingHorizontal: 14, paddingBottom: 8, color: C.good, fontWeight: '700' }}>Every answer right 🎉</Text>)
        : <P muted style={{ paddingHorizontal: 14 }}>The questions of this set couldn't be found, but your score is saved.</P>}
      {all.length ? (
        <WebDoc ref={doc} key={String(onlyWrong)} base={baseUrl} body={reviewHtml(rows)}
          onMessage={(m: any) => { if (m?.type === 'why' && m.qid) askWhy(Number(m.qid));
            if (m?.type === 'notes' && m.sid && m.qid) navigation.navigate('TopicNotes', { subjectId: Number(m.sid), topic: String(m.topic || ''), q: Number(m.qid) }); }} />
      ) : null}
      {nBad && data.subject_id ? (
        <View style={{ padding: 10 }}>
          <Button title={`Practise ${data.topic || 'this subject'} again`} icon="refresh"
            onPress={() => navigation.navigate('Practice', { subjectId: data.subject_id, title: data.topic || data.subject, mode: 'practice',
              query: `mode=practice&pick=all&n=10${data.topic ? `&topic=${encodeURIComponent(data.topic)}` : ''}` })} />
        </View>
      ) : null}
    </View>
  );
}
