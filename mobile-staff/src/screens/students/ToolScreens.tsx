// Student tools: the trash (restore / delete for good), adding or updating
// students from a pasted list (with an AI prompt for photos of registers),
// importing passport photos from a .zip, and exporting the list.
import React, { useEffect, useMemo, useState } from 'react';
import { ActivityIndicator, Image, Pressable, TextInput, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import * as DocumentPicker from 'expo-document-picker';
import { api, authImage, prefs } from '../../api';
import { confirm } from '../../confirm';
import { act, actJson, canWrite, download, upload, withQuery } from '../../site';
import { Banner, Check, PageView, Search, Seg, Select, Sheet } from '../../kit';
import { Button, C, F, Field, Icon, Loading, s, Screen, Text } from '../../ui';
import { useSite } from '../../site';
import { Chip, ChoiceChips, StudentPhoto } from './common';
import { tbg, tfg, tbd } from '../../theme';

// ── Trash ────────────────────────────────────────────────────────────────
export function StudentsTrashScreen({ route, navigation }: any) {
  const p = useSite<any>(route.params?.url || '/students/trash');
  const [q, setQ] = useState('');
  const [sel, setSel] = useState<Set<number>>(new Set());
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const d = p.data;
  const list: any[] = useMemo(() => {
    const t = q.trim().toLowerCase();
    return (d?.students || []).filter((x: any) => !t || `${x.full_name} ${x.student_id} ${x.last_class}`.toLowerCase().includes(t));
  }, [d, q]);
  const canRestore = d && canWrite(d, 'restore');
  const canPurge = d && canWrite(d, 'purge');
  const run = async (url: string, fields: any, ok: string) => {
    setBusy(true);
    const r = await act(url, fields);
    setBusy(false);
    if (!r.ok || r.error) { setMsg({ tone: 'error', text: r.error || 'That did not work.' }); return; }
    setMsg({ tone: 'success', text: r.message || ok }); setSel(new Set()); p.refresh();
  };
  const ids = [...sel];
  return (
    <PageView p={p} footer={() => ids.length ? (
      <View style={{ flexDirection: 'row', gap: 10, padding: 14, backgroundColor: tbg('#fff'), borderTopWidth: 1, borderTopColor: C.line }}>
        {canPurge ? <Button kind="danger" title="Delete for good" busy={busy} style={{ flex: 1 }} onPress={async () => {
          if (await confirm('Delete for good', `Permanently delete ${ids.length} student(s) and all their records? This cannot be undone.`, 'Delete')) run(d.urls.bulk_purge, { student_ids: ids }, 'Deleted for good.');
        }} /> : null}
        {canRestore ? <Button title={`Restore ${ids.length}`} icon="arrow-undo" busy={busy} style={{ flex: 1 }} onPress={() => run(d.urls.bulk_restore, { student_ids: ids }, 'Restored.')} /> : null}
      </View>
    ) : null}>
      {() => (
        <>
          <Text style={{ fontFamily: F.head, fontSize: 20, color: C.ink }}>Deleted students</Text>
          <Text style={{ color: C.muted, marginBottom: 12 }}>Restore puts a student back on the list with all their records.</Text>
          {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
          {(d.students || []).length > 6 ? <Search value={q} onChange={setQ} placeholder="Search the trash" /> : null}
          {!list.length ? (
            <View style={[s.card, { alignItems: 'center', paddingVertical: 30 }]}>
              <Icon name="archive-outline" size={34} color={C.faint} />
              <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink, marginTop: 10 }}>{q ? 'Nothing matches' : 'The trash is empty'}</Text>
            </View>
          ) : list.map((x) => {
            const on = sel.has(x.id);
            return (
              <Pressable key={x.id} onPress={() => (canRestore || canPurge) && setSel((o) => { const n = new Set(o); if (n.has(x.id)) n.delete(x.id); else n.add(x.id); return n; })}
                style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 8, padding: 12, borderWidth: 1, borderColor: tbd(on ? '#c7d2fe' : 'transparent'), backgroundColor: tbg(on ? '#eef2ff' : '#fff') }]}>
                {canRestore || canPurge ? <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} /> : null}
                <StudentPhoto id={x.id} photo={x.photo_url} name={x.full_name} gender={x.gender} size={42} />
                <View style={{ flex: 1, marginLeft: 12 }}>
                  <Text style={{ fontFamily: F.bold, color: C.ink }}>{x.full_name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{[x.student_id, x.last_class, x.last_session].filter(Boolean).join(' · ')}</Text>
                  <Text style={{ color: C.faint, fontSize: 12 }}>Deleted {x.deleted_on}{x.deleted_by ? ` by ${x.deleted_by}` : ''}</Text>
                </View>
                {canRestore ? (
                  <Pressable onPress={() => run(x.restore_url, {}, `${x.full_name} restored.`)} hitSlop={8} accessibilityLabel={`Restore ${x.full_name}`}
                    style={{ paddingHorizontal: 10, paddingVertical: 6, backgroundColor: tbg('#eef2ff'), borderRadius: 10 }}>
                    <Text style={{ color: C.brand, fontWeight: '700', fontSize: 13 }}>Restore</Text>
                  </Pressable>
                ) : null}
              </Pressable>
            );
          })}
          {list.length > 1 && (canRestore || canPurge) ? (
            <Pressable onPress={() => setSel(list.every((x) => sel.has(x.id)) ? new Set() : new Set(list.map((x) => x.id)))} style={{ paddingVertical: 10 }}>
              <Text style={{ color: C.brand, fontWeight: '700', textAlign: 'center' }}>{list.every((x) => sel.has(x.id)) ? 'Unselect all' : `Select all ${list.length}`}</Text>
            </Pressable>
          ) : null}
        </>
      )}
    </PageView>
  );
}

