// Taking the register: one day (morning and afternoon) or a whole week.
import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { api } from '../../api';
import { actJson } from '../../site';
import { sendOrQueue } from '../../outbox';
import { haptic } from '../../native';
import { ActionMenu, Banner, Head, Meter, SaveBar, Seg } from '../../kit';
import { Button, C, ErrorBox, F, Icon, Loading, s, Screen, Text } from '../../ui';
import { Av, byGender, ClassChips, Ctx, DateStepper, fmtPct, GroupHead, niceDate, Pick, paramsOf, useAttCtx, useClassPick, WeekStepper } from './common';
import { tbg, tfg, tbd } from '../../theme';
import { getClass, getMeta, localToday, onAttStatus, saveLocal, syncAttendance } from '../../offline/attendance';
import { ClassDoc, dayInfo, Meta, previousTaken, rosterFor } from '../../offline/attMath';
import { OfflineStrip } from '../OfflineScreens';
import { useLeaveGuard } from '../../leaveGuard';

type Mark = { am: boolean; pm: boolean };

/** One session switch: soft green when present, solid red when absent (easy to spot). */
function Toggle({ on, label, onPress, a11y }: { on: boolean; label: string; onPress: () => void; a11y: string }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="switch" accessibilityState={{ checked: on }} accessibilityLabel={a11y} hitSlop={4}
      style={({ pressed }) => [{ width: 58, height: 38, borderRadius: 19, marginLeft: 6, flexDirection: 'row', alignItems: 'center', justifyContent: 'center',
        backgroundColor: on ? tbg('#dcfce7') : tbg('#ef4444') }, pressed && { transform: [{ scale: 0.95 }] }]}>
      <Icon name={on ? 'checkmark' : 'close'} size={15} color={on ? tfg('#15803d') : '#fff'} />
      <Text style={{ color: on ? tfg('#15803d') : '#fff', fontFamily: F.bold, fontSize: 13, marginLeft: 2 }}>{label}</Text>
    </Pressable>
  );
}

function useLoader<T>(fn: () => Promise<T> | null, deps: any[]) {
  const [st, setSt] = useState<{ data: T | null; error: string; loading: boolean }>({ data: null, error: '', loading: false });
  const run = async () => {
    const p = fn();
    if (!p) { setSt({ data: null, error: '', loading: false }); return; }
    setSt((x) => ({ ...x, loading: true, error: '' }));
    try { setSt({ data: await p, error: '', loading: false }); }
    catch (e: any) { setSt({ data: null, error: e?.message || 'Could not load.', loading: false }); }
  };
  useEffect(() => { run(); }, deps); // eslint-disable-line react-hooks/exhaustive-deps
  return { ...st, reload: run };
}

const clsName = (d: any, id: any) => {
  const a = (d?.assignments || d?.classes || []).find((x: any) => String(x.id ?? x.assignment_id) === String(id));
  return a?.display_name || a?.name || a?.label || 'class';
};

/** Today's register: everyone starts present; tap AM / PM, or a name for the whole day. */
/** The phone's own copy of a class register (kept for offline use), refreshed
 *  whenever a sync brings new marks. `checked` is false until we know. */
function useOfflineClass(cls: string) {
  const [st, setSt] = useState<{ checked: boolean; doc: ClassDoc | null; meta: Meta | null; for: string }>({ checked: false, doc: null, meta: null, for: '' });
  const [tick, setTick] = useState(0);
  useEffect(() => onAttStatus((x) => setTick(x.last_ok + x.classes)), []);
  useEffect(() => {
    let live = true;
    if (!cls) { setSt({ checked: true, doc: null, meta: null, for: '' }); return; }
    Promise.all([getClass(cls), getMeta()]).then(([doc, meta]) => {
      if (live) setSt({ checked: true, doc: doc && meta ? doc : null, meta: meta || null, for: cls });
    }).catch(() => live && setSt({ checked: true, doc: null, meta: null, for: cls }));
    return () => { live = false; };
  }, [cls, tick]);
  return st.for === cls || !cls ? st : { checked: false, doc: null, meta: null, for: '' };
}

