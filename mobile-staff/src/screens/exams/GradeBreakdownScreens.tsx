import React, { useState } from 'react';
import { Alert, Platform, Pressable, ScrollView, TextInput, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import { act, canWrite, download, upload, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Button, C, Icon, s, Text } from '../../ui';
import { GRADE_COL, Panel } from '../results/charts';
import { Chip, PdfPreview } from '../PdfOptionsScreen';
import { cameraAllowed } from '../../camera';
import { tbg, tfg, tbd } from '../../theme';

/* Grade breakdown (the website's /results/subject-branch-breakdown): for
 * WAEC, JAMB, Mock WAEC or Mock JAMB, the share of candidates in each grade
 * (or JAMB score band) per subject and per branch, the branches ranked by
 * weighted grade points, and exports. A branch that only has a summary sheet
 * can import it (paste, spreadsheet or photo), check it, and save it; saved
 * imports can be edited or deleted. */

const BASE = '/results/subject-branch-breakdown';
type Exam = 'waec' | 'jamb' | 'mock_waec' | 'mock_jamb';
const EXAMS: { value: Exam; label: string }[] = [
  { value: 'waec', label: 'WAEC' }, { value: 'jamb', label: 'JAMB' }, { value: 'mock_waec', label: 'Mock WAEC' }, { value: 'mock_jamb', label: 'Mock JAMB' },
];
const PALETTE = Object.values(GRADE_COL);
const bandColor = (bands: string[], b: string) => GRADE_COL[b] || PALETTE[Math.min(bands.indexOf(b), PALETTE.length - 1)] || C.faint;
const toneOf = (v: number) => (v >= 70 ? C.good : v >= 50 ? '#d97706' : C.bad);
const isMock = (e: string) => e.startsWith('mock_');
const periodArgs = (d: any) => (isMock(d.exam)
  ? { mock: d.selected_mock ? `${d.selected_mock.session_id}_${d.selected_mock.exam_number}` : '' }
  : { year: d.selected_year || '' });

/** One row of coloured blocks: the share of each grade / band. */
function MixBar({ pct, bands, height = 10 }: { pct: Record<string, number>; bands: string[]; height?: number }) {
  return (
    <View style={{ flexDirection: 'row', height, borderRadius: 99, overflow: 'hidden', backgroundColor: tbg('#f1f5f9'), flex: 1 }}
      accessibilityLabel={bands.map((b) => `${b} ${pct[b] || 0}%`).join(', ')}>
      {bands.map((b) => (pct[b] ? <View key={b} style={{ flex: pct[b], backgroundColor: tbg(bandColor(bands, b)) }} /> : null))}
    </View>
  );
}

function Legend({ bands, pass }: { bands: string[]; pass: string }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginBottom: 12, paddingHorizontal: 2 }}>
      {bands.map((b) => (
        <View key={b} style={{ flexDirection: 'row', alignItems: 'center' }}>
          <View style={{ width: 10, height: 10, borderRadius: 3, backgroundColor: tbg(bandColor(bands, b)), marginRight: 4 }} />
          <Text style={{ fontSize: 12, color: C.slate }}>{b}</Text>
        </View>
      ))}
      <Text style={{ fontSize: 12, color: C.muted }}>· {pass}</Text>
    </View>
  );
}

