import React, { useEffect, useMemo, useState } from 'react';
import { Image, Linking, Platform, Pressable, ScrollView, Share, View } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import * as Clipboard from 'expo-clipboard';
import { hasWebView } from '../webview';
import * as ImagePicker from 'expo-image-picker';
import { getViewBranch, setViewBranch } from '../api';
import { cameraAllowed } from '../camera';
import { confirm } from '../confirm';
import { act, canWrite, upload, uploadMany, useSite, withQuery } from '../site';
import { getWebView } from '../webview';
import MathList, { canDrawMaths } from '../components/MathList';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, LIST_CARD } from '../kit';
import { Button, C, Field, Icon, s, Text } from '../ui';
import { DateParts } from './students/common';
import { Line, Pill, useRefocus, useRun } from './admin/HrScreens';
import { tbg, tfg, tbd } from '../theme';

/* The website's remaining stand-alone pages: the Mock JAMB study area (set
 * work and follow it, topic notes), batch-scanning WAEC/JAMB results,
 * background tasks, the branch overview with branch switching, dashboard
 * widgets, the error log, sharing the school's links, per-term assessment
 * settings and importing teachers into the timetable generator. */

const today = () => new Date().toISOString().slice(0, 10);
const pct = (a: number, b: number) => (b ? Math.round((100 * a) / b) : 0);

function Bar({ value, color = C.brand }: { value: number; color?: string }) {
  return (
    <View style={{ height: 6, borderRadius: 3, backgroundColor: tbg('#e2e8f0'), overflow: 'hidden', marginTop: 6 }}>
      <View style={{ width: `${Math.max(0, Math.min(100, value))}%`, height: 6, backgroundColor: tbg(color) }} />
    </View>
  );
}

/* ───────────────────────── Mock JAMB study area ───────────────────────── */

const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const DAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
/** '2026-12-18' as "18 Dec 2026" (long) or "Fri 18 Dec". */
function niceDate(iso?: string | null, withDay = false) {
  if (!iso) return '';
  const [y, m, dd] = String(iso).slice(0, 10).split('-').map(Number);
  if (!y || !m || !dd) return String(iso);
  const dt = new Date(y, m - 1, dd);
  return withDay ? `${DAY[dt.getDay()]} ${dd} ${MON[m - 1]}` : `${dd} ${MON[m - 1]} ${y}`;
}

/** A website-style card: an icon and a title, then its body. */
function SaCard({ icon, title, right, children }: { icon: any; title: string; right?: React.ReactNode; children: React.ReactNode }) {
  return (
    <View style={[s.card, { marginTop: 12 }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
        <Icon name={icon} size={18} color={C.brand} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, color: C.ink, fontWeight: '800', fontSize: 16 }}>{title}</Text>
        {right}
      </View>
      {children}
    </View>
  );
}

function SetRow({ title, sub, pill, first, children }: { title: string; sub: string; pill?: React.ReactNode; first?: boolean; children?: React.ReactNode }) {
  return (
    <View style={{ paddingVertical: first ? 0 : 12, paddingBottom: 12, borderTopWidth: first ? 0 : 1, borderTopColor: C.line }}>
      <Text style={{ color: C.ink, fontWeight: '700' }}>{title}{pill}</Text>
      <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18, marginTop: 3 }}>{sub}</Text>
      {children}
    </View>
  );
}

/** Study work set for classes, repeated questions, JAMB novels and the
 *  students' study page settings. */
