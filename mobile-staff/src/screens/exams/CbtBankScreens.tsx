import React, { useEffect, useRef, useState } from 'react';
import { Linking, Pressable, ScrollView, View } from 'react-native';
import { afterTouch } from '../../touch';
import * as Clipboard from 'expo-clipboard';
import * as DocumentPicker from 'expo-document-picker';
import MathList, { canDrawMaths, figure } from '../../components/MathList';
import { hasWebView } from '../../webview';
import { confirm } from '../../confirm';
import { act, canWrite, download, upload, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Banner, Blank, Check, Head, Meter, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Button, C, F, Field, Icon, IconName, s, Text } from '../../ui';
import { HBars, Panel } from '../results/charts';
import { plain } from './CbtScreens';
import { tbg, tfg, tbd } from '../../theme';
import StudyTopics from '../../components/StudyTopics';
import TrendChart from '../../components/TrendChart';

/* The CBT question bank and everything around it: the bank itself (browse,
 * filter, write, import, remove), the WAEC/JAMB syllabus that feeds the topic
 * drop-downs, topic mastery across a subject's tests, the supervisor PIN, the
 * exam-lab setup guide, filling a test from the Mock JAMB bank, and one
 * student's portal activity. */

const B = '/cbt';
const DIFF: Record<string, any> = { Easy: 'green', Medium: 'amber', Hard: 'rose' };

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