// ── Paste import (new students) ──────────────────────────────────────────
const AI_PROMPT = `Read this class list / admission register. Output the students as comma-separated values (CSV):
- First line = the column headings, then one line per student.
- Use ONLY these headings, and only for columns that actually appear in the source: Surname, First Name, Middle Name, Gender, Date of Birth, Religion, Home Address, Hobbies, Stream, JAMB Target, WAEC Subjects, JAMB Subjects, NIN, WAEC Reg Number, NECO Reg Number, JAMB Reg Number, JAMB Profile Code, Parent Phone, Parent Name, Relationship.
- Dates as YYYY-MM-DD. Gender as Male or Female. Stream as Science, Arts or Commercial. WAEC/JAMB subjects separated by semicolons.
- One student per line. No numbering, no totals, no extra text, no code block.
Example:
Surname, First Name, Gender, Date of Birth
Okafor, Chidi, Male, 2008-05-12
Bello, Aisha, Female, 2009-01-30`;
const FIELD_LABELS: Record<string, string> = {
  surname: 'Surname', first_name: 'First name', middle_name: 'Middle name', full_name: 'Full name', gender: 'Gender', date_of_birth: 'Date of birth',
  religion: 'Religion', home_address: 'Home address', hobbies: 'Hobbies', stream: 'Stream', jamb_target: 'JAMB target', student_id: 'Student ID',
  waec_subjects: 'WAEC subjects', jamb_subjects: 'JAMB subjects', phone_number: 'Parent phone', contact_name: 'Parent name', relationship: 'Relationship',
  dob: 'Date of birth', address: 'Home address', parent_phone: 'Parent phone', parent_name: 'Parent name', parent_rel: 'Relationship',
  mother_name: 'Mother name', mother_phone: 'Mother phone', father_name: 'Father name', father_phone: 'Father phone', nin: 'NIN',
  jamb_reg_number: 'JAMB reg.', jamb_profile_code: 'JAMB profile code', waec_reg_number: 'WAEC reg.', serial_number: 'WAEC serial',
  waec_epin: 'WAEC e-PIN', neco_reg_number: 'NECO reg.', neco_epin: 'NECO token',
};

function PasteBox({ value, onChange, placeholder }: { value: string; onChange: (v: string) => void; placeholder: string }) {
  return (
    <>
      <TextInput multiline value={value} onChangeText={onChange} placeholder={placeholder} placeholderTextColor={C.faint} autoCorrect={false} autoCapitalize="none"
        style={[s.inputWrap, { minHeight: 170, textAlignVertical: 'top', paddingTop: 12, fontFamily: 'monospace', fontSize: 13.5, color: C.ink, marginBottom: 8 }]} />
      <View style={{ flexDirection: 'row', gap: 8, marginBottom: 12 }}>
        <Button kind="soft" icon="clipboard-outline" title="Paste" style={{ flex: 1, paddingVertical: 10 }} onPress={async () => onChange((await Clipboard.getStringAsync()) || value)} />
        {value ? <Button kind="ghost" title="Clear" style={{ flex: 1, paddingVertical: 10 }} onPress={() => onChange('')} /> : null}
      </View>
    </>
  );
}
function AiHelp({ prompt }: { prompt: string }) {
  const [open, setOpen] = useState(false);
  const [copied, setCopied] = useState(false);
  return (
    <View style={[s.card, { marginBottom: 12, backgroundColor: tbg('#f5f3ff') }]}>
      <Pressable onPress={() => setOpen(!open)} style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Icon name="sparkles" size={18} color={C.violet} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, fontFamily: F.bold, color: C.ink }}>No spreadsheet? Use a photo</Text>
        <Icon name={open ? 'chevron-up' : 'chevron-down'} size={18} color={C.muted} />
      </Pressable>
      {open ? (
        <>
          <Text style={{ color: C.slate, marginTop: 8, lineHeight: 20 }}>Send a photo of the class list to any AI chat (Claude, Gemini, ChatGPT…) with this prompt, then paste its answer below.</Text>
          <Text style={{ fontFamily: 'monospace', fontSize: 12, color: C.slate, backgroundColor: tbg('#fff'), borderRadius: 10, padding: 10, marginTop: 8 }} selectable>{prompt}</Text>
          <Button kind="soft" icon={copied ? 'checkmark' : 'copy-outline'} title={copied ? 'Copied' : 'Copy the prompt'} style={{ marginTop: 10 }}
            onPress={async () => { await Clipboard.setStringAsync(prompt); setCopied(true); setTimeout(() => setCopied(false), 2000); }} />
        </>
      ) : null}
    </View>
  );
}
function Results({ n, label, messages, onDone }: { n: number; label: string; messages: string[]; onDone: () => void }) {
  return (
    <View style={[s.card, { alignItems: 'center', paddingVertical: 24 }]}>
      <Icon name="checkmark-circle" size={48} color={C.good} />
      <Text style={{ fontFamily: F.head, fontSize: 20, color: C.ink, marginTop: 8 }}>{n} {label}</Text>
      {messages.length ? (
        <View style={{ alignSelf: 'stretch', marginTop: 12, backgroundColor: tbg('#f8fafc'), borderRadius: 12, padding: 10 }}>
          {messages.slice(0, 40).map((m, i) => <Text key={i} style={{ color: C.slate, fontSize: 13, marginBottom: 3 }}>• {m}</Text>)}
        </View>
      ) : null}
      <Button title="Done — back to students" style={{ marginTop: 16, alignSelf: 'stretch' }} onPress={onDone} />
    </View>
  );
}

