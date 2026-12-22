import React, { useState } from 'react';
import { Platform, Pressable, TextInput, View } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import { act, download, upload, useSite, withQuery } from '../../site';
import { Badge, Banner, Blank, Check, Head, PageView, SaveBar, Seg, Select, Tiles, useNotice } from '../../kit';
import { Button, C, F, Field, Icon, s, Text } from '../../ui';
import { Cols, HBars, LineChart, Panel, StackBar, GRADE_COL } from '../results/charts';
import { GradeChip } from './ExternalScreens';
import { cameraAllowed } from '../../camera';
import { tbg, tfg, tbd } from '../../theme';

/* WAEC / NECO / JAMB entry tools beyond one-student-at-a-time: quick entry
 * for many students, reading a pasted or photographed result, importing a
 * spreadsheet, and the per-board analysis page. */

type Board = 'waec' | 'neco' | 'jamb';
const NAME: Record<Board, string> = { waec: 'WAEC', neco: 'NECO', jamb: 'JAMB' };
const boardOf = (url: string): Board => (/\/neco\b|exam=neco/.test(url) ? 'neco' : /\/jamb\b|exam=jamb/.test(url) ? 'jamb' : 'waec');
const listUrl = (b: Board, year?: any) => withQuery(`/results/${b}`, { year: year || '' });

function TextBox({ value, onChange, placeholder, label, rows = 8 }: { value: string; onChange: (v: string) => void; placeholder: string; label: string; rows?: number }) {
  return (
    <TextInput value={value} onChangeText={onChange} multiline placeholder={placeholder} placeholderTextColor={C.faint}
      accessibilityLabel={label} textAlignVertical="top" autoCapitalize="none" autoCorrect={false}
      style={[s.inputWrap, { minHeight: rows * 20, color: C.ink, fontSize: 14, paddingTop: 10 }]} />
  );
}

const yearChoices = () => {
  const y = new Date().getFullYear();
  return [y + 1, y, y - 1, y - 2, y - 3].map((v) => ({ value: v, label: String(v) }));
};

