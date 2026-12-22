import React, { useMemo, useState } from 'react';
import { Pressable, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import { confirm } from '../../confirm';
import { api } from '../../api';
import { act, useSite } from '../../site';
import { ActionMenu, Blank, Check, Head, PageView, SaveBar, Search, Select, Sheet, Tiles, useNotice, LIST_CARD, ProfileHero, GroupHead, IconDot } from '../../kit';
import { Avatar, Button, C, Field, Icon, IconName, s, Text } from '../../ui';
import { Panel } from '../results/charts';
import { ChoiceChips } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { Line, Pill, useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Users & access: who can sign in and what they may open — the list with
 * its warnings, a person's profile (reset password, two-step sign-in,
 * classes and subjects they teach), adding and editing an account with its
 * role, branch, group and section-by-section access, access for a whole
 * section at once, and permission groups — the website's Users area. */

const ROLES: [string, IconName, string, string][] = [
  ['teacher', 'school-outline', 'Teacher', 'Their own classes and subjects: attendance, scores, reports.'],
  ['staff', 'id-card-outline', 'Staff', 'Only the sections you switch on — bursar, librarian, secretary…'],
  ['admin', 'shield-checkmark-outline', 'Admin', 'Everything in their branch (or all branches if central).'],
  ['readonly', 'eye-outline', 'View only', 'Can look around the sections you allow but never change anything.'],
];
const TEACH: [string, string][] = [['can_mark_attendance', 'Mark attendance'], ['can_view_student_details', 'See student details'],
  ['can_print_reports', 'Print reports'], ['can_enter_results', 'Enter results'], ['can_edit_results', 'Edit results after entry']];
const KINDS: [string, string][] = [['', 'Everyone'], ['admin', 'Admins'], ['teacher', 'Teachers'], ['staff', 'Other staff'], ['inactive', 'Inactive']];
const kindOf = (u: any) => (!u.is_active ? 'inactive' : u.is_admin ? 'admin' : u.is_teacher ? 'teacher' : 'staff');
const ROLE_TINT: Record<string, any> = { danger: 'rose', warning: 'amber', info: 'sky', secondary: 'slate' };
const LVL: Record<string, string> = { view: 'View', edit: 'Edit', none: 'Revoked' };
const seen = (n: number | null) => (n == null ? 'Never signed in' : n === 0 ? 'Today' : n === 1 ? 'Yesterday'
  : n < 7 ? `${n} days ago` : n < 31 ? `${Math.floor(n / 7)} wk ago` : n < 365 ? `${Math.floor(n / 30)} mo ago` : 'Over a year ago');
const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`;
const ruleOk = (r: any, v: string) => (r.min_length != null ? (v || '').length >= r.min_length : new RegExp(r.regex).test(v || ''));
const pwStrong = (rules: any[], v: string) => (rules || []).every((r) => ruleOk(r, v));

function UNav({ navigation, here }: { navigation: any; here: string }) {
  const items: [string, string, string, IconName][] = [['users', 'People', 'Users', 'people-outline'], ['matrix', 'Access by section', 'UsersAccess', 'grid-outline'], ['groups', 'Groups', 'UserGroups', 'layers-outline']];
  return (
    <View style={{ flexDirection: 'row', gap: 6, marginBottom: 12 }}>
      {items.map(([k, label, screen, icon]) => (
        <Pressable key={k} accessibilityRole="tab" accessibilityState={{ selected: here === k }} onPress={() => here !== k && navigation.navigate(screen)}
          style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 11, paddingVertical: 7, borderRadius: 999, backgroundColor: here === k ? C.ink : C.card, borderWidth: 0, borderColor: 'transparent' }}>
          <Icon name={icon} size={14} color={(here === k ? C.bg : C.slate)} />
          <Text style={{ marginLeft: 5, color: (here === k ? C.bg : C.slate), fontWeight: '600', fontSize: 13 }}>{label}</Text>
        </Pressable>
      ))}
    </View>
  );
}

/** None / View / Edit — or, under a group: the group's level, View, Edit, Revoke. */
function Level({ value, onChange, inherit, label }: { value?: string; onChange: (v: string) => void; inherit?: string | null; label: string }) {
  const opts: [string, string][] = inherit !== undefined
    ? [['', inherit ? `Group: ${LVL[inherit]}` : 'Group: none'], ['view', 'View'], ['edit', 'Edit'], ['none', 'Revoke']]
    : [['', 'None'], ['view', 'View'], ['edit', 'Edit']];
  const tone: Record<string, string> = { view: '#0369a1', edit: '#15803d', none: '#e11d48', '': C.slate };
  return (
    <View accessibilityRole="radiogroup" accessibilityLabel={label} style={{ flexDirection: 'row', backgroundColor: tbg('#f1f5f9'), borderRadius: 10, padding: 3, marginTop: 6 }}>
      {opts.map(([v, l]) => {
        const on = (value || '') === v;
        return (
          <Pressable key={v || 'x'} accessibilityRole="radio" accessibilityState={{ checked: on }} accessibilityLabel={`${label}: ${l}`} onPress={() => onChange(v)}
            style={{ flex: v ? 1 : 1.4, paddingVertical: 6, borderRadius: 8, alignItems: 'center', backgroundColor: tbg(on ? '#fff' : 'transparent') }}>
            <Text numberOfLines={1} style={{ fontSize: 12.5, fontWeight: on ? '800' : '600', color: tfg(on ? tone[v] : C.muted) }}>{l}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

/** Section-by-section access, with each section's parts and special powers. */
function PermEditor({ d, perms, setPerm, setAll, groupPerms }: { d: any; perms: Record<string, string>; setPerm: (k: string, v: string) => void; setAll: (v: string) => void; groupPerms?: any }) {
  const [q, setQ] = useState('');
  const [open, setOpen] = useState<Record<string, boolean>>({});
  const t = q.trim().toLowerCase();
  const subsOf = (k: string) => (d.subsections || {})[k] || [];
  const mods = (d.modules || []).filter((m: any) => !t || m.label.toLowerCase().includes(t) || subsOf(m.key).some((x: any) => x.label.toLowerCase().includes(t)));
  const granted = Object.entries(perms).filter(([k, v]) => !k.includes('.') && v && v !== 'none').length;
  const inh = (k: string) => (groupPerms ? groupPerms[k] || null : undefined);
  return (
    <>
      <Search value={q} onChange={setQ} placeholder="Find a section…" />
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
        <Text style={{ flex: 1, color: C.muted, fontSize: 12.5 }}>{plural(granted, 'section')} set{groupPerms ? ' here (plus the group)' : ''}</Text>
        <ActionMenu title="Set every section" items={[
          { icon: 'remove-circle-outline', label: groupPerms ? 'Reset all to the group' : 'No access to anything', onPress: () => setAll('') },
          { icon: 'eye-outline', label: 'View everything', onPress: () => setAll('view') },
          { icon: 'create-outline', label: 'Edit everything', onPress: () => setAll('edit') },
        ]} />
      </View>
      {mods.map((m: any, i: number) => {
        const subs = subsOf(m.key);
        const isCap = (d.cap_modules || []).includes(m.key);
        const subSet = subs.filter((x: any) => perms[`${m.key}.${x.sub}`]).length;
        const isOpen = open[m.key] || (!!t && subs.some((x: any) => x.label.toLowerCase().includes(t)));
        return (
          <View key={m.key} style={{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{m.label}</Text>
              {subs.length ? (
                <Pressable hitSlop={8} onPress={() => setOpen({ ...open, [m.key]: !isOpen })} accessibilityLabel={`${m.label} parts`}
                  style={{ flexDirection: 'row', alignItems: 'center' }}>
                  {isCap ? <Icon name="key-outline" size={13} color={C.brand} /> : null}
                  <Text style={{ color: C.brand, fontSize: 12.5, fontWeight: '700', marginHorizontal: 4 }}>{isCap ? 'Special powers' : `${subs.length} parts`}{subSet ? ` · ${subSet} set` : ''}</Text>
                  <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={14} color={C.brand} />
                </Pressable>
              ) : null}
            </View>
            <Level value={perms[m.key]} onChange={(v) => setPerm(m.key, v)} inherit={inh(m.key)} label={m.label} />
            {isOpen ? (
              <View style={{ marginTop: 6, paddingLeft: 10, borderLeftWidth: 2, borderLeftColor: tbd('#e0e7ff') }}>
                {subs.map((x: any) => {
                  const sk = `${m.key}.${x.sub}`;
                  const cap = (d.capabilities || []).includes(sk);
                  return (
                    <View key={sk} style={{ paddingVertical: 6 }}>
                      <Text style={{ color: C.slate, fontSize: 13 }}>{cap ? '🔑 ' : ''}{x.label}</Text>
                      <Level value={perms[sk]} onChange={(v) => setPerm(sk, v)} inherit={inh(sk)} label={x.label} />
                    </View>
                  );
                })}
              </View>
            ) : null}
          </View>
        );
      })}
      <Text style={{ color: C.muted, fontSize: 12, marginTop: 8, lineHeight: 18 }}>A part's level overrides its section. Special powers (🔑, e.g. generate the timetable) are never implied — switch them on yourself.</Text>
    </>
  );
}

/* ───────────────────────── People ───────────────────────── */

export function UsersScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/users/');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [q, setQ] = useState('');
  const [kind, setKind] = useState('');
  const [flag, setFlag] = useState('');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const users: any[] = d.users || [];
      const active = users.filter((u) => u.is_active);
      const never = active.filter((u) => u.last_days == null && (u.created_days == null || u.created_days >= 3));
      const dormant = active.filter((u) => u.last_days != null && u.last_days >= 90 && !u.is_self);
      const noMfa = active.filter((u) => u.is_admin && !u.mfa);
      const flags: Record<string, number[]> = { never: never.map((u) => u.id), dormant: dormant.map((u) => u.id), nomfa: noMfa.map((u) => u.id) };
      const counts: Record<string, number> = { '': users.length };
      users.forEach((u) => { const k = kindOf(u); counts[k] = (counts[k] || 0) + 1; });
      const t = q.trim().toLowerCase();
      const rows = users.filter((u) => (!kind || kindOf(u) === kind) && (!flag || flags[flag].includes(u.id))
        && (!t || [u.full_name, u.username, u.email, u.phone, u.display_role, u.group, u.branch].join(' ').toLowerCase().includes(t)));
      const alerts = [
        noMfa.length > 0 && { k: 'nomfa', tint: 'rose', icon: 'shield-outline', t: `${plural(noMfa.length, 'admin')} without two-step sign-in` },
        never.length > 0 && { k: 'never', tint: 'amber', icon: 'time-outline', t: `${plural(never.length, 'account')} never signed in` },
        dormant.length > 0 && { k: 'dormant', tint: 'sky', icon: 'bed-outline', t: `${plural(dormant.length, 'account')} unused for 3+ months` },
      ].filter(Boolean) as any[];
      const toggle = async (u: any) => {
        if (u.is_active && !(await confirm(`Deactivate ${u.full_name || u.username}?`, "They won't be able to sign in. Their history stays and you can reactivate them.", 'Deactivate'))) return;
        run(u.toggle_url, {});
      };
      const del = async (u: any) => {
        if (await confirm(`Delete ${u.full_name || u.username}?`, `This removes the sign-in "${u.username}" for good. To keep it but block sign-in, deactivate instead.`, 'Delete')) run(u.delete_url, {});
      };
      return (
        <>
          <Head title="Users" sub={`${plural(active.length, 'active account')}`}
            right={<ActionMenu items={[{ icon: 'person-add-outline', label: 'Add a user', onPress: () => navigation.navigate('UserForm', { url: d.add_url }) }]} />} />
          <UNav navigation={navigation} here="users" />
          {banner}
          <Tiles hero items={[
            { label: 'Active', value: active.length, sub: `${users.length - active.length} inactive` },
            { label: 'Admins', value: counts.admin || 0, sub: noMfa.length ? `${noMfa.length} without 2FA` : 'all protected', tone: noMfa.length ? 'bad' : 'good' },
            { label: 'Teachers', value: counts.teacher || 0 },
            { label: 'Signed in this week', value: active.filter((u) => u.last_days != null && u.last_days < 7).length, sub: `of ${active.length}` },
          ]} />
          {alerts.length ? (
            <>
              <GroupHead title="Worth checking" />
              <View style={LIST_CARD}>
                {alerts.map((a, i) => (
                  <Line key={a.k} first={!i} title={a.t} lead={<IconDot icon={a.icon} tone={a.tint} />}
                    onPress={() => setFlag(flag === a.k ? '' : a.k)} right={<Pill text={flag === a.k ? 'Showing' : 'Show'} tint={flag === a.k ? 'indigo' : a.tint} />} />
                ))}
              </View>
            </>
          ) : null}
          <Search value={q} onChange={setQ} placeholder="Name, username, email, role…" />
          <ChoiceChips items={KINDS.map(([k, l]) => ({ value: k, label: `${l} ${counts[k] || 0}` }))} value={kind} onChange={(v) => { setKind(v || ''); setFlag(''); }} />
          {!rows.length ? <Blank icon="people-outline" title={users.length ? 'No one matches' : 'No users yet'} /> : (
            <>{(kind || flag ? [[kind ? (KINDS.find((k) => k[0] === kind)?.[1] || '') : 'Matching', rows]] as [string, any[]][]
              : KINDS.slice(1).map(([k, l]) => [l, rows.filter((u) => kindOf(u) === k)] as [string, any[]]).filter((g) => g[1].length)).map(([label, list]) => (
              <View key={label}>
                <GroupHead title={label} right={String(list.length)} />
                <View style={LIST_CARD}>
              {list.map((u: any, i: number) => (
                <Line key={u.id} first={!i} lead={<View>
                  <Avatar name={u.full_name || u.username} size={42} />
                  {u.is_active && u.last_days != null && u.last_days < 7 ? <View style={{ position: 'absolute', right: -1, bottom: -1, width: 13, height: 13, borderRadius: 7, backgroundColor: '#22c55e', borderWidth: 2, borderColor: C.card }} /> : null}
                </View>}
                  title={`${u.full_name || u.username}${u.is_self ? ' (you)' : ''}`}
                  sub={[`@${u.username}`, u.display_role, u.group, u.branch, u.is_active ? seen(u.last_days) : '', u.is_active && u.is_admin && !u.mfa ? 'no 2FA' : ''].filter(Boolean).join(' · ')}
                  onPress={() => navigation.push('User', { url: u.view_url })}
                  right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    {!u.is_active ? <View style={{ marginRight: 4 }}><Pill text="Inactive" tint="rose" /></View> : null}
                    <ActionMenu flat title={u.full_name || u.username} items={[
                      { icon: 'create-outline', label: 'Edit access', onPress: () => navigation.navigate('UserForm', { url: u.edit_url }) },
                      !u.is_self && { icon: u.is_active ? 'ban-outline' : 'checkmark-circle-outline', label: u.is_active ? 'Deactivate' : 'Reactivate', onPress: () => toggle(u) },
                      u.can_delete && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => del(u) },
                    ]} />
                  </View>} />
              ))}
                </View>
              </View>
            ))}</>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── One person ───────────────────────── */

export function UserScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [reset, setReset] = useState<any>(null);
  const [copied, setCopied] = useState(false);
  const [assign, setAssign] = useState<any>(null);
  const d = p.data;
  const openAssign = async (kind: 'class' | 'subject', url: string) => {
    try {
      const r: any = await api.site(url);
      if (!r.has_term) { notify('error', 'There is no active term yet. Set one up under School setup first.'); return; }
      setAssign({ kind, url: r.submit_url || url, options: r.assignments || [], subjects: r.subjects || [], assignment_id: '', subject_id: '', is_form_teacher: false });
    } catch (e: any) { notify('error', e?.message || 'Could not load the classes.'); }
  };
  return (
    <PageView p={p}>{() => {
      const u = d.user || {};
      const doReset = async () => {
        if (!(await confirm('Reset password?', `${u.full_name || u.username} gets a temporary password and must choose a new one when they sign in.`, 'Reset'))) return;
        const r: any = await act(u.reset_password_url, {});
        if (!r.ok) { notify('error', r.error); return; }
        setCopied(false); setReset(r);
      };
      const mods = (u.module_access || []) as any[];
      return (
        <>
          <ProfileHero picture={<Avatar name={u.full_name || u.username} size={86} />} name={`${u.full_name || u.username}${u.is_self ? ' (you)' : ''}`}
            sub={[`@${u.username}`, u.branch, u.group].filter(Boolean).join(' · ')}
            tags={[u.display_role, u.is_active ? 'Active' : 'Inactive', u.mfa_enabled ? '2FA on' : 'No 2FA', u.view_only && 'View only']}
            actions={[
              { icon: 'create-outline', label: 'Edit', onPress: () => navigation.navigate('UserForm', { url: u.edit_url }) },
              { icon: 'key-outline', label: 'Password', onPress: doReset },
            ]}
            menu={[
              { icon: 'create-outline', label: 'Edit', onPress: () => navigation.navigate('UserForm', { url: u.edit_url }) },
              { icon: 'key-outline', label: 'Reset password', onPress: doReset },
              u.mfa_enabled && { icon: 'shield-outline', label: 'Turn off two-step sign-in', onPress: async () => {
                if (await confirm('Turn off two-step sign-in?', 'Only for someone who lost their authenticator phone. They can set it up again afterwards.', 'Turn off')) run(u.reset_mfa_url, {});
              } },
              !u.is_self && { icon: u.is_active ? 'ban-outline' : 'checkmark-circle-outline', label: u.is_active ? 'Deactivate' : 'Reactivate', onPress: async () => {
                if (u.is_active && !(await confirm(`Deactivate ${u.full_name || u.username}?`, "They won't be able to sign in. Their history stays.", 'Deactivate'))) return;
                run(u.toggle_url, {});
              } },
            ]} />
          {banner}
          <View style={s.card}>
            {[['Email', u.email || '—'], ['Phone', u.phone || '—'], ['Last seen', `${seen(u.last_days)}${u.last_login && u.last_login !== 'Never' ? ` · ${u.last_login}` : ''}`],
              ['Created', u.created || '—'], ['Manages users', ({ none: 'No', branch: 'In their branch', central: 'All branches' } as any)[u.manage_scope] || 'No']].map(([k, v]) => (
              <View key={k} style={{ flexDirection: 'row', paddingVertical: 5 }}><Text style={{ width: 110, color: C.muted }}>{k}</Text><Text style={{ flex: 1, color: C.ink }}>{v}</Text></View>
            ))}
          </View>
          <Panel icon="grid-outline" title="What they can open">
            {u.is_admin ? <Text style={{ color: C.muted }}>Everything — admins have full access.</Text>
              : !u.has_custom_modules ? <Text style={{ color: C.muted }}>The standard sections for the {u.display_role} role.</Text> : (
                <>
                  {['edit', 'view'].map((lv) => {
                    const xs = mods.filter((m) => m.level === lv);
                    return xs.length ? (
                      <View key={lv} style={{ marginBottom: 8 }}>
                        <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', marginBottom: 4 }}>{lv === 'edit' ? 'CAN CHANGE' : 'CAN VIEW'}</Text>
                        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4 }}>{xs.map((m) => <Pill key={m.key} text={m.label} tint={lv === 'edit' ? 'green' : 'sky'} />)}</View>
                      </View>
                    ) : null;
                  })}
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{plural(mods.filter((m) => !m.level).length, 'section')} hidden from them.</Text>
                </>
              )}
            <Button title="Change access" icon="create-outline" kind="soft" style={{ marginTop: 10 }} onPress={() => navigation.navigate('UserForm', { url: u.edit_url })} />
          </Panel>
          {u.teacher ? (
            <>
              <Panel icon="school-outline" title="In their classes">
                {TEACH.map(([k, l]) => (
                  <View key={k} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4 }}>
                    <Icon name={u.teacher[k] ? 'checkmark-circle' : 'close-circle-outline'} size={18} color={tfg(u.teacher[k] ? C.good : C.faint)} />
                    <Text style={{ marginLeft: 8, color: tfg(u.teacher[k] ? C.ink : C.muted) }}>{l}</Text>
                  </View>
                ))}
              </Panel>
              <Panel icon="people-outline" title="Classes">
                {!u.class_assignments?.length ? <Text style={{ color: C.muted }}>No classes yet.</Text> : u.class_assignments.map((a: any, i: number) => (
                  <Line key={a.id} first={!i} title={a.name} sub={a.is_form_teacher ? 'Form teacher' : undefined}
                    right={<Pressable accessibilityLabel={`Remove ${a.name}`} hitSlop={8} onPress={async () => {
                      if (await confirm(`Remove ${a.name}?`, 'They will no longer see this class.', 'Remove')) run(a.remove_url, { type: 'class', user_id: u.id });
                    }}><Icon name="close" size={20} color={C.faint} /></Pressable>} />
                ))}
                <Button title="Assign a class" icon="add" kind="soft" style={{ marginTop: 10 }} onPress={() => openAssign('class', u.assign_class_url)} />
              </Panel>
              <Panel icon="book-outline" title="Subjects">
                {!u.subject_assignments?.length ? <Text style={{ color: C.muted }}>No subjects yet.</Text> : u.subject_assignments.map((a: any, i: number) => (
                  <Line key={a.id} first={!i} title={a.subject} sub={a.class}
                    right={<Pressable accessibilityLabel={`Remove ${a.subject} ${a.class}`} hitSlop={8} onPress={async () => {
                      if (await confirm(`Remove ${a.subject} (${a.class})?`, 'They will no longer see this subject.', 'Remove')) run(a.remove_url, { type: 'subject', user_id: u.id });
                    }}><Icon name="close" size={20} color={C.faint} /></Pressable>} />
                ))}
                <Button title="Assign a subject" icon="add" kind="soft" style={{ marginTop: 10 }} onPress={() => openAssign('subject', u.assign_subject_url)} />
              </Panel>
            </>
          ) : u.can_enable_teaching ? (
            <View style={s.card}>
              <Text style={{ color: C.ink, fontWeight: '700' }}>Do they teach too?</Text>
              <Text style={{ color: C.muted, marginTop: 4, marginBottom: 10 }}>Turn on teaching to give them classes (as form teacher) and subjects.</Text>
              <Button title="Enable teaching" icon="school-outline" kind="soft" onPress={() => run(u.enable_teaching_url, {})} />
            </View>
          ) : null}

          <Sheet open={!!reset} title="Password reset" onClose={() => setReset(null)}>
            {reset ? (reset.emailed ? (
              <Text style={{ color: C.ink, lineHeight: 21 }}>A temporary password for <Text style={{ fontWeight: '800' }}>{reset.username}</Text> was emailed to <Text style={{ fontWeight: '800' }}>{reset.user_email}</Text>. They must change it when they sign in.</Text>
            ) : (
              <>
                <Text style={{ color: C.ink, lineHeight: 21 }}>{reset.user_email ? "Email couldn't be sent, so share" : 'There is no email on file, so give'} this temporary password to <Text style={{ fontWeight: '800' }}>{reset.username}</Text>. They must change it at their next sign-in.</Text>
                <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#f1f5f9'), borderRadius: 12, padding: 12, marginVertical: 12 }}>
                  <Text selectable style={{ flex: 1, fontSize: 20, fontWeight: '800', letterSpacing: 1, color: C.ink }}>{reset.temp_password}</Text>
                  <Button title={copied ? 'Copied' : 'Copy'} icon={copied ? 'checkmark' : 'copy-outline'} kind="soft"
                    onPress={async () => { await Clipboard.setStringAsync(reset.temp_password || ''); setCopied(true); }} />
                </View>
                <Text style={{ color: C.warn, fontSize: 12.5 }}>It won't be shown again after you close this.</Text>
              </>
            )) : null}
            <Button title="Done" style={{ marginTop: 14 }} onPress={() => setReset(null)} />
          </Sheet>

          <Sheet open={!!assign} title={assign?.kind === 'class' ? 'Assign a class' : 'Assign a subject'} onClose={() => setAssign(null)}>
            {assign ? (
              <>
                <Select label="Class" value={assign.assignment_id} options={assign.options.map((a: any) => ({ value: a.id, label: a.display_name }))} onChange={(v) => setAssign({ ...assign, assignment_id: v })} />
                {assign.kind === 'subject' ? <Select label="Subject" value={assign.subject_id} options={assign.subjects.map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setAssign({ ...assign, subject_id: v })} /> : (
                  <Check label="Form teacher of this class" sub="Marks its register and writes its report comments" value={assign.is_form_teacher} onChange={(v) => setAssign({ ...assign, is_form_teacher: v })} />
                )}
                <Button title="Assign" icon="checkmark" disabled={!assign.assignment_id || (assign.kind === 'subject' && !assign.subject_id)} onPress={async () => {
                  const fields: any = { assignment_id: assign.assignment_id };
                  if (assign.kind === 'subject') fields.subject_id = assign.subject_id; else if (assign.is_form_teacher) fields.is_form_teacher = 'on';
                  if (await run(assign.url, fields)) setAssign(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Add / edit ───────────────────────── */

const moduleDefaults = (roleDefaults: any, role: string) => {
  const lvl = role === 'readonly' ? 'view' : 'edit';
  const want: Record<string, string> = {};
  ((roleDefaults || {})[role] || []).forEach((m: string) => { want[m] = lvl; });
  return want;
};

function PwRules({ rules, value }: { rules: any[]; value: string }) {
  return (
    <View style={{ marginTop: -6, marginBottom: 10 }}>
      {(rules || []).map((r: any) => {
        const ok = ruleOk(r, value || '');
        return (
          <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 2 }}>
            <Icon name={ok ? 'checkmark-circle' : 'ellipse-outline'} size={15} color={tfg(ok ? C.good : C.faint)} />
            <Text style={{ marginLeft: 6, fontSize: 12.5, color: tfg(ok ? C.good : C.muted) }}>{r.label}</Text>
          </View>
        );
      })}
    </View>
  );
}

export function UserFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/users/add');
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [perms, setPerms] = useState<Record<string, string>>({});
  const [more, setMore] = useState(false);
  const [preset, setPreset] = useState('');
  const [busy, setBusy] = useState(false);
  const d = p.data;
  const edit = d?.page === 'edit';
  // Fill the form once the page has loaded.
  React.useEffect(() => {
    if (!d || f) return;
    const u = d.user || {};
    setF({
      username: u.username || '', email: u.email || '', full_name: u.full_name || '', phone: u.phone || '',
      password: '', confirm_password: '', require_pw_change: true, new_password: '',
      role: u.role || 'teacher', scope: u.scope === 'central' ? 'central' : 'branch',
      branch_id: u.branch_id || ((d.branches || []).find((b: any) => b.is_default) || (d.branches || [])[0] || {}).id || '',
      section: u.section || '', stream: u.stream || '', manage_scope: u.manage_scope || 'none', rank: String(u.rank || 0),
      view_only: !!u.view_only, is_active: edit ? !!u.is_active : true, create_staff: false,
      permission_group_id: u.permission_group_id ? String(u.permission_group_id) : '',
      teacher: u.teacher || { can_mark_attendance: true, can_view_student_details: true, can_print_reports: true, can_enter_results: false, can_edit_results: false },
    });
    if (!edit) setPerms(moduleDefaults(d.role_defaults, u.role || 'teacher'));
    else {
      // Under a group only the person's own overrides are set here.
      setPerms({ ...(u.permission_group_id ? u.own_permissions : u.permission_map) });
      setMore(!!(u.section || u.stream || (u.manage_scope && u.manage_scope !== 'none') || Number(u.rank)));
    }
  }, [d]); // eslint-disable-line
  const groups = d?.groups || [];
  const group = f ? groups.find((g: any) => String(g.id) === String(f.permission_group_id)) : null;
  const groupPerms = group ? group.permissions : null;
  const setPerm = (k: string, v: string) => setPerms((x) => { const n = { ...x }; if (v) n[k] = v; else delete n[k]; return n; });
  const setAll = (v: string) => setPerms(() => { if (!v) return {}; const n: Record<string, string> = {}; (d.modules || []).forEach((m: any) => { n[m.key] = v; }); return n; });
  const keepParts = (x: Record<string, string>) => { const n: Record<string, string> = {}; Object.keys(x).forEach((k) => { if (k.includes('.')) n[k] = x[k]; }); return n; };
  const onRole = (role: string) => { setF({ ...f, role }); setPerms((x) => ({ ...keepParts(x), ...moduleDefaults(d.role_defaults, role) })); };
  const applyPreset = (key: string) => {
    setPreset(key);
    const pr = d.presets?.[key];
    if (!pr) return;
    setF((c: any) => ({ ...c, role: pr.role, scope: pr.scope === 'central' ? 'central' : 'branch', section: pr.section || '', stream: pr.stream || '', manage_scope: pr.manage_scope || 'none', rank: String(pr.rank || 0) }));
    setPerms((x) => {
      if ((pr.modules || []).length) { const want: Record<string, string> = {}; pr.modules.forEach((m: string) => { want[m] = 'edit'; }); return { ...keepParts(x), ...want }; }
      return { ...keepParts(x), ...moduleDefaults(d.role_defaults, pr.role) };
    });
  };
  const access = useMemo(() => {
    if (!d) return { edit: [], view: [] };
    const eff = { ...(groupPerms || {}), ...perms };
    const top = (d.modules || []).filter((m: any) => eff[m.key] && eff[m.key] !== 'none');
    return { edit: top.filter((m: any) => eff[m.key] === 'edit'), view: top.filter((m: any) => eff[m.key] === 'view') };
  }, [perms, groupPerms, d]);

  const problems = (): string | null => {
    if (!f) return 'Loading';
    if (!edit) {
      if (!f.username.trim() || !/^[a-zA-Z0-9_.]+$/.test(f.username)) return 'Username: letters, numbers, dots and _ only.';
      if (!pwStrong(d.password_rules, f.password)) return "The password doesn't meet the rules yet.";
      if (f.confirm_password !== f.password) return "The passwords don't match.";
    } else if (f.new_password && !pwStrong(d.password_rules, f.new_password)) return "The new password doesn't meet the rules yet.";
    return null;
  };
  const save = async () => {
    const bad = problems();
    if (bad) { notify('error', bad); return; }
    const showModules = f.role !== 'admin';
    const fields: Record<string, any> = { email: f.email, full_name: f.full_name, phone: f.phone, role: f.role, scope: f.scope, branch_id: f.branch_id,
      section: f.section, stream: f.stream, manage_scope: f.manage_scope, rank: f.rank };
    if (edit) { if (f.new_password) fields.new_password = f.new_password; if (f.is_active) fields.is_active = 'on'; }
    else {
      Object.assign(fields, { username: f.username.trim(), password: f.password, confirm_password: f.confirm_password });
      if (f.require_pw_change) fields.require_pw_change = 'on';
      if (f.create_staff) fields.create_staff = 'on';
    }
    if (f.view_only) fields.view_only = 'on';
    if (showModules) {
      fields.permission_group_id = f.permission_group_id || '';
      Object.entries(perms).forEach(([k, v]) => { if (v) fields[`perm_${k}`] = v; });
    }
    if (f.role === 'teacher') TEACH.forEach(([k]) => { if (f.teacher[k]) fields[k] = 'on'; });
    setBusy(true);
    const r = await act(d.submit_url, fields);
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    notify('success', r.message || 'Saved.');
    if (edit) navigation.goBack(); else navigation.replace('Users');
  };

  return (
    <PageView p={p} footer={f ? () => (
      <SaveBar text={edit ? 'Save changes' : 'Create the account'} sub={f.role === 'admin' ? 'Full access' : `${access.edit.length} to change · ${access.view.length} to view`}>
        <Button title={edit ? 'Save' : 'Create user'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : undefined}>{() => {
      if (!f) return null;
      const u = d.user || {};
      const set = (k: string) => (v: any) => setF({ ...f, [k]: v });
      return (
        <>
          <Head title={edit ? `Edit ${u.full_name || u.username}` : 'Add a user'} sub={edit ? `@${u.username}` : 'A sign-in for a member of staff'} />
          {banner}
          {!edit && Object.keys(d.presets || {}).length ? (
            <Panel icon="color-wand-outline" title="Start from a job">
              <ChoiceChips items={Object.entries(d.presets).map(([k, pr]: any) => ({ value: k, label: pr.label }))} value={preset} onChange={(v) => applyPreset(v || '')} />
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{d.presets[preset]?.description || 'Fills in the role, branch and sections for that job — you can still change anything.'}</Text>
            </Panel>
          ) : null}
          <Panel icon="id-card-outline" title="Who they are">
            <Field label="Full name" value={f.full_name} onChangeText={set('full_name')} placeholder="e.g. Grace Okafor" />
            {!edit ? <Field label="Username" value={f.username} autoCapitalize="none" autoCorrect={false} onChangeText={set('username')} placeholder="e.g. grace.okafor" /> : null}
            <Field label="Email (for password resets)" value={f.email} keyboardType="email-address" autoCapitalize="none" onChangeText={set('email')} />
            <Field label="Phone" value={f.phone} keyboardType="phone-pad" onChangeText={set('phone')} />
          </Panel>
          <Panel icon="key-outline" title={edit ? 'Password' : 'Sign-in password'}>
            {!edit ? (
              <>
                <Field label="Password" value={f.password} secureTextEntry autoCapitalize="none" onChangeText={set('password')} />
                <PwRules rules={d.password_rules} value={f.password} />
                <Field label="Repeat it" value={f.confirm_password} secureTextEntry autoCapitalize="none" onChangeText={set('confirm_password')} />
                {f.confirm_password && f.confirm_password !== f.password ? <Text style={{ color: C.bad, marginTop: -8, marginBottom: 8, fontSize: 12.5 }}>The passwords don't match.</Text> : null}
                <Check label="Make them choose their own password" sub="They set a new one the first time they sign in" value={f.require_pw_change} onChange={set('require_pw_change')} />
                <Check label="Also create their staff (HR) record" sub="For payroll, leave and staff attendance" value={f.create_staff} onChange={set('create_staff')} />
              </>
            ) : (
              <>
                <Field label="New password (blank keeps the current one)" value={f.new_password} secureTextEntry autoCapitalize="none" onChangeText={set('new_password')} />
                {f.new_password ? <PwRules rules={d.password_rules} value={f.new_password} /> : null}
                <Check label="Account active" sub={f.is_active ? 'They can sign in' : 'Sign-in is blocked; their history is kept'} value={f.is_active} onChange={set('is_active')} />
              </>
            )}
          </Panel>
          <Panel icon="person-outline" title="Role">
            {ROLES.map(([k, icon, label, sub]) => {
              const on = f.role === k;
              return (
                <Pressable key={k} accessibilityRole="radio" accessibilityState={{ checked: on }} onPress={() => onRole(k)}
                  style={{ flexDirection: 'row', alignItems: 'center', padding: 10, borderRadius: 12, borderWidth: 2, borderColor: tbd(on ? C.brand : C.line), marginBottom: 8, backgroundColor: tbg(on ? '#eef2ff' : '#fff') }}>
                  <Icon name={icon} size={20} color={tfg(on ? C.brand : C.slate)} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: '800' }}>{label}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text>
                  </View>
                </Pressable>
              );
            })}
            <F2 a={<Select label="Branch access" value={f.scope} options={[{ value: 'branch', label: 'One branch' }, { value: 'central', label: 'All branches' }]} onChange={set('scope')} />}
              b={f.scope !== 'central' ? <Select label="Branch" value={f.branch_id} options={(d.branches || []).map((b: any) => ({ value: b.id, label: b.name }))} onChange={set('branch_id')} /> : <View />} />
            <Pressable onPress={() => setMore(!more)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }}>
              <Text style={{ flex: 1, color: C.brand, fontWeight: '700' }}>More — section, stream, managing other users</Text>
              <Icon name={more ? 'chevron-up' : 'chevron-down'} size={18} color={C.brand} />
            </Pressable>
            {more ? (
              <>
                <F2 a={<Select label="Section" value={f.section} blank="All sections" options={[{ value: 'secondary', label: 'Secondary (JSS + SSS)' }, { value: 'primary', label: 'Nursery & Primary' }]} onChange={set('section')} />}
                  b={<Select label="Subject stream" value={f.stream} blank="All streams" options={[{ value: 'arts', label: 'Arts & Commercial' }, { value: 'science', label: 'Sciences' }]} onChange={set('stream')} />} />
                <F2 a={<Select label="Can manage other users" value={f.manage_scope} options={[{ value: 'none', label: 'No' }, { value: 'branch', label: 'In their branch' }, { value: 'central', label: 'All branches' }]} onChange={set('manage_scope')} />}
                  b={<Field label="Rank (higher manages lower)" value={f.rank} keyboardType="number-pad" onChangeText={(v) => set('rank')(v.replace(/\D/g, ''))} />} />
              </>
            ) : null}
          </Panel>
          {f.role === 'teacher' ? (
            <Panel icon="school-outline" title="What they can do in their classes">
              {TEACH.map(([k, l]) => <Check key={k} label={l} value={!!f.teacher[k]} onChange={(v) => setF({ ...f, teacher: { ...f.teacher, [k]: v } })} />)}
              <Text style={{ color: C.muted, fontSize: 12.5 }}>Teachers only ever see the classes and subjects assigned to them.</Text>
            </Panel>
          ) : null}
          {f.role !== 'admin' ? (
            <Panel icon="grid-outline" title="Sections they can open">
              {groups.length ? (
                <Select label="Permission group" value={f.permission_group_id} blank="No group — set each section here"
                  options={groups.map((g: any) => ({ value: String(g.id), label: g.name }))} onChange={(v) => set('permission_group_id')(v ? String(v) : '')} />
              ) : null}
              {group ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>The group sets the starting point; change any section to override it.</Text> : null}
              <PermEditor d={d} perms={perms} setPerm={setPerm} setAll={setAll} groupPerms={groupPerms} />
              <Check label="View only" sub="Can browse the sections above but never create, change or delete" value={f.view_only} onChange={set('view_only')} />
            </Panel>
          ) : (
            <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
              <Icon name="shield-checkmark-outline" size={24} color={C.brand} />
              <Text style={{ flex: 1, marginLeft: 10, color: C.ink }}>Admins can open everything{f.scope === 'central' ? ', in every branch' : ' in their branch'}. Pick another role to limit what they see.</Text>
            </View>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Access by section ───────────────────────── */

/** The website's permission matrix, turned on its side for a phone: pick a
 *  section, then set everyone's level for it. Saves every editable account. */
export function UsersAccessScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/users/matrix');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const [rows, setRows] = useState<Record<number, any> | null>(null);
  const [init, setInit] = useState<Record<number, any> | null>(null);
  const [mod, setMod] = useState('');
  const [q, setQ] = useState('');
  const [busy, setBusy] = useState(false);
  const d = p.data;
  React.useEffect(() => {
    if (!d?.users) return;
    const m: Record<number, any> = {};
    d.users.forEach((u: any) => { m[u.id] = { perms: { ...(u.group_name ? u.own_perms : u.perms) }, view_only: !!u.view_only }; });
    setRows(m); setInit(JSON.parse(JSON.stringify(m)));
    if (!mod && d.modules?.length) setMod(d.modules[0].key);
  }, [d]); // eslint-disable-line
  const editable = (d?.users || []).filter((u: any) => !u.is_admin);
  const changes = rows && init ? editable.reduce((t: number, u: any) => t + (d.modules || []).filter((m: any) => (rows[u.id].perms[m.key] || '') !== (init[u.id].perms[m.key] || '')).length
    + (rows[u.id].view_only !== init[u.id].view_only ? 1 : 0), 0) : 0;
  const setCell = (uid: number, key: string, v: string) => setRows((r: any) => { const perms = { ...r[uid].perms }; if (v) perms[key] = v; else delete perms[key]; return { ...r, [uid]: { ...r[uid], perms } }; });
  const setCol = (v: string) => setRows((r: any) => { const n = { ...r }; editable.forEach((u: any) => { const perms = { ...n[u.id].perms }; if (v) perms[mod] = v; else delete perms[mod]; n[u.id] = { ...n[u.id], perms }; }); return n; });
  const save = async () => {
    const fields: Record<string, any> = {};
    editable.forEach((u: any) => {
      // Every level each person holds (parts too), so nothing unseen is lost.
      Object.entries(rows![u.id].perms).forEach(([k, v]: any) => { if (v) fields[`perm_${u.id}_${k}`] = v; });
      if (rows![u.id].view_only) fields[`view_${u.id}`] = 'on';
    });
    setBusy(true);
    const r = await act(d.save_url, fields);
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message || 'Saved.' : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={changes ? () => (
      <SaveBar text={`${plural(changes, 'change')}`} sub="Not saved yet">
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : undefined}>{() => {
      if (!rows) return null;
      const m = (d.modules || []).find((x: any) => x.key === mod);
      const t = q.trim().toLowerCase();
      const shown = editable.filter((u: any) => !t || [u.name, u.display_role, u.group_name].join(' ').toLowerCase().includes(t));
      return (
        <>
          <Head title="Access by section" sub="Who can open each part of the website and app"
            right={<ActionMenu flat title={`Everyone for ${m?.label || 'this section'}`} items={[
              { icon: 'create-outline', label: 'Everyone can edit', onPress: () => setCol('edit') },
              { icon: 'eye-outline', label: 'Everyone can view', onPress: () => setCol('view') },
              { icon: 'remove-circle-outline', label: 'Clear for everyone', onPress: () => setCol('') },
            ]} />} />
          <UNav navigation={navigation} here="matrix" />
          {banner}
          <Select label="Section" value={mod} options={(d.modules || []).map((x: any) => ({ value: x.key, label: x.label }))} onChange={(v) => setMod(v)} />
          <Search value={q} onChange={setQ} placeholder="Find a person" />
          {!editable.length ? <Blank icon="people-outline" title="Only admins so far" text="Admins always have full access. Add staff or teachers to set their access here." /> : (
            <View style={LIST_CARD}>
              {shown.map((u: any, i: number) => {
                const changed = (rows[u.id].perms[mod] || '') !== (init![u.id].perms[mod] || '');
                return (
                  <View key={u.id} style={{ paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{u.name}{changed ? ' •' : ''}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{[u.display_role, u.group_name].filter(Boolean).join(' · ')}</Text>
                    </View>
                    <Level value={rows[u.id].perms[mod]} onChange={(v) => setCell(u.id, mod, v)} inherit={u.group_name ? (u.group_perms || {})[mod] || null : undefined} label={`${u.name}, ${m?.label}`} />
                  </View>
                );
              })}
            </View>
          )}
          <Panel icon="eye-outline" title="View only">
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>These people can browse what they may open, but never change anything.</Text>
            {editable.map((u: any) => <Check key={u.id} label={u.name} value={!!rows[u.id].view_only} onChange={(v) => setRows((r: any) => ({ ...r, [u.id]: { ...r[u.id], view_only: v } }))} />)}
          </Panel>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>Admins ({(d.users || []).length - editable.length}) always have full access and aren't listed.</Text>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Permission groups ───────────────────────── */

export function UserGroupsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/users/groups');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [g, setG] = useState<any>(null);
  const d = p.data;
  const labelFor = (k: string) => {
    const m = (d.modules || []).find((x: any) => x.key === k);
    if (m) return m.label;
    const [mk, sk] = k.split('.');
    const x = ((d.subsections || {})[mk] || []).find((y: any) => y.sub === sk);
    return x ? x.label : k;
  };
  const start = (x?: any) => setG(x ? { id: x.id, name: x.name, description: x.description || '', branch_id: x.branch_id || '', permissions: { ...x.permissions }, edit_url: x.edit_url }
    : { id: null, name: '', description: '', branch_id: '', permissions: {} });
  const save = async () => {
    const fields: Record<string, any> = { name: g.name, description: g.description };
    if (d.can_pick_branch) fields.branch_id = g.branch_id || '';
    Object.entries(g.permissions).forEach(([k, v]: any) => { if (v) fields[`perm_${k}`] = v; });
    if (await run(g.id ? g.edit_url : d.add_url, fields)) setG(null);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Permission groups" sub="Ready-made sets of sections for a team"
          right={<ActionMenu items={[{ icon: 'add-circle-outline', label: 'New group', onPress: () => start() }]} />} />
        <UNav navigation={navigation} here="groups" />
        {banner}
        {!d.groups?.length ? (
          <Blank icon="layers-outline" title="No groups yet" text="For example a Bursary group with Finance, or an Exams office group with Results and CBT.">
            <Button title="New group" icon="add" onPress={() => start()} />
          </Blank>
        ) : d.groups.map((x: any) => {
          const keys = Object.keys(x.permissions || {}).filter((k) => !k.includes('.'));
          const parts = Object.keys(x.permissions || {}).length - keys.length;
          return (
            <View key={x.id} style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '800' }}>{x.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{[x.description || 'No description', x.branch_name, plural(x.user_count || 0, 'member')].join(' · ')}</Text>
                </View>
                {x.manageable ? <ActionMenu flat title={x.name} items={[
                  { icon: 'create-outline', label: 'Edit', onPress: () => start(x) },
                  { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => {
                    if (await confirm(`Delete "${x.name}"?`, `${plural(x.user_count || 0, 'member')} keep their own settings but lose what this group gave them.`, 'Delete')) run(x.delete_url, {});
                  } },
                ]} /> : <Pill text="Central" tint="slate" />}
              </View>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 8 }}>
                {keys.slice(0, 8).map((k) => <Pill key={k} text={labelFor(k)} tint={x.permissions[k] === 'edit' ? 'green' : 'sky'} />)}
                {keys.length > 8 ? <Pill text={`+${keys.length - 8} more`} tint="slate" /> : null}
                {parts ? <Pill text={plural(parts, 'part')} tint="slate" /> : null}
                {!keys.length && !parts ? <Text style={{ color: C.muted }}>No sections yet</Text> : null}
              </View>
            </View>
          );
        })}
        <Sheet open={!!g} title={g?.id ? `Edit ${g.name || 'group'}` : 'New permission group'} onClose={() => setG(null)}>
          {g ? (
            <>
              <Field label="Name" value={g.name} onChangeText={(v) => setG({ ...g, name: v })} placeholder="e.g. Bursary team" />
              <Field label="What it's for" value={g.description} onChangeText={(v) => setG({ ...g, description: v })} placeholder="e.g. Fees and expenses" />
              {d.can_pick_branch ? <Select label="Branch" value={g.branch_id} blank="All branches" options={(d.branches || []).map((b: any) => ({ value: b.id, label: b.name }))} onChange={(v) => setG({ ...g, branch_id: v })} /> : null}
              <PermEditor d={d} perms={g.permissions}
                setPerm={(k, v) => setG((x: any) => { const pm = { ...x.permissions }; if (v) pm[k] = v; else delete pm[k]; return { ...x, permissions: pm }; })}
                setAll={(v) => setG((x: any) => { if (!v) return { ...x, permissions: {} }; const pm: any = {}; (d.modules || []).forEach((m: any) => { pm[m.key] = v; }); return { ...x, permissions: pm }; })} />
              <Button title={g.id ? 'Save group' : 'Create group'} icon="checkmark" style={{ marginTop: 12 }} disabled={!g.name.trim()} onPress={save} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}
