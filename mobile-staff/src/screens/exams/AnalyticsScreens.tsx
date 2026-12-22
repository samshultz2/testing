import React, { useMemo, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { confirm } from '../../confirm';
import { act, canWrite, download, openUrl, useSite, withQuery } from '../../site';
import { api } from '../../api';
import { ActionMenu, Badge, Banner, Blank, Head, PageView, Search, Seg, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, IconName, s, Text } from '../../ui';
import { CompareRows, Cols, Delta, GRADE_COL, HBars, Insights, LeagueRow, LineChart, n1, Panel, StackBar, Table } from '../results/charts';
import { GradeChip } from './ExternalScreens';
import { tbg, tfg, tbd } from '../../theme';

/* External-exam analytics (WAEC, NECO, JAMB and the mocks): the website's
 * analytics hub, trends, class comparison, watchlist, readiness, predictions,
 * focus areas, cutoffs, subject enrolment, the WAEC broadsheet, deeper
 * insights and university aspirations. */

const R = '/results';
const pct = (v: any) => (v == null ? '–' : `${n1(v)}%`);
const toneRate = (v: any, good = 70, mid = 50) => (v == null ? '' : v >= good ? 'good' : v >= mid ? 'mid' : 'bad');

export const STATUS: Record<string, [string, any, string]> = {
  READY: ['Ready', 'green', '#10b981'], CONDITIONAL: ['Nearly there', 'amber', '#f59e0b'], AT_RISK: ['At risk', 'rose', '#ef4444'],
  NOT_READY: ['Not ready', 'rose', '#b91c1c'], NO_DATA: ['No data yet', 'slate', '#94a3b8'],
  ON_TRACK: ['On track', 'green', '#10b981'], CLOSE: ['Close', 'amber', '#f59e0b'], OFF_TRACK: ['Off track', 'rose', '#ef4444'],
};
const LEVEL: Record<string, string> = { good: 'positive', success: 'positive', bad: 'negative', danger: 'negative', warning: 'watch', warn: 'watch', info: 'insight' };
const insight = (x: any) => ({ tone: LEVEL[x.level || x.tone] || x.tone || 'insight', title: x.title, text: x.detail || x.text || '' });

/** Links between the analytics pages. */
const LINKS: [string, string, IconName, string][] = [
  ['Hub', 'AnalyticsHub', 'analytics', `${R}/analytics`],
  ['Trends', 'ExamTrends', 'trending-up', `${R}/analytics/trends`],
  ['By class', 'ExamByClass', 'layers', `${R}/analytics/by-class`],
  ['Watchlist', 'ExamWatchlist', 'eye', `${R}/analytics/watchlist`],
  ['Readiness', 'ExamReadiness', 'school', `${R}/admission-readiness`],
  ['Predictions', 'ExamPredictions', 'sparkles', `${R}/predictions`],
  ['Focus areas', 'ExamFocus', 'locate', `${R}/predictions/focus`],
  ['Insights', 'ExamInsights', 'bulb', `${R}/analytics/insights`],
  ['Aspirations', 'ExamAspirations', 'flag', `${R}/analytics/aspirations`],
  ['WAEC broadsheet', 'WaecBroadsheet', 'grid', `${R}/waec/broadsheet`],
  ['Grade breakdown', 'GradeBreakdown', 'pie-chart', `${R}/subject-branch-breakdown`],
  ['Cut-off marks', 'ExamCutoffs', 'ribbon', `${R}/cutoffs`],
  ['Subject entries', 'SubjectEnrolment', 'list', `${R}/subject-enrolment`],
];
export function AnalyticsLinks({ navigation, here }: { navigation: any; here: string }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }} contentContainerStyle={{ gap: 6 }}>
      {LINKS.filter((l) => l[1] !== here).map(([label, screen, icon, url]) => (
        <Pressable key={screen} onPress={() => navigation.push(screen, { url })}
          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg('#fff'), borderWidth: 1, borderColor: C.line }, pressed && { opacity: 0.6 }]}>
          <Icon name={icon} size={14} color={C.brand} style={{ marginRight: 5 }} />
          <Text style={{ color: C.slate, fontWeight: '600', fontSize: 13 }}>{label}</Text>
        </Pressable>
      ))}
    </ScrollView>
  );
}

function YearPick({ years, value, onChange, label = 'Exam year', blank }: { years: any[]; value: any; onChange: (v: any) => void; label?: string; blank?: string }) {
  return <Select label={label} value={value ?? ''} blank={blank} options={(years || []).map((y: any) => ({ value: y, label: String(y) }))} onChange={onChange} style={{ flex: 1 }} />;
}

const gradeParts = (dist: Record<string, number> = {}, order = Object.keys(GRADE_COL)) => order.map((g) => ({ label: g, value: dist[g] || 0, color: tfg(GRADE_COL[g] || '#94a3b8') }));
const gradeCols = (dist: Record<string, number> = {}, order = Object.keys(GRADE_COL)) => order.map((g) => ({ label: g, value: dist[g] || 0,
  tone: ['A1', 'B2', 'B3', 'C4', 'C5', 'C6'].includes(g) ? 'good' : ['D7', 'E8'].includes(g) ? 'mid' : 'bad' }));

