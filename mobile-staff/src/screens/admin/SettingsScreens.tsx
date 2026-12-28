import React, { useMemo, useState } from 'react';
import { Image, Pressable, TextInput, View } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import { confirm } from '../../confirm';
import { getBaseUrl } from '../../api';
import { act, canWrite, download, openUrl, upload, useSite } from '../../site';
import { ActionMenu, Blank, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, LIST_CARD, GroupHead } from '../../kit';
import { Button, C, F, Field, Icon, IconName, s, Text } from '../../ui';
import { Panel } from '../results/charts';
import { ChoiceChips } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { Line, Pill, useRefocus, useRun } from './HrScreens';
import { Check } from '../../kit';
import { tbg, tfg, tbd } from '../../theme';
import StudyTopics from '../../components/StudyTopics';

/* Settings: the hub (health strip and every setting grouped by job, with
 * search), school info and logo, academic rules, grade scale, behaviour
 * traits, assessments, timetable periods, branches, backups, the audit log,
 * AI result reading, online fee payments and my notifications — the
 * website's Settings area. Database restore stays on the website. */

const ago = (n: number | null | undefined) => (n == null ? 'Never' : n <= 0 ? 'Today' : n === 1 ? 'Yesterday' : `${n} days ago`);
const plural = (n: number, w: string, many?: string) => `${n} ${n === 1 ? w : many || w + 's'}`;
const abs = (u: string) => (!u ? '' : u.startsWith('http') ? u : getBaseUrl() + u);
const toMin = (t: string) => { const m = /^(\d{1,2}):(\d{2})/.exec(t || ''); return m ? +m[1] * 60 + +m[2] : null; };
const fmtMin = (m: number, f: string) => {
  const h = Math.floor(m / 60) % 24; const mm = String(m % 60).padStart(2, '0');
  return f === '12h' ? `${h % 12 || 12}:${mm} ${h < 12 ? 'am' : 'pm'}` : `${String(h).padStart(2, '0')}:${mm}`;
};
const dur = (m: number) => { m = Math.abs(m); const h = Math.floor(m / 60); return [h && `${h} h`, m % 60 && `${m % 60} min`].filter(Boolean).join(' ') || '0 min'; };
const cleanTime = (v: string) => { const d = v.replace(/[^\d]/g, '').slice(0, 4); return d.length > 2 ? `${d.slice(0, d.length - 2)}:${d.slice(-2)}` : d; };

/** − value + */
function Stepper({ label, value, onChange, min, max, step = 1, unit, disabled }:
  { label: string; value: string; onChange: (v: string) => void; min: number; max: number; step?: number; unit?: string; disabled?: boolean }) {
  const v = Number(value) || 0;
  const clamp = (x: number) => String(Math.max(min, Math.min(max, x)));
  const btn = (d: number, icon: IconName, off: boolean) => (
    <Pressable accessibilityRole="button" accessibilityLabel={`${d < 0 ? 'Less' : 'More'} ${label}`} disabled={disabled || off} onPress={() => onChange(clamp(v + d))}
      style={{ width: 38, height: 38, borderRadius: 10, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(off || disabled ? '#f1f5f9' : '#eef2ff') }}>
      <Icon name={icon} size={18} color={tfg(off || disabled ? C.faint : C.brand)} />
    </Pressable>
  );
  return (
    <View style={{ marginBottom: 12 }}>
      <Text style={{ color: C.slate, fontWeight: '600', fontSize: 13, marginBottom: 6 }}>{label}</Text>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {btn(-step, 'remove', v <= min)}
        <TextInput value={value} editable={!disabled} keyboardType="number-pad" accessibilityLabel={label}
          onChangeText={(t) => onChange(t.replace(/[^\d.]/g, ''))} onBlur={() => onChange(clamp(v))}
          style={{ width: 56, textAlign: 'center', fontSize: 17, fontWeight: '800', color: C.ink }} />
        {btn(step, 'add', v >= max)}
        {unit ? <Text style={{ marginLeft: 8, color: C.muted }}>{unit}</Text> : null}
      </View>
    </View>
  );
}

function Note({ tone, icon, children }: { tone: 'good' | 'bad' | 'warn' | 'info'; icon: IconName; children: React.ReactNode }) {
  const t = { good: ['#ecfdf5', '#047857'], bad: ['#fef2f2', '#b91c1c'], warn: ['#fffbeb', '#b45309'], info: ['#eff6ff', '#1d4ed8'] }[tone];
  return (
    <View style={{ flexDirection: 'row', backgroundColor: tbg(t[0]), borderRadius: 12, padding: 10, marginBottom: 10 }}>
      <Icon name={icon} size={17} color={tfg(t[1])} />
      <Text style={{ flex: 1, marginLeft: 8, color: tfg(t[1]), lineHeight: 19 }}>{children}</Text>
    </View>
  );
}

/** A form page: track changes against what was loaded, save with a bar. */
function useDraft<T extends Record<string, any>>(d: any, init: (d: any) => T) {
  const [f, setF] = useState<T | null>(null);
  const [base, setBase] = useState<T | null>(null);
  React.useEffect(() => { if (d) { const v = init(d); setF(v); setBase(v); } }, [d]); // eslint-disable-line
  const dirty = !!f && !!base && JSON.stringify(f) !== JSON.stringify(base);
  return { f, setF, base, setBase, dirty, put: (k: keyof T) => (v: any) => setF((o) => ({ ...(o as T), [k]: v })) };
}

function SaveFooter({ dirty, busy, onSave, onUndo, sub, disabled }: { dirty: boolean; busy: boolean; onSave: () => void; onUndo: () => void; sub?: string; disabled?: boolean }) {
  if (!dirty) return null;
  return (
    <SaveBar text="Unsaved changes" sub={sub}>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Button title="Undo" kind="soft" onPress={onUndo} style={{ minHeight: 46 }} />
        <Button title="Save" icon="checkmark" busy={busy} disabled={disabled} onPress={onSave} style={{ minHeight: 46 }} />
      </View>
    </SaveBar>
  );
}

/* ───────────────────────── Hub ───────────────────────── */

export function SettingsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/');
  useRefocus(navigation, p.refresh);
  const [q, setQ] = useState('');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const u = d.urls || {}; const h = d.health || {};
      const has = (...xs: string[]) => xs.some((x) => d.perms?.subs?.[x]);
      const admin = d.is_admin && d.is_central;
      type It = [string, IconName, string, string, string?] | false | null | undefined;
      const groups: { key: string; title: string; tint: string; items: It[] }[] = [
        { key: 'school', title: 'School setup', tint: '#2563eb', items: [
          has('school_info') && [u.school, 'school-outline', 'School info', 'Name, logo, address, time zone'],
          has('academic_config') && [u.academic, 'time-outline', 'Academic rules', 'School day, pass marks, student IDs'],
          has('grades_view', 'grades_edit') && [u.grades, 'star-outline', 'Grade scale', 'A1–F9 bands and remarks'],
          has('assessments_view', 'assessments_edit') && [u.assessments, 'list-outline', 'Assessments', 'CA tests, exams and max scores'],
          has('traits_view', 'traits_edit') && [u.traits, 'happy-outline', 'Behaviour traits', 'Affective domain on report cards'],
          has('slots_view', 'slots_edit') && [u.timetable_slots, 'calendar-outline', 'Timetable periods', 'Period times and breaks'],
          u.exam_subjects && [u.exam_subjects, 'document-text-outline', 'Exam subjects', 'WAEC/JAMB catalogue and compulsories'],
          u.waec_numbers && [u.waec_numbers, 'keypad-outline', 'WAEC & NECO candidate numbers', 'Centre numbers, 001, 002… in surname order'],
        ] },
        { key: 'people', title: 'People & access', tint: '#7c3aed', items: [
          admin && [u.people || u.users, 'people-outline', 'Users & permissions', h.users != null ? plural(h.users, 'active account') : 'Accounts, roles and access'],
          admin && u.invites && [u.invites, 'person-add-outline', 'Staff invites', h.pending_signups ? `${plural(h.pending_signups, 'sign-up')} waiting` : 'Self sign-up links for new staff', h.pending_signups ? 'warn' : undefined],
          admin && [u.branches, 'git-branch-outline', 'Branches', h.branches != null ? plural(h.branches, 'active branch', 'active branches') : 'Campuses and ID prefixes'],
          u.notifications && [u.notifications, 'notifications-outline', 'My notifications', 'Which alerts you get, and where'],
          u.staff_alerts && [u.staff_alerts, 'megaphone-outline', 'Staff alerts', 'Lessons soon, birthdays, deadlines, quiet hours'],
          u.test_student && [u.test_student, 'school-outline', 'Test student', 'Your own student account for trying the student app'],
        ] },
        { key: 'money', title: 'Money', tint: '#059669', items: [
          u.payments && [u.payments, 'card-outline', 'Online fee payments', h.payments_on ? 'Connected — parents can pay online' : 'Not set up yet', h.payments_on ? 'good' : 'warn'],
        ] },
        { key: 'data', title: 'Data & safety', tint: '#d97706', items: [
          admin && [u.backup, 'server-outline', 'Backups', h.backup_days != null ? `Last snapshot: ${ago(h.backup_days).toLowerCase()}` : 'No snapshot yet', h.backup_days == null || h.backup_days > 7 ? 'warn' : undefined],
          admin && [u.audit, 'clipboard-outline', 'Audit log', 'Who changed what, and when'],
          admin && u.error_log && [u.error_log, 'bug-outline', 'Error log', h.errors_24h ? `${plural(h.errors_24h, 'error')} in 24 hours` : 'No errors in 24 hours', h.errors_24h ? 'bad' : undefined],
          admin && u.performance && [u.performance, 'speedometer-outline', 'Performance', 'Slow pages and queries'],
        ] },
        { key: 'more', title: 'Integrations & sharing', tint: '#0891b2', items: [
          has('ocr_manage') && [u.ocr, 'sparkles-outline', 'AI result reading', 'Optional key for reading result images'],
          admin && u.admissions && [u.admissions, 'school-outline', 'University admissions data', 'Universities, courses and cut-offs'],
          u.share && [u.share, 'qr-code-outline', 'Share the app', 'QR code and links for everyone'],
        ] },
      ];
      const t = q.trim().toLowerCase();
      const shown = groups.map((g) => ({ ...g, items: (g.items.filter(Boolean) as [string, IconName, string, string, string?][]).filter((it) => !t || `${it[2]} ${it[3]}`.toLowerCase().includes(t)) })).filter((g) => g.items.length);
      return (
        <>
          <Head title="Settings" sub="Everything that shapes how the school runs" />
          {admin ? (
            <Tiles hero items={[
              { label: 'Last backup', value: ago(h.backup_days), tone: h.backup_days == null || h.backup_days > 7 ? 'mid' : 'good' },
              u.payments && { label: 'Online payments', value: h.payments_on ? 'On' : 'Off', tone: h.payments_on ? 'good' : 'mid' },
              h.errors_24h != null && { label: 'Errors · 24h', value: h.errors_24h, tone: h.errors_24h ? 'bad' : 'good' },
              !!h.pending_signups && { label: 'Sign-ups waiting', value: h.pending_signups, tone: 'mid' },
            ]} />
          ) : null}
          <Search value={q} onChange={setQ} placeholder="Find a setting…" />
          {!shown.length ? <Blank icon="search-outline" title="No setting matches" text="Try another word." /> : shown.map((g) => (
            <View key={g.key}>
              <GroupHead title={g.title} />
              <View style={LIST_CARD}>
                {g.items.map(([url, icon, title, sub, tone], i) => (
                  <Line key={title} first={!i} title={title} sub={sub} onPress={() => openUrl(navigation, url, title)}
                    lead={<View style={{ width: 40, height: 40, borderRadius: 14, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(g.tint + '1f') }}><Icon name={icon} size={20} color={tfg(g.tint)} /></View>}
                    right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      {tone ? <View style={{ width: 8, height: 8, borderRadius: 4, marginRight: 6, backgroundColor: tbg(tone === 'good' ? C.good : tone === 'bad' ? C.bad : C.warn) }} /> : null}
                      <Icon name="chevron-forward" size={16} color={C.faint} /></View>} />
                ))}
              </View>
            </View>
          ))}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── School info ───────────────────────── */

