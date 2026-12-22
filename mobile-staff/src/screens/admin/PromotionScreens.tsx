import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { confirm } from '../../confirm';
import { act, canWrite, download, useSite, withQuery } from '../../site';
import { ActionMenu, Blank, Check, Head, PageView, SaveBar, Search, Select, Sheet, Tiles, useNotice, KeyHero, LIST_CARD, ProfileHero } from '../../kit';
import { Button, C, F, Field, Icon, IconName, s, Text, Tint, TINT } from '../../ui';
import { HBars, Panel, StackBar, Table } from '../results/charts';
import { GradeChip } from '../exams/ExternalScreens';
import { Block, Chip, ChoiceChips, InfoLine, StudentPhoto } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Promotion, graduates and alumni: moving each class up at the end of the
 * session, the rules behind the recommendations, graduating SSS3, each
 * graduate's documents and record, and where alumni are now. */

const B = '/promotion';
const DECISION: Record<string, [string, Tint]> = {
  promoted: ['Promote', 'green'], repeated: ['Repeat', 'amber'], graduated: ['Graduate', 'violet'], skip: ['Skip', 'slate'],
};
const GRAD_TINT: Record<string, Tint> = {
  'Graduation Pending': 'amber', Graduated: 'green', 'Certificate Issued': 'sky', 'Alumni Active': 'indigo', Deceased: 'slate',
};

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

function Pill({ text, tint = 'slate' }: { text: string; tint?: Tint }) {
  const [bg, fg] = TINT[tint];
  return <View style={{ backgroundColor: tbg(bg), borderRadius: 99, paddingHorizontal: 10, paddingVertical: 4 }}><Text style={{ color: tfg(fg), fontWeight: '700', fontSize: 12 }}>{text}</Text></View>;
}

function Shortcut({ icon, title, sub, tint, onPress }: { icon: IconName; title: string; sub: string; tint: Tint; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 10, opacity: pressed ? 0.7 : 1 }]}>
      <View style={{ width: 42, height: 42, borderRadius: 12, backgroundColor: tbg(TINT[tint][0]), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
        <Icon name={icon} size={21} color={tfg(TINT[tint][1])} />
      </View>
      <View style={{ flex: 1 }}>
        <Text style={{ color: C.ink, fontWeight: '700', fontSize: 15 }}>{title}</Text>
        <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text>
      </View>
      <Icon name="chevron-forward" size={18} color={C.faint} />
    </Pressable>
  );
}

const PAST: Record<string, string> = { promoted: 'Promoted', repeated: 'Repeating', graduated: 'Graduated', skip: 'Skipped' };
const decisionTint = (st: string): Tint => (DECISION[st]?.[1] || (st === 'promote' ? 'green' : st === 'repeat' ? 'amber' : 'slate'));

/** Promotion home: counts, the steps, and the latest decisions. */
export function PromoHomeScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Promotion" sub={d.active_session ? `Active session ${d.active_session}` : 'No active session'} />
        <KeyHero kicker={d.active_session ? `Session ${d.active_session}` : 'No active session'} value={d.promotions_count} sub="promotion decisions recorded"
          chips={[[d.rules_count, d.rules_count === 1 ? 'rule' : 'rules'], [d.graduates_count, d.graduates_count === 1 ? 'graduate' : 'graduates']]} />
        <Shortcut icon="git-branch-outline" tint="indigo" title="Promote a class" sub="Third-term averages, a decision per student, then enrol them" onPress={() => navigation.navigate('PromoProcess', { url: d.urls.process })} />
        <Shortcut icon="options-outline" tint="sky" title="Promotion rules" sub="Pass mark, next class, stream and required subjects" onPress={() => navigation.navigate('PromoRules', { url: d.urls.rules })} />
        <Shortcut icon="time-outline" tint="amber" title="History" sub="Every decision made, by session" onPress={() => navigation.navigate('PromoHistory', { url: d.urls.history })} />
        <Shortcut icon="medal-outline" tint="violet" title="Graduate SSS3" sub="Mark the final-year class as graduates" onPress={() => navigation.navigate('GraduateSss3', { url: d.urls.preview })} />
        <Shortcut icon="people-outline" tint="green" title="Graduates" sub="Leavers, certificates, transcripts and alumni" onPress={() => navigation.navigate('Graduates', { url: d.urls.graduates })} />
        {d.recent?.length ? (
          <Panel icon="list-outline" title="Latest decisions">
            {d.recent.map((r: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{r.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.from_class} → {r.to_class}{r.stream ? ` (${r.stream})` : ''}</Text>
                </View>
                <Pill text={PAST[r.status] || r.status} tint={decisionTint(r.status)} />
              </View>
            ))}
          </Panel>
        ) : null}
      </>
    )}</PageView>
  );
}

/** The rules behind each recommendation. */
export function PromoRulesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/rules');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Promotion rules" sub={`Without a rule: ${d.threshold}% average moves a student to the next class`}
          right={canWrite(d) ? <Button title="Add" icon="add" onPress={() => navigation.navigate('PromoRuleForm', { url: d.add_url })} style={{ minHeight: 40 }} /> : null} />
        {banner}
        {!d.rules?.length ? <Blank icon="options-outline" title="No rules yet" text={`Every class uses the ${d.threshold}% pass mark and moves to the next class. Add a rule for streams (e.g. JSS3 → SSS1 Science) or required subjects.`} /> : (
          d.rules.map((r: any) => (
            <View key={r.id} style={[s.card, { marginBottom: 10 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink }}>{r.from_class} → {r.to_class}{r.stream_name ? ` · ${r.stream_name}` : ''}</Text>
                  <Text style={{ color: C.muted, marginTop: 2 }}>Average of {r.min_average}% or more · priority {r.priority}</Text>
                </View>
                {canWrite(d) ? (
                  <Pressable hitSlop={8} accessibilityLabel="Delete rule" onPress={async () => {
                    if (!(await confirm('Delete this rule?', `${r.from_class} → ${r.to_class}${r.stream_name ? ` (${r.stream_name})` : ''}`, 'Delete'))) return;
                    const x = await act(r.delete_url); if (x.ok) { notify('success', x.message); p.refresh(); } else notify('error', x.error);
                  }}><Icon name="trash-outline" size={20} color={C.bad} /></Pressable>
                ) : null}
              </View>
              {r.required?.length ? (
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8 }}>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginRight: 6, marginTop: 4 }}>Must pass:</Text>
                  {r.required.map((x: string) => <Chip key={x} text={x} tint="sky" />)}
                </View>
              ) : null}
            </View>
          ))
        )}
      </>
    )}</PageView>
  );
}