export function StudyAdminScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/study');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [w, setW] = useState<any>(null);
  const [nov, setNov] = useState<any>(null);
  const [set, setSet] = useState<any>(null);
  useEffect(() => {
    if (d) setSet({ exam_date: d.exam_date || '', novel: d.novel_chosen || '', leaderboard: !!d.leaderboard, challenges: d.challenges !== false, qtypes: d.qtypes || 'auto', ai: !!d.ai_enabled,
      ai_model: d.ai_model || '', parent_weekly: !!d.parent_weekly });
  }, [d]);
  const edit = canWrite(d, 'mock_jamb_study_edit');
  const newWork = () => {
    const sid = Object.keys(d.subjects || {})[0] || '';
    const classes = d.classes || [];
    setW({ title: '', subject_id: sid, n: '20', topic: '', year: '', class_id: classes.length ? String(classes[classes.length - 1].id) : '', arm_id: '', due_date: '', note: '' });
  };
  const saveWork = async () => { if (await run('/mock-jamb/study/work/new', w)) setW(null); };
  const saveSettings = () => run('/mock-jamb/study/settings', {
    exam_date: set.exam_date, novel: set.novel, ai_model: set.ai_model,
    leaderboard: set.leaderboard ? '1' : '', challenges: set.challenges ? '1' : '', ...(d.can_set_qtypes ? { qtypes: set.qtypes } : {}),
    ai: set.ai ? '1' : '', parent_weekly: set.parent_weekly ? '1' : '' });
  return (
    <PageView p={p}>{() => {
      const works: any[] = d.works || [];
      const open = works.filter((x) => x.due_date && x.due_date >= today()).length;
      const days = d.exam_date ? Math.round((new Date(d.exam_date).getTime() - Date.now()) / 86400000) : null;
      const subj = w ? (d.subjects || {})[w.subject_id] || { topics: [], years: [] } : null;
      return (
        <>
          <Head title="Study area" sub="Set work for a class and follow who finished"
            right={<ActionMenu items={[
              { icon: 'book-outline', label: 'Topic notes', onPress: () => navigation.push('StudyNotes', { url: '/mock-jamb/study/notes' }) },
              { icon: 'shuffle-outline', label: `New numbers${d.variants_waiting ? ` (${d.variants_waiting} to approve)` : ''}`, onPress: () => navigation.push('StudyVariants', { url: '/mock-jamb/study/variants?show=pending' }) },
              { icon: 'flag-outline', label: `Question reports${d.reports_open ? ` (${d.reports_open})` : ''}`, onPress: () => navigation.push('MockReports', { url: '/mock-jamb/bank/reports' }) },
              { icon: 'library-outline', label: 'Novel PDFs, chapters and questions', onPress: () => navigation.push('MockNovels', { url: '/mock-jamb/novels' }) },
            ]} />} />
          {banner}
          {d.variants_waiting ? (
            <Pressable onPress={() => navigation.push('StudyVariants', { url: '/mock-jamb/study/variants?show=pending' })} accessibilityRole="button"
              style={[s.card, { flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#eef2ff'), borderColor: tbd('#c7d2fe') }]}>
              <Icon name="shuffle-outline" size={20} color={C.brand} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{d.variants_waiting} question{d.variants_waiting === 1 ? '' : 's'} waiting for new-number approval</Text>
                <Text style={{ color: C.slate, fontSize: 12.5 }}>Students get new numbers only after you approve. Tap to review.</Text>
              </View>
              <Icon name="chevron-forward" size={18} color={C.muted} />
            </Pressable>
          ) : null}
          <Tiles hero items={[
            { label: 'Study work set', value: works.length, sub: `${open} still open` },
            { label: 'Questions reported', value: d.reports_open || 0, tone: d.reports_open ? 'bad' : 'good', sub: d.reports_open ? 'waiting for a check' : 'nothing waiting',
              onPress: () => navigation.push('MockReports', { url: '/mock-jamb/bank/reports' }) },
            { label: 'JAMB date', value: d.exam_date ? niceDate(d.exam_date) : 'Not set', sub: days != null && days >= 0 ? `${days} days to go` : 'students see a countdown' },
            { label: 'AI explanations', value: d.ai_enabled && d.ai_ready ? 'On' : 'Off', sub: d.ai_enabled && d.ai_ready ? 'saved once, reused' : d.ai_enabled ? 'needs an API key' : 'turn on below' },
          ]} />

          <SaCard icon="list-outline" title="Study work"
            right={edit && Object.keys(d.subjects || {}).length ? <Button title="Set work" icon="add" kind="soft" onPress={newWork} style={{ minHeight: 38 }} /> : undefined}>
            {!works.length ? <Text style={{ color: C.muted, lineHeight: 20 }}>{Object.keys(d.subjects || {}).length ? 'No study work yet. Tap “Set work” and pick a subject, topic and class: every student in the class gets the same questions on their study page, and you see who finished and which topics the class found hardest.' : 'There are no objective questions in the bank yet.'}</Text> : works.map((x, i) => {
              const late = x.due_date && x.due_date < today();
              return (
                <Pressable key={x.id} onPress={() => navigation.push('StudyWork', { url: `/mock-jamb/study/work/${x.id}`, name: x.title })}
                  style={{ paddingVertical: 11, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }} numberOfLines={1}>{x.title || x.name}</Text>
                    <Text style={{ color: C.ink, fontWeight: '800' }}>{x.finished}/{x.class_size} <Text style={{ color: C.muted, fontWeight: '400', fontSize: 12 }}>finished</Text></Text>
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>
                    {[x.subject_name, `${(d.cls_names || {})[x.class_id] || ''}${x.arm_id ? ' ' + ((d.arm_names || {})[x.arm_id] || '') : ''}`, `${x.total} questions`].filter(Boolean).join(' · ')}
                    {x.due_date ? <Text style={{ color: tfg(late ? C.bad : C.muted) }}> · due {niceDate(x.due_date, true)}</Text> : null}
                  </Text>
                  <Bar value={pct(x.finished, x.class_size)} />
                </Pressable>
              );
            })}
          </SaCard>

          <SaCard icon="repeat-outline" title="Repeated questions">
            <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18, marginBottom: 8 }}>Finds past questions asked in more than one paper — word for word or reworded — and groups them, so students can see what examiners keep coming back to (Study → a subject → Repeated questions). Run it again after downloading new questions.</Text>
            {(d.rep_subjects || []).map(([name, n]: any) => <Line key={name} title={name} right={<Text style={{ color: C.ink, fontWeight: '700' }}>{n} repeated question{n === 1 ? '' : 's'}</Text>} />)}
            {d.rep_job && ['queued', 'running'].includes(d.rep_job.status) ? <Text style={{ color: C.brand, marginTop: 6 }}>{d.rep_job.message || 'Working…'}</Text>
              : d.rep_job?.finished_at ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>Last run {String(d.rep_job.finished_at).slice(0, 16).replace('T', ' ')}{d.rep_job.status === 'failed' ? ` — failed: ${d.rep_job.message}` : ''}</Text> : null}
            {edit ? <Button title={(d.rep_subjects || []).length ? 'Find repeated questions again' : 'Find repeated questions'} icon="search" style={{ marginTop: 10 }}
              disabled={d.rep_job && ['queued', 'running'].includes(d.rep_job.status)} onPress={() => run('/mock-jamb/study/repeats', {})} /> : null}
          </SaCard>

          <SaCard icon="book-outline" title="JAMB novels"
            right={edit ? <Button title="Add" icon="add" kind="soft" onPress={() => setNov({ title: '', author: '', first: '', last: '', characters: '' })} style={{ minHeight: 38 }} /> : undefined}>
            <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18 }}>When JAMB names a new recommended text, add it here. It becomes the novel for those UTME years everywhere: students' Novel practice, new mock papers, and tagging of downloaded questions. The main characters' names help recognise questions about the book.</Text>
            <Button title="PDF, chapters & practice questions" icon="library-outline" kind="ghost" onPress={() => navigation.push('MockNovels', { url: '/mock-jamb/novels' })} style={{ marginTop: 8, marginBottom: 4, minHeight: 40 }} />
            {(d.novel_list || []).map((n: any, i: number) => {
              const mine = (d.novel_custom || []).includes((n.title || '').toLowerCase());
              return (
                <Line key={n.value || n.title} first={!i} title={n.title}
                  sub={[n.author || 'Author not given', n.years ? `UTME ${n.years}` : '', mine ? 'added by your school' : ''].filter(Boolean).join(' · ')}
                  right={mine && edit ? <Pressable hitSlop={8} onPress={async () => { if (await confirm(`Remove ${n.title}?`, 'It stops being a JAMB novel for your students.', 'Remove')) run('/mock-jamb/study/novels', { action: 'remove', title: n.title }); }}>
                    <Icon name="trash-outline" size={18} color={C.bad} /></Pressable> : undefined} />
              );
            })}
          </SaCard>

          {set ? (
            <SaCard icon="options-outline" title="Study page settings">
              <View pointerEvents={edit ? 'auto' : 'none'} style={{ opacity: edit ? 1 : 0.6 }}>
                <SetRow first title="JAMB exam date" sub="Students see a countdown with how many weak topics they have left, and their Daily mix grows to 4 questions a subject in the last 60 days and 5 in the last 30.">
                  <DateParts label="" value={set.exam_date} onChange={(v: string) => setSet({ ...set, exam_date: v })} fromYear={new Date().getFullYear()} toYear={new Date().getFullYear() + 2} />
                </SetRow>
                <SetRow title="Novel to study" sub={`The JAMB recommended novel students practise from their study page. Automatic picks the text JAMB set for the coming UTME${d.novel_auto ? ` (now: ${String(d.novel_auto).split(' — ')[0]})` : ''}.`}>
                  <Select label="" value={set.novel} blank="Automatic"
                    options={(d.novel_titles || []).map(([t, n]: any) => ({ value: t, label: `${String(t).split(' — ')[0]} (${n})` }))} onChange={(v) => setSet({ ...set, novel: v })} />
                </SetRow>
                <SetRow title="Questions students study" sub={`Automatic shows both, then objective only in the 3 months before JAMB, and both again after it. A choice made here lasts until that JAMB date.${d.can_set_qtypes ? '' : ' Only an admin can change this.'}`}>
                  {d.can_set_qtypes ? <Seg options={(d.qtype_choices || []).map(([k, l]: any) => ({ value: k, label: k === 'auto' ? 'Auto' : k === 'both' ? 'Both' : l.replace(' only', '') }))} value={set.qtypes} onChange={(v) => setSet({ ...set, qtypes: v })} />
                    : <Text style={{ color: C.ink, marginTop: 6 }}>{(d.qtype_choices || []).find(([k]: any) => k === set.qtypes)?.[1] || 'Automatic'}</Text>}
                  {d.qtypes_note ? <Text style={{ color: C.brand, fontSize: 12.5, marginTop: 4 }}>{d.qtypes_note}</Text> : null}
                </SetRow>
                <View style={{ borderTopWidth: 1, borderTopColor: C.line, paddingTop: 4 }}>
                  <Check label="Challenge a friend (app)" sub="A student can challenge a classmate: both answer the same 10 past questions and compare scores. On by default." value={set.challenges} onChange={(v) => setSet({ ...set, challenges: v })} />
                </View>
                <View style={{ borderTopWidth: 1, borderTopColor: C.line, paddingTop: 4 }}>
                  <Check label="Weekly class leaderboard" sub="Ranks each class by effort this week (1 point a question, 5 a finished Daily mix), not by marks, so weaker students aren't put off. Names show as first name and initial. Off by default." value={set.leaderboard} onChange={(v) => setSet({ ...set, leaderboard: v })} />
                </View>
                <View style={{ borderTopWidth: 1, borderTopColor: C.line, paddingTop: 4 }}>
                  {d.ai_enabled ? (
                    <View style={{ flexDirection: 'row', marginTop: 8 }}>
                      <Text style={{ fontSize: 11.5, fontWeight: '800', borderRadius: 6, paddingHorizontal: 7, paddingVertical: 2, overflow: 'hidden',
                        backgroundColor: tbg(d.ai_ready ? '#dcfce7' : '#fef3c7'), color: tfg(d.ai_ready ? '#15803d' : '#b45309') }}>
                        {d.ai_ready ? 'working' : d.ai_installed ? 'no API key' : 'package missing'}</Text>
                    </View>
                  ) : null}
                  <Check label={'AI "why?" explanations'} sub="After answering, a student can ask why the key is right. Each explanation is written once by Claude and saved for every student, so you pay once per question (a student can ask for at most 30 new ones a day). If the AI thinks the marked answer is wrong it doesn't explain: it reports the question to you instead. Uses the Anthropic API key from Settings (the one used for OCR and tagging)." value={set.ai} onChange={(v) => setSet({ ...set, ai: v })} />
                </View>
                <SetRow title="Model for explanations" sub="Opus writes the clearest explanations; Haiku costs the least. The AI answer check in the question bank uses it too.">
                  <Select label="" value={set.ai_model} options={(d.ai_models || []).map(([k, l]: any) => ({ value: k, label: l }))} onChange={(v) => setSet({ ...set, ai_model: v })} />
                </SetRow>
                <View style={{ borderTopWidth: 1, borderTopColor: C.line, paddingTop: 4 }}>
                  <Check label="Weekly summary to parents" sub="Every Sunday, parents with an email address get their child's week: days studied, questions answered, accuracy, weakest subject and projected JAMB score. Parents also see this in the parent portal. Needs email sending set up." value={set.parent_weekly} onChange={(v) => setSet({ ...set, parent_weekly: v })} />
                </View>
              </View>
              {edit ? <Button title="Save settings" icon="checkmark" style={{ marginTop: 8 }} onPress={saveSettings} /> : null}
            </SaCard>
          ) : null}

          <Sheet open={!!w} title="Set study work" onClose={() => setW(null)}>
            {w ? (
              <>
                <Field label="Title" value={w.title} onChangeText={(v: string) => setW({ ...w, title: v })} placeholder="e.g. Quadratic equations — before Friday" />
                <Select label="Subject" value={w.subject_id} options={Object.entries(d.subjects || {}).map(([k, v]: any) => ({ value: k, label: v.name }))} onChange={(v) => setW({ ...w, subject_id: v, topic: '', year: '' })} />
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Select style={{ flex: 1 }} label="Topic" value={w.topic} blank="Any topic" options={(subj.topics || []).map((t: string) => ({ value: t, label: t }))} onChange={(v) => setW({ ...w, topic: v })} />
                  <Select style={{ flex: 1 }} label="Year" value={w.year} blank="Any year" options={(subj.years || []).map((t: string) => ({ value: t, label: t }))} onChange={(v) => setW({ ...w, year: v })} />
                </View>
                <Text style={s.label}>Questions</Text>
                <Seg value={w.n} options={(d.work_sizes || [10, 20, 30, 40]).map((n: number) => ({ value: String(n), label: String(n) }))} onChange={(v) => setW({ ...w, n: v })} />
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Select style={{ flex: 1 }} label="Class" value={w.class_id} options={(d.classes || []).map((c: any) => ({ value: String(c.id), label: c.name }))} onChange={(v) => setW({ ...w, class_id: v })} />
                  <Select style={{ flex: 1 }} label="Arm" value={w.arm_id} blank="Every arm" options={(d.arms || []).map((a: any) => ({ value: String(a.id), label: a.name }))} onChange={(v) => setW({ ...w, arm_id: v })} />
                </View>
                <DateParts label="Due (optional)" value={w.due_date} onChange={(v: string) => setW({ ...w, due_date: v })} fromYear={new Date().getFullYear()} toYear={new Date().getFullYear() + 1} />
                <Field label="Note to students (optional)" value={w.note} onChangeText={(v: string) => setW({ ...w, note: v })} />
                <Button title="Set work" icon="paper-plane" disabled={!w.title.trim() || !w.class_id} onPress={saveWork} />
              </>
            ) : null}
          </Sheet>

          <Sheet open={!!nov} title="Add a JAMB novel" onClose={() => setNov(null)}>
            {nov ? (
              <>
                <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>It becomes the novel for those UTME years everywhere: novel practice, new mock papers and question tagging.</Text>
                <Field label="Title" value={nov.title} onChangeText={(v: string) => setNov({ ...nov, title: v })} />
                <Field label="Author" value={nov.author} onChangeText={(v: string) => setNov({ ...nov, author: v })} />
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <View style={{ flex: 1 }}><Field label="First UTME year" value={nov.first} keyboardType="number-pad" onChangeText={(v: string) => setNov({ ...nov, first: v.replace(/\D/g, '') })} /></View>
                  <View style={{ flex: 1 }}><Field label="Last UTME year" value={nov.last} keyboardType="number-pad" onChangeText={(v: string) => setNov({ ...nov, last: v.replace(/\D/g, '') })} placeholder="If known" /></View>
                </View>
                <Field label="Main characters (optional)" value={nov.characters} onChangeText={(v: string) => setNov({ ...nov, characters: v })} placeholder="e.g. Bepo, Ibidun" />
                <Button title="Add novel" icon="add" disabled={!nov.title.trim()} onPress={async () => { if (await run('/mock-jamb/study/novels', nov)) setNov(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** One piece of study work: who finished, their marks, the class's weakest topics. */
export function StudyWorkScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const del = async () => {
    if (!(await confirm('Remove this study work?', "Students no longer see it, and their marks on it go.", 'Remove'))) return;
    const r = await act(`/mock-jamb/study/work/${d.a.id}/delete`, {});
    if (r.ok) navigation.goBack(); else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => {
      const a = d.a || {}, pr = d.prog || {};
      const rows = (pr.rows || []).filter((r: any) => !q.trim() || r.student.name.toLowerCase().includes(q.trim().toLowerCase()));
      return (
        <>
          <Head title={a.title || route.params?.name} sub={[a.subject_name, `${d.cls?.name || ''}${d.arm ? ' ' + d.arm.name : ''}`, `${a.total} questions`, a.due_date ? `due ${a.due_date}` : ''].filter(Boolean).join(' · ')}
            right={canWrite(d, 'mock_jamb_study_edit') ? <ActionMenu items={[{ icon: 'trash-outline', label: 'Remove this work', danger: true, onPress: del }]} /> : undefined} />
          {banner}
          {a.note ? <Banner tone="info" text={a.note} /> : null}
          <Tiles hero items={[
            { label: 'Finished', value: `${pr.done || 0}/${pr.total || 0}`, sub: `${pct(pr.done || 0, pr.total || 0)}% of the class` },
            { label: 'Class average', value: pr.average != null ? `${pr.average}%` : '—', tone: pr.average == null ? '' : pr.average >= 50 ? 'good' : 'bad' },
          ]} />
          {(pr.topics || []).length ? (
            <>
              <Text style={s.section}>Hardest topics</Text>
              <View style={LIST_CARD}>
                {pr.topics.map((t: any, i: number) => (
                  <View key={t.topic} style={{ paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                    <View style={{ flexDirection: 'row' }}>
                      <Text style={{ flex: 1, color: C.ink }}>{t.topic}</Text>
                      <Text style={{ color: tfg(t.accuracy >= 50 ? C.good : C.bad), fontWeight: '700' }}>{t.accuracy}%</Text>
                    </View>
                    <Text style={{ color: C.muted, fontSize: 12 }}>{t.answers} answers</Text>
                    <Bar value={t.accuracy} color={tfg(t.accuracy >= 50 ? C.good : C.bad)} />
                  </View>
                ))}
              </View>
            </>
          ) : null}
          <Text style={s.section}>Students</Text>
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          <View style={s.card}>
            {!rows.length ? <Text style={{ color: C.muted }}>No students.</Text> : rows.map((r: any, i: number) => (
              <Line key={r.student.id} first={!i} title={r.student.name} sub={[r.student.student_id, r.class_name].filter(Boolean).join(' · ')}
                right={r.pct != null ? <Pill text={`${r.pct}%`} tint={r.pct >= 50 ? 'green' : 'rose'} />
                  : <Pill text={r.result ? 'Started' : 'Not started'} tint={r.result ? 'amber' : 'slate'} />} />
            ))}
          </View>
        </>
      );
    }}</PageView>
  );
}

/** Lesson notes for each topic of a subject: written by Claude as drafts,
 *  checked and published by staff. */
export function StudyNotesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/study/notes');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [q, setQ] = useState('');
  const [f, setF] = useState<'all' | 'none' | 'draft' | 'published'>('all');
  const busy = d?.job && ['queued', 'running'].includes(d.job.status);
  const allBusy = d?.all_job && ['queued', 'running'].includes(d.all_job.status);
  const [pub, setPub] = useState<'0' | '1'>('0');
  useEffect(() => {
    if (!busy && !allBusy) return;
    const t = setTimeout(() => p.refresh(), 6000);
    return () => clearTimeout(t);
  }, [busy, allBusy, d]);
  return (
    <PageView p={p}>{() => {
      const rows = (d.rows || []).filter((r: any) => {
        const st = r.note ? (r.note.status === 'published' ? 'published' : r.note.body ? 'draft' : 'none') : 'none';
        return (f === 'all' || f === st) && (!q.trim() || r.topic.toLowerCase().includes(q.trim().toLowerCase()));
      });
      const sid = d.subject?.id;
      const all: any[] = d.rows || [];
      const missing = all.filter((r: any) => !r.note || !r.note.body).length;
      const edit = canWrite(d, 'mock_jamb_study_edit');
      const write = async (topic: string, again: boolean) => {
        if (await confirm(`${again ? 'Rewrite' : 'Write'} the notes for ${topic}?`, again ? 'Claude writes them again from the past questions and they go back to draft. Your edits to the old notes are replaced.' : 'Claude writes a draft from its past questions. It takes about a minute.', again ? 'Rewrite' : 'Write'))
          run('/mock-jamb/study/notes/write', { subject_id: sid, topic });
      };
      return (
        <>
          <Head title="Topic notes" sub="Lesson notes students read before practising — written from each topic's past questions"
            right={<ActionMenu items={[{ icon: 'book-outline', label: 'Study area', onPress: () => navigation.push('StudyAdmin', { url: '/mock-jamb/study' }) }]} />} />
          {banner}
          {d.ready ? (() => {
            const rs = d.ready.status;
            const bad = rs && !rs.ok;
            return (
              <View style={[s.card, { marginBottom: 12, borderColor: bad ? C.bad : C.good, borderWidth: 1 }]}>
                <Text style={{ fontWeight: '800', color: bad ? tfg(C.bad) : C.ink, fontSize: 15 }}>
                  {bad ? 'Ready-made notes did not install' : `Ready-made notes for ${d.subject?.name || 'this subject'}`}</Text>
                <Text style={{ color: C.slate, fontSize: 13, lineHeight: 19, marginTop: 4 }}>
                  {!rs ? `${d.ready.topics} topics of hand-written notes come with this subject. They install the first time it is opened.`
                    : rs.ok ? `Installed ${String(rs.at || '').replace('T', ' ')}: ${rs.topics} topics live for students.`
                    : `Last try ${String(rs.at || '').replace('T', ' ')}: ${rs.error}`}</Text>
                {edit ? <Button title="Install them again now" icon="refresh" kind="soft" style={{ marginTop: 10 }}
                  onPress={() => run(d.ready.url || '/mock-jamb/study/notes/ready-install', { subject_id: sid })} /> : null}
              </View>);
          })() : null}
          {edit ? (
            <View style={[s.card, { marginBottom: 12, backgroundColor: C.soft, borderColor: C.line }]}>
              <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15 }}>Full notes for every subject</Text>
              <Text style={{ color: C.slate, fontSize: 13, lineHeight: 19, marginTop: 4 }}>Like the English notes: full notes with every key point and important detail, from the syllabus and the topic's real past questions, then Easy ways to remember in small steps with memory tricks. Notes a teacher wrote or edited and the ready-made notes (English, Biology, Chemistry, Physics) are left alone; short AI notes are rewritten.</Text>
              {allBusy ? <Banner tone="info" text={`Writing: ${d.all_job.message || 'starting…'} This page updates by itself.`} />
                : !d.ai_ready ? <Text style={{ fontWeight: '800', color: tfg(C.bad), marginTop: 8 }}>Add the Anthropic API key in Settings first.</Text>
                : d.all_plan ? (
                  <>
                    {d.all_job?.status === 'failed' ? <Banner tone="warn" text={`The last run stopped: ${d.all_job.message || ''}`} />
                      : d.all_job?.status === 'done' ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>Last run: {d.all_job.message}</Text> : null}
                    <Seg value={pub} onChange={(v: any) => setPub(v)} options={[{ value: '0', label: `Drafts (${d.all_plan.draft})` }, { value: '1', label: `Publish (${d.all_plan.publish})` }]} />
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{pub === '1' ? 'Each topic goes live as soon as it is written, and live short AI notes are replaced.' : 'Each topic is saved as a draft for you to check and publish.'} About ${(pub === '1' ? d.all_plan.cost_publish : d.all_plan.cost_draft).toFixed(2)} in AI costs.</Text>
                    <Button title="Write full notes for every subject" icon="sparkles" style={{ marginTop: 10 }}
                      disabled={!(pub === '1' ? d.all_plan.publish : d.all_plan.draft)}
                      onPress={async () => { if (await confirm('Write full notes for every subject?', 'This runs in the background for a few hours and uses your Anthropic key.', 'Write')) run(d.all_url || '/mock-jamb/study/notes/write-all', { publish: pub, subject_id: sid ?? '' }); }} />
                  </>) : null}
            </View>) : null}
          <Select label="Subject" value={sid ?? ''} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v })} />
          {sid ? (
            <>
              <Tiles hero items={[
                { label: 'Topics', value: all.length, sub: 'with past questions' },
                { label: 'Published', value: d.published || 0, tone: d.published ? 'good' : '', sub: 'students can read' },
                { label: 'Waiting for a check', value: d.drafts || 0, tone: d.drafts ? 'mid' : '', sub: 'drafts' },
                { label: 'No notes yet', value: all.filter((r: any) => !r.note).length, sub: 'students see past questions only' },
              ]} />
              {busy ? <Banner tone="info" text={`Writing notes: ${d.job.message || 'starting…'} This page updates by itself.`} />
                : d.job?.status === 'failed' ? <Banner tone="warn" text={`The last run stopped: ${d.job.message || 'unknown error'}`} /> : null}
              <View style={[s.card, { marginBottom: 12 }]}>
                <Text style={{ color: C.slate, fontSize: 13, lineHeight: 19 }}>Claude writes each topic's full notes from the syllabus and its past questions: every key point, worked examples from real questions, the common traps, and Easy ways to remember in small steps. Notes start as <Text style={{ fontWeight: '800', color: C.ink }}>drafts</Text> — read them, fix anything, then <Text style={{ fontWeight: '800', color: C.ink }}>publish</Text>. Students only see published notes; for every other topic they see the past questions with their answers. Each topic costs one AI call (the same Anthropic key as the “Why?” explanations).{!d.ai_ready ? <Text style={{ fontWeight: '800', color: tfg(C.bad) }}> Add the Anthropic API key in Settings to write notes.</Text> : null}</Text>
                {d.ai_ready && all.length && edit ? (
                  <Button title={missing ? `Write notes for every topic without them (${missing})` : 'Every topic has notes'} icon="sparkles" disabled={busy || !missing} style={{ marginTop: 10 }}
                    onPress={async () => { if (await confirm('Write the missing notes?', 'Claude writes a draft for each topic without notes, in the background. Come back in a few minutes; each topic appears as a draft for you to check.', 'Write')) run('/mock-jamb/study/notes/write', { subject_id: sid }); }} />
                ) : null}
              </View>
            </>
          ) : null}
          <Seg value={f} onChange={setF} options={[{ value: 'all', label: 'All' }, { value: 'none', label: 'None' }, { value: 'draft', label: 'Drafts' }, { value: 'published', label: 'Live' }]} />
          <Search value={q} onChange={setQ} placeholder="Find a topic" />
          <View style={s.card}>
            {!rows.length ? <Text style={{ color: C.muted }}>{all.length ? 'No topics here.' : 'No topics with past questions in this subject yet.'}</Text> : rows.map((r: any, i: number) => {
              const n = r.note;
              const has = !!(n && n.body);
              const live = has && n.status === 'published';
              const when = has && n.updated_at ? niceDate(n.updated_at).replace(/ \d{4}$/, '') : '';
              return (
                <View key={r.topic} style={{ paddingVertical: 11, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', gap: 6 }}>
                    <Text style={{ color: C.ink, fontWeight: '700', flexShrink: 1 }}>{r.topic}</Text>
                    {has ? <Pill text={live ? 'Published' : 'Draft'} tint={live ? 'green' : 'amber'} /> : null}
                    {r.outdated ? <Pill text="Out of date" tint="rose" /> : null}
                    {n && n.error && !n.body ? <Pill text="Not written" tint="rose" /> : null}
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 3 }}>
                    {`${r.count} past question${r.count === 1 ? '' : 's'}${has ? ` · ${n.source === 'staff' ? 'edited by a teacher' : 'written by AI'}${when ? ` · ${when}` : ''}` : ''}`}</Text>
                  {n && n.error && !n.body ? <Text style={{ color: tfg(C.bad), fontSize: 12, marginTop: 2 }}>{n.error}</Text> : null}
                  {has || (edit && d.ai_ready) ? (
                    <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                      {has ? <Button title={live ? 'Edit' : 'Check'} icon={live ? 'create-outline' : 'eye-outline'} kind={live ? 'ghost' : 'primary'}
                        onPress={() => navigation.push('StudyNote', { url: `/mock-jamb/study/notes/${n.id}`, name: r.topic })} style={{ flex: 1, minHeight: 38 }} /> : null}
                      {edit && d.ai_ready ? <Button title={has ? 'Rewrite' : 'Write with AI'} icon="sparkles-outline" kind="soft" disabled={busy}
                        onPress={() => write(r.topic, has)} style={{ flex: 1, minHeight: 38 }} /> : null}
                    </View>
                  ) : null}
                </View>
              );
            })}
          </View>
        </>
      );
    }}</PageView>
  );
}

/** One topic's notes: read them as students will, edit, publish. */
export function StudyNoteScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [body, setBody] = useState<string | null>(null);
  const [tab, setTab] = useState<'read' | 'edit'>('read');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) setBody(d.note?.body || ''); }, [d]);
  const save = async (action: string) => {
    if (action === 'delete' && !(await confirm('Delete these notes?', 'Students will see the past questions only. Claude can write them again later.', 'Delete'))) return;
    setBusy(true);
    const r = await act(`/mock-jamb/study/notes/${d.note.id}`, { action, body: body ?? '' });
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    if (action === 'delete') { navigation.goBack(); return; }
    notify('success', r.message || 'Saved.'); p.refresh();
  };
  const edit = canWrite(d, 'mock_jamb_study_edit');
  return (
    <PageView p={p} footer={() => edit && d?.note ? (
      <SaveBar text={d.note.status === 'published' ? 'Published' : 'Draft'} sub={d.note.status === 'published' ? 'Students can read it' : 'Students can’t see it yet'}>
        {body !== (d.note.body || '') ? <Button title="Save" kind="soft" busy={busy} onPress={() => save('save')} style={{ minHeight: 46, marginRight: 8 }} /> : null}
        {d.note.status === 'published'
          ? <Button title="Unpublish" kind="ghost" busy={busy} onPress={() => save('unpublish')} style={{ minHeight: 46 }} />
          : <Button title="Save & publish" icon="checkmark" busy={busy} disabled={!(body || '').trim()} onPress={() => save('publish')} style={{ minHeight: 46 }} />}
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title={d.note?.topic || route.params?.name} sub={`${d.subject?.name || ''} · ${d.count} question${d.count === 1 ? '' : 's'}`}
          right={edit ? <ActionMenu items={[{ icon: 'trash-outline', label: 'Delete these notes', danger: true, onPress: () => save('delete') }]} /> : undefined} />
        {banner}
        {d.note ? (
          <View style={{ flexDirection: 'row', marginBottom: 10 }}>
            <Pill text={d.note.status === 'published' ? 'Published — students can read these' : 'Draft — students can’t see these yet'} tint={d.note.status === 'published' ? 'green' : 'amber'} />
          </View>
        ) : null}
        {d.outdated ? <Banner tone="warn" text="Many questions have been added since these were written — consider rewriting." /> : null}
        {edit ? <Seg value={tab} onChange={setTab} options={[{ value: 'read', label: 'As students see it' }, { value: 'edit', label: 'Edit' }]} /> : null}
        {tab === 'edit' && edit ? (
          <>
            <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18, marginBottom: 6 }}>## Heading, ### Sub-heading, - bullet, 1. step, **bold**; maths as \( x^2 \). Check each fact against the answer key — the AI can slip. Save, then check it on the other tab.</Text>
            <Field label="Notes" value={body ?? ''} onChangeText={setBody} multiline style={{ minHeight: 320, textAlignVertical: 'top' }} />
          </>
        ) : canDrawMaths() ? (
          <MathList items={[{ id: 1, num: '', html: d.html || '<p><i>No notes yet.</i></p>', options: [] }]} />
        ) : <View style={s.card}><Text style={{ color: C.ink }}>{d.note?.body || 'No notes yet.'}</Text></View>}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Batch result scan ───────────────────────── */

/** Several WAEC or JAMB result slips at once: each is read, matched to its
 *  student, checked here and saved. */
export function ScanBatchScreen({ route }: any) {
  const p = useSite(route.params?.url || '/results/scan/batch');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [exam, setExam] = useState<'waec' | 'jamb'>(route.params?.exam === 'jamb' ? 'jamb' : 'waec');
  const [busy, setBusy] = useState(false);
  const [rev, setRev] = useState<any>(null);
  const [rows, setRows] = useState<any[]>([]);
  const send = async (files: any[]) => {
    if (!files.length) return;
    setBusy(true);
    const r = await uploadMany('/results/scan/batch', files, { exam }, 'result_images');
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    setRev(r);
    const yr = String(r.current_year || new Date().getFullYear());
    setRows((r.items || []).map((it: any) => ({ include: !it.error && !!it.matched_id, student_id: it.matched_id ? String(it.matched_id) : '', year: yr })));
  };
  const pickFiles = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['image/*', 'application/pdf'], multiple: true, copyToCacheDirectory: true });
    if (r.canceled) return;
    send((r.assets || []).slice(0, 20).map((a: any) => ({ uri: a.uri, name: a.name, mimeType: a.mimeType, file: a.file })));
  };
  const shoot = async () => {
    if (!(await cameraAllowed('photograph the result slips'))) return;
    const r = await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.85 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    send([{ uri: a.uri, name: a.fileName || 'result.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file }]);
  };
  const save = async () => {
    const fields: any = { action: 'save', exam, count: rev.items.length };
    rev.items.forEach((it: any, i: number) => {
      const r = rows[i];
      if (r.include) fields[`include_${i}`] = '1';
      fields[`student_id_${i}`] = r.student_id; fields[`year_${i}`] = r.year; fields[`data_${i}`] = it.data_json || '{}';
    });
    setBusy(true);
    const r = await act('/results/scan/batch', fields);
    setBusy(false);
    if (r.ok) { notify('success', r.message || 'Results saved.'); setRev(null); setRows([]); } else notify('error', r.error);
  };
  const n = rows.filter((r) => r.include && r.student_id).length;
  return (
    <PageView p={p} footer={() => rev ? (
      <SaveBar text={`${n} result${n === 1 ? '' : 's'} to save`} sub="Ticked slips with a student">
        <Button title="Save" icon="checkmark" busy={busy} disabled={!n} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Scan results in a batch" sub="Up to 20 slips: each is read and matched to its student" />
        {banner}
        {!rev ? (
          <>
            <Seg value={exam} onChange={setExam} options={[{ value: 'waec', label: 'WAEC' }, { value: 'jamb', label: 'JAMB' }]} />
            <View style={s.card}>
              <Text style={{ color: C.muted, marginBottom: 10 }}>Choose photos or PDFs of the {exam === 'jamb' ? 'JAMB result slips' : 'WAEC result printouts'} — one student each. You check every match before anything is saved.</Text>
              <Button title={busy ? 'Reading the slips…' : 'Choose files'} icon="images-outline" busy={busy} onPress={pickFiles} />
              <Button title="Take a photo" icon="camera-outline" kind="ghost" disabled={busy} style={{ marginTop: 8 }} onPress={shoot} />
            </View>
          </>
        ) : (
          <>
            <Banner tone="info" text={`${rev.items.length} slip${rev.items.length === 1 ? '' : 's'} read. Check each student and year, untick any that are wrong, then save.`} />
            {rev.items.map((it: any, i: number) => {
              const r = rows[i] || {};
              const set = (k: string, v: any) => setRows(rows.map((x, j) => (j === i ? { ...x, [k]: v } : x)));
              const ps = it.parsed || {};
              return (
                <View key={i} style={[s.card, r.include && { borderWidth: 2, borderColor: C.brand }]}>
                  <Check label={it.filename} sub={it.error || (ps.name ? `Name on slip: ${ps.name}` : 'No name read')} value={!!r.include} onChange={(v) => set('include', v)} />
                  {it.error ? null : (
                    <>
                      {it.score != null ? <Text style={{ color: tfg(it.score >= 80 ? C.good : C.warn), fontSize: 12.5, marginBottom: 6 }}>{it.matched_name ? `Matched to ${it.matched_name} (${Math.round(it.score)}% alike)` : 'No student matched — choose one'}</Text> : null}
                      <View style={{ flexDirection: 'row', gap: 8 }}>
                        <Select style={{ flex: 2 }} label="Student" value={r.student_id} options={(rev.students || []).map((st: any) => ({ value: String(st.id), label: `${st.name} · ${st.student_id}` }))} onChange={(v) => set('student_id', v)} />
                        <View style={{ flex: 1 }}><Field label="Year" value={r.year} keyboardType="number-pad" onChangeText={(v: string) => set('year', v.replace(/\D/g, ''))} /></View>
                      </View>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>
                        {(ps.subjects || []).map((x: any) => `${x.subject} ${exam === 'jamb' ? x.score ?? '' : x.grade ?? ''}`).join(' · ') || 'No subjects read'}
                        {exam === 'jamb' && ps.total_score ? ` · total ${ps.total_score}` : ''}</Text>
                    </>
                  )}
                </View>
              );
            })}
            <Button title="Start again" kind="ghost" icon="refresh" onPress={() => { setRev(null); setRows([]); }} />
          </>
        )}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Background tasks ───────────────────────── */

const JOB_TINT: Record<string, any> = { queued: 'slate', running: 'sky', done: 'green', finished: 'green', failed: 'rose', cancelled: 'slate' };

/** Long jobs (imports, report cards, AI tagging…) and how far each has got. */
export function TasksScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/tasks');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const live = (d?.jobs || []).some((j: any) => ['queued', 'running'].includes(j.status));
  useEffect(() => {
    if (!live) return;
    const t = setTimeout(() => p.refresh(), 5000);
    return () => clearTimeout(t);
  }, [live, d]);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Background tasks" sub={d.async_on ? 'Long jobs run here while you carry on' : 'Long jobs run straight away on this server'} />
        {!(d.jobs || []).length ? <Blank icon="hourglass-outline" title="No tasks yet" text="Big imports and batch jobs show here with their progress." /> : d.jobs.map((j: any) => (
          <View key={j.id} style={s.card}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{String(j.kind || '').replace(/_/g, ' ').replace(/^./, (c: string) => c.toUpperCase())}</Text>
              <Pill text={j.status} tint={JOB_TINT[j.status] || 'slate'} />
            </View>
            <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>
              {[j.created_by, j.created_at ? String(j.created_at).slice(0, 16).replace('T', ' ') : '', j.total ? `${j.progress || 0} of ${j.total}` : ''].filter(Boolean).join(' · ')}</Text>
            {j.total ? <Bar value={pct(j.progress || 0, j.total)} color={tfg(j.status === 'failed' ? C.bad : C.brand)} /> : null}
            {j.message ? <Text style={{ color: tfg(j.status === 'failed' ? C.bad : C.slate), fontSize: 12.5, marginTop: 6 }}>{j.message}</Text> : null}
          </View>
        ))}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Branches ───────────────────────── */

/** Every branch side by side for central staff, and which one the app shows. */
export function BranchOverviewScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/branch-overview');
  const d = p.data;
  const [viewing, setViewing] = useState(getViewBranch());
  const pick = async (id: any, name: string) => {
    await setViewBranch(id);
    setViewing(id ? String(id) : '');
    navigation.reset({ index: 0, routes: [{ name: 'Main' }] });
    void name;
  };
  return (
    <PageView p={p}>{() => {
      const rows: any[] = d.rows || [];
      const t = d.totals || {};
      const cur = rows.find((r) => String(r.branch.id) === viewing);
      return (
        <>
          <Head title="Branch overview" sub={`${d.active_term?.name || ''}${d.year_label ? ` · exams ${d.year_label}` : ''}`} />
          <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
            <Icon name="git-branch-outline" size={22} color={C.brand} style={{ marginRight: 10 }} />
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.muted, fontSize: 12 }}>The app is showing</Text>
              <Text style={{ color: C.ink, fontWeight: '700' }}>{cur ? cur.branch.name : 'All branches'}</Text>
            </View>
            {viewing ? <Button title="All branches" kind="soft" onPress={() => pick(null, 'All')} /> : null}
          </View>
          {(d.years || []).length > 1 ? (
            <Select label="Exam year" value={d.year ?? ''} options={(d.years || []).map((y: any) => (Array.isArray(y) ? { value: y[0], label: y[1] } : { value: y, label: String(y) }))} onChange={(v) => p.go({ year: v })} />
          ) : null}
          <Tiles hero items={[
            { label: 'Students', value: t.students ?? 0, sub: `${t.staff ?? 0} staff` },
            { label: 'Fees collected', value: `₦${Math.round(t.collected || 0).toLocaleString()}` },
            { label: 'WAEC 5 credits', value: t.waec ? `${pct(t.waec_pass || 0, t.waec)}%` : '—', sub: t.waec ? `${t.waec_pass}/${t.waec} with English & Maths` : undefined },
            { label: 'JAMB average', value: t.jamb_avg ?? '—', sub: t.jamb ? `${t.jamb} candidates` : undefined },
          ]} />
          {rows.map((r) => {
            const on = String(r.branch.id) === viewing;
            return (
              <View key={r.branch.id} style={[s.card, on && { borderWidth: 2, borderColor: C.brand }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                  <Text style={{ flex: 1, color: C.ink, fontWeight: '800', fontSize: 16 }}>{r.branch.name}{r.branch.code ? <Text style={{ color: C.muted, fontWeight: '400' }}> · {r.branch.code}</Text> : null}</Text>
                  {on ? <Pill text="Showing" tint="indigo" /> : <Button title="View" kind="soft" onPress={() => pick(r.branch.id, r.branch.name)} />}
                </View>
                {[
                  ['Students', r.students, `${r.staff} staff${r.ratio ? ` · ${r.ratio} per staff` : ''}`],
                  ['Fees this term', `₦${Math.round(r.collected || 0).toLocaleString()}`, ''],
                  ['Shop sales', `₦${Math.round(r.sales || 0).toLocaleString()}`, d.sales_period ? 'this term' : 'all time'],
                  ['WAEC', r.waec ? `${r.waec_rate}%` : '—', r.waec ? `${r.waec_pass}/${r.waec} with 5 credits` : 'no results'],
                  ['JAMB', r.jamb_avg ?? '—', r.jamb ? `average of ${r.jamb}` : 'no results'],
                ].map(([k, v, sub]: any, i) => (
                  <View key={k} style={{ flexDirection: 'row', paddingVertical: 5, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                    <Text style={{ flex: 1, color: C.slate }}>{k}</Text>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{v}</Text>
                    {sub ? <Text style={{ color: C.muted, fontSize: 12, marginLeft: 8, width: 130, textAlign: 'right' }}>{sub}</Text> : null}
                  </View>
                ))}
              </View>
            );
          })}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Dashboard widgets ───────────────────────── */

/** Which blocks the website dashboard shows for you. */
export function DashboardCustomizeScreen({ route }: any) {
  const p = useSite(route.params?.url || '/dashboard/customize');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [on, setOn] = useState<string[] | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) setOn(d.enabled || []); }, [d]);
  const save = async () => {
    const fields: any = {};
    (on || []).forEach((k) => { fields[`w_${k}`] = 'on'; });
    setBusy(true);
    const r = await act('/dashboard/customize', fields);
    setBusy(false);
    if (r.ok) notify('success', 'Dashboard updated.'); else notify('error', r.error);
  };
  return (
    <PageView p={p} footer={() => on ? (
      <SaveBar text={`${on.length} block${on.length === 1 ? '' : 's'} shown`}><Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar>
    ) : null}>{() => {
      const groups: Record<string, any[]> = {};
      (d.widgets || []).forEach((w: any) => { (groups[w[2]] = groups[w[2]] || []).push(w); });
      return (
        <>
          <Head title="Dashboard blocks" sub="What your website dashboard shows" />
          {banner}
          {Object.entries(groups).map(([g, ws]) => (
            <View key={g}>
              <Text style={s.section}>{g}</Text>
              <View style={LIST_CARD}>
                {ws.map(([k, label]: any) => (
                  <Check key={k} label={label} value={!!on?.includes(k)} onChange={(v) => setOn(v ? [...(on || []), k] : (on || []).filter((x) => x !== k))} />
                ))}
              </View>
            </View>
          ))}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Error log ───────────────────────── */

/** What went wrong on the server and in browsers lately, repeats grouped. */
export function ErrorLogScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/error-log');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [kind, setKind] = useState<'all' | 'server' | 'client'>('all');
  const [open, setOpen] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const sm = d.summary || {};
      const groups = (d.groups || []).filter((g: any) => kind === 'all' || (kind === 'server' ? g.e.kind === 'server' : g.e.kind !== 'server'));
      return (
        <>
          <Head title="Error log" sub="Newest first; repeats of one problem grouped"
            right={sm.total ? <ActionMenu items={[{ icon: 'trash-outline', label: 'Clear the log', danger: true, onPress: async () => { if (await confirm('Clear the error log?', 'The list starts empty again.', 'Clear')) run('/error-log/clear', {}); } }]} /> : undefined} />
          {banner}
          <Tiles hero items={[
            { label: 'Last 24 hours', value: sm.day ?? 0, tone: sm.day ? 'bad' : 'good' },
            { label: 'Different problems', value: sm.distinct ?? 0 },
            { label: 'Server', value: sm.server ?? 0 },
            { label: 'Browsers and apps', value: sm.client ?? 0 },
          ]} />
          <Seg value={kind} onChange={setKind} options={[{ value: 'all', label: 'All' }, { value: 'server', label: 'Server' }, { value: 'client', label: 'Browsers' }]} />
          {!groups.length ? <Blank icon="checkmark-circle-outline" title="No errors" text="Nothing has gone wrong lately." /> : groups.map((g: any, i: number) => (
            <Pressable key={i} onPress={() => setOpen(g)} style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd(g.e.ts >= d.day_cutoff ? C.bad : C.line) }]}>
              <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
                <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }} numberOfLines={2}>{g.e.message}</Text>
                {g.count > 1 ? <Badge text={`×${g.count}`} tint="rose" /> : null}
              </View>
              <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }} numberOfLines={1}>{[g.e.kind, g.e.where, g.e.ts].filter(Boolean).join(' · ')}</Text>
            </Pressable>
          ))}
          <Sheet open={!!open} title="Error" onClose={() => setOpen(null)}>
            {open ? (
              <>
                <Text style={{ color: C.ink, fontWeight: '700', marginBottom: 6 }}>{open.e.message}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{open.e.kind} · {open.e.where}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{open.count > 1 ? `${open.count} times, first ${open.first}, last ${open.e.ts}` : open.e.ts}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>Who: {(open.users || []).filter(Boolean).join(', ') || '—'}</Text>
                {open.e.detail ? (
                  <ScrollView horizontal style={{ backgroundColor: tbg('#0f172a'), borderRadius: 10, padding: 10, maxHeight: 360 }}>
                    <Text style={{ color: tfg('#e2e8f0'), fontSize: 11.5, fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace' }}>{open.e.detail}</Text>
                  </ScrollView>
                ) : null}
                <Button title="Share" icon="share-outline" kind="ghost" style={{ marginTop: 10 }}
                  onPress={() => Share.share({ message: `${open.e.message}\n${open.e.where}\n${open.e.ts}\n\n${open.e.detail || ''}` })} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Share the school's links ───────────────────────── */

/** The school's web address as a QR code, and each sign-in page to send. */
export function ShareAppScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/share');
  const d = p.data;
  const WebView = getWebView();
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Share" sub="Point staff, parents and students to the right page" />
        <View style={[s.card, { alignItems: 'center' }]}>
          {d.qr_svg ? (
            Platform.OS === 'web'
              ? <Image source={{ uri: 'data:image/svg+xml;utf8,' + encodeURIComponent(d.qr_svg) }} style={{ width: 240, height: 240 }} resizeMode="contain" />
              : WebView ? <View style={{ width: 240, height: 240 }}><WebView originWhitelist={['*']} scrollEnabled={false} style={{ backgroundColor: tbg('#fff') }}
                source={{ html: `<html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;background:#fff">${d.qr_svg.replace(/<\?xml[^>]*>/, '')}</body></html>` }} /></View> : null
          ) : null}
          <Text style={{ color: C.ink, fontWeight: '700', marginTop: 10 }}>{d.share_url}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: 4 }}>Scan with a phone camera to open the school’s site.</Text>
          <Button title="Share the link" icon="share-social-outline" style={{ marginTop: 12, alignSelf: 'stretch' }} onPress={() => Share.share({ message: d.share_url })} />
        </View>
        <Text style={s.section}>Sign-in pages</Text>
        <View style={LIST_CARD}>
          {(d.portals || []).map((x: any, i: number) => (
            <Line key={x.url} first={!i} title={x.title} sub={`${x.sub} · ${x.url}`}
              right={<View style={{ flexDirection: 'row', gap: 14 }}>
                <Pressable hitSlop={8} accessibilityLabel={`Share ${x.title}`} onPress={() => Share.share({ message: `${x.title}: ${x.url}` })}><Icon name="share-outline" size={19} color={C.brand} /></Pressable>
                <Pressable hitSlop={8} accessibilityLabel={`Open ${x.title}`} onPress={() => Linking.openURL(x.url).catch(() => {})}><Icon name="open-outline" size={19} color={C.slate} /></Pressable>
              </View>} />
          ))}
        </View>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Per-term assessment settings ───────────────────────── */

/** Which terms use their own maximum marks for each assessment. */
export function TermAssessmentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/assessments/terms');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Assessments by term" sub={`Normal split: ${(d.default || []).map((x: any) => `${x.name} ${x.max}`).join(' · ')} = ${d.default_total}`} />
        <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>Give a term its own maximum marks (e.g. no mid-term test in third term). Every other term keeps the normal split.</Text>
        {(d.groups || []).map((g: any) => (
          <View key={g.session?.id ?? 'x'}>
            <Text style={s.section}>{(g.session?.name || 'Session')}</Text>
            <View style={LIST_CARD}>
              {g.rows.map((r: any, i: number) => (
                <Line key={r.term.id} first={!i} title={r.term.name} sub={`${r.parts.map((x: any) => `${x.name} ${x.max}`).join(' · ')} = ${r.total}`}
                  onPress={() => navigation.push('TermAssessment', { url: `/settings/assessments/terms/${r.term.id}`, name: r.term.name })}
                  right={<Pill text={r.custom ? 'Own split' : 'Normal'} tint={r.custom ? 'violet' : 'slate'} />} />
              ))}
            </View>
          </View>
        ))}
      </>
    )}</PageView>
  );
}

export function TermAssessmentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [vals, setVals] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [copy, setCopy] = useState('');
  useEffect(() => { if (d) setVals(Object.fromEntries((d.items || []).map((i: any) => [String(i.at.id), String(i.max ?? 0)]))); }, [d]);
  const total = Object.values(vals).reduce((a, v) => a + (Number(v) || 0), 0);
  const tid = d?.term?.id;
  const go = async (url: string, fields: any, back = false) => {
    setBusy(true);
    const r = await act(url, fields);
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    if (back) navigation.goBack(); else { notify('success', r.message || 'Saved.'); p.refresh(); }
  };
  const editable = canWrite(d);
  return (
    <PageView p={p} footer={() => editable && d ? (
      <SaveBar text={`Total ${total}`} sub={total === 100 ? 'Adds up to 100' : 'Usually 100 — check the split'}>
        <Button title="Save for this term" icon="checkmark" busy={busy} onPress={() => go(`/settings/assessments/terms/${tid}/save`, { 'at_id[]': Object.keys(vals), 'max_score[]': Object.values(vals) })} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title={d.term?.name || route.params?.name} sub={d.custom ? 'This term has its own split' : 'Uses the normal split'}
          right={editable && d.custom ? <ActionMenu items={[{ icon: 'refresh-outline', label: 'Go back to the normal split', onPress: async () => { if (await confirm('Use the normal split?', 'This term goes back to the normal maximum marks.', 'Reset')) go(`/settings/assessments/terms/${tid}/save`, { clear: '1' }, true); } }]} /> : undefined} />
        {banner}
        <View style={LIST_CARD}>
          {(d.items || []).map((it: any) => (
            <View key={it.at.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
              <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{it.at.name}</Text>
              <View style={{ width: 110 }}><Field label="Out of" value={vals[String(it.at.id)] ?? ''} keyboardType="number-pad" editable={editable}
                onChangeText={(v: string) => setVals({ ...vals, [String(it.at.id)]: v.replace(/\D/g, '') })} /></View>
            </View>
          ))}
          <Text style={{ color: tfg(total === 100 ? C.good : C.warn), fontWeight: '700', textAlign: 'right' }}>Total {total}</Text>
        </View>
        {editable && (d.others || []).length ? (
          <>
            <Text style={s.section}>Copy from another term</Text>
            <View style={s.card}>
              <Select label="Term" value={copy} options={d.others.map((t: any) => ({ value: String(t.id), label: t.name }))} onChange={setCopy} />
              <Button title="Copy its split" icon="copy-outline" kind="soft" disabled={!copy || busy} onPress={() => go(`/settings/assessments/terms/${tid}/copy`, { from_term_id: copy })} />
            </View>
          </>
        ) : null}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Generator: import teachers ───────────────────────── */

/** Add many timetable-generator teachers at once from a CSV file. */
export function GenTeacherImportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/generator/teachers/import');
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState(false);
  const pick = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['text/csv', 'text/comma-separated-values', 'application/vnd.ms-excel', 'text/plain'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    if (!/\.csv$/i.test(a.name || '')) { notify('error', 'Choose a .csv file.'); return; }
    setBusy(true);
    const res: any = await upload(withQuery('/generator/teachers/import', route.params?.gen_level ? { gen_level: route.params.gen_level } : {}), { uri: a.uri, name: a.name, mimeType: 'text/csv', file: a.file });
    setBusy(false);
    if (res.ok) { notify('success', res.message || 'Teachers imported.'); setTimeout(() => navigation.goBack(), 900); } else notify('error', res.error);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Import teachers" sub="For the timetable generator" />
        {banner}
        <View style={s.card}>
          <Text style={{ color: C.ink, fontWeight: '700', marginBottom: 6 }}>A CSV file with these columns</Text>
          {[['name', 'required'], ['staff_id', 'optional'], ['phone', 'optional'], ['email', 'optional'], ['max_per_day', 'periods a day, default 6'], ['max_per_week', 'periods a week, default 30']].map(([k, v]) => (
            <Text key={k} style={{ color: C.slate, marginBottom: 2 }}><Text style={{ fontWeight: '700', fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace' }}>{k}</Text> — {v}</Text>
          ))}
          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>Teachers already in the generator (same name) are skipped.</Text>
          <Button title="Choose the CSV file" icon="document-attach-outline" busy={busy} style={{ marginTop: 12 }} onPress={pick} />
        </View>
      </>
    )}</PageView>
  );
}

/** New numbers: check each auto-made calculation template's example and
 *  approve it, so students who have seen a question get fresh numbers. */
export function StudyVariantsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/study/variants?show=pending');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [picked, setPicked] = useState<number[]>([]);
  const [busy, setBusy] = useState('');
  useEffect(() => { setPicked([]); }, [d?.subject?.id, d?.show, d?.page]);
  const BASE = '/mock-jamb/study/variants';
  const approve = async (all: boolean) => {
    const n = all ? (d.counts?.pending || 0) : picked.length;
    if (!n) return;
    if (!(await confirm(all ? `Approve all ${n} waiting in ${d.subject?.name}?` : `Approve ${n} question${n === 1 ? '' : 's'}?`,
      'Students who have seen these questions will get them with new numbers.', 'Approve'))) return;
    setBusy(all ? 'all' : 'ticked');
    const r = await act(BASE + '/approve', all ? { subject_id: d.subject.id, all: '1', show: d.show || '' } : { subject_id: d.subject.id, question_id: picked, show: d.show || '', page: d.page || 1 });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    notify('success', `${n} approved.`);
    setPicked([]);
    p.refresh();
  };
  const [copied, setCopied] = useState<number | 'all' | null>(null);
  const [done, setDone] = useState<Record<number, string>>({});
  useEffect(() => setDone({}), [d]);
  const copy = async (text: string, which: number | 'all') => {
    await Clipboard.setStringAsync(text);
    setCopied(which);
    setTimeout(() => setCopied(null), 1500);
  };
  useRefocus(navigation, p.refresh);
  const post = async (path: string, fields: Record<string, any>, key: string) => {
    setBusy(key);
    const r = await act(BASE + path, { subject_id: d.subject.id, ...fields });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    notify(r.notes?.length ? 'error' : 'success', (r.notes?.length ? r.notes.join(' ') : r.message) || 'Done.');
    p.refresh();
  };
  const runAi = async () => {
    const n = d.ai?.left || 0;
    if (!(await confirm(`Use AI on ${n} question${n === 1 ? '' : 's'}?`, 'Each one is an AI call (uses tokens). What it makes waits for your approval.', 'Use AI'))) return;
    post('/ai', { action: 'run' }, 'ai-run');
  };
  const turn = async (qid: number, action: 'off' | 'on' | 'approve') => {
    setBusy('q' + qid);
    const r = await act(`${BASE}/${qid}`, { action });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    notify('success', action === 'off' ? 'Switched off: this question keeps its own numbers.' : action === 'on' ? 'Switched on.' : 'Approved.');
    // change just this card; the counts catch up on the next page load
    setDone((m) => ({ ...m, [qid]: action === 'off' ? 'off' : 'ok' }));
    setPicked((x) => x.filter((i) => i !== qid));
  };
  return (
    <PageView p={p} footer={() => d?.rows?.length && d.show === 'pending' ? (
      <SaveBar text={picked.length ? `${picked.length} ticked` : 'Tap a card to tick it'} sub={`${d.counts?.pending || 0} waiting in ${d.subject?.name || ''}`} onClose={() => setPicked([])}>
        <Button title="Approve all" kind="ghost" busy={busy === 'all'} onPress={() => approve(true)} style={{ flex: 1, minHeight: 44 }} />
        <Button title={picked.length ? `Approve ${picked.length}` : 'Approve ticked'} icon="checkmark" busy={busy === 'ticked'} disabled={!picked.length} onPress={() => approve(false)} style={{ flex: 1, minHeight: 44 }} />
      </SaveBar>
    ) : null}>{() => {
      const c = d.counts || {};
      const rows = (d.rows || []).filter((r: any) => r.question && r.sample)
        .map((r: any) => done[r.row.question_id] ? { ...r, row: { ...r.row, status: done[r.row.question_id] } } : r);
      const items = rows.map((r: any, i: number) => ({
        id: r.row.question_id, num: String(i + 1), html: r.sample.text,
        options: (r.sample.options || []).map(([L, t]: any) => ({ L, html: t, ok: L === r.sample.correct })),
        picked: picked.includes(r.row.question_id),
        badge: r.row.status === 'check' ? { text: 'Look again', bg: '#fee2e2', fg: '#b91c1c' } : r.row.status === 'pending' ? { text: 'Waiting', bg: '#fef3c7', fg: '#92400e' } : r.row.status === 'off' ? { text: 'Off', bg: '#f1f5f9', fg: '#475569' } : { text: 'Approved', bg: '#dcfce7', fg: '#166534' },
        meta: `${r.row.why ? `⚠ Taken out of use: ${r.row.why}\n` : ''}Question #${r.row.question_id}${r.question.exam_year ? ` · ${r.question.exam_year}` : ''}${r.row.source === 'staff' ? ' · written by staff' : r.row.source === 'ai' ? ' · formula by AI' : ''} · green is the right answer`,
        actions: [
          ...(r.copy ? [{ key: 'copy', label: copied === r.row.question_id ? '✓ Copied' : 'Copy' }] : []),
          { key: 'edit', label: 'Edit' },
          ...(r.row.status === 'pending' || r.row.status === 'check' ? [{ key: 'approve', label: busy === 'q' + r.row.question_id ? 'Approving…' : 'Approve', primary: true }] : []),
          r.row.status === 'off' ? { key: 'on', label: 'Switch on' } : { key: 'off', label: 'Switch off' },
        ],
      }));
      const byId: Record<number, any> = Object.fromEntries(rows.map((r: any) => [r.row.question_id, r]));
      const onAction = (id: number, key: string) => {
        const r = byId[id];
        if (!r || busy) return;
        if (key === 'copy') copy(r.copy, id);
        else if (key === 'edit') navigation.push('StudyVariantEdit', { url: `${BASE}/${id}` });
        else turn(id, key as any);
      };
      const tap = (id: number) => d.show === 'pending' ? setPicked(picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id]) : undefined;
      return (
        <>
          <Head title="New numbers" sub="Approve before students see a question with fresh numbers" />
          {banner}
          <Select value={d.subject?.id ?? ''} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v, page: 1 })} />
          <Seg value={d.show || ''} onChange={(v) => p.go({ show: v, page: 1 })} options={[...(c.check ? [{ value: 'check', label: `Look again ${c.check}` }] : []), { value: 'pending', label: `Waiting ${c.pending || 0}` }, { value: 'ok', label: `Approved ${c.ok || 0}` }, { value: 'off', label: `Off ${c.off || 0}` }, { value: '', label: 'All' }]} />
          {d.subject ? (
            <View style={[s.card, { gap: 8 }]}>
              <Button title="Find questions that can get new numbers" icon="shuffle" kind="soft" busy={busy === 'build'} onPress={() => post('/build', {}, 'build')} />
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <Text style={{ color: C.ink, fontWeight: '800', flex: 1 }}>AI help: {d.ai?.on ? 'On' : 'Off'}</Text>
                <Button title={d.ai?.on ? 'Switch off' : 'Switch on'} kind="ghost" busy={busy === 'ai-sw'} onPress={() => post('/ai', { action: d.ai?.on ? 'off' : 'on' }, 'ai-sw')} style={{ minHeight: 36 }} />
              </View>
              <Text style={{ color: C.muted, fontSize: 12, lineHeight: 17 }}>{d.ai?.on
                ? `Uses your AI key to work out formulas for questions without one. Only the question and its options are sent.${d.ai?.ready ? '' : ` ${d.ai?.why || ''}`}`
                : 'Off: nothing uses tokens. Formulas come from the worked solutions and what you type.'}</Text>
              {d.ai?.job && ['queued', 'running'].includes(d.ai.job.status) ? (
                <Text style={{ color: C.brand, fontWeight: '700' }}>AI is working: {d.ai.job.message || 'starting…'} (pull down to update)</Text>
              ) : d.ai?.on && d.ai?.ready && d.ai?.left ? (
                <Button title={`Use AI on ${d.ai.left} question${d.ai.left === 1 ? '' : 's'} it skipped`} icon="sparkles-outline" busy={busy === 'ai-run'} onPress={runAi} />
              ) : null}
              {d.ai?.job && !['queued', 'running'].includes(d.ai.job.status) && d.ai.job.message ? <Text style={{ color: C.muted, fontSize: 12 }}>Last run: {d.ai.job.message}</Text> : null}
              <Button title="Versions written by AI" icon="create-outline" kind="ghost" onPress={() => navigation.push('StudyVersions', { url: `/mock-jamb/study/versions?subject_id=${d.subject.id}&show=pending` })} />
            </View>
          ) : null}
          {d.show === 'pending' && rows.length ? <Text style={{ color: C.slate, marginBottom: 8, lineHeight: 19 }}>Each card is the question with new numbers. Check the green answer is right, then tap the card to tick it. Switch off any that look wrong.</Text> : null}
          {rows.length ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8, gap: 14 }}>
              {d.show === 'pending' ? (
                <Pressable onPress={() => setPicked(picked.length === rows.length ? [] : rows.map((r: any) => r.row.question_id))} hitSlop={6}>
                  <Text style={{ color: C.brand, fontWeight: '700' }}>{picked.length === rows.length ? 'Untick all on this page' : `Tick all ${rows.length} on this page`}</Text>
                </Pressable>
              ) : null}
              <Pressable onPress={() => copy(rows.map((r: any) => r.copy).filter(Boolean).join('\n\n----------\n\n'), 'all')} hitSlop={6} style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}>
                <Icon name={copied === 'all' ? 'checkmark' : 'copy-outline'} size={16} color={C.brand} />
                <Text style={{ color: C.brand, fontWeight: '700' }}>{copied === 'all' ? 'Copied' : 'Copy all on this page'}</Text>
              </Pressable>
            </View>
          ) : null}
          {canDrawMaths() ? (
            rows.length ? <MathList items={items} select={d.show === 'pending'} onTap={tap} onAction={onAction} /> : null
          ) : items.map((it: any) => (
            <Pressable key={it.id} onPress={() => tap(it.id)} style={[s.card, it.picked && { borderColor: C.brand, borderWidth: 2 }]}>
              <Text style={{ color: C.ink, lineHeight: 20 }}>{it.num}. {it.html}</Text>
              {it.options.map((o: any) => <Text key={o.L} style={{ color: o.ok ? C.good : C.slate, fontWeight: o.ok ? '700' : '400', marginTop: 3 }}>{o.L}. {o.html}</Text>)}
              <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>{it.badge.text} · {it.meta}</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 8 }}>
                {it.actions.map((a: any) => <Button key={a.key} title={a.label} kind={a.primary ? 'soft' : 'ghost'} onPress={() => onAction(it.id, a.key)} style={{ minHeight: 34 }} />)}
              </View>
            </Pressable>
          ))}
          {d.pages > 1 ? (
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginVertical: 10 }}>
              <Button title="Previous" kind="ghost" disabled={d.page <= 1} onPress={() => p.go({ page: d.page - 1 })} />
              <Text style={{ color: C.muted, fontSize: 13 }}>Page {d.page} of {d.pages} · {d.total}</Text>
              <Button title="Next" kind="ghost" disabled={d.page >= d.pages} onPress={() => p.go({ page: d.page + 1 })} />
            </View>
          ) : null}
          {!rows.length ? <Blank icon="shuffle-outline" title={d.show === 'pending' ? 'Nothing waiting' : 'No questions here'}
            text={d.show === 'pending' ? 'Every question with new numbers in this subject is checked.' : 'Change the filter or subject.'} /> : null}
        </>
      );
    }}</PageView>
  );
}