export function StudentsPasteScreen({ route, navigation }: any) {
  const given = route.params?.url && !/tool=paste/.test(route.params.url) ? route.params.url : '';
  const [url, setUrl] = useState(given || '/students/import');
  const [enrol, setEnrol] = useState<any>(route.params?.enrolment);
  const [text, setText] = useState('');
  const [caa, setCaa] = useState(enrol?.default_id ? String(enrol.default_id) : '');
  // Opened from the menu: get the class list (and the import link) first.
  useEffect(() => {
    if (route.params?.enrolment) return;
    api.site('/api/students', { per_page: 1 }).then((d: any) => {
      if (d.import_url) setUrl(d.import_url);
      setEnrol(d.enrolment);
      if (d.enrolment?.default_id) setCaa(String(d.enrolment.default_id));
    }).catch(() => null);
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const [preview, setPreview] = useState<any>(null);
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const doPreview = async () => {
    setErr(''); setBusy(true);
    const r = await actJson(url, { text });
    setBusy(false);
    if (r.ok) setPreview(r); else { setPreview(null); setErr(r.error || 'Could not read that text.'); }
  };
  const doImport = async () => {
    setErr(''); setBusy(true);
    const r = await actJson(url, { text, commit: '1', class_arm_assignment_id: caa || '' });
    setBusy(false);
    if (r.ok) setResult(r); else setErr(r.error || 'Import failed.');
  };
  const rows: any[] = preview?.rows || [];
  const problems = rows.filter((r) => r.error || r.warn);
  return (
    <Screen>
      {err ? <Banner tone="error" text={err} onClose={() => setErr('')} /> : null}
      {result ? <Results n={result.created || 0} label={`student${result.created === 1 ? '' : 's'} added`} messages={result.messages || []} onDone={() => navigation.goBack()} />
      : !preview ? (
        <>
          <Text style={{ fontFamily: F.head, fontSize: 20, color: C.ink }}>Add students from a list</Text>
          <Text style={{ color: C.muted, marginTop: 4, marginBottom: 12, lineHeight: 20 }}>
            Copy rows from a spreadsheet or type them. The first line is the headings, e.g. Surname, First Name, Gender. Commas or tabs both work.</Text>
          <AiHelp prompt={AI_PROMPT} />
          <PasteBox value={text} onChange={setText} placeholder={'Surname, First Name, Gender\nOkafor, Chidi, Male\nBello, Aisha, Female'} />
          <Button title="Check the list" icon="eye-outline" busy={busy} disabled={!text.trim()} onPress={doPreview} />
          <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 12, lineHeight: 18 }}>
            Headings it knows: Surname, First Name, Middle Name, Full Name, Gender, Date of Birth, Religion, Home Address, Hobbies, Stream, JAMB Target,
            WAEC Subjects, JAMB Subjects, Parent Phone, Parent Name, Relationship, Father/Mother Name and Phone, NIN, WAEC/NECO/JAMB numbers.</Text>
        </>
      ) : (
        <>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 6 }}>
            <Chip text={`${preview.valid} ready`} tint="green" />
            {problems.length ? <Chip text={`${problems.length} to check`} tint="amber" /> : null}
            <Chip text={`${preview.total} rows`} tint="slate" />
          </View>
          <Text style={{ color: C.slate, marginBottom: 10 }}><Text style={{ fontFamily: F.bold }}>Columns found: </Text>{(preview.recognised || []).map((k: string) => FIELD_LABELS[k] || k).join(', ') || '—'}
            {(preview.ignored || []).length ? <Text style={{ color: C.muted }}>{'\n'}Ignored: {preview.ignored.join(', ')}</Text> : null}</Text>
          {enrol?.has_classes ? (
            <Select label={`Put them in a class (${enrol.term_label})`} value={caa} blank="Don't place in a class"
              options={(enrol.classes || []).map((c: any) => ({ value: String(c.id), label: c.label }))} onChange={(v) => setCaa(String(v))} />
          ) : null}
          <View style={[s.card, { padding: 0, marginBottom: 12 }]}>
            {rows.slice(0, 200).map((r) => (
              <View key={r.row} style={{ flexDirection: 'row', padding: 11, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9'), backgroundColor: tbg(r.error || r.warn ? '#fffbeb' : '#fff') }}>
                <Text style={{ width: 30, color: C.faint }}>{r.row}</Text>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.bold, color: C.ink }}>{r.name || '—'}</Text>
                  {r.details ? <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>{Object.entries(r.details).filter(([, v]) => v).map(([k, v]) => `${FIELD_LABELS[k] || k}: ${v}`).join(' · ')}</Text> : null}
                  {r.error || r.warn ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5, marginTop: 2 }}>{r.error || r.warn}</Text> : null}
                </View>
              </View>
            ))}
          </View>
          <View style={{ flexDirection: 'row', gap: 10 }}>
            <Button kind="ghost" title="Edit the list" style={{ flex: 1 }} onPress={() => setPreview(null)} />
            <Button title={`Add ${preview.valid}`} icon="person-add" busy={busy} disabled={!preview.valid} style={{ flex: 1.4 }} onPress={doImport} />
          </View>
        </>
      )}
    </Screen>
  );
}

