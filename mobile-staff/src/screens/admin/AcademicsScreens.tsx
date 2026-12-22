import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { confirm } from '../../confirm';
import { act, canWrite, openUrl, useSite, withQuery } from '../../site';
import { api } from '../../api';
import { ActionMenu, Banner, Blank, Check, Head, Meter, PageView, SaveBar, Search, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Button, C, F, Field, Icon, IconName, s, Text, Tint, TINT } from '../../ui';
import { Panel, Table } from '../results/charts';
import { Chip, ChoiceChips, DateParts } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { tbg, tfg, tbd } from '../../theme';

/* School setup: academic sessions and terms (dates, weeks, holidays), class
 * levels and arms, opening classes for a term with their form teachers and
 * students, copying a term's setup, and the term-readiness checklist. */

const B = '/academics';
const FA: Record<string, IconName> = {
  'fa-calendar': 'calendar-outline', 'fa-bolt': 'flash-outline', 'fa-calendar-days': 'calendar-outline', 'fa-table-columns': 'grid-outline',
  'fa-umbrella-beach': 'umbrella-outline', 'fa-school': 'school-outline', 'fa-book': 'book-outline', 'fa-wallet': 'wallet-outline',
  'fa-user-check': 'checkmark-done-outline', 'fa-pen-to-square': 'create-outline', 'fa-file-lines': 'document-text-outline',
  'fa-users': 'people-outline', 'fa-user-tie': 'person-outline', 'fa-chalkboard-user': 'easel-outline', 'fa-calendar-xmark': 'calendar-clear-outline',
  'fa-door-closed': 'lock-closed-outline', 'fa-user-slash': 'person-remove-outline', 'fa-triangle-exclamation': 'warning-outline',
};
const ic = (fa?: string): IconName => (fa && FA[fa]) || 'ellipse-outline';
const STATE: Record<string, [string, Tint]> = {
  current: ['Now', 'green'], upcoming: ['Upcoming', 'sky'], past: ['Ended', 'slate'], ended: ['Ended', 'slate'], nodates: ['No dates', 'amber'],
};
const DAY_COL: Record<string, string> = { full: '#22c55e', part: '#f59e0b', missed: '#f43f5e', holiday: '#8b5cf6', future: '#e2e8f0' };
const today = () => { const t = new Date(); return `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`; };

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}
function Pill({ text, tint = 'slate' }: { text: string; tint?: Tint }) {
  const [bg, fg] = TINT[tint];
  return <View style={{ backgroundColor: tbg(bg), borderRadius: 99, paddingHorizontal: 9, paddingVertical: 3 }}><Text style={{ color: tfg(fg), fontWeight: '700', fontSize: 11.5 }}>{text}</Text></View>;
}
function Alerts({ items, navigation }: { items?: any[]; navigation: any }) {
  if (!items?.length) return null;
  return (
    <>
      {items.map((a: any, i: number) => (
        <Pressable key={i} disabled={!a.link} onPress={() => openUrl(navigation, a.link)}
          style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 10, borderWidth: 1, borderColor: tbd(a.tone === 'bad' ? '#fecdd3' : a.tone === 'info' ? '#bae6fd' : '#fde68a') }]}>
          <Icon name={ic(a.icon)} size={19} color={tfg(a.tone === 'bad' ? C.bad : a.tone === 'info' ? '#0369a1' : '#b45309')} />
          <Text style={{ flex: 1, marginLeft: 10, color: C.ink }}>{a.text}</Text>
          {a.link ? <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 8 }}>{a.link_label || 'Open'}</Text> : null}
        </Pressable>
      ))}
    </>
  );
}
async function runAct(url: string, fields: any, notify: (t: any, m: string) => void, after: () => void) {
  const r = await act(url, fields);
  if (r.ok) { notify('success', r.message || 'Done.'); after(); } else notify('error', r.error);
  return r;
}

/** What this term still needs before teaching, attendance and reports work. */
export function AcSetupScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/setup');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState('');
  const doStep = async (st: any) => {
    const a = st.action;
    if (!a) return;
    if (a.kind === 'dates') return navigation.navigate('AcTermForm', { url: a.url });
    if (a.kind === 'link') return openUrl(navigation, a.url, a.label);
    if (a.confirm && !(await confirm(a.label, a.confirm, a.label))) return;
    setBusy(st.key); await runAct(a.url, a.fields || {}, notify, p.refresh); setBusy('');
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Term setup" sub={d.term ? d.term.full_name : 'No term yet'}
          right={<ActionMenu items={[
            { icon: 'calendar-outline', label: 'Sessions', onPress: () => navigation.navigate('AcSessions', { url: d.urls.sessions }) },
            { icon: 'list-outline', label: 'Terms', onPress: () => navigation.navigate('AcTerms', { url: d.urls.terms }) },
            { icon: 'people-outline', label: 'Class setup', onPress: () => navigation.navigate('AcAssignments', { url: d.urls.assignments }) },
          ]} />} />
        {banner}
        {!d.term ? <Blank icon="calendar-outline" title="No term yet" text="Create a session and its terms first."><Button title="Add a term" icon="add" onPress={() => navigation.navigate('AcTermForm', { url: d.urls.add_term })} /></Blank> : (
          <>
            {d.terms?.length > 1 ? <Select label="Term" value={d.term_id} options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name + (t.is_active ? ' (active)' : '') }))} onChange={(v) => p.go({ term_id: v })} /> : null}
            <View style={[s.card, { marginBottom: 12 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'flex-end', marginBottom: 8 }}>
                <Text style={{ fontFamily: F.head, fontSize: 28, color: C.ink }}>{d.done}<Text style={{ fontSize: 16, color: C.muted }}> of {d.required}</Text></Text>
                <Text style={{ color: C.muted, marginLeft: 8, marginBottom: 4, flex: 1 }}>essentials done · {d.optional_done}/{d.optional_total} extras</Text>
              </View>
              <Meter value={d.done} max={d.required || 1} color={tfg(d.done >= d.required ? '#22c55e' : C.brand)} />
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 12 }}>
                {(d.unlocks || []).map((u: any) => <Chip key={u.label} text={u.label} icon={u.ready ? 'checkmark-circle' : 'time-outline'} tint={u.ready ? 'green' : 'amber'} />)}
              </View>
              {(d.unlocks || []).some((u: any) => !u.ready) ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{d.unlocks.filter((u: any) => !u.ready).map((u: any) => `${u.label} needs ${u.needs}`).join('. ')}.</Text> : null}
            </View>
            {(d.groups || []).map((g: any) => {
              const steps = (d.steps || []).filter((x: any) => x.group === g.key);
              if (!steps.length) return null;
              return (
                <Panel key={g.key} icon={ic(g.icon)} title={g.label} sub={`${steps.filter((x: any) => x.done).length} of ${steps.length} done`}>
                  {steps.map((st: any) => (
                    <View key={st.key} style={{ flexDirection: 'row', paddingVertical: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                      <Icon name={st.done ? 'checkmark-circle' : st.warn ? 'alert-circle' : st.optional ? 'ellipse-outline' : 'radio-button-off'} size={22}
                        color={tfg(st.done ? '#22c55e' : st.warn ? '#f59e0b' : st.optional ? C.faint : C.bad)} />
                      <View style={{ flex: 1, marginLeft: 10 }}>
                        <Text style={{ color: C.ink, fontWeight: '700' }}>{st.title}{st.optional ? <Text style={{ color: C.faint, fontWeight: '400' }}>  optional</Text> : null}</Text>
                        <Text style={{ color: tfg(st.done ? C.muted : st.warn ? '#b45309' : C.ink), fontSize: 13 }}>{st.detail}</Text>
                        {!st.done ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{st.why}</Text> : null}
                        {st.action && (d.can_write || st.action.kind === 'link') ? (
                          <Pressable onPress={() => doStep(st)} disabled={busy === st.key} style={{ alignSelf: 'flex-start', marginTop: 6 }}>
                            <Text style={{ color: C.brand, fontWeight: '700' }}>{busy === st.key ? 'Working…' : st.action.label} ›</Text>
                          </Pressable>
                        ) : null}
                      </View>
                    </View>
                  ))}
                </Panel>
              );
            })}
          </>
        )}
      </>
    )}</PageView>
  );
}