export function AttMarkScreen({ route, navigation }: any) {
  const p = paramsOf(route);
  const ctx = useAttCtx(p.term_id);
  const d = ctx.data;
  const [cls, setCls] = useClassPick(d, p.assignment_id);
  const [date, setDate] = useState<string>(p.date || '');
  useEffect(() => { if (d && !date) setDate(d.today); }, [d]); // eslint-disable-line react-hooks/exhaustive-deps
  const off = useOfflineClass(cls);
  const local = off.doc && off.meta ? { doc: off.doc, meta: off.meta } : null;
  // Kept on this phone: read the register from the phone (instant, works offline).
  const localRoster = useMemo(() => {
    if (!local || !date) return null;
    const info = dayInfo(local.meta, date);
    const future = date > localToday();
    return { students: rosterFor(local.doc, date), class_name: local.doc.name, date, week_id: future ? null : info.week_id,
      school_day: info.school_day && !future, holiday: info.holiday, weekend: info.weekend, future };
  }, [local?.doc, local?.meta, date]); // eslint-disable-line react-hooks/exhaustive-deps
  const roster = useLoader<any>(() => (cls && date && off.checked && !local ? api.site('/attendance/api/roster', { assignment_id: cls, date }) : null),
    [cls, date, off.checked, !!local]);
  const r = localRoster || roster.data;
  const [marks, setMarks] = useState<Record<number, Mark>>({});
  const [saved, setSaved] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const dirty = useRef('');

  useEffect(() => {
    // A background sync must not wipe taps that haven't been saved yet.
    const key = cls + '|' + date;
    if (dirty.current === key) return;
    const m: Record<number, Mark> = {};
    (r?.students || []).forEach((x: any) => { m[x.enrollment_id] = { am: !!x.morning_present, pm: !!x.afternoon_present }; });
    setMarks(m); setSaved(''); setMsg(null);
  }, [r]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { dirty.current = ''; }, [cls, date]);
  const touch = () => { dirty.current = cls + '|' + date; };
  useLeaveGuard(navigation, () => !!dirty.current, 'marks');

  const list: any[] = r?.students || [];
  const get = (id: number) => marks[id] || { am: true, pm: true };
  const am = list.filter((x) => get(x.enrollment_id).am).length;
  const pm = list.filter((x) => get(x.enrollment_id).pm).length;
  const out = list.filter((x) => !get(x.enrollment_id).am && !get(x.enrollment_id).pm);
  const half = list.filter((x) => get(x.enrollment_id).am !== get(x.enrollment_id).pm);
  const sig = date + JSON.stringify(marks);
  const isSaved = saved === sig;
  const notSchool = r && r.school_day === false;
  const editable = r && list.length && !notSchool && r.week_id;

  const setAll = (sess: 'am' | 'pm' | 'all', v: boolean) => { touch(); setMarks(() => {
    const m: Record<number, Mark> = {};
    list.forEach((x) => { const c = get(x.enrollment_id); m[x.enrollment_id] = { am: sess === 'pm' ? c.am : v, pm: sess === 'am' ? c.pm : v }; });
    return m;
  }); };
  const flip = (id: number, sess: 'am' | 'pm') => { touch(); setMarks((m) => ({ ...m, [id]: { ...get(id), [sess]: !get(id)[sess] } })); };
  const flipBoth = (id: number) => { touch(); setMarks((m) => { const c = get(id); const v = !(c.am || c.pm); return { ...m, [id]: { am: v, pm: v } }; }); };

  const save = async () => {
    setBusy(true); setMsg(null);
    const full = list.filter((x) => get(x.enrollment_id).am && get(x.enrollment_id).pm).length;
    if (local) {
      try {
        await saveLocal(Number(cls), list.map((x) => ({ enrollment_id: x.enrollment_id, date, ...get(x.enrollment_id) })));
      } catch (e: any) { setBusy(false); haptic.error(); setMsg({ tone: 'error', text: `Couldn't save: ${e?.message || e}` }); return; }
      setBusy(false); setSaved(sig); dirty.current = ''; haptic.success();
      setMsg({ tone: 'success', text: `Saved for ${niceDate(date, true)}: ${full} of ${list.length} present all day.${d?.offline ? ' It will be sent when you\'re back online.' : ''}` });
      return;
    }
    const res = await sendOrQueue({ kind: 'json', url: '/attendance/api/mark', label: `Attendance · ${clsName(d, cls)} · ${niceDate(date)}`,
      body: { assignment_id: Number(cls), date, mode: 'dual',
        am: list.filter((x) => get(x.enrollment_id).am).map((x) => x.enrollment_id),
        pm: list.filter((x) => get(x.enrollment_id).pm).map((x) => x.enrollment_id) } });
    setBusy(false);
    if (!res.ok) { haptic.error(); setMsg({ tone: 'error', text: `Couldn't save: ${res.error}` }); return; }
    setSaved(sig); dirty.current = '';
    if (res.queued) { haptic.warn(); setMsg({ tone: 'warn', text: res.message }); return; }
    haptic.success();
    setMsg({ tone: 'success', text: `Saved for ${niceDate(date, true)}: ${full} of ${list.length} present all day.` });
  };
  const copyPrev = async () => {
    if (local) {
      const from = previousTaken(local.doc, local.meta, date);
      if (!from) { setMsg({ tone: 'warn', text: 'Nothing to copy from the previous school day.' }); return; }
      const m: Record<number, Mark> = {};
      rosterFor(local.doc, from).forEach((x) => { m[x.enrollment_id] = { am: x.morning_present, pm: x.afternoon_present }; });
      touch(); setMarks(m);
      setMsg({ tone: 'success', text: `Copied the marks from ${niceDate(from)}. Check them, then tap Save.` });
      return;
    }
    setBusy(true); setMsg(null);
    const res = await actJson('/attendance/api/copy-previous', { assignment_id: Number(cls), date });
    setBusy(false);
    if (!res.ok) { setMsg({ tone: 'error', text: `Couldn't copy: ${res.error}` }); return; }
    setMsg({ tone: res.copied ? 'success' : 'warn', text: res.copied ? `Copied ${res.copied} marks from ${niceDate(res.from)}.` : (res.note || 'Nothing to copy from the previous school day.') });
    roster.reload();
  };
  const reload = () => { if (local) syncAttendance(); else roster.reload(); };
  const loadingRoster = local ? false : roster.loading;

  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  if (!d.can_mark) return <Screen><Pick icon="lock-closed-outline" title="View only" text="Your account can see attendance reports but not mark registers." /></Screen>;

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <Screen refreshing={loadingRoster} onRefresh={reload}>
        <Head title="Take the register" sub={d.offline ? `${d.term?.name || ''} · offline` : d.term?.name}
          right={editable ? <ActionMenu title="Register" items={[
            { icon: 'checkmark-done', label: 'Everyone present', onPress: () => setAll('all', true) },
            { icon: 'close-circle-outline', label: 'Everyone absent', onPress: () => setAll('all', false) },
            { icon: 'sunny-outline', label: 'Clear morning (AM)', onPress: () => setAll('am', false) },
            { icon: 'moon-outline', label: 'Clear afternoon (PM)', onPress: () => setAll('pm', false) },
            { icon: 'copy-outline', label: 'Copy the previous school day', onPress: copyPrev },
            ...(local ? [{ icon: 'stats-chart-outline' as const, label: 'Class figures (works offline)', onPress: () => navigation.navigate('AttOfflineStats', { assignment_id: cls }) }] : []),
          ]} /> : null} />
        <ClassChips classes={d.classes} value={cls} onChange={setCls} />
        {date ? <DateStepper date={date} setDate={setDate} today={d.today} /> : null}
        <OfflineStrip kept={!!local} onOpen={() => navigation.navigate('Offline')} />
        {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
        {!cls ? <Pick icon="hand-left-outline" title="Pick a class" text="Choose a class above to load its register." />
          : !local && roster.error ? (d.offline
            ? <Pick icon="cloud-offline-outline" title="Not kept on this phone" text="This class's register isn't saved for offline use. Connect to the internet, then turn it on in Offline registers." />
            : <ErrorBox message={roster.error} onRetry={roster.reload} />)
          : !r ? <Loading />
          : notSchool ? <Pick icon="calendar-clear-outline" title={r.future ? 'Not yet' : 'Not a school day'}
              text={r.future ? "That day hasn't come yet." : r.holiday ? `${niceDate(r.date, true)} is ${r.holiday.type ? r.holiday.type.toLowerCase() : 'a holiday'}: ${r.holiday.reason}.` : r.weekend ? 'This date is a weekend.' : 'This date is not a school day.'} />
          : !list.length ? <Pick icon="people-outline" title="No students enrolled" text="This class has no active enrolments for the term." />
          : (
            <>
              <View style={s.card}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 17 }}>{r.class_name}</Text>
                    <Text style={{ color: C.muted, marginTop: 2, fontSize: 13.5 }}>{niceDate(r.date, true)} · {list.length} students</Text>
                  </View>
                  {isSaved ? (
                    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#dcfce7'), borderRadius: 99, paddingHorizontal: 10, paddingVertical: 4 }}>
                      <Icon name="checkmark-circle" size={14} color={tfg('#15803d')} />
                      <Text style={{ color: tfg('#15803d'), fontFamily: F.bold, fontSize: 12, marginLeft: 4 }}>Saved</Text>
                    </View>
                  ) : null}
                </View>
                <View style={{ flexDirection: 'row', gap: 10, marginTop: 14 }}>
                  {([['sunny-outline', 'Morning', am], ['moon-outline', 'Afternoon', pm]] as const).map(([ic, l, n]) => (
                    <View key={l} style={{ flex: 1, backgroundColor: tbg('#f6f7fb'), borderRadius: 16, padding: 12 }}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <Icon name={ic} size={14} color={C.muted} />
                        <Text style={{ fontSize: 12.5, color: C.muted, marginLeft: 5, fontFamily: F.medium }}>{l}</Text>
                      </View>
                      <Text style={{ fontFamily: F.head, fontSize: 22, color: n === list.length ? C.ink : tfg('#b91c1c'), marginTop: 4 }}>
                        {n}<Text style={{ fontSize: 14, color: C.faint }}> / {list.length}</Text></Text>
                      <Meter value={n} max={list.length} />
                    </View>
                  ))}
                </View>
                {!r.week_id ? <Text style={{ color: tfg('#b45309'), marginTop: 10 }}>This date is not in a school week, so it can't be saved.</Text> : null}
              </View>
              <View style={{ flexDirection: 'row', alignItems: 'flex-start', paddingHorizontal: 4, marginBottom: 6 }}>
                <Icon name={out.length || half.length ? 'person-remove-outline' : 'information-circle-outline'} size={17} color={tfg(out.length ? '#b91c1c' : C.muted)} style={{ marginRight: 6, marginTop: 1 }} />
                <Text style={{ flex: 1, color: tfg(out.length ? '#b91c1c' : C.muted), lineHeight: 19 }}>
                  {out.length ? `Absent all day: ${out.map((x) => x.name).join(', ')}${half.length ? ` · ${half.length} half day` : ''}`
                    : half.length ? `${half.length} student${half.length === 1 ? '' : 's'} out for half the day.`
                    : 'Everyone starts present. Tap AM or PM to mark a session absent, or tap a name for the whole day.'}</Text>
              </View>
              <View style={[s.card, { paddingVertical: 4 }]}>
                {byGender(list).map((g) => (
                  <View key={g.title}>
                    <GroupHead title={g.title} count={g.rows.length} />
                    {g.rows.map((x) => {
                      const c = get(x.enrollment_id);
                      const st = c.am && c.pm ? '' : c.am || c.pm ? 'half' : 'out';
                      return (
                        <View key={x.enrollment_id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                          <Pressable onPress={() => flipBoth(x.enrollment_id)} style={{ flex: 1, flexDirection: 'row', alignItems: 'center' }}
                            accessibilityLabel={`${x.name}: ${st === 'out' ? 'absent' : st === 'half' ? 'half day' : 'present'}. Tap for the whole day.`}>
                            <Av name={x.name} gender={x.gender} tone={st as any} />
                            <View style={{ flex: 1 }}>
                              <Text style={{ fontFamily: F.semi, fontSize: 15, color: tfg(st === 'out' ? '#b91c1c' : C.ink) }} numberOfLines={1}>{x.name}
                                {x.medical ? <Text style={{ color: tfg('#e11d48') }}>  ♥</Text> : null}</Text>
                              <Text style={{ fontSize: 12, color: C.muted }} numberOfLines={1}>{x.student_id}{st === 'out' ? ' · absent' : st === 'half' ? ' · half day' : ''}{x.medical ? ` · ${x.medical}` : ''}</Text>
                            </View>
                          </Pressable>
                          <Toggle on={c.am} label="AM" onPress={() => flip(x.enrollment_id, 'am')} a11y={`${x.name} present in the morning`} />
                          <Toggle on={c.pm} label="PM" onPress={() => flip(x.enrollment_id, 'pm')} a11y={`${x.name} present in the afternoon`} />
                        </View>
                      );
                    })}
                  </View>
                ))}
              </View>
            </>
          )}
      </Screen>
      {editable ? (
        <SaveBar text={`${am}/${list.length} AM · ${pm}/${list.length} PM`} sub={isSaved ? 'Saved' : 'Not saved yet'}>
          <Button title={isSaved ? 'Saved' : 'Save'} icon={isSaved ? 'checkmark-circle' : 'checkmark'} onPress={save} busy={busy} kind={isSaved ? 'soft' : 'primary'} style={{ minWidth: 120 }} />
        </SaveBar>
      ) : null}
    </View>
  );
}