function Chips({ items, value, onChange }: { items: { value: any; label: string; count?: number }[]; value: any; onChange: (v: any) => void }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, flexGrow: 0 }} contentContainerStyle={{ gap: 6 }}>
      {items.map((it) => {
        const on = String(it.value ?? '') === String(value ?? '');
        return (
          <Pressable key={String(it.value)} onPress={() => onChange(it.value)} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 13, paddingVertical: 7, borderRadius: 99, backgroundColor: on ? C.ink : C.card, borderWidth: 1, borderColor: on ? C.ink : C.line }}>
            <Text style={{ color: (on ? C.bg : C.slate), fontWeight: '600' }}>{it.label}</Text>
            {it.count != null ? <Text style={{ color: on ? C.bg : tfg(C.muted), opacity: on ? 0.7 : 1, fontSize: 12, marginLeft: 5 }}>{it.count}</Text> : null}
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

async function pickSheet() {
  const r = await DocumentPicker.getDocumentAsync({ type: ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'text/csv', '*/*'], copyToCacheDirectory: true });
  if (r.canceled || !r.assets?.[0]) return null;
  const a: any = r.assets[0];
  return { uri: a.uri, name: a.name, mimeType: a.mimeType, file: a.file };
}

/** The school's question bank: every saved question, by subject, topic and difficulty. */
export function CbtBankScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/bank');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState<string | null>(null);
  const [sel, setSel] = useState<number[] | null>(null);
  const [view, setView] = useState<any>(null);
  const timer = useRef<any>(null);
  const onSearch = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v, page: 1 })), 450); };
  const canAdd = canWrite(d, 'bank_create');
  const canDel = canWrite(d, 'bank_delete');
  const canImport = canWrite(d, 'bank_import');
  const add = () => {
    if (!hasWebView()) return notify('error', 'Writing bank questions needs the maths editor, which this version of the app does not have. Update the app, or import from Excel.');
    navigation.navigate('CbtQuestionEditor', { bankSubjectId: d.subject_id || '', topic: d.topic || '' });
  };
  const removeIds = async (ids: number[]) => {
    if (!(await confirm(`Remove ${ids.length} question${ids.length === 1 ? '' : 's'} from the bank?`, 'Tests that already copied them keep their copies.', 'Remove'))) return;
    const r = ids.length === 1 ? await act(`${B}/bank/${ids[0]}/delete`) : await act(`${B}/bank/delete`, { ids: ids.join(',') });
    if (r.ok) { notify('success', r.message); setSel(null); setView(null); p.refresh(); } else notify('error', r.error);
  };
  const tap = (id: number) => {
    if (sel) return setSel(sel.includes(id) ? sel.filter((x) => x !== id) : [...sel, id]);
    setView((d.questions || []).find((x: any) => x.id === id) || null);
  };
  return (
    <PageView p={p} footer={() => sel ? (
      <SaveBar text={`${sel.length} selected`} sub="Tick questions to remove">
        <Button title="Cancel" kind="ghost" onPress={() => setSel(null)} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Remove" icon="trash" kind="danger" disabled={!sel.length} onPress={() => removeIds(sel)} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const qs = d.questions || [];
      const pg = d.pagination || {};
      const counts = d.subject_counts || {};
      const subjects = (d.subjects || []).filter((x: any) => counts[x.id] || x.id === d.subject_id);
      return (
        <>
          <Head title="Question bank" sub={`${d.total} question${d.total === 1 ? '' : 's'} saved for reuse`}
            right={<ActionMenu items={[
              canAdd && { icon: 'add-circle-outline', label: 'Write a question', onPress: add },
              canImport && { icon: 'cloud-upload-outline', label: 'Import from Excel / CSV', onPress: () => navigation.navigate('CbtBankImport', { url: B + '/bank/import', subjectId: d.subject_id }) },
              canImport && { icon: 'grid-outline', label: 'Get the import template', onPress: () => download(withQuery(B + '/bank/template', { subject_id: d.subject_id || '' }), 'Question template') },
              canDel && qs.length && { icon: 'checkbox-outline', label: 'Select questions to remove', onPress: () => setSel([]) },
              { heading: 'Curriculum' },
              { icon: 'git-branch-outline', label: 'Syllabus topics', onPress: () => navigation.navigate('CbtSyllabus', { url: withQuery(B + '/syllabus', { subject_id: d.subject_id || '' }) }) },
              { icon: 'analytics-outline', label: 'Topic mastery', onPress: () => navigation.navigate('CbtSubjectTopics', { url: B + '/subject-topics' }) },
            ]} />} />
          {banner}
          <Chips value={d.subject_id ?? ''} onChange={(v) => p.go({ subject_id: v, topic: '', page: 1 })}
            items={[{ value: '', label: 'All subjects', count: d.total }, ...subjects.map((x: any) => ({ value: x.id, label: x.name, count: counts[x.id] || 0 }))]} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Topic" value={d.topic || ''} blank="All topics" options={(d.topics || []).map(([t, n]: any) => ({ value: t, label: `${t} (${n})` }))} onChange={(v) => p.go({ topic: v, page: 1 })} />
            <Select style={{ flex: 1 }} label="Difficulty" value={d.difficulty || ''} blank="Any" options={['Easy', 'Medium', 'Hard'].map((x) => ({ value: x, label: x }))} onChange={(v) => p.go({ difficulty: v, page: 1 })} />
          </View>
          <Search value={q ?? d.search ?? ''} onChange={onSearch} placeholder="Search question text" />
          {qs.length ? <Text style={{ color: C.slate, marginBottom: 8 }}>{pg.total} match{pg.total === 1 ? '' : 'es'}{pg.pages > 1 ? ` · page ${pg.page} of ${pg.pages}` : ''}</Text> : null}
          {canDrawMaths() && qs.length ? (
            <MathList select={!!sel} onTap={tap}
              items={qs.map((x: any, i: number) => ({
                id: x.id, num: `${(pg.page - 1) * 25 + i + 1}.`, html: x.question_text || '', picked: !!sel?.includes(x.id), image: figure(x.image_url),
                edge: x.difficulty === 'Hard' ? '#e11d48' : x.difficulty === 'Easy' ? '#15803d' : undefined,
                options: ['a', 'b', 'c', 'd'].filter((L) => x['option_' + L]).map((L) => ({ L: L.toUpperCase(), html: x['option_' + L], ok: (x.correct_option || '').toUpperCase() === L.toUpperCase() })),
                meta: [x.topic || 'No topic', x.difficulty, `${x.marks} mark${Number(x.marks) === 1 ? '' : 's'}`].filter(Boolean).join(' · '),
              }))} />
          ) : qs.map((x: any, i: number) => {
            const on = sel?.includes(x.id);
            return (
              <Pressable key={x.id} onPress={() => tap(x.id)} style={({ pressed }) => [s.card, { flexDirection: 'row' }, on && { borderWidth: 2, borderColor: C.brand }, pressed && { opacity: 0.75 }]}>
                {sel ? <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 8 }} /> : null}
                <View style={{ minWidth: 28, height: 28, paddingHorizontal: 6, borderRadius: 9, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                  <Text style={{ fontFamily: F.bold, color: C.brand, fontSize: 13 }}>{(pg.page - 1) * 25 + i + 1}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink }}>{plain(x.question_text)}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 3 }}>{x.topic || 'No topic'} · answer {x.correct_option} · {x.marks} mark{Number(x.marks) === 1 ? '' : 's'}</Text>
                </View>
                {x.difficulty ? <Badge text={x.difficulty} tint={DIFF[x.difficulty] || 'slate'} /> : null}
              </Pressable>
            );
          })}
          {!qs.length ? (
            <Blank icon="library-outline" title={d.total ? 'No questions match' : 'The bank is empty'} text={d.total ? 'Change the subject, topic or search.' : 'Write questions here or import a spreadsheet; any test can then pick from them.'}>
              {canAdd && !d.total ? <Button title="Write a question" icon="add" onPress={add} style={{ marginTop: 12 }} /> : null}
            </Blank>
          ) : null}
          {pg.pages > 1 ? (
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginBottom: 16 }}>
              <Button title="Previous" kind="ghost" disabled={pg.page <= 1} onPress={() => p.go({ page: pg.page - 1 })} />
              <Text style={{ alignSelf: 'center', color: C.muted }}>Page {pg.page} of {pg.pages}</Text>
              <Button title="Next" kind="ghost" disabled={pg.page >= pg.pages} onPress={() => p.go({ page: pg.page + 1 })} />
            </View>
          ) : null}
          <Sheet open={!!view} title="Bank question" onClose={() => setView(null)}>
            {view ? (
              <>
                <Text style={{ color: C.ink, fontSize: 15, lineHeight: 21, marginBottom: 10 }}>{plain(view.question_text)}</Text>
                {['a', 'b', 'c', 'd'].filter((L) => view['option_' + L]).map((L) => {
                  const ok = (view.correct_option || '').toUpperCase() === L.toUpperCase();
                  return (
                    <View key={L} style={{ flexDirection: 'row', paddingVertical: 5 }}>
                      <Text style={{ width: 22, fontWeight: '800', color: tfg(ok ? C.good : C.muted) }}>{L.toUpperCase()}</Text>
                      <Text style={{ flex: 1, color: tfg(ok ? C.good : C.ink), fontWeight: ok ? '700' : '400' }}>{plain(view['option_' + L])}</Text>
                    </View>
                  );
                })}
                <Text style={{ color: C.muted, marginTop: 8 }}>{[(d.subjects || []).find((x: any) => x.id === view.subject_id)?.name, view.topic, view.difficulty, `${view.marks} mark${Number(view.marks) === 1 ? '' : 's'}`, view.created_by && `added by ${view.created_by}`].filter(Boolean).join(' · ')}</Text>
                {canDel ? <Button title="Remove from the bank" icon="trash" kind="danger" style={{ marginTop: 14 }} onPress={() => removeIds([view.id])} /> : null}
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Import a spreadsheet of questions into the bank. */
export function CbtBankImportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/bank/import');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [subject, setSubject] = useState<any>(route.params?.subjectId || '');
  const [file, setFile] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const go = async () => {
    if (!file) return notify('error', 'Choose an Excel or CSV file.');
    setBusy(true);
    const r = await upload(B + '/bank/import', file, { subject_id: subject || '' });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    navigation.replace('CbtBank', { url: withQuery(B + '/bank', { subject_id: subject || '' }) });
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Import questions" sub="Add a spreadsheet of questions to the bank" />
        {banner}
        <Select label="Subject" value={subject} blank="No subject" options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={setSubject} />
        <View style={s.card}>
          <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 6 }}>Columns</Text>
          <Text style={{ color: C.slate, lineHeight: 20 }}>Question, Option A, Option B, Option C, Option D, Answer (A–D), Marks, Topic, Difficulty (Easy, Medium or Hard).</Text>
          <Text style={{ color: C.muted, marginTop: 6, lineHeight: 19 }}>Write formulas as LaTeX inside \( … \), e.g. \(x^{'{2}'} + 1\). The template shows examples for the subject.</Text>
          <Button title="Get the template" icon="grid-outline" kind="soft" style={{ marginTop: 10 }} onPress={() => download(withQuery(B + '/bank/template', { subject_id: subject || '' }), 'Question template')} />
        </View>
        <Pressable onPress={async () => { const f = await pickSheet(); if (f) setFile(f); }} style={[s.card, { flexDirection: 'row', alignItems: 'center', borderStyle: 'dashed', borderWidth: 1.5, borderColor: tbd(file ? C.brand : C.line) }]}>
          <Icon name={file ? 'document-text' : 'cloud-upload-outline'} size={26} color={tfg(file ? C.brand : C.muted)} style={{ marginRight: 12 }} />
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: '700', color: C.ink }}>{file ? file.name : 'Choose a file'}</Text>
            <Text style={{ color: C.muted, fontSize: 13 }}>{file ? 'Tap to choose another' : 'Excel (.xlsx) or CSV'}</Text>
          </View>
        </Pressable>
        <Button title="Import into the bank" icon="cloud-upload" busy={busy} disabled={!file} onPress={go} />
      </>
    )}</PageView>
  );
}

const BODY = [{ value: 'Both', label: 'WAEC & JAMB' }, { value: 'WAEC', label: 'WAEC' }, { value: 'JAMB', label: 'JAMB' }];