function SessionDates({ x }: { x: any }) {
  return <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.start_date && x.end_date ? `${x.start_date} – ${x.end_date}` : 'Dates not set'}{x.days_left != null && x.days_left >= 0 && x.state === 'current' ? ` · ${x.days_left} days left` : ''}</Text>;
}

/** Academic sessions, their terms, and which one is active. */
export function AcSessionsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/sessions');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Sessions" sub="The school year and its terms"
          right={<ActionMenu items={[
            canWrite(d) && { icon: 'add-circle-outline', label: 'New session', onPress: () => navigation.navigate('AcSessionForm', { url: d.add_url }) },
            { icon: 'list-outline', label: 'Terms', onPress: () => navigation.navigate('AcTerms', { url: d.urls.terms }) },
            { icon: 'checkbox-outline', label: 'Term setup checklist', onPress: () => navigation.navigate('AcSetup', { url: d.urls.setup }) },
            { icon: 'copy-outline', label: 'Copy a term', onPress: () => navigation.navigate('AcCopy', { url: d.urls.copy }) },
            { icon: 'arrow-up-circle-outline', label: 'Promotion', onPress: () => navigation.navigate('PromoHome', { url: d.urls.promotion }) },
          ]} />} />
        {banner}
        <Alerts items={d.alerts} navigation={navigation} />
        {d.next && canWrite(d) ? (
          <Pressable onPress={() => navigation.navigate('AcSessionForm', { url: d.add_url, next: d.next })}
            style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 12, borderWidth: 1, borderColor: tbd(d.next.urgent ? '#fde68a' : C.line) }]}>
            <Icon name="add-circle" size={24} color={C.brand} />
            <View style={{ flex: 1, marginLeft: 10 }}>
              <Text style={{ color: C.ink, fontWeight: '700' }}>Set up {d.next.name}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{d.next.urgent ? 'The current session ends soon. ' : ''}Creates the session with its three terms</Text>
            </View>
            <Icon name="chevron-forward" size={18} color={C.faint} />
          </Pressable>
        ) : null}
        {(d.sessions || []).map((x: any) => (
          <View key={x.id} style={[s.card, { marginBottom: 10, borderWidth: x.is_active ? 1.5 : 0, borderColor: C.brand }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ flex: 1 }}>
                <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                  <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{x.name}</Text>
                  {x.is_active ? <Pill text="Active" tint="indigo" /> : null}
                  {STATE[x.state] && x.state !== 'current' ? <Pill text={STATE[x.state][0]} tint={STATE[x.state][1]} /> : null}
                </View>
                <SessionDates x={x} />
              </View>
              {canWrite(d) ? (
                <ActionMenu title={x.name} items={[
                  { icon: 'create-outline', label: 'Edit name and dates', onPress: () => navigation.navigate('AcSessionForm', { url: x.edit_url }) },
                  !x.is_active && { icon: 'flash-outline', label: 'Make this the active session', onPress: async () => {
                    if (await confirm(`Make ${x.name} active?`, 'Pages that follow the active session will switch to it.', 'Make active')) runAct(x.activate_url, {}, notify, p.refresh);
                  } },
                ]} />
              ) : null}
            </View>
            {x.progress != null ? <View style={{ marginTop: 10 }}><Meter value={x.progress} max={100} /></View> : null}
            <View style={{ flexDirection: 'row', marginTop: 10, gap: 6, flexWrap: 'wrap' }}>
              {(x.terms || []).map((t: any) => <Chip key={t.number} text={t.name + (t.is_active ? ' · active' : '')} tint={t.is_active ? 'indigo' : t.state === 'nodates' ? 'amber' : 'slate'}
                onPress={() => navigation.navigate('AcTerms', { url: d.urls.terms })} />)}
              {!x.terms?.length ? <Text style={{ color: C.muted, fontSize: 12.5 }}>No terms yet</Text> : null}
            </View>
            <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.classes} classes · {x.students} students</Text>
          </View>
        ))}
      </>
    )}</PageView>
  );
}

export function AcSessionFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/sessions/add');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d || f) return;
    const n = route.params?.next;
    setF(d.session ? { ...d.session } : { name: n?.name || '', start_date: n?.start_date || '', end_date: n?.end_date || '', is_active: false, with_terms: true });
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const edit = !!d?.session;
  const save = async () => {
    if (!f.name.trim()) return notify('error', 'Give the session a name, e.g. 2027/2028.');
    setBusy(true);
    const r = await act(d.submit_url, edit ? { name: f.name, start_date: f.start_date, end_date: f.end_date }
      : { name: f.name, start_date: f.start_date, end_date: f.end_date, is_active: !!f.is_active, with_terms: !!f.with_terms });
    setBusy(false);
    if (r.ok) navigation.goBack(); else notify('error', r.error);
  };
  const y = new Date().getFullYear();
  return (
    <PageView p={p} footer={() => f ? <SaveBar text={edit ? 'Edit session' : 'New session'}><Button title={edit ? 'Save' : 'Create'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar> : null}>{() => f ? (
      <>
        <Head title={edit ? `Edit ${d.session.name}` : 'New session'} sub="Dates are optional — the terms' dates are used when these are blank" />
        {banner}
        <View style={s.card}>
          <Field label="Name" value={f.name} onChangeText={(v) => set('name', v)} placeholder="e.g. 2027/2028" />
          <DateParts label="Starts" value={f.start_date || ''} onChange={(v) => set('start_date', v)} fromYear={y - 3} toYear={y + 2} />
          <DateParts label="Ends" value={f.end_date || ''} onChange={(v) => set('end_date', v)} fromYear={y - 3} toYear={y + 3} />
          {!edit ? (
            <>
              <Check label="Create First, Second and Third Term" sub="Dates copied from the current session, one year on" value={!!f.with_terms} onChange={(v) => set('with_terms', v)} />
              <Check label="Make it the active session now" sub="Usually done when the new school year starts" value={!!f.is_active} onChange={(v) => set('is_active', v)} />
            </>
          ) : null}
        </View>
      </>
    ) : null}</PageView>
  );
}

