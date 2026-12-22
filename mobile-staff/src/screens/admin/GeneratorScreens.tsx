import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { confirm } from '../../confirm';
import { act, canWrite, download, openUrl, useSite, withQuery } from '../../site';
import { ActionMenu, Blank, Check, Head, PageView, SaveBar, Seg, Select, Sheet, Tiles, useNotice } from '../../kit';
import { Button, C, F, Icon, IconName, s, Text } from '../../ui';
import { HBars, Panel } from '../results/charts';
import { hueOf } from './ClassTimetableScreens';
import { Pill, useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';

/* The timetable generator: the JSS / SSS hub with its setup checklist,
 * generating (fast or best-fit), the generated timetables (view a class's
 * week, edit it, publish it to the class timetables, mark it in use, export),
 * the reports (clashes, empty slots, teacher workload, periods per subject,
 * assignment summary), and each teacher's and the whole school's timetable.
 * The website's /generator pages. */

const G = '/generator';
/** The level (JSS or SSS) the generator pages work on. The website keeps it
 *  in the session; the app sends it with every request. */
export const genLevel = { v: 'sss' as 'jss' | 'sss' };
export const gl = (url: string, lv = genLevel.v) => withQuery(url, { gen_level: lv });
const DAY = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'];
const pl = (n: number, w: string) => `${n} ${w}${n === 1 ? '' : 's'}`;
const when = (iso?: string) => {
  if (!iso) return '';
  const d = new Date(iso);
  return isNaN(d.getTime()) ? iso : d.toLocaleString(undefined, { day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit' });
};
const tName = (t: any) => (t && (t.name || t.full_name)) || '';

function LevelSeg({ onChange, counts }: { onChange: (v: 'jss' | 'sss') => void; counts?: Record<string, any> }) {
  const [v, setV] = useState(genLevel.v);
  return (
    <Seg value={v} onChange={(x) => { genLevel.v = x; setV(x); onChange(x); }} options={[
      { value: 'jss', label: 'Junior (JSS)', count: counts?.jss },
      { value: 'sss', label: 'Senior (SSS)', count: counts?.sss },
    ]} />
  );
}

/** Day tabs over a generated week: periods 1…N with the break after
 *  `breakAfter`. Each filled period shows `line(entry)`. */
export function GenWeek({ grid, ppd, breakAfter, line, onPeriod, day: d0 }:
  { grid: any; ppd: number; breakAfter: number; line: (e: any) => { title: string; sub?: string; key?: any }; onPeriod?: (day: number, p: number) => void; day?: number }) {
  const [day, setDay] = useState(d0 ?? Math.min(Math.max(new Date().getDay() - 1, 0), 4));
  const cell = (dd: number, p: number) => grid?.[dd]?.[p] ?? grid?.[String(dd)]?.[String(p)];
  const periods = Array.from({ length: ppd || 8 }, (_, i) => i + 1);
  return (
    <>
      <View accessibilityRole="tablist" style={{ flexDirection: 'row', gap: 6, marginBottom: 10 }}>
        {DAY.map((n, i) => {
          const c = periods.filter((p) => cell(i, p)).length;
          const on = day === i;
          return (
            <Pressable key={n} accessibilityRole="tab" accessibilityState={{ selected: on }} accessibilityLabel={`${n}, ${pl(c, 'period')}`} onPress={() => setDay(i)}
              style={{ flex: 1, alignItems: 'center', paddingVertical: 8, borderRadius: 12, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
              <Text style={{ fontWeight: '800', color: tfg(on ? '#fff' : C.ink) }}>{n}</Text>
              <Text style={{ fontSize: 11.5, color: tfg(on ? '#e0e7ff' : C.muted) }}>{c}/{periods.length}</Text>
            </Pressable>
          );
        })}
      </View>
      <View style={[s.card, { paddingVertical: 4 }]}>
        {periods.map((p, i) => {
          const e = cell(day, p);
          const l = e ? line(e) : null;
          return (
            <React.Fragment key={p}>
              <Pressable disabled={!onPeriod} onPress={() => onPeriod?.(day, p)} accessibilityRole={onPeriod ? 'button' : undefined}
                accessibilityLabel={`Period ${p}: ${l ? l.title : 'Free'}`}
                style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                <Text style={{ width: 34, color: C.muted, fontWeight: '700' }}>P{p}</Text>
                <View style={{ width: 4, alignSelf: 'stretch', borderRadius: 2, marginRight: 10, backgroundColor: tbg(l ? hueOf(l.key ?? e.subject_id) : '#e2e8f0') }} />
                <View style={{ flex: 1 }}>
                  <Text style={{ color: tfg(l ? C.ink : C.faint), fontWeight: l ? '700' : '400' }}>{l ? l.title : onPeriod ? 'Free — tap to set' : 'Free'}</Text>
                  {l?.sub ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{l.sub}</Text> : null}
                </View>
                {e?.is_locked ? <Icon name="lock-closed" size={14} color={C.muted} style={{ marginLeft: 6 }} /> : null}
                {e?.is_double_period ? <Pill text="Double" tint="indigo" /> : null}
                {onPeriod ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 4 }} /> : null}
              </Pressable>
              {p === breakAfter ? (
                <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <Icon name="cafe-outline" size={15} color={C.faint} style={{ marginLeft: 8 }} />
                  <Text style={{ marginLeft: 8, color: C.muted, fontStyle: 'italic' }}>Break</Text>
                </View>
              ) : null}
            </React.Fragment>
          );
        })}
      </View>
    </>
  );
}

/** Generator page links shared by the screens. */
const SETUP: [string, IconName, string, string][] = [
  ['Subjects', 'book', 'GenSubjects', `${G}/subjects`],
  ['Classes', 'school', 'GenClasses', `${G}/classes`],
  ['Class periods', 'layers', 'GenClassSubjects', `${G}/class-subjects`],
  ['Teachers', 'people', 'GenTeachers', `${G}/teachers`],
  ['Who teaches what', 'git-network', 'GenAssignments', `${G}/assignments`],
  ['Rules', 'options', 'GenRules', `${G}/rules`],
  ['Clash rules', 'shuffle', 'GenClashRules', `${G}/clash-rules`],
  ['Streams', 'git-branch', 'GenStreams', `${G}/streams`],
  ['Rooms', 'business', 'GenRooms', `${G}/rooms`],
];
const LINKS: [string, IconName, string, string][] = [
  ['Generate', 'flash', 'GenGenerate', `${G}/generate`],
  ['Timetables', 'albums', 'GenResults', `${G}/results`],
  ['Reports', 'stats-chart', 'GenReports', `${G}/reports`],
  ['Teachers', 'person', 'GenTeacherTt', `${G}/teacher-timetable`],
  ['Whole school', 'grid', 'GenMaster', `${G}/master-timetable`],
];

export function GenHomeScreen({ navigation, route }: any) {
  const m = /\/level\/(jss|sss)/.exec(route.params?.url || '');
  if (m) genLevel.v = m[1] as any;
  const idx = useSite(`${G}/`);
  const p = useSite(gl(`${G}/setup`));
  useRefocus(navigation, () => { idx.refresh(); p.refresh(); });
  const d = p.data;
  const go = (url: string) => {
    const hit = [...LINKS, ...SETUP].find((l) => url.split('?')[0] === l[3]);
    if (hit) navigation.navigate(hit[2], { url: gl(url) });
    else openUrl(navigation, gl(url), 'Generator');
  };
  return (
    <PageView p={p}>{() => {
      const st = idx.data?.[`${genLevel.v}_stats`] || {};
      const steps = d.steps || [];
      return (
        <>
          <Head title="Timetable generator" sub="Build every class's week automatically" />
          <LevelSeg counts={idx.data ? { jss: idx.data.jss_stats?.classes, sss: idx.data.sss_stats?.classes } : undefined}
            onChange={(v) => p.goUrl(gl(`${G}/setup`, v))} />
          <Tiles hero items={[
            { label: 'Teachers', value: st.teachers ?? '–' },
            { label: 'Subjects', value: st.subjects ?? '–' },
            { label: 'Classes', value: st.classes ?? '–' },
            { label: 'Assignments', value: st.assignments ?? '–' },
          ]} />
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
            {LINKS.map(([label, icon, screen, url]) => (
              <Pressable key={label} accessibilityRole="button" onPress={() => navigation.navigate(screen, { url: gl(url) })}
                style={({ pressed }) => [s.card, { width: '31.5%', marginBottom: 0, alignItems: 'center', paddingVertical: 14 }, pressed && { opacity: 0.7 }]}>
                <Icon name={icon} size={22} color={C.brand} />
                <Text style={{ marginTop: 6, fontWeight: '700', color: C.ink, fontSize: 13, textAlign: 'center' }}>{label}</Text>
              </Pressable>
            ))}
          </View>
          <Text style={[s.section, { marginBottom: 8 }]}>SET UP</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
            {SETUP.map(([label, icon, screen, url]) => (
              <Pressable key={label} accessibilityRole="button" onPress={() => navigation.navigate(screen, { url: gl(url) })}
                style={({ pressed }) => [s.card, { width: '31.5%', marginBottom: 0, alignItems: 'center', paddingVertical: 12 }, pressed && { opacity: 0.7 }]}>
                <Icon name={icon} size={20} color={C.slate} />
                <Text style={{ marginTop: 5, fontWeight: '600', color: C.ink, fontSize: 12.5, textAlign: 'center' }}>{label}</Text>
              </Pressable>
            ))}
          </View>
          {st.latest ? (
            <Pressable onPress={() => navigation.navigate('GenBatch', { url: gl(`${G}/results/${st.latest.batch_id}`) })}
              style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.7 }]}>
              <Icon name="time-outline" size={20} color={C.brand} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>Latest timetable</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>Generated {when(st.latest.generated_at)}</Text>
              </View>
              <Icon name="chevron-forward" size={16} color={C.faint} />
            </Pressable>
          ) : null}
          <Panel icon="list" title="Setup" sub={`${d.done} of ${d.required} steps done`}>
            <View style={{ height: 8, backgroundColor: tbg('#eef2f7'), borderRadius: 99, overflow: 'hidden', marginBottom: 8 }}>
              <View style={{ width: `${Math.round((d.done / Math.max(1, d.required)) * 100)}%`, height: '100%', backgroundColor: tbg('#10b981'), borderRadius: 99 }} />
            </View>
            {steps.map((x: any, i: number) => (
              <Pressable key={i} onPress={() => go(x.url)} accessibilityRole="button"
                style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                <Icon name={x.done ? 'checkmark-circle' : x.optional ? 'ellipse-outline' : 'alert-circle'} size={20}
                  color={tfg(x.done ? '#10b981' : x.optional ? C.faint : '#f59e0b')} style={{ marginRight: 10 }} />
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '600', color: C.ink }}>{x.title}{x.optional ? <Text style={{ color: C.faint, fontWeight: '400' }}>  optional</Text> : null}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.detail}</Text>
                </View>
                <Text style={{ color: C.brand, fontWeight: '700', fontSize: 13 }}>{x.cta}</Text>
              </Pressable>
            ))}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

export function GenGenerateScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/generate`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const [sel, setSel] = useState<number[] | null>(null);
  const [method, setMethod] = useState('ortools');
  const [limit, setLimit] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d?.classes && sel === null) setSel(d.classes.map((c: any) => c.id)); }, [d]); // eslint-disable-line
  const run = async () => {
    if (!sel?.length) { notify('error', 'Choose at least one class.'); return; }
    setBusy(true);
    const r: any = await act(`${G}/generate/run`, { gen_level: d.level, method, 'class_ids[]': sel.map(String),
      time_limit: method === 'ortools' ? String(limit ?? d.solver_cap) : undefined });
    setBusy(false);
    const m = /\/generator\/results\/([^/?#]+)/.exec(r.redirect || '');
    if (m) { navigation.replace('GenBatch', { url: gl(`${G}/results/${m[1]}`, d.level), note: r.ok ? r.message : r.error, tone: r.ok ? 'success' : 'warn' }); return; }
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
  };
  return (
    <PageView p={p} footer={canWrite(d, 'generator_generate') && d?.classes?.length ? () => (
      <SaveBar text={sel?.length ? `${pl(sel.length, 'class')} selected` : 'No class selected'} sub={method === 'ortools' ? 'Best fit — can take a while' : 'Fast'}>
        <Button title={busy ? 'Generating…' : 'Generate'} icon="flash" busy={busy} disabled={!sel?.length} onPress={run} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : undefined}>{() => {
      const errors = (d.issues || []).filter((x: any) => x.type === 'error');
      const warns = (d.issues || []).filter((x: any) => x.type !== 'error');
      return (
        <>
          <Head title="Generate" sub={`${d.level === 'jss' ? 'Junior' : 'Senior'} secondary · ${pl(d.teachers_count, 'teacher')} · ${pl(d.subjects_count, 'subject')} · ${pl(d.assignments_count, 'assignment')}`} />
          {banner}
          {[...errors, ...warns].map((x: any, i: number) => (
            <Pressable key={i} onPress={() => openUrl(navigation, gl(x.url, d.level), x.cta)}
              style={[s.card, { flexDirection: 'row', alignItems: 'center', borderLeftWidth: 4, borderLeftColor: tbd(x.type === 'error' ? '#ef4444' : '#f59e0b') }]}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{x.msg}</Text>
                {x.hint ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.hint}</Text> : null}
              </View>
              <Text style={{ color: C.brand, fontWeight: '700' }}>{x.cta}</Text>
            </Pressable>
          ))}
          {!d.classes?.length ? <Blank icon="school-outline" title="No classes yet" text="Configure the classes and arms on the website first." /> : (
            <Panel icon="school" title="Classes" sub="Generate for these classes"
              right={<Pressable onPress={() => setSel(sel?.length === d.classes.length ? [] : d.classes.map((c: any) => c.id))}>
                <Text style={{ color: C.brand, fontWeight: '700' }}>{sel?.length === d.classes.length ? 'None' : 'All'}</Text></Pressable>}>
              {d.classes.map((c: any) => (
                <Check key={c.id} label={c.class_name} sub={`${pl(c.num_arms || 1, 'arm')}${c.arm_names ? ` · ${c.arm_names.split(',').join(', ')}` : ''}`}
                  value={!!sel?.includes(c.id)} onChange={(v: boolean) => setSel((x) => (v ? [...(x || []), c.id] : (x || []).filter((y) => y !== c.id)))} />
              ))}
            </Panel>
          )}
          <Panel icon="options" title="Method">
            <Seg value={method} onChange={setMethod} options={[{ value: 'ortools', label: 'Best fit' }, { value: 'global', label: 'Fast' }]} />
            <Text style={{ color: C.muted, fontSize: 13 }}>
              {method === 'ortools' ? 'Searches for a timetable that keeps every rule, up to the time limit. Recommended.' : 'Quick placement in seconds; may leave some periods empty.'}
            </Text>
            {method === 'ortools' ? (
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 10 }}>
                {(d.time_limits || []).map((t: any) => {
                  const on = (limit ?? d.solver_cap) === t.value;
                  return (
                    <Pressable key={t.value} accessibilityRole="radio" accessibilityState={{ checked: on }} onPress={() => setLimit(t.value)}
                      style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
                      <Text style={{ color: tfg(on ? '#fff' : C.ink), fontWeight: '700' }}>{t.label}{t.best ? ' (best)' : ''}</Text>
                    </Pressable>
                  );
                })}
              </View>
            ) : null}
          </Panel>
          {busy ? <Text style={{ color: C.muted, textAlign: 'center', marginTop: 4 }}>Generating… keep the app open. This can take up to {d.solver_cap_label}.</Text> : null}
        </>
      );
    }}</PageView>
  );
}

export function GenResultsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/results`));
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  useRefocus(navigation, p.refresh);
  const [picking, setPicking] = useState<string[] | null>(null);
  return (
    <PageView p={p} footer={picking ? () => (
      <SaveBar text={`${picking.length} selected`} sub="Published class timetables stay as they are">
        <Button title="Cancel" kind="ghost" onPress={() => setPicking(null)} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Delete" kind="danger" icon="trash" disabled={!picking.length} style={{ minHeight: 46 }} onPress={async () => {
          if (!(await confirm(`Delete ${pl(picking.length, 'timetable')}?`, 'The generated timetables are removed. Class timetables already published are not changed.', 'Delete'))) return;
          if (await run(`${G}/results/bulk-delete`, { gen_level: d.level, 'batch_ids[]': picking })) setPicking(null);
        }} />
      </SaveBar>
    ) : undefined}>{() => (
      <>
        <Head title="Generated timetables" sub={`${d.level === 'jss' ? 'Junior' : 'Senior'} secondary`}
          right={<ActionMenu title="Timetables" items={[
            { icon: 'flash-outline', label: 'Generate a new one', onPress: () => navigation.navigate('GenGenerate', { url: gl(`${G}/generate`, d.level) }) },
            canWrite(d, 'generator_results_delete') && d.batches?.length ? { icon: 'checkbox-outline', label: 'Select to delete', onPress: () => setPicking([]) } : false,
          ]} />} />
        {banner}
        {!d.batches?.length ? <Blank icon="albums-outline" title="Nothing generated yet" text="Generate a timetable and it appears here.">
          <Button title="Generate" icon="flash" onPress={() => navigation.navigate('GenGenerate', { url: gl(`${G}/generate`, d.level) })} />
        </Blank> : d.batches.map((b: any, i: number) => {
          const live = b.batch_id === d.active_batch_id;
          const on = picking?.includes(b.batch_id);
          return (
            <Pressable key={b.batch_id} accessibilityRole="button"
              onPress={() => picking ? setPicking(on ? picking.filter((x) => x !== b.batch_id) : [...picking, b.batch_id]) : navigation.navigate('GenBatch', { url: gl(`${G}/results/${b.batch_id}`, d.level) })}
              style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center' }, live && { borderWidth: 1.5, borderColor: tbd('#10b981') }, pressed && { opacity: 0.7 }]}>
              {picking ? <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} /> : null}
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{when(b.generated_at)}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{pl(b.class_count, 'class arm')} · #{b.batch_id}{i === 0 ? ' · newest' : ''}</Text>
              </View>
              {live ? <Pill text="In use" tint="green" /> : null}
              {!picking ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 6 }} /> : null}
            </Pressable>
          );
        })}
      </>
    )}</PageView>
  );
}

