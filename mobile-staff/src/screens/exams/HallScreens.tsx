import React, { useEffect, useRef, useState } from 'react';
import { Alert, Pressable, ScrollView, TextInput, View } from 'react-native';
import { act, download, downloadPost, useSite } from '../../site';
import { ActionMenu, Badge, Blank, Check, Head, PageView, SaveBar, Seg, Sheet, Tiles, useNotice, IconDot } from '../../kit';
import { Button, C, F, Field, Icon, s, Text } from '../../ui';
import { Panel } from '../results/charts';
import { tbg, tfg, tbd } from '../../theme';

/* Exam hall allocator: spread candidates from the chosen classes across
 * halls (balanced by gender, classes mixed so neighbours differ), seat them
 * in rows, then save, print or export the plan. */

const B = '/tools/exam-halls';
const CLASS_COLORS = ['#6366f1', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#14b8a6', '#f97316'];

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

/** Saved plans and a new allocation. */
export function ExamHallsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (d && !f) setF({ assignments: [], candidate_set: 'all', streams: [], balance_gender: true, diversify_classes: true, seats_per_row: '5',
      halls: [{ name: 'Main hall', capacity: '' }], main: 0 });
  }, [d]); // eslint-disable-line
  const picked = (d?.assignments || []).filter((a: any) => f?.assignments.includes(a.id));
  const cands = picked.reduce((n: number, a: any) => n + a.count, 0);
  const cap = (f?.halls || []).reduce((n: number, h: any) => n + (Number(h.capacity) || 0), 0);
  const setHall = (i: number, patch: any) => setF({ ...f, halls: f.halls.map((h: any, j: number) => (j === i ? { ...h, ...patch } : h)) });
  const fields = () => ({
    assignments: f.assignments, candidate_set: f.candidate_set, streams: f.streams,
    balance_gender: f.balance_gender ? 'on' : '', diversify_classes: f.diversify_classes ? 'on' : '',
    seats_per_row: f.seats_per_row || '5', hall_name: f.halls.map((h: any) => h.name), hall_capacity: f.halls.map((h: any) => h.capacity || '0'), main_hall: f.main,
  });
  const allocate = async () => {
    if (!f.assignments.length) return notify('error', 'Choose at least one class.');
    if (!f.halls.some((h: any) => Number(h.capacity) > 0)) return notify('error', 'Give at least one hall a capacity.');
    setBusy(true);
    const r = await act(B + '/allocate', fields());
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    navigation.navigate('ExamHallPlan', { result: r });
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Exam halls" sub="Seat candidates across halls, classes mixed" />
        {banner}
        {d.plans?.length ? (
          <Panel icon="bookmark" title="Saved plans">
            {d.plans.map((pl: any, i: number) => (
              <Pressable key={pl.id} onPress={() => navigation.navigate('ExamHallPlan', { url: `${B}/plans/${pl.id}` })}
                style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                <View style={{ marginRight: 12 }}><IconDot icon="grid-outline" tone="violet" /></View>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{pl.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{pl.total_students} candidates · {pl.hall_count} hall{pl.hall_count === 1 ? '' : 's'} · {(pl.created_at || '').slice(0, 10)}</Text>
                </View>
                <Icon name="chevron-forward" size={18} color={C.faint} />
              </Pressable>
            ))}
          </Panel>
        ) : null}
        {!d.has_term ? <Blank icon="calendar-outline" title="No active term" text="Set the current term first: the classes come from it." /> : f ? (
          <>
            <Panel icon="people" title="Who sits" sub={`${cands} candidate${cands === 1 ? '' : 's'} from ${picked.length} class${picked.length === 1 ? '' : 'es'}`}
              right={<Pressable onPress={() => setF({ ...f, assignments: f.assignments.length === d.assignments.length ? [] : d.assignments.map((a: any) => a.id) })}>
                <Text style={{ color: C.brand, fontWeight: '600' }}>{f.assignments.length === d.assignments.length ? 'None' : 'All'}</Text></Pressable>}>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                {(d.assignments || []).map((a: any) => {
                  const on = f.assignments.includes(a.id);
                  return (
                    <Pressable key={a.id} onPress={() => setF({ ...f, assignments: on ? f.assignments.filter((x: any) => x !== a.id) : [...f.assignments, a.id] })}
                      accessibilityState={{ selected: on }} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 12, borderWidth: 1.5,
                        borderColor: tbd(on ? C.brand : C.line), backgroundColor: tbg(on ? C.soft : '#fff') }}>
                      <Text style={{ fontWeight: '700', color: tfg(on ? C.brand : C.ink) }}>{a.label}</Text>
                      <Text style={{ fontSize: 12, color: C.muted }}>{a.count} students</Text>
                    </Pressable>
                  );
                })}
              </View>
              {!d.assignments?.length ? <Text style={{ color: C.muted }}>No classes with students this term.</Text> : null}
              <Text style={[s.label, { marginTop: 14 }]}>Candidates</Text>
              <Seg value={f.candidate_set} onChange={(v) => setF({ ...f, candidate_set: v })} options={Object.keys(d.candidate_sets || { all: 1 }).map((k) => ({ value: k, label: k === 'all' ? 'Everyone' : k.toUpperCase() + ' reg.' }))} />
              <Text style={s.label}>Streams (none = all)</Text>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                {(d.streams || []).map((st: string) => {
                  const on = f.streams.includes(st);
                  return (
                    <Pressable key={st} onPress={() => setF({ ...f, streams: on ? f.streams.filter((x: string) => x !== st) : [...f.streams, st] })}
                      style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(on ? C.brand : C.soft) }}>
                      <Text style={{ color: tfg(on ? '#fff' : C.brand), fontWeight: '600' }}>{st}</Text>
                    </Pressable>
                  );
                })}
              </View>
            </Panel>
            <Panel icon="business" title="Halls" sub={`${cap} seats${cands ? (cap >= cands ? ' · enough for everyone' : ` · ${cands - cap} short`) : ''}`}>
              {f.halls.map((h: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                  <Pressable onPress={() => setF({ ...f, main: i })} accessibilityLabel={`Main hall ${h.name}`} hitSlop={6} style={{ marginRight: 8 }}>
                    <Icon name={f.main === i ? 'star' : 'star-outline'} size={20} color={tfg(f.main === i ? '#f59e0b' : C.faint)} />
                  </Pressable>
                  <TextInput value={h.name} onChangeText={(v) => setHall(i, { name: v })} placeholder={`Hall ${i + 1}`} placeholderTextColor={C.faint} accessibilityLabel={`Hall ${i + 1} name`}
                    style={[s.inputWrap, { flex: 1, color: C.ink, fontSize: 15 }]} />
                  <TextInput value={String(h.capacity)} onChangeText={(v) => setHall(i, { capacity: v.replace(/\D/g, '') })} placeholder="Seats" keyboardType="number-pad" placeholderTextColor={C.faint}
                    accessibilityLabel={`Hall ${i + 1} seats`} style={[s.inputWrap, { width: 76, marginLeft: 8, color: C.ink, fontSize: 15, textAlign: 'center' }]} />
                  {f.halls.length > 1 ? (
                    <Pressable onPress={() => setF({ ...f, halls: f.halls.filter((_: any, j: number) => j !== i), main: f.main === i ? 0 : f.main > i ? f.main - 1 : f.main })} hitSlop={6} style={{ marginLeft: 8 }}>
                      <Icon name="close-circle" size={22} color={C.faint} />
                    </Pressable>
                  ) : null}
                </View>
              ))}
              <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>The starred hall is the main hall (filled first).</Text>
              <Button title="Add a hall" icon="add" kind="ghost" onPress={() => setF({ ...f, halls: [...f.halls, { name: '', capacity: '' }] })} />
            </Panel>
            <Panel icon="options" title="Seating">
              <Check label="Balance boys and girls across halls" value={f.balance_gender} onChange={(v) => setF({ ...f, balance_gender: v })} />
              <Check label="Mix classes so neighbours differ" value={f.diversify_classes} onChange={(v) => setF({ ...f, diversify_classes: v })} />
              <Text style={s.label}>Seats per row</Text>
              <Seg value={f.seats_per_row} onChange={(v) => setF({ ...f, seats_per_row: v })} options={['3', '4', '5', '6', '8'].map((n) => ({ value: n, label: n }))} />
            </Panel>
            <Button title="Allocate seats" icon="grid" busy={busy} onPress={allocate} style={{ marginBottom: 24 }} />
          </>
        ) : null}
      </>
    )}</PageView>
  );
}