/** Every term with its dates, weeks and progress. */
export function AcTermsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/terms');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  return (
    <PageView p={p}>{() => {
      const bySess: Record<string, any[]> = {};
      (d.terms || []).forEach((t: any) => { (bySess[t.session] = bySess[t.session] || []).push(t); });
      return (
        <>
          <Head title="Terms" sub="Dates, weeks, holidays and the active term"
            right={<ActionMenu items={[
              canWrite(d) && { icon: 'add-circle-outline', label: 'New term', onPress: () => navigation.navigate('AcTermForm', { url: d.urls.add }) },
              { icon: 'calendar-outline', label: 'Sessions', onPress: () => navigation.navigate('AcSessions', { url: d.urls.sessions }) },
              { icon: 'checkbox-outline', label: 'Term setup checklist', onPress: () => navigation.navigate('AcSetup', { url: d.urls.setup }) },
            ]} />} />
          {banner}
          <Alerts items={d.alerts} navigation={navigation} />
          {!d.terms?.length ? <Blank icon="calendar-outline" title="No terms yet" text="Add the terms of the session." /> : Object.entries(bySess).map(([sess, terms]) => (
            <View key={sess}>
              <Text style={s.section}>{sess.toUpperCase()}</Text>
              {terms.map((t: any) => (
                <Pressable key={t.id} onPress={() => navigation.navigate('AcTerm', { url: t.view_url, name: t.name })}
                  style={[s.card, { marginBottom: 10, borderWidth: t.is_active ? 1.5 : 0, borderColor: C.brand }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ flex: 1 }}>
                      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                        <Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink }}>{t.name}</Text>
                        {t.is_active ? <Pill text="Active" tint="indigo" /> : null}
                        {STATE[t.state] && t.state !== 'current' ? <Pill text={STATE[t.state][0]} tint={STATE[t.state][1]} /> : null}
                      </View>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{t.start_date && t.end_date ? `${t.start_date} – ${t.end_date}` : 'Dates not set'}{t.week ? ` · week ${t.week} of ${t.weeks}` : ` · ${t.weeks} weeks`}</Text>
                    </View>
                    {canWrite(d) ? (
                      <ActionMenu title={`${t.name} ${t.session}`} items={[
                        { icon: 'create-outline', label: 'Edit dates', onPress: () => navigation.navigate('AcTermForm', { url: t.edit_url }) },
                        { icon: 'checkbox-outline', label: 'Setup checklist', onPress: () => navigation.navigate('AcSetup', { url: t.setup_url }) },
                        !t.is_active && { icon: 'flash-outline', label: 'Make this the active term', onPress: async () => {
                          if (await confirm(`Make ${t.name} active?`, 'Attendance, scores and most pages switch to this term.', 'Make active')) runAct(t.activate_url, {}, notify, p.refresh);
                        } },
                      ]} />
                    ) : null}
                  </View>
                  {t.progress != null ? <View style={{ marginTop: 10 }}><Meter value={t.progress} max={100} /></View> : null}
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>{t.classes} classes · {t.students} students · {t.holidays} holiday days{t.results_published ? ' · results published' : ''}</Text>
                </Pressable>
              ))}
            </View>
          ))}
        </>
      );
    }}</PageView>
  );
}

export function AcTermFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/terms/add');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d || f) return;
    setF(d.term ? { start_date: d.term.start_date || '', end_date: d.term.end_date || '', regenerate_weeks: !d.term.start_date }
      : { session_id: d.sessions?.[0]?.id || '', term_number: 1, start_date: '', end_date: '', is_active: false });
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const edit = !!d?.term;
  const save = async () => {
    if (f.start_date && f.end_date && f.end_date < f.start_date) return notify('error', 'The term ends before it starts.');
    setBusy(true);
    const r = await act(d.submit_url, edit ? { start_date: f.start_date, end_date: f.end_date, regenerate_weeks: !!f.regenerate_weeks } : { ...f, is_active: !!f.is_active });
    setBusy(false);
    if (r.ok) navigation.goBack(); else notify('error', r.error);
  };
  const y = new Date().getFullYear();
  return (
    <PageView p={p} footer={() => f ? <SaveBar text={edit ? d.term.full_name : 'New term'}><Button title={edit ? 'Save' : 'Create'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar> : null}>{() => f ? (
      <>
        <Head title={edit ? 'Term dates' : 'New term'} sub={edit ? d.term.full_name : 'Weeks are made from the dates'} />
        {banner}
        <View style={s.card}>
          {!edit ? (
            <>
              <Select label="Session" value={f.session_id} options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('session_id', v)} />
              <Text style={s.label}>Term</Text>
              <ChoiceChips items={[{ value: '1', label: 'First' }, { value: '2', label: 'Second' }, { value: '3', label: 'Third' }]} value={String(f.term_number)} onChange={(v) => v && set('term_number', v)} />
            </>
          ) : null}
          <DateParts label="Resumes" value={f.start_date} onChange={(v) => set('start_date', v)} fromYear={y - 2} toYear={y + 2} />
          <DateParts label="Closes" value={f.end_date} onChange={(v) => set('end_date', v)} fromYear={y - 2} toYear={y + 2} />
          {edit ? <Check label="Rebuild the weeks from these dates" sub="Replaces the term's weeks; attendance already taken stays" value={!!f.regenerate_weeks} onChange={(v) => set('regenerate_weeks', v)} />
            : <Check label="Make it the active term" value={!!f.is_active} onChange={(v) => set('is_active', v)} />}
        </View>
      </>
    ) : null}</PageView>
  );
}

