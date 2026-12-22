import React, { useEffect, useMemo, useState } from 'react';
import { Alert, Pressable, ScrollView, TextInput, View } from 'react-native';
import { afterTouch } from '../../touch';
import { act, canWrite, download, queryOf, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero, StatStrip } from '../../kit';
import { Avatar, Button, C, F, Icon, s, Text } from '../../ui';
import { Cols, Delta, HBars, LeagueRow, LineChart, Panel, StackBar, Table, GRADE_COL } from '../results/charts';
import { tbg, tfg, tbd } from '../../theme';

/* External exams: WAEC and NECO (grades A1–F9) and JAMB (scores out of 400).
 * Dashboards with filters, subject analysis, each student's record across
 * sittings, and entering or correcting results. */

type Board = 'waec' | 'neco' | 'jamb';
const BOARD_NAME: Record<Board, string> = { waec: 'WAEC', neco: 'NECO', jamb: 'JAMB' };
const boardOf = (url: string): Board => (/\/results\/neco/.test(url) ? 'neco' : /\/results\/jamb/.test(url) ? 'jamb' : 'waec');
const GOOD = ['A1', 'B2', 'B3'];
const CREDIT = ['A1', 'B2', 'B3', 'C4', 'C5', 'C6'];
export const gradeTone = (g: string) => (GOOD.includes(g) ? 'good' : CREDIT.includes(g) ? 'mid' : g ? 'bad' : '');
const TONE_BG: Record<string, [string, string]> = { good: ['#dcfce7', '#047857'], mid: ['#fef3c7', '#b45309'], bad: ['#fee2e2', '#b91c1c'], '': ['#f1f5f9', '#475569'] };
const jambTone = (v: number, max = 400) => (v >= max * 0.625 ? 'good' : v >= max * 0.5 ? 'mid' : 'bad');
const LEVEL: Record<string, string> = { EXCELLENT: 'Excellent', VERY_GOOD: 'Very good', GOOD: 'Good', AVERAGE: 'Average', BELOW_AVERAGE: 'Below average', POOR: 'Poor' };

export function GradeChip({ g, label, big }: { g: string; label?: string; big?: boolean }) {
  const [bg, fg] = TONE_BG[gradeTone(g)];
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(bg), borderRadius: 8, paddingHorizontal: big ? 10 : 7, paddingVertical: big ? 5 : 3, marginRight: 6, marginBottom: 6 }}>
      {label ? <Text style={{ color: tfg(fg), fontSize: big ? 13 : 12, marginRight: 5 }}>{label}</Text> : null}
      <Text style={{ color: tfg(fg), fontWeight: '800', fontSize: big ? 14 : 12.5 }}>{g || '–'}</Text>
    </View>
  );
}

/** A card that opens the full analytics for this board and year. */
function AnalyticsCard({ navigation, year, board }: { navigation: any; year?: any; board: string }) {
  return (
    <Pressable onPress={() => navigation.navigate('AnalyticsHub', { url: withQuery('/results/analytics', { year: year || '' }) })}
      style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', backgroundColor: C.soft }, pressed && { opacity: 0.7 }]}>
      <Icon name="analytics" size={22} color={C.brand} style={{ marginRight: 12 }} />
      <View style={{ flex: 1 }}>
        <Text style={{ fontWeight: '800', color: C.ink }}>Charts and analytics</Text>
        <Text style={{ color: C.slate, fontSize: 12.5 }}>Trends, classes, gender, scorecard, predictions{board === 'jamb' ? ', eligibility' : ', WAEC vs NECO'}</Text>
      </View>
      <Icon name="chevron-forward" size={18} color={C.brand} />
    </Pressable>
  );
}

/** WAEC · NECO · JAMB switch, keeping the year. */
function BoardSwitch({ board, year, navigation, screen = 'list' }: { board: Board; year?: any; navigation: any; screen?: 'list' }) {
  return (
    <Seg value={board} onChange={(b: Board) => {
      if (b === board) return;
      navigation.replace(b === 'jamb' ? 'JambResults' : 'ExamResults', { url: withQuery(`/results/${b}`, { year: year || '' }) });
    }} options={(['waec', 'neco', 'jamb'] as Board[]).map((b) => ({ value: b, label: BOARD_NAME[b] }))} />
  );
}

/** Export: format, what to list, which columns (as on the website). */
function ExportSheetSimple({ open, onClose, base, year, cols }: { open: boolean; onClose: () => void; base: string; year: any; cols?: Record<string, any[]> }) {
  const [fmt, setFmt] = useState('excel');
  const [type, setType] = useState('students');
  const [on, setOn] = useState<Record<string, boolean>>({});
  const [busy, setBusy] = useState(false);
  const list = (cols && cols[type]) || [];
  useEffect(() => { const o: Record<string, boolean> = {}; list.forEach((c: any) => { o[c[0]] = !!c[2]; }); setOn(o); }, [type, open]); // eslint-disable-line
  const go = async () => {
    setBusy(true);
    const q: Record<string, any> = { year, format: fmt };
    if (fmt !== 'excel') { q.type = type; if (list.length) q.cols = Object.keys(on).filter((k) => on[k]).join(','); }
    await download(withQuery(base + '/export', q), 'Results');
    setBusy(false); onClose();
  };
  return (
    <Sheet open={open} title="Export results" onClose={onClose}>
      <Text style={s.label}>Format</Text>
      <Seg value={fmt} onChange={setFmt} options={[{ value: 'excel', label: 'Excel' }, { value: 'pdf', label: 'PDF' }, { value: 'image', label: 'Image' }, { value: 'word', label: 'Word' }]} />
      {fmt !== 'excel' ? (
        <>
          <Text style={s.label}>Document</Text>
          <Seg value={type} onChange={setType} options={[{ value: 'students', label: 'Students list' }, { value: 'subjects', label: 'Subject analysis' }]} />
          {list.map((c: any) => <Check key={c[0]} label={c[1]} value={!!on[c[0]]} onChange={(v) => setOn({ ...on, [c[0]]: v })} />)}
        </>
      ) : <Text style={{ color: C.muted, marginBottom: 12 }}>A spreadsheet of every candidate's results for {year}.</Text>}
      <Button title="Download" icon="download-outline" busy={busy} onPress={go} style={{ marginTop: 8 }} />
    </Sheet>
  );
}

const yearOpts = (years: any[]) => (years || []).map((y: any) => ({ value: y, label: `${y} sitting` }));

/** WAEC / NECO dashboard: overview, students and subjects. */
/** Pick several students on a results list, then delete their sitting. */
function useBulkDelete(board: Board, p: any, notify: (t: any, m: string) => void) {
  const [sel, setSel] = useState<Set<number> | null>(null);
  const [busy, setBusy] = useState(false);
  const toggle = (id: number) => setSel((x) => { const n = new Set(x || []); if (n.has(id)) n.delete(id); else n.add(id); return n; });
  const run = (year: any) => {
    const ids = Array.from(sel || []);
    if (!ids.length) return notify('warn', 'Tick the students first.');
    Alert.alert(`Delete ${ids.length} student${ids.length === 1 ? "'s" : "s'"} ${BOARD_NAME[board]} ${year}?`, 'All their results for this sitting will be removed. This cannot be undone.', [
      { text: 'Cancel', style: 'cancel' },
      { text: 'Delete', style: 'destructive', onPress: async () => {
        setBusy(true);
        const r = await act(`/results/${board}/delete-bulk`, { year, ids });
        setBusy(false);
        if (!r.ok) return notify('error', r.error || 'Not deleted.');
        notify('success', r.message || 'Deleted.'); setSel(null); p.refresh();
      } }]);
  };
  const lead = (id: number) => (sel ? (
    <Icon name={sel.has(id) ? 'checkbox' : 'square-outline'} size={22} color={tfg(sel.has(id) ? C.bad : C.faint)} style={{ marginRight: 8 }} />
  ) : null);
  const bar = (year: any, total: number) => (sel ? (
    <SaveBar text={`${sel.size} of ${total} ticked`} sub={`Delete their ${BOARD_NAME[board]} ${year} results`}>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Button title="Cancel" kind="ghost" onPress={() => setSel(null)} />
        <Button title="Delete" icon="trash" kind="danger" busy={busy} onPress={() => run(year)} />
      </View>
    </SaveBar>
  ) : null);
  return { sel, start: () => setSel(new Set()), toggle, lead, bar };
}

/** Who has the most of each grade (A1s, B2s, …), one grade at a time. */
function TopByGrade({ d, board, navigation }: { d: any; board: Board; navigation: any }) {
  const grades = Object.keys(d.top_by_grade || {}).filter((g) => d.top_by_grade[g]?.length);
  const [g, setG] = useState('');
  const cur = g && grades.includes(g) ? g : grades[0];
  if (!cur) return null;
  const k = `${cur.toLowerCase()}_count`;
  return (
    <Panel icon="ribbon" title={`Most ${cur}s`} sub="Students with the most of one grade">
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 8 }} contentContainerStyle={{ gap: 6 }}>
        {grades.map((x) => (
          <Pressable key={x} onPress={() => setG(x)} accessibilityState={{ selected: x === cur }}
            style={{ paddingHorizontal: 12, paddingVertical: 6, borderRadius: 99, backgroundColor: tbg(x === cur ? C.brand : '#f1f5f9') }}>
            <Text style={{ fontWeight: '700', color: tfg(x === cur ? '#fff' : C.slate) }}>{x}</Text>
          </Pressable>
        ))}
      </ScrollView>
      {d.top_by_grade[cur].slice(0, 5).map((x: any, i: number) => (
        <Pressable key={x.id} onPress={() => navigation.navigate('ExamStudent', { url: `/results/${board}/student/${x.id}` })}
          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
          <Text style={{ flex: 1, fontWeight: '600', color: C.ink }} numberOfLines={1}>{x.name}</Text>
          <Text style={{ fontWeight: '800', color: C.ink }}>{x[k] ?? x.grade_counts?.[cur] ?? 0} × {cur}</Text>
        </Pressable>
      ))}
    </Panel>
  );
}