/** A subject's WAEC/JAMB topics and sub-topics — the drop-downs used when writing questions. */
export function CbtSyllabusScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/syllabus');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [open, setOpen] = useState<Record<number, boolean>>({});
  const [form, setForm] = useState<any>(null);
  const [q, setQ] = useState('');
  const [busy, setBusy] = useState(false);
  const run = async (url: string, fields: any = {}) => {
    setBusy(true);
    const r = await act(url, fields);
    setBusy(false);
    if (r.ok) { notify('success', r.message); setForm(null); p.refresh(); } else notify('error', r.error);
  };
  const save = () => {
    if (!form.title.trim()) return notify('error', 'Give it a title.');
    if (form.id) run(`${B}/syllabus/${form.id}/edit`, { title: form.title, exam_body: form.exam_body });
    else run(`${B}/syllabus/add`, { subject_id: d.subject_id, title: form.title, parent_id: form.parent_id || '', exam_body: form.exam_body });
  };
  const del = async (t: any, sub: boolean) => {
    if (await confirm(`Remove "${t.title}"?`, sub ? 'Questions already tagged keep their topic text.' : 'Its sub-topics are removed too. Questions already tagged keep their topic text.', 'Remove')) run(`${B}/syllabus/${t.id}/delete`);
  };
  return (
    <PageView p={p}>{() => {
      const tree = d.tree || [];
      const canAdd = canWrite(d, 'syllabus_create'), canEdit = canWrite(d, 'syllabus_edit'), canDel = canWrite(d, 'syllabus_delete'), canSeed = canWrite(d, 'syllabus_seed');
      const term = q.trim().toLowerCase();
      const shown = tree.map((t: any) => {
        if (!term || t.title.toLowerCase().includes(term)) return t;
        const subs = (t.subtopics || []).filter((x: any) => x.title.toLowerCase().includes(term));
        return subs.length ? { ...t, subtopics: subs, _force: true } : null;
      }).filter(Boolean);
      const nSubs = tree.reduce((n: number, t: any) => n + (t.subtopics?.length || 0), 0);
      return (
        <>
          <Head title="Syllabus topics" sub="WAEC and JAMB topics used when writing questions"
            right={<ActionMenu items={[
              canAdd && d.subject_id && { icon: 'add-circle-outline', label: 'Add a topic', onPress: () => setForm({ title: '', exam_body: 'Both' }) },
              canSeed && d.can_seed && { icon: 'sparkles-outline', label: `Load the ${d.subject?.name} syllabus`, onPress: () => run(B + '/syllabus/seed', { subject_id: d.subject_id }) },
              canSeed && d.seed_all_count > 0 && { icon: 'layers-outline', label: `Load syllabus for ${d.seed_all_count} subject${d.seed_all_count === 1 ? '' : 's'}`, onPress: async () => { if (await confirm('Load every available syllabus?', `Fills the WAEC/JAMB topics for ${d.seed_all_count} subject${d.seed_all_count === 1 ? '' : 's'} that have none yet.`, 'Load')) run(B + '/syllabus/seed-all'); } },
            ]} />} />
          {banner}
          <Select label="Subject" value={d.subject_id ?? ''} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v })} />
          {tree.length ? <Tiles hero items={[{ label: 'Topics', value: tree.length }, { label: 'Sub-topics', value: nSubs }]} /> : null}
          {tree.length > 6 ? <Search value={q} onChange={setQ} placeholder="Find a topic" /> : null}
          {shown.map((t: any) => {
            const isOpen = open[t.id] || t._force;
            return (
              <View key={t.id} style={[s.card, { paddingVertical: 10 }]}>
                <Pressable onPress={() => setOpen({ ...open, [t.id]: !open[t.id] })} style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <Icon name={isOpen ? 'chevron-down' : 'chevron-forward'} size={18} color={C.muted} style={{ marginRight: 6 }} />
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{t.title}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{t.subtopics?.length || 0} sub-topic{t.subtopics?.length === 1 ? '' : 's'}</Text>
                  </View>
                  <Badge text={t.exam_body === 'Both' ? 'WAEC & JAMB' : t.exam_body} tint={t.exam_body === 'JAMB' ? 'violet' : t.exam_body === 'WAEC' ? 'sky' : 'slate'} />
                  {canEdit || canDel || canAdd ? (
                    <ActionMenu flat title={t.title} items={[
                      canAdd && { icon: 'add-outline', label: 'Add a sub-topic', onPress: () => { setOpen({ ...open, [t.id]: true }); setForm({ title: '', parent_id: t.id, parent: t.title, exam_body: t.exam_body }); } },
                      canEdit && { icon: 'create-outline', label: 'Rename / change exam', onPress: () => setForm({ id: t.id, title: t.title, exam_body: t.exam_body }) },
                      canDel && { icon: 'trash-outline', label: 'Remove', danger: true, onPress: () => del(t, false) },
                    ]} />
                  ) : null}
                </Pressable>
                {isOpen ? (
                  <View style={{ marginTop: 8, marginLeft: 24 }}>
                    {(t.subtopics || []).map((x: any) => (
                      <View key={x.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7, borderTopWidth: 1, borderTopColor: C.line }}>
                        <Text style={{ flex: 1, color: C.slate }}>{x.title}</Text>
                        {canEdit ? <Pressable hitSlop={8} onPress={() => setForm({ id: x.id, title: x.title, sub: true })} style={{ padding: 4 }}><Icon name="create-outline" size={17} color={C.muted} /></Pressable> : null}
                        {canDel ? <Pressable hitSlop={8} onPress={() => del(x, true)} style={{ padding: 4, marginLeft: 6 }}><Icon name="trash-outline" size={17} color={C.bad} /></Pressable> : null}
                      </View>
                    ))}
                    {!t.subtopics?.length ? <Text style={{ color: C.muted, paddingVertical: 4 }}>No sub-topics yet.</Text> : null}
                    {canAdd ? (
                      <Pressable onPress={() => setForm({ title: '', parent_id: t.id, parent: t.title, exam_body: t.exam_body })} style={{ flexDirection: 'row', alignItems: 'center', paddingTop: 8 }}>
                        <Icon name="add" size={17} color={C.brand} />
                        <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 4 }}>Add a sub-topic</Text>
                      </Pressable>
                    ) : null}
                  </View>
                ) : null}
              </View>
            );
          })}
          {!tree.length ? (
            <Blank icon="git-branch-outline" title="No topics for this subject" text={d.can_seed ? 'Load the full WAEC/JAMB syllabus in one tap, then edit it, or add topics yourself.' : 'Add the topics you teach; they become the drop-downs when writing questions.'}>
              {canSeed && d.can_seed ? <Button title={`Load the ${d.subject?.name} syllabus`} icon="sparkles" busy={busy} onPress={() => run(B + '/syllabus/seed', { subject_id: d.subject_id })} style={{ marginTop: 12 }} /> : null}
              {canAdd && d.subject_id ? <Button title="Add a topic" icon="add" kind="ghost" onPress={() => setForm({ title: '', exam_body: 'Both' })} style={{ marginTop: 8 }} /> : null}
            </Blank>
          ) : null}
          <Sheet open={!!form} title={form?.id ? 'Edit' : form?.parent_id ? `New sub-topic under ${form.parent}` : 'New topic'} onClose={() => setForm(null)}>
            {form ? (
              <>
                <Field label="Title" value={form.title} onChangeText={(v: string) => setForm({ ...form, title: v })} autoFocus />
                {!form.parent_id && !form.sub ? (
                  <>
                    <Text style={{ color: C.slate, fontWeight: '600', marginBottom: 6 }}>Exam</Text>
                    <Seg value={form.exam_body} onChange={(v) => setForm({ ...form, exam_body: v })} options={BODY} />
                  </>
                ) : null}
                <Button title="Save" icon="checkmark" busy={busy} onPress={save} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

const BAND: Record<string, [string, string, any]> = { weak: ['Weak', '#e11d48', 'rose'], developing: ['Developing', '#d97706', 'amber'], secure: ['Secure', '#15803d', 'green'] };

/** How well students know each topic, across all of a subject's tests. */
export function CbtSubjectTopicsScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/subject-topics');
  const d = p.data;
  const [band, setBand] = useState('all');
  const [open, setOpen] = useState<string | null>(null);
  return (
    <PageView p={p}>{() => {
      const a = d.analysis;
      const sm = a?.summary || {};
      const topics = (a?.topics || []).filter((t: any) => band === 'all' || t.band === band);
      return (
        <>
          <Head title="Topic mastery" sub={a?.meta?.subject ? `${a.meta.subject} · across ${sm.exams} test${sm.exams === 1 ? '' : 's'}` : 'How students do on each topic in CBT tests'}
            right={a && !a.meta?.insufficient ? <ActionMenu items={[{ icon: 'download-outline', label: 'Download (Excel)', onPress: () => download(d.urls.export_excel, 'Topic mastery') }]} /> : undefined} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Subject" value={d.selected_subject_id} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v })} />
            <Select style={{ flex: 1 }} label="Term" value={d.selected_term_id} blank="All terms" options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => p.go({ term_id: v })} />
          </View>
          {!d.subjects?.length ? <Blank icon="analytics-outline" title="No CBT tests yet" text="Topic mastery appears once tests with topic-tagged questions have been taken." /> : null}
          {a && !a.meta?.insufficient && a.topics?.length ? (
            <>
              <Tiles hero items={[{ label: 'Average mastery', value: sm.mean_mastery, unit: '%', tone: sm.mean_mastery >= 70 ? 'good' : sm.mean_mastery >= 50 ? 'mid' : 'bad' },
                { label: 'Weak topics', value: sm.weak, tone: sm.weak ? 'bad' : 'good' }, { label: 'Secure', value: sm.secure, sub: `of ${sm.topics}` }]} />
              {(a.recommendations || []).map((r: any, i: number) => (
                <Banner key={i} tone={r.tone === 'negative' ? 'error' : r.tone === 'watch' ? 'warn' : r.tone === 'positive' ? 'success' : 'info'} text={`${r.title}: ${r.text}`} />
              ))}
              <Panel title="Mastery by topic" sub="Share of marks earned on each topic's questions">
                <HBars rows={[...a.topics].sort((x: any, y: any) => x.mastery - y.mastery)} max={100} pctSign label={(t: any) => t.topic} value={(t: any) => t.mastery} sub={(t: any) => `${t.items} question${t.items === 1 ? '' : 's'}`} />
              </Panel>
              <Seg value={band} onChange={setBand} options={[{ value: 'all', label: 'All', count: a.topics.length }, ...Object.entries(BAND).map(([k, v]) => ({ value: k, label: v[0], count: a.topics.filter((t: any) => t.band === k).length }))]} />
              {topics.map((t: any) => (
                <Pressable key={t.topic} onPress={() => setOpen(open === t.topic ? null : t.topic)} style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{t.topic}</Text>
                    <Text style={{ fontWeight: '800', color: tfg(BAND[t.band]?.[1] || C.ink), marginRight: 8 }}>{t.mastery}%</Text>
                    <Badge text={BAND[t.band]?.[0] || t.band} tint={BAND[t.band]?.[2] || 'slate'} />
                  </View>
                  <View style={{ marginTop: 8 }}><Meter value={t.mastery} max={100} color={tfg(BAND[t.band]?.[1])} /></View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>{t.items} question{t.items === 1 ? '' : 's'} · {t.exams} test{t.exams === 1 ? '' : 's'} · {t.students} student{t.students === 1 ? '' : 's'}</Text>
                  {open === t.topic && t.trend?.length ? (
                    <View style={{ marginTop: 8, borderTopWidth: 1, borderTopColor: C.line, paddingTop: 6 }}>
                      {t.trend.map((x: any, i: number) => (
                        <View key={i} style={{ flexDirection: 'row', paddingVertical: 3 }}>
                          <Text style={{ flex: 1, color: C.slate }} numberOfLines={1}>{x.exam}</Text>
                          <Text style={{ fontWeight: '700', color: C.ink }}>{x.mastery}%</Text>
                        </View>
                      ))}
                    </View>
                  ) : null}
                </Pressable>
              ))}
            </>
          ) : d.subjects?.length ? <Blank icon="pricetags-outline" title="No topic data yet" text="Tag questions with topics and let students take the tests; mastery shows here." /> : null}
        </>
      );
    }}</PageView>
  );
}