/** One term: progress, its weeks day by day, and holidays. */
export function AcTermScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [hol, setHol] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const go = async (key: string, url: string, fields: any = {}) => { setBusy(key); await runAct(url, fields, notify, p.refresh); setBusy(''); };
  return (
    <PageView p={p}>{() => {
      const t = d.term, st = d.stats || {};
      const w = canWrite(d);
      return (
        <>
          <Head title={t.name} sub={`${t.session}${t.start_date ? ` · ${t.start_date} – ${t.end_date}` : ' · no dates yet'}`}
            right={<ActionMenu items={[
              w && { icon: 'create-outline', label: 'Edit dates', onPress: () => navigation.navigate('AcTermForm', { url: d.urls.edit }) },
              w && { icon: 'umbrella-outline', label: 'Add a holiday or break', onPress: () => setHol({ date: today(), end_date: '', holiday_type: 'Public Holiday', reason: '' }) },
              w && t.has_start && { icon: 'refresh-outline', label: 'Rebuild weeks from the dates', onPress: async () => {
                if (await confirm('Rebuild the weeks?', 'The weeks are recreated from the term dates.', 'Rebuild')) go('gen', d.urls.generate_weeks);
              } },
              { icon: 'checkbox-outline', label: 'Setup checklist', onPress: () => navigation.navigate('AcSetup', { url: d.urls.setup }) },
            ]} />} />
          {banner}
          {d.terms?.length > 1 ? <Select label="Term" value={t.id} options={d.terms.map((x: any) => ({ value: x.id, label: x.label }))} onChange={(v) => p.goUrl(d.terms.find((x: any) => String(x.id) === String(v)).url)} /> : null}
          {t.progress != null ? (
            <View style={[s.card, { marginBottom: 12 }]}>
              <View style={{ flexDirection: 'row', marginBottom: 6 }}>
                <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{t.state === 'current' ? `Week ${st.current_week || '–'} of ${st.weeks}` : STATE[t.state]?.[0] || ''}</Text>
                <Text style={{ color: C.muted }}>{t.days_left != null ? `${t.days_left} days left` : t.days_to_start != null ? `starts in ${t.days_to_start} days` : ''}</Text>
              </View>
              <Meter value={t.progress} max={100} />
            </View>
          ) : null}
          <Tiles hero items={[{ label: 'Weeks', value: st.weeks, sub: st.expected_weeks ? `${st.expected_weeks} expected` : undefined }, { label: 'School days', value: st.school_days, sub: `${st.holiday_days} holiday` },
            { label: 'Attendance taken', value: st.coverage, unit: '%', sub: `${st.taken_days} of ${st.past_days} days`, tone: st.coverage >= 90 ? 'good' : st.coverage >= 60 ? 'mid' : 'bad' }]} />
          <Panel icon="umbrella-outline" title="Holidays and breaks" right={w ? <Pressable onPress={() => setHol({ date: today(), end_date: '', holiday_type: 'Public Holiday', reason: '' })}><Text style={{ color: C.brand, fontWeight: '700' }}>Add</Text></Pressable> : undefined}>
            {!d.breaks?.length ? <Text style={{ color: C.muted }}>No holidays marked. They're skipped when counting school days.</Text> : d.breaks.map((b: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ width: 8, height: 34, borderRadius: 4, backgroundColor: tbg(b.type === 'Mid-term Break' ? '#8b5cf6' : '#f59e0b'), marginRight: 10, opacity: b.past ? 0.4 : 1 }} />
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{b.reason}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{b.label} · {b.days} day{b.days === 1 ? '' : 's'}{b.type ? ` · ${b.type}` : ''}</Text>
                </View>
                {w ? <Pressable hitSlop={8} accessibilityLabel={`Remove ${b.reason}`} onPress={async () => {
                  if (await confirm('Remove this holiday?', `${b.reason} (${b.label})`, 'Remove')) go('rm', d.urls.remove_holidays, { ids: b.ids.join(',') });
                }}><Icon name="trash-outline" size={19} color={C.bad} /></Pressable> : null}
              </View>
            ))}
          </Panel>
          <Panel icon="grid-outline" title="Weeks" sub="Each school day: attendance taken, part, missed or holiday"
            right={w ? <Pressable onPress={() => go('add', d.urls.add_week)} disabled={busy === 'add'}><Text style={{ color: C.brand, fontWeight: '700' }}>{busy === 'add' ? '…' : 'Add week'}</Text></Pressable> : undefined}>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 6 }}>
              {[['full', 'All classes'], ['part', 'Some'], ['missed', 'Missed'], ['holiday', 'Holiday']].map(([k, l]) => (
                <View key={k} style={{ flexDirection: 'row', alignItems: 'center', marginRight: 12, marginBottom: 4 }}>
                  <View style={{ width: 10, height: 10, borderRadius: 3, backgroundColor: tbg(DAY_COL[k]), marginRight: 4 }} /><Text style={{ color: C.muted, fontSize: 12 }}>{l}</Text>
                </View>
              ))}
            </View>
            {!d.weeks?.length ? (
              <View>
                <Text style={{ color: C.muted, marginBottom: 8 }}>No weeks yet.</Text>
                {w && t.has_start ? <Button title="Make weeks from the dates" busy={busy === 'gen'} onPress={() => go('gen', d.urls.generate_weeks)} /> : null}
              </View>
            ) : d.weeks.map((wk: any) => (
              <View key={wk.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9'), backgroundColor: tbg(wk.current ? '#eef2ff' : undefined), marginHorizontal: -6, paddingHorizontal: 6, borderRadius: 8 }}>
                <View style={{ width: 64 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>Week {wk.week_number}</Text>
                  <Text style={{ color: C.muted, fontSize: 11 }}>{wk.label}</Text>
                </View>
                <View style={{ flex: 1, flexDirection: 'row', gap: 4 }}>
                  {wk.days.map((dy: any) => (
                    <View key={dy.date} style={{ flex: 1, alignItems: 'center' }}>
                      <View style={{ width: '100%', height: 22, borderRadius: 5, backgroundColor: tbg(DAY_COL[dy.status] || '#e2e8f0'), alignItems: 'center', justifyContent: 'center' }}>
                        <Text style={{ color: tfg(dy.status === 'future' ? C.muted : '#fff'), fontSize: 11, fontWeight: '700' }}>{dy.n}</Text>
                      </View>
                      <Text style={{ color: C.faint, fontSize: 10 }}>{dy.day[0]}</Text>
                    </View>
                  ))}
                </View>
                {w && wk.is_last ? <Pressable hitSlop={8} style={{ marginLeft: 8 }} accessibilityLabel="Delete last week" onPress={async () => {
                  if (await confirm(`Delete week ${wk.week_number}?`, 'Only the last week can be deleted.', 'Delete')) go('del', wk.delete_url);
                }}><Icon name="close-circle-outline" size={19} color={C.faint} /></Pressable> : <View style={{ width: 27 }} />}
              </View>
            ))}
          </Panel>
          <Sheet open={!!hol} title="Add a holiday or break" onClose={() => setHol(null)}>
            {hol ? (
              <>
                <ChoiceChips items={['Public Holiday', 'Mid-term Break', 'Other'].map((x) => ({ value: x, label: x === 'Public Holiday' ? 'Public holiday' : x === 'Mid-term Break' ? 'Mid-term break' : 'Other' }))}
                  value={hol.holiday_type} onChange={(v) => v && setHol({ ...hol, holiday_type: v, reason: hol.reason || (v === 'Mid-term Break' ? 'Mid-term break' : '') })} />
                <Field label="Reason" value={hol.reason} onChangeText={(v) => setHol({ ...hol, reason: v })} placeholder="e.g. Independence Day" />
                <DateParts label="From" value={hol.date} onChange={(v) => setHol({ ...hol, date: v })} fromYear={new Date().getFullYear() - 1} toYear={new Date().getFullYear() + 1} />
                <DateParts label="To (for a break of several days)" value={hol.end_date} onChange={(v) => setHol({ ...hol, end_date: v })} fromYear={new Date().getFullYear() - 1} toYear={new Date().getFullYear() + 1} />
                <Button title="Add" busy={busy === 'hol'} onPress={async () => {
                  if (!hol.date || !hol.reason.trim()) return notify('error', 'Give a date and a reason.');
                  setBusy('hol'); const r = await act(d.urls.add_holiday, hol); setBusy('');
                  if (r.ok) { setHol(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Class levels (JSS1, SSS2…) with their arms and sections. */
export function AcClassesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/classes');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const save = async () => {
    if (!String(f.name).trim() || !f.level) return notify('error', 'Give the class a name and a level.');
    setBusy(true); const r = await act(f.url, { name: f.name, level: f.level, description: f.description, section: f.section }); setBusy(false);
    if (r.ok) { setF(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => {
      const secLabel = (k: string) => (d.sections || []).find((x: any) => x.key === k)?.label || 'No section';
      const groups: Record<string, any[]> = {};
      (d.classes || []).forEach((c: any) => { (groups[c.section || ''] = groups[c.section || ''] || []).push(c); });
      return (
        <>
          <Head title="Classes" sub={d.term ? `Students placed for ${d.term}` : undefined}
            right={<ActionMenu items={[
              canWrite(d) && { icon: 'add-circle-outline', label: 'New class', onPress: () => setF({ url: d.add_url, name: '', level: String(d.next_level || ''), description: '', section: '' }) },
              { icon: 'git-branch-outline', label: 'Arms', onPress: () => navigation.navigate('AcArms', { url: d.urls.arms }) },
              { icon: 'people-outline', label: 'Class setup for the term', onPress: () => navigation.navigate('AcAssignments', { url: d.urls.assignments }) },
            ]} />} />
          {banner}
          <Tiles hero items={[{ label: 'Classes', value: d.totals?.classes }, { label: 'Open this term', value: d.totals?.opened }, { label: 'Arms', value: d.totals?.arms }, { label: 'Students', value: d.totals?.students }]} />
          <Alerts items={d.alerts} navigation={navigation} />
          {d.suggest?.length && canWrite(d) ? (
            <Panel icon="bulb-outline" title="Suggested classes">
              <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
                {d.suggest.map((x: any) => <Chip key={x.name || x} text={`+ ${x.name || x}`} tint="indigo" onPress={() => setF({ url: d.add_url, name: x.name || x, level: String(x.level || d.next_level || ''), description: x.description || '', section: x.section || '' })} />)}
              </View>
            </Panel>
          ) : null}
          {Object.entries(groups).map(([sec, list]) => (
            <View key={sec}>
              <Text style={s.section}>{secLabel(sec).toUpperCase()}</Text>
              <View style={[s.card, { paddingVertical: 4 }]}>
                {list.map((c: any, i: number) => (
                  <View key={c.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ width: 38, height: 38, borderRadius: 10, backgroundColor: tbg(c.opened ? '#eef2ff' : '#f1f5f9'), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                      <Text style={{ color: tfg(c.opened ? C.brand : C.muted), fontWeight: '700' }}>{c.level}</Text>
                    </View>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{c.name}{!c.opened ? <Text style={{ color: C.faint, fontWeight: '400' }}>  not open this term</Text> : null}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{c.students} students · {c.subjects} subjects{c.arms?.filter((a: any) => !a.default).length ? ` · ${c.arms.filter((a: any) => !a.default).map((a: any) => a.name).join(', ')}` : ''}</Text>
                    </View>
                    {canWrite(d) ? (
                      <ActionMenu title={c.name} items={[
                        { icon: 'create-outline', label: 'Edit class', onPress: () => setF({ url: c.edit_url, name: c.name, level: String(c.level), description: c.description || '', section: c.section || '', edit: true }) },
                        { icon: 'trash-outline', label: 'Delete class', danger: true, onPress: async () => {
                          if (await confirm(`Delete ${c.name}?`, c.students ? 'It has students — the website will refuse if it is in use.' : 'This class will be removed.', 'Delete')) runAct(c.delete_url, {}, notify, p.refresh);
                        } },
                      ]} />
                    ) : null}
                  </View>
                ))}
              </View>
            </View>
          ))}
          <Sheet open={!!f} title={f?.edit ? `Edit ${f?.name}` : 'New class'} onClose={() => setF(null)}>
            {f ? (
              <>
                <F2 a={<Field label="Name" value={f.name} onChangeText={(v) => setF({ ...f, name: v.toUpperCase() })} placeholder="e.g. JSS1" autoCapitalize="characters" />}
                  b={<Field label="Level (order)" value={f.level} onChangeText={(v) => setF({ ...f, level: v.replace(/\D/g, '') })} keyboardType="number-pad" />} />
                <Field label="Description" value={f.description} onChangeText={(v) => setF({ ...f, description: v })} placeholder="e.g. Junior Secondary School 1" />
                <Text style={s.label}>Section</Text>
                <ChoiceChips items={(d.sections || []).map((x: any) => ({ value: x.key, label: x.label }))} value={f.section} onChange={(v) => setF({ ...f, section: v })} />
                <Button title={f.edit ? 'Save' : 'Add class'} busy={busy} onPress={save} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Arms (A, B, Gold, Science…) and which class has which arm this term. */
export function AcArmsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/arms');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const save = async () => {
    if (!String(f.name).trim()) return notify('error', 'Give the arm a name.');
    setBusy(true); const r = await act(f.url, { name: f.name, description: f.description }); setBusy(false);
    if (r.ok) { setF(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => {
      const arms = d.arms || [];
      return (
        <>
          <Head title="Arms" sub={d.uses_arms ? `Streams within each class · ${d.term || ''}` : 'This school does not use arms'}
            right={canWrite(d) ? <Button title="Add" icon="add" onPress={() => setF({ url: d.add_url, name: '', description: '' })} style={{ minHeight: 40 }} /> : null} />
          {banner}
          {canWrite(d) ? (
            <View style={[s.card, { marginBottom: 12 }]}>
              <Check label="Our classes are split into arms" sub="Turn off if each class is one group (e.g. just JSS1)" value={!!d.uses_arms}
                onChange={async (v) => { await runAct(d.uses_url, { uses_arms: v ? '1' : '0' }, notify, p.refresh); }} />
            </View>
          ) : null}
          {d.suggest?.length && canWrite(d) ? (
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 6 }}>
              <Text style={{ color: C.muted, marginRight: 6, marginTop: 5 }}>Quick add:</Text>
              {d.suggest.map((x: string) => <Chip key={x} text={`+ ${x}`} tint="indigo" onPress={() => runAct(d.add_url, { name: x }, notify, p.refresh)} />)}
            </View>
          ) : null}
          {arms.length && d.grid?.length ? (
            <Panel icon="grid-outline" title="Students per class and arm" sub="This term · tap a number to open that class">
              <Table head={['Class', ...arms.map((a: any) => a.name)]} first={80} col={62}
                rows={d.grid.map((g: any) => ({ key: g.id, cells: [g.name, ...arms.map((a: any) => {
                  const c = g.cells?.[String(a.id)];
                  return c ? <Pressable key={a.id} onPress={() => navigation.navigate('AcAssignment', { url: c.url })}><Text style={{ color: C.brand, fontWeight: '700' }}>{c.students}</Text></Pressable> : <Text key={a.id} style={{ color: C.faint }}>·</Text>;
                })] }))} />
            </Panel>
          ) : null}
          {!arms.length ? <Blank icon="git-branch-outline" title="No arms yet" text="Add arms such as A, B or Gold, Silver." /> : (
            <View style={[s.card, { paddingVertical: 4 }]}>
              {arms.map((a: any, i: number) => (
                <View key={a.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{a.name}{(d.unused || []).includes(a.name) ? <Text style={{ color: C.faint, fontWeight: '400' }}>  not used this term</Text> : null}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{a.students} students{a.classes?.length ? ` · ${a.classes.join(', ')}` : ''}{a.description ? ` · ${a.description}` : ''}</Text>
                  </View>
                  {canWrite(d) && a.edit_url ? (
                    <ActionMenu title={a.name} items={[
                      { icon: 'create-outline', label: 'Rename', onPress: () => setF({ url: a.edit_url, name: a.name, description: a.description || '', edit: true }) },
                      { icon: 'trash-outline', label: 'Delete arm', danger: true, onPress: async () => {
                        if (await confirm(`Delete ${a.name}?`, a.students ? 'It has students this term.' : 'This arm will be removed.', 'Delete')) runAct(a.delete_url, {}, notify, p.refresh);
                      } },
                    ]} />
                  ) : null}
                </View>
              ))}
            </View>
          )}
          <Sheet open={!!f} title={f?.edit ? 'Rename arm' : 'New arm'} onClose={() => setF(null)}>
            {f ? (
              <>
                <Field label="Name" value={f.name} onChangeText={(v) => setF({ ...f, name: v })} placeholder="e.g. Gold" />
                <Field label="Description (optional)" value={f.description} onChangeText={(v) => setF({ ...f, description: v })} />
                <Button title={f.edit ? 'Save' : 'Add arm'} busy={busy} onPress={save} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Classes open this term, their form teachers and students. */
export function AcAssignmentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/assignments');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [add, setAdd] = useState<any>(null);
  const [ft, setFt] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  return (
    <PageView p={p}>{() => {
      const list = d.assignments || [];
      const w = canWrite(d);
      const byClass: [any, any[]][] = (d.classes || []).map((c: any) => [c, list.filter((a: any) => a.class_id === c.id)]).filter(([, a]: any) => a.length);
      const total = list.reduce((n: number, a: any) => n + (a.students || 0), 0);
      return (
        <>
          <Head title="Class setup" sub={d.selected_term ? `${d.selected_term.name} · ${list.length} classes · ${total} students` : undefined}
            right={<ActionMenu items={[
              w && { icon: 'add-circle-outline', label: 'Open a class for this term', onPress: () => setAdd({ class_id: '', arm_ids: [], form_teacher: '', form_teacher_phone: '' }) },
              w && !d.uses_arms && { icon: 'flash-outline', label: 'Open every class', onPress: async () => {
                if (await confirm('Open every class?', 'Each class is opened for this term.', 'Open all')) runAct(d.setup_url, { term_id: d.term_id }, notify, p.refresh);
              } },
              { icon: 'copy-outline', label: 'Copy from another term', onPress: () => navigation.navigate('AcCopy', { url: d.urls.copy }) },
              { icon: 'grid-outline', label: 'Classes', onPress: () => navigation.navigate('AcClasses', { url: d.urls.classes }) },
              { icon: 'git-branch-outline', label: 'Arms', onPress: () => navigation.navigate('AcArms', { url: d.urls.arms }) },
              { icon: 'checkbox-outline', label: 'Term setup checklist', onPress: () => navigation.navigate('AcSetup', { url: d.urls.setup }) },
            ]} />} />
          {banner}
          <Select label="Term" value={d.term_id} options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => p.go({ term_id: v })} />
          {d.unplaced ? (
            <Pressable onPress={() => openUrl(navigation, d.urls.students)} style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 10, borderWidth: 1, borderColor: tbd('#fde68a') }]}>
              <Icon name="person-remove-outline" size={19} color={tfg('#b45309')} />
              <Text style={{ flex: 1, marginLeft: 10, color: C.ink }}>{d.unplaced} student{d.unplaced === 1 ? ' has' : 's have'} no class this term</Text>
              <Text style={{ color: C.brand, fontWeight: '700' }}>See</Text>
            </Pressable>
          ) : null}
          {!list.length ? (
            <Blank icon="school-outline" title="No classes open this term" text={d.prev_term ? `Copy the classes and students from ${d.prev_term.name || 'the last term'}, or open them one by one.` : 'Open each class (and its arms) for the term.'}>
              {w ? <View style={{ gap: 8 }}>
                {d.prev_term ? <Button title="Copy from the last term" icon="copy" onPress={() => navigation.navigate('AcCopy', { url: withQuery(d.urls.copy, { to_term_id: d.term_id }) })} /> : null}
                <Button title="Open a class" kind="soft" icon="add" onPress={() => setAdd({ class_id: '', arm_ids: [], form_teacher: '', form_teacher_phone: '' })} />
              </View> : null}
            </Blank>
          ) : byClass.map(([c, arms]) => (
            <View key={c.id}>
              <Text style={s.section}>{c.name.toUpperCase()}</Text>
              <View style={[s.card, { paddingVertical: 4 }]}>
                {arms.map((a: any, i: number) => (
                  <Pressable key={a.id} onPress={() => navigation.navigate('AcAssignment', { url: a.view_url, name: a.name })}
                    style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{a.name}</Text>
                      <Text style={{ color: tfg(a.form_teacher ? C.muted : '#b45309'), fontSize: 12.5 }}>{a.form_teacher ? `Form teacher: ${a.form_teacher}` : 'No form teacher'}</Text>
                    </View>
                    <View style={{ alignItems: 'flex-end', marginRight: 6 }}>
                      <Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink }}>{a.students}</Text>
                      <Text style={{ color: C.faint, fontSize: 11 }}>{a.boys}♂ {a.girls}♀</Text>
                    </View>
                    {w ? (
                      <ActionMenu title={a.name} items={[
                        { icon: 'person-outline', label: 'Form teacher', onPress: () => setFt({ url: a.edit_teacher_url, form_teacher: a.form_teacher || '', form_teacher_phone: a.form_teacher_phone || '', name: a.name }) },
                        { icon: 'trash-outline', label: 'Close for this term', danger: true, onPress: async () => {
                          if (await confirm(`Remove ${a.name} from this term?`, a.ever ? 'It has had students this term, so the website may refuse.' : 'The class is closed for this term.', 'Remove')) runAct(a.delete_url, {}, notify, p.refresh);
                        } },
                      ]} />
                    ) : null}
                  </Pressable>
                ))}
              </View>
            </View>
          ))}
          <Sheet open={!!add} title="Open a class" onClose={() => setAdd(null)}>
            {add ? (
              <>
                <Select label="Class" value={add.class_id} blank="—" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setAdd({ ...add, class_id: v })} />
                {d.uses_arms ? (
                  <>
                    <Text style={s.label}>Arms</Text>
                    <ChoiceChips multi items={(d.arms || []).map((x: any) => ({ value: String(x.id), label: x.name }))} value={add.arm_ids} onChange={(v) => setAdd({ ...add, arm_ids: v })} />
                  </>
                ) : null}
                <F2 a={<Field label="Form teacher" value={add.form_teacher} onChangeText={(v) => setAdd({ ...add, form_teacher: v })} />}
                  b={<Field label="Their phone" value={add.form_teacher_phone} onChangeText={(v) => setAdd({ ...add, form_teacher_phone: v })} keyboardType="phone-pad" />} />
                <Button title="Open class" busy={busy} onPress={async () => {
                  if (!add.class_id) return notify('error', 'Choose the class.');
                  if (d.uses_arms && !add.arm_ids.length) return notify('error', 'Pick at least one arm.');
                  setBusy(true); const r = await act(d.add_url, { term_id: d.term_id, class_id: add.class_id, arm_ids: add.arm_ids, form_teacher: add.form_teacher, form_teacher_phone: add.form_teacher_phone }); setBusy(false);
                  if (r.ok) { setAdd(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
                }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!ft} title={ft ? `Form teacher · ${ft.name}` : ''} onClose={() => setFt(null)}>
            {ft ? (
              <>
                <Field label="Name" value={ft.form_teacher} onChangeText={(v) => setFt({ ...ft, form_teacher: v })} />
                <Field label="Phone" value={ft.form_teacher_phone} onChangeText={(v) => setFt({ ...ft, form_teacher_phone: v })} keyboardType="phone-pad" />
                <Button title="Save" busy={busy} onPress={async () => {
                  setBusy(true); const r = await act(ft.url, { form_teacher: ft.form_teacher, form_teacher_phone: ft.form_teacher_phone }); setBusy(false);
                  if (r.ok) { setFt(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** One class this term: its students — add, remove or move them. */
export function AcAssignmentScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const [pick, setPick] = useState<Set<number> | null>(null);       // move mode
  const [addOpen, setAddOpen] = useState(false);
  const [addPick, setAddPick] = useState<Set<number>>(new Set());
  const [aq, setAq] = useState('');
  const [mv, setMv] = useState<any>(null);
  const [ft, setFt] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  return (
    <PageView p={p} footer={() => pick ? (
      <SaveBar text={`${pick.size} selected`} sub="Move them to another class">
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Button title="Cancel" kind="ghost" onPress={() => setPick(null)} style={{ minHeight: 44 }} />
          <Button title="Move" icon="arrow-forward" disabled={!pick.size} onPress={() => setMv({ to_session_id: d.assignment.session_id, to_class_id: '', to_arm_id: '' })} style={{ minHeight: 44 }} />
        </View>
      </SaveBar>
    ) : null}>{() => {
      const a = d.assignment;
      const w = canWrite(d);
      const rows = (d.enrollments || []).filter((e: any) => !q.trim() || `${e.full_name} ${e.student_no}`.toLowerCase().includes(q.trim().toLowerCase()));
      const avail = (d.available_students || []).filter((x: any) => !aq.trim() || `${x.full_name} ${x.student_id}`.toLowerCase().includes(aq.trim().toLowerCase()));
      const boys = (d.enrollments || []).filter((e: any) => e.gender === 'Male').length;
      return (
        <>
          <Head title={a.display_name} sub={a.term}
            right={<ActionMenu items={[
              w && { icon: 'person-add-outline', label: 'Add students', onPress: () => { setAddPick(new Set()); setAq(''); setAddOpen(true); } },
              w && { icon: 'swap-horizontal-outline', label: 'Move students to another class', onPress: () => setPick(new Set()) },
              w && { icon: 'person-outline', label: 'Form teacher', onPress: () => setFt({ form_teacher: a.form_teacher || '', form_teacher_phone: a.form_teacher_phone || '' }) },
            ]} />} />
          {banner}
          {d.siblings?.length > 1 ? (
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
              {d.siblings.map((x: any) => <Chip key={x.id} text={x.name} tint={x.id === a.id ? 'indigo' : 'slate'} onPress={() => x.id !== a.id && navigation.replace('AcAssignment', { url: x.url, name: x.name })} />)}
            </ScrollView>
          ) : null}
          <Tiles hero items={[{ label: 'Students', value: d.enrollments?.length || 0 }, { label: 'Boys', value: boys }, { label: 'Girls', value: (d.enrollments?.length || 0) - boys }]} />
          <Pressable disabled={!w} onPress={() => setFt({ form_teacher: a.form_teacher || '', form_teacher_phone: a.form_teacher_phone || '' })} style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 12 }]}>
            <Icon name="person-circle-outline" size={26} color={tfg(a.form_teacher ? C.brand : C.faint)} />
            <View style={{ flex: 1, marginLeft: 10 }}>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>Form teacher</Text>
              <Text style={{ color: tfg(a.form_teacher ? C.ink : '#b45309'), fontWeight: '700' }}>{a.form_teacher || 'Not set'}{a.form_teacher_phone ? ` · ${a.form_teacher_phone}` : ''}</Text>
            </View>
            {w ? <Icon name="create-outline" size={18} color={C.faint} /> : null}
          </Pressable>
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          {!rows.length ? <Blank icon="people-outline" title={d.enrollments?.length ? 'No match' : 'No students yet'} text={d.enrollments?.length ? undefined : 'Add students to this class.'}>
            {w && !d.enrollments?.length ? <Button title="Add students" icon="person-add" onPress={() => { setAddPick(new Set()); setAddOpen(true); }} /> : null}
          </Blank> : (
            <View style={[s.card, { paddingVertical: 4 }]}>
              {rows.map((e: any, i: number) => (
                <Pressable key={e.id} onPress={() => pick ? setPick((old) => { const n = new Set(old || []); if (n.has(e.student_id)) n.delete(e.student_id); else n.add(e.student_id); return n; }) : navigation.navigate('Student', { url: `/students/${e.student_id}`, name: e.full_name })}
                  style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  {pick ? <Icon name={pick.has(e.student_id) ? 'checkbox' : 'square-outline'} size={22} color={tfg(pick.has(e.student_id) ? C.brand : C.faint)} style={{ marginRight: 10 }} /> : null}
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{e.full_name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{e.student_no}{e.gender ? ` · ${e.gender}` : ''}{e.medical ? ' · medical note' : ''}</Text>
                  </View>
                  {w && !pick ? <Pressable hitSlop={8} accessibilityLabel={`Remove ${e.full_name}`} onPress={async () => {
                    if (await confirm(`Remove ${e.full_name}?`, `They leave ${a.display_name} for this term (their record is kept).`, 'Remove')) runAct(e.remove_url, {}, notify, p.refresh);
                  }}><Icon name="remove-circle-outline" size={20} color={C.bad} /></Pressable> : null}
                </Pressable>
              ))}
            </View>
          )}
          <Sheet open={addOpen} title={`Add to ${a.display_name}`} onClose={() => setAddOpen(false)}>
            <Search value={aq} onChange={setAq} placeholder="Students not in a class this term" />
            {!avail.length ? <Text style={{ color: C.muted }}>{d.available_students?.length ? 'No match.' : 'Every student already has a class this term.'}</Text> : (
              <>
                <Check label={`Tick all ${avail.length} shown`} value={avail.every((x: any) => addPick.has(x.id))} onChange={(v) => { const n = new Set(addPick); avail.forEach((x: any) => (v ? n.add(x.id) : n.delete(x.id))); setAddPick(n); }} />
                {avail.slice(0, 200).map((x: any) => (
                  <Check key={x.id} label={x.full_name} sub={x.student_id} value={addPick.has(x.id)} onChange={(v) => { const n = new Set(addPick); if (v) n.add(x.id); else n.delete(x.id); setAddPick(n); }} />
                ))}
              </>
            )}
            <Button title={`Add ${addPick.size || ''} student${addPick.size === 1 ? '' : 's'}`} disabled={!addPick.size} busy={busy} onPress={async () => {
              setBusy(true); const r = await act(d.enroll_url, { 'student_ids[]': [...addPick].map(String) }); setBusy(false);
              if (r.ok) { setAddOpen(false); notify('success', r.message); p.refresh(); } else notify('error', r.error);
            }} />
          </Sheet>
          <Sheet open={!!mv} title={`Move ${pick?.size || 0} student(s)`} onClose={() => setMv(null)}>
            {mv ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>They join the class for the chosen session's first term.</Text>
                <Select label="Session" value={mv.to_session_id} options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setMv({ ...mv, to_session_id: v })} />
                <F2 a={<Select label="Class" value={mv.to_class_id} blank="—" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setMv({ ...mv, to_class_id: v })} />}
                  b={<Select label="Arm" value={mv.to_arm_id} blank="—" options={(d.arms || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setMv({ ...mv, to_arm_id: v })} />} />
                <Button title="Move" busy={busy} onPress={async () => {
                  if (!mv.to_class_id || !mv.to_arm_id) return notify('error', 'Choose the class and arm.');
                  setBusy(true); const r = await act(d.reassign_url, { 'student_ids[]': [...(pick || [])].map(String), ...mv }); setBusy(false);
                  if (r.ok) { setMv(null); setPick(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
                }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!ft} title="Form teacher" onClose={() => setFt(null)}>
            {ft ? (
              <>
                <Field label="Name" value={ft.form_teacher} onChangeText={(v) => setFt({ ...ft, form_teacher: v })} />
                <Field label="Phone" value={ft.form_teacher_phone} onChangeText={(v) => setFt({ ...ft, form_teacher_phone: v })} keyboardType="phone-pad" />
                <Button title="Save" busy={busy} onPress={async () => {
                  setBusy(true); const r = await act(a.edit_teacher_url, ft); setBusy(false);
                  if (r.ok) { setFt(null); notify('success', r.message); p.refresh(); } else notify('error', r.error);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Copy one term's classes, students, subjects and fees into another. */
export function AcCopyScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/copy-term-setup');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [from, setFrom] = useState<any>('');
  const [to, setTo] = useState<any>('');
  const [opt, setOpt] = useState({ students: true, subjects: true, fees: true });
  const [prev, setPrev] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<any[] | null>(null);
  useEffect(() => { if (d && !to) { setFrom(d.default_from || ''); setTo(route.params?.url?.match(/to_term_id=(\d+)/)?.[1] || d.default_to || ''); } }, [d]); // eslint-disable-line
  useEffect(() => {
    setPrev(null);
    if (!d || !from || !to || String(from) === String(to)) return;
    api.site(withQuery(d.preview_url, { from_term_id: from, to_term_id: to })).then(setPrev).catch(() => setPrev(null));
  }, [from, to, d]);
  const T = (id: any) => (d?.terms || []).find((t: any) => String(t.id) === String(id));
  const run = async () => {
    if (!from || !to) return notify('error', 'Choose both terms.');
    if (String(from) === String(to)) return notify('error', 'Choose two different terms.');
    const parts = ['classes and arms', opt.students && 'students', d.can.subjects && opt.subjects && 'subjects', d.can.fees && opt.fees && 'fees'].filter(Boolean).join(', ');
    if (!(await confirm(`Copy into ${T(to)?.full_name}?`, `${parts} from ${T(from)?.full_name}. Nothing already there is changed or removed.`, 'Copy'))) return;
    setBusy(true);
    const out: any[] = [];
    const r = await act(d.submit_url, { from_term_id: from, to_term_id: to, copy_enrollments: opt.students });
    out.push({ k: 'Classes', ok: r.ok, msg: r.ok ? r.message : r.error });
    if (r.ok && d.can.subjects && opt.subjects && d.urls.subjects) { const x = await act(d.urls.subjects, { from_term_id: from, to_term_id: to }); out.push({ k: 'Subjects', ok: x.ok, msg: x.ok ? x.message : x.error }); }
    if (r.ok && d.can.fees && opt.fees && d.urls.fees) { const x = await act(d.urls.fees, { from_term_id: from, to_term_id: to }); out.push({ k: 'Fees', ok: x.ok, msg: x.ok ? x.message : x.error }); }
    setBusy(false); setRes(out); p.refresh();
  };
  const opts = (d?.terms || []).map((t: any) => ({ value: t.id, label: t.full_name, sub: `${t.classes} classes · ${t.students} students` }));
  return (
    <PageView p={p} footer={() => <SaveBar text="Copy a term" sub="Adds only what's missing"><Button title="Copy" icon="copy" busy={busy} onPress={run} style={{ minHeight: 46 }} /></SaveBar>}>{() => (
      <>
        <Head title="Copy a term" sub="Start a new term with last term's classes and students" />
        {banner}
        <View style={s.card}>
          <Select label="Copy from" value={from} blank="—" options={opts} onChange={setFrom} />
          <Select label="Into" value={to} blank="—" options={opts} onChange={setTo} />
          <Check label="Classes and arms" sub="Always copied, with form teachers" value onChange={() => {}} />
          <Check label="Students" sub="Each student back in their class" value={opt.students} onChange={(v) => setOpt({ ...opt, students: v })} />
          {d.can?.subjects ? <Check label="Class subjects and teachers" value={opt.subjects} onChange={(v) => setOpt({ ...opt, subjects: v })} /> : null}
          {d.can?.fees ? <Check label="Fee structure" value={opt.fees} onChange={(v) => setOpt({ ...opt, fees: v })} /> : null}
        </View>
        {res ? (
          <Panel icon="checkmark-done-outline" title="Done">
            {res.map((x) => <Banner key={x.k} tone={x.ok ? 'success' : 'error'} text={`${x.k}: ${x.msg}`} />)}
          </Panel>
        ) : null}
        {prev?.rows?.length ? (
          <Panel icon="eye-outline" title="What will be copied" sub={`${prev.totals.classes_new} new classes · ${prev.totals.students_new} students placed · ${prev.totals.students_skip} already placed`}>
            <Table head={['Class', 'New?', 'Students', 'Placed', 'Skipped']} first={120} col={64}
              rows={prev.rows.map((r: any) => ({ cells: [r.name, r.exists ? 'exists' : 'new', String(r.students), String(r.new), String(r.skip)] }))} />
          </Panel>
        ) : from && to && String(from) !== String(to) ? <Text style={{ color: C.muted, marginTop: 10 }}>Nothing to copy from that term.</Text> : null}
      </>
    )}</PageView>
  );
}