// ── Paste update (existing students) ─────────────────────────────────────
const GROUPS: { label: string; fields: { h: string; ex: string; rule?: string; fix?: boolean }[] }[] = [
  { label: 'Personal', fields: [{ h: 'Middle Name', ex: 'Ada' }, { h: 'Gender', ex: 'Male', rule: 'Gender is Male or Female.' },
    { h: 'Date of Birth', ex: '14/03/2010', rule: 'Date of Birth as DD/MM/YYYY.' },
    { h: 'Religion', ex: 'Christianity', rule: 'Religion is one of: Christianity, Islam, Traditional, Others.' },
    { h: 'Home Address', ex: '"12 Aba Road, Benin"' }, { h: 'Hobbies', ex: 'Football' }] },
  { label: 'Parents', fields: [{ h: 'Father Name', ex: 'Mr Emeka Okafor' },
    { h: 'Father Phone', ex: '08011112222', rule: 'Phone numbers are exactly 11 digits (e.g. 08011112222), no spaces or +234.' },
    { h: 'Mother Name', ex: 'Mrs Ngozi Okafor' },
    { h: 'Mother Phone', ex: '08033334444', rule: 'Phone numbers are exactly 11 digits (e.g. 08011112222), no spaces or +234.' }] },
  { label: 'Exam numbers', fields: [{ h: 'NIN', ex: '12345678901', rule: 'NIN is 11 digits.' }, { h: 'WAEC Reg Number', ex: '4250101001' },
    { h: 'WAEC Serial Number', ex: 'WRN123456' }, { h: 'WAEC e-PIN', ex: '123456789012' }, { h: 'NECO Reg Number', ex: '2611532868CC' },
    { h: 'NECO Token', ex: 'AB12CD34' }, { h: 'JAMB Reg Number', ex: '202612345678AB' }, { h: 'JAMB Profile Code', ex: '1234567890' }] },
  { label: 'Name corrections', fields: [{ h: 'Surname', ex: 'Okafor', fix: true }, { h: 'First Name', ex: 'Chidi', fix: true }] },
];
const ALL_FIELDS = GROUPS.flatMap((g) => g.fields);
const MATCH: Record<string, { cols: string[]; ex: string[]; say: string; label: string }> = {
  name: { cols: ['Surname', 'First Name'], ex: ['Okafor', 'Chidi'], label: 'By name', say: 'Identify each student by "Surname" and "First Name" exactly as written (the app matches them within the class chosen).' },
  id: { cols: ['Student ID'], ex: ['STU00012'], label: 'By student ID', say: 'Identify each student by "Student ID" exactly as written on the sheet.' },
  both: { cols: ['Student ID', 'Surname', 'First Name'], ex: ['STU00012', 'Okafor', 'Chidi'], label: 'Both', say: 'Identify each student by "Student ID" when the sheet shows one, plus "Surname" and "First Name".' },
};
function buildTemplate(chosen: string[], match: string) {
  const m = MATCH[match] || MATCH.name;
  const picked = ALL_FIELDS.filter((f) => chosen.includes(f.h));
  const fixing = picked.some((f) => f.fix);
  const idCols = fixing ? ['Student ID'] : m.cols;
  const idEx = fixing ? ['STU00012'] : m.ex;
  const rest = picked.filter((f) => !idCols.includes(f.h));
  const head = [...idCols, ...rest.map((f) => f.h)].join(', ');
  const sample = `${head}\n${[...idEx, ...rest.map((f) => f.ex)].join(', ')}`;
  const rules = [...new Set(picked.map((f) => f.rule).filter(Boolean))];
  const prompt = `Read this class list / register. Output the rows as comma-separated values (CSV):
- The first line must be exactly these column headings, in this order:
${head}
- Then one line per student, in the same column order.
- ${fixing ? 'Identify each student by "Student ID" exactly as written (it is needed because names are being corrected).' : m.say}
- Fill only the columns listed above. If a value is missing or unreadable for a student, leave that cell BLANK (it keeps what is already saved). Never guess a value.
${rules.map((r) => `- ${r}\n`).join('')}- If a value contains a comma, wrap it in double quotes.
- One student per line. No numbering, no totals, no extra text, no code block.
Example:
${sample}`;
  return { head, sample, prompt, fixing };
}

