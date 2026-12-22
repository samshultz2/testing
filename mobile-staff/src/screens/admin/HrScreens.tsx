import React, { useEffect, useRef, useState } from 'react';
import { Image, Linking, Pressable, ScrollView, View } from 'react-native';
import { afterTouch } from '../../touch';
import { api } from '../../api';
import * as DocumentPicker from 'expo-document-picker';
import { confirm } from '../../confirm';
import { act, canWrite, download, printPage, upload, useSite, withQuery } from '../../site';
import { ActionMenu, Blank, Check, Head, Meter, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero, LIST_CARD, ProfileHero, GroupHead } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, IconName, naira, s, Text, Tint, TINT } from '../../ui';
import { HBars, Panel, StackBar, Table } from '../results/charts';
import { ChoiceChips, DateParts, InfoLine } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Staff & HR: the staff directory and each staff member's file, attendance,
 * leave, departments, payroll and payslips, staff loans, recruitment, reports
 * and HR settings — the website's HR section, screen for screen. */

const B = '/hr';
export const HR_TINT: Record<string, Tint> = {
  Active: 'green', 'On Leave': 'amber', Suspended: 'rose', Resigned: 'slate', Terminated: 'rose', Retired: 'slate',
  Pending: 'amber', Approved: 'green', Rejected: 'rose', Draft: 'slate', Finalized: 'sky', Paid: 'green',
  pending: 'amber', active: 'sky', paid: 'green', cancelled: 'slate', rejected: 'rose', approved: 'green', declined: 'rose',
  Open: 'green', Closed: 'slate', Filled: 'sky', Applied: 'slate', Shortlisted: 'sky', Interview: 'violet', Offered: 'amber',
  Hired: 'green', Passed: 'green', Failed: 'rose', Present: 'green', Late: 'amber', Absent: 'rose', Excused: 'sky',
};
const cap = (x: string) => (x ? x[0].toUpperCase() + x.slice(1) : x);

export function Pill({ text, tint }: { text: string; tint?: Tint }) {
  const [bg, fg] = TINT[tint || HR_TINT[text] || 'slate'];
  return (
    <View style={{ backgroundColor: tbg(bg), borderRadius: 99, paddingHorizontal: 10, paddingVertical: 4, alignSelf: 'flex-start' }}>
      <Text style={{ color: tfg(fg), fontWeight: '700', fontSize: 12 }}>{cap(text)}</Text>
    </View>
  );
}

export function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

/** Run a website action, say how it went and reload the page. */
export function useRun(p: { refresh: () => any }, notify: (t: any, m: string) => void) {
  return async (url: string, fields: Record<string, any> = {}, done?: string) => {
    const r = await act(url, fields);
    if (!r.ok) { notify('error', r.error); return null; }
    notify('success', r.message || done || 'Saved.');
    await p.refresh();
    return r;
  };
}

/** A tappable list line: lead, title + sub, something on the right. */
/** Rows grouped by a key, in the order the keys first appear. */
export function groupBy<T>(rows: T[], key: (r: T) => string): [string, T[]][] {
  const m = new Map<string, T[]>();
  rows.forEach((r) => { const k = key(r); if (!m.has(k)) m.set(k, []); m.get(k)!.push(r); });
  return [...m.entries()];
}

export function Line({ lead, title, sub, right, onPress, first }:
  { lead?: React.ReactNode; title: string; sub?: string; right?: React.ReactNode; onPress?: () => void; first?: boolean }) {
  return (
    <Pressable disabled={!onPress} onPress={onPress}
      style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: first ? 0 : 1, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      {lead ? <View style={{ marginRight: 12 }}>{lead}</View> : null}
      <View style={{ flex: 1 }}>
        <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 15 }} numberOfLines={2}>{title}</Text>
        {sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={3}>{sub}</Text> : null}
      </View>
      {right ? <View style={{ marginLeft: 8, alignItems: 'flex-end' }}>{right}</View> : null}
      {onPress && !right ? <Icon name="chevron-forward" size={18} color={C.faint} /> : null}
    </Pressable>
  );
}

const IconDot = ({ name, tint = 'indigo' }: { name: IconName; tint?: Tint }) => (
  <View style={{ width: 36, height: 36, borderRadius: 11, backgroundColor: tbg(TINT[tint][0]), alignItems: 'center', justifyContent: 'center' }}>
    <Icon name={name} size={18} color={tfg(TINT[tint][1])} />
  </View>
);

const NAV: [string, string, string, IconName][] = [
  ['dashboard', 'Overview', 'HrHome', 'grid-outline'], ['staff', 'Staff', 'HrStaff', 'people-outline'],
  ['attendance', 'Attendance', 'HrAttendance', 'finger-print-outline'], ['leave', 'Leave', 'HrLeave', 'airplane-outline'],
  ['payroll', 'Payroll', 'HrPayroll', 'cash-outline'], ['loans', 'Loans', 'HrLoans', 'wallet-outline'],
  ['departments', 'Departments', 'HrDepartments', 'business-outline'], ['recruitment', 'Recruitment', 'HrRecruitment', 'briefcase-outline'],
  ['reports', 'Reports', 'HrReports', 'bar-chart-outline'], ['settings', 'Settings', 'HrSettings', 'settings-outline'],
];

