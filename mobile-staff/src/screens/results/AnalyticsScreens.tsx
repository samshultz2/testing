// Results analytics: one class, the whole school (any level), and the
// subject / teacher scorecards you reach from it. Same figures, tabs and
// takeaways as the website.
import React, { useState } from 'react';
import { View } from 'react-native';
import { act, canWrite, download, openUrl, useSite, withQuery } from '../../site';
import { ActionMenu, Blank, Head, PageView, Select, Seg, TermClass, Tiles, useNotice } from '../../kit';
import { Avatar, Button, C, Text } from '../../ui';
import { Flow, subLine } from './common';
import { Cols, HBars, Insight, Insights, LeagueRow, n1, Panel, PassSplit, r1, StudentList, toneOf, Trend } from './charts';
import { tbg, tfg, tbd } from '../../theme';

const plural = (n: number, w: string, pl?: string) => `${n} ${n === 1 ? w : pl || w + 's'}`;

function classTakeaways(a: any, s: any): Insight[] {
  const out: Insight[] = [];
  const subs = (a.subjects || []).filter((x: any) => x.assessed);
  if (subs.length > 1) {
    const sorted = subs.slice().sort((x: any, y: any) => x.average - y.average);
    const lo = sorted[0]; const hi = sorted[sorted.length - 1];
    out.push({ tone: lo.pass_rate < 50 ? 'negative' : 'watch', title: `${lo.name} is the hardest subject`, text: `Average ${n1(lo.average)}, ${n1(lo.pass_rate)}% passing. ${hi.name} is the strongest at ${n1(hi.average)}.` });
  }
  if (a.intervention?.length) out.push({ tone: 'negative', title: `${plural(a.intervention.length, 'student')} need attention`, text: `Averaging below the pass mark of ${s.pass_mark}. See the Students tab.` });
  else out.push({ tone: 'positive', title: 'Everyone is above the pass mark', text: `All ${s.assessed} assessed students average ${s.pass_mark} or more.` });
  const g = a.gender || [];
  if (g.length === 2 && Math.abs(g[0].average - g[1].average) >= 5) {
    const [hi, lo] = g[0].average > g[1].average ? [g[0], g[1]] : [g[1], g[0]];
    out.push({ tone: 'watch', title: `${hi.group} are ahead`, text: `Average ${n1(hi.average)} vs ${n1(lo.average)} for ${String(lo.group).toLowerCase()}.` });
  }
  if (s.completion != null && s.completion < 90) out.push({ tone: 'watch', title: `${n1(100 - s.completion)}% of scores missing`, text: 'Figures will shift as the remaining scores are entered.' });
  if (s.trend != null && Math.abs(s.trend) >= 1) out.push({ tone: s.trend > 0 ? 'positive' : 'negative', title: `${s.trend > 0 ? 'Up' : 'Down'} ${n1(Math.abs(s.trend))} on last term`, text: `Class average moved from ${n1(s.class_average - s.trend)} to ${n1(s.class_average)}.` });
  return out.slice(0, 4);
}

function Overview({ a, s, pm }: any) {
  return (
    <>
      <Panel icon="pie-chart" title="Pass vs below pass"><PassSplit rate={s.pass_rate} assessed={s.assessed} /></Panel>
      {a.score_bands?.length ? <Panel icon="bar-chart" title="Spread of student averages"><Cols pm={pm} bars={a.score_bands.map((b: any) => ({ label: b.band, value: b.count }))} /></Panel> : null}
      <Panel icon="ribbon" title="Grade distribution">
        <HBars max="auto" rows={a.grade_distribution || []} label={(g: any) => `Grade ${g.grade}`} value={(g: any) => g.count} />
      </Panel>
      {a.gender?.length ? (
        <Panel icon="people" title="Boys and girls (pass rate)">
          <HBars pm={50} pctSign rows={a.gender} label={(g: any) => g.group} sub={(g: any) => `${g.count} · avg ${n1(g.average)}`} value={(g: any) => g.pass_rate} />
        </Panel>
      ) : null}
    </>
  );
}