/** The invigilator's supervisor PIN. */
export function CbtSettingsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/settings');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [pin, setPin] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const save = async () => {
    setBusy(true);
    const r = await act(B + '/settings', { supervisor_pin: pin ?? d.supervisor_pin ?? '' });
    setBusy(false);
    if (r.ok) { notify('success', r.message); p.refresh(); setPin(null); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="CBT settings" sub="Exam-room controls" />
        {banner}
        <View style={s.card}>
          <Text style={{ fontWeight: '700', color: C.ink }}>Supervisor PIN</Text>
          <Text style={{ color: C.muted, marginTop: 4, marginBottom: 10, lineHeight: 19 }}>Invigilators type this on a student's screen to unlock a test that strict mode paused (for leaving the test window). Leave it blank to turn the unlock off.</Text>
          {d.is_admin === false ? <Banner tone="info" text="Only an administrator can change the PIN." /> : (
            <>
              <Field label="PIN" value={pin ?? d.supervisor_pin ?? ''} onChangeText={setPin} keyboardType="number-pad" />
              <Button title="Save" icon="checkmark" busy={busy} onPress={save} />
            </>
          )}
        </View>
        <Pressable onPress={() => navigation.navigate('CbtLabSetup', { url: B + '/lab-setup' })} style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
          <Icon name="desktop-outline" size={22} color={C.brand} style={{ marginRight: 12 }} />
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: '700', color: C.ink }}>Exam lab setup</Text>
            <Text style={{ color: C.muted, fontSize: 13 }}>Lock the lab computers to the exam portal</Text>
          </View>
          <Icon name="chevron-forward" size={18} color={C.faint} />
        </Pressable>
      </>
    )}</PageView>
  );
}

