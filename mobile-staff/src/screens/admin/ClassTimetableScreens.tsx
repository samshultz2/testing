import React, { useMemo, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { confirm } from '../../confirm';
import { act, canWrite, download, openUrl, useSite } from '../../site';
import { ActionMenu, Blank, Head, PageView, SaveBar, Select, Sheet, TermClass, useNotice, LIST_CARD, KeyHero } from '../../kit';
import { Button, C, F, Field, Icon, s, Text } from '../../ui';
import { LIFT } from '../comms/NoticeCard';
import { HBars, Panel } from '../results/charts';
import { Pill, useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';

/* Class timetables: a class's week a day at a time (Now / Next on today),
 * periods per subject, free periods, the PDF (with or without teachers),
 * editing the grid a day at a time, copying a timetable to another class,
 * and backups (take one, restore, delete) — the website's Timetable pages. */

const HUES = ['#0f766e', '#2563eb', '#7c3aed', '#db2777', '#d97706', '#059669', '#4f46e5', '#0891b2', '#b45309', '#be123c', '#4d7c0f', '#6d28d9'];
export const hueOf = (id: any) => HUES[Math.abs(Number(id) || 0) % HUES.length];
const SHORT: Record<number, string> = { 0: 'Mon', 1: 'Tue', 2: 'Wed', 3: 'Thu', 4: 'Fri', 5: 'Sat', 6: 'Sun' };
const schoolDay = (clock: any) => clock && clock.weekday <= 4;
const nowSlot = (slots: any[], clock: any) => slots.find((x) => x.m0 != null && clock.minutes >= x.m0 && clock.minutes < x.m1);
const nextSlot = (slots: any[], clock: any) => slots.find((x) => x.m0 != null && x.m0 > clock.minutes && !x.is_break);
const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`;

/** Day tabs and that day's periods; today is lit with Now / Next. */
export function DayAgenda({ d, line }: { d: any; line: (e: any) => { title: string; sub?: string } }) {
  const today = schoolDay(d.clock) ? d.clock.weekday : 0;
  const [day, setDay] = useState<number>(today);
  const isToday = schoolDay(d.clock) && day === d.clock.weekday;
  const cur = isToday ? nowSlot(d.slots, d.clock) : null;
  const nxt = isToday ? nextSlot(d.slots, d.clock) : null;
  return (
    <>
      <View accessibilityRole="tablist" style={{ flexDirection: 'row', gap: 6, marginBottom: 10 }}>
        {(d.days || []).map(([n, name]: [number, string]) => {
          const c = d.slots.filter((x: any) => d.grid[`${n}_${x.id}`]).length;
          const on = day === n;
          const isT = schoolDay(d.clock) && n === d.clock.weekday;
          return (
            <Pressable key={n} accessibilityRole="tab" accessibilityState={{ selected: on }} accessibilityLabel={`${name}, ${plural(c, 'period')}`} onPress={() => setDay(n)}
              style={{ flex: 1, alignItems: 'center', paddingVertical: 9, borderRadius: 16, backgroundColor: on ? C.ink : C.card, borderWidth: isT && !on ? 1.5 : 0, borderColor: tbd('#a5b4fc') }}>
              <Text style={{ fontFamily: F.bold, color: on ? C.bg : C.ink }}>{SHORT[n] || name.slice(0, 3)}</Text>
              <Text style={{ fontSize: 11.5, color: on ? C.bg : C.muted, opacity: on ? 0.75 : 1 }}>{isT ? 'Today' : c}</Text>
            </Pressable>
          );
        })}
      </View>
      <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, paddingHorizontal: 14, paddingVertical: 4, marginBottom: 16, overflow: 'hidden' }]}>
        {d.slots.map((x: any, i: number) => {
          const top = { borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') };
          if (x.is_break) return (
            <View key={x.id} style={[{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }, top]}>
              <Text style={{ width: 62, color: C.faint, fontSize: 12.5 }}>{x.start}</Text>
              <Icon name="cafe-outline" size={15} color={C.faint} />
              <Text style={{ marginLeft: 6, color: C.muted, fontStyle: 'italic' }}>{x.name || 'Break'}</Text>
            </View>
          );
          const e = d.grid[`${day}_${x.id}`];
          const tag = cur && cur.id === x.id ? 'Now' : nxt && nxt.id === x.id ? 'Next' : null;
          const l = e ? line(e) : null;
          return (
            <View key={x.id} style={[{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, top, tag === 'Now' && { backgroundColor: tbg('#f0fdf4'), marginHorizontal: -14, paddingHorizontal: 14 }]}>
              <View style={{ width: 62 }}>
                <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 13 }}>{x.start}</Text>
                <Text style={{ color: C.faint, fontSize: 11.5 }}>{x.end}</Text>
              </View>
              <View style={{ width: 5, alignSelf: 'stretch', borderRadius: 3, marginRight: 12, backgroundColor: tbg(e ? hueOf(e.sid) : '#e2e8f0') }} />
              <View style={{ flex: 1 }}>
                <Text style={{ color: tfg(e ? C.ink : C.faint), fontFamily: e ? F.semi : undefined, fontSize: 15 }}>{l ? l.title : 'Free'}</Text>
                {l?.sub ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{l.sub}</Text> : null}
              </View>
              {tag ? <Pill text={tag} tint={tag === 'Now' ? 'green' : 'sky'} /> : null}
            </View>
          );
        })}
      </View>
    </>
  );
}

export function TtClassScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/timetable/');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const [copy, setCopy] = useState<any>(null);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const sel = d.selected_assignment;
      const st = d.stats || {};
      const legend: any[] = d.legend || [];
      const missing = legend.filter((l) => !l.periods);
      const edit = canWrite(d, 'class_edit');
      const free = (st.slots || 0) - (st.periods || 0);
      return (
        <>
          <Head title={sel ? sel.display_name : 'Class timetable'} sub={sel ? `${st.periods} of ${st.slots} periods filled · ${plural(st.teachers || 0, 'teacher')}` : 'Pick a class to see its week.'}
            right={<ActionMenu title="Timetable" items={[
              { icon: 'person-outline', label: 'My timetable', onPress: () => navigation.navigate('Timetable') },
              sel && edit && { icon: 'create-outline', label: 'Edit this timetable', onPress: () => navigation.navigate('TtEdit', { url: d.urls.edit }) },
              sel && edit && { icon: 'copy-outline', label: 'Copy to another class', onPress: () => setCopy({ to: '' }) },
              sel && { icon: 'document-outline', label: 'PDF', onPress: () => download(d.urls.pdf, `${sel.display_name} timetable`) },
              sel && { icon: 'people-outline', label: 'PDF with teachers', onPress: () => download(d.urls.pdf_teachers, `${sel.display_name} timetable`) },
              { icon: 'time-outline', label: 'Backups', onPress: () => navigation.navigate('TtBackups', { url: d.urls.backups }) },
            ]} />} />
          {banner}
          <TermClass d={d} go={p.go} termBlank />
          {!sel ? (
            <Blank icon={d.has_term ? 'hand-left-outline' : 'calendar-outline'} title={d.has_term ? (d.assignments?.length ? 'Pick a class' : 'No classes this term') : 'Pick a term'}
              text={d.has_term && !d.assignments?.length ? 'Open classes in Class setup first.' : undefined} />
          ) : (
            <>
              <KeyHero kicker="Periods filled" value={`${st.periods ?? 0}/${st.slots ?? 0}`} sub={sel.display_name}
                ring={st.slots ? ((st.periods || 0) / st.slots) * 100 : null} ringLabel="Filled"
                chips={[[legend.length, legend.length === 1 ? 'subject' : 'subjects'], [st.teachers || 0, st.teachers === 1 ? 'teacher' : 'teachers'], free > 0 ? [free, 'free'] : null]} />
              {!legend.length ? (
                <Panel icon="alert-circle-outline" title="Worth checking" tone="warn">
                  <Text style={{ color: C.ink }}>{sel.display_name} has no subjects set for this term, so there is nothing to timetable yet.</Text>
                  {d.urls.class_subjects ? <Button title="Set class subjects" kind="soft" style={{ marginTop: 10 }} onPress={() => openUrl(navigation, d.urls.class_subjects)} /> : null}
                </Panel>
              ) : (free > 0 || missing.length > 0) ? (
                <Panel icon="alert-circle-outline" title="Worth checking" tone="warn">
                  {free > 0 ? <Text style={{ color: C.ink }}>• {plural(free, 'free period')} in the week.</Text> : null}
                  {missing.length ? <Text style={{ color: C.ink, marginTop: 2 }}>• No periods for {missing.slice(0, 3).map((m) => m.name).join(', ')}{missing.length > 3 ? ` +${missing.length - 3} more` : ''}.</Text> : null}
                  {edit ? <Button title="Edit timetable" icon="create-outline" kind="soft" style={{ marginTop: 10 }} onPress={() => navigation.navigate('TtEdit', { url: d.urls.edit })} /> : null}
                </Panel>
              ) : null}
              <DayAgenda d={d} line={(e) => ({ title: e.name, sub: e.teacher || undefined })} />
              {legend.length ? (
                <Panel icon="bar-chart-outline" title="Periods per week">
                  <HBars rows={legend} max="auto" label={(l: any) => l.name} value={(l: any) => l.periods} sub={(l: any) => l.teacher || ''} />
                </Panel>
              ) : null}
            </>
          )}
          <Sheet open={!!copy} title="Copy this timetable" onClose={() => setCopy(null)}>
            {copy && sel ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 10 }}>Every period of {sel.display_name} (subjects and teachers) goes to the class you pick. That class's current timetable is replaced.</Text>
                <Select label="Copy to" value={copy.to} options={(d.assignments || []).filter((a: any) => a.id !== sel.id).map((a: any) => ({ value: a.id, label: a.display_name }))}
                  onChange={(v) => setCopy({ to: v })} />
                <Button title="Copy timetable" icon="copy-outline" disabled={!copy.to} onPress={async () => {
                  const to = (d.assignments || []).find((a: any) => a.id === copy.to);
                  if (!(await confirm(`Replace ${to?.display_name}'s timetable?`, `It will match ${sel.display_name}'s week exactly. Take a backup first if you may want it back.`, 'Copy'))) return;
                  const r = await act('/timetable/copy', { from_assignment_id: sel.id, to_assignment_id: copy.to });
                  setCopy(null);
                  notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
                  if (r.ok) p.go({ assignment_id: copy.to });
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Edit a class's grid a day at a time: subject and teacher for each period. */
export function TtEditScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const { notify, banner } = useNotice();
  const [cells, setCells] = useState<Record<string, { subject_id: string; teacher: string }> | null>(null);
  const [day, setDay] = useState(0);
  const [pick, setPick] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const d = p.data;
  React.useEffect(() => {
    if (!d?.entries || cells) return;
    const m: any = {};
    Object.entries(d.entries).forEach(([k, v]: any) => { m[k] = { subject_id: String(v.subject_id || ''), teacher: v.teacher || '' }; });
    setCells(m);
  }, [d]); // eslint-disable-line
  const init = useMemo(() => JSON.stringify(Object.entries(d?.entries || {}).reduce((a: any, [k, v]: any) => { if (v.subject_id) a[k] = `${v.subject_id}|${v.teacher || ''}`; return a; }, {})), [d]);
  const get = (k: string) => (cells && cells[k]) || { subject_id: '', teacher: '' };
  const set = (k: string, patch: any) => setCells((c) => ({ ...(c || {}), [k]: { ...get(k), ...patch } }));
  const now = cells ? JSON.stringify(Object.entries(cells).reduce((a: any, [k, v]) => { if (v.subject_id) a[k] = `${v.subject_id}|${v.teacher || ''}`; return a; }, {})) : init;
  const dirty = now !== init;
  // Teachers already named for each subject in this class: offered as one-tap fills.
  const known = useMemo(() => {
    const m: Record<string, Set<string>> = {};
    Object.values(cells || {}).forEach((v) => { if (v.subject_id && v.teacher) (m[v.subject_id] = m[v.subject_id] || new Set()).add(v.teacher); });
    return m;
  }, [cells]);
  const save = async () => {
    const fields: Record<string, string> = {};
    (d.days || []).forEach(([dd]: [number]) => (d.slots || []).forEach((x: any) => {
      if (x.is_break) return;
      const c = get(`${dd}_${x.id}`);
      fields[`entry_${dd}_${x.id}`] = c.subject_id || '';
      fields[`teacher_${dd}_${x.id}`] = c.subject_id ? c.teacher || '' : '';
    }));
    setBusy(true);
    const r = await act(d.save_url, fields);
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    navigation.goBack();
  };
  const copyDay = async (from: number) => {
    if (!(await confirm(`Copy ${SHORT[from]} to ${SHORT[day]}?`, `${SHORT[day]}'s periods are replaced with ${SHORT[from]}'s.`, 'Copy'))) return;
    setCells((c) => {
      const n = { ...(c || {}) };
      (d.slots || []).forEach((x: any) => { if (!x.is_break) n[`${day}_${x.id}`] = { ...((c || {})[`${from}_${x.id}`] || { subject_id: '', teacher: '' }) }; });
      return n;
    });
  };
  return (
    <PageView p={p} footer={dirty ? () => (
      <SaveBar text="Unsaved changes" sub={d.assignment?.display_name}>
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : undefined}>{() => {
      if (!cells) return null;
      const subj: Record<string, string> = {};
      (d.subjects || []).forEach((x: any) => { subj[String(x.subject_id)] = x.label; });
      const k = pick;
      const pc = k ? get(k) : null;
      const pSlot = k ? (d.slots || []).find((x: any) => `${day}_${x.id}` === k) : null;
      return (
        <>
          <Head title={`Edit ${d.assignment?.display_name || ''}`} sub="Tap a period to set its subject and teacher"
            right={<ActionMenu flat title={`${SHORT[day]}`} items={[
              { heading: `Fill ${SHORT[day]} from…` },
              ...(d.days || []).filter(([n]: [number]) => n !== day).map(([n, name]: [number, string]) => ({ icon: 'copy-outline' as const, label: `Copy ${name}`, onPress: () => copyDay(n) })),
              { icon: 'trash-outline', label: `Clear ${SHORT[day]}`, danger: true, onPress: async () => {
                if (await confirm(`Clear ${SHORT[day]}?`, 'Every period that day becomes free (until you save).', 'Clear'))
                  setCells((c) => { const n = { ...(c || {}) }; (d.slots || []).forEach((x: any) => { n[`${day}_${x.id}`] = { subject_id: '', teacher: '' }; }); return n; });
              } },
            ]} />} />
          {banner}
          {!d.subjects?.length ? <Blank icon="book-outline" title="No subjects for this class" text="Set the class's subjects for this term first, then come back to fill the timetable." /> : null}
          <View accessibilityRole="tablist" style={{ flexDirection: 'row', gap: 6, marginBottom: 10 }}>
            {(d.days || []).map(([n, name]: [number, string]) => {
              const c = (d.slots || []).filter((x: any) => get(`${n}_${x.id}`).subject_id).length;
              const on = day === n;
              return (
                <Pressable key={n} accessibilityRole="tab" accessibilityState={{ selected: on }} accessibilityLabel={name} onPress={() => setDay(n)}
                  style={{ flex: 1, alignItems: 'center', paddingVertical: 8, borderRadius: 12, backgroundColor: on ? C.ink : C.card, borderWidth: 1, borderColor: on ? C.ink : C.line }}>
                  <Text style={{ fontWeight: '800', color: (on ? C.bg : C.ink) }}>{SHORT[n] || name.slice(0, 3)}</Text>
                  <Text style={{ fontSize: 11.5, color: on ? C.bg : tfg(C.muted), opacity: on ? 0.7 : 1 }}>{c}</Text>
                </Pressable>
              );
            })}
          </View>
          <View style={LIST_CARD}>
            {(d.slots || []).map((x: any, i: number) => {
              const top = { borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') };
              if (x.is_break) return (
                <View key={x.id} style={[{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }, top]}>
                  <Text style={{ width: 62, color: C.faint, fontSize: 12.5 }}>{x.start}</Text>
                  <Text style={{ color: C.muted, fontStyle: 'italic' }}>{x.name || 'Break'}</Text>
                </View>
              );
              const kk = `${day}_${x.id}`;
              const c = get(kk);
              return (
                <Pressable key={x.id} accessibilityRole="button" accessibilityLabel={`${x.name} ${x.start}: ${c.subject_id ? subj[c.subject_id] : 'Free'}`} onPress={() => setPick(kk)}
                  style={[{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }, top]}>
                  <View style={{ width: 62 }}>
                    <Text style={{ color: C.ink, fontWeight: '700', fontSize: 13 }}>{x.start}</Text>
                    <Text style={{ color: C.faint, fontSize: 11.5 }}>{x.name}</Text>
                  </View>
                  <View style={{ width: 4, alignSelf: 'stretch', borderRadius: 2, marginRight: 10, backgroundColor: tbg(c.subject_id ? hueOf(c.subject_id) : '#e2e8f0') }} />
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: tfg(c.subject_id ? C.ink : C.faint), fontWeight: c.subject_id ? '700' : '400' }}>{c.subject_id ? subj[c.subject_id] || 'Subject' : 'Free — tap to set'}</Text>
                    {c.subject_id && c.teacher ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{c.teacher}</Text> : null}
                  </View>
                  <Icon name="chevron-forward" size={16} color={C.faint} />
                </Pressable>
              );
            })}
          </View>
          <Sheet open={!!pick} title={pSlot ? `${(d.days.find(([n]: [number]) => n === day) || [0, ''])[1]} · ${pSlot.name} (${pSlot.start}–${pSlot.end})` : ''} onClose={() => setPick(null)}>
            {k && pc ? (
              <>
                <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>SUBJECT</Text>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 12 }}>
                  {[{ subject_id: '', label: 'Free' }, ...(d.subjects || [])].map((x: any) => {
                    const on = String(x.subject_id) === pc.subject_id;
                    return (
                      <Pressable key={x.subject_id || 'free'} accessibilityRole="radio" accessibilityState={{ checked: on }}
                        onPress={() => {
                          const sid = String(x.subject_id);
                          const t = known[sid] ? [...known[sid]] : [];
                          set(k, { subject_id: sid, teacher: sid ? (pc.subject_id === sid ? pc.teacher : t.length === 1 ? t[0] : pc.teacher) : '' });
                        }}
                        style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, borderWidth: 1.5, borderColor: tbd(on ? (x.subject_id ? hueOf(x.subject_id) : C.slate) : C.line), backgroundColor: tbg(on ? '#f8fafc' : '#fff') }}>
                        <Text style={{ fontWeight: on ? '800' : '600', color: tfg(on ? C.ink : C.slate) }}>{x.label}</Text>
                      </Pressable>
                    );
                  })}
                </View>
                {pc.subject_id ? (
                  <>
                    <Field label="Teacher" value={pc.teacher} onChangeText={(v) => set(k, { teacher: v })} placeholder="Name as it should print" />
                    {known[pc.subject_id] && [...known[pc.subject_id]].filter((t) => t !== pc.teacher).length ? (
                      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginTop: -4, marginBottom: 10 }}>
                        {[...known[pc.subject_id]].filter((t) => t !== pc.teacher).map((t) => (
                          <Pressable key={t} onPress={() => set(k, { teacher: t })} style={{ paddingHorizontal: 10, paddingVertical: 6, borderRadius: 999, backgroundColor: tbg('#eef2ff'), marginRight: 6 }}>
                            <Text style={{ color: C.brand, fontWeight: '600', fontSize: 13 }}>{t}</Text>
                          </Pressable>
                        ))}
                      </ScrollView>
                    ) : null}
                  </>
                ) : null}
                <Button title="Done" icon="checkmark" onPress={() => setPick(null)} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function TtBackupsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/timetable/backups');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const [label, setLabel] = useState<string | null>(null);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const mk = canWrite(d, 'backups_create');
      return (
        <>
          <Head title="Timetable backups" sub="Copies of every class timetable for a term"
            right={mk ? <ActionMenu items={[{ icon: 'save-outline', label: 'Back up now', onPress: () => setLabel('') }]} /> : undefined} />
          {banner}
          <View style={[s.card, { paddingBottom: 6 }]}>
            <Select label="Term" value={d.term_id ?? ''} options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => p.go({ term_id: v })} />
          </View>
          <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10, lineHeight: 18 }}>A backup is taken automatically before a generated timetable is applied and before any restore, so a restore can always be undone.</Text>
          {!d.backups?.length ? (
            <Blank icon="time-outline" title="No backups for this term" text="Take one before big changes.">
              {mk ? <Button title="Back up now" icon="save-outline" onPress={() => setLabel('')} /> : null}
            </Blank>
          ) : (
            <View style={LIST_CARD}>
              {d.backups.map((b: any, i: number) => (
                <View key={b.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <Icon name="archive-outline" size={20} color={C.slate} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{b.label}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{b.when} · {plural(b.entry_count || 0, 'period')}</Text>
                  </View>
                  <ActionMenu flat title={b.label} items={[
                    canWrite(d, 'backups_restore') && { icon: 'refresh-outline', label: 'Restore this backup', onPress: async () => {
                      if (await confirm(`Restore "${b.label}"?`, "Every class timetable for the term goes back to this copy. Today's timetable is backed up first.", 'Restore')) run(b.restore_url, {});
                    } },
                    canWrite(d, 'backups_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => {
                      if (await confirm(`Delete "${b.label}"?`, 'This copy is removed for good.', 'Delete')) run(b.delete_url, {});
                    } },
                  ]} />
                </View>
              ))}
            </View>
          )}
          <Sheet open={label !== null} title="Back up the timetable" onClose={() => setLabel(null)}>
            <Field label="Name (optional)" value={label || ''} onChangeText={setLabel} placeholder="e.g. Before mid-term changes" />
            <Button title="Back up now" icon="save-outline" onPress={async () => {
              if (await run(d.create_url, { term_id: d.term_id || '', label: label || '' })) setLabel(null);
            }} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}