export function GradeBreakdownScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || BASE);
  const d = p.data;
  const [q, setQ] = useState('');
  const [sort, setSort] = useState('n');
  const [view, setView] = useState('cards');
  const [crit, setCrit] = useState(false);
  return (
    <PageView p={p}>{() => {
      const R = d.result || null;
      const has = !!(R && (R.subjects || []).length);
      const bands: string[] = R?.bands || [];
      const pshort = d.band_label === 'Grade' ? 'Credit' : 'Pass';
      const so = R?.subject_overall || {};
      const O = R?.overall || {};
      const top = R?.ranking?.[0];
      const big = (R?.subjects || []).filter((x: string) => so[x].n >= 5);
      const worst = big.length ? big.reduce((a: string, b: string) => (so[b].pass_pct < so[a].pass_pct ? b : a)) : null;
      const best = big.length ? big.reduce((a: string, b: string) => (so[b].pass_pct > so[a].pass_pct ? b : a)) : null;
      const subjects = (R?.subjects || []).filter((x: string) => !q.trim() || x.toLowerCase().includes(q.trim().toLowerCase()));
      const order = [...subjects].sort((a, b) => (sort === 'low' ? so[a].pass_pct - so[b].pass_pct
        : sort === 'gap' ? (so[b].spread || 0) - (so[a].spread || 0) : sort === 'name' ? a.localeCompare(b) : so[b].n - so[a].n));
      const branches: string[] = R?.branches || [];
      const pick = isMock(d.exam) ? (
        <Select label="Mock sitting" value={d.selected_mock ? `${d.selected_mock.session_id}_${d.selected_mock.exam_number}` : ''} placeholder="No mocks yet"
          options={(d.mock_options || []).map((o: any) => ({ value: `${o.session_id}_${o.exam_number}`, label: o.label }))} onChange={(v) => p.go({ mock: v })} />
      ) : (
        <Select label="Exam year" value={d.selected_year ?? ''} placeholder="No years yet"
          options={(d.years || []).map((y: any) => ({ value: y, label: String(y) }))} onChange={(v) => p.go({ year: v })} />
      );
      return (
        <>
          <Head title="Grade breakdown" sub={`${d.exam_label}${d.period_label ? ` · ${d.period_label}` : ''}${has ? ` · ${branches.length} branch${branches.length === 1 ? '' : 'es'}` : ''}`}
            right={<ActionMenu items={[
              has && { icon: 'download-outline', label: 'Export (PDF, Word, Excel, image)', onPress: () => navigation.navigate('GradeBreakdownExport', { url: withQuery(BASE, { exam: d.exam, ...periodArgs(d) }) }) },
              { heading: 'Branch reports' },
              canWrite(d, 'grade_distribution_create') && { icon: 'cloud-upload-outline', label: 'Import a branch report', onPress: () => navigation.navigate('GradeDistImport', { url: withQuery(`${BASE}/import`, { exam: d.exam }) }) },
              { icon: 'list-outline', label: 'Imported reports', onPress: () => navigation.navigate('GradeDistManage', { url: withQuery(`${BASE}/imports`, { exam: d.exam }) }) },
            ]} />} />
          <Seg value={d.exam} onChange={(v) => p.goUrl(withQuery(BASE, { exam: v }))} options={EXAMS} />
          {pick}
          {!has ? (
            <Blank icon="pie-chart-outline" title={`No ${d.exam.includes('jamb') ? 'JAMB' : 'WAEC'} results for this ${isMock(d.exam) ? 'sitting' : 'year'} yet`}
              text="Results entered for students appear here by branch. A branch that only has a summary sheet can import it instead.">
              <View style={{ gap: 8, alignSelf: 'stretch' }}>
                {d.latest_year ? <Button title={`View ${d.latest_year} results`} icon="time" onPress={() => p.go({ year: d.latest_year })} /> : null}
                {canWrite(d, 'grade_distribution_create') ? <Button title="Import a branch report" icon="cloud-upload" kind={d.latest_year ? 'ghost' : 'primary'}
                  onPress={() => navigation.navigate('GradeDistImport', { url: withQuery(`${BASE}/import`, { exam: d.exam }) })} /> : null}
              </View>
            </Blank>
          ) : (
            <>
              <Tiles hero items={[
                { label: `${pshort} rate`, value: O.pass_pct, unit: '%', sub: `${O.pass_n} of ${O.n} entries`, tone: O.pass_pct >= 70 ? 'good' : O.pass_pct >= 50 ? 'mid' : 'bad' },
                { label: 'Subject entries', value: O.n, sub: `${R.subjects.length} subjects` },
                top && { label: 'Top branch', value: top.branch, sub: `GPA ${Number(top.gpa).toFixed(2)} · ${top.pass_pct}%` },
                worst && R.subjects.length > 1 && { label: 'Weakest subject', value: worst, sub: `${so[worst].pass_pct}%${best && best !== worst ? ` · best ${best} ${so[best].pass_pct}%` : ''}`, tone: 'bad' },
              ]} />
              <View style={s.card}>
                <Text style={[s.section, { marginBottom: 8 }]}>{`ALL ENTRIES BY ${d.band_label.toUpperCase()}`}</Text>
                <MixBar pct={O.pct || {}} bands={bands} height={14} />
                <View style={{ height: 10 }} />
                <Legend bands={bands} pass={d.pass_label} />
              </View>

              <Panel icon="podium" title="Branches" sub="Ranked by weighted grade points (GPA)">
                {(R.ranking || []).map((r: any) => {
                  const sm = R.summary[r.branch] || {};
                  return (
                    <View key={r.branch} style={{ paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9'), opacity: r.small ? 0.75 : 1 }}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <Text style={{ width: 26, fontWeight: '800', color: tfg(r.rank === 1 ? '#f59e0b' : C.faint) }}>{r.rank}</Text>
                        <View style={{ flex: 1 }}>
                          <Text style={{ fontWeight: '700', color: C.ink }}>{r.branch}</Text>
                          <Text style={{ color: C.muted, fontSize: 12 }}>{r.small ? 'Not ranked · under 5 entries' : `${r.n} entries · ${r.top3_pct}% at ${String(R.ranking_criteria?.top3_col || '').replace(' %', '')}`}</Text>
                        </View>
                        <View style={{ alignItems: 'flex-end' }}>
                          <Text style={{ fontWeight: '800', color: tfg(toneOf(r.pass_pct)) }}>{r.pass_pct}%</Text>
                          <Text style={{ color: C.muted, fontSize: 12 }}>GPA {Number(r.gpa).toFixed(2)}</Text>
                        </View>
                      </View>
                      <View style={{ flexDirection: 'row', marginTop: 7, marginLeft: 26 }}><MixBar pct={sm.pct || {}} bands={bands} /></View>
                    </View>
                  );
                })}
                <Pressable onPress={() => setCrit(!crit)} style={{ flexDirection: 'row', alignItems: 'center', paddingTop: 10 }}>
                  <Icon name={crit ? 'chevron-down' : 'chevron-forward'} size={16} color={C.brand} />
                  <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 4 }}>How the ranking works</Text>
                </Pressable>
                {crit ? (
                  <View style={{ marginTop: 6 }}>
                    <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13 }}>{R.ranking_title}</Text>
                    {(R.ranking_criteria?.bullets || []).map((b: string, i: number) => <Text key={i} style={{ color: C.slate, fontSize: 12.5, marginTop: 4 }}>• {b}</Text>)}
                  </View>
                ) : null}
              </Panel>

              <Text style={[s.section, { marginTop: 4 }]}>BY SUBJECT</Text>
              <Search value={q} onChange={setQ} placeholder="Find a subject" />
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Select style={{ flex: 1 }} label="Order" value={sort} onChange={setSort} options={[
                  { value: 'n', label: 'Most entries' }, { value: 'low', label: 'Weakest first', sub: `Lowest ${pshort.toLowerCase()} rate` },
                  { value: 'gap', label: 'Biggest gap', sub: 'Most difference between branches' }, { value: 'name', label: 'Subject A–Z' },
                ]} />
                <Select style={{ flex: 1 }} label="View" value={view} onChange={setView} options={[{ value: 'cards', label: 'Cards' }, { value: 'table', label: 'Full table', sub: `% in each ${d.band_label.toLowerCase()}, per branch` }]} />
              </View>
              {view === 'cards' ? order.map((x) => {
                const o = so[x];
                return (
                  <View key={x} style={s.card}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ flex: 1, fontWeight: '800', color: C.ink, fontSize: 15.5 }} numberOfLines={1}>{x}</Text>
                      <Text style={{ fontWeight: '800', color: tfg(toneOf(o.pass_pct)), fontSize: 16 }}>{o.pass_pct}%</Text>
                      <Text style={{ color: C.muted, fontSize: 12, marginLeft: 4 }}>{pshort.toLowerCase()}</Text>
                    </View>
                    <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>{o.n} entries{o.spread != null ? ` · gap between branches ${o.spread} pts` : ''}</Text>
                    {branches.length === 1 ? <MixBar pct={o.pct} bands={bands} /> : branches.map((br) => {
                      const c = R.table[x]?.[br];
                      const isBest = o.best === br;
                      return (
                        <View key={br} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 5, paddingHorizontal: 6, borderRadius: 8, backgroundColor: tbg(isBest ? '#ecfdf5' : 'transparent') }}>
                          <Text style={{ width: 96, color: C.slate, fontSize: 12.5, fontWeight: isBest ? '800' : '600' }} numberOfLines={1}>{isBest ? '★ ' : ''}{br}{c?.uploaded ? ' ⇪' : ''}</Text>
                          {c ? (<>
                            <Text style={{ width: 30, color: C.muted, fontSize: 12, textAlign: 'right', marginRight: 6 }}>{c.n}</Text>
                            <MixBar pct={c.pct} bands={bands} />
                            <Text style={{ width: 50, textAlign: 'right', fontWeight: '700', color: tfg(toneOf(c.pass_pct)), fontSize: 13 }}>{c.pass_pct}%</Text>
                          </>) : <Text style={{ flex: 1, color: C.faint, fontSize: 12.5, fontStyle: 'italic' }}>Not offered</Text>}
                        </View>
                      );
                    })}
                    {branches.length === 1 ? (
                      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 8 }}>
                        {bands.filter((b) => o.pct[b]).map((b) => <Badge key={b} text={`${b} ${o.pct[b]}%`} tint="slate" />)}
                      </View>
                    ) : null}
                    {o.top_small ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5, marginTop: 6 }}>★ Top grades: {o.top_small.branch} — {o.top_small.text} (small group)</Text> : null}
                  </View>
                );
              }) : (
                <View style={s.card}>
                  <TableView R={R} subjects={order} pshort={pshort} />
                </View>
              )}
              {!order.length ? <Blank icon="search" title="No subject matches" /> : null}
              {branches.some((br) => (R.subjects || []).some((x: string) => R.table[x]?.[br]?.uploaded)) ? (
                <Text style={{ color: C.muted, fontSize: 12, textAlign: 'center', marginBottom: 8 }}>⇪ from an imported branch report · ★ best branch for the subject</Text>
              ) : branches.length > 1 ? <Text style={{ color: C.muted, fontSize: 12, textAlign: 'center', marginBottom: 8 }}>★ best branch: highest {pshort.toLowerCase()} rate, then better grades</Text> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Every subject × branch with the % in each grade / band, scrolled sideways. */
function TableView({ R, subjects, pshort }: { R: any; subjects: string[]; pshort: string }) {
  const bands: string[] = R.bands;
  const W = { s: 120, b: 92, n: 40, x: 46, p: 60 };
  const cell = (t: any, w: number, st: any = {}) => <Text style={[{ width: w, textAlign: 'center', fontSize: 12.5, color: C.slate }, st]} numberOfLines={1}>{t}</Text>;
  return (
    <ScrollX>
      <View>
        <View style={{ flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: C.line, paddingBottom: 6 }}>
          {cell('Subject', W.s, { textAlign: 'left', fontWeight: '700', color: C.muted })}{cell('Branch', W.b, { textAlign: 'left', fontWeight: '700', color: C.muted })}
          {cell('N', W.n, { fontWeight: '700', color: C.muted })}
          {bands.map((b) => <View key={b} style={{ width: W.x, alignItems: 'center' }}><Text style={{ fontWeight: '700', fontSize: 12, color: tfg(bandColor(bands, b)) }}>{b}</Text></View>)}
          {cell(`${pshort} %`, W.p, { fontWeight: '700', color: C.muted })}
        </View>
        {subjects.map((x) => R.branches.map((br: string, i: number) => {
          const c = R.table[x]?.[br];
          return (
            <View key={x + br} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: i ? 0 : 1, borderTopColor: tbd('#e2e8f0') }}>
              {cell(i ? '' : x, W.s, { textAlign: 'left', fontWeight: '700', color: C.ink })}
              {cell(br + (c?.uploaded ? ' ⇪' : ''), W.b, { textAlign: 'left' })}
              {c ? (<>
                {cell(c.n, W.n)}
                {bands.map((b) => cell(c.pct[b] || '·', W.x, { color: tfg(c.pct[b] ? C.ink : C.faint), fontWeight: c.pct[b] >= 20 ? '700' : '400' }))}
                {cell(`${c.pass_pct}`, W.p, { fontWeight: '800', color: tfg(toneOf(c.pass_pct)) })}
              </>) : cell('Not offered', W.n + W.x * bands.length + W.p, { color: C.faint, fontStyle: 'italic' })}
            </View>
          );
        }))}
      </View>
    </ScrollX>
  );
}