const LAB: [IconName, string, string][] = [
  ['link-outline', 'Open the portal on every computer', 'Use the address below in Chrome or Edge on each lab computer.'],
  ['expand-outline', 'Run it full screen (kiosk)', 'Start the browser in kiosk mode so students cannot leave the page: e.g. chrome --kiosk <portal address>. On Windows, put that in a desktop shortcut.'],
  ['shield-checkmark-outline', 'Turn on strict mode for the test', 'Strict mode pauses a test when a student leaves the window; an invigilator unlocks it with the supervisor PIN.'],
  ['key-outline', 'Hand out portal passwords', 'Print the student password slips before the test so each student signs in with their own account.'],
  ['wifi-outline', 'Check the network', 'Every computer needs to reach the portal. Answers save as students go, so a short drop does not lose work.'],
  ['pulse-outline', 'Watch it live', 'Open the test\'s live monitor to see who has started, who is stuck and who has submitted.'],
];

/** How to set up the exam lab. */
export function CbtLabSetupScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/lab-setup');
  const d = p.data;
  const [copied, setCopied] = useState(false);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Exam lab setup" sub="Getting the computers ready for a CBT test" />
        <View style={[s.card, { backgroundColor: tbg('#eef2ff'), borderColor: tbd('#c7d2fe') }]}>
          <Text style={{ color: C.slate, fontSize: 13 }}>Exam portal address</Text>
          <Text selectable style={{ color: C.brand, fontWeight: '800', fontSize: 16, marginVertical: 6 }}>{d.portal_url}</Text>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button title={copied ? 'Copied' : 'Copy'} icon={copied ? 'checkmark' : 'copy-outline'} kind="soft" style={{ flex: 1 }} onPress={async () => { await Clipboard.setStringAsync(d.portal_url); setCopied(true); setTimeout(() => setCopied(false), 1500); }} />
            <Button title="Open" icon="open-outline" kind="soft" style={{ flex: 1 }} onPress={() => Linking.openURL(d.portal_url)} />
          </View>
        </View>
        {LAB.map(([icon, title, text], i) => (
          <View key={i} style={[s.card, { flexDirection: 'row' }]}>
            <View style={{ width: 34, height: 34, borderRadius: 17, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
              <Icon name={icon} size={18} color={C.brand} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ fontWeight: '700', color: C.ink }}>{i + 1}. {title}</Text>
              <Text style={{ color: C.slate, marginTop: 3, lineHeight: 19 }}>{text}</Text>
            </View>
          </View>
        ))}
        <View style={{ flexDirection: 'row', gap: 8, marginBottom: 16 }}>
          <Button title="Passwords" icon="key-outline" kind="ghost" style={{ flex: 1 }} onPress={() => navigation.navigate('CbtPasswords', { url: d.nav?.passwords || B + '/passwords' })} />
          <Button title="Supervisor PIN" icon="lock-closed-outline" kind="ghost" style={{ flex: 1 }} onPress={() => navigation.navigate('CbtSettings', { url: B + '/settings' })} />
        </View>
      </>
    )}</PageView>
  );
}

/** Fill a test with past questions from the Mock JAMB bank. */
export function CbtFillFromJambScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [picked, setPicked] = useState<string[]>([]);
  const [count, setCount] = useState('20');
  const [marks, setMarks] = useState('1');
  const [busy, setBusy] = useState(false);
  const go = async () => {
    setBusy(true);
    const r = await act(p.url.split('?')[0], { topics: picked, count, marks });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    navigation.goBack();
  };
  return (
    <PageView p={p} footer={() => d?.total ? (
      <SaveBar text={picked.length ? `${picked.length} topic${picked.length === 1 ? '' : 's'}` : 'Any topic'} sub={`Up to ${count || 0} random questions`}>
        <Button title="Add questions" icon="add" busy={busy} onPress={go} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const avail = picked.length ? (d.topics || []).filter((t: any) => picked.includes(t.value)).reduce((n: number, t: any) => n + t.count, 0) : d.total;
      return (
        <>
          <Head title="Fill from the Mock JAMB bank" sub={d.e?.title} />
          {banner}
          {d.total ? (
            <>
              <Text style={{ color: C.slate, marginBottom: 10, lineHeight: 20 }}>A random set of past questions for {d.e?.subject_name || 'this subject'} is copied into the test. Questions it already has are skipped.</Text>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Field label="How many" value={count} onChangeText={setCount} keyboardType="number-pad" style={{ flex: 1 }} />
                <Field label="Marks each" value={marks} onChangeText={setMarks} keyboardType="decimal-pad" style={{ flex: 1 }} />
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                <Text style={{ flex: 1, color: C.slate }}>{avail} available{picked.length ? ' in the ticked topics' : ''}</Text>
                {picked.length ? <Pressable hitSlop={8} onPress={() => setPicked([])}><Text style={{ color: C.brand, fontWeight: '700' }}>Any topic</Text></Pressable> : null}
              </View>
              {(d.topics || []).map((t: any) => (
                <Check key={t.value || '_'} label={t.topic} sub={`${t.count} question${t.count === 1 ? '' : 's'}`} value={picked.includes(t.value)}
                  onChange={(v) => setPicked(v ? [...picked, t.value] : picked.filter((x) => x !== t.value))} />
              ))}
            </>
          ) : <Blank icon="library-outline" title="No bank questions for this subject" text="The Mock JAMB bank has no standalone questions for this test's subject yet." />}
        </>
      );
    }}</PageView>
  );
}

const KIND: Record<string, [IconName, string]> = { login: ['log-in-outline', '#0369a1'], cbt: ['desktop-outline', '#4f46e5'], mock: ['document-text-outline', '#7c3aed'], study: ['book-outline', '#15803d'] };

/** One student's portal activity over the last week, month or quarter. */
const DIR: Record<string, [string, string]> = { improving: ['Going up', '#15803d'], declining: ['Going down', '#b91c1c'], steady: ['Steady', '#475569'], new: ['Not enough yet', '#94a3b8'] };
const WD = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
const HEAT = ['#eef2ff', '#c7d2fe', '#818cf8', '#4f46e5', '#312e81'];

function ago(iso?: string) {
  if (!iso) return 'not yet';
  const t = new Date(iso.length > 19 ? iso : iso + (iso.includes('T') ? '' : 'T00:00:00'));
  const m = Math.round((Date.now() - +t) / 60000);
  if (isNaN(m)) return iso.slice(0, 10);
  if (m < 2) return 'just now';
  if (m < 60) return `${m} min ago`;
  if (m < 1440) return `${Math.round(m / 60)} h ago`;
  const dd = Math.round(m / 1440);
  return dd < 45 ? `${dd} day${dd === 1 ? '' : 's'} ago` : t.toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' });
}

