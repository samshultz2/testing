// Reports: the school-at-a-glance summary, the data & exports hub, export a
// class list, and import students from a spreadsheet.
import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import { canWrite, download, openUrl, upload, useSite } from '../../site';
import { Blank, Head, Meter, PageView, Ring, Select, Seg, Tiles, toneColor, useNotice } from '../../kit';
import { Button, C, Card, Icon, IconBox, IconName, naira, Row, s, Text, Tint } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

const pctS = (v: any) => (v == null ? '—' : `${v}%`);
const toneOf = (v: any, good = 85, mid = 70) => (v == null ? '' : v >= good ? 'good' : v >= mid ? 'mid' : 'bad');
const short = (n: number) => { const v = Math.abs(n || 0); const sg = n < 0 ? '-' : ''; return v >= 1e6 ? `${sg}₦${(v / 1e6).toFixed(1).replace(/\.0$/, '')}m` : v >= 1e3 ? `${sg}₦${Math.round(v / 1e3)}k` : sg + naira(v); };
const plural = (n: number, w: string, pl?: string) => `${n} ${n === 1 ? w : pl || w + 's'}`;
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const fmtDate = (iso: string) => { const t = new Date(iso + 'T00:00:00'); return `${t.getDate()} ${MONTHS[t.getMonth()]}`; };

function RNav({ d, active, navigation }: any) {
  const u = d.urls || {};
  const items = [
    { value: 'summary', label: 'Summary', url: u.summary, screen: 'ReportsSummary' },
    { value: 'index', label: 'Data', url: u.index, screen: 'Reports' },
    canWrite(d, 'export') && { value: 'export_class', label: 'Export', url: u.export_class, screen: 'ExportClass' },
    canWrite(d, 'import') && { value: 'import', label: 'Import', url: u.import, screen: 'ImportStudents' },
  ].filter(Boolean) as any[];
  return <Seg value={active} options={items} onChange={(v) => { const it = items.find((x) => x.value === v); if (it && v !== active) navigation.replace(it.screen, { url: it.url }); }} />;
}

function Block({ icon, title, link, linkText, navigation, children }: { icon: IconName; title: string; link?: string; linkText?: string; navigation: any; children: React.ReactNode }) {
  return (
    <Card>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
        <Icon name={icon} size={18} color={C.brand} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, fontWeight: '800', fontSize: 16, color: C.ink }}>{title}</Text>
        {link ? <Pressable onPress={() => openUrl(navigation, link, title)} hitSlop={8}><Text style={{ color: C.brand, fontWeight: '700' }}>{linkText || 'Open'} →</Text></Pressable> : null}
      </View>
      {children}
    </Card>
  );
}

function Stat({ label, value, sub, tone }: { label: string; value: any; sub?: string; tone?: string }) {
  return (
    <View style={{ flex: 1, minWidth: 90, marginBottom: 8 }}>
      <Text style={{ color: C.muted, fontSize: 12.5 }}>{label}</Text>
      <Text style={{ fontWeight: '800', fontSize: 18, color: tfg(toneColor(tone || '')) }}>{value}</Text>
      {sub ? <Text style={{ color: C.muted, fontSize: 12 }}>{sub}</Text> : null}
    </View>
  );
}
const StatRow = ({ children }: { children: React.ReactNode }) => <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10 }}>{children}</View>;

function GenderBar({ m, f }: { m: number; f: number }) {
  return (
    <View style={{ flexDirection: 'row', height: 10, borderRadius: 99, overflow: 'hidden', backgroundColor: tbg('#e2e8f0') }}>
      <View style={{ flex: m || 0.0001, backgroundColor: tbg('#3b82f6') }} /><View style={{ flex: f || 0.0001, backgroundColor: tbg('#ec4899') }} />
    </View>
  );
}