function ScrollX({ children }: { children: React.ReactNode }) {
  return <ScrollView horizontal showsHorizontalScrollIndicator>{children}</ScrollView>;
}

/* ---------------------------------------------------------------- export */

const FORMATS = [{ value: 'pdf', label: 'PDF' }, { value: 'docx', label: 'Word' }, { value: 'xlsx', label: 'Excel' }, { value: 'png', label: 'Image' }];

export function GradeBreakdownExportScreen({ route }: any) {
  const p = useSite(route.params?.url || BASE);
  const d = p.data;
  const [fmt, setFmt] = useState('pdf');
  const [size, setSize] = useState('m');
  const [secs, setSecs] = useState<string[] | null>(null);
  const [cols, setCols] = useState<string[] | null>(null);
  const [subs, setSubs] = useState<string[] | null>(null);
  const [brs, setBrs] = useState<string[] | null>(null);
  const [busy, setBusy] = useState(false);
  const { notify, banner } = useNotice();
  return (
    <PageView p={p}>{() => {
      const R = d.result || {};
      const grade = d.band_label === 'Grade';
      const branches: string[] = R.branches || [];
      const subjects: string[] = R.subjects || [];
      const SEC = (d.gb_sections || []).filter(([k]: any) => !(k === 'cards' && branches.length < 2));
      const COL = (d.gb_columns || []).map(([k, l, on]: any) => [k, grade ? l : String(l).replace('Each grade (A1 – F9)', 'Each score band')
        .replace('Grade groups (Distinction, Credit, Pass, Fail)', 'Score groups').replace('Grade-mix', 'Score-mix').replace('Credit rate', 'Pass rate'), on]);
      const sv = secs ?? SEC.map(([k]: any) => k);
      const cv = cols ?? COL.filter(([, , on]: any) => on).map(([k]: any) => k);
      const subv = subs ?? subjects;
      const brv = brs ?? branches;
      const tog = (list: string[], set: (v: string[]) => void, k: string) => set(list.includes(k) ? list.filter((x) => x !== k) : [...list, k]);
      const url = (f: string) => withQuery(`${BASE}/export.${f}`, {
        exam: d.exam, ...periodArgs(d), size, sections: sv.join(','), cols: cv.join(','),
        subject: subv.length < subjects.length ? subv : undefined, branch: branches.length && brv.length < branches.length ? brv : undefined,
      });
      const problem = !subv.length ? 'Pick at least one subject.' : branches.length && !brv.length ? 'Pick at least one branch.' : !sv.length ? 'Pick at least one thing to include.' : '';
      const go = async () => {
        if (problem) return notify('error', problem);
        setBusy(true); await download(url(fmt), 'Grade breakdown'); setBusy(false);
      };
      return (
        <>
          <Head title="Export grade breakdown" sub={`${d.exam_label}${d.period_label ? ` · ${d.period_label}` : ''}`} />
          {banner}
          {!problem ? <PdfPreview url={url('pdf')} /> : <View style={[s.card, { alignItems: 'center', padding: 24 }]}><Text style={{ color: C.bad }}>{problem}</Text></View>}
          {fmt !== 'pdf' ? <Text style={{ color: C.muted, fontSize: 12, textAlign: 'center', marginTop: -6, marginBottom: 10 }}>The preview shows the PDF; the {FORMATS.find((f) => f.value === fmt)?.label} file has the same content.</Text> : null}
          <View style={s.card}>
            <Text style={s.section}>FORMAT</Text>
            <Seg value={fmt} onChange={setFmt} options={FORMATS} />
            <Text style={s.label}>Table text size</Text>
            <Seg value={size} onChange={setSize} options={[{ value: 's', label: 'Small' }, { value: 'm', label: 'Medium' }, { value: 'l', label: 'Large' }]} />
          </View>
          <View style={s.card}>
            <Text style={s.section}>INCLUDE</Text>
            {SEC.map(([k, l]: any) => <Check key={k} label={l} value={sv.includes(k)} onChange={() => tog(sv, setSecs, k)} />)}
          </View>
          <View style={s.card}>
            <Text style={s.section}>TABLE COLUMNS</Text>
            {COL.map(([k, l]: any) => <Check key={k} label={l} value={cv.includes(k)} onChange={() => tog(cv, setCols, k)} />)}
          </View>
          <View style={s.card}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
              <Text style={[s.section, { flex: 1, marginBottom: 0 }]}>SUBJECTS</Text>
              <Text style={{ color: C.muted, fontSize: 12.5, fontWeight: '700' }}>{subv.length} of {subjects.length}</Text>
            </View>
            <View style={{ flexDirection: 'row', gap: 16, marginBottom: 8 }}>
              <Pressable onPress={() => setSubs(subjects)}><Text style={{ color: C.brand, fontWeight: '700' }}>Select all</Text></Pressable>
              <Pressable onPress={() => setSubs([])}><Text style={{ color: C.brand, fontWeight: '700' }}>Clear all</Text></Pressable>
            </View>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {subjects.map((x) => <Chip key={x} on={subv.includes(x)} label={x} onPress={() => tog(subv, setSubs, x)} />)}
            </View>
          </View>
          {branches.length > 1 ? (
            <View style={s.card}>
              <Text style={s.section}>BRANCHES</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                {branches.map((x) => <Chip key={x} on={brv.includes(x)} label={x} onPress={() => tog(brv, setBrs, x)} />)}
              </View>
            </View>
          ) : null}
          <Text style={{ color: C.muted, fontSize: 12, marginBottom: 12, paddingHorizontal: 4 }}>Leaving out subjects or branches recalculates the headline figures, best branches and ranking for what you export.</Text>
          <SaveBar text="Grade breakdown" sub={`${FORMATS.find((f) => f.value === fmt)?.label} · ${subv.length} subject${subv.length === 1 ? '' : 's'}`}>
            <Button title="Download" icon="download" busy={busy} onPress={go} style={{ minHeight: 46 }} />
          </SaveBar>
        </>
      );
    }}</PageView>
  );
}