/** Performance by subject: level, direction, weekly practice bars, weakest topics. */
function ActPerformance({ perf }: { perf: any }) {
  if (!perf?.subjects?.length) return null;
  const o = perf.overall || {};
  const sub = [o.level != null ? `Average ${o.level}%` : '', o.change != null ? `${o.change > 0 ? 'up' : o.change < 0 ? 'down' : 'no change'}${o.change ? ` ${o.change > 0 ? '+' : ''}${o.change}` : ''} · ${o.improving || 0} going up, ${o.declining || 0} going down` : ''].filter(Boolean).join(' · ');
  return (
    <View style={s.card}>
      <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15 }}>Performance by subject</Text>
      {sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>{sub}</Text> : null}
      {perf.subjects.map((x: any, i: number) => {
        const dr = DIR[x.direction] || DIR.new;
        const bits = [
          ...(x.changes || []).map(([c, w]: any) => `${w} ${c > 0 ? '+' : ''}${c}`),
          x.papers?.length ? 'practice papers: ' + x.papers.slice(-4).map((m: any) => m[1] + '%').join(', ') : '',
          x.mocks?.length ? 'mocks: ' + x.mocks.slice(-4).map((m: any) => m[1] + '%').join(', ') : '',
          x.terms?.length ? 'terms: ' + x.terms.slice(-3).map((m: any) => m[1]).join(', ') : '',
        ].filter(Boolean).join(' · ');
        return (
          <View key={i} style={{ paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderColor: tbd('#e2e8f0') }}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{x.name}</Text>
              <Text style={{ fontWeight: '800', color: C.ink, marginRight: 8 }}>{x.level != null ? `${x.level}%` : '—'}</Text>
              <Text style={{ fontSize: 12, fontWeight: '700', color: tfg(dr[1]) }}>{dr[0]}</Text>
            </View>
            {x.study?.weekly?.length ? (
              <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 26, gap: 3, marginTop: 5 }} accessibilityLabel="Practice accuracy each week, last 8 weeks">
                {x.study.weekly.map((v: any, j: number) => (
                  <View key={j} style={{ flex: 1, height: `${v == null ? 6 : Math.max(v, 6)}%`, borderRadius: 2, backgroundColor: tbg(v == null ? '#e2e8f0' : dr[1]) }} />
                ))}
              </View>
            ) : null}
            {x.study || x.cards ? <Text style={{ color: C.slate, fontSize: 12, marginTop: 4 }}>{[
              x.study ? (x.study.n30 ? `Practice: ${x.study.n30} question${x.study.n30 === 1 ? '' : 's'} on ${x.study.days30} day${x.study.days30 === 1 ? '' : 's'} in 30 days (${x.study.n7} this week)${x.study.minutes30 ? `, ${x.study.minutes30} min` : ''}` : 'No practice in 30 days') : '',
              x.cards ? `flashcards ${x.cards.total} (${x.cards.mastered} mastered${x.cards.due ? `, ${x.cards.due} due` : ''})` : '',
            ].filter(Boolean).join(' · ')}</Text> : null}
            {bits ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 2 }}>{bits}</Text> : null}
            {x.weak?.length ? <Text style={{ color: C.slate, fontSize: 12, marginTop: 2 }}>Weakest: {x.weak.map((t: any) => `${t.topic} (${t.accuracy}%)`).join(', ')}</Text> : null}
          </View>
        );
      })}
      <Text style={{ color: C.faint, fontSize: 11.5, marginTop: 6 }}>Level: practice on the app and website in the last 4 weeks, else all practice in 8 weeks, else the latest practice paper, mock or test. Going up or down: practice counts double, then practice papers, mocks, tests and term results. Bars: practice accuracy each of the last 8 weeks.</Text>
    </View>
  );
}

/** Time on the portal, busy hours, signed-in devices and all devices. */
function ActUsage({ d, onSignOut, busy }: { d: any; onSignOut: () => void; busy: boolean }) {
  const sp = d.spent || {}, hr = d.hours || {};
  return (
    <>
      {d.perf?.needs_work?.length ? (
        <View style={s.card}>
          <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15, marginBottom: 4 }}>What needs work</Text>
          {d.perf.needs_work.slice(0, 10).map(([kind, text]: any, i: number) => (
            <View key={i} style={{ flexDirection: 'row', marginTop: 4 }}>
              <Icon name={kind === 'down' || kind === 'low' ? 'trending-down-outline' : kind === 'memorised' ? 'repeat-outline' : kind === 'stale' ? 'time-outline' : 'arrow-forward-circle-outline'} size={17} color={tfg(kind === 'down' || kind === 'low' ? '#b91c1c' : kind === 'memorised' || kind === 'stale' ? '#b45309' : C.brand)} style={{ marginRight: 8, marginTop: 1 }} />
              <Text style={{ flex: 1, color: C.slate, lineHeight: 19 }}>{text}</Text>
            </View>
          ))}
        </View>
      ) : null}
      <View style={s.card}>
        <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15 }}>Time on the portal</Text>
        <Text style={{ color: C.muted, fontSize: 12.5 }}>{sp.total || 0} min in {d.days} days{sp.app || sp.web ? ` · app ${sp.app || 0}, website ${sp.web || 0}` : ''}</Text>
        <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 54, gap: 2, marginVertical: 8 }} accessibilityLabel="Minutes on the portal each day">
          {(sp.days || []).map((x: any, i: number) => <View key={i} style={{ flex: 1, height: `${Math.max(x.pct || 0, 3)}%`, borderRadius: 2, backgroundColor: tbg(x.minutes ? C.brand : '#e2e8f0') }} />)}
        </View>
        {(sp.areas || []).map(([k, m]: any) => (
          <View key={k} style={{ flexDirection: 'row', paddingVertical: 2 }}><Text style={{ flex: 1, color: C.slate }}>{k}</Text><Text style={{ fontWeight: '700', color: C.ink }}>{m} min</Text></View>
        ))}
        {sp.top?.length ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>Most time on: {sp.top.slice(0, 4).map(([k, m]: any) => `${k} (${m} min)`).join(', ')}</Text> : null}
      </View>
      <View style={s.card}>
        <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15 }}>When they use the portal</Text>
        <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>{hr.busiest ? `Busiest ${hr.busiest}` : 'No history yet'}</Text>
        {(hr.cells || []).map((row: any[], i: number) => (
          <View key={i} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 2 }}>
            <Text style={{ width: 32, fontSize: 11, color: C.muted }}>{WD[i]}</Text>
            {row.map((c: any, j: number) => <View key={j} style={{ flex: 1, height: 11, marginRight: 1, borderRadius: 2, backgroundColor: tbg(HEAT[Math.min(c.lvl || 0, 4)]) }} />)}
          </View>
        ))}
        <View style={{ flexDirection: 'row', marginLeft: 32 }}>{['0', '6', '12', '18'].map((h) => <Text key={h} style={{ flex: 1, fontSize: 10.5, color: C.faint }}>{h}:00</Text>)}</View>
      </View>
      <View style={s.card}>
        <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15, marginBottom: 4 }}>Signed in now ({(d.sessions || []).length})</Text>
        {(d.sessions || []).map((t: any, i: number) => (
          <View key={i} style={{ paddingVertical: 5 }}>
            <Text style={{ fontWeight: '700', color: C.ink }}>{t.device || (t.kind === 'student' ? 'Phone app' : 'Website')}</Text>
            <Text style={{ color: C.muted, fontSize: 12.5 }}>{t.kind === 'student' ? 'App' : 'Kept signed in on the website'} · since {(t.created_at || '').slice(0, 10) || '—'} · last used {ago(t.last_used_at)}</Text>
          </View>
        ))}
        {!d.sessions?.length ? <Text style={{ color: C.muted, fontSize: 13 }}>Not signed in on the app, or kept signed in on a browser.</Text> : null}
        {d.can_sign_out && d.sessions?.length ? (
          <>
            <Button title="Sign out of every device" icon="power-outline" kind="ghost" busy={busy} onPress={onSignOut} style={{ marginTop: 8 }} />
            <Text style={{ color: C.faint, fontSize: 11.5, marginTop: 4 }}>For a lost or stolen phone. Changing their portal password does the same.</Text>
          </>
        ) : null}
      </View>
      <View style={s.card}>
        <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15, marginBottom: 4 }}>Devices ({(d.devices || []).length})</Text>
        {(d.devices || []).map((x: any, i: number) => (
          <View key={i} style={{ paddingVertical: 5 }}>
            <Text style={{ fontWeight: '700', color: C.ink }}>{x.label}</Text>
            <Text style={{ color: C.muted, fontSize: 12.5 }}>First {ago(x.first)} · last {ago(x.last)} · {x.logins} sign-in{x.logins === 1 ? '' : 's'}</Text>
            {x.others?.length ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5 }}>Also used by {x.others.join(', ')}</Text> : null}
          </View>
        ))}
        {!d.devices?.length ? <Text style={{ color: C.muted, fontSize: 13 }}>Recorded from the next sign-in.</Text> : null}
      </View>
    </>
  );
}

