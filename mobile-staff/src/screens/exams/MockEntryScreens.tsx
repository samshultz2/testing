import React, { useEffect, useMemo, useState } from 'react';
import { Alert, Pressable, ScrollView, TextInput, View } from 'react-native';
import { act, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, s, Text } from '../../ui';
import { GradeChip } from './ExternalScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Entering and correcting mock results in the staff app: create / edit /
 * delete a mock, Mock JAMB scores (correct answers or scores out of 100),
 * Mock WAEC by subject, per student, by paste, and copying the mock into
 * the term results. */

const kindOf = (url: string) => (url.startsWith('/mock-waec') ? 'waec' : 'jamb');
const MOCK_NAME = { jamb: 'Mock JAMB', waec: 'Mock WAEC' };

/** WAEC grade from a score out of 100 (the website's scale). */
export function waecGrade(v: any) {
  const n = Number(v);
  if (String(v ?? '').trim() === '' || Number.isNaN(n)) return '';
  if (n >= 75) return 'A1'; if (n >= 70) return 'B2'; if (n >= 65) return 'B3'; if (n >= 60) return 'C4';
  if (n >= 55) return 'C5'; if (n >= 50) return 'C6'; if (n >= 45) return 'D7'; if (n >= 40) return 'E8';
  return 'F9';
}

const digits = (v: string, max = 3) => v.replace(/\D/g, '').slice(0, max);

function NumBox({ value, onChange, label, placeholder, bad, width, editable = true }:
  { value: any; onChange: (v: string) => void; label: string; placeholder?: string; bad?: boolean; width?: number; editable?: boolean }) {
  return (
    <TextInput value={String(value ?? '')} onChangeText={(v) => onChange(digits(v))} keyboardType="number-pad" placeholder={placeholder}
      placeholderTextColor={C.faint} accessibilityLabel={label} editable={editable}
      style={[s.inputWrap, { color: tfg(editable ? C.ink : C.faint), fontSize: 16, textAlign: 'center', width, minHeight: 44, paddingHorizontal: 8,
        borderColor: tbd(bad ? C.bad : C.line), backgroundColor: tbg(editable ? '#fff' : '#f8fafc') }]} />
  );
}

function StudentHead({ name, sub, onChange }: { name: string; sub?: string; onChange?: () => void }) {
  return (
    <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
      <Avatar name={name} size={40} />
      <View style={{ flex: 1, marginLeft: 10 }}>
        <Text style={{ fontWeight: '700', color: C.ink, fontSize: 16 }}>{name}</Text>
        {sub ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text> : null}
      </View>
      {onChange ? <Button title="Change" kind="ghost" onPress={onChange} /> : null}
    </View>
  );
}

const confirm = (title: string, text: string, yes: string, run: () => void) =>
  Alert.alert(title, text, [{ text: 'Cancel', style: 'cancel' }, { text: yes, style: 'destructive', onPress: run }]);

/** Create or edit a mock (JAMB or WAEC); delete from the edit view. */
export function MockExamFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/exam/create');
  const kind = kindOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const editing = d?.page === 'edit_exam';
  useEffect(() => {
    if (!d || f) return;
    if (editing) {
      const e = d.exam || {};
      setF({ name: e.name || '', exam_date: e.exam_date || '', end_date: e.end_date || '', description: e.description || '', is_completed: !!e.is_completed, results_released: !!e.results_released });
    } else {
      const sid = d.active_session_id || d.sessions?.find((x: any) => x)?.id || '';
      setF({ session_id: sid, exam_number: '', name: '', exam_date: new Date().toISOString().slice(0, 10), end_date: '', description: '' });
    }
  }, [d]); // eslint-disable-line
  const used: number[] = (f && d?.existing_exams?.[String(f.session_id)]) || [];
  const numbers = [1, 2, 3, 4, 5, 6].map((n) => ({ value: n, label: `Mock ${n}`, sub: used.includes(n) ? 'Already created' : undefined }));
  const set = (k: string, v: any) => setF((x: any) => ({ ...x, [k]: v }));
  const dateOk = (v: string) => /^\d{4}-\d{2}-\d{2}$/.test(v);
  const save = async () => {
    if (!editing && !f.exam_number) return notify('error', 'Pick the mock number.');
    if (!dateOk(f.exam_date)) return notify('error', 'Enter the date as YYYY-MM-DD.');
    if (f.end_date && !dateOk(f.end_date)) return notify('error', 'Enter the last paper date as YYYY-MM-DD.');
    if (!editing && used.includes(Number(f.exam_number))) return notify('error', `Mock ${f.exam_number} already exists for this session.`);
    const body: Record<string, any> = { ...f };
    if (kind === 'jamb') delete body.end_date;
    if (editing && !f.is_completed) delete body.is_completed;
    if (editing && kind === 'waec') { body.release_field = '1'; if (!f.results_released) delete body.results_released; } else delete body.results_released;
    setBusy(true);
    const r = await act(d.submit_url, body);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    if (editing) { notify('success', r.message || 'Saved.'); p.refresh(); return; }
    const target = r.redirect && /\/exam\/\d+/.test(r.redirect) ? r.redirect.replace(/\/(questions|edit)\/?$/, '') : '';
    if (target) navigation.replace(kind === 'jamb' ? 'MockJambExam' : 'MockWaecExam', { url: target });
    else navigation.replace('MockHub', { url: r.redirect || (kind === 'jamb' ? '/mock-jamb/' : '/mock-waec/') });
  };
  const remove = () => confirm(`Delete ${d.exam?.display_name}?`, 'This deletes the mock and every result entered for it. It cannot be undone.', 'Delete', async () => {
    setBusy(true);
    const r = await act(d.delete_url);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not deleted.');
    navigation.navigate('MockHub', { url: kind === 'jamb' ? '/mock-jamb/' : '/mock-waec/' });
  });
  return (
    <PageView p={p}>{() => (!f ? null : (
      <>
        <Head title={editing ? `Edit ${d.exam?.display_name}` : `New ${MOCK_NAME[kind]}`} sub={editing ? d.exam?.session_name : 'Practice exam before the real one'} />
        {banner}
        <View style={s.card}>
          {!editing ? (
            <>
              <Select label="Session" value={f.session_id} options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('session_id', v)} />
              <Select label="Which mock" value={f.exam_number} options={numbers} onChange={(v) => set('exam_number', v)} />
            </>
          ) : null}
          <Field label="Name (optional)" value={f.name} onChangeText={(v) => set('name', v)} placeholder={editing ? '' : 'e.g. First Mock — left blank, it is named for you'} />
          <Field label={kind === 'waec' ? 'First paper (YYYY-MM-DD)' : 'Exam date (YYYY-MM-DD)'} value={f.exam_date} keyboardType="numbers-and-punctuation"
            onChangeText={(v) => set('exam_date', v.replace(/[^\d-]/g, '').slice(0, 10))} placeholder="2026-11-10" />
          {kind === 'waec' ? (
            <Field label="Last paper (optional)" value={f.end_date} keyboardType="numbers-and-punctuation"
              onChangeText={(v) => set('end_date', v.replace(/[^\d-]/g, '').slice(0, 10))} placeholder="Same day if blank" />
          ) : null}
          <Field label="Notes (optional)" value={f.description} onChangeText={(v) => set('description', v)} multiline />
          {editing ? <Check label="Completed" sub="Marks the mock as done on the list" value={f.is_completed} onChange={(v) => set('is_completed', v)} /> : null}
          {editing && kind === 'waec' ? <Check label="Release results to students" sub="SSS3 students open their competence result in the student app with a result-checker card (one check per mock)" value={f.results_released} onChange={(v) => set('results_released', v)} /> : null}
        </View>
        <Button title={editing ? 'Save changes' : 'Create mock'} icon="save" busy={busy} onPress={save} style={{ marginBottom: 10 }} />
        {editing && d.delete_url ? <Button title="Delete this mock" icon="trash" kind="danger" onPress={remove} busy={busy} /> : null}
      </>
    ))}</PageView>
  );
}