// ---- Summary ----------------------------------------------------------------
export function ReportsSummaryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/reports/summary');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const b = d.blocks || {};
      const L = d.links || {};
      const st = b.students, at = b.attendance, fi = b.finance, rs = b.results, sf = b.staff, lb = b.library, ev = b.events, cm = b.comms;
      const attn = [
        st && st.not_enrolled > 0 && { to: L.students, ic: 'person-remove', tint: 'amber', t: `${plural(st.not_enrolled, 'student')} not in a class this term` },
        fi && fi.defaulters > 0 && { to: L.defaulters, ic: 'cash', tint: 'rose', t: `${plural(fi.defaulters, 'student')} owe ${short(fi.owed)}` },
        at && at.low_classes?.[0] && at.low_classes[0].rate < 75 && { to: L.attendance, ic: 'time', tint: 'amber', t: `${at.low_classes[0].name} attendance is ${at.low_classes[0].rate}%` },
        lb && lb.overdue > 0 && { to: L.overdue, ic: 'book', tint: 'amber', t: `${plural(lb.overdue, 'library book')} overdue` },
        cm && cm.without_contact > 0 && { to: L.contacts_missing, ic: 'call', tint: 'sky', t: `${plural(cm.without_contact, 'student')} without a parent phone` },
        sf && sf.absent_today > 0 && { to: L.staff, ic: 'person', tint: 'sky', t: `${plural(sf.absent_today, 'staff member')} absent today` },
      ].filter(Boolean) as any[];
      const classMax = st ? Math.max(1, ...st.by_class.map((c: any) => c.total)) : 1;
      return (
        <>
          <RNav d={d} active="summary" navigation={navigation} />
          <Head title="School summary" sub={[d.term, d.session].filter(Boolean).join(' · ') || 'No active term'} />
          <Tiles hero items={[
            st && { label: 'Students', value: st.total, sub: `${st.male} boys · ${st.female} girls` },
            at && { label: 'Attendance this term', value: at.term_rate ?? '—', unit: at.term_rate == null ? '' : '%', tone: toneOf(at.term_rate), sub: at.today_rate == null ? 'not marked today' : `${at.today_rate}% today` },
            fi && { label: 'Fees collected', value: fi.rate ?? '—', unit: fi.rate == null ? '' : '%', tone: toneOf(fi.rate, 80, 50), sub: `${short(fi.collected)} of ${short(fi.payable)}` },
            sf && { label: 'Staff in today', value: sf.marked_today ? sf.present_today : '—', sub: sf.marked_today ? `of ${sf.total} · ${sf.late_today} late` : `${sf.total} staff · not marked` },
          ]} />
          {attn.length ? (
            <Card style={{ paddingVertical: 6 }}>
              <Text style={{ fontWeight: '800', color: C.muted, fontSize: 12.5, letterSpacing: 0.6, marginTop: 8 }}>NEEDS ATTENTION</Text>
              {attn.map((a) => <Row key={a.t} title={a.t} icon={a.ic} tint={a.tint as Tint} onPress={a.to ? () => openUrl(navigation, a.to) : undefined} />)}
            </Card>
          ) : null}
          {st ? (
            <Block icon="people" title="Students" link={L.students} linkText="All" navigation={navigation}>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
                <Ring value={st.total ? (st.enrolled / st.total) * 100 : 0} label="in a class" size={88} />
                <View style={{ flex: 1, marginLeft: 16 }}>
                  <Stat label="Enrolled this term" value={st.enrolled} sub={st.not_enrolled ? `${st.not_enrolled} not placed` : 'everyone placed'} />
                  <Stat label="New this term" value={st.new_term} />
                </View>
              </View>
              <GenderBar m={st.male} f={st.female} />
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6, marginBottom: 10 }}><Text style={{ color: tfg('#3b82f6') }}>●</Text> Boys {st.male}   <Text style={{ color: tfg('#ec4899') }}>●</Text> Girls {st.female}</Text>
              {st.by_class.map((c: any) => (
                <View key={c.name} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4 }}>
                  <Text style={{ width: 70, color: C.slate }} numberOfLines={1}>{c.name}</Text>
                  <View style={{ flex: 1 }}><View style={{ width: `${(c.total / classMax) * 100}%` }}><GenderBar m={c.male} f={c.female} /></View></View>
                  <Text style={{ width: 36, textAlign: 'right', fontWeight: '700', color: C.ink }}>{c.total}</Text>
                </View>
              ))}
            </Block>
          ) : null}
          {at ? (
            <Block icon="checkmark-done" title="Attendance" link={L.attendance} linkText="Open" navigation={navigation}>
              <StatRow>
                <Stat label="This term" value={pctS(at.term_rate)} tone={toneOf(at.term_rate)} />
                <Stat label="Today" value={pctS(at.today_rate)} tone={toneOf(at.today_rate)} sub={at.today_marked ? `${at.today_marked} marked` : 'not marked yet'} />
              </StatRow>
              {at.weekly?.length ? (
                <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 90, marginVertical: 8 }}>
                  {at.weekly.map((w: any) => (
                    <View key={w.label} style={{ flex: 1, alignItems: 'center' }}>
                      <View style={{ height: 66, justifyContent: 'flex-end', width: '60%' }}>
                        <View style={{ height: `${Math.max(4, w.rate)}%`, backgroundColor: tbg(toneColor(toneOf(w.rate))), borderRadius: 4 }} /></View>
                      <Text style={{ fontSize: 10.5, color: C.muted, marginTop: 3 }}>{String(w.label).replace('Wk ', 'W')}</Text>
                    </View>
                  ))}
                </View>
              ) : null}
              {at.low_classes?.length ? (
                <>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>Lowest classes</Text>
                  {at.low_classes.map((c: any) => (
                    <View key={c.name} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4 }}>
                      <Text style={{ width: 80, color: C.slate }} numberOfLines={1}>{c.name}</Text>
                      <View style={{ flex: 1 }}><Meter value={c.rate} max={100} color={tfg(toneColor(toneOf(c.rate)))} /></View>
                      <Text style={{ width: 46, textAlign: 'right', fontWeight: '700' }}>{c.rate}%</Text>
                    </View>
                  ))}
                </>
              ) : null}
            </Block>
          ) : null}
          {fi ? (
            <Block icon="wallet" title="Fees this term" link={L.finance} linkText="Finance" navigation={navigation}>
              <Text style={{ fontWeight: '800', fontSize: 22, color: C.ink }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{naira(Math.round(fi.collected))}</Text>
              <Text style={{ color: C.muted }}>collected of {naira(Math.round(fi.payable))}</Text>
              <Meter value={fi.collected} max={fi.payable || 1} color={tfg(toneColor(toneOf(fi.rate, 80, 50)))} />
              <View style={{ height: 10 }} />
              <StatRow>
                <Stat label="Still owed" value={short(fi.outstanding)} tone={fi.outstanding ? 'bad' : 'good'} sub={fi.defaulters ? plural(fi.defaulters, 'student') : 'all paid'} />
                <Stat label="Expenses" value={short(fi.expenses)} />
                <Stat label="Net" value={short(fi.net)} tone={fi.net >= 0 ? 'good' : 'bad'} />
              </StatRow>
            </Block>
          ) : null}
          {rs && (rs.waec_year || rs.jamb_year) ? (
            <Block icon="school" title="External exams" link={L.waec} linkText="WAEC" navigation={navigation}>
              {rs.waec_year ? (<>
                <Text style={{ fontWeight: '800', color: C.ink }}>WAEC {rs.waec_year} <Text style={{ color: C.muted, fontWeight: '500' }}>· {plural(rs.waec_candidates, 'candidate')}</Text></Text>
                <StatRow>
                  <Stat label="5 credits incl. Eng & Maths" value={pctS(rs.waec_five_rate)} tone={toneOf(rs.waec_five_rate, 70, 50)} />
                  <Stat label="All subjects credit" value={pctS(rs.waec_credit_rate)} />
                </StatRow></>) : null}
              {rs.jamb_year ? (<>
                <Text style={{ fontWeight: '800', color: C.ink, marginTop: 6 }}>JAMB {rs.jamb_year} <Text style={{ color: C.muted, fontWeight: '500' }}>· {plural(rs.jamb_candidates, 'candidate')}</Text></Text>
                <StatRow>
                  <Stat label="Average score" value={rs.jamb_avg} sub="out of 400" />
                  <Stat label="Scored 200+" value={rs.jamb_200} sub={rs.jamb_candidates ? `${Math.round((rs.jamb_200 / rs.jamb_candidates) * 100)}%` : ''} />
                </StatRow></>) : null}
            </Block>
          ) : null}
          {sf ? (
            <Block icon="briefcase" title="Staff" link={L.staff} linkText="Staff" navigation={navigation}>
              <StatRow><Stat label="Teaching" value={sf.teaching} /><Stat label="Non-teaching" value={sf.non_teaching} /></StatRow>
              {sf.marked_today > 0 ? (
                <StatRow>
                  <Stat label="On time" value={sf.present_today - sf.late_today} tone="good" />
                  <Stat label="Late" value={sf.late_today} tone="mid" />
                  <Stat label="Absent" value={sf.absent_today} tone="bad" />
                </StatRow>
              ) : <Text style={{ color: C.muted }}>Staff attendance hasn’t been taken today.</Text>}
            </Block>
          ) : null}
          {ev ? (
            <Block icon="calendar" title="Coming up" link={L.events} linkText="Calendar" navigation={navigation}>
              {ev.upcoming.length ? ev.upcoming.map((e: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', paddingVertical: 8, borderLeftWidth: 4, borderLeftColor: tbd(e.color || C.brand), paddingLeft: 10, marginBottom: 6 }}>
                  <Text style={{ width: 54, fontWeight: '800', color: C.ink }}>{fmtDate(e.date)}</Text>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{e.title}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{[e.category, e.time, e.end && e.end !== e.date ? `until ${fmtDate(e.end)}` : ''].filter(Boolean).join(' · ')}</Text>
                  </View>
                </View>
              )) : <Text style={{ color: C.muted }}>Nothing on the calendar.</Text>}
            </Block>
          ) : null}
          {lb ? (
            <Block icon="library" title="Library" link={L.library} linkText="Library" navigation={navigation}>
              <StatRow>
                <Stat label="Titles" value={lb.titles} sub={`${lb.copies} copies`} />
                <Stat label="On loan" value={lb.on_loan} />
                <Stat label="Overdue" value={lb.overdue} tone={lb.overdue ? 'bad' : 'good'} />
              </StatRow>
            </Block>
          ) : null}
          {cm ? (
            <Block icon="chatbubbles" title="Parents" link={L.comms} linkText="Messages" navigation={navigation}>
              <StatRow>
                <Stat label="Parents reachable" value={`${cm.coverage}%`} tone={toneOf(cm.coverage, 90, 70)} sub={cm.without_contact ? `${cm.without_contact} missing a phone` : 'everyone'} />
                <Stat label="Campaigns" value={cm.campaigns} sub={`${cm.delivered} messages delivered`} />
              </StatRow>
            </Block>
          ) : null}
          {!Object.keys(b).length ? <Blank icon="pie-chart-outline" title="Nothing to show yet" text="Add students, attendance and fees to see the school summary." /> : null}
        </>
      );
    }}</PageView>
  );
}

