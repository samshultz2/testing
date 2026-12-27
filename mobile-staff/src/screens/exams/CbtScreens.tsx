import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { afterTouch } from '../../touch';
import MathList, { canDrawMaths, figure } from '../../components/MathList';
import { hasWebView } from '../../webview';
import { confirm } from '../../confirm';
import * as DocumentPicker from 'expo-document-picker';
import * as Clipboard from 'expo-clipboard';
import { act, actJson, download, downloadPost, upload, useSite, withQuery } from '../../site';
import { api, getBaseUrl } from '../../api';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero, StatStrip, LetterTile, ResultCard } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, s, Text, TINT } from '../../ui';
import { Cols, HBars, Panel } from '../results/charts';
import { DateParts } from '../students/common';
import { tbg, tfg, tbd } from '../../theme';

/* CBT (online tests): the exams students sit on the exam portal — set them
 * up, write or import questions, publish, watch them live, mark and review
 * scripts, analyse items, and manage students' portal passwords. */

const B = '/cbt';
const STATE: Record<string, [string, any]> = {
  live: ['Open now', 'green'], today: ['Today', 'amber'], scheduled: ['Scheduled', 'sky'], closed: ['Closed', 'slate'], draft: ['Draft', 'rose'],
};
const SUP: Record<string, string> = { 0: '⁰', 1: '¹', 2: '²', 3: '³', 4: '⁴', 5: '⁵', 6: '⁶', 7: '⁷', 8: '⁸', 9: '⁹', '+': '⁺', '-': '⁻', n: 'ⁿ', x: 'ˣ' };
const SUB: Record<string, string> = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
const SYM: Record<string, string> = { times: '×', div: '÷', pm: '±', le: '≤', leq: '≤', ge: '≥', geq: '≥', neq: '≠', ne: '≠', approx: '≈', cdot: '·', pi: 'π',
  theta: 'θ', alpha: 'α', beta: 'β', gamma: 'γ', delta: 'δ', Delta: 'Δ', lambda: 'λ', mu: 'μ', sigma: 'σ', Sigma: 'Σ', omega: 'ω', Omega: 'Ω', infty: '∞',
  circ: '°', degree: '°', rightarrow: '→', to: '→', leftarrow: '←', therefore: '∴', angle: '∠', sqrt: '√', ldots: '…', cdots: '⋯', percent: '%',
  cup: '∪', cap: '∩', in: '∈', notin: '∉', subset: '⊂', subseteq: '⊆', supset: '⊃', emptyset: '∅', varnothing: '∅', phi: 'φ', varepsilon: 'ε', epsilon: 'ε',
  rho: 'ρ', tau: 'τ', eta: 'η', propto: '∝', Rightarrow: '⇒', iff: '⇔', equiv: '≡', perp: '⊥', parallel: '∥', triangle: '△', prime: '′', neg: '¬', land: '∧', lor: '∨' };
const mapAll = (s: string, m: Record<string, string>) => [...s].every((c) => m[c]) ? [...s].map((c) => m[c]).join('') : null;
/** Question text as plain readable text: the maths markup (\( \), \frac,
 *  \sqrt, powers…) becomes ordinary symbols, e.g. \frac{x^2-9}{x-3} → (x²-9)/(x-3). */
export function plain(t?: string | null) {
  let s = (t || '').replace(/\[img:[^\]]*\]/g, '[picture]').replace(/\[br\]/g, '\n')
    .replace(/\n?\[(ul|ol)(-plain)?\]([\s\S]*?)\[\/\1\]\n?/g, (_m, tag, pl, body) => '\n' + body.split('[*]').slice(1)
      .map((x: string, i: number) => `${pl ? '' : tag === 'ol' ? `${i + 1}. ` : '• '}${x.trim()}`).join('\n') + '\n')
    .replace(/<[^>]+>/g, '').replace(/\[\/?[bui]\]/g, '').replace(/\\\(|\\\)|\\\[|\\\]|\$\$?/g, '');
  for (let i = 0; i < 4; i++) {
    s = s.replace(/\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}/g, (_, a, b) => `${/^\w+$/.test(a) ? a : `(${a})`}/${/^\w+$/.test(b) ? b : `(${b})`}`)
      .replace(/\\sqrt\s*\[([^\]]*)\]\s*\{([^{}]*)\}/g, (_, n, x) => `${mapAll(n, SUP) || n}√(${x})`)
      .replace(/\\sqrt\s*\{([^{}]*)\}/g, (_, x) => (/^\w+$/.test(x) ? `√${x}` : `√(${x})`))
      .replace(/\^\s*\{([^{}]*)\}/g, (_, x) => mapAll(x, SUP) || `^(${x})`)
      .replace(/_\s*\{([^{}]*)\}/g, (_, x) => mapAll(x, SUB) || `_(${x})`)
      .replace(/\\(?:text|mathrm|mathbf|operatorname)\s*\{([^{}]*)\}/g, '$1');
  }
  return s.replace(/\^\s*\\circ/g, '°').replace(/\^([0-9n+-])/g, (_, c) => SUP[c]).replace(/_([0-9])/g, (_, c) => SUB[c])
    .replace(/\\left|\\right/g, '').replace(/\\\{/g, '\u0001').replace(/\\\}/g, '\u0002').replace(/\\([A-Za-z]+)/g, (m, w) => SYM[w] ?? w).replace(/\\[,;: !]/g, ' ').replace(/\\%/g, '%')
    .replace(/[{}]/g, '').replace(/\u0001/g, '{').replace(/\u0002/g, '}').replace(/[ \t]+/g, ' ').trim();
}

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

/** All tests this term. */
export function CbtDashboardScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [show, setShow] = useState('all');
  const [q, setQ] = useState('');
  const [pin, setPin] = useState<string | null>(null);
  const exams = useMemo(() => (d?.exams || []).filter((e: any) => (show === 'all' || e.state === show || (show === 'live' && e.state === 'today'))
    && (!q.trim() || `${e.title} ${e.subject} ${e.class_name}`.toLowerCase().includes(q.trim().toLowerCase()))), [d, show, q]);
  const savePin = async () => {
    const r = await act(B + '/settings', { supervisor_pin: pin });
    if (r.ok) { notify('success', r.message); setPin(null); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Online tests (CBT)" sub="Tests students sit on the exam portal"
          right={<ActionMenu items={[
            { icon: 'add-circle-outline', label: 'New test', onPress: () => navigation.navigate('CbtExamForm', { url: B + '/exams/add' }) },
            { icon: 'key-outline', label: 'Student passwords', onPress: () => navigation.navigate('CbtPasswords', { url: B + '/passwords' }) },
            { icon: 'pulse-outline', label: 'Student activity', onPress: () => navigation.navigate('CbtActivity', { url: B + '/activity' }) },
            { icon: 'download-outline', label: 'All results (Excel)', onPress: () => download(withQuery(d.urls.export_all, { term_id: d.term_id }), 'CBT results') },
            { heading: 'Questions' },
            { icon: 'library-outline', label: 'Question bank', onPress: () => navigation.navigate('CbtBank', { url: B + '/bank' }) },
            { icon: 'git-branch-outline', label: 'Syllabus topics', onPress: () => navigation.navigate('CbtSyllabus', { url: B + '/syllabus' }) },
            { icon: 'analytics-outline', label: 'Topic mastery', onPress: () => navigation.navigate('CbtSubjectTopics', { url: B + '/subject-topics' }) },
            { heading: 'Settings' },
            { icon: 'lock-closed-outline', label: 'Supervisor PIN', onPress: async () => { try { const x: any = await api.site(B + '/settings'); setPin(x.supervisor_pin || ''); } catch (e: any) { notify('error', e.message); } } },
            { icon: 'desktop-outline', label: 'Exam lab setup', onPress: () => navigation.navigate('CbtLabSetup', { url: B + '/lab-setup' }) },
          ]} />} />
        {banner}
        <Select label="Term" value={d.show_all ? 'all' : d.term_id} options={[...(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name })), { value: 'all', label: 'All terms' }]} onChange={(v) => p.go({ term_id: v })} />
        <KeyHero kicker="Open today" value={d.today_count} sub={d.today_count === 1 ? 'test running' : 'tests running'}
          chips={[[d.total, 'tests'], [d.published, 'published'], [d.attempts, 'scripts in']]} />
        <Search value={q} onChange={setQ} placeholder="Find a test" />
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }} contentContainerStyle={{ gap: 6 }}>
          {[['all', 'All'], ['live', 'Open / today'], ['scheduled', 'Scheduled'], ['draft', 'Drafts'], ['closed', 'Closed']].map(([k, l]) => (
            <Pressable key={k} onPress={() => setShow(k)} style={{ paddingHorizontal: 13, paddingVertical: 7, borderRadius: 99, backgroundColor: show === k ? C.ink : C.card, borderWidth: 1, borderColor: show === k ? C.ink : C.line }}>
              <Text style={{ color: (show === k ? C.bg : C.slate), fontWeight: '600' }}>{l}</Text>
            </Pressable>
          ))}
        </ScrollView>
        {exams.map((e: any) => (
          <Pressable key={e.id} onPress={() => navigation.navigate('CbtExam', { url: e.detail_url })} style={({ pressed }) => [s.card, pressed && { opacity: 0.7 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
              <View style={{ marginRight: 12 }}><LetterTile text={e.subject || e.title} size={44} /></View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 16 }} numberOfLines={2}>{e.title}</Text>
                <Text style={{ color: C.muted, fontSize: 13, marginTop: 2 }}>{e.subject} · {e.class_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }}>{e.exam_date}{e.opens ? ` · ${e.opens}–${e.closes}` : ''}{e.strict ? ' · strict' : ''}</Text>
              </View>
              <Badge text={STATE[e.state]?.[0] || e.state} tint={STATE[e.state]?.[1] || 'slate'} />
            </View>
            <StatStrip items={[[e.question_count ?? 0, 'questions'], [`${e.duration}m`, 'time'], [e.done ?? 0, 'done'],
              e.live ? [e.live, 'writing now', '#16a34a'] : e.avg != null ? [`${e.avg}%`, 'average'] : null]} />
          </Pressable>
        ))}
        {!exams.length ? (
          <Blank icon="desktop-outline" title={d.exams?.length ? 'No tests match' : 'No tests this term'} text="Create a test, add questions, then publish it for students.">
            <Button title="New test" icon="add" onPress={() => navigation.navigate('CbtExamForm', { url: B + '/exams/add' })} style={{ marginTop: 12 }} />
          </Blank>
        ) : null}
        <Sheet open={pin !== null} title="Supervisor PIN" onClose={() => setPin(null)}>
          <Text style={{ color: C.muted, marginBottom: 10 }}>Invigilators type this on a student's screen to unlock a test paused by strict mode.</Text>
          <Field label="PIN" value={pin || ''} onChangeText={setPin} keyboardType="number-pad" />
          <Button title="Save" icon="checkmark" onPress={savePin} />
        </Sheet>
      </>
    )}</PageView>
  );
}