export function StudentsUpdatePasteScreen({ route, navigation }: any) {
  const url = route.params?.url || '/students/update-import';
  const filters = route.params?.filters || {};
  const [classId, setClassId] = useState('');
  const [armId, setArmId] = useState('');
  const [text, setText] = useState('');
  const [fields, setFields] = useState<string[]>(['Religion', 'Father Phone', 'Mother Phone']);
  const [match, setMatch] = useState('name');
  const [preview, setPreview] = useState<any>(null);
  const [result, setResult] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  useEffect(() => { prefs.get('stu_upd').then((v) => { try { const o = JSON.parse(v || 'null'); if (o?.fields) { setFields(o.fields); setMatch(o.match || 'name'); } } catch { /* ignore */ } }); }, []);
  const keep = (f: string[], m: string) => { setFields(f); setMatch(m); prefs.set('stu_upd', JSON.stringify({ fields: f, match: m })); };
  const tpl = useMemo(() => buildTemplate(fields, match), [fields, match]);
  const go = async (commit: boolean) => {
    setErr(''); setBusy(true);
    const r = await actJson(url, { text, class_id: classId, arm_id: armId || '', ...(commit ? { commit: '1' } : {}) });
    setBusy(false);
    if (!r.ok) { setErr(r.error || 'Could not read that text.'); return; }
    if (commit) setResult(r); else setPreview(r);
  };
  const rows: any[] = preview?.rows || [];
  const matched = rows.filter((r) => r.matched);
  const changed = matched.filter((r) => !r.no_changes);
  const problems = rows.filter((r) => !r.matched);
  return (
    <Screen>
      {err ? <Banner tone="error" text={err} onClose={() => setErr('')} /> : null}
      {result ? <Results n={result.updated || 0} label={`student${result.updated === 1 ? '' : 's'} updated`} messages={result.messages || []} onDone={() => navigation.goBack()} />
      : !preview ? (
        <>
          <Text style={{ fontFamily: F.head, fontSize: 20, color: C.ink }}>Update students from a list</Text>
          <Text style={{ color: C.muted, marginTop: 4, marginBottom: 12, lineHeight: 20 }}>Fill in missing details (phones, religion, exam numbers…) for students already in a class. Blank cells keep what's saved.</Text>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Class *" value={classId} placeholder="Choose…" options={(filters.classes || []).map((c: any) => ({ value: String(c.id), label: c.name }))} onChange={(v) => setClassId(String(v))} />
            <Select style={{ flex: 1 }} label="Arm" value={armId} blank="All arms" options={(filters.arms || []).map((a: any) => ({ value: String(a.id), label: a.name }))} onChange={(v) => setArmId(String(v))} />
          </View>
          <View style={[s.card, { marginBottom: 12 }]}>
            <Text style={{ fontFamily: F.bold, color: C.ink, marginBottom: 8 }}>1. What are you filling in?</Text>
            {GROUPS.map((g) => (
              <View key={g.label}>
                <Text style={[s.label, { marginTop: 4 }]}>{g.label}</Text>
                <ChoiceChips multi items={g.fields.map((x) => ({ value: x.h, label: x.h }))} value={fields.filter((x) => g.fields.some((y) => y.h === x))}
                  onChange={(v: string[]) => keep([...fields.filter((x) => !g.fields.some((y) => y.h === x)), ...v], match)} />
              </View>
            ))}
            {!tpl.fixing ? (
              <>
                <Text style={s.label}>Match students</Text>
                <Seg value={match} onChange={(m) => keep(fields, m)} options={Object.entries(MATCH).map(([k, v]) => ({ value: k, label: v.label }))} />
              </>
            ) : <Text style={{ color: C.warn, fontSize: 13 }}>Correcting names needs the Student ID column to find each student.</Text>}
            <Text style={[s.label, { marginTop: 4 }]}>Headings to use</Text>
            <Text style={{ fontFamily: 'monospace', fontSize: 12.5, color: C.slate, backgroundColor: tbg('#f8fafc'), padding: 10, borderRadius: 10 }} selectable>{tpl.sample}</Text>
            <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
              <Button kind="soft" icon="copy-outline" title="Copy headings" style={{ flex: 1, paddingVertical: 10 }} onPress={() => Clipboard.setStringAsync(tpl.head + '\n')} />
              <Button kind="soft" icon="sparkles-outline" title="Copy AI prompt" style={{ flex: 1, paddingVertical: 10 }} onPress={() => Clipboard.setStringAsync(tpl.prompt)} />
            </View>
          </View>
          <Text style={{ fontFamily: F.bold, color: C.ink, marginBottom: 8 }}>2. Paste the rows</Text>
          <PasteBox value={text} onChange={setText} placeholder={tpl.sample} />
          <Button title="Check the changes" icon="eye-outline" busy={busy} disabled={!text.trim() || !classId} onPress={() => go(false)} />
          {!classId ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8, textAlign: 'center' }}>Choose the class first.</Text> : null}
        </>
      ) : (
        <>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 8 }}>
            <Chip text={`${changed.length} will change`} tint="green" />
            {matched.length - changed.length ? <Chip text={`${matched.length - changed.length} already up to date`} tint="slate" /> : null}
            {problems.length ? <Chip text={`${problems.length} not found`} tint="amber" /> : null}
          </View>
          <View style={[s.card, { padding: 0, marginBottom: 12 }]}>
            {rows.slice(0, 200).map((r) => (
              <View key={r.row} style={{ padding: 11, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9'), backgroundColor: tbg(r.matched ? '#fff' : '#fffbeb') }}>
                <Text style={{ fontFamily: F.bold, color: C.ink }}>{r.row}. {r.name || '—'} {r.student_code ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.student_code}</Text> : null}</Text>
                {!r.matched ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5 }}>{r.error || 'No matching student in this class.'}</Text>
                  : r.no_changes ? <Text style={{ color: C.muted, fontSize: 12.5 }}>No changes</Text>
                  : [...(r.changes || []), ...(r.contact_changes || [])].map((c: any, i: number) => (
                    <Text key={i} style={{ color: C.slate, fontSize: 12.5 }}>{typeof c === 'string' ? c : `${c.label || c.field}: ${c.old || '—'} → ${c.new || c.value || ''}`}</Text>
                  ))}
                {r.warn ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5 }}>{r.warn}</Text> : null}
              </View>
            ))}
          </View>
          <View style={{ flexDirection: 'row', gap: 10 }}>
            <Button kind="ghost" title="Edit the list" style={{ flex: 1 }} onPress={() => setPreview(null)} />
            <Button title={`Update ${changed.length}`} icon="checkmark" busy={busy} disabled={!changed.length} style={{ flex: 1.4 }} onPress={() => go(true)} />
          </View>
        </>
      )}
    </Screen>
  );
}