const cardOpener = (navigation: any, d: any) => (canWrite(d, 'reportcard_view') && canWrite(d, 'cards')
  ? (id: number) => navigation.push('ReportCard', { url: `${d.report_card_base}${id}?term_id=${d.term_id}` }) : null);

// ---- Class analytics --------------------------------------------------------
export function AnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/analytics');
  const { notify, banner } = useNotice();
  const [tab, setTab] = useState('overview');
  const [open, setOpen] = useState<number | null>(null);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const a = d.analytics;
      const s = a?.summary || {};
      const pm = s.pass_mark || 50;
      const ready = d.has_selection && a && s.assessed;
      const hasTrend = ready && a.trends && a.trends.term_names.length > 1;
      const tabs = [
        { value: 'overview', label: 'Overview' },
        { value: 'subjects', label: 'Subjects', count: ready ? a.subjects.length : undefined },
        { value: 'students', label: 'Students', count: ready && a.intervention.length ? a.intervention.length : undefined },
        hasTrend && { value: 'trend', label: 'Trend' },
      ].filter(Boolean) as any[];
      const u = d.urls || {};
      return (
        <>
          <Head title="Class analytics" sub={subLine(d) || 'How a class performed this term'} right={<ActionMenu items={[
            ready && u.report_pdf && { icon: 'document', label: 'Download report (PDF)', onPress: () => download(u.report_pdf, 'Class analytics') },
            d.has_selection && { icon: 'refresh', label: 'Recalculate now', onPress: () => { p.goUrl(d.refresh_url); notify('success', 'Recalculating…'); } },
            u.institution && { icon: 'business', label: 'Whole-school analytics', onPress: () => navigation.push('Institution', { url: u.institution }) },
            d.assignment_id && u.broadsheet && { icon: 'grid', label: 'Broadsheet', onPress: () => navigation.push('Broadsheet', { url: u.broadsheet }) },
            d.assignment_id && u.scores && { icon: 'create', label: 'Enter scores', onPress: () => openUrl(navigation, u.scores) },
          ]} />} />
          {banner}
          <TermClass d={d} go={p.go} />
          <Flow d={d} current="" navigation={navigation} />
          {!d.has_selection ? <Blank icon="bar-chart-outline" title="Choose a class" text="Pick a term and class to see its grades, hardest subjects and the students who need help." />
            : !ready ? <Blank icon="bar-chart-outline" title="No scores yet" text="Enter some scores for this class to unlock analytics.">
              {u.scores ? <Button title="Enter scores" icon="create" onPress={() => openUrl(navigation, u.scores)} /> : null}</Blank> : (
            <>
              <Tiles items={[
                { label: 'Class average', value: n1(s.class_average), tone: toneOf(s.class_average, pm), sub: s.trend != null ? `${s.trend >= 0 ? '▲' : '▼'} ${n1(Math.abs(s.trend))} vs last term` : `pass mark ${pm}` },
                { label: 'Pass rate', value: n1(s.pass_rate), unit: '%', tone: s.pass_rate >= 50 ? 'good' : 'bad', sub: `${s.assessed} of ${s.students} assessed` },
                { label: 'Highest average', value: n1(s.highest), sub: s.top_student || '', tone: 'good' },
                { label: 'Lowest average', value: n1(s.lowest), tone: toneOf(s.lowest, pm) },
                { label: 'Scores entered', value: n1(s.completion), unit: '%', tone: s.completion >= 90 ? '' : 'mid' },
              ]} />
              <Insights items={classTakeaways(a, s)} />
              <Seg value={tab} onChange={setTab} options={tabs} />
              {tab === 'overview' ? <Overview a={a} s={s} pm={pm} /> : null}
              {tab === 'subjects' ? (
                <Panel icon="book" title="Subjects, hardest first" sub="Tap a subject for its grade spread">
                  {a.subjects.map((sb: any) => (
                    <View key={sb.id}>
                      <LeagueRow title={sb.name} pm={pm} value={sb.assessed ? sb.average : null}
                        sub={sb.assessed ? `${sb.assessed} assessed · high ${n1(sb.highest)} · low ${n1(sb.lowest)}` : 'No scores yet'}
                        pill={sb.assessed ? `${n1(sb.pass_rate)}%` : undefined} pillTone={sb.pass_rate >= 50 ? 'good' : 'bad'}
                        onPress={sb.assessed ? () => setOpen(open === sb.id ? null : sb.id) : undefined} />
                      {open === sb.id ? (
                        <View style={{ paddingVertical: 8 }}>
                          <Text style={{ color: C.muted, fontSize: 12.5 }}>Grades</Text>
                          <Cols pm={pm} bars={(sb.grades || []).map((g: any) => ({ label: g.grade, value: g.count, tone: 'n' }))} />
                          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>Score bands</Text>
                          <Cols pm={pm} bars={(sb.bands || []).map((b: any) => ({ label: b.band, value: b.count }))} />
                        </View>
                      ) : null}
                    </View>
                  ))}
                </Panel>
              ) : null}
              {tab === 'students' ? (
                <>
                  <Panel icon="warning" tone="warn" title={`Needs attention (${a.intervention.length})`} sub={`Average below ${pm}`}>
                    <StudentList rows={a.intervention} pm={pm} onOpen={cardOpener(navigation, d)} empty="No students below the pass mark. 🎉" />
                  </Panel>
                  <Panel icon="trophy" title="Top students">
                    <StudentList rows={a.top_students} pm={pm} good empty="No results yet." />
                  </Panel>
                </>
              ) : null}
              {tab === 'trend' && hasTrend ? <Trend trends={a.trends} pm={pm} /> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

// ---- Institution analytics --------------------------------------------------
const FLAG: Record<string, string> = { strong: 'good', good: '', watch: 'mid', review: 'bad', compliance: 'bad', insufficient: 'muted' };
const LEVEL_OPTS = [{ value: 'school', label: 'School' }, { value: 'section', label: 'Section' }, { value: 'class', label: 'Class' }, { value: 'arm', label: 'Arm' }];

export function InstitutionScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/analytics/institution');
  const { notify, banner } = useNotice();
  const [tab, setTab] = useState('overview');
  const [autoOv, setAutoOv] = useState<boolean | null>(null);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const a = d.analytics;
      const s = a?.summary || {};
      const pm = s.pass_mark || 50;
      const u = d.urls || {};
      const auto = autoOv ?? !!d.auto_board_pack;
      const sel = a?.selectors || { sections: [], classes: [], arms: [] };
      const ready = a && s.assessed;
      const needsPick = d.scope !== 'school' && !d.scope_id;
      const term = (d.terms.find((t: any) => String(t.id) === String(d.term_id)) || {}).full_name || '';
      const exp = (fmt: string) => withQuery(u.report_base, { format: fmt });
      const emailOwners = async () => {
        const r = await act(u.email_report, { term_id: d.term_id, scope: d.scope, scope_id: d.scope_id });
        notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error || 'Could not send.');
      };
      const toggleAuto = async () => {
        const on = !auto; setAutoOv(on);
        const r = await act(u.toggle_auto, { enabled: on ? '1' : '0' });
        if (r.ok) notify('success', r.message); else { setAutoOv(!on); notify('error', r.error || 'Could not change.'); }
      };
      const drillable = a && a.unit_kind !== 'Subject';
      const hasTrend = ready && a.trends && a.trends.term_names.length > 1 && a.trends.averages.some((v: any) => v != null);
      const tabs = ready ? [
        { value: 'overview', label: 'Overview' },
        a.units?.length && { value: 'league', label: 'League' },
        { value: 'subjects', label: 'Subjects' },
        { value: 'teachers', label: 'Teachers' },
        { value: 'students', label: 'Students' },
        hasTrend && { value: 'trend', label: 'Trend' },
      ].filter(Boolean) as any[] : [];
      // Two rows of tabs on a phone: keeps each label readable.
      const rowA = tabs.slice(0, 3); const rowB = tabs.slice(3);
      const msgParents = () => navigation.push('Compose', { prefill: {
        students: a.intervention.map((x: any) => ({ id: x.id, name: x.name })),
        body: 'Dear Parent, this is to notify you that your ward is performing below expectations this term and would benefit from extra support at home. Please arrange to meet the class teacher. Thank you.',
      } });
      return (
        <>
          <Head title="Institution analytics" sub={a ? `${a.scope_label} · ${term}` : term} right={<ActionMenu items={[
            { icon: 'refresh', label: 'Recalculate now', onPress: () => { p.go({ refresh: 1 }); notify('success', 'Recalculating…'); } },
            ready && { heading: 'Board pack' },
            ready && { icon: 'document', label: 'Download PDF', onPress: () => download(exp('pdf'), 'Board pack') },
            ready && { icon: 'grid', label: 'Download Excel', onPress: () => download(exp('excel'), 'Board pack') },
            ready && { icon: 'image', label: 'Download image', onPress: () => download(exp('image'), 'Board pack') },
            ready && d.is_admin && { icon: 'mail', label: 'Email to owners now', onPress: emailOwners },
            d.is_admin && { icon: auto ? 'toggle' : 'toggle-outline', label: `Auto-email each term: ${auto ? 'On' : 'Off'}`, onPress: toggleAuto },
          ]} />} />
          {banner}
          <View style={{ backgroundColor: tbg('#fff'), borderRadius: 18, padding: 14, marginBottom: 12 }}>
            <Select label="Term" value={d.term_id} options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name }))}
              onChange={(v) => p.go({ term_id: v, scope: 'school', scope_id: '' })} />
            <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Look at</Text>
            <Seg value={d.scope} onChange={(v) => p.go({ scope: v, scope_id: '' })} options={LEVEL_OPTS} />
            {d.scope !== 'school' ? (
              <Select label={(LEVEL_OPTS.find((l) => l.value === d.scope) || LEVEL_OPTS[0]).label} value={d.scope_id ?? ''} placeholder="Choose…"
                onChange={(v) => p.go({ scope_id: v })}
                options={d.scope === 'section' ? sel.sections.map((x: any) => ({ value: x.key, label: x.label }))
                  : d.scope === 'class' ? sel.classes.map((x: any) => ({ value: x.id, label: x.name }))
                    : sel.arms.map((x: any) => ({ value: x.id, label: x.label }))} style={{ marginBottom: 0 }} />
            ) : null}
          </View>
          {needsPick ? <Blank icon="layers-outline" title={`Choose a ${d.scope === 'arm' ? 'class arm' : d.scope}`} text="Pick one above to roll up its results." />
            : !ready ? <Blank icon="bar-chart-outline" title="No scores yet" text={`No scores have been entered for ${a ? a.scope_label : 'this selection'} yet.`} /> : (
            <>
              <Tiles items={[
                { label: 'Average score', value: n1(s.class_average), tone: toneOf(s.class_average, pm), sub: `${s.assessed} of ${s.students} students` },
                { label: 'Pass rate', value: n1(s.pass_rate), unit: '%', tone: s.pass_rate >= 50 ? 'good' : 'bad', sub: `pass mark ${pm}` },
                { label: 'Distinctions', value: n1(s.distinction_rate), unit: '%', tone: 'good', sub: `average ${s.distinction_mark}+` },
                { label: 'Highest / lowest', value: n1(s.highest), sub: `lowest ${n1(s.lowest)}` },
                { label: 'Scores entered', value: n1(s.completion), unit: '%', tone: s.completion >= 85 ? '' : 'mid', sub: plural(s.units || 0, String(a.unit_kind || 'unit').toLowerCase()) },
              ]} />
              {a.recommendations?.length ? (
                <>
                  <Text style={{ fontWeight: '800', color: C.ink, fontSize: 16, marginBottom: 8 }}>What to do next</Text>
                  <Insights items={a.recommendations} limit={3} />
                </>
              ) : null}
              <Seg value={tab} onChange={setTab} options={rowA} />
              {rowB.length ? <Seg value={tab} onChange={setTab} options={rowB} /> : null}
              {tab === 'overview' ? (
                <>
                  <Overview a={a} s={s} pm={pm} />
                  {a.attendance?.bands?.length ? (
                    <Panel icon="checkmark-done" title="Attendance vs results" sub={a.attendance.correlation != null ? `link strength r = ${n1(a.attendance.correlation)}` : ''}>
                      {a.attendance.correlation != null ? <Text style={{ color: C.slate, marginBottom: 8, lineHeight: 19 }}>
                        {a.attendance.correlation >= 0.3 ? 'Attendance and scores move together — chasing absences should lift results.'
                          : a.attendance.correlation <= -0.1 ? 'Weak link — poor results here come more from teaching than absence.' : 'A mild link between attendance and scores.'} ({a.attendance.coverage} students)</Text> : null}
                      <HBars pm={pm} rows={a.attendance.bands} label={(b: any) => b.band} sub={(b: any) => `${b.count} students`} value={(b: any) => b.average} />
                    </Panel>
                  ) : null}
                  {a.branches?.length ? (
                    <Panel icon="git-branch" title="Campus league">
                      <HBars pm={pm} rows={a.branches} label={(b: any) => b.label} sub={(b: any) => `${b.students} students · ${n1(b.pass_rate)}% pass`} value={(b: any) => b.average} />
                    </Panel>
                  ) : null}
                </>
              ) : null}
              {tab === 'league' ? (
                <Panel icon="podium" title={`${a.unit_kind} league, best first`} sub={drillable ? 'Tap one to look inside it' : ''}>
                  {a.units.map((x: any, i: number) => (
                    <LeagueRow key={i} rank={i + 1} title={x.label} sub={`${x.students} students · ${n1(x.pass_rate)}% pass`} value={x.average} pm={pm}
                      onPress={drillable ? () => p.go({ scope: x.scope, scope_id: x.scope_id }) : undefined} />
                  ))}
                </Panel>
              ) : null}
              {tab === 'subjects' ? (
                <Panel icon="book" title="Subjects, hardest first" sub="Tap a subject for its scorecard">
                  {a.subjects.map((x: any, i: number) => (
                    <LeagueRow key={i} title={x.name} sub={`${x.assessed} assessed · ${n1(x.pass_rate)}% pass`} value={x.average} pm={pm}
                      onPress={x.id && u.subject_base ? () => navigation.push('SubjectScorecard', { url: withQuery(u.subject_base, { subject_id: x.id }) }) : undefined} />
                  ))}
                </Panel>
              ) : null}
              {tab === 'teachers' ? (
                <Panel icon="school" title="Teacher effectiveness" sub="Tap a teacher for their scorecard">
                  {a.teachers.length ? a.teachers.map((x: any, i: number) => (
                    <LeagueRow key={i} lead={<Avatar name={x.name} size={34} />} title={x.name} value={x.average} pm={pm}
                      sub={`${plural(x.subject_count, 'subject')} · ${plural(x.class_count, 'class', 'classes')} · ${n1(x.pass_rate)}% pass`}
                      pill={x.verdict} pillTone={FLAG[x.flag] || ''}
                      onPress={x.name && x.name !== 'Unassigned' && u.teacher_base ? () => navigation.push('TeacherScorecard', { url: withQuery(u.teacher_base, { name: x.name }) }) : undefined} />
                  )) : <Text style={{ color: C.muted }}>No teachers are linked to these subjects yet — set the teacher on each class subject.</Text>}
                </Panel>
              ) : null}
              {tab === 'students' ? (
                <>
                  <Panel icon="warning" tone="warn" title={`Needs intervention (${a.intervention.length})`}
                    right={a.intervention.length && u.compose ? <Button title="Message" icon="send" onPress={msgParents} style={{ minHeight: 38, paddingHorizontal: 12 }} label="Message parents" /> : undefined}>
                    <StudentList rows={a.intervention} pm={pm} onOpen={cardOpener(navigation, d)} showClass empty="No students below the pass mark. 🎉" />
                  </Panel>
                  <Panel icon="medal" title={`Honour roll (${a.honour_roll.length})`} sub={`Average ${s.distinction_mark}+`}>
                    <StudentList rows={a.honour_roll} pm={pm} showClass good empty="No distinctions yet." />
                  </Panel>
                </>
              ) : null}
              {tab === 'trend' && hasTrend ? <Trend trends={a.trends} pm={pm} showPass /> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

// ---- Scorecards -------------------------------------------------------------
function ScoreMenu({ d, title }: { d: any; title: string }) {
  const b = d.urls?.report_base;
  return <ActionMenu title="Download" items={b ? [
    { icon: 'document', label: 'PDF', onPress: () => download(withQuery(b, { format: 'pdf' }), title) },
    { icon: 'grid', label: 'Excel', onPress: () => download(withQuery(b, { format: 'excel' }), title) },
    { icon: 'image', label: 'Image', onPress: () => download(withQuery(b, { format: 'image' }), title) },
  ] : []} />;
}

function TermOnly({ d, onChange }: { d: any; onChange: (v: any) => void }) {
  return (
    <View style={{ backgroundColor: tbg('#fff'), borderRadius: 18, padding: 14, paddingBottom: 2, marginBottom: 12 }}>
      <Select label="Term" value={d.term_id} options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={onChange} />
    </View>
  );
}

export function SubjectScorecardScreen({ route }: any) {
  const p = useSite(route.params?.url || '/subjects/analytics/subject');
  const [tab, setTab] = useState('classes');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const sc = d.scorecard;
      const s = sc?.summary || {};
      const pm = s.pass_mark || 50;
      const ready = sc && s.entries;
      const ins: Insight[] = [];
      if (ready) {
        const rows = sc.rows || [];
        if (rows.length > 1) {
          const lo = rows[0]; const hi = rows[rows.length - 1]; const gap = (hi.average || 0) - (lo.average || 0);
          ins.push({ tone: gap >= 10 ? 'watch' : 'positive', title: gap >= 10 ? `A ${n1(gap)}-point gap between arms` : 'Arms are performing evenly',
            text: `${hi.class} averages ${n1(hi.average)}; ${lo.class} averages ${n1(lo.average)}${gap >= 10 ? ' — compare how they are taught.' : '.'}` });
        }
        const t = (sc.by_teacher || []).filter((x: any) => x.name && x.name !== 'Unassigned');
        if (t.length > 1) { const best = t.slice().sort((x: any, y: any) => y.average - x.average)[0]; ins.push({ tone: 'insight', title: `${best.name} gets the best results`, text: `Average ${n1(best.average)} with ${n1(best.pass_rate)}% passing — worth sharing their approach.` }); }
        ins.push(s.pass_rate < 50 ? { tone: 'negative', title: `Only ${n1(s.pass_rate)}% are passing`, text: 'Consider remedial lessons and a review of the scheme of work for this subject.' }
          : { tone: 'positive', title: `${n1(s.pass_rate)}% are passing`, text: `${n1(s.distinction_rate)}% earned a distinction.` });
        if (s.completion != null && s.completion < 90) ins.push({ tone: 'watch', title: `${n1(100 - s.completion)}% of scores missing`, text: 'Chase the outstanding entries before drawing conclusions.' });
      }
      const hasTrend = ready && sc.trend && sc.trend.term_names.length > 1 && sc.trend.averages.some((v: any) => v != null);
      return (
        <>
          <Head title={sc ? sc.subject : 'Subject scorecard'} sub="Subject scorecard" right={<ScoreMenu d={d} title="Subject scorecard" />} />
          <TermOnly d={d} onChange={(v) => p.go({ term_id: v, subject_id: d.subject_id })} />
          {!d.subject_id ? <Blank icon="book-outline" title="No subject chosen" text="Open a subject from institution analytics." />
            : !ready ? <Blank icon="bar-chart-outline" title="No scores yet" text={`No scores for ${sc ? sc.subject : 'this subject'} this term.`} /> : (
            <>
              <Tiles items={[
                { label: 'Average', value: n1(s.average), tone: toneOf(s.average, pm), sub: `pass mark ${pm}` },
                { label: 'Pass rate', value: n1(s.pass_rate), unit: '%', tone: s.pass_rate >= 50 ? 'good' : 'bad' },
                { label: 'Distinctions', value: n1(s.distinction_rate), unit: '%', tone: 'good' },
                { label: 'Taught in', value: plural(s.classes, 'arm'), sub: `by ${plural(s.teachers, 'teacher')}` },
                { label: 'Scores entered', value: n1(s.completion), unit: '%', tone: s.completion >= 85 ? '' : 'mid' },
              ]} />
              <Insights items={ins} />
              <Seg value={tab} onChange={setTab} options={[
                { value: 'classes', label: 'Arms', count: sc.rows.length }, { value: 'teachers', label: 'Teachers' }, { value: 'grades', label: 'Grades' },
                hasTrend && { value: 'trend', label: 'Trend' }].filter(Boolean) as any[]} />
              {tab === 'classes' ? (
                <Panel icon="people" title="Class arms, weakest first">
                  {sc.rows.map((r: any, i: number) => <LeagueRow key={i} title={r.class} pm={pm} value={r.average} pill={`${n1(r.pass_rate)}%`} pillTone={r.pass_rate >= 50 ? 'good' : 'bad'}
                    sub={`${r.teacher || 'No teacher'} · ${r.assessed}/${r.students} assessed · ${n1(r.lowest)}–${n1(r.highest)}`} />)}
                </Panel>
              ) : null}
              {tab === 'teachers' ? (
                <Panel icon="school" title="Results by teacher">
                  <HBars pm={pm} rows={sc.by_teacher || []} label={(x: any) => x.name} sub={(x: any) => `${x.assessed} students · ${n1(x.pass_rate)}% pass`} value={(x: any) => x.average} />
                </Panel>
              ) : null}
              {tab === 'grades' ? (
                <>
                  <Panel icon="ribbon" title="Grade distribution"><HBars max="auto" rows={sc.grade_distribution || []} label={(g: any) => `Grade ${g.grade}`} value={(g: any) => g.count} /></Panel>
                  {sc.score_bands?.length ? <Panel icon="bar-chart" title="Score spread"><Cols pm={pm} bars={sc.score_bands.map((b: any) => ({ label: b.band, value: b.count }))} /></Panel> : null}
                </>
              ) : null}
              {tab === 'trend' && hasTrend ? <Trend trends={sc.trend} pm={pm} /> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

export function TeacherScorecardScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/analytics/teacher');
  const [tab, setTab] = useState('classes');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const sc = d.scorecard;
      const s = sc?.summary || {};
      const pm = s.pass_mark || 50;
      const ready = sc && s.entries;
      const msgUrl = ready && d.is_admin && d.staff_id && d.urls?.compose
        ? withQuery(d.urls.compose, { to: 'staff', staff_ids: d.staff_id, body: `Dear ${d.teacher_name}, I would like to discuss your class results for this term and how we can support stronger outcomes. Please see me at your earliest convenience. Thank you.` }) : null;
      const ins: Insight[] = [];
      if (ready) {
        const rows = sc.rows || [];
        if (rows.length) { const lo = rows[0]; ins.push({ tone: lo.average < pm ? 'negative' : 'watch', title: `Weakest: ${lo.subject}, ${lo.class}`, text: `Average ${n1(lo.average)}, ${n1(lo.pass_rate)}% passing.` }); }
        if (rows.length > 1) { const hi = rows[rows.length - 1]; ins.push({ tone: 'positive', title: `Strongest: ${hi.subject}, ${hi.class}`, text: `Average ${n1(hi.average)}, ${n1(hi.pass_rate)}% passing.` }); }
        const missing = rows.filter((r: any) => r.completion < 90);
        if (missing.length) ins.push({ tone: 'watch', title: `${plural(missing.length, 'class subject')} with missing scores`, text: missing.slice(0, 3).map((r: any) => `${r.subject} (${r.class})`).join(', ') + (missing.length > 3 ? '…' : '') });
      }
      const hasTrend = ready && sc.trend && sc.trend.term_names.length > 1 && sc.trend.averages.some((v: any) => v != null);
      return (
        <>
          <Head title={d.teacher_name || 'Teacher scorecard'} sub={ready ? s.verdict : 'Teacher scorecard'} right={<ScoreMenu d={d} title="Teacher scorecard" />} />
          <TermOnly d={d} onChange={(v) => p.go({ term_id: v, name: d.teacher_name })} />
          {msgUrl ? <Button title="Message teacher" icon="send" kind="soft" onPress={() => openUrl(navigation, msgUrl)} style={{ marginBottom: 12 }} /> : null}
          {!d.teacher_name ? <Blank icon="school-outline" title="No teacher chosen" text="Open a teacher from institution analytics." />
            : !ready ? <Blank icon="bar-chart-outline" title="No scores yet" text={`No scored subjects for ${d.teacher_name} this term.`} /> : (
            <>
              <Tiles items={[
                { label: 'Average', value: n1(s.average), tone: toneOf(s.average, pm), sub: `pass mark ${pm}` },
                { label: 'Pass rate', value: n1(s.pass_rate), unit: '%', tone: s.pass_rate >= 50 ? 'good' : 'bad' },
                { label: 'Teaches', value: `${s.subjects} subj.`, sub: `${plural(s.classes, 'class', 'classes')} · ${s.students} students` },
                { label: 'Scores entered', value: n1(s.completion), unit: '%', tone: s.completion >= 85 ? '' : 'mid' },
              ]} />
              <Insights items={ins} />
              <Seg value={tab} onChange={setTab} options={[
                { value: 'classes', label: 'Classes', count: sc.rows.length }, { value: 'split', label: 'By subject & class' },
                hasTrend && { value: 'trend', label: 'Trend' }].filter(Boolean) as any[]} />
              {tab === 'classes' ? (
                <Panel icon="people" title="Class subjects, weakest first">
                  {sc.rows.map((r: any, i: number) => <LeagueRow key={i} title={`${r.subject} · ${r.class}`} pm={pm} value={r.average} pill={`${n1(r.pass_rate)}%`} pillTone={r.pass_rate >= 50 ? 'good' : 'bad'}
                    sub={`${r.assessed}/${r.students} assessed · ${n1(r.completion)}% entered · ${n1(r.lowest)}–${n1(r.highest)}`} />)}
                </Panel>
              ) : null}
              {tab === 'split' ? (
                <>
                  <Panel icon="book" title="By subject"><HBars pm={pm} rows={sc.by_subject || []} label={(x: any) => x.name} sub={(x: any) => `${x.assessed} · ${n1(x.pass_rate)}% pass`} value={(x: any) => x.average} /></Panel>
                  <Panel icon="people" title="By class"><HBars pm={pm} rows={sc.by_class || []} label={(x: any) => x.name} sub={(x: any) => `${x.assessed} · ${n1(x.pass_rate)}% pass`} value={(x: any) => x.average} /></Panel>
                </>
              ) : null}
              {tab === 'trend' && hasTrend ? <Trend trends={sc.trend} pm={pm} /> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}
