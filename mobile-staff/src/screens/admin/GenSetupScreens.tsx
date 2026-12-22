import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { confirm } from '../../confirm';
import { canWrite, useSite } from '../../site';
import { ActionMenu, Badge, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Button, C, Field, Icon, s, Text } from '../../ui';
import { genLevel, gl } from './GeneratorScreens';
import { useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Timetable generator setup (the website's /generator setup pages): the
 * generator's teachers (details, subjects, unavailable periods, bulk period
 * changes) and who teaches what in every class arm. */

const G = '/generator';
const DAYS = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
const lvName = () => (genLevel.v === 'jss' ? 'Junior (JSS)' : 'Senior (SSS)');
const daysOf = (t: any) => String(t?.available_days || '0,1,2,3,4').split(',').filter((x) => x !== '').map(Number);
const chip = (on: boolean) => ({ paddingHorizontal: 11, paddingVertical: 7, borderRadius: 999, borderWidth: 1, borderColor: tbd(on ? C.brand : C.line), backgroundColor: tbg(on ? C.brand : '#fff') });

export function Chips({ items, value, onChange }: { items: { value: any; label: string }[]; value: any[]; onChange: (v: any[]) => void }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginVertical: 6 }}>
      {items.map((it) => {
        const on = value.includes(it.value);
        return (
          <Pressable key={String(it.value)} accessibilityRole="checkbox" accessibilityState={{ checked: on }}
            onPress={() => onChange(on ? value.filter((x) => x !== it.value) : [...value, it.value])} style={chip(on)}>
            <Text style={{ fontSize: 13, color: tfg(on ? '#fff' : C.slate), fontWeight: on ? '700' : '400' }}>{it.label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

/* ------------------------------------------------------------ teachers */

const blankTeacher = { name: '', staff_id: '', phone: '', email: '', max_periods_per_day: '6', max_periods_per_week: '30', preferred_time: 'any', is_part_time: false, days: [0, 1, 2, 3, 4] };
const PREF = [{ value: 'any', label: 'Any time' }, { value: 'morning', label: 'Mornings' }, { value: 'afternoon', label: 'Afternoons' }];
const teacherFields = (f: any) => ({
  name: f.name, staff_id: f.staff_id || '', phone: f.phone || '', email: f.email || '',
  max_periods_per_day: f.max_periods_per_day, max_periods_per_week: f.max_periods_per_week,
  preferred_time: f.preferred_time || 'any', ...(f.is_part_time ? { is_part_time: true } : {}),
  'available_days[]': (f.days || []).map(String),
});

function TeacherForm({ f, setF }: { f: any; setF: (f: any) => void }) {
  const set = (k: string) => (v: any) => setF({ ...f, [k]: v });
  return (
    <>
      <Field label="Name" value={f.name} onChangeText={set('name')} placeholder="e.g. Mrs Ada Okafor" />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1 }}><Field label="Staff ID" value={f.staff_id || ''} onChangeText={set('staff_id')} /></View>
        <View style={{ flex: 1 }}><Field label="Phone" value={f.phone || ''} onChangeText={set('phone')} keyboardType="phone-pad" /></View>
      </View>
      <Field label="Email" value={f.email || ''} onChangeText={set('email')} keyboardType="email-address" autoCapitalize="none" />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1 }}><Field label="Most periods a day" value={String(f.max_periods_per_day ?? '')} onChangeText={set('max_periods_per_day')} keyboardType="number-pad" /></View>
        <View style={{ flex: 1 }}><Field label="Most periods a week" value={String(f.max_periods_per_week ?? '')} onChangeText={set('max_periods_per_week')} keyboardType="number-pad" /></View>
      </View>
      <Select label="Prefers" value={f.preferred_time || 'any'} options={PREF} onChange={set('preferred_time')} />
      <Text style={[s.section, { marginTop: 10 }]}>WORKING DAYS</Text>
      <Chips items={DAYS.map((d, i) => ({ value: i, label: d }))} value={f.days || []} onChange={set('days')} />
      <Check label="Part-time" value={!!f.is_part_time} onChange={set('is_part_time')} />
    </>
  );
}

export function GenTeachersScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/teachers`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  useRefocus(navigation, p.refresh);
  const [q, setQ] = useState('');
  const [sel, setSel] = useState<number[] | null>(null);
  const [add, setAdd] = useState<any>(null);
  const [inc, setInc] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const lv = d?.level || genLevel.v;
  const bulk = async (path: string, extra: any = {}, ask?: [string, string]) => {
    if (!sel?.length) return notify('warn', 'Pick at least one teacher.');
    if (ask && !(await confirm(ask[0], ask[1], 'Yes'))) return;
    const r = await run(`${G}/teachers/${path}`, { gen_level: lv, 'teacher_ids[]': sel.map(String), ...extra });
    if (r) { setSel(null); setInc(null); }
  };
  return (
    <PageView p={p}>{() => {
      const all: any[] = d.teachers || [];
      const list = all.filter((t) => !q.trim() || `${t.name} ${t.staff_id || ''}`.toLowerCase().includes(q.trim().toLowerCase()));
      const w = canWrite(d);
      return (
        <>
          <Head title="Generator teachers" sub={`${lvName()} · ${all.length} teachers`}
            right={<ActionMenu items={[
              w && { icon: 'person-add-outline', label: 'Add a teacher', onPress: () => setAdd({ ...blankTeacher }) },
              w && { icon: 'checkbox-outline', label: 'Select several', onPress: () => setSel([]) },
              w && { icon: 'document-attach-outline', label: 'Import from a CSV file', onPress: () => navigation.navigate('GenTeacherImport', { url: gl(`${G}/teachers/import`, lv), gen_level: lv }) },
              { icon: 'git-network-outline', label: 'Who teaches what', onPress: () => navigation.navigate('GenAssignments', { url: gl(`${G}/assignments`, lv) }) },
            ]} />} />
          {banner}
          <Search value={q} onChange={setQ} placeholder="Find a teacher" />
          {sel ? (
            <View style={[s.card, { flexDirection: 'row', alignItems: 'center', gap: 8, flexWrap: 'wrap' }]}>
              <Text style={{ fontWeight: '700', color: C.ink, flex: 1 }}>{sel.length} selected</Text>
              <Pressable onPress={() => setSel(sel.length === list.length ? [] : list.map((t) => t.id))}><Text style={{ color: C.brand, fontWeight: '700' }}>{sel.length === list.length ? 'None' : 'All'}</Text></Pressable>
              <Pressable onPress={() => setSel(null)}><Text style={{ color: C.muted, fontWeight: '700', marginLeft: 8 }}>Cancel</Text></Pressable>
              <View style={{ flexDirection: 'row', gap: 8, width: '100%', marginTop: 6 }}>
                <Button kind="soft" title="Add periods" onPress={() => setInc('2')} style={{ flex: 1 }} />
                <Button kind="soft" title="Match workload" onPress={() => bulk('bulk-sync-periods', {}, ['Match their workload?', 'Sets each selected teacher\'s weekly maximum to the periods they are actually assigned.'])} style={{ flex: 1 }} />
                <Button kind="danger" title="Remove" onPress={() => bulk('bulk-delete', {}, [`Remove ${sel.length} teacher(s)?`, 'They will no longer be used by the generator.'])} style={{ flex: 1 }} />
              </View>
            </View>
          ) : null}
          {list.map((t) => {
            const on = !!sel?.includes(t.id);
            return (
              <Pressable key={t.id} onPress={() => sel ? setSel(on ? sel.filter((x) => x !== t.id) : [...sel, t.id]) : navigation.navigate('GenTeacher', { url: gl(`${G}/teachers/${t.id}`, lv) })}
                style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, on && { borderWidth: 2, borderColor: C.brand }, pressed && { opacity: 0.7 }]}>
                {sel ? <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} /> : null}
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{t.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>
                    {[`${t.max_periods_per_week}/week · ${t.max_periods_per_day}/day`, daysOf(t).length < 5 ? daysOf(t).map((x) => DAYS[x]).join(' ') : null, t.preferred_time && t.preferred_time !== 'any' ? `prefers ${t.preferred_time}s` : null].filter(Boolean).join(' · ')}
                  </Text>
                </View>
                {t.is_part_time ? <Badge text="Part-time" tint="amber" /> : null}
                {t.user_id ? <Icon name="link" size={16} color={C.good} style={{ marginLeft: 8 }} /> : null}
                {!sel ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 6 }} /> : null}
              </Pressable>
            );
          })}
          {!list.length ? <Blank icon="people-outline" title="No teachers" text={w ? 'Add the teachers the generator should timetable.' : 'No generator teachers at this level yet.'} /> : null}
          <Sheet open={!!add} title="New teacher" onClose={() => setAdd(null)}>
            {add ? (
              <>
                <TeacherForm f={add} setF={setAdd} />
                <Button title="Add teacher" busy={busy} disabled={!add.name.trim()} onPress={async () => {
                  setBusy(true); const r = await run(`${G}/teachers/add`, { gen_level: lv, ...teacherFields(add) }); setBusy(false);
                  if (r) { setAdd(null); const m = /\/teachers\/(\d+)/.exec(r.redirect || ''); if (m) navigation.navigate('GenTeacher', { url: gl(`${G}/teachers/${m[1]}`, lv) }); }
                }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={inc != null} title="Add periods" onClose={() => setInc(null)}>
            <Text style={{ color: C.slate, marginBottom: 8 }}>Raise the weekly maximum of the {sel?.length || 0} selected teacher(s). Their daily maximum is worked out again from their working days.</Text>
            <Field label="Periods to add a week" value={inc || ''} onChangeText={setInc} keyboardType="number-pad" />
            <Button title="Add" disabled={!Number(inc)} onPress={() => bulk('bulk-increase-periods', { increment: inc })} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function GenTeacherScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [f, setF] = useState<any>(null);
  const [subs, setSubs] = useState<number[]>([]);
  const [off, setOff] = useState<string[]>([]);
  const [busy, setBusy] = useState('');
  useEffect(() => {
    if (!d?.teacher) return;
    const t = d.teacher;
    setF({ ...t, max_periods_per_day: String(t.max_periods_per_day ?? ''), max_periods_per_week: String(t.max_periods_per_week ?? ''), days: daysOf(t), user_id: t.user_id ?? '' });
    setSubs(d.assigned_ids || []); setOff(d.unavailable || []);
  }, [d]);
  const id = d?.teacher?.id; const lv = d?.teacher?.school_level || genLevel.v;
  const save = async (what: string, path: string, fields: any) => { setBusy(what); await run(`${G}/teachers/${id}/${path}`, { gen_level: lv, ...fields }); setBusy(''); };
  return (
    <PageView p={p}>{() => {
      if (!f) return null;
      const w = canWrite(d);
      const ppd = d.periods_per_day || 8;
      const dirtyS = [...subs].sort().join() !== [...(d.assigned_ids || [])].sort().join();
      const dirtyA = [...off].sort().join() !== [...(d.unavailable || [])].sort().join();
      return (
        <>
          <Head title={d.teacher.name} sub={`Generator teacher · ${lv.toUpperCase()}`}
            right={<ActionMenu items={[w && { icon: 'trash-outline', label: 'Remove this teacher', danger: true, onPress: async () => {
              if (!(await confirm(`Remove ${d.teacher.name}?`, 'The generator will stop using this teacher and their assignments.', 'Remove'))) return;
              const r = await run(`${G}/teachers/${id}/delete`, { gen_level: lv }); if (r) navigation.goBack();
            } }]} />} />
          {banner}
          <View style={s.card}>
            <TeacherForm f={f} setF={setF} />
            <Select label="Login account (to see their own timetable)" value={f.user_id ?? ''} blank="Not linked"
              options={(d.users || []).map((u: any) => ({ value: u.id, label: u.id === d.suggested_user_id ? `${u.label} (name matches)` : u.label }))} onChange={(v) => setF({ ...f, user_id: v })} />
            {w ? <Button title="Save details" busy={busy === 'd'} disabled={!f.name?.trim()} onPress={() => save('d', 'update', { ...teacherFields(f), user_id: f.user_id || '' })} style={{ marginTop: 8 }} /> : null}
          </View>
          <View style={s.card}>
            <Text style={s.section}>SUBJECTS THEY CAN TEACH ({subs.length})</Text>
            <Chips items={(d.all_subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} value={subs} onChange={w ? setSubs : () => {}} />
            {w && dirtyS ? <Button title="Save subjects" busy={busy === 's'} onPress={() => save('s', 'subjects', { 'subject_ids[]': subs.map(String) })} /> : null}
          </View>
          <View style={s.card}>
            <Text style={s.section}>PERIODS THEY CAN'T TEACH</Text>
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>Tap a period to block it (red). The generator never puts them in a blocked period.</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false}>
              <View>
                <View style={{ flexDirection: 'row' }}>
                  <View style={{ width: 40 }} />
                  {Array.from({ length: ppd }).map((_, i) => <Text key={i} style={{ width: 32, textAlign: 'center', color: C.muted, fontSize: 12 }}>{i + 1}</Text>)}
                </View>
                {DAYS.map((dn, di) => (
                  <View key={dn} style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4 }}>
                    <Pressable onPress={() => { if (!w) return; const keys = Array.from({ length: ppd }).map((_, i) => `${di}_${i + 1}`); const allOff = keys.every((k) => off.includes(k)); setOff(allOff ? off.filter((k) => !keys.includes(k)) : [...new Set([...off, ...keys])]); }}>
                      <Text style={{ width: 40, fontWeight: '700', color: C.slate }}>{dn}</Text>
                    </Pressable>
                    {Array.from({ length: ppd }).map((_, i) => {
                      const k = `${di}_${i + 1}`; const no = off.includes(k);
                      return (
                        <Pressable key={k} disabled={!w} accessibilityLabel={`${dn} period ${i + 1} ${no ? 'blocked' : 'free'}`}
                          onPress={() => setOff(no ? off.filter((x) => x !== k) : [...off, k])}
                          style={{ width: 29, height: 30, marginHorizontal: 1.5, borderRadius: 8, backgroundColor: tbg(no ? '#fecaca' : '#ecfdf5'), borderWidth: 1, borderColor: tbd(no ? '#f87171' : '#a7f3d0'), alignItems: 'center', justifyContent: 'center' }}>
                          <Icon name={no ? 'close' : 'checkmark'} size={14} color={tfg(no ? C.bad : C.good)} />
                        </Pressable>
                      );
                    })}
                  </View>
                ))}
              </View>
            </ScrollView>
            <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>{off.length} blocked · tap a day name to block or free the whole day</Text>
            {w && dirtyA ? <Button title="Save availability" busy={busy === 'a'} onPress={() => save('a', 'availability', { 'unavailable[]': off })} style={{ marginTop: 8 }} /> : null}
          </View>
        </>
      );
    }}</PageView>
  );
}

/* --------------------------------------------------------- assignments */

const STATE: Record<string, [string, string, string]> = {
  ok: ['#ecfdf5', '#a7f3d0', C.good], gap: ['#fef2f2', '#fca5a5', C.bad], clash: ['#fffbeb', '#fcd34d', '#b45309'], none: ['#f8fafc', '#e2e8f0', C.faint],
};

export function GenAssignmentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/assignments`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  useRefocus(navigation, p.refresh);
  const [pick, setPick] = useState<any>(null);   // { row, arm } being assigned
  const [only, setOnly] = useState('all');
  const lv = d?.level || genLevel.v;
  return (
    <PageView p={p}>{() => {
      const classes: any[] = d.classes || [];
      const cid = d.current_class;
      const g = d.grids?.[String(cid)] || { arms: [], rows: [] };
      const cc = classes.find((c) => c.id === cid);
      const rows = (g.rows || []).filter((r: any) => only === 'all' || r.cells.some((c: any) => c.state === only));
      const w = canWrite(d);
      return (
        <>
          <Head title="Who teaches what" sub={`${lvName()} · every subject in every arm`}
            right={<ActionMenu items={[{ icon: 'people-outline', label: 'Generator teachers', onPress: () => navigation.navigate('GenTeachers', { url: gl(`${G}/teachers`, lv) }) },
              { icon: 'document-text-outline', label: 'Assignment summary', onPress: () => navigation.navigate('GenReports', { url: gl(`${G}/assignments/report`, lv) }) }]} />} />
          {banner}
          <Tiles hero items={[{ label: 'Covered', value: `${Math.max(0, (d.cells_total || 0) - (d.gaps_total || 0))}/${d.cells_total || 0}`, tone: d.gaps_total ? 'mid' : 'good' },
            { label: 'No teacher', value: d.gaps_total || 0, tone: d.gaps_total ? 'bad' : 'good' }, { label: 'Two teachers', value: d.clash_total || 0, tone: d.clash_total ? 'mid' : 'good' }]} />
          {!classes.length ? <Blank icon="school-outline" title="No classes yet" text="Set up the generator's classes first." /> : (
            <>
              <Select label="Class" value={cid} options={classes.map((c) => { const x = d.grids?.[String(c.id)] || {}; return { value: c.id, label: `${c.class_name}${x.gaps ? ` · ${x.gaps} without a teacher` : ''}${x.clashes ? ` · ${x.clashes} clash` : ''}` }; })}
                onChange={(v) => p.go({ class: v })} />
              <Seg value={only} onChange={setOnly} options={[{ value: 'all', label: 'All', count: g.rows?.length || 0 }, { value: 'gap', label: 'No teacher', count: g.gaps || 0 }, { value: 'clash', label: 'Two teachers', count: g.clashes || 0 }]} />
              {rows.map((r: any) => (
                <View key={r.subject.id} style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                    <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{r.subject.name}</Text>
                    {r.periods ? <Text style={{ color: C.muted, fontSize: 12 }}>{r.periods} a week</Text> : null}
                  </View>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                    {r.cells.map((c: any) => {
                      const [bg, bd, fg] = STATE[c.state] || STATE.none;
                      return (
                        <Pressable key={c.arm} disabled={!w} onPress={() => setPick({ row: r, cell: c })} accessibilityLabel={`${r.subject.name} ${c.arm}`}
                          style={{ minWidth: '47%', flexGrow: 1, padding: 10, borderRadius: 12, backgroundColor: tbg(bg), borderWidth: 1, borderColor: tbd(bd) }}>
                          <Text style={{ fontSize: 12, color: C.muted, fontWeight: '700' }}>{c.arm || 'All'}{c.periods ? ` · ${c.periods}` : ''}</Text>
                          <Text style={{ color: tfg(fg), fontWeight: '700', marginTop: 2 }} numberOfLines={2}>
                            {c.who.length ? [...new Set(c.who.map((a: any) => a.teacher_name))].join(' + ') : c.state === 'gap' ? 'No teacher' : 'Not taken'}
                          </Text>
                        </Pressable>
                      );
                    })}
                  </View>
                </View>
              ))}
              {!rows.length ? <Blank icon="checkmark-done-outline" title={only === 'all' ? 'No subjects' : 'Nothing here'} text={only === 'all' ? 'Set this class\'s subjects and periods first.' : 'Every arm in this class is fine.'} /> : null}
            </>
          )}
          <AssignSheet pick={pick} d={d} cc={cc} lv={lv} onClose={() => setPick(null)}
            onDone={async (url: string, fields: any) => { const r = await run(url, { gen_level: lv, return_class: cid, ...fields }); if (r) setPick(null); }} />
        </>
      );
    }}</PageView>
  );
}