/** Mock JAMB: enter or correct each student's four subjects. */
export function MockJambEntryScreen({ navigation, route }: any) {
  const p = useSite(String(route.params?.url || '').replace(/\/results\/add\/?(\?.*)?$/, '/results/bulk'));
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const [only, setOnly] = useState<'all' | 'todo' | 'done'>('all');
  const [mode, setMode] = useState<'score' | 'correct'>('score');
  const [cur, setCur] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [view, setView] = useState<'list' | 'grid'>(route.params?.student ? 'list' : 'grid');
  const pre = route.params?.student;
  const open = (x: any) => {
    const subs = [0, 1, 2, 3].map((i) => {
      const sb = (x.subjects || [])[i] || {};
      const name = sb.name === 'Use of English' ? d.compulsory_subject : sb.name || (i === 0 ? d.compulsory_subject : '');
      return { name: name || '', score: sb.score ?? '', correct: '' };
    });
    setCur({ ...x, subs, total: x.subjects?.length ? '' : (x.total_score ?? '') });
  };
  useEffect(() => {
    if (!d || cur || !pre) return;
    const x = (d.students || []).find((y: any) => String(y.id) === String(pre));
    if (x) open(x);
  }, [d]); // eslint-disable-line
  const all = d?.students || [];
  const done = all.filter((x: any) => x.entered).length;
  const shown = useMemo(() => all.filter((x: any) => (only === 'all' || (only === 'done' ? x.entered : !x.entered))
    && (!q.trim() || `${x.full_name} ${x.student_id}`.toLowerCase().includes(q.trim().toLowerCase()))), [d, q, only]); // eslint-disable-line
  const qc = (name: string) => d?.question_counts?.[name] || (name === d?.compulsory_subject ? 60 : 40);
  const scoreOf = (sb: any) => {
    // A blank "correct answers" box keeps the score already saved.
    if (mode === 'correct' && String(sb.correct).trim() !== '') return Math.round((Number(sb.correct) / qc(sb.name)) * 100);
    return String(sb.score).trim() === '' ? null : Number(sb.score);
  };
  const setSub = (i: number, patch: any) => setCur((c: any) => ({ ...c, subs: c.subs.map((sb: any, j: number) => (j === i ? { ...sb, ...patch } : sb)) }));
  const typed = cur ? cur.subs.some((sb: any) => scoreOf(sb) != null) : false;
  const total = cur ? cur.subs.reduce((a: number, sb: any) => a + (scoreOf(sb) || 0), 0) : 0;
  const save = async (next: boolean) => {
    const sid = cur.id;
    if (typed) {
      const names = cur.subs.map((sb: any) => sb.name).filter(Boolean);
      if (new Set(names).size !== names.length) return notify('error', 'A subject is listed twice.');
      for (const sb of cur.subs) {
        const v = scoreOf(sb);
        if (v != null && !sb.name) return notify('error', 'Pick the subject for each score.');
        if (mode === 'correct' && v != null && Number(sb.correct) > qc(sb.name)) return notify('error', `${sb.name} has only ${qc(sb.name)} questions.`);
        if (v != null && v > 100) return notify('error', 'Scores are out of 100.');
      }
    } else if (!(String(cur.total).trim() && Number(cur.total) <= (d.max_total || 400))) {
      return notify('error', `Enter the subject scores, or just the total (0–${d.max_total || 400}).`);
    }
    const f: Record<string, any> = {};
    if (typed) {
      cur.subs.forEach((sb: any, i: number) => {
        f[`subject${i + 1}_${sid}`] = sb.name || '';
        if (mode === 'correct' && String(sb.correct).trim() !== '') f[`subject${i + 1}_correct_${sid}`] = sb.name ? sb.correct : '';
        else f[`subject${i + 1}_score_${sid}`] = sb.name ? sb.score : '';
      });
    } else f[`score_${sid}`] = cur.total;
    setBusy(true);
    const r = await act(d.submit_url, f);
    setBusy(false);
    if (!r.ok || (r.problems || []).length) return notify('error', r.error || r.message || 'Not saved.');
    notify('success', `${cur.full_name}: saved.`);
    const rest = all.filter((x: any) => !x.entered && x.id !== sid);
    await p.refresh();
    if (next && rest.length) open(rest[0]); else setCur(null);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Enter Mock JAMB scores" sub={`${d.exam?.display_name} · ${done} of ${all.length} entered`} />
        {banner}
        {!cur ? <Seg value={view} onChange={setView} options={[{ value: 'grid', label: 'Whole grid' }, { value: 'list', label: 'One student' }]} /> : null}
        {!cur && view === 'grid' ? <JambGrid d={d} p={p} notify={notify} /> : null}
        {!cur && view === 'list' ? (
          <>
            <Search value={q} onChange={setQ} placeholder="Find a student" />
            <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All', count: all.length }, { value: 'todo', label: 'Not entered', count: all.length - done }, { value: 'done', label: 'Entered', count: done }]} />
            {shown.map((x: any) => (
              <Pressable key={x.id} onPress={() => open(x)} style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                <Avatar name={x.full_name} size={36} />
                <View style={{ flex: 1, marginLeft: 10 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{x.full_name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_id}{x.arm ? ` · ${x.arm}` : ''}</Text>
                </View>
                {x.entered ? <Text style={{ fontFamily: F.head, fontSize: 20, color: tfg(x.total_score >= 200 ? C.good : C.bad), marginRight: 4 }}>{x.total_score}</Text> : <Badge text="To do" tint="slate" />}
                <Icon name="chevron-forward" size={18} color={C.faint} style={{ marginLeft: 6 }} />
              </Pressable>
            ))}
            {!shown.length ? <Blank icon="people-outline" title="No students here" text={only === 'todo' ? 'Everyone has a score for this mock.' : 'No SSS3 students match.'} /> : null}
          </>
        ) : null}
        {cur ? (
          <>
            <StudentHead name={cur.full_name} sub={`${cur.student_id}${cur.entered ? ` · now ${cur.total_score}` : ' · not entered yet'}`} onChange={() => setCur(null)} />
            <Seg value={mode} onChange={setMode} options={[{ value: 'score', label: 'Score out of 100' }, { value: 'correct', label: 'Correct answers' }]} />
            {cur.subs.map((sb: any, i: number) => {
              const v = scoreOf(sb);
              const opts = (d.subjects || []).map((n: string) => ({ value: n, label: n, sub: n !== sb.name && cur.subs.some((o: any) => o.name === n) ? 'Already listed' : undefined }));
              if (sb.name && !opts.some((o: any) => o.value === sb.name)) opts.unshift({ value: sb.name, label: sb.name, sub: undefined });
              return (
                <View key={i} style={s.card}>
                  <Select label={i === 0 ? 'Subject 1 (compulsory)' : `Subject ${i + 1}`} value={sb.name} blank="— none —" options={opts} onChange={(x) => setSub(i, { name: x })} style={{ marginBottom: 8 }} />
                  <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
                    {mode === 'score' ? (
                      <NumBox value={sb.score} onChange={(x) => setSub(i, { score: x })} label={`${sb.name || 'Subject ' + (i + 1)} score`} placeholder="0–100" bad={v != null && v > 100} width={110} editable={!!sb.name} />
                    ) : (
                      <>
                        <NumBox value={sb.correct} onChange={(x) => setSub(i, { correct: x })} label={`${sb.name || 'Subject ' + (i + 1)} correct answers`} placeholder="Correct" bad={Number(sb.correct) > qc(sb.name)} width={110} editable={!!sb.name} />
                        <Text style={{ color: C.muted }}>of {qc(sb.name)}{String(sb.correct).trim() === '' && String(sb.score).trim() !== '' ? ` · keeps ${sb.score}` : ''}</Text>
                      </>
                    )}
                    <View style={{ flex: 1 }} />
                    {v != null ? <Text style={{ fontFamily: F.head, fontSize: 22, color: tfg(v >= 70 ? C.good : v >= 50 ? C.ink : C.bad) }}>{v}</Text> : null}
                  </View>
                </View>
              );
            })}
            {!typed ? (
              <View style={s.card}>
                <Text style={s.label}>Total only (out of {d.max_total || 400})</Text>
                <NumBox value={cur.total} onChange={(x) => setCur({ ...cur, total: x })} label="Total score" placeholder="Only if you don't have the subject scores" />
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>Keeps any subject breakdown already saved.</Text>
              </View>
            ) : null}
            <SaveBar text={typed ? `Total ${total}` : 'Mock JAMB score'} sub={mode === 'correct' ? 'Correct answers are turned into scores out of 100' : 'Saved for this student only'}>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Button title="Save" kind="soft" busy={busy} onPress={() => save(false)} />
                <Button title="Save & next" icon="arrow-forward" busy={busy} onPress={() => save(true)} />
              </View>
            </SaveBar>
          </>
        ) : null}
      </>
    )}</PageView>
  );
}