// ---- Data & exports hub -----------------------------------------------------
export function ReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/reports/');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const u = d.urls;
      const items = [
        { ic: 'pie-chart', tint: 'indigo', t: 'School summary', s: 'Students, attendance, fees, exams, staff — at a glance', go: () => navigation.push('ReportsSummary', { url: u.summary }) },
        canWrite(d, 'export') && { ic: 'grid', tint: 'green', t: 'Export all students', s: 'Every active student with parent contacts (Excel)', go: () => download(u.export_students, 'Students') },
        canWrite(d, 'export') && { ic: 'school', tint: 'sky', t: 'Export a class', s: 'One class list at a time', go: () => navigation.push('ExportClass', { url: u.export_class }) },
        canWrite(d, 'import') && { ic: 'cloud-upload', tint: 'violet', t: 'Import students', s: 'Add many students from Excel or CSV', go: () => navigation.push('ImportStudents', { url: u.import }) },
        canWrite(d, 'export') && { ic: 'document-text', tint: 'amber', t: 'Import template', s: 'The column layout for imports', go: () => download(u.export_template, 'Import template') },
      ].filter(Boolean) as any[];
      return (
        <>
          <RNav d={d} active="index" navigation={navigation} />
          <Head title="Reports & data" sub="Summaries, exports and imports." />
          <Card style={{ paddingVertical: 4 }}>
            {items.map((x) => <Row key={x.t} title={x.t} sub={x.s} icon={x.ic} tint={x.tint} onPress={x.go} />)}
          </Card>
        </>
      );
    }}</PageView>
  );
}