function Row({ left, right, sub, onPress, lead }: { left: string; right?: React.ReactNode; sub?: string; onPress?: () => void; lead?: React.ReactNode }) {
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

function GenderRows({ rows, kind }: { rows: any[]; kind: 'jamb' | 'grade' }) {
  if (!rows?.length) return null;
  return (
    <Panel icon="people" title="By gender" sub={kind === 'jamb' ? 'Mean score and share at 200+' : 'Credit and distinction rates'}>
      {rows.map((g: any) => (
        <View key={g.gender} style={{ paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
          <View style={{ flexDirection: 'row', alignItems: 'baseline' }}>
            <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{g.gender}</Text>
            <Text style={{ color: C.muted, fontSize: 12.5 }}>{kind === 'jamb' ? `${g.candidates} candidates` : `${g.entries} entries`}</Text>
          </View>
          {kind === 'jamb' ? (
            <Text style={{ color: C.slate, marginTop: 3 }}>Mean <Text style={{ fontWeight: '800' }}>{n1(g.mean_score)}</Text> · best {g.max_score} · 200+ <Text style={{ fontWeight: '800' }}>{pct(g.above_200_rate)}</Text></Text>
          ) : (
            <Text style={{ color: C.slate, marginTop: 3 }}>Credit <Text style={{ fontWeight: '800' }}>{pct(g.pass_rate)}</Text> · distinction {pct(g.distinction_rate)} · mean points {n1(g.mean_points)}</Text>
          )}
        </View>
      ))}
    </Panel>
  );
}

function GradeBoard({ st, label, gender, onSubject }: { st: any; label: string; gender?: any[]; onSubject: (s: string) => void }) {
  if (!st) return <Blank icon="ribbon-outline" title={`No ${label} results for this year`} text={`Enter ${label} results to see the analysis.`} />;
  const subj = st.subject_analysis || [];
  return (
    <>
      <Tiles items={[
        { label: 'Credit rate (A1–C6)', value: n1(st.overall_pass_rate), unit: '%', tone: toneRate(st.overall_pass_rate, 75, 60) },
        { label: 'Distinction (A1–B3)', value: n1(st.overall_distinction_rate), unit: '%' },
        st.total_students != null ? { label: 'Candidates', value: st.total_students } : null,
        st.total_results != null ? { label: 'Subject entries', value: st.total_results } : null,
      ]} />
      <Panel icon="bar-chart" title="Grade spread" sub="All subjects together">
        <Cols bars={gradeCols(st.grade_distribution)} />
        <View style={{ marginTop: 10 }}><StackBar parts={gradeParts(st.grade_distribution)} /></View>
      </Panel>
      {st.top_subjects_by_a1?.length ? (
        <Panel icon="trophy" title="Strongest subjects" sub="Share of A1s">
          <HBars rows={st.top_subjects_by_a1} pctSign pm={20} label={(r: any) => r.subject} value={(r: any) => r.a1_rate} sub={(r: any) => `${r.a1_count} A1 of ${r.total_entries}`} onRow={(r: any) => onSubject(r.subject)} />
        </Panel>
      ) : null}
      {st.most_failed_subjects?.length ? (
        <Panel icon="alert-circle" title="Most failed subjects" sub="Below a credit" tone="warn">
          {st.most_failed_subjects.map((r: any) => (
            <Row key={r.subject} left={r.subject} sub={`${r.below_credit_count} of ${r.total_entries} below credit · credit rate ${pct(r.pass_rate)}`}
              right={<Text style={{ fontWeight: '800', color: C.bad }}>{pct(r.below_credit_rate)}</Text>} onPress={() => onSubject(r.subject)} />
          ))}
        </Panel>
      ) : null}
      {subj.length ? (
        <Panel icon="book" title="Every subject" sub="Credit rate, best first">
          <HBars rows={[...subj].sort((a: any, b: any) => (b.pass_rate || 0) - (a.pass_rate || 0))} pctSign pm={60} label={(r: any) => r.subject}
            value={(r: any) => r.pass_rate} sub={(r: any) => `${r.total_entries} sat`} onRow={(r: any) => onSubject(r.subject)} />
        </Panel>
      ) : null}
      <GenderRows rows={gender || []} kind="grade" />
    </>
  );
}

/** The analytics hub: every board for one year, plus trends and comparisons. */
export function AnalyticsHubScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/analytics`);
  const d = p.data;
  const [tab, setTab] = useState('overview');
  const { notify, banner } = useNotice();
  const recompute = async () => {
    if (!(await confirm('Recompute analytics?', 'Refreshes every student\'s stored analytics and the WAEC–JAMB link. It can take a minute.', 'Recompute'))) return;
    notify('info', 'Recomputing…'); const x = await act(d.recompute_url || `${R}/analytics/recompute`);
    if (x.ok) { notify('success', x.message || 'Done'); p.refresh(); } else notify('error', x.error || 'Could not recompute');
  };
  const subj = (board: string) => (sb: string) => navigation.navigate('ExamSubject', { url: withQuery(`${R}/${board}/subject/${encodeURIComponent(sb)}`, { year: d.selected_year }) });
  return (
    <PageView p={p}>{() => {
      const j = d.jamb_stats, w = d.waec_stats, nc = d.neco_stats;
      const empty = !j && !w && !nc;
      return (
        <>
          <Head title="Exam analytics" sub={`WAEC, NECO and JAMB · ${d.selected_year}${d.analytics_refreshed_at ? ` · refreshed ${String(d.analytics_refreshed_at).slice(0, 16).replace('T', ' ')}` : ''}`}
            right={<ActionMenu items={[
              canWrite(d, 'analytics_recompute') && { icon: 'refresh', label: 'Recompute analytics', onPress: recompute },
              { heading: 'Download' },
              { icon: 'document-outline', label: 'Board pack (PDF)', onPress: () => download(withQuery(`${R}/analytics/board-pack`, { year: d.selected_year }), 'Board pack') },
              { icon: 'easel-outline', label: 'Slides (PowerPoint)', onPress: () => download(withQuery(`${R}/analytics/deck.pptx`, { year: d.selected_year }), 'Analytics slides') },
              { icon: 'grid-outline', label: 'Excel workbook', onPress: () => download(withQuery(`${R}/analytics/export`, { year: d.selected_year }), 'Analytics') },
              { icon: 'document-text-outline', label: 'CSV', onPress: () => download(withQuery(`${R}/analytics/export.csv`, { year: d.selected_year }), 'Analytics CSV') },
            ]} />} />
          <AnalyticsLinks navigation={navigation} here="AnalyticsHub" />
          {banner}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <YearPick years={d.years} value={d.selected_year} onChange={(v) => p.go({ year: v })} />
            <Select style={{ flex: 1 }} label="Compare with" value={d.compare_year ?? ''} blank="No comparison"
              options={(d.years || []).filter((y: any) => y !== d.selected_year).map((y: any) => ({ value: y, label: `vs ${y}` }))} onChange={(v) => p.go({ compare: v })} />
          </View>
          {empty ? <Blank icon="pie-chart-outline" title="No exam data for this year" text="Enter WAEC, NECO or JAMB results, or pick another year." /> : (
            <>
              <Tiles hero items={[
                j ? { label: 'JAMB mean', value: n1(j.mean_score), sub: `${j.total_students} candidates`, tone: j.mean_score >= 200 ? 'good' : j.mean_score >= 150 ? 'mid' : 'bad' } : null,
                d.cutoff ? { label: 'JAMB 200+', value: n1(d.cutoff.eligible_200_pct), unit: '%', sub: `${d.cutoff.competitive_250_pct}% at 250+`, tone: toneRate(d.cutoff.eligible_200_pct, 65, 40) } : null,
                w ? { label: 'WAEC credit rate', value: n1(w.overall_pass_rate), unit: '%', tone: toneRate(w.overall_pass_rate, 75, 60) } : null,
                nc ? { label: 'NECO credit rate', value: n1(nc.overall_pass_rate), unit: '%', tone: toneRate(nc.overall_pass_rate, 75, 60) } : null,
              ]} />
              <Seg value={tab} onChange={setTab} options={[{ value: 'overview', label: 'Summary' }, j && { value: 'jamb', label: 'JAMB' }, w && { value: 'waec', label: 'WAEC' },
                nc && { value: 'neco', label: 'NECO' }, { value: 'more', label: 'More' }].filter(Boolean) as any} />
              {tab === 'overview' ? (
                <>
                  {d.insights?.length ? <Panel icon="bulb" title="What stands out"><Insights items={d.insights.map(insight)} /></Panel> : null}
                  {d.year_compare?.metrics?.length ? (
                    <Panel icon="git-compare" title={`${d.year_compare.year} vs ${d.year_compare.compare_year}`}>
                      <CompareRows a={String(d.year_compare.compare_year)} b={String(d.year_compare.year)}
                        rows={d.year_compare.metrics.map((m: any) => ({ label: m.label, a: m.b, b: m.a, delta: m.delta, suffix: m.suffix || '', goodUp: m.improved == null ? null : (m.delta > 0) === m.improved }))} />
                    </Panel>
                  ) : null}
                  {(d.yoy?.waec_trends?.length > 1 || d.yoy?.jamb_trends?.length > 1 || d.neco_yoy?.length > 1) ? (
                    <Panel icon="trending-up" title="Year on year" sub="Credit rates and 200+ share">
                      <YoY yoy={d.yoy} neco={d.neco_yoy} />
                    </Panel>
                  ) : null}
                  {d.projection ? (
                    <View style={[s.card, { backgroundColor: C.brand }]}>
                      <Text style={{ color: tfg('#e0e7ff'), fontSize: 13 }}>Projected JAMB mean for {d.projection.next_year}</Text>
                      <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 34, marginTop: 2 }}>{n1(d.projection.projected_mean)}</Text>
                      <Text style={{ color: tfg('#e0e7ff'), fontSize: 13 }}>Likely {n1(d.projection.low)}–{n1(d.projection.high)} · {d.projection.direction === 'up' ? 'trending up' : d.projection.direction === 'down' ? 'trending down' : 'flat'} ({d.projection.slope_per_year}/yr) · confidence {d.projection.confidence}</Text>
                      <Text style={{ color: tfg('#c7d2fe'), fontSize: 11.5, marginTop: 8 }}>A straight-line projection from past years: a guide, not a guarantee.</Text>
                    </View>
                  ) : null}
                  {d.subject_scorecard?.length ? (
                    <Panel icon="clipboard" title="Subject scorecard" sub={`${d.scorecard_summary?.strong || 0} strong · ${d.scorecard_summary?.watch || 0} to watch · ${d.scorecard_summary?.weak || 0} weak`}>
                      {d.subject_scorecard.map((r: any) => (
                        <Row key={r.subject} left={r.subject} onPress={() => subj('waec')(r.subject)}
                          sub={[r.waec_entries ? `WAEC credit ${pct(r.waec_pass_rate)}, A1 ${pct(r.waec_a1_rate)}` : null, r.jamb_count ? `JAMB mean ${n1(r.jamb_mean)}` : null,
                            r.teachers?.length ? r.teachers.join(', ') : null].filter(Boolean).join(' · ')}
                          right={<Badge text={r.flag === 'strong' ? 'Strong' : r.flag === 'weak' ? 'Weak' : 'Watch'} tint={r.flag === 'strong' ? 'green' : r.flag === 'weak' ? 'rose' : 'amber'} />} />
                      ))}
                    </Panel>
                  ) : null}
                </>
              ) : null}
              {tab === 'jamb' && j ? (
                <>
                  <Tiles items={[{ label: 'Median', value: n1(j.median_score) }, { label: 'Spread (SD)', value: n1(j.std_deviation) },
                    { label: 'Highest', value: j.max_score, tone: 'good' }, { label: 'Lowest', value: j.min_score, tone: 'bad' },
                    { label: '200 or more', value: j.above_200 }, { label: '300 or more', value: j.above_300 }]} />
                  <Panel icon="bar-chart" title="Score spread" sub="Candidates in each band">
                    <Cols bars={Object.entries(j.distribution || {}).map(([k, v]: any) => ({ label: k.replace('-', '–'), value: v, tone: parseInt(k, 10) >= 250 ? 'good' : parseInt(k, 10) >= 200 ? 'mid' : 'bad' }))} />
                  </Panel>
                  {d.cutoff ? (
                    <Panel icon="school" title="University eligibility">
                      <HBars rows={[{ l: '200+ (most universities)', v: d.cutoff.eligible_200_pct, n: d.cutoff.eligible_200 }, { l: '250+ (competitive courses)', v: d.cutoff.competitive_250_pct, n: d.cutoff.competitive_250 },
                        { l: '300+ (medicine, law…)', v: d.cutoff.elite_300_pct, n: d.cutoff.elite_300 }]} pctSign pm={40} label={(r) => r.l} value={(r) => r.v} sub={(r) => `${r.n}`} />
                    </Panel>
                  ) : null}
                  {(d.jamb_subjects?.length || j.subject_analysis?.length) ? (
                    <Panel icon="book" title="Subject averages" sub="Out of 100">
                      <HBars rows={d.jamb_subjects?.length ? d.jamb_subjects : j.subject_analysis} pm={50} label={(r: any) => r.subject} value={(r: any) => r.average ?? r.mean_score}
                        sub={(r: any) => `${r.count} sat · ${r.min}–${r.max ?? r.max_score}`} onRow={(r: any) => navigation.navigate('ExamSubject', { url: withQuery(`${R}/jamb/subject/${encodeURIComponent(r.subject)}`, { year: d.selected_year }) })} />
                    </Panel>
                  ) : null}
                  {j.top_10?.length ? (
                    <Panel icon="trophy" title="Top candidates">
                      {j.top_10.map((r: any, i: number) => (
                        <LeagueRow key={r.student_id} rank={i + 1} title={r.student_name} value={r.score / 4} pm={50} pill={`${r.score}`} pillTone="good"
                          onPress={() => navigation.navigate('JambStudent', { url: `${R}/jamb/student/${r.student_id}` })} />
                      ))}
                    </Panel>
                  ) : null}
                  <GenderRows rows={d.jamb_gender_stats} kind="jamb" />
                </>
              ) : null}
              {tab === 'waec' ? <GradeBoard st={w} label="WAEC" gender={d.waec_gender_stats} onSubject={subj('waec')} /> : null}
              {tab === 'neco' ? <GradeBoard st={nc} label="NECO" gender={d.neco_gender_stats} onSubject={subj('neco')} /> : null}
              {tab === 'more' ? <HubMore d={d} navigation={navigation} /> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

function YoY({ yoy, neco }: { yoy: any; neco?: any[] }) {
  const years = Array.from(new Set([...(yoy?.waec_trends || []), ...(yoy?.jamb_trends || []), ...(neco || [])].map((r: any) => r.year))).sort();
  const at = (rows: any[] | undefined, k: string) => years.map((y) => rows?.find((r: any) => r.year === y)?.[k] ?? null);
  const series = [
    yoy?.waec_trends?.length ? { name: 'WAEC credit %', values: at(yoy.waec_trends, 'pass_rate'), color: tfg('#6366f1') } : null,
    neco?.length ? { name: 'NECO credit %', values: at(neco, 'pass_rate'), color: tfg('#0ea5e9') } : null,
    yoy?.jamb_trends?.length ? { name: 'JAMB 200+ %', values: at(yoy.jamb_trends, 'above_200_rate'), color: tfg('#10b981') } : null,
  ].filter(Boolean) as any[];
  return (
    <>
      <LineChart labels={years.map(String)} series={series} suffix="%" min={0} max={100} />
      {yoy?.jamb_trends?.length > 1 ? (
        <View style={{ marginTop: 14 }}>
          <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 2 }}>JAMB mean score</Text>
          <LineChart labels={yoy.jamb_trends.map((r: any) => String(r.year))} series={[{ values: yoy.jamb_trends.map((r: any) => r.mean_score), color: tfg('#10b981') }]} height={110} />
        </View>
      ) : null}
    </>
  );
}

function HubMore({ d, navigation }: { d: any; navigation: any }) {
  const wn = d.waec_vs_neco;
  return (
    <>
      <Panel icon="warning" title="At-risk register" sub="From the risk engine">
        {d.at_risk?.length ? d.at_risk.map((r: any) => (
          <Row key={r.student_id} left={r.student_name} sub={(r.risk_factors || []).slice(0, 2).join('; ')} lead={<Avatar name={r.student_name} size={34} />}
            right={<Badge text={`${r.risk_level} · ${n1(r.overall_risk_score)}`} tint={r.risk_level === 'RED' ? 'rose' : 'amber'} />}
            onPress={() => navigation.navigate('ExamPrediction', { url: `${R}/predictions/student/${r.student_id}` })} />
        )) : <Text style={{ color: C.muted }}>No one on the register. The live watchlist works from mock results.</Text>}
        <Pressable onPress={() => navigation.push('ExamWatchlist', { url: `${R}/analytics/watchlist` })} style={{ paddingTop: 10 }}>
          <Text style={{ color: C.brand, fontWeight: '700' }}>Open the live watchlist →</Text>
        </Pressable>
      </Panel>
      {d.class_compare?.length ? (
        <Panel icon="layers" title="By class arm">
          <Table head={['Arm', 'JAMB', 'JAMB mean', 'WAEC', 'WAEC credit', 'NECO credit']} col={78}
            rows={d.class_compare.map((c: any) => ({ cells: [c.arm, c.jamb_count, c.jamb_count ? n1(c.jamb_mean) : '–', c.waec_entries, pct(c.waec_pass_rate), pct(c.neco_pass_rate)] }))} />
        </Panel>
      ) : null}
      {d.branch_compare?.length ? (
        <Panel icon="git-branch" title="By branch" sub="Ranked by JAMB mean">
          {d.branch_compare.map((r: any, i: number) => (
            <LeagueRow key={r.id} rank={i + 1} title={r.label} value={r.metrics.waec_pass_rate} pm={60}
              sub={`JAMB mean ${n1(r.metrics.jamb_mean)} · 200+ ${pct(r.metrics.above_200_pct)} · WAEC credit ${pct(r.metrics.waec_pass_rate)}`} />
          ))}
        </Panel>
      ) : null}
      {wn && (wn.waec_candidates || wn.neco_candidates) ? (
        <Panel icon="git-compare" title="WAEC vs NECO" sub="5 credits incl. English and Maths">
          <Tiles items={[{ label: 'WAEC', value: n1(wn.waec_ok_pct), unit: '%', sub: `${wn.waec_ok} of ${wn.waec_candidates}` }, { label: 'NECO', value: n1(wn.neco_ok_pct), unit: '%', sub: `${wn.neco_ok} of ${wn.neco_candidates}` },
            { label: 'Combined', value: n1(wn.combined_ok_pct), unit: '%', sub: 'using both sittings', tone: 'good' }]} />
          {wn.head_to_head?.pairs ? (
            <>
              <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 6 }}>Same student, same subject ({wn.head_to_head.pairs} pairs)</Text>
              <StackBar parts={[{ label: 'WAEC better', value: wn.head_to_head.waec_better, color: tfg('#6366f1') }, { label: 'Same', value: wn.head_to_head.same, color: tfg('#cbd5e1') },
                { label: 'NECO better', value: wn.head_to_head.neco_better, color: tfg('#0ea5e9') }]} />
            </>
          ) : null}
          {wn.subjects?.length ? (
            <View style={{ marginTop: 12 }}>
              <CompareRows a="NECO" b="WAEC" rows={wn.subjects.map((x: any) => ({ label: x.subject, a: x.neco?.credit_rate, b: x.waec?.credit_rate, suffix: '%', goodUp: null }))} />
            </View>
          ) : null}
        </Panel>
      ) : null}
      {d.internal_corr ? (
        <Panel icon="link" title="Term average and JAMB" sub={`${d.internal_corr.n} students`}>
          <Tiles items={[{ label: 'Correlation (r)', value: d.internal_corr.r }, { label: 'Mean term average', value: n1(d.internal_corr.mean_internal) }, { label: 'Mean JAMB', value: n1(d.internal_corr.mean_jamb) }]} />
        </Panel>
      ) : null}
      {d.attendance_corr && d.attendance_corr.coefficient != null ? (
        <Panel icon="checkmark-done" title="Attendance and JAMB">
          <Text style={{ color: C.slate, lineHeight: 20 }}>Across {d.attendance_corr.n} SSS3 students, attendance and JAMB score have a correlation of <Text style={{ fontWeight: '800' }}>{d.attendance_corr.coefficient}</Text> ({d.attendance_corr.strength}).</Text>
        </Panel>
      ) : null}
      <Panel icon="flask" title="Mock JAMB progression" sub="This session's mocks">
        {d.mock_trend?.length ? (
          <>
            <LineChart labels={d.mock_trend.map((m: any) => m.label)} series={[{ values: d.mock_trend.map((m: any) => m.average) }]} />
            {d.mock_trend.map((m: any) => <Row key={m.label} left={m.label} sub={`${m.students} students · 200+ ${pct(m.above_200_pct)}`} right={n1(m.average)} />)}
          </>
        ) : <Text style={{ color: C.muted }}>No Mock JAMB results this session yet.</Text>}
      </Panel>
      <Panel icon="clipboard" title="Mock WAEC progression" sub="Average credits per student">
        {d.mock_waec_trend?.length ? (
          <>
            <LineChart labels={d.mock_waec_trend.map((m: any) => m.label)} series={[{ values: d.mock_waec_trend.map((m: any) => m.avg_credits), color: tfg('#10b981') }]} />
            {d.mock_waec_trend.map((m: any) => <Row key={m.label} left={m.label} sub={`${m.students} students · 5+ credits ${pct(m.with_5_credits_pct)}`} right={n1(m.avg_credits)} />)}
          </>
        ) : <Text style={{ color: C.muted }}>No Mock WAEC results this session yet.</Text>}
      </Panel>
      {d.waec_subject_gains?.subjects?.length ? (
        <Panel icon="trending-up" title="Mock WAEC subject gains" sub={`${d.waec_subject_gains.first_exam} → ${d.waec_subject_gains.latest_exam}`}>
          {d.waec_subject_gains.subjects.map((r: any) => <Row key={r.subject} left={r.subject} sub={`${n1(r.first)} → ${n1(r.latest)}`} right={<Delta v={r.gain} />} />)}
        </Panel>
      ) : null}
    </>
  );
}

/** Year-on-year trends for any board (or the mocks), with two years compared. */
export function ExamTrendsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/analytics/trends`);
  const d = p.data;
  const [tab, setTab] = useState('compare');
  return (
    <PageView p={p}>{() => {
      const t = d.t || {};
      const lab = (y: any) => t.labels?.[y] ?? String(y);
      if (t.empty || !t.A) return (
        <>
          <Head title="Exam trends" sub="Year on year" />
          <BoardChips t={t} p={p} />
          <Blank icon="trending-up-outline" title="Not enough results yet" text="Trends need results from at least one year (or mock) for this exam." />
        </>
      );
      const groups = Array.from(new Set((t.compare || []).map((c: any) => c.group)));
      return (
        <>
          <Head title="Exam trends" sub={`${t.label} · ${lab(t.year_a)} vs ${lab(t.year_b)}`} />
          <AnalyticsLinks navigation={navigation} here="ExamTrends" />
          <BoardChips t={t} p={p} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="From" value={t.year_a} options={(t.years || []).map((y: any) => ({ value: y, label: lab(y) }))} onChange={(v) => p.go({ exam: t.key, a: v, b: t.year_b })} />
            <Select style={{ flex: 1 }} label="To" value={t.year_b} options={(t.years || []).map((y: any) => ({ value: y, label: lab(y) }))} onChange={(v) => p.go({ exam: t.key, a: t.year_a, b: v })} />
          </View>
          {t.verdict?.head ? (
            <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
              <View style={{ flex: 1 }}>
                <Text style={{ color: C.muted, fontSize: 13 }}>{t.verdict.head.label}</Text>
                <Text style={{ fontFamily: F.head, fontSize: 26, color: C.ink }}>{n1(t.verdict.head.b)}{t.verdict.head.unit}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>was {n1(t.verdict.head.a)}{t.verdict.head.unit} in {lab(t.year_a)}{t.verdict.head.sig?.label ? ` · ${t.verdict.head.sig.label}` : ''}</Text>
              </View>
              <Delta v={t.verdict.head.delta} suffix={t.verdict.head.unit} goodUp={t.verdict.head.good_up} />
            </View>
          ) : null}
          {t.actions?.length ? <Insights items={t.actions.map((a: any) => ({ tone: LEVEL[a[0]] || 'insight', title: a[2], text: a[3] }))} limit={3} /> : null}
          <Seg value={tab} onChange={setTab} options={[{ value: 'compare', label: 'Measures' }, { value: 'subjects', label: 'Subjects', count: t.subjects?.length }, { value: 'history', label: 'History' }]} />
          {tab === 'compare' ? groups.map((g: any) => (
            <Panel key={g} icon="stats-chart" title={g}>
              <CompareRows a={lab(t.year_a)} b={lab(t.year_b)} rows={t.compare.filter((c: any) => c.group === g).map((c: any) => ({
                label: c.label, sub: c.sig?.label && !c.sig.real ? c.sig.label : c.help && c.help !== c.label ? c.help : undefined,
                a: c.a, b: c.b, delta: c.delta, suffix: c.unit, goodUp: c.good_up }))} />
            </Panel>
          )) : null}
          {tab === 'compare' && t.grade_shift?.length ? (
            <Panel icon="bar-chart" title="Grade shift" sub={`Share of entries, ${lab(t.year_a)} → ${lab(t.year_b)}`}>
              <CompareRows a={lab(t.year_a)} b={lab(t.year_b)} rows={t.grade_shift.map((g: any) => ({ label: g.grade, a: g.a, b: g.b, suffix: '%', goodUp: g.kind === 'fail' || g.kind === 'pass' ? false : true }))} />
            </Panel>
          ) : null}
          {tab === 'subjects' ? (
            <Panel icon="book" title="Subjects" sub={`${t.kind === 'grade' ? 'Credit rate' : 'Mean'}, ${lab(t.year_a)} → ${lab(t.year_b)}`}>
              <CompareRows a={lab(t.year_a)} b={lab(t.year_b)} rows={[...(t.subjects || [])].sort((x: any, y: any) => (x.delta ?? 0) - (y.delta ?? 0)).map((x: any) => ({
                label: x.subject + (x.core ? ' ★' : ''), sub: x.sig && x.sig !== 'Real change' ? x.sig : undefined, a: x.a, b: x.b, delta: x.delta, suffix: t.kind === 'grade' ? '%' : '', goodUp: true }))} />
            </Panel>
          ) : null}
          {tab === 'history' ? (
            <>
              {(t.compare || []).filter((c: any) => c.series?.length > 1 && c.unit === '%').slice(0, 6).map((c: any) => (
                <Panel key={c.key} icon="trending-up" title={c.label} sub={c.best ? `Best: ${lab(c.best[0])} (${n1(c.best[1])}%)` : undefined}>
                  <LineChart labels={c.series.map((x: any) => lab(x[0]))} series={[{ values: c.series.map((x: any) => x[1]) }]} suffix="%" />
                </Panel>
              ))}
              {t.counts ? (
                <Panel icon="people" title="Candidates each year">
                  <Cols bars={Object.entries(t.counts).map(([y, n]: any) => ({ label: lab(y), value: n, tone: 'n' }))} />
                </Panel>
              ) : null}
            </>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

function BoardChips({ t, p }: { t: any; p: any }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }} contentContainerStyle={{ gap: 6 }}>
      {(t.exams || []).map(([k, l]: any) => (
        <Pressable key={k} onPress={() => p.go({ exam: k, a: '', b: '' })} style={{ paddingHorizontal: 13, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(t.key === k ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(t.key === k ? C.brand : C.line) }}>
          <Text style={{ color: tfg(t.key === k ? '#fff' : C.slate), fontWeight: '600' }}>{l}</Text>
        </Pressable>
      ))}
    </ScrollView>
  );
}

/** Class arms side by side for one year. */
export function ExamByClassScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/analytics/by-class`);
  const d = p.data;
  const [sort, setSort] = useState('credit_rate');
  return (
    <PageView p={p}>{() => {
      const x = d.data || {}; const u = [...(x.units || [])].sort((a: any, b: any) => (b[sort] ?? -1) - (a[sort] ?? -1));
      return (
        <>
          <Head title="By class" sub={`WAEC and JAMB by arm · ${d.selected_year}`}
            right={<ActionMenu items={[{ icon: 'grid-outline', label: 'Excel', onPress: () => download(withQuery(`${R}/analytics/by-class/export`, { year: d.selected_year }), 'By class') }]} />} />
          <AnalyticsLinks navigation={navigation} here="ExamByClass" />
          <YearPick years={d.years} value={d.selected_year} onChange={(v) => p.go({ year: v })} />
          {!u.length ? <Blank icon="layers-outline" title="No arms to compare" text="Results need students placed in classes for this year." /> : (
            <>
              <Tiles hero items={[{ label: 'Arms', value: x.summary?.arms }, { label: 'Candidates', value: x.summary?.candidates }, { label: 'JAMB mean', value: n1(x.summary?.jamb_mean) }]} />
              {x.recommendations?.length ? <Insights items={x.recommendations} /> : null}
              <Select label="Rank by" value={sort} onChange={setSort} options={[{ value: 'credit_rate', label: 'WAEC credit rate' }, { value: 'five_core_rate', label: '5 credits incl. Eng & Maths' },
                { value: 'distinction_rate', label: 'Distinction rate' }, { value: 'jamb_mean', label: 'JAMB mean' }, { value: 'jamb_above_rate', label: `JAMB ${x.summary?.cutoff || 200}+` }]} />
              {u.map((r: any, i: number) => (
                <View key={r.label} style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                    <Text style={{ fontWeight: '800', color: tfg(i === 0 ? '#f59e0b' : C.faint), width: 24 }}>{i + 1}</Text>
                    <Text style={{ flex: 1, fontWeight: '800', color: C.ink, fontSize: 16 }}>{r.label}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.students} students</Text>
                  </View>
                  <HBars rows={[{ l: 'WAEC credit rate', v: r.credit_rate }, { l: '5 credits incl. Eng & Maths', v: r.five_core_rate }, { l: 'Distinctions', v: r.distinction_rate },
                    { l: `JAMB ${x.summary?.cutoff || 200}+`, v: r.jamb_above_rate }]} pctSign pm={50} label={(z) => z.l} value={(z) => z.v} />
                  <Text style={{ color: C.slate, marginTop: 6 }}>JAMB mean <Text style={{ fontWeight: '800' }}>{n1(r.jamb_mean)}</Text> · {r.jamb_candidates} candidates</Text>
                </View>
              ))}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

function StatusBar({ counts, total }: { counts: Record<string, number>; total?: number }) {
  const keys = ['READY', 'CONDITIONAL', 'AT_RISK', 'NOT_READY', 'NO_DATA'].filter((k) => counts?.[k] != null);
  return <StackBar parts={keys.map((k) => ({ label: STATUS[k][0], value: counts[k] || 0, color: tfg(STATUS[k][2]) }))} />;
}

/** Live watchlist: SSS3 candidates off track, by blocker and by class. */
export function ExamWatchlistScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/analytics/watchlist`);
  const d = p.data;
  const [view, setView] = useState('groups');
  return (
    <PageView p={p}>{() => {
      const x = d.data || {};
      const open = (id: number) => navigation.navigate('ExamPrediction', { url: `${R}/predictions/student/${id}` });
      const person = (m: any) => (
        <Row key={m.student_id} left={m.name} lead={<Avatar name={m.name} size={34} />} onPress={() => open(m.student_id)}
          sub={[m.class, m.blockers?.join('; '), m.jamb_score != null ? `JAMB ${m.jamb_score}` : null, m.waec_credits != null ? `${m.waec_credits} credits` : null].filter(Boolean).join(' · ')}
          right={<Badge text={STATUS[m.status]?.[0] || m.status} tint={STATUS[m.status]?.[1] || 'slate'} />} />
      );
      return (
        <>
          <Head title="Watchlist" sub="SSS3 candidates off track for admission" />
          <AnalyticsLinks navigation={navigation} here="ExamWatchlist" />
          <Tiles hero items={[{ label: 'Assessed', value: x.assessed }, { label: 'Ready', value: x.all_counts?.READY ?? 0, tone: 'good' },
            { label: 'Need help', value: (x.all_counts?.CONDITIONAL || 0) + (x.all_counts?.AT_RISK || 0) + (x.all_counts?.NOT_READY || 0), tone: 'bad' },
            { label: 'Credit Eng & Maths', value: n1(x.projected?.core_pct), unit: '%', sub: 'projected' }]} />
          {x.all_counts ? <View style={s.card}><StatusBar counts={x.all_counts} /></View> : null}
          <Seg value={view} onChange={setView} options={[{ value: 'groups', label: 'By problem', count: x.groups?.length }, { value: 'classes', label: 'By class', count: x.by_class?.length }]} />
          {view === 'groups' ? (x.groups?.length ? x.groups.map((g: any) => (
            <Panel key={g.key} icon="medkit" title={`${g.title} (${g.members.length})`} sub={g.why}>{g.members.map(person)}</Panel>
          )) : <Blank icon="happy-outline" title="Nobody off track" text="Every assessed candidate is on course on current results." />) : null}
          {view === 'classes' ? (
            <>
              {(x.classes || []).map((c: any) => (
                <View key={c.class} style={s.card}>
                  <Text style={{ fontWeight: '800', color: C.ink, marginBottom: 8 }}>{c.class} · {c.total} students</Text>
                  <StatusBar counts={c} />
                </View>
              ))}
              {(x.by_class || []).map((c: any) => <Panel key={c.class} icon="people" title={`${c.class}: ${c.count} to watch`}>{c.students.map(person)}</Panel>)}
            </>
          ) : null}
          {x.no_data?.length ? <Panel icon="help-circle" title="No exam signal yet" sub="No mock or real result to project from">{x.no_data.map(person)}</Panel> : null}
        </>
      );
    }}</PageView>
  );
}

function ReadinessRow({ r, onPress }: { r: any; onPress: () => void }) {
  const rd = r.readiness || {}; const st = r.student || {};
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [s.card, { paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Avatar name={st.name} size={36} />
        <View style={{ flex: 1, marginLeft: 10 }}>
          <Text style={{ fontWeight: '700', color: C.ink }}>{st.name}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>{st.student_id}{rd.target_course ? ` · wants ${rd.target_course}` : ''}</Text>
        </View>
        <Badge text={STATUS[rd.status]?.[0] || rd.status} tint={STATUS[rd.status]?.[1] || 'slate'} />
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8, gap: 12 }}>
        {rd.jamb?.score != null ? <Text style={{ color: C.slate, fontSize: 13 }}>JAMB <Text style={{ fontWeight: '800' }}>{rd.jamb.score}</Text> {rd.jamb.source === 'actual' ? '' : '(projected)'}</Text> : null}
        {rd.waec?.credits != null ? <Text style={{ color: C.slate, fontSize: 13 }}>Credits <Text style={{ fontWeight: '800' }}>{rd.waec.credits}</Text>{rd.waec.missing_core?.length ? ` · no ${rd.waec.missing_core.join(', ')}` : ''}</Text> : null}
        {rd.aggregate?.aggregate != null ? <Text style={{ color: C.slate, fontSize: 13 }}>Aggregate <Text style={{ fontWeight: '800' }}>{n1(rd.aggregate.aggregate)}</Text></Text> : null}
      </View>
      {rd.blockers?.length ? <Text style={{ color: C.bad, fontSize: 12.5, marginTop: 4 }}>{rd.blockers.join(' · ')}</Text> : null}
    </Pressable>
  );
}

/** Admission readiness (funnel) and the readiness checklist. */
export function ExamReadinessScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/admission-readiness`);
  const d = p.data;
  const [only, setOnly] = useState('all');
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      if (d.groups) return (   // /results/readiness: what each student still needs
        <>
          <Head title="Readiness checklist" sub={`${d.ready} of ${d.total} have everything`} />
          <AnalyticsLinks navigation={navigation} here="ExamReadiness" />
          {d.groups.map((g: any) => (
            <Panel key={g.key} icon="list" title={`${g.title} (${g.students.length})`}>
              {g.students.map((st: any) => <Row key={st.id} left={st.full_name} sub={st.student_id} lead={<Avatar name={st.full_name} size={32} />}
                onPress={() => navigation.navigate('ExamPrediction', { url: `${R}/predictions/student/${st.id}` })} />)}
            </Panel>
          ))}
        </>
      );
      const f = d.funnel || {};
      const rows = (d.rows || f.rows || []).filter((r: any) => (only === 'all' || r.readiness?.status === only)
        && (!q.trim() || `${r.student?.name} ${r.student?.student_id}`.toLowerCase().includes(q.trim().toLowerCase())));
      return (
        <>
          <Head title="Admission readiness" sub={`${d.active_session?.name || ''} · ${f.assessed || 0} assessed`} />
          <AnalyticsLinks navigation={navigation} here="ExamReadiness" />
          <Tiles hero items={[{ label: 'Ready', value: f.counts?.READY ?? 0, tone: 'good' }, { label: 'JAMB on track', value: n1(f.projected_jamb_ok_pct), unit: '%' },
            { label: '5 credits incl. Eng & Maths', value: n1(f.projected_5_incl_core_pct), unit: '%' }, { label: 'Both', value: n1(f.projected_both_pct), unit: '%', tone: toneRate(f.projected_both_pct) }]} />
          {f.counts ? <View style={s.card}><StatusBar counts={f.counts} /></View> : null}
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
            {['all', 'READY', 'CONDITIONAL', 'AT_RISK', 'NOT_READY', 'NO_DATA'].map((k) => (
              <Pressable key={k} onPress={() => setOnly(k)} style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(only === k ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(only === k ? C.brand : C.line) }}>
                <Text style={{ color: tfg(only === k ? '#fff' : C.slate), fontWeight: '600' }}>{k === 'all' ? 'Everyone' : `${STATUS[k][0]} ${f.counts?.[k] ?? 0}`}</Text>
              </Pressable>
            ))}
          </ScrollView>
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          {rows.map((r: any) => <ReadinessRow key={r.student?.id} r={r} onPress={() => navigation.navigate('ExamPrediction', { url: `${R}/predictions/student/${r.student.id}` })} />)}
          {!rows.length ? <Blank icon="school-outline" title="No students here" text="Change the filter to see more." /> : null}
          <Pressable onPress={() => navigation.push('ExamReadiness', { url: `${R}/readiness` })} style={{ paddingVertical: 10, marginBottom: 10 }}>
            <Text style={{ color: C.brand, fontWeight: '700' }}>What each student still needs (checklist) →</Text>
          </Pressable>
        </>
      );
    }}</PageView>
  );
}

/** Cohort predictions: projected JAMB and WAEC outcome for every SSS3 student. */
export function ExamPredictionsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/predictions`);
  const d = p.data;
  const [q, setQ] = useState('');
  const [only, setOnly] = useState('all');
  return (
    <PageView p={p}>{() => {
      const o = d.outlook || {}; const c = d.cohort || {};
      const rows = (d.pred_rows || []).filter((r: any) => (only === 'all' || r.readiness?.status === only) && (!q.trim() || r.student?.name?.toLowerCase().includes(q.trim().toLowerCase())));
      return (
        <>
          <Head title="Predictions" sub="Projected JAMB and WAEC outcomes"
            right={<ActionMenu items={[canWrite(d, 'predictions_config') && { icon: 'options-outline', label: 'WAEC forecast engine', onPress: () => navigation.navigate('WaecModel', { url: d.waec_model_url || `${R}/predictions/waec-model` }) }]} />} />
          <AnalyticsLinks navigation={navigation} here="ExamPredictions" />
          <Tiles hero items={[{ label: 'Projected JAMB mean', value: n1(o.projected_mean), tone: (o.projected_mean || 0) >= 200 ? 'good' : 'mid' },
            { label: 'Confidence', value: o.mean_confidence ?? '–', unit: '%', sub: `${o.confidence?.high || 0} high · ${o.confidence?.low || 0} low` },
            { label: 'Ready', value: c.counts?.READY ?? 0, sub: `of ${c.assessed || 0}`, tone: 'good' }, { label: 'Both on track', value: n1(c.projected_both_pct), unit: '%' }]} />
          {o.bands?.length ? (
            <Panel icon="bar-chart" title="Projected JAMB bands">
              <Cols bars={o.bands.map((b: any) => ({ label: b.label, value: b.count, tone: b.key === 'below_180' ? 'bad' : b.key === '180_199' ? 'mid' : 'good' }))} />
            </Panel>
          ) : null}
          {d.calibration?.jamb?.n || d.calibration?.waec?.n ? (
            <Panel icon="checkmark-done" title="How accurate past predictions were">
              {d.calibration.jamb?.n ? <Text style={{ color: C.slate }}>JAMB: off by {n1(d.calibration.jamb.mae)} points on average ({d.calibration.jamb.n} students)</Text> : null}
              {d.calibration.waec?.n ? <Text style={{ color: C.slate, marginTop: 4 }}>WAEC: {n1(d.calibration.waec.accuracy ?? d.calibration.waec.hit_rate)}% right ({d.calibration.waec.n} students)</Text> : null}
            </Panel>
          ) : null}
          {c.assessed ? (
            <Panel icon="people" title="Projected for this cohort" sub={`${c.assessed} SSS3 students assessed`}>
              <HBars rows={[{ l: 'JAMB 200+ (or their target)', v: c.projected_jamb_ok_pct, n: c.projected_jamb_ok }, { l: '5 credits incl. English & Maths', v: c.projected_5_incl_core_pct, n: c.projected_5_incl_core },
                { l: 'Both', v: c.projected_both_pct, n: c.projected_both }]} max={100} pctSign label={(r: any) => r.l} value={(r: any) => r.v ?? 0} sub={(r: any) => `${r.n ?? 0} students`} />
            </Panel>
          ) : null}
          {d.correlation_data?.range_analysis?.length ? (
            <Panel icon="git-compare" title="Mock score vs real WAEC grade" sub={`${d.correlation_data.total_comparisons} subject results · ${d.correlation_data.unique_students} students`}>
              {d.correlation_data.range_analysis.map((r: any) => {
                const dist = Object.entries(r.grade_distribution || {}).sort((a: any, b: any) => (a[0] > b[0] ? 1 : -1));
                return (
                  <View key={r.mock_range} style={{ marginBottom: 10 }}>
                    <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginBottom: 4 }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>Mock {r.mock_range}%</Text>
                      <Text style={{ color: C.slate, fontSize: 12 }}>mostly {r.most_common_grade} · avg {n1(r.avg_waec_points)} pts · {r.sample_size}</Text>
                    </View>
                    <StackBar parts={dist.map(([g, v]: any) => ({ label: g, value: v, color: tfg(GRADE_COL[g] || '#94a3b8') }))} />
                  </View>
                );
              })}
            </Panel>
          ) : null}
          <Select label="Show" value={only} onChange={setOnly} options={[{ value: 'all', label: 'Everyone' }, ...['READY', 'CONDITIONAL', 'AT_RISK', 'NOT_READY', 'NO_DATA'].map((k) => ({ value: k, label: `${STATUS[k][0]} (${c.counts?.[k] ?? 0})` }))]} />
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          {rows.map((r: any) => <ReadinessRow key={r.student?.id} r={r} onPress={() => navigation.navigate('ExamPrediction', { url: `${R}/predictions/student/${r.student.id}` })} />)}
          {!rows.length ? <Blank icon="sparkles-outline" title="No students" text="Predictions use mock and real exam results for SSS3." /> : null}
        </>
      );
    }}</PageView>
  );
}