function Mini({ icon, text, color }: { icon: any; text: string; color?: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
      <Icon name={icon} size={14} color={tfg(color || C.muted)} style={{ marginRight: 4 }} />
      <Text style={{ fontSize: 12.5, color: tfg(color || C.muted) }}>{text}</Text>
    </View>
  );
}

/** New test, or edit one. */
export function CbtExamFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/exams/add');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d || f) return;
    const today = new Date();
    const iso = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`;
    setF(d.exam ? { ...d.exam, max_score: d.exam.max_score ?? '' } : { title: '', subject_id: '', class_id: '', arm_id: '', term_id: d.active_term_id, exam_date: iso,
      start_time: '', end_time: '', duration_minutes: 30, max_score: '', access_password: '', instructions: '', shuffle: true, strict_mode: true, violation_limit: 3 });
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const save = async () => {
    if (!f.title.trim()) return notify('error', 'Give the test a title.');
    if (!String(f.access_password).trim()) return notify('error', 'Set an access password: students type it to start.');
    setBusy(true);
    const r = await act(d.submit_url, { ...f, shuffle: f.shuffle ? '1' : '', strict_mode: f.strict_mode ? '1' : '' });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    if (d.mode === 'add' && r.redirect) navigation.replace('CbtExam', { url: r.redirect }); else navigation.goBack();
  };
  return (
    <PageView p={p} footer={() => f ? (
      <SaveBar text={d.mode === 'add' ? 'New test' : 'Edit test'} sub="Students see it once published">
        <Button title={d.mode === 'add' ? 'Create test' : 'Save'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => f ? (
      <>
        <Head title={d.mode === 'add' ? 'New test' : 'Edit test'} sub="Details, timing and exam-room rules" />
        {banner}
        <View style={s.card}>
          <Field label="Title" value={f.title} onChangeText={(v) => set('title', v)} placeholder="e.g. Mid-term Chemistry test" />
          <Select label="Subject" value={f.subject_id} blank="—" options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('subject_id', v)} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Class" value={f.class_id} blank="—" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('class_id', v)} />
            <Select style={{ flex: 1 }} label="Arm" value={f.arm_id} blank="All arms" options={(d.arms || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('arm_id', v)} />
          </View>
          <Select label="Term" value={f.term_id} blank="—" options={(d.terms || []).map((x: any) => ({ value: x.id, label: x.full_name }))} onChange={(v) => set('term_id', v)} />
        </View>
        <View style={s.card}>
          <DateParts label="Date" value={f.exam_date} onChange={(v) => set('exam_date', v)} fromYear={new Date().getFullYear() - 1} toYear={new Date().getFullYear() + 1} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1 }}><Field label="Opens (optional)" value={f.start_time} onChangeText={(v) => set('start_time', v)} placeholder="08:00" /></View>
            <View style={{ flex: 1 }}><Field label="Closes (optional)" value={f.end_time} onChangeText={(v) => set('end_time', v)} placeholder="15:00" /></View>
          </View>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1 }}><Field label="Duration (minutes)" value={String(f.duration_minutes)} onChangeText={(v) => set('duration_minutes', v.replace(/\D/g, ''))} keyboardType="number-pad" /></View>
            <View style={{ flex: 1 }}><Field label="Score out of (optional)" value={String(f.max_score)} onChangeText={(v) => set('max_score', v.replace(/[^\d.]/g, ''))} keyboardType="decimal-pad" placeholder="Total marks" /></View>
          </View>
        </View>
        <View style={s.card}>
          <Field label="Access password" value={f.access_password} onChangeText={(v) => set('access_password', v)} placeholder="Students type this to start" autoCapitalize="none" />
          <Field label="Instructions" value={f.instructions} onChangeText={(v) => set('instructions', v)} multiline placeholder="Shown before the test starts" />
          <Check label="Shuffle questions and options" value={!!f.shuffle} onChange={(v) => set('shuffle', v)} />
          <Check label="Strict mode" sub="Full screen; leaving the test is logged and pauses it" value={!!f.strict_mode} onChange={(v) => set('strict_mode', v)} />
          {f.strict_mode ? <Field label="Pause after this many violations (0 = never)" value={String(f.violation_limit)} onChangeText={(v) => set('violation_limit', v.replace(/\D/g, ''))} keyboardType="number-pad" /> : null}
        </View>
      </>
    ) : null}</PageView>
  );
}

const EMPTY_Q = { question_text: '', option_a: '', option_b: '', option_c: '', option_d: '', correct_option: '', marks: '1', topic: '', subtopic: '' };

/** A test: details, questions and actions. */
export function CbtExamScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [qf, setQf] = useState<any>(null);
  const [sel, setSel] = useState<number[] | null>(null);
  const [paper, setPaper] = useState(false);
  const [busy, setBusy] = useState(false);
  const e = d?.e;
  const run = async (url: string, fields: any = {}, after?: () => void) => {
    const r = await act(url, fields);
    if (r.ok) { notify('success', r.message); after ? after() : p.refresh(); } else notify('error', r.error);
    return r;
  };
  const saveQ = async () => {
    if (!qf.question_text.trim() || !qf.correct_option) return notify('error', 'Write the question and tick the correct option.');
    if (!qf.option_a.trim() || !qf.option_b.trim()) return notify('error', 'Give at least options A and B.');
    setBusy(true);
    const r = await act(qf.id ? `${B}/questions/${qf.id}/edit` : `${B}/exams/${e.id}/questions/add`, qf);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    notify('success', r.message); setQf(qf.id ? null : { ...EMPTY_Q, topic: qf.topic, subtopic: qf.subtopic, marks: qf.marks }); p.refresh();
  };
  const importFile = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'text/csv', '*/*'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    const x = await upload(`${B}/exams/${e.id}/import-file`, { uri: a.uri, name: a.name, mimeType: a.mimeType, file: a.file });
    if (x.ok) { notify('success', x.message); p.refresh(); } else notify('error', x.error);
  };
  // The website's maths editor when this build has it, else the simple form.
  const write = (last?: any) => hasWebView()
    ? navigation.navigate('CbtQuestionEditor', { examId: e.id, topic: last?.topic || '', subtopic: last?.subtopic || '', marks: last?.marks || '' })
    : setQf({ ...EMPTY_Q, ...(last ? { topic: last.topic || '', subtopic: last.subtopic || '', marks: last.marks || '1' } : {}) });
  const open = (q: any) => hasWebView()
    ? navigation.navigate('CbtQuestionEditor', { questionId: q.id })
    : setQf({ id: q.id, question_text: q.question_text || '', option_a: q.option_a || '', option_b: q.option_b || '', option_c: q.option_c || '',
      option_d: q.option_d || '', correct_option: q.correct_option || '', marks: String(q.marks ?? 1), topic: q.topic || '', subtopic: q.subtopic || '' });
  const del = async () => { if (await confirm('Delete this test?', 'Its questions and every student\'s script are deleted too.', 'Delete')) run(`${B}/exams/${e.id}/delete`, {}, () => navigation.goBack()); };
  return (
    <PageView p={p} footer={() => sel ? (
      <SaveBar text={`${sel.length} selected`} sub="Tick questions to delete">
        <Button title="Cancel" kind="ghost" onPress={() => setSel(null)} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Delete" icon="trash" kind="danger" disabled={!sel.length} onPress={async () => { if (await confirm(`Delete ${sel.length} question${sel.length === 1 ? '' : 's'}?`, 'Scripts already submitted keep their marks.', 'Delete')) run(`${B}/exams/${e.id}/questions/delete`, { ids: sel.join(',') }, () => { setSel(null); p.refresh(); }); }} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const qs = d.questions || [];
      const marks = qs.reduce((n: number, q: any) => n + (Number(q.marks) || 0), 0);
      return (
        <>
          <Head title={e.title} sub={`${e.subject_name || ''} · ${e.school_class_name || ''} · ${e.exam_date}`}
            right={<ActionMenu items={[
              { icon: 'create-outline', label: 'Edit details', onPress: () => navigation.navigate('CbtExamForm', { url: `${B}/exams/${e.id}/edit` }) },
              { icon: 'document-text-outline', label: 'Download question paper', onPress: () => setPaper(true) },
              { heading: 'Add questions' },
              { icon: 'add-circle-outline', label: 'Write a question', onPress: () => write() },
              { icon: 'cloud-upload-outline', label: 'Import from Excel / CSV', onPress: importFile },
              { icon: 'grid-outline', label: 'Get the import template', onPress: () => download(`${B}/exams/${e.id}/import-template`, 'Question template') },
              { icon: 'library-outline', label: 'Pick from the question bank', onPress: () => navigation.navigate('CbtBankPick', { url: `${B}/exams/${e.id}/import-bank` }) },
              e.subject_id && { icon: 'shuffle-outline', label: 'Fill from the Mock JAMB bank', onPress: () => navigation.navigate('CbtFillFromJamb', { url: `${B}/exams/${e.id}/fill-from-jamb` }) },
              qs.length && { icon: 'checkbox-outline', label: 'Select questions to delete', onPress: () => setSel([]) },
              { heading: 'More' },
              { icon: 'trash-outline', label: 'Delete test', danger: true, onPress: del },
            ]} />} />
          {banner}
          <KeyHero kicker={e.is_published ? 'Published · students can see it' : 'Draft · students cannot see it yet'}
            value={`${qs.length} question${qs.length === 1 ? '' : 's'}`} sub={`${marks} mark${marks === 1 ? '' : 's'}`}>
            <Text style={{ color: 'rgba(255,255,255,0.72)', fontSize: 13, marginTop: 8 }}>{e.duration_minutes} min{e.start_time ? ` · ${e.start_time}–${e.end_time || ''}` : ''}{e.strict_mode ? ' · strict' : ''}{e.shuffle ? ' · shuffled' : ''}</Text>
            <View style={{ flexDirection: 'row', gap: 8, marginTop: 14 }}>
              <Pressable onPress={() => run(`${B}/exams/${e.id}/publish`)} accessibilityRole="button"
                style={({ pressed }) => [{ flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingVertical: 10, borderRadius: 14, backgroundColor: e.is_published ? 'rgba(255,255,255,0.12)' : '#22c55e' }, pressed && { opacity: 0.8 }]}>
                <Icon name={e.is_published ? 'eye-off-outline' : 'rocket-outline'} size={17} color="#fff" />
                <Text style={{ color: '#fff', fontFamily: F.bold, marginLeft: 6 }}>{e.is_published ? 'Unpublish' : 'Publish'}</Text>
              </Pressable>
              <Pressable onPress={() => navigation.navigate('CbtMonitor', { url: `${B}/exams/${e.id}/monitor`, id: e.id })} accessibilityRole="button" style={({ pressed }) => [{ flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingVertical: 10, borderRadius: 14, backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)' }, pressed && { opacity: 0.8 }]}>
                <Icon name="pulse" size={17} color="#fff" /><Text style={{ color: '#fff', fontFamily: F.bold, marginLeft: 6 }}>Monitor</Text>
              </Pressable>
              <Pressable onPress={() => navigation.navigate('CbtResults', { url: `${B}/exams/${e.id}/results` })} accessibilityRole="button" style={({ pressed }) => [{ flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingVertical: 10, borderRadius: 14, backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)' }, pressed && { opacity: 0.8 }]}>
                <Icon name="stats-chart" size={17} color="#fff" /><Text style={{ color: '#fff', fontFamily: F.bold, marginLeft: 6 }}>Results</Text>
              </Pressable>
            </View>
          </KeyHero>
          {e.instructions ? <Banner tone="info" text={e.instructions} /> : null}
          {canDrawMaths() && qs.length ? (
            <MathList select={!!sel} onTap={(id) => { const q = qs.find((x: any) => x.id === id); if (!q) return; if (sel) setSel(sel.includes(id) ? sel.filter((x) => x !== id) : [...sel, id]); else open(q); }}
              items={qs.map((q: any, i: number) => ({
                id: q.id, num: `${i + 1}.`, html: q.html ?? q.question_text ?? '', picked: !!sel?.includes(q.id),
                image: q.image_url ? (q.image_url.startsWith('http') ? q.image_url : getBaseUrl() + q.image_url) : null,
                options: ['a', 'b', 'c', 'd'].filter((L) => q['option_' + L]).map((L) => ({ L: L.toUpperCase(), html: q[`option_${L}_html`] ?? q['option_' + L], ok: q.correct_option === L.toUpperCase() })),
                meta: [`${q.marks} mark${Number(q.marks) === 1 ? '' : 's'}`, q.topic, q.subtopic].filter(Boolean).join(' · '),
              }))} />
          ) : qs.map((q: any, i: number) => {
            const on = sel?.includes(q.id);
            return (
              <Pressable key={q.id} onPress={() => sel ? setSel(on ? sel.filter((x) => x !== q.id) : [...sel, q.id]) : open(q)}
                style={({ pressed }) => [s.card, on && { borderWidth: 2, borderColor: C.brand }, pressed && { opacity: 0.75 }]}>
                <View style={{ flexDirection: 'row' }}>
                  {sel ? <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 8 }} /> : null}
                  <View style={{ width: 28, height: 28, borderRadius: 10, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                    <Text style={{ fontFamily: F.bold, color: C.brand, fontSize: 13 }}>{i + 1}</Text>
                  </View>
                  <Text style={{ flex: 1, color: C.ink, fontSize: 15, lineHeight: 21 }}>{plain(q.question_text)}</Text>
                </View>
                {q.image_url ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>Has a figure</Text> : null}
                <View style={{ marginTop: 8 }}>
                  {['a', 'b', 'c', 'd'].filter((L) => q['option_' + L]).map((L) => {
                    const ok = q.correct_option === L.toUpperCase();
                    return (
                      <View key={L} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 3 }}>
                        <View style={{ width: 22, height: 22, borderRadius: 11, alignItems: 'center', justifyContent: 'center', marginRight: 8, backgroundColor: tbg(ok ? C.good : '#f1f5f9') }}>
                          <Text style={{ fontSize: 12, fontWeight: '800', color: tfg(ok ? '#fff' : C.slate) }}>{L.toUpperCase()}</Text>
                        </View>
                        <Text style={{ flex: 1, color: tfg(ok ? C.good : C.slate), fontWeight: ok ? '700' : '400' }}>{plain(q['option_' + L])}</Text>
                      </View>
                    );
                  })}
                </View>
                <View style={{ flexDirection: 'row', marginTop: 6, gap: 10 }}>
                  <Mini icon="ribbon-outline" text={`${q.marks} mark${Number(q.marks) === 1 ? '' : 's'}`} />
                  {q.topic ? <Mini icon="pricetag-outline" text={q.topic} /> : null}
                </View>
              </Pressable>
            );
          })}
          {!qs.length ? (
            <Blank icon="help-circle-outline" title="No questions yet" text="Write questions here, import them from Excel, or pick them from the question bank.">
              <Button title="Write a question" icon="add" onPress={() => write()} style={{ marginTop: 12 }} />
            </Blank>
          ) : <Button title="Add a question" icon="add" kind="soft" onPress={() => write(qs[qs.length - 1])} style={{ marginBottom: 16 }} />}

          <Sheet open={!!qf} title={qf?.id ? 'Edit question' : 'New question'} onClose={() => setQf(null)}>
            {qf ? (
              <>
                <Field label="Question" value={qf.question_text} onChangeText={(v) => setQf({ ...qf, question_text: v })} multiline />
                {['a', 'b', 'c', 'd'].map((L) => {
                  const ok = qf.correct_option === L.toUpperCase();
                  return (
                    <View key={L} style={{ flexDirection: 'row', alignItems: 'flex-end' }}>
                      <View style={{ flex: 1 }}><Field label={`Option ${L.toUpperCase()}`} value={qf['option_' + L]} onChangeText={(v) => setQf({ ...qf, ['option_' + L]: v })} /></View>
                      <Pressable onPress={() => setQf({ ...qf, correct_option: L.toUpperCase() })} accessibilityLabel={`${L.toUpperCase()} is correct`}
                        style={{ marginLeft: 8, marginBottom: 14, width: 44, height: 44, borderRadius: 12, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(ok ? C.good : '#f1f5f9') }}>
                        <Icon name="checkmark" size={22} color={tfg(ok ? '#fff' : C.faint)} />
                      </Pressable>
                    </View>
                  );
                })}
                <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>Tap ✓ next to the correct option.{qf.id ? ' Changing the answer or marks re-marks scripts already submitted.' : ''}</Text>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <View style={{ flex: 1 }}><Field label="Marks" value={qf.marks} onChangeText={(v) => setQf({ ...qf, marks: v.replace(/[^\d.]/g, '') })} keyboardType="decimal-pad" /></View>
                  <View style={{ flex: 2 }}>{d.topic_tree?.length ? null : <Field label="Topic (optional)" value={qf.topic} onChangeText={(v) => setQf({ ...qf, topic: v })} />}</View>
                </View>
                {d.topic_tree?.length ? (() => {
                  const tree: any[] = d.topic_tree;
                  const t = tree.find((x) => x.title === qf.topic);
                  const topics = tree.map((x) => ({ value: x.title, label: x.title + (x.exam_body && x.exam_body !== 'Both' ? ` (${x.exam_body})` : '') }));
                  if (qf.topic && !t) topics.unshift({ value: qf.topic, label: qf.topic });
                  const subs = (t?.subtopics || []).map((x: any) => ({ value: x.title, label: x.title }));
                  if (qf.subtopic && !subs.some((x: any) => x.value === qf.subtopic)) subs.unshift({ value: qf.subtopic, label: qf.subtopic });
                  return (
                    <>
                      <Select label="Topic" value={qf.topic} blank="— Select topic —" options={topics} onChange={(v) => setQf({ ...qf, topic: v, subtopic: '' })} />
                      <Select label="Sub-topic" value={qf.subtopic} blank={subs.length ? '— None —' : 'No sub-topics for this topic'} options={subs} onChange={(v) => setQf({ ...qf, subtopic: v })} />
                    </>
                  );
                })() : <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>No syllabus topics for this subject yet. Add them on the website (CBT → Syllabus) to pick topics and sub-topics here.</Text>}
                {!hasWebView() ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>Install the newest app to get the formula editor and the student view.</Text> : null}
                <Button title={qf.id ? 'Save question' : 'Add question'} icon="checkmark" busy={busy} onPress={saveQ} />
                {qf.id ? <Button title="Remove question" icon="trash-outline" kind="danger" style={{ marginTop: 10 }}
                  onPress={() => run(`${B}/questions/${qf.id}/delete`, {}, () => { setQf(null); p.refresh(); })} /> : null}
              </>
            ) : null}
          </Sheet>

          <PaperSheet open={paper} onClose={() => setPaper(false)} id={e.id} />
        </>
      );
    }}</PageView>
  );
}

function PaperSheet({ open, onClose, id }: { open: boolean; onClose: () => void; id: number }) {
  const [v, setV] = useState('paper');
  const [cols, setCols] = useState('1');
  const [size, setSize] = useState('m');
  const [nameBox, setNameBox] = useState(true);
  const [busy, setBusy] = useState(false);
  return (
    <Sheet open={open} title="Question paper" onClose={onClose}>
      <Text style={s.label}>Version</Text>
      {[['paper', 'Question paper', 'For students'], ['marked', 'Teacher copy', 'Correct answers marked'], ['key_end', 'Paper with answer key', 'Key on the last page'], ['key', 'Answer key only', 'One line per question']].map(([k, l, sub]) => (
        <Pressable key={k} onPress={() => setV(k)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9 }}>
          <Icon name={v === k ? 'radio-button-on' : 'radio-button-off'} size={20} color={tfg(v === k ? C.brand : C.faint)} style={{ marginRight: 10 }} />
          <View><Text style={{ fontWeight: '600', color: C.ink }}>{l}</Text><Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text></View>
        </Pressable>
      ))}
      <Text style={s.label}>Columns</Text>
      <Seg value={cols} onChange={setCols} options={[{ value: '1', label: 'One' }, { value: '2', label: 'Two' }]} />
      <Text style={s.label}>Text size</Text>
      <Seg value={size} onChange={setSize} options={[{ value: 's', label: 'Small' }, { value: 'm', label: 'Medium' }, { value: 'l', label: 'Large' }]} />
      <Check label="Name and class box" value={nameBox} onChange={setNameBox} />
      <Button title="Download PDF" icon="download-outline" busy={busy} onPress={async () => {
        setBusy(true); await download(withQuery(`${B}/exams/${id}/paper`, { version: v, cols, size, name_box: nameBox ? 1 : 0 }), 'Question paper'); setBusy(false); onClose();
      }} />
    </Sheet>
  );
}

/** Pick questions from the bank into a test. */
export function CbtBankPickScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [picked, setPicked] = useState<number[]>([]);
  const [busy, setBusy] = useState(false);
  const [topic, setTopic] = useState<string | null>(null);
  const timer = useRef<any>(null);
  const onTopic = (v: string) => { setTopic(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ topic: v })), 400); };
  const add = async () => {
    setBusy(true);
    const r = await act(p.url.split('?')[0], { bank_id: picked });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    navigation.goBack();
  };
  return (
    <PageView p={p} footer={() => picked.length ? (
      <SaveBar text={`${picked.length} picked`} sub="Copied into the test">
        <Button title="Add to test" icon="add" busy={busy} onPress={add} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Question bank" sub={d.e?.title} />
        {banner}
        <Select label="Subject" value={d.subject_id ?? ''} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v })} />
        <Search value={topic ?? d.topic ?? ''} onChange={onTopic} placeholder="Filter by topic" />
        {d.questions?.length ? (
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
            <Text style={{ flex: 1, color: C.slate }}>{d.questions.length} question{d.questions.length === 1 ? '' : 's'}</Text>
            <Pressable hitSlop={8} onPress={() => setPicked(picked.length === d.questions.length ? [] : d.questions.map((q: any) => q.id))}>
              <Text style={{ color: C.brand, fontWeight: '700' }}>{picked.length === d.questions.length ? 'Untick all' : 'Tick all'}</Text>
            </Pressable>
          </View>
        ) : null}
        {canDrawMaths() && d.questions?.length ? (
          <MathList select onTap={(id) => setPicked(picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id])}
            items={d.questions.map((q: any, i: number) => ({
              id: q.id, num: `${i + 1}.`, html: q.question_text || '', picked: picked.includes(q.id), image: figure(q.image_url),
              options: ['a', 'b', 'c', 'd'].filter((L) => q['option_' + L]).map((L) => ({ L: L.toUpperCase(), html: q['option_' + L], ok: (q.correct_option || '').toUpperCase() === L.toUpperCase() })),
              meta: [q.topic || 'No topic', `${q.marks} mark${Number(q.marks) === 1 ? '' : 's'}`].join(' · '),
            }))} />
        ) : (d.questions || []).map((q: any) => {
          const on = picked.includes(q.id);
          return (
            <Pressable key={q.id} onPress={() => setPicked(on ? picked.filter((x) => x !== q.id) : [...picked, q.id])}
              style={[s.card, { flexDirection: 'row' }, on && { borderWidth: 2, borderColor: C.brand }]}>
              <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ color: C.ink }}>{plain(q.question_text)}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 3 }}>{q.topic || 'No topic'} · answer {q.correct_option} · {q.marks} mark{Number(q.marks) === 1 ? '' : 's'}</Text>
              </View>
            </Pressable>
          );
        })}
        {!d.questions?.length ? <Blank icon="library-outline" title="No questions in the bank" text="Questions saved to the bank on the website for this subject appear here." /> : null}
      </>
    )}</PageView>
  );
}

/** Scripts, scores and how each question went. */
export function CbtResultsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const [view, setView] = useState('students');
  return (
    <PageView p={p}>{() => {
      const at = d.attempts || [];
      const pcts = at.filter((a: any) => a.status === 'Submitted').map((a: any) => Number(a.percentage) || 0);
      const bands = [['0–39', 0, 40], ['40–49', 40, 50], ['50–69', 50, 70], ['70–100', 70, 101]].map(([l, lo, hi]: any) => ({ label: l, value: pcts.filter((x: number) => x >= lo && x < hi).length }));
      return (
        <>
          <Head title="Results" sub={d.exam?.title}
            right={<ActionMenu items={[
              { icon: 'download-outline', label: 'Export (Excel)', onPress: () => download(d.urls.export, 'CBT results') },
              { icon: 'analytics-outline', label: 'Item analysis', onPress: () => navigation.navigate('CbtItems', { url: d.urls.item_analysis }) },
            ]} />} />
          <Tiles hero items={[{ label: 'Submitted', value: d.submitted_count, sub: `of ${at.length} started` }, { label: 'Average score', value: d.avg, sub: `out of ${d.exam?.total_marks}` },
            { label: 'Highest', value: pcts.length ? Math.max(...pcts) : '–', unit: pcts.length ? '%' : '' }, { label: 'Lowest', value: pcts.length ? Math.min(...pcts) : '–', unit: pcts.length ? '%' : '' }]} />
          <Seg value={view} onChange={setView} options={[{ value: 'students', label: 'Students', count: at.length }, { value: 'questions', label: 'Questions', count: d.analysis?.length }]} />
          {view === 'students' ? (
            <>
              {pcts.length ? <Panel icon="bar-chart" title="Score bands" sub="Percentage scores"><Cols bars={bands} /></Panel> : null}
              {[...at].sort((a: any, b: any) => (b.percentage || 0) - (a.percentage || 0)).map((a: any, i: number) => (
                <ResultCard key={a.id} onPress={() => navigation.navigate('CbtReview', { url: a.review_url })}
                  rank={a.status === 'In progress' ? '–' : i + 1} name={a.student}
                  sub={`${a.student_id} · ${a.status}${a.violations ? ` · ${a.violations} violation${a.violations === 1 ? '' : 's'}` : ''}`}
                  badge={a.status === 'In progress' ? <Badge text="Writing" tint="amber" /> : undefined}
                  score={a.status === 'In progress' ? undefined : `${a.percentage}%`} outOf={a.status === 'In progress' ? undefined : `${a.score}/${a.total}`}
                  tone={(a.percentage || 0) >= 70 ? 'good' : (a.percentage || 0) >= 50 ? 'mid' : (a.percentage || 0) >= 40 ? 'warn' : 'bad'} />
              ))}
              {!at.length ? <Blank icon="document-outline" title="No scripts yet" text="Results appear as students submit." /> : null}
            </>
          ) : (
            <Panel icon="help-circle" title="Got it right" sub="Share of submitted scripts with the correct answer">
              <HBars rows={(d.analysis || []).map((a: any, i: number) => ({ ...a, n: i + 1 }))} pctSign pm={50} label={(r: any) => `${r.n}. ${plain(r.text)}`} value={(r: any) => r.pct} sub={(r: any) => `${r.correct} right`} />
            </Panel>
          )}
        </>
      );
    }}</PageView>
  );
}

/** One student's script, question by question. */
export function CbtReviewScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const a = d.attempt || {};
      return (
        <>
          <Head title={a.student_name || 'Script'} sub={`${d.exam?.title || ''} · ${a.status || ''}`} />
          <Tiles hero items={[{ label: 'Score', value: `${a.score ?? '–'}/${a.total ?? '–'}`, tone: (a.score || 0) / (a.total || 1) >= 0.5 ? 'good' : 'bad' },
            { label: 'Violations', value: a.violations || 0, tone: a.violations ? 'mid' : 'good' }, d.total_away ? (d.total_away < 60 ? { label: 'Time away', value: d.total_away, unit: ' s' } : { label: 'Time away', value: Math.round(d.total_away / 60), unit: ' min' }) : null]} />
          {canDrawMaths() && d.rows?.length ? (
            <MathList items={d.rows.map((r: any, i: number) => {
              const key = (r.q.correct_option || '').toUpperCase();
              return {
                id: i, num: `${i + 1}.`, html: r.q.question_text || '', image: figure(r.q.image_url),
                edge: r.is_correct ? C.good : r.selected ? C.bad : C.line,
                options: ['a', 'b', 'c', 'd'].filter((L) => r.q['option_' + L]).map((L) => {
                  const U = L.toUpperCase();
                  return { L: U, html: r.q['option_' + L], ok: key === U, bad: r.selected === U && key !== U, mark: r.selected === U ? 'their answer' : undefined };
                }),
                note: r.selected ? undefined : 'Not answered',
              };
            })} />
          ) : (d.rows || []).map((r: any, i: number) => (
            <View key={i} style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd(r.is_correct ? C.good : r.selected ? C.bad : C.line) }]}>
              <Text style={{ color: C.ink, lineHeight: 21 }}><Text style={{ fontWeight: '800', color: C.brand }}>{i + 1}. </Text>{plain(r.q.question_text)}</Text>
              {['a', 'b', 'c', 'd'].filter((L) => r.q['option_' + L]).map((L) => {
                const U = L.toUpperCase(); const key = r.q.correct_option === U; const mine = r.selected === U;
                return (
                  <View key={L} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 3 }}>
                    <Icon name={key ? 'checkmark-circle' : mine ? 'close-circle' : 'ellipse-outline'} size={18} color={tfg(key ? C.good : mine ? C.bad : C.faint)} style={{ marginRight: 6 }} />
                    <Text style={{ flex: 1, color: tfg(key ? C.good : mine ? C.bad : C.slate), fontWeight: key || mine ? '700' : '400' }}>{U}. {plain(r.q['option_' + L])}</Text>
                  </View>
                );
              })}
              {!r.selected ? <Text style={{ color: C.warn, fontSize: 12.5, marginTop: 4 }}>Not answered</Text> : null}
            </View>
          ))}
          {d.violations?.length ? (
            <Panel icon="warning" title="Exam-room log" tone="warn">
              {d.violations.map((v: any, i: number) => (
                <Text key={i} style={{ color: C.slate, paddingVertical: 3 }}>{(v.created_at || '').slice(11, 16)} · {VLAB[v.vtype] || v.vtype || 'Event'}{v.detail ? `: ${v.detail}` : ''}{v.away_seconds ? ` · ${v.away_seconds}s away` : ''}</Text>
              ))}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

const VLAB: Record<string, string> = { tab_switch: 'Left the exam tab/app', fullscreen_exit: 'Exited full screen', paste: 'Tried to paste', copy: 'Tried to copy',
  shortcut: 'Blocked shortcut', devtools: 'Possible dev tools', resume: 'Supervisor resumed' };

/** Item analysis: difficulty, discrimination and what to fix. */
export function CbtItemsScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const VERDICT: Record<string, [string, any]> = { keep: ['Keep', 'green'], review: ['Review', 'amber'], reject: ['Rewrite', 'rose'] };
  return (
    <PageView p={p}>{() => {
      const an = d.analysis || {}; const sm = an.summary || {};
      return (
        <>
          <Head title="Item analysis" sub={d.exam?.title}
            right={<ActionMenu items={[{ icon: 'document-outline', label: 'PDF report', onPress: () => download(d.urls.export_pdf, 'Item analysis') },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(d.urls.export_excel, 'Item analysis') }]} />} />
          {an.meta?.insufficient ? <Blank icon="hourglass-outline" title="Not enough scripts yet" text={an.meta.reason} /> : (
            <>
              <Tiles hero items={[{ label: 'Reliability (KR-20)', value: sm.kr20 ?? '–', sub: sm.kr20_label }, { label: 'Average', value: sm.mean_pct, unit: '%', sub: `${sm.respondents} scripts` },
                { label: 'Keep', value: sm.keep, tone: 'good' }, { label: 'Review / rewrite', value: (sm.review || 0) + (sm.reject || 0), tone: sm.reject ? 'bad' : 'mid' }]} />
              {(an.recommendations || []).map((r: any, i: number) => <Banner key={i} tone={r.tone === 'bad' || r.tone === 'danger' ? 'error' : r.tone === 'good' ? 'success' : 'warn'} text={`${r.title}: ${r.text}`} />)}
              {canDrawMaths() && an.items?.length ? (
                <MathList items={an.items.map((it: any) => {
                  const [bg, fg] = TINT[(VERDICT[it.verdict]?.[1] || 'slate') as keyof typeof TINT];
                  const texts = it.option_texts || {};
                  return {
                    id: it.number, num: `${it.number}.`, html: it.full_text ?? it.text ?? '', image: figure(it.image_url),
                    badge: { text: VERDICT[it.verdict]?.[0] || it.verdict_label, bg: tbg(bg), fg: tfg(fg) },
                    options: (it.options || []).filter((o: any) => texts[o.option] || o.picks).map((o: any) => ({
                      L: o.option, html: texts[o.option] || '', ok: o.is_key,
                      mark: `${o.rate}%${o.flag === 'weak' ? ' · weak' : o.flag === 'attractive' ? ' · pulls strong students' : ''}`,
                    })),
                    meta: `${it.p_pct}% right (${it.p_label}) · discrimination ${it.d ?? '–'} (${it.d_label})${it.blank ? ` · ${it.blank} blank` : ''}${it.topic ? ` · ${it.topic}` : ''}`,
                  };
                })} />
              ) : (an.items || []).map((it: any) => (
                <View key={it.number} style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
                    <Text style={{ flex: 1, color: C.ink }}><Text style={{ fontWeight: '800', color: C.brand }}>{it.number}. </Text>{plain(it.text)}</Text>
                    <Badge text={VERDICT[it.verdict]?.[0] || it.verdict_label} tint={VERDICT[it.verdict]?.[1] || 'slate'} />
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>Answer {it.key} · {it.p_pct}% right ({it.p_label}) · discrimination {it.d ?? '–'} ({it.d_label}){it.blank ? ` · ${it.blank} blank` : ''}{it.dead_distractors ? ` · ${it.dead_distractors} weak options` : ''}</Text>
                </View>
              ))}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Watch a test live: who is writing, how far, violations; submit for a student. */
export function CbtMonitorScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const id = route.params?.id || d?.e?.id;
  const { notify, banner } = useNotice();
  const [live, setLive] = useState<any>(null);
  const [only, setOnly] = useState('all');
  const load = async () => { try { setLive(await api.site(`${B}/exams/${id}/monitor/data`)); } catch { /* keep the last view */ } };
  useEffect(() => { if (!id) return; load(); const t = setInterval(load, 6000); return () => clearInterval(t); }, [id]); // eslint-disable-line
  const force = async (r: any) => {
    if (!(await confirm(`Submit ${r.name}'s test now?`, 'Their answers so far are marked.', 'Submit'))) return;
    const x = await actJson(`${B}/attempts/${r.id}/force-submit`, {});
    if (x.ok) { notify('success', x.already ? 'Already submitted.' : `Submitted: ${x.score}/${x.total}.`); load(); } else notify('error', x.error);
  };
  return (
    <PageView p={p}>{() => {
      const rows = (live?.rows || []).filter((r: any) => only === 'all' || (only === 'writing' ? r.status === 'In progress' : only === 'flag' ? r.violations || r.concurrent || r.paused : r.status !== 'In progress'));
      return (
        <>
          <Head title="Live monitor" sub={`${d.e?.title || ''} · updated ${live?.server_time || '…'}`} />
          {banner}
          <Tiles hero items={[{ label: 'Writing now', value: live?.in_progress ?? '–', tone: 'good' }, { label: 'Submitted', value: live?.submitted ?? '–' },
            { label: 'Two devices', value: live?.concurrent ?? 0, tone: live?.concurrent ? 'bad' : 'good' }]} />
          <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All' }, { value: 'writing', label: 'Writing' }, { value: 'flag', label: 'Flagged' }, { value: 'done', label: 'Done' }]} />
          {rows.map((r: any) => (
            <View key={r.id} style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ width: 10, height: 10, borderRadius: 5, marginRight: 8, backgroundColor: tbg(r.online ? C.good : r.status === 'In progress' ? C.warn : C.faint) }} />
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{r.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.sid} · {r.status}{r.status === 'In progress' ? ` · ${Math.ceil((r.remaining || 0) / 60)} min left` : r.score != null ? ` · ${r.score}/${r.total}` : ''}</Text>
                </View>
                {r.status === 'In progress' ? <Button title="Submit" kind="ghost" onPress={() => force(r)} /> : null}
              </View>
              <View style={{ height: 6, backgroundColor: tbg('#eef2f7'), borderRadius: 99, marginTop: 8, overflow: 'hidden' }}>
                <View style={{ width: `${r.questions ? (r.answered / r.questions) * 100 : 0}%`, height: '100%', backgroundColor: C.brand }} />
              </View>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6, gap: 10 }}>
                <Mini icon="create-outline" text={`${r.answered}/${r.questions} answered`} />
                {r.violations ? <Mini icon="warning-outline" text={`${r.violations} violations`} color={C.warn} /> : null}
                {r.paused ? <Mini icon="pause-circle-outline" text="Paused" color={C.bad} /> : null}
                {r.concurrent ? <Mini icon="phone-portrait-outline" text="On two devices" color={C.bad} /> : null}
                {r.device?.label ? <Mini icon="laptop-outline" text={r.device.label} /> : null}
              </View>
            </View>
          ))}
          {live && !rows.length ? <Blank icon="desktop-outline" title="Nobody here" text="Students appear when they start the test." /> : null}
        </>
      );
    }}</PageView>
  );
}

