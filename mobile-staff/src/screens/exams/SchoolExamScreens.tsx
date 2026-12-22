import React, { useEffect, useMemo, useState } from 'react';
import { Alert, Pressable, TextInput, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import { act, canWrite, download, openUrl, queryOf, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero } from '../../kit';
import { Button, C, F, Field, Icon, IconName, s, Text } from '../../ui';
import { Cols, CompareRows, HBars, LineChart, Panel, StackBar, Table, n1 } from '../results/charts';
import { tbg, tfg, tbd } from '../../theme';

/* JSS3 (BECE) and Basic 6 (Common Entrance / NCEE) exams: the levels hub,
 * each level's dashboard with filters, entry by student or by subject,
 * quick entry and spreadsheet import, analytics, state-vs-federal compare,
 * subject and student pages, the broadsheet and the grading settings. */

type Lv = 'jss3' | 'basic6';
const lvOf = (url: string): Lv => (/\/basic6-exams/.test(url) ? 'basic6' : 'jss3');
const bodyOf = (url: string) => (/\/federal\//.test(url) || queryOf(url).body === 'federal' ? 'federal' : 'state');
const root = (lv: Lv) => `/${lv}-exams`;
const LVNAME: Record<Lv, string> = { jss3: 'JSS3', basic6: 'Basic 6' };

export const KIND_COL: Record<string, string> = { distinction: '#059669', credit: '#2563eb', pass: '#d97706', fail: '#dc2626' };
const KIND_BG: Record<string, string> = { distinction: '#d1fae5', credit: '#dbeafe', pass: '#fef3c7', fail: '#fee2e2' };

const ABBR: Record<string, string> = {
  'english studies': 'Eng', 'english language': 'Eng', english: 'Eng', mathematics: 'Maths', 'basic science': 'B.Sci', 'basic technology': 'B.Tech',
  'basic science and technology': 'BST', 'national values education': 'NVE', 'pre-vocational studies': 'PVS', 'cultural and creative arts': 'CCA',
  'christian religious studies': 'CRS', 'islamic studies': 'IRS', 'islamic religious studies': 'IRS', 'business studies': 'Bus.St', 'social studies': 'Soc.St',
  'civic education': 'Civic', 'verbal reasoning': 'Verbal', 'quantitative reasoning': 'Quant', 'general paper': 'GP', 'physical and health education': 'PHE',
  'agricultural science': 'Agric', 'home economics': 'Home Ec', 'computer studies': 'Comp', 'french': 'French', 'arabic': 'Arabic',
};
export const abbr = (sub: string) => {
  const k = String(sub || '').trim();
  if (ABBR[k.toLowerCase()]) return ABBR[k.toLowerCase()];
  const w = k.split(/\s+/).filter((x) => x && !/^(and|of|the|&)$/i.test(x));
  return w.length >= 3 ? w.map((x) => x[0].toUpperCase()).join('') : w.length === 2 ? `${w[0].slice(0, 4)}.${w[1].slice(0, 3)}` : k.slice(0, 7);
};

type Band = { grade: string; kind: string; label: string; min: number };
const bandsOf = (sc: any): Band[] => [...(sc?.bands || [])].sort((a: Band, b: Band) => b.min - a.min);
const kindOf = (bands: Band[], g: string) => bands.find((b) => b.grade === String(g || '').toUpperCase())?.kind || '';
function gradeFor(bands: Band[], score: any, max: number) {
  const v = parseFloat(String(score));
  if (!Number.isFinite(v)) return '';
  const pct = (v / (max || 100)) * 100;
  return (bands.find((b) => pct >= b.min) || bands[bands.length - 1])?.grade || '';
}
const yearOpts = (ys: any[], cur?: any) => Array.from(new Set([...(ys || []), ...(cur ? [cur] : [])].map(Number))).sort((a, b) => b - a).map((y) => ({ value: y, label: String(y) }));

function GChip({ g, label, bands, score }: { g: string; label?: string; bands: Band[]; score?: any }) {
  const k = kindOf(bands, g);
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(KIND_BG[k] || '#f1f5f9'), borderRadius: 8, paddingHorizontal: 7, paddingVertical: 3, marginRight: 6, marginBottom: 6 }}>
      {label ? <Text style={{ color: C.slate, fontSize: 12, marginRight: 4 }} numberOfLines={1}>{label}</Text> : null}
      <Text style={{ color: tfg(KIND_COL[k] || C.ink), fontWeight: '800', fontSize: 12.5 }}>{g || '–'}</Text>
      {score != null && score !== '' ? <Text style={{ color: C.muted, fontSize: 11.5, marginLeft: 3 }}>{n1(score)}</Text> : null}
    </View>
  );
}

function KindBar({ counts }: { counts: Record<string, number> }) {
  const parts = ['distinction', 'credit', 'pass', 'fail'].map((k) => ({ label: k[0].toUpperCase() + k.slice(1), value: counts?.[k] || 0, color: tfg(KIND_COL[k]) }));
  return parts.some((p) => p.value) ? <StackBar parts={parts} /> : null;
}

function GradeBars({ dist, bands }: { dist: Record<string, number>; bands: Band[] }) {
  const tone = (k: string) => (k === 'distinction' || k === 'credit' ? 'good' : k === 'pass' ? 'mid' : 'bad');
  return <Cols bars={bands.map((b) => ({ label: b.grade, value: dist?.[b.grade] || 0, tone: tone(b.kind) }))} />;
}

/* ------------------------------------------------------------------ */
/* Exam levels hub                                                      */
/* ------------------------------------------------------------------ */
const FA: Record<string, IconName> = {
  'fa-arrow-trend-down': 'trending-down', 'fa-arrow-trend-up': 'trending-up', 'fa-bullseye': 'locate',
  'fa-circle-exclamation': 'alert-circle', 'fa-triangle-exclamation': 'warning', 'fa-chart-line': 'analytics',
  'fa-plus': 'add-circle', 'fa-gear': 'settings', 'fa-file-import': 'cloud-upload', 'fa-table': 'grid',
  'fa-scale-balanced': 'git-compare', 'fa-chart-pie': 'pie-chart', 'fa-users': 'people', 'fa-list': 'list',
};
const faIcon = (n: string, dflt: IconName = 'arrow-forward-circle'): IconName => FA[n] || dflt;
const TONE_COL: Record<string, string> = { good: C.good, bad: C.bad, mid: C.warn, warn: C.warn };

