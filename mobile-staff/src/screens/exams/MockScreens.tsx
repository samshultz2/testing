import React, { useMemo, useState } from 'react';
import { Alert, Pressable, ScrollView, View } from 'react-native';
import { act, canWrite, download, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Blank, Head, PageView, Search, Seg, Select, Tiles, KeyHero } from '../../kit';
import { Avatar, Button, C, F, Icon, s, Text } from '../../ui';
import { CompareRows, Cols, Delta, GRADE_COL, HBars, Insights, LeagueRow, LineChart, n1, Panel, StackBar, Table } from '../results/charts';
import { GradeChip } from './ExternalScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Mock JAMB and Mock WAEC (staff side): the mocks this session, each mock's
 * results and analysis, the deep report (subjects, arms, teachers, students),
 * trends across mocks, how well mocks predicted the real exam, and each
 * student's progress. */

const pct = (v: any) => (v == null ? '–' : `${n1(v)}%`);
const TONE: Record<string, string> = { blue: 'n', teal: 'n', green: 'good', amber: 'mid', red: 'bad', rose: 'bad' };
const BAND: Record<string, any> = { strong: 'green', good: 'green', fair: 'amber', weak: 'rose', critical: 'rose' };
const DIR: Record<string, string> = { up: '▲', down: '▼', flat: '•' };
const kindOf = (url: string) => (url.startsWith('/mock-waec') ? 'waec' : 'jamb');
const gradeParts = (dist: Record<string, number> = {}) => Object.keys(GRADE_COL).map((g) => ({ label: g, value: dist[g] || 0, color: tfg(GRADE_COL[g]) }));
const recItems = (rec: any) => [...(rec?.management || []), ...(rec?.teachers || []), ...(rec?.students || [])];

function Row({ left, sub, right, onPress, lead }: { left: string; sub?: string; right?: React.ReactNode; onPress?: () => void; lead?: React.ReactNode }) {
  return (
    <Pressable disabled={!onPress} onPress={onPress} style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      {lead ? <View style={{ marginRight: 10 }}>{lead}</View> : null}
      <View style={{ flex: 1 }}>
        <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{left}</Text>
        {sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={3}>{sub}</Text> : null}
      </View>
      {typeof right === 'string' || typeof right === 'number' ? <Text style={{ fontWeight: '800', color: C.ink, marginLeft: 8 }}>{right}</Text> : right}
      {onPress ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 4 }} /> : null}
    </Pressable>
  );
}

function KindSwitch({ kind, navigation }: { kind: 'jamb' | 'waec'; navigation: any }) {
  return (
    <Seg value={kind} onChange={(v) => v !== kind && navigation.replace('MockHub', { url: v === 'jamb' ? '/mock-jamb/' : '/mock-waec/' })}
      options={[{ value: 'jamb', label: 'Mock JAMB' }, { value: 'waec', label: 'Mock WAEC' }]} />
  );
}