/* ---------------------------------------------------------------- import */

const examOf = (url: string): Exam => ((/exam=(waec|jamb|mock_waec|mock_jamb)/.exec(url) || [])[1] as Exam) || 'waec';

function TextBox({ value, onChange, placeholder, label, rows = 8 }: { value: string; onChange: (v: string) => void; placeholder: string; label: string; rows?: number }) {
  return (
    <TextInput value={value} onChangeText={onChange} multiline placeholder={placeholder} placeholderTextColor={C.faint}
      accessibilityLabel={label} textAlignVertical="top" autoCapitalize="none" autoCorrect={false}
      style={[s.inputWrap, { minHeight: rows * 20, color: C.ink, fontSize: 13.5, paddingTop: 10 }]} />
  );
}

/** Step 1: branch and period, then paste, a spreadsheet or a photo. Step 2
 *  is the review (below), the same as when editing a saved import. */
export function GradeDistImportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${BASE}/import`);
  const d = p.data;
  const exam = examOf(p.url);
  const { notify, banner } = useNotice();
  const [branch, setBranch] = useState<any>('');
  const [year, setYear] = useState<any>('');
  const [mock, setMock] = useState<any>('');
  const [method, setMethod] = useState('paste');
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [review, setReview] = useState<any>(null);
  if (review) return <DistReview data={review} navigation={navigation} onBack={() => setReview(null)} />;
  return (
    <PageView p={p}>{() => {
      const branches = d.branches || [];
      const br = branch || (branches.length === 1 ? branches[0].id : '');
      const yr = year || d.current_year || '';
      const mk = mock || (d.mock_options?.[0] ? `${d.mock_options[0].session_id}_${d.mock_options[0].exam_number}` : '');
      const bandWord = d.band_label === 'Grade' ? 'grade' : 'score band';
      const years = [...new Set([...(d.years || []), d.current_year, (d.current_year || 2026) - 1].filter(Boolean))].sort((a: any, b: any) => b - a);
      const fields = () => ({ branch_id: br, method, ...(isMock(exam) ? { mock: mk } : { exam_year: yr }) });
      const read = (r: any) => {
        setBusy(false);
        if (!r.ok) return notify('error', r.error || 'Could not read that.');
        if (r.stage !== 'review') return notify('warn', (r.notes || []).join(' ') || 'No rows could be read.');
        setReview(r);
      };
      const check = () => (!br ? 'Choose the branch.' : isMock(exam) ? (!mk ? 'Choose the mock sitting.' : '') : (!yr ? 'Choose the exam year.' : ''));
      const sendPaste = async () => {
        const bad = check() || (!text.trim() ? 'Paste the report first.' : '');
        if (bad) return notify('error', bad);
        setBusy(true); read(await act(withQuery(`${BASE}/import`, { exam }), { ...fields(), data: text }));
      };
      const sendFile = async (kind: 'file' | 'camera' | 'photo') => {
        const bad = check(); if (bad) return notify('error', bad);
        let file: any = null;
        if (kind === 'camera') {
          if (!(await cameraAllowed('photograph the report'))) return;
          const r = await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.85 });
          if (r.canceled || !r.assets?.[0]) return;
          const a: any = r.assets[0];
          file = { uri: a.uri, name: a.fileName || 'report.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file };
        } else {
          const types = kind === 'photo' ? ['image/*'] : ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-excel', 'text/csv', 'text/comma-separated-values', ...(Platform.OS === 'web' ? [] : ['*/*'])];
          const r = await DocumentPicker.getDocumentAsync({ type: types, copyToCacheDirectory: true });
          if (r.canceled || !r.assets?.[0]) return;
          const a: any = r.assets[0];
          file = { uri: a.uri, name: a.name || 'report', mimeType: a.mimeType, file: a.file };
        }
        setBusy(true);
        read(await upload(withQuery(`${BASE}/import`, { exam }), file, { ...fields(), method: kind === 'file' ? 'file' : 'photo' }, kind === 'file' ? 'file' : 'photo'));
      };
      return (
        <>
          <Head title="Import a branch report" sub={`${EXAMS.find((e) => e.value === exam)?.label} · candidates per ${bandWord}, per subject`} />
          {banner}
          <Seg value={exam} onChange={(v) => p.goUrl(withQuery(`${BASE}/import`, { exam: v }))} options={EXAMS} />
          <View style={s.card}>
            {branches.length > 1 ? <Select label="Branch" value={br} options={branches.map((b: any) => ({ value: b.id, label: b.name }))} onChange={setBranch} />
              : <Text style={{ color: C.slate, marginBottom: 8 }}>Branch: <Text style={{ fontWeight: '700', color: C.ink }}>{branches[0]?.name || '—'}</Text></Text>}
            {isMock(exam)
              ? <Select label="Mock sitting" value={mk} placeholder="No mocks yet" options={(d.mock_options || []).map((o: any) => ({ value: `${o.session_id}_${o.exam_number}`, label: o.label }))} onChange={setMock} />
              : <Select label="Exam year" value={yr} options={years.map((y: any) => ({ value: y, label: String(y) }))} onChange={setYear} />}
            <Text style={{ color: C.muted, fontSize: 12 }}>Saving replaces anything already imported for this branch and {isMock(exam) ? 'sitting' : 'year'}.</Text>
          </View>
          <Seg value={method} onChange={setMethod} options={[{ value: 'paste', label: 'Paste' }, { value: 'file', label: 'Spreadsheet' }, { value: 'photo', label: 'Photo (AI)' }]} />
          {method === 'paste' ? (
            <>
              <View style={s.card}>
                <Text style={s.label}>One row per subject: Subject, SAT (candidates), then a count per {bandWord}</Text>
                <TextBox value={text} onChange={setText} label="Pasted report" rows={9}
                  placeholder={d.band_label === 'Grade' ? 'Subject\tSAT\tA1\tB2\tB3\tC4\tC5\tC6\tD7\tE8\tF9\nMathematics\t40\t5\t6\t8\t7\t4\t3\t3\t2\t2' : 'Subject\tSAT\t90-100\t80-89\t…\nUse of English\t40\t2\t5\t…'} />
                {d.ai_prompt ? (
                  <Pressable onPress={async () => { await Clipboard.setStringAsync(d.ai_prompt); notify('success', 'Copied. Paste it into an AI chat with the report, then paste the answer here.'); }}
                    style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4 }}>
                    <Icon name="copy-outline" size={16} color={C.brand} />
                    <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 6 }}>Copy an AI prompt that turns any report into this format</Text>
                  </Pressable>
                ) : null}
              </View>
              <Button title="Read report" icon="eye" busy={busy} onPress={sendPaste} />
            </>
          ) : method === 'file' ? (
            <View style={s.card}>
              <Text style={{ color: C.slate, marginBottom: 12 }}>An Excel or CSV sheet with a Subject column, a SAT column and a column for each {bandWord}.</Text>
              <Button title="Choose a spreadsheet" icon="document-attach" busy={busy} onPress={() => sendFile('file')} />
            </View>
          ) : (
            <View style={s.card}>
              <Text style={{ color: C.slate, marginBottom: 12 }}>A clear photo of the printed or handwritten summary sheet. It is read by AI and always shown to you to check before saving.</Text>
              <Button title="Take a photo" icon="camera" busy={busy} onPress={() => sendFile('camera')} style={{ marginBottom: 8 }} />
              <Button title="Choose a picture" icon="image" kind="soft" busy={busy} onPress={() => sendFile('photo')} />
            </View>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Edit a saved import: the same review as after reading a report. */
export function GradeDistEditScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  return <PageView p={p}>{() => <DistReview data={p.data} navigation={navigation} embedded />}</PageView>;
}

type Row = { subject: string; candidates: string; counts: Record<string, string> };

/** The review grid: one card per subject with its candidates and a count for
 *  every grade / band; subjects can be renamed, added or removed. */
function DistReview({ data, navigation, onBack, embedded }: { data: any; navigation: any; onBack?: () => void; embedded?: boolean }) {
  const bands: string[] = data.bands || [];
  const { notify, banner } = useNotice();
  const [rows, setRows] = useState<Row[]>(() => (data.rows || []).map((r: any) => ({
    subject: r.subject || '', candidates: r.candidates != null ? String(r.candidates) : '',
    counts: Object.fromEntries(bands.map((b) => [b, r.counts?.[b] != null ? String(r.counts[b]) : ''])),
  })));
  const [busy, setBusy] = useState(false);
  const [pickFor, setPickFor] = useState<number | null>(null);
  const [q, setQ] = useState('');
  const per = data.period || {};
  const set = (i: number, patch: Partial<Row>) => setRows(rows.map((r, j) => (j === i ? { ...r, ...patch } : r)));
  const sum = (r: Row) => bands.reduce((a, b) => a + (parseInt(r.counts[b], 10) || 0), 0);
  const save = async () => {
    const f: Record<string, any> = { exam: data.exam, branch_id: data.branch?.id, source: data.source || 'manual', 'subject[]': [], 'candidates[]': [] };
    if (per.exam_year) f.exam_year = per.exam_year;
    if (per.mock_session_id) { f.mock_session_id = per.mock_session_id; f.mock_exam_number = per.mock_exam_number; }
    rows.forEach((r, i) => {
      f['subject[]'].push(r.subject); f['candidates[]'].push(r.candidates);
      bands.forEach((b) => { f[`band_${i}_${b}`] = r.counts[b] || ''; });
    });
    setBusy(true);
    const x = await act(`${BASE}/import/save`, f);
    setBusy(false);
    if (!x.ok) return notify('error', x.error || 'Could not save.');
    Alert.alert('Saved', x.message || 'The branch report was saved.');
    navigation.navigate('GradeBreakdown', { url: x.redirect || withQuery(BASE, { exam: data.exam }) });
  };
  const period = per.exam_year ? `Exam year ${per.exam_year}` : per.mock_exam_number ? `Mock ${per.mock_exam_number}` : '';
  const catalog: string[] = data.subjects || [];
  const shown = catalog.filter((x) => !q.trim() || x.toLowerCase().includes(q.trim().toLowerCase()));
  const body = (
    <>
      <Head title={embedded ? 'Edit branch report' : 'Check before saving'} sub={`${data.branch?.name || ''} · ${EXAMS.find((e) => e.value === data.exam)?.label || ''}${period ? ` · ${period}` : ''}`} />
      {banner}
      <View style={[s.card, { flexDirection: 'row', alignItems: 'center', gap: 10 }]}>
        <Icon name="information-circle-outline" size={20} color={C.brand} />
        <Text style={{ flex: 1, color: C.slate, fontSize: 13 }}>Correct anything misread. SAT is the number of candidates; if left blank, the {data.band_label === 'Grade' ? 'grade' : 'band'} counts are added up. Saving replaces this branch's earlier import for the same {per.exam_year ? 'year' : 'sitting'}.</Text>
      </View>
      {rows.map((r, i) => {
        const total = sum(r);
        const sat = parseInt(r.candidates, 10) || 0;
        const off = sat && total && sat !== total;
        return (
          <View key={i} style={s.card}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 8 }}>
              <Pressable onPress={() => { setQ(''); setPickFor(i); }} style={[s.inputWrap, { flex: 1, justifyContent: 'space-between' }]} accessibilityLabel={`Subject: ${r.subject || 'choose'}`}>
                <Text style={{ flex: 1, fontWeight: '700', color: tfg(r.subject ? C.ink : C.faint) }} numberOfLines={1}>{r.subject || 'Choose a subject'}</Text>
                <Icon name="chevron-down" size={16} color={C.muted} />
              </Pressable>
              <View style={{ width: 74 }}>
                <TextInput value={r.candidates} onChangeText={(v) => set(i, { candidates: v.replace(/\D/g, '') })} keyboardType="number-pad" placeholder="SAT"
                  placeholderTextColor={C.faint} accessibilityLabel={`${r.subject} candidates`} style={[s.inputWrap, { textAlign: 'center', color: C.ink, fontWeight: '700' }]} />
              </View>
              <Pressable onPress={() => setRows(rows.filter((_, j) => j !== i))} accessibilityLabel={`Remove ${r.subject}`} hitSlop={8}>
                <Icon name="trash-outline" size={20} color={C.bad} />
              </Pressable>
            </View>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
              {bands.map((b) => (
                <View key={b} style={{ width: '18%', minWidth: 58 }}>
                  <Text style={{ fontSize: 11, fontWeight: '700', color: tfg(bandColor(bands, b)), textAlign: 'center' }}>{b}</Text>
                  <TextInput value={r.counts[b]} onChangeText={(v) => set(i, { counts: { ...r.counts, [b]: v.replace(/\D/g, '') } })} keyboardType="number-pad"
                    accessibilityLabel={`${r.subject} ${b}`} placeholder="0" placeholderTextColor={C.faint}
                    style={{ borderWidth: 1, borderColor: C.line, borderRadius: 8, paddingVertical: 6, textAlign: 'center', color: C.ink, backgroundColor: tbg('#fff') }} />
                </View>
              ))}
            </View>
            <Text style={{ fontSize: 12, marginTop: 6, color: tfg(off ? '#b45309' : C.muted) }}>
              {total} counted{off ? ` · does not match SAT ${sat}` : ''}
            </Text>
          </View>
        );
      })}
      {!rows.length ? <Blank icon="document-outline" title="No subjects" text="Add a subject below." /> : null}
      <Button title="Add a subject" icon="add" kind="ghost" onPress={() => setRows([...rows, { subject: '', candidates: '', counts: Object.fromEntries(bands.map((b) => [b, ''])) }])} style={{ marginBottom: 12 }} />
      <SaveBar text={`${rows.filter((r) => r.subject).length} subject${rows.length === 1 ? '' : 's'}`} sub={data.branch?.name}>
        <View style={{ flexDirection: 'row', gap: 8 }}>
          {onBack ? <Button title="Back" kind="ghost" onPress={onBack} style={{ minHeight: 46 }} /> : null}
          <Button title="Save" icon="checkmark" busy={busy} disabled={!rows.length} onPress={save} style={{ minHeight: 46 }} />
        </View>
      </SaveBar>
      <Sheet open={pickFor != null} title="Subject" onClose={() => setPickFor(null)}>
        <Search value={q} onChange={setQ} placeholder="Find or type a subject" />
        {q.trim() && !catalog.some((x) => x.toLowerCase() === q.trim().toLowerCase()) ? (
          <Pressable onPress={() => { set(pickFor!, { subject: q.trim() }); setPickFor(null); }} style={{ paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
            <Text style={{ color: C.brand, fontWeight: '700' }}>Use “{q.trim()}”</Text>
          </Pressable>
        ) : null}
        {shown.map((x) => (
          <Pressable key={x} onPress={() => { set(pickFor!, { subject: x }); setPickFor(null); }} style={{ paddingVertical: 14, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
            <Text style={{ color: tfg(pickFor != null && rows[pickFor]?.subject === x ? C.brand : C.ink), fontSize: 15.5 }}>{x}</Text>
          </Pressable>
        ))}
      </Sheet>
    </>
  );
  if (embedded) return body;
  return <ScrollView style={{ flex: 1, backgroundColor: C.bg }} contentContainerStyle={{ padding: 16, paddingBottom: 40 }} keyboardShouldPersistTaps="handled">{body}</ScrollView>;
}

/** Saved branch reports for one exam: edit or delete each. */
export function GradeDistManageScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || `${BASE}/imports`);
  const d = p.data;
  const exam = examOf(p.url);
  const { notify, banner } = useNotice();
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Imported branch reports" sub="Summary sheets added for branches without student results"
          right={canWrite(d, 'grade_distribution_create') ? <Button title="Import" icon="add" kind="soft" onPress={() => navigation.navigate('GradeDistImport', { url: withQuery(`${BASE}/import`, { exam }) })} /> : undefined} />
        {banner}
        <Seg value={exam} onChange={(v) => p.goUrl(withQuery(`${BASE}/imports`, { exam: v }))} options={EXAMS} />
        {(d.batches || []).map((b: any) => {
          const key = b.exam_year ? { exam_year: b.exam_year } : { mock_session_id: b.mock_session_id, mock_exam_number: b.mock_exam_number };
          return (
            <View key={`${b.branch_id}-${b.period_label}-${b.source}`} style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{b.branch_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{b.period_label} · {b.n_subjects} subject{b.n_subjects === 1 ? '' : 's'} · {b.total_candidates} candidates</Text>
                <Text style={{ color: C.faint, fontSize: 12 }}>From {({ paste: 'pasted text', file: 'a spreadsheet', photo: 'a photo', manual: 'manual entry' } as any)[b.source] || b.source}{b.last_updated ? ` · ${String(b.last_updated).slice(0, 10)}` : ''}</Text>
              </View>
              <ActionMenu title={`${b.branch_name}: actions`} items={[
                { icon: 'pie-chart-outline', label: 'See in the report', onPress: () => navigation.navigate('GradeBreakdown', { url: withQuery(BASE, { exam, ...(b.exam_year ? { year: b.exam_year } : { mock: `${b.mock_session_id}_${b.mock_exam_number}` }) }) }) },
                canWrite(d, 'grade_distribution_create') && { icon: 'create-outline', label: 'Edit', onPress: () => navigation.navigate('GradeDistEdit', { url: withQuery(`${BASE}/import/edit`, { exam, branch_id: b.branch_id, ...key }) }) },
                canWrite(d, 'grade_distribution_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => Alert.alert('Delete this import?', `${b.branch_name}'s ${b.period_label} report (${b.n_subjects} subjects) will be deleted.`, [
                  { text: 'Cancel', style: 'cancel' },
                  { text: 'Delete', style: 'destructive', onPress: async () => { const x = await act(`${BASE}/import/delete`, { exam, branch_id: b.branch_id, ...key }); if (x.ok) { notify('success', x.message || 'Deleted.'); p.refresh(); } else notify('error', x.error || 'Not deleted.'); } }]) },
              ]} />
            </View>
          );
        })}
        {!(d.batches || []).length ? <Blank icon="file-tray-outline" title="No imported reports" text="Reports imported for a branch appear here, to edit or delete." /> : null}
      </>
    )}</PageView>
  );
}