/** One question's new-numbers template, kept simple: the bank question, what
 *  students see, which numbers change, Approve / Switch off. The formula form
 *  is folded away, with Preview (nothing saved) before Save. */
// Drawn outside the screen so typing in the formula boxes never rebuilds (and
// re-measures) the maths drawings: that made the page jump on every letter.
const VExampleList = React.memo(({ items }: { items: any[] }) => canDrawMaths() ? <MathList items={items} /> : (
  <>{items.map((v: any) => (
    <View key={v.id} style={s.card}><Text style={{ color: C.ink, lineHeight: 20 }}>{v.num ? `${v.num}. ` : ''}{v.html}</Text>
      {v.options.map((o: any) => <Text key={o.L} style={{ color: o.ok ? C.good : C.slate, fontWeight: o.ok ? '700' : '400', marginTop: 3 }}>{o.L}. {o.html}{o.ok ? '  ✓' : ''}</Text>)}</View>
  ))}</>
));
const VNumbers = React.memo(({ n }: { n: any }) => (
  <View style={[s.card, { flexDirection: 'row', gap: 12 }]}>
    {[['changes', 'Change in each example'], ['fixed', 'Stay as they are']].map(([k, label]) => (
      <View key={k} style={{ flex: 1 }}>
        <Text style={{ color: C.ink, fontWeight: '800', fontSize: 13, marginBottom: 4 }}>{label}</Text>
        {(n?.[k] || []).length ? (n[k] as any[]).map((x: any, i: number) => <Text key={i} style={{ color: C.slate, fontSize: 13, lineHeight: 19 }}>• {x.text}</Text>)
          : <Text style={{ color: C.muted, fontSize: 13 }}>Nothing</Text>}
      </View>
    ))}
  </View>
));
const toVItems = (vs: any[], meta: string) => (vs || []).map((v: any, i: number) => ({
  id: i + 1, num: String(i + 1), html: v.text, meta,
  options: (v.options || []).map(([L, t]: any) => ({ L, html: t, ok: L === v.correct })),
}));

