import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Alert, Pressable, ScrollView, TextInput, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import { act, download, printPage, useSite } from '../../site';
import { ActionMenu, Badge, Banner, Blank, Head, PageView, SaveBar, Seg, Select, Sheet, Tiles, useNotice, GroupHead, LIST_CARD } from '../../kit';
import { Button, C, F, Field, Icon, s, Text } from '../../ui';
import { DateParts } from '../students/common';
import { Panel } from '../results/charts';
import { tbg, tfg, tbd } from '../../theme';

/* WAEC / NECO exam timetable designer: the school's copy of the SSCE
 * timetable — papers with date, time, hall and invigilators — with clashes,
 * subjects still without a paper, candidates per paper, and print/export. */

const B = '/tools/exam-timetable';
const DAY = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
const MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
export const longDate = (iso?: string | null) => {
  if (!iso) return '';
  const [y, m, d] = iso.split('-').map(Number);
  const dt = new Date(y, m - 1, d);
  return `${DAY[dt.getDay()]} ${d} ${MON[m - 1]} ${y}`;
};
const shortDate = (iso?: string | null) => { if (!iso) return ''; const [, m, d] = iso.split('-').map(Number); return `${d} ${MON[m - 1]}`; };
export const clock = (t?: string | null) => {
  if (!t) return '';
  const [h, m] = t.split(':').map(Number);
  return `${h % 12 || 12}${m ? ':' + String(m).padStart(2, '0') : ''}${h < 12 ? 'am' : 'pm'}`;
};
const hhmm = (t?: string | null) => (t || '').slice(0, 5);
const mins = (a: string, b: string) => { const [h1, m1] = a.split(':').map(Number); const [h2, m2] = b.split(':').map(Number); return h2 * 60 + m2 - (h1 * 60 + m1); };
const dur = (m: number) => (m <= 0 ? '' : `${Math.floor(m / 60) ? Math.floor(m / 60) + 'h' : ''}${m % 60 ? ' ' + (m % 60) + 'm' : ''}`.trim());
const addMins = (t: string, m: number) => { const [h, mi] = t.split(':').map(Number); const x = h * 60 + mi + m; return `${String(Math.floor(x / 60) % 24).padStart(2, '0')}:${String(x % 60).padStart(2, '0')}`; };
const timeOk = (t: string) => /^\d{1,2}:\d{2}$/.test(t) && Number(t.split(':')[0]) < 24 && Number(t.split(':')[1]) < 60;

/** Reload a page when the person comes back to it from another screen. */
function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