// ── Passport photos from a .zip ──────────────────────────────────────────
export function StudentsPhotosScreen({ route }: any) {
  const url = route.params?.url || '/students/import-photos';
  const [file, setFile] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<any>(null);
  const [err, setErr] = useState('');
  const pick = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['application/zip', 'application/x-zip-compressed', '*/*'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    if (!/\.zip$/i.test(a.name || '')) { setErr('Choose a .zip file of photos.'); return; }
    setErr(''); setRes(null); setFile(a);
  };
  const send = async () => {
    setBusy(true); setErr('');
    const r = await upload(url, file);
    setBusy(false);
    if (!r.ok) setErr(r.error || 'Import failed.'); else setRes(r);
  };
  return (
    <Screen>
      <Text style={{ fontFamily: F.head, fontSize: 20, color: C.ink }}>Import passport photos</Text>
      <Text style={{ color: C.muted, marginTop: 4, marginBottom: 14, lineHeight: 20 }}>
        Choose a .zip of photos, each named by the student's admission number — e.g. STU-001.jpg. Photos are cropped to a passport shape. Files that match no student are listed.</Text>
      {err ? <Banner tone="error" text={err} onClose={() => setErr('')} /> : null}
      <Pressable onPress={pick} style={[s.card, { alignItems: 'center', paddingVertical: 26, borderWidth: 2, borderStyle: 'dashed', borderColor: tbd(file ? C.brand : C.line), marginBottom: 12 }]}>
        <Icon name={file ? 'document-attach' : 'cloud-upload-outline'} size={34} color={C.brand} />
        <Text style={{ fontFamily: F.bold, color: C.ink, marginTop: 8 }}>{file ? file.name : 'Choose a .zip file'}</Text>
        {file?.size ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{(file.size / 1048576).toFixed(1)} MB · tap to change</Text> : null}
      </Pressable>
      <Button title="Import photos" icon="images-outline" busy={busy} disabled={!file} onPress={send} />
      {res ? (
        <View style={[s.card, { marginTop: 14 }]}>
          <Text style={{ fontFamily: F.head, fontSize: 18, color: C.good }}>{res.matched || 0} photo(s) imported</Text>
          {res.skipped ? <Text style={{ color: C.muted }}>{res.skipped} duplicate(s) skipped</Text> : null}
          {res.unmatched_count ? (
            <>
              <Text style={{ color: C.warn, marginTop: 8, fontFamily: F.bold }}>{res.unmatched_count} file(s) matched no admission number</Text>
              {(res.unmatched || []).slice(0, 60).map((n: string) => <Text key={n} style={{ color: C.slate, fontSize: 13 }}>• {n}</Text>)}
            </>
          ) : null}
        </View>
      ) : null}
    </Screen>
  );
}

// ── Export ───────────────────────────────────────────────────────────────
const LABELS: Record<string, string> = {
  student_id: 'Student ID', name: 'Name', middle_name: 'Middle name', photo: 'Photo', gender: 'Gender', date_of_birth: 'Date of birth', age: 'Age',
  religion: 'Religion', hobbies: 'Hobbies', current_class: 'Class', parent_phone: 'Parent phone', home_address: 'Home address', nin: 'NIN',
  jamb_reg_number: 'JAMB reg.', jamb_profile_code: 'JAMB profile', waec_reg_number: 'WAEC reg.', serial_number: 'WAEC serial', waec_epin: 'WAEC e-PIN',
  neco_reg_number: 'NECO reg.', neco_epin: 'NECO token', medical_conditions: 'Conditions', allergies: 'Allergies', medications: 'Medications',
  disabilities: 'Disabilities', blood_group: 'Blood group', genotype: 'Genotype', emergency_medical: 'Emergency instructions',
};
const FGROUPS: [string, string[]][] = [
  ['Identity', ['student_id', 'name', 'middle_name', 'photo']], ['Personal', ['gender', 'date_of_birth', 'age', 'religion', 'hobbies']],
  ['Class and contact', ['current_class', 'parent_phone', 'home_address']],
  ['Exam numbers', ['nin', 'jamb_reg_number', 'jamb_profile_code', 'waec_reg_number', 'serial_number', 'waec_epin', 'neco_reg_number', 'neco_epin']],
];
const MED: [string, string[]] = ['Medical', ['medical_conditions', 'allergies', 'medications', 'disabilities', 'blood_group', 'genotype', 'emergency_medical']];
const ALLF = FGROUPS.flatMap(([, k]) => k);
const PRESETS: [string, string, string[]][] = [
  ['class', 'Class list', ['student_id', 'name', 'gender', 'current_class', 'parent_phone']],
  ['contact', 'Contact list', ['name', 'current_class', 'parent_phone', 'home_address']],
  ['exam', 'Exam numbers', ['student_id', 'name', 'gender', 'date_of_birth', 'nin', 'jamb_reg_number', 'waec_reg_number', 'neco_reg_number']],
  ['all', 'Everything', ALLF.filter((k) => !['middle_name', 'photo', 'waec_epin', 'neco_epin'].includes(k))],
];
const MED_PRESET: [string, string, string[]] = ['medical', 'Medical list', ['name', 'current_class', 'medical_conditions', 'allergies', 'medications', 'parent_phone']];