/** The entry tools shared by the WAEC / NECO / JAMB dashboards. */
function entryItems(board: Board, year: any, navigation: any, d: any, bulk: any, setView: (v: any) => void) {
  const w = canWrite(d);
  return [
    w && { heading: 'Enter results' },
    w && { icon: 'create-outline', label: 'One student at a time', onPress: () => navigation.navigate('ExamEntry', { url: withQuery(`/results/${board}/add`, { year: year || '' }) }) },
    w && board !== 'jamb' && { icon: 'flash-outline', label: 'Quick entry (many students)', onPress: () => navigation.navigate('ExamQuick', { url: withQuery(`/results/${board}/quick`, { year: year || '' }) }) },
    w && { icon: 'clipboard-outline', label: 'Paste a result', onPress: () => navigation.navigate('ExamRead', { url: `/results/${board}/paste`, mode: 'paste' }) },
    w && { icon: 'camera-outline', label: 'Scan a result (photo or PDF)', onPress: () => navigation.navigate('ExamRead', { url: `/results/${board}/paste`, mode: 'scan' }) },
    w && board !== 'neco' && { icon: 'albums-outline', label: 'Scan many results at once', onPress: () => navigation.navigate('ScanBatch', { url: `/results/scan/batch?exam=${board}`, exam: board }) },
    w && { icon: 'document-attach-outline', label: 'Import a spreadsheet', onPress: () => navigation.navigate('ExamImport', { url: withQuery('/results/import', { exam: board }) }) },
    w && year && { icon: 'trash-outline', label: 'Delete several students', danger: true, onPress: () => { setView('students'); bulk.start(); } },
  ];
}

