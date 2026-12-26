import React, { useEffect, useState } from 'react';
import { Image, Platform, Pressable, ScrollView, View } from 'react-native';
import * as Print from 'expo-print';
import { openUrl, useSite } from '../../site';
import { getBaseUrl } from '../../api';
import { ActionMenu, Blank, PageView, Tiles } from '../../kit';
import { Avatar, Button, C, F, Icon, IconName, s, Text } from '../../ui';
import { StudentPhoto } from '../students/common';
import { HBars, LineChart, Panel } from '../results/charts';
import { GradeChip } from './ExternalScreens';
import { STATUS } from './AnalyticsScreens';
import { Pill } from '../admin/HrScreens';
import { tbg, tfg, tbd } from '../../theme';

/* One student's exam report: WAEC, NECO, JAMB, the mocks and the JAMB
 * prediction, admission readiness and the university aspiration, plus the
 * earlier BECE / Common Entrance sittings (and SSS1 readiness or JSS1
 * placement for junior students). The website's /results/student/<id>/report. */

const LV: Record<string, [string, string]> = {
  strong: ['#047857', 'Strong'], moderate: ['#946200', 'Moderate'], weak: ['#b06000', 'Weak'],
  critical: ['#b3261e', 'Critical'], no_data: ['#64748b', 'Not sat yet'],
};
const ASP = (st: string) => STATUS[st] || STATUS.NO_DATA;
const pl = (n: any, w: string) => `${n ?? 0} ${w}${n === 1 ? '' : 's'}`;
const credTone = (n: any) => (n == null ? '' : n >= 5 ? 'good' : n >= 3 ? 'mid' : 'bad');

function Tabs({ items, value, onChange }: { items: [string, string, IconName, number?][]; value: string; onChange: (v: string) => void }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }} contentContainerStyle={{ paddingRight: 8 }}>
      {items.map(([k, label, icon, n]) => {
        const on = k === value;
        return (
          <Pressable key={k} accessibilityRole="tab" accessibilityState={{ selected: on }} onPress={() => onChange(k)}
            style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 13, paddingVertical: 8, borderRadius: 99, marginRight: 8,
              backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : '#e2e8f0') }}>
            <Icon name={icon} size={15} color={tfg(on ? '#fff' : C.muted)} style={{ marginRight: 6 }} />
            <Text style={{ color: tfg(on ? '#fff' : C.ink), fontWeight: '700', fontSize: 13.5 }}>{label}</Text>
            {n ? <Text style={{ color: on ? C.bg : tfg(C.muted), opacity: on ? 0.7 : 1, fontSize: 12, marginLeft: 5 }}>{n}</Text> : null}
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

function Chips({ items, tint = 'green' }: { items: string[]; tint?: any }) {
  if (!items?.length) return null;
  return <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 6 }}>{items.map((t, i) => <Pill key={i} text={t} tint={tint} />)}</View>;
}

function KV({ k, v }: { k: string; v: any }) {
  return (
    <View style={{ flexDirection: 'row', paddingVertical: 6, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
      <Text style={{ flex: 1, color: C.muted }}>{k}</Text>
      <Text style={{ fontWeight: '700', color: C.ink, textAlign: 'right', flexShrink: 1 }}>{v ?? '–'}</Text>
    </View>
  );
}

function SittingCard({ title, sub, chips, rows }: { title: string; sub?: string; chips?: string[]; rows: { subject: string; grade: string; extra?: string }[] }) {
  return (
    <View style={s.card}>
      <View style={{ flexDirection: 'row', alignItems: 'baseline', marginBottom: 6 }}>
        <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink, flex: 1 }}>{title}</Text>
        {sub ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text> : null}
      </View>
      {chips?.length ? <Chips items={chips} tint="slate" /> : null}
      <View style={{ marginTop: 8 }}>
        {rows.map((r, i) => (
          <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
            <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{r.subject}</Text>
            {r.extra ? <Text style={{ color: C.muted, fontSize: 12.5, marginRight: 8 }}>{r.extra}</Text> : null}
            <View style={{ marginBottom: -6, marginRight: -6 }}><GradeChip g={r.grade} /></View>
          </View>
        ))}
        {!rows.length ? <Text style={{ color: C.muted }}>No subjects recorded.</Text> : null}
      </View>
    </View>
  );
}

const esc = (v: any) => String(v ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);

/** A printable copy built from the report data (the website page is a full
 *  site page, so the phone lays out its own). */