/** Mocks this session (JAMB or WAEC), with the cohort's progress across them. */
export function MockHubScreen({ navigation, route }: any) {
  const url = route.params?.url || '/mock-jamb/';
  const kind = kindOf(url);
  const p = useSite(url);
  const d = p.data;
  const base = kind === 'jamb' ? '/mock-jamb' : '/mock-waec';
  return (
    <PageView p={p}>{() => {
      const exams = d.exams || [];
      const cmp = d.comparison || [];
      return (
        <>
          <Head title={kind === 'jamb' ? 'Mock JAMB' : 'Mock WAEC'} sub="Practice exams before the real thing"
            right={<ActionMenu items={[
              canWrite(d, `mock_${kind}_exam_create`) && { icon: 'add-circle-outline', label: `New ${kind === 'jamb' ? 'Mock JAMB' : 'Mock WAEC'}`, onPress: () => navigation.navigate('MockExamForm', { url: `${base}/exam/create` }) },
              { icon: 'trending-up-outline', label: 'Trends across mocks', onPress: () => navigation.navigate('MockTrends', { url: withQuery(`${base}/trends`, { session_id: d.selected_session_id }) }) },
              kind === 'jamb' && { icon: 'analytics-outline', label: 'Compare mocks', onPress: () => navigation.navigate('MockJambAnalytics', { url: withQuery('/mock-jamb/analytics', { session_id: d.selected_session_id }) }) },
              kind === 'jamb' && { icon: 'checkmark-done-outline', label: 'Mock vs real JAMB', onPress: () => navigation.navigate('MockValidation', { url: '/mock-jamb/validation' }) },
              kind === 'jamb' && { icon: 'book-outline', label: 'Study area', onPress: () => navigation.navigate('StudyAdmin', { url: '/mock-jamb/study' }) },
              kind === 'jamb' && { icon: 'school-outline', label: 'Topic mastery', onPress: () => navigation.navigate('MockMastery', { url: '/mock-jamb/mastery' }) },
              kind === 'jamb' && { icon: 'library-outline', label: 'Question bank', onPress: () => navigation.navigate('MockBank', { url: '/mock-jamb/bank' }) },
              kind === 'jamb' && { icon: 'book-outline', label: 'Recommended novels', onPress: () => navigation.navigate('MockNovels', { url: '/mock-jamb/novels' }) },
              { icon: 'sparkles-outline', label: 'Predictions', onPress: () => navigation.navigate('ExamPredictions', { url: '/results/predictions' }) },
            ]} />} />
          <KindSwitch kind={kind} navigation={navigation} />
          {(d.sessions || []).length > 1 ? <Select label="Session" value={d.selected_session_id} options={d.sessions.map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} /> : null}
          {kind === 'jamb' ? (
            <KeyHero kicker="Average mock score" value={n1(d.stats?.avg_score)} sub="out of 400"
              ring={((d.stats?.avg_score || 0) / 400) * 100} ringLabel="of 400"
              chips={[[d.stats?.count ?? exams.length, 'mocks'], d.stats?.remaining ? [d.stats.remaining, 'more planned'] : null, [d.stats?.total_results ?? 0, 'results']]} />
          ) : (
            <KeyHero kicker={cmp.length ? 'Latest mock: average credits' : 'Mocks'} value={cmp.length ? n1(cmp[cmp.length - 1].avg_credits) : exams.length}
              sub={cmp.length ? 'per student' : undefined}
              ring={cmp.length ? cmp[cmp.length - 1].with_5_credits_pct : null} ringLabel="5+ credits"
              chips={[[exams.length, exams.length === 1 ? 'mock' : 'mocks']]} />
          )}
          {cmp.length > 1 ? (
            <Panel icon="trending-up" title="Across the mocks" sub={kind === 'jamb' ? 'Average score' : 'Average credits per student'}>
              <LineChart labels={cmp.map((c: any, i: number) => `M${c.exam_number ?? i + 1}`)} series={[{ values: cmp.map((c: any) => (kind === 'jamb' ? c.average : c.avg_credits)) }]} />
              {kind === 'waec' ? (
                <View style={{ marginTop: 10 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>With 5+ credits</Text>
                  <LineChart labels={cmp.map((c: any, i: number) => `M${c.exam_number ?? i + 1}`)} series={[{ values: cmp.map((c: any) => c.with_5_credits_pct), color: tfg('#10b981') }]} suffix="%" height={100} />
                </View>
              ) : null}
            </Panel>
          ) : null}
          {exams.map((e: any) => {
            const c = kind === 'waec' ? cmp.find((x: any) => x.exam?.id === e.id) : null;
            return (
              <Pressable key={e.id} onPress={() => navigation.navigate(kind === 'jamb' ? 'MockJambExam' : 'MockWaecExam', { url: e.view_url || `${base}/exam/${e.id}` })}
                style={({ pressed }) => [s.card, pressed && { opacity: 0.7 }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                    <Text style={{ fontFamily: F.head, color: C.brand, fontSize: 16 }}>M{e.exam_number}</Text>
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink, fontSize: 16 }}>{e.display_name}</Text>
                    <Text style={{ color: C.muted, fontSize: 13 }}>{e.exam_date}{e.session_name ? ` · ${e.session_name}` : ''}</Text>
                  </View>
                  {e.is_completed ? <Badge text="Done" tint="green" /> : <Badge text="Open" tint="amber" />}
                </View>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8, gap: 14 }}>
                  {kind === 'jamb' ? (
                    <>
                      <Text style={{ color: C.slate, fontSize: 13 }}>{e.student_count} students</Text>
                      <Text style={{ color: C.slate, fontSize: 13 }}>Average <Text style={{ fontWeight: '800' }}>{n1(e.average_score)}</Text></Text>
                      <Text style={{ color: C.slate, fontSize: 13 }}>200+ <Text style={{ fontWeight: '800' }}>{e.above_200}</Text></Text>
                    </>
                  ) : c ? (
                    <>
                      <Text style={{ color: C.slate, fontSize: 13 }}>{c.student_count} students</Text>
                      <Text style={{ color: C.slate, fontSize: 13 }}>Avg credits <Text style={{ fontWeight: '800' }}>{n1(c.avg_credits)}</Text></Text>
                      <Text style={{ color: C.slate, fontSize: 13 }}>5+ credits <Text style={{ fontWeight: '800' }}>{pct(c.with_5_credits_pct)}</Text></Text>
                    </>
                  ) : null}
                </View>
              </Pressable>
            );
          })}
          {!exams.length ? (
            <Blank icon="flask-outline" title="No mocks this session" text="Create a mock, then enter or collect results.">
              {canWrite(d, `mock_${kind}_exam_create`) ? <Button title="New mock" icon="add" onPress={() => navigation.navigate('MockExamForm', { url: `${base}/exam/create` })} /> : null}
            </Blank>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** One Mock JAMB: ranking, score bands, subjects, filters and exports. */
export function MockJambExamScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [view, setView] = useState('students');
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      const st = d.statistics?.statistics || {}; const e = d.exam || {}; const u = d.urls || {};
      const rows = (d.results || []).filter((r: any) => !q.trim() || `${r.student?.full_name} ${r.student?.student_id}`.toLowerCase().includes(q.trim().toLowerCase()));
      const f = d.filters || {};
      return (
        <>
          <Head title={e.display_name} sub={`${e.exam_date} · ${d.statistics?.student_count || 0} candidates`}
            right={<ActionMenu items={[
              canWrite(d, 'mock_jamb_results_create') && { icon: 'create-outline', label: 'Enter or correct scores', onPress: () => navigation.navigate('MockJambEntry', { url: u.bulk }) },
              canWrite(d, 'mock_jamb_exam_edit') && { icon: 'settings-outline', label: 'Edit or delete this mock', onPress: () => navigation.navigate('MockExamForm', { url: u.edit }) },
              { icon: 'analytics-outline', label: 'Deep analysis', onPress: () => navigation.navigate('MockDeep', { url: u.deep }) },
              { icon: 'help-circle-outline', label: 'Question analysis', onPress: () => navigation.navigate('MockItems', { url: u.items }) },
              { icon: 'pie-chart-outline', label: 'Grade breakdown by branch', onPress: () => navigation.navigate('GradeBreakdown', { url: withQuery('/results/subject-branch-breakdown', { exam: 'mock_jamb', mock: `${e.session_id || ''}_${e.exam_number || ''}` }) }) },
              { heading: 'Download' },
              { icon: 'grid-outline', label: 'Results (Excel)', onPress: () => download(u.export, 'Mock JAMB results') },
              { icon: 'document-outline', label: 'All result slips (PDF)', onPress: () => navigation.navigate('PdfOptions', { url: `/mock-jamb/exam/${e.id}/results/print` }) },
            ]} />} />
          <Tiles hero items={[{ label: 'Average', value: n1(st.average), sub: `median ${n1(st.median)}`, tone: st.average >= 200 ? 'good' : 'mid' },
            { label: 'Highest', value: st.max ?? '–', tone: 'good' }, { label: '200 or more', value: st.above_200 ?? 0 }, { label: '250 or more', value: st.above_250 ?? 0 }]} />
          <Seg value={view} onChange={setView} options={[{ value: 'students', label: 'Ranking', count: d.results?.length }, { value: 'subjects', label: 'Subjects', count: d.statistics?.subject_analysis?.length }, { value: 'bands', label: 'Bands' }]} />
          {view === 'students' ? (
            <>
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Select style={{ flex: 1 }} label="Min score" value={f.min_score} blank="Any" options={[150, 180, 200, 250, 300].map((v) => ({ value: v, label: `${v}+` }))} onChange={(v) => p.go({ min_score: v })} />
                <Select style={{ flex: 1 }} label="Sort by" value={`${f.sort}:${f.order}`} options={[{ value: 'score:desc', label: 'Highest first' }, { value: 'score:asc', label: 'Lowest first' }, { value: 'name:asc', label: 'Name' }]}
                  onChange={(v) => { const [s1, o] = String(v).split(':'); p.go({ sort: s1, order: o }); }} />
              </View>
              {rows.map((r: any) => (
                <Pressable key={r.student?.id} onPress={() => navigation.navigate('MockJambStudent', { url: r.student.progress_url })} style={({ pressed }) => [s.card, { paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ width: 28, fontWeight: '800', color: tfg(r.rank <= 3 ? '#f59e0b' : C.faint) }}>{r.rank}</Text>
                    <View style={{ flex: 1 }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{r.student?.full_name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.student?.student_id} · {r.performance_level}</Text>
                    </View>
                    <Text style={{ fontFamily: F.head, fontSize: 22, color: tfg(r.total_score >= 250 ? C.good : r.total_score >= 200 ? C.brand : C.bad) }}>{r.total_score}</Text>
                    <ActionMenu flat title={`${r.student?.full_name}: actions`} items={[
                      canWrite(d, 'mock_jamb_results_edit') && { icon: 'create-outline', label: 'Correct scores', onPress: () => navigation.navigate('MockJambEntry', { url: u.bulk, student: r.student.id }) },
                      { icon: 'document-outline', label: 'Result slip (PDF)', onPress: () => navigation.navigate('PdfOptions', { url: r.slip_url }) },
                      canWrite(d, 'mock_jamb_results_delete') && { icon: 'trash-outline', label: 'Delete result', danger: true, onPress: () => Alert.alert('Delete this result?', `${r.student?.full_name}'s score for this mock will be deleted.`, [{ text: 'Cancel', style: 'cancel' },
                        { text: 'Delete', style: 'destructive', onPress: async () => { const x = await act(r.delete_url); if (x.ok) p.refresh(); else Alert.alert('Not deleted', x.error); } }]) },
                    ]} />
                  </View>
                  <View style={{ flexDirection: 'row', marginTop: 8, gap: 6 }}>
                    {(r.subjects || []).map((x: any) => (
                      <View key={x.code || x.name} style={{ flex: 1, backgroundColor: tbg('#f8fafc'), borderRadius: 8, paddingVertical: 5, alignItems: 'center' }}>
                        <Text style={{ fontSize: 11, color: C.muted }} numberOfLines={1}>{x.code || x.name}</Text>
                        <Text style={{ fontWeight: '800', color: tfg((x.score || 0) >= 50 ? C.ink : C.bad) }}>{x.score ?? '–'}</Text>
                      </View>
                    ))}
                  </View>
                </Pressable>
              ))}
              {!rows.length ? <Blank icon="document-outline" title="No results" text="No results match, or none have been entered for this mock." /> : null}
            </>
          ) : null}
          {view === 'subjects' ? (
            <Panel icon="book" title="Subjects" sub="Average out of 100 · tap for the students">
              <HBars rows={d.statistics?.subject_analysis || []} pm={50} label={(r: any) => r.subject} value={(r: any) => r.average}
                sub={(r: any) => `${r.count} sat · ${r.above_50} at 50+ · ${r.above_70} at 70+`}
                onRow={(r: any) => navigation.navigate('ExamSubject', { url: `/mock-jamb/exam/${e.id}/subject/${encodeURIComponent(r.subject)}` })} />
            </Panel>
          ) : null}
          {view === 'bands' ? (
            <Panel icon="bar-chart" title="Score bands" sub="Candidates in each band">
              <Cols bars={Object.entries(d.statistics?.distribution || {}).map(([k, v]: any) => ({ label: k.replace('-', '–'), value: v, tone: parseInt(k, 10) >= 250 ? 'good' : parseInt(k, 10) >= 200 ? 'mid' : 'bad' }))} />
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** Mock JAMB: all mocks in a session side by side. */
export function MockJambAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/analytics');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const cmp = d.comparison || [];
      return (
        <>
          <Head title="Compare mocks" sub="Mock JAMB this session" />
          {cmp.length ? (
            <Panel icon="trending-up" title="Average score" sub="Each mock">
              <LineChart labels={cmp.map((c: any) => c.exam?.display_name?.replace(' Mock JAMB', '') || '')} series={[{ name: 'Average', values: cmp.map((c: any) => c.average) },
                { name: 'Highest', values: cmp.map((c: any) => c.max), color: tfg('#10b981') }, { name: 'Lowest', values: cmp.map((c: any) => c.min), color: tfg('#ef4444') }]} />
            </Panel>
          ) : <Blank icon="analytics-outline" title="No mock results yet" text="Enter Mock JAMB results to compare mocks." />}
          {cmp.length ? (
            <Panel icon="stats-chart" title="Share at 250+">
              <HBars rows={cmp} pctSign pm={30} label={(r: any) => r.exam?.display_name} value={(r: any) => r.above_250_pct} sub={(r: any) => `${r.student_count} sat · ${r.above_200} at 200+`} />
            </Panel>
          ) : null}
          {(d.exams_stats || []).map((x: any) => (
            <Panel key={x.exam.id} icon="flask" title={x.exam.display_name} sub={`${x.exam.exam_date} · ${x.student_count} candidates`}
              right={<Pressable onPress={() => navigation.navigate('MockJambExam', { url: x.exam.view_url })} hitSlop={8}><Text style={{ color: C.brand, fontWeight: '700' }}>Open</Text></Pressable>}>
              <Cols bars={Object.entries(x.distribution || {}).map(([k, v]: any) => ({ label: k.replace('-', '–'), value: v, tone: parseInt(k, 10) >= 250 ? 'good' : parseInt(k, 10) >= 200 ? 'mid' : 'bad' }))} />
              <HBars rows={x.subject_analysis || []} pm={50} label={(r: any) => r.subject} value={(r: any) => r.average} />
            </Panel>
          ))}
        </>
      );
    }}</PageView>
  );
}

/** One student's Mock JAMB progress and prediction. */
export function MockJambStudentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const st = d.student || {}; const pr = d.progress || {}; const pd = d.prediction || {};
      const subjects = Array.from(new Set((pr.progress || []).flatMap((x: any) => (x.subjects || []).map((y: any) => y.name || y.subject))));
      return (
        <>
          <Head title={st.full_name} sub={`${st.student_id} · Mock JAMB`}
            right={<ActionMenu items={[{ icon: 'sparkles-outline', label: 'Predictions & action plan', onPress: () => navigation.navigate('ExamPrediction', { url: `/results/predictions/student/${st.id}` }) },
              { icon: 'clipboard-outline', label: 'Mock WAEC progress', onPress: () => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${st.id}` }) }]} />} />
          <Tiles hero items={[{ label: 'Latest', value: pr.latest_score ?? '–', tone: (pr.latest_score || 0) >= 200 ? 'good' : 'mid' }, { label: 'Best', value: pr.best_score ?? '–' },
            { label: 'Average', value: n1(pr.average_score) }, pd.predicted_score ? { label: 'Predicted JAMB', value: pd.predicted_score, sub: `${pd.range?.low}–${pd.range?.high} · ${pd.confidence} confidence`, tone: 'good' } : null]} />
          {pd.recommendation ? <Insights items={[{ tone: pd.trend === 'improving' ? 'positive' : pd.trend === 'declining' ? 'negative' : 'insight', title: pd.trend === 'improving' ? 'Improving' : pd.trend === 'declining' ? 'Slipping' : 'Steady', text: pd.recommendation }]} /> : null}
          {(pr.progress || []).length ? (
            <Panel icon="trending-up" title="Score across the mocks" sub={st.jamb_target ? `Target ${st.jamb_target}` : undefined}>
              <LineChart labels={pr.progress.map((x: any) => `M${x.exam_number}`)} series={[{ values: pr.progress.map((x: any) => x.score) }]} />
            </Panel>
          ) : <Blank icon="flask-outline" title="No mock results yet" text="Results appear here after this student sits a Mock JAMB." />}
          {subjects.length && (pr.progress || []).length ? (
            <Panel icon="book" title="Subjects" sub="Score out of 100 in each mock">
              <Table head={['Subject', ...pr.progress.map((x: any) => `M${x.exam_number}`)]} first={140} col={62}
                rows={subjects.map((sb: any) => ({ cells: [sb, ...pr.progress.map((x: any) => {
                  const v = (x.subjects || []).find((y: any) => (y.name || y.subject) === sb)?.score;
                  return <Text style={{ fontWeight: '800', color: tfg(v == null ? C.faint : v >= 70 ? C.good : v >= 50 ? C.ink : C.bad) }}>{v ?? '–'}</Text>;
                })] }))} />
            </Panel>
          ) : null}
          {(pr.progress || []).length ? (
            <Panel icon="list" title="Each mock">
              {pr.progress.map((x: any) => <Row key={x.exam_number} left={x.exam} sub={x.exam_date} right={<Text style={{ fontWeight: '800', color: C.ink }}>{x.score} {x.change != null ? <Delta v={x.change} small /> : null}</Text>} />)}
            </Panel>
          ) : null}
          {d.recommendations?.length ? (
            <Panel icon="bulb" title="What to work on">
              {d.recommendations.map((r: any) => <Row key={r.subject} left={r.subject} sub={r.recommendation} right={<Badge text={`${r.score}`} tint={r.priority === 'high' ? 'rose' : r.priority === 'medium' ? 'amber' : 'green'} />} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

const WAEC_SORTS = [
  { value: 'credits', label: 'Most credits', sub: 'Then the higher average' },
  { value: 'avg', label: 'Average %', sub: 'Highest first' },
  { value: 'dist', label: 'Most distinctions', sub: 'A1 to B3, then the higher average' },
  { value: 'total', label: 'Total score', sub: 'All the papers sat added up' },
  { value: 'sat', label: 'Subjects sat' },
  { value: 'name', label: 'Name (A–Z)' },
];

/** The Mock WAEC student list in the chosen order, each with a position
 *  (ties share it, as on the broadsheet). Students without a value for the
 *  chosen order (no score in that subject, or absent) go last either way. */
function waecSort(list: any[], sort: string, rev: boolean, subjOf: (r: any, n: string) => any) {
  const total = (r: any) => (r.results || []).reduce((a: number, x: any) => a + (!x.is_absent && x.score != null ? Number(x.score) : 0), 0);
  const key = (r: any): number[] | null => {
    if (sort.startsWith('subj:')) { const x = subjOf(r, sort.slice(5)); return x && !x.is_absent && x.score != null ? [Number(x.score)] : null; }
    const avg = r.average_score == null ? null : Number(r.average_score);
    switch (sort) {
      case 'avg': return avg == null ? null : [avg];
      case 'dist': return [r.distinctions || 0, avg ?? -1];
      case 'total': return [total(r)];
      case 'sat': return [r.subjects_sat ?? (r.results || []).filter((x: any) => !x.is_absent && x.score != null).length, avg ?? -1];
      default: return [r.credits || 0, avg ?? -1];
    }
  };
  const nm = (r: any) => `${r.student?.surname || ''} ${r.student?.name || ''}`.toLowerCase();
  if (sort === 'name') {
    const out = [...list].sort((a, b) => nm(a).localeCompare(nm(b)));
    return (rev ? out.reverse() : out).map((r) => ({ r, pos: null }));
  }
  const cmp = (a: number[], b: number[]) => { for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return b[i] - a[i]; return 0; };
  const withKey = list.map((r) => ({ r, k: key(r) }));
  const has = withKey.filter((x) => x.k).sort((a, b) => cmp(a.k!, b.k!) || nm(a.r).localeCompare(nm(b.r)));
  let pos = 0;
  const ranked = has.map((x, i) => {
    if (i === 0 || cmp(has[i - 1].k!, x.k!) !== 0) pos = i + 1;
    return { r: x.r, pos: pos as number | null };
  });
  const rest = withKey.filter((x) => !x.k).sort((a, b) => nm(a.r).localeCompare(nm(b.r))).map((x) => ({ r: x.r, pos: null }));
  return [...(rev ? ranked.reverse() : ranked), ...rest];
}

/** One Mock WAEC: credits, the core subjects, subjects and every student. */
export function MockWaecExamScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [view, setView] = useState('students');
  const [q, setQ] = useState('');
  const [only, setOnly] = useState('all');
  const [sort, setSort] = useState('credits');
  const [rev, setRev] = useState(false);   // flips the chosen order
  return (
    <PageView p={p}>{() => {
      const e = d.exam || {}; const st = d.stats?.statistics || {};
      const subjOf = (r: any, name: string) => (r.results || []).find((x: any) => x.subject === name);
      const ranked = waecSort(d.students || [], sort, rev, subjOf);
      const rows = ranked.filter(({ r }: any) => (only === 'all' || (only === 'ok' ? r.has_5_incl_core : !r.has_5_incl_core))
        && (!q.trim() || `${r.student?.name} ${r.student?.student_id}`.toLowerCase().includes(q.trim().toLowerCase())));
      const sortSubj = sort.startsWith('subj:') ? sort.slice(5) : '';
      return (
        <>
          <Head title={e.display_name} sub={`${e.exam_date || ''} · ${d.stats?.student_count || 0} candidates`}
            right={<ActionMenu items={[
              canWrite(d, 'mock_waec_results_create') && { heading: 'Enter results' },
              canWrite(d, 'mock_waec_results_create') && { icon: 'grid-outline', label: 'Grid (whole class)', onPress: () => navigation.navigate('MockWaecGrid', { url: `/mock-waec/exam/${e.id}/grid` }) },
              canWrite(d, 'mock_waec_results_create') && { icon: 'person-outline', label: 'By student', onPress: () => navigation.navigate('MockWaecEntryHub', { url: `/mock-waec/exam/${e.id}/results/add` }) },
              canWrite(d, 'mock_waec_results_create') && { icon: 'clipboard-outline', label: 'Paste from a spreadsheet', onPress: () => navigation.navigate('MockWaecPaste', { url: `/mock-waec/exam/${e.id}/results/paste` }) },
              canWrite(d, 'mock_waec_results_edit') && { icon: 'swap-horizontal-outline', label: 'Copy to term results', onPress: () => navigation.navigate('MockToTerm', { url: `/mock-waec/exam/${e.id}/to-term-results` }) },
              canWrite(d, 'mock_waec_exam_edit') && { icon: 'settings-outline', label: 'Edit or delete this mock', onPress: () => navigation.navigate('MockExamForm', { url: `/mock-waec/exam/${e.id}/edit` }) },
              { heading: 'Analysis' },
              { icon: 'analytics-outline', label: 'Analysis', onPress: () => navigation.navigate('MockWaecAnalytics', { url: `/mock-waec/exam/${e.id}/analytics` }) },
              { icon: 'layers-outline', label: 'Deep analysis', onPress: () => navigation.navigate('MockDeep', { url: `/mock-waec/exam/${e.id}/deep` }) },
              { icon: 'grid-outline', label: 'Broadsheet', onPress: () => navigation.navigate('MockWaecBroadsheet', { url: `/mock-waec/exam/${e.id}/broadsheet` }) },
              { icon: 'checkmark-done-outline', label: 'Mock vs real WAEC', onPress: () => navigation.navigate('MockValidation', { url: `/mock-waec/exam/${e.id}/validation` }) },
              { icon: 'pie-chart-outline', label: 'Grade breakdown by branch', onPress: () => navigation.navigate('GradeBreakdown', { url: withQuery('/results/subject-branch-breakdown', { exam: 'mock_waec', mock: `${e.session_id || ''}_${e.exam_number || ''}` }) }) },
              { heading: 'Download' },
              { icon: 'grid-outline', label: 'Results (Excel)', onPress: () => download(`/mock-waec/exam/${e.id}/export`, 'Mock WAEC results') },
              { icon: 'document-outline', label: 'Broadsheet (PDF)', onPress: () => navigation.navigate('PdfOptions', { url: `/mock-waec/exam/${e.id}/broadsheet/print` }) },
              { icon: 'documents-outline', label: 'All result slips (PDF)', onPress: () => navigation.navigate('PdfOptions', { url: `/mock-waec/exam/${e.id}/slips` }) },
              { icon: 'reader-outline', label: 'Blank broadsheet to fill (PDF)', onPress: () => navigation.navigate('PdfOptions', { url: `/mock-waec/exam/${e.id}/broadsheet/blank` }) },
            ]} />} />
          <Tiles hero items={[{ label: 'Average credits', value: n1(st.avg_credits) }, { label: '5+ credits', value: st.with_5_credits ?? 0, sub: pct(st.with_5_credits_pct) },
            { label: '5 incl. Eng & Maths', value: st.with_5_incl_core ?? 0, sub: pct(st.with_5_incl_core_pct), tone: (st.with_5_incl_core_pct || 0) >= 60 ? 'good' : 'bad' }]} />
          <View style={s.card}><StackBar parts={gradeParts(d.stats?.grade_distribution)} /></View>
          <Seg value={view} onChange={setView} options={[{ value: 'students', label: 'Students', count: d.students?.length }, { value: 'subjects', label: 'Subjects', count: d.stats?.subject_analysis?.length }]} />
          {view === 'students' ? (
            <>
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'Everyone' }, { value: 'ok', label: 'On target' }, { value: 'short', label: 'Short' }]} />
              <View style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8 }}>
                <Select style={{ flex: 1 }} label="Order by" value={sort} onChange={(v) => { setSort(v); setRev(false); }} options={[
                  ...WAEC_SORTS,
                  ...(d.stats?.subject_analysis || []).map((x: any) => x.subject).sort().map((n: string) => ({ value: `subj:${n}`, label: `Score in ${n}`, sub: 'Highest first; absent and not taken at the end' })),
                ]} />
                <Pressable onPress={() => setRev(!rev)} accessibilityRole="button" accessibilityLabel={rev ? 'Reverse order (on)' : 'Reverse order'}
                  style={[s.inputWrap, { marginBottom: 12, width: 52, justifyContent: 'center', backgroundColor: tbg(rev ? '#eef2ff' : '#fff'), borderColor: tbd(rev ? C.brand : C.line) }]}>
                  <Icon name="swap-vertical" size={20} color={tfg(rev ? C.brand : C.slate)} />
                </Pressable>
              </View>
              {rows.map(({ r, pos }: any) => (
                <Pressable key={r.student?.id} onPress={() => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${r.student.id}` })} style={({ pressed }) => [s.card, { paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    {sort !== 'name' ? <Text style={{ width: 30, fontWeight: '800', color: tfg(pos != null && pos <= 3 && !rev ? '#f59e0b' : C.faint) }}>{pos ?? '–'}</Text> : null}
                    <Avatar name={r.student?.name} size={36} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{r.student?.name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.credits} credit{r.credits === 1 ? '' : 's'} · {r.distinctions} distinction{r.distinctions === 1 ? '' : 's'} · avg {n1(r.average_score)}{r.missing_core?.length ? ` · no ${r.missing_core.join(', ')}` : ''}</Text>
                      {sortSubj ? (() => { const x = subjOf(r, sortSubj); return (
                        <Text style={{ color: C.brand, fontSize: 12.5, fontWeight: '700', marginTop: 1 }}>
                          {sortSubj}: {!x ? 'not taken' : x.is_absent ? 'absent' : `${x.score ?? '–'}${x.grade ? ` (${x.grade})` : ''}`}
                        </Text>); })() : null}
                    </View>
                    {r.has_5_incl_core ? <Badge text="Benchmark" tint="green" /> : <Badge text="Short" tint="rose" />}
                    <ActionMenu flat title={`${r.student?.name}: actions`} items={[
                      canWrite(d, 'mock_waec_results_edit') && { icon: 'create-outline', label: 'Correct, add or remove subjects', onPress: () => navigation.navigate('MockWaecStudentEntry', { url: `/mock-waec/exam/${e.id}/student/${r.student.id}/edit` }) },
                      { icon: 'document-outline', label: 'Result slip (PDF)', onPress: () => navigation.navigate('PdfOptions', { url: `/mock-waec/exam/${e.id}/student/${r.student.id}/slip` }) },
                      { icon: 'trending-up-outline', label: 'Progress across mocks', onPress: () => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${r.student.id}` }) },
                    ]} />
                  </View>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 8 }}>
                    {(r.results || []).map((x: any) => <GradeChip key={x.subject} g={x.is_absent ? 'ABS' : x.grade} label={x.subject.slice(0, 3)} />)}
                  </View>
                </Pressable>
              ))}
              {!rows.length ? <Blank icon="people-outline" title="No students" text="No results match." /> : null}
            </>
          ) : (
            <Panel icon="book" title="Subjects" sub="Credit rate · tap for the grades">
              <HBars rows={d.stats?.subject_analysis || []} pctSign pm={60} label={(r: any) => r.subject} value={(r: any) => r.pass_rate}
                sub={(r: any) => `avg ${n1(r.average)} · ${r.sat} sat`} onRow={(r: any) => navigation.navigate('MockWaecSubject', { url: `/mock-waec/exam/${e.id}/subject/${encodeURIComponent(r.subject)}` })} />
            </Panel>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Mock WAEC analysis: credits, core subjects, hardest and easiest subjects. */
export function MockWaecAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const a = d.a || {}; const e = a.exam || d.exam || {}; const sc = a.school || {};
      if (a.empty) return <Blank icon="analytics-outline" title="No results yet" text="Enter results for this mock to see the analysis." />;
      return (
        <>
          <Head title="Analysis" sub={e.display_name} />
          <Tiles hero items={[{ label: 'Average credits', value: n1(sc.avg_credits) }, { label: '5 incl. Eng & Maths', value: n1(sc.with_5_incl_core_pct), unit: '%', tone: (sc.with_5_incl_core_pct || 0) >= 60 ? 'good' : 'bad' },
            { label: 'English credit', value: n1(a.core?.english_pct), unit: '%' }, { label: 'Maths credit', value: n1(a.core?.maths_pct), unit: '%' }]} />
          {a.core ? <Text style={{ color: C.slate, marginTop: -4 }}>Credit in both English and Maths: <Text style={{ fontWeight: '800', color: C.ink }}>{pct(a.core.both_pct)}</Text></Text> : null}
          <Panel icon="bar-chart" title="Credits per student" sub="How many students got each number of credits">
            <Cols bars={(a.credit_histogram || []).map((h: any) => ({ label: String(h.credits), value: h.count, tone: h.credits >= 5 ? 'good' : h.credits >= 4 ? 'mid' : 'bad' }))} />
          </Panel>
          <Panel icon="pie-chart" title="Grade spread"><StackBar parts={gradeParts(a.grade_distribution)} />
            {a.grade_distribution_pct ? <Cols bars={Object.keys(GRADE_COL).filter((g) => a.grade_distribution_pct[g] != null).map((g) => ({ label: g, value: a.grade_distribution_pct[g], tone: /^[ABC]/.test(g) ? 'good' : g === 'D7' || g === 'E8' ? 'mid' : 'bad' }))} /> : null}
          </Panel>
          {a.score_stats?.overall ? (
            <Panel icon="stats-chart" title="Scores" sub={`${a.score_stats.overall.n} subject scores`}>
              <Tiles items={[{ label: 'Mean', value: n1(a.score_stats.overall.mean), sub: `middle ${n1(a.score_stats.overall.median)}` }, { label: 'Middle half', value: `${n1(a.score_stats.overall.q1)}–${n1(a.score_stats.overall.q3)}` },
                { label: 'Range', value: `${a.score_stats.overall.min}–${a.score_stats.overall.max}` }, { label: 'Spread (SD)', value: n1(a.score_stats.overall.std_dev) }]} />
              {a.score_stats.per_student ? <Text style={{ color: C.muted, fontSize: 12 }}>Student averages: {n1(a.score_stats.per_student.min)}–{n1(a.score_stats.per_student.max)}, mean {n1(a.score_stats.per_student.mean)}{a.score_stats.per_student.std_dev != null ? `, SD ${n1(a.score_stats.per_student.std_dev)}` : ''}</Text> : null}
            </Panel>
          ) : null}
          {a.subject_summary ? (
            <Panel icon="book" title="Every subject" sub="Tap a subject for its students">
              <Table head={['Subject', 'Sat', 'Credit %', 'Avg', 'Grade', 'SD', 'Range']} first={130} col={62}
                onRow={(i) => navigation.navigate('MockWaecSubject', { url: `/mock-waec/exam/${e.id}/subject/${encodeURIComponent((a.subjects || Object.keys(a.subject_summary))[i])}` })}
                rows={(a.subjects || Object.keys(a.subject_summary)).filter((sb: string) => a.subject_summary[sb]).map((sb: string) => {
                  const x = a.subject_summary[sb]; const st = a.subject_stats?.[sb] || {};
                  return { key: sb, cells: [sb, x.sat, <Text style={{ fontWeight: '800', color: tfg(x.pass_rate >= 60 ? C.good : x.pass_rate >= 40 ? C.ink : C.bad) }}>{n1(x.pass_rate)}</Text>, n1(x.avg_score), <GradeChip g={x.avg_grade} />, n1(st.std_dev), st.n ? `${st.min}–${st.max}` : '–'] };
                })} />
            </Panel>
          ) : null}
          {a.most_failed?.length ? (
            <Panel icon="close-circle" title="Most fails" sub="Subjects with the most D7–F9" tone="warn">
              <HBars rows={a.most_failed.slice(0, 6)} max="auto" label={(r: any) => r.subject} value={(r: any) => r.failed} sub={(r: any) => `of ${r.sat} · ${r.absent ? `${r.absent} absent` : 'none absent'}`} />
            </Panel>
          ) : null}
          <Panel icon="alert-circle" title="Hardest subjects" sub="Lowest credit rate" tone="warn">
            <HBars rows={a.hardest || []} pctSign pm={60} label={(r: any) => r.subject} value={(r: any) => r.pass_rate} sub={(r: any) => `avg ${n1(r.avg_score)} (${r.avg_grade})`}
              onRow={(r: any) => navigation.navigate('MockWaecSubject', { url: `/mock-waec/exam/${e.id}/subject/${encodeURIComponent(r.subject)}` })} />
          </Panel>
          <Panel icon="happy" title="Easiest subjects">
            <HBars rows={a.easiest || []} pctSign pm={60} label={(r: any) => r.subject} value={(r: any) => r.pass_rate} sub={(r: any) => `avg ${n1(r.avg_score)} (${r.avg_grade})`}
              onRow={(r: any) => navigation.navigate('MockWaecSubject', { url: `/mock-waec/exam/${e.id}/subject/${encodeURIComponent(r.subject)}` })} />
          </Panel>
          {a.top_performers?.length || a.bottom_performers?.length ? (
            <Panel icon="people" title="Students" sub="Top and bottom by average">
              {(a.top_performers || []).slice(0, 5).map((r: any, i: number) => <LeagueRow key={'t' + r.student.id} rank={i + 1} title={r.student.name} sub={`${r.credits} credits`} value={r.average_score} pm={50}
                onPress={() => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${r.student.id}` })} />)}
              {(a.bottom_performers || []).slice(0, 5).map((r: any) => <LeagueRow key={'b' + r.student.id} title={r.student.name} sub={`${r.credits} credits · needs support`} value={r.average_score} pm={50}
                onPress={() => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${r.student.id}` })} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** One subject in a Mock WAEC: grades and the students in each. */
export function MockWaecSubjectScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const x = d.data || {};
      return (
        <>
          <Head title={d.subject} sub={d.exam?.display_name} />
          <Tiles hero items={[{ label: 'Credit rate', value: n1(x.credit_rate ?? x.pass_rate), unit: '%', tone: (x.credit_rate || 0) >= 60 ? 'good' : 'bad' }, { label: 'Average score', value: n1(x.avg_score) },
            { label: 'Distinctions', value: x.distinction_count ?? 0 }, { label: 'Range', value: `${x.min_score ?? '–'}–${x.max_score ?? '–'}` }]} />
          <Panel icon="bar-chart" title="Grades">
            <Cols bars={(x.distribution || []).map((g: any) => ({ label: g.grade, value: g.count, tone: ['A1', 'B2', 'B3', 'C4', 'C5', 'C6'].includes(g.grade) ? 'good' : ['D7', 'E8'].includes(g.grade) ? 'mid' : 'bad' }))} />
          </Panel>
          {(d.grades || Object.keys(x.by_grade || {})).filter((g: string) => x.by_grade?.[g]?.length).map((g: string) => (
            <Panel key={g} icon="people" title={`${g} (${x.by_grade[g].length})`}>
              {x.by_grade[g].map((st: any) => <Row key={st.student_id} left={st.name} sub={st.admission_no} lead={<GradeChip g={g} />} right={String(st.score)}
                onPress={() => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${st.student_id}` })} />)}
            </Panel>
          ))}
        </>
      );
    }}</PageView>
  );
}

/** One student's Mock WAEC progress: grades per mock and the projected grade. */
export function MockWaecStudentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const st = d.student || {}; const pd = d.prediction || {}; const pr = d.progress || {}; const f = d.focus || {};
      return (
        <>
          <Head title={st.name} sub={`${st.student_id}${d.klass ? ` · ${d.klass}` : ''} · Mock WAEC`}
            right={<ActionMenu items={[{ icon: 'sparkles-outline', label: 'Predictions & action plan', onPress: () => navigation.navigate('ExamPrediction', { url: `/results/predictions/student/${st.id}` }) },
              { icon: 'flask-outline', label: 'Mock JAMB progress', onPress: () => navigation.navigate('MockJambStudent', { url: `/mock-jamb/student/${st.id}` }) }]} />} />
          <Tiles hero items={[{ label: 'Latest credits', value: pr.latest_credits ?? '–', tone: pr.latest_has_5_incl_core ? 'good' : 'bad', sub: pr.latest_has_5_incl_core ? 'incl. Eng & Maths' : (pr.latest_missing_core || []).length ? `no ${pr.latest_missing_core.join(', ')}` : '' },
            { label: 'Best', value: pr.best_credits ?? '–' }, pd.predicted_credits != null ? { label: 'Projected credits', value: pd.predicted_credits, sub: `${pd.confidence}% confidence · ${String(pd.trend || '').toLowerCase()}`, tone: pd.meets_minimum_incl_core ? 'good' : 'bad' } : null]} />
          {d.chart?.labels?.length > 1 ? (
            <Panel icon="trending-up" title="Across the mocks">
              <LineChart labels={d.chart.labels} series={[{ name: 'Credits', values: d.chart.credits }]} />
              <Text style={{ fontWeight: '700', color: C.ink, marginTop: 10 }}>Average score</Text>
              <LineChart labels={d.chart.labels} series={[{ values: d.chart.average, color: tfg('#10b981') }]} height={100} />
            </Panel>
          ) : null}
          {(f.failing?.length || f.borderline?.length || f.missing_core?.length) ? (
            <Panel icon="locate" title="Focus" tone="warn">
              {f.missing_core?.length ? <Text style={{ color: C.bad, marginBottom: 4 }}>No credit yet in {f.missing_core.join(', ')}</Text> : null}
              {f.failing?.length ? <Text style={{ color: C.slate, marginBottom: 4 }}>Failing: <Text style={{ fontWeight: '700' }}>{f.failing.join(', ')}</Text></Text> : null}
              {f.borderline?.length ? <Text style={{ color: C.slate }}>Just short of a credit: <Text style={{ fontWeight: '700' }}>{f.borderline.map((b: any) => (Array.isArray(b) ? `${b[0]} (${b[1]})` : b)).join(', ')}</Text></Text> : null}
            </Panel>
          ) : null}
          {d.matrix?.length ? (
            <Panel icon="grid" title="Grades in each mock" sub="★ core subject · last column is the projection">
              <Table head={['Subject', ...(d.exam_heads || []).map((h: any) => h.label), 'Change', 'Next']} first={140} col={58}
                rows={d.matrix.map((m: any) => ({ cells: [m.subject + (m.core ? ' ★' : ''), ...m.cells.map((c: any) => (c ? <GradeChip g={c.absent ? 'ABS' : c.grade} /> : <Text style={{ color: C.faint }}>·</Text>)),
                  m.change != null ? <Delta v={m.change} small /> : <Text style={{ color: C.faint }}>–</Text>,
                  m.projected ? <View style={{ alignItems: 'center' }}><GradeChip g={m.projected} />{m.projected_score != null ? <Text style={{ fontSize: 10.5, color: C.muted }}>{Math.round(m.projected_score)}</Text> : null}</View> : <Text style={{ color: C.faint }}>–</Text>] }))} />
            </Panel>
          ) : <Blank icon="clipboard-outline" title="No mock results yet" text="Results appear here after this student sits a Mock WAEC." />}
          {d.sittings?.length ? (
            <Panel icon="list" title="Each mock">
              {d.sittings.map((x: any) => <Row key={x.exam_id} left={x.exam} sub={`${x.exam_date} · ${x.distinctions} distinction${x.distinctions === 1 ? '' : 's'} · avg ${n1(x.average_score)}`}
                right={<Text style={{ fontWeight: '800', color: tfg(x.has_5_incl_core ? C.good : C.ink) }}>{x.credits} cr {x.d_credits != null ? <Delta v={x.d_credits} small /> : null}</Text>}
                onPress={() => navigation.navigate('MockWaecExam', { url: x.exam_url })} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** Mock WAEC broadsheet: every student's grade in every subject. */
export function MockWaecBroadsheetScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      const bs = d.bs || {}; const subs: string[] = bs.subjects || [];
      const rows = (bs.rows || []).filter((r: any) => !q.trim() || (r.student?.name || r.student?.full_name || '').toLowerCase().includes(q.trim().toLowerCase()));
      const nm = (r: any) => r.student?.name || r.student?.full_name;
      return (
        <>
          <Head title="Broadsheet" sub={bs.exam?.display_name}
            right={<ActionMenu items={[{ icon: 'print-outline', label: 'Print / export (choose options)', onPress: () => navigation.navigate('PdfOptions', { url: `/mock-waec/exam/${bs.exam?.id}/broadsheet/print` }) },
              { icon: 'document-outline', label: 'PDF (default options)', onPress: () => download(`/mock-waec/exam/${bs.exam?.id}/broadsheet.pdf`, 'Mock WAEC broadsheet') },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(`/mock-waec/exam/${bs.exam?.id}/broadsheet/export`, 'Mock WAEC broadsheet') }]} />} />
          <Tiles hero items={[{ label: 'Average credits', value: n1(bs.school?.avg_credits) }, { label: '5 incl. Eng & Maths', value: bs.school?.with_5_incl_core ?? 0, sub: pct(bs.school?.with_5_incl_core_pct) },
            { label: 'One grade short', value: bs.borderline_total ?? 0, tone: 'mid' }]} />
          {bs.readiness_counts ? (
            <Panel icon="flag" title="How close to 5 credits incl. English & Maths">
              <StackBar parts={[['ok', 'Qualified', '#10b981'], ['one', 'One credit short', '#84cc16'], ['two', 'Two short', '#f59e0b'], ['core', 'Needs English/Maths', '#f97316'], ['far', 'Far off', '#ef4444']]
                .map(([k, l, c]) => ({ label: l, value: bs.readiness_counts[k] || 0, color: tfg(c) }))} />
            </Panel>
          ) : null}
          {bs.prev_exam ? <Text style={{ color: C.muted, fontSize: 12 }}>Changes compare with {bs.prev_exam.display_name || bs.prev_exam.name}.</Text> : null}
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          <View style={s.card}>
            <Table head={['Student', 'Pos', 'Cr', 'Avg', ...subs.map((x) => x.replace('Language', '').replace('Mathematics', 'Maths').trim())]} first={150} col={60}
              onRow={(i) => rows[i].student?.id && navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${rows[i].student.id}` })}
              rows={rows.map((r: any) => ({ key: r.student?.id, cells: [
                <View><Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{nm(r)}</Text><Text style={{ fontSize: 11.5, color: tfg(r.readiness?.tone === 'good' ? C.good : r.readiness?.tone === 'bad' ? C.bad : C.muted) }} numberOfLines={1}>{[r.arm, r.readiness?.label].filter(Boolean).join(' · ')}</Text></View>,
                r.position ?? '–',
                <Text style={{ fontWeight: '800', color: tfg(r.has_5_incl_core ? C.good : C.ink) }}>{r.credits}{r.prev?.credits != null ? <Text style={{ fontSize: 11, color: tfg(r.credits >= r.prev.credits ? C.good : C.bad) }}> {r.credits - r.prev.credits >= 0 ? '+' : ''}{r.credits - r.prev.credits}</Text> : null}</Text>, n1(r.average_score),
                ...subs.map((sb) => { const c = r.cells?.[sb]; return c ? <GradeChip g={c.is_absent ? 'ABS' : c.grade} /> : <Text style={{ color: C.faint }}>·</Text>; }),
              ] }))} />
          </View>
        </>
      );
    }}</PageView>
  );
}

/** The deep report of one mock (JAMB or WAEC): subjects, arms, teachers, students. */
export function MockDeepScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [tab, setTab] = useState('subjects');
  return (
    <PageView p={p}>{() => {
      const x = d.deep || d.d || {}; const m = x.meta || {}; const u = d.urls || {}; const waec = m.kind === 'waec' || !!x.borderline;
      const stu = (id: number) => id && navigation.navigate(waec ? 'MockWaecStudent' : 'MockJambStudent', { url: `${waec ? '/mock-waec' : '/mock-jamb'}/student/${id}` });
      const base = `${waec ? '/mock-waec' : '/mock-jamb'}/exam/${m.exam_id || d.exam?.id}/deep/export`;
      if (m.empty) return <Blank icon="analytics-outline" title="No results yet" text="Enter results for this mock to see the deep report." />;
      return (
        <>
          <Head title="Deep analysis" sub={`${m.exam_name || d.exam?.display_name} · ${m.exam_date || ''}`}
            right={<ActionMenu items={[{ icon: 'document-outline', label: 'PDF report', onPress: () => download(withQuery(base, { format: 'pdf' }), 'Mock report') },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(withQuery(base, { format: 'excel' }), 'Mock report') },
              { icon: 'image-outline', label: 'Image', onPress: () => download(withQuery(base, { format: 'image' }), 'Mock report') }]} />} />
          <Tiles items={(x.kpis || []).map((k: any) => ({ label: k.label, value: k.value, sub: k.sub, tone: TONE[k.tone] || '' }))} />
          <Seg value={tab} onChange={setTab} options={[{ value: 'subjects', label: 'Subjects', count: x.subjects?.length }, { value: 'people', label: 'Students' },
            { value: 'arms', label: 'Arms', count: x.arms?.length }, { value: 'teachers', label: 'Teachers', count: x.teachers?.length }]} />
          {tab === 'subjects' ? (
            <>
              {(x.distribution || []).length ? (
                <Panel icon="bar-chart" title={waec ? 'Grade spread' : 'Score bands'}>
                  <Cols bars={[...x.distribution].sort((a: any, b: any) => (waec ? 0 : parseInt(a.band, 10) - parseInt(b.band, 10))).map((b: any) => ({ label: b.grade || b.band, value: b.count,
                    tone: waec ? (['A1', 'B2', 'B3', 'C4', 'C5', 'C6'].includes(b.grade) ? 'good' : ['D7', 'E8'].includes(b.grade) ? 'mid' : 'bad') : parseInt(b.band, 10) >= 250 ? 'good' : parseInt(b.band, 10) >= 200 ? 'mid' : 'bad' }))} />
                </Panel>
              ) : null}
              {(x.subjects || []).map((sb: any) => (
                <View key={sb.subject} style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ flex: 1, fontWeight: '800', color: C.ink, fontSize: 15.5 }}>{sb.subject}</Text>
                    <Badge text={sb.band_label} tint={BAND[sb.band] || 'slate'} />
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{sb.n} sat · mean {n1(sb.mean)} · {waec ? 'credit' : 'pass'} {pct(sb.pass_rate)} · distinction {pct(sb.distinction_rate)} · {sb.min}–{sb.max}</Text>
                  {waec && sb.grades ? <View style={{ marginTop: 8 }}><StackBar parts={gradeParts(sb.grades)} legend={false} /></View> : null}
                  {sb.recommendation ? <Text style={{ color: C.slate, marginTop: 8, lineHeight: 19 }}>{sb.recommendation}</Text> : null}
                </View>
              ))}
            </>
          ) : null}
          {tab === 'people' ? (
            <>
              {waec && x.borderline?.subjects?.length ? (
                <Panel icon="flash" title="Closest to the line" sub={`If these students reach a credit: ${pct(x.borderline.rate_now)} → ${pct(x.borderline.rate_if_all)} meet the benchmark`}>
                  {x.borderline.subjects.map((b: any) => (
                    <View key={b.subject} style={{ paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                      <Text style={{ fontWeight: '800', color: C.ink }}>{b.subject} <Text style={{ color: C.muted, fontWeight: '400', fontSize: 12.5 }}>· {b.count} close · unlocks {b.unlocks}</Text></Text>
                      {b.students.map((st: any) => <Text key={st.student_id} style={{ color: C.slate, marginTop: 3 }} onPress={() => stu(st.student_id)}>{st.name}: {st.score} ({st.grade}), needs {st.need} more</Text>)}
                    </View>
                  ))}
                </Panel>
              ) : null}
              {waec && x.gaps?.total ? (
                <Panel icon="alert-circle" title="What stops them meeting the benchmark" tone="warn">
                  {[['both', 'No English and no Maths credit'], ['english', 'No English credit'], ['maths', 'No Maths credit'], ['count', 'Not enough credits']].filter(([k]) => x.gaps[k]?.length).map(([k, l]) => (
                    <View key={k} style={{ paddingVertical: 6 }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{l} ({x.gaps[k].length})</Text>
                      <Text style={{ color: C.slate }}>{x.gaps[k].map((g: any) => `${g.name} (${g.credits})`).join(', ')}</Text>
                    </View>
                  ))}
                </Panel>
              ) : null}
              {[['honour', 'Top performers', 'trophy', 'positive'], ['at_risk', 'At risk', 'warning', 'watch'], ['critical', 'Need urgent help', 'medkit', 'negative']].map(([k, l, ic]) => (
                x.segments?.[k]?.length ? (
                  <Panel key={k} icon={ic as any} title={`${l} (${x.segments[k].length})`}>
                    {x.segments[k].map((st: any) => <Row key={st.student_id || st.name} left={st.name} sub={st.note} right={String(st.metric)} onPress={st.student_id ? () => stu(st.student_id) : undefined} />)}
                  </Panel>
                ) : null
              ))}
              {waec && x.missing?.partial?.length ? (
                <Panel icon="help-circle" title="Missing results" sub={`${x.missing.missing_entries} subject results not entered`}>
                  {x.missing.partial.map((r: any, i: number) => <Row key={i} left={r.name} sub={`No result for ${r.missing.join(', ')}`} />)}
                </Panel>
              ) : null}
            </>
          ) : null}
          {tab === 'arms' ? (
            <Panel icon="layers" title="Class arms">
              {(x.arms || []).map((a: any, i: number) => (
                <LeagueRow key={a.arm} rank={i + 1} title={a.arm} value={a.pass_rate} pm={50}
                  sub={`${a.students} students · ${waec ? `avg credits ${n1(a.avg_credits)}` : `mean ${n1(a.jamb_mean ?? a.mean_headline)} · 200+ ${pct(a.above_200_rate)}`} · pass ${pct(a.pass_rate)}`} />
              ))}
            </Panel>
          ) : null}
          {tab === 'teachers' ? (
            <Panel icon="person" title="Teachers" sub="Against the cohort average">
              {(x.teachers || []).map((t: any, i: number) => (
                <View key={i} style={{ paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{t.teacher || 'No teacher assigned'}</Text>
                    <Delta v={t.delta} />
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{(t.subjects || []).join(', ')} · {t.entries} results · pass {pct(t.pass_rate)} · mean {n1(t.mean)}</Text>
                  {t.verdict ? <Text style={{ color: C.slate, fontSize: 13, marginTop: 3 }}>{t.verdict}</Text> : null}
                </View>
              ))}
              {!x.teachers?.length ? <Text style={{ color: C.muted }}>Link teachers to subjects in Class Subjects to see this.</Text> : null}
            </Panel>
          ) : null}
          {recItems(x.recommendations).length ? <Panel icon="bulb" title="Recommendations"><Insights items={recItems(x.recommendations)} limit={4} /></Panel> : null}
        </>
      );
    }}</PageView>
  );
}

/** Trends across the mocks of a session (JAMB or WAEC). */
export function MockTrendsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [tab, setTab] = useState('subjects');
  return (
    <PageView p={p}>{() => {
      const t = d.trends || d.d || {}; const h = t.headline || {}; const waec = t.meta?.kind === 'waec' || (route.params?.url || '').startsWith('/mock-waec');
      const base = waec ? '/mock-waec' : '/mock-jamb';
      const labels = (t.cohort || []).map((c: any) => c.label);
      const lines = (rows: any[]) => rows?.length ? (
        <>
          <LineChart labels={labels} series={rows.slice(0, 5).map((r: any) => ({ name: r.name, values: r.points }))} suffix={waec ? '' : ''} />
          {rows.map((r: any) => <Row key={r.name} left={r.name} sub={`${n1(r.first)} → ${n1(r.current)}`} right={<Delta v={r.delta} />} />)}
        </>
      ) : <Text style={{ color: C.muted }}>Needs at least two mocks.</Text>;
      return (
        <>
          <Head title="Trends across mocks" sub={t.meta?.span || (waec ? 'Mock WAEC' : 'Mock JAMB')}
            right={<ActionMenu items={[{ icon: 'document-outline', label: 'PDF report', onPress: () => download(withQuery(`${base}/trends/export`, { format: 'pdf', session_id: d.selected_session_id }), 'Mock trends') },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(withQuery(`${base}/trends/export`, { format: 'excel', session_id: d.selected_session_id }), 'Mock trends') }]} />} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            {(d.sessions || []).length > 1 ? <Select style={{ flex: 1 }} label="Session" value={d.selected_session_id} options={d.sessions.map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v, scope: 'session' })} /> : null}
            <Select style={{ flex: 1 }} label="Mocks" value={d.scope} options={[{ value: 'session', label: 'This session' }, { value: 'all', label: 'All sessions' }]} onChange={(v) => p.go({ scope: v })} />
          </View>
          {!(t.cohort || []).length ? <Blank icon="trending-up-outline" title="No mock results yet" text="Trends appear once mocks have results." /> : (
            <>
              <Tiles hero items={[{ label: h.primary_label, value: n1(h.primary_last), sub: `from ${n1(h.primary_first)} ${DIR[h.primary_direction] || ''} ${n1(h.primary_delta)}`, tone: h.primary_direction === 'up' ? 'good' : h.primary_direction === 'down' ? 'bad' : '' },
                { label: h.secondary_label, value: n1(h.secondary_last), unit: '%', sub: `from ${n1(h.secondary_first)}%`, tone: h.secondary_direction === 'up' ? 'good' : h.secondary_direction === 'down' ? 'bad' : '' }]} />
              <Panel icon="trending-up" title="The cohort" sub={`${h.primary_label} in each mock`}>
                <LineChart labels={labels} series={[{ values: t.cohort.map((c: any) => c.primary) }]} />
                <Text style={{ fontWeight: '700', color: C.ink, marginTop: 10 }}>{h.secondary_label}</Text>
                <LineChart labels={labels} series={[{ values: t.cohort.map((c: any) => c.secondary), color: tfg('#10b981') }]} suffix="%" height={100} />
              </Panel>
              {(t.movers?.improving?.length || t.movers?.declining?.length) ? (
                <Panel icon="swap-vertical" title="Biggest movers">
                  {[...(t.movers.improving || []), ...(t.movers.declining || [])].map((m: any, i: number) => <Row key={i} left={m.name} sub={m.kind === 'teacher' ? 'Teacher' : m.kind === 'arm' ? 'Class arm' : 'Subject'} right={<Delta v={m.delta} />} />)}
                </Panel>
              ) : null}
              <Seg value={tab} onChange={setTab} options={[{ value: 'subjects', label: 'Subjects' }, { value: 'arms', label: 'Arms' }, { value: 'teachers', label: 'Teachers' }, d.student_moves ? { value: 'students', label: 'Students' } : null].filter(Boolean) as any} />
              {tab === 'subjects' ? <Panel icon="book" title="Subjects" sub={waec ? 'Credit rate' : 'Pass rate'}>{lines(t.subject_trends)}</Panel> : null}
              {tab === 'arms' ? <Panel icon="layers" title="Class arms" sub={h.primary_label}>{lines(t.arm_trends)}</Panel> : null}
              {tab === 'teachers' ? <Panel icon="person" title="Teachers" sub="Pass rate">{lines(t.teacher_trends)}</Panel> : null}
              {tab === 'students' && d.student_moves ? (
                <>
                  <Panel icon="arrow-up" title="Climbing" sub={`${d.student_moves.first} → ${d.student_moves.last}`}>
                    {d.student_moves.climbing.map((m: any) => <Row key={m.url} left={m.name} sub={`${m.before} → ${m.now} credits`} right={<Delta v={m.delta} />} onPress={() => navigation.navigate('MockWaecStudent', { url: m.url })} />)}
                  </Panel>
                  <Panel icon="arrow-down" title="Slipping" tone="warn">
                    {d.student_moves.slipping.map((m: any) => <Row key={m.url} left={m.name} sub={`${m.before} → ${m.now} credits`} right={<Delta v={m.delta} />} onPress={() => navigation.navigate('MockWaecStudent', { url: m.url })} />)}
                    {!d.student_moves.slipping.length ? <Text style={{ color: C.muted }}>Nobody slipped.</Text> : null}
                  </Panel>
                </>
              ) : null}
              {(t.periods || []).length ? (
                <Panel icon="list" title="Each mock">
                  {t.periods.map((x: any) => <Row key={x.exam_id} left={x.mock} sub={`${x.exam_date} · ${x.students} students`} onPress={() => navigation.navigate('MockDeep', { url: x.deep_url })}
                    right={n1(x.metrics?.mean_total ?? x.metrics?.avg_credits)} />)}
                </Panel>
              ) : null}
              {recItems(t.recommendations).length ? <Panel icon="bulb" title="Recommendations"><Insights items={recItems(t.recommendations)} limit={4} /></Panel> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** How well a mock predicted the real exam (JAMB scores or WAEC grades). */
export function MockValidationScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      if (d.validation) {   // Mock JAMB vs JAMB
        const v = d.validation; const sm = v.summary || {}; const th = sm.threshold || {};
        return (
          <>
            <Head title="Mock vs real JAMB" sub={v.meta?.mock_name} />
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Select style={{ flex: 1 }} label="Mock" value={d.selected_mock_exam_id} options={(d.exams || []).map((e: any) => ({ value: e.id, label: e.display_name }))} onChange={(x) => p.go({ mock_exam_id: x })} />
              <Select style={{ flex: 1 }} label="JAMB year" value={d.selected_year} blank="Matching" options={(d.years || []).map((y: any) => ({ value: y, label: String(y) }))} onChange={(x) => p.go({ year: x })} />
            </View>
            {!sm.matched ? <Blank icon="checkmark-done-outline" title="Nothing to compare yet" text="Needs students with both this mock and a real JAMB score." /> : (
              <>
                <Tiles hero items={[{ label: 'Students matched', value: sm.matched }, { label: 'Off by (average)', value: n1(sm.mae), sub: 'points' },
                  { label: 'Mock mean → JAMB', value: `${n1(sm.mock_mean)} → ${n1(sm.actual_mean)}`, sub: sm.bias_direction }, { label: `Called ${th.cutoff}+ right`, value: n1(th.accuracy), unit: '%', tone: th.accuracy >= 80 ? 'good' : 'mid' }]} />
                <Panel icon="analytics" title="How close" sub={`Correlation ${sm.correlation} · within 20 points: ${pct(sm.within20_pct)} · within 40: ${pct(sm.within40_pct)}`}>
                  {(v.pairs || []).map((x: any) => <Row key={`${x.student_id}-${x.year}`} left={x.name} sub={`Mock ${x.mock} → JAMB ${x.actual}`} right={<Delta v={x.actual - x.mock} goodUp={null} />} />)}
                </Panel>
                <Panel icon="git-compare" title="Did the mock call 200+ right?" sub={`Cut-off ${th.cutoff}`}>
                  <Confusion tp={th.tp} fp={th.fp} fn={th.fn} tn={th.tn} pos={`${th.cutoff}+`} neg={`Below ${th.cutoff}`} />
                  <Text style={{ color: C.slate, fontSize: 13, marginTop: 8 }}>Caught {pct(th.sensitivity)} of those who reached it · right about {pct(th.specificity)} of those who didn't · {pct(th.ppv)} of “will pass” calls came true</Text>
                </Panel>
                <Panel icon="trending-up" title="Mock to JAMB line" sub={`JAMB ≈ ${n1(sm.intercept)} + ${sm.slope} × mock · R² ${sm.r_squared}`}>
                  <Tiles items={[{ label: 'Typical error', value: n1(sm.rmse), sub: 'RMSE, points' }, { label: 'Mock too high', value: sm.over_pred ?? 0 }, { label: 'Mock too low', value: sm.under_pred ?? 0 },
                    { label: 'Average gap', value: `${sm.bias > 0 ? '+' : ''}${n1(sm.bias)}`, sub: sm.bias_ci_low != null ? `likely ${n1(sm.bias_ci_low)} to ${n1(sm.bias_ci_high)}` : undefined }]} />
                  {v.scatter?.length ? <Scatter pts={v.scatter.map((x: any) => ({ x: x.mock, y: x.actual, label: x.name }))} xl="Mock" yl="JAMB" min={0} max={400} /> : null}
                </Panel>
                {(v.per_mock || []).length > 1 ? (
                  <Panel icon="flask" title="Each mock" sub="Which mock predicted best">
                    {v.per_mock.map((x: any) => <Row key={x.number} left={x.name} sub={`${x.matched} matched · r ${x.correlation}`} right={`±${n1(x.mae)}`} />)}
                  </Panel>
                ) : null}
              </>
            )}
            {v.recommendations?.length ? <Insights items={v.recommendations} /> : null}
          </>
        );
      }
      const v = d.v || {}; const sm = v.summary || {};   // Mock WAEC vs WAEC
      return (
        <>
          <Head title="Mock vs real WAEC" sub={v.meta?.mock_name || d.exam?.display_name} />
          <Select label="WAEC year" value={d.selected_year} blank="Matching" options={(d.years || []).map((y: any) => ({ value: y, label: String(y) }))} onChange={(x) => p.go({ year: x })} />
          {!sm.matched ? <Blank icon="checkmark-done-outline" title="Nothing to compare yet" text="Needs students with both this mock and real WAEC grades." /> : (
            <>
              <Tiles items={[{ label: 'Grades compared', value: sm.matched }, { label: 'Exact grade', value: n1(sm.exact_pct), unit: '%' }, { label: 'Within one grade', value: n1(sm.within1_pct), unit: '%' },
                { label: 'Credit called right', value: n1(sm.credit_accuracy), unit: '%', tone: sm.credit_accuracy >= 80 ? 'good' : 'mid', sub: sm.bias_direction }]} />
              <Panel icon="git-compare" title="Credit calls" sub={`Correlation ${sm.correlation} · off by ${sm.grade_mae} grades on average (${sm.grade_bias > 0 ? '+' : ''}${sm.grade_bias})`}>
                <Confusion tp={0} fp={sm.credit_fp} fn={sm.credit_fn} pos="Credit" neg="No credit" only2 />
                <Text style={{ color: C.slate, fontSize: 13, marginTop: 8 }}>{sm.credit_fp} predicted a credit that didn't come · {sm.credit_fn} got a credit the mock missed. Caught {pct(sm.credit_sensitivity)} of real credits; right about {pct(sm.credit_specificity)} of non-credits.</Text>
              </Panel>
              {v.matrix ? (
                <Panel icon="grid" title="Mock grade → real grade" sub="Rows: mock grade · columns: real WAEC grade · the diagonal is an exact match">
                  <Table head={['Mock', ...(v.grade_order || [])]} first={56} col={40}
                    rows={(v.grade_order || []).filter((g: string) => v.matrix[g] && Object.values(v.matrix[g]).some(Boolean)).map((g: string) => ({ key: g, cells: [<GradeChip g={g} />, ...(v.grade_order || []).map((h: string) => {
                      const n = v.matrix[g]?.[h] || 0;
                      return <Text style={{ fontWeight: n ? '800' : '400', color: tfg(!n ? C.faint : g === h ? C.good : C.ink) }}>{n || '·'}</Text>;
                    })] }))} />
                </Panel>
              ) : null}
              <Panel icon="book" title="By subject" sub="Credit calls right · exact grades">
                {(v.subjects || []).map((x: any) => <Row key={x.subject} left={x.subject} sub={`${x.matched} compared · exact ${pct(x.exact_pct)} · within one ${pct(x.within1_pct)} · off by ${x.grade_mae} grades${x.credit_fp || x.credit_fn ? ` · ${x.credit_fp} false credit, ${x.credit_fn} missed` : ''}`} right={pct(x.credit_accuracy)} />)}
              </Panel>
            </>
          )}
          {v.recommendations?.length ? <Insights items={v.recommendations} /> : null}
        </>
      );
    }}</PageView>
  );
}

/** A 2×2 table of predicted vs real outcomes. */
function Confusion({ tp, fp, fn, tn, pos, neg, only2 }: { tp: number; fp: number; fn: number; tn?: number; pos: string; neg: string; only2?: boolean }) {
  const cell = (n: any, good: boolean, label: string) => (
    <View style={{ flex: 1, padding: 10, borderRadius: 10, backgroundColor: tbg(good ? '#ecfdf5' : '#fef2f2'), alignItems: 'center' }}>
      <Text style={{ fontSize: 22, fontWeight: '800', color: tfg(good ? C.good : C.bad) }}>{n ?? '–'}</Text>
      <Text style={{ fontSize: 11.5, color: C.slate, textAlign: 'center' }}>{label}</Text>
    </View>
  );
  return (
    <View style={{ gap: 8 }}>
      <View style={{ flexDirection: 'row', gap: 8 }}>{!only2 ? cell(tp, true, `Mock said ${pos}, it came`) : null}{cell(fp, false, `Mock said ${pos}, it didn't come`)}</View>
      <View style={{ flexDirection: 'row', gap: 8 }}>{cell(fn, false, `Mock said ${neg.toLowerCase()}, but got ${pos}`)}{!only2 ? cell(tn, true, `Mock said ${neg.toLowerCase()}, and it was`) : null}</View>
    </View>
  );
}

/** Dot plot of mock (x) against the real score (y), with the "same score" line. */
function Scatter({ pts, xl, yl, min, max }: { pts: { x: number; y: number; label?: string }[]; xl: string; yl: string; min: number; max: number }) {
  const [w, setW] = useState(0); const h = 200; const [sel, setSel] = useState<number | null>(null);
  const lo = Math.max(min, Math.floor((Math.min(...pts.map((p) => Math.min(p.x, p.y))) - 10) / 10) * 10);
  const hi = Math.min(max, Math.ceil((Math.max(...pts.map((p) => Math.max(p.x, p.y))) + 10) / 10) * 10);
  const sx = (v: number) => ((v - lo) / (hi - lo || 1)) * (w - 12) + 6; const sy = (v: number) => h - 6 - ((v - lo) / (hi - lo || 1)) * (h - 12);
  return (
    <View style={{ marginTop: 8 }}>
      <View onLayout={(e) => setW(e.nativeEvent.layout.width)} style={{ height: h, borderLeftWidth: 1, borderBottomWidth: 1, borderColor: C.line }}>
        {w ? (
          <>
            {Array.from({ length: 24 }).map((_, i) => { const v = lo + ((hi - lo) * i) / 23; return <View key={'d' + i} style={{ position: 'absolute', left: sx(v) - 1, top: sy(v) - 1, width: 2, height: 2, borderRadius: 1, backgroundColor: C.faint }} />; })}
            {pts.map((p, i) => (
              <Pressable key={i} onPress={() => setSel(sel === i ? null : i)} hitSlop={6}
                style={{ position: 'absolute', left: sx(p.x) - 6, top: sy(p.y) - 6, width: 12, height: 12, borderRadius: 6, backgroundColor: tbg(p.y >= p.x ? C.good : C.bad), opacity: sel == null || sel === i ? 0.85 : 0.3 }} />
            ))}
          </>
        ) : null}
      </View>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: 4 }}>
        <Text style={{ fontSize: 11, color: C.muted }}>{xl} {lo}–{hi} → · ↑ {yl}</Text>
        <Text style={{ fontSize: 11, color: C.muted }}>green: did better than the mock</Text>
      </View>
      {sel != null ? <Text style={{ color: C.ink, fontWeight: '700', marginTop: 4 }}>{pts[sel].label}: {xl} {pts[sel].x} → {yl} {pts[sel].y}</Text> : null}
    </View>
  );
}

const ITONE = (band?: string) => (['critical', 'weak', 'hard', 'negative'].includes(band || '') ? C.bad : ['poor', 'fair', 'marginal'].includes(band || '') ? '#d97706' : ['strong', 'excellent', 'good', 'ideal'].includes(band || '') ? C.good : C.slate);
const ICOL = (band?: string) => (['critical', 'weak', 'hard', 'negative'].includes(band || '') ? '#ef4444' : ['poor', 'fair', 'marginal'].includes(band || '') ? '#f59e0b' : ['strong', 'excellent', 'good', 'ideal'].includes(band || '') ? '#10b981' : '#94a3b8');
const plainQ = (h: string) => String(h || '').replace(/<[^>]+>/g, ' ').replace(/\[\/?[ub]\]/g, '').replace(/&nbsp;/g, ' ').replace(/\s+/g, ' ').trim();

/** Mock JAMB question analysis (online mocks): how hard each question was,
 * whether it separates strong from weak students, wrong-key suspects. */
export function MockItemsScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [view, setView] = useState('review');
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      const x = d.data || {};
      if (x.meta?.empty) return <Blank icon="help-circle-outline" title="No online answers yet" text="Question analysis needs students to sit this mock in the app or on the portal." />;
      const dist = x.distribution || {};
      const all: any[] = x.items || [];
      const pool = view === 'review' ? x.flagged || [] : view === 'blank' ? x.blank_heavy || [] : view === 'hard' ? all.filter((i) => i.diff_band === 'hard') : view === 'easy' ? all.filter((i) => i.diff_band === 'easy') : all;
      const shown = pool.filter((i: any) => !q.trim() || `${plainQ(i.text)} ${i.subject} ${i.topic} ${i.subtopic}`.toLowerCase().includes(q.trim().toLowerCase())).slice(0, 60);
      const n = (k: string) => (dist.difficulty || []).find((b: any) => b.key === k)?.count || 0;
      return (
        <>
          <Head title="Question analysis" sub={x.meta?.exam_name}
            right={<ActionMenu items={[{ icon: 'document-outline', label: 'PDF', onPress: () => download(withQuery(d.urls.export_pdf, { format: 'pdf' }), 'Question analysis') },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(withQuery(d.urls.export_excel, { format: 'excel' }), 'Question analysis') }]} />} />
          <Tiles items={(x.kpis || []).map((k: any) => ({ label: k.label, value: k.value, sub: k.sub, tone: TONE[k.tone] || '' }))} />
          {dist.difficulty?.length ? (
            <Panel icon="speedometer" title="How hard was the paper?" sub="Share of students who got each question right — most should be 30–85%">
              <StackBar parts={dist.difficulty.map((b: any) => ({ label: b.band, value: b.count, color: tfg(b.key === 'hard' ? '#ef4444' : b.key === 'ideal' ? '#10b981' : '#94a3b8') }))} />
            </Panel>
          ) : null}
          {dist.discrimination?.length ? (
            <Panel icon="scale" title="Do questions separate strong from weak?" sub="Top vs bottom 27% of scorers. Negative usually means a wrong answer key">
              <StackBar parts={dist.discrimination.map((b: any) => ({ label: b.band, value: b.count, color: tfg(ICOL(b.key)) }))} />
            </Panel>
          ) : null}
          {x.subject_mastery?.length ? <Panel icon="book" title="Subject mastery" sub="Weakest first"><HBars rows={x.subject_mastery} pctSign pm={50} label={(r: any) => r.subject} value={(r: any) => r.mastery ?? 0} sub={(r: any) => `${r.items} questions · ${r.correct}/${r.served} correct`} /></Panel> : null}
          {x.topics?.length ? <Panel icon="pricetags" title="Topics" sub="Weakest first"><HBars rows={[...x.topics].sort((a: any, b: any) => (a.mastery ?? 0) - (b.mastery ?? 0)).slice(0, 15)} pctSign pm={50}
            label={(r: any) => r.topic} value={(r: any) => r.mastery ?? 0} sub={(r: any) => `${r.subject} · ${r.items} questions`} /></Panel> : null}
          {recItems(x.recommendations).length ? <Panel icon="bulb" title="Recommendations"><Insights items={recItems(x.recommendations)} limit={4} /></Panel> : null}
          <Seg value={view} onChange={setView} options={[{ value: 'review', label: 'To review', count: x.flagged?.length || 0 }, { value: 'all', label: 'All', count: all.length },
            { value: 'hard', label: 'Too hard', count: n('hard') }, { value: 'easy', label: 'Too easy', count: n('easy') }, { value: 'blank', label: 'Often blank', count: x.blank_heavy?.length || 0 }]} />
          <Search value={q} onChange={setQ} placeholder="Search questions, subjects or topics" />
          {shown.map((it: any) => <ItemCard key={it.id} it={it} />)}
          {!shown.length ? <Blank icon="checkmark-circle-outline" title={view === 'review' ? 'Nothing needs review' : 'No question matches'} text={view === 'review' ? 'The paper behaved well.' : ''} /> : null}
          {pool.length > 60 ? <Text style={{ color: C.muted, textAlign: 'center' }}>Showing 60 of {pool.length} — search to narrow down.</Text> : null}
        </>
      );
    }}</PageView>
  );
}