const JAMB_NAME_W = 132;
const JAMB_CELL_W = 104;
const JAMB_ROW_H = 64;
type JSub = { name: string; score: string; correct: string };

/** Mock JAMB grid: every SSS3 student on one sheet with their four subjects
 *  and a live total. Scores out of 100, or correct answers turned into
 *  scores the same way the website does. Enter moves down a student. */
function JambGrid({ d, p, notify }: { d: any; p: any; notify: (k: any, m: string) => void }) {
  const [mode, setMode] = useState<'score' | 'correct'>('score');
  const [rows, setRows] = useState<Record<string, JSub[]>>({});
  const [active, setActive] = useState('');
  const [pickFor, setPickFor] = useState<{ id: any; slot: number } | null>(null);
  const [q, setQ] = useState('');
  const [only, setOnly] = useState<'all' | 'todo' | 'done'>('all');
  const [busy, setBusy] = useState(false);
  useEffect(() => { setRows({}); setActive(''); }, [d]);
  const all: any[] = d?.students || [];
  const savedSubs = (x: any): JSub[] => [0, 1, 2, 3].map((i) => {
    const sb = (x.subjects || [])[i] || {};
    const name = sb.name === 'Use of English' ? d.compulsory_subject : sb.name || (i === 0 ? d.compulsory_subject : '');
    return { name: name || '', score: sb.score != null ? String(sb.score) : '', correct: '' };
  });
  const subsOf = (x: any) => rows[x.id] || savedSubs(x);
  const qc = (name: string) => d?.question_counts?.[name] || (name === d?.compulsory_subject ? 60 : 40);
  const scoreOf = (sb: JSub) => {
    if (mode === 'correct' && sb.correct.trim() !== '') return Math.round((Number(sb.correct) / qc(sb.name)) * 100);
    return sb.score.trim() === '' ? null : Number(sb.score);
  };
  const isDirty = (x: any) => {
    const r = rows[x.id]; if (!r) return false;
    const o = savedSubs(x);
    return r.some((sb, i) => sb.name !== o[i].name || sb.score !== o[i].score || sb.correct.trim() !== '');
  };
  const dirty = all.filter(isDirty);
  const setSub = (x: any, i: number, patch: Partial<JSub>) =>
    setRows((o) => ({ ...o, [x.id]: (o[x.id] || savedSubs(x)).map((sb, j) => (j === i ? { ...sb, ...patch } : sb)) }));
  const shown = all.filter((x) => (only === 'all' || (only === 'done' ? x.entered : !x.entered))
    && (!q.trim() || `${x.full_name} ${x.student_id}`.toLowerCase().includes(q.trim().toLowerCase())));
  const done = all.filter((x) => x.entered).length;
  const next = (x: any, i: number) => {
    const k = shown.findIndex((y) => y.id === x.id);
    const nx = shown.slice(k + 1).find((y) => subsOf(y)[i].name);
    setActive(nx ? `${nx.id}|${i}` : '');
  };
  const save = async () => {
    if (!dirty.length) return notify('info', 'Nothing has changed.');
    const f: Record<string, any> = {};
    for (const x of dirty) {
      const subs = subsOf(x);
      const names = subs.map((sb) => sb.name).filter(Boolean);
      if (new Set(names).size !== names.length) return notify('error', `${x.full_name}: a subject is listed twice.`);
      for (const sb of subs) {
        const v = scoreOf(sb);
        if (v != null && !sb.name) return notify('error', `${x.full_name}: pick the subject for each score.`);
        if (mode === 'correct' && sb.correct.trim() !== '' && Number(sb.correct) > qc(sb.name)) return notify('error', `${x.full_name}: ${sb.name} has only ${qc(sb.name)} questions.`);
        if (v != null && v > 100) return notify('error', `${x.full_name}: scores are out of 100.`);
      }
      if (!subs.some((sb) => scoreOf(sb) != null)) return notify('error', `${x.full_name}: enter at least one score.`);
      subs.forEach((sb, i) => {
        f[`subject${i + 1}_${x.id}`] = sb.name || '';
        if (mode === 'correct' && sb.correct.trim() !== '') f[`subject${i + 1}_correct_${x.id}`] = sb.name ? sb.correct : '';
        else f[`subject${i + 1}_score_${x.id}`] = sb.name ? sb.score : '';
      });
    }
    setBusy(true);
    const r = await act(d.submit_url, f);
    setBusy(false);
    if (!r.ok || (r.problems || []).length) return notify('error', r.error || r.message || 'Not saved.');
    notify('success', r.message || 'Saved.');
    p.refresh();
  };
  const cell = (x: any, i: number) => {
    const sb = subsOf(x)[i];
    const k = `${x.id}|${i}`;
    const v = scoreOf(sb);
    const field = mode === 'correct' ? 'correct' : 'score';
    const shownVal = mode === 'correct' ? sb.correct : sb.score;
    const bad = (v != null && v > 100) || (mode === 'correct' && sb.correct.trim() !== '' && Number(sb.correct) > qc(sb.name));
    return (
      <View>
        <Pressable onPress={() => setPickFor({ id: x.id, slot: i })} disabled={i === 0} hitSlop={4} accessibilityLabel={`${x.full_name} subject ${i + 1}: ${sb.name || 'none'}`}>
          <Text numberOfLines={1} style={{ fontSize: 11, fontWeight: '700', color: tfg(sb.name ? C.slate : C.brand), marginBottom: 3 }}>
            {sb.name ? shortSubj(sb.name) : '+ Subject'}{i > 0 ? ' ▾' : ''}
          </Text>
        </Pressable>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
          {active === k && sb.name ? (
            <TextInput autoFocus value={shownVal} onChangeText={(t) => setSub(x, i, { [field]: digits(t) } as any)} keyboardType="number-pad"
              returnKeyType="next" blurOnSubmit={false} onSubmitEditing={() => next(x, i)} onBlur={() => setActive((a) => (a === k ? '' : a))}
              accessibilityLabel={`${x.full_name} ${sb.name} ${mode === 'correct' ? 'correct answers' : 'score'}`} placeholder="–" placeholderTextColor={C.faint}
              style={[s.inputWrap, { width: 50, minHeight: 38, fontSize: 16, textAlign: 'center', paddingHorizontal: 4, color: C.ink, borderColor: tbd(bad ? C.bad : C.brand) }]} />
          ) : (
            <Pressable onPress={() => (sb.name ? setActive(k) : setPickFor({ id: x.id, slot: i }))}
              accessibilityLabel={`${x.full_name} ${sb.name || 'subject ' + (i + 1)} ${mode === 'correct' ? 'correct answers' : 'score'} ${shownVal || 'blank'}`}
              style={{ width: 50, height: 38, borderRadius: 10, borderWidth: 1, borderColor: tbd(bad ? C.bad : rows[x.id] ? C.brand : C.line),
                backgroundColor: tbg(sb.name ? '#fff' : '#f8fafc'), alignItems: 'center', justifyContent: 'center' }}>
              <Text style={{ fontSize: 16, fontWeight: '700', color: C.ink }}>{shownVal || (mode === 'correct' && sb.score ? '' : '–')}</Text>
            </Pressable>
          )}
          <Text style={{ fontSize: 11, color: C.muted }}>
            {mode === 'correct' ? (sb.correct.trim() !== '' ? `= ${v}` : sb.score ? `${sb.score}` : `/${qc(sb.name)}`) : ''}
          </Text>
        </View>
      </View>
    );
  };
  const pickRow = pickFor ? all.find((x) => x.id === pickFor.id) : null;
  return (
    <>
      <Seg value={mode} onChange={(v) => { setActive(''); setMode(v); }} options={[{ value: 'score', label: 'Score out of 100' }, { value: 'correct', label: 'Correct answers' }]} />
      <Search value={q} onChange={setQ} placeholder="Find a student" />
      <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All', count: all.length }, { value: 'todo', label: 'Not entered', count: all.length - done }, { value: 'done', label: 'Entered', count: done }]} />
      {shown.length ? (
        <View style={[s.card, { padding: 0, flexDirection: 'row', overflow: 'hidden' }]}>
          <View style={{ width: JAMB_NAME_W, borderRightWidth: 1, borderRightColor: C.line }}>
            <View style={{ height: 40, justifyContent: 'flex-end', paddingHorizontal: 10, paddingBottom: 6, borderBottomWidth: 1, borderBottomColor: C.line }}>
              <Text style={{ fontSize: 11, fontWeight: '800', color: C.muted }}>STUDENT</Text>
            </View>
            {shown.map((x, n) => (
              <View key={x.id} style={{ height: JAMB_ROW_H, justifyContent: 'center', paddingHorizontal: 10, borderBottomWidth: 1, borderBottomColor: tbd('#eef2f7'), backgroundColor: tbg(n % 2 ? '#fafbfd' : '#fff') }}>
                <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13 }} numberOfLines={2}>{x.full_name}</Text>
                <Text style={{ color: C.muted, fontSize: 11 }} numberOfLines={1}>{x.student_id}{x.arm ? ` · ${x.arm}` : ''}</Text>
              </View>
            ))}
          </View>
          <ScrollView horizontal keyboardShouldPersistTaps="handled">
            <View>
              <View style={{ flexDirection: 'row', height: 40, borderBottomWidth: 1, borderBottomColor: C.line }}>
                {['English', 'Subject 2', 'Subject 3', 'Subject 4'].map((h) => (
                  <View key={h} style={{ width: JAMB_CELL_W, paddingHorizontal: 8, justifyContent: 'flex-end', paddingBottom: 6 }}>
                    <Text style={{ fontSize: 12, fontWeight: '800', color: C.slate }}>{h}</Text>
                  </View>
                ))}
                <View style={{ width: 70, paddingHorizontal: 8, justifyContent: 'flex-end', paddingBottom: 6 }}>
                  <Text style={{ fontSize: 12, fontWeight: '800', color: C.slate }}>Total</Text>
                </View>
              </View>
              {shown.map((x, n) => {
                const subs = subsOf(x);
                const typed = subs.some((sb) => scoreOf(sb) != null);
                const tot = typed ? subs.reduce((a, sb) => a + (scoreOf(sb) || 0), 0) : x.total_score;
                return (
                  <View key={x.id} style={{ flexDirection: 'row', height: JAMB_ROW_H, borderBottomWidth: 1, borderBottomColor: tbd('#eef2f7'), backgroundColor: tbg(n % 2 ? '#fafbfd' : '#fff') }}>
                    {[0, 1, 2, 3].map((i) => <View key={i} style={{ width: JAMB_CELL_W, paddingHorizontal: 8, justifyContent: 'center' }}>{cell(x, i)}</View>)}
                    <View style={{ width: 70, paddingHorizontal: 8, justifyContent: 'center' }}>
                      <Text style={{ fontFamily: F.head, fontSize: 19, color: tfg(tot == null ? C.faint : tot >= 200 ? C.good : C.bad) }}>{tot ?? '–'}</Text>
                    </View>
                  </View>
                );
              })}
            </View>
          </ScrollView>
        </View>
      ) : <Blank icon="people-outline" title="No students here" text={only === 'todo' ? 'Everyone has a score for this mock.' : 'No SSS3 students match.'} />}
      <SaveBar text={`${dirty.length} student${dirty.length === 1 ? '' : 's'} changed`}
        sub={mode === 'correct' ? 'Correct answers are turned into scores out of 100 · Enter goes to the next student' : 'Tap a box to type · Enter goes to the next student · tap a subject name to change it'}>
        <Button title="Save all" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
      <Sheet open={!!pickFor} title={pickRow ? `${pickRow.full_name} · subject ${(pickFor?.slot || 0) + 1}` : 'Subject'} onClose={() => setPickFor(null)}>
        {pickRow && pickFor ? (
          <>
            {subsOf(pickRow)[pickFor.slot].name ? (
              <Pressable onPress={() => { setSub(pickRow, pickFor.slot, { name: '', score: '', correct: '' }); setPickFor(null); }} style={{ paddingVertical: 12 }}>
                <Text style={{ color: C.bad, fontWeight: '700' }}>Remove this subject</Text>
              </Pressable>
            ) : null}
            {(d.subjects || []).filter((n: string) => n !== d.compulsory_subject).map((n: string) => {
              const taken = subsOf(pickRow).some((sb, j) => j !== pickFor.slot && sb.name === n);
              const on = subsOf(pickRow)[pickFor.slot].name === n;
              return (
                <Pressable key={n} disabled={taken} onPress={() => { setSub(pickRow, pickFor.slot, { name: n }); setPickFor(null); setActive(`${pickRow.id}|${pickFor.slot}`); }}
                  style={{ paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: tbd('#eef2f7'), flexDirection: 'row', alignItems: 'center' }}>
                  <Text style={{ flex: 1, color: tfg(taken ? C.faint : on ? C.brand : C.ink), fontWeight: on ? '800' : '500' }}>{n}</Text>
                  {taken ? <Text style={{ color: C.faint, fontSize: 12 }}>Already listed</Text> : null}
                </Pressable>
              );
            })}
          </>
        ) : null}
      </Sheet>
    </>
  );
}