export function GenBatchScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  useRefocus(navigation, p.refresh);
  const [arm, setArm] = useState('');
  useEffect(() => { if (route.params?.note) notify(route.params.tone === 'warn' ? 'warn' : 'success', route.params.note); }, []); // eslint-disable-line
  return (
    <PageView p={p}>{() => {
      const keys = Object.keys(d.timetables || {}).sort();
      const k = keys.includes(arm) ? arm : keys[0];
      const tt = k ? d.timetables[k] : null;
      const id = d.batch_id;
      const lv = d.level;
      const filled = tt ? Object.values(tt.grid || {}).reduce((a: number, x: any) => a + Object.keys(x || {}).length, 0) : 0;
      const total = (d.periods_per_day || 8) * 5;
      const manage = canWrite(d, 'generator_results_manage');
      return (
        <>
          <Head title={`Timetable #${id}`} sub={`${pl(keys.length, 'class arm')}`}
            right={<ActionMenu title="Timetable" items={[
              manage && { icon: 'cloud-upload-outline', label: 'Publish to class timetables', onPress: async () => {
                if (await confirm('Publish this timetable?', 'It goes into the class timetables for the active term, replacing their entries for these classes.', 'Publish'))
                  run(gl(`${G}/results/${id}/apply`, lv), { gen_level: lv });
              } },
              manage && { icon: 'checkmark-done-outline', label: 'Publish and mark in use', onPress: async () => {
                if (await confirm('Use this timetable?', 'It is published to the class timetables and becomes the one in use for this level.', 'Use it'))
                  run(gl(`${G}/results/${id}/set-in-use`, lv), { gen_level: lv });
              } },
              { icon: 'stats-chart-outline', label: 'Reports', onPress: () => navigation.navigate('GenReports', { url: gl(`${G}/reports?batch_id=${id}`, lv) }) },
              { icon: 'person-outline', label: 'Teacher timetables', onPress: () => navigation.navigate('GenTeacherTt', { url: gl(`${G}/teacher-timetable?batch_id=${id}`, lv) }) },
              { heading: 'Export' },
              { icon: 'grid-outline', label: 'Excel by class', onPress: () => download(gl(`${G}/results/${id}/export`, lv), 'Timetable') },
              { icon: 'calendar-outline', label: 'Excel by day', onPress: () => download(gl(`${G}/results/${id}/export_by_day`, lv), 'Timetable by day') },
              { icon: 'document-outline', label: 'PDF by day', onPress: () => download(gl(`${G}/results/${id}/export_by_day_pdf`, lv), 'Timetable by day') },
              { icon: 'image-outline', label: 'Image', onPress: () => download(gl(`${G}/results/${id}/export_image`, lv), 'Timetable image') },
              canWrite(d, 'generator_results_delete') && { icon: 'trash-outline', label: 'Delete this timetable', danger: true, onPress: async () => {
                if (!(await confirm('Delete this timetable?', 'Class timetables already published are not changed.', 'Delete'))) return;
                const r = await act(`${G}/results/${id}/delete`, { gen_level: lv });
                if (!r.ok) notify('error', r.error); else navigation.goBack();
              } },
            ]} />} />
          {banner}
          {!keys.length ? <Blank icon="albums-outline" title="Empty" text="This batch has no classes." /> : (
            <>
              <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 10 }}>
                {keys.map((x) => {
                  const on = x === k;
                  const t = d.timetables[x];
                  return (
                    <Pressable key={x} onPress={() => setArm(x)} accessibilityRole="tab" accessibilityState={{ selected: on }}
                      style={{ paddingHorizontal: 13, paddingVertical: 8, borderRadius: 99, marginRight: 8, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
                      <Text style={{ color: tfg(on ? '#fff' : C.ink), fontWeight: '700' }}>{t.class_name} {t.arm_name}</Text>
                    </Pressable>
                  );
                })}
              </ScrollView>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                <Text style={{ flex: 1, color: tfg(filled < total ? '#b45309' : '#047857'), fontWeight: '700' }}>
                  {filled}/{total} periods filled{filled < total ? ` · ${total - filled} empty` : ''}
                </Text>
                {manage ? <Button kind="soft" icon="create-outline" title="Edit" onPress={() => navigation.navigate('GenEdit', {
                  url: gl(`${G}/results/${id}/edit/${encodeURIComponent(tt.class_name)}/${encodeURIComponent(tt.arm_name)}`, lv) })} /> : null}
                <View style={{ width: 8 }} />
                <Button kind="soft" icon="print-outline" title="PDF" onPress={() =>
                  download(gl(`${G}/results/${id}/print/${encodeURIComponent(tt.class_name)}/${encodeURIComponent(tt.arm_name)}/pdf`, lv), `${tt.class_name} ${tt.arm_name}`)} />
              </View>
              <GenWeek key={k} grid={tt.grid} ppd={d.periods_per_day} breakAfter={d.break_after_period}
                line={(e) => ({ title: e.subject_name || 'Subject', sub: e.teacher_name || 'No teacher' })} />
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

export function GenEditScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [cells, setCells] = useState<Record<string, { s: string; t: string; l: boolean }> | null>(null);
  const [pick, setPick] = useState<[number, number] | null>(null);
  const [busy, setBusy] = useState(false);
  const snap = (g: any) => {
    const m: any = {};
    Object.entries(g || {}).forEach(([dd, ps]: any) => Object.entries(ps || {}).forEach(([pp, e]: any) => {
      if (e?.subject_id) m[`${dd}_${pp}`] = { s: String(e.subject_id), t: e.teacher_id ? String(e.teacher_id) : '', l: !!e.is_locked };
    }));
    return m;
  };
  useEffect(() => { if (d?.grid && !cells) setCells(snap(d.grid)); }, [d]); // eslint-disable-line
  const init = useMemo(() => JSON.stringify(snap(d?.grid)), [d]);
  const norm = (c: any) => JSON.stringify(Object.fromEntries(Object.entries(c || {}).filter(([, v]: any) => v.s)));
  const dirty = !!cells && norm(cells) !== norm(JSON.parse(init));
  const get = (k: string) => (cells && cells[k]) || { s: '', t: '', l: false };
  const set = (k: string, patch: any) => setCells((c) => ({ ...(c || {}), [k]: { ...get(k), ...patch } }));
  const subjects = useMemo(() => Object.fromEntries((d?.subjects || []).map((x: any) => [String(x.id), x.short_name || x.name])), [d]);
  const teachers = useMemo(() => Object.fromEntries((d?.teachers || []).map((x: any) => [String(x.id), x.name])), [d]);
  // The teacher already teaching each subject in this class: one-tap fill.
  const usual = useMemo(() => {
    const m: Record<string, string> = {};
    Object.values(cells || {}).forEach((v) => { if (v.s && v.t && !m[v.s]) m[v.s] = v.t; });
    return m;
  }, [cells]);
  const save = async () => {
    const f: Record<string, string> = { gen_level: d.level };
    for (let dd = 0; dd < 5; dd++) for (let pp = 1; pp <= (d.periods_per_day || 8); pp++) {
      const c = get(`${dd}_${pp}`);
      f[`subject_${dd}_${pp}`] = c.s || '';
      f[`teacher_${dd}_${pp}`] = c.s ? c.t || '' : '';
      if (c.s && c.l) f[`locked_${dd}_${pp}`] = 'on';
    }
    setBusy(true);
    const r = await act(`${G}/results/${d.batch_id}/edit/${encodeURIComponent(d.class_name)}/${encodeURIComponent(d.arm_name)}/save`, f);
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    navigation.goBack();
  };
  const grid = useMemo(() => {
    const g: any = {};
    Object.entries(cells || {}).forEach(([k, v]) => {
      if (!v.s) return;
      const [dd, pp] = k.split('_');
      (g[dd] = g[dd] || {})[pp] = { subject_id: v.s, teacher_id: v.t, is_locked: v.l, subject_name: subjects[v.s], teacher_name: teachers[v.t] };
    });
    return g;
  }, [cells, subjects, teachers]);
  return (
    <PageView p={p} footer={dirty ? () => (
      <SaveBar text="Unsaved changes" sub={`${d.class_name} ${d.arm_name}`}>
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : undefined}>{() => {
      if (!cells) return null;
      const k = pick ? `${pick[0]}_${pick[1]}` : '';
      const pc = pick ? get(k) : null;
      return (
        <>
          <Head title={`Edit ${d.class_name} ${d.arm_name}`} sub="Tap a period to change its subject or teacher. Lock it to keep it when regenerating." />
          {banner}
          <GenWeek grid={grid} ppd={d.periods_per_day} breakAfter={d.break_after_period} onPeriod={(dd, pp) => setPick([dd, pp])}
            line={(e) => ({ title: e.subject_name || 'Subject', sub: e.teacher_name || 'No teacher', key: e.subject_id })} />
          <Sheet open={!!pick} title={pick ? `${DAY[pick[0]]} · Period ${pick[1]}` : ''} onClose={() => setPick(null)}>
            {pick && pc ? (
              <>
                <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>SUBJECT</Text>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 12 }}>
                  {[{ id: '', name: 'Free' }, ...(d.subjects || [])].map((x: any) => {
                    const on = String(x.id) === pc.s;
                    return (
                      <Pressable key={String(x.id)} accessibilityRole="radio" accessibilityState={{ checked: on }}
                        onPress={() => set(k, { s: String(x.id), t: x.id ? (pc.s === String(x.id) ? pc.t : usual[String(x.id)] || '') : '', l: x.id ? pc.l : false })}
                        style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(on ? (x.id ? hueOf(x.id) : C.slate) : '#fff'), borderWidth: 1, borderColor: tbd(on ? 'transparent' : C.line) }}>
                        <Text style={{ color: tfg(on ? '#fff' : C.ink), fontWeight: '700' }}>{x.short_name || x.name}</Text>
                      </Pressable>
                    );
                  })}
                </View>
                {pc.s ? (
                  <>
                    <Select label="Teacher" value={pc.t} blank="No teacher" onChange={(v) => set(k, { t: String(v || '') })}
                      options={(d.teachers || []).map((t: any) => ({ value: String(t.id), label: t.name }))} />
                    <Check label="Lock this period" sub="Kept as it is when the timetable is regenerated" value={pc.l} onChange={(v: boolean) => set(k, { l: v })} />
                  </>
                ) : null}
                <Button title="Done" onPress={() => setPick(null)} style={{ marginTop: 12 }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

const REPORTS: [string, string, IconName][] = [
  ['home', 'Overview', 'speedometer'], ['clashes', 'Clashes', 'warning'], ['empty', 'Empty periods', 'remove-circle'],
  ['workload', 'Workload', 'barbell'], ['periods', 'Periods', 'calculator'], ['summary', 'Assignments', 'people'],
];
const RURL: Record<string, string> = { clashes: 'clashes', empty: 'unassigned', workload: 'teacher-workload', periods: 'period-count' };

export function GenReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/reports`));
  const d = p.data;
  const [tab, setTab] = useState('home');
  const [batch, setBatch] = useState<string>('');
  const id = batch || d?.batch_id || d?.meta?.batch_id;
  const url = !id ? null : tab === 'home' ? gl(`${G}/reports?batch_id=${id}`) : tab === 'summary' ? gl(`${G}/assignments/report`) : gl(`${G}/reports/${RURL[tab]}/${id}`);
  const r = useSite(url || gl(`${G}/reports`));
  useEffect(() => { if (url) r.goUrl(url); }, [url]); // eslint-disable-line
  const x = r.data || {};
  return (
    <PageView p={p}>{() => {
      const meta = d.meta || {};
      const ov = x.overview || d.overview || {};
      if (!d.batch) return <Blank icon="stats-chart-outline" title="No timetable to report on" text="Generate a timetable first." />;
      const pdf = tab === 'empty' || tab === 'workload' || tab === 'periods'
        ? gl(`${G}/reports/${RURL[tab]}/${id}/pdf`) : tab === 'summary' ? gl(`${G}/assignments/report/pdf`) : null;
      return (
        <>
          <Head title="Reports" sub={`${pl(meta.arms || 0, 'class arm')} · ${meta.level === 'jss' ? 'JSS' : 'SSS'}`}
            right={pdf ? <ActionMenu title="Report" items={[{ icon: 'document-outline', label: 'Download PDF', onPress: () => download(pdf, 'Report') }]} /> : undefined} />
          {(meta.batches || []).length > 1 ? (
            <Select label="Timetable" value={id} onChange={(v) => setBatch(String(v))}
              options={meta.batches.map((b: any) => ({ value: b.batch_id, label: when(b.generated_at), sub: `#${b.batch_id}` }))} />
          ) : null}
          <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }}>
            {REPORTS.map(([k, label, icon]) => {
              const on = tab === k;
              return (
                <Pressable key={k} onPress={() => setTab(k)} accessibilityRole="tab" accessibilityState={{ selected: on }}
                  style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 99, marginRight: 8, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
                  <Icon name={icon} size={14} color={tfg(on ? '#fff' : C.muted)} style={{ marginRight: 5 }} />
                  <Text style={{ color: tfg(on ? '#fff' : C.ink), fontWeight: '700' }}>{label}</Text>
                </Pressable>
              );
            })}
          </ScrollView>
          {r.loading && !r.data ? <Text style={{ color: C.muted }}>Loading…</Text> : null}
          {tab === 'home' ? (
            <>
              <Tiles hero items={[
                { label: 'Teacher clashes', value: ov.clashes ?? 0, tone: ov.clashes ? 'bad' : 'good' },
                { label: 'Empty periods', value: ov.empty ?? 0, tone: ov.empty ? 'mid' : 'good' },
                { label: 'Overloaded teachers', value: ov.overloaded ?? 0, tone: ov.overloaded ? 'bad' : 'good' },
                { label: 'Subjects off target', value: ov.periods_off ?? 0, tone: ov.periods_off ? 'mid' : 'good' },
              ]} />
              <Text style={{ color: C.muted, fontSize: 13 }}>Generated {when(meta.generated_at)} · {pl(ov.teachers || 0, 'teacher')}. Open a tab for the detail.</Text>
            </>
          ) : null}
          {tab === 'clashes' && r.data ? (
            !x.clashes?.length ? <Blank icon="checkmark-circle-outline" title="No clashes" text="No teacher is in two places at once." /> :
              x.clashes.map((c: any, i: number) => (
                <View key={i} style={[s.card, { borderLeftWidth: 4, borderLeftColor: tbd('#ef4444') }]}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{tName(c.teacher) || 'Teacher'}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 4 }}>{c.day} · Period {c.period}</Text>
                  {(c.entries || []).map((e: any, j: number) => <Text key={j} style={{ color: C.ink }}>• {e.class}{e.subject ? ` — ${e.subject}` : ''}</Text>)}
                </View>
              ))
          ) : null}
          {tab === 'empty' && r.data ? (
            !x.rows?.length || !x.grand_total ? <Blank icon="checkmark-circle-outline" title="No empty periods" text="Every period of every class is filled." /> : (
              <Panel icon="remove-circle" title={`${x.grand_total} empty periods`} sub="By class arm, Monday to Friday">
                {x.rows.map((row: any, i: number) => (
                  <View key={i} style={{ paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flexDirection: 'row' }}>
                      <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{row.class} {row.arm}</Text>
                      <Text style={{ fontWeight: '800', color: tfg(row.total ? '#b45309' : '#047857') }}>{row.total}</Text>
                    </View>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{row.per_day.map((n: number, j: number) => `${DAY[j]} ${n}`).join(' · ')}</Text>
                    {row.gaps?.length ? <Text style={{ color: C.faint, fontSize: 12 }} numberOfLines={2}>
                      {row.gaps.map(([dd, pp]: [number, number]) => `${DAY[dd]} P${pp}`).join(', ')}</Text> : null}
                  </View>
                ))}
              </Panel>
            )
          ) : null}
          {tab === 'workload' && r.data ? (() => {
            const rows = Object.values(x.workload || {}) as any[];
            rows.sort((a, b) => b.total - a.total);
            return !rows.length ? <Blank icon="barbell-outline" title="No teachers" text="No teacher has periods in this timetable." /> : (
              <Panel icon="barbell" title="Teacher workload" sub="Periods a week (limit in brackets)">
                <HBars rows={rows} max="auto" label={(w: any) => tName(w.teacher)} value={(w: any) => w.total}
                  sub={(w: any) => `(${w.teacher?.max_periods_per_week ?? '–'}) · ${(w.classes || []).length} classes`} />
                {rows.filter((w) => w.teacher?.max_periods_per_week && w.total > w.teacher.max_periods_per_week).map((w, i) => (
                  <Text key={i} style={{ color: tfg('#b91c1c'), marginTop: 4 }}>{tName(w.teacher)} is over the weekly limit.</Text>
                ))}
              </Panel>
            );
          })() : null}
          {tab === 'periods' && r.data ? (() => {
            const ch = x.check || {};
            const names: Record<string, string> = Object.fromEntries((ch.subjects || []).map((s2: any) => [String(s2.id), s2.short_name || s2.name]));
            return (
              <>
                <Text style={{ color: tfg(ch.off ? '#b45309' : '#047857'), fontWeight: '700', marginBottom: 8 }}>
                  {ch.off ? `${pl(ch.off, 'subject')} not getting the periods set for them` : 'Every subject has the periods set for it.'}
                </Text>
                {(ch.arms || []).map((a: any, i: number) => (
                  <Panel key={i} icon="school" title={`${a.class} ${a.arm}`} sub={a.off ? `${a.off} off target` : 'All on target'} tone={a.off ? 'warn' : undefined}>
                    {Object.entries(a.cells || {}).map(([sid, v]: any) => {
                      const [want, got] = v || [];
                      const bad = want != null && got !== want;
                      return (
                        <View key={sid} style={{ flexDirection: 'row', paddingVertical: 5, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                          <Text style={{ flex: 1, color: C.ink }}>{names[sid] || `Subject ${sid}`}</Text>
                          <Text style={{ fontWeight: '700', color: tfg(bad ? '#b91c1c' : C.ink) }}>{got ?? 0}{want != null ? ` / ${want}` : ''}</Text>
                        </View>
                      );
                    })}
                  </Panel>
                ))}
              </>
            );
          })() : null}
          {tab === 'summary' && r.data ? (
            !(x.summary || []).length ? <Blank icon="people-outline" title="No assignments" text="No teacher has been assigned yet." /> :
              x.summary.map((t: any, i: number) => (
                <Panel key={i} icon="person" title={tName(t.teacher)} sub={`${pl(t.total || 0, 'period')} a week`}>
                  {(t.lines || []).map((l: any, j: number) => (
                    <Text key={j} style={{ color: tfg(l.missing ? '#b45309' : C.ink), paddingVertical: 2 }}>• {l.text}</Text>
                  ))}
                </Panel>
              ))
          ) : null}
        </>
      );
    }}</PageView>
  );
}

export function GenTeacherTtScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/teacher-timetable`));
  const d = p.data;
  const q = (patch: any) => p.go({ batch_id: d.batch_id, teacher_id: d.teacher_id, gen_level: genLevel.v, ...patch });
  return (
    <PageView p={p}>{() => {
      const bd = d.breakdown || {};
      const tch = d.selected_teacher;
      return (
        <>
          <Head title="Teacher timetables" sub={tch ? `${tName(tch)} · ${pl(d.total_periods || 0, 'period')} a week` : 'Choose a teacher'}
            right={d.batch_id ? <ActionMenu title="Teacher" items={[
              tch && { icon: 'image-outline', label: `${tName(tch)} as an image`, onPress: () => download(gl(`${G}/results/${d.batch_id}/teacher/${tch.id}/image`), tName(tch)) },
              { icon: 'documents-outline', label: 'Every teacher (PDF)', onPress: () => download(gl(`${G}/teacher-timetable/print-all-pdf?batch_id=${d.batch_id}`), 'Teacher timetables') },
            ]} /> : undefined} />
          {(d.batches || []).length > 1 ? (
            <Select label="Timetable" value={d.batch_id} onChange={(v) => q({ batch_id: v })}
              options={d.batches.map((b: any) => ({ value: b.batch_id, label: when(b.generated_at), sub: `#${b.batch_id}` }))} />
          ) : null}
          <Select label="Teacher" value={d.teacher_id || ''} placeholder="Choose a teacher" onChange={(v) => q({ teacher_id: v })}
            options={(d.teachers || []).map((t: any) => ({ value: t.id, label: t.name }))} />
          {!d.batch_id ? <Blank icon="albums-outline" title="Nothing generated yet" text="Generate a timetable first." /> : !tch ? null : (
            <>
              <GenWeek key={tch.id} grid={d.teacher_grid} ppd={d.periods_per_day} breakAfter={d.break_after_period}
                line={(e) => ({ title: `${e.class_name} ${e.arm_name}`, sub: e.subject_name, key: e.subject_id })} />
              {Object.keys(bd.by_subject || {}).length ? (
                <Panel icon="pie-chart" title="Breakdown" sub="Periods a week">
                  <HBars rows={Object.entries(bd.by_class_arm || {})} max="auto" label={(r2: any) => r2[0]} value={(r2: any) => r2[1]} />
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>
                    {Object.entries(bd.by_subject || {}).map(([k, v]) => `${k} ${v}`).join(' · ')}
                  </Text>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>
                    {Object.entries(bd.by_day || {}).map(([k, v]) => `${k.slice(0, 3)} ${v}`).join(' · ')}
                  </Text>
                </Panel>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

export function GenMasterScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || gl(`${G}/master-timetable`));
  const d = p.data;
  const q = (patch: any) => p.go({ batch_id: d.batch_id, day: d.selected_day, period: d.selected_period, gen_level: genLevel.v, ...patch });
  return (
    <PageView p={p}>{() => {
      const ppd = d.periods_per_day || 8;
      const busy = new Map((d.master_data || []).map((r: any) => [`${r.class_name}|${r.arm_name}`, r]));
      return (
        <>
          <Head title="Whole school" sub="Who is where, period by period" />
          {(d.batches || []).length > 1 ? (
            <Select label="Timetable" value={d.batch_id} onChange={(v) => q({ batch_id: v })}
              options={d.batches.map((b: any) => ({ value: b.batch_id, label: when(b.generated_at), sub: `#${b.batch_id}` }))} />
          ) : null}
          {!d.batch_id ? <Blank icon="albums-outline" title="Nothing generated yet" text="Generate a timetable first." /> : (
            <>
              <Seg value={d.selected_day} onChange={(v) => q({ day: v })} options={DAY.map((n, i) => ({ value: i, label: n }))} />
              <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12 }}>
                {Array.from({ length: ppd }, (_, i) => i + 1).map((pp) => {
                  const on = d.selected_period === pp;
                  return (
                    <React.Fragment key={pp}>
                      <Pressable onPress={() => q({ period: pp })} accessibilityRole="tab" accessibilityState={{ selected: on }} accessibilityLabel={`Period ${pp}`}
                        style={{ width: 46, alignItems: 'center', paddingVertical: 8, borderRadius: 12, marginRight: 6, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
                        <Text style={{ fontWeight: '800', color: tfg(on ? '#fff' : C.ink) }}>P{pp}</Text>
                      </Pressable>
                      {pp === d.break_after_period ? <View style={{ width: 2, backgroundColor: tbg('#e2e8f0'), marginRight: 6, borderRadius: 1 }} /> : null}
                    </React.Fragment>
                  );
                })}
              </ScrollView>
              <View style={[s.card, { paddingVertical: 4 }]}>
                {(d.batch_arms || []).map((a: any, i: number) => {
                  const r2: any = busy.get(`${a.class_name}|${a.arm_name}`);
                  return (
                    <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                      <Text style={{ width: 96, fontWeight: '700', color: C.ink }}>{a.class_name} {a.arm_name}</Text>
                      <View style={{ width: 4, alignSelf: 'stretch', borderRadius: 2, marginRight: 10, backgroundColor: tbg(r2 ? hueOf(r2.subject.length) : '#e2e8f0') }} />
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: tfg(r2 ? C.ink : C.faint), fontWeight: r2 ? '600' : '400' }}>{r2 ? r2.subject : 'Free'}</Text>
                        {r2 ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{r2.teacher}</Text> : null}
                      </View>
                    </View>
                  );
                })}
              </View>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}