function ItemCard({ it }: { it: any }) {
  const [open, setOpen] = useState(false);
  return (
    <Pressable onPress={() => setOpen(!open)} style={[s.card, it.needs_review && { borderLeftWidth: 4, borderLeftColor: tbd(it.disc_band === 'negative' ? C.bad : '#f59e0b') }]}>
      <Text style={{ color: C.ink, lineHeight: 20 }} numberOfLines={open ? undefined : 3}>{plainQ(it.text)}</Text>
      <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>{[it.subject, it.topic, it.subtopic, `key ${it.correct_option}`].filter(Boolean).join(' · ')}</Text>
      <View style={{ flexDirection: 'row', gap: 6, marginTop: 8, flexWrap: 'wrap' }}>
        <Badge text={`${it.p_value ?? '–'}% right`} tint={it.diff_band === 'hard' ? 'rose' : it.diff_band === 'ideal' ? 'green' : 'slate'} />
        <Badge text={`D ${it.discrimination ?? '–'} · ${it.disc_label || ''}`} tint={ITONE(it.disc_band) === C.bad ? 'rose' : ITONE(it.disc_band) === C.good ? 'green' : 'amber'} />
        {it.blank ? <Badge text={`${it.blank} blank${it.blank_rate != null ? ` (${it.blank_rate}%)` : ''}`} tint="slate" /> : null}
      </View>
      {open ? (
        <View style={{ marginTop: 10 }}>
          {(it.distractors || []).map((o: any) => (
            <View key={o.letter} style={{ flexDirection: 'row', alignItems: 'center', gap: 8, paddingVertical: 4 }}>
              <Text style={{ width: 18, fontWeight: '800', color: tfg(o.is_correct ? C.good : C.slate) }}>{o.letter}</Text>
              <View style={{ flex: 1 }}>
                <Text style={{ color: tfg(o.is_correct ? C.good : C.ink), fontWeight: o.is_correct ? '700' : '400', fontSize: 13 }} numberOfLines={2}>{plainQ(o.text)}{o.is_correct ? '  ✓' : ''}</Text>
                <View style={{ height: 6, backgroundColor: tbg('#f1f5f9'), borderRadius: 3, marginTop: 3 }}>
                  <View style={{ height: 6, borderRadius: 3, width: `${Math.max(o.pct || 0, 2)}%`, backgroundColor: tbg(o.is_correct ? '#10b981' : (o.pct || 0) >= 25 ? '#ef4444' : '#cbd5e1') }} />
                </View>
              </View>
              <Text style={{ width: 40, textAlign: 'right', color: C.slate, fontSize: 12 }}>{o.pct ?? 0}%</Text>
            </View>
          ))}
          <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>{it.diff_label} · {it.disc_label} discrimination · {it.served} served · {it.blank} left blank</Text>
          {(it.flags || []).map((f: any, i: number) => <Text key={i} style={{ color: tfg(f[0] === 'bad' ? C.bad : '#b45309'), fontSize: 12.5, marginTop: 4 }}>• {f[1]}</Text>)}
        </View>
      ) : null}
    </Pressable>
  );
}

