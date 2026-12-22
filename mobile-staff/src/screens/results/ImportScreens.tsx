import React, { useEffect, useMemo, useState } from 'react';
import { Platform, Pressable, ScrollView, TextInput, View } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import * as Clipboard from 'expo-clipboard';
import { act, download, upload, useSite, withQuery as withParams } from '../../site';
import { Banner, Blank, Head, PageView, SaveBar, Seg, Select, Tiles, useNotice } from '../../kit';
import { Button, C, Icon, IconBox, IconName, s, Text, Tint } from '../../ui';
import { cameraAllowed } from '../../camera';
import { tbg, tfg, tbd } from '../../theme';

/* Score imports: fill a subject's scores from an Excel template, a photo or
 * PDF of the score sheet, a pasted table, a subject sheet with CA columns, or
 * a whole-class broadsheet of subject totals. Every import is reviewed on the
 * phone (student matches, column mapping, values) before anything is saved. */

const B = '/subjects/scores';
type Kind = 'excel' | 'scan' | 'paste' | 'sheet' | 'broadsheet';
const PATH: Record<Kind, string> = {
  excel: B + '/import', scan: B + '/scan', paste: B + '/paste',
  sheet: B + '/subject-sheet-import', broadsheet: B + '/broadsheet-import',
};
const KIND_OF = (url: string): Kind => {
  const p = url.split('?')[0];
  return (Object.keys(PATH) as Kind[]).find((k) => PATH[k] === p) || 'excel';
};
const METHODS: { kind: Kind; icon: IconName; tint: Tint; title: string; sub: string; needsSubject: boolean }[] = [
  { kind: 'excel', icon: 'document-text-outline', tint: 'green', title: 'Excel template', needsSubject: true,
    sub: 'Download the class sheet, fill it in, upload it back' },
  { kind: 'scan', icon: 'camera-outline', tint: 'indigo', title: 'Photo or PDF of the sheet', needsSubject: true,
    sub: 'Snap the filled score sheet; the scores are read for you' },
  { kind: 'paste', icon: 'clipboard-outline', tint: 'amber', title: 'Paste a table', needsSubject: true,
    sub: 'Copy rows from Excel, Sheets or WhatsApp and paste them' },
  { kind: 'sheet', icon: 'grid-outline', tint: 'sky', title: 'Subject sheet with CA columns', needsSubject: true,
    sub: 'Any Excel/CSV or photo with CA1, CA2, Exam… columns' },
  { kind: 'broadsheet', icon: 'albums-outline', tint: 'rose', title: 'Class broadsheet (totals)', needsSubject: false,
    sub: 'One total per subject; each is split into CA and exam' },
];

const ctxOf = (d: any) => ({ term_id: d?.term_id ?? '', assignment_id: d?.assignment_id ?? '', class_subject_id: d?.class_subject_id ?? '' });
const num = (v: any) => (String(v ?? '').trim() === '' ? null : Number(String(v).replace(',', '.')));
const badVal = (v: any, max?: number) => {
  const n = num(v);
  return n !== null && (!Number.isFinite(n) || n < 0 || (max !== undefined && max !== null && n > max));
};
const studentOpts = (d: any) => (d.students || []).map((st: any) => ({ value: st.id, label: st.name, sub: st.student_id || undefined }));
const nameOf = (list: any[], id: any) => ((list || []).find((x: any) => String(x.id) === String(id)) || {}).name || '';

/** Term, class and (optionally) subject pickers. */
function Pickers({ d, go, subject = true }: { d: any; go: (p: Record<string, any>) => void; subject?: boolean }) {
  return (
    <View style={[s.card, { paddingBottom: 6 }]}>
      <Select label="Term" value={d.term_id ?? ''} options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.name }))}
        onChange={(v) => go({ term_id: v, assignment_id: '', class_subject_id: '' })} />
      <Select label="Class" value={d.assignment_id ?? ''} placeholder="Choose a class…"
        options={(d.assignments || []).map((a: any) => ({ value: a.id, label: a.name }))}
        onChange={(v) => go({ assignment_id: v, class_subject_id: '' })} />
      {subject && d.assignment_id ? (
        <Select label="Subject" value={d.class_subject_id ?? ''} placeholder="Choose a subject…"
          options={(d.class_subjects || []).map((c: any) => ({ value: c.id, label: c.name }))}
          onChange={(v) => go({ class_subject_id: v })} />
      ) : null}
    </View>
  );
}