/** Mock WAEC grid entry: every student against the chosen subjects (like the website), or one subject at a time. */
const SHORT: Record<string, string> = { 'English Language': 'English', Mathematics: 'Maths', 'Civic Education': 'Civic', 'Further Mathematics': 'F. Maths',
  'Computer Studies': 'Computer', 'Agricultural Science': 'Agric', 'Christian Religious Studies': 'CRS', 'Islamic Religious Studies': 'IRS',
  'Literature in English': 'Literature', 'Technical Drawing': 'Tech. Dr.', 'Data Processing': 'Data Proc.', 'Food and Nutrition': 'Food & Nut.' };
const shortSubj = (n: string) => SHORT[n] || (n.length > 11 ? n.slice(0, 10).trim() + '.' : n);
const ROW_H = 58;
const NAME_W = 132;
const CELL_W = 92;

export function MockWaecGridScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [mode, setMode] = useState<'grid' | 'one'>(route.params?.subject ? 'one' : 'grid');
  const [subject, setSubject] = useState<string>(route.params?.subject || '');
  // Edited cells only, keyed "studentId|subject"; everything else reads from the saved results.
  const [vals, setVals] = useState<Record<string, { score: string; absent: boolean }>>({});
  const [active, setActive] = useState('');
  const [q, setQ] = useState('');
  const [busy, setBusy] = useState(false);
  const [pick, setPick] = useState<string[] | null>(null);
  const cols: string[] = useMemo(() => (d?.subjects || []).map((x: any) => x.name), [d]);
  const subjects: string[] = useMemo(() => (subject && !cols.includes(subject) ? [...cols, subject] : cols), [cols, subject]);
  useEffect(() => { if (d && !subject && cols.length) setSubject(cols[0]); }, [d]); // eslint-disable-line
  useEffect(() => { setVals({}); setActive(''); }, [d]);
  const saved = (id: any, sj: string) => {
    const c = d?.cells?.[String(id)]?.[sj];
    return { score: c && c.score != null ? String(c.score) : '', absent: !!c?.absent };
  };
  const get = (id: any, sj: string) => vals[`${id}|${sj}`] || saved(id, sj);
  const put = (id: any, sj: string, v: { score: string; absent: boolean }) => setVals((o) => ({ ...o, [`${id}|${sj}`]: v }));
  const changes = Object.entries(vals).filter(([k, v]) => {
    const [id, sj] = k.split('|'); const o = saved(id, sj);
    return v.absent !== o.absent || (!v.absent && v.score !== o.score);
  });
  const cleared = changes.filter(([, v]) => !v.absent && v.score === '').length;
  const students: any[] = d?.students || [];
  const shown = students.filter((x: any) => !q.trim() || `${x.name} ${x.student_id}`.toLowerCase().includes(q.trim().toLowerCase()));
  const filledIn = (sj: string) => students.filter((x: any) => { const v = get(x.id, sj); return v.absent || v.score !== ''; }).length;
  const slug = (n: string) => (d?.subjects || []).find((x: any) => x.name === n)?.slug || n.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
  const save = async () => {
    if (!changes.length) return notify('info', 'Nothing has changed.');
    if (changes.some(([, v]) => !v.absent && Number(v.score) > 100)) return notify('error', 'Scores are out of 100.');
    const used = new Set<string>(cols);
    const f: Record<string, any> = { action: 'save' };
    changes.forEach(([k, v]) => {
      const [id, sj] = k.split('|'); used.add(sj);
      if (v.absent) f[`absent_${id}_${slug(sj)}`] = 'on'; else if (v.score !== '') f[`score_${id}_${slug(sj)}`] = v.score;
    });
    f.col = [...used];
    setBusy(true);
    const r = await act(d.submit_url, f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    notify(cleared ? 'warn' : 'success', `${r.message || 'Saved.'}${cleared ? ' Cleared boxes were left as they were — remove a subject from the student\'s page.' : ''}`);
    p.refresh();
  };
  // Enter moves down to the next student in the same subject, like the website grid.
  const next = (id: any, sj: string) => {
    const i = shown.findIndex((x: any) => x.id === id);
    const nx = shown[i + 1];
    setActive(nx ? `${nx.id}|${sj}` : '');
  };
  const cell = (x: any, sj: string, wide?: boolean) => {
    const k = `${x.id}|${sj}`; const v = get(x.id, sj);
    const g = v.absent ? 'ABS' : waecGrade(v.score);
    const bad = !v.absent && Number(v.score) > 100;
    const dirty = !!vals[k] && (vals[k].absent !== saved(x.id, sj).absent || (!vals[k].absent && vals[k].score !== saved(x.id, sj).score));
    return (
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
        {active === k && !v.absent ? (
          <TextInput autoFocus value={v.score} onChangeText={(t) => put(x.id, sj, { score: digits(t), absent: false })} keyboardType="number-pad"
            returnKeyType="next" blurOnSubmit={false} onSubmitEditing={() => next(x.id, sj)} onBlur={() => setActive((a) => (a === k ? '' : a))}
            accessibilityLabel={`${x.name} ${sj} score`} placeholder="–" placeholderTextColor={C.faint}
            style={[s.inputWrap, { width: wide ? 64 : 46, minHeight: 40, fontSize: 16, textAlign: 'center', paddingHorizontal: 4, color: C.ink, borderColor: tbd(bad ? C.bad : C.brand) }]} />
        ) : (
          <Pressable onPress={() => !v.absent && setActive(k)} accessibilityLabel={`${x.name} ${sj} score ${v.absent ? 'absent' : v.score || 'blank'}`}
            style={{ width: wide ? 64 : 46, height: 40, borderRadius: 10, borderWidth: 1, borderColor: tbd(bad ? C.bad : dirty ? C.brand : C.line),
              backgroundColor: tbg(v.absent ? '#f8fafc' : dirty ? '#eef2ff' : '#fff'), alignItems: 'center', justifyContent: 'center' }}>
            <Text style={{ fontSize: 16, fontWeight: '700', color: tfg(v.absent ? C.faint : C.ink) }}>{v.absent ? '' : v.score || '–'}</Text>
          </Pressable>
        )}
        <View style={{ alignItems: 'center', gap: 3 }}>
          {g && !v.absent ? <Text style={{ fontSize: 11, fontWeight: '800', color: C.slate }}>{g}</Text> : null}
          <Pressable onPress={() => { put(x.id, sj, { score: v.absent ? '' : v.score, absent: !v.absent }); if (active === k) setActive(''); }} hitSlop={4}
            accessibilityRole="checkbox" accessibilityLabel={`${x.name} absent for ${sj}`} accessibilityState={{ checked: v.absent }}
            style={{ paddingHorizontal: 6, height: g && !v.absent ? 20 : 30, borderRadius: 7, justifyContent: 'center', backgroundColor: tbg(v.absent ? '#fee2e2' : '#f1f5f9') }}>
            <Text style={{ fontWeight: '800', fontSize: 10.5, color: tfg(v.absent ? C.bad : C.muted) }}>AB</Text>
          </Pressable>
        </View>
      </View>
    );
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Enter results" sub={`${d.exam?.display_name} · ${students.length} students · ${cols.length} subjects`}
          right={<ActionMenu items={[{ icon: 'albums-outline', label: 'Choose subjects', onPress: () => setPick(cols) }]} />} />
        {banner}
        <Seg value={mode} onChange={(v) => { setActive(''); setMode(v); }} options={[{ value: 'grid', label: 'Whole grid' }, { value: 'one', label: 'One subject' }]} />
        {mode === 'one' ? (
          <Select label="Subject" value={subject} options={[...subjects, ...(d.all_subjects || []).filter((n: string) => !subjects.includes(n))].map((n: string) => ({
            value: n, label: n, sub: subjects.includes(n) ? `${filledIn(n)} of ${students.length} entered` : 'Not entered yet' }))}
            onChange={(v) => { setActive(''); setSubject(v); }} />
        ) : null}
        <Search value={q} onChange={setQ} placeholder="Find a student" />
        {mode === 'grid' && students.length ? (
          <View style={[s.card, { padding: 0, flexDirection: 'row', overflow: 'hidden' }]}>
            <View style={{ width: NAME_W, borderRightWidth: 1, borderRightColor: C.line }}>
              <View style={{ height: 46, justifyContent: 'flex-end', paddingHorizontal: 10, paddingBottom: 6, borderBottomWidth: 1, borderBottomColor: C.line }}>
                <Text style={{ fontSize: 11, fontWeight: '800', color: C.muted }}>STUDENT</Text>
              </View>
              {shown.map((x: any, i: number) => (
                <View key={x.id} style={{ height: ROW_H, justifyContent: 'center', paddingHorizontal: 10, borderBottomWidth: 1, borderBottomColor: tbd('#eef2f7'), backgroundColor: tbg(i % 2 ? '#fafbfd' : '#fff') }}>
                  <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13 }} numberOfLines={2}>{x.name}</Text>
                  {x.student_id ? <Text style={{ color: C.muted, fontSize: 11 }} numberOfLines={1}>{x.student_id}</Text> : null}
                </View>
              ))}
            </View>
            <ScrollView horizontal keyboardShouldPersistTaps="handled" showsHorizontalScrollIndicator>
              <View>
                <View style={{ flexDirection: 'row', height: 46, borderBottomWidth: 1, borderBottomColor: C.line }}>
                  {cols.map((sj) => (
                    <Pressable key={sj} onPress={() => { setSubject(sj); setMode('one'); }} accessibilityLabel={`${sj}: enter one subject`}
                      style={{ width: CELL_W, paddingHorizontal: 8, justifyContent: 'flex-end', paddingBottom: 6 }}>
                      <Text style={{ fontSize: 12, fontWeight: '800', color: C.slate }} numberOfLines={1}>{shortSubj(sj)}</Text>
                      <Text style={{ fontSize: 10.5, color: C.muted }}>{filledIn(sj)}/{students.length}</Text>
                    </Pressable>
                  ))}
                </View>
                {shown.map((x: any, i: number) => (
                  <View key={x.id} style={{ flexDirection: 'row', height: ROW_H, borderBottomWidth: 1, borderBottomColor: tbd('#eef2f7'), backgroundColor: tbg(i % 2 ? '#fafbfd' : '#fff') }}>
                    {cols.map((sj) => <View key={sj} style={{ width: CELL_W, paddingHorizontal: 8, justifyContent: 'center' }}>{cell(x, sj)}</View>)}
                  </View>
                ))}
              </View>
            </ScrollView>
          </View>
        ) : null}
        {mode === 'grid' && students.length && !shown.length ? <Text style={{ color: C.muted, textAlign: 'center' }}>No student matches.</Text> : null}
        {mode === 'one' && subject ? shown.map((x: any) => (
          <View key={x.id} style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }]}>
            <View style={{ flex: 1 }}>
              <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{x.name}</Text>
              <Text style={{ color: C.muted, fontSize: 12 }}>{x.student_id}{x.stream ? ` · ${x.stream}` : ''}</Text>
            </View>
            {cell(x, subject, true)}
          </View>
        )) : null}
        {!students.length ? <Blank icon="people-outline" title="No SSS3 students" text="Set up the SSS3 class for the active term to enter results." /> : null}
        <SaveBar text={`${changes.length} change${changes.length === 1 ? '' : 's'}`} sub="Tap a box to type · Enter goes to the next student · blank boxes stay as they are · AB = absent">
          <Button title="Save all" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
        </SaveBar>
        <Sheet open={!!pick} title="Subjects in the grid" onClose={() => setPick(null)}>
          <View style={{ flexDirection: 'row', gap: 16, marginBottom: 4 }}>
            <Pressable onPress={() => setPick([...(d.all_subjects || [])])}><Text style={{ color: C.brand, fontWeight: '700' }}>Select all</Text></Pressable>
            <Pressable onPress={() => setPick([])}><Text style={{ color: C.brand, fontWeight: '700' }}>Clear</Text></Pressable>
          </View>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginVertical: 6 }}>
            {(d.all_subjects || []).map((n: string) => {
              const on = (pick || []).includes(n);
              return (
                <Pressable key={n} accessibilityRole="checkbox" accessibilityState={{ checked: on }} onPress={() => setPick(on ? (pick || []).filter((x) => x !== n) : [...(pick || []), n])}
                  style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, borderWidth: 1, borderColor: tbd(on ? C.brand : C.line), backgroundColor: tbg(on ? C.brand : '#fff') }}>
                  <Text style={{ fontSize: 13, color: tfg(on ? '#fff' : C.slate), fontWeight: on ? '700' : '400' }}>{n}</Text>
                </Pressable>
              );
            })}
          </View>
          <Button title="Show subjects" disabled={!(pick || []).length} onPress={() => {
            if (changes.length) notify('warn', 'Unsaved scores were dropped.');
            const base = String(route.params?.url || '').split('?')[0];
            p.goUrl(withQuery(base, { col: pick })); setPick(null);
          }} style={{ marginTop: 10 }} />
        </Sheet>
      </>
    )}</PageView>
  );
}