function AssignSheet({ pick, d, cc, lv, onClose, onDone }: any) {
  const [tid, setTid] = useState<any>('');
  const [arms, setArms] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [q, setQ] = useState('');
  useEffect(() => { if (pick) { setTid(''); setArms(pick.cell.arm ? [pick.cell.arm] : []); setQ(''); } }, [pick]);
  const teachers = useMemo(() => {
    if (!pick) return [];
    const sid = pick.row.subject.id;
    return [...(d.teachers || [])].map((t: any) => ({ ...t, can: (d.teacher_subjects?.[String(t.id)] || []).includes(sid), load: d.load?.[String(t.id)] || 0 }))
      .sort((a: any, b: any) => (b.can - a.can) || (a.load - b.load) || a.name.localeCompare(b.name));
  }, [pick, d]);
  if (!pick) return null;
  const allArms: string[] = (d.grids?.[String(cc?.id)]?.arms || []).filter(Boolean);
  const list = teachers.filter((t: any) => !q.trim() || t.name.toLowerCase().includes(q.trim().toLowerCase()));
  return (
    <Sheet open={!!pick} title={`${pick.row.subject.name} · ${cc?.class_name || ''} ${pick.cell.arm || ''}`} onClose={onClose}>
      {pick.cell.who.length ? (
        <>
          <Text style={s.section}>TEACHING NOW</Text>
          {pick.cell.who.map((a: any) => (
            <View key={a.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{a.teacher_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12 }}>{a.arm_name ? `${a.arm_name} only` : 'All arms'}</Text>
              </View>
              <Button kind="ghost" title="Remove" onPress={async () => { if (await confirm(`Remove ${a.teacher_name}?`, a.arm_name ? `From ${pick.row.subject.name} in ${a.arm_name}.` : `From ${pick.row.subject.name} in every arm of ${cc?.class_name}.`, 'Remove')) onDone(`${G}/assignments/${a.id}/delete`, {}); }} />
            </View>
          ))}
        </>
      ) : null}
      <Text style={[s.section, { marginTop: 10 }]}>{pick.cell.who.length ? 'ADD ANOTHER TEACHER' : 'CHOOSE A TEACHER'}</Text>
      <Search value={q} onChange={setQ} placeholder="Find a teacher" />
      <View style={{ maxHeight: 260 }}>
        <ScrollView nestedScrollEnabled>
          {list.map((t: any) => (
            <Pressable key={t.id} onPress={() => setTid(t.id)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderBottomWidth: 1, borderColor: tbd('#f1f5f9') }}>
              <Icon name={tid === t.id ? 'radio-button-on' : 'radio-button-off'} size={20} color={tfg(tid === t.id ? C.brand : C.faint)} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ color: C.ink, fontWeight: tid === t.id ? '700' : '500' }}>{t.name}</Text>
                <Text style={{ color: tfg(t.load > t.max_periods_per_week ? C.bad : C.muted), fontSize: 12 }}>{t.load}/{t.max_periods_per_week} periods a week{t.can ? ' · teaches this subject' : ''}</Text>
              </View>
            </Pressable>
          ))}
        </ScrollView>
      </View>
      {allArms.length > 1 ? (
        <>
          <Text style={[s.section, { marginTop: 10 }]}>ARMS (NONE = ALL ARMS)</Text>
          <Chips items={allArms.map((a) => ({ value: a, label: a }))} value={arms} onChange={setArms} />
        </>
      ) : null}
      <Button title="Assign" busy={busy} disabled={!tid} onPress={async () => {
        setBusy(true);
        await onDone(`${G}/assignments/add`, { teacher_id: tid, subject_id: pick.row.subject.id, class_config_id: cc.id, 'arm_names[]': arms });
        setBusy(false);
      }} style={{ marginTop: 8 }} />
    </Sheet>
  );
}