export function ExamLevelsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/exam-levels/');
  const go = (u: string, t?: string) => u && openUrl(navigation, u, t);
  return (
    <PageView p={p}>{() => {
      const h = p.data.hub || {};
      const t = h.totals || {};
      return (
        <>
          <Head title="Exam levels" sub="Every external exam your school sits, from Basic 6 to SSS3" />
          <KeyHero kicker="Candidates" value={t.candidates ?? 0}
            chips={[[t.exams ?? 0, 'exams with results'], [t.levels ?? (h.levels || []).length, 'levels']]} />
          {(h.attention || []).length ? (
            <Panel icon="flag" title="Needs attention">
              {h.attention.map((a: any, i: number) => (
                <Pressable key={i} onPress={() => go(a.href)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                  <Icon name={faIcon(a.icon, 'alert-circle')} size={18} color={tfg(TONE_COL[a.tone] || C.slate)} />
                  <Text style={{ flex: 1, color: C.ink, marginHorizontal: 10, fontSize: 13.5 }}>{a.text}</Text>
                  <Text style={{ color: C.brand, fontWeight: '700', fontSize: 12.5 }}>{a.action}</Text>
                </Pressable>
              ))}
            </Panel>
          ) : null}
          {(h.levels || []).map((lv: any) => (
            <Panel key={lv.key || lv.title} icon="school" title={lv.title} sub={[lv.sub, lv.students != null ? `${lv.students} in ${lv.class_name || 'class'}` : ''].filter(Boolean).join(' · ')}>
              {lv.missing_class ? <Banner tone="warn" text={`No ${lv.class_name || 'class'} class found, so its candidates can't be listed.`} /> : null}
              {(lv.exams || []).map((e: any, i: number) => (
                <Pressable key={i} onPress={() => go(e.href, e.name)} style={{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{e.name} {e.tag ? <Text style={{ color: C.muted, fontWeight: '400', fontSize: 12 }}>· {e.tag}</Text> : null}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{e.value != null ? `${e.measure || e.label}${e.period ? ` · ${e.period}` : ''}` : 'No results yet'}</Text>
                    </View>
                    {e.value != null ? (
                      <View style={{ alignItems: 'flex-end' }}>
                        <Text style={{ fontFamily: F.bold, fontSize: 18, color: C.ink }}>{n1(e.value)}{e.unit || ''}</Text>
                        {e.delta != null ? <Text style={{ fontSize: 12, color: tfg(e.delta >= 0 ? C.good : C.bad) }}>{e.delta >= 0 ? '▲' : '▼'} {n1(Math.abs(e.delta))}{e.delta_unit || ''}{e.prev_period ? ` vs ${e.prev_period}` : ''}</Text> : null}
                      </View>
                    ) : e.add_href ? <Badge text="Add" tint="indigo" /> : null}
                  </View>
                  {e.meter != null ? (
                    <View style={{ height: 6, borderRadius: 3, backgroundColor: tbg('#eef2f7'), marginTop: 7, overflow: 'hidden' }}>
                      <View style={{ width: `${Math.max(0, Math.min(100, e.meter))}%`, height: 6, backgroundColor: tbg(TONE_COL[e.tone] || C.brand) }} />
                    </View>
                  ) : null}
                  {(e.facts || []).length ? (
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6 }}>
                      {e.facts.map(([k, v]: any, j: number) => <Text key={j} style={{ color: C.slate, fontSize: 12, marginRight: 12 }}>{k} <Text style={{ fontWeight: '700', color: C.ink }}>{v}</Text></Text>)}
                    </View>
                  ) : null}
                  {e.value == null && e.add_href ? <Button title="Enter results" kind="soft" icon="add" onPress={() => go(e.add_href)} style={{ marginTop: 8 }} /> : null}
                </Pressable>
              ))}
              {(lv.links || []).length ? (
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8 }}>
                  {lv.links.map(([ic, label, url]: any, j: number) => (
                    <Pressable key={j} onPress={() => go(url, label)} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: C.bg, borderRadius: 16, paddingHorizontal: 10, paddingVertical: 6, marginRight: 6, marginBottom: 6 }}>
                      <Icon name={faIcon(ic)} size={14} color={C.brand} />
                      <Text style={{ color: C.brand, fontSize: 12.5, marginLeft: 5, fontWeight: '600' }}>{label}</Text>
                    </Pressable>
                  ))}
                </View>
              ) : null}
            </Panel>
          ))}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Dashboard                                                            */
/* ------------------------------------------------------------------ */
function BodySeg({ d, value, onChange }: { d: any; value: string; onChange: (v: string) => void }) {
  const b = d?.L?.bodies || {};
  return <Seg value={value} onChange={onChange} options={[{ value: 'state', label: b.state?.name || 'State' }, { value: 'federal', label: b.federal?.name || 'Federal' }]} />;
}

function ExportSheet({ open, onClose, lv, body, year, cols }: { open: boolean; onClose: () => void; lv: Lv; body: string; year: any; cols: any }) {
  const [type, setType] = useState<'students' | 'subjects'>('students');
  const [fmt, setFmt] = useState('pdf');
  const [on, setOn] = useState<Record<string, boolean>>({});
  const list: any[] = cols?.[type] || [];
  useEffect(() => { setOn(Object.fromEntries(list.map((c: any) => [c[0], !!c[2]]))); }, [type, open]); // eslint-disable-line
  const go = async () => {
    const url = fmt === 'excel' ? withQuery(`${root(lv)}/${body}/export`, { format: 'excel', year })
      : withQuery(`${root(lv)}/${body}/export`, { format: fmt, year, type, cols: Object.keys(on).filter((k) => on[k]).join(',') });
    onClose();
    await download(url, `${LVNAME[lv]} ${body} ${year}`);
  };
  return (
    <Sheet open={open} title="Export results" onClose={onClose}>
      <Seg value={fmt} onChange={setFmt} options={[{ value: 'pdf', label: 'PDF' }, { value: 'word', label: 'Word' }, { value: 'image', label: 'Image' }, { value: 'excel', label: 'Excel' }]} />
      {fmt !== 'excel' ? (
        <>
          <Seg value={type} onChange={setType} options={[{ value: 'students', label: 'Students list' }, { value: 'subjects', label: 'Subject analysis' }]} />
          <Text style={{ color: C.muted, fontSize: 12.5, marginVertical: 6 }}>Columns</Text>
          {list.map((c: any) => <Check key={c[0]} label={c[1]} value={!!on[c[0]]} onChange={(v) => setOn({ ...on, [c[0]]: v })} />)}
        </>
      ) : <Text style={{ color: C.muted, marginVertical: 8 }}>Every candidate with every subject's grade and score, one sheet.</Text>}
      <Button title="Download" icon="download" onPress={go} style={{ marginTop: 10 }} />
    </Sheet>
  );
}

const NUMS = [1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => ({ value: n, label: `${n}+` }));

export function SchoolExamScreen({ navigation, route }: any) {
  const lv = lvOf(route.params?.url || '/jss3-exams/');
  const p = useSite(route.params?.url || `${root(lv)}/`);
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const [picking, setPicking] = useState(false);
  const [picked, setPicked] = useState<Record<number, boolean>>({});
  const [exp, setExp] = useState(false);
  const [filters, setFilters] = useState(false);
  const d = p.data;
  const body = d?.body || bodyOf(p.url);
  const year = d?.year;
  const sub = (x: string) => canWrite(d, `${lv}_${x}`);
  const open = (u: string, t?: string) => openUrl(navigation, u, t);
  const delPicked = () => {
    const ids = Object.keys(picked).filter((k) => picked[+k]);
    if (!ids.length) return notify('error', 'Tick the candidates to delete first.');
    Alert.alert('Delete results?', `Delete ${d?.scheme?.exam_name || ''} ${year} results for ${ids.length} candidate${ids.length === 1 ? '' : 's'}? This can't be undone.`, [
      { text: 'Cancel', style: 'cancel' },
      { text: 'Delete', style: 'destructive', onPress: async () => {
        const r = await act(`${root(lv)}/${body}/delete-bulk`, { year, ids });
        if (!r.ok) return notify('error', r.error || 'Not deleted.');
        notify('success', r.message || 'Deleted.'); setPicking(false); setPicked({}); p.refresh();
      } },
    ]);
  };
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {};
      const k = st.kpis || {};
      const sc = d.scheme || st.scheme || {};
      const bands = bandsOf(sc);
      const L = d.L || {};
      const ql = q.trim().toLowerCase();
      const cands = (d.candidates || []).filter((c: any) => !ql || [c.name, c.student_code, c.exam_number].some((x) => String(x || '').toLowerCase().includes(ql)));
      const nf = [d.f_subject, d.f_grade, d.min_d, d.min_c].filter(Boolean).length;
      const view = d.view || 'students';
      const empty = !(st.candidates || []).length;
      return (
        <>
          <Head title={L.name || `${LVNAME[lv]} exams`} sub={d.body_meta?.full || sc.exam_name}
            right={<ActionMenu items={[
              { heading: 'Enter results' },
              sub('create') && { icon: 'create', label: 'Enter or edit results', onPress: () => open(withQuery(`${root(lv)}/${body}/add`, { year })) },
              sub('create') && { icon: 'flash', label: 'Quick entry (type names and grades)', onPress: () => open(withQuery(`${root(lv)}/${body}/quick`, { year })) },
              sub('create') && { icon: 'cloud-upload', label: 'Import a spreadsheet', onPress: () => open(withQuery(`${root(lv)}/${body}/import`, { year })) },
              { heading: 'Reports' },
              { icon: 'grid', label: 'Broadsheet', onPress: () => open(withQuery(`${root(lv)}/${body}/broadsheet`, { year })) },
              { icon: 'analytics', label: 'Analytics', onPress: () => open(withQuery(`${root(lv)}/analytics`, { body, year })) },
              { icon: 'git-compare', label: `Compare ${L.bodies?.state?.name || 'state'} and ${L.bodies?.federal?.name || 'federal'}`, onPress: () => open(withQuery(`${root(lv)}/compare`, { year })) },
              sub('export') && !empty && { icon: 'download', label: 'Export (PDF, Word, image, Excel)', onPress: () => setExp(true) },
              { heading: 'Manage' },
              sub('delete') && !empty && { icon: 'trash', label: picking ? 'Stop selecting' : 'Select candidates to delete', danger: true, onPress: () => { setPicking(!picking); setPicked({}); } },
              sub('settings') && { icon: 'settings', label: 'Grading and subjects', onPress: () => open(withQuery(`${root(lv)}/settings`, { body })) },
              { icon: 'layers', label: 'All exam levels', onPress: () => open('/exam-levels/') },
            ]} />} />
          {banner}
          <BodySeg d={d} value={body} onChange={(v) => { setPicking(false); p.go({ body: v, year: '' }); }} />
          {(d.years || []).length ? <Select label="Exam year" value={year} options={yearOpts(d.years, d.year)} onChange={(v) => p.go({ year: v })} /> : null}
          {empty ? (
            <Blank icon="school" title={`No ${sc.exam_name || ''} results${year ? ` for ${year}` : ''} yet`} text={`Enter results for ${L.class_label || LVNAME[lv]} candidates, type them quickly, or import a spreadsheet.`}>
              {sub('create') ? <Button title="Enter results" icon="create" onPress={() => open(withQuery(`${root(lv)}/${body}/add`, { year }))} style={{ marginTop: 10 }} /> : null}
              {sub('create') ? <Button title="Import a spreadsheet" kind="soft" icon="cloud-upload" onPress={() => open(withQuery(`${root(lv)}/${body}/import`, { year }))} style={{ marginTop: 8 }} /> : null}
            </Blank>
          ) : (
            <>
              <Tiles hero items={[
                { label: 'Candidates', value: k.candidates ?? 0 },
                { label: `${sc.benchmark_credits || 5}+ credits`, value: n1(k.benchmark_rate), unit: '%', tone: (k.benchmark_rate ?? 0) >= 50 ? 'good' : 'bad' },
                { label: 'Credit in core', value: n1(k.core_credit_rate), unit: '%' },
                { label: 'Avg credits', value: n1(k.avg_credits) },
                { label: 'Average', value: n1(k.avg_pct), unit: '%' },
                sc.cutoff ? { label: `Above cut-off (${sc.cutoff})`, value: n1(k.cutoff_rate), unit: '%' } : null,
              ]} />
              <Panel icon="bar-chart" title="Grades" sub={`${k.entries ?? 0} subject entries`}>
                <KindBar counts={st.kind_counts} />
              </Panel>
              <Seg value={view} onChange={(v) => p.go({ view: v })} options={[{ value: 'students', label: 'Students' }, { value: 'subjects', label: 'Subjects' }, { value: 'top', label: 'Top by grade' }]} />
              {view === 'students' ? (
                <>
                  <Search value={q} onChange={setQ} placeholder="Name, student ID or exam number" />
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                    <Pressable onPress={() => setFilters(true)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, paddingRight: 12 }}>
                      <Icon name="options" size={18} color={C.brand} />
                      <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 5 }}>Filters{nf ? ` (${nf})` : ''}</Text>
                    </Pressable>
                    {nf ? <Pressable onPress={() => p.go({ subject: '', grade: '', min_d: '', min_c: '' })}><Text style={{ color: C.muted }}>Clear</Text></Pressable> : null}
                    <View style={{ flex: 1 }} />
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{cands.length} of {(st.candidates || []).length}</Text>
                  </View>
                  <Select label="Sort by" value={d.sort} options={(d.sorts || []).map((x: any) => ({ value: x[0], label: x[1] }))} onChange={(v) => p.go({ sort: v })} />
                  {picking ? <Banner tone="warn" text="Tick candidates, then tap Delete at the bottom." /> : null}
                  {cands.map((c: any) => (
                    <Pressable key={c.id} onPress={() => picking ? setPicked({ ...picked, [c.id]: !picked[c.id] }) : open(withQuery(`${root(lv)}/${body}/student/${c.id}`, { year }), c.name)}
                      style={[s.card, { paddingVertical: 12 }, picked[c.id] && { borderWidth: 2, borderColor: C.bad }]}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        {picking ? <Icon name={picked[c.id] ? 'checkbox' : 'square-outline'} size={22} color={tfg(picked[c.id] ? C.bad : C.faint)} style={{ marginRight: 8 }} /> : (
                          <View style={{ width: 34, height: 34, borderRadius: 17, backgroundColor: C.bg, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                            <Text style={{ fontWeight: '800', color: C.ink, fontSize: 13 }}>{c.position ?? '–'}</Text>
                          </View>
                        )}
                        <View style={{ flex: 1 }}>
                          <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{c.name}</Text>
                          <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{[c.student_code, c.exam_number, c.arm].filter(Boolean).join(' · ')}</Text>
                        </View>
                        <View style={{ alignItems: 'flex-end' }}>
                          <Text style={{ fontFamily: F.bold, color: C.ink }}>{n1(c.avg_pct)}%</Text>
                          <Text style={{ color: tfg(c.meets_benchmark ? C.good : C.muted), fontSize: 12 }}>{c.credits} credit{c.credits === 1 ? '' : 's'}</Text>
                        </View>
                      </View>
                      <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8 }}>
                        {(c.results || []).map((r: any, i: number) => <GChip key={i} g={r.grade} label={abbr(r.subject)} bands={bands} />)}
                      </View>
                      {c.placement || c.admitted != null ? <Text style={{ color: C.slate, fontSize: 12.5 }}>{[c.placement, c.admitted === true ? 'Admitted' : c.admitted === false ? 'Not admitted' : ''].filter(Boolean).join(' · ')}</Text> : null}
                    </Pressable>
                  ))}
                  {!cands.length ? <Blank icon="search" title="No candidates match" text="Change the search or clear the filters." /> : null}
                  {picking ? (
                    <SaveBar text={`${Object.values(picked).filter(Boolean).length} selected`} sub={`${sc.exam_name} ${year}`}>
                      <Button title="Delete" kind="danger" icon="trash" onPress={delPicked} style={{ minHeight: 46 }} />
                    </SaveBar>
                  ) : null}
                </>
              ) : view === 'subjects' ? (
                <>
                  <Select label="Sort subjects by" value={d.ssort} options={(d.subject_sorts || []).map((x: any) => ({ value: x[0], label: x[1] }))} onChange={(v) => p.go({ ssort: v })} />
                  {(d.subjects_sorted || []).map((r: any) => (
                    <Pressable key={r.subject} onPress={() => open(withQuery(`${root(lv)}/subject/${body}/${encodeURIComponent(r.subject)}`, { year }), r.subject)} style={[s.card, { paddingVertical: 12 }]}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <View style={{ flex: 1 }}>
                          <Text style={{ fontWeight: '700', color: C.ink }}>{r.subject}{r.core ? <Text style={{ color: C.brand, fontSize: 12 }}>  · core</Text> : null}</Text>
                          <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.entries} entries · mean {n1(r.mean_pct)}% · pass {n1(r.pass_rate)}%</Text>
                        </View>
                        <View style={{ alignItems: 'flex-end' }}>
                          <Text style={{ fontFamily: F.bold, color: C.ink }}>{n1(r.credit_rate)}%</Text>
                          <Text style={{ color: C.muted, fontSize: 11.5 }}>credit</Text>
                        </View>
                      </View>
                      <View style={{ marginTop: 8 }}><StackBar legend={false} parts={bands.map((b) => ({ label: b.grade, value: r.grades?.[b.grade] || 0, color: tfg(KIND_COL[b.kind] || C.faint) }))} /></View>
                      <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
                        {bands.filter((b) => r.grades?.[b.grade]).map((b) => <Text key={b.grade} style={{ color: tfg(KIND_COL[b.kind]), fontSize: 12, marginRight: 10, fontWeight: '700' }}>{b.grade} {r.grades[b.grade]}</Text>)}
                      </View>
                    </Pressable>
                  ))}
                </>
              ) : (
                bands.map((b) => {
                  const list = d.top_grades?.[b.grade] || [];
                  return list.length ? (
                    <Panel key={b.grade} title={`Most ${b.grade}s`} sub={b.label}>
                      {list.slice(0, 10).map((c: any, i: number) => (
                        <Pressable key={c.id} onPress={() => open(withQuery(`${root(lv)}/${body}/student/${c.id}`, { year }), c.name)} style={{ flexDirection: 'row', paddingVertical: 7, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                          <Text style={{ width: 24, color: C.muted }}>{i + 1}</Text>
                          <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{c.name}</Text>
                          <Text style={{ color: tfg(KIND_COL[b.kind]), fontWeight: '800' }}>{c.grades?.[b.grade] || 0} × {b.grade}</Text>
                        </Pressable>
                      ))}
                    </Panel>
                  ) : null;
                })
              )}
            </>
          )}
          <Sheet open={filters} title="Filter candidates" onClose={() => setFilters(false)}>
            <Select label="Subject" value={d.f_subject || ''} blank="Any subject" options={(d.subject_names || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ subject: v })} />
            <Select label={d.f_subject ? `Grade in ${d.f_subject}` : 'Has a grade'} value={d.f_grade || ''} blank="Any grade" options={bands.map((b) => ({ value: b.grade, label: `${b.grade} · ${b.label}` }))} onChange={(v) => p.go({ grade: v })} />
            <Select label="At least … distinctions" value={d.min_d || ''} blank="Any" options={NUMS} onChange={(v) => p.go({ min_d: v })} />
            <Select label="At least … credits" value={d.min_c || ''} blank="Any" options={NUMS} onChange={(v) => p.go({ min_c: v })} />
            <Button title="Done" onPress={() => setFilters(false)} style={{ marginTop: 8 }} />
          </Sheet>
          <ExportSheet open={exp} onClose={() => setExp(false)} lv={lv} body={body} year={year} cols={d.export_cols} />
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Entry: by student or by subject                                     */
/* ------------------------------------------------------------------ */
type Res = { name: string; score: string; grade: string };
type Cand = { exam_number: string; total_score: string; placement: string; admitted: string; remarks: string };
const clean = (rows: any[]): Res[] => (rows || []).filter((r: any) => r.name).map((r: any) => ({ name: r.name, score: r.score == null ? '' : String(r.score), grade: r.grade || '' }));

function ScoreBox({ value, onChange, label, width = 64 }: { value: string; onChange: (v: string) => void; label: string; width?: number }) {
  return (
    <TextInput value={value} onChangeText={onChange} keyboardType="decimal-pad" placeholder="Score" placeholderTextColor={C.faint} accessibilityLabel={label}
      style={{ width, borderWidth: 1, borderColor: C.line, borderRadius: 10, paddingHorizontal: 8, paddingVertical: 8, color: C.ink, textAlign: 'center', backgroundColor: tbg('#fff') }} />
  );
}

function GradePick({ value, onChange, bands }: { value: string; onChange: (g: string) => void; bands: Band[] }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
      {bands.map((b) => {
        const on = value === b.grade;
        return (
          <Pressable key={b.grade} onPress={() => onChange(on ? '' : b.grade)} accessibilityLabel={`Grade ${b.grade}`}
            style={{ minWidth: 34, paddingHorizontal: 8, paddingVertical: 7, borderRadius: 9, marginRight: 5, marginTop: 4, alignItems: 'center', backgroundColor: tbg(on ? (KIND_COL[b.kind] || C.brand) : (KIND_BG[b.kind] || C.bg)) }}>
            <Text style={{ fontWeight: '800', fontSize: 13, color: tfg(on ? '#fff' : (KIND_COL[b.kind] || C.ink)) }}>{b.grade}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export function SchoolExamEntryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/jss3-exams/state/add');
  const lv = lvOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [res, setRes] = useState<Record<number, Res[]>>({});
  const [cand, setCand] = useState<Record<number, Cand>>({});
  const [dirty, setDirty] = useState<Record<number, boolean>>({});
  const [mode, setMode] = useState<'student' | 'subject'>('student');
  const [subj, setSubj] = useState('');
  const [q, setQ] = useState('');
  const [show, setShow] = useState<'all' | 'todo' | 'done'>('all');
  const [edit, setEdit] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [extra, setExtra] = useState('');
  useEffect(() => {
    if (!d?.students) return;
    setRes(Object.fromEntries(d.students.map((x: any) => [x.id, clean(x.subjects)])));
    setCand(Object.fromEntries(d.students.map((x: any) => [x.id, { exam_number: '', total_score: '', placement: '', admitted: '', remarks: '', ...Object.fromEntries(Object.entries(x.cand || {}).map(([k, v]) => [k, v == null ? '' : String(v)])) }])));
    setDirty({});
    const pre = d.preselect || route.params?.student_id;
    if (pre && d.students.some((x: any) => x.id === +pre)) setEdit(+pre);
  }, [d]); // eslint-disable-line
  const bands = useMemo(() => bandsOf({ bands: d?.bands }), [d]);
  const max = d?.max_subject || 100;
  const subjects: string[] = useMemo(() => {
    const all = new Set<string>(d?.subjects || []);
    Object.values(res).forEach((rows) => rows.forEach((r) => r.name && all.add(r.name)));
    return [...all];
  }, [d, res]);
  useEffect(() => { if (!subj && subjects.length) setSubj(subjects[0]); }, [subjects]); // eslint-disable-line
  const touch = (sid: number) => setDirty((x) => ({ ...x, [sid]: true }));
  const setRow = (sid: number, i: number, patch: Partial<Res>) => {
    setRes((all) => {
      const rows = [...(all[sid] || [])];
      const r = { ...rows[i], ...patch };
      if (patch.score !== undefined) r.grade = patch.score.trim() ? gradeFor(bands, patch.score, max) : r.grade;
      rows[i] = r;
      return { ...all, [sid]: rows };
    });
    touch(sid);
  };
  const setBySubject = (sid: number, name: string, patch: Partial<Res>) => {
    const rows = res[sid] || [];
    const i = rows.findIndex((r) => r.name === name);
    if (i >= 0) return setRow(sid, i, patch);
    setRes((all) => ({ ...all, [sid]: [...(all[sid] || []), { name, score: '', grade: '', ...patch, ...(patch.score !== undefined && patch.score.trim() ? { grade: gradeFor(bands, patch.score, max) } : {}) }] }));
    touch(sid);
  };
  const save = async (only?: number) => {
    const ids = (only != null ? [only] : Object.keys(dirty).filter((k) => dirty[+k]).map(Number));
    if (!ids.length) return notify('error', 'Nothing has changed yet.');
    for (const sid of ids) {
      const rows = (res[sid] || []).filter((r) => r.score.trim() || r.grade);
      const names = rows.map((r) => r.name.trim());
      const who = d.students.find((x: any) => x.id === sid)?.name;
      if (names.some((n) => !n)) return notify('error', `${who}: every score needs a subject.`);
      if (new Set(names).size !== names.length) return notify('error', `${who}: a subject is listed twice.`);
      const bad = rows.find((r) => r.score.trim() && !(parseFloat(r.score) >= 0 && parseFloat(r.score) <= max));
      if (bad) return notify('error', `${who}: ${bad.name} score must be between 0 and ${max}.`);
    }
    const f: Record<string, any> = { bulk: 1, exam_year: d.year, sids: ids };
    ids.forEach((sid) => {
      const rows = (res[sid] || []).filter((r) => r.name || r.score || r.grade);
      f[`subj_${sid}`] = rows.map((r) => r.name);
      f[`score_${sid}`] = rows.map((r) => r.score);
      f[`grade_${sid}`] = rows.map((r) => r.grade);
      const c = cand[sid] || ({} as Cand);
      f[`cand_${sid}`] = 1;
      (['exam_number', 'total_score', 'placement', 'admitted', 'remarks'] as const).forEach((k) => { f[`${k}_${sid}`] = c[k] || ''; });
    });
    setBusy(true);
    const r = await act(d.save_url, f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    const failed = new Set<string>(r.problems || []);
    setDirty((x) => Object.fromEntries(Object.entries(x).filter(([k]) => failed.has(d.students.find((s2: any) => s2.id === +k)?.name))));
    notify(failed.size ? 'warn' : 'success', r.message || 'Saved.');
    if (only != null && !failed.size) setEdit(null);
  };
  return (
    <PageView p={p}>{() => {
      const ql = q.trim().toLowerCase();
      const has = (x: any) => (res[x.id] || []).some((r) => r.score || r.grade) || x.entered;
      const list = (d.students || []).filter((x: any) => (!ql || `${x.name} ${x.student_id}`.toLowerCase().includes(ql))
        && (show === 'all' || (show === 'done' ? has(x) : !has(x))));
      const nDirty = Object.values(dirty).filter(Boolean).length;
      const st = edit != null ? d.students.find((x: any) => x.id === edit) : null;
      const rows = edit != null ? (res[edit] || []) : [];
      const c = edit != null ? (cand[edit] || ({} as Cand)) : ({} as Cand);
      const setC = (k: keyof Cand, v: string) => { setCand({ ...cand, [edit!]: { ...c, [k]: v } }); touch(edit!); };
      return (
        <>
          <Head title={`${d.board} results`} sub={`${d.class_label} candidates · scores out of ${max}`} />
          {banner}
          <Select label="Exam year" value={d.year} options={(d.sessions || []).map((x: any) => ({ value: x.year, label: x.label }))}
            onChange={(v) => { if (nDirty) return notify('error', 'Save or lose your changes before changing the year.'); p.go({ year: v }); }} />
          {!(d.students || []).length ? <Blank icon="people" title={`No ${d.class_label} candidates`} text={`Add students to ${d.class_label} first, or use quick entry / import, which can add them for you.`} /> : (
            <>
              <Seg value={mode} onChange={setMode} options={[{ value: 'student', label: 'By student' }, { value: 'subject', label: 'By subject' }]} />
              <Search value={q} onChange={setQ} placeholder="Find a candidate" />
              {mode === 'student' ? (
                <>
                  <Seg value={show} onChange={setShow} options={[{ value: 'all', label: 'All', count: d.students.length }, { value: 'todo', label: 'Not entered' }, { value: 'done', label: 'Entered' }]} />
                  {list.map((x: any) => {
                    const got = (res[x.id] || []).filter((r) => r.score || r.grade);
                    return (
                      <Pressable key={x.id} onPress={() => setEdit(x.id)} style={[s.card, { paddingVertical: 12 }]}>
                        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <View style={{ flex: 1 }}>
                            <Text style={{ fontWeight: '700', color: C.ink }}>{x.name}</Text>
                            <Text style={{ color: C.muted, fontSize: 12.5 }}>{[x.student_id, x.stream, cand[x.id]?.exam_number].filter(Boolean).join(' · ') || ' '}</Text>
                          </View>
                          {dirty[x.id] ? <Badge text="Unsaved" tint="amber" /> : got.length ? <Badge text={`${got.length} subjects`} tint="green" /> : <Badge text="Not entered" />}
                        </View>
                        {got.length ? <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8 }}>{got.map((r, i) => <GChip key={i} g={r.grade} label={abbr(r.name)} bands={bands} />)}</View> : null}
                      </Pressable>
                    );
                  })}
                </>
              ) : (
                <>
                  <Select label="Subject" value={subj} options={subjects.map((x) => ({ value: x, label: x }))} onChange={setSubj} />
                  <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>Type a score (the grade fills itself) or tap a grade.</Text>
                  {list.map((x: any) => {
                    const r = (res[x.id] || []).find((y) => y.name === subj) || { name: subj, score: '', grade: '' };
                    return (
                      <View key={x.id} style={[s.card, { paddingVertical: 10 }]}>
                        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <Text style={{ flex: 1, fontWeight: '700', color: C.ink }} numberOfLines={1}>{x.name}</Text>
                          <ScoreBox value={r.score} label={`${x.name} ${subj} score`} onChange={(v) => setBySubject(x.id, subj, { score: v })} />
                        </View>
                        <GradePick value={r.grade} bands={bands} onChange={(g) => setBySubject(x.id, subj, { grade: g, ...(g ? {} : { score: '' }) })} />
                      </View>
                    );
                  })}
                </>
              )}
              {nDirty ? (
                <SaveBar text={`${nDirty} candidate${nDirty === 1 ? '' : 's'} changed`} sub={`${d.board} ${d.year}`}>
                  <Button title="Save all" icon="save" busy={busy} onPress={() => save()} style={{ minHeight: 46 }} />
                </SaveBar>
              ) : null}
            </>
          )}
          <Sheet open={!!st} title={st?.name || ''} onClose={() => setEdit(null)}>
            {st ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>{[st.student_id, st.stream, st.gender].filter(Boolean).join(' · ')}</Text>
                <Field label="Exam number" value={c.exam_number} onChangeText={(v) => setC('exam_number', v)} autoCapitalize="characters" />
                {rows.map((r, i) => (
                  <View key={i} style={{ borderTopWidth: 1, borderTopColor: C.line, paddingVertical: 8 }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ flex: 1, marginRight: 8 }}>
                        <Select label="Subject" value={r.name} options={subjects.filter((x) => x === r.name || !rows.some((y) => y.name === x)).map((x) => ({ value: x, label: x }))} onChange={(v) => setRow(edit!, i, { name: String(v) })} />
                      </View>
                      <ScoreBox value={r.score} label={`${r.name} score`} onChange={(v) => setRow(edit!, i, { score: v })} />
                      <Pressable accessibilityLabel={`Remove ${r.name}`} onPress={() => { setRes({ ...res, [edit!]: rows.filter((_, j) => j !== i) }); touch(edit!); }} style={{ padding: 8 }}>
                        <Icon name="close-circle" size={22} color={C.faint} />
                      </Pressable>
                    </View>
                    <GradePick value={r.grade} bands={bands} onChange={(g) => setRow(edit!, i, { grade: g })} />
                  </View>
                ))}
                <Select label="Add a subject" value="" placeholder="Choose a subject…" options={subjects.filter((x) => !rows.some((y) => y.name === x)).map((x) => ({ value: x, label: x }))}
                  onChange={(v) => { setRes({ ...res, [edit!]: [...rows, { name: String(v), score: '', grade: '' }] }); touch(edit!); }} />
                <View style={{ flexDirection: 'row', alignItems: 'flex-end' }}>
                  <View style={{ flex: 1 }}><Field label="Or type another subject" value={extra} onChangeText={setExtra} /></View>
                  <Button title="Add" kind="soft" onPress={() => { const n = extra.trim(); if (!n || rows.some((y) => y.name.toLowerCase() === n.toLowerCase())) return; setRes({ ...res, [edit!]: [...rows, { name: n, score: '', grade: '' }] }); setExtra(''); touch(edit!); }} style={{ marginLeft: 8, marginBottom: 12 }} />
                </View>
                <Field label="Total score (if the board gives one)" value={c.total_score} onChangeText={(v) => setC('total_score', v)} keyboardType="decimal-pad" />
                <Field label={d.outcome_label || 'Placement'} value={c.placement} onChangeText={(v) => setC('placement', v)} />
                <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 4 }}>Admitted</Text>
                <Seg value={c.admitted || ''} onChange={(v) => setC('admitted', v)} options={[{ value: '', label: 'Not known' }, { value: 'yes', label: 'Yes' }, { value: 'no', label: 'No' }]} />
                <Field label="Remarks" value={c.remarks} onChangeText={(v) => setC('remarks', v)} />
                <Button title="Save this candidate" icon="save" busy={busy} onPress={() => save(edit!)} style={{ marginTop: 6 }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Quick entry and spreadsheet import (same review flow)               */
/* ------------------------------------------------------------------ */
export function SchoolExamPasteScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/jss3-exams/state/quick');
  const lv = lvOf(p.url);
  const isImport = /\/import\/?(\?|$)/.test(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [text, setText] = useState('');
  const [pv, setPv] = useState<any>(null);
  const [ok, setOk] = useState(false);
  const [arm, setArm] = useState<any>('');
  const [genders, setGenders] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  const base = p.url.split('?')[0];
  const year = pv?.year || d?.year;
  const sc = d?.scheme || {};
  const bands = bandsOf(sc);
  const check = async () => {
    if (!text.trim()) return notify('error', isImport ? 'Paste the spreadsheet rows first.' : 'Type or paste the results first.');
    setBusy(true);
    const r = await act(withQuery(base, { year }), { data: text, year });
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Could not read that.');
    setPv(r); setOk(false);
  };
  const roster = pv?.roster || {};
  const pending = [...(roster.creates || []), ...(roster.moves || [])];
  const save = async () => {
    if (pending.length && !ok) return notify('error', 'Tick "I approve" to add or move the listed students first.');
    const f: Record<string, any> = { data: text, year, action: 'confirm' };
    if (pending.length) {
      f.approve_roster = 1; f.inc = pending.map((r: any) => r.line);
      if (arm) f.arm_id = arm;
      Object.entries(genders).forEach(([k, v]) => { f[`g_${k}`] = v; });
    }
    setBusy(true);
    const r = await act(withQuery(base, { year }), f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    if (r.preview) { setPv(r); return notify('error', (r.notes || []).join(' ') || 'Not saved — check the list.'); }
    navigation.replace('SchoolExams', { url: r.redirect || withQuery(`${root(lv)}/`, { body: bodyOf(p.url), year }) });
  };
  const header = ['Student ID', 'Name', 'Exam number', ...(sc.subjects || []).slice(0, 9)].join(',');
  return (
    <PageView p={p}>{() => {
      const prev = pv?.preview || {};
      const rows = prev.rows || [];
      const arms = roster.target?.arms || [];
      const label = d.L?.class_label || LVNAME[lv];
      return (
        <>
          <Head title={`${sc.exam_name || LVNAME[lv]} ${isImport ? 'import' : 'quick entry'}`} sub={isImport ? 'Paste rows copied from Excel or Google Sheets' : `${d.roster_count ?? 0} ${label} candidates on the register`} />
          {banner}
          <Select label="Exam year" value={year} options={yearOpts(Array.from(new Set([new Date().getFullYear() + 1, new Date().getFullYear(), ...(d.years || []), d.year].filter(Boolean))).sort((a: any, b: any) => b - a))}
            onChange={(v) => { p.go({ year: v }); setPv(null); }} />
          {isImport ? (
            <>
              <Banner tone="info" text="The first row names the columns: Student ID or Name, then one column per subject. Cells can hold a score or a grade. Exam number, total score, placement, admitted and remarks columns are read too." />
              <Button title="Copy a header row" kind="soft" icon="copy" onPress={async () => { await Clipboard.setStringAsync(header); notify('success', 'Header row copied — paste it into your sheet.'); }} />
            </>
          ) : <Banner tone="info" text={`One candidate per line: name, then subject and grade (or score) pairs. For example “Okoro Amaka, Eng A, Maths 72, Basic Sci B”.`} />}
          <View style={s.card}>
            <TextInput value={text} onChangeText={(v) => { setText(v); setPv(null); }} multiline placeholder={isImport ? `${header}\nJ3001,Okoro Amaka,,A,72,B` : 'Okoro Amaka, Eng A, Maths B, Basic Sci 68\nBello Fatima, English A, Mathematics C'}
              placeholderTextColor={C.faint} accessibilityLabel="Results to read" textAlignVertical="top" autoCapitalize="none" autoCorrect={false}
              style={[s.inputWrap, { minHeight: 170, color: C.ink, fontSize: 14, paddingTop: 10 }]} />
          </View>
          {!pv ? <Button title="Check" icon="eye" busy={busy} onPress={check} /> : (
            <>
              {(prev.errors || []).map((e: string, i: number) => <Banner key={i} tone="warn" text={e} />)}
              <Tiles hero items={[{ label: 'Ready to save', value: prev.n_ready ?? 0, tone: 'good' }, { label: 'Lines', value: rows.length }]} />
              {rows.map((r: any) => {
                const stu = r.student;
                const bad = (r.errors || []).length && !r.placement;
                return (
                  <View key={r.line} style={[s.card, { paddingVertical: 10 }]}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{stu?.full_name || stu?.name || r.name || `Line ${r.line}`}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{stu ? (stu.student_id || r.code || '') : r.placement === 'create' ? 'New student — will be added' : r.placement === 'move' ? `Will move into ${label}` : 'Not matched'}</Text>
                      </View>
                      <Badge text={r.blocked || bad ? 'Skip' : r.placement === 'create' ? 'New' : r.placement === 'move' ? 'Move' : 'Ready'} tint={r.blocked || bad ? 'rose' : r.placement ? 'amber' : 'green'} />
                    </View>
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6 }}>
                      {(r.items || r.subjects || []).map((it: any, i: number) => {
                        const g = it[2] || gradeFor(bands, it[1], sc.max_score || 100);
                        return <GChip key={i} g={g} label={abbr(String(it[0]))} score={it[1]} bands={bands} />;
                      })}
                    </View>
                    {(r.errors || []).filter(() => !r.placement).map((e: string, i: number) => <Text key={i} style={{ color: C.bad, fontSize: 12.5, marginTop: 3 }}>{e}</Text>)}
                  </View>
                );
              })}
              {roster.error && pending.length ? <Banner tone="warn" text={roster.error} /> : null}
              {pending.length && !roster.error ? (
                <Panel icon="people" title="Students to add or move" sub={`${roster.label || label} · ${year}`}>
                  {(roster.creates || []).map((r: any) => (
                    <View key={r.line} style={{ paddingVertical: 6 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>Add {(r.new_name || []).filter(Boolean).join(' ') || r.name}</Text>
                      <Seg value={genders[r.line] || ''} onChange={(v) => setGenders({ ...genders, [r.line]: v })} options={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} />
                    </View>
                  ))}
                  {(roster.moves || []).map((r: any) => <Text key={r.line} style={{ color: C.ink, paddingVertical: 6 }}>Move {r.student?.full_name || r.student?.name || r.name}{r.from_class ? ` from ${r.from_class}` : ''} into {roster.label || label}</Text>)}
                  {arms.length ? <Select label="Arm" value={arm} blank="First arm" options={arms.map((a: any) => ({ value: a.id, label: a.name }))} onChange={setArm} /> : null}
                  <Check label="I approve" sub="Add / move these students so their results can be saved" value={ok} onChange={setOk} />
                </Panel>
              ) : null}
              <Button title="Edit the text" kind="ghost" icon="create" onPress={() => setPv(null)} />
              {prev.n_ready ? (
                <SaveBar text={`${prev.n_ready} candidate${prev.n_ready === 1 ? '' : 's'} to save`} sub={`${sc.exam_name} ${year} · lines marked Skip are left out`}>
                  <Button title={isImport ? 'Import' : 'Save'} icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
                </SaveBar>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Analytics                                                            */
/* ------------------------------------------------------------------ */
function TrendPanel({ trend, title = 'Year on year' }: { trend: any[]; title?: string }) {
  const [m, setM] = useState('benchmark_rate');
  if ((trend || []).length < 2) return null;
  const M = [['benchmark_rate', 'Benchmark %'], ['core_credit_rate', 'Core credit %'], ['avg_pct', 'Average %'], ['subject_credit_rate', 'Credit rate'], ['candidates', 'Candidates']];
  return (
    <Panel icon="trending-up" title={title}>
      <Seg value={m} onChange={setM} options={M.map(([v, l]) => ({ value: v, label: l }))} />
      <LineChart labels={trend.map((t) => String(t.year))} series={[{ values: trend.map((t) => t[m]) }]} suffix={m === 'candidates' ? '' : '%'} />
    </Panel>
  );
}

function GroupTable({ rows }: { rows: any[] }) {
  return (
    <Table first={110} head={['Group', 'Cands', 'Bench %', 'Core %', 'Avg %', 'Credits']}
      rows={(rows || []).map((g: any) => ({ key: g.group, cells: [g.group, g.candidates, n1(g.benchmark_rate), n1(g.core_credit_rate), n1(g.avg_pct), n1(g.avg_credits)] }))} />
  );
}

export function SchoolExamAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/jss3-exams/analytics');
  const lv = lvOf(p.url);
  const d = p.data;
  const open = (u: string, t?: string) => openUrl(navigation, u, t);
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {};
      const k = st.kpis || {};
      const sc = st.scheme || d.scheme || {};
      const bands = bandsOf(sc);
      const body = d.body || 'state';
      const ive = d.ive;
      return (
        <>
          <Head title={`${sc.exam_name || ''} analytics`} sub={d.year ? `${d.year}${st.prev_year ? ` · compared with ${st.prev_year}` : ''}` : ''} />
          <BodySeg d={d} value={body} onChange={(v) => p.go({ body: v, year: '' })} />
          {(d.years || []).length ? <Select label="Exam year" value={d.year} options={yearOpts(d.years, d.year)} onChange={(v) => p.go({ year: v })} /> : null}
          {!k.candidates ? <Blank icon="analytics" title="No results for this year yet" /> : (
            <>
              <Tiles hero items={[
                { label: 'Candidates', value: k.candidates },
                { label: `${sc.benchmark_credits}+ credits`, value: n1(k.benchmark_rate), unit: '%' },
                { label: 'Credit in core', value: n1(k.core_credit_rate), unit: '%' },
                { label: 'All passed', value: n1(k.all_pass_rate), unit: '%' },
                { label: 'Subject credit rate', value: n1(k.subject_credit_rate), unit: '%' },
                { label: 'Subject pass rate', value: n1(k.subject_pass_rate), unit: '%' },
                { label: 'Average', value: n1(k.avg_pct), unit: '%', sub: `median ${n1(k.median_pct)}%` },
                { label: 'Highest total', value: n1(k.highest_total), sub: `lowest ${n1(k.lowest_total)}` },
              ]} />
              <Panel icon="bar-chart" title="Grade distribution" sub={`${k.entries} subject entries`}>
                <GradeBars dist={st.grade_dist} bands={bands} />
                <KindBar counts={st.kind_counts} />
              </Panel>
              <Panel icon="stats-chart" title="Average score spread" sub="Candidates by average %">
                <Cols bars={(st.pct_hist || []).map((h: any) => ({ label: h.label.split('–')[0], value: h.count, tone: parseInt(h.label, 10) >= 50 ? 'good' : parseInt(h.label, 10) >= 40 ? 'mid' : 'bad' }))} />
              </Panel>
              <Panel icon="ribbon" title="Credits per candidate" sub={`Benchmark: ${sc.benchmark_credits} credits`}>
                <Cols bars={(st.credit_hist || []).map((h: any) => ({ label: String(h.credits), value: h.count, tone: h.credits >= sc.benchmark_credits ? 'good' : 'bad' }))} />
              </Panel>
              {(st.core || []).length ? (
                <Panel icon="star" title="Core subjects" sub="Credit rate">
                  <HBars rows={st.core} pctSign label={(r: any) => r.subject} value={(r: any) => r.credit_rate} sub={(r: any) => `mean ${n1(r.mean_pct)}% · ${r.entries} entries`}
                    onRow={(r: any) => open(withQuery(`${root(lv)}/subject/${body}/${encodeURIComponent(r.subject)}`, { year: d.year }), r.subject)} />
                </Panel>
              ) : null}
              <Panel icon="list" title="All subjects" sub="Credit rate · tap for detail">
                <HBars rows={[...(st.subjects || [])].sort((a: any, b: any) => b.credit_rate - a.credit_rate)} pctSign label={(r: any) => r.subject} value={(r: any) => r.credit_rate}
                  sub={(r: any) => `${r.entries} entries · pass ${n1(r.pass_rate)}%${r.credit_delta ? ` · ${r.credit_delta > 0 ? '+' : ''}${n1(r.credit_delta)} vs last year` : ''}`}
                  onRow={(r: any) => open(withQuery(`${root(lv)}/subject/${body}/${encodeURIComponent(r.subject)}`, { year: d.year }), r.subject)} />
              </Panel>
              <Panel icon="male-female" title="By gender"><GroupTable rows={st.by_gender} /></Panel>
              {(st.by_arm || []).length > 1 ? <Panel icon="people" title="By arm"><GroupTable rows={st.by_arm} /></Panel> : null}
              <TrendPanel trend={d.trend} />
              {(st.struggling || []).length ? (
                <Panel icon="warning" title="Below the benchmark" sub="Fewest credits first" tone="warn">
                  {st.struggling.map((c: any, i: number) => (
                    <Pressable key={c.id} onPress={() => open(withQuery(`${root(lv)}/${body}/student/${c.id}`, { year: d.year }), c.name)} style={{ flexDirection: 'row', paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                      <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{c.name}</Text>
                      <Text style={{ color: C.bad, fontWeight: '700' }}>{c.credits} credits · {n1(c.avg_pct)}%</Text>
                    </Pressable>
                  ))}
                </Panel>
              ) : null}
              {(st.placements || []).length ? (
                <Panel icon="git-branch" title={d.L?.outcome_label || 'Placements'}>
                  <HBars rows={st.placements} max="auto" label={(r: any) => r.placement || r.group || r[0]} value={(r: any) => r.count ?? r[1]} />
                </Panel>
              ) : null}
              {ive ? (
                <Panel icon="swap-horizontal" title="School results vs this exam" sub={`${ive.n} candidates · correlation ${n1(ive.corr)}`}>
                  <Tiles items={[{ label: 'School average', value: n1(ive.avg_internal), unit: '%' }, { label: 'Exam average', value: n1(ive.avg_external), unit: '%' }]} />
                  {[['Did worse than school results', ive.under, C.bad], ['Did better than school results', ive.over, C.good]].map(([t, list, col]: any) => (list || []).length ? (
                    <View key={t} style={{ marginTop: 8 }}>
                      <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 4 }}>{t}</Text>
                      {list.map((x: any) => (
                        <View key={x.id} style={{ flexDirection: 'row', paddingVertical: 5 }}>
                          <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{x.name}</Text>
                          <Text style={{ color: C.slate, fontSize: 12.5 }}>{n1(x.internal)}% → {n1(x.external)}%  </Text>
                          <Text style={{ color: tfg(col), fontWeight: '700' }}>{x.gap > 0 ? '+' : ''}{n1(x.gap)}</Text>
                        </View>
                      ))}
                    </View>
                  ) : null)}
                </Panel>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* State vs federal                                                     */
/* ------------------------------------------------------------------ */
export function SchoolExamCompareScreen({ route }: any) {
  const p = useSite(route.params?.url || '/jss3-exams/compare');
  const lv = lvOf(p.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const c = d.cmp || {};
      const a = c.state || {}, b = c.federal || {};
      const an = c.state_name || 'State', bn = c.federal_name || 'Federal';
      const row = (label: string, key: string, suffix = '%') => ({ label, a: a[key] ?? null, b: b[key] ?? null, suffix, goodUp: null });
      const ts = d.trend_state || [], tf = d.trend_federal || [];
      const ys = Array.from(new Set([...ts, ...tf].map((t: any) => t.year))).sort();
      const at = (list: any[], y: any) => list.find((t) => t.year === y)?.benchmark_rate ?? null;
      return (
        <>
          <Head title={`${an} vs ${bn}`} sub={`${LVNAME[lv]} · ${d.year || ''}`}
            right={<ActionMenu items={[
              { icon: 'document', label: 'Download PDF', onPress: () => download(withQuery(`${root(lv)}/compare/export`, { format: 'pdf', year: d.year }), 'Comparison') },
              { icon: 'image', label: 'Download image', onPress: () => download(withQuery(`${root(lv)}/compare/export`, { format: 'image', year: d.year }), 'Comparison') },
            ]} />} />
          {(d.years || []).length ? <Select label="Exam year" value={d.year} options={yearOpts(d.years, d.year)} onChange={(v) => p.go({ year: v })} /> : null}
          {!a.candidates && !b.candidates ? <Blank icon="git-compare" title="No results to compare for this year" /> : (
            <>
              <Tiles hero items={[{ label: 'Sat both', value: c.both ?? 0 }, { label: 'Correlation', value: c.corr == null ? '–' : n1(c.corr), sub: 'Same students, both exams' }]} />
              <Panel icon="git-compare" title="Headline numbers">
                <CompareRows a={an} b={bn} rows={[
                  { label: 'Candidates', a: a.candidates ?? null, b: b.candidates ?? null, goodUp: null },
                  row('Benchmark rate', 'benchmark_rate'), row('Credit in core', 'core_credit_rate'), row('All passed', 'all_pass_rate'),
                  row('Subject credit rate', 'subject_credit_rate'), row('Average', 'avg_pct'), row('Avg credits', 'avg_credits', ''),
                ]} />
              </Panel>
              {(c.subjects || []).length ? (
                <Panel icon="list" title="Subjects" sub="Credit rate in each exam">
                  <Table first={130} head={['Subject', an, bn, 'Gap']} rows={c.subjects.map((x: any) => ({ key: x.subject, cells: [x.subject, `${n1(x.state_credit)}%`, `${n1(x.federal_credit)}%`,
                    <Text key="g" style={{ textAlign: 'center', width: 74, fontWeight: '700', color: tfg(x.diff == null ? C.muted : x.diff >= 0 ? C.good : C.bad) }}>{x.diff == null ? '–' : `${x.diff > 0 ? '+' : ''}${n1(x.diff)}`}</Text>] }))} />
                </Panel>
              ) : null}
              {ys.length > 1 ? (
                <Panel icon="trending-up" title="Benchmark rate over the years">
                  <LineChart labels={ys.map(String)} suffix="%" series={[{ name: an, values: ys.map((y) => at(ts, y)), color: C.brand }, { name: bn, values: ys.map((y) => at(tf, y)), color: tfg('#f59e0b') }]} />
                </Panel>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* One subject                                                          */
/* ------------------------------------------------------------------ */
export function SchoolExamSubjectScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const lv = lvOf(p.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const x = d.d || {};
      const r = x.row || {};
      const bands = bandsOf(x.scheme || d.scheme);
      return (
        <>
          <Head title={d.subject} sub={`${(x.scheme || d.scheme)?.exam_name || ''} · ${d.year || ''}`} />
          {(d.years || []).length ? <Select label="Exam year" value={d.year} options={yearOpts(d.years, d.year)} onChange={(v) => p.go({ year: v })} /> : null}
          {!r.entries ? <Blank icon="book" title="No entries for this subject this year" /> : (
            <>
              <Tiles hero items={[{ label: 'Entries', value: r.entries }, { label: 'Credit rate', value: n1(r.credit_rate), unit: '%' }, { label: 'Pass rate', value: n1(r.pass_rate), unit: '%' },
                { label: 'Mean', value: n1(r.mean_pct), unit: '%' }, x.relative_gap != null ? { label: 'vs other subjects', value: `${x.relative_gap > 0 ? '+' : ''}${n1(x.relative_gap)}`, unit: ' pts', tone: x.relative_gap >= 0 ? 'good' : 'bad' } : null]} />
              <Panel icon="bar-chart" title="Grades"><GradeBars dist={r.grades} bands={bands} /></Panel>
              <Panel icon="male-female" title="By gender">
                <HBars rows={x.by_gender || []} pctSign label={(g: any) => g.group} value={(g: any) => g.credit_rate} sub={(g: any) => `${g.entries} entries · mean ${n1(g.mean_pct)}%`} />
              </Panel>
              {(x.by_arm || []).length > 1 ? <Panel icon="people" title="By arm"><HBars rows={x.by_arm} pctSign label={(g: any) => g.group} value={(g: any) => g.credit_rate} sub={(g: any) => `${g.entries} entries · mean ${n1(g.mean_pct)}%`} /></Panel> : null}
              {(x.trend || []).length > 1 ? (
                <Panel icon="trending-up" title="Credit rate by year">
                  <LineChart labels={x.trend.map((t: any) => String(t.year))} suffix="%" series={[{ name: 'Credit', values: x.trend.map((t: any) => t.credit_rate) }, { name: 'Pass', values: x.trend.map((t: any) => t.pass_rate), color: tfg('#f59e0b') }]} />
                </Panel>
              ) : null}
              {bands.map((b) => (x.by_grade?.[b.grade] || []).length ? (
                <Panel key={b.grade} title={`${b.grade} · ${b.label}`} sub={`${x.by_grade[b.grade].length} candidate${x.by_grade[b.grade].length === 1 ? '' : 's'}`}>
                  {x.by_grade[b.grade].map((e: any, i: number) => (
                    <Pressable key={e.id} onPress={() => openUrl(navigation, withQuery(`${root(lv)}/${d.body}/student/${e.student_id}`, { year: d.year }), e.student_name)} style={{ flexDirection: 'row', paddingVertical: 7, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                      <Text style={{ flex: 1, color: C.ink }}>{e.student_name}</Text>
                      <Text style={{ color: tfg(KIND_COL[b.kind]), fontWeight: '700' }}>{e.score == null ? b.grade : n1(e.score)}</Text>
                    </Pressable>
                  ))}
                </Panel>
              ) : null)}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* One student                                                          */
/* ------------------------------------------------------------------ */
export function SchoolExamStudentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const lv = lvOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const del = (body: string, year: any, name: string) => Alert.alert('Delete results?', `Delete ${name} ${year} results for ${d.student?.name}?`, [
    { text: 'Cancel', style: 'cancel' },
    { text: 'Delete', style: 'destructive', onPress: async () => {
      const r = await act(`${root(lv)}/${body}/student/${d.student.id}/${year}/delete`);
      if (!r.ok) return notify('error', r.error || 'Not deleted.');
      notify('success', r.message || 'Deleted.'); p.refresh();
    } },
  ]);
  return (
    <PageView p={p}>{() => {
      const sits = d.sittings || [];
      return (
        <>
          <Head title={d.student?.name} sub={[d.student?.student_id, d.arm, LVNAME[lv]].filter(Boolean).join(' · ')} />
          {banner}
          {!sits.length ? <Blank icon="document" title="No exam results yet">
            {canWrite(d, `${lv}_create`) ? <Button title="Enter results" icon="create" onPress={() => openUrl(navigation, withQuery(`${root(lv)}/${d.body}/add`, { student_id: d.student?.id }))} style={{ marginTop: 10 }} /> : null}
          </Blank> : sits.map((x: any) => {
            const sm = x.s || {};
            const bands = bandsOf(x.scheme);
            const year = sm.results?.[0]?.exam_year || x.year;
            return (
              <Panel key={`${x.body}-${year}`} icon="ribbon" title={`${x.name} ${year}`} sub={[sm.exam_number, sm.position ? `Position ${sm.position} of ${sm.cohort}` : ''].filter(Boolean).join(' · ')}
                right={<ActionMenu items={[
                  canWrite(d, `${lv}_create`) && { icon: 'create', label: 'Edit these results', onPress: () => openUrl(navigation, withQuery(`${root(lv)}/${x.body}/add`, { year, student_id: d.student.id })) },
                  canWrite(d, `${lv}_delete`) && { icon: 'trash', label: 'Delete this sitting', danger: true, onPress: () => del(x.body, year, x.name) },
                ]} />}>
                <Tiles hero items={[{ label: 'Credits', value: sm.credits ?? 0, tone: sm.meets_benchmark ? 'good' : 'bad' }, { label: 'Distinctions', value: sm.distinctions ?? 0 }, { label: 'Average', value: n1(sm.avg_pct), unit: '%' }]} />
                {(sm.results || []).map((r: any, i: number) => (
                  <View key={r.id || i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: 1, borderTopColor: C.line }}>
                    <Text style={{ flex: 1, color: C.ink }}>{r.subject}</Text>
                    {r.score != null ? <Text style={{ color: C.slate, marginRight: 10 }}>{n1(r.score)}</Text> : null}
                    <GChip g={r.grade} bands={bands} />
                  </View>
                ))}
                {[sm.placement, sm.admitted === true ? 'Admitted' : sm.admitted === false ? 'Not admitted' : '', sm.remarks].filter(Boolean).length
                  ? <Text style={{ color: C.slate, marginTop: 6 }}>{[sm.placement, sm.admitted === true ? 'Admitted' : sm.admitted === false ? 'Not admitted' : '', sm.remarks].filter(Boolean).join(' · ')}</Text> : null}
              </Panel>
            );
          })}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Broadsheet                                                           */
/* ------------------------------------------------------------------ */
export function SchoolExamBroadsheetScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const lv = lvOf(p.url);
  const d = p.data;
  const [order, setOrder] = useState<'position' | 'name'>('position');
  return (
    <PageView p={p}>{() => {
      const bs = d.bs || {};
      const subs: string[] = bs.subjects || Object.keys(bs.rows?.[0]?.cells || {});
      const bands = bandsOf(bs.scheme || d.scheme);
      const rows = [...(bs.rows || [])].sort((a: any, b: any) => order === 'name' ? String(a.student?.full_name).localeCompare(b.student?.full_name) : (a.position ?? 1e9) - (b.position ?? 1e9));
      const k = bs.kpis || {};
      return (
        <>
          <Head title={`${(bs.scheme || d.scheme)?.exam_name || ''} broadsheet`} sub={`${LVNAME[lv]} · ${d.year || ''}`} />
          {(d.years || []).length ? <Select label="Exam year" value={d.year} options={yearOpts(d.years, d.year)} onChange={(v) => p.go({ year: v })} /> : null}
          {!rows.length ? <Blank icon="grid" title="No results for this year yet" /> : (
            <>
              <Button title="Print or download" icon="print" onPress={() => navigation.navigate('BroadsheetPrint', { url: withQuery(p.url.split('?')[0], { year: d.year }) })} />
              <Tiles hero items={[{ label: 'Candidates', value: k.candidates }, { label: 'Benchmark', value: n1(k.benchmark_rate), unit: '%' }, { label: 'Average', value: n1(k.avg_pct), unit: '%' }]} />
              <Seg value={order} onChange={setOrder} options={[{ value: 'position', label: 'By position' }, { value: 'name', label: 'By name' }]} />
              <View style={s.card}>
                <Table first={150} col={70} head={['Candidate', ...subs.map(abbr), 'Credits', 'Avg', 'Pos']}
                  onRow={(i) => openUrl(navigation, withQuery(`${root(lv)}/${d.body}/student/${rows[i].student?.id}`, { year: d.year }), rows[i].student?.full_name)}
                  rows={rows.map((r: any) => ({ key: r.student?.id, cells: [r.student?.full_name,
                    ...subs.map((x) => <Text key={x} style={{ width: 70, textAlign: 'center', fontWeight: '700', color: tfg(KIND_COL[kindOf(bands, r.grades?.[x])] || C.muted) }}>{r.cells?.[x] || '–'}</Text>),
                    <Text key="c" style={{ width: 70, textAlign: 'center', color: tfg(r.meets_benchmark ? C.good : C.bad), fontWeight: '700' }}>{r.credits}</Text>, r.avg_grade, r.position ?? '–'] }))} />
              </View>
              {(bs.subject_summary || []).length ? (
                <Panel icon="list" title="Subject summary">
                  <Table first={130} head={['Subject', 'Entries', 'Credit %', 'Pass %', 'Mean %']}
                    rows={bs.subject_summary.map((x: any) => ({ key: x.subject, cells: [x.subject, x.entries, n1(x.credit_rate), n1(x.pass_rate), n1(x.mean_pct)] }))} />
                </Panel>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Settings                                                             */
/* ------------------------------------------------------------------ */
const KINDS = [{ value: 'distinction', label: 'Distinction' }, { value: 'credit', label: 'Credit' }, { value: 'pass', label: 'Pass' }, { value: 'fail', label: 'Fail' }];

export function SchoolExamSettingsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/jss3-exams/settings');
  const lv = lvOf(p.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    const sc = d?.scheme;
    if (!sc) return;
    setF({ exam_name: sc.exam_name || '', subjects: (sc.subjects || []).join('\n'), max_score: String(sc.max_score ?? 100), benchmark_credits: String(sc.benchmark_credits ?? ''),
      cutoff: sc.cutoff == null ? '' : String(sc.cutoff), ce_classes: d.ce_value || '', bands: bandsOf(sc).map((b) => ({ ...b, min: String(b.min) })) });
  }, [d]);
  const body = d?.body || 'state';
  const write = canWrite(d, `${lv}_settings`);
  const save = async () => {
    const fields: Record<string, any> = { body, exam_name: f.exam_name, subjects: f.subjects, max_score: f.max_score, benchmark_credits: f.benchmark_credits, cutoff: f.cutoff,
      band_grade: f.bands.map((b: any) => b.grade), band_label: f.bands.map((b: any) => b.label), band_min: f.bands.map((b: any) => b.min), band_kind: f.bands.map((b: any) => b.kind) };
    if (lv === 'basic6' && f.ce_classes) fields.ce_classes = f.ce_classes;
    setBusy(true);
    const r = await act(withQuery(`${root(lv)}/settings`, { body }), fields);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    notify('success', r.message || 'Saved.'); p.refresh();
  };
  const reset = () => Alert.alert('Reset to the defaults?', 'Subjects, grades and the benchmark go back to the standard settings.', [
    { text: 'Cancel', style: 'cancel' },
    { text: 'Reset', style: 'destructive', onPress: async () => { const r = await act(withQuery(`${root(lv)}/settings`, { body }), { body, action: 'reset' }); if (!r.ok) return notify('error', r.error || 'Not reset.'); notify('success', r.message || 'Reset.'); p.refresh(); } },
  ]);
  const setBand = (i: number, k: string, v: any) => setF({ ...f, bands: f.bands.map((b: any, j: number) => (j === i ? { ...b, [k]: v } : b)) });
  return (
    <PageView p={p}>{() => !f ? null : (
      <>
        <Head title={`${LVNAME[lv]} exam settings`} sub="Subjects, grades and what counts as a good result" />
        {banner}
        <BodySeg d={d} value={body} onChange={(v) => p.go({ body: v })} />
        {!write ? <Banner tone="info" text="You can view these settings but not change them." /> : null}
        <Panel icon="create" title="Exam">
          <Field label="Exam name" value={f.exam_name} onChangeText={(v) => setF({ ...f, exam_name: v })} editable={write} />
          <Field label="Highest score per subject" value={f.max_score} onChangeText={(v) => setF({ ...f, max_score: v })} keyboardType="decimal-pad" editable={write} />
          <Field label="Credits needed (benchmark)" value={f.benchmark_credits} onChangeText={(v) => setF({ ...f, benchmark_credits: v })} keyboardType="number-pad" editable={write} />
          <Field label="Admission cut-off total (optional)" value={f.cutoff} onChangeText={(v) => setF({ ...f, cutoff: v })} keyboardType="decimal-pad" editable={write} />
          {lv === 'basic6' && d.ce_choices ? (
            <Select label="Who sits Common Entrance" value={f.ce_classes} options={Object.entries(d.ce_choices).map(([v, l]: any) => ({ value: v, label: l }))} onChange={(v) => setF({ ...f, ce_classes: v })} />
          ) : null}
        </Panel>
        <Panel icon="book" title="Subjects" sub="One per line; core subjects first">
          <TextInput value={f.subjects} onChangeText={(v) => setF({ ...f, subjects: v })} multiline editable={write} accessibilityLabel="Subjects, one per line" textAlignVertical="top"
            style={[s.inputWrap, { minHeight: 200, color: C.ink, fontSize: 14, paddingTop: 10 }]} />
        </Panel>
        <Panel icon="ribbon" title="Grades" sub="Lowest % for each grade">
          {f.bands.map((b: any, i: number) => (
            <View key={i} style={{ borderTopWidth: i ? 1 : 0, borderTopColor: C.line, paddingVertical: 8 }}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <TextInput value={b.grade} onChangeText={(v) => setBand(i, 'grade', v.toUpperCase())} editable={write} accessibilityLabel="Grade" maxLength={3}
                  style={{ width: 52, borderWidth: 1, borderColor: C.line, borderRadius: 10, padding: 8, textAlign: 'center', fontWeight: '800', color: tfg(KIND_COL[b.kind] || C.ink) }} />
                <TextInput value={b.label} onChangeText={(v) => setBand(i, 'label', v)} editable={write} accessibilityLabel="Label" placeholder="Label"
                  style={{ flex: 1, borderWidth: 1, borderColor: C.line, borderRadius: 10, padding: 8, marginHorizontal: 6, color: C.ink }} />
                <TextInput value={b.min} onChangeText={(v) => setBand(i, 'min', v)} editable={write} keyboardType="decimal-pad" accessibilityLabel="Lowest %"
                  style={{ width: 60, borderWidth: 1, borderColor: C.line, borderRadius: 10, padding: 8, textAlign: 'center', color: C.ink }} />
                {write ? <Pressable accessibilityLabel={`Remove grade ${b.grade}`} onPress={() => setF({ ...f, bands: f.bands.filter((_: any, j: number) => j !== i) })} style={{ padding: 6 }}><Icon name="close-circle" size={20} color={C.faint} /></Pressable> : null}
              </View>
              <Seg value={b.kind} onChange={(v) => write && setBand(i, 'kind', v)} options={KINDS} />
            </View>
          ))}
          {write ? <Button title="Add a grade" kind="soft" icon="add" onPress={() => setF({ ...f, bands: [...f.bands, { grade: '', label: '', min: '0', kind: 'pass' }] })} /> : null}
        </Panel>
        {write ? <Button title="Reset to the defaults" kind="ghost" icon="refresh" onPress={reset} /> : null}
        {write ? (
          <SaveBar text="Grading settings" sub={d.body_meta?.name || body}>
            <Button title="Save" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
          </SaveBar>
        ) : null}
      </>
    )}</PageView>
  );
}