/** Mock JAMB topic mastery across the cohort (online mocks). */
export function MockMasteryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/mock-jamb/mastery');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const x = d.data || {};
      if (!x.has_data) return <Blank icon="school-outline" title="No online mock answers yet" text="Topic mastery builds up as students sit Mock JAMB in the app or on the portal." />;
      const list = (rows: any[]) => <HBars rows={rows} pctSign pm={50} label={(r: any) => r.topic || r.subtopic || r.name} value={(r: any) => r.mastery ?? r.pct ?? r.accuracy} sub={(r: any) => r.subject} />;
      return (
        <>
          <Head title="Topic mastery" sub={`${x.meta?.students} students · ${x.meta?.mocks} mocks`} />
          {x.weak_topics?.length ? <Panel icon="alert-circle" title="Weakest topics" tone="warn">{list(x.weak_topics)}</Panel> : null}
          {x.weak_subtopics?.length ? <Panel icon="git-branch" title="Weakest subtopics">{list(x.weak_subtopics)}</Panel> : null}
          {x.strong_topics?.length ? <Panel icon="trophy" title="Strongest topics">{list(x.strong_topics)}</Panel> : null}
          {d.roster?.length ? (
            <Panel icon="people" title="Students">
              {d.roster.map((r: any) => <Row key={r.id || r.student_id} left={r.name} sub={r.weakest ? `Weakest: ${r.weakest}` : undefined} right={r.mastery != null ? pct(r.mastery) : undefined}
                onPress={() => navigation.navigate('MockJambStudent', { url: `/mock-jamb/student/${r.id || r.student_id}` })} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