/** Students' exam-portal passwords. */
export function CbtPasswordsScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/passwords');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [sel, setSel] = useState<number[]>([]);
  const [q, setQ] = useState('');
  const [gen, setGen] = useState<any[] | null>(null);
  const [same, setSame] = useState<string | null>(null);
  const [one, setOne] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const scope = { class_id: d?.class_id ?? '', arm_id: d?.arm_id ?? '' };
  // The server sends the app one class (or search matches), not the whole school:
  // with no class picked, the search box asks the server, a moment after typing stops.
  const serverSearch = !!d?.app_scoped && !d?.class_id;
  useEffect(() => {
    if (!serverSearch) return;
    const want = q.trim();
    if (want === (d?.q || '') || (want.length === 1)) return;
    const t = setTimeout(() => p.go({ q: want }), 450);
    return () => clearTimeout(t);
  }, [q, serverSearch]);
  const inScope = (d?.roster || []).filter((r: any) => (!d.class_id || r.class_id === d.class_id) && (!d.arm_id || r.arm_id === d.arm_id));
  const roster = inScope.filter((r: any) => !q.trim() || `${r.name} ${r.student_id}`.toLowerCase().includes(q.trim().toLowerCase()));
  const post = async (fields: any, label: string) => {
    setBusy(label);
    const r = await act(B + '/passwords', { ...scope, ...fields });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    if (r.generated?.length) setGen(r.generated);
    notify('success', (r.notes || []).join(' ') || r.message || 'Done.');
    setSel([]); p.refresh();
  };
  const file = async (fields: any, output: string) => {
    setBusy(output);
    const r = await downloadPost(B + '/passwords', { ...scope, ...fields, output }, 'Passwords');
    setBusy('');
    if (r.ok) p.refresh(); else notify('error', r.error || 'Could not make the file.');
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Student passwords" sub="For the exam portal and student app" />
        {banner}
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Select style={{ flex: 1 }} label="Class" value={d.class_id ?? ''} blank="All classes" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => { setQ(''); p.go({ class_id: v, q: '' }); }} />
          <Select style={{ flex: 1 }} label="Arm" value={d.arm_id ?? ''} blank="All arms" options={(d.arms || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ arm_id: v })} />
        </View>
        {gen ? (
          <Panel icon="key" title="New passwords" sub="Write them down or download now: they are not shown again">
            {gen.map((g: any, i: number) => {
              const st = Array.isArray(g) ? g[0] : g.student || g; const pw = Array.isArray(g) ? g[1] : g.password;
              const sid = st?.student_id || '';
              const cp = async (text: string, what: string) => { await Clipboard.setStringAsync(text); notify('success', `${what} copied.`); };
              return (
                <View key={i} style={{ paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <Text style={{ color: C.ink, fontFamily: F.head, marginBottom: 5 }}>{i + 1}. {st?.name || st?.full_name}</Text>
                  <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ fontSize: 11.5, color: C.muted }}>Student ID</Text>
                      <Text selectable style={{ color: C.ink, fontFamily: F.head }}>{sid}</Text>
                    </View>
                    <Pressable onPress={() => cp(sid, 'Student ID')} hitSlop={8} accessibilityLabel={`Copy Student ID ${sid}`} style={{ padding: 6 }}>
                      <Icon name="copy-outline" size={18} color={C.brand} />
                    </Pressable>
                    <View style={{ flex: 1, marginLeft: 6 }}>
                      <Text style={{ fontSize: 11.5, color: C.muted }}>Password</Text>
                      <Text selectable style={{ fontFamily: F.head, color: C.brand, letterSpacing: 1 }}>{pw}</Text>
                    </View>
                    <Pressable onPress={() => cp(pw, 'Password')} hitSlop={8} accessibilityLabel={`Copy password for ${st?.name || ''}`} style={{ padding: 6 }}>
                      <Icon name="copy-outline" size={18} color={C.brand} />
                    </Pressable>
                  </View>
                  <Button title="Copy both" icon="clipboard-outline" kind="soft"
                    onPress={() => cp(`Student ID: ${sid}\nPassword: ${pw}`, 'Student ID and password')} style={{ marginTop: 6, alignSelf: 'flex-start' }} />
                </View>
              );
            })}
            {gen.length > 1 ? (
              <Button title="Copy all" icon="copy-outline" kind="soft" style={{ marginTop: 6 }}
                onPress={async () => {
                  const lines = gen.map((g: any) => { const st = Array.isArray(g) ? g[0] : g.student || g; const pw = Array.isArray(g) ? g[1] : g.password;
                    return `${st?.name || st?.full_name}\nStudent ID: ${st?.student_id || ''}\nPassword: ${pw}`; });
                  await Clipboard.setStringAsync(lines.join('\n\n')); notify('success', `${gen.length} sign-ins copied.`);
                }} />
            ) : null}
            <Button title="Done" kind="ghost" onPress={() => setGen(null)} style={{ marginTop: 8 }} />
          </Panel>
        ) : null}
        <Panel icon="flash" title="Generate for the whole list" sub={d.class_id ? `${inScope.length} students · each gets a new password` : 'Pick a class first to limit this to one class'}>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
            <Button title="Show on screen" kind="soft" busy={busy === 'all'} onPress={async () => { if (await confirm('Replace everyone\'s password?', 'Students on this list will need the new password to sign in.', 'Generate')) post({ action: 'generate_all' }, 'all'); }} />
            <Button title="PDF" icon="document-outline" kind="ghost" busy={busy === 'pdf'} onPress={() => file({ action: 'generate_all' }, 'pdf')} />
            <Button title="Excel" icon="grid-outline" kind="ghost" busy={busy === 'xlsx'} onPress={() => file({ action: 'generate_all' }, 'xlsx')} />
            <Button title="Word" icon="document-text-outline" kind="ghost" busy={busy === 'docx'} onPress={() => file({ action: 'generate_all' }, 'docx')} />
          </View>
        </Panel>
        <Search value={q} onChange={setQ} placeholder="Find a student" />
        {roster.map((r: any) => {
          const on = sel.includes(r.id);
          return (
            <Pressable key={r.id} onPress={() => setSel(on ? sel.filter((x) => x !== r.id) : [...sel, r.id])} onLongPress={() => setOne({ id: r.id, name: r.name, pw: '' })}
              style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 11 }, on && { borderWidth: 2, borderColor: C.brand }]}>
              <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '600', color: C.ink }}>{r.name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.student_id} · {r.where}</Text>
              </View>
              {r.set ? <Badge text="Has password" tint="green" /> : <Badge text="No password" tint="amber" />}
              <Pressable onPress={() => setOne({ id: r.id, name: r.name, pw: '' })} hitSlop={8} style={{ marginLeft: 8 }} accessibilityLabel={`Set ${r.name}'s password`}>
                <Icon name="create-outline" size={18} color={C.brand} />
              </Pressable>
            </Pressable>
          );
        })}
        {!roster.length ? (serverSearch && !q.trim()
          ? <Blank icon="search-outline" title="Pick a class, or search" text={`Choose a class above, or type a name or student ID to find one of ${d.roster_total || 0} students.`} />
          : serverSearch && q.trim().length < 2 ? null
          : <Blank icon="people-outline" title="No students" text={serverSearch ? 'No student matches that name or ID.' : 'Choose another class or arm.'} />) : null}
        {serverSearch && roster.length >= (d.search_limit || 60) ? <Text style={{ color: C.muted, textAlign: 'center', marginTop: 6 }}>Showing the first {roster.length}. Type more of the name to narrow it.</Text> : null}
        {sel.length ? (
          <SaveBar text={`${sel.length} selected`} sub="New passwords for these students">
            <Button title="Same for all" kind="ghost" onPress={() => setSame('')} style={{ minHeight: 46, marginRight: 8 }} />
            <Button title="Generate" icon="key" busy={busy === 'sel'} onPress={() => post({ action: 'generate', student_id: sel }, 'sel')} style={{ minHeight: 46 }} />
          </SaveBar>
        ) : null}
        <Sheet open={same !== null} title={`One password for ${sel.length} students`} onClose={() => setSame(null)}>
          <Field label="Password" value={same || ''} onChangeText={setSame} autoCapitalize="none" />
          <Button title="Set password" icon="checkmark" busy={busy === 'same'} onPress={async () => { if (!same?.trim()) return; await post({ action: 'set_same', student_id: sel, bulk_password: same }, 'same'); setSame(null); }} />
        </Sheet>
        <Sheet open={!!one} title={one ? one.name : ''} onClose={() => setOne(null)}>
          {one ? (
            <>
              <Field label="New password" value={one.pw} onChangeText={(v) => setOne({ ...one, pw: v })} autoCapitalize="none" />
              <Button title="Set password" icon="checkmark" busy={busy === 'one'} onPress={async () => { if (!one.pw.trim()) return; await post({ action: 'set_individual', one_student_id: one.id, one_password: one.pw }, 'one'); setOne(null); }} />
              <Button title="Generate one for me" kind="ghost" style={{ marginTop: 10 }} onPress={async () => { await post({ action: 'generate_one', one_student_id: one.id }, 'one'); setOne(null); }} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/** Who is online on the student portal and app. */
const ACT_HEAT = ['#eef2ff', '#c7d2fe', '#818cf8', '#4f46e5', '#312e81'];

/** School-wide: students active each day, busy hours, shared devices. */
function ActInsights({ ins }: { ins: any }) {
  const [open, setOpen] = useState(false);
  if (!ins) return null;
  const tr = ins.trend || {}, hr = ins.hours || {};
  return (
    <View style={s.card}>
      <Pressable onPress={() => setOpen(!open)} style={{ flexDirection: 'row', alignItems: 'center' }} accessibilityRole="button">
        <View style={{ flex: 1 }}>
          <Text style={{ fontWeight: '800', color: C.ink }}>Trends and busy hours</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>About {tr.avg ?? 0} students a day{tr.change > 0.5 ? ' · rising' : tr.change < -0.5 ? ' · falling' : ''}{hr.busiest ? ` · busiest ${hr.busiest}` : ''}{ins.shared?.length ? ` · ${ins.shared.length} shared device${ins.shared.length === 1 ? '' : 's'}` : ''}</Text>
        </View>
        <Icon name={open ? 'chevron-up' : 'chevron-down'} size={18} color={C.muted} />
      </Pressable>
      {open ? (
        <>
          <Text style={{ color: C.slate, fontWeight: '700', marginTop: 10 }}>Students active each day (30 days)</Text>
          <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 56, gap: 2, marginVertical: 6 }}>
            {(tr.days || []).map((x: any, i: number) => {
              const we = [0, 6].includes(new Date((x.day || '') + 'T00:00:00').getDay());
              return <View key={i} style={{ flex: 1, height: `${Math.max(x.pct || 0, 3)}%`, borderRadius: 2, backgroundColor: tbg(we ? '#a5b4fc' : C.brand) }} />;
            })}
          </View>
          <Text style={{ color: C.faint, fontSize: 11.5 }}>Lighter bars are weekends. Highest: {tr.peak ?? 0} in a day.</Text>
          <Text style={{ color: C.slate, fontWeight: '700', marginTop: 12, marginBottom: 6 }}>Busy hours</Text>
          {(hr.cells || []).map((row: any[], i: number) => (
            <View key={i} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 2 }}>
              <Text style={{ width: 32, fontSize: 11, color: C.muted }}>{['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][i]}</Text>
              {row.map((c: any, j: number) => <View key={j} style={{ flex: 1, height: 11, marginRight: 1, borderRadius: 2, backgroundColor: tbg(ACT_HEAT[Math.min(c.lvl || 0, 4)]) }} />)}
            </View>
          ))}
          <Text style={{ color: C.slate, fontWeight: '700', marginTop: 12, marginBottom: 4 }}>Devices used by more than one student</Text>
          {(ins.shared || []).map((g: any, i: number) => (
            <Text key={i} style={{ color: C.slate, fontSize: 13, marginBottom: 3 }}><Text style={{ fontWeight: '700', color: C.ink }}>{g.label || 'A device'}</Text> · {(g.students || []).map((x: any) => x[1]).join(', ')}</Text>
          ))}
          {!ins.shared?.length ? <Text style={{ color: C.muted, fontSize: 13 }}>None. Each device is used by one student.</Text> : null}
        </>
      ) : null}
    </View>
  );
}

