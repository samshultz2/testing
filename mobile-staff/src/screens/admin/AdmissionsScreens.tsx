import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { afterTouch } from '../../touch';
import { confirm } from '../../confirm';
import { act, canWrite, download, useSite, withQuery } from '../../site';
import { api } from '../../api';
import { ActionMenu, Banner, Blank, Head, PageView, SaveBar, Search, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, s, Text, Tint, TINT } from '../../ui';
import { HBars, Panel, StackBar } from '../results/charts';
import { Block, Chip, ChoiceChips, DateParts, InfoLine } from '../students/common';
import { tbg, tfg, tbd } from '../../theme';

/* Admissions: the applicant pipeline from first enquiry to admission —
 * overview, applicants with filters, each application (move it along, admit
 * into a class arm, link to an existing student), and the application form. */

const B = '/admissions';
export const ADM_TINT: Record<string, Tint> = {
  Inquiry: 'slate', Applied: 'sky', Screening: 'cyan', Offered: 'amber', Accepted: 'orange', Admitted: 'green', Rejected: 'rose', Waitlisted: 'violet',
};
const STAGE_COL: Record<string, string> = { Inquiry: '#94a3b8', Applied: '#0ea5e9', Screening: '#06b6d4', Offered: '#f59e0b', Accepted: '#f97316', Admitted: '#22c55e', Rejected: '#f43f5e', Waitlisted: '#8b5cf6' };

export function StatusPill({ status }: { status: string }) {
  const [bg, fg] = TINT[ADM_TINT[status] || 'slate'];
  return (
    <View style={{ backgroundColor: tbg(bg), borderRadius: 99, paddingHorizontal: 10, paddingVertical: 4 }}>
      <Text style={{ color: tfg(fg), fontWeight: '700', fontSize: 12 }}>{status}</Text>
    </View>
  );
}

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

const formMenu = (navigation: any) => [
  { heading: 'Blank application form' },
  { icon: 'document-outline' as const, label: 'Blank form (colour PDF)', onPress: () => download(`${B}/applicants/blank-form.pdf?download=1`, 'Application form') },
  { icon: 'print-outline' as const, label: 'Blank form (black & white)', onPress: () => download(`${B}/applicants/blank-form.pdf?bw=1&download=1`, 'Application form') },
];