export function ExamResultsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/waec');
  const board = boardOf(p.url);
  const name = BOARD_NAME[board];
  const d = p.data;
  const [view, setView] = useState<'overview' | 'students' | 'subjects'>('overview');
  const [q, setQ] = useState(queryOf(p.url).search || '');
  const [filters, setFilters] = useState(false);
  const [exp, setExp] = useState(false);
  const { notify, banner } = useNotice();
  const bulk = useBulkDelete(board, p, notify);
  const [f, setF] = useState<any>({});
  useEffect(() => { if (d) setF({ subject: d.subject_filter || '', grade: d.grade_filter || '', min_a1: d.min_a1 ?? '', min_credits: d.min_credits ?? '' }); }, [d]);
  useEffect(() => {
    if (!d) return;
    const t = setTimeout(() => afterTouch(() => { if ((d.search || '') !== q) p.go({ search: q }); }), 450);
    return () => clearTimeout(t);
  }, [q]); // eslint-disable-line
  const active = d ? [d.subject_filter && `${d.subject_filter}${d.grade_filter ? ' ' + d.grade_filter : ''}`, d.min_a1 && `≥${d.min_a1} A1`, d.min_credits && `≥${d.min_credits} credits`].filter(Boolean) : [];
  return (
    <PageView p={p}>{() => {
      const st = d.school_stats || {};
      const gd = d.grade_distribution || {};
      return (
        <>
          <Head title={`${name} results`} sub={d.selected_year ? `${d.selected_year} sitting · ${d.bench?.total || 0} candidates` : 'No results yet'}
            right={<ActionMenu items={[
              ...entryItems(board, d.selected_year, navigation, d, bulk, setView),
              { heading: 'More' },
              d.selected_year && { icon: 'download-outline', label: 'Export', onPress: () => setExp(true) },
              board === 'neco' && d.selected_year && { icon: 'grid-outline', label: 'NECO broadsheet', onPress: () => navigation.navigate('WaecBroadsheet', { url: withQuery('/results/neco/broadsheet', { year: d.selected_year }) }) },
              { icon: 'analytics-outline', label: `${name} analysis`, onPress: () => navigation.navigate('BoardAnalytics', { url: withQuery(`/results/${board}/analytics`, { year: d.selected_year || '' }) }) },
            ]} />} />
          {banner}
          <BoardSwitch board={board} year={d.selected_year} navigation={navigation} />
          {d.years?.length ? <Select label="Sitting" value={d.selected_year ?? ''} options={yearOpts(d.years)} onChange={(v) => p.go({ year: v })} /> : null}
          {!d.selected_year || !st.total_results && !d.students?.length ? (
            <Blank icon="ribbon-outline" title={`No ${name} results for this year`} text="Enter them student by student, or for the whole class at once.">
              <Button title={`Enter ${name} results`} icon="add" onPress={() => navigation.navigate('ExamEntry', { url: withQuery(`/results/${board}/add`, { year: d.selected_year || '' }) })} style={{ marginTop: 12 }} />
            </Blank>
          ) : (
            <>
              <Seg value={view} onChange={setView} options={[{ value: 'overview', label: 'Overview' }, { value: 'students', label: 'Students', count: d.students?.length }, { value: 'subjects', label: 'Subjects', count: d.subject_stats?.length }]} />
              {view === 'overview' ? (
                <>
                  <KeyHero kicker="Credit rate (A1–C6)" value={st.overall_pass_rate != null ? `${st.overall_pass_rate}%` : '–'}
                    sub={`${st.total_results ?? 0} results · ${st.unique_students ?? 0} students`}
                    ring={st.overall_pass_rate ?? 0} ringLabel="Credits" />
                  <Tiles items={[
                    { label: 'Distinctions (A1–B3)', value: st.overall_distinction_rate ?? '–', unit: '%' },
                    { label: '5 credits incl. Eng & Maths', value: d.bench?.meets ?? 0, sub: `of ${d.bench?.total || 0} · ${d.bench?.near || 0} one short`, tone: 'good' },
                  ]} />
                  <AnalyticsCard navigation={navigation} year={d.selected_year} board={board} />
                  <Panel icon="bar-chart" title="Grade spread" sub="All subjects together">
                    <Cols bars={(d.grades || []).map((g: string) => ({ label: g, value: gd[g] || 0, tone: gradeTone(g) }))} />
                    <View style={{ marginTop: 10 }}><StackBar parts={(d.grades || []).map((g: string) => ({ label: g, value: gd[g] || 0, color: tfg(GRADE_COL[g] || '#94a3b8') }))} /></View>
                  </Panel>
                  {d.weak_subjects?.length ? (
                    <Panel icon="alert-circle" title="Subjects that need help" sub="Lowest credit rate first" tone="warn">
                      <HBars rows={d.weak_subjects} pctSign pm={60} label={(r: any) => r.subject} value={(r: any) => r.pass_rate} sub={(r: any) => `${r.total} sat`}
                        onRow={(r: any) => navigation.navigate('ExamSubject', { url: withQuery(`/results/${board}/subject/${encodeURIComponent(r.subject)}`, { year: d.selected_year }) })} />
                    </Panel>
                  ) : null}
                  {d.best_overall?.length ? (
                    <Panel icon="trophy" title="Best results" sub="Most distinctions, then credits">
                      {d.best_overall.slice(0, 5).map((x: any, i: number) => (
                        <Pressable key={x.id} onPress={() => navigation.navigate('ExamStudent', { url: `/results/${board}/student/${x.id}` })}
                          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                          <Text style={{ width: 24, fontWeight: '800', color: tfg(i < 3 ? '#f59e0b' : C.faint) }}>{i + 1}</Text>
                          <Text style={{ flex: 1, fontWeight: '600', color: C.ink }} numberOfLines={1}>{x.name}</Text>
                          <Text style={{ color: C.muted, fontSize: 13 }}>{x.distinction_count} dist · {x.credit_count} cr</Text>
                        </Pressable>
                      ))}
                    </Panel>
                  ) : null}
                  <TopByGrade d={d} board={board} navigation={navigation} />
                  {st.top_subjects_by_a1?.length ? (
                    <Panel icon="star" title="Most A1s" sub="Subjects with the highest A1 rate">
                      <HBars rows={st.top_subjects_by_a1.slice(0, 6)} pctSign pm={20} label={(r: any) => r.subject} value={(r: any) => r.a1_rate}
                        sub={(r: any) => `${r.a1_count} of ${r.total_entries} · credit ${r.pass_rate}%`}
                        onRow={(r: any) => navigation.navigate('ExamSubject', { url: withQuery(`/results/${board}/subject/${encodeURIComponent(r.subject)}`, { year: d.selected_year }) })} />
                    </Panel>
                  ) : null}
                  {st.most_failed_subjects?.some((r: any) => r.below_credit_count) ? (
                    <Panel icon="close-circle" title="Most below credit" sub="Share of entries at D7–F9" tone="warn">
                      <HBars rows={st.most_failed_subjects.filter((r: any) => r.below_credit_count).slice(0, 6)} pctSign pm={101} label={(r: any) => r.subject} value={(r: any) => r.below_credit_rate}
                        sub={(r: any) => `${r.below_credit_count} of ${r.total_entries} · ${r.fail_count} F9`}
                        onRow={(r: any) => navigation.navigate('ExamSubject', { url: withQuery(`/results/${board}/subject/${encodeURIComponent(r.subject)}`, { year: d.selected_year }) })} />
                    </Panel>
                  ) : null}
                  {d.yoy_data?.waec_trends?.length > 1 && board === 'waec' ? (
                    <Panel icon="trending-up" title="Year on year" sub="Credit rate by sitting">
                      <LineChart labels={d.yoy_data.waec_trends.map((r: any) => String(r.year))} series={[{ name: 'Credit rate', values: d.yoy_data.waec_trends.map((r: any) => r.pass_rate) },
                        { name: 'A1 rate', values: d.yoy_data.waec_trends.map((r: any) => r.a1_rate ?? null), color: tfg('#10b981') }]} suffix="%" />
                    </Panel>
                  ) : null}
                </>
              ) : null}
              {view === 'students' ? (
                <>
                  <Search value={q} onChange={setQ} placeholder="Search name or admission number" />
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                    <View style={{ flex: 1 }}>
                      <Select value={d.student_sort} options={(d.waec_sorts || []).map((x: any) => ({ value: x[0], label: x[1] }))} onChange={(v) => p.go({ sort: v, order: '' })} style={{ marginBottom: 0 }} />
                    </View>
                    <Pressable onPress={() => setFilters(true)} accessibilityLabel="Filters" style={[s.inputWrap, { marginLeft: 8, paddingHorizontal: 14, backgroundColor: tbg(active.length ? C.soft : '#f8fafc') }]}>
                      <Icon name="options-outline" size={18} color={tfg(active.length ? C.brand : C.slate)} />
                      {active.length ? <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 6 }}>{active.length}</Text> : null}
                    </Pressable>
                  </View>
                  {active.length ? (
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 8 }}>
                      {active.map((a: any) => <Badge key={a} text={a} tint="indigo" />)}
                      <Pressable onPress={() => p.go({ subject: '', grade: '', min_a1: '', min_credits: '' })}><Text style={{ color: C.brand, fontWeight: '600', marginLeft: 6, paddingVertical: 3 }}>Clear</Text></Pressable>
                    </View>
                  ) : null}
                  {(d.students || []).map((x: any) => (
                    <Pressable key={x.id} onPress={() => (bulk.sel ? bulk.toggle(x.id) : navigation.navigate('ExamStudent', { url: `/results/${board}/student/${x.id}` }))}
                      accessibilityState={bulk.sel ? { checked: bulk.sel.has(x.id) } : undefined}
                      style={({ pressed }) => [s.card, { paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                        {bulk.lead(x.id)}
                        <Avatar name={x.name} size={42} />
                        <View style={{ flex: 1, marginLeft: 10 }}>
                          <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{x.name}</Text>
                          <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_id}</Text>
                        </View>
                        {x.bench?.meets ? <Badge text="5 credits ✓" tint="green" /> : x.bench?.near ? <Badge text="1 short" tint="amber" /> : null}
                      </View>
                      <StatStrip style={{ marginTop: 0, marginBottom: 10 }} items={[[x.credit_count ?? 0, 'credits', x.bench?.meets ? '#16a34a' : undefined], [x.distinction_count ?? 0, 'distinctions'], [x.avg_points ?? '–', 'avg points']]} />
                      <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
                        {(x.results || []).map((r: any) => <GradeChip key={r.subject} g={r.grade} label={r.code || r.subject} />)}
                      </View>
                    </Pressable>
                  ))}
                  {!d.students?.length ? <Blank icon="search" title="No students match" text="Change the search or filters." /> : null}
                  {bulk.bar(d.selected_year, d.students?.length || 0)}
                </>
              ) : null}
              {view === 'subjects' ? (
                <Panel icon="book" title="Credit rate by subject" sub="Tap a subject for its full analysis">
                  <HBars rows={[...(d.subject_stats || [])].sort((a: any, b: any) => b.pass_rate - a.pass_rate)} pctSign pm={60}
                    label={(r: any) => r.subject} value={(r: any) => r.pass_rate} sub={(r: any) => `${r.total_entries} sat · ${r.a1_count} A1`}
                    onRow={(r: any) => navigation.navigate('ExamSubject', { url: withQuery(`/results/${board}/subject/${encodeURIComponent(r.subject)}`, { year: d.selected_year }) })} />
                </Panel>
              ) : null}
              {view === 'subjects' && d.subjects_by_grade?.length ? (
                <Panel icon="grid" title="Grades in every subject" sub={d.prev_year ? `Change in credit rate since ${d.prev_year}` : 'Number of candidates at each grade'}>
                  <Table head={['Subject', 'Sat', ...(d.grades || []), 'Credit', ...(d.prev_year ? ['Change'] : [])]} first={150} col={48}
                    onRow={(i) => navigation.navigate('ExamSubject', { url: withQuery(`/results/${board}/subject/${encodeURIComponent(d.subjects_by_grade[i].subject)}`, { year: d.selected_year }) })}
                    rows={[...d.subjects_by_grade.map((r: any) => ({ key: r.subject, cells: [
                      <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{r.subject}</Text>, r.total,
                      ...(d.grades || []).map((g: string) => <Text style={{ color: tfg(r.grades?.[g] ? TONE_BG[gradeTone(g)][1] : C.faint), fontWeight: r.grades?.[g] ? '800' : '400' }}>{r.grades?.[g] || '·'}</Text>),
                      `${r.pass_rate}%`, ...(d.prev_year ? [r.delta == null ? '–' : <Delta v={r.delta} small suffix="%" />] : [])] })),
                      ...(d.subject_totals ? [{ key: 'all', cells: [<Text style={{ fontWeight: '800', color: C.ink }}>All subjects</Text>, d.subject_totals.total,
                        ...(d.grades || []).map((g: string) => <Text style={{ fontWeight: '800', color: C.ink }}>{d.subject_totals.grades?.[g] || 0}</Text>),
                        `${d.subject_totals.pass_rate}%`, ...(d.prev_year ? [''] : [])] }] : [])]} />
                </Panel>
              ) : null}
            </>
          )}
          <Sheet open={filters} title="Filter students" onClose={() => setFilters(false)}>
            <Select label="Subject" value={f.subject} blank="Any subject" options={(d.subjects || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => setF({ ...f, subject: v })} />
            {f.subject ? <Select label="Grade in that subject" value={f.grade} blank="Any grade" options={(d.grades || []).map((g: string) => ({ value: g, label: g }))} onChange={(v) => setF({ ...f, grade: v })} /> : null}
            <Select label="At least this many A1s" value={f.min_a1} blank="Any" options={[1, 2, 3, 4, 5, 6].map((n) => ({ value: n, label: String(n) }))} onChange={(v) => setF({ ...f, min_a1: v })} />
            <Select label="At least this many credits" value={f.min_credits} blank="Any" options={[5, 6, 7, 8, 9].map((n) => ({ value: n, label: String(n) }))} onChange={(v) => setF({ ...f, min_credits: v })} />
            <Button title="Show students" icon="checkmark" onPress={() => { setFilters(false); setView('students'); p.go({ ...f, grade: f.subject ? f.grade : '' }); }} />
          </Sheet>
          <ExportSheetSimple open={exp} onClose={() => setExp(false)} base={`/results/${board}`} year={d.selected_year} />
        </>
      );
    }}</PageView>
  );
}