export function CbtActivityScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/activity');
  const d = p.data;
  const [q, setQ] = useState('');
  useEffect(() => { if (!d) return; const t = setTimeout(() => { if ((d.q || '') !== q) p.go({ q, page: 1 }); }, 450); return () => clearTimeout(t); }, [q]); // eslint-disable-line
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {};
      return (
        <>
          <Head title="Student activity" sub="Who is using the student portal and app" />
          <Tiles hero items={[{ label: 'Online now', value: st.online, tone: 'good' }, { label: 'Active today', value: st.today }, { label: 'Never signed in', value: st.never, tone: st.never ? 'mid' : 'good' }]} />
          <Tiles items={[{ label: 'In a test now', value: st.tests ?? 0 }, { label: 'Time today', value: (st.minutes_today || 0) >= 60 ? `${Math.floor(st.minutes_today / 60)}h ${st.minutes_today % 60}m` : `${st.minutes_today || 0} min` }, { label: 'Sign-in alerts', value: st.alerts ?? 0, tone: st.alerts ? 'mid' : 'good' }]} />
          <ActInsights ins={d.insights} />
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
            {([['online', 'Online', st.online], ['all', 'Everyone'], ['inactive', 'Inactive', (st.idle || 0) + (st.never || 0)], ['tests', 'In a test', st.tests], ['alerts', 'Sign-in alerts', st.alerts], ['progress', 'Progress']] as any[]).map(([v, label, n]) => (
              <Pressable key={v} onPress={() => p.go({ show: v, page: 1 })} style={{ paddingHorizontal: 13, paddingVertical: 8, borderRadius: 18, borderWidth: 1, borderColor: tbd(d.show === v ? C.brand : '#e2e8f0'), backgroundColor: tbg(d.show === v ? '#eef2ff' : 'transparent') }}>
                <Text style={{ color: d.show === v ? C.brand : C.slate, fontWeight: '700', fontSize: 13 }}>{label}{n != null ? ` ${n}` : ''}</Text>
              </Pressable>
            ))}
          </ScrollView>
          {d.progress_note ? <Text style={{ color: C.muted, marginBottom: 8 }}>{d.progress_note}</Text> : null}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} value={d.class_id ?? ''} blank="All classes" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v, page: 1 })} />
            <Select style={{ flex: 1 }} value={d.arm_id ?? ''} blank="All arms" options={(d.arms || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ arm_id: v, page: 1 })} />
          </View>
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          {(d.rows || []).map((r: any) => (
            <Pressable key={r.id} onPress={() => navigation.navigate('CbtStudentActivity', { url: `${B}/activity/${r.id}` })} style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 11 }, pressed && { opacity: 0.7 }]}>
              <View style={{ width: 10, height: 10, borderRadius: 5, marginRight: 10, backgroundColor: tbg(r.online ? C.good : C.faint) }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '600', color: C.ink }}>{r.name}</Text>
                {d.show === 'progress' ? (
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>{r.perf?.level != null
                    ? `Level ${r.perf.level}%${r.perf.change != null ? ` · ${r.perf.change > 0 ? 'up' : r.perf.change < 0 ? 'down' : 'no change'}${r.perf.change ? ` ${r.perf.change > 0 ? '+' : ''}${r.perf.change}` : ''}` : ''}` + ((r.perf_subjects || []).length ? ' · ' + r.perf_subjects.slice(0, 4).map((x: any) => `${x.name} ${x.level != null ? x.level + '%' : '—'}${x.direction === 'improving' ? ' ↑' : x.direction === 'declining' ? ' ↓' : ''}`).join(' · ') : '')
                    : 'No practice, mocks or results yet'}</Text>
                ) : (
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>{r.where || r.class_name || ''}{r.online ? ` · ${r.activity || 'online'}${r.idle ? ' (idle)' : ''}` : r.last_seen_ago ? ` · seen ${r.last_seen_ago}` : ' · never signed in'}{r.online && r.today_minutes ? ` · ${r.today_minutes} min today` : ''}{r.device ? ` · ${r.device}` : ''}</Text>
                )}
                {r.failed || r.new_device || r.shared ? (
                  <View style={{ flexDirection: 'row', gap: 5, marginTop: 4, flexWrap: 'wrap' }}>
                    {r.failed ? <Badge text={`${r.failed} wrong password${r.failed > 1 ? 's' : ''}`} tint="rose" /> : null}
                    {r.new_device ? <Badge text="new device" tint="amber" /> : null}
                    {r.shared ? <Badge text="shared device" tint="amber" /> : null}
                  </View>
                ) : null}
              </View>
              {r.week ? <Badge text={`${r.week} this week`} tint="slate" /> : null}
            </Pressable>
          ))}
          {!d.rows?.length ? <Blank icon="people-outline" title={d.show === 'online' ? 'Nobody online right now' : 'No students'} text="Change the filters to see more." /> : null}
          {d.total > d.per ? (
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginBottom: 16 }}>
              <Button title="Previous" kind="ghost" disabled={d.page <= 1} onPress={() => p.go({ page: d.page - 1 })} />
              <Text style={{ alignSelf: 'center', color: C.muted }}>Page {d.page} of {Math.ceil(d.total / d.per)}</Text>
              <Button title="Next" kind="ghost" disabled={d.page * d.per >= d.total} onPress={() => p.go({ page: d.page + 1 })} />
            </View>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