/** A whole week at once: tap a box, a day (whole class) or a name (whole week). */
export function AttWeekScreen({ route }: any) {
  const p = paramsOf(route);
  const ctx = useAttCtx(p.term_id);
  const d: Ctx | null = ctx.data;
  const [cls, setCls] = useClassPick(d, p.assignment_id);
  const [week, setWeek] = useState('');
  useEffect(() => { if (d && !week) setWeek(String(d.default_week || d.weeks[0]?.id || '')); }, [d]); // eslint-disable-line react-hooks/exhaustive-deps
  const [split, setSplit] = useState(false);
  const data = useLoader<any>(() => (cls && week ? api.site('/attendance/api/week', { assignment_id: cls, week_id: week }) : null), [cls, week]);
  const [marks, setMarks] = useState<Record<number, Record<string, Mark>>>({});
  const [saved, setSaved] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  useEffect(() => {
    const m: any = {};
    (data.data?.students || []).forEach((x: any) => { m[x.enrollment_id] = { ...x.days }; });
    setMarks(m); setSaved(''); setMsg(null);
  }, [data.data]);

  const w = data.data;
  const days: any[] = w?.days || [];
  const list: any[] = w?.students || [];
  const cell = (e: number, dt: string): Mark => (marks[e] && marks[e][dt]) || { am: true, pm: true };
  const setCell = (e: number, dt: string, patch: Partial<Mark>) => setMarks((m) => ({ ...m, [e]: { ...m[e], [dt]: { ...cell(e, dt), ...patch } } }));
  const toggleCol = (dt: string) => {
    const v = !list.some((x) => { const c = cell(x.enrollment_id, dt); return c.am || c.pm; });
    setMarks((m) => { const n = { ...m }; list.forEach((x) => { n[x.enrollment_id] = { ...n[x.enrollment_id], [dt]: { am: v, pm: v } }; }); return n; });
  };
  const toggleRow = (e: number) => {
    const v = !days.some((dy) => { const c = cell(e, dy.date); return c.am || c.pm; });
    setMarks((m) => ({ ...m, [e]: Object.fromEntries(days.map((dy) => [dy.date, { am: v, pm: v }])) }));
  };
  const setAll = (v: boolean) => {
    const n: any = {};
    list.forEach((x) => { n[x.enrollment_id] = {}; days.forEach((dy) => { n[x.enrollment_id][dy.date] = { am: v, pm: v }; }); });
    setMarks(n);
  };
  const total = list.length * days.length * 2;
  const present = useMemo(() => list.reduce((t, x) => t + days.reduce((u, dy) => { const c = cell(x.enrollment_id, dy.date); return u + (c.am ? 1 : 0) + (c.pm ? 1 : 0); }, 0), 0),
    [marks, w]); // eslint-disable-line react-hooks/exhaustive-deps
  const rate = total ? (present / total) * 100 : 0;
  const sig = JSON.stringify(marks);
  const isSaved = saved === sig;

  const save = async () => {
    setBusy(true); setMsg(null);
    const out: any[] = [];
    list.forEach((x) => days.forEach((dy) => { const c = cell(x.enrollment_id, dy.date); out.push({ enrollment_id: x.enrollment_id, date: dy.date, am: !!c.am, pm: !!c.pm }); }));
    const res = await sendOrQueue({ kind: 'json', url: '/attendance/api/week/mark', label: `Attendance week ${w.week_number} · ${clsName(d, cls)}`,
      body: { assignment_id: Number(cls), week_id: Number(week), marks: out } });
    setBusy(false);
    if (!res.ok) { haptic.error(); setMsg({ tone: 'error', text: `Couldn't save: ${res.error}` }); return; }
    setSaved(sig);
    if (res.queued) { haptic.warn(); setMsg({ tone: 'warn', text: res.message }); return; }
    haptic.success();
    setMsg({ tone: 'success', text: `Week ${w.week_number} saved: ${days.length} days, ${list.length} students (${fmtPct(rate)} present).` });
  };

  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  if (!d.can_mark) return <Screen><Pick icon="lock-closed-outline" title="View only" text="Your account can see attendance reports but not mark registers." /></Screen>;
  const CW = split ? 52 : 40;
  const NW = 124;

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <Screen refreshing={data.loading} onRefresh={data.reload}>
        <Head title="Week grid" sub="Mark or fix a whole week"
          right={w && list.length && days.length ? <ActionMenu title="Week" items={[
            { icon: 'checkmark-done', label: 'Everyone present all week', onPress: () => setAll(true) },
            { icon: 'close-circle-outline', label: 'Everyone absent all week', onPress: () => setAll(false) },
          ]} /> : null} />
        <ClassChips classes={d.classes} value={cls} onChange={setCls} />
        <WeekStepper weeks={d.weeks} value={week} onChange={setWeek} current={d.default_week} />
        <Seg value={split ? 'split' : 'whole'} onChange={(v) => setSplit(v === 'split')} options={[{ value: 'whole', label: 'Whole day' }, { value: 'split', label: 'Morning / afternoon' }]} />
        {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
        {!cls ? <Pick icon="grid-outline" title="Pick a class and week" text="Mark a whole week at once — handy for catching up." />
          : data.error ? <ErrorBox message={data.error} onRetry={data.reload} />
          : !w ? <Loading />
          : !days.length ? <Pick icon="calendar-clear-outline" title="No school days" text="This week has only weekends or holidays." />
          : !list.length ? <Pick icon="people-outline" title="No students enrolled" text="This class has no active enrolments for the term." />
          : (
            <>
              <Text style={{ color: C.muted, marginBottom: 8, lineHeight: 19 }}>Tap a box to switch present / absent. Tap a day to flip the whole class, or a name for that student's whole week.</Text>
              <View style={[s.card, { padding: 0, overflow: 'hidden' }]}>
                <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                  <View>
                    <View style={{ flexDirection: 'row', backgroundColor: tbg('#f8fafc'), borderBottomWidth: 1, borderBottomColor: C.line }}>
                      <Text style={{ width: NW, padding: 10, fontWeight: '700', color: C.muted, fontSize: 12.5 }} numberOfLines={1}>Student</Text>
                      {days.map((dy) => {
                        const full = list.filter((x) => { const c = cell(x.enrollment_id, dy.date); return c.am && c.pm; }).length;
                        return (
                          <Pressable key={dy.date} onPress={() => toggleCol(dy.date)} accessibilityLabel={`Flip everyone on ${dy.label}`}
                            style={{ width: CW, alignItems: 'center', paddingVertical: 6 }}>
                            <Text style={{ fontWeight: '800', color: C.brand, fontSize: 12 }}>{String(dy.label).split(' ')[0]}</Text>
                            <Text style={{ fontSize: 10.5, color: C.muted }}>{full}/{list.length}</Text>
                          </Pressable>
                        );
                      })}
                    </View>
                    {byGender(list).map((g) => (
                      <View key={g.title}>
                        <Text style={[s.section, { paddingHorizontal: 10, paddingTop: 10, paddingBottom: 4 }]}>{g.title.toUpperCase()}</Text>
                        {g.rows.map((x) => {
                          const wk = days.filter((dy) => { const c = cell(x.enrollment_id, dy.date); return c.am && c.pm; }).length;
                          return (
                            <View key={x.enrollment_id} style={{ flexDirection: 'row', alignItems: 'center', borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                              <Pressable onPress={() => toggleRow(x.enrollment_id)} style={{ width: NW, paddingHorizontal: 10, paddingVertical: 8 }}
                                accessibilityLabel={`Flip ${x.name}'s whole week`}>
                                <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13.5 }} numberOfLines={1}>{x.name}</Text>
                                <Text style={{ fontSize: 11, color: C.muted }}>{wk}/{days.length} full days</Text>
                              </Pressable>
                              {days.map((dy) => {
                                const c = cell(x.enrollment_id, dy.date);
                                if (split) {
                                  return (
                                    <View key={dy.date} style={{ width: CW, alignItems: 'center', gap: 3, paddingVertical: 4 }}>
                                      {(['am', 'pm'] as const).map((k) => (
                                        <Pressable key={k} onPress={() => setCell(x.enrollment_id, dy.date, { [k]: !c[k] })} accessibilityLabel={`${x.name} ${dy.label} ${k === 'am' ? 'morning' : 'afternoon'}`}
                                          style={{ width: 42, height: 20, borderRadius: 6, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(c[k] ? '#dcfce7' : '#fee2e2') }}>
                                          <Text style={{ fontSize: 10, fontWeight: '800', color: tfg(c[k] ? '#15803d' : '#b91c1c') }}>{k.toUpperCase()}</Text>
                                        </Pressable>
                                      ))}
                                    </View>
                                  );
                                }
                                const st = c.am && c.pm ? 'on' : c.am || c.pm ? 'half' : 'off';
                                return (
                                  <View key={dy.date} style={{ width: CW, alignItems: 'center' }}>
                                    <Pressable onPress={() => { const v = !(c.am && c.pm); setCell(x.enrollment_id, dy.date, { am: v, pm: v }); }}
                                      accessibilityLabel={`${x.name} ${dy.label}`} accessibilityState={{ checked: st === 'on' }}
                                      style={{ width: 34, height: 34, borderRadius: 10, alignItems: 'center', justifyContent: 'center',
                                        backgroundColor: tbg(st === 'on' ? '#dcfce7' : st === 'half' ? '#fef3c7' : '#fee2e2') }}>
                                      <Icon name={st === 'on' ? 'checkmark' : st === 'half' ? 'contrast' : 'close'} size={17} color={tfg(st === 'on' ? '#15803d' : st === 'half' ? '#b45309' : '#b91c1c')} />
                                    </Pressable>
                                  </View>
                                );
                              })}
                            </View>
                          );
                        })}
                      </View>
                    ))}
                  </View>
                </ScrollView>
              </View>
            </>
          )}
      </Screen>
      {w && list.length && days.length ? (
        <SaveBar text={`${fmtPct(rate)} present this week`} sub={isSaved ? 'Saved' : 'Not saved yet'}>
          <Button title={isSaved ? 'Saved' : 'Save week'} icon={isSaved ? 'checkmark-circle' : 'checkmark'} onPress={save} busy={busy} kind={isSaved ? 'soft' : 'primary'} style={{ minWidth: 130 }} />
        </SaveBar>
      ) : null}
    </View>
  );
}

export { useLoader };