export function PromoRuleFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/rules/add');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>({ from_class_id: '', to_class_id: '', stream_name: '', min_average: '50', priority: '0', req: [] as string[] });
  const [busy, setBusy] = useState(false);
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const save = async () => {
    if (!f.from_class_id || !f.to_class_id) return notify('error', 'Choose both classes.');
    setBusy(true);
    const r = await act(d.submit_url, { from_class_id: f.from_class_id, to_class_id: f.to_class_id, stream_name: f.stream_name, min_average: f.min_average, priority: f.priority, 'required_subjects[]': f.req });
    setBusy(false);
    if (r.ok) navigation.goBack(); else notify('error', r.error);
  };
  const cls = (d?.classes || []).map((x: any) => ({ value: x.id, label: x.name }));
  return (
    <PageView p={p} footer={() => <SaveBar text="New rule" sub="Used for the recommendations"><Button title="Add rule" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar>}>{() => (
      <>
        <Head title="New promotion rule" sub="The highest-priority rule a student qualifies for wins" />
        {banner}
        <View style={s.card}>
          <F2 a={<Select label="From class" value={f.from_class_id} blank="—" options={cls} onChange={(v) => set('from_class_id', v)} />} b={<Select label="To class" value={f.to_class_id} blank="—" options={cls} onChange={(v) => set('to_class_id', v)} />} />
          <Field label="Stream or arm (optional)" value={f.stream_name} onChangeText={(v) => set('stream_name', v)} placeholder="e.g. Science" />
          <F2 a={<Field label="Minimum average (%)" value={f.min_average} onChangeText={(v) => set('min_average', v.replace(/[^\d.]/g, ''))} keyboardType="decimal-pad" />}
            b={<Field label="Priority" value={f.priority} onChangeText={(v) => set('priority', v.replace(/\D/g, ''))} keyboardType="number-pad" />} />
        </View>
        <Text style={s.section}>Must pass these subjects (optional)</Text>
        <View style={s.card}>
          <ChoiceChips multi items={(d.subjects || []).map((x: any) => ({ value: String(x.id), label: x.name }))} value={f.req} onChange={(v) => set('req', v)} />
        </View>
      </>
    )}</PageView>
  );
}

type Dec = { action: string; to_class_id: string; stream: string };

/** Promote one class: the averages, a decision per student, then save and enrol. */
export function PromoProcessScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/process');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [dec, setDec] = useState<Record<number, Dec>>({});
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState<number | null>(null);
  const recommended = (st: any): Dec => {
    const r = st.recommendation || {};
    const action = r.status === 'promote' ? 'promoted' : r.status === 'repeat' ? 'repeated' : r.status === 'graduated' ? 'graduated' : 'skip';
    const cls = d.classes || [];
    const i = cls.findIndex((c: any) => String(c.id) === String(d.class_id));
    const nextId = i >= 0 && cls[i + 1] ? cls[i + 1].id : d.class_id;
    return { action, to_class_id: String(r.to_class || nextId || ''), stream: r.stream || '' };
  };
  useEffect(() => {
    if (!d) return;
    const m: Record<number, Dec> = {};
    (d.students || []).forEach((st: any) => { m[st.id] = recommended(st); });
    setDec(m);
  }, [d]); // eslint-disable-line
  const counts = useMemo(() => {
    const c: Record<string, number> = { promoted: 0, repeated: 0, graduated: 0, skip: 0 };
    Object.values(dec).forEach((x) => { c[x.action] = (c[x.action] || 0) + 1; });
    return c;
  }, [dec]);
  const setAll = (fn: (st: any) => Dec) => { const m: Record<number, Dec> = {}; (d.students || []).forEach((st: any) => { m[st.id] = fn(st); }); setDec(m); };
  const save = async () => {
    const list = d.students || [];
    const acting = list.filter((st: any) => dec[st.id]?.action !== 'skip').length;
    if (!acting) return notify('error', 'Every student is set to Skip — nothing to save.');
    if ((counts.promoted || counts.repeated) && !d.to_session_id) return notify('error', 'Choose the session they move into first.');
    if (!(await confirm('Save these decisions?', `${counts.promoted} promoted, ${counts.repeated} repeating, ${counts.graduated} graduating. Promoted and repeating students are enrolled in their class for the new session's first term.`, 'Save'))) return;
    setBusy(true);
    const r = await act(d.execute_url, {
      from_session_id: d.from_session_id, to_session_id: d.to_session_id, class_id: d.class_id, arm_id: d.arm_id,
      'student_id[]': list.map((st: any) => String(st.id)), 'action[]': list.map((st: any) => dec[st.id]?.action || 'skip'),
      'to_class_id[]': list.map((st: any) => dec[st.id]?.to_class_id || ''), 'stream[]': list.map((st: any) => dec[st.id]?.stream || ''),
      'average[]': list.map((st: any) => (st.average == null ? '' : String(st.average))),
    });
    setBusy(false);
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
  };
  const sessions = (d?.sessions || []).map((x: any) => ({ value: x.id, label: x.name }));
  return (
    <PageView p={p} footer={() => d?.students?.length && canWrite(d) ? (
      <SaveBar text={`${counts.promoted} promote · ${counts.repeated} repeat · ${counts.graduated} graduate`} sub={`${counts.skip} skipped`}>
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const st = d.students || [];
      const selCls = st.length && open != null ? st.find((x: any) => x.id === open) : null;
      return (
        <>
          <Head title="Promote a class" sub={`Pass mark ${d.threshold}% · third-term averages`}
            right={<ActionMenu items={[
              { icon: 'options-outline', label: 'Promotion rules', onPress: () => navigation.navigate('PromoRules', { url: B + '/rules' }) },
              { icon: 'time-outline', label: 'History', onPress: () => navigation.navigate('PromoHistory', { url: B + '/history' }) },
            ]} />} />
          {banner}
          <View style={s.card}>
            <F2 a={<Select label="From session" value={d.from_session_id} blank="—" options={sessions} onChange={(v) => p.go({ from_session_id: v })} />}
              b={<Select label="Into session" value={d.to_session_id} blank="—" options={sessions} onChange={(v) => p.go({ to_session_id: v })} />} />
            <F2 a={<Select label="Class" value={d.class_id} blank="—" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ class_id: v, arm_id: '' })} />}
              b={<Select label="Arm" value={d.arm_id} blank="All arms" options={(d.arm_options || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ arm_id: v })} />} />
          </View>
          {!d.from_session_id || !d.class_id ? <Blank icon="git-branch-outline" title="Choose a session and class" text="You'll see each student's third-term average and a recommendation." />
            : !st.length ? <Blank icon="alert-circle-outline" title="No students found" text="This class has no students in the session's third term, or the third term isn't set up." /> : (
              <>
                <Tiles hero items={[{ label: 'Students', value: st.length }, { label: 'At or above pass mark', value: st.filter((x: any) => x.over_threshold).length, tone: 'good' },
                  { label: 'Below', value: st.filter((x: any) => x.average != null && !x.over_threshold).length, tone: 'bad' }]} />
                {canWrite(d) ? (
                  <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }} contentContainerStyle={{ gap: 6 }}>
                    <Chip text="Follow recommendations" icon="sparkles-outline" tint="indigo" onPress={() => setAll(recommended)} />
                    <Chip text="Promote everyone" tint="green" onPress={() => setAll((x) => ({ ...recommended(x), action: 'promoted' }))} />
                    <Chip text="Skip everyone" tint="slate" onPress={() => setAll((x) => ({ ...recommended(x), action: 'skip' }))} />
                  </ScrollView>
                ) : null}
                <View style={LIST_CARD}>
                  {st.map((x: any, i: number) => {
                    const v = dec[x.id] || recommended(x);
                    const toName = (d.classes || []).find((c: any) => String(c.id) === String(v.to_class_id))?.name;
                    return (
                      <View key={x.id} style={{ paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <View style={{ width: 52, paddingVertical: 6, borderRadius: 14, alignItems: 'center', backgroundColor: tbg(x.average == null ? '#f1f5f9' : x.over_threshold ? '#dcfce7' : '#ffe4e6') }}>
                            <Text style={{ fontFamily: F.head, fontSize: 18, color: tfg(x.average == null ? C.faint : x.over_threshold ? '#15803d' : C.bad) }}>{x.average == null ? '–' : Math.round(x.average * 10) / 10}</Text>
                            <Text style={{ color: C.faint, fontSize: 10.5 }}>avg</Text>
                          </View>
                          <View style={{ flex: 1, marginLeft: 8 }}>
                            <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 15 }}>{x.name}</Text>
                            <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_no} · {x.assignment}</Text>
                            <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.recommendation?.message}{x.existing_status ? ` · saved: ${DECISION[x.existing_status]?.[0] || x.existing_status}` : ''}</Text>
                          </View>
                        </View>
                        <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', marginTop: 8, marginLeft: 60 }}>
                          {Object.entries(DECISION).map(([k, [label, tint]]) => {
                            const on = v.action === k;
                            return (
                              <Pressable key={k} disabled={!canWrite(d)} onPress={() => setDec({ ...dec, [x.id]: { ...v, action: k } })}
                                style={{ paddingHorizontal: 10, paddingVertical: 5, borderRadius: 99, marginRight: 6, marginBottom: 4, backgroundColor: on ? tbg(TINT[tint][1]) : C.card, borderWidth: 1, borderColor: on ? tbd(TINT[tint][1]) : C.line }}>
                                <Text style={{ color: on ? '#fff' : C.slate, fontWeight: '700', fontSize: 12.5 }}>{label}</Text>
                              </Pressable>
                            );
                          })}
                          {v.action === 'promoted' ? (
                            <Pressable onPress={() => setOpen(x.id)} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 4 }}>
                              <Text style={{ color: C.brand, fontWeight: '700', fontSize: 12.5 }}>to {toName || 'next class'}{v.stream ? ` · ${v.stream}` : ''}</Text>
                              <Icon name="create-outline" size={14} color={C.brand} style={{ marginLeft: 3 }} />
                            </Pressable>
                          ) : null}
                        </View>
                      </View>
                    );
                  })}
                </View>
                <Sheet open={!!selCls} title={selCls ? `Promote ${selCls.name}` : ''} onClose={() => setOpen(null)}>
                  {selCls ? (() => {
                    const v = dec[selCls.id] || recommended(selCls);
                    const streams: string[] = d.class_streams?.[String(v.to_class_id)] || d.streams || [];
                    return (
                      <>
                        <Select label="Into class" value={v.to_class_id} options={(d.classes || []).map((c: any) => ({ value: String(c.id), label: c.name }))} onChange={(nv) => setDec({ ...dec, [selCls.id]: { ...v, to_class_id: String(nv), stream: '' } })} />
                        <Text style={s.label}>Stream or arm (optional)</Text>
                        <ChoiceChips items={streams.map((x) => ({ value: x, label: x }))} value={v.stream} onChange={(nv) => setDec({ ...dec, [selCls.id]: { ...v, stream: nv } })} />
                        <Button title="Done" onPress={() => setOpen(null)} />
                      </>
                    );
                  })() : null}
                </Sheet>
              </>
            )}
        </>
      );
    }}</PageView>
  );
}