/** The formula boxes on a screen of their own. On the examples page, every
 *  letter typed made Android scroll the long page (maths drawings and all) to
 *  the cursor again: that was the shaking. Here there is nothing else to move.
 *  Preview and Save hand the boxes back to the examples page. */
export function StudyVariantFormulaScreen({ navigation, route }: any) {
  const { init, printed } = route.params || {};
  const [f, setF] = useState(init || { formula: '', givens: '', find: '' });
  // popTo: back to the examples page already open (navigate would open a second, empty one)
  const back = (todo: string) => navigation.popTo('StudyVariantEdit', { formulaDo: { todo, f, at: Date.now() } }, { merge: true });
  return (
    <ScrollView style={{ flex: 1, backgroundColor: C.bg }} contentContainerStyle={{ padding: 16, paddingBottom: 40 }} keyboardShouldPersistTaps="handled">
      <View style={s.card}>
      {printed?.length ? (
        <View style={{ backgroundColor: tbg('#f1f5f9'), borderRadius: 10, padding: 10, marginBottom: 8 }}>
          <Text style={{ color: C.ink, fontWeight: '800', fontSize: 13 }}>Numbers in the question</Text>
          <Text selectable style={{ color: C.brand, fontWeight: '700', marginVertical: 3 }}>{printed.join('    ')}</Text>
          <Text style={{ color: C.muted, fontSize: 12, lineHeight: 17 }}>Givens must use these as written (or 0 for "from rest", 60 for "equilateral", 90 for "right angle", or a constant the question states). Never a value you worked out: put that working inside the formula.</Text>
        </View>
      ) : null}
      <Text style={{ color: C.slate, fontSize: 12.5, lineHeight: 18, marginBottom: 6 }}>Or write it yourself: the formula, the given values (one per line) and what to find, in LaTeX without \( \), e.g. \frac{'{'}v - u{'}'}{'{'}t{'}'}. Preview first; nothing is saved until you tap Save.</Text>
      <Field label="Formula" value={f.formula} onChangeText={(v) => setF((x: any) => ({ ...x, formula: v }))} placeholder="a = \frac{v - u}{t}" autoCapitalize="none" autoCorrect={false} />
      <Field label="Given (one per line)" value={f.givens} onChangeText={(v) => setF((x: any) => ({ ...x, givens: v }))} placeholder="u = 10\ \text{m/s}" multiline textAlignVertical="top" style={{ height: 110 }} autoCapitalize="none" autoCorrect={false} />
      <Field label="Find" value={f.find} onChangeText={(v) => setF((x: any) => ({ ...x, find: v }))} placeholder="a" autoCapitalize="none" autoCorrect={false} />
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
        <Button title="Preview" icon="eye-outline" kind="soft" onPress={() => back('preview')} />
        <Button title="Save" icon="checkmark" onPress={() => back('save')} />
      </View>
      </View>
    </ScrollView>
  );
}