/** All timetables, and a new one. */
export function ExamTimetablesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [form, setForm] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const create = async () => {
    setBusy(true);
    const r = await act(B + '/create', form);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setForm(null);
    const id = (r.redirect || '').match(/(\d+)$/)?.[1];
    if (id) navigation.navigate('ExamTimetable', { url: `${B}/${id}` }); else p.refresh();
  };
  const run = async (url: string, okMsg?: string) => {
    const r = await act(url);
    if (r.ok) { notify('success', okMsg || r.message); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Exam timetables" sub="WAEC and NECO papers for your candidates"
          right={<Button title="New" icon="add" onPress={() => setForm({ board: 'waec', year: String(d.this_year + 1), title: '', start_date: '', end_date: '', copy_from: '' })} />} />
        {banner}
        {!d.rows?.length ? (
          <Blank icon="calendar-outline" title="No exam timetables yet" text="Make the school's copy of the WAEC or NECO timetable: papers, halls, invigilators, and a printable notice-board version.">
            <Button title="New timetable" icon="add" onPress={() => setForm({ board: 'waec', year: String(d.this_year + 1), title: '', start_date: '', end_date: '', copy_from: '' })} style={{ marginTop: 12 }} />
          </Blank>
        ) : null}
        {(d.rows || []).map((r: any) => (
          <Pressable key={r.t.id} onPress={() => navigation.navigate('ExamTimetable', { url: `${B}/${r.t.id}` })}
            style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.7 }]}>
            <View style={{ width: 54, height: 54, borderRadius: 17, backgroundColor: r.t.board === 'neco' ? tbg('#15803d') : C.ink, alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
              <Text style={{ fontFamily: F.bold, color: r.t.board === 'neco' ? '#fff' : C.bg, fontSize: 13 }}>{r.t.board.toUpperCase()}</Text>
              <Text style={{ fontSize: 11.5, color: r.t.board === 'neco' ? '#fff' : C.bg, opacity: 0.75 }}>{r.t.year}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 16 }} numberOfLines={2}>{r.t.title}</Text>
              <Text style={{ color: C.muted, fontSize: 13, marginTop: 2 }}>
                {r.papers} paper{r.papers === 1 ? '' : 's'}{r.first ? ` · ${shortDate(r.first)} – ${shortDate(r.last)}` : ''}
              </Text>
            </View>
            <ActionMenu flat title={r.t.title} items={[
              { icon: 'copy-outline', label: 'Duplicate', onPress: () => run(`${B}/${r.t.id}/duplicate`) },
              { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => Alert.alert('Delete this timetable?', r.t.title, [
                { text: 'Cancel', style: 'cancel' }, { text: 'Delete', style: 'destructive', onPress: () => run(`${B}/${r.t.id}/delete`) }]) },
            ]} />
          </Pressable>
        ))}
        <Sheet open={!!form} title="New exam timetable" onClose={() => setForm(null)}>
          {form ? (
            <>
              <Text style={s.label}>Exam body</Text>
              <Seg value={form.board} onChange={(v) => setForm({ ...form, board: v })} options={[{ value: 'waec', label: 'WAEC' }, { value: 'neco', label: 'NECO' }]} />
              <Select label="Year" value={form.year} options={[0, 1, 2].map((i) => ({ value: String(d.this_year - 1 + i), label: String(d.this_year - 1 + i) }))} onChange={(v) => setForm({ ...form, year: v })} />
              <Field label="Title (optional)" value={form.title} onChangeText={(v) => setForm({ ...form, title: v })} placeholder={`${form.board.toUpperCase()} SSCE ${form.year} timetable`} />
              <DateParts label="First exam day (optional)" value={form.start_date} onChange={(v) => setForm({ ...form, start_date: v })} fromYear={d.this_year - 1} toYear={d.this_year + 2} />
              <DateParts label="Last exam day (optional)" value={form.end_date} onChange={(v) => setForm({ ...form, end_date: v })} fromYear={d.this_year - 1} toYear={d.this_year + 2} />
              {d.rows?.length ? <Select label="Copy papers from" value={form.copy_from} blank="Start empty" options={d.rows.map((r: any) => ({ value: r.t.id, label: r.t.title }))} onChange={(v) => setForm({ ...form, copy_from: v })} /> : null}
              <Button title="Create" icon="checkmark" busy={busy} onPress={create} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

const THEMES_FALLBACK = [['board', 'Board', 'big, light, best for phones']];

/** One timetable: papers by day, warnings, and the tools around it. */
export function ExamTimetableScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [paper, setPaper] = useState<any>(null);
  const [details, setDetails] = useState<any>(null);
  const [printing, setPrinting] = useState(false);
  const [theme, setTheme] = useState('board');
  const [busy, setBusy] = useState(false);
  const [view, setView] = useState<'days' | 'checks'>('days');
  const [who, setWho] = useState<any>(null);
  const xt = d?.xt;
  const papersFor = (subject: string) => {
    const k = (subject || '').toLowerCase();
    const key = d.subject_aliases?.[k] || k;
    return (d.paper_sets?.[key] || d.presets || []).map((x: any) => ({ value: x[0], label: x[0], kind: x[1] }));
  };
  const blank = () => {
    const l = d.last;
    return { id: null, exam_date: l?.exam_date || xt.start_date || '', start_time: hhmm(l?.start_time) || '09:00', end_time: hhmm(l?.end_time) || '11:00',
      subject: '', paper: '', kind: '', venue: l?.venue || '', invigilators: l?.invigilators || '', notes: '' };
  };
  const edit = (pp: any) => setPaper({ id: pp.id, exam_date: pp.exam_date, start_time: hhmm(pp.start_time), end_time: hhmm(pp.end_time), subject: pp.subject,
    paper: pp.paper || '', kind: pp.kind || '', venue: pp.venue || '', invigilators: pp.invigilators || '', notes: pp.notes || '' });
  const savePaper = async (del?: boolean) => {
    if (!del) {
      if (!paper.exam_date || paper.exam_date.length < 10) return notify('error', 'Choose the date.');
      if (!timeOk(paper.start_time) || !timeOk(paper.end_time)) return notify('error', 'Times look like 09:30.');
      if (mins(paper.start_time, paper.end_time) <= 0) return notify('error', 'The paper must end after it starts.');
      if (!paper.subject) return notify('error', 'Choose the subject.');
    }
    setBusy(true);
    const url = paper.id ? `${B}/${xt.id}/papers/${paper.id}` : `${B}/${xt.id}/papers`;
    const r = await act(url, del ? { delete: 1 } : paper);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    notify('success', r.message); setPaper(null); p.refresh();
  };
  const saveDetails = async () => {
    setBusy(true);
    const r = await act(`${B}/${xt.id}/details`, details);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    notify(r.notes?.length ? 'warn' : 'success', r.notes?.length ? r.notes.join(' ') : r.message); setDetails(null); p.refresh();
  };
  const remove = () => Alert.alert('Delete this timetable?', xt.title, [{ text: 'Cancel', style: 'cancel' }, { text: 'Delete', style: 'destructive', onPress: async () => {
    const r = await act(`${B}/${xt.id}/delete`); if (r.ok) navigation.goBack(); else notify('error', r.error);
  } }]);
  return (
    <PageView p={p}>{() => {
      const a = d.d || {};
      const warn = (a.clashes?.length || 0) + (a.missing?.length || 0) + (a.heavy?.length || 0);
      const pick = papersFor(paper?.subject || '');
      return (
        <>
          <Head title={xt.title} sub={`${xt.board.toUpperCase()} ${xt.year}${xt.start_date ? ` · ${shortDate(xt.start_date)} – ${shortDate(xt.end_date)}` : ''}`}
            right={<ActionMenu items={[
              { icon: 'add-circle-outline', label: 'Add a paper', onPress: () => setPaper(blank()) },
              { icon: 'clipboard-outline', label: 'Paste many papers', onPress: () => navigation.navigate('ExamTimetablePaste', { url: `${B}/${xt.id}/paste` }) },
              { icon: 'create-outline', label: 'Edit details', onPress: () => setDetails({ title: xt.title, board: xt.board, year: String(xt.year), start_date: xt.start_date || '', end_date: xt.end_date || '', notes: xt.notes || '' }) },
              { heading: 'Print and share' },
              { icon: 'print-outline', label: 'Notice-board copy', onPress: () => setPrinting(true) },
              { icon: 'document-outline', label: 'PDF', onPress: () => download(`${B}/${xt.id}/export?format=pdf`, 'Exam timetable') },
              { icon: 'people-outline', label: 'One page per candidate (PDF)', onPress: () => download(`${B}/${xt.id}/export?format=candidates`, 'Candidate timetables') },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(`${B}/${xt.id}/export?format=excel`, 'Exam timetable') },
              { heading: 'More' },
              { icon: 'trash-outline', label: 'Delete timetable', danger: true, onPress: remove },
            ]} />} />
          {banner}
          <Tiles hero items={[{ label: 'Papers', value: a.rows?.length || 0, sub: `${a.subjects || 0} subjects` },
            { label: 'Candidates', value: a.candidates || 0, sub: `${a.registered || 0} with exam numbers` },
            { label: 'Clashes', value: a.clashes?.length || 0, tone: a.clashes?.length ? 'bad' : 'good' },
            { label: 'Subjects with no paper', value: a.missing?.length || 0, tone: a.missing?.length ? 'mid' : 'good' }]} />
          <Seg value={view} onChange={setView} options={[{ value: 'days', label: 'Papers by day' }, { value: 'checks', label: 'Checks', count: warn }]} />
          {view === 'days' ? (
            <>
              {!a.days?.length ? <Blank icon="calendar-outline" title="No papers yet" text="Add papers one at a time, or paste the whole timetable at once." /> : null}
              {(a.days || []).map((day: any) => (
                <View key={day.date}>
                  <GroupHead title={longDate(day.date)} right={`${day.rows.length} paper${day.rows.length === 1 ? '' : 's'}`} />
                  <View style={LIST_CARD}>
                  {day.rows.map((r: any, i: number) => {
                    const am = r.session === 'Morning';
                    return (
                    <Pressable key={r.p.id} onPress={() => edit(r.p)} style={({ pressed }) => [{ flexDirection: 'row', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.7 }]}>
                      <View style={{ width: 66, borderRadius: 14, paddingVertical: 8, alignItems: 'center', marginRight: 12, alignSelf: 'flex-start', backgroundColor: tbg(am ? '#fef3c7' : '#e0e7ff') }}>
                        <Text style={{ fontFamily: F.head, fontSize: 15, color: tfg(am ? '#b45309' : '#4338ca') }}>{clock(r.p.start_time)}</Text>
                        <Text style={{ color: tfg(am ? '#b45309' : '#4338ca'), fontSize: 11.5, opacity: 0.85 }}>to {clock(r.p.end_time)}</Text>
                        <Text style={{ color: tfg(am ? '#b45309' : '#4338ca'), fontSize: 11, opacity: 0.7 }}>{dur(r.minutes)}</Text>
                      </View>
                      <View style={{ flex: 1 }}>
                        <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15.5 }}>{r.p.subject}</Text>
                        {r.p.paper ? <Text style={{ color: C.slate, fontSize: 13.5 }}>{r.p.paper}</Text> : null}
                        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 5, gap: 10 }}>
                          {r.p.venue ? <Mini icon="business-outline" text={r.p.venue} /> : null}
                          {r.p.invigilators ? <Mini icon="person-outline" text={r.p.invigilators} /> : null}
                          <Pressable onPress={() => setWho(r)} hitSlop={6}><Mini icon="people-outline" text={`${r.count} candidate${r.count === 1 ? '' : 's'}`} link /></Pressable>
                        </View>
                      </View>
                    </Pressable>
                    );
                  })}
                  </View>
                </View>
              ))}
              <Button title="Add a paper" icon="add" kind="soft" onPress={() => setPaper(blank())} style={{ marginBottom: 10 }} />
            </>
          ) : (
            <>
              {!warn ? <Banner tone="success" text="No clashes, every subject has a paper, and no candidate has a heavy day." /> : null}
              {a.clashes?.length ? (
                <Panel icon="warning" title="Clashes" sub="Candidates with two papers at the same time" tone="warn">
                  {a.clashes.map((c: any, i: number) => (
                    <View key={i} style={{ paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{c.a.subject} × {c.b.subject}</Text>
                      <Text style={{ color: C.muted, fontSize: 13 }}>{longDate(c.a.exam_date)} · {clock(c.a.start_time)} · {(c.students || []).length} students</Text>
                      <Text style={{ color: C.slate, fontSize: 13 }} numberOfLines={3}>{(c.students || []).map((x: any) => x.name || x).join(', ')}</Text>
                    </View>
                  ))}
                </Panel>
              ) : null}
              {a.missing?.length ? (
                <Panel icon="help-circle" title="Subjects without a paper" sub="Your candidates take these, but no paper is on the timetable" tone="warn">
                  {a.missing.map((m: any) => (
                    <Pressable key={m[0]} onPress={() => setPaper({ ...blank(), subject: m[0] })} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{m[0]}</Text>
                      <Text style={{ color: C.muted, marginRight: 8 }}>{m[1]} candidate{m[1] === 1 ? '' : 's'}</Text>
                      <Icon name="add-circle" size={20} color={C.brand} />
                    </Pressable>
                  ))}
                </Panel>
              ) : null}
              {a.heavy?.length ? (
                <Panel icon="barbell" title="Heavy days" sub="Candidates with many hours of papers on one day">
                  {a.heavy.map((h: any, i: number) => (
                    <Text key={i} style={{ color: C.slate, paddingVertical: 4 }}>{h.name}: {typeof h.papers === 'object' ? JSON.stringify(h.papers) : h.papers}</Text>
                  ))}
                </Panel>
              ) : null}
            </>
          )}

          <Sheet open={!!paper} title={paper?.id ? 'Edit paper' : 'Add a paper'} onClose={() => setPaper(null)}>
            {paper ? (
              <>
                <DateParts label="Date" value={paper.exam_date} onChange={(v) => setPaper({ ...paper, exam_date: v })} fromYear={xt.year - 1} toYear={xt.year + 1} />
                <Text style={s.label}>Common sessions</Text>
                <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
                  {(d.sessions || []).map((ss: any) => {
                    const on = paper.start_time === ss.start && paper.end_time === ss.end;
                    return (
                      <Pressable key={ss.label} onPress={() => setPaper({ ...paper, start_time: ss.start, end_time: ss.end })}
                        style={{ paddingHorizontal: 11, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(on ? C.brand : C.soft) }}>
                        <Text style={{ color: tfg(on ? '#fff' : C.brand), fontWeight: '600', fontSize: 13 }}>{ss.label} · {ss.dur}</Text>
                      </Pressable>
                    );
                  })}
                </ScrollView>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <View style={{ flex: 1 }}><Field label="Starts" value={paper.start_time} onChangeText={(v) => setPaper({ ...paper, start_time: v })} placeholder="09:00" /></View>
                  <View style={{ flex: 1 }}><Field label="Ends" value={paper.end_time} onChangeText={(v) => setPaper({ ...paper, end_time: v })} placeholder="11:00" /></View>
                </View>
                <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }} contentContainerStyle={{ gap: 6 }}>
                  {(d.durations || []).map((m: number) => (
                    <Pressable key={m} onPress={() => timeOk(paper.start_time) && setPaper({ ...paper, end_time: addMins(paper.start_time, m) })}
                      style={{ paddingHorizontal: 10, paddingVertical: 6, borderRadius: 99, borderWidth: 1, borderColor: C.line }}>
                      <Text style={{ color: C.slate, fontSize: 12.5 }}>{dur(m)}</Text>
                    </Pressable>
                  ))}
                </ScrollView>
                <Select label="Subject" value={paper.subject} placeholder="Choose a subject…"
                  options={[...(d.subj_mine || []).map((n: string) => ({ value: n, label: n, sub: 'Your candidates take this' })), ...(d.subj_rest || []).map((n: string) => ({ value: n, label: n }))]}
                  onChange={(v) => setPaper({ ...paper, subject: v, paper: '', kind: '' })} />
                <Select label="Paper" value={paper.paper} blank="— not stated —" options={pick.some((o: any) => o.value === paper.paper) || !paper.paper ? pick : [{ value: paper.paper, label: paper.paper }, ...pick]}
                  onChange={(v) => setPaper({ ...paper, paper: v, kind: pick.find((o: any) => o.value === v)?.kind || paper.kind })} />
                <Select label="Kind" value={paper.kind} blank="—" options={(d.kinds || []).map((k: any) => ({ value: k[0], label: k[1] }))} onChange={(v) => setPaper({ ...paper, kind: v })} />
                <Field label="Hall / venue" value={paper.venue} onChangeText={(v) => setPaper({ ...paper, venue: v })} placeholder="e.g. Main hall" />
                <Field label="Invigilators" value={paper.invigilators} onChangeText={(v) => setPaper({ ...paper, invigilators: v })} placeholder="Names, separated by commas" />
                <Field label="Note" value={paper.notes} onChangeText={(v) => setPaper({ ...paper, notes: v })} placeholder="e.g. Bring mathematical sets" />
                <Button title={paper.id ? 'Save paper' : 'Add paper'} icon="checkmark" busy={busy} onPress={() => savePaper()} />
                {paper.id ? <Button title="Remove paper" icon="trash-outline" kind="danger" onPress={() => savePaper(true)} style={{ marginTop: 10 }} /> : null}
              </>
            ) : null}
          </Sheet>

          <Sheet open={!!details} title="Timetable details" onClose={() => setDetails(null)}>
            {details ? (
              <>
                <Field label="Title" value={details.title} onChangeText={(v) => setDetails({ ...details, title: v })} />
                <Text style={s.label}>Exam body</Text>
                <Seg value={details.board} onChange={(v) => setDetails({ ...details, board: v })} options={[{ value: 'waec', label: 'WAEC' }, { value: 'neco', label: 'NECO' }]} />
                <Field label="Year" value={details.year} onChangeText={(v) => setDetails({ ...details, year: v.replace(/\D/g, '') })} keyboardType="number-pad" />
                <DateParts label="First exam day" value={details.start_date} onChange={(v) => setDetails({ ...details, start_date: v })} fromYear={xt.year - 1} toYear={xt.year + 1} />
                <DateParts label="Last exam day" value={details.end_date} onChange={(v) => setDetails({ ...details, end_date: v })} fromYear={xt.year - 1} toYear={xt.year + 1} />
                <Field label="Notes printed on the timetable" value={details.notes} onChangeText={(v) => setDetails({ ...details, notes: v })} multiline />
                <Button title="Save" icon="checkmark" busy={busy} onPress={saveDetails} />
              </>
            ) : null}
          </Sheet>

          <Sheet open={printing} title="Notice-board copy" onClose={() => setPrinting(false)}>
            <Text style={{ color: C.muted, marginBottom: 10 }}>One page with every paper, in the design you choose. Print it or save it as PDF.</Text>
            {(d.themes || THEMES_FALLBACK).map((t: any) => (
              <Pressable key={t[0]} onPress={() => setTheme(t[0])} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                <Icon name={theme === t[0] ? 'radio-button-on' : 'radio-button-off'} size={20} color={tfg(theme === t[0] ? C.brand : C.faint)} style={{ marginRight: 10 }} />
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '600', color: C.ink }}>{t[1]}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{t[2]}</Text>
                </View>
              </Pressable>
            ))}
            <Button title="Print or save as PDF" icon="print" style={{ marginTop: 12 }} onPress={async () => { setPrinting(false); await printPage(`${B}/${xt.id}/print?theme=${theme}`, 'Exam timetable'); }} />
          </Sheet>

          <Sheet open={!!who} title={who ? `${who.p.subject} · ${who.count} candidates` : ''} onClose={() => setWho(null)}>
            {(who?.cands || []).map((c: any) => (
              <View key={c.id} style={{ flexDirection: 'row', paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{c.name}</Text>
                <Text style={{ color: C.muted }}>{c.reg_no || c.student_id}</Text>
              </View>
            ))}
            {!who?.cands?.length ? <Text style={{ color: C.muted }}>No candidate is registered for this subject.</Text> : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

function Mini({ icon, text, link }: { icon: any; text: string; link?: boolean }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
      <Icon name={icon} size={13} color={tfg(link ? C.brand : C.muted)} style={{ marginRight: 3 }} />
      <Text style={{ fontSize: 12.5, color: tfg(link ? C.brand : C.muted), fontWeight: link ? '600' : '400' }}>{text}</Text>
    </View>
  );
}

/** Paste many papers (from a chatbot reading the official timetable, a
 *  spreadsheet, or typed): preview, then add. */
export function ExamTimetablePasteScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [text, setText] = useState('');
  const [prev, setPrev] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const url = p.url;
  const read = async () => {
    if (!text.trim()) return notify('error', 'Paste the rows first.');
    setBusy('read');
    const r = await act(url, { data: text });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    setPrev(r);
  };
  const save = async () => {
    setBusy('save');
    const r = await act(url, { data: text, action: 'save' });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    notify('success', r.message);
    navigation.goBack();
  };
  const rows = prev?.rows || [];
  const groups = useMemo(() => ({ ok: rows.filter((r: any) => !r.error && !r.dup), bad: rows.filter((r: any) => r.error), dup: rows.filter((r: any) => r.dup) }), [rows]);
  return (
    <PageView p={p} footer={() => prev && groups.ok.length ? (
      <SaveBar text={`${groups.ok.length} paper${groups.ok.length === 1 ? '' : 's'} ready`} sub={groups.bad.length ? `${groups.bad.length} lines skipped` : 'Check them, then add'}>
        <Button title="Add papers" icon="add" busy={busy === 'save'} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Paste papers" sub={d.xt?.title} />
        {banner}
        <Panel icon="sparkles" title="Reading the official timetable?" sub="Give this prompt and a photo or PDF of the timetable to an AI chat, then paste what it writes below.">
          <Button title="Copy AI prompt" icon="copy-outline" kind="soft" onPress={async () => { await Clipboard.setStringAsync(d.prompt || ''); notify('success', 'Prompt copied.'); }} />
        </Panel>
        <View style={s.card}>
          <Text style={s.label}>One paper per line: date, start, end, subject, paper, hall, invigilators</Text>
          <TextInput value={text} onChangeText={(v) => { setText(v); setPrev(null); }} multiline textAlignVertical="top" accessibilityLabel="Papers"
            placeholder={'2027-05-04, 9:30am, 12:30pm, Mathematics, Paper 2 (Essay)\n2027-05-04, 2pm, 3:30pm, English Language, Paper 1 (Objective)'} placeholderTextColor={C.faint}
            style={[s.inputWrap, { minHeight: 160, paddingTop: 12, color: C.ink, fontSize: 14 }]} />
          <Button title="Preview" icon="eye-outline" busy={busy === 'read'} onPress={read} style={{ marginTop: 12 }} />
        </View>
        {prev ? (
          <>
            <Tiles hero items={[{ label: 'Ready', value: prev.summary?.ok ?? 0, tone: 'good' }, { label: 'Problems', value: prev.summary?.errors ?? 0, tone: prev.summary?.errors ? 'bad' : 'good' },
              { label: 'Already there', value: prev.summary?.dups ?? 0 }, { label: 'Unknown subjects', value: prev.summary?.unknown ?? 0, tone: prev.summary?.unknown ? 'mid' : 'good' }]} />
            {groups.ok.map((r: any) => (
              <View key={r.line} style={[s.card, { paddingVertical: 11 }]}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{r.subject}{r.paper ? ` · ${r.paper}` : ''}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }}>{longDate(r.date)} · {clock(r.start)}–{clock(r.end)}{r.venue ? ` · ${r.venue}` : ''}</Text>
                {!r.known ? <Badge text="Not one of your candidates' subjects" tint="amber" /> : null}
              </View>
            ))}
            {groups.bad.map((r: any) => (
              <View key={r.line} style={[s.card, { paddingVertical: 11, borderWidth: 1, borderColor: tbd('#fecaca') }]}>
                <Text style={{ color: C.bad, fontWeight: '700' }}>Line {r.line}: {r.error}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }} numberOfLines={2}>{r.raw}</Text>
              </View>
            ))}
            {groups.dup.map((r: any) => (
              <View key={r.line} style={[s.card, { paddingVertical: 11, opacity: 0.6 }]}>
                <Text style={{ color: C.slate }}>Line {r.line}: already on the timetable — {r.subject}</Text>
              </View>
            ))}
          </>
        ) : null}
      </>
    )}</PageView>
  );
}