// ---- Export a class ---------------------------------------------------------
export function ExportClassScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/reports/export/class-students');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const total = d.assignments.reduce((a: number, x: any) => a + (x.student_count || 0), 0);
      return (
        <>
          <RNav d={d} active="export_class" navigation={navigation} />
          <Head title="Export a class" sub={d.assignments.length ? `${plural(d.assignments.length, 'class', 'classes')} · ${plural(total, 'student')}` : 'Pick a term to see its classes.'} />
          <Card style={{ paddingBottom: 4 }}>
            <Select label="Term" value={d.term_id ?? ''} placeholder="Choose a term…" options={d.terms.map((t: any) => ({ value: t.id, label: t.label }))} onChange={(v) => p.go({ term_id: v })} />
          </Card>
          {d.assignments.length ? (
            <Card style={{ paddingVertical: 4 }}>
              {d.assignments.map((a: any) => (
                <Row key={a.id} title={a.display_name} sub={plural(a.student_count, 'student')} icon="school" tint="sky"
                  right={<Button title="Excel" icon="download" kind="soft" onPress={() => download(a.export_url, a.display_name)} style={{ minHeight: 38, paddingHorizontal: 12 }} label={`Download ${a.display_name}`} />} />
              ))}
            </Card>
          ) : <Blank icon={d.term_id ? 'school-outline' : 'hand-left-outline'} title={d.term_id ? 'No classes set up for this term' : 'Choose a term'} />}
        </>
      );
    }}</PageView>
  );
}