/* ------------------------------------------------------------ subjects */

const CATS = ['core', 'science', 'arts', 'commercial', 'vocational'];
const cap = (x: string) => (x ? x[0].toUpperCase() + x.slice(1) : x);
const TIME = [{ value: 'any', label: 'Any time' }, { value: 'morning', label: 'Morning' }, { value: 'afternoon', label: 'Afternoon' }];
const n0 = (v: any, d = 0) => { const x = parseInt(String(v), 10); return isNaN(x) ? d : x; };
const on = (v: any) => (v ? true : undefined);

function Stepper({ label, value, onChange, min = 0, max = 20 }: { label: string; value: any; onChange: (v: number) => void; min?: number; max?: number }) {
  const v = n0(value, min);
  const b = (d: number) => (
    <Pressable accessibilityLabel={`${d > 0 ? 'More' : 'Fewer'} ${label}`} onPress={() => onChange(Math.min(max, Math.max(min, v + d)))}
      style={{ width: 34, height: 34, borderRadius: 10, borderWidth: 1, borderColor: C.line, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg('#fff') }}>
      <Icon name={d > 0 ? 'add' : 'remove'} size={18} color={C.brand} />
    </Pressable>
  );
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6 }}>
      <Text style={{ flex: 1, color: C.ink }}>{label}</Text>
      {b(-1)}<Text style={{ width: 40, textAlign: 'center', fontWeight: '800', color: C.ink, fontSize: 16 }}>{v}</Text>{b(1)}
    </View>
  );
}