/** Every decision recorded for a session. */
export function PromoHistoryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/history');
  const d = p.data;
  const [show, setShow] = useState('');
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      const recs = d.records || [];
      const by: Record<string, number> = {};
      recs.forEach((r: any) => { by[r.status] = (by[r.status] || 0) + 1; });
      const rows = recs.filter((r: any) => (!show || r.status === show) && (!q.trim() || `${r.name} ${r.student_no}`.toLowerCase().includes(q.trim().toLowerCase())));
      return (
        <>
          <Head title="Promotion history" sub={`${recs.length} decisions`} />
          <Select label="Session promoted from" value={d.session_id} blank="—" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} />
          {recs.length ? (
            <>
              <StackBar parts={Object.entries(DECISION).filter(([k]) => by[k]).map(([k, [, tint]]) => ({ label: PAST[k], value: by[k], color: tfg(TINT[tint][1]) }))} />
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 10 }}>
                <Chip text={`All ${recs.length}`} tint={show ? 'slate' : 'indigo'} onPress={() => setShow('')} />
                {Object.keys(by).map((k) => <Chip key={k} text={`${PAST[k] || k} ${by[k]}`} tint={show === k ? 'indigo' : 'slate'} onPress={() => setShow(k)} />)}
              </View>
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <View style={LIST_CARD}>
                {rows.map((r: any, i: number) => (
                  <Pressable key={i} onPress={() => navigation.navigate('Student', { url: r.student_url.replace(/^.*?(\/students\/\d+).*$/, '$1') })}
                    style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{r.name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.from_class} → {r.to_class}{r.stream ? ` (${r.stream})` : ''}{r.to_session ? ` · ${r.to_session}` : ''}</Text>
                      <Text style={{ color: C.faint, fontSize: 12 }}>{r.average != null ? `avg ${Math.round(r.average * 10) / 10} · ` : ''}{r.date}{r.by ? ` · ${r.by}` : ''}</Text>
                    </View>
                    <Pill text={PAST[r.status] || r.status} tint={decisionTint(r.status)} />
                  </Pressable>
                ))}
              </View>
            </>
          ) : <Blank icon="time-outline" title="No decisions for this session" text="Promote a class to record decisions." />}
        </>
      );
    }}</PageView>
  );
}