export function StudyVariantEditScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState('');
  const [copied, setCopied] = useState(false);
  const [fixOpen, setFixOpen] = useState(false);
  useRefocus(navigation, p.refresh);       // back from editing it in the question bank: show the rebuilt examples
  useEffect(() => { if (d?.preview || (d && !(d.samples || []).length)) setFixOpen(true); }, [d]);
  const back = route.params?.formulaDo;
  useEffect(() => {
    if (!back) return;
    navigation.setParams({ formulaDo: undefined });
    if (back.todo === 'save') run('save', back.f, 'Your formula is checked and saved.');
    else { setFixOpen(true); p.go({ preview: '1', ...back.f }); }
  }, [back?.at]); // eslint-disable-line
  const clearPreview = { preview: '', formula: '', givens: '', find: '' };
  const run = async (action: string, extra: Record<string, any> = {}, okText = 'Done.') => {
    setBusy(action);
    const r = await act(route.params?.url, { action, ...extra });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    if (r.notes?.length) return notify('error', r.notes.join(' '));
    notify('success', okText);
    if (action === 'save' || action === 'auto') { setFixOpen(false); p.go(clearPreview); } else p.refresh();
  };
  const suggest = async () => {
    setBusy('suggest');
    const r = await act(route.params?.url, { action: 'suggest' });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    if (!r.suggested || !r.form) return notify('error', (r.notes || []).join(' ') || "Couldn't work out a formula for this question.");
    setFixOpen(true);
    notify('success', 'Worked out for you. Check the examples in the Preview, then tap Save.');
    p.go({ preview: '1', formula: r.form.formula, givens: r.form.givens, find: r.form.find });
  };
  const q = d?.q || {};
  const bank = useMemo(() => d ? [{
    id: 0, num: '', html: q.question_text || '', meta: 'The question as it is in the bank',
    options: (d.q_options || []).map(([L, t]: any) => ({ L, html: t, ok: L === String(q.correct_option || '').toUpperCase() })),
  }] : [], [d]);
  const sampleItems = useMemo(() => toVItems(d?.samples, 'Example with new numbers · green is the right answer'), [d]);
  const previewItems = useMemo(() => toVItems(d?.preview?.samples, 'Preview example · green is the right answer'), [d]);
  const formulaItems = useMemo(() => d?.formula_html ? [{ id: 0, num: '', html: 'Formula used: ' + d.formula_html, options: [] }] : [], [d]);
  const formInit = d?.form ? { formula: d.form.formula || '', givens: d.form.givens || '', find: d.form.find || '' } : null;
  return (
    <PageView p={p}>{() => {
      const row = d.row;
      const status = row?.status;
      const pv = d.preview;
      return (
        <>
          <Head title={`Question #${q.id || ''}`} sub={[d.subject?.name, status === 'check' ? 'Needs another look' : status === 'pending' ? 'Waiting for approval' : status === 'off' ? 'New numbers off' : status ? 'Approved' : 'No template yet'].filter(Boolean).join(' · ')} />
          {banner}
          {d.edit_note ? <Banner tone={/switched off/.test(d.edit_note) ? 'error' : 'info'} text={`The question was edited since its new numbers were made. ${d.edit_note}`} /> : null}
          {d.check_why ? <Banner tone="error" text={`Taken out of use: ${d.check_why} Students get the question with its own numbers until you check the examples and approve again, or fix the formula.`} /> : null}
          <VExampleList items={bank} />
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 6 }}>
            <Button title="Edit in question bank" icon="create-outline" kind="soft" onPress={() => hasWebView()
              ? navigation.navigate('CbtQuestionEditor', { mock: { questionId: q.id } })
              : notify('error', 'Editing needs the maths editor. Install the newest app.')} />
            <Button title={copied ? 'Copied' : 'Copy'} icon={copied ? 'checkmark' : 'copy-outline'} kind="ghost" onPress={async () => { await Clipboard.setStringAsync(d.copy || ''); setCopied(true); setTimeout(() => setCopied(false), 1500); }} />
          </View>
          <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18, marginBottom: 14 }}>Wording, options or answer wrong? Edit it in the question bank: when you save, the new numbers are rebuilt and wait for your approval again.</Text>

          <Text style={{ color: C.ink, fontWeight: '800', fontSize: 16, marginBottom: 2 }}>What students see</Text>
          {(d.samples || []).length ? (
            <>
              <Text style={{ color: C.slate, fontSize: 13, lineHeight: 19, marginBottom: 8 }}>Check each one: the question makes sense and the green answer is right. If they are, approve.</Text>
              <VExampleList items={sampleItems} />
              <VNumbers n={d.numbers} />
              {formulaItems.length && canDrawMaths() ? <MathList flat={tbg('card')} items={formulaItems} /> : null}
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginVertical: 10 }}>
                {status === 'pending' || status === 'check' ? <Button title="They're right — approve" icon="checkmark" busy={busy === 'approve'} onPress={() => run('approve', {}, 'Approved: students who have seen it get new numbers.')} /> : null}
                {row ? <Button title={status === 'off' ? 'Switch new numbers on' : 'Switch off'} kind="ghost" busy={busy === 'off' || busy === 'on'} onPress={() => run(status === 'off' ? 'on' : 'off', {}, status === 'off' ? 'Switched on.' : 'Switched off: the question keeps its own numbers.')} /> : null}
              </View>
            </>
          ) : (
            <Text style={{ color: C.slate, fontSize: 13, lineHeight: 19, marginBottom: 10 }}>{row ? 'No examples could be made from the current formula.' : 'No template yet.'} Tap "Work out the formula for me" below.</Text>
          )}

          <Pressable onPress={() => setFixOpen(!fixOpen)} style={[s.card, { flexDirection: 'row', alignItems: 'center', gap: 8 }]} accessibilityRole="button">
            <Icon name={fixOpen ? 'chevron-down' : 'chevron-forward'} size={18} color={C.brand} />
            <Text style={{ color: C.brand, fontWeight: '800', flex: 1 }}>Examples look wrong? Fix the formula</Text>
          </Pressable>
          {fixOpen && d.ai_on === false ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>AI help is switched off (New numbers list), so formulas come from the worked solution or what you type.</Text> : null}
          {fixOpen && d.ai_on !== false ? (
            <View style={[s.card, { gap: 6 }]}>
              <Button title="Work out the formula for me" icon="sparkles-outline" busy={busy === 'suggest'} onPress={suggest} />
              <Text style={{ color: C.muted, fontSize: 12, lineHeight: 17 }}>It fills the boxes and shows a Preview. Only suggestions that pass every check are shown, and nothing is saved until you tap Save.</Text>
            </View>
          ) : null}
          {fixOpen && formInit ? (
            <View style={[s.card, { gap: 8 }]}>
              {formInit.formula ? <Text selectable style={{ color: C.slate, fontSize: 13, lineHeight: 19 }}>Formula: {formInit.formula}{formInit.givens ? `\nGiven: ${formInit.givens.split('\n').join(';  ')}` : ''}{formInit.find ? `\nFind: ${formInit.find}` : ''}</Text> : null}
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                <Button title={formInit.formula ? 'Change the formula' : 'Write the formula'} icon="create-outline" kind="soft"
                  onPress={() => navigation.push('StudyVariantFormula', { init: formInit, printed: d.printed })} />
                <Button title="Read from worked solution" icon="refresh" kind="ghost" busy={busy === 'auto'} onPress={() => run('auto', {}, 'Read from the worked solution. Check the examples, then approve.')} />
              </View>
            </View>
          ) : null}
          {fixOpen && pv ? (
            <View style={[s.card, { borderWidth: 2, borderStyle: 'dashed', borderColor: '#818cf8' }]}>
              {pv.ok ? (
                <>
                  <Text style={{ color: C.ink, fontWeight: '800', fontSize: 15, marginBottom: 6 }}>Preview — not saved yet</Text>
                  <VNumbers n={pv.numbers} />
                  <VExampleList items={previewItems} />
                  <Text style={{ color: C.slate, fontSize: 13, marginTop: 4 }}>Look right? Tap Save above.</Text>
                </>
              ) : <Text style={{ color: C.bad, lineHeight: 20 }}>This formula can't be used: {pv.why}. Try "Work out the formula for me".</Text>}
            </View>
          ) : null}
        </>
      );
    }}</PageView>
  );
}