export function StudentsExportScreen({ route }: any) {
  const { url = '/students/export', applied = {}, total = 0, ids = [], medical } = route.params || {};
  const presets = medical ? [...PRESETS, MED_PRESET] : PRESETS;
  const groups = medical ? [...FGROUPS, MED] : FGROUPS;
  const [scope, setScope] = useState(ids.length ? 'selected' : 'all');
  const [preset, setPreset] = useState('class');
  const [fields, setFields] = useState<string[]>(PRESETS[0][2]);
  const [format, setFormat] = useState('pdf');
  const [o, setO] = useState({ orientation: 'auto', size: 'm', group: true, summary: true, signatures: false, blank: false, blankText: 'Mark 1, Mark 2, Mark 3', title: '', subtitle: '' });
  const [page, setPage] = useState(1);
  const [pv, setPv] = useState<{ pages: number; ok: boolean; loading: boolean; src?: string }>({ pages: 1, ok: true, loading: true });
  const [busy, setBusy] = useState(false);
  const [aspect, setAspect] = useState(0.707);
  const [pickFields, setPickFields] = useState(false);
  const docLike = format !== 'excel' && format !== 'csv';
  const count = scope === 'selected' ? ids.length : total;
  const q = useMemo(() => {
    const p: Record<string, any> = { fields: JSON.stringify(fields), preset: ['class', 'contact', 'exam', 'all'].includes(preset) ? preset : '',
      orientation: o.orientation, size: o.size, group: o.group ? '1' : '0', summary: o.summary ? '1' : '0', signatures: o.signatures ? '1' : '0' };
    const labels = o.blankText.split(',').map((x) => x.trim()).filter(Boolean).slice(0, 6);
    p.blank = o.blank ? String(Math.max(1, labels.length)) : '0';
    if (o.blank && labels.length) p.blank_labels = labels.join(',');
    if (o.title.trim()) p.title = o.title.trim();
    if (o.subtitle.trim()) p.subtitle = o.subtitle.trim();
    if (scope === 'selected' && ids.length) p.student_ids = JSON.stringify(ids);
    else Object.entries(applied).forEach(([k, v]) => { if (v && !['page', 'per_page'].includes(k)) p[k] = v; });
    return p;
  }, [fields, preset, o, scope, ids, applied]);
  const [shown, setShown] = useState('');
  const previewUrl = withQuery(url, { ...q, format: 'image', preview: '1', page });
  // Debounce the live preview so a run of taps renders once.
  useEffect(() => { const t = setTimeout(() => setShown(previewUrl), 500); return () => clearTimeout(t); }, [previewUrl]);
  useEffect(() => {
    if (!shown || !fields.length) return;
    let off = false;
    setPv((x) => ({ ...x, loading: true }));
    const src = authImage('/staff/site' + shown);
    // Fetched (not an <Image> URL) so the page count comes back too, and so
    // the sign-in header is sent on every platform.
    fetch(src.uri, { method: 'GET', headers: src.headers }).then(async (r) => {
      const pages = Number(r.headers.get('X-Total-Pages')) || 1;
      if (!r.ok || !(r.headers.get('Content-Type') || '').startsWith('image/')) { if (!off) setPv({ pages, ok: false, loading: false }); return; }
      const blob = await r.blob();
      const data: string = await new Promise((res, rej) => { const fr = new FileReader(); fr.onload = () => res(String(fr.result)); fr.onerror = rej; fr.readAsDataURL(blob); });
      if (off) return;
      setPv({ pages, ok: true, loading: false, src: data });
      Image.getSize(data, (w, h) => { if (!off && w && h) setAspect(w / h); }, () => null);
    }).catch(() => !off && setPv((x) => ({ ...x, ok: false, loading: false })));
    return () => { off = true; };
  }, [shown]); // eslint-disable-line react-hooks/exhaustive-deps
  const setOpt = (k: string, v: any) => { setO((x) => ({ ...x, [k]: v })); setPage(1); };
  const toggleField = (k: string) => { setPreset(''); setPage(1); setFields((x) => (x.includes(k) ? x.filter((y) => y !== k) : [...x, k])); };
  return (
    <Screen>
      <Text style={{ fontFamily: F.head, fontSize: 20, color: C.ink }}>Export students</Text>
      <Text style={{ color: C.muted, marginBottom: 12 }}>{count} student{count === 1 ? '' : 's'} · {fields.length} column{fields.length === 1 ? '' : 's'}</Text>
      {ids.length ? <Seg value={scope} onChange={(v) => { setScope(v); setPage(1); }} options={[{ value: 'selected', label: `Selected ${ids.length}` }, { value: 'all', label: `All ${total}` }]} /> : null}
      <Text style={s.label}>What list?</Text>
      <ChoiceChips items={presets.map(([k, l]) => ({ value: k, label: l }))} value={preset} onChange={(k) => { if (!k) return; setPreset(k); setPage(1); setFields((presets.find((x) => x[0] === k) || PRESETS[0])[2]); }} />
      <Pressable onPress={() => setPickFields(true)} style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 12, padding: 13 }]}>
        <Icon name="list-outline" size={18} color={C.brand} style={{ marginRight: 10 }} />
        <Text style={{ flex: 1, color: C.ink }} numberOfLines={2}>{fields.map((k) => LABELS[k] || k).join(', ') || 'No columns'}</Text>
        <Text style={{ color: C.brand, fontWeight: '700' }}>Change</Text>
      </Pressable>
      <Text style={s.label}>Format</Text>
      <Seg value={format} onChange={setFormat} options={[{ value: 'pdf', label: 'PDF' }, { value: 'excel', label: 'Excel' }, { value: 'word', label: 'Word' }, { value: 'image', label: 'Image' }]} />
      {docLike ? (
        <View style={[s.card, { marginBottom: 12 }]}>
          <Text style={s.label}>Page</Text>
          <Seg value={o.orientation} onChange={(v) => setOpt('orientation', v)} options={[{ value: 'auto', label: 'Auto' }, { value: 'portrait', label: 'Portrait' }, { value: 'landscape', label: 'Landscape' }]} />
          <Text style={s.label}>Text size</Text>
          <Seg value={o.size} onChange={(v) => setOpt('size', v)} options={[{ value: 's', label: 'Small' }, { value: 'm', label: 'Medium' }, { value: 'l', label: 'Large' }]} />
          <Check label="Group by class" value={o.group} onChange={(v) => setOpt('group', v)} />
          <Check label="Totals at the end" sub="Boys, girls and how many in each class" value={o.summary} onChange={(v) => setOpt('summary', v)} />
          <Check label="Signature lines" value={o.signatures} onChange={(v) => setOpt('signatures', v)} />
          <Check label="Blank columns to fill by hand" sub="e.g. for marking or a sign-in sheet" value={o.blank} onChange={(v) => setOpt('blank', v)} />
          {o.blank ? <Field label="Blank column names (commas)" value={o.blankText} onChangeText={(v) => setOpt('blankText', v)} /> : null}
          <Field label="Title (optional)" value={o.title} onChangeText={(v) => setOpt('title', v)} placeholder="Student list" />
          <Field label="Sub-title (optional)" value={o.subtitle} onChangeText={(v) => setOpt('subtitle', v)} />
        </View>
      ) : null}
      {docLike && fields.length ? (
        <View style={[s.card, { marginBottom: 12, padding: 10 }]}>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8, paddingHorizontal: 4 }}>
            <Text style={{ flex: 1, fontFamily: F.bold, color: C.ink }}>Preview</Text>
            {pv.pages > 1 ? (
              <>
                <Pressable disabled={page <= 1} onPress={() => setPage(page - 1)} hitSlop={8}><Icon name="chevron-back" size={20} color={tfg(page <= 1 ? C.line : C.brand)} /></Pressable>
                <Text style={{ color: C.muted, marginHorizontal: 8 }}>Page {page} of {pv.pages}</Text>
                <Pressable disabled={page >= pv.pages} onPress={() => setPage(page + 1)} hitSlop={8}><Icon name="chevron-forward" size={20} color={tfg(page >= pv.pages ? C.line : C.brand)} /></Pressable>
              </>
            ) : null}
          </View>
          {!pv.ok && !pv.loading ? <Text style={{ color: C.muted, textAlign: 'center', paddingVertical: 30 }}>No students to show with these choices.</Text> : (
            <View style={{ aspectRatio: aspect, backgroundColor: tbg('#f1f5f9'), borderRadius: 8, overflow: 'hidden', alignItems: 'center', justifyContent: 'center' }}>
              {pv.src ? <Image source={{ uri: pv.src }} resizeMode="contain" style={{ width: '100%', height: '100%' }} /> : null}
              {pv.loading ? <ActivityIndicator color={C.brand} style={{ position: 'absolute' }} /> : null}
            </View>
          )}
        </View>
      ) : null}
      <Button title={`Download ${format === 'excel' ? 'Excel' : format === 'word' ? 'Word' : format === 'image' ? 'image' : 'PDF'}`} icon="download-outline" busy={busy} disabled={!fields.length || !count}
        onPress={async () => { setBusy(true); await download(withQuery(url, { ...q, format }), 'Student list'); setBusy(false); }} />
      <Sheet open={pickFields} title="Columns" onClose={() => setPickFields(false)}>
        {groups.map(([g, keys]) => (
          <View key={g}>
            <Text style={[s.section, { marginTop: 8 }]}>{g.toUpperCase()}</Text>
            {keys.map((k) => <Check key={k} label={LABELS[k] || k} value={fields.includes(k)} onChange={() => toggleField(k)} />)}
          </View>
        ))}
        <Button title="Done" style={{ marginTop: 10 }} onPress={() => setPickFields(false)} />
      </Sheet>
    </Screen>
  );
}