/** Graduate the SSS3 class in one go. */
export function GraduateSss3Screen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/graduate-sss3/preview');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [pick, setPick] = useState<Set<number>>(new Set());
  const [mode, setMode] = useState('today');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) { setPick(new Set((d.students || []).map((x: any) => x.id))); setMode(d.session_end ? 'session_end' : 'today'); } }, [d]);
  const save = async () => {
    if (!pick.size) return notify('error', 'Tick at least one student.');
    if (!(await confirm('Graduate these students?', `${pick.size} SSS3 student(s) will be marked as graduates of ${d.session?.name}.`, 'Graduate'))) return;
    setBusy(true);
    const r = await act(d.confirm_url, { session_id: d.session?.id, student_ids: [...pick].map(String), date_mode: mode });
    setBusy(false);
    if (r.ok) navigation.replace('Graduates', { url: B + '/graduates' }); else notify('error', r.error);
  };
  return (
    <PageView p={p} footer={() => d?.students?.length ? (
      <SaveBar text={`${pick.size} of ${d.students.length} ticked`} sub={d.session?.name}><Button title="Graduate" icon="medal" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Graduate SSS3" sub={d.already_count ? `${d.already_count} already graduated this session` : 'Mark the final-year class as graduates'} />
        {banner}
        <Select label="Session" value={d.session?.id} options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} />
        <Text style={s.label}>Graduation date</Text>
        <ChoiceChips items={[d.session_end ? { value: 'session_end', label: `End of session · ${d.session_end_label}` } : null, { value: 'today', label: `Today · ${d.today_label}` }].filter(Boolean) as any}
          value={mode} onChange={(v) => v && setMode(v)} />
        {!d.session_end ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>The session has no end date, so today is used. Set it under Sessions & terms to use the last day instead.</Text> : null}
        {!d.students?.length ? <Blank icon="medal-outline" title="No one left to graduate" text="Every SSS3 student in this session is already a graduate, or none are enrolled." /> : (
          <View style={[s.card, { paddingVertical: 4 }]}>
            <Check label={pick.size === d.students.length ? 'Untick everyone' : 'Tick everyone'} value={pick.size === d.students.length}
              onChange={(v) => setPick(new Set(v ? d.students.map((x: any) => x.id) : []))} />
            {d.students.map((x: any) => (
              <Check key={x.id} label={x.full_name} sub={`${x.student_id}${x.gender ? ` · ${x.gender}` : ''}`} value={pick.has(x.id)}
                left={<StudentPhoto id={x.id} photo={x.photo_url} name={x.full_name} gender={x.gender} size={36} />}
                onChange={(v) => { const n = new Set(pick); if (v) n.add(x.id); else n.delete(x.id); setPick(n); }} />
            ))}
          </View>
        )}
      </>
    )}</PageView>
  );
}