/** Versions of questions written by AI: write them in bulk, then tick the right
 *  ones and approve. Students who have met a question get an approved version. */
export function StudyVersionsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/study/versions?show=pending');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [picked, setPicked] = useState<number[]>([]);
  const [busy, setBusy] = useState('');
  useEffect(() => { setPicked([]); }, [d?.subject?.id, d?.show, d?.page]);
  useRefocus(navigation, p.refresh);
  const BASE = '/mock-jamb/study/versions';
  const post = async (fields: Record<string, any>, key: string) => {
    setBusy(key);
    const r = await act(BASE, { subject_id: d.subject.id, show: d.show || 'pending', page: d.page || 1, ...fields });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    notify(r.notes?.length ? 'error' : 'success', (r.notes?.length ? r.notes.join(' ') : r.message) || 'Done.');
    setPicked([]);
    p.refresh();
  };
  const write = async () => {
    const n = d.ai?.left || 0;
    if (!(await confirm(`Write versions for ${n} question${n === 1 ? '' : 's'}?`, `That is about ${n * (d.ai?.calls || 7)} AI calls (uses tokens). They wait for your approval.`, 'Write'))) return;
    post({ action: 'write' }, 'write');
  };
  const approveAll = async () => {
    const n = d.counts?.pending || 0;
    if (!(await confirm(`Approve all ${n} waiting?`, 'Only once you have checked them.', 'Approve'))) return;
    post({ action: 'approve', all: '1' }, 'all');
  };
  const strip = (t: string) => (t || '').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
  return (
    <PageView p={p} footer={() => d?.rows?.length ? (
      <SaveBar text={picked.length ? `${picked.length} ticked` : 'Tap a card to tick it'} sub={`${d.counts?.pending || 0} waiting in ${d.subject?.name || ''}`} onClose={() => setPicked([])}>
        <Button title="Switch off" kind="ghost" busy={busy === 'off'} disabled={!picked.length} onPress={() => post({ action: 'off', version_id: picked }, 'off')} style={{ flex: 1, minHeight: 44 }} />
        <Button title={picked.length ? `Approve ${picked.length}` : 'Approve ticked'} icon="checkmark" busy={busy === 'ok'} disabled={!picked.length} onPress={() => post({ action: 'approve', version_id: picked }, 'ok')} style={{ flex: 1, minHeight: 44 }} />
      </SaveBar>
    ) : null}>{() => {
      const c = d.counts || {};
      const rows = d.rows || [];
      const items = rows.map((r: any, i: number) => ({
        id: r.id, num: String((d.page - 1) * (d.per || 20) + i + 1), html: r.text,
        options: (r.options || []).map(([L, t]: any) => ({ L, html: t, ok: L === r.correct })),
        picked: picked.includes(r.id),
        badge: r.status === 'check' ? { text: 'Look again', bg: '#fee2e2', fg: '#b91c1c' } : r.status === 'pending' ? { text: 'Waiting', bg: '#fef3c7', fg: '#92400e' } : r.status === 'off' ? { text: 'Off', bg: '#f1f5f9', fg: '#475569' } : { text: 'Approved', bg: '#dcfce7', fg: '#166534' },
        meta: `${r.why ? `⚠ Taken out of use: ${r.why}\n` : ''}${r.kind === 'numbers' ? 'New numbers' : 'New wording'} · checked: ${(r.checks || []).join(', ')} · green is its answer`
          + (r.original ? `\nOriginal #${r.question_id}: ${strip(r.original.text).slice(0, 220)} (answer ${r.original.correct}: ${strip((r.original.options.find((o: any) => o[0] === r.original.correct) || ['', ''])[1])})` : ''),
      }));
      const tap = (id: number) => setPicked(picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id]);
      return (
        <>
          <Head title="Versions written by AI" sub="Approve before a student who has met a question gets one" />
          {banner}
          <Select value={d.subject?.id ?? ''} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v, page: 1 })} />
          {d.subject ? (
            <View style={[s.card, { gap: 8 }]}>
              <Text style={{ color: C.slate, fontSize: 13, lineHeight: 19 }}>A version is kept only if two separate AI solves both pick its marked answer, and for a calculation with a checked formula, the formula gives it too. Only the question, options, answer and worked solution are sent.</Text>
              {!d.ai?.on ? <Text style={{ color: C.muted, fontSize: 12.5 }}>AI help is switched off (New numbers list), so no versions are written.</Text>
                : !d.ai?.ready ? <Text style={{ color: C.bad, fontSize: 12.5 }}>{d.ai?.why}</Text>
                : d.ai?.job && ['queued', 'running'].includes(d.ai.job.status) ? <Text style={{ color: C.brand, fontWeight: '700' }}>AI is writing: {d.ai.job.message || 'starting…'} (pull down to update)</Text>
                : d.ai?.left ? <Button title={`Write versions for ${d.ai.left} question${d.ai.left === 1 ? '' : 's'}`} icon="sparkles-outline" busy={busy === 'write'} onPress={write} />
                : <Text style={{ color: C.muted, fontSize: 12.5 }}>Every question the AI can read already has versions.</Text>}
              {d.ai?.job && !['queued', 'running'].includes(d.ai.job.status) && d.ai.job.message ? <Text style={{ color: C.muted, fontSize: 12 }}>Last run: {d.ai.job.message}</Text> : null}
            </View>
          ) : null}
          <Seg value={d.show || 'pending'} onChange={(v) => p.go({ show: v, page: 1 })} options={[{ value: 'pending', label: `Waiting ${c.pending || 0}` }, ...(c.check ? [{ value: 'check', label: `Look again ${c.check}` }] : []), { value: 'ok', label: `Approved ${c.ok || 0}` }, { value: 'off', label: `Off ${c.off || 0}` }, { value: 'all', label: 'All' }]} />
          {rows.length ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8, gap: 14, flexWrap: 'wrap' }}>
              <Pressable onPress={() => setPicked(picked.length === rows.length ? [] : rows.map((r: any) => r.id))} hitSlop={6}>
                <Text style={{ color: C.brand, fontWeight: '700' }}>{picked.length === rows.length ? 'Untick all on this page' : `Tick all ${rows.length} on this page`}</Text>
              </Pressable>
              {d.show === 'pending' && c.pending ? (
                <Pressable onPress={approveAll} hitSlop={6}><Text style={{ color: C.brand, fontWeight: '700' }}>{busy === 'all' ? 'Approving…' : `Approve all ${c.pending} waiting`}</Text></Pressable>
              ) : null}
            </View>
          ) : null}
          {canDrawMaths() ? (
            rows.length ? <MathList items={items} select onTap={tap} /> : null
          ) : items.map((it: any) => (
            <Pressable key={it.id} onPress={() => tap(it.id)} style={[s.card, it.picked && { borderColor: C.brand, borderWidth: 2 }]}>
              <Text style={{ color: C.ink, lineHeight: 20 }}>{it.num}. {it.html}</Text>
              {it.options.map((o: any) => <Text key={o.L} style={{ color: o.ok ? C.good : C.slate, fontWeight: o.ok ? '700' : '400', marginTop: 3 }}>{o.L}. {o.html}</Text>)}
              <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>{it.badge.text} · {it.meta}</Text>
            </Pressable>
          ))}
          {d.pages > 1 ? (
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginTop: 8 }}>
              <Button title="Previous" kind="ghost" disabled={d.page <= 1} onPress={() => p.go({ page: d.page - 1 })} />
              <Text style={{ color: C.muted }}>Page {d.page} of {d.pages}</Text>
              <Button title="Next" kind="ghost" disabled={d.page >= d.pages} onPress={() => p.go({ page: d.page + 1 })} />
            </View>
          ) : null}
          {!rows.length ? <Blank icon="create-outline" title={d.show === 'pending' ? 'Nothing waiting' : 'No versions here'} text={d.show === 'pending' ? 'Write versions above, or change the filter.' : 'Change the filter or subject.'} /> : null}
        </>
      );
    }}</PageView>
  );
}