/** Mock WAEC: one student's subjects — correct, add, remove. */
export function MockWaecStudentEntryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [rows, setRows] = useState<Record<number, { score: string; grade: string; absent: boolean }>>({});
  const [adds, setAdds] = useState<{ subject: string; score: string; absent: boolean }[]>([]);
  const [busy, setBusy] = useState(false);
  const examId = d?.exam?.id;
  useEffect(() => {
    if (!d) return;
    const r: Record<number, any> = {};
    (d.results || []).forEach((x: any) => { r[x.id] = { score: x.score == null ? '' : String(x.score), grade: x.grade || '', absent: !!x.is_absent }; });
    setRows(r);
    if (!(d.results || []).length && !adds.length) setAdds((d.default_subjects || ['English Language', 'Mathematics']).map((n: string) => ({ subject: n, score: '', absent: false })));
  }, [d]); // eslint-disable-line
  const dirty = (d?.results || []).filter((x: any) => {
    const v = rows[x.id]; if (!v) return false;
    return v.absent !== !!x.is_absent || (!v.absent && (v.score !== (x.score == null ? '' : String(x.score)) || v.grade !== (x.grade || '')));
  });
  const newRows = adds.filter((a) => a.subject && (a.absent || a.score !== ''));
  const taken = new Set([...(d?.results || []).map((x: any) => x.subject), ...adds.map((a) => a.subject)]);
  const save = async () => {
    if (!dirty.length && !newRows.length) return notify('info', 'Nothing has changed.');
    if ([...Object.values(rows), ...adds].some((v: any) => Number(v.score) > 100)) return notify('error', 'Scores are out of 100.');
    setBusy(true);
    const msgs: string[] = [];
    if (dirty.length) {
      const f: Record<string, any> = {};
      (d.results || []).forEach((x: any) => {
        const v = rows[x.id];
        if (v.absent) f[`absent_${x.id}`] = 'on';
        f[`score_${x.id}`] = v.absent ? '' : v.score;
        f[`grade_${x.id}`] = v.absent ? '' : v.grade;
      });
      const r = await act(d.submit_url, f);
      if (!r.ok) { setBusy(false); return notify('error', r.error || 'Not saved.'); }
      msgs.push(r.message || 'Saved.');
    }
    if (newRows.length) {
      const r = await act(`/mock-waec/exam/${examId}/results/add`, {
        student_id: d.student.id, 'subject[]': newRows.map((a) => a.subject), 'score[]': newRows.map((a) => (a.absent ? '' : a.score)),
        'grade[]': newRows.map(() => ''), 'absent[]': newRows.filter((a) => a.absent).map((a) => a.subject),
      });
      if (!r.ok) { setBusy(false); return notify('error', r.error || 'New subjects not saved.'); }
      msgs.push(`${newRows.length} subject${newRows.length === 1 ? '' : 's'} added.`);
      setAdds([]);
    }
    setBusy(false);
    notify('success', msgs.join(' '));
    p.refresh();
  };
  const remove = (x: any) => confirm(`Remove ${x.subject}?`, `${d.student.name}'s ${x.subject} result will be deleted.`, 'Remove', async () => {
    const r = await act(d.submit_url, { delete_id: x.id });
    if (!r.ok) return notify('error', r.error || 'Not removed.');
    notify('success', r.message || `${x.subject} removed.`); p.refresh();
  });
  return (
    <PageView p={p}>{() => {
      const sm = d.summary || {};
      return (
        <>
          <Head title={d.student?.name} sub={`${d.student?.student_id} · ${d.exam?.display_name}`}
            right={<ActionMenu items={[{ icon: 'person-outline', label: 'Mock WAEC progress', onPress: () => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${d.student.id}` }) }]} />} />
          {banner}
          {(d.results || []).length ? (
            <Tiles hero items={[{ label: 'Credits', value: sm.credits ?? 0, sub: `${sm.distinctions ?? 0} distinctions` }, { label: 'Average', value: sm.average_score ?? '–' },
              { label: '5 incl. Eng & Maths', value: sm.has_5_incl_core ? 'Yes' : 'No', tone: sm.has_5_incl_core ? 'good' : 'bad', sub: sm.missing_core?.length ? `no ${sm.missing_core.join(', ')}` : undefined }]} />
          ) : <Banner tone="info" text="No results yet for this mock. Fill in the subjects below and save." />}
          {(d.results || []).map((x: any) => {
            const v = rows[x.id] || { score: '', grade: '', absent: false };
            const auto = waecGrade(v.score);
            return (
              <View key={x.id} style={s.card}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{x.subject}</Text>
                  <Pressable onPress={() => remove(x)} hitSlop={8} accessibilityLabel={`Remove ${x.subject}`}><Icon name="trash-outline" size={19} color={C.bad} /></Pressable>
                </View>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 8, gap: 8 }}>
                  <NumBox value={v.absent ? '' : v.score} onChange={(t) => setRows({ ...rows, [x.id]: { ...v, score: t, grade: waecGrade(t) } })} label={`${x.subject} score`}
                    placeholder={v.absent ? 'ABS' : '0–100'} width={84} editable={!v.absent} bad={Number(v.score) > 100} />
                  <Select style={{ flex: 1, marginBottom: 0 }} value={v.absent ? '' : v.grade || auto} options={(d.grades || []).map((g: string) => ({ value: g, label: g, sub: g === auto ? 'From the score' : undefined }))}
                    onChange={(g) => setRows({ ...rows, [x.id]: { ...v, grade: g } })} placeholder={v.absent ? 'Absent' : 'Grade'} />
                  <Pressable onPress={() => setRows({ ...rows, [x.id]: { ...v, absent: !v.absent } })} accessibilityLabel={`${x.subject} absent`} accessibilityState={{ checked: v.absent }}
                    style={{ paddingHorizontal: 9, height: 44, borderRadius: 10, justifyContent: 'center', backgroundColor: tbg(v.absent ? '#fee2e2' : '#f1f5f9') }}>
                    <Text style={{ fontWeight: '800', fontSize: 12, color: tfg(v.absent ? C.bad : C.muted) }}>ABS</Text>
                  </Pressable>
                </View>
              </View>
            );
          })}
          {adds.map((a, i) => (
            <View key={`n${i}`} style={[s.card, { borderColor: C.brand, borderWidth: 1 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Select style={{ flex: 1 }} label="New subject" value={a.subject} options={[...new Set([...(d.available || []), ...(d.all_subjects || [])])]
                  .filter((n: any) => n === a.subject || !taken.has(n)).map((n: any) => ({ value: n, label: n }))}
                  onChange={(v) => setAdds(adds.map((b, j) => (j === i ? { ...b, subject: v } : b)))} />
                <Pressable onPress={() => setAdds(adds.filter((_, j) => j !== i))} hitSlop={8} style={{ marginLeft: 8 }} accessibilityLabel="Drop this row"><Icon name="close" size={20} color={C.muted} /></Pressable>
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <NumBox value={a.absent ? '' : a.score} onChange={(t) => setAdds(adds.map((b, j) => (j === i ? { ...b, score: t } : b)))} label={`${a.subject || 'New subject'} score`}
                  placeholder={a.absent ? 'ABS' : '0–100'} width={84} editable={!a.absent} bad={Number(a.score) > 100} />
                {!a.absent && a.score !== '' ? <GradeChip g={waecGrade(a.score)} /> : null}
                <View style={{ flex: 1 }} />
                <Check label="Absent" value={a.absent} onChange={(v) => setAdds(adds.map((b, j) => (j === i ? { ...b, absent: v } : b)))} />
              </View>
            </View>
          ))}
          <Button title="Add a subject" icon="add" kind="ghost" onPress={() => setAdds([...adds, { subject: '', score: '', absent: false }])} style={{ marginBottom: 12 }} />
          <SaveBar text={`${dirty.length + newRows.length} change${dirty.length + newRows.length === 1 ? '' : 's'}`} sub="Grades follow the score unless you pick one">
            <Button title="Save" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
          </SaveBar>
        </>
      );
    }}</PageView>
  );
}

/** Mock WAEC: everyone's results on one list, to correct or remove. */
export function MockWaecEntryHubScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [q, setQ] = useState('');
  const [only, setOnly] = useState<'all' | 'todo' | 'done'>('all');
  return (
    <PageView p={p}>{() => {
      const doneIds = new Set((d.done || []).map((x: any) => x.id));
      const list = [...(d.students || []).map((x: any) => ({ id: x.id, name: x.full_name || x.name, sid: x.student_id || x.sid, stream: x.stream, done: false })),
        ...(d.done || []).map((x: any) => ({ ...x, done: true }))].filter((x: any) => (only === 'all' || (only === 'done') === doneIds.has(x.id))
        && (!q.trim() || `${x.name} ${x.sid}`.toLowerCase().includes(q.trim().toLowerCase())))
        .sort((a: any, b: any) => String(a.name).localeCompare(String(b.name)));
      const total = (d.students || []).length + (d.done || []).length;
      return (
        <>
          <Head title="Enter by student" sub={`${d.exam?.display_name} · ${(d.done || []).length} of ${total} have results`} />
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All', count: total }, { value: 'todo', label: 'No results', count: (d.students || []).length }, { value: 'done', label: 'Entered', count: (d.done || []).length }]} />
          {list.map((x: any) => (
            <Pressable key={x.id} onPress={() => navigation.navigate('MockWaecStudentEntry', { url: `/mock-waec/exam/${d.exam.id}/student/${x.id}/edit` })}
              style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
              <Avatar name={x.name} size={36} />
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{x.name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.sid}{x.stream ? ` · ${x.stream}` : ''}</Text>
              </View>
              {x.done ? <Badge text="Entered" tint="green" /> : <Badge text="To do" tint="slate" />}
              <Icon name="chevron-forward" size={18} color={C.faint} style={{ marginLeft: 6 }} />
            </Pressable>
          ))}
          {!list.length ? <Blank icon="people-outline" title="No students here" /> : null}
        </>
      );
    }}</PageView>
  );
}

/** Mock WAEC: paste a sheet of results, check the preview, then import. */
export function MockWaecPasteScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [text, setText] = useState('');
  const [preview, setPreview] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const check = async () => {
    if (!text.trim()) return notify('error', 'Paste the results first.');
    setBusy(true);
    const r = await act(d.submit_url, { action: 'preview', data: text });
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Could not read that.');
    const pv = (r as any).mock_waec_json?.preview || (r as any).preview;
    setPreview(pv || { rows: [], ok: 0, errors: 0 });
  };
  const confirmIt = async () => {
    setBusy(true);
    const r = await act(d.submit_url, { action: 'confirm', data: text });
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not imported.');
    notify('success', r.message || 'Imported.');
    setText(''); setPreview(null);
  };
  const ST: Record<string, any> = { ok: 'green', warning: 'amber', error: 'rose' };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Paste results" sub={d.exam?.display_name} />
        {banner}
        <Banner tone="info" text="One line per student and subject: name or admission number, subject, score — e.g. “DEMO004, Mathematics, 67”. Copy straight from a spreadsheet." />
        <View style={s.card}>
          <TextInput value={text} onChangeText={(v) => { setText(v); setPreview(null); }} multiline placeholder={'DEMO004, Mathematics, 67\nBello Fatima, English Language, 72'}
            placeholderTextColor={C.faint} accessibilityLabel="Pasted results" textAlignVertical="top"
            style={[s.inputWrap, { minHeight: 160, color: C.ink, fontSize: 14, fontFamily: undefined, paddingTop: 10 }]} />
        </View>
        {!preview ? <Button title="Check" icon="eye" busy={busy} onPress={check} /> : (
          <>
            <Tiles hero items={[{ label: 'Ready', value: preview.ok ?? 0, tone: 'good' }, { label: 'Problems', value: preview.errors ?? 0, tone: preview.errors ? 'bad' : undefined }, { label: 'Lines', value: preview.rows?.length ?? 0 }]} />
            {(preview.rows || []).map((r: any, i: number) => (
              <View key={i} style={[s.card, { paddingVertical: 10 }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{r.student || r.student_name || r.raw || `Line ${i + 1}`}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{[r.subject, r.score != null ? `${r.score}` : '', r.grade].filter(Boolean).join(' · ')}</Text>
                  </View>
                  <Badge text={r.status === 'ok' ? 'Ready' : r.status === 'warning' ? 'Check' : 'Skip'} tint={ST[r.status] || 'slate'} />
                </View>
                {r.message ? <Text style={{ color: tfg(r.status === 'error' ? C.bad : C.muted), fontSize: 12.5, marginTop: 4 }}>{r.message}</Text> : null}
              </View>
            ))}
            <SaveBar text={`${preview.ok ?? 0} result${preview.ok === 1 ? '' : 's'} to import`} sub={preview.errors ? 'Lines with problems are skipped' : 'Existing results are replaced'}>
              <Button title="Import" icon="cloud-upload" busy={busy} onPress={confirmIt} style={{ minHeight: 46 }} />
            </SaveBar>
          </>
        )}
      </>
    )}</PageView>
  );
}

/** Mock WAEC → term results (CBT + Theory), previewed before it is applied. */
export function MockToTermScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [show, setShow] = useState('new');
  const [replace, setReplace] = useState(false);
  const [busy, setBusy] = useState(false);
  const LABEL: Record<string, string> = { new: 'Will be added', replace: 'Already has a score', no_class: 'Not in a class', no_subject: 'Subject not taken' };
  const apply = () => confirm('Copy into term results?', replace ? 'Scores already in the term results will be replaced.' : 'Only empty CBT / Theory scores will be filled.', 'Copy', async () => {
    setBusy(true);
    const r = await act(d.submit_url, { term_id: d.term_id, ...(replace ? { replace: 1 } : {}) });
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not copied.');
    notify('success', r.message || 'Copied.'); p.refresh();
  });
  return (
    <PageView p={p}>{() => {
      const c = d.counts || {};
      const rows = (d.rows || []).filter((r: any) => r.status === show);
      return (
        <>
          <Head title="Copy to term results" sub={`${d.exam?.display_name} → CBT + Theory`} />
          {banner}
          <Select label="Term" value={d.term_id} options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.name }))} onChange={(v) => p.go({ term_id: v })} />
          <Banner tone="info" text="Each mock score (out of 100) is scaled to the subject's CBT + Theory total and split between them. Nothing changes until you copy." />
          {!d.can_results ? <Banner tone="warn" text="You need permission to edit term results to copy these." /> : null}
          <Seg value={show} onChange={setShow} options={['new', 'replace', 'no_class', 'no_subject'].map((k) => ({ value: k, label: LABEL[k], count: c[k] || 0 }))} />
          {rows.slice(0, 200).map((r: any, i: number) => (
            <View key={i} style={[s.card, { paddingVertical: 10 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{r.student}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.class} · {r.subject}</Text>
                </View>
                <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{r.mock}</Text>
              </View>
              {(r.columns || []).length ? (
                <View style={{ flexDirection: 'row', gap: 8, marginTop: 6 }}>
                  {r.columns.map((col: any) => (
                    <View key={col.label} style={{ flex: 1, backgroundColor: tbg('#f8fafc'), borderRadius: 8, padding: 6, alignItems: 'center' }}>
                      <Text style={{ fontSize: 11, color: C.muted }}>{col.label} /{col.max}</Text>
                      <Text style={{ fontWeight: '800', color: C.ink }}>{col.new}{col.old != null ? <Text style={{ color: C.faint, fontWeight: '400' }}>  was {col.old}</Text> : null}</Text>
                    </View>
                  ))}
                </View>
              ) : null}
            </View>
          ))}
          {rows.length > 200 ? <Text style={{ color: C.muted, textAlign: 'center', marginBottom: 10 }}>Showing 200 of {rows.length}.</Text> : null}
          {!rows.length ? <Blank icon="checkmark-circle-outline" title="Nothing in this group" /> : null}
          {d.can_results && (c.new || c.replace) ? (
            <SaveBar text={`${(c.new || 0) + (replace ? c.replace || 0 : 0)} scores to copy`} sub={d.terms?.find((t: any) => t.id === d.term_id)?.name}>
              <View style={{ alignItems: 'flex-end' }}>
                {c.replace ? <Check label="Replace existing" value={replace} onChange={setReplace} /> : null}
                <Button title="Copy" icon="copy" busy={busy} onPress={apply} />
              </View>
            </SaveBar>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