function ActJamb({ j }: { j: any }) {
  if (!j) return null;
  const sub = j.ready ? `${j.confidence ? j.confidence[0].toUpperCase() + j.confidence.slice(1) : ''} estimate from ${j.answered} answers${j.mock ? ` and the ${j.mock.name} mock` : ''}` : `${j.answered} answers so far`;
  return (
    <Panel icon="school-outline" title="Projected JAMB score" sub={sub}>
      {j.ready ? (
        <>
          <View style={{ flexDirection: 'row', alignItems: 'flex-end', flexWrap: 'wrap' }}>
            <Text style={{ fontSize: 30, fontWeight: '800', color: C.ink }}>{j.total}</Text>
            <Text style={{ color: C.muted, marginLeft: 6, marginBottom: 5 }}>/ {j.out_of}{j.target ? `  ·  target ${j.target} (${j.total >= j.target ? 'reached' : `${j.target - j.total} to go`})` : ''}</Text>
          </View>
          {(j.subjects || []).map((r: any) => (
            <View key={r.name} style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 4 }}>
              <Text style={{ color: C.ink, flex: 1 }}>{r.name} <Text style={{ color: C.muted, fontSize: 12 }}>· {r.answered} answers</Text></Text>
              <Text style={{ color: C.ink, fontWeight: '700' }}>{r.score ?? '—'}<Text style={{ color: C.muted, fontWeight: '400' }}>/100</Text></Text>
            </View>
          ))}
          {j.tip ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>Most points to gain: {j.tip.topic} in {j.tip.subject} (about +{j.tip.points}).</Text> : null}
          {j.scaled ? <Text style={{ color: C.muted, fontSize: 12.5 }}>Fewer than four JAMB subjects practised: scaled to 400.</Text> : null}
        </>
      ) : <Text style={{ color: C.muted }}>Not enough yet: {j.need} more answers in their JAMB subjects before an estimate is shown.</Text>}
    </Panel>
  );
}

/** How far the student has got in the JAMB novel: chapters finished, where they stopped, this week's plan. */
function ActPapers({ papers, n, trend }: { papers: any[]; n: number; trend?: any[] }) {
  const [all, setAll] = useState(false);       // the latest 3 at first: drawing 20 papers made the page slow
  if (!papers?.length) return null;
  const shown = all ? papers : papers.slice(0, 3);
  return (
    <View style={s.card}>
      <Text style={{ color: C.ink, fontWeight: '800', fontSize: 15, marginBottom: 2 }}>Practice papers</Text>
      <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>{n} sat{n > papers.length ? ` · latest ${papers.length} shown` : ''}</Text>
      {(trend || []).length >= 2 ? <View style={{ marginBottom: 8 }}><TrendChart rows={trend!} /></View> : null}
      {shown.map((p: any) => (
        <View key={p.id} style={{ borderTopWidth: 1, borderTopColor: C.line, paddingTop: 8, marginTop: 6 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
            <View style={{ backgroundColor: tbg(p.color), borderRadius: 8, padding: 5, marginRight: 8 }}><Icon name={p.ion} size={15} color="#fff" /></View>
            <View style={{ flex: 1 }}>
              <Text style={{ color: tfg(p.color), fontWeight: '700' }}>{p.name}</Text>
              <Text style={{ color: C.muted, fontSize: 12 }}>{(p.submitted_at || '').slice(0, 16).replace('T', ' ')} · {p.tag}</Text>
            </View>
            <Text style={{ color: C.ink, fontWeight: '800' }}>{p.total} / {p.out_of}</Text>
          </View>
          {p.subjects.map((x: any) => (
            <View key={x.name} style={{ marginTop: 5, marginLeft: 33 }}>
              <View style={{ flexDirection: 'row' }}>
                <Text style={{ color: C.ink, flex: 1 }}>{x.name} <Text style={{ color: C.muted, fontSize: 12 }}>{x.correct} of {x.total} right</Text></Text>
                <Text style={{ color: tfg(x.score >= 70 ? C.good : x.score >= 50 ? C.warn : C.bad), fontWeight: '700' }}>{x.score}</Text>
              </View>
              {x.weak?.length ? <Text style={{ color: C.muted, fontSize: 12 }}>Weak: {x.weak.map((t: any) => `${t.topic} (${t.right}/${t.total})`).join(', ')}</Text> : null}
            </View>
          ))}
        </View>
      ))}
      {papers.length > shown.length ? <Button title={`Show ${papers.length - shown.length} more paper${papers.length - shown.length === 1 ? '' : 's'}`} kind="ghost" style={{ marginTop: 8 }} onPress={() => setAll(true)} /> : null}
    </View>
  );
}

function ActNovel({ n }: { n: any }) {
  if (!n) return null;
  const lastAt = n.last_at || n.place?.at;
  const at = lastAt ? String(lastAt).slice(0, 16).replace('T', ' ') : '';
  const row = (k: string, v: string) => (
    <View key={k} style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 4, gap: 10 }}>
      <Text style={{ color: C.muted, fontSize: 13 }}>{k}</Text>
      <Text style={{ color: C.ink, fontWeight: '700', fontSize: 13, flex: 1, textAlign: 'right' }}>{v}</Text>
    </View>
  );
  return (
    <Panel icon="book-outline" title={`Novel: ${n.title}`} sub={`${n.finished} of ${n.total} chapters finished · ${n.overall}% of the book`}>
      <View style={{ height: 10, borderRadius: 6, backgroundColor: tbg('#e2e8f0'), overflow: 'hidden', marginBottom: 8 }}>
        <View style={{ width: `${n.overall}%`, height: '100%', backgroundColor: tbg('#0d9488'), borderRadius: 6 }} />
      </View>
      {n.place || !n.summary ? row('Stopped at', n.place ? `Chapter ${n.place.chapter}${n.place.title ? `: ${n.place.title}` : ''} · ${n.place.pct}% through it` : "Hasn't started reading") : null}
      {n.summary ? row('Last read a summary', `Chapter ${n.summary.chapter}${n.summary.title ? `: ${n.summary.title}` : ''} (summary)`) : null}
      {at ? row('Last read', at) : null}
      {n.furthest && n.place && n.furthest !== n.place.chapter ? row('Furthest chapter opened', `Chapter ${n.furthest}`) : null}
      {row('Reading time', `${n.today_minutes} min today · ${n.minutes_week} min in 7 days${n.streak ? ` · ${n.streak}-day streak` : ''}`)}
      {n.week?.length ? row("This week's plan", n.week.map((c: any) => `Ch ${c.number}${c.read ? ' ✓' : ''}`).join(', ')) : null}
      {n.plan_note ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{n.plan_note}</Text> : null}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 8 }}>
        {(n.chapters || []).map((c: any) => (
          <View key={c.number} accessibilityLabel={`Chapter ${c.number}: ${c.done ? 'finished' : c.pct ? `${c.pct}% read` : 'not opened'}`}
            style={{ minWidth: 30, paddingHorizontal: 6, paddingVertical: 2, borderRadius: 7, borderWidth: 1,
              borderColor: tbd(c.done || c.pct ? '#0d9488' : '#e2e8f0'), backgroundColor: tbg(c.done ? '#0d9488' : c.pct ? '#ccfbf1' : 'transparent') }}>
            <Text style={{ fontSize: 11.5, textAlign: 'center', color: c.done ? '#fff' : tfg(c.pct ? '#0f766e' : '#64748b'), fontWeight: c.pct && !c.done ? '700' : '400' }}>
              {c.number}{c.pct && !c.done ? ` · ${c.pct}%` : ''}
            </Text>
          </View>
        ))}
      </View>
    </Panel>
  );
}