/** All graduates, by session and status. */
export function GraduatesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/graduates');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const [q, setQ] = useState('');
  const [bulk, setBulk] = useState(false);
  return (
    <PageView p={p}>{() => {
      const rows = (d.graduates || []).filter((g: any) => !q.trim() || `${g.full_name} ${g.student_id}`.toLowerCase().includes(q.trim().toLowerCase()));
      return (
        <>
          <Head title="Graduates" sub={`${d.graduates?.length || 0} graduates${d.pending_requests ? ` · ${d.pending_requests} document requests waiting` : ''}`}
            right={<ActionMenu items={[
              canWrite(d) && { icon: 'medal-outline', label: 'Graduate SSS3', onPress: () => navigation.navigate('GraduateSss3', { url: d.preview_url }) },
              { icon: 'globe-outline', label: 'Alumni directory', onPress: () => navigation.navigate('Alumni', { url: d.alumni_url }) },
              { icon: 'bar-chart-outline', label: 'Alumni analytics', onPress: () => navigation.navigate('AlumniAnalytics', { url: B + '/alumni/analytics' }) },
              { icon: 'git-compare-outline', label: 'Graduates vs current SSS3', onPress: () => navigation.navigate('GraduateCompare', { url: d.compare_url }) },
              { icon: 'shield-checkmark-outline', label: 'Document checks', onPress: () => navigation.navigate('DocChecks', { url: d.verifications_url }) },
              canWrite(d) && { icon: 'documents-outline', label: 'Documents for everyone shown (ZIP)', onPress: () => setBulk(true) },
            ]} />} />
          <F2 a={<Select label="Graduated in" value={d.session_id} blank="All sessions" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} />}
            b={<Select label="Status" value={d.status} blank="All" options={(d.statuses || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ status: v })} />} />
          {d.pending_requests ? (
            <Pressable onPress={() => navigation.navigate('Alumni', { url: d.alumni_url })} style={[s.card, { flexDirection: 'row', alignItems: 'center', marginBottom: 10, borderWidth: 1, borderColor: tbd('#fde68a') }]}>
              <Icon name="mail-unread-outline" size={20} color={tfg('#b45309')} />
              <Text style={{ flex: 1, marginLeft: 10, color: C.ink, fontWeight: '700' }}>{d.pending_requests} document request{d.pending_requests === 1 ? '' : 's'} from alumni</Text>
              <Icon name="chevron-forward" size={18} color={C.faint} />
            </Pressable>
          ) : null}
          <Search value={q} onChange={setQ} placeholder="Find a graduate" />
          {!rows.length ? <Blank icon="medal-outline" title="No graduates here" text={d.graduates?.length ? 'Nothing matches your search.' : 'Graduate the SSS3 class at the end of the session.'} /> : (
            <View style={LIST_CARD}>
              {rows.map((g: any, i: number) => (
                <Pressable key={g.id} onPress={() => navigation.navigate('GraduateProfile', { url: g.profile_url, name: g.full_name })}
                  style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <StudentPhoto id={g.id} photo={g.photo_url} name={g.full_name} gender={g.gender} size={44} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{g.full_name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{g.student_id}{g.graduation_session ? ` · ${g.graduation_session}` : ''}{g.graduation_date ? ` · ${g.graduation_date}` : ''}</Text>
                    <View style={{ flexDirection: 'row', gap: 4, marginTop: 4 }}>
                      {g.has_waec ? <Chip text="WAEC" tint="green" /> : null}{g.has_neco ? <Chip text="NECO" tint="sky" /> : null}{g.has_jamb ? <Chip text="JAMB" tint="violet" /> : null}
                    </View>
                  </View>
                  <Pill text={g.status} tint={GRAD_TINT[g.status] || 'slate'} />
                </Pressable>
              ))}
            </View>
          )}
          <Sheet open={bulk} title="Documents for everyone shown" onClose={() => setBulk(false)}>
            <Text style={{ color: C.muted, marginBottom: 8 }}>One PDF per graduate in a ZIP file (up to 300). Each is recorded as issued.</Text>
            {(d.doc_types || []).map((t: any) => (
              <Pressable key={t.type} onPress={() => { setBulk(false); download(withQuery(d.bulk_url, { doc_type: t.type, session_id: d.session_id, status: d.status }), t.label); }}
                style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                <Icon name="document-outline" size={18} color={C.brand} />
                <Text style={{ flex: 1, marginLeft: 10, color: C.ink }}>{t.label}</Text>
                <Icon name="download-outline" size={18} color={C.faint} />
              </Pressable>
            ))}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** One graduate: status, documents, results, alumni details and requests. */
export function GraduateProfileScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [sheet, setSheet] = useState<'' | 'status' | 'alumni' | 'password'>('');
  const [st, setSt] = useState({ status: '', reason: '' });
  const [al, setAl] = useState<any>({});
  const [pw, setPw] = useState('');
  const [busy, setBusy] = useState('');
  const run = async (key: string, url: string, fields: any = {}, close = true) => {
    setBusy(key);
    const r = await act(url, fields);
    setBusy('');
    if (!r.ok) { notify('error', r.error); return false; }
    notify('success', r.message); if (close) setSheet(''); p.refresh(); return true;
  };
  const LABEL: Record<string, string> = { occupation: 'Occupation', employer: 'Employer', job_title: 'Job title', higher_institution: 'University or college', course_of_study: 'Course of study',
    phone: 'Phone', email: 'Email', linkedin_url: 'LinkedIn', city: 'City', country: 'Country', achievements: 'Achievements' };
  return (
    <PageView p={p}>{() => {
      const g = d.student;
      const w = canWrite(d);
      const a = d.alumni || {};
      return (
        <>
          <ProfileHero picture={<StudentPhoto id={g.id} photo={g.photo_url} name={g.full_name} gender={g.gender} size={86} />} name={g.full_name}
            sub={`${g.student_id}${d.graduation_session ? ` · class of ${d.graduation_session}` : ''}`}
            tags={[d.status, a.job_title || a.occupation, a.employer || a.higher_institution]}
            actions={[
              { icon: 'person-outline', label: 'Record', onPress: () => navigation.navigate('Student', { url: `/students/${g.id}` }) },
              w && { icon: 'briefcase-outline', label: 'Alumni', onPress: () => { setAl({ ...a }); setSheet('alumni'); } },
            ]}
            menu={[
              { icon: 'person-outline', label: 'Full student record', onPress: () => navigation.navigate('Student', { url: `/students/${g.id}` }) },
              w && { icon: 'flag-outline', label: 'Change status', onPress: () => { setSt({ status: d.status, reason: '' }); setSheet('status'); } },
              w && { icon: 'briefcase-outline', label: 'Edit alumni details', onPress: () => { setAl({ ...a }); setSheet('alumni'); } },
              d.is_admin && { icon: 'key-outline', label: 'Set alumni portal password', onPress: () => { setPw(''); setSheet('password'); } },
              { heading: 'Add exam results' },
              { icon: 'ribbon-outline', label: 'Add WAEC result', onPress: () => navigation.navigate('ExamEntry', { url: d.urls.add_waec }) },
              { icon: 'ribbon-outline', label: 'Add NECO result', onPress: () => navigation.navigate('ExamEntry', { url: d.urls.add_neco }) },
              { icon: 'school-outline', label: 'Add JAMB result', onPress: () => navigation.navigate('ExamEntry', { url: d.urls.add_jamb }) },
              w && { icon: 'arrow-undo-outline', label: 'Not a graduate (undo)', danger: true, onPress: async () => {
                if (!(await confirm('Undo graduation?', `${g.full_name} will be treated as a current student again.`, 'Undo'))) return;
                const r = await act(d.urls.ungraduate); if (r.ok) navigation.goBack(); else notify('error', r.error);
              } },
            ]} />
          {banner}
          <View style={[s.card, { marginBottom: 12, flexDirection: 'row', alignItems: 'center' }]}>
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>Status</Text>
              <Text style={{ color: C.ink, fontWeight: '700', marginTop: 2 }}>{d.graduation_date ? `Graduated ${d.graduation_date}` : 'Graduated'}</Text>
            </View>
            <Pressable disabled={!w} onPress={() => { setSt({ status: d.status, reason: '' }); setSheet('status'); }}><Pill text={d.status} tint={GRAD_TINT[d.status] || 'slate'} /></Pressable>
          </View>
          <Block icon="documents-outline" title="Documents" count={d.documents?.filter((x: any) => x.number).length}>
            {(d.documents || []).map((x: any) => (
              <View key={x.type} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: tfg(x.revoked ? C.faint : C.ink), fontWeight: '700', textDecorationLine: x.revoked ? 'line-through' : 'none' }}>{x.label}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.number ? `${x.number}${x.reprint_count ? ` · reprinted ${x.reprint_count}×` : ''}${x.verify_count ? ` · checked ${x.verify_count}×` : ''}${x.revoked ? ' · revoked' : ''}` : 'Not issued yet'}</Text>
                </View>
                {x.number && w ? (
                  <Pressable hitSlop={8} style={{ marginRight: 14 }} onPress={async () => {
                    if (!(await confirm(x.revoked ? 'Reinstate this document?' : 'Revoke this document?', x.revoked ? 'It will verify as valid again.' : 'It will show as invalid when anyone checks it.', x.revoked ? 'Reinstate' : 'Revoke'))) return;
                    run('rev', x.revoke_url, {}, false);
                  }}><Text style={{ color: tfg(x.revoked ? '#15803d' : C.bad), fontWeight: '700', fontSize: 13 }}>{x.revoked ? 'Reinstate' : 'Revoke'}</Text></Pressable>
                ) : null}
                {w ? (
                  <Pressable hitSlop={8} accessibilityLabel={`${x.number ? 'Reprint' : 'Issue'} ${x.label}`} onPress={async () => { await download(x.download_url, x.label); p.refresh(); }}>
                    <Icon name={x.number ? 'download-outline' : 'add-circle-outline'} size={22} color={C.brand} />
                  </Pressable>
                ) : null}
              </View>
            ))}
          </Block>
          {d.doc_requests?.length ? (
            <Block icon="mail-unread-outline" title="Document requests" count={d.doc_requests.length}>
              {d.doc_requests.map((r: any) => (
                <View key={r.id} style={{ paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{r.label}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.requested_at}{r.note ? ` · “${r.note}”` : ''}</Text>
                    </View>
                    <Pill text={r.status} tint={r.status === 'pending' ? 'amber' : r.status === 'fulfilled' ? 'green' : 'rose'} />
                  </View>
                  {r.status === 'pending' && w ? <RequestActions r={r} onDone={(m) => { notify('success', m); p.refresh(); }} onError={(m) => notify('error', m)} /> : null}
                </View>
              ))}
            </Block>
          ) : null}
          <Block icon="briefcase-outline" title="Where they are now" action={w ? 'Edit' : undefined} onAction={() => { setAl({ ...a }); setSheet('alumni'); }}>
            {Object.keys(LABEL).some((k) => a[k]) ? Object.entries(LABEL).filter(([k]) => a[k]).map(([k, l]) => <InfoLine key={k} label={l} value={a[k]} />)
              : <Text style={{ color: C.muted }}>No alumni details yet.</Text>}
            {a.willing_to_mentor ? <View style={{ flexDirection: 'row', marginTop: 8 }}><Chip text="Willing to mentor students" icon="heart-outline" tint="rose" /></View> : null}
            {a.updated_at ? <Text style={{ color: C.faint, fontSize: 12, marginTop: 6 }}>Updated {a.updated_at}{a.updated_by ? ` by ${a.updated_by}` : ''}</Text> : null}
          </Block>
          {d.waec_by_year?.length || d.neco_by_year?.length ? (
            <Block icon="ribbon-outline" title="WAEC and NECO">
              {[...(d.waec_by_year || []).map((x: any) => ({ ...x, board: 'WAEC' })), ...(d.neco_by_year || []).map((x: any) => ({ ...x, board: 'NECO' }))].map((x: any) => (
                <View key={x.board + x.exam_year} style={{ paddingVertical: 8, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <Text style={{ color: C.ink, fontWeight: '700', marginBottom: 6 }}>{x.board} {x.exam_year}</Text>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4 }}>
                    {x.subjects.map((sb: any) => <GradeChip key={sb.subject} g={sb.grade} label={sb.subject.length > 12 ? sb.subject.slice(0, 11) + '…' : sb.subject} />)}
                  </View>
                </View>
              ))}
            </Block>
          ) : null}
          {d.jamb_results?.length ? (
            <Block icon="school-outline" title="JAMB">
              {d.jamb_results.map((j: any) => (
                <View key={j.exam_year} style={{ paddingVertical: 8, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flexDirection: 'row' }}>
                    <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>JAMB {j.exam_year}</Text>
                    <Text style={{ fontFamily: F.head, fontSize: 18, color: tfg(j.total_score >= 200 ? '#15803d' : C.ink) }}>{j.total_score}</Text>
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{j.subjects.filter((x: any) => x.name).map((x: any) => `${x.name} ${x.score ?? '–'}`).join(' · ')}</Text>
                </View>
              ))}
            </Block>
          ) : null}
          {d.contacts?.length ? (
            <Block icon="call-outline" title="Family contacts">
              {d.contacts.map((c: any, i: number) => <InfoLine key={i} label={c.relationship || 'Contact'} value={[c.name, c.phone].filter(Boolean).join(' · ')} />)}
            </Block>
          ) : null}
          {d.status_history?.length ? (
            <Block icon="time-outline" title="Status changes">
              {d.status_history.map((h: any, i: number) => (
                <View key={i} style={{ paddingVertical: 8, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <Text style={{ color: C.ink }}>{h.old} → <Text style={{ fontWeight: '700' }}>{h.new}</Text></Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{h.at}{h.actor ? ` · ${h.actor}` : ''}{h.reason ? ` · ${h.reason}` : ''}</Text>
                </View>
              ))}
            </Block>
          ) : null}
          <Sheet open={sheet === 'status'} title="Graduate status" onClose={() => setSheet('')}>
            <ChoiceChips items={(d.statuses || []).filter((x: string) => d.is_admin || x !== 'Deceased').map((x: string) => ({ value: x, label: x }))} value={st.status} onChange={(v) => v && setSt({ ...st, status: v })} />
            <Field label="Reason (optional)" value={st.reason} onChangeText={(v) => setSt({ ...st, reason: v })} />
            <Button title="Save status" busy={busy === 'status'} onPress={() => run('status', d.urls.change_status, st)} />
          </Sheet>
          <Sheet open={sheet === 'alumni'} title="Alumni details" onClose={() => setSheet('')}>
            {(d.alumni_fields || Object.keys(LABEL)).map((k: string) => (
              <Field key={k} label={LABEL[k] || k} value={al[k] || ''} onChangeText={(v) => setAl({ ...al, [k]: v })} multiline={k === 'achievements'}
                keyboardType={k === 'email' ? 'email-address' : k === 'phone' ? 'phone-pad' : 'default'} autoCapitalize={k === 'email' || k === 'linkedin_url' ? 'none' : 'sentences'} />
            ))}
            <Check label="Willing to mentor current students" value={!!al.willing_to_mentor} onChange={(v) => setAl({ ...al, willing_to_mentor: v })} />
            <Button title="Save details" busy={busy === 'alumni'} onPress={() => {
              const f: any = {}; (d.alumni_fields || Object.keys(LABEL)).forEach((k: string) => { f[k] = al[k] || ''; });
              run('alumni', d.alumni_save_url, { ...f, willing_to_mentor: al.willing_to_mentor ? '1' : '' });
            }} />
          </Sheet>
          <Sheet open={sheet === 'password'} title="Alumni portal password" onClose={() => setSheet('')}>
            <Text style={{ color: C.muted, marginBottom: 8 }}>{g.full_name.split(' ')[0]} signs in to the alumni portal with their admission number and this password.</Text>
            <Field label="New password (6 or more characters)" value={pw} onChangeText={setPw} secureTextEntry autoCapitalize="none" />
            <Button title="Set password" busy={busy === 'pw'} disabled={pw.trim().length < 6} onPress={async () => { if (await run('pw', d.set_password_url, { password: pw })) setPw(''); }} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

function RequestActions({ r, onDone, onError }: { r: any; onDone: (m: string) => void; onError: (m: string) => void }) {
  const [busy, setBusy] = useState(false);
  return (
    <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
      <Button title="Issue document" icon="download-outline" style={{ flex: 1, minHeight: 38 }} onPress={async () => { await download(r.fulfil_url, r.label); onDone(`${r.label} issued.`); }} />
      <Button title="Decline" kind="ghost" busy={busy} style={{ flex: 0.7, minHeight: 38 }} onPress={async () => {
        if (!(await confirm('Decline this request?', `${r.label}${r.student_name ? ` for ${r.student_name}` : ''}`, 'Decline'))) return;
        setBusy(true); const x = await act(r.decline_url, { response_note: 'Declined' }); setBusy(false);
        if (x.ok) onDone(x.message); else onError(x.error);
      }} />
    </View>
  );
}

const ALUMNI_TEXT: [string, string][] = [['occupation', 'Occupation'], ['employer', 'Employer'], ['institution', 'University or college'], ['city', 'City'], ['country', 'Country']];

/** Where former students are now, with document requests and a mailing. */
export function AlumniScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/alumni');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [filt, setFilt] = useState<any>(null);
  const [mail, setMail] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [q, setQ] = useState('');
  useEffect(() => { if (d) setQ(d.filters?.q || ''); }, [d]);
  const active = d ? ALUMNI_TEXT.filter(([k]) => d.filters?.[k]).length + (d.filters?.mentor ? 1 : 0) + (d.filters?.career ? 1 : 0) + (d.filters?.has_contact ? 1 : 0) + (d.filters?.session_id ? 1 : 0) : 0;
  const fq = (f: any) => ({ ...f, mentor: f.mentor ? 1 : '', career: f.career ? 1 : '', has_contact: f.has_contact ? 1 : '' });
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Alumni" sub={`${d.shown} of ${d.total} graduates`}
          right={<ActionMenu items={[
            { icon: 'bar-chart-outline', label: 'Alumni analytics', onPress: () => navigation.navigate('AlumniAnalytics', { url: d.analytics_url }) },
            { icon: 'download-outline', label: 'Export shown (CSV)', onPress: () => download(withQuery(d.export_url, fq(d.filters)), 'Alumni') },
            d.email_configured && canWrite(d) && { icon: 'mail-outline', label: `Email the ${d.contactable} shown with an email`, onPress: () => setMail({ subject: '', body: '' }) },
          ]} />} />
        {banner}
        <Tiles hero items={[{ label: 'Shown', value: d.shown }, { label: 'With email', value: d.contactable }, { label: 'Mentors', value: d.mentors, tone: d.mentors ? 'good' : '' }]} />
        {d.requests?.length ? (
          <Panel icon="mail-unread-outline" title="Document requests" sub={`${d.requests.length} waiting`} tone="warn">
            {d.requests.map((r: any) => (
              <View key={r.id} style={{ paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                <Pressable onPress={() => r.profile_url && navigation.navigate('GraduateProfile', { url: r.profile_url, name: r.student_name })}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{r.student_name} <Text style={{ color: C.muted, fontWeight: '400' }}>{r.admission_no}</Text></Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.label} · {r.requested_at}{r.note ? ` · “${r.note}”` : ''}</Text>
                </Pressable>
                {canWrite(d) ? <RequestActions r={r} onDone={(m) => { notify('success', m); p.refresh(); }} onError={(m) => notify('error', m)} /> : null}
              </View>
            ))}
          </Panel>
        ) : null}
        <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 8 }}>
          <View style={{ flex: 1 }}><Search value={q} onChange={(v) => { setQ(v); if (!v) p.go({ q: '' }); }} placeholder="Name or admission number" /></View>
          <Pressable onPress={() => setFilt({ ...d.filters })} accessibilityLabel="Filters"
            style={{ height: 46, paddingHorizontal: 14, borderRadius: 14, backgroundColor: active ? C.ink : C.card, borderWidth: 1, borderColor: active ? C.ink : C.line, flexDirection: 'row', alignItems: 'center' }}>
            <Icon name="options-outline" size={18} color={(active ? C.bg : C.slate)} />
            {active ? <Text style={{ color: C.bg, fontWeight: '700', marginLeft: 4 }}>{active}</Text> : null}
          </Pressable>
        </View>
        {q !== (d.filters?.q || '') && q.trim() ? <Button title={`Search “${q.trim()}”`} kind="soft" onPress={() => p.go({ q: q.trim() })} style={{ marginBottom: 10 }} /> : null}
        {!d.alumni?.length ? <Blank icon="globe-outline" title="No alumni here" text={active || d.filters?.q ? 'Try fewer filters.' : 'Graduates appear here; add where they are now on their profile.'} /> : (
          <View style={LIST_CARD}>
            {d.alumni.map((a: any, i: number) => {
              const what = [a.job_title || a.occupation, a.employer].filter(Boolean).join(' at ') || [a.course, a.higher_institution].filter(Boolean).join(', ');
              return (
                <Pressable key={a.id} onPress={() => navigation.navigate('GraduateProfile', { url: a.profile_url, name: a.full_name })}
                  style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <StudentPhoto id={a.id} photo={a.photo_url} name={a.full_name} gender={a.gender} size={44} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{a.full_name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{a.graduation_session ? `Class of ${a.graduation_session}` : a.student_id}{[a.city, a.country].filter(Boolean).length ? ` · ${[a.city, a.country].filter(Boolean).join(', ')}` : ''}</Text>
                    {what ? <Text style={{ color: C.ink, fontSize: 13, marginTop: 2 }}>{what}</Text> : null}
                  </View>
                  {a.willing_to_mentor ? <Icon name="heart" size={16} color={tfg('#e11d48')} /> : null}
                </Pressable>
              );
            })}
          </View>
        )}
        <Sheet open={!!filt} title="Filter alumni" onClose={() => setFilt(null)}>
          {filt ? (
            <>
              <Select label="Graduated in" value={filt.session_id} blank="Any session" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setFilt({ ...filt, session_id: v })} />
              {ALUMNI_TEXT.map(([k, l]) => <Field key={k} label={l} value={filt[k] || ''} onChangeText={(v) => setFilt({ ...filt, [k]: v })} />)}
              <Check label="Willing to mentor" value={!!filt.mentor} onChange={(v) => setFilt({ ...filt, mentor: v })} />
              <Check label="Has work or study details" value={!!filt.career} onChange={(v) => setFilt({ ...filt, career: v })} />
              <Check label="Has a phone or email" value={!!filt.has_contact} onChange={(v) => setFilt({ ...filt, has_contact: v })} />
              <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                <Button title="Clear" kind="ghost" style={{ flex: 1 }} onPress={() => { setFilt(null); p.go({ session_id: '', occupation: '', employer: '', institution: '', city: '', country: '', mentor: '', career: '', has_contact: '' }); }} />
                <Button title="Show" style={{ flex: 1 }} onPress={() => { const f = filt; setFilt(null); p.go(fq(f)); }} />
              </View>
            </>
          ) : null}
        </Sheet>
        <Sheet open={!!mail} title="Email alumni" onClose={() => setMail(null)}>
          {mail ? (
            <>
              <Text style={{ color: C.muted, marginBottom: 8 }}>Goes to the {d.contactable} alumni shown who have an email address.</Text>
              <Field label="Subject" value={mail.subject} onChangeText={(v) => setMail({ ...mail, subject: v })} />
              <Field label="Message" value={mail.body} onChangeText={(v) => setMail({ ...mail, body: v })} multiline />
              <Button title="Send" icon="send" busy={busy} onPress={async () => {
                if (!mail.subject.trim() || !mail.body.trim()) return notify('error', 'Write a subject and a message.');
                setBusy(true); const r = await act(d.bulk_email_url, { ...fq(d.filters), subject: mail.subject, body: mail.body }); setBusy(false);
                if (r.ok) { setMail(null); notify('success', r.message); } else notify('error', r.error);
              }} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/** Alumni in numbers: destinations, employers, universities, documents. */
export function AlumniAnalyticsScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/alumni/analytics');
  const d = p.data;
  const top = (rows: any[]) => <HBars rows={rows} max="auto" label={(r: any) => r.label} value={(r: any) => r.count} />;
  return (
    <PageView p={p}>{() => {
      const ds = d.destinations || {};
      return (
        <>
          <Head title="Alumni analytics" sub={`${d.total} graduates`} />
          <Tiles hero items={[{ label: 'With details', value: d.with_profile, sub: d.total ? `${Math.round((d.with_profile / d.total) * 100)}%` : undefined }, { label: 'Working', value: d.employed },
            { label: 'Further study', value: d.higher_ed }, { label: 'Mentors', value: d.mentors, tone: d.mentors ? 'good' : '' }]} />
          {!d.total ? <Blank icon="globe-outline" title="No graduates yet" text="Analytics appear once students graduate." /> : (
            <>
              <Panel icon="navigate-outline" title="Where they went">
                <StackBar parts={[{ label: 'Working', value: ds.working, color: tfg('#22c55e') }, { label: 'Studying', value: ds.studying, color: tfg('#3b82f6') }, { label: 'Both', value: ds.both, color: tfg('#8b5cf6') },
                  { label: 'No details', value: (ds.no_info || 0) + (ds.no_profile || 0), color: tfg('#cbd5e1') }]} />
              </Panel>
              {d.by_session?.length ? <Panel icon="calendar-outline" title="Graduates per session">{top(d.by_session)}</Panel> : null}
              {d.by_status?.length ? <Panel icon="flag-outline" title="Status">{top(d.by_status)}</Panel> : null}
              {d.top_institutions?.length ? <Panel icon="school-outline" title="Universities and colleges">{top(d.top_institutions)}</Panel> : null}
              {d.top_employers?.length ? <Panel icon="business-outline" title="Employers">{top(d.top_employers)}</Panel> : null}
              {d.top_occupations?.length ? <Panel icon="briefcase-outline" title="Occupations">{top(d.top_occupations)}</Panel> : null}
              {d.top_locations?.length ? <Panel icon="location-outline" title="Where they live">{top(d.top_locations)}</Panel> : null}
              <Panel icon="documents-outline" title="Documents issued" sub={`${d.docs_total} in all`}>
                {d.docs_by_type?.length ? top(d.docs_by_type) : <Text style={{ color: C.muted }}>None issued yet.</Text>}
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>Requests: {d.requests?.pending || 0} waiting · {d.requests?.fulfilled || 0} issued · {d.requests?.declined || 0} declined</Text>
              </Panel>
              <Panel icon="call-outline" title="Can be reached">
                <Text style={{ color: C.ink }}>{d.contactable} with a phone or email · {d.with_email} with email</Text>
              </Panel>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Public checks of issued documents (who checked, and whether it was valid). */
export function DocChecksScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/graduates/documents/verifications');
  const d = p.data;
  const RES: Record<string, [string, Tint]> = { valid: ['Valid', 'green'], revoked: ['Revoked', 'rose'], not_found: ['Unknown code', 'amber'] };
  const list = (rows: any[]) => rows.map((v: any, i: number) => (
    <Pressable key={v.id} disabled={!v.student_url} onPress={() => navigation.navigate('GraduateProfile', { url: v.student_url, name: v.student })}
      style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
      <View style={{ flex: 1 }}>
        <Text style={{ color: C.ink, fontWeight: '700' }}>{v.student || v.code}</Text>
        <Text style={{ color: C.muted, fontSize: 12.5 }}>{v.doc_label} · {v.at} · {v.source}</Text>
      </View>
      <Pill text={(RES[v.result] || [v.result])[0]} tint={(RES[v.result] || [0, 'slate'])[1] as Tint} />
    </Pressable>
  ));
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Document checks" sub="Employers and universities checking certificates" />
        <Select label="Period" value={d.days} options={[30, 90, 180, 365].map((x) => ({ value: x, label: `Last ${x} days` }))} onChange={(v) => p.go({ days: v })} />
        <Tiles hero items={[{ label: 'Checks', value: d.summary?.total }, { label: 'Valid', value: d.summary?.valid, tone: 'good' }, { label: 'Revoked', value: d.summary?.revoked, tone: d.summary?.revoked ? 'bad' : '' },
          { label: 'Unknown codes', value: d.summary?.not_found, tone: d.summary?.not_found ? 'mid' : '' }]} />
        {d.rows?.length ? <Panel icon="shield-checkmark-outline" title="Checks">{list(d.rows)}</Panel> : <Blank icon="shield-checkmark-outline" title="No checks in this period" />}
        {d.unknown?.length ? <Panel icon="alert-circle-outline" title="Codes we don't recognise" tone="warn">{list(d.unknown)}</Panel> : null}
      </>
    )}</PageView>
  );
}

/** Last cohort of graduates against the current SSS3, mock and real. */
export function GraduateCompareScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/graduates/compare');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const c = d.comparison || {};
      const g = c.cohorts?.graduates || {}; const s3 = c.cohorts?.sss3 || {};
      const w = (x: any) => x && x.n ? x : null;
      const rows: [string, any, any, (x: any) => string][] = [
        ['WAEC credits (avg)', c.real_waec?.graduates, null, (x) => String(x.avg_credits)],
        ['WAEC 5 incl. Eng & Maths', c.real_waec?.graduates, null, (x) => `${x.pct_5_incl_core}%`],
        ['Mock WAEC credits (avg)', c.mock_waec?.graduates, c.mock_waec?.sss3, (x) => String(x.avg_credits)],
        ['Mock WAEC 5 incl. core', c.mock_waec?.graduates, c.mock_waec?.sss3, (x) => `${x.pct_5_incl_core}%`],
        ['JAMB average', c.real_jamb?.graduates, null, (x) => String(x.avg_score)],
        ['JAMB 200+', c.real_jamb?.graduates, null, (x) => `${x.pct_above_floor}%`],
        ['Mock JAMB average', c.mock_jamb?.graduates, c.mock_jamb?.sss3, (x) => String(x.avg_score)],
        ['Mock JAMB 200+', c.mock_jamb?.graduates, c.mock_jamb?.sss3, (x) => `${x.pct_above_floor}%`],
      ];
      const pr = c.projection || {};
      return (
        <>
          <Head title="Graduates vs SSS3" sub={`${g.total || 0} graduates · ${s3.total || 0} in SSS3 now`} />
          <Select label="Graduates from" value={d.session_id} blank="All sessions" options={(d.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ session_id: v })} />
          {pr.waec || pr.jamb ? (
            <Panel icon="sparkles-outline" title="Where SSS3 is heading" sub="Their mocks, shifted by how last cohort's real results differed from their mocks">
              {pr.waec ? <Text style={{ color: C.ink, marginBottom: 6 }}>WAEC: about <Text style={{ fontWeight: '700' }}>{pr.waec.projected_avg_credits} credits</Text> each (mock {pr.waec.mock_avg_credits}, {pr.waec.shift >= 0 ? '+' : ''}{pr.waec.shift} from {pr.waec.basis_n} graduates)</Text> : null}
              {pr.jamb ? <Text style={{ color: C.ink }}>JAMB: about <Text style={{ fontWeight: '700' }}>{pr.jamb.projected_avg_score}</Text> on average (mock {pr.jamb.mock_avg_score}, {pr.jamb.shift >= 0 ? '+' : ''}{pr.jamb.shift} from {pr.jamb.basis_n} graduates)</Text> : null}
            </Panel>
          ) : null}
          <Panel icon="git-compare-outline" title="Side by side">
            <Table head={['Measure', 'Graduates', 'SSS3 now']} first={170} col={86}
              rows={rows.map(([l, a, b, fmt]) => ({ cells: [l, w(a) ? fmt(a) : '–', w(b) ? fmt(b) : '–'] }))} />
          </Panel>
          {c.pattern?.waec_credits || c.pattern?.jamb_score ? (
            <Panel icon="swap-vertical-outline" title="Mock to real, last cohort">
              {c.pattern.waec_credits ? <Text style={{ color: C.ink, marginBottom: 6 }}>WAEC credits {c.pattern.waec_credits.direction} by {Math.abs(c.pattern.waec_credits.avg_delta)} on average; {c.pattern.waec_credits.pct_improved}% did better than their mock ({c.pattern.waec_credits.n} students).</Text> : null}
              {c.pattern.jamb_score ? <Text style={{ color: C.ink }}>JAMB {c.pattern.jamb_score.direction} by {Math.abs(c.pattern.jamb_score.avg_delta)} points on average; {c.pattern.jamb_score.pct_improved}% beat their mock ({c.pattern.jamb_score.n} students).</Text> : null}
            </Panel>
          ) : null}
          {w(c.real_waec?.graduates)?.subject_pass_rates?.length ? (
            <Panel icon="ribbon-outline" title="Graduates' WAEC credit rate by subject">
              <HBars rows={c.real_waec.graduates.subject_pass_rates} pctSign label={(r: any) => r.subject} value={(r: any) => r.pass_rate} sub={(r: any) => `${r.passed} of ${r.sat}`} />
            </Panel>
          ) : null}
          {w(c.mock_waec?.sss3)?.subject_pass_rates?.length ? (
            <Panel icon="clipboard-outline" title="SSS3 mock WAEC credit rate by subject">
              <HBars rows={c.mock_waec.sss3.subject_pass_rates} pctSign label={(r: any) => r.subject} value={(r: any) => r.pass_rate} sub={(r: any) => `${r.passed} of ${r.sat}`} />
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