/** WAEC / NECO quick entry: one line per candidate, preview, then save. */
export function ExamQuickScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/waec/quick');
  const board = boardOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [text, setText] = useState('');
  const [pv, setPv] = useState<any>(null);
  const [ok, setOk] = useState(false);
  const [arm, setArm] = useState<any>('');
  const [genders, setGenders] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  const base = p.url.split('?')[0];
  const year = pv?.year || d?.year;
  const check = async () => {
    if (!text.trim()) return notify('error', 'Type or paste the results first.');
    setBusy(true);
    const r = await act(withQuery(base, { year }), { data: text, year });
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Could not read that.');
    setPv(r); setOk(false);
  };
  const roster = pv?.roster || {};
  const pending = [...(roster.creates || []), ...(roster.moves || [])];
  const save = async () => {
    if (pending.length && !ok) return notify('error', 'Tick "I approve" to add or move the listed students first.');
    const f: Record<string, any> = { data: text, year, action: 'confirm' };
    if (pending.length) {
      f.approve_roster = 1; f.inc = pending.map((r: any) => r.line);
      if (arm) f.arm_id = arm;
      Object.entries(genders).forEach(([k, v]) => { f[`g_${k}`] = v; });
    }
    setBusy(true);
    const r = await act(withQuery(base, { year }), f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    if (r.preview) { setPv(r); return notify('error', (r.notes || []).join(' ') || 'Not saved — check the list.'); }
    navigation.replace('ExamResults', { url: r.redirect || listUrl(board, year) });
  };
  return (
    <PageView p={p}>{() => {
      const rows = pv?.preview?.rows || [];
      const arms = roster.target?.arms || [];
      return (
        <>
          <Head title={`${NAME[board]} quick entry`} sub={`${d.roster_count ?? 0} SSS3 candidates on the register`} />
          {banner}
          <Select label="Exam year" value={year} options={yearChoices()} onChange={(v) => { p.go({ year: v }); setPv(null); }} />
          <Banner tone="info" text="One candidate per line: name, then subject and grade pairs. For example “John Caleb Matthew, Eng A1, Maths B2, Bio C4”." />
          <View style={s.card}>
            <TextBox value={text} onChange={(v) => { setText(v); setPv(null); }} label="Results, one candidate per line"
              placeholder={'Okoro Amaka, Eng B3, Maths C4, Phy A1\nBello Fatima, English A1, Mathematics B2'} />
          </View>
          {!pv ? <Button title="Check" icon="eye" busy={busy} onPress={check} /> : (
            <>
              <Tiles hero items={[{ label: 'Ready to save', value: pv.preview?.n_ready ?? 0, tone: 'good' }, { label: 'Grades', value: pv.preview?.n_results ?? 0 },
                { label: 'Lines', value: rows.length }]} />
              {rows.map((r: any) => {
                const st = r.student;
                const bad = (r.errors || []).length || r.blocked;
                return (
                  <View key={r.line} style={[s.card, { paddingVertical: 10 }]}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{st?.name || r.name || `Line ${r.line}`}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{st ? `${st.student_id || ''}${r.name && r.name.toLowerCase() !== st.name?.toLowerCase() ? ` · typed “${r.name}”` : ''}` : r.placement === 'create' ? 'New student — will be added' : 'Not matched'}</Text>
                      </View>
                      <Badge text={bad ? 'Skip' : r.placement === 'create' ? 'New' : r.placement === 'move' ? 'Move to SSS3' : 'Ready'} tint={bad ? 'rose' : r.placement ? 'amber' : 'green'} />
                    </View>
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6 }}>
                      {(r.items || []).map((it: any, i: number) => <GradeChip key={i} g={it[2]} label={it[0]} />)}
                    </View>
                    {(r.errors || []).map((e: string, i: number) => <Text key={i} style={{ color: C.bad, fontSize: 12.5, marginTop: 3 }}>{e}</Text>)}
                  </View>
                );
              })}
              {roster.error && pending.length ? <Banner tone="warn" text={roster.error} /> : null}
              {pending.length && !roster.error ? (
                <Panel icon="people" title="Students to add or move" sub={`${roster.label || 'SSS3'} · ${year}`}>
                  {(roster.creates || []).map((r: any) => (
                    <View key={r.line} style={{ paddingVertical: 6 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>Add {(r.new_name || []).filter(Boolean).join(' ') || r.name}</Text>
                      <Seg value={genders[r.line] || ''} onChange={(v) => setGenders({ ...genders, [r.line]: v })} options={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} />
                    </View>
                  ))}
                  {(roster.moves || []).map((r: any) => <Text key={r.line} style={{ color: C.ink, paddingVertical: 6 }}>Move {r.student?.name || r.name}{r.from_class ? ` from ${r.from_class}` : ''} into {roster.label || 'SSS3'}</Text>)}
                  {arms.length ? <Select label="Arm" value={arm} blank="First arm" options={arms.map((a: any) => ({ value: a.id, label: a.name }))} onChange={setArm} /> : null}
                  <Check label="I approve" sub="Add / move these students so their results can be saved" value={ok} onChange={setOk} />
                </Panel>
              ) : null}
              <SaveBar text={`${pv.preview?.n_ready ?? 0} candidate${pv.preview?.n_ready === 1 ? '' : 's'} to save`} sub={`${NAME[board]} ${year} · lines marked Skip are left out`}>
                <Button title="Save" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
              </SaveBar>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Read one result from pasted text or a photo / PDF, then review it in the
 *  normal entry screen before it is saved. */
export function ExamReadScreen({ navigation, route }: any) {
  const p = useSite(String(route.params?.url || '/results/waec/paste').replace(/\/scan\/?$/, '/paste'));
  const board = boardOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [mode, setMode] = useState<'paste' | 'scan'>(route.params?.mode === 'scan' || /\/scan\/?$/.test(route.params?.url || '') ? 'scan' : 'paste');
  const [text, setText] = useState('');
  const [year, setYear] = useState<any>(new Date().getFullYear());
  const [got, setGot] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const jamb = board === 'jamb';
  const read = (r: any) => {
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Could not read that result.');
    if (r.stage !== 'review' || !r.parsed) return notify('warn', (r.notes || []).join(' ') || 'Nothing could be read. Try a clearer copy.');
    setGot(r);
  };
  const paste = async () => {
    if (!text.trim()) return notify('error', 'Paste the result first.');
    setBusy(true);
    read(await act(`/results/${board}/paste`, { data: text, exam_year: year }));
  };
  const scan = async (how: 'camera' | 'file') => {
    let file: any = null;
    if (how === 'camera') {
      if (!(await cameraAllowed('photograph the result'))) return;
      const r = await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.85 });
      if (r.canceled || !r.assets?.[0]) return;
      const a: any = r.assets[0];
      file = { uri: a.uri, name: a.fileName || 'result.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file };
    } else {
      const r = await DocumentPicker.getDocumentAsync({ type: Platform.OS === 'web' ? ['image/*', 'application/pdf'] : ['image/*', 'application/pdf'], copyToCacheDirectory: true });
      if (r.canceled || !r.assets?.[0]) return;
      const a: any = r.assets[0];
      file = { uri: a.uri, name: a.name || 'result', mimeType: a.mimeType, file: a.file };
    }
    setBusy(true);
    read(await upload(`/results/${board}/scan`, file, {}, 'result_image'));
  };
  const review = () => {
    const pr = got.parsed || {};
    const subjects = (pr.subjects || []).map((x: any) => ({ name: x.subject, value: jamb ? (x.score ?? '') : (x.grade || '') }));
    const y = got.current_year || year;
    const sid = got.matched?.id;
    navigation.navigate('ExamEntry', { url: withQuery(`/results/${board}/add`, { year: y, student_id: sid || '' }),
      prefill: { student_id: sid, subjects, total: jamb ? pr.total_score : undefined } });
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={`Read a ${NAME[board]} result`} sub="Check what was read, then save it to the student" />
        {banner}
        {!got ? (
          <>
            <Seg value={mode} onChange={setMode} options={[{ value: 'paste', label: 'Paste text' }, { value: 'scan', label: 'Photo or PDF' }]} />
            {mode === 'paste' ? (
              <>
                <Select label="Exam year" value={year} options={yearChoices()} onChange={setYear} />
                <View style={s.card}>
                  <TextBox value={text} onChange={setText} label="Pasted result" rows={10}
                    placeholder={jamb ? 'Name: Okoro Amaka\nUse of English 62\nMathematics 70\nPhysics 58\nChemistry 55\nTotal 245' : 'Candidate: Okoro Amaka\nEnglish Language B3\nMathematics C4\nPhysics A1'} />
                </View>
                <Button title="Read result" icon="eye" busy={busy} onPress={paste} />
              </>
            ) : (
              <View style={s.card}>
                <Text style={{ color: C.slate, marginBottom: 12 }}>A clear, straight photo of the printed result or the result-checker page works best. A PDF works too.</Text>
                <Button title="Take a photo" icon="camera" busy={busy} onPress={() => scan('camera')} style={{ marginBottom: 8 }} />
                <Button title="Choose a picture or PDF" icon="document-attach" kind="soft" busy={busy} onPress={() => scan('file')} />
              </View>
            )}
          </>
        ) : (
          <>
            <View style={s.card}>
              <Text style={s.label}>Student</Text>
              <Text style={{ fontWeight: '800', color: C.ink, fontSize: 16 }}>{got.matched?.name || 'No match on the register'}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{got.parsed?.name ? `Read as “${got.parsed.name}”` : 'No name was read'}{got.matched && got.match_score != null ? ` · ${Math.round(got.match_score * 100)}% match` : ''}</Text>
              {!got.matched ? <Text style={{ color: C.warn, fontSize: 12.5, marginTop: 4 }}>You will pick the student on the next screen.</Text> : null}
            </View>
            <Panel icon="ribbon" title={`${NAME[board]} ${got.current_year || ''}`} sub={jamb && got.parsed?.total_score != null ? `Total ${got.parsed.total_score}` : `${(got.parsed?.subjects || []).length} subjects read`}>
              {(got.parsed?.subjects || []).map((x: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <Text style={{ flex: 1, color: C.ink }}>{x.subject}</Text>
                  {jamb ? <Text style={{ fontWeight: '800', color: C.ink }}>{x.score ?? '–'}</Text> : <GradeChip g={x.grade} />}
                </View>
              ))}
              {!(got.parsed?.subjects || []).length ? <Text style={{ color: C.muted }}>No subjects were read.</Text> : null}
            </Panel>
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Button title="Try again" kind="ghost" onPress={() => setGot(null)} style={{ flex: 1 }} />
              <Button title="Review & save" icon="arrow-forward" onPress={review} style={{ flex: 1 }} />
            </View>
          </>
        )}
      </>
    )}</PageView>
  );
}

/** Import WAEC / NECO / JAMB results from a spreadsheet or pasted table. */
export function ExamImportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/import');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [exam, setExam] = useState<Board>(boardOf(p.url));
  const [year, setYear] = useState<any>('');
  const [file, setFile] = useState<any>(null);
  const [text, setText] = useState('');
  const [pv, setPv] = useState<any>(null);
  const [show, setShow] = useState('error');
  const [busy, setBusy] = useState(false);
  const yr = year || (Array.isArray(d?.default_year) ? d.default_year[0] : d?.default_year) || '';
  const send = async (mode: 'preview' | 'apply') => {
    if (!file && !text.trim()) return notify('error', 'Choose a spreadsheet or paste a table first.');
    setBusy(true);
    const fields = { mode, year: yr, ...(file ? {} : { text }) };
    const r = file ? await upload(`/results/import/${exam}`, file, fields) : await act(`/results/import/${exam}`, fields);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Could not read that.');
    if (mode === 'preview') { setPv(r); setShow(r.counts?.error ? 'error' : r.counts?.new ? 'new' : 'update'); return; }
    notify('success', `${r.added} added, ${r.updated} updated${r.skipped ? `, ${r.skipped} row(s) skipped` : ''}.`);
    setPv(null); setFile(null); setText('');
  };
  const pick = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-excel', 'text/csv', 'text/comma-separated-values', ...(Platform.OS === 'web' ? [] : ['*/*'])], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    setFile({ uri: a.uri, name: a.name || 'results.xlsx', mimeType: a.mimeType, file: a.file }); setPv(null);
  };
  const LABEL: Record<string, string> = { new: 'New', update: 'Changes', same: 'No change', error: 'Problems' };
  return (
    <PageView p={p}>{() => {
      const c = pv?.counts || {};
      const rows = (pv?.rows || []).filter((r: any) => r.status === show);
      return (
        <>
          <Head title="Import results" sub="From an Excel sheet or a pasted table" />
          {banner}
          <Seg value={exam} onChange={(v) => { setExam(v); setPv(null); }} options={(['waec', 'neco', 'jamb'] as Board[]).map((b) => ({ value: b, label: NAME[b] }))} />
          <Select label="Exam year (when the sheet has none)" value={yr} options={(d.years || []).map((y: any) => (Array.isArray(y) ? { value: y[0], label: `${y[0]} · ${y[1]} session` } : { value: y, label: String(y) }))} onChange={setYear} />
          <Panel icon="download" title="Template" sub={exam === 'jamb' ? 'One row per candidate: total and four subject scores' : 'One row per subject, or one row per student with a column per subject'}>
            <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
              <Button title={exam === 'jamb' ? 'JAMB template' : 'Row per subject'} icon="grid" kind="soft" onPress={() => download(`/results/import/template/${exam}`, `${NAME[exam]} template`)} />
              {exam !== 'jamb' ? <Button title="Row per student" icon="grid" kind="soft" onPress={() => download(withQuery(`/results/import/template/${exam}`, { layout: 'wide' }), `${NAME[exam]} template`)} /> : null}
            </View>
          </Panel>
          <View style={s.card}>
            <Button title={file ? file.name : 'Choose a spreadsheet'} icon="document-attach" kind={file ? 'soft' : 'primary'} onPress={pick} style={{ marginBottom: 8 }} />
            {file ? <Pressable onPress={() => { setFile(null); setPv(null); }}><Text style={{ color: C.brand, fontWeight: '600', marginBottom: 8 }}>Use a pasted table instead</Text></Pressable> : (
              <>
                <Text style={[s.label, { marginTop: 4 }]}>…or paste a table (with its header row)</Text>
                <TextBox value={text} onChange={(v) => { setText(v); setPv(null); }} label="Pasted table" rows={6}
                  placeholder={exam === 'jamb' ? 'student_id,exam_year,total_score,subject1,subject1_score,...' : 'student_id,exam_year,subject,grade\nSTU00001,2025,Mathematics,B2'} />
              </>
            )}
          </View>
          {!pv ? <Button title="Check" icon="eye" busy={busy} onPress={() => send('preview')} /> : (
            <>
              <Tiles hero items={[{ label: 'Results to save', value: c.results ?? 0, tone: 'good' }, { label: 'New', value: c.new ?? 0 }, { label: 'Changes', value: c.update ?? 0 },
                { label: 'Problems', value: c.error ?? 0, tone: c.error ? 'bad' : undefined }]} />
              <Seg value={show} onChange={setShow} options={['new', 'update', 'same', 'error'].map((k) => ({ value: k, label: LABEL[k], count: c[k] || 0 }))} />
              {rows.slice(0, 200).map((r: any) => (
                <View key={r.line} style={[s.card, { paddingVertical: 10 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ flex: 1, fontWeight: '700', color: C.ink }} numberOfLines={1}>{r.student?.name || `Row ${r.line}`}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>row {r.line}{r.year ? ` · ${r.year}` : ''}</Text>
                  </View>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6 }}>
                    {exam === 'jamb' ? <Badge text={`Total ${r.total ?? '–'}`} tint="indigo" /> : null}
                    {(r.items || []).map((it: any, i: number) => (exam === 'jamb'
                      ? <Badge key={i} text={`${it.subject} ${it.value ?? '–'}`} tint="slate" />
                      : <GradeChip key={i} g={it.value} label={`${it.subject}${it.was ? ` (was ${it.was})` : ''}`} />))}
                  </View>
                  {(r.problems || []).map((e: string, i: number) => <Text key={i} style={{ color: C.bad, fontSize: 12.5, marginTop: 3 }}>{e}</Text>)}
                  {(r.notes || []).map((e: string, i: number) => <Text key={'n' + i} style={{ color: C.muted, fontSize: 12.5, marginTop: 3 }}>{e}</Text>)}
                </View>
              ))}
              {!rows.length ? <Blank icon="checkmark-circle-outline" title="Nothing in this group" /> : null}
              <SaveBar text={`${c.results ?? 0} result${c.results === 1 ? '' : 's'} to save`} sub={c.error ? 'Rows with problems are skipped' : `${NAME[exam]} import`}>
                <Button title="Import" icon="cloud-upload" busy={busy} disabled={!c.results} onPress={() => send('apply')} style={{ minHeight: 46 }} />
              </SaveBar>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** WAEC / NECO analysis: one sitting in depth and every sitting compared. */
export function BoardAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/waec/analytics');
  const board = boardOf(p.url);
  const d = p.data;
  const [view, setView] = useState('subjects');
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {}; const yc = d.year_comparison || [];
      const gd = st.grade_distribution || {};
      const subj = [...(st.subject_analysis || [])].sort((a: any, b: any) => b.credit_rate - a.credit_rate);
      return (
        <>
          <Head title={`${NAME[board]} analysis`} sub={d.selected_year ? `${d.selected_year} sitting · ${st.total_students ?? 0} candidates` : 'No results yet'} />
          {(d.years || []).length > 1 ? <Select label="Sitting" value={d.selected_year} options={d.years.map((y: any) => ({ value: y, label: String(y) }))} onChange={(v) => p.go({ year: v })} /> : null}
          {!d.selected_year ? <Blank icon="analytics-outline" title={`No ${NAME[board]} results yet`} /> : (
            <>
              <Tiles hero items={[{ label: 'Credit rate', value: st.overall_credit_rate ?? '–', unit: '%', tone: (st.overall_credit_rate || 0) >= 70 ? 'good' : 'mid' },
                { label: 'Distinction rate', value: st.overall_distinction_rate ?? '–', unit: '%' },
                { label: '5+ credits', value: st.students_with_5_credits ?? 0, sub: `of ${st.total_students ?? 0}` },
                { label: '5 incl. Eng & Maths', value: st.students_with_5_credits_with_english_maths ?? 0, sub: `of ${st.total_students ?? 0}`, tone: 'good' }]} />
              <Panel icon="color-palette" title="Grades" sub={`${st.total_results ?? 0} results in ${st.total_subjects ?? 0} subjects`}>
                <StackBar parts={Object.keys(GRADE_COL).map((g) => ({ label: g, value: gd[g] || 0, color: tfg(GRADE_COL[g]) }))} />
                <Cols bars={Object.keys(GRADE_COL).map((g) => ({ label: g, value: gd[g] || 0, tone: ['A1', 'B2', 'B3'].includes(g) ? 'good' : ['C4', 'C5', 'C6'].includes(g) ? 'mid' : 'bad' }))} />
              </Panel>
              {yc.length > 1 ? (
                <Panel icon="trending-up" title="Sitting by sitting" sub="Credit and distinction rates">
                  <LineChart labels={yc.map((y: any) => String(y.year))} suffix="%" series={[{ name: 'Credit rate', values: yc.map((y: any) => y.credit_rate) },
                    { name: 'Distinction rate', values: yc.map((y: any) => y.distinction_rate), color: tfg('#10b981') }]} />
                  <Text style={{ fontWeight: '700', color: C.ink, marginTop: 10 }}>5 credits incl. English & Maths</Text>
                  <HBars rows={yc} max="auto" label={(r: any) => String(r.year)} value={(r: any) => r['5_credits_eng_maths']} sub={(r: any) => `of ${r.total_students} · ${r['5_credits']} with 5+ credits`} />
                </Panel>
              ) : null}
              <Seg value={view} onChange={setView} options={[{ value: 'subjects', label: 'Subjects', count: subj.length }, { value: 'students', label: 'Students', count: (st.student_stats || []).length }]} />
              {view === 'subjects' ? (
                <Panel icon="book" title="Credit rate by subject" sub="Tap a subject for its grades">
                  <HBars rows={subj} pctSign pm={70} label={(r: any) => r.subject} value={(r: any) => r.credit_rate}
                    sub={(r: any) => `${r.total} sat · ${r.a1_count} A1 · ${r.fail_count} F9`}
                    onRow={(r: any) => navigation.navigate('ExamSubject', { url: withQuery(`/results/${board}/subject/${encodeURIComponent(r.subject)}`, { year: d.selected_year }) })} />
                </Panel>
              ) : (
                <Panel icon="trophy" title="Students" sub="Best average points first (lower is better)">
                  {(st.student_stats || []).map((r: any, i: number) => (
                    <Pressable key={r.student_id} onPress={() => navigation.navigate('ExamStudent', { url: `/results/${board}/student/${r.student_id}` })}
                      style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                      <Text style={{ width: 28, fontWeight: '800', color: tfg(i < 3 ? '#f59e0b' : C.faint) }}>{i + 1}</Text>
                      <View style={{ flex: 1 }}>
                        <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{r.name}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.credit_count} credits · {r.a1_count} A1 · {r.total_subjects} subjects</Text>
                      </View>
                      <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{r.avg_points}</Text>
                      <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 4 }} />
                    </Pressable>
                  ))}
                </Panel>
              )}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}