// ---- Import students --------------------------------------------------------
export function ImportStudentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/reports/import/students');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [file, setFile] = useState<any>(null);
  const [classId, setClassId] = useState('');
  const [armId, setArmId] = useState('');
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<any>(null);
  const pick = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/vnd.ms-excel', 'text/csv', 'text/comma-separated-values', '*/*'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a = r.assets[0];
    if (!/\.(xlsx|xls|csv)$/i.test(a.name)) { notify('error', 'Choose an Excel (.xlsx, .xls) or CSV file.'); return; }
    setFile(a); setResult(null);
  };
  const submit = async () => {
    if (!file) { notify('error', 'Choose a file first.'); return; }
    setBusy(true); setResult(null);
    const r = await upload(d.upload_url, file, { class_id: classId, arm_id: armId });
    setBusy(false);
    if (r.ok) { setResult({ message: r.message, warnings: r.warnings || [], more: r.more || 0 }); setFile(null); }
    else notify('error', r.error || 'Could not import the file.');
  };
  return (
    <PageView p={p}>{() => (
      <>
        <RNav d={d} active="import" navigation={navigation} />
        <Head title="Import students" sub="Add many students at once from Excel or CSV." />
        {banner}
        {result ? (
          <Card style={{ backgroundColor: tbg('#ecfdf5'), shadowOpacity: 0 }}>
            <Text style={{ fontWeight: '800', color: tfg('#047857') }}>✓ {result.message}</Text>
            {result.warnings.map((w: string, i: number) => <Text key={i} style={{ color: tfg('#92400e'), marginTop: 4 }}>• {w}</Text>)}
            {result.more ? <Text style={{ color: tfg('#92400e'), marginTop: 4 }}>… and {result.more} more</Text> : null}
          </Card>
        ) : null}
        <Pressable onPress={pick} style={[s.card, { alignItems: 'center', paddingVertical: 26, borderWidth: 2, borderStyle: 'dashed', borderColor: tbd(file ? C.brand : C.line) }]}>
          <IconBox name={file ? 'document' : 'cloud-upload'} tint={file ? 'green' : 'indigo'} size={52} />
          <Text style={{ fontWeight: '800', fontSize: 16, color: C.ink, marginTop: 10 }}>{file ? file.name : 'Choose the spreadsheet'}</Text>
          <Text style={{ color: C.muted, textAlign: 'center', marginTop: 6, lineHeight: 19 }}>Only Surname and First name are required. Use the template for the other columns.</Text>
          <Text style={{ color: C.brand, fontWeight: '700', marginTop: 10 }}>{file ? 'Choose another file' : 'Browse files'}</Text>
        </Pressable>
        <Button title="Download the template" icon="download" kind="ghost" onPress={() => download(d.template_url, 'Import template')} style={{ marginBottom: 12 }} />
        <Card>
          <Text style={{ fontWeight: '800', color: C.ink, marginBottom: 8 }}>Put them in a class <Text style={{ color: C.muted, fontWeight: '500' }}>(optional)</Text></Text>
          <Select label="Class" value={classId} blank="Don’t place in a class" options={d.classes.map((c: any) => ({ value: String(c.id), label: c.name }))} onChange={(v) => setClassId(String(v))} />
          <Select label="Arm" value={armId} blank="—" options={d.arms.map((a: any) => ({ value: String(a.id), label: a.name }))} onChange={(v) => setArmId(String(v))} />
          <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 12 }}>Pick both a class and an arm to enrol everyone into it for the current term.</Text>
          <Button title={busy ? 'Importing…' : 'Import students'} icon="cloud-upload" busy={busy} disabled={!file} onPress={submit} />
        </Card>
      </>
    )}</PageView>
  );
}