const ENGINE: Record<string, string> = {
  auto: 'Recommended — picks the best engine per subject by data volume and cross-checked accuracy.',
  prior: 'Always use the standard WASSCE boundaries with uncertainty (ignores history).',
  bins: 'Always use the past grade spread of similar-scoring students.',
  model: 'Always use the trained model (only useful once trained).',
};

/** WAEC grade forecast engine: pick the engine and retrain the models. */
export function WaecModelScreen({ route }: any) {
  const p = useSite(route.params?.url || `${R}/predictions/waec-model`);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState('');
  const post = async (fields: any, label: string) => {
    setBusy(label); const r = await act(`${R}/predictions/waec-model`, fields); setBusy('');
    if (r.ok) { notify('success', r.message || 'Saved'); p.refresh(); } else notify('error', r.error || 'Not saved');
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="WAEC forecast engine" sub="How real WAEC grades are predicted from mock scores" />
        {banner}
        <Panel icon="options" title="Engine" sub="Applies to the whole school — only a central administrator can change it">
          {(d.methods || []).map((m: string) => (
            <Pressable key={m} disabled={!!busy || d.setting === m} onPress={() => post({ action: 'save_method', method: m }, m)}
              style={{ flexDirection: 'row', alignItems: 'flex-start', paddingVertical: 10, borderTopWidth: 1, borderColor: C.line }}>
              <Icon name={d.setting === m ? 'radio-button-on' : 'radio-button-off'} size={20} color={tfg(d.setting === m ? C.brand : C.muted)} style={{ marginRight: 10, marginTop: 1 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink, textTransform: 'capitalize' }}>{m}{busy === m ? ' …' : ''}</Text>
                <Text style={{ color: C.slate, fontSize: 13 }}>{ENGINE[m] || ''}</Text>
              </View>
            </Pressable>
          ))}
        </Panel>
        <Panel icon="school" title="Per-subject data (this branch)" sub={`${d.total_pairs || 0} mock → real pairs`}
          right={<Pressable disabled={!!busy} onPress={() => post({ action: 'retrain' }, 'retrain')}><Text style={{ color: C.brand, fontWeight: '700' }}>{busy === 'retrain' ? 'Retraining…' : 'Retrain'}</Text></Pressable>}>
          {d.rows?.length ? (
            <>
              <Table head={['Subject', 'Pairs', 'Auto picks', 'RPS bins', 'RPS model']} rows={d.rows.map((r: any) => ({ key: r.subject, cells: [r.subject, r.n, r.auto_engine, r.rps_bins ?? '–', r.rps_model ?? '–'] }))} />
              <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>A subject needs {d.min_bins}+ pairs for the bins engine and {d.min_model}+ before the trained model is considered. Lower RPS is better.</Text>
            </>
          ) : <Blank icon="hourglass-outline" title="No graduated cohort yet" text="Once a cohort sits real WAEC and the results are entered, the forecaster starts calibrating. Until then predictions use the standard boundaries." />}
        </Panel>
      </>
    )}</PageView>
  );
}