/** One WAEC / NECO subject in one sitting. */
export function ExamSubjectScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const board = boardOf(p.url);
  const d = p.data;
  const [open, setOpen] = useState<string>('');
  return (
    <PageView p={p}>{() => {
      const x = d.data;
      return (
        <>
          <Head title={d.subject} sub={`${BOARD_NAME[board]} · ${d.selected_year || ''} sitting`} />
          <View style={{ flexDirection: 'row' }}>
            <Select label="Subject" value={d.subject} options={(d.subjects || []).map((n: string) => ({ value: n, label: n }))} style={{ flex: 1.4, marginRight: 8 }}
              onChange={(v) => p.goUrl(withQuery(`/results/${board}/subject/${encodeURIComponent(v)}`, { year: d.selected_year }))} />
            <Select label="Sitting" value={d.selected_year ?? ''} options={(d.years || []).map((y: any) => ({ value: y, label: String(y) }))} style={{ flex: 1 }} onChange={(v) => p.go({ year: v })} />
          </View>
          {!x || !x.total ? <Blank icon="book-outline" title="No results" text="Nobody sat this subject in this sitting." /> : (
            <>
              <Tiles hero items={[{ label: 'Credit rate', value: x.credit_rate, unit: '%', tone: x.credit_rate >= 70 ? 'good' : x.credit_rate >= 50 ? 'mid' : 'bad', sub: `${x.credit_count} of ${x.total}` },
                { label: 'Distinctions', value: x.distinction_rate, unit: '%', sub: `${x.distinction_count} students` },
                { label: 'Failed (F9)', value: x.fail_rate, unit: '%', tone: x.fail_count ? 'bad' : 'good', sub: `${x.fail_count} students` },
                { label: 'Average points', value: x.average_points, sub: `out of ${x.max_points}` }]} />
              <Panel icon="bar-chart" title="Grades">
                <Cols bars={(d.grades || []).map((g: string) => ({ label: g, value: x.counts?.[g] || 0, tone: gradeTone(g) }))} />
              </Panel>
              <Panel icon="people" title="Who got what" sub="Tap a grade to see the students">
                {(d.grades || []).filter((g: string) => (x.by_grade?.[g] || []).length).map((g: string) => (
                  <View key={g} style={{ borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                    <Pressable onPress={() => setOpen(open === g ? '' : g)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }}>
                      <GradeChip g={g} big />
                      <Text style={{ flex: 1, color: C.slate }}>{x.by_grade[g].length} student{x.by_grade[g].length === 1 ? '' : 's'}</Text>
                      <Icon name={open === g ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} />
                    </Pressable>
                    {open === g ? x.by_grade[g].map((st: any) => (
                      <Pressable key={st.student_id} onPress={() => navigation.navigate('ExamStudent', { url: `/results/${board}/student/${st.student_id}` })} style={{ paddingVertical: 8, paddingLeft: 12, flexDirection: 'row' }}>
                        <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{st.name}</Text>
                        <Text style={{ color: C.muted }}>{st.admission_no}</Text>
                      </Pressable>
                    )) : null}
                  </View>
                ))}
              </Panel>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** One student's WAEC / NECO record across sittings. */
export function ExamStudentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const board = boardOf(p.url);
  const name = BOARD_NAME[board];
  const d = p.data;
  const { notify, banner } = useNotice();
  const del = (year: string) => Alert.alert(`Delete ${name} ${year}?`, `All ${name} grades for this sitting will be removed.`, [
    { text: 'Cancel', style: 'cancel' },
    { text: 'Delete', style: 'destructive', onPress: async () => {
      const r = await act(`/results/${board}/student/${d.student.id}/delete/${year}`);
      if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
    } }]);
  const delOne = (x: any, year: string) => Alert.alert(`Delete ${x.subject}?`, `${d.student.name}'s ${name} ${year} ${x.subject} grade will be removed.`, [
    { text: 'Cancel', style: 'cancel' },
    { text: 'Delete', style: 'destructive', onPress: async () => {
      const r = await act(`/results/${board}/result/${x.id}/delete`);
      if (r.ok) { notify('success', r.message || `${x.subject} deleted.`); p.refresh(); } else notify('error', r.error);
    } }]);
  return (
    <PageView p={p}>{() => {
      const years = Object.keys(d.waec_summary || {}).sort().reverse();
      const pr = d.jamb_prediction; const risk = d.risk_assessment; const rec = d.recommendations || {};
      return (
        <>
          <Head title={d.student?.name} sub={`${d.student?.student_id || ''} · ${name} results`}
            right={<ActionMenu items={[
              { icon: 'add-circle-outline', label: `Enter ${name} results`, onPress: () => navigation.navigate('ExamEntry', { url: withQuery(`/results/${board}/add`, { student_id: d.student.id }) }) },
              { icon: 'person-outline', label: 'Student profile', onPress: () => navigation.navigate('Student', { url: `/students/${d.student.id}` }) },
              board === 'waec' && { icon: 'id-card-outline', label: 'Result slip (PDF / image)', onPress: () => navigation.navigate('WaecCert', { url: withQuery('/results/waec/certificate', { student_id: d.student.id, year: years[0] || '' }) }) },
              { icon: 'school-outline', label: 'JAMB record', onPress: () => navigation.push('JambStudent', { url: `/results/jamb/student/${d.student.id}` }) },
            ]} />} />
          {banner}
          {!years.length ? <Blank icon="ribbon-outline" title={`No ${name} results`} text="Nothing has been entered for this student yet." /> : null}
          {years.map((y) => {
            const sm = d.waec_summary[y]; const b = d.bench?.[y] || {};
            return (
              <Panel key={y} icon="ribbon" title={`${name} ${y}`} sub={`${sm.credit_count} credits · ${sm.distinction_count} distinctions · avg ${sm.average_points}`}
                right={<ActionMenu flat title={`${name} ${y}`} items={[
                  { icon: 'create-outline', label: 'Edit grades', onPress: () => navigation.navigate('ExamEntry', { url: withQuery(`/results/${board}/add`, { year: y, student_id: d.student.id }) }) },
                  { icon: 'trash-outline', label: 'Delete this sitting', danger: true, onPress: () => del(y) },
                ]} />}>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 4 }}>
                  {b.meets ? <Badge text="5 credits incl. English & Maths" tint="green" /> : b.near ? <Badge text="One credit short of 5 with Eng & Maths" tint="amber" /> : <Badge text={`${b.credits ?? sm.credit_count} credits`} tint="slate" />}
                </View>
                {(sm.results || []).map((r: any) => (
                  <View key={r.subject} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                    <Text style={{ flex: 1, color: C.ink }}>{r.subject}</Text>
                    <GradeChip g={r.grade} />
                    {r.id && canWrite(d) ? (
                      <Pressable onPress={() => delOne(r, y)} hitSlop={8} accessibilityLabel={`Delete ${r.subject} ${y}`} style={{ marginLeft: 10 }}>
                        <Icon name="trash-outline" size={18} color={C.faint} />
                      </Pressable>
                    ) : null}
                  </View>
                ))}
              </Panel>
            );
          })}
          {pr && pr.predicted_score ? (
            <Panel icon="sparkles" title="Predicted JAMB score" sub={pr.explanation}>
              <Text style={{ fontFamily: F.head, fontSize: 34, color: C.brand }}>{pr.predicted_score}<Text style={{ fontSize: 15, color: C.muted }}> / 400</Text></Text>
              <Text style={{ color: C.muted }}>Likely {pr.score_range?.[0]}–{pr.score_range?.[1]} · {LEVEL[pr.performance_level] || pr.performance_level}</Text>
            </Panel>
          ) : null}
          {rec.strengths?.length || rec.needs_improvement?.length ? (
            <Panel icon="bulb" title="Strengths and gaps">
              {(rec.strengths || []).map((r: any, i: number) => <Line key={'s' + i} icon="checkmark-circle" color={C.good} text={r.message} />)}
              {(rec.needs_improvement || []).map((r: any, i: number) => <Line key={'n' + i} icon="alert-circle" color={C.bad} text={r.message} />)}
            </Panel>
          ) : null}
          {risk && risk.risk_level ? (
            <Panel icon="pulse" title="Risk check" sub={`Level: ${risk.risk_level.toLowerCase()} · score ${risk.overall_risk_score}`}>
              {(risk.risk_factors || []).map((r: any, i: number) => <Line key={'f' + i} icon="warning" color={C.warn} text={typeof r === 'string' ? r : r.message || r.factor} />)}
              {(risk.recommendations || []).map((r: any, i: number) => <Line key={'r' + i} icon="arrow-forward-circle" color={C.brand} text={r} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

function Line({ icon, color, text }: { icon: any; color: string; text: string }) {
  return (
    <View style={{ flexDirection: 'row', paddingVertical: 5 }}>
      <Icon name={icon} size={17} color={tfg(color)} style={{ marginRight: 8, marginTop: 1 }} />
      <Text style={{ flex: 1, color: C.slate, lineHeight: 20 }}>{text}</Text>
    </View>
  );
}

/** JAMB dashboard. */
export function JambResultsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/jamb');
  const d = p.data;
  const [view, setView] = useState<'overview' | 'students' | 'subjects'>('overview');
  const [q, setQ] = useState(queryOf(p.url).search || '');
  const [range, setRange] = useState(false);
  const [lo, setLo] = useState(''); const [hi, setHi] = useState('');
  const [exp, setExp] = useState(false);
  const { notify, banner } = useNotice();
  const bulk = useBulkDelete('jamb', p, notify);
  useEffect(() => { if (d) { setLo(d.min_score ?? ''); setHi(d.max_score ?? ''); } }, [d]);
  useEffect(() => {
    if (!d) return;
    const t = setTimeout(() => afterTouch(() => { if ((d.search || '') !== q) p.go({ search: q }); }), 450);
    return () => clearTimeout(t);
  }, [q]); // eslint-disable-line
  return (
    <PageView p={p}>{() => {
      const st = d.school_stats || {};
      const dist = st.distribution || {};
      return (
        <>
          <Head title="JAMB results" sub={d.selected_year ? `${d.selected_year} sitting · ${d.students?.length || 0} candidates` : 'No results yet'}
            right={<ActionMenu items={[
              ...entryItems('jamb', d.selected_year, navigation, d, bulk, setView),
              { heading: 'More' },
              d.selected_year && { icon: 'download-outline', label: 'Export', onPress: () => setExp(true) },
            ]} />} />
          {banner}
          <BoardSwitch board="jamb" year={d.selected_year} navigation={navigation} />
          {d.years?.length ? <Select label="Sitting" value={d.selected_year ?? ''} options={yearOpts(d.years)} onChange={(v) => p.go({ year: v })} /> : null}
          {!d.selected_year || !st.mean_score && !d.students?.length ? (
            <Blank icon="school-outline" title="No JAMB results for this year" text="Enter each candidate's total and subject scores.">
              <Button title="Enter JAMB results" icon="add" onPress={() => navigation.navigate('ExamEntry', { url: withQuery('/results/jamb/add', { year: d.selected_year || '' }) })} style={{ marginTop: 12 }} />
            </Blank>
          ) : (
            <>
              <Seg value={view} onChange={setView} options={[{ value: 'overview', label: 'Overview' }, { value: 'students', label: 'Students', count: d.students?.length }, { value: 'subjects', label: 'Subjects', count: d.subject_performance?.length }]} />
              {view === 'overview' ? (
                <>
                  <Tiles hero items={[{ label: 'Average score', value: st.mean_score ?? '–', sub: `median ${st.median_score ?? '–'}`, tone: jambTone(st.mean_score || 0) },
                    { label: 'Highest', value: st.max_score ?? '–', sub: `lowest ${st.min_score ?? '–'}` },
                    { label: 'Scored 200+', value: st.above_200 ?? 0, sub: `250+: ${st.above_250 ?? 0}`, tone: 'good' },
                    { label: 'Scored 300+', value: st.above_300 ?? 0 }, st.std_deviation != null && { label: 'Spread (SD)', value: st.std_deviation, sub: 'lower = more even' }]} />
                  <AnalyticsCard navigation={navigation} year={d.selected_year} board="jamb" />
                  {d.correlation ? (
                    <Panel icon="link" title="WAEC and JAMB together" sub={d.correlation.error ? undefined : `${d.correlation.sample_size} students with both results`}>
                      {d.correlation.error ? <Text style={{ color: C.muted }}>{d.correlation.error}.</Text> : (
                        <>
                          <Tiles items={[{ label: 'Correlation (r)', value: d.correlation.correlation_coefficient, sub: `${String(d.correlation.predictive_power || '').toLowerCase()} predictive power` },
                            { label: 'Mean WAEC points', value: d.correlation.mean_waec_points, sub: 'lower is better' }, { label: 'Mean JAMB', value: d.correlation.mean_jamb_score }]} />
                          {d.correlation.interpretation ? <Text style={{ color: C.slate, lineHeight: 20 }}>{d.correlation.interpretation}</Text> : null}
                        </>
                      )}
                    </Panel>
                  ) : null}
                  <Panel icon="bar-chart" title="Score bands" sub="Candidates per band">
                    <Cols bars={Object.keys(dist).map((k) => ({ label: k.replace('-', '–'), value: dist[k], tone: jambTone(parseInt(k, 10) + 25) }))} />
                  </Panel>
                  {st.top_10?.length ? (
                    <Panel icon="trophy" title="Top scores">
                      {st.top_10.slice(0, 10).map((x: any, i: number) => (
                        <LeagueRow key={i} rank={i + 1} title={x.student_name} value={x.score / 4} pm={50} pill={String(x.score)} pillTone={jambTone(x.score)}
                          onPress={() => navigation.navigate('JambStudent', { url: `/results/jamb/student/${x.student_id}` })} />
                      ))}
                    </Panel>
                  ) : null}
                  {d.yoy_data?.jamb_trends?.length > 1 ? (
                    <Panel icon="trending-up" title="Year on year" sub="Average score by sitting">
                      <LineChart labels={d.yoy_data.jamb_trends.map((r: any) => String(r.year))} series={[{ values: d.yoy_data.jamb_trends.map((r: any) => r.mean_score) }]} />
                      <Text style={{ fontWeight: '700', color: C.ink, marginTop: 10 }}>Share at 200+</Text>
                      <LineChart labels={d.yoy_data.jamb_trends.map((r: any) => String(r.year))} series={[{ values: d.yoy_data.jamb_trends.map((r: any) => r.above_200_rate), color: tfg('#10b981') }]} suffix="%" height={100} />
                    </Panel>
                  ) : null}
                </>
              ) : null}
              {view === 'students' ? (
                <>
                  <Search value={q} onChange={setQ} placeholder="Search name or admission number" />
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                    <View style={{ flex: 1 }}>
                      <Select value={`${d.sort_by}:${d.sort_order}`} onChange={(v) => { const [a, b] = String(v).split(':'); p.go({ sort: a, order: b }); }} style={{ marginBottom: 0 }}
                        options={[{ value: 'score:desc', label: 'Highest score' }, { value: 'score:asc', label: 'Lowest score' }, { value: 'name:asc', label: 'Name A–Z' }, { value: 'name:desc', label: 'Name Z–A' }]} />
                    </View>
                    <Pressable onPress={() => setRange(true)} accessibilityLabel="Score range" style={[s.inputWrap, { marginLeft: 8, paddingHorizontal: 14, backgroundColor: tbg(d.min_score != null || d.max_score != null ? C.soft : '#f8fafc') }]}>
                      <Icon name="options-outline" size={18} color={C.slate} />
                    </Pressable>
                  </View>
                  {d.min_score != null || d.max_score != null ? (
                    <View style={{ flexDirection: 'row', marginBottom: 8 }}>
                      <Badge text={`Score ${d.min_score ?? 0}–${d.max_score ?? 400}`} tint="indigo" />
                      <Pressable onPress={() => p.go({ min_score: '', max_score: '' })}><Text style={{ color: C.brand, fontWeight: '600', marginLeft: 6, paddingVertical: 3 }}>Clear</Text></Pressable>
                    </View>
                  ) : null}
                  {(d.students || []).map((x: any) => (
                    <Pressable key={x.id} onPress={() => (bulk.sel ? bulk.toggle(x.id) : navigation.navigate('JambStudent', { url: `/results/jamb/student/${x.id}` }))}
                      accessibilityState={bulk.sel ? { checked: bulk.sel.has(x.id) } : undefined}
                      style={({ pressed }) => [s.card, { paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        {bulk.lead(x.id)}
                        <Text style={{ width: 28, fontWeight: '800', color: tfg(x.rank <= 3 ? '#f59e0b' : C.faint) }}>{x.rank}</Text>
                        <View style={{ flex: 1 }}>
                          <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{x.name}</Text>
                          <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_id} · {LEVEL[x.performance_level] || x.performance_level}</Text>
                        </View>
                        <Text style={{ fontFamily: F.head, fontSize: 22, color: tfg(TONE_BG[jambTone(x.total_score)][1]) }}>{x.total_score}</Text>
                      </View>
                      <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8 }}>
                        {(x.subjects || []).map((sb: any) => (
                          <View key={sb.name} style={{ flexDirection: 'row', backgroundColor: tbg(TONE_BG[jambTone(sb.score, 100)][0]), borderRadius: 8, paddingHorizontal: 7, paddingVertical: 3, marginRight: 6, marginBottom: 6 }}>
                            <Text style={{ fontSize: 12, color: tfg(TONE_BG[jambTone(sb.score, 100)][1]), marginRight: 5 }}>{sb.code || sb.name}</Text>
                            <Text style={{ fontSize: 12.5, fontWeight: '800', color: tfg(TONE_BG[jambTone(sb.score, 100)][1]) }}>{sb.score ?? '–'}</Text>
                          </View>
                        ))}
                      </View>
                    </Pressable>
                  ))}
                  {!d.students?.length ? <Blank icon="search" title="No students match" text="Change the search or score range." /> : null}
                  {bulk.bar(d.selected_year, d.students?.length || 0)}
                </>
              ) : null}
              {view === 'subjects' ? (
                <Panel icon="book" title="Average by subject" sub="Out of 100">
                  {(d.subject_performance || []).map((r: any, i: number) => (
                    <View key={r.subject} style={{ paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                      <HBars rows={[r]} max={100} pm={50} label={(x: any) => x.subject} value={(x: any) => x.avg_score} sub={(x: any) => `${x.count} sat`} />
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>70+: {r.above_70_pct}% · 50+: {r.above_50_pct}% · range {r.min_score}–{r.max_score}</Text>
                    </View>
                  ))}
                </Panel>
              ) : null}
            </>
          )}
          <Sheet open={range} title="Score range" onClose={() => setRange(false)}>
            <View style={{ flexDirection: 'row' }}>
              <View style={{ flex: 1, marginRight: 8 }}><Text style={s.label}>From</Text>
                <TextInput value={String(lo ?? '')} onChangeText={setLo} keyboardType="number-pad" placeholder="0" placeholderTextColor={C.faint} style={[s.inputWrap, { color: C.ink, fontSize: 16 }]} /></View>
              <View style={{ flex: 1 }}><Text style={s.label}>To</Text>
                <TextInput value={String(hi ?? '')} onChangeText={setHi} keyboardType="number-pad" placeholder="400" placeholderTextColor={C.faint} style={[s.inputWrap, { color: C.ink, fontSize: 16 }]} /></View>
            </View>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginVertical: 12 }}>
              {[[200, ''], [250, ''], [300, ''], ['', 199]].map(([a, b]) => (
                <Pressable key={`${a}-${b}`} onPress={() => { setLo(String(a)); setHi(String(b)); }} style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: C.soft, marginRight: 8, marginBottom: 8 }}>
                  <Text style={{ color: C.brand, fontWeight: '600' }}>{a !== '' ? `${a}+` : `Below ${Number(b) + 1}`}</Text>
                </Pressable>
              ))}
            </View>
            <Button title="Show students" icon="checkmark" onPress={() => { setRange(false); setView('students'); p.go({ min_score: lo, max_score: hi }); }} />
          </Sheet>
          <ExportSheetSimple open={exp} onClose={() => setExp(false)} base="/results/jamb" year={d.selected_year} cols={d.jamb_export_cols} />
        </>
      );
    }}</PageView>
  );
}

/** One student's JAMB record (with their WAEC alongside). */
export function JambStudentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const del = (year: any) => Alert.alert(`Delete JAMB ${year}?`, 'This sitting\'s scores will be removed.', [
    { text: 'Cancel', style: 'cancel' },
    { text: 'Delete', style: 'destructive', onPress: async () => {
      const r = await act(`/results/jamb/student/${d.student.id}/delete/${year}`);
      if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
    } }]);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={d.student?.name} sub={`${d.student?.student_id || ''} · JAMB results`}
          right={<ActionMenu items={[
            { icon: 'add-circle-outline', label: 'Enter JAMB results', onPress: () => navigation.navigate('ExamEntry', { url: withQuery('/results/jamb/add', { student_id: d.student.id }) }) },
            { icon: 'ribbon-outline', label: 'WAEC record', onPress: () => navigation.push('ExamStudent', { url: `/results/waec/student/${d.student.id}` }) },
            { icon: 'person-outline', label: 'Student profile', onPress: () => navigation.navigate('Student', { url: `/students/${d.student.id}` }) },
          ]} />} />
        {banner}
        {!(d.jamb_summary || []).length ? <Blank icon="school-outline" title="No JAMB results" text="Nothing has been entered for this student yet." /> : null}
        {(d.jamb_summary || []).map((j: any) => (
          <Panel key={j.exam_year} icon="school" title={`JAMB ${j.exam_year}`} sub={`${LEVEL[j.performance_level] || j.performance_level} · ${j.average_per_subject} per subject`}
            right={<ActionMenu flat title={`JAMB ${j.exam_year}`} items={[
              { icon: 'create-outline', label: 'Edit scores', onPress: () => navigation.navigate('ExamEntry', { url: withQuery('/results/jamb/add', { year: j.exam_year, student_id: d.student.id }) }) },
              { icon: 'trash-outline', label: 'Delete this sitting', danger: true, onPress: () => del(j.exam_year) },
            ]} />}>
            <Text style={{ fontFamily: F.head, fontSize: 36, color: tfg(TONE_BG[jambTone(j.total_score)][1]) }}>{j.total_score}<Text style={{ fontSize: 15, color: C.muted }}> / 400</Text></Text>
            <HBars rows={j.subjects || []} max={100} pm={50} label={(x: any) => x.subject} value={(x: any) => x.score} />
          </Panel>
        ))}
        {Object.keys(d.waec_summary || {}).length ? (
          <Panel icon="ribbon" title="WAEC alongside" sub="Latest sitting">
            {(() => {
              const y = Object.keys(d.waec_summary).sort().pop() as string; const sm = d.waec_summary[y];
              return (
                <>
                  <Text style={{ color: C.muted, marginBottom: 8 }}>{y} · {sm.credit_count} credits · {sm.distinction_count} distinctions</Text>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>{(sm.results || []).map((r: any) => <GradeChip key={r.subject} g={r.grade} label={r.subject} />)}</View>
                </>
              );
            })()}
          </Panel>
        ) : null}
      </>
    )}</PageView>
  );
}

/** Enter or correct results: choose a sitting and a student, then the grades
 *  (WAEC / NECO) or scores (JAMB). Saved one student at a time. */
export function ExamEntryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/results/waec/add');
  const board = boardOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const [only, setOnly] = useState<'todo' | 'all'>('all');
  const [cur, setCur] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const jamb = board === 'jamb';
  useEffect(() => {
    if (!d) return;
    const pre = d.preselect && (d.students || []).find((x: any) => String(x.id) === String(d.preselect));
    if (pre && !cur) open(pre);
  }, [d]); // eslint-disable-line
  // A result read from a paste or a scan arrives as a pre-fill for review.
  const [pf, setPf] = useState<any>(route.params?.prefill || null);
  const open = (x: any) => {
    let subjects = (x.subjects || []).map((sb: any) => ({ ...sb }));
    let total = x.total || '';
    if (pf && (!pf.student_id || String(pf.student_id) === String(x.id))) {
      subjects = (pf.subjects || []).map((sb: any) => ({ name: sb.name || '', value: sb.value ?? '' }));
      if (jamb) while (subjects.length < 4) subjects.push({ name: '', value: '' });
      if (pf.total != null) total = String(pf.total);
      setPf(null);
      notify('info', 'Read from the result — check every line, then save.');
    }
    setCur({ ...x, subjects, total });
  };
  const shown = useMemo(() => (d?.students || []).filter((x: any) => (only === 'all' || !x.entered)
    && (!q.trim() || (x.name + ' ' + x.student_id).toLowerCase().includes(q.trim().toLowerCase()))), [d, q, only]);
  const done = (d?.students || []).filter((x: any) => x.entered).length;
  const setSub = (i: number, patch: any) => setCur((c: any) => ({ ...c, subjects: c.subjects.map((sb: any, j: number) => (j === i ? { ...sb, ...patch } : sb)) }));
  const jambSum = cur && jamb ? cur.subjects.reduce((a: number, sb: any) => a + (Number(sb.value) || 0), 0) : 0;
  const typed = cur && jamb ? cur.subjects.some((sb: any) => String(sb.value).trim() !== '') : false;
  const save = async () => {
    const sid = cur.id;
    const f: Record<string, any> = { bulk: 1, exam_year: d.year, sids: [sid] };
    if (jamb) {
      const bad = cur.subjects.some((sb: any) => String(sb.value).trim() !== '' && (!sb.name || !(Number(sb.value) >= 0 && Number(sb.value) <= 100)));
      if (bad) return notify('error', 'Each score needs a subject and must be 0–100.');
      if (!typed && !(Number(cur.total) >= 0 && Number(cur.total) <= 400 && String(cur.total).trim())) return notify('error', 'Enter the subject scores or the total (0–400).');
      cur.subjects.forEach((sb: any, i: number) => { f[`subject${i + 1}_${sid}`] = sb.name; f[`subject${i + 1}_score_${sid}`] = sb.value; });
      f[`total_${sid}`] = typed ? jambSum : cur.total;
    } else {
      const names = cur.subjects.filter((sb: any) => sb.name && sb.value).map((sb: any) => sb.name);
      if (new Set(names).size !== names.length) return notify('error', 'A subject is listed twice.');
      f[`subj_${sid}`] = cur.subjects.map((sb: any) => sb.name || '');
      f[`grade_${sid}`] = cur.subjects.map((sb: any) => (sb.name ? sb.value || '' : ''));
    }
    setBusy(true);
    const r = await act(d.save_url, f);
    setBusy(false);
    if (!r.ok || (r.problems || []).length) return notify('error', r.error || r.message || 'Not saved. Check the entries.');
    notify('success', r.message || 'Saved.');
    setCur(null); p.refresh();
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={`Enter ${d.board || BOARD_NAME[board]} results`} sub={`${done} of ${d.students?.length || 0} students entered`} />
        {banner}
        {!cur ? (
          <>
            <Seg value={board} onChange={(b: Board) => { if (b !== board) p.goUrl(withQuery(`/results/${b}/add`, { year: d.year })); }}
              options={(['waec', 'neco', 'jamb'] as Board[]).map((b) => ({ value: b, label: BOARD_NAME[b] }))} />
            <Select label="Sitting (exam year)" value={d.year} options={(d.sessions || []).map((x: any) => ({ value: x.year, label: `${x.label} session · ${x.year} exam` }))} onChange={(v) => p.go({ year: v })} />
            <Search value={q} onChange={setQ} placeholder="Find a student" />
            <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All', count: d.students?.length }, { value: 'todo', label: 'Not entered', count: (d.students?.length || 0) - done }]} />
            {shown.map((x: any) => (
              <Pressable key={x.id} onPress={() => open(x)} style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                <Avatar name={x.name} size={42} />
                <View style={{ flex: 1, marginLeft: 10 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{x.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_id}{x.stream ? ` · ${x.stream}` : ''}{jamb && x.total ? ` · ${x.total}` : ''}</Text>
                </View>
                {x.entered ? <Badge text="Entered" tint="green" /> : <Badge text="To do" tint="slate" />}
                <Icon name="chevron-forward" size={18} color={C.faint} style={{ marginLeft: 6 }} />
              </Pressable>
            ))}
            {!shown.length ? <Blank icon="people-outline" title="No students here" text={only === 'todo' ? 'Everyone has results for this sitting.' : 'No final-year students found.'} /> : null}
          </>
        ) : (
          <>
            <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
              <Avatar name={cur.name} size={40} />
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={{ fontWeight: '700', color: C.ink, fontSize: 16 }}>{cur.name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{cur.student_id} · {d.year} {d.board}</Text>
              </View>
              <Button title="Change" kind="ghost" onPress={() => setCur(null)} />
            </View>
            {!cur.has_profile_subjects && !cur.entered ? <Banner tone="info" text="Subjects are pre-filled from the class stream. Change any that this student did not sit." /> : null}
            {cur.subjects.map((sb: any, i: number) => (
              <View key={i} style={[s.card, { paddingBottom: jamb ? 12 : 6 }]}>
                <Select label={`Subject ${i + 1}`} value={sb.name} blank="— none —" options={(d.subjects || []).map((n: string) => ({ value: n, label: n,
                  sub: n !== sb.name && cur.subjects.some((o: any) => o.name === n) ? 'Already listed' : d.offered && !d.offered.includes(n) ? 'Not usually offered' : undefined }))}
                  onChange={(v) => setSub(i, { name: v, value: v ? sb.value : '' })} style={{ marginBottom: 8 }} />
                {jamb ? (
                  <TextInput value={String(sb.value ?? '')} onChangeText={(v) => setSub(i, { value: v.replace(/\D/g, '') })} keyboardType="number-pad" placeholder="Score out of 100"
                    placeholderTextColor={C.faint} accessibilityLabel={`${sb.name || 'Subject ' + (i + 1)} score`}
                    style={[s.inputWrap, { color: C.ink, fontSize: 16, borderColor: tbd(sb.value !== '' && Number(sb.value) > 100 ? C.bad : C.line) }]} />
                ) : sb.name ? (
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
                    {(d.grades || []).map((g: string) => {
                      const on = sb.value === g; const [bg, fg] = TONE_BG[gradeTone(g)];
                      return (
                        <Pressable key={g} onPress={() => setSub(i, { value: on ? '' : g })} accessibilityLabel={`${sb.name} ${g}`} accessibilityState={{ selected: on }}
                          style={{ width: 44, height: 38, borderRadius: 10, alignItems: 'center', justifyContent: 'center', marginRight: 6, marginBottom: 6, borderWidth: 1.5,
                            backgroundColor: tbg(on ? fg : bg), borderColor: tbd(on ? fg : 'transparent') }}>
                          <Text style={{ fontWeight: '800', color: tfg(on ? '#fff' : fg) }}>{g}</Text>
                        </Pressable>
                      );
                    })}
                  </View>
                ) : null}
              </View>
            ))}
            {!jamb ? (
              <Button title="Add another subject" icon="add" kind="ghost" onPress={() => setCur((c: any) => ({ ...c, subjects: [...c.subjects, { name: '', value: '' }] }))} style={{ marginBottom: 12 }} />
            ) : (
              <View style={s.card}>
                <Text style={s.label}>Total (out of 400)</Text>
                {typed ? <Text style={{ fontFamily: F.head, fontSize: 28, color: tfg(jambSum > 400 ? C.bad : C.ink) }}>{jambSum}</Text> : (
                  <TextInput value={String(cur.total ?? '')} onChangeText={(v) => setCur({ ...cur, total: v.replace(/\D/g, '') })} keyboardType="number-pad" placeholder="Only if you don't have the subject scores"
                    placeholderTextColor={C.faint} style={[s.inputWrap, { color: C.ink, fontSize: 16 }]} />
                )}
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>{typed ? 'Worked out from the subject scores.' : 'Type the subject scores above, or just the total here.'}</Text>
              </View>
            )}
            <SaveBar text={jamb ? (typed ? `Total ${jambSum}` : 'JAMB scores') : `${cur.subjects.filter((sb: any) => sb.name && sb.value).length} grades`} sub="Saved for this student only">
              <Button title="Save" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
            </SaveBar>
          </>
        )}
      </>
    )}</PageView>
  );
}