/** An allocation (new, from the form) or a saved plan. */
export function ExamHallPlanScreen({ navigation, route }: any) {
  const saved = !!route.params?.url;
  const p = useSite(route.params?.url || B + '/');
  const [fresh, setFresh] = useState<any>(route.params?.result || null);
  const d = saved ? p.data : fresh;
  const { notify, banner } = useNotice();
  const [open, setOpen] = useState<number | null>(0);
  const [mode, setMode] = useState<'seats' | 'list'>('seats');
  const [naming, setNaming] = useState<string | null>(null);
  const [busy, setBusy] = useState('');
  const pl = d?.plan;
  const payload = d?.payload || {};
  const regen = async () => {
    setBusy('regen');
    const { seed, ...rest } = payload;
    const r = await act(B + '/allocate', rest);
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    setFresh(r); notify('success', 'New arrangement.');
  };
  const save = async () => {
    setBusy('save');
    const r = saved ? await act(`${B}/plans/${pl.id}/rename`, { plan_name: naming }) : await act(B + '/save', { ...payload, plan_name: naming });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    setNaming(null);
    if (saved) { notify('success', r.message); p.refresh(); return; }
    const id = (r.redirect || '').match(/plans\/(\d+)/)?.[1];
    if (id) navigation.replace('ExamHallPlan', { url: `${B}/plans/${id}` });
  };
  const exp = (format: string) => saved ? download(`${B}/plans/${pl.id}/export?format=${format}`, 'Exam halls')
    : downloadPost(B + '/pdf', { ...payload, format, plan_name: d.default_name }, 'Exam halls');
  const del = () => Alert.alert('Delete this plan?', pl.name, [{ text: 'Cancel', style: 'cancel' }, { text: 'Delete', style: 'destructive', onPress: async () => {
    const r = await act(`${B}/plans/${pl.id}/delete`); if (r.ok) navigation.goBack(); else notify('error', r.error);
  } }]);
  const body = () => {
    const res = d.result || {};
    const classes: string[] = res.classes || [];
    const color = (c: string) => CLASS_COLORS[Math.max(0, classes.indexOf(c)) % CLASS_COLORS.length];
    return (
      <>
        <Head title={pl ? pl.name : 'New allocation'} sub={`${res.total_students} candidates · ${(res.halls || []).length} halls · ${res.total_capacity} seats${d.term ? ' · ' + d.term : ''}`}
          right={<ActionMenu items={[
            !saved && { icon: 'refresh', label: 'Shuffle again', onPress: regen },
            { icon: saved ? 'create-outline' : 'bookmark-outline', label: saved ? 'Rename' : 'Save this plan', onPress: () => setNaming(pl ? pl.name : d.default_name || '') },
            { heading: 'Print and share' },
            { icon: 'document-outline', label: 'PDF (hall lists and seat plans)', onPress: () => exp('pdf') },
            { icon: 'grid-outline', label: 'Excel', onPress: () => exp('excel') },
            saved && { icon: 'images-outline', label: 'Images (zip)', onPress: () => exp('image') },
            saved && { heading: 'More' },
            saved && { icon: 'trash-outline', label: 'Delete plan', danger: true, onPress: del },
          ]} />} />
        {banner}
        <Tiles hero items={[{ label: 'Candidates', value: res.total_students }, { label: 'Seats', value: res.total_capacity, tone: res.total_capacity >= res.total_students ? 'good' : 'bad' },
          { label: 'Halls', value: (res.halls || []).length }, { label: 'Gender balanced', value: res.balanced_by_gender ? 'Yes' : 'No' }]} />
        {classes.length > 1 ? (
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 10, gap: 10 }}>
            {classes.map((c) => <View key={c} style={{ flexDirection: 'row', alignItems: 'center' }}><View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: tbg(color(c)), marginRight: 5 }} /><Text style={{ color: C.slate, fontSize: 13 }}>{c}</Text></View>)}
          </View>
        ) : null}
        <Seg value={mode} onChange={setMode} options={[{ value: 'seats', label: 'Seat plan' }, { value: 'list', label: 'Lists' }]} />
        {(res.halls || []).map((h: any, i: number) => {
          const g = h.gender || {};
          const isOpen = open === i;
          return (
            <View key={i} style={s.card}>
              <Pressable onPress={() => setOpen(isOpen ? null : i)} style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ marginRight: 12 }}><IconDot icon={h.is_main ? 'star' : 'business-outline'} tone={h.is_main ? 'amber' : 'indigo'} size={44} /></View>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 16 }}>{h.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{h.count} of {h.capacity} seats · {g.Male || 0} boys · {g.Female || 0} girls{h.seating?.conflicts ? ` · ${h.seating.conflicts} same-class neighbours` : ''}</Text>
                </View>
                <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} />
              </Pressable>
              <View style={{ height: 6, borderRadius: 3, backgroundColor: tbg('#eef2f7'), marginTop: 10, overflow: 'hidden' }}>
                <View style={{ width: `${Math.min(100, h.capacity ? (h.count / h.capacity) * 100 : 0)}%`, height: 6, borderRadius: 3, backgroundColor: h.count > h.capacity ? C.bad : C.brand }} />
              </View>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8 }}>
                {Object.keys(h.by_class || {}).map((c) => <Badge key={c} text={`${c}: ${h.by_class[c]}`} tint="slate" />)}
              </View>
              {isOpen && mode === 'seats' ? (
                <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginTop: 10 }}>
                  <View>
                    <View style={{ alignSelf: 'center', paddingHorizontal: 18, paddingVertical: 4, borderRadius: 6, backgroundColor: tbg('#f1f5f9'), marginBottom: 8 }}>
                      <Text style={{ fontSize: 11.5, color: C.muted, fontWeight: '700' }}>FRONT</Text>
                    </View>
                    {(h.seating?.rows || []).map((row: any[], ri: number) => (
                      <View key={ri} style={{ flexDirection: 'row', marginBottom: 6 }}>
                        {row.map((cell: any, ci: number) => (
                          <View key={ci} style={{ width: 74, height: 58, marginRight: 6, borderRadius: 10, padding: 5, backgroundColor: tbg(cell ? '#fff' : 'transparent'),
                            borderWidth: cell ? 1.5 : 1, borderStyle: cell ? 'solid' : 'dashed', borderColor: tbd(cell ? color(cell.student.class_name) : C.line) }}>
                            {cell ? (
                              <>
                                <Text style={{ fontSize: 10.5, color: C.faint, fontWeight: '700' }}>#{cell.seat}</Text>
                                <Text style={{ fontSize: 11.5, color: C.ink, fontWeight: '600' }} numberOfLines={2}>{cell.student.name}</Text>
                              </>
                            ) : null}
                          </View>
                        ))}
                      </View>
                    ))}
                  </View>
                </ScrollView>
              ) : null}
              {isOpen && mode === 'list' ? (
                <View style={{ marginTop: 8 }}>
                  {(h.students || []).map((st: any, k: number) => (
                    <View key={st.id || k} style={{ flexDirection: 'row', paddingVertical: 7, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                      <Text style={{ width: 28, color: C.faint, fontWeight: '700' }}>{k + 1}</Text>
                      <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{st.name}</Text>
                      <Text style={{ color: tfg(color(st.class_name)), fontSize: 12.5, fontWeight: '600' }}>{st.class_name} {st.arm}</Text>
                    </View>
                  ))}
                </View>
              ) : null}
            </View>
          );
        })}
        {!saved ? (
          <SaveBar text="Not saved yet" sub="Save to keep this exact arrangement">
            <Button title="Shuffle" icon="refresh" kind="ghost" busy={busy === 'regen'} onPress={regen} style={{ minHeight: 46, marginRight: 8 }} />
            <Button title="Save" icon="bookmark" onPress={() => setNaming(d.default_name || '')} style={{ minHeight: 46 }} />
          </SaveBar>
        ) : null}
        <Sheet open={naming !== null} title={saved ? 'Rename plan' : 'Save plan'} onClose={() => setNaming(null)}>
          <Field label="Name" value={naming || ''} onChangeText={setNaming} />
          <Button title="Save" icon="checkmark" busy={busy === 'save'} onPress={save} />
        </Sheet>
      </>
    );
  };
  if (!saved) return d ? <PageView p={{ data: d, error: '', loading: false, refresh: async () => {} }}>{body}</PageView> : <Blank icon="grid-outline" title="Nothing to show" />;
  return <PageView p={p}>{body}</PageView>;
}