function Step({ n, title, sub, children }: { n: number; title: string; sub?: string; children?: React.ReactNode }) {
  return (
    <View style={s.card}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: sub || children ? 10 : 0 }}>
        <View style={{ width: 28, height: 28, borderRadius: 14, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
          <Text style={{ color: '#fff', fontWeight: '800' }}>{n}</Text>
        </View>
        <Text style={{ flex: 1, fontSize: 16, fontWeight: '700', color: C.ink }}>{title}</Text>
      </View>
      {sub ? <Text style={{ color: C.muted, fontSize: 13.5, lineHeight: 19, marginBottom: children ? 12 : 0 }}>{sub}</Text> : null}
      {children}
    </View>
  );
}

/** Hub: choose the class and subject once, then how the scores arrive. */
export function ScoreImportsScreen({ navigation, route }: any) {
  const pr = route.params || {};
  const p = useSite(pr.url || withParams(B + '/scan', { term_id: pr.term_id, assignment_id: pr.assignment_id, class_subject_id: pr.class_subject_id }));
  const d = p.data;
  useEffect(() => { // one class or one subject: pick it
    if (!d || p.loading) return;
    if (!d.assignment_id && d.assignments?.length === 1) p.go({ assignment_id: d.assignments[0].id });
    else if (d.assignment_id && !d.class_subject_id && d.class_subjects?.length === 1) p.go({ class_subject_id: d.class_subjects[0].id });
  }, [d]); // eslint-disable-line
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Import scores" sub="Bring in scores you already have, check them, then save" />
        <Pickers d={d} go={p.go} />
        {!d.assignments?.length ? <Blank icon="school-outline" title="No classes" text="You have no classes to enter scores for this term." /> : null}
        {d.assignment_id && !d.class_subjects?.length ? <Banner tone="warn" text="None of your subjects are set up for this class." /> : null}
        {d.assignment_id ? METHODS.map((m) => {
          const off = m.needsSubject && !d.class_subject_id;
          return (
            <Pressable key={m.kind} disabled={off} accessibilityRole="button" accessibilityLabel={m.title}
              onPress={() => navigation.navigate('ScoreImport', { url: withParams(PATH[m.kind], ctxOf(d)) })}
              style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', opacity: off ? 0.45 : pressed ? 0.7 : 1 }]}>
              <IconBox name={m.icon} tint={m.tint} size={44} />
              <View style={{ flex: 1, marginLeft: 14 }}>
                <Text style={{ fontSize: 16, fontWeight: '700', color: C.ink }}>{m.title}</Text>
                <Text style={{ fontSize: 13, color: C.muted, marginTop: 2, lineHeight: 18 }}>{off ? 'Choose a subject first' : m.sub}</Text>
              </View>
              <Icon name="chevron-forward" size={18} color={C.faint} />
            </Pressable>
          );
        }) : null}
        {d.assignment_id ? (
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: 4, marginBottom: 20 }}>
            Nothing is saved until you review the import and tap Save.
          </Text>
        ) : null}
      </>
    )}</PageView>
  );
}