/** The HR sections as a strip of chips (the website's HR tabs). */
export function HrNav({ navigation, here, nav }: { navigation: any; here: string; nav?: Record<string, string> }) {
  const list = NAV.filter(([k]) => k === 'dashboard' || !nav || nav[k]);
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, marginHorizontal: -16 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 6 }}>
      {list.map(([k, label, screen, icon]) => {
        const on = k === here;
        return (
          <Pressable key={k} accessibilityRole="tab" accessibilityState={{ selected: on }}
            onPress={() => { if (!on) navigation.navigate(screen, { url: nav?.[k] }); }}
            style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 99,
              backgroundColor: on ? C.ink : C.card, borderWidth: 0, borderColor: 'transparent' }}>
            <Icon name={icon} size={15} color={(on ? C.bg : C.slate)} style={{ marginRight: 5 }} />
            <Text style={{ color: (on ? C.bg : C.slate), fontWeight: '700', fontSize: 13 }}>{label}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

/** A detail line that is left out when there is nothing to show. */
const Fact = ({ label, value }: { label: string; value?: string | number | null }) => (value === '' || value == null ? null : <InfoLine label={label} value={String(value)} />);

const staffOpen = (navigation: any, url: string, name?: string) => navigation.push('HrStaffProfile', { url, name });

/* ───────────────────────── Overview ───────────────────────── */

export function HrHomeScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {};
      const ta = d.today_att || {};
      const w = canWrite(d);
      return (
        <>
          <Head title="Staff & HR" sub={`${st.active ?? 0} active staff`}
            right={<ActionMenu items={[
              w && { icon: 'person-add-outline', label: 'Add a staff member', onPress: () => navigation.navigate('HrStaffForm', { url: d.urls.add_staff }) },
              { icon: 'finger-print-outline', label: 'Mark staff attendance', onPress: () => navigation.navigate('HrAttendance', { url: d.urls.attendance }) },
              { icon: 'bar-chart-outline', label: 'HR reports', onPress: () => navigation.navigate('HrReports', { url: d.urls.reports }) },
            ]} />} />
          <HrNav navigation={navigation} here="dashboard" nav={d.nav} />
          {banner}
          <KeyHero kicker="Active staff" value={st.active ?? 0} sub={`${st.teaching ?? 0} teaching · ${st.non_teaching ?? 0} non-teaching`}
            chips={[[naira(st.monthly_payroll), 'monthly payroll']]} />
          <Tiles items={[
            { label: 'On leave', value: st.on_leave ?? 0, sub: st.pending_leave ? `${st.pending_leave} waiting for approval` : undefined, tone: st.pending_leave ? 'mid' : '' },
            { label: 'New this term', value: st.new_hires ?? 0, sub: st.contract_expiring ? `${st.contract_expiring} contract(s) ending soon` : undefined, tone: st.contract_expiring ? 'mid' : '' },
          ]} />
          {!st.total ? (
            <Blank icon="people-outline" title="No staff yet" text="Add your teaching and non-teaching staff to start tracking attendance, leave and payroll.">
              {w ? <Button title="Add a staff member" icon="add" onPress={() => navigation.navigate('HrStaffForm', { url: d.urls.add_staff })} /> : null}
            </Blank>
          ) : (
            <>
              <Panel icon="finger-print-outline" title="Attendance today" sub={ta.unmarked ? `${ta.unmarked} of ${ta.total} not marked yet` : `All ${ta.total} marked`}
                right={<Pressable onPress={() => navigation.navigate('HrAttendance', { url: d.urls.attendance })}><Text style={{ color: C.brand, fontWeight: '700' }}>Mark</Text></Pressable>}>
                <StackBar parts={[
                  { label: 'Present', value: ta.present || 0, color: tfg('#22c55e') }, { label: 'Late', value: ta.late || 0, color: tfg('#f59e0b') },
                  { label: 'Absent', value: ta.absent || 0, color: tfg('#ef4444') }, { label: 'Excused', value: ta.excused || 0, color: tfg('#0ea5e9') },
                  { label: 'Not marked', value: ta.unmarked || 0, color: tfg('#cbd5e1') }]} />
              </Panel>
              {d.pending_leaves?.length ? (
                <Panel icon="airplane-outline" title="Leave waiting for you" tone="warn"
                  right={<Pressable onPress={() => navigation.navigate('HrLeave', { url: d.urls.leave_pending })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
                  {d.pending_leaves.map((l: any, i: number) => (
                    <View key={l.id} style={{ paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                      <Pressable onPress={() => staffOpen(navigation, l.staff_url, l.staff_name)}>
                        <Text style={{ color: C.ink, fontWeight: '700' }}>{l.staff_name}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{l.leave_type} leave · {l.dates} · {l.days} day{l.days === 1 ? '' : 's'}</Text>
                      </Pressable>
                      {canWrite(d, 'leave_approve') ? (
                        <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                          <Button title="Approve" icon="checkmark" kind="soft" style={{ flex: 1, minHeight: 38 }} onPress={() => run(l.approve_url, { status: 'Approved' })} />
                          <Button title="Reject" icon="close" kind="ghost" style={{ flex: 1, minHeight: 38 }} onPress={() => run(l.approve_url, { status: 'Rejected' })} />
                        </View>
                      ) : null}
                    </View>
                  ))}
                </Panel>
              ) : null}
              {d.contracts?.length ? (
                <Panel icon="document-text-outline" title="Contracts ending soon" tone="warn">
                  {d.contracts.map((c: any, i: number) => (
                    <Line key={c.id} first={!i} title={c.name} sub={`Ends ${c.ends}`} onPress={() => staffOpen(navigation, c.url, c.name)}
                      right={<Pill text={`${c.days_left} days`} tint={c.days_left <= 14 ? 'rose' : 'amber'} />} />
                  ))}
                </Panel>
              ) : null}
              {d.birthdays?.length ? (
                <Panel icon="gift-outline" title="Birthdays coming up">
                  {d.birthdays.map((b: any, i: number) => (
                    <Line key={b.id} first={!i} lead={<Avatar name={b.name} size={34} />} title={b.name} sub={`${b.date} · turning ${b.turning}`}
                      onPress={() => staffOpen(navigation, b.url, b.name)}
                      right={<Pill text={b.in_days === 0 ? 'Today' : b.in_days === 1 ? 'Tomorrow' : `In ${b.in_days} days`} tint={b.in_days === 0 ? 'violet' : 'slate'} />} />
                  ))}
                </Panel>
              ) : null}
              <Panel icon="business-outline" title="Staff by department" sub="Tap to see them">
                <HBars rows={st.dept_chart || []} max="auto" label={(r: any) => r.name} value={(r: any) => r.count}
                  onRow={(r: any) => { const dep = (d.departments || []).find((x: any) => x.name === r.name); navigation.navigate('HrStaff', { url: dep ? withQuery(B + '/staff', { department_id: dep.id }) : B + '/staff' }); }} />
              </Panel>
              <Panel icon="people-outline" title="Who is on staff">
                <StackBar parts={[{ label: 'Men', value: st.male || 0, color: tfg('#3b82f6') }, { label: 'Women', value: st.female || 0, color: tfg('#ec4899') }]} />
                <View style={{ height: 12 }} />
                <StackBar parts={(st.type_chart || []).map((t: any, i: number) => ({ label: t.name, value: t.count, color: tfg(['#6366f1', '#14b8a6', '#f59e0b'][i % 3]) }))} />
              </Panel>
              {st.qual_chart?.length ? (
                <Panel icon="school-outline" title="Qualifications">
                  <HBars rows={st.qual_chart} max="auto" label={(r: any) => r.name} value={(r: any) => r.count} />
                </Panel>
              ) : null}
              {(st.branch_chart || []).length > 1 ? (
                <Panel icon="git-branch-outline" title="By branch">
                  <HBars rows={st.branch_chart} max="auto" label={(r: any) => r.name} value={(r: any) => r.count} />
                </Panel>
              ) : null}
              <Panel icon="time-outline" title="Recently added" right={<Pressable onPress={() => navigation.navigate('HrStaff', {})}><Text style={{ color: C.brand, fontWeight: '700' }}>All staff</Text></Pressable>}>
                {(d.recent || []).map((x: any, i: number) => (
                  <Line key={x.id} first={!i} lead={<Avatar name={x.full_name} size={34} />} title={x.full_name} sub={[x.designation, x.department].filter(Boolean).join(' · ')}
                    onPress={() => staffOpen(navigation, x.url, x.full_name)} />
                ))}
              </Panel>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Staff directory ───────────────────────── */

export function HrStaffScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/staff');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const [msg, setMsg] = useState<any>(null);
  const timer = useRef<any>(null);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  const importCsv = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['text/csv', 'text/comma-separated-values', '*/*'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    const x = await upload(d.urls.import, { uri: a.uri, name: a.name, mimeType: a.mimeType, file: a.file });
    if (!x.ok) return notify('error', x.error);
    notify('success', x.message || 'Staff imported.'); p.refresh();
  };
  const sendMsg = async () => {
    if (!msg.body.trim()) return;
    const r = await act(d.urls.notify, { ...d.applied, channel: msg.channel, title: msg.title, body: msg.body });
    setMsg(null);
    notify(r.ok ? 'success' : 'error', r.ok ? (r.message || 'Message drafted in Communication for you to review and send.') : r.error);
  };
  return (
    <PageView p={p}>{() => {
      const a = d.applied || {};
      const n = (d.staff || []).length;
      return (
        <>
          <Head title="Staff" sub={`${n} staff member${n === 1 ? '' : 's'}${a.q || a.department_id || a.staff_type || a.status ? ' match' : ''}`}
            right={<ActionMenu items={[
              canWrite(d, 'staff_create') && { icon: 'person-add-outline', label: 'Add a staff member', onPress: () => navigation.navigate('HrStaffForm', { url: d.urls.add }) },
              canWrite(d, 'staff_import') && { icon: 'cloud-upload-outline', label: 'Import staff (CSV)', onPress: importCsv },
              canWrite(d, 'staff_notify') && n > 0 && { icon: 'chatbubbles-outline', label: `Message these ${n} staff`, onPress: () => setMsg({ channel: 'SMS', title: '', body: '' }) },
              { icon: 'download-outline', label: 'Export (CSV)', onPress: () => download(withQuery(d.urls.export, a), 'Staff directory') },
            ]} />} />
          <HrNav navigation={navigation} here="staff" nav={d.nav} />
          {banner}
          <Search value={q ?? a.q ?? ''} onChange={onQ} placeholder="Name, staff ID or phone" />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Department" value={a.department_id} blank="All" options={(d.departments || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ department_id: v })} />
            <Select style={{ flex: 1 }} label="Type" value={a.staff_type} blank="All" options={(d.staff_types || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ staff_type: v })} />
          </View>
          <ChoiceChips items={(d.statuses || []).map((x: string) => ({ value: x, label: x }))} value={a.status || ''} onChange={(v) => p.go({ status: v })} />
          {!n ? (
            <Blank icon="people-outline" title={a.q || a.department_id || a.staff_type || a.status ? 'No staff match' : 'No staff yet'}
              text={a.q || a.department_id || a.staff_type || a.status ? 'Try other filters.' : 'Add staff one at a time or import a CSV.'} />
          ) : (
            <>
              {groupBy(d.staff, (x: any) => x.department || 'No department').map(([dep, rows]) => (
                <View key={dep}>
                  <GroupHead title={dep} right={String(rows.length)} />
                  <View style={LIST_CARD}>
                    {rows.map((x: any, i: number) => (
                      <Line key={x.id} first={!i} lead={<Avatar name={x.full_name} size={42} />} title={x.full_name}
                        sub={[x.designation, x.staff_id].filter(Boolean).join(' · ')}
                        onPress={() => staffOpen(navigation, x.url, x.full_name)} right={x.status !== 'Active' ? <Pill text={x.status} /> : <Icon name="chevron-forward" size={18} color={C.faint} />} />
                    ))}
                  </View>
                </View>
              ))}
            </>
          )}
          <Sheet open={!!msg} title={`Message ${n} staff`} onClose={() => setMsg(null)}>
            {msg ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 10 }}>A draft is made in Communication for you to check and send — nothing goes out yet.</Text>
                <Seg value={msg.channel} onChange={(v) => setMsg({ ...msg, channel: v })} options={[{ value: 'SMS', label: 'SMS' }, { value: 'Email', label: 'Email' }]} />
                {msg.channel === 'Email' ? <Field label="Subject" value={msg.title} onChangeText={(v) => setMsg({ ...msg, title: v })} /> : null}
                <Field label="Message" value={msg.body} onChangeText={(v) => setMsg({ ...msg, body: v })} multiline style={{ minHeight: 100 }} />
                <Button title="Make the draft" icon="create-outline" disabled={!msg.body.trim()} onPress={sendMsg} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Staff file ───────────────────────── */

type SheetKind = null | 'salary' | 'promote' | 'confirm' | 'transfer' | 'note' | 'training' | 'review' | 'leave' | 'deduction' | 'document';

export function HrStaffProfileScreen({ navigation, route }: any) {
  const p = useSite(route.params.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [tab, setTab] = useState('about');
  const [sheet, setSheet] = useState<SheetKind>(null);
  const [f, setF] = useState<any>({});
  const [busy, setBusy] = useState(false);
  const open = (k: SheetKind, init: any = {}) => { setF(init); setSheet(k); };
  const set = (k: string, v: any) => setF((x: any) => ({ ...x, [k]: v }));
  const submit = async (url: string, fields: any, done?: string) => {
    setBusy(true);
    const r = await run(url, fields, done);
    setBusy(false);
    if (r) setSheet(null);
  };
  const pickDoc = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: '*/*', copyToCacheDirectory: true });
    if (!r.canceled && r.assets?.[0]) set('file', r.assets[0]);
  };
  const sendDoc = async () => {
    if (!f.title?.trim() || !f.file) return;
    setBusy(true);
    const a = f.file;
    const url = f.replace_url || d.urls.upload_document;
    const x = await upload(url, { uri: a.uri, name: a.name, mimeType: a.mimeType, file: a.file }, { title: f.title, doc_type: f.doc_type || 'Other', expires_on: f.expires_on || '' });
    setBusy(false);
    if (!x.ok) return notify('error', x.error);
    setSheet(null); notify('success', x.message || 'Document saved.'); p.refresh();
  };
  const del = async (url: string, what: string) => {
    if (await confirm(`Delete ${what}?`, 'This cannot be undone.', 'Delete')) run(url, {});
  };
  return (
    <PageView p={p}>{() => {
      const x = d.s;
      const w = canWrite(d, 'staff_edit');
      const life = canWrite(d, 'staff_lifecycle');
      return (
        <>
          <ProfileHero picture={<Avatar name={x.full_name} size={86} />} name={x.full_name}
            sub={[x.designation, x.department].filter(Boolean).join(' · ')}
            tags={[x.status, x.staff_id, x.staff_type, x.employment_type]}
            actions={[
              x.phone && { icon: 'call', label: 'Call', green: true, onPress: () => Linking.openURL('tel:' + x.phone) },
              x.wa_intl && { icon: 'logo-whatsapp', label: 'WhatsApp', onPress: () => Linking.openURL('https://wa.me/' + x.wa_intl) },
              x.email && { icon: 'mail-outline', label: 'Email', onPress: () => Linking.openURL('mailto:' + x.email) },
              w && { icon: 'create-outline', label: 'Edit', onPress: () => navigation.navigate('HrStaffForm', { url: d.urls.edit }) },
            ]}
            menu={[
                { heading: 'Record' },
                w && { icon: 'create-outline', label: 'Edit details', onPress: () => navigation.navigate('HrStaffForm', { url: d.urls.edit }) },
                w && { icon: 'chatbox-ellipses-outline', label: 'Add a note to the timeline', onPress: () => open('note', { title: '', detail: '', effective_date: d.today }) },
                w && { icon: 'document-attach-outline', label: 'Upload a document', onPress: () => open('document', { title: '', doc_type: 'Other' }) },
                canWrite(d, 'leave_create') && { icon: 'airplane-outline', label: 'Record leave', onPress: () => open('leave', { leave_type: 'Annual', start_date: d.today, end_date: d.today, reason: '' }) },
                life && { heading: 'Career' },
                life && { icon: 'cash-outline', label: 'Adjust salary', onPress: () => open('salary', { new_salary: String(x.salary || ''), effective_date: d.today, reason: '' }) },
                life && { icon: 'trending-up-outline', label: 'Promote', onPress: () => open('promote', { designation: x.designation, new_salary: '', effective_date: d.today, reason: '' }) },
                life && !x.confirmation_date && { icon: 'shield-checkmark-outline', label: 'Confirm appointment', onPress: () => open('confirm', { effective_date: d.today }) },
                life && d.can_transfer?.length && { icon: 'swap-horizontal-outline', label: 'Transfer to another branch', onPress: () => open('transfer', { branch_id: '', effective_date: d.today, reason: '' }) },
                canWrite(d, 'staff_delete') && { heading: 'Danger' },
                canWrite(d, 'staff_delete') && { icon: 'trash-outline', label: 'Delete this staff member', danger: true, onPress: async () => {
                  if (!(await confirm('Delete this staff member?', `${x.full_name}'s record, payslips and history will be removed.`, 'Delete'))) return;
                  const r = await act(d.urls.delete, {}); if (!r.ok) return notify('error', r.error); navigation.goBack();
                } },
            ]} />
          {banner}
          {x.contract_expiring ? <View style={[s.card, { backgroundColor: tbg('#fffbeb'), borderColor: tbd('#fde68a') }]}><Text style={{ color: tfg('#92400e') }}>Contract ends {x.contract_end} — {x.contract_days_left} days left.</Text></View> : null}
          <Seg value={tab} onChange={setTab} options={[{ value: 'about', label: 'About' }, { value: 'leave', label: 'Leave' }, { value: 'pay', label: 'Pay' }, { value: 'growth', label: 'Growth' }, { value: 'history', label: 'History' }]} />
          {tab === 'about' ? (
            <>
              <Text style={s.section}>Employment</Text>
              <View style={s.card}>
                <Fact label="Employed" value={x.date_employed ? `${x.date_employed} · ${x.years_of_service} yr${x.years_of_service === 1 ? '' : 's'} here` : ''} />
                <Fact label="Experience in total" value={x.total_experience_years ? `${x.total_experience_years} years` : ''} />
                <Fact label="Confirmed" value={x.confirmation_date || 'Not yet'} />
                <Fact label="Contract" value={x.contract_start || x.contract_end ? `${x.contract_start || '…'} – ${x.contract_end || '…'}` : ''} />
                <Fact label="Qualification" value={x.qualification} />
                <Fact label="Certifications" value={x.certifications} />
                {d.teaching_load ? <Fact label="Teaching load" value={typeof d.teaching_load === 'object' ? `${d.teaching_load.subjects ?? ''} subjects · ${d.teaching_load.classes ?? ''} classes` : String(d.teaching_load)} /> : null}
              </View>
              <Text style={s.section}>Personal</Text>
              <View style={s.card}>
                <Fact label="Gender" value={x.gender} />
                <Fact label="Date of birth" value={x.date_of_birth ? `${x.date_of_birth}${x.age ? ` · ${x.age} years` : ''}` : ''} />
                <Fact label="Phone" value={x.phone} />
                <Fact label="Email" value={x.email} />
                <Fact label="Address" value={x.address} />
                <Fact label="Blood group" value={x.blood_group} />
                <Fact label="Medical notes" value={x.medical_notes} />
              </View>
              {x.nok_name || x.emergency_name ? (
                <>
                  <Text style={s.section}>Next of kin and emergency</Text>
                  <View style={s.card}>
                    <Fact label="Next of kin" value={[x.nok_name, x.nok_relationship].filter(Boolean).join(' · ')} />
                    <Fact label="Next of kin phone" value={x.nok_phone} />
                    <Fact label="Emergency contact" value={x.emergency_name} />
                    <Fact label="Emergency phone" value={x.emergency_phone} />
                  </View>
                </>
              ) : null}
              <Text style={s.section}>Bank and statutory</Text>
              <View style={s.card}>
                <Fact label="Bank" value={x.bank_name} />
                <Fact label="Account number" value={x.account_number} />
                <Fact label="Account name" value={x.account_name} />
                <Fact label="Tax ID" value={x.tax_id} />
                <Fact label="Pension" value={[x.pension_provider, x.pension_pin].filter(Boolean).join(' · ')} />
              </View>
              {x.notes ? <><Text style={s.section}>Notes</Text><View style={s.card}><Text style={{ color: C.ink }}>{x.notes}</Text></View></> : null}
              <Text style={s.section}>Documents</Text>
              <View style={s.card}>
                {!d.documents?.length ? <Text style={{ color: C.muted }}>No documents yet.</Text> : d.documents.map((doc: any, i: number) => (
                  <Line key={doc.id} first={!i} lead={<IconDot name="document-text-outline" tint={doc.is_expired ? 'rose' : 'sky'} />}
                    title={doc.title} sub={[doc.doc_type, doc.size, doc.version > 1 ? `version ${doc.version}` : '', doc.expires_on ? `${doc.is_expired ? 'expired' : 'expires'} ${doc.expires_on}` : ''].filter(Boolean).join(' · ')}
                    right={<ActionMenu flat title={doc.title} items={[
                      doc.download_url && { icon: 'download-outline', label: 'Open', onPress: () => download(doc.download_url, doc.title) },
                      w && { icon: 'refresh-outline', label: 'Upload a new version', onPress: () => open('document', { title: doc.title, doc_type: doc.doc_type, replace_url: doc.replace_url }) },
                      w && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => del(doc.delete_url, 'this document') },
                    ]} />} />
                ))}
              </View>
            </>
          ) : null}
          {tab === 'leave' ? (
            <>
              <Text style={s.section}>Leave left this year</Text>
              <View style={s.card}>
                {(d.leave_balances || []).filter((b: any) => b.allowance || b.taken).map((b: any) => (
                  <View key={b.type} style={{ paddingVertical: 7 }}>
                    <View style={{ flexDirection: 'row', marginBottom: 4 }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{b.type}</Text>
                      <Text style={{ color: tfg(b.remaining <= 0 ? C.bad : C.muted) }}>{b.remaining} of {b.allowance} days left</Text>
                    </View>
                    <Meter value={b.taken} max={b.allowance || 1} color={tfg(b.remaining <= 0 ? '#ef4444' : undefined)} />
                  </View>
                ))}
              </View>
              <Text style={s.section}>Leave records</Text>
              <View style={s.card}>
                {!d.leaves?.length ? <Text style={{ color: C.muted }}>No leave recorded.</Text> : d.leaves.map((l: any, i: number) => (
                  <LeaveLine key={l.id} l={l} first={!i} d={d} run={run} del={del} />
                ))}
              </View>
              {canWrite(d, 'leave_create') ? <Button title="Record leave" icon="add" kind="soft" onPress={() => open('leave', { leave_type: 'Annual', start_date: d.today, end_date: d.today, reason: '' })} /> : null}
            </>
          ) : null}
          {tab === 'pay' ? (
            <>
              <Tiles hero items={[{ label: 'Monthly salary', value: naira(x.salary) }, { label: 'Deductions a month', value: naira(d.deductions?.total_monthly) }]} />
              <Text style={s.section}>Payslips</Text>
              <View style={s.card}>
                {!d.payslips?.length ? <Text style={{ color: C.muted }}>No payslips yet.</Text> : d.payslips.map((ps: any, i: number) => (
                  <Line key={ps.print_url} first={!i} title={ps.period} sub={`Basic ${naira(ps.basic)}${ps.allowances ? ` · allowances ${naira(ps.allowances)}` : ''}${ps.total_deductions ? ` · deductions ${naira(ps.total_deductions)}` : ''}`}
                    onPress={() => printPage(ps.print_url, 'Payslip')} right={<Text style={{ fontFamily: F.head, color: C.ink }}>{naira(ps.net)}</Text>} />
                ))}
              </View>
              <Text style={s.section}>Recurring deductions</Text>
              <View style={s.card}>
                {!d.deductions?.items?.length ? <Text style={{ color: C.muted }}>None set up. Add deduction types in HR settings.</Text> : d.deductions.items.map((it: any, i: number) => (
                  <Line key={it.name} first={!i} title={it.name} sub={`${it.assigned ? 'Set for this person' : 'School default'}${it.contributed ? ` · ${naira(it.contributed)} paid over ${it.months} month${it.months === 1 ? '' : 's'}` : ''}`}
                    onPress={canWrite(d, 'deductions_assign') && it.type_id ? () => open('deduction', { type_id: it.type_id, name: it.name, amount: it.assigned ? String(it.monthly) : '' }) : undefined}
                    right={<Text style={{ fontWeight: '700', color: C.ink }}>{naira(it.monthly)}</Text>} />
                ))}
              </View>
              <Text style={s.section}>{`ATTENDANCE · ${String(d.attendance_month)}`}</Text>
              <View style={s.card}>
                <StackBar parts={[{ label: 'Present', value: d.attendance_summary?.present || 0, color: tfg('#22c55e') }, { label: 'Late', value: d.attendance_summary?.late || 0, color: tfg('#f59e0b') },
                  { label: 'Absent', value: d.attendance_summary?.absent || 0, color: tfg('#ef4444') }, { label: 'Excused', value: d.attendance_summary?.excused || 0, color: tfg('#0ea5e9') }]} />
                {d.attendance_summary?.deduction ? <Text style={{ color: C.bad, marginTop: 8 }}>{naira(d.attendance_summary.deduction)} to be deducted for lateness and absence</Text> : null}
              </View>
              {d.late_breakdown?.days_late ? (
                <Panel icon="alarm-outline" title={`Late days · ${d.late_breakdown_label}`} sub={`${d.late_breakdown.total_minutes} minutes late in all · ${naira(d.late_rate)} a minute`}>
                  {d.late_breakdown.days.map((x2: any, i: number) => (
                    <Line key={x2.date} first={!i} title={x2.date_label || x2.date} sub={`In at ${x2.clock_in} · ${x2.minutes_late} min late`} right={<Text style={{ color: C.bad }}>{naira(x2.deduction)}</Text>} />
                  ))}
                </Panel>
              ) : null}
              {d.salary_history?.length ? (
                <>
                  <Text style={s.section}>Salary history</Text>
                  <View style={LIST_CARD}>
                    {d.salary_history.map((h: any, i: number) => (
                      <Line key={i} first={!i} title={`${naira(h.previous_salary)} → ${naira(h.new_salary)}`} sub={`${h.effective} · ${h.reason}`}
                        right={<Text style={{ color: tfg(h.change >= 0 ? C.good : C.bad), fontWeight: '700' }}>{h.change >= 0 ? '+' : ''}{naira(h.change)}</Text>} />
                    ))}
                  </View>
                </>
              ) : null}
            </>
          ) : null}
          {tab === 'growth' ? (
            <>
              <Text style={s.section}>Training</Text>
              <View style={s.card}>
                {!d.training?.length ? <Text style={{ color: C.muted }}>No training recorded.</Text> : d.training.map((t: any, i: number) => (
                  <Line key={t.id} first={!i} lead={<IconDot name="ribbon-outline" tint="violet" />} title={t.title}
                    sub={[t.kind, t.provider, t.dates, t.hours ? `${t.hours} hrs` : '', t.note].filter(Boolean).join(' · ')}
                    right={<ActionMenu flat title={t.title} items={[
                      t.certificate_url && { icon: 'download-outline', label: 'Certificate', onPress: () => download(t.certificate_url, 'Certificate') },
                      w && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => del(t.delete_url, 'this training record') },
                    ]} />} />
                ))}
              </View>
              {w ? <Button title="Add training" icon="add" kind="soft" onPress={() => open('training', { title: '', kind: 'Training', provider: '', start_date: d.today, hours: '', note: '' })} /> : null}
              <Text style={s.section}>Performance reviews</Text>
              <View style={s.card}>
                {!d.reviews?.length ? <Text style={{ color: C.muted }}>No reviews yet.</Text> : d.reviews.map((r: any, i: number) => (
                  <View key={r.id} style={{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.ink, fontWeight: '700' }}>{r.period}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{[r.review_date, r.reviewer && `by ${r.reviewer}`].filter(Boolean).join(' · ')}</Text>
                      </View>
                      {r.score != null ? <Pill text={`${r.score}/5${r.rating ? ` · ${r.rating}` : ''}`} tint={r.score >= 4 ? 'green' : r.score >= 3 ? 'amber' : 'rose'} /> : null}
                      {canWrite(d, 'reviews_edit') ? <Pressable onPress={() => del(r.delete_url, 'this review')} hitSlop={8} style={{ marginLeft: 8 }}><Icon name="trash-outline" size={18} color={C.faint} /></Pressable> : null}
                    </View>
                    {r.strengths ? <Text style={{ color: C.slate, marginTop: 6 }}><Text style={{ fontWeight: '700' }}>Strengths: </Text>{r.strengths}</Text> : null}
                    {r.improvements ? <Text style={{ color: C.slate, marginTop: 4 }}><Text style={{ fontWeight: '700' }}>To improve: </Text>{r.improvements}</Text> : null}
                    {r.comments ? <Text style={{ color: C.slate, marginTop: 4 }}>{r.comments}</Text> : null}
                  </View>
                ))}
              </View>
              {canWrite(d, 'reviews_edit') ? <Button title="Add a review" icon="add" kind="soft" onPress={() => open('review', { period: '', review_date: d.today, reviewer: '', score: '', strengths: '', improvements: '', comments: '' })} /> : null}
            </>
          ) : null}
          {tab === 'history' ? (
            <View style={LIST_CARD}>
              {(d.timeline || []).map((t: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ width: 10, height: 10, borderRadius: 5, marginTop: 5, marginRight: 12, backgroundColor: tbg(({ green: '#22c55e', blue: '#3b82f6', amber: '#f59e0b', red: '#ef4444', violet: '#8b5cf6' } as any)[t.tone] || '#94a3b8') }} />
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{t.title}</Text>
                    {t.detail ? <Text style={{ color: C.slate }}>{t.detail}</Text> : null}
                    <Text style={{ color: C.muted, fontSize: 12 }}>{t.date_label}</Text>
                  </View>
                </View>
              ))}
            </View>
          ) : null}

          <Sheet open={!!sheet} onClose={() => setSheet(null)} title={({ salary: 'Adjust salary', promote: 'Promote', confirm: 'Confirm appointment', transfer: 'Transfer', note: 'Add a note', training: 'Add training', review: 'Performance review', leave: 'Record leave', deduction: f.name || 'Deduction', document: f.replace_url ? 'New version' : 'Upload a document' } as any)[sheet || ''] || ''}>
            {sheet === 'salary' ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>Now {naira(x.salary)} a month.</Text>
                <Field label="New monthly salary (₦)" value={f.new_salary} keyboardType="decimal-pad" onChangeText={(v) => set('new_salary', v.replace(/[^\d.]/g, ''))} />
                <DateParts label="Takes effect" value={f.effective_date} onChange={(v) => set('effective_date', v)} toYear={new Date().getFullYear() + 1} />
                <Field label="Reason" value={f.reason} onChangeText={(v) => set('reason', v)} placeholder="e.g. Annual increment" />
                <Button title="Save" icon="checkmark" busy={busy} disabled={!f.new_salary} onPress={() => submit(d.urls.adjust_salary, f)} />
              </>
            ) : null}
            {sheet === 'promote' ? (
              <>
                <Field label="New title" value={f.designation} onChangeText={(v) => set('designation', v)} />
                <Field label="New monthly salary (₦, optional)" value={f.new_salary} keyboardType="decimal-pad" onChangeText={(v) => set('new_salary', v.replace(/[^\d.]/g, ''))} />
                <DateParts label="Takes effect" value={f.effective_date} onChange={(v) => set('effective_date', v)} toYear={new Date().getFullYear() + 1} />
                <Field label="Reason" value={f.reason} onChangeText={(v) => set('reason', v)} />
                <Button title="Promote" icon="trending-up-outline" busy={busy} disabled={!f.designation?.trim()} onPress={() => submit(d.urls.promote, f)} />
              </>
            ) : null}
            {sheet === 'confirm' ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>Marks {x.full_name}'s appointment as confirmed (end of probation).</Text>
                <DateParts label="Confirmed on" value={f.effective_date} onChange={(v) => set('effective_date', v)} />
                <Button title="Confirm appointment" icon="shield-checkmark-outline" busy={busy} onPress={() => submit(d.urls.confirm, f)} />
              </>
            ) : null}
            {sheet === 'transfer' ? (
              <>
                <Select label="Move to branch" value={f.branch_id} options={(d.can_transfer || []).map((b: any) => ({ value: b.id, label: b.name }))} onChange={(v) => set('branch_id', v)} />
                <DateParts label="Takes effect" value={f.effective_date} onChange={(v) => set('effective_date', v)} toYear={new Date().getFullYear() + 1} />
                <Field label="Reason" value={f.reason} onChangeText={(v) => set('reason', v)} />
                <Button title="Transfer" icon="swap-horizontal-outline" busy={busy} disabled={!f.branch_id} onPress={() => submit(d.urls.transfer, f)} />
              </>
            ) : null}
            {sheet === 'note' ? (
              <>
                <Field label="Title" value={f.title} onChangeText={(v) => set('title', v)} placeholder="e.g. Commendation, query, warning" />
                <Field label="Details" value={f.detail} onChangeText={(v) => set('detail', v)} multiline />
                <DateParts label="Date" value={f.effective_date} onChange={(v) => set('effective_date', v)} />
                <Button title="Add note" icon="checkmark" busy={busy} disabled={!f.title?.trim()} onPress={() => submit(d.urls.add_note, f)} />
              </>
            ) : null}
            {sheet === 'training' ? (
              <>
                <Field label="Title" value={f.title} onChangeText={(v) => set('title', v)} />
                <Text style={s.label}>Kind</Text>
                <ChoiceChips items={(d.training_kinds || []).map((k: string) => ({ value: k, label: k }))} value={f.kind} onChange={(v) => set('kind', v || 'Training')} />
                <F2 a={<Field label="Provider" value={f.provider} onChangeText={(v) => set('provider', v)} />} b={<Field label="Hours" value={f.hours} keyboardType="decimal-pad" onChangeText={(v) => set('hours', v.replace(/[^\d.]/g, ''))} />} />
                <DateParts label="Started" value={f.start_date} onChange={(v) => set('start_date', v)} />
                <DateParts label="Ended" value={f.end_date || ''} onChange={(v) => set('end_date', v)} />
                <Field label="Note" value={f.note} onChangeText={(v) => set('note', v)} multiline />
                <Button title="Add training" icon="checkmark" busy={busy} disabled={!f.title?.trim()} onPress={() => submit(d.urls.add_training, f)} />
              </>
            ) : null}
            {sheet === 'review' ? (
              <>
                <F2 a={<Field label="Period" value={f.period} onChangeText={(v) => set('period', v)} placeholder="e.g. 2026 Term 1" />} b={<Field label="Reviewer" value={f.reviewer} onChangeText={(v) => set('reviewer', v)} />} />
                <Text style={s.label}>Score (1 to 5)</Text>
                <ChoiceChips items={['1', '2', '3', '4', '5'].map((v) => ({ value: v, label: v }))} value={f.score} onChange={(v) => set('score', v)} />
                <DateParts label="Review date" value={f.review_date} onChange={(v) => set('review_date', v)} />
                <Field label="Strengths" value={f.strengths} onChangeText={(v) => set('strengths', v)} multiline />
                <Field label="To improve" value={f.improvements} onChangeText={(v) => set('improvements', v)} multiline />
                <Field label="Comments" value={f.comments} onChangeText={(v) => set('comments', v)} multiline />
                <Button title="Save review" icon="checkmark" busy={busy} disabled={!f.period?.trim()} onPress={() => submit(d.urls.add_review, f)} />
              </>
            ) : null}
            {sheet === 'leave' ? (
              <LeaveForm f={f} set={set} types={d.leave_types} busy={busy} onSave={() => submit(d.urls.add_leave, { ...f, staff_id: x.id })} />
            ) : null}
            {sheet === 'deduction' ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>Set what {x.full_name} pays each month. Leave it empty to use the school default.</Text>
                <Field label="Monthly amount (₦)" value={f.amount} keyboardType="decimal-pad" onChangeText={(v) => set('amount', v.replace(/[^\d.]/g, ''))} />
                <Button title="Save" icon="checkmark" busy={busy} onPress={() => submit(d.urls.save_deduction, { type_id: f.type_id, amount: f.amount })} />
              </>
            ) : null}
            {sheet === 'document' ? (
              <>
                <Field label="Title" value={f.title} onChangeText={(v) => set('title', v)} />
                <Select label="Type" value={f.doc_type} options={(d.doc_types || []).map((k: string) => ({ value: k, label: k }))} onChange={(v) => set('doc_type', v)} />
                <DateParts label="Expires (optional)" value={f.expires_on || ''} onChange={(v) => set('expires_on', v)} toYear={new Date().getFullYear() + 10} />
                <Button title={f.file ? f.file.name : 'Choose a file'} icon="attach-outline" kind="soft" onPress={pickDoc} style={{ marginBottom: 10 }} />
                <Button title="Upload" icon="cloud-upload-outline" busy={busy} disabled={!f.title?.trim() || !f.file} onPress={sendDoc} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

function LeaveForm({ f, set, types, busy, onSave, staff }: { f: any; set: (k: string, v: any) => void; types: string[]; busy: boolean; onSave: () => void; staff?: any[] }) {
  return (
    <>
      {staff ? <Select label="Staff member" value={f.staff_id} options={staff.map((x: any) => ({ value: x.id, label: x.full_name }))} onChange={(v) => set('staff_id', v)} /> : null}
      <Text style={s.label}>Type of leave</Text>
      <ChoiceChips items={(types || []).map((k) => ({ value: k, label: k }))} value={f.leave_type} onChange={(v) => set('leave_type', v || 'Annual')} />
      <DateParts label="From" value={f.start_date} onChange={(v) => set('start_date', v)} toYear={new Date().getFullYear() + 1} />
      <DateParts label="To" value={f.end_date} onChange={(v) => set('end_date', v)} toYear={new Date().getFullYear() + 1} />
      <Field label="Reason" value={f.reason} onChangeText={(v) => set('reason', v)} multiline />
      <Button title="Save" icon="checkmark" busy={busy} disabled={(staff && !f.staff_id) || !f.start_date || !f.end_date} onPress={onSave} />
    </>
  );
}

function LeaveLine({ l, first, d, run, del, onStaff }: { l: any; first?: boolean; d: any; run: any; del: any; onStaff?: () => void }) {
  return (
    <View style={{ paddingVertical: 10, borderTopWidth: first ? 0 : 1, borderTopColor: tbd('#f1f5f9') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Pressable style={{ flex: 1 }} disabled={!onStaff} onPress={onStaff}>
          <Text style={{ color: C.ink, fontWeight: '700' }}>{l.staff_name ? `${l.staff_name} · ` : ''}{l.leave_type}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>{l.dates} · {l.days} day{l.days === 1 ? '' : 's'}</Text>
        </Pressable>
        <Pill text={l.status} />
        <ActionMenu title="Leave" items={[
          canWrite(d, 'leave_approve') && l.status !== 'Approved' && { icon: 'checkmark-circle-outline', label: 'Approve', onPress: () => run(l.approve_url, { status: 'Approved' }) },
          canWrite(d, 'leave_approve') && l.status !== 'Rejected' && { icon: 'close-circle-outline', label: 'Reject', onPress: () => run(l.approve_url, { status: 'Rejected' }) },
          canWrite(d, 'leave_approve') && l.status !== 'Pending' && { icon: 'time-outline', label: 'Back to pending', onPress: () => run(l.approve_url, { status: 'Pending' }) },
          canWrite(d, 'leave_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => del(l.delete_url, 'this leave record') },
        ]} />
      </View>
    </View>
  );
}

/* ───────────────────────── Add / edit staff ───────────────────────── */

const STAFF_EMPTY = {
  first_name: '', surname: '', middle_name: '', gender: '', date_of_birth: '', phone: '', email: '', address: '', department_id: '', designation: '',
  staff_type: 'Teaching', employment_type: 'Full-time', date_employed: '', confirmation_date: '', contract_start: '', contract_end: '', status: 'Active',
  qualification: '', certifications: '', prior_experience_years: '', salary: '', nok_name: '', nok_phone: '', nok_relationship: '', emergency_name: '',
  emergency_phone: '', tax_id: '', pension_pin: '', pension_provider: '', blood_group: '', medical_notes: '', bank_name: '', account_number: '', account_name: '', notes: '',
};

export function HrStaffFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/staff/add');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d || f) return;
    const st = d.staff || {};
    const clean: any = {};
    Object.keys(STAFF_EMPTY).forEach((k) => { clean[k] = st[k] == null ? (STAFF_EMPTY as any)[k] : String(st[k]); });
    if (!clean.staff_type) clean.staff_type = 'Teaching';
    if (!clean.status) clean.status = 'Active';
    setF({ ...clean, create_user: false });
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const edit = d?.mode === 'edit';
  const save = async () => {
    if (!f.first_name.trim() || !f.surname.trim()) return notify('error', 'First name and surname are required.');
    setBusy(true);
    const r = await act(d.submit_url || route.params?.url || B + '/staff/add', f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    if (!edit && r.redirect) navigation.replace('HrStaffProfile', { url: r.redirect, name: `${f.surname} ${f.first_name}` }); else navigation.goBack();
  };
  const opt = (l: any[]) => (l || []).map((x: any) => (typeof x === 'object' ? { value: x.id, label: x.name } : { value: x, label: x }));
  return (
    <PageView p={p} footer={() => f ? (
      <SaveBar text={edit ? 'Edit staff member' : 'New staff member'} sub={edit ? `${f.surname} ${f.first_name}` : 'A staff ID is given on saving'}>
        <Button title={edit ? 'Save' : 'Add'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => f ? (
      <>
        <Head title={edit ? 'Edit staff member' : 'Add a staff member'} sub="Only the names are required" />
        {banner}
        <Text style={s.section}>Personal</Text>
        <View style={s.card}>
          <F2 a={<Field label="First name" value={f.first_name} onChangeText={(v) => set('first_name', v)} />} b={<Field label="Surname" value={f.surname} onChangeText={(v) => set('surname', v)} />} />
          <Field label="Middle name" value={f.middle_name} onChangeText={(v) => set('middle_name', v)} />
          <Text style={s.label}>Gender</Text>
          <ChoiceChips items={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} value={f.gender} onChange={(v) => set('gender', v)} />
          <DateParts label="Date of birth" value={f.date_of_birth} onChange={(v) => set('date_of_birth', v)} fromYear={1940} toYear={new Date().getFullYear() - 16} />
          <F2 a={<Field label="Phone" value={f.phone} onChangeText={(v) => set('phone', v)} keyboardType="phone-pad" />} b={<Field label="Email" value={f.email} onChangeText={(v) => set('email', v)} keyboardType="email-address" autoCapitalize="none" />} />
          <Field label="Home address" value={f.address} onChangeText={(v) => set('address', v)} multiline />
        </View>
        <Text style={s.section}>Job</Text>
        <View style={s.card}>
          <F2 a={<Select label="Department" value={f.department_id} blank="—" options={opt(d.departments)} onChange={(v) => set('department_id', v)} />}
            b={<Field label="Job title" value={f.designation} onChangeText={(v) => set('designation', v)} placeholder="e.g. Physics Teacher" />} />
          <Text style={s.label}>Staff type</Text>
          <ChoiceChips items={opt(d.staff_types)} value={f.staff_type} onChange={(v) => set('staff_type', v || 'Teaching')} />
          <F2 a={<Select label="Employment" value={f.employment_type} options={opt(d.employment_types)} onChange={(v) => set('employment_type', v)} />}
            b={<Select label="Status" value={f.status} options={opt(d.statuses)} onChange={(v) => set('status', v)} />} />
          <Field label="Monthly salary (₦)" value={f.salary} keyboardType="decimal-pad" onChangeText={(v) => set('salary', v.replace(/[^\d.]/g, ''))} />
          <DateParts label="Date employed" value={f.date_employed} onChange={(v) => set('date_employed', v)} />
          <DateParts label="Confirmed on" value={f.confirmation_date} onChange={(v) => set('confirmation_date', v)} />
          <DateParts label="Contract starts" value={f.contract_start} onChange={(v) => set('contract_start', v)} toYear={new Date().getFullYear() + 2} />
          <DateParts label="Contract ends" value={f.contract_end} onChange={(v) => set('contract_end', v)} toYear={new Date().getFullYear() + 10} />
        </View>
        <Text style={s.section}>Qualifications</Text>
        <View style={s.card}>
          <F2 a={<Field label="Highest qualification" value={f.qualification} onChangeText={(v) => set('qualification', v)} placeholder="e.g. B.Sc" />}
            b={<Field label="Years before joining" value={f.prior_experience_years} keyboardType="number-pad" onChangeText={(v) => set('prior_experience_years', v.replace(/\D/g, ''))} />} />
          <Field label="Certifications" value={f.certifications} onChangeText={(v) => set('certifications', v)} multiline placeholder="e.g. TRCN" />
        </View>
        <Text style={s.section}>Next of kin and emergency</Text>
        <View style={s.card}>
          <F2 a={<Field label="Next of kin" value={f.nok_name} onChangeText={(v) => set('nok_name', v)} />} b={<Field label="Relationship" value={f.nok_relationship} onChangeText={(v) => set('nok_relationship', v)} />} />
          <Field label="Next of kin phone" value={f.nok_phone} onChangeText={(v) => set('nok_phone', v)} keyboardType="phone-pad" />
          <F2 a={<Field label="Emergency contact" value={f.emergency_name} onChangeText={(v) => set('emergency_name', v)} />} b={<Field label="Emergency phone" value={f.emergency_phone} onChangeText={(v) => set('emergency_phone', v)} keyboardType="phone-pad" />} />
        </View>
        <Text style={s.section}>Bank and statutory</Text>
        <View style={s.card}>
          <Field label="Bank" value={f.bank_name} onChangeText={(v) => set('bank_name', v)} />
          <F2 a={<Field label="Account number" value={f.account_number} onChangeText={(v) => set('account_number', v.replace(/\D/g, ''))} keyboardType="number-pad" />} b={<Field label="Account name" value={f.account_name} onChangeText={(v) => set('account_name', v)} />} />
          <Field label="Tax ID" value={f.tax_id} onChangeText={(v) => set('tax_id', v)} />
          <F2 a={<Field label="Pension provider" value={f.pension_provider} onChangeText={(v) => set('pension_provider', v)} />} b={<Field label="Pension PIN" value={f.pension_pin} onChangeText={(v) => set('pension_pin', v)} />} />
        </View>
        <Text style={s.section}>Health and notes</Text>
        <View style={s.card}>
          <Select label="Blood group" value={f.blood_group} blank="—" options={opt(d.blood_groups)} onChange={(v) => set('blood_group', v)} />
          <Field label="Medical notes" value={f.medical_notes} onChangeText={(v) => set('medical_notes', v)} multiline />
          <Field label="Other notes" value={f.notes} onChangeText={(v) => set('notes', v)} multiline />
        </View>
        {!edit ? (
          <View style={s.card}>
            <Check label="Also give them a login" sub="Creates a staff account they can sign in with" value={!!f.create_user} onChange={(v) => set('create_user', v)} />
          </View>
        ) : null}
      </>
    ) : null}</PageView>
  );
}

/* ───────────────────────── Attendance ───────────────────────── */

const ATT_COL: Record<string, string> = { Present: '#22c55e', Late: '#f59e0b', Absent: '#ef4444', Excused: '#0ea5e9' };

export function HrAttendanceScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/attendance');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [rows, setRows] = useState<Record<number, { status: string; clock: string }>>({});
  const [busy, setBusy] = useState(false);
  const [qr, setQr] = useState(false);
  useEffect(() => {
    if (!d) return;
    const m: any = {};
    (d.rows || []).forEach((r: any) => { m[r.id] = { status: r.status || 'Present', clock: r.clock_in || '' }; });
    setRows(m);
  }, [d]);
  const save = async () => {
    setBusy(true);
    const fields: any = { date: d.day, staff_id: (d.rows || []).map((r: any) => r.id) };
    (d.rows || []).forEach((r: any) => { fields[`status_${r.id}`] = rows[r.id]?.status; fields[`clock_${r.id}`] = rows[r.id]?.clock || ''; });
    const r = await act(d.save_url, fields);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    notify('success', r.message || 'Attendance saved.'); p.refresh();
  };
  const all = (st: string) => { const m: any = {}; Object.keys(rows).forEach((k) => { m[k] = { ...rows[Number(k)], status: st }; }); setRows(m); };
  const shift = (n: number) => { const t = new Date(d.day + 'T12:00:00'); t.setDate(t.getDate() + n); p.go({ date: t.toISOString().slice(0, 10) }); };
  const w = canWrite(d, 'attendance_mark');
  return (
    <PageView p={p} footer={() => d && w && d.rows?.length ? (
      <SaveBar text={d.day_label} sub={`${d.rows.length} staff`}>
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const sm = d.summary || {};
      return (
        <>
          <Head title="Staff attendance" sub={`Resumption ${d.settings?.late_time || ''}`}
            right={<ActionMenu items={[
              canWrite(d, 'attendance_qr') && { icon: 'qr-code-outline', label: 'Show check-in QR code', onPress: () => setQr(true) },
              w && { heading: 'Mark everyone' },
              w && { icon: 'checkmark-done-outline', label: 'All present', onPress: () => all('Present') },
              w && { icon: 'close-outline', label: 'All absent', onPress: () => all('Absent') },
              { icon: 'settings-outline', label: 'Lateness and deductions', onPress: () => navigation.navigate('HrSettings', { url: d.settings_url }) },
            ]} />} />
          <HrNav navigation={navigation} here="attendance" nav={d.nav} />
          {banner}
          <View style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }]}>
            <Pressable accessibilityLabel="Previous day" onPress={() => shift(-1)} hitSlop={10} style={{ padding: 6 }}><Icon name="chevron-back" size={22} color={C.brand} /></Pressable>
            <Text style={{ flex: 1, textAlign: 'center', fontWeight: '700', color: C.ink }}>{d.day_label}</Text>
            <Pressable accessibilityLabel="Next day" onPress={() => shift(1)} hitSlop={10} style={{ padding: 6 }}><Icon name="chevron-forward" size={22} color={C.brand} /></Pressable>
          </View>
          <Select label="Department" value={d.dept_id} blank="All departments" options={(d.departments || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ department_id: v })} />
          <Tiles hero items={[{ label: 'Present', value: sm.present ?? 0, tone: 'good' }, { label: 'Late', value: sm.late ?? 0, tone: sm.late ? 'mid' : '' },
            { label: 'Absent', value: sm.absent ?? 0, tone: sm.absent ? 'bad' : '' }, { label: 'Deductions', value: naira(sm.deduction) }]} />
          {!d.rows?.length ? <Blank icon="people-outline" title="No staff to mark" text="Add staff in the directory first." /> : (
            <View style={LIST_CARD}>
              {d.rows.map((r: any, i: number) => {
                const v = rows[r.id] || { status: 'Present', clock: '' };
                return (
                  <View key={r.id} style={{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                      <Avatar name={r.full_name} size={32} />
                      <View style={{ flex: 1, marginLeft: 8 }}>
                        <Text style={{ color: C.ink, fontWeight: '700' }}>{r.full_name}</Text>
                        <Text style={{ color: C.muted, fontSize: 12 }}>{[r.designation, r.marked ? (r.minutes_late ? `${r.minutes_late} min late` : 'Marked') : 'Not marked yet', r.deduction ? naira(r.deduction) : ''].filter(Boolean).join(' · ')}</Text>
                      </View>
                    </View>
                    <View style={{ flexDirection: 'row', gap: 6, alignItems: 'center' }}>
                      {(d.att_statuses || []).map((st: string) => {
                        const on = v.status === st;
                        return (
                          <Pressable key={st} disabled={!w} accessibilityRole="radio" accessibilityState={{ checked: on }} onPress={() => setRows({ ...rows, [r.id]: { ...v, status: st } })}
                            style={{ flex: 1, paddingVertical: 7, borderRadius: 9, alignItems: 'center', backgroundColor: tbg(on ? ATT_COL[st] : '#fff'), borderWidth: 1, borderColor: tbd(on ? ATT_COL[st] : C.line) }}>
                            <Text style={{ fontSize: 12, fontWeight: '700', color: (on ? C.bg : C.slate) }}>{st}</Text>
                          </Pressable>
                        );
                      })}
                    </View>
                    {w && (v.status === 'Present' || v.status === 'Late') ? (
                      <Field label="Time in (HH:MM)" value={v.clock} placeholder={d.settings?.late_time} keyboardType="numbers-and-punctuation"
                        onChangeText={(t) => setRows({ ...rows, [r.id]: { ...v, clock: t.replace(/[^\d:]/g, '').slice(0, 5) } })} />
                    ) : null}
                  </View>
                );
              })}
            </View>
          )}
          <QrSheet open={qr} onClose={() => setQr(false)} url={d.qr_url} />
        </>
      );
    }}</PageView>
  );
}

function QrSheet({ open, onClose, url }: { open: boolean; onClose: () => void; url: string }) {
  const [d, setD] = useState<any>(null);
  useEffect(() => {
    if (!open || !url) return;
    api.site<any>(url).then(setD).catch(() => setD({ error: true }));
  }, [open, url]);
  return (
    <Sheet open={open} title="Self check-in QR" onClose={onClose}>
      {!d ? <Text style={{ color: C.muted }}>Loading…</Text> : d.error ? <Text style={{ color: C.bad }}>Could not load the code.</Text> : (
        <View style={{ alignItems: 'center' }}>
          <Text style={{ color: C.muted, marginBottom: 10, textAlign: 'center' }}>Staff scan this with their phone to clock in for {d.today_label}. It changes every day.</Text>
          <View style={{ backgroundColor: tbg('#fff'), padding: 10, borderRadius: 12 }}>
            <Image source={{ uri: d.qr }} style={{ width: 240, height: 240 }} resizeMode="contain" accessibilityLabel="Check-in QR code" />
          </View>
        </View>
      )}
    </Sheet>
  );
}

/* ───────────────────────── Leave ───────────────────────── */

export function HrLeaveScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/leave');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const del = async (url: string, what: string) => { if (await confirm(`Delete ${what}?`, 'This cannot be undone.', 'Delete')) run(url, {}); };
  return (
    <PageView p={p}>{() => {
      const counts: Record<string, number> = {};
      (d.leaves || []).forEach((l: any) => { counts[l.status] = (counts[l.status] || 0) + 1; });
      const onNow = (d.leaves || []).filter((l: any) => l.status === 'Approved' && l.start <= d.today && l.end >= d.today);
      return (
        <>
          <Head title="Leave" sub="Requests, approvals and who is away"
            right={canWrite(d, 'leave_create') ? <Button title="Record" icon="add" kind="soft" style={{ minHeight: 40 }}
              onPress={() => setF({ staff_id: '', leave_type: 'Annual', start_date: d.today, end_date: d.today, reason: '' })} /> : null} />
          <HrNav navigation={navigation} here="leave" nav={d.nav} />
          {banner}
          <Seg value={d.status || ''} onChange={(v) => p.go({ status: v })}
            options={[{ value: '', label: 'All' }, { value: 'Pending', label: 'Pending' }, { value: 'Approved', label: 'Approved' }, { value: 'Rejected', label: 'Rejected' }]} />
          {onNow.length && !d.status ? (
            <Panel icon="airplane-outline" title="Away today">
              {onNow.map((l: any, i: number) => <Line key={l.id} first={!i} title={l.staff_name} sub={`${l.leave_type} · back after ${l.dates.split('–')[1]?.trim()}`} onPress={() => staffOpen(navigation, l.staff_url, l.staff_name)} />)}
            </Panel>
          ) : null}
          {!d.leaves?.length ? <Blank icon="airplane-outline" title="No leave here" text={d.status ? `Nothing ${d.status.toLowerCase()}.` : 'Leave you record or staff request shows here.'} /> : (
            <View style={LIST_CARD}>
              {d.leaves.map((l: any, i: number) => <LeaveLine key={l.id} l={l} first={!i} d={d} run={run} del={del} onStaff={() => staffOpen(navigation, l.staff_url, l.staff_name)} />)}
            </View>
          )}
          <Sheet open={!!f} title="Record leave" onClose={() => setF(null)}>
            {f ? <LeaveForm f={f} set={(k, v) => setF({ ...f, [k]: v })} types={d.leave_types} staff={d.staff} busy={busy}
              onSave={async () => { setBusy(true); const r = await run(d.add_url, f); setBusy(false); if (r) setF(null); }} /> : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Departments ───────────────────────── */

export function HrDepartmentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/departments');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Departments" sub={`${(d.departments || []).length} departments${d.unassigned ? ` · ${d.unassigned} staff in none` : ''}`}
          right={canWrite(d, 'departments_create') ? <Button title="Add" icon="add" kind="soft" style={{ minHeight: 40 }} onPress={() => setF({ name: '', is_active: true })} /> : null} />
        <HrNav navigation={navigation} here="departments" nav={d.nav} />
        {banner}
        <View style={LIST_CARD}>
          {(d.departments || []).map((x: any, i: number) => (
            <Line key={x.id} first={!i} lead={<IconDot name="business-outline" tint={x.is_active ? 'indigo' : 'slate'} />} title={x.name}
              sub={`${x.count} staff${x.is_active ? '' : ' · inactive'}`}
              right={<ActionMenu flat title={x.name} items={[
                { icon: 'people-outline', label: 'See staff', onPress: () => navigation.navigate('HrStaff', { url: x.staff_url }) },
                canWrite(d, 'departments_edit') && { icon: 'create-outline', label: 'Rename / deactivate', onPress: () => setF({ ...x }) },
                canWrite(d, 'departments_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => {
                  if (await confirm(`Delete ${x.name}?`, x.count ? `Its ${x.count} staff will have no department.` : 'This cannot be undone.', 'Delete')) run(x.delete_url, {});
                } },
              ]} />} />
          ))}
        </View>
        <Sheet open={!!f} title={f?.id ? 'Edit department' : 'New department'} onClose={() => setF(null)}>
          {f ? (
            <>
              <Field label="Name" value={f.name} onChangeText={(v) => setF({ ...f, name: v })} />
              {f.id ? <Check label="Active" sub="Inactive departments are hidden from forms" value={!!f.is_active} onChange={(v) => setF({ ...f, is_active: v })} /> : null}
              <Button title="Save" icon="checkmark" disabled={!f.name.trim()} onPress={async () => {
                const r = await run(f.id ? f.edit_url : d.add_url, f.id ? { name: f.name, is_active: f.is_active } : { name: f.name });
                if (r) setF(null);
              }} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Payroll ───────────────────────── */

export function HrPayrollScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/payroll');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const create = async () => {
    setBusy(true);
    const r = await act(d.create_url, f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setF(null);
    if (r.redirect) navigation.navigate('HrPayrollRun', { url: r.redirect }); else { notify('success', r.message); p.refresh(); }
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Payroll" sub="Monthly salary runs and payslips"
          right={canWrite(d, 'payroll_create') ? <Button title="New run" icon="add" kind="soft" style={{ minHeight: 40 }} onPress={() => setF({ month: d.cur_month, year: d.cur_year })} /> : null} />
        <HrNav navigation={navigation} here="payroll" nav={d.nav} />
        {banner}
        {!d.rows?.length ? (
          <Blank icon="cash-outline" title="No payroll yet" text="Start a run for a month: a payslip is made for every active staff member from their salary, deductions, loans and attendance.">
            {canWrite(d, 'payroll_create') ? <Button title="Start this month's payroll" icon="add" onPress={() => setF({ month: d.cur_month, year: d.cur_year })} /> : null}
          </Blank>
        ) : (
          <>
            {d.rows.length > 1 ? (
              <Panel icon="trending-up-outline" title="Payroll by month">
                <HBars rows={[...d.rows].slice(0, 12)} max="auto" label={(r: any) => r.period_label.split(' · ')[0]} value={(r: any) => r.total} sub={(r: any) => naira(r.total)} />
              </Panel>
            ) : null}
            <View style={LIST_CARD}>
              {d.rows.map((r: any, i: number) => (
                <Line key={r.id} first={!i} lead={<IconDot name="cash-outline" tint={r.status === 'Paid' ? 'green' : r.status === 'Finalized' ? 'sky' : 'slate'} />}
                  title={r.period_label} sub={`${r.count} payslip${r.count === 1 ? '' : 's'} · ${naira(r.total)}`}
                  onPress={() => navigation.navigate('HrPayrollRun', { url: r.url })} right={<Pill text={r.status} />} />
              ))}
            </View>
          </>
        )}
        <Sheet open={!!f} title="New payroll run" onClose={() => setF(null)}>
          {f ? (
            <>
              <F2 a={<Select label="Month" value={f.month} options={(d.months || []).map((m: any) => ({ value: m.value, label: m.name }))} onChange={(v) => setF({ ...f, month: v })} />}
                b={<Select label="Year" value={f.year} options={[d.cur_year - 1, d.cur_year, d.cur_year + 1].map((y: number) => ({ value: y, label: String(y) }))} onChange={(v) => setF({ ...f, year: v })} />} />
              <Text style={{ color: C.muted, marginBottom: 10 }}>Payslips are made as drafts — check and adjust them before you finalize.</Text>
              <Button title="Generate payslips" icon="flash-outline" busy={busy} onPress={create} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

export function HrPayrollRunScreen({ navigation, route }: any) {
  const p = useSite(route.params.url);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [slip, setSlip] = useState<any>(null);
  const [fin, setFin] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const r = d.run;
      const draft = r.status === 'Draft';
      const tot = (d.slips || []).reduce((a: any, x: any) => ({ basic: a.basic + (x.basic || 0), allow: a.allow + (x.allowances || 0), ded: a.ded + (x.total_deductions || 0) }), { basic: 0, allow: 0, ded: 0 });
      return (
        <>
          <Head title={r.period_label} sub={`${r.branch_name ? r.branch_name + ' · ' : ''}${(d.slips || []).length} payslips`}
            right={<ActionMenu items={[
              draft && canWrite(d, 'payroll_edit') && { icon: 'sync-outline', label: 'Refresh deductions and loans', onPress: () => run(d.urls.sync_deductions, {}) },
              draft && canWrite(d, 'payroll_finalize') && { icon: 'lock-closed-outline', label: 'Finalize', onPress: () => setFin({ post_expense: true }) },
              r.status === 'Finalized' && canWrite(d, 'payroll_finalize') && { icon: 'checkmark-done-outline', label: 'Mark as paid', onPress: async () => {
                if (await confirm('Mark as paid?', 'Records that salaries for this month have gone out.', 'Mark paid')) run(d.urls.mark_paid, {});
              } },
              canWrite(d, 'payroll_delete') && { icon: 'trash-outline', label: 'Delete this run', danger: true, onPress: async () => {
                if (!(await confirm('Delete this payroll run?', 'All its payslips are removed.', 'Delete'))) return;
                const x = await act(d.urls.delete, {}); if (!x.ok) return notify('error', x.error); navigation.goBack();
              } },
            ]} />} />
          {banner}
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10, gap: 8 }}>
            <Pill text={r.status} />
            {r.posted_expense_id ? <Pill text="Posted to expenses" tint="sky" /> : null}
          </View>
          <Tiles hero items={[{ label: 'Net pay', value: naira(d.total) }, { label: 'Basic', value: naira(tot.basic) },
            { label: 'Allowances', value: naira(tot.allow) }, { label: 'Deductions', value: naira(tot.ded), tone: tot.ded ? 'bad' : '' }]} />
          {draft ? <Text style={{ color: C.muted, marginBottom: 8 }}>Draft — tap a payslip to change its basic, allowances or other deductions.</Text> : null}
          <View style={LIST_CARD}>
            {(d.slips || []).map((x: any, i: number) => (
              <Pressable key={x.id} onPress={() => (draft && canWrite(d, 'payroll_edit') ? setSlip({ ...x, basic: String(x.basic ?? ''), allowances: String(x.allowances ?? ''), deductions: String(x.deductions ?? '') }) : printPage(x.print_url, 'Payslip'))}
                style={({ pressed }) => [{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <Avatar name={x.staff_name} size={34} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{x.staff_name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12 }}>
                      {[`Basic ${naira(x.basic)}`, x.allowances ? `+${naira(x.allowances)}` : '', x.total_deductions ? `−${naira(x.total_deductions)}` : ''].filter(Boolean).join(' · ')}
                    </Text>
                  </View>
                  <Text style={{ fontFamily: F.head, color: C.ink, fontSize: 15 }}>{naira(x.net)}</Text>
                </View>
                {(x.items || []).length || x.attendance_deduction ? (
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6, marginLeft: 44, gap: 4 }}>
                    {(x.items || []).map((it: any, k: number) => <Pill key={k} text={`${it.name || it.label} ${naira(it.amount)}`} tint="slate" />)}
                    {x.attendance_deduction ? <Pill text={`Lateness/absence ${naira(x.attendance_deduction)}`} tint="amber" /> : null}
                  </View>
                ) : null}
              </Pressable>
            ))}
          </View>
          <Sheet open={!!slip} title={slip?.staff_name || 'Payslip'} onClose={() => setSlip(null)}>
            {slip ? (
              <>
                <Field label="Basic (₦)" value={slip.basic} keyboardType="decimal-pad" onChangeText={(v) => setSlip({ ...slip, basic: v.replace(/[^\d.]/g, '') })} />
                <Field label="Allowances (₦)" value={slip.allowances} keyboardType="decimal-pad" onChangeText={(v) => setSlip({ ...slip, allowances: v.replace(/[^\d.]/g, '') })} />
                <Field label="Other deductions (₦)" value={slip.deductions} keyboardType="decimal-pad" onChangeText={(v) => setSlip({ ...slip, deductions: v.replace(/[^\d.]/g, '') })} />
                <Text style={{ color: C.muted, marginBottom: 10 }}>Recurring deductions, loans and lateness are added on top automatically.</Text>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Button title="Print" icon="print-outline" kind="soft" style={{ flex: 1 }} onPress={() => printPage(slip.print_url, 'Payslip')} />
                  <Button title="Save" icon="checkmark" style={{ flex: 1 }} onPress={async () => { const x = await run(slip.edit_url, { basic: slip.basic, allowances: slip.allowances, deductions: slip.deductions }); if (x) setSlip(null); }} />
                </View>
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!fin} title="Finalize payroll" onClose={() => setFin(null)}>
            {fin ? (
              <>
                <Text style={{ color: C.ink, marginBottom: 10 }}>Payslips can't be changed once finalized. Staff loan repayments for this month are booked.</Text>
                <Check label="Post the total to Finance as an expense" sub={`${naira(d.total)} under salaries`} value={!!fin.post_expense} onChange={(v) => setFin({ post_expense: v })} />
                <Button title="Finalize" icon="lock-closed-outline" onPress={async () => { const x = await run(d.urls.finalize, fin.post_expense ? { post_expense: true } : {}); if (x) setFin(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Staff loans ───────────────────────── */

export function HrLoansScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/loans');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [cfg, setCfg] = useState<any>(null);
  const [tab, setTab] = useState('');
  return (
    <PageView p={p}>{() => {
      const loans = d.loans || [];
      const active = loans.filter((l: any) => l.status === 'active');
      const pending = loans.filter((l: any) => l.status === 'pending');
      const shown = tab ? loans.filter((l: any) => l.status === tab) : loans;
      const c = d.cfg || {};
      return (
        <>
          <Head title="Staff loans" sub={`${c.rate}% ${c.method} interest · ${c.guarantors_required} guarantors`}
            right={<ActionMenu items={[
              c.enabled && canWrite(d, 'loans_create') && { icon: 'add-circle-outline', label: 'New loan', onPress: () => navigation.navigate('HrLoanNew', {}) },
              canWrite(d, 'loans_settings') && { icon: 'settings-outline', label: 'Loan settings', onPress: () => setCfg({ ...c, rate: String(c.rate), guarantors_required: String(c.guarantors_required) }) },
            ]} />} />
          <HrNav navigation={navigation} here="loans" />
          {banner}
          {!c.enabled ? <View style={[s.card, { backgroundColor: tbg('#fffbeb'), borderColor: tbd('#fde68a') }]}><Text style={{ color: tfg('#92400e') }}>Staff loans are switched off. Turn them on in loan settings.</Text></View> : null}
          <Tiles hero items={[{ label: 'Owed to the school', value: naira(active.reduce((a: number, l: any) => a + (l.outstanding || 0), 0)), sub: `${active.length} active` },
            { label: 'Waiting for guarantors', value: pending.length, tone: pending.length ? 'mid' : '' },
            { label: 'Repaid so far', value: naira(loans.reduce((a: number, l: any) => a + (l.amount_repaid || 0), 0)) },
            { label: 'Fully repaid', value: loans.filter((l: any) => l.status === 'paid').length, tone: 'good' }]} />
          <Seg value={tab} onChange={setTab} options={[{ value: '', label: 'All' }, { value: 'pending', label: 'Pending' }, { value: 'active', label: 'Active' }, { value: 'paid', label: 'Repaid' }]} />
          {!shown.length ? <Blank icon="wallet-outline" title="No loans here" text="Loans you record appear here with what's still owed.">
            {c.enabled && canWrite(d, 'loans_create') ? <Button title="New loan" icon="add" onPress={() => navigation.navigate('HrLoanNew', {})} /> : null}
          </Blank> : (
            <View style={LIST_CARD}>
              {shown.map((l: any, i: number) => (
                <Pressable key={l.id} onPress={() => navigation.navigate('HrLoan', { url: l.url })} style={({ pressed }) => [{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Avatar name={l.staff_name} size={36} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{l.staff_name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{naira(l.principal)} · {naira(l.monthly_amount)}/month{l.purpose ? ` · ${l.purpose}` : ''}</Text>
                    </View>
                    <View style={{ alignItems: 'flex-end' }}>
                      <Pill text={l.status} />
                      {l.status === 'active' ? <Text style={{ color: C.ink, fontWeight: '700', marginTop: 4 }}>{naira(l.outstanding)} left</Text> : null}
                    </View>
                  </View>
                  {l.status === 'active' ? <View style={{ marginTop: 8, marginLeft: 46 }}><Meter value={l.amount_repaid} max={l.total_repayable || 1} /></View> : null}
                </Pressable>
              ))}
            </View>
          )}
          <Sheet open={!!cfg} title="Loan settings" onClose={() => setCfg(null)}>
            {cfg ? (
              <>
                <Check label="Staff loans are on" value={!!cfg.enabled} onChange={(v) => setCfg({ ...cfg, enabled: v })} />
                <Text style={s.label}>Interest</Text>
                <ChoiceChips items={[{ value: 'flat', label: 'Flat' }, { value: 'reducing', label: 'Reducing balance' }]} value={cfg.method} onChange={(v) => setCfg({ ...cfg, method: v || 'flat' })} />
                <F2 a={<Field label="Rate (%)" value={cfg.rate} keyboardType="decimal-pad" onChangeText={(v) => setCfg({ ...cfg, rate: v.replace(/[^\d.]/g, '') })} />}
                  b={<Field label="Guarantors needed" value={cfg.guarantors_required} keyboardType="number-pad" onChangeText={(v) => setCfg({ ...cfg, guarantors_required: v.replace(/\D/g, '') })} />} />
                <Button title="Save" icon="checkmark" onPress={async () => { const x = await run(d.urls.settings, { enabled: !!cfg.enabled, method: cfg.method, rate: cfg.rate, guarantors_required: cfg.guarantors_required }); if (x) setCfg(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function HrLoanScreen({ navigation, route }: any) {
  const p = useSite(route.params.url);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [pay, setPay] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const l = d.loan;
      const m = canWrite(d, 'loans_manage');
      const ok = (l.guarantors || []).filter((g: any) => g.status === 'approved').length;
      return (
        <>
          <Head title={l.staff_name} sub={`Loan taken ${l.date_taken}${l.purpose ? ` · ${l.purpose}` : ''}`}
            right={<ActionMenu items={[
              m && l.status === 'active' && { icon: 'cash-outline', label: 'Record a repayment', onPress: () => setPay({ amount: String(l.monthly_amount || ''), note: '' }) },
              m && (l.status === 'pending' || l.status === 'active') && !l.amount_repaid && { icon: 'close-circle-outline', label: 'Cancel this loan', danger: true, onPress: async () => {
                if (await confirm('Cancel this loan?', 'It will no longer be deducted from salary.', 'Cancel loan')) run(l.urls.cancel, {});
              } },
            ]} />} />
          {banner}
          <View style={[s.card, { paddingVertical: 16 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
              <Text style={{ flex: 1, color: C.muted }}>Outstanding</Text><Pill text={l.status} />
            </View>
            <Text style={{ fontFamily: F.head, fontSize: 30, color: C.ink }}>{naira(l.outstanding)}</Text>
            <View style={{ marginTop: 10 }}><Meter value={l.amount_repaid} max={l.total_repayable || 1} /></View>
            <Text style={{ color: C.muted, marginTop: 6 }}>{naira(l.amount_repaid)} of {naira(l.total_repayable)} repaid · due by {l.deadline}</Text>
          </View>
          <View style={s.card}>
            <InfoLine label="Borrowed" value={naira(l.principal)} copy={false} />
            <InfoLine label="Interest" value={`${naira(l.total_interest)} (${l.interest_rate}% ${l.interest_method})`} copy={false} />
            <InfoLine label="Repaid from salary" value={`${naira(l.monthly_amount)} a month for ${l.months} months`} copy={false} />
            {l.branch_name ? <InfoLine label="Branch" value={l.branch_name} copy={false} /> : null}
          </View>
          {(l.guarantors || []).length ? (
            <Panel icon="people-outline" title="Guarantors" sub={l.status === 'pending' ? `${ok} of ${l.guarantors.length} approved — paid out once all approve` : undefined}>
              {l.guarantors.map((g: any, i: number) => (
                <View key={g.staff_id} style={{ paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Avatar name={g.name} size={32} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{g.name}</Text>
                      {g.acted_at ? <Text style={{ color: C.muted, fontSize: 12 }}>{cap(g.status)} {g.acted_at}{g.acted_by ? ` by ${g.acted_by}` : ''}</Text> : null}
                    </View>
                    <Pill text={g.status} />
                  </View>
                  {m && l.status === 'pending' && g.status === 'pending' ? (
                    <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                      <Button title="Approve" icon="checkmark" kind="soft" style={{ flex: 1, minHeight: 38 }} onPress={() => run(g.act_url, { action: 'approve' })} />
                      <Button title="Decline" icon="close" kind="ghost" style={{ flex: 1, minHeight: 38 }} onPress={() => run(g.act_url, { action: 'decline' })} />
                    </View>
                  ) : null}
                </View>
              ))}
            </Panel>
          ) : null}
          <Panel icon="receipt-outline" title="Repayments">
            {!l.repayments?.length ? <Text style={{ color: C.muted }}>None yet. Repayments are taken from payroll each month.</Text> : l.repayments.map((r: any, i: number) => (
              <Line key={i} first={!i} title={naira(r.amount)} sub={`${r.date} · ${r.source === 'payroll' ? 'From salary' : 'Paid in'}${r.note ? ` · ${r.note}` : ''}`} />
            ))}
          </Panel>
          <Sheet open={!!pay} title="Record a repayment" onClose={() => setPay(null)}>
            {pay ? (
              <>
                <Field label="Amount (₦)" value={pay.amount} keyboardType="decimal-pad" onChangeText={(v) => setPay({ ...pay, amount: v.replace(/[^\d.]/g, '') })} />
                <Field label="Note" value={pay.note} onChangeText={(v) => setPay({ ...pay, note: v })} placeholder="Manual repayment" />
                <Button title="Record" icon="checkmark" disabled={!Number(pay.amount)} onPress={async () => { const x = await run(l.urls.repay, pay); if (x) setPay(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function HrLoanNewScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/loans/new');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [f, setF] = useState<any>({ staff_id: '', principal: '', monthly_amount: '', purpose: '', guarantor_ids: [], opening: false, months: '', total_repayable: '', months_paid: '', date_taken: '' });
  const [busy, setBusy] = useState(false);
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const save = async () => {
    setBusy(true);
    const r = await act(B + '/loans/new', f.opening ? { ...f, guarantor_ids: [] } : { ...f, opening: false });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    if (r.redirect) navigation.replace('HrLoan', { url: r.redirect }); else navigation.goBack();
  };
  return (
    <PageView p={p} footer={() => d ? (
      <SaveBar text={f.opening ? 'Existing loan' : 'New loan'} sub={f.opening ? 'Recorded as already paid out' : 'Paid out once guarantors approve'}>
        <Button title="Save" icon="checkmark" busy={busy} disabled={!f.staff_id || !Number(f.principal)} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const c = d.cfg || {};
      const staff = (d.staff || []).map((x: any) => ({ value: String(x.id), label: x.full_name || x.name }));
      const est = Number(f.principal) ? Number(f.principal) * (1 + (c.rate || 0) / 100) : 0;
      return (
        <>
          <Head title="New staff loan" sub={`${c.rate}% ${c.method} interest · due by November`} />
          {banner}
          <View style={s.card}>
            <Check label="This loan was taken before we started using the system" sub="Record it as active, with months already repaid" value={f.opening} onChange={(v) => set('opening', v)} />
          </View>
          <View style={s.card}>
            <Select label="Staff member" value={f.staff_id} options={staff} onChange={(v) => setF({ ...f, staff_id: v, guarantor_ids: f.guarantor_ids.filter((g: string) => g !== v) })} />
            <F2 a={<Field label="Amount (₦)" value={f.principal} keyboardType="decimal-pad" onChangeText={(v) => set('principal', v.replace(/[^\d.]/g, ''))} />}
              b={<Field label="Monthly repayment (₦)" value={f.monthly_amount} keyboardType="decimal-pad" onChangeText={(v) => set('monthly_amount', v.replace(/[^\d.]/g, ''))} placeholder="Worked out if empty" />} />
            <Field label="Purpose" value={f.purpose} onChangeText={(v) => set('purpose', v)} placeholder="e.g. Rent" />
            {est && !f.opening && c.method === 'flat' ? <Text style={{ color: C.muted }}>About {naira(Math.round(est))} to repay in all.</Text> : null}
          </View>
          {f.opening ? (
            <View style={s.card}>
              <F2 a={<Field label="Months in all" value={f.months} keyboardType="number-pad" onChangeText={(v) => set('months', v.replace(/\D/g, ''))} />}
                b={<Field label="Months already paid" value={f.months_paid} keyboardType="number-pad" onChangeText={(v) => set('months_paid', v.replace(/\D/g, ''))} />} />
              <Field label="Total to repay (₦)" value={f.total_repayable} keyboardType="decimal-pad" onChangeText={(v) => set('total_repayable', v.replace(/[^\d.]/g, ''))} />
              <DateParts label="Date taken" value={f.date_taken} onChange={(v) => set('date_taken', v)} fromYear={new Date().getFullYear() - 5} />
            </View>
          ) : (
            <>
              <Text style={s.section}>{`GUARANTORS · CHOOSE ${c.guarantors_required}`}</Text>
              <View style={s.card}>
                <ChoiceChips multi items={staff.filter((x: any) => x.value !== f.staff_id)} value={f.guarantor_ids} onChange={(v) => set('guarantor_ids', v)} />
                <Text style={{ color: tfg(f.guarantor_ids.length === c.guarantors_required ? C.good : C.muted) }}>{f.guarantor_ids.length} of {c.guarantors_required} chosen</Text>
              </View>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Recruitment ───────────────────────── */

const VAC_EMPTY = { title: '', department_id: '', staff_type: 'Teaching', employment_type: 'Full-time', positions: '1', description: '', requirements: '', closing_date: '', status: 'Open' };

function VacancyForm({ f, setF, d, busy, onSave }: any) {
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  return (
    <>
      <Field label="Job title" value={f.title} onChangeText={(v) => set('title', v)} />
      <F2 a={<Select label="Department" value={f.department_id} blank="—" options={(d.departments || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('department_id', v)} />}
        b={<Field label="Positions" value={String(f.positions ?? '')} keyboardType="number-pad" onChangeText={(v) => set('positions', v.replace(/\D/g, ''))} />} />
      <F2 a={<Select label="Staff type" value={f.staff_type} options={(d.staff_types || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('staff_type', v)} />}
        b={<Select label="Employment" value={f.employment_type} options={(d.employment_types || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('employment_type', v)} />} />
      <DateParts label="Closing date" value={f.closing_date || ''} onChange={(v) => set('closing_date', v)} toYear={new Date().getFullYear() + 1} />
      <Field label="Description" value={f.description} onChangeText={(v) => set('description', v)} multiline />
      <Field label="Requirements" value={f.requirements} onChangeText={(v) => set('requirements', v)} multiline />
      {f.id ? <Select label="Status" value={f.status} options={(d.statuses || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('status', v)} /> : null}
      <Button title="Save" icon="checkmark" busy={busy} disabled={!f.title?.trim()} onPress={onSave} />
    </>
  );
}

export function HrRecruitmentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/recruitment');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Recruitment" sub="Vacancies and applicants"
          right={canWrite(d, 'recruitment_create') ? <Button title="Post" icon="add" kind="soft" style={{ minHeight: 40 }} onPress={() => setF({ ...VAC_EMPTY })} /> : null} />
        <HrNav navigation={navigation} here="recruitment" nav={d.nav} />
        {banner}
        <Seg value={d.status || ''} onChange={(v) => p.go({ status: v })} options={[{ value: '', label: 'All' }, ...(d.statuses || []).map((x: string) => ({ value: x, label: x }))]} />
        {!d.vacancies?.length ? <Blank icon="briefcase-outline" title="No vacancies" text="Post a vacancy, then record applicants, interviews and hire straight into staff." /> : d.vacancies.map((v: any) => {
          const pl = v.pipeline || {};
          return (
            <Pressable key={v.id} onPress={() => navigation.navigate('HrVacancy', { url: v.url })} style={({ pressed }) => [s.card, pressed && { opacity: 0.7 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.head, fontSize: 16.5, color: C.ink }}>{v.title}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{[v.department, v.staff_type, v.employment_type, `${v.positions} position${v.positions === 1 ? '' : 's'}`].filter(Boolean).join(' · ')}</Text>
                </View>
                <Pill text={v.status} />
              </View>
              <View style={{ marginTop: 10 }}>
                <StackBar legend={false} parts={[{ label: 'Applied', value: pl.Applied || 0, color: tfg('#94a3b8') }, { label: 'Shortlisted', value: pl.Shortlisted || 0, color: tfg('#0ea5e9') },
                  { label: 'Interview', value: pl.Interview || 0, color: tfg('#8b5cf6') }, { label: 'Offered', value: pl.Offered || 0, color: tfg('#f59e0b') },
                  { label: 'Hired', value: pl.Hired || 0, color: tfg('#22c55e') }, { label: 'Rejected', value: pl.Rejected || 0, color: tfg('#f43f5e') }]} />
              </View>
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>
                {v.applicants} applicant{v.applicants === 1 ? '' : 's'} · {v.shortlisted} shortlisted · {v.hired} hired{v.closing ? ` · closes ${v.closing}${v.days_left != null && v.days_left >= 0 ? ` (${v.days_left} days)` : ''}` : ''}
              </Text>
            </Pressable>
          );
        })}
        <Sheet open={!!f} title="Post a vacancy" onClose={() => setF(null)}>
          {f ? <VacancyForm f={f} setF={setF} d={d} busy={false} onSave={async () => { const x = await run(d.add_url, f); if (x) setF(null); }} /> : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

const APP_FLOW = ['Applied', 'Shortlisted', 'Interview', 'Offered', 'Hired', 'Rejected'];

export function HrVacancyScreen({ navigation, route }: any) {
  const p = useSite(route.params.url);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [sheet, setSheet] = useState<any>(null);
  const [tab, setTab] = useState('');
  return (
    <PageView p={p}>{() => {
      const v = d.vacancy;
      const apps = (d.applications || []).filter((a: any) => !tab || a.status === tab);
      const ed = canWrite(d, 'recruitment_edit');
      return (
        <>
          <Head title={v.title} sub={[v.department, v.employment_type, `posted ${v.posted}`].filter(Boolean).join(' · ')}
            right={<ActionMenu items={[
              canWrite(d, 'recruitment_create') && { icon: 'person-add-outline', label: 'Record an applicant', onPress: () => setSheet({ kind: 'app', first_name: '', surname: '', email: '', phone: '', gender: '', qualification: '', experience_years: '', cover_note: '' }) },
              ed && { icon: 'create-outline', label: 'Edit vacancy', onPress: () => setSheet({ kind: 'vac', ...v, positions: String(v.positions) }) },
              canWrite(d, 'recruitment_delete') && { icon: 'trash-outline', label: 'Delete vacancy', danger: true, onPress: async () => {
                if (!(await confirm('Delete this vacancy?', 'Its applicants and interviews are removed too.', 'Delete'))) return;
                const x = await act(d.urls.delete, {}); if (!x.ok) return notify('error', x.error); navigation.goBack();
              } },
            ]} />} />
          {banner}
          <View style={s.card}>
            <View style={{ flexDirection: 'row', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
              <Pill text={v.status} /><Pill text={`${v.hired} of ${v.positions} filled`} tint="indigo" />
              {v.closing_date ? <Pill text={v.days_left >= 0 ? `Closes in ${v.days_left} days` : 'Closed'} tint={v.days_left >= 0 && v.days_left <= 7 ? 'amber' : 'slate'} /> : null}
            </View>
            {v.description ? <Text style={{ color: C.slate }}>{v.description}</Text> : null}
            {v.requirements ? <Text style={{ color: C.slate, marginTop: 6 }}><Text style={{ fontWeight: '700' }}>Requirements: </Text>{v.requirements}</Text> : null}
          </View>
          <Seg value={tab} onChange={setTab} options={[{ value: '', label: 'All', count: (d.applications || []).length }, ...APP_FLOW.slice(0, 5).map((x) => ({ value: x, label: x, count: (d.applications || []).filter((a: any) => a.status === x).length }))]} />
          {!apps.length ? <Blank icon="people-outline" title="No applicants here" text="Record applicants as they apply." /> : apps.map((a: any) => (
            <View key={a.id} style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Avatar name={a.name} size={38} />
                <View style={{ flex: 1, marginLeft: 10 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{a.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{[a.qualification, a.experience_years != null ? `${a.experience_years} yrs` : '', `applied ${a.applied}`].filter(Boolean).join(' · ')}</Text>
                </View>
                <Pill text={a.status} />
                <ActionMenu flat title={a.name} items={[
                  ed && { heading: 'Move to' },
                  ...(ed ? APP_FLOW.filter((x) => x !== a.status && x !== 'Hired').map((x) => ({ icon: (x === 'Rejected' ? 'close-circle-outline' : 'arrow-forward-circle-outline') as IconName, label: x, onPress: () => run(a.status_url, { status: x }) })) : []),
                  ed && { heading: 'More' },
                  ed && { icon: 'calendar-outline', label: 'Schedule an interview', onPress: () => setSheet({ kind: 'intv', url: a.interview_url, name: a.name, scheduled_at: '', time: '10:00', mode: 'In-person', location: '', interviewer: '', notes: '' }) },
                  ed && { icon: 'star-outline', label: 'Rate', onPress: () => setSheet({ kind: 'rate', url: a.status_url, status: a.status, rating: String(a.rating || '') }) },
                  canWrite(d, 'recruitment_hire') && !a.hired_staff_id && { icon: 'person-add-outline', label: 'Hire into staff', onPress: async () => {
                    if (await confirm(`Hire ${a.name}?`, 'A staff record is created from this application.', 'Hire')) run(a.hire_url, {});
                  } },
                  a.staff_url && { icon: 'person-outline', label: 'Open staff record', onPress: () => staffOpen(navigation, a.staff_url, a.name) },
                  a.resume_url && { icon: 'document-outline', label: 'CV', onPress: () => download(a.resume_url, 'CV') },
                  a.phone && { icon: 'call-outline', label: 'Call', onPress: () => Linking.openURL('tel:' + a.phone) },
                  a.email && { icon: 'mail-outline', label: 'Email', onPress: () => Linking.openURL('mailto:' + a.email) },
                  canWrite(d, 'recruitment_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => { if (await confirm('Delete this application?', 'This cannot be undone.', 'Delete')) run(a.delete_url, {}); } },
                ]} />
              </View>
              {a.rating ? <Text style={{ color: tfg('#b45309'), marginTop: 6 }}>{'★'.repeat(a.rating)}{'☆'.repeat(Math.max(0, 5 - a.rating))}</Text> : null}
              {a.cover_note ? <Text style={{ color: C.slate, marginTop: 6 }}>{a.cover_note}</Text> : null}
              {(a.interviews || []).map((iv: any) => (
                <View key={iv.id} style={{ marginTop: 8, padding: 10, borderRadius: 10, backgroundColor: tbg('#f8fafc') }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Icon name="calendar-outline" size={16} color={C.brand} style={{ marginRight: 6 }} />
                    <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{iv.when}</Text>
                    <Pill text={iv.outcome} />
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{[iv.mode, iv.location, iv.interviewer && `with ${iv.interviewer}`].filter(Boolean).join(' · ')}</Text>
                  {iv.notes ? <Text style={{ color: C.slate, marginTop: 2 }}>{iv.notes}</Text> : null}
                  {ed && iv.outcome === 'Pending' ? (
                    <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                      <Button title="Passed" icon="checkmark" kind="soft" style={{ flex: 1, minHeight: 36 }} onPress={() => run(iv.outcome_url, { outcome: 'Passed' })} />
                      <Button title="Failed" icon="close" kind="ghost" style={{ flex: 1, minHeight: 36 }} onPress={() => run(iv.outcome_url, { outcome: 'Failed' })} />
                    </View>
                  ) : null}
                </View>
              ))}
            </View>
          ))}
          <Sheet open={!!sheet} onClose={() => setSheet(null)} title={({ app: 'Record an applicant', vac: 'Edit vacancy', intv: `Interview ${sheet?.name || ''}`, rate: 'Rate applicant' } as any)[sheet?.kind] || ''}>
            {sheet?.kind === 'app' ? (
              <>
                <F2 a={<Field label="First name" value={sheet.first_name} onChangeText={(t) => setSheet({ ...sheet, first_name: t })} />} b={<Field label="Surname" value={sheet.surname} onChangeText={(t) => setSheet({ ...sheet, surname: t })} />} />
                <ChoiceChips items={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} value={sheet.gender} onChange={(g) => setSheet({ ...sheet, gender: g })} />
                <F2 a={<Field label="Phone" value={sheet.phone} keyboardType="phone-pad" onChangeText={(t) => setSheet({ ...sheet, phone: t })} />} b={<Field label="Email" value={sheet.email} keyboardType="email-address" autoCapitalize="none" onChangeText={(t) => setSheet({ ...sheet, email: t })} />} />
                <F2 a={<Field label="Qualification" value={sheet.qualification} onChangeText={(t) => setSheet({ ...sheet, qualification: t })} />} b={<Field label="Years' experience" value={sheet.experience_years} keyboardType="number-pad" onChangeText={(t) => setSheet({ ...sheet, experience_years: t.replace(/\D/g, '') })} />} />
                <Field label="Cover note" value={sheet.cover_note} onChangeText={(t) => setSheet({ ...sheet, cover_note: t })} multiline />
                <Button title="Save" icon="checkmark" disabled={!sheet.first_name.trim() || !sheet.surname.trim()} onPress={async () => { const { kind, ...fields } = sheet; const x = await run(d.urls.add_application + '/add', fields); if (x) setSheet(null); }} />
              </>
            ) : null}
            {sheet?.kind === 'vac' ? <VacancyForm f={sheet} setF={setSheet} d={d} busy={false} onSave={async () => { const { kind, ...fields } = sheet; const x = await run(d.urls.edit, fields); if (x) setSheet(null); }} /> : null}
            {sheet?.kind === 'intv' ? (
              <>
                <DateParts label="Date" value={sheet.scheduled_at} onChange={(t) => setSheet({ ...sheet, scheduled_at: t })} toYear={new Date().getFullYear() + 1} />
                <Field label="Time (HH:MM)" value={sheet.time} keyboardType="numbers-and-punctuation" onChangeText={(t) => setSheet({ ...sheet, time: t.replace(/[^\d:]/g, '').slice(0, 5) })} />
                <Text style={s.label}>How</Text>
                <ChoiceChips items={(d.interview_modes || []).map((x: string) => ({ value: x, label: x }))} value={sheet.mode} onChange={(t) => setSheet({ ...sheet, mode: t || 'In-person' })} />
                <F2 a={<Field label="Where / link" value={sheet.location} onChangeText={(t) => setSheet({ ...sheet, location: t })} />} b={<Field label="Interviewer" value={sheet.interviewer} onChangeText={(t) => setSheet({ ...sheet, interviewer: t })} />} />
                <Field label="Notes" value={sheet.notes} onChangeText={(t) => setSheet({ ...sheet, notes: t })} multiline />
                <Button title="Schedule" icon="calendar-outline" disabled={!/^\d{4}-\d{2}-\d{2}$/.test(sheet.scheduled_at)} onPress={async () => {
                  const x = await run(sheet.url, { scheduled_at: `${sheet.scheduled_at}T${sheet.time || '09:00'}`, mode: sheet.mode, location: sheet.location, interviewer: sheet.interviewer, notes: sheet.notes });
                  if (x) setSheet(null);
                }} />
              </>
            ) : null}
            {sheet?.kind === 'rate' ? (
              <>
                <ChoiceChips items={['1', '2', '3', '4', '5'].map((x) => ({ value: x, label: '★'.repeat(Number(x)) }))} value={sheet.rating} onChange={(t) => setSheet({ ...sheet, rating: t })} />
                <Button title="Save" icon="checkmark" disabled={!sheet.rating} onPress={async () => { const x = await run(sheet.url, { status: sheet.status, rating: sheet.rating }); if (x) setSheet(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Reports ───────────────────────── */

export function HrReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/reports');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const sel = d.sel || {};
      const rep = d.report || {};
      const kind = (d.report_types || []).find((t: any) => t.key === sel.type) || {};
      const cols = rep.columns || [];
      const numeric = cols.length === 2 && (rep.rows || []).every((r: any) => typeof r[cols[1].key] === 'number');
      return (
        <>
          <Head title="HR reports" sub={kind.desc}
            right={canWrite(d, 'reports_export') ? <Button title="Export" icon="download-outline" kind="soft" style={{ minHeight: 40 }} onPress={() => download(withQuery(d.urls.export, sel), rep.title || 'HR report')} /> : null} />
          <HrNav navigation={navigation} here="reports" nav={d.nav} />
          <Select label="Report" value={sel.type} options={(d.report_groups || []).flatMap((g: string) => (d.report_types || []).filter((t: any) => t.group === g).map((t: any) => ({ value: t.key, label: `${g} · ${t.label}` })))}
            onChange={(v) => p.go({ type: v })} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Department" value={sel.department_id} blank="All" options={(d.departments || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ department_id: v })} />
            <Select style={{ flex: 1 }} label="Type" value={sel.staff_type} blank="All" options={(d.staff_types || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ staff_type: v })} />
          </View>
          <Select label="Status" value={sel.status} blank="All" options={(d.statuses || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ status: v })} />
          {kind.dates ? (
            <View style={s.card}>
              {kind.dates === 'range' || kind.dates === 'window' ? <DateParts label={kind.dates === 'window' ? 'From' : 'From'} value={sel.from} onChange={(v) => /^\d{4}-\d{2}-\d{2}$/.test(v) || !v ? p.go({ from: v }) : null} toYear={new Date().getFullYear() + 1} /> : null}
              <DateParts label={kind.dates === 'until' ? 'Ending before' : 'To'} value={sel.to} onChange={(v) => /^\d{4}-\d{2}-\d{2}$/.test(v) || !v ? p.go({ to: v }) : null} toYear={new Date().getFullYear() + 3} />
            </View>
          ) : null}
          {rep.summary?.length ? <Tiles items={rep.summary.map((x: any) => ({ label: x.label, value: x.value }))} /> : null}
          {kind.chart && numeric ? (
            <Panel icon="bar-chart-outline" title={rep.title}>
              <HBars rows={rep.rows} max="auto" label={(r: any) => String(r[cols[0].key])} value={(r: any) => r[cols[1].key]} />
            </Panel>
          ) : null}
          <Panel icon="list-outline" title={rep.title || 'Report'} sub={`${(rep.rows || []).length} rows`}>
            {!rep.rows?.length ? <Text style={{ color: C.muted }}>Nothing to show for these filters.</Text> : (
              <Table head={cols.map((c: any) => c.label)} first={150} col={110}
                rows={rep.rows.map((r: any, i: number) => ({ key: i, cells: cols.map((c: any) => (r[c.key] == null ? '' : typeof r[c.key] === 'number' && /salary|amount|deduct|pay/i.test(c.key) ? naira(r[c.key]) : String(r[c.key]))) }))} />
            )}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Settings ───────────────────────── */

export function HrSettingsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/settings');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [ded, setDed] = useState<any>(null);
  useEffect(() => {
    if (!d) return;
    const st = d.settings || {};
    const al: any = {};
    Object.entries(d.leave_allowances || {}).forEach(([k, v]) => { al[`leave_allow_${k}`] = String(v); });
    setF({ late_time: st.late_time || '07:30', late_rate: String(st.late_rate ?? 0), absence_deduction: String(st.absence_deduction ?? 0),
      geo_lat: st.geo_lat == null ? '' : String(st.geo_lat), geo_lng: st.geo_lng == null ? '' : String(st.geo_lng), geo_radius: String(st.geo_radius ?? 200), ...al });
  }, [d]);
  const w = canWrite(d, 'settings_edit');
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  return (
    <PageView p={p} footer={() => f && w ? (
      <SaveBar text="HR settings" sub="Lateness, deductions and leave">
        <Button title="Save" icon="checkmark" onPress={() => run(d.urls.save, f)} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => f ? (
      <>
        <Head title="HR settings" />
        <HrNav navigation={navigation} here="settings" nav={d.nav} />
        {banner}
        <Text style={s.section}>Lateness and absence</Text>
        <View style={s.card}>
          <Field label="Resumption time (HH:MM)" value={f.late_time} editable={w} keyboardType="numbers-and-punctuation" onChangeText={(v) => set('late_time', v.replace(/[^\d:]/g, '').slice(0, 5))} />
          <F2 a={<Field label="Deduction per minute late (₦)" value={f.late_rate} editable={w} keyboardType="decimal-pad" onChangeText={(v) => set('late_rate', v.replace(/[^\d.]/g, ''))} />}
            b={<Field label="Deduction per day absent (₦)" value={f.absence_deduction} editable={w} keyboardType="decimal-pad" onChangeText={(v) => set('absence_deduction', v.replace(/[^\d.]/g, ''))} />} />
        </View>
        <Text style={s.section}>GPS check-in</Text>
        <View style={s.card}>
          <Text style={{ color: C.muted, marginBottom: 8 }}>Staff can clock in from their phone only within this distance of the school. Leave empty to turn it off.</Text>
          <F2 a={<Field label="Latitude" value={f.geo_lat} editable={w} keyboardType="numbers-and-punctuation" onChangeText={(v) => set('geo_lat', v.replace(/[^\d.-]/g, ''))} />}
            b={<Field label="Longitude" value={f.geo_lng} editable={w} keyboardType="numbers-and-punctuation" onChangeText={(v) => set('geo_lng', v.replace(/[^\d.-]/g, ''))} />} />
          <Field label="Radius (metres)" value={f.geo_radius} editable={w} keyboardType="number-pad" onChangeText={(v) => set('geo_radius', v.replace(/\D/g, ''))} />
        </View>
        <Text style={s.section}>Leave days a year</Text>
        <View style={s.card}>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginHorizontal: -4 }}>
            {(d.leave_types || []).map((t: string) => (
              <View key={t} style={{ width: '50%', paddingHorizontal: 4 }}>
                <Field label={t} value={f[`leave_allow_${t}`] ?? ''} editable={w} keyboardType="number-pad" onChangeText={(v) => set(`leave_allow_${t}`, v.replace(/\D/g, ''))} />
              </View>
            ))}
          </View>
        </View>
        <Text style={s.section}>Recurring deductions</Text>
        <View style={s.card}>
          {!d.deductions?.length ? <Text style={{ color: C.muted }}>None yet — e.g. pension, cooperative, union dues.</Text> : d.deductions.map((x: any, i: number) => (
            <Line key={x.id} first={!i} lead={<IconDot name="remove-circle-outline" tint={x.is_active ? 'rose' : 'slate'} />} title={x.name}
              sub={`${x.kind === 'percent' ? `${x.value}% of basic` : `${naira(x.value)} a month`}${x.is_active ? '' : ' · paused'}`}
              right={<ActionMenu flat title={x.name} items={[
                { icon: 'people-outline', label: 'Amounts per staff', onPress: () => navigation.navigate('HrDeductionAmounts', { url: x.amounts_url }) },
                canWrite(d, 'deduction_types_edit') && { icon: x.is_active ? 'pause-circle-outline' : 'play-circle-outline', label: x.is_active ? 'Pause' : 'Resume', onPress: () => run(x.toggle_url, {}) },
                canWrite(d, 'deduction_types_edit') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => { if (await confirm(`Delete ${x.name}?`, 'Past payslips keep their amounts.', 'Delete')) run(x.delete_url, {}); } },
              ]} />} />
          ))}
        </View>
        {canWrite(d, 'deduction_types_edit') ? <Button title="Add a deduction" icon="add" kind="soft" onPress={() => setDed({ name: '', kind: 'fixed', value: '' })} /> : null}
        <Sheet open={!!ded} title="New deduction" onClose={() => setDed(null)}>
          {ded ? (
            <>
              <Field label="Name" value={ded.name} onChangeText={(v) => setDed({ ...ded, name: v })} placeholder="e.g. Pension" />
              <ChoiceChips items={[{ value: 'fixed', label: 'Fixed amount' }, { value: 'percent', label: '% of basic' }]} value={ded.kind} onChange={(v) => setDed({ ...ded, kind: v || 'fixed' })} />
              <Field label={ded.kind === 'percent' ? 'Percent' : 'Amount a month (₦)'} value={ded.value} keyboardType="decimal-pad" onChangeText={(v) => setDed({ ...ded, value: v.replace(/[^\d.]/g, '') })} />
              <Button title="Add" icon="checkmark" disabled={!ded.name.trim() || !ded.value} onPress={async () => { const x = await run(d.urls.add_deduction, ded); if (x) setDed(null); }} />
            </>
          ) : null}
        </Sheet>
      </>
    ) : null}</PageView>
  );
}

export function HrDeductionAmountsScreen({ route }: any) {
  const p = useSite(route.params.url);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [vals, setVals] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) { const m: any = {}; (d.rows || []).forEach((r: any) => { m[r.id] = r.amount == null ? '' : String(r.amount); }); setVals(m); } }, [d]);
  const save = async () => {
    setBusy(true);
    const fields: any = {};
    Object.entries(vals).forEach(([k, v]) => { fields[`amount_${k}`] = v; });
    const r = await act(route.params.url, fields);
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? (r.message || 'Saved.') : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={() => d ? <SaveBar text={d.t?.name} sub={`Empty = ${d.default_label}`}><Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar> : null}>{() => (
      <>
        <Head title={d.t?.name || 'Deduction'} sub={`Each person's monthly amount. Leave empty for the default (${d.default_label}).`} />
        {banner}
        <View style={LIST_CARD}>
          {(d.rows || []).map((r: any, i: number) => (
            <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
              <View style={{ flex: 1 }}>
                <Text style={{ color: C.ink, fontWeight: '700' }}>{r.name}</Text>
                <Text style={{ color: C.muted, fontSize: 12 }}>{r.staff_id}</Text>
              </View>
              <View style={{ width: 130 }}>
                <Field label="₦ a month" value={vals[r.id] ?? ''} placeholder="Default" keyboardType="decimal-pad" onChangeText={(v) => setVals({ ...vals, [r.id]: v.replace(/[^\d.]/g, '') })} />
              </View>
            </View>
          ))}
        </View>
      </>
    )}</PageView>
  );
}