/** Overview: the pipeline, what needs doing, and where applicants come from. */
export function AdmDashboardScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const open = (url: string) => navigation.navigate('AdmApplicants', { url });
  return (
    <PageView p={p}>{() => {
      const st = d.stats || {};
      const todo = [
        d.action?.stale ? { icon: 'time-outline', text: `${d.action.stale} waiting two weeks or more`, sub: 'Still at Inquiry, Applied or Screening', url: d.action.stale_url, tint: 'amber' } : null,
        d.action?.offered ? { icon: 'mail-open-outline', text: `${d.action.offered} offered, waiting for the family`, sub: 'Follow up on the offer', url: d.action.offered_url, tint: 'sky' } : null,
        d.action?.accepted ? { icon: 'checkmark-circle-outline', text: `${d.action.accepted} accepted — ready to admit`, sub: 'Admit them to create their student record', url: d.action.accepted_url, tint: 'green' } : null,
        d.action?.linkable ? { icon: 'link-outline', text: `${d.action.linkable} look like existing students`, sub: 'Link the application to their record', url: d.action.linkable_url, tint: 'violet' } : null,
      ].filter(Boolean) as any[];
      return (
        <>
          <Head title="Admissions" sub="Applicants from enquiry to admission"
            right={<ActionMenu items={[
              canWrite(d) && { icon: 'person-add-outline', label: 'New applicant', onPress: () => navigation.navigate('AdmForm', { url: d.urls.add }) },
              { icon: 'people-outline', label: 'All applicants', onPress: () => open(d.urls.applicants) },
              { icon: 'download-outline', label: 'Export applicants (CSV)', onPress: () => download(d.urls.export, 'Applicants') },
              ...formMenu(navigation),
            ]} />} />
          <Select label="Session" value={d.session_id} blank="All sessions" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} />
          <Tiles items={[{ label: 'Applicants', value: st.total ?? 0, sub: d.new_week ? `${d.new_week} new this week` : undefined },
            { label: 'In progress', value: st.pending ?? 0 }, { label: 'Admitted', value: st.admitted ?? 0, sub: `${st.conversion ?? 0}% of applicants`, tone: st.admitted ? 'good' : '' },
            { label: 'Rejected', value: st.rejected ?? 0, tone: st.rejected ? 'bad' : '' }]} />
          {!st.total ? (
            <Blank icon="person-add-outline" title="No applicants yet" text="Add an applicant, or hand parents the blank application form.">
              {canWrite(d) ? <Button title="New applicant" icon="add" onPress={() => navigation.navigate('AdmForm', { url: d.urls.add })} /> : null}
            </Blank>
          ) : (
            <>
              {todo.length ? (
                <Panel icon="flag-outline" title="Needs attention">
                  {todo.map((t) => (
                    <Pressable key={t.text} onPress={() => open(t.url)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                      <View style={{ width: 34, height: 34, borderRadius: 10, backgroundColor: tbg(TINT[t.tint as Tint][0]), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                        <Icon name={t.icon} size={18} color={tfg(TINT[t.tint as Tint][1])} />
                      </View>
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.ink, fontWeight: '700' }}>{t.text}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{t.sub}</Text>
                      </View>
                      <Icon name="chevron-forward" size={18} color={C.faint} />
                    </Pressable>
                  ))}
                </Panel>
              ) : null}
              <Panel icon="funnel-outline" title="Pipeline" sub="Applicants at each stage · tap to see them">
                <HBars rows={st.funnel || []} max="auto" label={(r: any) => r.stage} value={(r: any) => r.count}
                  onRow={(r: any) => open(withQuery(d.urls.applicants, { status: r.stage, session_id: d.session_id }))} />
                {(st.by_status?.Rejected || st.by_status?.Waitlisted) ? (
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6 }}>
                    {['Waitlisted', 'Rejected'].filter((k) => st.by_status?.[k]).map((k) => (
                      <Chip key={k} text={`${k} ${st.by_status[k]}`} tint={ADM_TINT[k]} onPress={() => open(withQuery(d.urls.applicants, { status: k, session_id: d.session_id }))} />
                    ))}
                  </View>
                ) : null}
              </Panel>
              {d.classes_full?.length ? (
                <Panel icon="school-outline" title="By class applied for">
                  {d.classes_full.map((c: any) => (
                    <View key={c.name} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{c.name}</Text>
                      <Text style={{ color: C.muted, fontSize: 13, marginRight: 12 }}>{c.admitted} admitted{c.avg_score != null ? ` · avg score ${c.avg_score}` : ''}</Text>
                      <Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink }}>{c.count}</Text>
                    </View>
                  ))}
                </Panel>
              ) : null}
              <Panel icon="megaphone-outline" title="How they heard about us">
                <HBars rows={d.sources || []} max="auto" label={(r: any) => r.name} value={(r: any) => r.count} />
              </Panel>
              <Panel icon="people-outline" title="Boys and girls">
                <StackBar parts={[{ label: 'Boys', value: d.gender?.male || 0, color: tfg('#3b82f6') }, { label: 'Girls', value: d.gender?.female || 0, color: tfg('#ec4899') }]} />
              </Panel>
              <Panel icon="time-outline" title="Latest applications" right={<Pressable onPress={() => open(d.urls.applicants)}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
                {(d.recent || []).map((a: any) => (
                  <Pressable key={a.id} onPress={() => navigation.navigate('AdmApplicant', { url: a.detail_url, name: a.full_name })}
                    style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                    <Avatar name={a.full_name} size={36} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{a.full_name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{a.intended_class} · {a.applied}</Text>
                    </View>
                    <StatusPill status={a.status} />
                  </Pressable>
                ))}
              </Panel>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Every application, filtered by stage, session and class. */
export function AdmApplicantsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/applicants');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const [q, setQ] = useState('');
  const rows = useMemo(() => (d?.rows || []).filter((a: any) => !q.trim() ||
    `${a.full_name} ${a.application_no} ${a.parent_phone || ''} ${a.parent_name || ''}`.toLowerCase().includes(q.trim().toLowerCase())), [d, q]);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={d.possible ? 'Possibly already students' : d.status ? `${d.status} applicants` : 'Applicants'} sub={`${rows.length} shown`}
          right={<ActionMenu items={[
            canWrite(d) && { icon: 'person-add-outline', label: 'New applicant', onPress: () => navigation.navigate('AdmForm', { url: d.urls.add }) },
            { icon: 'download-outline', label: 'Export applicants (CSV)', onPress: () => download(d.urls.export, 'Applicants') },
            ...formMenu(navigation),
          ]} />} />
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
          {['', ...(d.statuses || [])].map((x: string) => {
            const on = (d.status || '') === x && !d.possible;
            return (
              <Pressable key={x || 'all'} onPress={() => p.go({ status: x, possible: '' })}
                style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
                <Text style={{ color: tfg(on ? '#fff' : C.slate), fontWeight: '700', fontSize: 13 }}>{x || 'All'}</Text>
              </Pressable>
            );
          })}
          <Pressable onPress={() => p.go({ possible: d.possible ? '' : '1', status: '' })}
            style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(d.possible ? '#7c3aed' : '#fff'), borderWidth: 1, borderColor: tbd(d.possible ? '#7c3aed' : C.line) }}>
            <Text style={{ color: tfg(d.possible ? '#fff' : C.slate), fontWeight: '700', fontSize: 13 }}>Already students?</Text>
          </Pressable>
        </ScrollView>
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Select style={{ flex: 1 }} label="Session" value={d.session_id} blank="All" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} />
          <Select style={{ flex: 1 }} label="Class applied for" value={d.class_id} blank="All" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ class_id: v })} />
        </View>
        <Search value={q} onChange={setQ} placeholder="Name, application no. or parent's phone" />
        {!rows.length ? <Blank icon="search-outline" title="No applicants here" text={q ? 'Nothing matches your search.' : 'Try another stage or session.'} /> : (
          <View style={[s.card, { paddingVertical: 4 }]}>
            {rows.map((a: any, i: number) => (
              <Pressable key={a.id} onPress={() => navigation.navigate('AdmApplicant', { url: a.detail_url, name: a.full_name })}
                style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <Avatar name={a.full_name} size={40} />
                <View style={{ flex: 1, marginLeft: 10 }}>
                  <Text style={{ color: C.ink, fontWeight: '700', fontSize: 15 }}>{a.full_name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{a.application_no} · {a.intended_class}{a.applied ? ` · ${a.applied}` : ''}</Text>
                  {a.match ? <Text style={{ color: tfg('#7c3aed'), fontSize: 12.5, marginTop: 2 }}>Looks like {a.match.name} ({a.match.student_id})</Text>
                    : a.waiting != null && a.waiting >= 14 && ['Inquiry', 'Applied', 'Screening'].includes(a.status) ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5, marginTop: 2 }}>Waiting {a.waiting} days</Text> : null}
                </View>
                <View style={{ alignItems: 'flex-end', gap: 4 }}>
                  <StatusPill status={a.status} />
                  {a.entrance_score !== '—' ? <Text style={{ color: C.muted, fontSize: 12 }}>Score {a.entrance_score}</Text> : null}
                  {a.linked ? <Text style={{ color: tfg('#15803d'), fontSize: 12 }}>Linked</Text> : null}
                </View>
              </Pressable>
            ))}
          </View>
        )}
      </>
    )}</PageView>
  );
}