const SCHOOL_KEYS = ['school_name', 'school_address', 'school_phone', 'school_email', 'school_motto', 'next_term_fees', 'next_term_begins'];

export function SetSchoolScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/school');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({ ...Object.fromEntries(SCHOOL_KEYS.map((k) => [k, (x.settings || {})[k] || ''])), timezone: x.current_tz || '', time_format: x.current_time_format || '24h' } as Record<string, string>));
  const [busy, setBusy] = useState(false);
  const [logoBusy, setLogoBusy] = useState(false);
  const [tzOpen, setTzOpen] = useState(false);
  const [tzQ, setTzQ] = useState('');
  const can = d ? canWrite(d, 'school_info') : false;
  const save = async () => {
    setBusy(true);
    const r = await act(d.submit_url, dr.f!);
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) dr.setBase(dr.f);
  };
  const pickLogo = async () => {
    const r = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.9 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    setLogoBusy(true);
    const res = await upload(d.logo_upload_url, { uri: a.uri, name: a.fileName || 'logo.png', mimeType: a.mimeType || 'image/png', file: a.file });
    setLogoBusy(false);
    notify(res.ok ? 'success' : 'error', res.ok ? res.message || 'Logo updated.' : res.error);
    if (res.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={can ? () => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} /> : undefined}>{() => {
      const f = dr.f; if (!f) return null;
      const set = (k: string) => (v: string) => dr.setF({ ...f, [k]: v });
      const checks: [string, boolean][] = [['Logo', !!d.logo_url], ['School name', !!f.school_name.trim()], ['Address', !!f.school_address.trim()],
        ['Phone', !!f.school_phone.trim()], ['Email', !!f.school_email.trim()], ['Motto', !!f.school_motto.trim()], ['Next term date', !!f.next_term_begins.trim()]];
      const done = checks.filter((c) => c[1]).length;
      const initials = (f.school_name || 'School').split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase();
      const nt = d.next_term;
      const tzs: string[] = (d.timezones || []).filter((z: string) => !tzQ || z.toLowerCase().includes(tzQ.toLowerCase().replace(/\s/g, '_')));
      return (
        <>
          <Head title="School info" sub="Used in the app header and on every report card and printout" />
          {banner}
          <View style={[s.card, { alignItems: 'center' }]}>
            <Text style={{ color: C.muted, fontSize: 12, fontWeight: '800', alignSelf: 'flex-start', marginBottom: 10 }}>REPORT CARD PREVIEW</Text>
            <View style={{ flexDirection: 'row', alignItems: 'center', alignSelf: 'stretch' }}>
              <View style={{ width: 58, height: 58, borderRadius: 12, backgroundColor: tbg('#f1f5f9'), alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
                {d.logo_url ? <Image source={{ uri: abs(d.logo_url) }} style={{ width: 58, height: 58 }} resizeMode="contain" accessibilityLabel="School logo" />
                  : <Text style={{ fontWeight: '800', color: C.slate, fontSize: 18 }}>{initials}</Text>}
              </View>
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={{ fontWeight: '800', color: C.ink, fontSize: 16 }}>{f.school_name || 'School name'}</Text>
                {f.school_motto ? <Text style={{ color: C.slate, fontStyle: 'italic', fontSize: 12.5 }}>“{f.school_motto}”</Text> : null}
                <Text style={{ color: C.muted, fontSize: 12 }}>{f.school_address || 'Address'}</Text>
                <Text style={{ color: C.muted, fontSize: 12 }}>{[f.school_phone, f.school_email].filter(Boolean).join(' · ') || 'Phone · Email'}</Text>
              </View>
            </View>
            <View style={{ alignSelf: 'stretch', marginTop: 12, flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ flex: 1, height: 6, borderRadius: 3, backgroundColor: tbg('#e2e8f0'), overflow: 'hidden' }}>
                <View style={{ width: `${Math.round((100 * done) / checks.length)}%`, height: 6, backgroundColor: tbg(done === checks.length ? C.good : C.brand) }} />
              </View>
              <Text style={{ marginLeft: 8, color: C.muted, fontSize: 12.5 }}>{done === checks.length ? 'Complete' : `${checks.length - done} missing`}</Text>
            </View>
            {done < checks.length ? <Text style={{ alignSelf: 'flex-start', color: C.muted, fontSize: 12.5, marginTop: 4 }}>Missing: {checks.filter((c) => !c[1]).map((c) => c[0]).join(', ')}</Text> : null}
          </View>
          <Panel icon="id-card-outline" title="Identity">
            {can ? (
              <View style={{ flexDirection: 'row', gap: 8, marginBottom: 12 }}>
                <Button title={d.logo_url ? 'Replace logo' : 'Upload logo'} icon="image-outline" kind={d.logo_url ? 'soft' : undefined} busy={logoBusy} onPress={pickLogo} />
                {d.logo_url ? <Button title="Remove" kind="soft" onPress={async () => {
                  if (!(await confirm('Remove the logo?', 'Printouts and the app header will show the app logo instead.', 'Remove'))) return;
                  const r = await act(d.logo_remove_url, {}); notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error); if (r.ok) p.refresh();
                }} /> : null}
              </View>
            ) : null}
            <Field label="School name" value={f.school_name} editable={can} onChangeText={set('school_name')} placeholder="e.g. Greenfield College" />
            <Field label="Motto (under the name on report cards)" value={f.school_motto} editable={can} onChangeText={set('school_motto')} />
          </Panel>
          <Panel icon="call-outline" title="Contact">
            <Field label="Address" value={f.school_address} editable={can} multiline onChangeText={set('school_address')} />
            <Field label="Phone" value={f.school_phone} editable={can} keyboardType="phone-pad" onChangeText={set('school_phone')} />
            <Field label="Email" value={f.school_email} editable={can} keyboardType="email-address" autoCapitalize="none" onChangeText={set('school_email')} />
          </Panel>
          <Panel icon="document-text-outline" title="On report cards">
            <Field label="Next term begins" value={f.next_term_begins} editable={can} onChangeText={set('next_term_begins')} placeholder="e.g. 27 April 2026" />
            {nt && can && f.next_term_begins !== nt.begins ? (
              <Pressable onPress={() => set('next_term_begins')(nt.begins)} style={{ flexDirection: 'row', alignItems: 'center', marginTop: -6, marginBottom: 10 }}>
                <Icon name="sparkles-outline" size={15} color={C.brand} />
                <Text style={{ color: C.brand, marginLeft: 6, fontWeight: '600' }}>Use {nt.begins} — when {nt.name} starts</Text>
              </Pressable>
            ) : null}
            <Field label="Next term fees" value={f.next_term_fees} editable={can} onChangeText={set('next_term_fees')} placeholder="e.g. ₦62,000" />
            <Text style={{ color: C.muted, fontSize: 12.5 }}>Shown at the bottom of every report card. Leave blank to hide the line.</Text>
          </Panel>
          <Panel icon="time-outline" title="Time & clock">
            <Text style={{ color: C.slate, fontWeight: '600', fontSize: 13, marginBottom: 6 }}>Time zone</Text>
            <Pressable disabled={!can} onPress={() => setTzOpen(true)} accessibilityRole="button" accessibilityLabel={`Time zone ${f.timezone}`}
              style={{ flexDirection: 'row', alignItems: 'center', borderWidth: 1, borderColor: C.line, borderRadius: 12, padding: 12, marginBottom: 12 }}>
              <Text style={{ flex: 1, color: C.ink }}>{(f.timezone || 'Choose…').replace(/_/g, ' ')}</Text>
              <Icon name="chevron-down" size={16} color={C.muted} />
            </Pressable>
            <Text style={{ color: C.slate, fontWeight: '600', fontSize: 13, marginBottom: 6 }}>Clock style</Text>
            <Seg value={f.time_format} onChange={(v) => can && set('time_format')(v)} options={[{ value: '24h', label: '24-hour · 13:40' }, { value: '12h', label: '12-hour · 1:40 pm' }]} />
            <Text style={{ color: C.muted, fontSize: 12.5 }}>Used for every date, time, exam window and printout.</Text>
          </Panel>
          <Sheet open={tzOpen} title="Time zone" onClose={() => setTzOpen(false)}>
            <Search value={tzQ} onChange={setTzQ} placeholder="e.g. Lagos" />
            {tzs.slice(0, 60).map((z) => (
              <Pressable key={z} onPress={() => { set('timezone')(z); setTzOpen(false); }} style={{ paddingVertical: 10, flexDirection: 'row' }}>
                <Text style={{ flex: 1, color: tfg(z === f.timezone ? C.brand : C.ink), fontWeight: z === f.timezone ? '800' : '400' }}>{z.replace(/_/g, ' ')}</Text>
                {z === f.timezone ? <Icon name="checkmark" size={18} color={C.brand} /> : null}
              </Pressable>
            ))}
            {tzs.length > 60 ? <Text style={{ color: C.muted, marginTop: 6 }}>Type to narrow {tzs.length} zones…</Text> : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Academic rules ───────────────────────── */

const shortCode = (name: string) => { const m = /^(\d{4})\/(\d{4})$/.exec((name || '').trim()); return m ? m[1].slice(2) + m[2].slice(2) : null; };

export function SetAcademicScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/academic');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => {
    const st = x.settings || {};
    const str = (v: any, df: string) => (v === undefined || v === null || v === '' ? df : String(v));
    const on = (v: any, df: string) => (str(v, df) !== 'false' && str(v, df) !== '0' ? '1' : '0');
    return {
      school_day_start: str(st.school_day_start, '08:20'), school_day_end: str(st.school_day_end, '14:10'),
      period_duration: str(st.period_duration, '40'), break_duration: str(st.break_duration, '30'), periods_per_day: str(st.periods_per_day, '8'),
      pass_mark: str(st.pass_mark, '50'), promotion_threshold: str(st.promotion_threshold, '50'),
      student_id_prefix: str(st.student_id_prefix, 'STU'), student_id_digits: str(st.student_id_digits, '5'),
      student_id_include_session: on(st.student_id_include_session, 'false'), uses_class_arms: on(st.uses_class_arms, 'true'),
    } as Record<string, string>;
  });
  const [busy, setBusy] = useState(false);
  const can = d ? canWrite(d, 'academic_config') : false;
  const f = dr.f;
  const prefixBad = !!f && !!f.student_id_prefix && !/^[A-Z0-9]{1,10}$/.test(f.student_id_prefix);
  const save = async () => {
    setBusy(true);
    const r = await act(d.submit_url, f!);
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) dr.setBase(f);
  };
  return (
    <PageView p={p} footer={can ? () => <SaveFooter dirty={dr.dirty} busy={busy} disabled={prefixBad} onSave={save} onUndo={() => dr.setF(dr.base)} /> : undefined}>{() => {
      if (!f) return null;
      const put = dr.put;
      const tf = d.settings?.time_format === '12h' ? '12h' : '24h';
      const start = toMin(f.school_day_start); const end = toMin(f.school_day_end);
      const P = Math.max(0, parseInt(f.periods_per_day, 10) || 0); const L = Math.max(0, parseInt(f.period_duration, 10) || 0); const Br = Math.max(0, parseInt(f.break_duration, 10) || 0);
      const breakAfter = [4, 6].filter((n) => n < P);
      const finish = start != null ? start + P * L + breakAfter.length * Br : null;
      const spare = start != null && end != null && finish != null ? end - finish : null;
      const segs: { k: string; w: number; label: string; br?: boolean }[] = [];
      for (let i = 0; i < P; i++) { segs.push({ k: 'p' + i, w: L, label: String(i + 1) }); if (breakAfter.includes(i + 1) && Br) segs.push({ k: 'b' + i, w: Br, label: '☕', br: true }); }
      const dayBad = start == null || end == null || end <= start;
      const pass = Number(f.pass_mark) || 0; const promo = Number(f.promotion_threshold) || 0;
      const code = f.student_id_include_session === '1' ? shortCode(d.active_session_name) : null;
      const digits = Math.max(3, Math.min(parseInt(f.student_id_digits, 10) || 5, 12));
      const prefix = (f.student_id_prefix || 'STU').toUpperCase();
      const idFor = (px: string) => `${px}${code || ''}${'1'.padStart(digits, '0')}`;
      return (
        <>
          <Head title="Academic rules" sub="School day, pass marks, student IDs and class arms" />
          {banner}
          <Panel icon="sunny-outline" title="School day">
            <F2 a={<Field label="Starts (HH:MM)" value={f.school_day_start} editable={can} keyboardType="number-pad" onChangeText={(v) => put('school_day_start')(cleanTime(v))} />}
              b={<Field label="Ends (HH:MM)" value={f.school_day_end} editable={can} keyboardType="number-pad" onChangeText={(v) => put('school_day_end')(cleanTime(v))} />} />
            <Stepper label="Periods a day" value={f.periods_per_day} onChange={put('periods_per_day')} min={4} max={12} disabled={!can} />
            <F2 a={<Stepper label="Each period" value={f.period_duration} onChange={put('period_duration')} min={20} max={90} step={5} unit="min" disabled={!can} />}
              b={<Stepper label="Each break" value={f.break_duration} onChange={put('break_duration')} min={5} max={60} step={5} unit="min" disabled={!can} />} />
            <View style={{ flexDirection: 'row', height: 26, borderRadius: 8, overflow: 'hidden', marginBottom: 4 }} accessibilityLabel="Day plan">
              {segs.map((g) => (
                <View key={g.k} style={{ flexGrow: g.w, flexBasis: 0, backgroundColor: tbg(g.br ? '#fde68a' : '#c7d2fe'), marginRight: 1, alignItems: 'center', justifyContent: 'center' }}>
                  <Text style={{ fontSize: 10.5, color: C.slate, fontWeight: '700' }} numberOfLines={1}>{g.label}</Text>
                </View>
              ))}
              {spare != null && spare > 0 ? <View style={{ flexGrow: spare, flexBasis: 0, backgroundColor: tbg('#f1f5f9') }} /> : null}
            </View>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginBottom: 10 }}>
              <Text style={{ fontSize: 12, color: C.muted }}>{start != null ? fmtMin(start, tf) : '—'}</Text>
              <Text style={{ fontSize: 12, color: C.muted }}>{end != null ? fmtMin(end, tf) : '—'}</Text>
            </View>
            {dayBad ? <Note tone="bad" icon="close-circle-outline">The day must end after it starts.</Note>
              : spare! < 0 ? <Note tone="bad" icon="warning-outline">Doesn't fit: {P} periods and {plural(breakAfter.length, 'break')} finish at {fmtMin(finish!, tf)} — {dur(spare!)} after school ends.</Note>
                : <Note tone="good" icon="checkmark-circle-outline">Fits. Lessons end at {fmtMin(finish!, tf)}{spare! > 0 ? `, ${dur(spare!)} before the day ends` : ', exactly at the end of the day'}.</Note>}
            {d.urls?.slots ? <Button title={`Timetable periods${d.slots ? ` (${d.slots} set up)` : ''}`} icon="calendar-outline" kind="soft" onPress={() => openUrl(navigation, d.urls.slots)} /> : null}
          </Panel>
          <Panel icon="school-outline" title="Pass & promotion">
            <F2 a={<Stepper label="Pass mark" value={f.pass_mark} onChange={put('pass_mark')} min={30} max={70} unit="%" disabled={!can} />}
              b={<Stepper label="Promotion average" value={f.promotion_threshold} onChange={put('promotion_threshold')} min={30} max={70} unit="%" disabled={!can} />} />
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>A subject below the pass mark shows as a fail. A yearly average at or above the promotion mark is recommended for promotion.</Text>
            {promo < pass ? <Note tone="warn" icon="information-circle-outline">Promotion is lower than the pass mark, so a student can be promoted with a failing average.</Note> : null}
          </Panel>
          <Panel icon="id-card-outline" title="Student ID format">
            <View style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 12, padding: 12, marginBottom: 12 }}>
              <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700' }}>NEXT NEW ID</Text>
              <Text style={{ color: C.ink, fontSize: 22, fontWeight: '800', letterSpacing: 1, marginTop: 2 }}>{idFor(prefix)}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{d.latest_id ? `Most recent: ${d.latest_id} · ` : ''}Existing IDs never change.</Text>
            </View>
            <F2 a={<Field label={prefixBad ? 'Prefix (letters/digits, ≤10)' : 'Prefix'} value={f.student_id_prefix} editable={can} autoCapitalize="characters"
              onChangeText={(v) => put('student_id_prefix')(v.toUpperCase().replace(/\s/g, ''))} placeholder="STU" />}
              b={<Stepper label="Number length" value={f.student_id_digits} onChange={put('student_id_digits')} min={3} max={12} unit="digits" disabled={!can} />} />
            <Check label="Add the session to each ID" value={f.student_id_include_session === '1'} onChange={(v) => can && put('student_id_include_session')(v ? '1' : '0')}
              sub={d.active_session_name && shortCode(d.active_session_name) ? `${d.active_session_name} adds ${shortCode(d.active_session_name)}; numbering restarts each session` : 'Takes effect once a session is active'} />
            {(d.branches || []).length ? (
              <View style={{ marginTop: 4 }}>
                <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', marginBottom: 4 }}>BY BRANCH</Text>
                {d.branches.map((b: any) => (
                  <View key={b.name} style={{ flexDirection: 'row', paddingVertical: 4 }}>
                    <Text style={{ flex: 1, color: C.ink }}>{b.name}</Text>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{idFor(b.code || prefix)}</Text>
                    <Text style={{ width: 90, textAlign: 'right', color: C.muted, fontSize: 12 }}>{b.code ? 'own code' : 'school prefix'}</Text>
                  </View>
                ))}
              </View>
            ) : null}
          </Panel>
          <Panel icon="git-branch-outline" title="Class structure">
            <Check label="Classes are split into arms" sub="e.g. JSS 1A, JSS 1B. Turn off if each class is one group." value={f.uses_class_arms === '1'} onChange={(v) => can && put('uses_class_arms')(v ? '1' : '0')} />
            {f.uses_class_arms === '0' && d.arms_in_use > 0 && dr.base?.uses_class_arms === '1' ? (
              <Note tone="warn" icon="warning-outline">{plural(d.arms_in_use, 'arm is', 'arms are')} in use this term. Existing classes keep their arms; this only hides arms when setting up new classes.</Note>
            ) : null}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Grade scale ───────────────────────── */

const PRESETS: Record<string, { label: string; rows: [string, number, number, string][] }> = {
  waec: { label: 'WAEC (A1–F9)', rows: [['A1', 75, 100, 'Excellent'], ['B2', 70, 74, 'Very good'], ['B3', 65, 69, 'Good'], ['C4', 60, 64, 'Credit'], ['C5', 55, 59, 'Credit'], ['C6', 50, 54, 'Credit'], ['D7', 45, 49, 'Pass'], ['E8', 40, 44, 'Pass'], ['F9', 0, 39, 'Fail']] },
  classic: { label: 'Classic (A–F)', rows: [['A', 70, 100, 'Excellent'], ['B', 60, 69, 'Very good'], ['C', 50, 59, 'Good'], ['D', 45, 49, 'Fair'], ['E', 40, 44, 'Poor'], ['F', 0, 39, 'Fail']] },
  primary: { label: 'Primary (wider bands)', rows: [['A', 80, 100, 'Excellent'], ['B', 65, 79, 'Very good'], ['C', 50, 64, 'Good'], ['D', 40, 49, 'Fair'], ['F', 0, 39, 'Needs improvement']] },
};
type GRow = { grade: string; min_score: string; max_score: string; remark: string };
const bandColor = (i: number, n: number) => `hsl(${Math.round(150 - (150 * i) / Math.max(1, n - 1))}, 62%, 42%)`;
function bandFor(v: number, rows: GRow[]) {
  const ok = rows.filter((r) => r.min_score !== '' && r.max_score !== '');
  const exact = ok.find((r) => v >= +r.min_score && v <= +r.max_score);
  if (exact) return exact;
  let best: GRow | null = null;
  ok.forEach((r) => { if (v >= +r.min_score && v < +r.max_score + 1 && (!best || +r.min_score > +best.min_score)) best = r; });
  return best;
}
function gradeIssues(rows: GRow[]) {
  const iss: { bad: boolean; t: string }[] = [];
  const seen: Record<string, 1> = {};
  rows.forEach((r) => {
    const g = r.grade.trim().toUpperCase();
    if (!g) iss.push({ bad: true, t: 'A band has no grade letter.' });
    else if (seen[g]) iss.push({ bad: true, t: `Grade ${g} is listed twice.` }); else seen[g] = 1;
    if (r.min_score !== '' && r.max_score !== '' && +r.min_score > +r.max_score) iss.push({ bad: true, t: `${r.grade || 'A band'}: "from" is higher than "to".` });
  });
  const ok = rows.filter((r) => r.min_score !== '' && r.max_score !== '').map((r) => [+r.min_score, +r.max_score] as [number, number]).sort((a, b) => a[0] - b[0]);
  if (ok.length) {
    if (ok[0][0] > 0) iss.push({ bad: false, t: `Scores 0–${ok[0][0] - 1} have no grade.` });
    if (ok[ok.length - 1][1] < 100) iss.push({ bad: false, t: `Scores ${ok[ok.length - 1][1] + 1}–100 have no grade.` });
    for (let i = 1; i < ok.length; i++) {
      if (ok[i][0] > ok[i - 1][1] + 1) iss.push({ bad: false, t: `Scores ${ok[i - 1][1] + 1}–${ok[i][0] - 1} have no grade.` });
      if (ok[i][0] <= ok[i - 1][1]) iss.push({ bad: true, t: `Bands overlap at ${ok[i][0]}–${Math.min(ok[i][1], ok[i - 1][1])}.` });
    }
  }
  return iss;
}

export function SetGradesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/grades');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({ rows: (x.grades || []).map((g: any) => ({ grade: g.grade || '', min_score: String(g.min_score ?? ''), max_score: String(g.max_score ?? ''), remark: g.remark || '' })) as GRow[] }));
  const [busy, setBusy] = useState(false);
  const can = d ? canWrite(d, 'grades_edit') : false;
  const rows = dr.f?.rows || [];
  const issues = useMemo(() => gradeIssues(rows), [rows]);
  const setRows = (r: GRow[]) => dr.setF({ rows: r });
  const save = async () => {
    setBusy(true);
    const sorted = [...rows].sort((a, b) => (+b.max_score || 0) - (+a.max_score || 0));
    const r = await act(d.save_url, { 'grade[]': sorted.map((x) => x.grade), 'min_score[]': sorted.map((x) => x.min_score), 'max_score[]': sorted.map((x) => x.max_score), 'remark[]': sorted.map((x) => x.remark) });
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={can ? () => <SaveFooter dirty={dr.dirty} busy={busy} disabled={issues.some((x) => x.bad)} onSave={save} onUndo={() => dr.setF(dr.base)} sub={issues.some((x) => x.bad) ? 'Fix the problems first' : undefined} /> : undefined}>{() => {
      const counts = new Map<GRow, number>(); let total = 0;
      (d.spread || []).forEach(([v, n]: [number, number]) => { const b = bandFor(v, rows); total += n; if (b) counts.set(b, (counts.get(b) || 0) + n); });
      const sorted = [...rows].sort((a, b) => (+b.max_score || 0) - (+a.max_score || 0));
      return (
        <>
          <Head title="Grade scale" sub={`Pass mark ${d.pass_mark}% · used on every report card`}
            right={can ? <ActionMenu title="Grade scale" items={[
              { heading: 'Start from a preset' },
              ...Object.entries(PRESETS).map(([k, pr]) => ({ icon: 'color-wand-outline' as IconName, label: pr.label, onPress: async () => {
                if (rows.length && !(await confirm(`Use ${pr.label}?`, 'Your bands are replaced (until you save).', 'Use it'))) return;
                setRows(pr.rows.map(([g, a, b, rm]) => ({ grade: g, min_score: String(a), max_score: String(b), remark: rm })));
              } })),
            ]} /> : undefined} />
          {banner}
          {/* the scale on a 0–100 bar */}
          <View style={[s.card, { paddingVertical: 12 }]}>
            <View style={{ flexDirection: 'row', height: 28, borderRadius: 8, overflow: 'hidden', backgroundColor: tbg('#f1f5f9') }}>
              {[...sorted].reverse().map((r, i, arr) => {
                const w = Math.max(0, (+r.max_score || 0) - (+r.min_score || 0) + 1);
                return <View key={i} style={{ flexGrow: w, flexBasis: 0, backgroundColor: tbg(bandColor(arr.length - 1 - i, arr.length)), alignItems: 'center', justifyContent: 'center', marginRight: 1 }}>
                  <Text style={{ color: '#fff', fontSize: 10.5, fontWeight: '800' }} numberOfLines={1}>{r.grade}</Text></View>;
              })}
            </View>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: 4 }}>
              <Text style={{ fontSize: 11.5, color: C.muted }}>0</Text><Text style={{ fontSize: 11.5, color: C.muted }}>50</Text><Text style={{ fontSize: 11.5, color: C.muted }}>100</Text>
            </View>
            {d.spread_term && total ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>Counts below: {total} subject results from {d.spread_term}.</Text> : null}
          </View>
          {issues.length ? issues.map((x, i) => <Note key={i} tone={x.bad ? 'bad' : 'warn'} icon={x.bad ? 'close-circle-outline' : 'warning-outline'}>{x.t}</Note>) : rows.length ? <Note tone="good" icon="checkmark-circle-outline">Every score from 0 to 100 has exactly one grade.</Note> : null}
          {!rows.length ? <Blank icon="star-outline" title="No grade bands yet" text="Start from a preset in the menu, or add bands one by one." /> : null}
          {sorted.map((r) => {
            const i = rows.indexOf(r);
            const set = (patch: Partial<GRow>) => setRows(rows.map((x, j) => (j === i ? { ...x, ...patch } : x)));
            const n = counts.get(r) || 0;
            return (
              <View key={i} style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd(bandColor(sorted.indexOf(r), sorted.length)) }]}>
                <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 8 }}>
                  <View style={{ width: 70 }}><Field label="Grade" value={r.grade} editable={can} autoCapitalize="characters" onChangeText={(v) => set({ grade: v.toUpperCase() })} /></View>
                  <View style={{ flex: 1 }}><Field label="From" value={r.min_score} editable={can} keyboardType="number-pad" onChangeText={(v) => set({ min_score: v.replace(/\D/g, '') })} /></View>
                  <View style={{ flex: 1 }}><Field label="To" value={r.max_score} editable={can} keyboardType="number-pad" onChangeText={(v) => set({ max_score: v.replace(/\D/g, '') })} /></View>
                  {can ? <Pressable accessibilityLabel={`Remove ${r.grade}`} hitSlop={8} style={{ marginTop: 30 }} onPress={() => setRows(rows.filter((_, j) => j !== i))}><Icon name="trash-outline" size={19} color={C.faint} /></Pressable> : null}
                </View>
                <Field label="Remark" value={r.remark} editable={can} onChangeText={(v) => set({ remark: v })} />
                {total ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: -6 }}>{n} result{n === 1 ? '' : 's'} ({Math.round((100 * n) / total)}%) this term</Text> : null}
              </View>
            );
          })}
          {can ? <Button title="Add a band" icon="add" kind="soft" onPress={() => setRows([...rows, { grade: '', min_score: '', max_score: '', remark: '' }])} /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Behaviour traits ───────────────────────── */

type TRow = { key: string; label: string; is_active: boolean };
export function SetTraitsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/traits');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({ rows: (x.traits || []).map((t: any) => ({ key: t.key, label: t.label, is_active: !!t.is_active })) as TRow[] }));
  const [busy, setBusy] = useState(false);
  const can = d ? canWrite(d, 'traits_edit') : false;
  const rows = dr.f?.rows || [];
  const setRows = (r: TRow[]) => dr.setF({ rows: r });
  const save = async () => {
    setBusy(true);
    const r = await act(d.save_url, { 'key[]': rows.map((x) => x.key), 'label[]': rows.map((x) => x.label), 'active[]': rows.map((x, i) => (x.is_active ? String(i) : null)).filter(Boolean) });
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) p.refresh();
  };
  const move = (i: number, by: number) => { const j = i + by; if (j < 0 || j >= rows.length) return; const n = [...rows]; [n[i], n[j]] = [n[j], n[i]]; setRows(n); };
  return (
    <PageView p={p} footer={can ? () => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} /> : undefined}>{() => {
      const missing = (d.defaults || []).filter((x: any) => !rows.some((r) => r.key === x.key));
      return (
        <>
          <Head title="Behaviour traits" sub={`${rows.filter((r) => r.is_active).length} shown on report cards`}
            right={can && missing.length ? <ActionMenu title="Traits" items={[
              { icon: 'refresh-outline', label: `Add back ${plural(missing.length, 'standard trait')}`, onPress: () => setRows([...rows, ...missing.map((x: any) => ({ key: x.key, label: x.label, is_active: true }))]) },
            ]} /> : undefined} />
          {banner}
          {d.usage_term ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>{d.rated ? `${plural(d.rated, 'student')} rated in ${d.usage_term}.` : `No ratings yet in ${d.usage_term}.`} Ratings: {(d.rating_labels || []).map(([k, v]: any) => `${k} ${v}`).join(' · ')}</Text> : null}
          <View style={s.card}>
            {!rows.length ? <Text style={{ color: C.muted }}>No traits yet.</Text> : rows.map((r, i) => {
              const u = d.usage?.[r.key];
              return (
                <View key={r.key || `n${i}`} style={{ paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9'), opacity: r.is_active ? 1 : 0.6 }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <TextInput value={r.label} editable={can} accessibilityLabel={`Trait ${i + 1}`} placeholder="Trait name"
                      onChangeText={(v) => setRows(rows.map((x, j) => (j === i ? { ...x, label: v } : x)))}
                      style={{ flex: 1, fontSize: 15.5, color: C.ink, fontWeight: '600', paddingVertical: 6 }} />
                    {can ? (
                      <ActionMenu flat title={r.label || 'Trait'} items={[
                        { icon: r.is_active ? 'eye-off-outline' : 'eye-outline', label: r.is_active ? 'Hide from report cards' : 'Show on report cards', onPress: () => setRows(rows.map((x, j) => (j === i ? { ...x, is_active: !x.is_active } : x))) },
                        i > 0 && { icon: 'arrow-up', label: 'Move up', onPress: () => move(i, -1) },
                        i < rows.length - 1 && { icon: 'arrow-down', label: 'Move down', onPress: () => move(i, 1) },
                        { icon: 'trash-outline', label: 'Remove', danger: true, onPress: async () => {
                          if (u && !(await confirm(`Remove "${r.label}"?`, `${u.n} ratings this term use it. They're kept but no longer shown.`, 'Remove'))) return;
                          setRows(rows.filter((_, j) => j !== i));
                        } },
                      ]} />
                    ) : null}
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12 }}>{[!r.is_active && 'Hidden', u ? `rated ${u.n}× · average ${u.avg}` : 'not rated this term'].filter(Boolean).join(' · ')}</Text>
                </View>
              );
            })}
          </View>
          {can ? <Button title="Add a trait" icon="add" kind="soft" onPress={() => setRows([...rows, { key: '', label: '', is_active: true }])} /> : null}
          {d.rate_url ? <Button title="Rate students" icon="create-outline" kind="soft" style={{ marginTop: 8 }} onPress={() => openUrl(navigation, d.rate_url)} /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Assessments ───────────────────────── */

const KIND: Record<string, [string, IconName]> = { ca: ['Test', 'create-outline'], mid: ['Midterm / practical', 'flask-outline'], cbt: ['CBT', 'laptop-outline'], theory: ['Exam', 'document-text-outline'] };
type ARow = { id: string; name: string; short_name: string; max_score: string; kind?: string };

export function SetAssessmentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/assessments');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({ rows: (x.assessments || []).map((a: any) => ({ id: String(a.id), name: a.name, short_name: a.short_name || '', max_score: String(a.max_score ?? ''), kind: a.kind })) as ARow[] }));
  const [busy, setBusy] = useState(false);
  const can = d ? canWrite(d, 'assessments_edit') : false;
  const rows = dr.f?.rows || [];
  const setRows = (r: ARow[]) => dr.setF({ rows: r });
  const total = rows.reduce((n, r) => n + (Number(r.max_score) || 0), 0);
  const save = async () => {
    if (total !== 100 && !(await confirm(`Total is ${total}, not 100`, 'Report cards add the parts up as they are. Save anyway?', 'Save'))) return;
    setBusy(true);
    const r = await act(d.save_url, { 'id[]': rows.map((x) => x.id), 'name[]': rows.map((x) => x.name), 'short_name[]': rows.map((x) => x.short_name), 'max_score[]': rows.map((x) => x.max_score) });
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={can ? () => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} sub={`Total ${total}`} /> : undefined}>{() => {
      const marks = d.marks || {};
      return (
        <>
          <Head title="Assessments" sub="The parts of each subject's score"
            right={<ActionMenu items={[{ icon: 'calendar-outline', label: 'A term with its own split', onPress: () => navigation.navigate('TermAssessments', { url: '/settings/assessments/terms' }) }]} />} />
          {banner}
          <View style={[s.card, { paddingVertical: 12 }]}>
            <View style={{ flexDirection: 'row', height: 26, borderRadius: 8, overflow: 'hidden', backgroundColor: tbg('#f1f5f9') }}>
              {rows.map((r, i) => (
                <View key={i} style={{ flexGrow: Number(r.max_score) || 0, flexBasis: 0, backgroundColor: tbg(['#2563eb', '#7c3aed', '#0891b2', '#059669', '#d97706', '#db2777', '#4f46e5'][i % 7]), alignItems: 'center', justifyContent: 'center', marginRight: 1 }}>
                  <Text style={{ color: '#fff', fontSize: 10.5, fontWeight: '800' }} numberOfLines={1}>{r.short_name || r.name}</Text>
                </View>
              ))}
            </View>
            <Text style={{ marginTop: 8, fontWeight: '800', color: tfg(total === 100 ? C.good : C.warn) }}>Total {total}{total === 100 ? ' ✓' : ' — usually 100'}</Text>
          </View>
          {d.term_custom ? <Note tone="info" icon="information-circle-outline">{d.term_custom.name} uses its own maximums, set on the website (Settings → Assessments → per term).</Note> : null}
          {d.subject_overrides ? <Note tone="info" icon="information-circle-outline">{plural(d.subject_overrides, 'subject')} adjust the Midterm/Theory split for practicals.</Note> : null}
          {rows.map((r, i) => {
            const set = (patch: Partial<ARow>) => setRows(rows.map((x, j) => (j === i ? { ...x, ...patch } : x)));
            const ms: [number, number][] = marks[r.id] || [];
            const entered = ms.reduce((n, m) => n + m[1], 0);
            const above = ms.filter((m) => m[0] > (Number(r.max_score) || 0)).reduce((n, m) => n + m[1], 0);
            const k = r.kind ? KIND[r.kind] : null;
            return (
              <View key={r.id || `n${i}`} style={s.card}>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                  {k ? <Icon name={k[1]} size={16} color={C.slate} /> : null}
                  <Text style={{ flex: 1, marginLeft: k ? 6 : 0, color: C.muted, fontSize: 12.5 }}>{k ? k[0] : 'New'}{entered ? ` · ${entered} marks entered${d.marks_term ? ` in ${d.marks_term}` : ''}` : ''}</Text>
                  {can ? <ActionMenu flat title={r.name || 'Assessment'} items={[
                    i > 0 && { icon: 'arrow-up', label: 'Move up', onPress: () => { const n = [...rows]; [n[i - 1], n[i]] = [n[i], n[i - 1]]; setRows(n); } },
                    i < rows.length - 1 && { icon: 'arrow-down', label: 'Move down', onPress: () => { const n = [...rows]; [n[i + 1], n[i]] = [n[i], n[i + 1]]; setRows(n); } },
                    { icon: 'trash-outline', label: 'Remove', danger: true, onPress: async () => {
                      if (entered && !(await confirm(`Remove ${r.name}?`, `${entered} marks are entered for it. They're kept but stop counting.`, 'Remove'))) return;
                      setRows(rows.filter((_, j) => j !== i));
                    } },
                  ]} /> : null}
                </View>
                <Field label="Name" value={r.name} editable={can} onChangeText={(v) => set({ name: v })} placeholder="e.g. First CA" />
                <F2 a={<Field label="Short name" value={r.short_name} editable={can} onChangeText={(v) => set({ short_name: v })} placeholder="CA1" />}
                  b={<Field label="Max score" value={r.max_score} editable={can} keyboardType="number-pad" onChangeText={(v) => set({ max_score: v.replace(/\D/g, '') })} />} />
                {above ? <Note tone="warn" icon="warning-outline">{plural(above, 'mark')} already entered {above === 1 ? 'is' : 'are'} above {r.max_score}.</Note> : null}
              </View>
            );
          })}
          {can ? <Button title="Add an assessment" icon="add" kind="soft" onPress={() => setRows([...rows, { id: '', name: '', short_name: '', max_score: '10' }])} /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Timetable periods ───────────────────────── */

type SRow = { id: string; name: string; start_time: string; end_time: string; is_break: boolean; after_period: string; lessons: number };
export function SetSlotsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/timetable-slots');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const dr = useDraft(d, (x) => ({ rows: (x.slots || []).map((t: any) => ({ id: String(t.id), name: t.name || '', start_time: t.start_time || '', end_time: t.end_time || '', is_break: !!t.is_break, after_period: t.after_period != null ? String(t.after_period) : '', lessons: t.lessons || 0 })) as SRow[] }));
  const [busy, setBusy] = useState(false);
  const can = d ? canWrite(d, 'slots_edit') : false;
  const rows = dr.f?.rows || [];
  const setRows = (r: SRow[]) => dr.setF({ rows: r });
  const save = async () => {
    setBusy(true);
    const r = await act(d.save_url, { 'slot_id[]': rows.map((x) => x.id), 'name[]': rows.map((x) => x.name), 'start_time[]': rows.map((x) => x.start_time), 'end_time[]': rows.map((x) => x.end_time),
      'is_break[]': rows.map((x, i) => (x.is_break ? String(i) : null)).filter(Boolean), 'after_period[]': rows.map((x) => x.after_period) });
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={can ? () => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} /> : undefined}>{() => {
      const st = d.settings || {};
      const probs: string[] = [];
      rows.forEach((r, i) => {
        const a = toMin(r.start_time); const b = toMin(r.end_time);
        if (a != null && b != null && b <= a) probs.push(`${r.name}: ends before it starts.`);
        const nx = rows[i + 1]; const c = nx ? toMin(nx.start_time) : null;
        if (b != null && c != null && c < b) probs.push(`${r.name} overlaps ${nx.name}.`);
      });
      const periods = rows.filter((r) => !r.is_break).length;
      return (
        <>
          <Head title="Timetable periods" sub={`${plural(periods, 'period')} and ${plural(rows.length - periods, 'break')} a day`}
            right={canWrite(d, 'slots_generate') ? <ActionMenu title="Periods" items={[
              { icon: 'color-wand-outline', label: 'Rebuild from the school day', onPress: async () => {
                if (!(await confirm('Rebuild the periods?', `${st.periods_per_day || 8} periods of ${st.period_duration || 40} min from ${st.school_day_start || '08:20'}, with breaks after the 4th and 6th. Periods already used on timetables are kept but hidden.`, 'Rebuild'))) return;
                run(d.generate_url, {});
              } },
              d.urls?.academic && { icon: 'time-outline', label: 'Change the school day', onPress: () => openUrl(navigation, d.urls.academic) },
            ]} /> : undefined} />
          {banner}
          {probs.map((t) => <Note key={t} tone="bad" icon="warning-outline">{t}</Note>)}
          {d.lessons_total ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>{d.lessons_total} lessons on class timetables use these periods — changing times moves them too.</Text> : null}
          {!rows.length ? <Blank icon="calendar-outline" title="No periods yet" text="Rebuild them from the school day (menu)." /> : rows.map((r, i) => {
            const set = (patch: Partial<SRow>) => setRows(rows.map((x, j) => (j === i ? { ...x, ...patch } : x)));
            return (
              <View key={r.id} style={[s.card, r.is_break && { backgroundColor: tbg('#fffbeb') }]}>
                <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 8 }}>
                  <View style={{ flex: 1.3 }}><Field label="Name" value={r.name} editable={can} onChangeText={(v) => set({ name: v })} /></View>
                  <View style={{ flex: 1 }}><Field label="Starts" value={r.start_time} editable={can} keyboardType="number-pad" onChangeText={(v) => set({ start_time: cleanTime(v) })} placeholder="08:00" /></View>
                  <View style={{ flex: 1 }}><Field label="Ends" value={r.end_time} editable={can} keyboardType="number-pad" onChangeText={(v) => set({ end_time: cleanTime(v) })} placeholder="08:40" /></View>
                </View>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ flex: 1 }}><Check label="Break" value={r.is_break} onChange={(v) => can && set({ is_break: v })} /></View>
                  {r.is_break ? <View style={{ width: 120 }}><Field label="After period" value={r.after_period} editable={can} keyboardType="number-pad" onChangeText={(v) => set({ after_period: v.replace(/\D/g, '') })} /></View>
                    : <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.lessons ? `${r.lessons} lessons` : 'unused'}</Text>}
                </View>
              </View>
            );
          })}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Branches ───────────────────────── */

export function SetBranchesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/branches');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [b, setB] = useState<any>(null);
  const d = p.data;
  const open = (x?: any) => setB(x ? { id: x.id, url: x.edit_url, is_default: x.is_default, name: x.name, code: x.code || '', phone: x.phone || '', address: x.address || '', waec_centre: x.waec_centre || '', neco_centre: x.neco_centre || '', is_active: x.is_active, make_default: false }
    : { id: null, url: d.add_url, name: '', code: '', phone: '', address: '', waec_centre: '', neco_centre: '', is_active: true, make_default: false });
  const save = async () => {
    const f: any = { name: b.name, code: b.code, phone: b.phone, address: b.address, waec_centre: b.waec_centre, neco_centre: b.neco_centre };
    if (b.id) { if (b.is_active) f.is_active = 'on'; if (b.make_default) f.make_default = 'on'; }
    if (await run(b.url, f)) setB(null);
  };
  return (
    <PageView p={p}>{() => {
      const rows: any[] = d.branches || []; const un = d.unassigned || {};
      const total = rows.reduce((n, x) => n + (x.students || 0), 0) + (un.students || 0);
      return (
        <>
          <Head title="Branches" sub="Each campus, its people and its student-ID prefix"
            right={<ActionMenu items={[{ icon: 'add-circle-outline', label: 'Add a branch', onPress: () => open() }]} />} />
          {banner}
          <Tiles hero items={[
            { label: 'Active branches', value: rows.filter((x) => x.is_active).length },
            { label: 'Students', value: total },
            { label: 'Staff accounts', value: rows.reduce((n, x) => n + (x.staff || 0), 0) + (un.staff || 0) },
            !!un.students && { label: 'Students with no branch', value: un.students, tone: 'mid', sub: 'Count under the default' },
          ]} />
          {!rows.length ? (
            <Blank icon="git-branch-outline" title="One school, one campus" text="Add branches only if the school has more than one campus. Each branch sees only its own students and staff.">
              <Button title="Add the first branch" icon="add" onPress={() => open()} />
            </Blank>
          ) : rows.map((x) => {
            const share = total ? Math.round((100 * (x.students || 0)) / total) : 0;
            return (
              <Pressable key={x.id} onPress={() => open(x)} accessibilityRole="button" accessibilityLabel={`Edit ${x.name}`} style={[s.card, !x.is_active && { opacity: 0.6 }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ minWidth: 44, height: 44, paddingHorizontal: 6, borderRadius: 12, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center' }}>
                    <Text style={{ color: C.brand, fontWeight: '800' }}>{x.code || x.name.slice(0, 2).toUpperCase()}</Text>
                  </View>
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: '800' }}>{x.name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{[x.phone, x.address].filter(Boolean).join(' · ') || 'No contact details'}</Text>
                  </View>
                  <Icon name="create-outline" size={18} color={C.faint} />
                </View>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 8 }}>
                  {x.is_default ? <Pill text="Default" tint="green" /> : null}
                  {!x.is_active ? <Pill text="Inactive" tint="rose" /> : null}
                  {x.code ? <Pill text={`IDs ${x.code}#####`} tint="slate" /> : <Pill text="No code — school prefix" tint="amber" />}
                  {x.waec_centre ? <Pill text={`WAEC ${x.waec_centre}`} tint="sky" /> : null}
                  {x.neco_centre ? <Pill text={`NECO ${x.neco_centre}`} tint="sky" /> : null}
                </View>
                <Text style={{ color: C.slate, marginTop: 8 }}>{x.students} students · {x.staff} staff · {x.classes} classes this term</Text>
                <View style={{ height: 5, borderRadius: 3, backgroundColor: tbg('#e2e8f0'), marginTop: 6, overflow: 'hidden' }}><View style={{ width: `${share}%`, height: 5, backgroundColor: C.brand }} /></View>
              </Pressable>
            );
          })}
          <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18 }}>Central staff see every branch; branch staff see only their own. The default branch holds new and unassigned records. A branch's code becomes its student-ID prefix.</Text>
          <Sheet open={!!b} title={b?.id ? `Edit ${b.name}` : 'Add a branch'} onClose={() => setB(null)}>
            {b ? (
              <>
                <Field label="Branch name" value={b.name} onChangeText={(v) => setB({ ...b, name: v })} placeholder="e.g. Jemila" />
                <Field label={`Code — IDs start with it, e.g. ${b.code || 'JM'}00042`} value={b.code} autoCapitalize="characters" onChangeText={(v) => setB({ ...b, code: v.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 10) })} />
                <Field label="Phone" value={b.phone} keyboardType="phone-pad" onChangeText={(v) => setB({ ...b, phone: v })} />
                <Field label="Address" value={b.address} onChangeText={(v) => setB({ ...b, address: v })} />
                <F2 a={<Field label="WAEC centre (7 digits)" value={b.waec_centre} keyboardType="number-pad" onChangeText={(v) => setB({ ...b, waec_centre: v.replace(/\D/g, '').slice(0, 7) })} />}
                  b={<Field label="NECO centre" value={b.neco_centre} autoCapitalize="characters" onChangeText={(v) => setB({ ...b, neco_centre: v.toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 12) })} />} />
                {b.id ? <Check label="Active" sub={b.is_default ? 'The default branch is always active' : 'Inactive branches are hidden from pickers'} value={b.is_active} onChange={(v) => !b.is_default && setB({ ...b, is_active: v })} /> : null}
                {b.id && !b.is_default ? <Check label="Make this the default branch" sub="Unassigned records belong here" value={b.make_default} onChange={(v) => setB({ ...b, make_default: v })} /> : null}
                <Button title={b.id ? 'Save changes' : 'Add branch'} icon="checkmark" disabled={!b.name.trim()} onPress={save} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Backups ───────────────────────── */

const size = (n: number) => (n >= 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`);
export function SetBackupScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/backup');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [busy, setBusy] = useState(false);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const days = d.last_backup_days; const ok = days != null && days <= 7;
      return (
        <>
          <Head title="Backups" sub="Keep a copy of the school's data somewhere safe" />
          {banner}
          <View style={[s.card, { backgroundColor: tbg(ok ? '#ecfdf5' : '#fffbeb') }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Icon name={ok ? 'shield-checkmark-outline' : 'warning-outline'} size={28} color={tfg(ok ? '#047857' : '#b45309')} />
              <View style={{ flex: 1, marginLeft: 10 }}>
                <Text style={{ fontWeight: '800', color: C.ink }}>{days == null ? 'No snapshot yet' : `Last snapshot ${ago(days).toLowerCase()}`}</Text>
                <Text style={{ color: C.slate, fontSize: 12.5 }}>{ok ? 'Snapshots are taken every day. Download one now and then to keep a copy off the server.' : 'Take a snapshot now, and download a copy to keep off the server.'}</Text>
              </View>
            </View>
            <Button title="Snapshot now" icon="camera-outline" busy={busy} style={{ marginTop: 10 }} onPress={async () => { setBusy(true); await run(d.create_url, {}); setBusy(false); }} />
          </View>
          <Tiles hero items={[
            { label: 'Database size', value: size(d.db_size || 0) },
            { label: 'Students', value: d.counts?.students },
            { label: 'Sessions', value: d.counts?.sessions, sub: `${d.counts?.terms} terms` },
            { label: 'Users', value: d.counts?.users },
          ]} />
          <View style={s.card}>
            <Line first title="Download full backup" sub="The whole database (.db) — used to restore" lead={<Icon name="download-outline" size={20} color={C.brand} />} onPress={() => download(d.download_url, 'School backup')} />
            <Line title="Export as JSON" sub="Readable data for other software" lead={<Icon name="code-slash-outline" size={20} color={C.brand} />} onPress={() => download(d.export_json_url, 'School data')} />
          </View>
          <Panel icon="archive-outline" title="Snapshots on the server" sub={plural((d.backups || []).length, 'snapshot')}>
            {!(d.backups || []).length ? <Text style={{ color: C.muted }}>None yet — they appear daily, or when you tap Snapshot now.</Text> : d.backups.map((b: any, i: number) => (
              <Line key={b.name} first={!i} title={b.modified} sub={`${b.name} · ${size(b.size)}`} lead={<Icon name="time-outline" size={18} color={C.slate} />}
                right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>{i === 0 ? <Pill text="Latest" tint="green" /> : null}<Icon name="download-outline" size={18} color={C.brand} /></View>}
                onPress={() => download(b.download_url, b.name)} />
            ))}
          </Panel>
          <Note tone="info" icon="information-circle-outline">Restoring replaces all of the school's data, so it's done on the website (Settings → Backup & restore), where you can choose the file and confirm.</Note>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Audit log ───────────────────────── */

function verb(a: string): [IconName, string] {
  const x = (a || '').toLowerCase();
  if (/delete|remove|clear|purge/.test(x)) return ['trash-outline', C.bad];
  if (/restore|backup|import/.test(x)) return ['server-outline', C.warn];
  if (/permission|role|grant|group/.test(x)) return ['key-outline', C.warn];
  if (/password|mfa|login|logout|lock/.test(x)) return ['lock-closed-outline', '#2563eb'];
  if (/create|add|new|invite|admit/.test(x)) return ['add-circle-outline', C.good];
  if (/update|edit|change|set|save/.test(x)) return ['create-outline', '#2563eb'];
  if (/pay|fee|invoice|receipt/.test(x)) return ['cash-outline', C.good];
  return ['ellipse-outline', C.slate];
}
const human = (a: string) => (a || '').replace(/[._]+/g, ' ');

export function SetAuditScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/audit');
  const [q, setQ] = useState<string | null>(null);
  const [open, setOpen] = useState<number | null>(null);
  const [more, setMore] = useState(false);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {}; const fl = d.filters || {};
      const pg = d.pagination || { page: 1, pages: 1, total: 0 };
      const range = !fl.from && !fl.to ? 'all' : fl.to ? 'custom' : fl.from === st.today_iso ? 'today' : fl.from === st.week_iso ? 'week' : fl.from === st.month_iso ? 'month' : 'custom';
      const go = (patch: any) => p.go({ ...patch, page: patch.page || '' });
      const days: { day: string; label: string; rows: any[] }[] = [];
      (d.logs || []).forEach((l: any) => { const last = days[days.length - 1]; if (last && last.day === l.day) last.rows.push(l); else days.push({ day: l.day, label: l.day_label, rows: [l] }); });
      const filtered = ['q', 'action', 'user', 'from', 'to'].some((k) => fl[k]);
      return (
        <>
          <Head title="Audit log" sub="Every sensitive change: who, what, when. Entries can't be edited." />
          <Tiles hero items={[
            { label: 'Today', value: st.today ?? '—' }, { label: 'Last 7 days', value: st.week ?? '—' },
            { label: 'People active · 7 days', value: st.people ?? '—' }, { label: 'Deletes & access changes', value: st.risky ?? '—', tone: st.risky ? 'mid' : undefined, sub: 'last 7 days' },
          ]} />
          <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 8 }}>
            <View style={{ flex: 1 }}>
              <Field label="" value={q ?? fl.q ?? ''} onChangeText={setQ} placeholder="Search action, person, record…" returnKeyType="search" onSubmitEditing={() => go({ q: q ?? '' })} />
            </View>
            <Pressable accessibilityLabel="More filters" onPress={() => setMore(!more)} style={{ marginTop: 4, width: 46, height: 46, borderRadius: 12, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(more ? C.brand : '#fff'), borderWidth: 1, borderColor: C.line }}>
              <Icon name="options-outline" size={20} color={tfg(more ? '#fff' : C.slate)} />
            </Pressable>
          </View>
          <ChoiceChips items={[{ value: 'all', label: 'All time' }, { value: 'today', label: 'Today' }, { value: 'week', label: '7 days' }, { value: 'month', label: '30 days' }, ...(range === 'custom' ? [{ value: 'custom', label: 'Custom' }] : [])]}
            value={range} onChange={(v) => v && v !== 'custom' && go({ from: v === 'all' ? '' : st[v + '_iso'], to: '' })} />
          {more ? (
            <View style={[s.card, { paddingBottom: 6 }]}>
              <Select label="Action" value={fl.action || ''} blank="All actions" options={(d.actions || []).map((a: string) => ({ value: a, label: human(a) }))} onChange={(v) => go({ action: v || '' })} />
              <Field label="Person" value={fl.user || ''} onChangeText={() => {}} onEndEditing={(e: any) => go({ user: e.nativeEvent.text })} placeholder="Name" />
              <F2 a={<Field label="From (YYYY-MM-DD)" value={fl.from || ''} onEndEditing={(e: any) => go({ from: e.nativeEvent.text })} onChangeText={() => {}} />}
                b={<Field label="To (YYYY-MM-DD)" value={fl.to || ''} onEndEditing={(e: any) => go({ to: e.nativeEvent.text })} onChangeText={() => {}} />} />
            </View>
          ) : null}
          {filtered ? <Button title={`Clear filters · ${plural(pg.total, 'entry', 'entries')}`} icon="close" kind="soft" style={{ marginBottom: 10 }} onPress={() => { setQ(null); p.goUrl(d.base_url); }} /> : null}
          {!days.length ? <Blank icon="clipboard-outline" title={filtered ? 'Nothing matches' : 'Nothing recorded yet'} text={filtered ? 'Try a wider period or fewer filters.' : 'Sensitive actions appear here as people use the app.'} /> : days.map((g) => (
            <Panel key={g.day} title={g.label} sub={plural(g.rows.length, 'entry', 'entries')}>
              {g.rows.map((l, i) => {
                const [ic, col] = verb(l.action); const isOpen = open === l.id;
                return (
                  <View key={l.id} style={{ borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <Pressable onPress={() => setOpen(isOpen ? null : l.id)} accessibilityRole="button" accessibilityState={{ expanded: isOpen }} style={{ flexDirection: 'row', paddingVertical: 9 }}>
                      <Icon name={ic} size={18} color={tfg(col)} />
                      <View style={{ flex: 1, marginLeft: 10 }}>
                        <Text style={{ color: C.ink }}><Text style={{ fontWeight: '800' }}>{l.user}</Text> {human(l.action)}{l.target_label ? <Text style={{ fontStyle: 'italic' }}> · {l.target_label}</Text> : null}</Text>
                        <Text style={{ color: C.muted, fontSize: 12 }}>{[l.time, l.role, l.branch].filter(Boolean).join(' · ')}</Text>
                      </View>
                      <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={15} color={C.faint} />
                    </Pressable>
                    {isOpen ? (
                      <View style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 10, padding: 10, marginBottom: 8 }}>
                        {[['Detail', l.detail], ['Record', l.target_type ? `${l.target_type}${l.target_label ? ' — ' + l.target_label : ''}` : ''], ['When', l.created_at], ['Action code', l.action], ['IP address', l.ip_address], ['Device', l.user_agent]]
                          .filter(([, v]) => v).map(([k, v]) => (
                            <View key={k} style={{ marginBottom: 6 }}><Text style={{ color: C.muted, fontSize: 11.5, fontWeight: '700' }}>{k}</Text><Text selectable style={{ color: C.ink, fontSize: 13 }}>{v}</Text></View>
                          ))}
                        <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
                          <Button title={`All by ${l.user}`} kind="soft" onPress={() => go({ user: l.user, q: '' })} />
                          <Button title={`All "${human(l.action)}"`} kind="soft" onPress={() => go({ action: l.action })} />
                        </View>
                      </View>
                    ) : null}
                  </View>
                );
              })}
            </Panel>
          ))}
          {pg.pages > 1 ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
              <Button title="Newer" icon="chevron-back" kind="soft" disabled={!pg.has_prev} onPress={() => p.go({ page: pg.prev_page })} />
              <Text style={{ color: C.muted }}>Page {pg.page} of {pg.pages}</Text>
              <Button title="Older" kind="soft" disabled={!pg.has_next} onPress={() => p.go({ page: pg.next_page })} />
            </View>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── AI result reading ───────────────────────── */

export function SetOcrScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/ocr');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({ engine: x.engine || 'auto', enabled: !!x.enabled, model: x.model || '', api_key: '' }));
  const [busy, setBusy] = useState(false);
  const [testing, setTesting] = useState(false);
  const f = dr.f;
  const save = async (extra: any = {}) => {
    setBusy(true);
    const r = await act(d.submit_url, { engine: f!.engine, model: f!.model, enabled: f!.enabled ? 'on' : '', api_key: f!.api_key, ...extra });
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={() => <SaveFooter dirty={dr.dirty} busy={busy} onSave={() => save()} onUndo={() => dr.setF(dr.base)} />}>{() => {
      if (!f) return null;
      const mi = (d.model_info || []).find((m: any) => m.id === f.model);
      return (
        <>
          <Head title="AI result reading" sub="Read handwritten score sheets and WAEC/JAMB slips from photos" />
          {banner}
          <View style={[s.card, { backgroundColor: tbg(d.active ? '#ecfdf5' : '#f8fafc') }]}>
            <Text style={{ fontWeight: '800', color: tfg(d.active ? '#047857' : C.slate) }}>{d.active ? 'On — photos are read with Claude' : 'Off'}</Text>
            <Text style={{ color: C.slate, fontSize: 12.5, marginTop: 2 }}>{d.has_key ? `Key ${d.key_masked}${d.key_source === 'env' ? ' (from the server)' : ''}` : 'No API key yet.'}{d.anthropic_installed === false ? ' The server is missing the anthropic library.' : ''}</Text>
            {d.last_error ? <Text style={{ color: C.bad, fontSize: 12.5, marginTop: 4 }}>Last error: {String(d.last_error)}</Text> : null}
          </View>
          <Panel icon="scan-outline" title="Reader">
            <Seg value={f.engine} onChange={dr.put('engine')} options={[{ value: 'auto', label: 'Automatic' }, { value: 'claude', label: 'Claude' }, { value: 'tesseract', label: 'Tesseract' }]} />
            {(d.engine_status || []).map((e: any) => (
              <View key={e.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 3 }}>
                <Icon name={e.available ? 'checkmark-circle' : 'ellipse-outline'} size={16} color={tfg(e.available ? C.good : C.faint)} />
                <Text style={{ flex: 1, marginLeft: 6, color: C.ink, fontSize: 13 }}>{e.label}{e.hint ? <Text style={{ color: C.muted }}> — {e.hint}</Text> : null}</Text>
              </View>
            ))}
            <Check label="Use Claude for WAEC/JAMB slips" value={f.enabled} onChange={dr.put('enabled')} />
          </Panel>
          <Panel icon="key-outline" title="Anthropic API key">
            <Field label={d.has_key ? 'New key (blank keeps the saved one)' : 'API key'} value={f.api_key} onChangeText={dr.put('api_key')} secureTextEntry autoCapitalize="none" autoCorrect={false} placeholder="sk-ant-…" />
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>Stored encrypted; it is never shown again in full. Get one at console.anthropic.com → API Keys.</Text>
            <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
              <Button title="Test the key" icon="flash-outline" kind="soft" busy={testing} onPress={async () => {
                setTesting(true); const r = await act(d.test_url, { api_key: f.api_key, model: f.model }); setTesting(false);
                notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
              }} />
              {d.has_key && d.key_source !== 'env' ? <Button title="Remove key" kind="soft" onPress={async () => {
                if (await confirm('Remove the API key?', 'Photos will no longer be read with Claude.', 'Remove')) save({ clear_key: 'on' });
              }} /> : null}
            </View>
          </Panel>
          <Panel icon="hardware-chip-outline" title="Model">
            {(d.model_info || []).map((m: any, i: number) => {
              const on = m.id === f.model;
              return (
                <Pressable key={m.id} accessibilityRole="radio" accessibilityState={{ checked: on }} onPress={() => dr.put('model')(m.id)}
                  style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <Icon name={on ? 'radio-button-on' : 'radio-button-off'} size={20} color={tfg(on ? C.brand : C.faint)} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: on ? '800' : '600' }}>{m.name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{m.note}</Text>
                  </View>
                  <Text style={{ color: C.slate, fontSize: 12.5 }}>~${m.per_100} / 100 sheets</Text>
                </Pressable>
              );
            })}
            {mi?.thinks ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>This model also thinks before answering, billed on top.</Text> : null}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Online fee payments ───────────────────────── */

export function SetPaymentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/payments');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const dr = useDraft(d, (x) => ({ provider: x.provider || 'paystack', public_key: x.public_key || '', secret_key: '', extra: '' }));
  const [busy, setBusy] = useState(false);
  const f = dr.f;
  return (
    <PageView p={p} footer={() => <SaveFooter dirty={dr.dirty} busy={busy} onUndo={() => dr.setF(dr.base)} onSave={async () => {
      setBusy(true); await run(d.submit_url, f!); setBusy(false);
    }} />}>{() => {
      if (!f) return null;
      const o = d.online || {};
      return (
        <>
          <Head title="Online fee payments" sub="Parents pay fees online; the money goes straight to the school's account" />
          {banner}
          <View style={[s.card, { backgroundColor: tbg(d.configured ? '#ecfdf5' : '#fffbeb') }]}>
            <Text style={{ fontWeight: '800', color: tfg(d.configured ? '#047857' : '#b45309') }}>{d.configured ? 'Connected — parents can pay online' : 'Not set up — parents can’t pay online yet'}</Text>
            {d.configured ? <Text style={{ color: C.slate, marginTop: 4 }}>Last 30 days: {o.count} online payment{o.count === 1 ? '' : 's'}, ₦{Number(o.total || 0).toLocaleString()}{o.last ? ` · last on ${o.last}` : ''}</Text> : null}
          </View>
          <Panel icon="card-outline" title="Payment provider">
            <Select label="Provider" value={f.provider} options={(d.providers || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={dr.put('provider')} />
            <Field label="Public key" value={f.public_key} autoCapitalize="none" autoCorrect={false} onChangeText={dr.put('public_key')} placeholder={f.provider === 'paystack' ? 'pk_live_…' : ''} />
            <Field label={d.configured ? 'Secret key (blank keeps the saved one)' : 'Secret key'} value={f.secret_key} secureTextEntry autoCapitalize="none" autoCorrect={false} onChangeText={dr.put('secret_key')} placeholder={f.provider === 'paystack' ? 'sk_live_…' : ''} />
            {f.provider !== 'paystack' ? <Field label={d.has_extra ? 'Extra credential (blank keeps the saved one)' : 'Extra credential (if your provider needs one)'} value={f.extra} secureTextEntry autoCapitalize="none" onChangeText={dr.put('extra')} /> : null}
            <Text style={{ color: C.muted, fontSize: 12.5 }}>The secret key is stored encrypted and never shown again.</Text>
          </Panel>
          <Panel icon="link-outline" title="Webhook address">
            <Text selectable style={{ color: C.ink, fontWeight: '600' }}>{d.webhook_url}</Text>
            <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>Paste this into your provider's dashboard so payments are confirmed even if the parent closes the page.</Text>
          </Panel>
          {d.configured ? <Button title="Turn off online payments" icon="power-outline" kind="soft" onPress={async () => {
            if (await confirm('Remove the payment keys?', 'Online fee payment stops until keys are added again.', 'Remove')) run(d.submit_url, { action: 'clear' });
          }} /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── My notifications ───────────────────────── */

const CH_ICON: Record<string, IconName> = { inapp: 'notifications-outline', email: 'mail-outline', sms: 'chatbubble-outline', push: 'phone-portrait-outline' };
export function SetNotificationsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/notifications');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({ ch: { ...(x.prefs || {}) } as Record<string, boolean>, topics: { ...(x.push_topic_prefs || {}) } as Record<string, boolean> }));
  const [busy, setBusy] = useState(false);
  const f = dr.f;
  const save = async () => {
    const fields: any = {};
    Object.entries(f!.ch).forEach(([k, v]) => { if (v) fields['ch_' + k] = 'on'; });
    Object.entries(f!.topics).forEach(([k, v]) => { if (v) fields['pushcat_' + k] = 'on'; });
    setBusy(true); const r = await act(d.submit_url, fields); setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) dr.setBase(f);
  };
  return (
    <PageView p={p} footer={() => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} />}>{() => {
      if (!f) return null;
      if (!d.has_user) return <Blank icon="person-outline" title="Sign in with a staff account" text="Notification preferences belong to a staff account." />;
      return (
        <>
          <Head title="My notifications" sub="Which alerts you get, and where" />
          {banner}
          <Panel icon="megaphone-outline" title="Where to send them">
            {(d.channels || []).map((c: any, i: number) => {
              const r = d.ready?.[c.id] || {};
              const why = !r.server ? 'The school hasn’t set this up yet' : !r.target ? (c.id === 'email' ? 'Add an email to your account' : c.id === 'sms' ? 'Add a phone number to your account' : c.id === 'push' ? 'Not switched on in any browser yet' : '') : r.to || '';
              return (
                <View key={c.id} style={{ flexDirection: 'row', alignItems: 'center', borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <Icon name={CH_ICON[c.id] || 'ellipse-outline'} size={19} color={C.slate} />
                  <View style={{ flex: 1, marginLeft: 8 }}>
                    <Check label={c.label} sub={why} value={!!f.ch[c.id]} onChange={(v) => dr.setF({ ...f, ch: { ...f.ch, [c.id]: v } })} />
                  </View>
                  {r.server && r.target ? null : <Pill text="Won't arrive yet" tint="amber" />}
                </View>
              );
            })}
          </Panel>
          {f.ch.push ? (
            <Panel icon="layers-outline" title="Push alerts about">
              {(d.push_topics || []).map((t: any) => <Check key={t.id} label={t.label} value={!!f.topics[t.id]} onChange={(v) => dr.setF({ ...f, topics: { ...f.topics, [t.id]: v } })} />)}
            </Panel>
          ) : null}
          {!d.flag_on ? <Note tone="info" icon="information-circle-outline">Your choices are saved; today only the in-app bell follows them.</Note> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Staff alerts (school-wide) ───────────────────────── */
export function SetStaffAlertsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/settings/staff-alerts');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({
    on: Object.fromEntries((x.kinds || []).map((k: any) => [k.id, !!k.on])) as Record<string, boolean>,
    at: Object.fromEntries((x.kinds || []).filter((k: any) => k.at).map((k: any) => [k.id, k.at])) as Record<string, string>,
    lesson_minutes: String(x.lesson_minutes || 5), score_deadline: x.score_deadline || '',
    quiet_on: !!x.quiet_on, quiet_from: x.quiet_from || '21:00', quiet_to: x.quiet_to || '06:00',
  }));
  const [busy, setBusy] = useState(false);
  const f = dr.f;
  const hm = (t: string) => /^([01]\d|2[0-3]):[0-5]\d$/.test(t);
  const save = async () => {
    const bad = [...Object.values(f!.at), f!.quiet_from, f!.quiet_to].find((t) => !hm(t));
    if (bad !== undefined) return notify('error', `“${bad}” isn't a time. Use 24-hour HH:MM, like 07:30.`);
    if (f!.score_deadline && !/^\d{4}-\d{2}-\d{2}$/.test(f!.score_deadline)) return notify('error', 'Write the deadline as YYYY-MM-DD, or leave it blank.');
    const fields: any = { lesson_minutes: f!.lesson_minutes, score_deadline: f!.score_deadline, quiet_from: f!.quiet_from, quiet_to: f!.quiet_to };
    Object.entries(f!.on).forEach(([k, v]) => { if (v) fields['on_' + k] = 'on'; });
    Object.entries(f!.at).forEach(([k, v]) => { fields['at_' + k] = v; });
    if (f!.quiet_on) fields.quiet_on = 'on';
    setBusy(true); const r = await act(d.submit_url, fields); setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) dr.setBase(f);
  };
  return (
    <PageView p={p} footer={() => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} />}>{() => {
      if (!f) return null;
      return (
        <>
          <Head title="Staff alerts" sub="What teachers and admins hear about, for the whole school" />
          {banner}
          <Panel icon="notifications-outline" title="What staff hear about">
            {(d.kinds || []).map((k: any, i: number) => (
              <View key={k.id} style={{ borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9'), paddingVertical: 2 }}>
                <Check label={k.label} sub={k.about} value={!!f.on[k.id]} onChange={(v) => dr.setF({ ...f, on: { ...f.on, [k.id]: v } })} />
                {f.on[k.id] && k.at ? <Field label="At (HH:MM)" icon="time-outline" value={f.at[k.id] || ''} onChangeText={(t) => dr.setF({ ...f, at: { ...f.at, [k.id]: t.trim() } })} keyboardType="numbers-and-punctuation" maxLength={5} /> : null}
                {f.on[k.id] && k.id === 'lesson' ? <Field label="Minutes before the lesson" icon="hourglass-outline" value={f.lesson_minutes} onChangeText={(t) => dr.setF({ ...f, lesson_minutes: t.replace(/\D/g, '') })} keyboardType="number-pad" maxLength={2} /> : null}
              </View>
            ))}
          </Panel>
          <Panel icon="calendar-outline" title="Score deadline">
            <Field label="Scores due on (YYYY-MM-DD, blank for none)" icon="calendar-outline" value={f.score_deadline} onChangeText={(t) => dr.setF({ ...f, score_deadline: t.trim() })} keyboardType="numbers-and-punctuation" maxLength={10} />
          </Panel>
          <Panel icon="moon-outline" title="Quiet hours">
            <Check label="Hold staff phone alerts overnight" sub="They still go in the bell; the push comes in the morning. Security alerts are never held." value={f.quiet_on} onChange={(v) => dr.setF({ ...f, quiet_on: v })} />
            {f.quiet_on ? (
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <View style={{ flex: 1 }}><Field label="From" icon="moon-outline" value={f.quiet_from} onChangeText={(t) => dr.setF({ ...f, quiet_from: t.trim() })} maxLength={5} keyboardType="numbers-and-punctuation" /></View>
                <View style={{ flex: 1 }}><Field label="To" icon="sunny-outline" value={f.quiet_to} onChangeText={(t) => dr.setF({ ...f, quiet_to: t.trim() })} maxLength={5} keyboardType="numbers-and-punctuation" /></View>
              </View>
            ) : null}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Test student ───────────────────────── */

export function SetTestStudentScreen({ route }: any) {
  const p = useSite(route.params?.url || '/settings/test-student');
  const { notify, banner } = useNotice();
  const d = p.data;
  const dr = useDraft(d, (x) => ({
    first_name: x.first_name || '', middle_name: x.middle_name || '', surname: x.surname || '',
    gender: x.gender || '', login_id: x.login_id || 'TEST-STUDENT', class_key: x.class_key || '', password: '',
    jamb: (x.jamb_subjects || []) as string[],
    ...Object.fromEntries(Object.entries(x.choices || {}).map(([k, v]) => [k, v ? String(v) : ''])),
  }));
  const [busy, setBusy] = useState(false);
  const uniOpts = useMemo(() => (d?.universities || []).map((u: any) => ({ value: String(u.id), label: u.name })), [d]);
  const courseOpts = useMemo(() => (d?.courses || []).map((c: any) => ({ value: String(c.id), label: c.name })), [d]);
  const f = dr.f;
  const set = (k: string, v: any) => dr.setF({ ...f!, [k]: v });
  const save = async () => {
    if (!f!.first_name.trim() || !f!.surname.trim()) return notify('error', 'Enter a first name and a surname.');
    if (!f!.gender) return notify('error', 'Choose a gender.');
    if (!d.exists && f!.password.length < 4) return notify('error', 'Choose a password of at least 4 characters.');
    const { jamb, ...rest } = f!;
    setBusy(true); const r = await act(d.submit_url, { action: 'save', ...rest, jamb_subjects_sent: '1', 'jamb_subjects[]': jamb, choices_sent: '1' }); setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) { p.refresh(); }
  };
  const other = async (action: 'fresh' | 'remove') => {
    const ok = action === 'fresh'
      ? await confirm('Start fresh?', 'Its answers, streaks, badges and papers are cleared. The details and password stay.', 'Start fresh')
      : await confirm('Remove the test student?', 'It will be signed out and can no longer sign in.', 'Remove');
    if (!ok) return;
    setBusy(true); const r = await act(d.submit_url, { action }); setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={() => <SaveFooter dirty={dr.dirty} busy={busy} onSave={save} onUndo={() => dr.setF(dr.base)} />}>{() => {
      if (!f) return null;
      return (
        <>
          <Head title="Test student" sub="Your own student account for trying the student app exactly as a student would" />
          {banner}
          <Panel icon="person-outline" title={d.exists ? 'Its details' : 'Make the test student'}>
            <Field label="First name" icon="person-outline" value={f.first_name} onChangeText={(t) => set('first_name', t)} maxLength={50} />
            <Field label="Middle name (optional)" icon="person-outline" value={f.middle_name} onChangeText={(t) => set('middle_name', t)} maxLength={50} />
            <Field label="Surname" icon="person-outline" value={f.surname} onChangeText={(t) => set('surname', t)} maxLength={50} />
            <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', marginTop: 4, marginBottom: 6 }}>GENDER</Text>
            <ChoiceChips value={f.gender} items={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} onChange={(v: any) => set('gender', v)} />
            <View style={{ height: 10 }} />
            <Select label="Class (what it sees: timetable, class exams, the JAMB countdown in SS3…)" value={f.class_key} blank="No class"
              options={(d.classes || []).map((c: any) => ({ value: c.key, label: c.name }))} onChange={(v) => set('class_key', v)} />
            <Field label="Student ID (what it signs in with)" icon="id-card-outline" value={f.login_id} onChangeText={(t) => set('login_id', t.trim())} autoCapitalize="characters" maxLength={20} />
            <Field label={d.exists ? 'New password (blank keeps the current one)' : 'Password (at least 4 characters)'} icon="lock-closed-outline" value={f.password}
              onChangeText={(t) => set('password', t)} secureTextEntry autoCapitalize="none" />
            <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', marginTop: 4 }}>JAMB SUBJECTS · UP TO {d.jamb_max || 4}</Text>
            <Text style={{ color: C.muted, fontSize: 12, marginBottom: 6 }}>They give it the daily mix, the countdown plan, practice papers and the projected score. It still studies every subject.</Text>
            <ChoiceChips multi value={f.jamb} items={(d.jamb_options || []).map((j: string) => ({ value: j, label: j }))}
              onChange={(v: any) => { const list = Array.isArray(v) ? v : []; if (list.length > (d.jamb_max || 4)) return notify('error', `Choose at most ${d.jamb_max || 4} JAMB subjects.`); set('jamb', list); }} />
            <View style={{ height: 8 }} />
            <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', marginTop: 4 }}>UNIVERSITY AND COURSE</Text>
            <Text style={{ color: C.muted, fontSize: 12, marginBottom: 6 }}>1st and 2nd choice, as on a student's record. They give it the admission chances, the JAMB target and the PUTME pages.{d.jamb_target ? ` JAMB target now: ${d.jamb_target}.` : ''}</Text>
            {([['1st', 'target_university_id', 'target_course_id'], ['2nd', 'target2_university_id', 'target2_course_id']] as const).map(([n, uk, ck]) => (
              <View key={n}>
                <Select label={`${n} choice university`} value={(f as any)[uk] || ''} blank="None"
                  options={uniOpts} onChange={(v) => set(uk, v ? String(v) : '')} />
                <Select label={`${n} choice course`} value={(f as any)[ck] || ''} blank="None"
                  options={courseOpts} onChange={(v) => set(ck, v ? String(v) : '')} />
              </View>
            ))}
            <View style={{ height: 8 }} />
            {!dr.dirty && !d.exists ? <Button title="Make the test student" icon="person-add-outline" onPress={save} busy={busy} style={{ marginTop: 8 }} /> : null}
          </Panel>
          <Panel icon="shield-checkmark-outline" title="Kept apart from the school">
            {['Studies every subject.',
              'Not on class lists, attendance, score sheets, broadsheets, report cards or promotion.',
              'Not in CBT or mock results, leaderboards, analytics, counts or reports — even the ones it takes.',
              "Can't add study friends or challenge real students; nothing goes to parents.",
              "Gets the student app's notifications on the phone it's signed in on."].map((t) => (
              <Text key={t} style={{ color: C.ink, fontSize: 13.5, lineHeight: 20, marginBottom: 4 }}>•  {t}</Text>
            ))}
          </Panel>
          {d.exists ? <StudyTopics topics={d.topics} url={d.submit_url} extra={{ action: 'clear_topics' }} who="the test student's" onDone={p.refresh} notify={notify} /> : null}
          {d.exists ? (
            <Panel icon="refresh-outline" title="Start again">
              <Button title="Start fresh" icon="refresh-outline" kind="ghost" onPress={() => other('fresh')} disabled={busy} />
              <Button title="Remove the test student" icon="trash-outline" kind="ghost" onPress={() => other('remove')} disabled={busy} style={{ marginTop: 8 }} />
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