export function CbtStudentTopicsScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Study history by topic" sub={[d.st?.name, d.st?.student_id].filter(Boolean).join(' · ')} />
        {banner}
        <StudyTopics topics={d.topics} url={d.submit_url} who="this student's" onDone={p.refresh} notify={notify} />
      </>
    )}</PageView>
  );
}

// "What they did": the first `n` events, day headings kept (a busy student has
// up to 300; drawing them all at once made the page slow to open).
const countEvents = (groups: any[] | undefined) => (groups || []).reduce((t, [, evs]: any) => t + evs.length, 0);
function cut(groups: any[], n: number) {
  const out: any[] = [];
  for (const [date, evs] of groups) {
    if (n <= 0) break;
    out.push([date, evs.slice(0, n)]);
    n -= evs.length;
  }
  return out;
}

export function CbtStudentActivityScreen({ route, navigation: nav }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState(false);
  const [upto, setUpto] = useState(40);
  const signOut = async () => {
    if (!(await confirm(`Sign ${d.st?.name || 'this student'} out of every device?`, 'Every phone and browser they are signed in on. They will need their password to sign in again.', 'Sign out'))) return;
    setBusy(true);
    const r = await act(`${B}/activity/${d.st?.id}/sign-out`);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    notify('success', 'Signed out of every device.');
    p.refresh();
  };
  const time = (iso: string) => (iso || '').slice(11, 16);
  const day = (iso: string) => { const x = new Date(iso + 'T00:00:00'); return isNaN(+x) ? iso : x.toLocaleDateString(undefined, { weekday: 'short', day: 'numeric', month: 'short' }); };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={d.st?.name || 'Student'} sub={[d.st?.student_id, d.where].filter(Boolean).join(' · ')} />
        <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
          <View style={{ width: 10, height: 10, borderRadius: 5, marginRight: 10, backgroundColor: tbg(d.online ? C.good : C.faint) }} />
          <View style={{ flex: 1 }}>
            <Text style={{ fontWeight: '700', color: C.ink }}>{d.online ? `Online: ${d.pres?.activity || 'on the portal'}${d.idle ? ' (idle)' : ''}` : 'Not online'}</Text>
            <Text style={{ color: C.muted, fontSize: 13 }}>{d.last_login?.[0] ? `Last sign-in ${d.last_login[0].slice(0, 16).replace('T', ' ')}${d.last_login[1] ? ` · ${d.last_login[1]}` : ''}` : 'Never signed in'}</Text>
          </View>
        </View>
        <Seg value={d.days} onChange={(v) => p.go({ days: v })} options={[{ value: 7, label: '7 days' }, { value: 30, label: '30 days' }, { value: 90, label: '90 days' }]} />
        {banner}
        <Tiles hero items={[{ label: 'Days active', value: d.days_active }, { label: 'Sign-ins', value: d.n_logins }, { label: 'Practice answers', value: d.n_answers }]} />
        <Tiles items={[{ label: 'Minutes today', value: d.spent?.today ?? 0 }, { label: 'Per day used', value: `${d.spent?.average ?? 0} min` }, { label: 'Wrong passwords', value: d.failed ?? 0 }]} />
        <ActJamb j={d.jamb} />
        <ActPapers papers={d.papers} n={d.n_papers} trend={d.trend} />
        <ActNovel n={d.novel} />
        <ActPerformance perf={d.perf} />
        <ActUsage d={d} onSignOut={signOut} busy={busy} />
        {d.can_clear_topics ? <Button title="Study history by topic" icon="layers-outline" kind="ghost" style={{ marginBottom: 10 }}
          onPress={() => nav.navigate('CbtStudentTopics', { url: `${B}/activity/${d.st?.id}/topics` })} /> : null}
        <Text style={{ color: C.ink, fontWeight: '800', fontSize: 15, marginTop: 6, marginBottom: 2 }}>What they did</Text>
        {cut(d.groups || [], upto).map(([date, evs]: any) => (
          <View key={date} style={{ marginBottom: 6 }}>
            <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6, marginTop: 4 }}>{day(date)}</Text>
            {evs.map((e: any, i: number) => {
              const k = KIND[e.kind] || ['ellipse-outline', C.muted];
              return (
                <View key={i} style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }]}>
                  <Icon name={k[0]} size={19} color={tfg(k[1])} style={{ marginRight: 10 }} />
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink, fontWeight: '600' }}>{e.title}</Text>
                    {e.detail ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{e.detail}</Text> : null}
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{time(e.at)}</Text>
                </View>
              );
            })}
          </View>
        ))}
        {countEvents(d.groups) > upto ? <Button title={`Show more (${countEvents(d.groups) - upto} left)`} kind="ghost" style={{ marginBottom: 10 }} onPress={() => setUpto(upto + 60)} /> : null}
        {!d.groups?.length ? <Blank icon="time-outline" title="No activity" text={`Nothing in the last ${d.days} days.`} /> : null}
      </>
    )}</PageView>
  );
}