/** One student's predictions and action plan. */
export function ExamPredictionScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [plan, setPlan] = useState<any>(null);
  React.useEffect(() => { if (d?.student?.id) api.site(`${R}/student/${d.student.id}/action-plan`).then((x: any) => setPlan(x.plan)).catch(() => setPlan(null)); }, [d?.student?.id]);
  return (
    <PageView p={p}>{() => {
      const rd = d.readiness || {}; const st = d.student || {};
      const jp = d.jamb_prediction || d.jamb_from_waec?.jamb_prediction;
      return (
        <>
          <Head title={st.name} sub={st.student_id}
            right={<ActionMenu items={[
              { icon: 'ribbon-outline', label: 'WAEC results', onPress: () => navigation.navigate('ExamStudent', { url: `${R}/waec/student/${st.id}` }) },
              { icon: 'school-outline', label: 'JAMB results', onPress: () => navigation.navigate('JambStudent', { url: `${R}/jamb/student/${st.id}` }) },
              { icon: 'flask-outline', label: 'Mock JAMB progress', onPress: () => navigation.navigate('MockJambStudent', { url: `/mock-jamb/student/${st.id}` }) },
              { icon: 'clipboard-outline', label: 'Mock WAEC progress', onPress: () => navigation.navigate('MockWaecStudent', { url: `/mock-waec/student/${st.id}` }) },
            ]} />} />
          <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.muted, fontSize: 13 }}>Admission readiness</Text>
              <Text style={{ fontFamily: F.head, fontSize: 22, color: tfg(STATUS[rd.status]?.[2] || C.ink) }}>{STATUS[rd.status]?.[0] || 'Unknown'}</Text>
              {rd.target_course ? <Text style={{ color: C.slate, fontSize: 13 }}>Target: {rd.target_course}{rd.target_university ? `, ${rd.target_university}` : ''}</Text> : null}
            </View>
            {rd.aggregate?.aggregate != null ? (
              <View style={{ alignItems: 'flex-end' }}>
                <Text style={{ fontFamily: F.head, fontSize: 24, color: C.brand }}>{n1(rd.aggregate.aggregate)}</Text>
                <Text style={{ color: C.muted, fontSize: 11.5 }}>aggregate</Text>
              </View>
            ) : null}
          </View>
          {rd.blockers?.length ? <Insights items={rd.blockers.map((b: string) => ({ tone: 'negative', title: 'Blocker', text: b }))} /> : null}
          <Tiles hero items={[
            rd.jamb?.score != null ? { label: rd.jamb.source === 'actual' ? 'JAMB score' : 'Projected JAMB', value: rd.jamb.score, sub: rd.jamb.band, tone: rd.jamb.score >= 200 ? 'good' : 'mid' } : null,
            jp ? { label: 'Predicted JAMB', value: jp.predicted_score, sub: jp.score_range ? `${jp.score_range.low}–${jp.score_range.high}` : jp.performance_level } : null,
            rd.waec?.credits != null ? { label: rd.waec.source === 'actual' ? 'WAEC credits' : 'Projected credits', value: rd.waec.credits, tone: rd.waec.meets_ssc ? 'good' : 'bad', sub: rd.waec.meets_ssc ? 'meets 5 incl. Eng & Maths' : `missing ${(rd.waec.missing_core || []).join(', ') || 'credits'}` } : null,
            { label: 'Mocks taken', value: (d.mock_count || 0) + (d.mock_waec_count || 0) },
          ]} />
          {plan ? (
            <Panel icon="map" title="Action plan" sub={plan.headline}>
              {plan.narrative && plan.narrative !== plan.headline ? <Text style={{ color: C.slate, lineHeight: 20, marginBottom: 8 }}>{plan.narrative}</Text> : null}
              {(plan.actions || []).map((a: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <Badge text={a.priority} tint={a.priority === 'HIGH' ? 'rose' : a.priority === 'MEDIUM' ? 'amber' : 'slate'} />
                  <View style={{ flex: 1, marginLeft: 8 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{a.area}</Text>
                    <Text style={{ color: C.slate }}>{a.recommendation}</Text>
                  </View>
                </View>
              ))}
            </Panel>
          ) : null}
          {rd.eligible_categories?.length ? (
            <Panel icon="school" title="Courses within reach"><Text style={{ color: C.slate, lineHeight: 20 }}>{rd.eligible_categories.join(' · ')}</Text></Panel>
          ) : null}
          {d.jamb_from_waec?.subject_predictions?.length ? (
            <Panel icon="sparkles" title="JAMB subjects from WAEC grades" sub={d.jamb_from_waec.note}>
              {d.jamb_from_waec.subject_predictions.map((x: any) => (
                <Row key={x.subject} left={x.subject} lead={<GradeChip g={x.waec_grade} />} sub={x.score_range ? `likely ${x.score_range.low}–${x.score_range.high}` : undefined} right={String(x.predicted_jamb_score)} />
              ))}
            </Panel>
          ) : null}
          {d.waec_from_mock?.subjects?.length || d.grade_forecast?.length ? (
            <Panel icon="clipboard" title="WAEC forecast from mocks">
              {(d.grade_forecast || d.waec_from_mock.subjects).map((x: any) => (
                <Row key={x.subject} left={x.subject} lead={<GradeChip g={x.predicted_grade || x.grade || x.projected} />} sub={x.trend || x.note} right={x.confidence != null ? `${x.confidence}%` : undefined} />
              ))}
            </Panel>
          ) : null}
          {rd.waec?.credited_subjects?.length ? (
            <Panel icon="ribbon" title="Credits counted">
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
                {rd.waec.credited_subjects.map((sb: string, i: number) => <View key={sb} style={{ flexDirection: 'row', alignItems: 'center', gap: 4 }}><GradeChip g={rd.waec.credited_grades?.[i]} /><Text style={{ color: C.slate, marginRight: 8 }}>{sb}</Text></View>)}
              </View>
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** Subjects to focus on across the cohort, and students at risk in each. */
export function ExamFocusScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/predictions/focus`);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const r = d.report || {};
      return (
        <>
          <Head title="Focus areas" sub={`${r.session || ''} · ${r.cohort_size || 0} candidates`} />
          <AnalyticsLinks navigation={navigation} here="ExamFocus" />
          {r.meta?.caveat ? <Banner tone="info" text={r.meta.caveat} /> : null}
          {!r.focus?.length ? <Blank icon="locate-outline" title="Nothing to focus on yet" text="Once this cohort sits a mock, the subjects that need the most help show here." /> : r.focus.map((e: any) => (
            <View key={e.subject} style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, fontWeight: '800', color: C.ink, fontSize: 16 }}>{e.subject}{e.is_core ? ' ★' : ''}</Text>
                <Badge text={e.severity || `score ${n1(e.focus_score)}`} tint={e.severity === 'high' ? 'rose' : e.severity === 'medium' ? 'amber' : 'slate'} />
              </View>
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>Mean {n1(e.mean)} · {e.n} students · {e.source}{e.trend?.label ? ` · ${e.trend.label}` : ''}{e.low_confidence ? ' · few results' : ''}</Text>
              {e.trend?.series?.length > 1 ? <LineChart labels={e.trend.series.map((_: any, i: number) => `M${i + 1}`)} series={[{ values: e.trend.series }]} height={80} /> : null}
              {e.intervention ? <Text style={{ color: C.slate, marginTop: 8, lineHeight: 20 }}>{e.intervention}</Text> : null}
              {e.reality?.blind_spot ? <Text style={{ color: C.warn, marginTop: 6, fontSize: 13 }}>Mocks score {n1(e.reality.mock_mean)} but the real exam gave {n1(e.reality.real_mean)}: a blind spot.</Text> : null}
              {e.per_class?.length ? (
                <View style={{ marginTop: 8 }}>
                  {e.per_class.map((c: any) => <Row key={c.class} left={c.class} sub={`${c.n} students`} right={<Text style={{ fontWeight: '800' }}>{n1(c.mean)} <Delta v={c.delta_vs_cohort} small /></Text>} />)}
                </View>
              ) : null}
              {e.movers?.length ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>Biggest drops: {e.movers.map((m: any) => `${m.name} (${n1(m.delta)})`).join(', ')}</Text> : null}
            </View>
          ))}
          {r.at_risk?.length ? (
            <Panel icon="warning" title="Students at risk in a subject" tone="warn">
              {r.at_risk.map((f: any, i: number) => <Row key={i} left={`${f.student} · ${f.subject}`} sub={`${f.class} · ${(f.trajectory || []).join(' → ')} · ${f.reason}${f.p_credit != null ? ` · ${Math.round(f.p_credit * 100)}% chance of a credit` : ''}`} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** University cut-off marks and course requirements. */
export function ExamCutoffsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/cutoffs`);
  const d = p.data;
  const [q, setQ] = useState('');
  const [ed, setEd] = useState<any>(null);
  const { notify, banner } = useNotice();
  const write = canWrite(d, 'cutoffs_write'); const del = canWrite(d, 'cutoffs_delete');
  const done = (r: any) => { if (r.ok) { notify('success', r.message || 'Saved'); p.refresh(); } else notify('error', r.error || 'Not saved'); };
  const remove = async (r: any) => { if (await confirm(`Delete ${r.course_name}?`, 'This cut-off will be removed.', 'Delete')) done(await act(r.delete_url)); };
  const setRef = async () => { if (await confirm(`Use ${d.selected} for the advisor?`, 'The admission advisor and readiness checks will use these cut-offs.', 'Use it')) done(await act(d.urls?.reference || `${R}/cutoffs/reference`, { reference: d.selected })); };
  return (
    <PageView p={p}>{() => {
      const rows = (d.rows || []).filter((r: any) => !q.trim() || `${r.course_name} ${r.faculty}`.toLowerCase().includes(q.trim().toLowerCase()));
      return (
        <>
          <Head title="Cut-off marks" sub="JAMB marks and O'level subjects per course"
            right={<ActionMenu items={[write && { icon: 'add-circle-outline', label: 'Add a course', onPress: () => setEd({ university_name: d.selected, course_name: '', faculty: '', jamb_cutoff: '', min_credits: '5', exam_year: '', required_subjects: [] }) },
              write && { icon: 'add-outline', label: 'Add a university', onPress: () => setEd({ university_name: '', course_name: '', faculty: '', jamb_cutoff: '', min_credits: '5', exam_year: '', required_subjects: [] }) },
              write && d.reference !== d.selected && { icon: 'compass-outline', label: `Use ${d.selected} for the advisor`, onPress: setRef }]} />} />
          <AnalyticsLinks navigation={navigation} here="ExamCutoffs" />
          {banner}
          <Select label="University" value={d.selected} options={(d.universities || []).map((u: any) => ({ value: u, label: u === d.reference ? `${u} (advisor uses this)` : u }))} onChange={(v) => p.go({ university: v })} />
          <Search value={q} onChange={setQ} placeholder="Find a course or faculty" />
          {rows.map((r: any) => (
            <Pressable key={r.id} disabled={!write} onPress={() => setEd({ ...r, university_name: d.selected, jamb_cutoff: String(r.jamb_cutoff ?? ''), min_credits: String(r.min_credits ?? 5), exam_year: r.exam_year ? String(r.exam_year) : '' })}
              style={[s.card, { paddingVertical: 12 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{r.course_name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{[r.faculty, `${r.min_credits} credits`].filter(Boolean).join(' · ')}</Text>
                </View>
                <View style={{ alignItems: 'flex-end' }}>
                  <Text style={{ fontFamily: F.head, fontSize: 20, color: C.brand }}>{r.jamb_cutoff ?? '–'}</Text>
                  <Text style={{ color: C.muted, fontSize: 11 }}>JAMB</Text>
                </View>
                {del ? <Pressable onPress={() => remove(r)} hitSlop={8} style={{ marginLeft: 12 }} accessibilityLabel={`Delete ${r.course_name}`}><Icon name="trash-outline" size={18} color={C.bad} /></Pressable> : null}
              </View>
              {r.required_subjects?.length ? <Text style={{ color: C.slate, fontSize: 12.5, marginTop: 6 }}>{r.required_subjects.join(' · ')}</Text> : null}
            </Pressable>
          ))}
          {!rows.length ? <Blank icon="ribbon-outline" title="No courses" text={write ? 'Add a course from the ⋯ menu.' : 'No cut-offs for this university yet.'} /> : null}
          <CutoffSheet ed={ed} subjects={d.subjects || []} onClose={() => setEd(null)}
            onSave={async (f: any) => { const r = await act(d.urls?.save || `${R}/cutoffs/save`, f); if (r.ok) { setEd(null); if (f.university_name && f.university_name !== d.selected) p.go({ university: f.university_name }); } done(r); return r.ok; }} />
        </>
      );
    }}</PageView>
  );
}

function CutoffSheet({ ed, subjects, onClose, onSave }: { ed: any; subjects: string[]; onClose: () => void; onSave: (f: any) => Promise<boolean> }) {
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  React.useEffect(() => { setF(ed ? { ...ed } : null); }, [ed]);
  if (!f) return null;
  const set = (k: string) => (v: any) => setF({ ...f, [k]: v });
  const req: string[] = f.required_subjects || [];
  return (
    <Sheet open={!!ed} title={f.id ? 'Edit cut-off' : 'New cut-off'} onClose={onClose}>
      <Field label="University" value={f.university_name} onChangeText={set('university_name')} placeholder="e.g. University of Lagos" />
      <Field label="Course" value={f.course_name} onChangeText={set('course_name')} placeholder="e.g. Medicine and Surgery" />
      <Field label="Faculty" value={f.faculty} onChangeText={set('faculty')} />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1 }}><Field label="JAMB cut-off" value={f.jamb_cutoff} onChangeText={set('jamb_cutoff')} keyboardType="number-pad" /></View>
        <View style={{ flex: 1 }}><Field label="Credits needed" value={f.min_credits} onChangeText={set('min_credits')} keyboardType="number-pad" /></View>
      </View>
      <Text style={[s.section, { marginTop: 8 }]}>REQUIRED O'LEVEL SUBJECTS ({req.length})</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginVertical: 8 }}>
        {subjects.map((sb) => {
          const on = req.includes(sb);
          return (
            <Pressable key={sb} onPress={() => set('required_subjects')(on ? req.filter((x) => x !== sb) : [...req, sb])}
              style={{ paddingHorizontal: 10, paddingVertical: 6, borderRadius: 999, borderWidth: 1, borderColor: tbd(on ? C.brand : C.line), backgroundColor: tbg(on ? C.brand : '#fff') }}>
              <Text style={{ fontSize: 12.5, color: tfg(on ? '#fff' : C.slate) }}>{sb}</Text>
            </Pressable>
          );
        })}
      </View>
      <Button title="Save" busy={busy} disabled={!f.course_name?.trim()} onPress={async () => {
        setBusy(true);
        await onSave({ ...(f.id ? { id: f.id } : {}), university_name: f.university_name, course_name: f.course_name, faculty: f.faculty, jamb_cutoff: f.jamb_cutoff, min_credits: f.min_credits, exam_year: f.exam_year || '', 'required_subjects[]': req });
        setBusy(false);
      }} />
    </Sheet>
  );
}

/** Who is entered for which WAEC / JAMB subject, and students missing subjects. */
export function SubjectEnrolmentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/subject-enrolment`);
  const d = p.data;
  const [b, setB] = useState('waec');
  return (
    <PageView p={p}>{() => {
      const rows = b === 'waec' ? d.waec_rows : d.jamb_rows; const mis = (b === 'waec' ? d.waec_mismatches : d.jamb_mismatches) || [];
      return (
        <>
          <Head title="Subject entries" sub={d.only_sss3 ? `SSS3 · ${d.sss3_count} students` : `${d.student_count} students`} />
          <AnalyticsLinks navigation={navigation} here="SubjectEnrolment" />
          <Seg value={d.only_sss3 ? 'sss3' : 'all'} onChange={(v) => p.goUrl(v === 'sss3' ? d.urls.sss3 : d.urls.all)} options={[{ value: 'sss3', label: 'SSS3 only' }, { value: 'all', label: 'All students' }]} />
          <Seg value={b} onChange={setB} options={[{ value: 'waec', label: 'WAEC', count: d.waec_rows?.length }, { value: 'jamb', label: 'JAMB', count: d.jamb_rows?.length }]} />
          <Tiles hero items={[{ label: 'Entered', value: b === 'waec' ? d.waec_enrolled : d.jamb_enrolled, sub: `expected ${b === 'waec' ? d.waec_expected : d.jamb_expected} subjects each` },
            { label: 'Wrong number of subjects', value: mis.length, tone: mis.length ? 'bad' : 'good' }]} />
          <Panel icon="book" title="Students per subject">
            <HBars rows={rows || []} max="auto" label={(r: any) => r.subject} value={(r: any) => r.count} sub={(r: any) => `${r.pct}%`} />
          </Panel>
          {mis.length ? (
            <Panel icon="alert-circle" title="Check these students" sub={`Not entered for ${b === 'waec' ? d.waec_expected : d.jamb_expected} subjects`} tone="warn">
              {mis.map((m: any) => <Row key={m.id} left={m.name} sub={`${m.student_id} · ${m.count} subject${m.count === 1 ? '' : 's'}`}
                onPress={() => openUrl(navigation, m.edit_url)} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** The WAEC broadsheet: every candidate's grade in every subject. */
export function WaecBroadsheetScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/waec/broadsheet`);
  const d = p.data;
  const bd = /\/results\/neco\//.test(p.url) ? 'neco' : 'waec';
  const BN = bd === 'neco' ? 'NECO' : 'WAEC';
  const [q, setQ] = useState('');
  const [view, setView] = useState('sheet');
  return (
    <PageView p={p}>{() => {
      const bs = d.bs || {}; const subs: string[] = bs.subjects || [];
      const rows = (bs.rows || []).filter((r: any) => !q.trim() || r.student?.full_name?.toLowerCase().includes(q.trim().toLowerCase()));
      return (
        <>
          <Head title={`${BN} broadsheet`} sub={`${bs.exam_year || d.selected_year} · ${bs.school?.students || 0} candidates`}
            right={<ActionMenu items={[
              { icon: 'print-outline', label: 'Print / download (with preview)', onPress: () => navigation.navigate('BroadsheetPrint', { url: withQuery(`${R}/${bd}/broadsheet`, { year: d.selected_year }) }) },
              { icon: 'document-outline', label: 'PDF', onPress: () => download(withQuery(`${R}/${bd}/broadsheet.pdf`, { year: d.selected_year }), `${BN} broadsheet`) },
              { icon: 'grid-outline', label: 'Excel', onPress: () => download(withQuery(`${R}/${bd}/broadsheet/export`, { year: d.selected_year }), `${BN} broadsheet`) },
            ]} />} />
          <YearPick years={d.years} value={d.selected_year} onChange={(v) => p.go({ year: v })} />
          <Tiles hero items={[{ label: 'Average credits', value: n1(bs.school?.avg_credits) }, { label: '5+ credits', value: bs.school?.with_5_credits },
            { label: '5 incl. Eng & Maths', value: bs.school?.with_5_incl_core, sub: pct(bs.school?.with_5_incl_core_pct), tone: toneRate(bs.school?.with_5_incl_core_pct) }]} />
          <View style={s.card}><StackBar parts={gradeParts(bs.grade_distribution, bs.grade_order)} /></View>
          <Seg value={view} onChange={setView} options={[{ value: 'sheet', label: 'Students', count: rows.length }, { value: 'subjects', label: 'Subjects', count: subs.length }]} />
          {view === 'sheet' ? (
            <>
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <View style={s.card}>
                <Table head={['Student', 'Credits', ...subs.map((x) => x.replace('Language', '').replace('Mathematics', 'Maths').trim())]} first={150} col={64}
                  onRow={(i) => navigation.navigate('ExamStudent', { url: `${R}/${bd}/student/${rows[i].student.id}` })}
                  rows={rows.map((r: any) => ({ key: r.student.id, cells: [
                    <View><Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{r.student.full_name}</Text>
                      <Text style={{ fontSize: 11.5, color: tfg(r.has_5_incl_core ? C.good : C.bad) }}>{r.has_5_incl_core ? '5 incl. Eng & Maths' : 'short of benchmark'}</Text></View>,
                    <Text style={{ fontWeight: '800', color: C.ink }}>{r.credits}</Text>,
                    ...subs.map((sb) => (r.cells?.[sb] ? <GradeChip g={r.cells[sb]} /> : <Text style={{ color: C.faint }}>·</Text>)),
                  ] }))} />
              </View>
            </>
          ) : (
            <Panel icon="book" title="Subjects" sub="Credit rate and grade spread">
              {subs.map((sb) => {
                const x = bs.subject_summary?.[sb] || {};
                return (
                  <View key={sb} style={{ paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                    <View style={{ flexDirection: 'row', marginBottom: 5 }}>
                      <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{sb}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.offered} sat · avg {x.avg_grade} · </Text>
                      <Text style={{ fontWeight: '800', color: tfg(x.pass_rate >= 70 ? C.good : x.pass_rate >= 50 ? C.warn : C.bad) }}>{pct(x.pass_rate)}</Text>
                    </View>
                    <StackBar parts={gradeParts(x.distribution, bs.grade_order)} legend={false} />
                  </View>
                );
              })}
            </Panel>
          )}
        </>
      );
    }}</PageView>
  );
}

const rate = (r: any) => (r ? `${n1(r.pct)}%${r.small ? ' (small group)' : ''}` : '–');
/** Deeper insights: near-credit wins, teachers, fairness, risk changes, data health. */
export function ExamInsightsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/analytics/insights`);
  const d = p.data;
  const [tab, setTab] = useState('wins');
  const { notify, banner } = useNotice();
  const freeze = async (un: boolean) => {
    if (!(await confirm(un ? `Unfreeze ${d.year}?` : `Freeze ${d.year}'s headline numbers?`,
      un ? 'Comparisons will use live results again.' : 'Year comparisons will keep using them even if records are edited later.', un ? 'Unfreeze' : 'Freeze'))) return;
    const r = await act(`${R}/analytics/insights/freeze`, { year: d.year, ...(un ? { action: 'unfreeze' } : {}) });
    if (r.ok) { notify('success', r.message || 'Saved'); p.refresh(); } else notify('error', r.error || 'Not saved');
  };
  return (
    <PageView p={p}>{() => {
      const x = d.d || {}; const nc = x.near_credit || {}; const risk = d.risk || {};
      const isWaec = (d.choices || []).find((c: any) => c[1] === d.board_name)?.[0] !== 'neco';
      const fr = d.frozen;
      return (
        <>
          <Head title="Insights" sub={`${d.exam_name || d.board_name} ${d.year}`}
            right={<ActionMenu items={[isWaec && d.year && canWrite(d, 'analytics_recompute') && (fr
              ? { icon: 'lock-open-outline', label: `Unfreeze ${d.year}`, onPress: () => freeze(true) }
              : { icon: 'lock-closed-outline', label: `Freeze ${d.year} numbers`, onPress: () => freeze(false) })]} />} />
          <AnalyticsLinks navigation={navigation} here="ExamInsights" />
          {banner}
          {fr ? <Banner tone="info" text={`${d.year} headline numbers were frozen${fr._frozen_at ? ` on ${String(fr._frozen_at).slice(0, 10)}` : ''}${fr._frozen_by ? ` by ${fr._frozen_by}` : ''}. Year comparisons use those figures.`} /> : null}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Board" value={(d.choices || []).find((c: any) => c[1] === d.board_name)?.[0] || 'waec'} options={(d.choices || []).map((c: any) => ({ value: c[0], label: c[1] }))} onChange={(v) => p.go({ board: v })} />
            <YearPick years={d.years} value={d.year} onChange={(v) => p.go({ year: v })} />
          </View>
          {x.readiness?.length ? (
            <Tiles items={x.readiness.map((r: any) => ({ label: `${r.label}`, value: n1(r.rate?.pct), unit: '%', sub: r.measure, tone: toneRate(r.rate?.pct) }))} />
          ) : null}
          <Seg value={tab} onChange={setTab} options={[{ value: 'wins', label: 'Quick wins' }, { value: 'teachers', label: 'Teachers' }, { value: 'fair', label: 'Fairness' }, { value: 'more', label: 'Patterns' }, { value: 'health', label: 'Data' }]} />
          {tab === 'wins' ? (
            <>
              <Panel icon="flash" title="One grade short" sub={`Students with a ${nc.near_label || 'D7'} that would complete the benchmark`}>
                <Tiles hero items={[{ label: 'Meet it now', value: rate(nc.meets) }, { label: 'With one more credit', value: rate(nc.meets_if_one_more), tone: 'good' }]} />
                {(nc.students || []).map((st: any) => <Row key={st.id} left={st.name} sub={`${st.credits} credits · ${nc.near_label || 'D7'} in ${(st.d7 || []).join(', ')}`}
                  onPress={() => navigation.navigate('ExamStudent', { url: `${R}/waec/student/${st.id}` })} />)}
                {!nc.students?.length ? <Text style={{ color: C.muted }}>No one is a single grade short.</Text> : null}
              </Panel>
              <Panel icon="pulse" title="Risk this week" sub={`Week of ${risk.week || '–'}`}>
                <Tiles items={[{ label: 'Newly at risk', value: risk.new?.length || 0, tone: risk.new?.length ? 'bad' : 'good' }, { label: 'Got worse', value: risk.worse?.length || 0 },
                  { label: 'Improved', value: risk.better?.length || 0, tone: 'good' }, { label: 'Still at risk', value: risk.still || 0 }]} />
                {[...(risk.new || []), ...(risk.worse || [])].map((r: any) => <Row key={r.student_id} left={r.name} sub={`${r.class} · ${(r.blockers || []).join('; ')}`}
                  right={<Badge text={STATUS[r.status]?.[0] || r.status} tint={STATUS[r.status]?.[1] || 'slate'} />} onPress={() => navigation.navigate('ExamPrediction', { url: `${R}/predictions/student/${r.student_id}` })} />)}
              </Panel>
              {x.mock_accuracy?.subjects?.length ? (
                <Panel icon="flask" title="How well the mock predicted" sub={`${x.mock_accuracy.exam} · ${x.mock_accuracy.n} students`}>
                  {x.mock_accuracy.subjects.map((m: any) => <Row key={m.subject} left={m.subject} sub={m.note || m.verdict} right={m.gap != null ? <Delta v={m.gap} goodUp={null} /> : rate(m.agree || m.rate)} />)}
                </Panel>
              ) : null}
              {x.combinations?.combos?.length ? (
                <Panel icon="grid" title="Subject combinations" sub="Benchmark rate by combination">
                  {x.combinations.combos.map((c: any, i: number) => <Row key={i} left={c.subjects.join(', ')} sub={`${c.n} students`} right={rate(c.five_credit)} />)}
                </Panel>
              ) : null}
            </>
          ) : null}
          {tab === 'teachers' ? (
            <>
              {x.value_added?.enough ? (
                <Panel icon="trending-up" title="Value added" sub={`Results against intake · r ${x.value_added.r}`}>
                  {(x.value_added.teachers || []).map((t: any, i: number) => <Row key={i} left={t.teacher || t.name} sub={t.subjects?.join?.(', ') || t.subject} right={<Delta v={t.va ?? t.value_added ?? t.delta} />} />)}
                </Panel>
              ) : <Banner tone="info" text="Value added needs earlier results (e.g. BECE or term averages) for the same students." />}
              <Panel icon="person" title="Teachers' credit rates">
                {(x.teachers || []).map((t: any, i: number) => <Row key={i} left={t.teacher} sub={`${t.subject}${t.trend ? ` · ${t.trend}` : ''}`} right={rate(t.latest)} />)}
                {!x.teachers?.length ? <Text style={{ color: C.muted }}>Link teachers to subjects to see this.</Text> : null}
              </Panel>
            </>
          ) : null}
          {tab === 'fair' ? (
            (x.fairness || []).length ? x.fairness.map((f: any) => (
              <Panel key={f.dimension} icon="scale" title={`By ${f.dimension.toLowerCase()}`} sub="Benchmark rate and whether the gap is real">
                {f.rows.map((r: any) => <Row key={r.group} left={r.group} sub={r.verdict?.label} right={<Text style={{ fontWeight: '800', color: C.ink }}>{rate(r.rate)} <Delta v={r.gap} small goodUp={null} /></Text>} />)}
              </Panel>
            )) : <Blank icon="scale-outline" title="No fairness checks yet" text="Needs results with student gender and class." />
          ) : null}
          {tab === 'more' ? <InsightPatterns x={x} board={d.board_name || 'WAEC'} /> : null}
          {tab === 'health' ? (
            <Panel icon="medkit" title="Data health" sub="Problems that skew the numbers">
              {(d.health || []).map((h: any) => (
                <Row key={h.key} left={h.label} sub={h.help} right={<Badge text={h.count ? `${h.count}` : 'OK'} tint={h.severity === 'ok' || !h.count ? 'green' : h.severity === 'high' ? 'rose' : 'amber'} />} />
              ))}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/** The insights' remaining sections: earlier exam → this one, electives,
 * attendance, intake cohorts, weak topics and anything that failed to load. */
function InsightPatterns({ x, board }: { x: any; board: string }) {
  const b = x.bece_to_waec || {}; const a = x.attendance || {}; const el = x.combinations?.electives || [];
  const errs = Object.entries(x.errors || {});
  const blank = (t: string) => <Text style={{ color: C.muted }}>{t}</Text>;
  return (
    <>
      {errs.length ? <Banner tone="warn" text={`Some sections could not be worked out: ${errs.map(([k]) => k.replace(/_/g, ' ')).join(', ')}.`} /> : null}
      {b.applies !== false ? (
        <Panel icon="git-merge" title={`${b.label || 'BECE'} → ${board}`} sub={`Do strong students stay strong? Grouped by their ${(b.label || 'BECE').split(' (')[0]} results.`}>
          {b.bands?.length ? (
            <>
              <Table head={['Band', 'Students', 'Avg points', 'Benchmark']} rows={b.bands.map((r: any) => ({ key: r.band, cells: [r.band, r.n, n1(r.avg_points), rate(r.five_credit)] }))} />
              <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>{b.r != null ? `Link r = ${b.r}${b.ci ? ` (likely ${b.ci[0]} to ${b.ci[1]})` : ''}, ${b.n} students.` : `${b.n} students so far — the correlation appears from 15.`}</Text>
            </>
          ) : blank(`No ${board} candidates have ${b.label || 'earlier'} results in the app yet.`)}
        </Panel>
      ) : null}
      <Panel icon="shapes" title="Electives: takers vs everyone else" sub="Associations, not causes — strong subjects may attract strong students">
        {el.length ? el.map((e: any) => <Row key={e.subject} left={e.subject} sub={`Takers ${rate(e.takers)} · others ${rate(e.others)}${e.verdict?.label ? ` · ${e.verdict.label}` : ''}`}
          right={e.gap != null ? <Delta v={e.gap?.pct ?? e.gap} small goodUp={null} /> : undefined} />) : blank('Needs 10+ students taking and not taking an elective.')}
      </Panel>
      <Panel icon="calendar" title="Attendance and results" sub="Session attendance against reaching the benchmark">
        {a.threshold ? <Insights items={[{ tone: 'insight', title: '85% attendance line', text: `At 85%+ attendance ${a.threshold.above?.pct}% reached the benchmark, against ${a.threshold.below?.pct}% below 85% — ${String(a.threshold.verdict?.label || '').toLowerCase()}.` }]} /> : null}
        {a.bands?.length ? <HBars rows={a.bands} max={100} pctSign label={(r: any) => r.band} value={(r: any) => r.five_credit?.pct ?? 0} sub={(r: any) => `${r.n} students`} />
          : blank(`No attendance marked for these ${board} candidates in their exam session.`)}
      </Panel>
      {x.cohorts?.length ? (
        <Panel icon="people" title="Intake cohorts" sub="Each JSS1 intake followed through to the exam">
          <Table head={['Intake', 'Started', 'Still here', 'Left', 'Joined', 'Sat', 'Benchmark']} first={70}
            rows={x.cohorts.map((c: any) => ({ key: c.intake, cells: [c.intake, c.started, c.still_here, c.left, c.joined, `${c.sat_waec} (${c.waec_year})`, c.five_credit ? rate(c.five_credit) : '–'] }))} />
        </Panel>
      ) : null}
      {x.weak_topics?.length ? x.weak_topics.map((sb: any) => (
        <Panel key={sb.subject} icon="search" title={`Weakest topics · ${sb.subject}`} sub="From mock JAMB answers this session">
          <HBars rows={sb.topics} max={100} pctSign label={(r: any) => r.topic} value={(r: any) => r.correct?.pct ?? 0} sub={(r: any) => `${r.answers} answers`} />
        </Panel>
      )) : null}
    </>
  );
}

/** University aspirations: targets, eligibility and the admission funnel. */
export function ExamAspirationsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${R}/analytics/aspirations`);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const x = d.data || {}; const t = x.totals || {}; const f = x.funnel || {}; const ins = x.insight || {};
      return (
        <>
          <Head title="Aspirations" sub="Target universities, courses and admissions" />
          <AnalyticsLinks navigation={navigation} here="ExamAspirations" />
          <Tiles hero items={[{ label: 'With a target', value: t.with_target ?? 0, sub: `of ${t.sss3 ?? 0} SSS3 · ${n1(t.coverage)}%`, tone: toneRate(t.coverage) },
            { label: 'Applied', value: f.applied ?? 0 }, { label: 'Admitted', value: f.admitted ?? 0, tone: 'good' }, { label: 'Conversion', value: n1(f.conversion), unit: '%' }]} />
          {x.insight?.actions?.length ? <Insights items={x.insight.actions.map((a: any) => ({ tone: LEVEL[a.tone] || 'insight', title: a.title, text: a.detail }))} /> : null}
          {x.eligibility?.length ? (
            <Panel icon="flag" title="Against their target">
              <StackBar parts={x.eligibility.map((e: any) => ({ label: e.label, value: e.count, color: tfg(STATUS[e.status]?.[2] || '#94a3b8') }))} />
            </Panel>
          ) : null}
          {x.score_distribution?.bands ? (
            <Panel icon="bar-chart" title="Projected vs target JAMB" sub={x.score_distribution.has_projection ? `${x.score_distribution.significantly_behind} well behind target` : 'No projections yet'}>
              <Cols bars={x.score_distribution.bands.map((b: string, i: number) => ({ label: b, value: x.score_distribution.projected[i] || 0, tone: i < 2 ? 'bad' : i < 3 ? 'mid' : 'good' }))} />
            </Panel>
          ) : null}
          {ins.gap_buckets?.some((g: any) => g.count) ? (
            <Panel icon="swap-vertical" title="Projected JAMB against target" sub={ins.median_gap != null ? `Median gap ${ins.median_gap > 0 ? '+' : ''}${ins.median_gap} · avg projected ${n1(ins.avg_projected)} vs target ${n1(ins.avg_target)}` : undefined}>
              <Cols bars={ins.gap_buckets.map((g: any) => ({ label: g.label, value: g.count, tone: g.tone === 'off' ? 'bad' : g.tone === 'close' ? 'mid' : 'good' }))} />
            </Panel>
          ) : null}
          {Object.values(ins.blockers || {}).some(Boolean) ? (
            <Panel icon="warning" title="What holds students back" tone="warn">
              <HBars rows={[['score', 'JAMB score below the cut-off'], ['credits', 'Not enough O\'level credits'], ['olevel', 'Missing a required O\'level subject'], ['subjects', 'Wrong JAMB subject combination'], ['nodata', 'No exam signal yet']]
                .map(([k, l]) => ({ l, v: ins.blockers[k] || 0 })).filter((r) => r.v)} max="auto" label={(r: any) => r.l} value={(r: any) => r.v} />
            </Panel>
          ) : null}
          {ins.by_class?.length ? (
            <Panel icon="layers" title="By class">
              {ins.by_class.map((c: any) => (
                <View key={c.name} style={{ marginBottom: 10 }}>
                  <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 4 }}>{c.name} <Text style={{ color: C.muted, fontWeight: '400', fontSize: 12 }}>· {c.with_target}/{c.total} with a target</Text></Text>
                  <StackBar parts={['ON_TRACK', 'CLOSE', 'OFF_TRACK', 'NO_DATA'].map((k) => ({ label: STATUS[k][0], value: c[k] || 0, color: tfg(STATUS[k][2]) }))} />
                </View>
              ))}
            </Panel>
          ) : null}
          {f.resolved_outcomes ? (
            <Panel icon="school" title="Where admitted students went" sub={`${f.resolved_outcomes} decided`}>
              <HBars rows={[['Target course', f.target_course_rate], ['Target university', f.target_university_rate], ['Another course', f.alternative_course_rate], ['Another university', f.alternative_university_rate], ['No admission', f.no_admission_rate]]
                .filter(([, v]) => v != null).map(([l, v]) => ({ l, v }))} max={100} pctSign label={(r: any) => r.l} value={(r: any) => r.v} />
              <Text style={{ color: C.muted, fontSize: 12 }}>Offered {f.offered ?? 0} · declined {f.declined ?? 0} · deferred {f.deferred ?? 0}{ins.backup_rate != null ? ` · ${ins.backup_rate}% have a backup choice` : ''}</Text>
            </Panel>
          ) : null}
          {x.calibration?.resolved_total ? (
            <Panel icon="locate" title="Were the projections right?" sub={x.calibration.hit_rate != null ? `${x.calibration.hit_rate}% hit rate over ${x.calibration.resolved_total} decided` : undefined}>
              <Table head={['Projection', 'Admitted', 'Not admitted', 'Admit rate']} rows={x.calibration.rows.filter((r: any) => r.total).map((r: any) => ({ key: r.status, cells: [r.label, r.admitted, r.not_admitted, pct(r.admit_rate)] }))} />
            </Panel>
          ) : null}
          {ins.no_target?.length ? (
            <Panel icon="flag-outline" title="No target set" sub={`${ins.no_target_total} SSS3 candidates`}>
              {ins.no_target.slice(0, 30).map((st: any) => <Row key={st.id} left={st.name} sub={st.class} onPress={() => navigation.navigate('Student', { url: `/students/${st.id}` })} />)}
            </Panel>
          ) : null}
          {x.top_universities?.length ? <Panel icon="business" title="Most wanted universities"><HBars rows={x.top_universities} max="auto" label={(r: any) => r.name || r.university} value={(r: any) => r.count} /></Panel> : null}
          {x.top_courses?.length ? <Panel icon="school" title="Most wanted courses"><HBars rows={x.top_courses} max="auto" label={(r: any) => r.name || r.course} value={(r: any) => r.count} /></Panel> : null}
          {x.mismatches?.length ? (
            <Panel icon="alert-circle" title="JAMB subjects don't fit the course" tone="warn">
              {x.mismatches.map((m: any, i: number) => <Row key={i} left={m.name || m.student} sub={m.reason || m.detail || (m.missing || []).join(', ')} />)}
            </Panel>
          ) : null}
          {x.students?.length ? (
            <Panel icon="people" title="Students">
              {x.students.map((st: any) => <Row key={st.id || st.student_id} left={st.name} sub={[st.target_course, st.target_university, st.projected != null ? `projected ${st.projected}` : null].filter(Boolean).join(' · ')}
                right={st.status ? <Badge text={STATUS[st.status]?.[0] || st.status} tint={STATUS[st.status]?.[1] || 'slate'} /> : undefined} />)}
            </Panel>
          ) : null}
          {x.scholarships?.records ? (
            <Panel icon="cash" title="Scholarships"><Tiles items={[{ label: 'Recipients', value: x.scholarships.recipients }, { label: 'Awarded', value: x.scholarships.awarded_count }, { label: 'Amount', value: Math.round(x.scholarships.awarded_amount || 0).toLocaleString() }]} />
              {x.scholarships.by_status?.length ? <HBars rows={x.scholarships.by_status} max="auto" label={(r: any) => r.label || r.status || r.name} value={(r: any) => r.count} /> : null}
              {x.scholarships.by_university?.length ? <HBars rows={x.scholarships.by_university} max="auto" label={(r: any) => r.label || r.name || r.university} value={(r: any) => r.count} /> : null}</Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