function reportHtml(d: any) {
  const st = d.student || {};
  const grid = (title: string, rows: string[][]) => rows.length
    ? `<h3>${esc(title)}</h3><table>${rows.map((r) => `<tr>${r.map((c, i) => `<td${i ? ' class="r"' : ''}>${esc(c)}</td>`).join('')}</tr>`).join('')}</table>` : '';
  const parts: string[] = [];
  (d.waec_years || []).forEach((y: any) => parts.push(grid(`WAEC ${y.year} — ${y.credits} credits, ${y.distinctions} distinctions`, y.rows.map((r: any) => [r.subject, r.grade]))));
  (d.neco_years || []).forEach((y: any) => parts.push(grid(`NECO ${y.year} — ${y.credits} credits, ${y.distinctions} distinctions`, y.rows.map((r: any) => [r.subject, r.grade]))));
  (d.jamb || []).forEach((j: any) => parts.push(grid(`JAMB ${j.year} — ${j.total}`, (j.subjects || []).map((x: any) => [x.subject, String(x.score ?? '–')]))));
  if (d.mock_progress?.length) parts.push(grid('Mock JAMB', d.mock_progress.map((m: any) => [`${m.name} (${m.date || ''})`, String(m.score ?? '–')])));
  if (d.prediction) parts.push(`<p><b>Predicted JAMB:</b> ${esc(d.prediction.predicted_score)} (${esc(d.prediction.range?.low)}–${esc(d.prediction.range?.high)}, ${esc(d.prediction.confidence)} confidence). ${esc(d.prediction.recommendation || '')}</p>`);
  const r = d.readiness;
  if (r && r.status !== 'NO_DATA') parts.push(`<p><b>Admission readiness:</b> ${esc(ASP(r.status)[0])}${r.blockers?.length ? ` — ${esc(r.blockers.join('; '))}` : ''}</p>`
    + (r.eligible_categories?.length ? `<p>Eligible: ${esc(r.eligible_categories.join(', '))}</p>` : ''));
  (d.junior_sittings || []).forEach((x: any) => parts.push(grid(`${x.name} ${x.year} — position ${x.summary?.position ?? '–'} of ${x.summary?.cohort ?? '–'}, ${x.summary?.credits ?? 0} credits`,
    x.results.map((q: any) => [q.subject, q.score == null ? '–' : String(q.score), q.grade]))));
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    body{font-family:-apple-system,Roboto,Arial,sans-serif;color:#0f172a;margin:28px;font-size:13px}
    h1{margin:0;font-size:22px}h3{margin:18px 0 6px;font-size:14px;color:#3730a3}
    table{width:100%;border-collapse:collapse}td{padding:5px 6px;border-bottom:1px solid #e2e8f0}td.r{text-align:right;font-weight:700}
    .m{color:#64748b}</style></head><body>
    <h1>${esc(st.name)}</h1><div class="m">${esc([st.student_id, st.gender, st.stream].filter(Boolean).join(' · '))} · Exam report · ${esc(d.generated)}</div>
    ${parts.join('') || '<p class="m">No exam results recorded yet.</p>'}</body></html>`;
}

export function ExamReportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `/results/student/${route.params?.id}/report`);
  const d = p.data;
  const [tab, setTab] = useState<string>(route.params?.tab || '');
  useEffect(() => { if (d?.student?.name) navigation.setOptions({ title: d.student.name }); }, [d?.student?.name]);

  const print = async () => {
    const html = reportHtml(d);
    if (Platform.OS === 'web') { const w = window.open(''); w?.document.write(html); w?.document.close(); return; }
    await Print.printAsync({ html });
  };

  return (
    <PageView p={p}>{() => {
      const st = d.student || {};
      const sr = !!d.sss3_view;
      const jambBest = Math.max(0, ...(d.jamb || []).map((j: any) => Number(j.total) || 0)) || null;
      const waec = d.waec_years?.[0], neco = d.neco_years?.[0];
      const mocks = d.mock_progress || [];
      const pr = d.prediction;
      const rd = d.readiness || {};
      const asp = d.aspiration || {};
      const showAsp = asp.status && asp.status !== 'NO_TARGET';
      const jr = d.junior_sittings || [];
      const tabs: [string, string, IconName, number?][] = sr ? [
        ['waec', 'WAEC', 'ribbon', d.waec_years?.length],
        ['neco', 'NECO', 'ribbon-outline', d.neco_years?.length],
        ['jamb', 'JAMB', 'school', d.jamb?.length],
        ['mocks', 'Mocks', 'trending-up', mocks.length],
        ['admission', 'Admission', 'business'],
        ...(showAsp ? [['aspiration', 'Aspiration', 'flag'] as [string, string, IconName]] : []),
        ...(jr.length ? [['earlier', 'BECE / Entrance', 'medal', jr.length] as [string, string, IconName, number]] : []),
      ] : [
        ['earlier', d.exam_level === 'jss3' ? 'BECE' : 'Common Entrance', 'medal', jr.length],
        ...(jr.length ? [['next', jr[0].level === 'jss3' ? 'SSS1 readiness' : 'JSS1 placement', 'arrow-up-circle'] as [string, string, IconName]] : []),
      ];
      const cur = tabs.some((t) => t[0] === tab) ? tab : tabs[0][0];
      const levelTag = d.exam_level === 'jss3' ? 'JSS3' : d.exam_level === 'sss3' ? 'SSS3' : d.exam_level === 'basic6' && jr[0] ? jr[0].level_label : null;

      return (
        <>
          <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
            {/* signed in like the student list, so the school's server lets the photo through */}
            <StudentPhoto id={st.id} photo={st.photo_url} name={st.name} gender={st.gender} size={54} />
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{st.name}</Text>
              <Text style={{ color: C.muted, fontSize: 13 }}>
                {[st.student_id, st.gender, st.stream, st.is_graduated ? 'Graduate' : null, levelTag].filter(Boolean).join(' · ')}
              </Text>
              <Text style={{ color: C.faint, fontSize: 12, marginTop: 2 }}>Exam report · {d.generated}</Text>
            </View>
            <ActionMenu title="Exam report" items={[
              { icon: 'print-outline', label: 'Print or save as PDF', onPress: print },
              { icon: 'person-outline', label: 'Student profile', onPress: () => openUrl(navigation, d.urls.profile, 'Profile') },
              sr && mocks.length ? { icon: 'sparkles-outline', label: 'JAMB outlook', onPress: () => navigation.navigate('ExamPrediction', { url: `/results/predictions/student/${st.id}` }) } : false,
            ]} />
          </View>

          {d.missing?.length ? (
            <View style={[s.card, { backgroundColor: tbg('#fffbeb'), borderWidth: 1, borderColor: tbd('#fde68a') }]}>
              <Text style={{ fontWeight: '700', color: tfg('#92400e'), marginBottom: 4 }}>No {d.missing.map((m: any) => m.label).join(', ')} result for {d.exam_year} yet</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 4 }}>
                {d.missing.filter((m: any) => m.can_add).map((m: any) => (
                  <Button key={m.label} kind="soft" icon="add" title={`Add ${m.label}`} onPress={() => openUrl(navigation, m.url, `Add ${m.label}`)} />
                ))}
              </View>
            </View>
          ) : null}

          {sr ? (
            <Tiles hero items={[
              { label: 'WAEC credits', value: waec ? waec.credits : '–', sub: waec ? `${waec.year} · ${pl(waec.distinctions, 'distinction')}` : 'Not recorded', tone: credTone(waec?.credits) },
              { label: 'NECO credits', value: neco ? neco.credits : '–', sub: neco ? `${neco.year} · ${pl(neco.distinctions, 'distinction')}` : 'Not recorded', tone: credTone(neco?.credits) },
              { label: 'Best JAMB', value: jambBest ?? '–', sub: d.admission?.jamb_band || (jambBest ? '' : 'Not recorded'), tone: jambBest == null ? '' : jambBest >= 200 ? 'good' : jambBest >= 160 ? 'mid' : 'bad' },
              pr ? { label: 'Predicted JAMB', value: pr.predicted_score, sub: `${pr.range?.low}–${pr.range?.high} · ${mocks.length} mock${mocks.length === 1 ? '' : 's'}` }
                : { label: 'Mocks taken', value: mocks.length, sub: mocks.length ? `Last ${mocks[mocks.length - 1].score}` : 'None yet' },
              { label: 'Admission', value: ASP(rd.status || 'NO_DATA')[0], sub: rd.eligible_categories?.length ? `${rd.eligible_categories.length} categories open` : rd.blockers?.[0] || '',
                tone: rd.status === 'READY' ? 'good' : rd.status === 'CONDITIONAL' || rd.status === 'AT_RISK' ? 'mid' : rd.status === 'NOT_READY' ? 'bad' : '' },
              showAsp && { label: 'Aspiration', value: asp.status_label || ASP(asp.status)[0], sub: asp.course || '',
                tone: asp.status === 'ON_TRACK' ? 'good' : asp.status === 'CLOSE' ? 'mid' : asp.status === 'OFF_TRACK' ? 'bad' : '' },
            ]} />
          ) : null}

          <Tabs items={tabs} value={cur} onChange={setTab} />

          {cur === 'waec' || cur === 'neco' ? (() => {
            const ys = (cur === 'waec' ? d.waec_years : d.neco_years) || [];
            if (!ys.length) return <Blank icon="ribbon-outline" title={`No ${cur.toUpperCase()} results`} text="Nothing recorded for this student yet." />;
            return ys.map((y: any) => (
              <SittingCard key={y.year} title={`${cur.toUpperCase()} ${y.year}`} sub={`${pl(y.credits, 'credit')} · ${pl(y.distinctions, 'distinction')}`}
                rows={y.rows} />
            ));
          })() : null}

          {cur === 'jamb' ? (
            d.jamb?.length ? d.jamb.map((j: any) => (
              <Panel key={j.year} icon="school" title={`JAMB ${j.year}`} sub={(j.level || '').replace(/_/g, ' ').toLowerCase().replace(/^\w/, (c: string) => c.toUpperCase())}
                right={<Text style={{ fontFamily: F.head, fontSize: 22, color: C.brand }}>{j.total}</Text>}>
                <HBars rows={j.subjects || []} max={100} label={(x: any) => x.subject} value={(x: any) => x.score} />
              </Panel>
            )) : <Blank icon="school-outline" title="No JAMB result" text="Nothing recorded for this student yet." />
          ) : null}

          {cur === 'mocks' ? (
            <>
              {pr ? (
                <View style={[s.card, { backgroundColor: C.brand }]}>
                  <Text style={{ color: tfg('#c7d2fe'), fontSize: 12.5, fontWeight: '700' }}>PREDICTED JAMB</Text>
                  <View style={{ flexDirection: 'row', alignItems: 'baseline', marginTop: 2 }}>
                    <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 34 }}>{pr.predicted_score}</Text>
                    <Text style={{ color: tfg('#e0e7ff'), marginLeft: 8 }}>range {pr.range?.low}–{pr.range?.high}</Text>
                  </View>
                  <Text style={{ color: tfg('#e0e7ff'), marginTop: 2 }}>
                    {[pr.confidence ? `${pr.confidence} confidence${pr.confidence_level != null ? ` (${pr.confidence_level}%)` : ''}` : null,
                      pr.trend ? `${pr.trend}${pr.improvement_trend ? ` (${pr.improvement_trend > 0 ? '+' : ''}${pr.improvement_trend})` : ''}` : null].filter(Boolean).join(' · ')}
                  </Text>
                  {pr.recommendation ? <Text style={{ color: '#fff', marginTop: 8 }}>{pr.recommendation}</Text> : null}
                </View>
              ) : null}
              {mocks.length ? (
                <Panel icon="trending-up" title="Mock JAMB progress" sub={`${mocks.length} sitting${mocks.length === 1 ? '' : 's'}`}>
                  {mocks.length > 1 ? <LineChart labels={mocks.map((m: any, i: number) => `M${i + 1}`)} series={[{ name: 'Score', values: mocks.map((m: any) => m.score) }]} min={0} max={400} /> : null}
                  {mocks.map((m: any, i: number) => (
                    <View key={i} style={{ flexDirection: 'row', paddingVertical: 7, borderTopWidth: i || mocks.length > 1 ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.ink, fontWeight: '600' }}>{m.name}</Text>
                        {m.date ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{m.date}</Text> : null}
                      </View>
                      <Text style={{ fontWeight: '800', color: C.ink }}>{m.score ?? '–'}</Text>
                    </View>
                  ))}
                </Panel>
              ) : <Blank icon="trending-up-outline" title="No mocks yet" text="This student has not sat a Mock JAMB." />}
              {d.standing?.latest ? (
                <Panel icon="podium" title="Standing in the cohort" sub={`${d.standing.latest.exam} · ${d.standing.latest.cohort_size} students`}>
                  <KV k="Percentile" v={`${d.standing.latest.percentile}th`} />
                  <KV k="Score vs cohort mean" v={`${d.standing.latest.score} vs ${d.standing.latest.cohort_mean}`} />
                  <KV k="z-score" v={d.standing.latest.z} />
                  {d.standing.z_trend != null ? <KV k="Change across mocks" v={`${d.standing.z_trend > 0 ? '+' : ''}${d.standing.z_trend} (${d.standing.z_trend > 0.1 ? 'moving up' : d.standing.z_trend < -0.1 ? 'slipping' : 'steady'})`} /> : null}
                </Panel>
              ) : null}
            </>
          ) : null}

          {cur === 'admission' ? (() => {
            const a = d.admission || {};
            const [lab, tint, col] = ASP(rd.status || 'NO_DATA');
            return (
              <>
                <View style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd(col) }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ fontFamily: F.head, fontSize: 18, color: tfg(col), flex: 1 }}>{lab}</Text>
                    {rd.source ? <Pill text={`${rd.source} data`} tint="slate" /> : null}
                  </View>
                  {rd.waec ? <KV k="Credits" v={`${rd.waec.credits}${rd.waec.missing_core?.length ? ` · missing ${rd.waec.missing_core.join(' & ')}` : ''}`} /> : null}
                  {rd.jamb ? <KV k="JAMB" v={`${rd.jamb.score} — ${rd.jamb.band}`} /> : null}
                  {rd.aggregate ? <KV k="Post-UTME aggregate" v={`${rd.aggregate.aggregate}/100`} /> : null}
                  {rd.blockers?.length ? (
                    <View style={{ marginTop: 8 }}>
                      {rd.blockers.map((b: string, i: number) => (
                        <View key={i} style={{ flexDirection: 'row', marginTop: 3 }}>
                          <Icon name="alert-circle" size={15} color={tfg('#b91c1c')} style={{ marginRight: 6, marginTop: 1 }} />
                          <Text style={{ color: tfg('#7f1d1d'), flex: 1 }}>{b}</Text>
                        </View>
                      ))}
                    </View>
                  ) : null}
                  {rd.eligible_categories?.length ? <><Text style={{ color: C.muted, marginTop: 10, fontSize: 12.5 }}>Eligible categories</Text><Chips items={rd.eligible_categories} /></> : null}
                </View>
                {d.jamb_combo?.intended?.length ? (
                  <Panel icon="git-compare" title="Intended JAMB combination" sub={d.jamb_combo.intended.join(', ')}>
                    {(d.jamb_combo.categories || []).map((c: any, i: number) => (
                      <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 5 }}>
                        <Icon name={c.fits ? 'checkmark-circle' : 'close-circle'} size={16} color={tfg(c.fits ? '#059669' : '#dc2626')} style={{ marginRight: 6 }} />
                        <Text style={{ flex: 1, color: C.ink }}>{c.name}{c.missing?.length ? <Text style={{ color: C.muted }}>  needs {c.missing.join(', ')}</Text> : null}</Text>
                      </View>
                    ))}
                  </Panel>
                ) : null}
                {a.categories ? (
                  <Panel icon="business" title="Against the requirements" sub={a.reference || 'Recorded results'}>
                    <KV k="Best JAMB" v={a.jamb_best != null ? `${a.jamb_best} — ${a.jamb_band}` : '–'} />
                    <KV k="O'level credits" v={a.credit_count} />
                    <KV k="English · Maths" v={`${a.has_english ? 'Yes' : 'No'} · ${a.has_maths ? 'Yes' : 'No'}`} />
                    <KV k="5-credit baseline" v={a.meets_ssc ? 'Met' : 'Not met'} />
                    <Text style={{ color: C.muted, marginTop: 10, marginBottom: 2, fontSize: 12.5 }}>Faculties · {a.eligible_count ?? 0} of {a.categories.length} open</Text>
                    {a.categories.map((c: any, i: number) => (
                      <View key={i} style={{ paddingVertical: 6, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <Icon name={c.eligible ? 'checkmark-circle' : 'close-circle'} size={16} color={tfg(c.eligible ? '#059669' : '#dc2626')} style={{ marginRight: 6 }} />
                          <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{c.name}</Text>
                          <Text style={{ color: tfg(c.jamb_ok ? C.muted : '#dc2626'), fontSize: 12.5 }}>JAMB {c.jamb_required}+</Text>
                        </View>
                        {c.missing?.length ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5, marginLeft: 22 }}>Needs a credit in {c.missing.join(', ')}</Text> : null}
                      </View>
                    ))}
                  </Panel>
                ) : null}
                {a.eligible_courses?.length ? (
                  <Panel icon="school" title="Courses within reach" sub={`${a.eligible_course_count ?? a.eligible_courses.length} courses`}>
                    {a.eligible_courses.slice(0, 30).map((c: any, i: number) => (
                      <View key={i} style={{ flexDirection: 'row', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                        <View style={{ flex: 1 }}>
                          <Text style={{ color: C.ink, fontWeight: '600' }}>{c.course}</Text>
                          <Text style={{ color: C.muted, fontSize: 12.5 }}>{c.faculty}</Text>
                        </View>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>JAMB {c.jamb_required}+</Text>
                      </View>
                    ))}
                    {(a.eligible_course_count || 0) > 30 ? <Text style={{ color: C.muted, marginTop: 6, fontSize: 12.5 }}>Showing 30 of {a.eligible_course_count}.</Text> : null}
                  </Panel>
                ) : null}
                {!a.categories && rd.status === 'NO_DATA' ? <Blank icon="business-outline" title="Nothing to check yet" text="Add WAEC/NECO and JAMB (or mock) results to see admission readiness." /> : null}
              </>
            );
          })() : null}

          {cur === 'aspiration' && showAsp ? (() => {
            const [lab, , col] = ASP(asp.status);
            const pct = asp.target && asp.projected != null ? Math.min(100, Math.round((asp.projected / asp.target) * 100)) : null;
            return (
              <>
                <AdmissionAggregates at={d.admission_target} />
                <View style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd(col) }]}>
                  <Text style={{ fontFamily: F.head, fontSize: 18, color: tfg(col) }}>{asp.status_label || lab}</Text>
                  <Text style={{ color: C.ink, marginTop: 2 }}>{[asp.course, asp.university, asp.department].filter(Boolean).join(' · ')}</Text>
                  {pct != null ? (
                    <View style={{ marginTop: 10 }}>
                      <View style={{ flexDirection: 'row' }}>
                        <Text style={{ flex: 1, color: C.muted, fontSize: 12.5 }}>Projected JAMB {asp.projected} of target {asp.target}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{asp.gap > 0 ? `${asp.gap} to go` : 'Target met'}</Text>
                      </View>
                      {asp.projected_detail ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 2 }}>{asp.projected_detail}</Text> : null}
                      <View style={{ height: 9, backgroundColor: tbg('#eef2f7'), borderRadius: 99, marginTop: 5, overflow: 'hidden' }}>
                        <View style={{ width: `${pct}%`, height: '100%', backgroundColor: tbg(col), borderRadius: 99 }} />
                      </View>
                    </View>
                  ) : null}
                  {asp.missing_jamb?.length ? <Text style={{ color: tfg(col), marginTop: 8, fontSize: 13 }}>Missing required JAMB subject(s): <Text style={{ fontWeight: '700', color: tfg(col) }}>{asp.missing_jamb.join(', ')}</Text></Text> : null}
                  {asp.missing_waec?.length ? <Text style={{ color: tfg(col), marginTop: 4, fontSize: 13 }}>O'level not yet projected to credit: <Text style={{ fontWeight: '700', color: tfg(col) }}>{asp.missing_waec.join(', ')}</Text></Text> : null}
                </View>
                {d.subject_diag?.length ? (
                  <Panel icon="locate" title="Where the gap is" sub="Target-course subjects by mock average">
                    {d.subject_diag.map((x: any, i: number) => {
                      const [c, l] = LV[x.level] || LV.no_data;
                      return (
                        <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                          <Text style={{ flex: 1, color: C.ink }}>{x.subject}</Text>
                          <Text style={{ color: tfg(c), fontWeight: '700' }}>{l}{x.avg != null ? ` · ${x.avg}` : ''}</Text>
                        </View>
                      );
                    })}
                  </Panel>
                ) : null}
              </>
            );
          })() : null}

          {cur === 'aspiration' && d.recommendations?.length ? (
            <Panel icon="bulb" title="Also projected competitive for" sub="At their target institution">
              {d.recommendations.map((r: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink, fontWeight: '600' }}>{r.course}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{[r.department, `cut-off ${r.cutoff}`, r.subject_fit ? 'subjects fit' : null].filter(Boolean).join(' · ')}</Text>
                  </View>
                  <Text style={{ color: tfg('#059669'), fontWeight: '800' }}>+{r.margin}</Text>
                </View>
              ))}
            </Panel>
          ) : null}

          {cur === 'earlier' ? (
            jr.length ? jr.map((x: any, i: number) => {
              const m = x.summary || {};
              return (
                <SittingCard key={i} title={`${x.name} ${x.year}`} sub={`${x.level_label || ''} · ${x.body === 'state' ? 'State' : 'Federal'}`}
                  chips={[m.position != null ? `Position ${m.position} of ${m.cohort}` : null, pl(m.credits, 'credit'), pl(m.distinctions, 'distinction'),
                    m.avg_pct != null ? `Average ${m.avg_pct}%` : null, m.total != null ? `Total ${m.total}` : null,
                    `Eng & Maths credit: ${m.core_credits ? 'Yes' : 'No'}`, m.exam_number ? `Exam no. ${m.exam_number}` : null].filter(Boolean) as string[]}
                  rows={x.results.map((r: any) => ({ subject: r.subject, grade: r.grade, extra: [r.score != null ? String(r.score) : null, r.label].filter(Boolean).join(' · ') }))} />
              );
            }) : <Blank icon="medal-outline" title="No results yet"
              text={`No ${d.exam_level === 'jss3' ? 'State BECE or NECO BECE' : 'Common Entrance'} results recorded yet.`} />
          ) : null}

          {cur === 'next' && jr[0] ? (() => {
            const x = jr[0], n = x.next || {};
            const jss = x.level === 'jss3';
            let good = !!n.meets, head = n.meets ? 'Meets the benchmark' : 'Below the benchmark';
            if (!jss && n.admitted != null) { good = !!n.admitted; head = n.admitted ? `Admitted${n.placement ? ` — ${n.placement}` : ''}` : 'Not admitted'; }
            else if (!jss && n.above_cutoff != null) { good = !!n.above_cutoff; head = `${n.above_cutoff ? 'Above' : 'Below'} the cut-off — total ${n.total} vs ${Math.round(n.cutoff)}`; }
            return (
              <>
                <View style={[s.card, { backgroundColor: tbg(good ? '#059669' : '#ea580c') }]}>
                  <Text style={{ color: '#fff', opacity: 0.85, fontSize: 12.5, fontWeight: '700' }}>{jss ? 'SSS1 READINESS' : 'JSS1 PLACEMENT'} · FROM {x.name.toUpperCase()} {x.year}</Text>
                  <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 20, marginTop: 4 }}>{head}</Text>
                  <Text style={{ color: '#fff', marginTop: 4 }}>
                    {!jss ? `${n.meets ? 'Meets' : 'Below'} the benchmark · ` : ''}Benchmark: {n.benchmark}+ credits including English & Mathematics · has {n.credits} credit(s).
                    {!n.meets && n.credits_short ? ` Needs ${n.credits_short} more credit(s).` : ''}
                    {!n.meets && n.missing_core?.length ? ` No credit yet in ${n.missing_core.join(' & ')}.` : ''}
                  </Text>
                  {jss ? <Text style={{ color: '#fff', opacity: 0.8, fontSize: 12, marginTop: 6 }}>Guidance only.</Text> : null}
                </View>
                <View style={s.card}>
                  {n.stream ? <KV k="Suggested SSS stream" v={n.stream} /> : null}
                  {n.stream_scores ? Object.entries(n.stream_scores).map(([k, v]: any) => <KV key={k} k={`  ${k}`} v={`${v}%`} />) : null}
                  {n.cutoff != null && n.total != null ? <KV k={`Total vs cut-off`} v={`${n.total} vs ${Math.round(n.cutoff)} (${n.above_cutoff ? 'above' : 'below'})`} /> : null}
                  {n.admitted != null ? <KV k="Admission" v={n.admitted ? 'Admitted / placed' : 'Not admitted'} /> : null}
                  {n.placement ? <KV k={jss ? 'Placement' : 'School offered'} v={n.placement} /> : null}
                  <Text style={{ color: C.muted, marginTop: 10, fontSize: 12.5 }}>Strongest subjects</Text>
                  {n.strongest?.length ? <Chips items={n.strongest.map((r: any) => `${r.subject} · ${r.grade}`)} /> : <Text style={{ color: C.muted }}>–</Text>}
                  <Text style={{ color: C.muted, marginTop: 10, fontSize: 12.5 }}>Needs most work</Text>
                  {n.weakest?.length ? <Chips items={n.weakest.map((r: any) => `${r.subject} · ${r.grade}`)} tint="rose" /> : <Text style={{ color: C.muted }}>No subject below credit</Text>}
                </View>
              </>
            );
          })() : null}
        </>
      );
    }}</PageView>
  );
}

const AGG_COL: Record<string, string> = { safe: '#137333', borderline: '#946200', risky: '#b3261e' };
const g = (x: number) => String(Math.round(x * 100) / 100);

/** Each choice on the student's profile: current aggregate, the target
 *  (cut-off + margin, where "Safe" starts) and the gap, with each
 *  institution's own formula. */
export function AdmissionAggregates({ at }: { at: any }) {
  if (!at || !at.choices?.length) return null;
  const src = at.jamb ? `JAMB used: ${at.jamb.score} (${String(at.jamb.label).replace(/[Yy]our /g, '')}${at.jamb.detail ? `: ${at.jamb.detail}` : ''})` : 'No JAMB score yet';
  const ol = ({ actual: 'WAEC results', mock: 'latest Mock WAEC' } as any)[at.olevel_source] || 'no grades yet';
  return (
    <>
      <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>
        Admission aggregate, with each institution's own formula. {src} · O'level: {ol}{at.choices.some((t: any) => t.formula?.putme_mult) ? ` · PUTME: ${at.putme_pct}% expected` : ''}.
      </Text>
      {at.choices.map((t: any) => {
        const col = AGG_COL[t.label] || '#5f6368';
        const f = t.formula || {};
        return (
          <View key={`${t.university_id}-${t.course_id}`} style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd(col) }]}>
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Text style={{ flex: 1, fontFamily: F.headSemi, color: C.ink }}>{t.head}: {t.course} · {t.abbreviation || t.university}</Text>
              {t.label ? <Text style={{ color: tfg(col), fontWeight: '700' }}>{t.label_text}</Text> : null}
            </View>
            {t.status === 'ok' ? (
              <>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8, gap: 16 }}>
                  {[[g(t.aggregate), 'Current'], [g(t.target), 'Target (safe)'],
                    [`${t.to_target >= 0 ? '+' : ''}${g(t.to_target)}`, t.to_target >= 0 ? 'Above target' : 'Below target'],
                    [g(t.cutoff.aggregate), `Cut-off${t.cutoff.estimated ? ' (est.)' : ''}${t.scale !== 100 ? ` · of ${g(t.scale)}` : ''}`]].map(([v, l], i) => (
                    <View key={l}>
                      <Text style={{ fontFamily: F.head, fontSize: 20, color: i === 2 ? tfg(t.to_target >= 0 ? '#137333' : '#b3261e') : C.ink }}>{v}</Text>
                      <Text style={{ color: C.muted, fontSize: 11.5 }}>{l}</Text>
                    </View>
                  ))}
                </View>
                <View style={{ height: 8, backgroundColor: tbg('#eef2f7'), borderRadius: 99, marginTop: 8, overflow: 'hidden' }}>
                  <View style={{ width: `${t.progress || 0}%`, height: '100%', backgroundColor: tbg(col), borderRadius: 99 }} />
                </View>
                <Text style={{ color: C.ink, fontSize: 12.5, marginTop: 6 }}>
                  {t.to_target >= 0 ? 'At or above the target.' : `To reach the target: ${f.putme_mult ? (t.safe_putme == null ? "PUTME alone can't close it; " : t.safe_putme ? `PUTME ${t.safe_putme}/${f.putme_max}, or ` : '') : ''}${t.safe_jamb == null ? "JAMB alone can't close it." : `JAMB ${t.safe_jamb}${t.jamb_used != null && t.safe_jamb > t.jamb_used ? ` (+${t.safe_jamb - t.jamb_used})` : ''}.`}`}
                </Text>
                <Text style={{ color: C.muted, fontSize: 11.5, marginTop: 2 }}>{f.text}{f.confirmed ? '' : ' · formula not yet confirmed'}</Text>
              </>
            ) : t.status === 'no_jamb' ? <Text style={{ color: C.muted, marginTop: 6 }}>No JAMB score yet, so no current aggregate.</Text>
              : <Text style={{ color: C.ink, marginTop: 6 }}>Current aggregate {g(t.aggregate)}. No cut-off for this course yet, so no target.</Text>}
            {(t.reasons || []).map((r: string) => <Text key={r} style={{ color: tfg('#b3261e'), fontSize: 12, marginTop: 4 }}>⚠ {r}</Text>)}
          </View>
        );
      })}
    </>
  );
}