/** One application: where it is, move it on, admit, link, and its details. */
export function AdmApplicantScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState('');
  const [statusSheet, setStatusSheet] = useState(false);
  const [newStatus, setNewStatus] = useState('');
  const [score, setScore] = useState('');
  const [arm, setArm] = useState<any>('');
  const [linkOpen, setLinkOpen] = useState(false);
  const [sq, setSq] = useState('');
  const [found, setFound] = useState<any[]>([]);
  useEffect(() => {
    if (!linkOpen || sq.trim().length < 2 || !d?.urls?.student_search) { setFound([]); return; }
    const t = setTimeout(() => afterTouch(async () => { try { setFound(await api.site<any[]>(withQuery(d.urls.student_search, { q: sq.trim() })) as any); } catch { setFound([]); } }), 300);
    return () => clearTimeout(t);
  }, [sq, linkOpen]); // eslint-disable-line
  const run = async (key: string, url: string, fields: any = {}, after?: (r: any) => void) => {
    setBusy(key);
    const r = await act(url, fields);
    setBusy('');
    if (!r.ok) { notify('error', r.error); return; }
    if (after) after(r); else { notify('success', r.message); p.refresh(); }
  };
  const setStatus = (st: string, extra: any = {}) => run('status', d.urls.status, { status: st, ...extra }, (r) => { notify('success', r.message); setStatusSheet(false); p.refresh(); });
  const link = (st: any) => run('link', d.urls.link, { student_id: st.id }, (r) => { notify('success', r.message); setLinkOpen(false); p.refresh(); });
  return (
    <PageView p={p}>{() => {
      const a = d.applicant;
      const w = canWrite(d);
      const stages: string[] = d.stages || [];
      const idx = stages.indexOf(a.status);
      const next = idx >= 0 && idx < stages.length - 2 ? stages[idx + 1] : null;   // never straight to "Admitted"
      const done = !!a.admitted_student_id;
      return (
        <>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 14 }}>
            <Avatar name={a.full_name} size={56} />
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={{ fontFamily: F.head, fontSize: 21, color: C.ink }}>{a.full_name}</Text>
              <Text style={{ color: C.muted }}>{a.application_no}{a.intended_class ? ` · ${a.intended_class}` : ''}{a.session ? ` · ${a.session}` : ''}</Text>
            </View>
            <ActionMenu items={[
              w && { icon: 'create-outline', label: 'Edit application', onPress: () => navigation.navigate('AdmForm', { url: d.urls.edit }) },
              { icon: 'document-outline', label: 'Applicant record (PDF)', onPress: () => download(withQuery(d.urls.docx.replace('format=docx', 'format=pdf'), { download: 1 }), a.full_name) },
              { icon: 'print-outline', label: 'Record, black & white (PDF)', onPress: () => download(withQuery(d.urls.docx.replace('format=docx', 'format=pdf'), { bw: 1, download: 1 }), a.full_name) },
              { icon: 'document-text-outline', label: 'Applicant record (Word)', onPress: () => download(d.urls.docx, a.full_name) },
              done && { icon: 'person-outline', label: 'Open student record', onPress: () => navigation.navigate('Student', { url: `/students/${a.admitted_student_id}` }) },
              w && { icon: 'trash-outline', label: 'Delete application', danger: true, onPress: async () => {
                if (!(await confirm('Delete this application?', `${a.full_name}'s application will be removed for good.`, 'Delete'))) return;
                run('del', d.urls.delete, {}, () => navigation.goBack());
              } },
            ]} />
          </View>
          {banner}
          <View style={[s.card, { marginBottom: 12 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
              <Text style={{ flex: 1, fontFamily: F.head, fontSize: 16, color: C.ink }}>Stage</Text>
              <StatusPill status={a.status} />
            </View>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              {stages.map((st, i) => {
                const reached = idx >= 0 && i <= idx;
                return (
                  <React.Fragment key={st}>
                    {i ? <View style={{ flex: 1, height: 3, backgroundColor: tbg(reached ? STAGE_COL[a.status] || C.brand : '#e2e8f0') }} /> : null}
                    <View style={{ width: i === idx ? 20 : 14, height: i === idx ? 20 : 14, borderRadius: 10, backgroundColor: tbg(reached ? STAGE_COL[a.status] || C.brand : '#e2e8f0'), borderWidth: i === idx ? 4 : 0, borderColor: tbd(TINT[ADM_TINT[a.status] || 'slate'][0]) }} />
                  </React.Fragment>
                );
              })}
            </View>
            <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginTop: 4 }}>
              <Text style={{ color: C.faint, fontSize: 11 }}>{stages[0]}</Text>
              <Text style={{ color: C.faint, fontSize: 11 }}>{stages[stages.length - 1]}</Text>
            </View>
            <Text style={{ color: C.muted, fontSize: 13, marginTop: 8 }}>
              Applied {a.applied || '—'}{a.decision ? ` · decided ${a.decision}` : ''}{a.entrance_score != null ? ` · entrance score ${a.entrance_score}` : ''}
            </Text>
            {w && !done ? (
              <View style={{ flexDirection: 'row', gap: 8, marginTop: 12 }}>
                {next ? <Button title={`Move to ${next}`} icon="arrow-forward" busy={busy === 'status'} onPress={() => setStatus(next)} style={{ flex: 1 }} /> : null}
                <Button title="Change stage" kind="soft" onPress={() => { setNewStatus(a.status); setScore(a.entrance_score != null ? String(a.entrance_score) : ''); setStatusSheet(true); }} style={{ flex: next ? 0.8 : 1 }} />
              </View>
            ) : null}
          </View>
          {w && !done && a.status !== 'Rejected' ? (
            <Block icon="school-outline" title="Admit">
              <Text style={{ color: C.muted, marginBottom: 8 }}>Creates {a.full_name.split(' ')[0]}'s student record from this application{d.assignments?.length ? ' and places them in a class.' : '.'}</Text>
              {d.assignments?.length ? (
                <Select label="Class to place them in" value={arm} blank="Don't place yet" options={d.assignments.map((x: any) => ({ value: x.id, label: x.label }))} onChange={setArm} />
              ) : <Text style={{ color: C.faint, fontSize: 13, marginBottom: 8 }}>No class arms are open for {a.intended_class || 'the class applied for'} yet — you can place them later.</Text>}
              <Button title="Admit as a student" icon="checkmark-circle" busy={busy === 'admit'} onPress={async () => {
                if (!(await confirm('Admit this applicant?', `A student record will be created for ${a.full_name}.`, 'Admit'))) return;
                run('admit', d.urls.convert, { assignment_id: arm }, (r) => {
                  const m = /\/students\/(\d+)/.exec(r.redirect || '');
                  if (m) navigation.replace('Student', { url: `/students/${m[1]}` }); else { notify('success', r.message); p.refresh(); }
                });
              }} />
            </Block>
          ) : null}
          {done ? (
            <Block icon="checkmark-done-outline" title="Admitted">
              <Text style={{ color: C.muted, marginBottom: 10 }}>This application is linked to a student record.</Text>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Button title="Student record" icon="person" onPress={() => navigation.navigate('Student', { url: `/students/${a.admitted_student_id}` })} style={{ flex: 1 }} />
                {w ? <Button title="Copy missing details" kind="soft" busy={busy === 'copy'} onPress={() => run('copy', d.urls.copy)} style={{ flex: 1 }} /> : null}
              </View>
            </Block>
          ) : null}
          {!done && (d.matches?.length || w) ? (
            <Block icon="link-outline" title="Already a student?" action={w ? 'Find student' : undefined} onAction={() => { setSq(''); setLinkOpen(true); }}>
              {d.matches?.length ? d.matches.map((m: any) => (
                <View key={m.id} style={{ paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{m.name} <Text style={{ color: C.muted, fontWeight: '400' }}>{m.student_id}</Text></Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{[m.class, m.dob].filter(Boolean).join(' · ')}</Text>
                      <Text style={{ color: tfg(m.strong ? '#7c3aed' : C.muted), fontSize: 12.5, marginTop: 2 }}>{(m.reasons || []).join(' · ')}</Text>
                    </View>
                    {w ? <Button title="Link" kind="soft" busy={busy === 'link'} onPress={() => link(m)} style={{ minHeight: 36 }} /> : null}
                  </View>
                </View>
              )) : <Text style={{ color: C.muted }}>No existing student looks like this applicant. If they were admitted by hand, find their record and link it.</Text>}
            </Block>
          ) : null}
          <Block icon="person-outline" title="Applicant">
            {(d.info || []).map(([l, v]: any) => <InfoLine key={l} label={l} value={v === '—' ? '' : v} />)}
            {a.age != null ? <InfoLine label="Age" value={`${a.age} years`} /> : null}
          </Block>
          <Block icon="people-outline" title="Parent or guardian">
            {(d.parent || []).map(([l, v]: any) => <InfoLine key={l} label={l} value={v === '—' ? '' : v} />)}
          </Block>
          {d.emergency ? (
            <Block icon="medkit-outline" title="Emergency contact">
              {d.emergency.map(([l, v]: any) => <InfoLine key={l} label={l} value={v === '—' ? '' : v} />)}
            </Block>
          ) : null}
          {d.notes ? <Block icon="document-text-outline" title="Notes"><Text style={{ color: C.ink, lineHeight: 21 }}>{d.notes}</Text></Block> : null}
          <Sheet open={statusSheet} title="Change stage" onClose={() => setStatusSheet(false)}>
            <ChoiceChips items={[...stages.filter((x) => x !== 'Admitted'), ...(d.outcomes || [])].map((x: string) => ({ value: x, label: x }))} value={newStatus} onChange={(v) => v && setNewStatus(v)} />
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>To admit, use “Admit as a student” — it creates the student record.</Text>
            <Field label="Entrance score (optional)" value={score} onChangeText={(v) => setScore(v.replace(/[^\d.]/g, ''))} keyboardType="decimal-pad" />
            <Button title={`Set to ${newStatus}`} busy={busy === 'status'} onPress={() => setStatus(newStatus, score !== '' ? { entrance_score: score } : {})} />
          </Sheet>
          <Sheet open={linkOpen} title="Link to a student" onClose={() => setLinkOpen(false)}>
            <Search value={sq} onChange={setSq} placeholder="Student's name or ID" />
            {sq.trim().length < 2 ? <Text style={{ color: C.muted }}>Type at least two letters.</Text>
              : !found.length ? <Text style={{ color: C.muted }}>No student found.</Text>
                : found.map((st: any) => (
                  <Pressable key={st.id} onPress={async () => { if (await confirm('Link this student?', `Link the application to ${st.name} (${st.student_id}) and copy over anything their record is missing.`, 'Link')) link(st); }}
                    style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                    <Avatar name={st.name} size={34} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{st.name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{st.student_id}{st.gender ? ` · ${st.gender}` : ''}</Text>
                    </View>
                    <Icon name="link" size={18} color={C.brand} />
                  </Pressable>
                ))}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

const EMPTY = { first_name: '', surname: '', middle_name: '', gender: '', date_of_birth: '', session_id: '', intended_class_id: '', previous_school: '', source: '',
  entrance_score: '', parent_name: '', relationship: '', parent_phone: '', parent_email: '', address: '', emergency_name: '', emergency_phone: '',
  emergency_relationship: '', emergency_address: '', country: '', state_of_origin: '', lga: '', father_occupation: '', languages_spoken: '', blood_group: '', genotype: '', notes: '' };

/** Two form fields side by side (kept outside the screens so typing keeps focus). */
export function F2({ a, b }: { a: React.ReactNode; b: React.ReactNode }) {
  return <View style={{ flexDirection: 'row', gap: 8 }}><View style={{ flex: 1 }}>{a}</View><View style={{ flex: 1 }}>{b}</View></View>;
}

/** New application, or edit one. */
export function AdmFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/applicants/add');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d || f) return;
    setF(d.applicant ? { ...EMPTY, ...d.applicant } : { ...EMPTY, session_id: d.active_session_id || '', status: 'Applied' });
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const edit = !!d?.applicant;
  const save = async () => {
    if (!f.first_name.trim() || !f.surname.trim()) return notify('error', 'First name and surname are required.');
    setBusy(true);
    const { photo_url, detail_url, id, ...fields } = f;
    const r = await act(d.submit_url, fields);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    if (!edit && r.redirect) navigation.replace('AdmApplicant', { url: r.redirect, name: `${f.surname} ${f.first_name}` }); else navigation.goBack();
  };
  return (
    <PageView p={p} footer={() => f ? (
      <SaveBar text={edit ? 'Edit application' : 'New application'} sub={edit ? f.first_name + ' ' + f.surname : 'Saved as a new applicant'}>
        <Button title={edit ? 'Save' : 'Create'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => f ? (
      <>
        <Head title={edit ? 'Edit application' : 'New applicant'} sub="Only the names are required" />
        {banner}
        <Text style={s.section}>APPLICANT</Text>
        <View style={s.card}>
          <F2 a={<Field label="First name" value={f.first_name} onChangeText={(v) => set('first_name', v)} />} b={<Field label="Surname" value={f.surname} onChangeText={(v) => set('surname', v)} />} />
          <Field label="Middle name" value={f.middle_name} onChangeText={(v) => set('middle_name', v)} />
          <Text style={s.label}>Gender</Text>
          <ChoiceChips items={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} value={f.gender} onChange={(v) => set('gender', v)} />
          <DateParts label="Date of birth" value={f.date_of_birth} onChange={(v) => set('date_of_birth', v)} fromYear={new Date().getFullYear() - 25} />
          <Field label="Previous school" value={f.previous_school} onChangeText={(v) => set('previous_school', v)} />
        </View>
        <Text style={s.section}>APPLICATION</Text>
        <View style={s.card}>
          <F2 a={<Select label="Session" value={f.session_id} blank="—" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('session_id', v)} />}
            b={<Select label="Class applying for" value={f.intended_class_id} blank="—" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('intended_class_id', v)} />} />
          <F2 a={<Select label="How they heard of us" value={f.source} blank="—" options={(d.sources || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('source', v)} />}
            b={<Field label="Entrance score" value={String(f.entrance_score ?? '')} onChangeText={(v) => set('entrance_score', v.replace(/[^\d.]/g, ''))} keyboardType="decimal-pad" />} />
          {!edit ? <Select label="Stage" value={f.status} options={(d.statuses || []).filter((x: string) => x !== 'Admitted').map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('status', v)} /> : null}
        </View>
        <Text style={s.section}>PARENT OR GUARDIAN</Text>
        <View style={s.card}>
          <F2 a={<Field label="Name" value={f.parent_name} onChangeText={(v) => set('parent_name', v)} />} b={<Field label="Relationship" value={f.relationship} onChangeText={(v) => set('relationship', v)} placeholder="e.g. Mother" />} />
          <F2 a={<Field label="Phone" value={f.parent_phone} onChangeText={(v) => set('parent_phone', v)} keyboardType="phone-pad" />} b={<Field label="Email" value={f.parent_email} onChangeText={(v) => set('parent_email', v)} keyboardType="email-address" autoCapitalize="none" />} />
          <Field label="Home address" value={f.address} onChangeText={(v) => set('address', v)} multiline />
        </View>
        <Text style={s.section}>EMERGENCY CONTACT</Text>
        <View style={s.card}>
          <F2 a={<Field label="Name" value={f.emergency_name} onChangeText={(v) => set('emergency_name', v)} />} b={<Field label="Relationship" value={f.emergency_relationship} onChangeText={(v) => set('emergency_relationship', v)} />} />
          <Field label="Phone" value={f.emergency_phone} onChangeText={(v) => set('emergency_phone', v)} keyboardType="phone-pad" />
          <Field label="Address" value={f.emergency_address} onChangeText={(v) => set('emergency_address', v)} multiline />
        </View>
        <Text style={s.section}>ORIGIN AND HEALTH</Text>
        <View style={s.card}>
          <F2 a={<Field label="Country" value={f.country} onChangeText={(v) => set('country', v)} />} b={<Field label="State of origin" value={f.state_of_origin} onChangeText={(v) => set('state_of_origin', v)} />} />
          <F2 a={<Field label="L.G.A." value={f.lga} onChangeText={(v) => set('lga', v)} />} b={<Field label="Father's occupation" value={f.father_occupation} onChangeText={(v) => set('father_occupation', v)} />} />
          <Field label="Languages spoken at home" value={f.languages_spoken} onChangeText={(v) => set('languages_spoken', v)} />
          <Text style={s.label}>Blood group</Text>
          <ChoiceChips items={['O+', 'O-', 'A+', 'A-', 'B+', 'B-', 'AB+', 'AB-'].map((x) => ({ value: x, label: x }))} value={f.blood_group} onChange={(v) => set('blood_group', v)} />
          <Text style={s.label}>Genotype</Text>
          <ChoiceChips items={['AA', 'AS', 'AC', 'SS', 'SC'].map((x) => ({ value: x, label: x }))} value={f.genotype} onChange={(v) => set('genotype', v)} />
        </View>
        <Text style={s.section}>NOTES</Text>
        <View style={s.card}>
          <Field label="Notes" value={f.notes} onChangeText={(v) => set('notes', v)} multiline placeholder="Interview notes, siblings in school…" />
        </View>
      </>
    ) : null}</PageView>
  );
}