/** One import method: input → review → saved. */
export function ScoreImportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || PATH.excel);
  const kind = KIND_OF(p.url);
  const meta = METHODS.find((m) => m.kind === kind)!;
  const { notify, banner } = useNotice();
  const [review, setReview] = useState<any>(null);
  const [done, setDone] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const [text, setText] = useState('');
  const [src, setSrc] = useState<'file' | 'text'>('file');
  const d = p.data;
  useEffect(() => { setReview(null); setDone(null); }, [p.url]);

  const ctx = ctxOf(d);
  const subjectName = d ? nameOf(d.class_subjects, d.class_subject_id) : '';
  const sub = d ? [nameOf(d.assignments, d.assignment_id), kind !== 'broadsheet' && subjectName, nameOf(d.terms, d.term_id)].filter(Boolean).join(' · ') : '';
  const ready = d && d.assignment_id && (kind === 'broadsheet' || d.class_subject_id);

  const got = (r: any, what: string) => {
    setBusy('');
    if (!r.ok) return notify('error', r.error || `Could not read the ${what}.`);
    if (r.stage === 'review') { setReview(r); return; }
    setDone(r);
  };
  const pickFile = async (types: string[]) => {
    const r = await DocumentPicker.getDocumentAsync({ type: types, copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return null;
    const a: any = r.assets[0];
    return { uri: a.uri, name: a.name || 'upload', mimeType: a.mimeType, file: a.file };
  };
  const send = async (file: any, what = 'file') => {
    if (!file) return;
    setBusy('file');
    got(await upload(withParams(p.url.split('?')[0], ctx), file, ctx), what);
  };
  const photo = async () => {
    if (!(await cameraAllowed('photograph the sheet'))) return;
    const r = await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    send({ uri: a.uri, name: a.fileName || 'sheet.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file }, 'photo');
  };
  const sendText = async () => {
    if (!text.trim()) return notify('error', 'Paste the table first.');
    setBusy('text');
    got(await act(withParams(p.url.split('?')[0], ctx), { ...ctx, [kind === 'paste' ? 'data' : 'csv_text']: text }), 'table');
  };
  const reset = () => { setReview(null); setDone(null); setText(''); };

  const IMG = ['image/*'];
  const SHEET = ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-excel', 'text/csv', 'text/comma-separated-values'];
  const ANY = Platform.OS === 'web' ? [] : ['*/*'];

  return (
    <PageView p={p}>{() => {
      if (done) return (
        <>
          <Head title={meta.title} sub={sub} />
          <Blank icon="checkmark-circle-outline" title="Scores saved" text={done.message || 'The scores were imported.'}>
            {(done.notes || []).map((n: any, i: number) => <Banner key={i} tone={n.tone === 'error' ? 'error' : 'warn'} text={n.text || String(n)} />)}
            <Button title="Open score entry" icon="create-outline" onPress={() => navigation.navigate('Scores')} style={{ marginTop: 12 }} />
            <Button title="Import another" icon="refresh" kind="ghost" onPress={reset} style={{ marginTop: 10 }} />
          </Blank>
        </>
      );
      if (review) {
        const props = { r: review, ctx, notify, onSaved: (x: any) => { setReview(null); setDone(x); }, onBack: () => setReview(null) };
        return (
          <>
            <Head title="Check the import" sub={sub} />
            {banner}
            {(review.notes || []).map((n: any, i: number) => <Banner key={i} tone={n.tone === 'error' ? 'error' : n.tone === 'success' ? 'success' : 'warn'} text={n.text || String(n)} />)}
            {kind === 'scan' || kind === 'paste' ? <RowsReview {...props} /> : <TableReview {...props} kind={kind} />}
          </>
        );
      }
      return (
        <>
          <Head title={meta.title} sub={sub || meta.sub} />
          {banner}
          <Pickers d={d} go={p.go} subject={kind !== 'broadsheet'} />
          {!ready ? <Blank icon="funnel-outline" title={kind === 'broadsheet' ? 'Choose a class' : 'Choose a class and subject'} text="Pick where the scores go, then add them." /> : null}

          {ready && kind === 'excel' ? (
            <>
              <Step n={1} title="Get the template" sub="A sheet with this class's students and the right columns (CA1, CA2, Exam…) for this subject.">
                <Button title="Download template" icon="download-outline" kind="soft" busy={busy === 'tpl'}
                  onPress={async () => { setBusy('tpl'); await download(withParams(B + '/import/template', ctx), 'Score template'); setBusy(''); }} />
              </Step>
              <Step n={2} title="Fill it in" sub="Type each student's scores. Leave a cell empty to keep what is saved already. Don't rename the columns." />
              <Step n={3} title="Upload it back" sub="Scores are checked against each column's maximum as they are saved.">
                <Button title="Choose the filled file" icon="cloud-upload-outline" busy={busy === 'file'}
                  onPress={async () => send(await pickFile([...SHEET, ...ANY]))} />
              </Step>
            </>
          ) : null}

          {ready && kind === 'scan' ? (
            <>
              {!d.vision_on ? <Banner tone="info" text="Printed or neatly typed sheets read best. Handwriting reading needs AI vision turned on in Settings." /> : null}
              <Step n={1} title="Photograph the sheet" sub="Lay it flat in good light and fill the frame with the table. A PDF works too.">
                <View style={{ gap: 10 }}>
                  {Platform.OS !== 'web' ? <Button title="Take a photo" icon="camera" busy={busy === 'file'} onPress={photo} /> : null}
                  <Button title="Choose a photo or PDF" icon="images-outline" kind={Platform.OS !== 'web' ? 'soft' : 'primary'} busy={busy === 'file'}
                    onPress={async () => send(await pickFile([...IMG, 'application/pdf', ...ANY]), 'photo')} />
                </View>
              </Step>
              <Step n={2} title="Check and save" sub="You'll match each row to a student and fix any score before saving." />
            </>
          ) : null}

          {ready && kind === 'paste' ? (
            <>
              <Step n={1} title="Paste the rows" sub="One student per line: name or admission number first, then the scores in this order (tabs, commas or spaces between them):">
                <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
                  {(d.columns || []).map((c: any) => (
                    <View key={c.id} style={{ paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999, backgroundColor: C.soft }}>
                      <Text style={{ color: C.brand, fontWeight: '700', fontSize: 13 }}>{c.name} /{c.max}</Text>
                    </View>
                  ))}
                </ScrollView>
                <TextInput value={text} onChangeText={setText} multiline placeholder={'Okoro Amaka\t4\t5\t3\t…\nDEMO002\t5\t4\t4\t…'}
                  placeholderTextColor={C.faint} accessibilityLabel="Pasted rows" textAlignVertical="top"
                  style={[s.inputWrap, { minHeight: 170, paddingTop: 12, fontSize: 14.5, color: C.ink, fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace' }]} />
                <Button title="Read the rows" icon="arrow-forward" busy={busy === 'text'} onPress={sendText} style={{ marginTop: 12 }} />
              </Step>
            </>
          ) : null}

          {ready && (kind === 'sheet' || kind === 'broadsheet') ? (
            <>
              {kind === 'broadsheet' ? (
                <Banner tone="info" text="Use this for subject totals (e.g. Maths 72). Each total is split into this term's CA and exam columns. For separate CA columns use “Subject sheet”." />
              ) : null}
              {kind === 'broadsheet' ? (
                <Seg value={src} onChange={setSrc} options={[{ value: 'file', label: 'File or photo' }, { value: 'text', label: 'Paste CSV' }]} />
              ) : null}
              {src === 'file' || kind === 'sheet' ? (
                <Step n={1} title="Choose the sheet" sub="Excel or CSV with a header row and one row per student. A clear photo of the sheet also works.">
                  <View style={{ gap: 10 }}>
                    <Button title="Choose Excel or CSV" icon="document-outline" busy={busy === 'file'} onPress={async () => send(await pickFile([...SHEET, ...ANY]))} />
                    <Button title="Choose a photo" icon="image-outline" kind="soft" busy={busy === 'file'} onPress={async () => send(await pickFile([...IMG, ...ANY]), 'photo')} />
                  </View>
                </Step>
              ) : (
                <Step n={1} title="Paste the broadsheet" sub="CSV with a header row: Name, then one column per subject.">
                  <TextInput value={text} onChangeText={setText} multiline placeholder={'Name,Mathematics,English\nOkoro Amaka,72,65'}
                    placeholderTextColor={C.faint} accessibilityLabel="Broadsheet CSV" textAlignVertical="top"
                    style={[s.inputWrap, { minHeight: 150, paddingTop: 12, fontSize: 14.5, color: C.ink }]} />
                  <Button title="Read the table" icon="arrow-forward" busy={busy === 'text'} onPress={sendText} style={{ marginTop: 12 }} />
                  {d.ai_prompt ? (
                    <Button title="Copy AI prompt" icon="sparkles-outline" kind="ghost" style={{ marginTop: 10 }}
                      onPress={async () => { await Clipboard.setStringAsync(d.ai_prompt); notify('success', 'Prompt copied. Paste it with a photo of the broadsheet into an AI chat, then paste the CSV it gives you here.'); }} />
                  ) : null}
                </Step>
              )}
              <Step n={2} title="Map and check" sub={kind === 'broadsheet' ? 'Match each column to a subject and each row to a student.' : 'Match each column to CA1, CA2, Exam… and each row to a student.'} />
            </>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** A small score box that goes red when the value is out of range. */
function Cell({ value, max, label, onChange, flagged, width = 58 }: { value: any; max?: number; label: string; onChange: (v: string) => void; flagged?: boolean; width?: number }) {
  const bad = badVal(value, max);
  return (
    <TextInput value={value == null ? '' : String(value)} onChangeText={onChange} keyboardType="decimal-pad" selectTextOnFocus
      accessibilityLabel={label} placeholder="—" placeholderTextColor={C.faint}
      style={{ width, height: 40, borderRadius: 10, borderWidth: 1.5, textAlign: 'center', fontSize: 15, color: C.ink,
        borderColor: tbd(bad ? C.bad : flagged ? C.warn : C.line), backgroundColor: tbg(bad ? '#fff1f2' : flagged ? '#fffbeb' : '#fff') }} />
  );
}

/** Scan / paste review: rows already split into this subject's columns. */
function RowsReview({ r, ctx, notify, onSaved, onBack }: any) {
  const cols: any[] = r.columns || [];
  const [rows, setRows] = useState<any[]>(() => (r.rows || []).map((x: any) => ({ ...x, cells: { ...(x.cells || {}) }, student: x.matched_id || '' })));
  const [only, setOnly] = useState<'all' | 'todo'>('all');
  const [busy, setBusy] = useState(false);
  const opts = useMemo(() => studentOpts(r), [r]);
  const rowBad = (x: any) => cols.some((c) => badVal(x.cells[c.id], c.max));
  const used: Record<string, number> = {};
  rows.forEach((x) => { if (x.student) used[x.student] = (used[x.student] || 0) + 1; });
  const todo = (x: any) => !x.student || rowBad(x) || used[x.student] > 1;
  const matched = rows.filter((x) => x.student).length;
  const issues = rows.filter(todo).length;
  const set = (i: number, patch: any) => setRows((rs) => rs.map((x, j) => (j === i ? { ...x, ...patch } : x)));
  const save = async () => {
    if (rows.some((x) => x.student && rowBad(x))) return notify('error', 'Some scores are above the column maximum (in red). Fix them first.');
    if (Object.values(used).some((n) => n > 1)) return notify('error', 'Two rows are matched to the same student. Change one of them.');
    if (!matched) return notify('error', 'Match at least one row to a student.');
    setBusy(true);
    const f: Record<string, any> = { ...ctx, row_count: rows.length };
    rows.forEach((x, i) => {
      f[`student_${i}`] = x.student || ''; f[`rowname_${i}`] = x.name || ''; f[`studentnum_${i}`] = x.student_num || '';
      // a skipped row sends no scores (the website would warn they were dropped)
      cols.forEach((c) => { f[`cell_${i}_${c.id}`] = x.student ? (x.cells[c.id] ?? '') : ''; });
    });
    const res = await act(B + '/scan/save', f);
    setBusy(false);
    if (res.ok) onSaved(res);
    else if (/^Saved 0 scores\.\s*$/.test(res.error || '')) notify('info', 'Nothing changed: these scores are already saved.');
    else notify('error', res.error || 'Could not save.');
  };
  return (
    <>
      <Tiles hero items={[{ label: 'Rows read', value: rows.length }, { label: 'Matched', value: matched, tone: 'good' },
        { label: 'Need a look', value: issues, tone: issues ? 'mid' : 'good' }]} />
      <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All rows', count: rows.length }, { value: 'todo', label: 'Need a look', count: issues }]} />
      {rows.map((x, i) => (only === 'todo' && !todo(x)) ? null : (
        <View key={i} style={[s.card, { paddingBottom: 10 }]}>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
            <Text style={{ color: C.faint, fontWeight: '700', marginRight: 8 }}>{i + 1}</Text>
            <Text style={{ flex: 1, color: C.slate, fontSize: 13.5 }} numberOfLines={1}>On the sheet: <Text style={{ fontWeight: '700', color: C.ink }}>{x.name || '—'}</Text>{x.student_num ? ` · ${x.student_num}` : ''}</Text>
            {!x.student ? <Icon name="alert-circle" size={18} color={C.warn} /> : used[x.student] > 1 ? <Icon name="copy" size={18} color={C.bad} /> : <Icon name="checkmark-circle" size={18} color={C.good} />}
          </View>
          <Select value={x.student} options={opts} blank="Skip this row" placeholder="Match a student…" onChange={(v) => set(i, { student: v })} style={{ marginBottom: 10 }} />
          <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
            {cols.map((c) => (
              <View key={c.id} style={{ alignItems: 'center' }}>
                <Text style={{ fontSize: 11.5, color: C.muted, fontWeight: '700', marginBottom: 3 }}>{c.name} /{c.max}</Text>
                <Cell value={x.cells[c.id]} max={c.max} label={`${x.name} ${c.name}`} onChange={(v) => set(i, { cells: { ...x.cells, [c.id]: v } })} />
              </View>
            ))}
          </ScrollView>
        </View>
      ))}
      {!rows.length ? <Blank icon="document-outline" title="No rows found" text="Nothing that looks like a student row was read. Try a clearer photo or paste again." /> : null}
      <SaveBar text={rows.some((x) => x.student && rowBad(x)) ? 'Fix the scores in red' : `${matched} of ${rows.length} matched`} sub="Skipped rows aren't saved">
        <Button title="Back" kind="ghost" onPress={onBack} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Save scores" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    </>
  );
}

/** Broadsheet / subject-sheet review: map each column, match each row. */
function TableReview({ r, ctx, notify, onSaved, onBack, kind }: any) {
  const headers: string[] = r.headers || [];
  const broadsheet = kind === 'broadsheet';
  // mapping targets: subjects (totals) or this subject's assessment columns
  const targets: { id: any; name: string; max?: number }[] = broadsheet
    ? (r.class_subjects || []).map((c: any) => {
      const comps = r.subject_components?.[String(c.id)]?.components || [];
      return { id: c.id, name: c.name, max: comps.length ? comps.reduce((a: number, x: any) => a + (Number(x.max) || 0), 0) : 100 };
    })
    : (r.components || []).map((c: any) => ({ id: c.id, name: c.name, max: c.max }));
  const [nameCol, setNameCol] = useState<number>(Number(r.name_col ?? 0));
  const [map, setMap] = useState<any[]>(() => headers.map((_, i) => (r.col_map || [])[i] ?? ''));
  const [rows, setRows] = useState<string[][]>(() => (r.rows || []).map((x: any[]) => headers.map((_, i) => (x[i] == null ? '' : String(x[i])))));
  const [who, setWho] = useState<any[]>(() => (r.rows || []).map((_: any, i: number) => (r.matched_ids || [])[i] || ''));
  const [busy, setBusy] = useState(false);
  const [mapOpen, setMapOpen] = useState(true);
  const opts = useMemo(() => studentOpts(r), [r]);
  const flags = r.cell_flags || {};
  const mapped = headers.map((_, i) => i).filter((i) => i !== nameCol && map[i] !== '' && map[i] != null);
  const tOf = (i: number) => targets.find((t) => String(t.id) === String(map[i]));
  const dup = mapped.some((i) => mapped.some((j) => j !== i && String(map[j]) === String(map[i])));
  const used: Record<string, number> = {};
  who.forEach((w) => { if (w) used[w] = (used[w] || 0) + 1; });
  const rowBad = (ri: number) => mapped.some((ci) => badVal(rows[ri][ci], tOf(ci)?.max));
  const matched = who.filter(Boolean).length;
  const save = async () => {
    if (!mapped.length) return notify('error', `Map at least one column to ${broadsheet ? 'a subject' : 'an assessment'}.`);
    if (dup) return notify('error', 'Two columns are mapped to the same target. Change one of them.');
    if (who.some((w, ri) => w && rowBad(ri))) return notify('error', 'Some values are above the maximum or not numbers (in red).');
    if (Object.values(used).some((n) => n > 1)) return notify('error', 'Two rows are matched to the same student.');
    if (!matched) return notify('error', 'Match at least one row to a student.');
    const payload = rows.map((x, ri) => ({ student_id: who[ri] ? Number(who[ri]) : null,
      cells: Object.fromEntries(mapped.filter((ci) => String(x[ci]).trim() !== '').map((ci) => [String(map[ci]), String(x[ci]).trim().replace(',', '.')])) }))
      .filter((x) => x.student_id && Object.keys(x.cells).length);
    setBusy(true);
    const res = await act(B + (broadsheet ? '/broadsheet-import/save' : '/subject-sheet-import/save'), { ...ctx, payload: JSON.stringify(payload) });
    setBusy(false);
    if (res.ok) onSaved(res); else notify('error', res.error || 'Could not save.');
  };
  const targetOpts = targets.map((t) => ({ value: t.id, label: t.name, sub: t.max ? `out of ${t.max}` : undefined }));
  return (
    <>
      <Tiles items={[{ label: 'Rows', value: rows.length }, { label: 'Matched', value: matched, tone: 'good' },
        { label: 'Columns used', value: mapped.length, tone: mapped.length ? 'good' : 'mid' },
        r.review_count ? { label: 'Unsure cells', value: r.review_count, tone: 'mid' } : null]} />
      <View style={s.card}>
        <Pressable onPress={() => setMapOpen(!mapOpen)} style={{ flexDirection: 'row', alignItems: 'center' }} accessibilityRole="button">
          <Icon name="git-compare-outline" size={20} color={C.brand} style={{ marginRight: 8 }} />
          <Text style={{ flex: 1, fontSize: 16, fontWeight: '700', color: C.ink }}>Columns</Text>
          <Text style={{ color: C.muted, marginRight: 6 }}>{mapped.length} mapped</Text>
          <Icon name={mapOpen ? 'chevron-up' : 'chevron-down'} size={18} color={C.muted} />
        </Pressable>
        {mapOpen ? (
          <View style={{ marginTop: 12 }}>
            <Select label="Student names are in" value={nameCol} options={headers.map((h, i) => ({ value: i, label: h || `Column ${i + 1}` }))}
              onChange={(v) => setNameCol(Number(v))} />
            {headers.map((h, i) => i === nameCol ? null : (
              <Select key={i} label={`“${h || `Column ${i + 1}`}” goes to`} value={map[i] ?? ''} options={targetOpts} blank="Ignore this column"
                onChange={(v) => setMap((m) => m.map((x, j) => (j === i ? v : x)))} />
            ))}
            {dup ? <Text style={{ color: C.bad, fontSize: 13 }}>Two columns point to the same {broadsheet ? 'subject' : 'assessment'}.</Text> : null}
          </View>
        ) : null}
      </View>
      {rows.map((x, ri) => (
        <View key={ri} style={[s.card, { paddingBottom: 10 }]}>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
            <Text style={{ color: C.faint, fontWeight: '700', marginRight: 8 }}>{ri + 1}</Text>
            <Text style={{ flex: 1, color: C.slate, fontSize: 13.5 }} numberOfLines={1}>On the sheet: <Text style={{ fontWeight: '700', color: C.ink }}>{x[nameCol] || '—'}</Text></Text>
            {!who[ri] ? <Icon name="alert-circle" size={18} color={C.warn} /> : used[who[ri]] > 1 ? <Icon name="copy" size={18} color={C.bad} /> : <Icon name="checkmark-circle" size={18} color={C.good} />}
          </View>
          <Select value={who[ri]} options={opts} blank="Skip this row" placeholder="Match a student…" style={{ marginBottom: 10 }}
            onChange={(v) => setWho((w) => w.map((y, j) => (j === ri ? v : y)))} />
          {mapped.length ? (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: 6 }}>
              {mapped.map((ci) => {
                const t = tOf(ci);
                return (
                  <View key={ci} style={{ alignItems: 'center' }}>
                    <Text style={{ fontSize: 11.5, color: C.muted, fontWeight: '700', marginBottom: 3, maxWidth: 84 }} numberOfLines={1}>{t?.name}{t?.max ? ` /${t.max}` : ''}</Text>
                    <Cell value={x[ci]} max={t?.max} label={`${x[nameCol]} ${t?.name}`} flagged={!!flags[`${ri},${ci}`]} width={broadsheet ? 72 : 58}
                      onChange={(v) => setRows((rs) => rs.map((y, j) => (j === ri ? y.map((z, k) => (k === ci ? v : z)) : y)))} />
                  </View>
                );
              })}
            </ScrollView>
          ) : <Text style={{ color: C.muted, fontSize: 13 }}>Map a column above to see its values.</Text>}
        </View>
      ))}
      {!rows.length ? <Blank icon="document-outline" title="No rows found" text="The sheet had a header but no student rows." /> : null}
      <SaveBar text={who.some((w, ri) => w && rowBad(ri)) ? 'Fix the values in red' : `${matched} of ${rows.length} matched`} sub={broadsheet ? 'Totals split into CA and exam' : "Skipped rows aren't saved"}>
        <Button title="Back" kind="ghost" onPress={onBack} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Save scores" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    </>
  );
}