export function GenSubjectsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/subjects`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [cfg, setCfg] = useState<Record<string, any>>({});
  const [ed, setEd] = useState<any>(null);       // periods etc. of one subject
  const [nm, setNm] = useState<any>(null);       // name / short name / category (new or edit)
  const [busy, setBusy] = useState(false);
  const lv = d?.level || genLevel.v;
  useEffect(() => {
    if (!d?.subjects_data) return;
    const m: Record<string, any> = {};
    d.subjects_data.forEach((x: any) => {
      const c = x.config || {};
      m[x.subject.id] = { periods: c.periods_per_week ?? 4, double: !!c.needs_double_period, double_count: c.double_period_count || 1, preferred: c.preferred_time || 'any',
        category: c.category || x.subject.category || 'core', not_first: !!c.not_first_period, not_last: !!c.not_last_period, set: !!x.config };
    });
    setCfg(m);
  }, [d]);
  const saveAll = async (next: Record<string, any>) => {
    const f: any = { gen_level: lv, 'subject_id[]': Object.keys(next) };
    Object.entries(next).forEach(([id, c]: any) => {
      f[`periods_${id}`] = c.periods; f[`preferred_${id}`] = c.preferred; f[`category_${id}`] = c.category;
      if (c.double) { f[`double_${id}`] = true; f[`double_count_${id}`] = c.double_count; }
      if (c.not_first) f[`not_first_${id}`] = true;
      if (c.not_last) f[`not_last_${id}`] = true;
    });
    setBusy(true); const r = await run(`${G}/subjects/save`, f); setBusy(false);
    return r;
  };
  return (
    <PageView p={p}>{() => {
      const list: any[] = d.subjects_data || [];
      const w = canWrite(d);
      const total = list.reduce((a, x) => a + n0(cfg[x.subject.id]?.periods), 0);
      return (
        <>
          <Head title="Generator subjects" sub={`${lvName()} · ${list.length} subjects · ${total} periods a week in all`}
            right={<ActionMenu items={[
              w && { icon: 'add-circle-outline', label: 'Add a subject', onPress: () => setNm({ name: '', short_name: '', category: 'core' }) },
              w && { icon: 'sync-outline', label: 'Bring in the school\'s subjects', onPress: async () => { if (await confirm('Bring in the school\'s subjects?', 'Adds any academic subject not yet in the generator. Nothing is removed or changed.', 'Bring in')) run(`${G}/subjects/sync`, { gen_level: lv }); } },
              { icon: 'layers-outline', label: 'Periods for each class', onPress: () => navigation.navigate('GenClassSubjects', { url: gl(`${G}/class-subjects`, lv) }) },
            ]} />} />
          {banner}
          <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>School-wide defaults. A class can change them under “Periods for each class”.</Text>
          {list.map((x) => {
            const c = cfg[x.subject.id] || {};
            const tags = [cap(c.category || ''), c.double ? `${c.double_count} double` : null, c.preferred !== 'any' ? `${c.preferred}s` : null, c.not_first ? 'not 1st period' : null, c.not_last ? 'not last period' : null].filter(Boolean);
            return (
              <Pressable key={x.subject.id} disabled={!w} onPress={() => setEd({ id: x.subject.id, name: x.subject.name, ...c })}
                style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderLeftWidth: 4, borderLeftColor: tbd(x.color || C.brand) }, pressed && { opacity: 0.7 }]}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{x.subject.name}{x.subject.short_name ? <Text style={{ color: C.muted, fontWeight: '400' }}>  {x.subject.short_name}</Text> : null}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{tags.join(' · ')}{!c.set ? ' · not set yet' : ''}</Text>
                </View>
                <View style={{ alignItems: 'flex-end' }}>
                  <Text style={{ fontSize: 20, fontWeight: '800', color: C.brand }}>{c.periods}</Text>
                  <Text style={{ color: C.muted, fontSize: 11 }}>a week</Text>
                </View>
              </Pressable>
            );
          })}
          {!list.length ? <Blank icon="book-outline" title="No subjects" text={w ? 'Add subjects, or bring in the school\'s subjects from the ⋯ menu.' : 'No generator subjects at this level.'} /> : null}
          <Sheet open={!!ed} title={ed?.name || ''} onClose={() => setEd(null)}>
            {ed ? (
              <>
                <Stepper label="Periods a week" value={ed.periods} min={0} max={15} onChange={(v) => setEd({ ...ed, periods: v })} />
                <Check label="Needs double periods" value={ed.double} onChange={(v) => setEd({ ...ed, double: v })} />
                {ed.double ? <Stepper label="Doubles a week" value={ed.double_count} min={1} max={Math.max(1, Math.floor(ed.periods / 2))} onChange={(v) => setEd({ ...ed, double_count: v })} /> : null}
                <Select label="Best time" value={ed.preferred} options={TIME} onChange={(v) => setEd({ ...ed, preferred: v })} />
                <Select label="Group" value={ed.category} options={CATS.map((c) => ({ value: c, label: cap(c) }))} onChange={(v) => setEd({ ...ed, category: v })} />
                <Check label="Never in the first period" value={ed.not_first} onChange={(v) => setEd({ ...ed, not_first: v })} />
                <Check label="Never in the last period" value={ed.not_last} onChange={(v) => setEd({ ...ed, not_last: v })} />
                <Button title="Save" busy={busy} onPress={async () => { const { id, name, ...rest } = ed; const r = await saveAll({ ...cfg, [id]: rest }); if (r) setEd(null); }} style={{ marginTop: 8 }} />
                <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                  <Button kind="ghost" title="Rename" style={{ flex: 1 }} onPress={() => { const x = list.find((y) => y.subject.id === ed.id)?.subject; setEd(null); setNm({ id: ed.id, name: x?.name || '', short_name: x?.short_name || '', category: x?.category || ed.category || 'core' }); }} />
                  <Button kind="danger" title="Remove" style={{ flex: 1 }} onPress={async () => { if (await confirm(`Remove ${ed.name}?`, 'The generator will stop timetabling this subject.', 'Remove')) { const r = await run(`${G}/subjects/${ed.id}/delete`, { gen_level: lv }); if (r) setEd(null); } }} />
                </View>
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!nm} title={nm?.id ? 'Rename subject' : 'New subject'} onClose={() => setNm(null)}>
            {nm ? (
              <>
                <Field label="Name" value={nm.name} onChangeText={(v) => setNm({ ...nm, name: v })} placeholder="e.g. Further Mathematics" />
                <Field label="Short name (for printed timetables)" value={nm.short_name} onChangeText={(v) => setNm({ ...nm, short_name: v })} placeholder="e.g. F/Maths" />
                <Select label="Group" value={nm.category} options={CATS.map((c) => ({ value: c, label: cap(c) }))} onChange={(v) => setNm({ ...nm, category: v })} />
                <Button title={nm.id ? 'Save' : 'Add subject'} busy={busy} disabled={!nm.name.trim()} onPress={async () => {
                  setBusy(true); const r = await run(nm.id ? `${G}/subjects/${nm.id}/edit` : `${G}/subjects/add`, { gen_level: lv, name: nm.name, short_name: nm.short_name, category: nm.category }); setBusy(false);
                  if (r) setNm(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------ class subjects */

export function GenClassSubjectsScreen({ navigation, route }: any) {
  const url = route.params?.url || gl(`${G}/class-subjects`);
  const m = /\/class-subjects\/(\d+)/.exec(url);
  const list = useSite(gl(`${G}/classes`));
  const p = useSite(m ? url : gl(`${G}/classes`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [rows, setRows] = useState<Record<string, any>>({});
  const [ed, setEd] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d?.subjects_data) { setRows({}); return; }
    const r: Record<string, any> = {};
    d.subjects_data.forEach((x: any) => { r[x.subject.id] = { ...x, name: x.subject.name, double_count: x.double_count || 1 }; });
    setRows(r);
  }, [d]);
  const classes: any[] = list.data?.classes || [];
  const cc = d?.class_config;
  const lv = cc?.school_level || list.data?.level || genLevel.v;
  const save = async (next: Record<string, any>) => {
    const f: any = { gen_level: lv, 'subject_id[]': Object.keys(next) };
    Object.entries(next).forEach(([id, c]: any) => {
      f[`periods_${id}`] = c.periods;
      if (c.is_enabled) f[`enabled_${id}`] = true;
      if (c.needs_double) { f[`double_${id}`] = true; f[`double_count_${id}`] = c.double_count; }
      ['not_first', 'not_last', 'avoid_morning', 'avoid_afternoon'].forEach((k) => { if (c[k === 'not_first' ? 'not_first_period' : k === 'not_last' ? 'not_last_period' : k]) f[`${k}_${id}`] = true; });
      f[`excluded_periods_${id}`] = c.excluded_periods || '';
    });
    setBusy(true); const r = await run(`${G}/class-subjects/${cc.id}/save`, f); setBusy(false); return r;
  };
  return (
    <PageView p={p}>{() => {
      const sub = Object.values(rows) as any[];
      const total = sub.filter((x) => x.is_enabled).reduce((a, x) => a + n0(x.periods), 0);
      const w = canWrite(d);
      return (
        <>
          <Head title="Periods for each class" sub={cc ? `${cc.class_name} · ${total} periods a week` : lvName()} />
          {banner}
          <Select label="Class" value={cc?.id ?? ''} blank="Choose a class" options={classes.map((c) => ({ value: c.id, label: c.class_name }))}
            onChange={(v) => p.goUrl(gl(`${G}/class-subjects/${v}`, lv))} />
          {!cc ? <Blank icon="layers-outline" title="Choose a class" text="Each class can take different subjects or a different number of periods from the school-wide defaults." /> : (
            <>
              {cc.has_streams ? (
                <Pressable onPress={() => navigation.navigate('GenStreamSubjects', { url: gl(`${G}/classes/${cc.id}/stream-subjects`, lv) })} style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
                  <Icon name="git-branch-outline" size={20} color={C.brand} style={{ marginRight: 10 }} />
                  <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>This class uses streams — set each stream's periods</Text>
                  <Icon name="chevron-forward" size={16} color={C.faint} />
                </Pressable>
              ) : null}
              {sub.map((x) => (
                <Pressable key={x.subject.id} disabled={!w} onPress={() => setEd({ ...x })}
                  style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 11, opacity: x.is_enabled ? 1 : 0.55 }, pressed && { opacity: 0.7 }]}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{x.name}{x.has_override ? <Text style={{ color: C.brand, fontSize: 11 }}>  this class</Text> : null}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.is_enabled ? [x.needs_double ? `${x.double_count} double` : null, x.not_first_period || x.global_not_first ? 'not 1st' : null, x.not_last_period || x.global_not_last ? 'not last' : null,
                      x.avoid_morning ? 'not mornings' : null, x.avoid_afternoon ? 'not afternoons' : null, x.excluded_periods ? `never period ${x.excluded_periods}` : null].filter(Boolean).join(' · ') || 'Default placement' : 'Not taken by this class'}</Text>
                  </View>
                  <Text style={{ fontSize: 20, fontWeight: '800', color: tfg(x.is_enabled ? C.brand : C.faint) }}>{x.is_enabled ? x.periods : '—'}</Text>
                </Pressable>
              ))}
            </>
          )}
          <Sheet open={!!ed} title={ed ? `${ed.name} · ${cc?.class_name}` : ''} onClose={() => setEd(null)}>
            {ed ? (
              <>
                <Check label="This class takes it" value={!!ed.is_enabled} onChange={(v) => setEd({ ...ed, is_enabled: v })} />
                {ed.is_enabled ? (
                  <>
                    <Stepper label="Periods a week" value={ed.periods} max={15} onChange={(v) => setEd({ ...ed, periods: v })} />
                    <Check label="Needs double periods" value={!!ed.needs_double} onChange={(v) => setEd({ ...ed, needs_double: v })} />
                    {ed.needs_double ? <Stepper label="Doubles a week" value={ed.double_count} min={1} max={Math.max(1, Math.floor(ed.periods / 2))} onChange={(v) => setEd({ ...ed, double_count: v })} /> : null}
                    <Check label="Never in the first period" sub={ed.global_not_first ? 'Already set school-wide' : undefined} value={!!ed.not_first_period} onChange={(v) => setEd({ ...ed, not_first_period: v })} />
                    <Check label="Never in the last period" sub={ed.global_not_last ? 'Already set school-wide' : undefined} value={!!ed.not_last_period} onChange={(v) => setEd({ ...ed, not_last_period: v })} />
                    <Check label="Not in the morning" value={!!ed.avoid_morning} onChange={(v) => setEd({ ...ed, avoid_morning: v })} />
                    <Check label="Not in the afternoon" value={!!ed.avoid_afternoon} onChange={(v) => setEd({ ...ed, avoid_afternoon: v })} />
                    <Field label="Never these periods (e.g. 3,5)" value={ed.excluded_periods || ''} onChangeText={(v) => setEd({ ...ed, excluded_periods: v })} keyboardType="numbers-and-punctuation" />
                  </>
                ) : null}
                <Button title="Save" busy={busy} onPress={async () => { const r = await save({ ...rows, [ed.subject.id]: ed }); if (r) setEd(null); }} style={{ marginTop: 8 }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function GenStreamSubjectsScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [st, setSt] = useState<Record<string, any[]>>({});
  const [busy, setBusy] = useState('');
  useEffect(() => {
    if (!d?.streams_data) return;
    const m: Record<string, any[]> = {};
    d.streams_data.forEach((x: any) => { m[x.stream.id] = x.subjects.map((y: any) => ({ ...y, double_count: y.double_count || 1 })); });
    setSt(m);
  }, [d]);
  const cc = d?.class_config;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Stream periods" sub={`${cc?.class_name} · up to ${d.weekly_capacity} periods a week`} />
        {banner}
        {(d.streams_data || []).map((x: any) => {
          const subs = st[x.stream.id] || [];
          const tot = subs.filter((y) => y.is_enabled).reduce((a, y) => a + n0(y.periods), 0);
          const upd = (i: number, k: string, v: any) => setSt({ ...st, [x.stream.id]: subs.map((y, j) => (j === i ? { ...y, [k]: v } : y)) });
          return (
            <View key={x.stream.id} style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                <Text style={{ flex: 1, fontWeight: '800', color: C.ink, fontSize: 16 }}>{x.stream.name}</Text>
                <Text style={{ fontWeight: '700', color: tfg(tot > d.weekly_capacity ? C.bad : C.good) }}>{tot}/{d.weekly_capacity}</Text>
              </View>
              {subs.map((y, i) => (
                <View key={y.id} style={{ borderTopWidth: 1, borderColor: tbd('#f1f5f9'), paddingVertical: 4 }}>
                  <Check label={y.name} sub={`school default ${y.global_periods}${y.stream_periods != null ? ` · stream ${y.stream_periods}` : ''}`} value={!!y.is_enabled} onChange={(v) => upd(i, 'is_enabled', v)} />
                  {y.is_enabled ? (
                    <>
                      <Stepper label="Periods a week" value={y.periods} max={15} onChange={(v) => upd(i, 'periods', v)} />
                      <Check label="Double periods" value={!!y.needs_double} onChange={(v) => upd(i, 'needs_double', v)} />
                      {y.needs_double ? <Stepper label="Doubles a week" value={y.double_count} min={1} max={Math.max(1, Math.floor(y.periods / 2))} onChange={(v) => upd(i, 'double_count', v)} /> : null}
                    </>
                  ) : null}
                </View>
              ))}
              {canWrite(d) ? <Button title={`Save ${x.stream.name}`} busy={busy === String(x.stream.id)} onPress={async () => {
                const f: any = { gen_level: cc.school_level, stream_id: x.stream.id, 'subject_ids[]': subs.map((y) => String(y.id)) };
                subs.forEach((y) => { f[`periods_${y.id}`] = y.periods; f[`enabled_${y.id}`] = y.is_enabled ? '1' : '0'; if (y.needs_double) { f[`double_${y.id}`] = '1'; f[`double_count_${y.id}`] = y.double_count; } });
                setBusy(String(x.stream.id)); await run(`${G}/classes/${cc.id}/stream-subjects/save`, f); setBusy('');
              }} style={{ marginTop: 8 }} /> : null}
            </View>
          );
        })}
        {!d.streams_data?.length ? <Blank icon="git-branch-outline" title="No streams on this class" text="Give the class's arms a stream first (Classes)." /> : null}
      </>
    )}</PageView>
  );
}

/* ------------------------------------------------- classes and streams */

export function GenClassesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/classes`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  useRefocus(navigation, p.refresh);
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const lv = d?.level || genLevel.v;
  return (
    <PageView p={p}>{() => {
      const w = canWrite(d);
      return (
        <>
          <Head title="Generator classes" sub={`${lvName()} · the classes and arms to timetable`}
            right={<ActionMenu items={[w && { icon: 'add-circle-outline', label: 'Add a class', onPress: () => setF({ class_name: '', arm_names: '', has_streams: false, require_free_first_period: false }) },
              { icon: 'git-branch-outline', label: 'Streams', onPress: () => navigation.navigate('GenStreams', { url: gl(`${G}/streams`, lv) }) }]} />} />
          {banner}
          {(d.classes || []).map((c: any) => (
            <Pressable key={c.id} onPress={() => navigation.navigate('GenClass', { url: gl(`${G}/classes/${c.id}`, lv) })}
              style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{c.class_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{[c.arm_names ? c.arm_names.split(',').join(' · ') : `${c.num_arms} arm(s)`, c.has_streams ? 'streams' : null, c.require_free_first_period ? 'free 1st period' : null].filter(Boolean).join(' · ')}</Text>
              </View>
              <Icon name="chevron-forward" size={16} color={C.faint} />
            </Pressable>
          ))}
          {!d.classes?.length ? <Blank icon="school-outline" title="No classes" text="Add each class (e.g. SSS1) and its arms." /> : null}
          <Sheet open={!!f} title="New class" onClose={() => setF(null)}>
            {f ? (
              <>
                <ClassForm f={f} setF={setF} />
                <Button title="Add class" busy={busy} disabled={!f.class_name.trim()} onPress={async () => {
                  setBusy(true); const r = await run(`${G}/classes/add`, { gen_level: lv, class_name: f.class_name, arm_names: f.arm_names, has_streams: on(f.has_streams), require_free_first_period: on(f.require_free_first_period) }); setBusy(false);
                  if (r) setF(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

function ClassForm({ f, setF }: { f: any; setF: (f: any) => void }) {
  return (
    <>
      <Field label="Class name" value={f.class_name} onChangeText={(v) => setF({ ...f, class_name: v })} placeholder="e.g. SSS1" />
      <Field label="Arms, separated by commas" value={f.arm_names || ''} onChangeText={(v) => setF({ ...f, arm_names: v })} placeholder="e.g. Gold, Blue, Green" />
      <Check label="Arms follow different streams" sub="e.g. Science, Arts, Commercial" value={!!f.has_streams} onChange={(v) => setF({ ...f, has_streams: v })} />
      <Check label="Keep the first period free" value={!!f.require_free_first_period} onChange={(v) => setF({ ...f, require_free_first_period: v })} />
    </>
  );
}

export function GenClassScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [f, setF] = useState<any>(null);
  const [arms, setArms] = useState<Record<string, any>>({});
  const [busy, setBusy] = useState('');
  useEffect(() => {
    if (!d?.class_config) return;
    setF({ ...d.class_config, arm_names: d.class_config.arm_names || '' });
    const a: Record<string, any> = {};
    Object.entries(d.arm_streams || {}).forEach(([k, v]: any) => { a[k] = v?.stream_id ?? ''; });
    setArms(a);
  }, [d]);
  const cc = d?.class_config; const lv = cc?.school_level || genLevel.v;
  return (
    <PageView p={p}>{() => {
      if (!f) return null;
      const w = canWrite(d);
      const armList = (cc.arm_names || '').split(',').map((x: string) => x.trim()).filter(Boolean);
      return (
        <>
          <Head title={cc.class_name} sub="Generator class"
            right={<ActionMenu items={[
              { icon: 'list-outline', label: 'Subjects and periods', onPress: () => navigation.navigate('GenClassSubjects', { url: gl(`${G}/class-subjects/${cc.id}`, lv) }) },
              cc.has_streams && { icon: 'git-branch-outline', label: 'Stream periods', onPress: () => navigation.navigate('GenStreamSubjects', { url: gl(`${G}/classes/${cc.id}/stream-subjects`, lv) }) },
              w && { icon: 'trash-outline', label: 'Remove this class', danger: true, onPress: async () => { if (await confirm(`Remove ${cc.class_name}?`, 'The generator will stop timetabling this class.', 'Remove')) { const r = await run(`${G}/classes/${cc.id}/delete`, { gen_level: lv }); if (r) navigation.goBack(); } } },
            ]} />} />
          {banner}
          <View style={s.card}>
            <ClassForm f={f} setF={setF} />
            {w ? <Button title="Save" busy={busy === 'c'} disabled={!f.class_name?.trim()} onPress={async () => {
              setBusy('c'); await run(`${G}/classes/${cc.id}/update`, { gen_level: lv, class_name: f.class_name, arm_names: f.arm_names, has_streams: on(f.has_streams), require_free_first_period: on(f.require_free_first_period) }); setBusy('');
            }} /> : null}
          </View>
          {cc.has_streams ? (
            <View style={s.card}>
              <Text style={s.section}>STREAM FOR EACH ARM</Text>
              {!d.streams?.length ? <Text style={{ color: C.muted, marginTop: 6 }}>Add streams first (Classes ⋯ Streams).</Text> : armList.map((a: string) => (
                <Select key={a} label={a} value={arms[a] ?? ''} blank="No stream" options={(d.streams || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setArms({ ...arms, [a]: v })} />
              ))}
              {w && d.streams?.length ? <Button title="Save streams" busy={busy === 's'} onPress={async () => {
                const fl: any = { gen_level: lv }; armList.forEach((a: string) => { fl[`stream_${a}`] = arms[a] ?? ''; });
                setBusy('s'); await run(`${G}/classes/${cc.id}/arm-streams`, fl); setBusy('');
              }} style={{ marginTop: 8 }} /> : null}
            </View>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

export function GenStreamsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/streams`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  useRefocus(navigation, p.refresh);
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const lv = d?.level || genLevel.v;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Streams" sub={`${lvName()} · e.g. Science, Arts, Commercial`}
          right={<ActionMenu items={[canWrite(d) && { icon: 'add-circle-outline', label: 'Add a stream', onPress: () => setF({ name: '', short_name: '', description: '' }) }]} />} />
        {banner}
        {(d.streams || []).map((x: any) => (
          <Pressable key={x.id} onPress={() => navigation.navigate('GenStream', { url: gl(`${G}/streams/${x.id}`, lv) })}
            style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
            <View style={{ flex: 1 }}>
              <Text style={{ fontWeight: '700', color: C.ink }}>{x.name}{x.short_name ? <Text style={{ color: C.muted, fontWeight: '400' }}>  {x.short_name}</Text> : null}</Text>
              {x.description ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.description}</Text> : null}
            </View>
            <Icon name="chevron-forward" size={16} color={C.faint} />
          </Pressable>
        ))}
        {!d.streams?.length ? <Blank icon="git-branch-outline" title="No streams" text="Streams are only needed when arms of a class take different subjects." /> : null}
        <Sheet open={!!f} title="New stream" onClose={() => setF(null)}>
          {f ? (
            <>
              <StreamForm f={f} setF={setF} />
              <Button title="Add stream" busy={busy} disabled={!f.name.trim()} onPress={async () => {
                setBusy(true); const r = await run(`${G}/streams/add`, { gen_level: lv, ...f }); setBusy(false);
                if (r) { setF(null); const m = /\/streams\/(\d+)/.exec(r.redirect || ''); if (m) navigation.navigate('GenStream', { url: gl(`${G}/streams/${m[1]}`, lv) }); }
              }} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

function StreamForm({ f, setF }: { f: any; setF: (f: any) => void }) {
  return (
    <>
      <Field label="Name" value={f.name} onChangeText={(v) => setF({ ...f, name: v })} placeholder="e.g. Science" />
      <Field label="Short name" value={f.short_name || ''} onChangeText={(v) => setF({ ...f, short_name: v })} placeholder="e.g. SCI" />
      <Field label="Description" value={f.description || ''} onChangeText={(v) => setF({ ...f, description: v })} />
    </>
  );
}

export function GenStreamScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [f, setF] = useState<any>(null);
  const [sel, setSel] = useState<Record<string, any>>({});
  const [busy, setBusy] = useState('');
  useEffect(() => {
    if (!d?.stream) return;
    setF({ name: d.stream.name, short_name: d.stream.short_name || '', description: d.stream.description || '' });
    const m: Record<string, any> = {};
    Object.entries(d.assigned || {}).forEach(([sid, a]: any) => { m[sid] = { compulsory: !!a.is_compulsory, periods: a.periods_per_week ?? '', double: !!a.needs_double_period, double_count: a.double_period_count || 1 }; });
    setSel(m);
  }, [d]);
  const lv = d?.stream?.school_level || genLevel.v;
  return (
    <PageView p={p}>{() => {
      if (!f) return null;
      const w = canWrite(d);
      return (
        <>
          <Head title={d.stream.name} sub="Stream"
            right={<ActionMenu items={[w && { icon: 'trash-outline', label: 'Remove this stream', danger: true, onPress: async () => { if (await confirm(`Remove ${d.stream.name}?`, 'Arms using it will no longer follow a stream.', 'Remove')) { const r = await run(`${G}/streams/${d.stream.id}/delete`, { gen_level: lv }); if (r) navigation.goBack(); } } }]} />} />
          {banner}
          <View style={s.card}>
            <StreamForm f={f} setF={setF} />
            {w ? <Button title="Save" busy={busy === 'd'} disabled={!f.name.trim()} onPress={async () => { setBusy('d'); await run(`${G}/streams/${d.stream.id}/update`, { gen_level: lv, ...f }); setBusy(''); }} /> : null}
          </View>
          <View style={s.card}>
            <Text style={s.section}>SUBJECTS IN THIS STREAM ({Object.keys(sel).length})</Text>
            <Text style={{ color: C.muted, fontSize: 12.5, marginVertical: 4 }}>Leave periods blank to use the school default.</Text>
            {(d.all_subjects || []).map((x: any) => {
              const v = sel[x.id]; const def = d.global_configs?.[String(x.id)]?.periods_per_week;
              const set = (k: string, val: any) => setSel({ ...sel, [x.id]: { ...v, [k]: val } });
              return (
                <View key={x.id} style={{ borderTopWidth: 1, borderColor: tbd('#f1f5f9'), paddingVertical: 2 }}>
                  <Check label={x.name} sub={def != null ? `school default ${def} a week` : undefined} value={!!v}
                    onChange={(c) => { const n = { ...sel }; if (c) n[x.id] = { compulsory: false, periods: '', double: false, double_count: 1 }; else delete n[x.id]; setSel(n); }} />
                  {v ? (
                    <View style={{ paddingLeft: 30 }}>
                      <Check label="Everyone in the stream takes it" value={v.compulsory} onChange={(c) => set('compulsory', c)} />
                      <Field label="Periods a week" value={String(v.periods ?? '')} onChangeText={(t) => set('periods', t)} keyboardType="number-pad" placeholder={def != null ? `${def}` : '—'} />
                      <Check label="Double periods" value={v.double} onChange={(c) => set('double', c)} />
                      {v.double ? <Stepper label="Doubles a week" value={v.double_count} min={1} max={6} onChange={(n) => set('double_count', n)} /> : null}
                    </View>
                  ) : null}
                </View>
              );
            })}
            {w ? <Button title="Save subjects" busy={busy === 's'} onPress={async () => {
              const fl: any = { gen_level: lv, 'subject_ids[]': Object.keys(sel), 'compulsory_ids[]': Object.keys(sel).filter((k) => sel[k].compulsory) };
              Object.entries(sel).forEach(([k, v]: any) => { fl[`periods_${k}`] = v.periods ?? ''; if (v.double) { fl[`double_${k}`] = '1'; fl[`double_count_${k}`] = v.double_count; } });
              setBusy('s'); await run(`${G}/streams/${d.stream.id}/subjects`, fl); setBusy('');
            }} style={{ marginTop: 8 }} /> : null}
          </View>
        </>
      );
    }}</PageView>
  );
}

/* --------------------------------------------------------------- rooms */

const ROOM = [{ value: 'classroom', label: 'Classroom' }, { value: 'lab', label: 'Laboratory' }, { value: 'hall', label: 'Hall' }, { value: 'field', label: 'Field / court' }, { value: 'other', label: 'Other' }];

export function GenRoomsScreen({ route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/rooms`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  return (
    <PageView p={p}>{() => {
      const w = canWrite(d);
      return (
        <>
          <Head title="Rooms" sub="Labs, halls and other shared rooms"
            right={<ActionMenu items={[w && { icon: 'add-circle-outline', label: 'Add a room', onPress: () => setF({ name: '', short_name: '', room_type: 'classroom', capacity: '' }) }]} />} />
          {banner}
          {(d.rooms || []).map((r: any) => (
            <View key={r.id} style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }]}>
              <Icon name={r.room_type === 'lab' ? 'flask-outline' : r.room_type === 'hall' ? 'business-outline' : r.room_type === 'field' ? 'football-outline' : 'easel-outline'} size={20} color={C.brand} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{r.name}{r.short_name ? <Text style={{ color: C.muted, fontWeight: '400' }}>  {r.short_name}</Text> : null}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{[ROOM.find((x) => x.value === r.room_type)?.label || r.room_type, r.capacity ? `${r.capacity} seats` : null].filter(Boolean).join(' · ')}</Text>
              </View>
              {w ? <Pressable hitSlop={8} accessibilityLabel={`Remove ${r.name}`} onPress={async () => { if (await confirm(`Remove ${r.name}?`, 'It will no longer be offered to the generator.', 'Remove')) run(`${G}/rooms/${r.id}/delete`); }}>
                <Icon name="trash-outline" size={18} color={C.bad} /></Pressable> : null}
            </View>
          ))}
          {!d.rooms?.length ? <Blank icon="business-outline" title="No rooms" text="Rooms are optional — add them if subjects share a lab or hall." /> : null}
          <Sheet open={!!f} title="New room" onClose={() => setF(null)}>
            {f ? (
              <>
                <Field label="Name" value={f.name} onChangeText={(v) => setF({ ...f, name: v })} placeholder="e.g. Chemistry Lab" />
                <Field label="Short name" value={f.short_name} onChangeText={(v) => setF({ ...f, short_name: v })} />
                <Select label="Type" value={f.room_type} options={ROOM} onChange={(v) => setF({ ...f, room_type: v })} />
                <Field label="Seats" value={f.capacity} onChangeText={(v) => setF({ ...f, capacity: v })} keyboardType="number-pad" />
                <Button title="Add room" busy={busy} disabled={!f.name.trim()} onPress={async () => { setBusy(true); const r = await run(`${G}/rooms/add`, f); setBusy(false); if (r) setF(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* --------------------------------------------------- rules and settings */

const WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'];

export function GenRulesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/rules`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [f, setF] = useState<any>(null);
  const [subs, setSubs] = useState<number[]>([]);
  const [ov, setOv] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const lv = d?.level || genLevel.v;
  useEffect(() => {
    if (!d) return;
    const r = d.rules || {}; const g = (k: string, dv: string) => (r[k] ?? dv);
    const b = (k: string) => String(g(k, 'true')) === 'true';
    setF({ periods_per_day: n0(g('periods_per_day', '8'), 8), break_after_period: n0(g('break_after_period', '4'), 4), day_start: d.day_start_hhmm || '08:20',
      period_minutes: n0(g('period_minutes', '40'), 40), break_minutes: n0(g('break_minutes', '30'), 30), max_consecutive: n0(g('max_consecutive', '3'), 3),
      no_repeat_same_day: b('no_repeat_same_day'), distribute_evenly: b('distribute_evenly'), first_period_no_repeat: b('first_period_no_repeat'),
      day_separation_enabled: b('day_separation_enabled'), day_separation_auto_probe: b('day_separation_auto_probe'),
      day_separation_day_a: String(g('day_separation_day_a', '0')), day_separation_day_b: String(g('day_separation_day_b', '4')) });
    setSubs(d.day_separation_subject_ids || []);
  }, [d]);
  const set = (k: string) => (v: any) => setF({ ...f, [k]: v });
  return (
    <PageView p={p}>{() => {
      if (!f) return null;
      const w = canWrite(d);
      const subjName = (id: any) => (d.subjects || []).find((x: any) => x.id === id)?.name;
      return (
        <>
          <Head title="Timetable rules" sub={`${lvName()} · school day ends ${d.end_time || '–'}`}
            right={<ActionMenu items={[{ icon: 'shuffle-outline', label: 'Clash and placement rules', onPress: () => navigation.navigate('GenClashRules', { url: gl(`${G}/clash-rules`, lv) }) },
              { icon: 'settings-outline', label: 'Printing details', onPress: () => navigation.navigate('GenSettings', { url: gl(`${G}/settings`, lv) }) }]} />} />
          {banner}
          <View style={s.card}>
            <Text style={s.section}>THE SCHOOL DAY</Text>
            <Stepper label="Periods a day" value={f.periods_per_day} min={4} max={12} onChange={set('periods_per_day')} />
            <Stepper label="Break after period" value={f.break_after_period} min={1} max={11} onChange={set('break_after_period')} />
            <Field label="Day starts (HH:MM)" value={f.day_start} onChangeText={set('day_start')} placeholder="08:20" />
            <Stepper label="Period length (min)" value={f.period_minutes} min={20} max={120} onChange={set('period_minutes')} />
            <Stepper label="Break length (min)" value={f.break_minutes} min={0} max={120} onChange={set('break_minutes')} />
          </View>
          <View style={s.card}>
            <Text style={s.section}>SPREADING SUBJECTS</Text>
            <Check label="A subject at most once a day" sub="Except planned double periods" value={f.no_repeat_same_day} onChange={set('no_repeat_same_day')} />
            <Check label="Spread each subject across the week" value={f.distribute_evenly} onChange={set('distribute_evenly')} />
            <Check label="Different first-period subject each day" value={f.first_period_no_repeat} onChange={set('first_period_no_repeat')} />
            <Stepper label="Most periods in a row for a teacher" value={f.max_consecutive} min={1} max={6} onChange={set('max_consecutive')} />
          </View>
          <View style={s.card}>
            <Text style={s.section}>TWO DAYS APART</Text>
            <Check label="Keep chosen subjects off two days" sub="A subject on one of these days isn't on the other" value={f.day_separation_enabled} onChange={set('day_separation_enabled')} />
            {f.day_separation_enabled ? (
              <>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Select style={{ flex: 1 }} label="Day A" value={f.day_separation_day_a} options={WEEKDAYS.map((x, i) => ({ value: String(i), label: x }))} onChange={set('day_separation_day_a')} />
                  <Select style={{ flex: 1 }} label="Day B" value={f.day_separation_day_b} options={WEEKDAYS.map((x, i) => ({ value: String(i), label: x }))} onChange={set('day_separation_day_b')} />
                </View>
                <Text style={[s.section, { marginTop: 8 }]}>FOR THESE SUBJECTS ({subs.length})</Text>
                <Chips items={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} value={subs} onChange={setSubs} />
                <Check label="Relax it automatically if no timetable fits" value={f.day_separation_auto_probe} onChange={set('day_separation_auto_probe')} />
              </>
            ) : null}
          </View>
          {w ? <Button title="Save rules" busy={busy === 'r'} disabled={f.day_separation_enabled && f.day_separation_day_a === f.day_separation_day_b} onPress={async () => {
            const fl: any = { gen_level: lv, periods_per_day: f.periods_per_day, break_after_period: f.break_after_period, day_start: f.day_start, period_minutes: f.period_minutes,
              break_minutes: f.break_minutes, max_consecutive: f.max_consecutive, day_separation_day_a: f.day_separation_day_a, day_separation_day_b: f.day_separation_day_b, 'day_separation_subjects[]': subs.map(String) };
            ['no_repeat_same_day', 'distribute_evenly', 'first_period_no_repeat', 'day_separation_enabled', 'day_separation_auto_probe'].forEach((k) => { if (f[k]) fl[k] = true; });
            setBusy('r'); await run(`${G}/rules/save`, fl); setBusy('');
          }} style={{ marginBottom: 12 }} /> : null}
          {f.day_separation_enabled ? (
            <View style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={[s.section, { flex: 1 }]}>CLASS EXCEPTIONS</Text>
                {w ? <Pressable onPress={() => setOv({ subject_id: d.subjects?.[0]?.id, class_id: d.classes?.[0]?.id, choice: 'exempt' })}><Text style={{ color: C.brand, fontWeight: '700' }}>Add</Text></Pressable> : null}
              </View>
              {(d.day_separation_class_overrides || []).map((o: any) => (
                <View key={`${o.subject_id}-${o.class_config_id}`} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: 1, borderColor: tbd('#f1f5f9') }}>
                  <Text style={{ flex: 1, color: C.ink }}>{o.subject_name} · {o.class_name}</Text>
                  <Badge text={o.exempt ? 'Off' : 'On'} tint={o.exempt ? 'slate' : 'green'} />
                  {w ? <Pressable hitSlop={8} style={{ marginLeft: 10 }} accessibilityLabel={`Clear ${o.subject_name} ${o.class_name}`} onPress={() => run(`${G}/rules/day-separation-class-override`, { gen_level: lv, subject_id: o.subject_id, class_id: o.class_config_id, choice: 'inherit' })}>
                    <Icon name="close-circle-outline" size={20} color={C.muted} /></Pressable> : null}
                </View>
              ))}
              {!d.day_separation_class_overrides?.length ? <Text style={{ color: C.muted, marginTop: 6 }}>None — every class follows the subject choice above.</Text> : null}
            </View>
          ) : null}
          <Sheet open={!!ov} title="Class exception" onClose={() => setOv(null)}>
            {ov ? (
              <>
                <Select label="Subject" value={ov.subject_id} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => setOv({ ...ov, subject_id: v })} />
                <Select label="Class" value={ov.class_id} options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.class_name }))} onChange={(v) => setOv({ ...ov, class_id: v })} />
                <Seg value={ov.choice} onChange={(v) => setOv({ ...ov, choice: v })} options={[{ value: 'exempt', label: 'Off for this class' }, { value: 'include', label: 'On for this class' }]} />
                <Text style={{ color: C.muted, fontSize: 12.5, marginVertical: 6 }}>{subjName(ov.subject_id)} is {subs.includes(ov.subject_id) ? 'on' : 'off'} for other classes.</Text>
                <Button title="Save" busy={busy === 'o'} onPress={async () => { setBusy('o'); const r = await run(`${G}/rules/day-separation-class-override`, { gen_level: lv, ...ov }); setBusy(''); if (r) setOv(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function GenSettingsScreen({ route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/settings`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) setF({ school_name: d.school_name || '', school_address: d.school_address || '', academic_year: d.academic_year || '', term_name: d.term_name || '' }); }, [d]);
  return (
    <PageView p={p}>{() => {
      if (!f) return null;
      return (
        <>
          <Head title="Printing details" sub="Shown on printed and exported timetables" />
          {banner}
          <View style={s.card}>
            <Field label="School name" value={f.school_name} onChangeText={(v) => setF({ ...f, school_name: v })} placeholder="Leave blank to use the school's name" />
            <Field label="Address" value={f.school_address} onChangeText={(v) => setF({ ...f, school_address: v })} />
            <Select label="Academic year" value={f.academic_year} options={(d.sessions || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => setF({ ...f, academic_year: v })} />
            <Select label="Term" value={f.term_name} options={(d.terms || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => setF({ ...f, term_name: v })} />
          </View>
          {canWrite(d) ? <SaveBar text="Printing details"><Button title="Save" busy={busy} onPress={async () => { setBusy(true); await run(`${G}/settings/save`, f); setBusy(false); }} /></SaveBar> : null}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------- clash and placement rules */

const KINDS: { key: string; list: string; path: string; title: string; help: string; icon: any }[] = [
  { key: 'clash', list: 'clash_rules', path: 'clash-rules', title: 'Never at the same time', help: 'Two class subjects that must not share a period (e.g. a teacher shared across levels).', icon: 'close-circle-outline' },
  { key: 'combined', list: 'combined_rules', path: 'combined-rules', title: 'Taught together', help: 'A class follows another class\'s lesson with the same teacher.', icon: 'people-outline' },
  { key: 'cosched', list: 'coschedule_rules', path: 'coschedule-rules', title: 'Always at the same time', help: 'Two or more arms take their subjects in the same period.', icon: 'link-outline' },
  { key: 'daysep', list: 'day_separation_rules', path: 'day-separation-rules', title: 'Not on both days', help: 'A class subject is on one of two days, never both.', icon: 'calendar-outline' },
  { key: 'place', list: 'period_placement_rules', path: 'period-placement-rules', title: 'Period placement', help: 'Fix a subject to a period, or keep it in the morning, afternoon or a range.', icon: 'time-outline' },
];
const PLACE = [{ value: 'fixed', label: 'Always this period' }, { value: 'not_first', label: 'Never the first period' }, { value: 'not_last', label: 'Never the last period' },
  { value: 'morning_only', label: 'Mornings only (before break)' }, { value: 'afternoon_only', label: 'Afternoons only (after break)' }, { value: 'range', label: 'Only between two periods' }];

export function GenClashRulesScreen({ route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/clash-rules`));
  const ref = useSite(gl(`${G}/rules`));      // subjects and classes for the forms
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [add, setAdd] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const lv = ref.data?.level || genLevel.v;
  const subjects: any[] = ref.data?.subjects || [];
  const classes: any[] = ref.data?.classes || [];
  const sName = (id: any) => subjects.find((x) => x.id === id)?.name || `Subject ${id}`;
  const armsOf = (cn: string) => String(classes.find((c) => c.class_name === cn)?.arm_names || '').split(',').map((x) => x.trim()).filter(Boolean);
  const where = (cn?: string, an?: string) => [cn, an].filter(Boolean).join(' ') || 'every class';
  const describe = (k: string, r: any) => {
    if (k === 'clash') return `${sName(r.source_subject_id)} · ${where(r.source_class_name, r.source_arm_name)}  ≠  ${sName(r.target_subject_id)} · ${where(r.target_class_name, r.target_arm_name)}`;
    if (k === 'combined') return `${where(r.shadow_class_name, r.shadow_arm_name)} ${sName(r.shadow_subject_id)} joins ${where(r.teacher_class_name, r.teacher_arm_name)} ${sName(r.teacher_subject_id)}`;
    if (k === 'daysep') return `${sName(r.subject_id)} · ${where(r.class_name, r.arm_name)} · ${DAYS[r.day_a]} or ${DAYS[r.day_b]}`;
    if (k === 'place') return `${sName(r.subject_id)} · ${where(r.class_name, r.arm_name)} · ${PLACE.find((x) => x.value === r.rule_type)?.label || r.rule_type}${r.rule_type === 'fixed' ? ` ${r.period_value}` : r.rule_type === 'range' ? ` ${r.period_value}–${r.range_end}` : ''}`;
    return r.description || '';
  };
  const Slot = ({ pre, f, setF, needClass = true }: any) => (
    <>
      <Select label="Subject" value={f[`${pre}subject_id`] ?? ''} blank="Choose" options={subjects.map((x) => ({ value: x.id, label: x.name }))} onChange={(v) => setF({ ...f, [`${pre}subject_id`]: v })} />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Select style={{ flex: 1 }} label="Class" value={f[`${pre}class_name`] ?? ''} blank={needClass ? 'Choose' : 'Any class'} options={classes.map((c) => ({ value: c.class_name, label: c.class_name }))} onChange={(v) => setF({ ...f, [`${pre}class_name`]: v, [`${pre}arm_name`]: '' })} />
        <Select style={{ flex: 1 }} label="Arm" value={f[`${pre}arm_name`] ?? ''} blank="All arms" options={armsOf(f[`${pre}class_name`]).map((a) => ({ value: a, label: a }))} onChange={(v) => setF({ ...f, [`${pre}arm_name`]: v })} />
      </View>
    </>
  );
  const submit = async () => {
    const k = KINDS.find((x) => x.key === add.kind)!;
    const { kind, members, ...rest } = add;
    const f: any = { gen_level: lv, ...rest };
    if (kind === 'cosched') { f['member_subject_id[]'] = members.map((m: any) => String(m.subject_id ?? '')); f['member_class_name[]'] = members.map((m: any) => m.class_name || ''); f['member_arm_name[]'] = members.map((m: any) => m.arm_name || ''); }
    setBusy(true); const r = await run(`${G}/${k.path}/add`, f); setBusy(false);
    if (r && r.redirect && /clash-rules/.test(r.redirect)) setAdd(null);
  };
  return (
    <PageView p={p}>{() => {
      const w = canWrite(d);
      const total = KINDS.reduce((a, k) => a + (d[k.list]?.length || 0), 0);
      return (
        <>
          <Head title="Clash and placement rules" sub={`${total} rule(s) · they apply to both levels`}
            right={<ActionMenu items={w ? [{ heading: 'Add a rule' }, ...KINDS.map((k) => ({ icon: k.icon, label: k.title, onPress: () => setAdd({ kind: k.key, name: '', description: '', ...(k.key === 'cosched' ? { members: [{}, {}] } : {}), ...(k.key === 'daysep' ? { day_a: '0', day_b: '4' } : {}), ...(k.key === 'place' ? { rule_type: 'not_first' } : {}) }) }))] : []} />} />
          {banner}
          {KINDS.map((k) => {
            const rows: any[] = d[k.list] || [];
            return (
              <View key={k.key} style={s.card}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <Icon name={k.icon} size={18} color={C.brand} style={{ marginRight: 8 }} />
                  <Text style={{ flex: 1, fontWeight: '800', color: C.ink }}>{k.title}</Text>
                  <Text style={{ color: C.muted }}>{rows.length}</Text>
                </View>
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{k.help}</Text>
                {rows.map((r) => (
                  <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderColor: tbd('#f1f5f9'), marginTop: 6, opacity: r.is_active ? 1 : 0.5 }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{r.name}</Text>
                      <Text style={{ color: C.slate, fontSize: 12.5 }}>{describe(k.key, r)}</Text>
                    </View>
                    {w ? (
                      <>
                        <Pressable hitSlop={8} accessibilityLabel={`${r.is_active ? 'Pause' : 'Turn on'} ${r.name}`} onPress={() => run(`${G}/${k.path}/${r.id}/toggle`, { gen_level: lv })} style={{ marginLeft: 8 }}>
                          <Icon name={r.is_active ? 'pause-circle-outline' : 'play-circle-outline'} size={22} color={tfg(r.is_active ? C.slate : C.good)} />
                        </Pressable>
                        <Pressable hitSlop={8} accessibilityLabel={`Delete ${r.name}`} onPress={async () => { if (await confirm(`Delete ${r.name}?`, 'The generator will stop following this rule.', 'Delete')) run(`${G}/${k.path}/${r.id}/delete`, { gen_level: lv }); }} style={{ marginLeft: 10 }}>
                          <Icon name="trash-outline" size={19} color={C.bad} />
                        </Pressable>
                      </>
                    ) : null}
                  </View>
                ))}
              </View>
            );
          })}
          <Sheet open={!!add} title={KINDS.find((k) => k.key === add?.kind)?.title || ''} onClose={() => setAdd(null)}>
            {add ? (
              <>
                <Field label="Rule name" value={add.name} onChangeText={(v) => setAdd({ ...add, name: v })} placeholder="e.g. Mr Ojo's Physics" />
                {add.kind === 'clash' ? (<><Text style={s.section}>THIS</Text><Slot pre="source_" f={add} setF={setAdd} /><Text style={[s.section, { marginTop: 8 }]}>NEVER AT THE SAME TIME AS</Text><Slot pre="target_" f={add} setF={setAdd} needClass={false} /></>) : null}
                {add.kind === 'combined' ? (<><Text style={s.section}>THIS CLASS</Text><Slot pre="shadow_" f={add} setF={setAdd} /><Text style={[s.section, { marginTop: 8 }]}>JOINS THIS LESSON</Text><Slot pre="teacher_" f={add} setF={setAdd} /></>) : null}
                {add.kind === 'daysep' || add.kind === 'place' ? <Slot pre="" f={add} setF={setAdd} /> : null}
                {add.kind === 'daysep' ? (
                  <View style={{ flexDirection: 'row', gap: 8 }}>
                    <Select style={{ flex: 1 }} label="Day A" value={add.day_a} options={WEEKDAYS.map((x, i) => ({ value: String(i), label: x }))} onChange={(v) => setAdd({ ...add, day_a: v })} />
                    <Select style={{ flex: 1 }} label="Day B" value={add.day_b} options={WEEKDAYS.map((x, i) => ({ value: String(i), label: x }))} onChange={(v) => setAdd({ ...add, day_b: v })} />
                  </View>
                ) : null}
                {add.kind === 'place' ? (
                  <>
                    <Select label="Rule" value={add.rule_type} options={PLACE} onChange={(v) => setAdd({ ...add, rule_type: v })} />
                    {add.rule_type === 'fixed' || add.rule_type === 'range' ? (
                      <View style={{ flexDirection: 'row', gap: 8 }}>
                        <View style={{ flex: 1 }}><Field label={add.rule_type === 'range' ? 'From period' : 'Period'} value={add.period_value || ''} onChangeText={(v) => setAdd({ ...add, period_value: v })} keyboardType="number-pad" /></View>
                        {add.rule_type === 'range' ? <View style={{ flex: 1 }}><Field label="To period" value={add.range_end || ''} onChangeText={(v) => setAdd({ ...add, range_end: v })} keyboardType="number-pad" /></View> : null}
                      </View>
                    ) : null}
                  </>
                ) : null}
                {add.kind === 'cosched' ? (
                  <>
                    {add.members.map((m: any, i: number) => (
                      <View key={i} style={{ borderTopWidth: i ? 1 : 0, borderColor: tbd('#f1f5f9'), paddingTop: i ? 6 : 0 }}>
                        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <Text style={[s.section, { flex: 1 }]}>MEMBER {i + 1}</Text>
                          {add.members.length > 2 ? <Pressable onPress={() => setAdd({ ...add, members: add.members.filter((_: any, j: number) => j !== i) })}><Text style={{ color: C.bad }}>Remove</Text></Pressable> : null}
                        </View>
                        <Slot pre="" f={m} setF={(nm: any) => setAdd({ ...add, members: add.members.map((x: any, j: number) => (j === i ? nm : x)) })} />
                      </View>
                    ))}
                    <Button kind="ghost" title="Add a member" onPress={() => setAdd({ ...add, members: [...add.members, {}] })} />
                    <Text style={{ color: C.muted, fontSize: 12 }}>Each member needs a subject, class and arm.</Text>
                  </>
                ) : null}
                <Field label="Note (optional)" value={add.description} onChangeText={(v) => setAdd({ ...add, description: v })} />
                <Button title="Add rule" busy={busy} disabled={!add.name.trim()} onPress={submit} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}
