import React, { useEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { act, canWrite, useSite } from '../../site';
import { ActionMenu, Blank, Head, PageView, Ring, SaveBar, TermClass, useNotice } from '../../kit';
import { Avatar, Button, C, F, Hero, Icon, Text } from '../../ui';
import { LIFT } from '../comms/NoticeCard';
import { Flow, subLine } from './common';
import { tbg, tfg, tbd } from '../../theme';

const RATINGS = [{ v: 5, l: 'Excellent' }, { v: 4, l: 'Very good' }, { v: 3, l: 'Good' }, { v: 2, l: 'Fair' }, { v: 1, l: 'Poor' }];
const COL: Record<number, string> = { 5: '#059669', 4: '#0d9488', 3: '#4f46e5', 2: '#d97706', 1: '#dc2626' };
const rLabel = (v: any) => (RATINGS.find((r) => String(r.v) === String(v)) || ({} as any)).l || '';

/** Behaviour (affective) ratings: each student, each trait, 1–5. */
export default function BehaviourScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/affective');
  const { notify, banner } = useNotice();
  const d = p.data;
  const k = (sid: number, t: string) => `${sid}_${t}`;
  const init = () => { const m: Record<string, string> = {}; (d?.students || []).forEach((s: any) => (d.traits || []).forEach((t: any) => { m[k(s.id, t.key)] = s.ratings?.[t.key] != null ? String(s.ratings[t.key]) : ''; })); return m; };
  const [vals, setVals] = useState<Record<string, string>>({});
  const base = useRef<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [cur, setCur] = useState(0);
  useEffect(() => { const m = init(); setVals(m); base.current = { ...m }; setCur(0); }, [d]); // eslint-disable-line
  const changed = Object.keys(vals).filter((x) => (vals[x] || '') !== (base.current[x] || '')).length;
  const ratedCount = (s: any) => d.traits.filter((t: any) => vals[k(s.id, t.key)]).length;
  const setOne = (sid: number, t: string, v: number) => setVals((m) => ({ ...m, [k(sid, t)]: String(v) }));
  const setRow = (sid: number, v: number) => setVals((m) => { const n = { ...m }; d.traits.forEach((t: any) => { n[k(sid, t.key)] = String(v); }); return n; });
  const fillEmpty = (v: number) => setVals((m) => { const n = { ...m }; Object.keys(n).forEach((x) => { if (!n[x]) n[x] = String(v); }); return n; });
  const save = async () => {
    setBusy(true);
    const fields: Record<string, any> = { term_id: d.term_id, assignment_id: d.assignment_id };
    d.students.forEach((s: any) => d.traits.forEach((t: any) => { fields[`r_${s.id}_${t.key}`] = vals[k(s.id, t.key)] ?? ''; }));
    const r = await act(d.submit_url, fields);
    setBusy(false);
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error || 'Could not save.');
  };
  const n = d?.students?.length || 0;
  const fullyRated = d?.has_students ? d.students.filter((s: any) => ratedCount(s) === d.traits.length).length : 0;
  return (
    <PageView p={p} footer={() => d?.has_students && canWrite(d, 'scores_enter') ? (
      <SaveBar text={changed ? `${changed} unsaved` : 'All saved'} sub={`${fullyRated}/${n} fully rated`}>
        <Button title="Save" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const st = d.has_students ? d.students[Math.min(cur, n - 1)] : null;
      return (
        <>
          <Head title="Behaviour ratings" sub={subLine(d) || 'Rate each student’s conduct'} right={d.has_students ? <ActionMenu title="Quick fill"
            items={RATINGS.slice(0, 3).map((r) => ({ icon: 'color-fill' as const, label: `Fill every empty box with ${r.v} (${r.l})`, onPress: () => fillEmpty(r.v) }))} /> : undefined} />
          {banner}
          <TermClass d={d} go={p.go} />
          <Flow d={d} current="affective" navigation={navigation} />
          {st ? (
            <>
              <Hero compact>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: 'rgba(255,255,255,0.7)', fontFamily: F.semi, fontSize: 13 }}>Fully rated</Text>
                    <Text style={{ fontFamily: F.head, color: '#fff', fontSize: 30 }}>{fullyRated}<Text style={{ fontSize: 17, color: 'rgba(255,255,255,0.65)' }}> of {n}</Text></Text>
                    <Text style={{ color: 'rgba(255,255,255,0.7)', fontSize: 12.5 }}>{d.traits.length} traits for each student</Text>
                  </View>
                  <Ring value={n ? (fullyRated / n) * 100 : 0} dark size={76} />
                </View>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 12 }}>
                  {RATINGS.map((r) => (
                    <View key={r.v} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: 'rgba(255,255,255,0.1)', borderRadius: 99, paddingHorizontal: 9, paddingVertical: 4, marginRight: 6, marginTop: 6 }}>
                      <View style={{ width: 8, height: 8, borderRadius: 4, backgroundColor: COL[r.v], marginRight: 5 }} />
                      <Text style={{ color: '#fff', fontSize: 12, fontFamily: F.semi }}>{r.v} {r.l}</Text>
                    </View>
                  ))}
                </View>
              </Hero>
              <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, marginHorizontal: -2 }}>
                {d.students.map((x: any, i: number) => {
                  const on = i === Math.min(cur, n - 1);
                  const full = ratedCount(x) === d.traits.length;
                  return (
                    <Pressable key={x.id} onPress={() => setCur(i)} accessibilityRole="button" accessibilityState={{ selected: on }} accessibilityLabel={`${x.full_name}${full ? ', fully rated' : ''}`}
                      style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 99, marginHorizontal: 3, backgroundColor: on ? C.ink : C.card }}>
                      {full ? <Icon name="checkmark-circle" size={15} color={on ? C.bg : tfg('#16a34a')} style={{ marginRight: 5 }} /> : null}
                      <Text style={{ color: on ? C.bg : C.slate, fontFamily: F.semi, fontSize: 13 }} numberOfLines={1}>{x.full_name.split(' ').slice(0, 2).join(' ')}</Text>
                    </Pressable>
                  );
                })}
              </ScrollView>
              <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 14 }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
                  <Pressable disabled={cur === 0} onPress={() => setCur(cur - 1)} hitSlop={8} accessibilityLabel="Previous student">
                    <Icon name="chevron-back" size={26} color={tfg(cur === 0 ? C.line : C.brand)} />
                  </Pressable>
                  <View style={{ flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center' }}>
                    <Avatar name={st.full_name} size={36} />
                    <View style={{ marginLeft: 10 }}>
                      <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{st.full_name}</Text>
                      <Text style={{ fontSize: 12, color: C.muted }}>Student {cur + 1} of {n} · {ratedCount(st)}/{d.traits.length} rated</Text>
                    </View>
                  </View>
                  <Pressable disabled={cur >= n - 1} onPress={() => setCur(cur + 1)} hitSlop={8} accessibilityLabel="Next student">
                    <Icon name="chevron-forward" size={26} color={tfg(cur >= n - 1 ? C.line : C.brand)} />
                  </Pressable>
                </View>
                <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: C.bg, borderRadius: 16, padding: 8, marginBottom: 6 }}>
                  <Text style={{ flex: 1, color: C.slate, fontWeight: '600' }}>Rate all traits</Text>
                  {RATINGS.map((r) => <Dot key={r.v} v={r.v} on={false} onPress={() => setRow(st.id, r.v)} />)}
                </View>
                {d.traits.map((t: any) => {
                  const v = vals[k(st.id, t.key)];
                  return (
                    <View key={t.key} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.ink }}>{t.label}</Text>
                        <Text style={{ fontSize: 12, color: tfg(v ? COL[Number(v)] : C.faint) }}>{rLabel(v) || 'Not rated'}</Text>
                      </View>
                      {[1, 2, 3, 4, 5].map((x) => <Dot key={x} v={x} on={String(v) === String(x)} onPress={() => setOne(st.id, t.key, x)} />)}
                    </View>
                  );
                })}
                {cur < n - 1 ? <Button title="Next student" iconRight="arrow-forward" kind="soft" onPress={() => setCur(cur + 1)} style={{ marginTop: 12 }} /> : null}
              </View>
            </>
          ) : d.selected ? (
            <Blank icon="people-outline" title="No students" text="No students are enrolled in this class for the term." />
          ) : (
            <Blank icon="hand-left-outline" title="Choose a class" text="Pick a term and class to rate behaviour." />
          )}
        </>
      );
    }}</PageView>
  );
}

function Dot({ v, on, onPress }: { v: number; on: boolean; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="radio" accessibilityState={{ checked: on }} accessibilityLabel={`${v} ${rLabel(v)}`}
      style={{ width: 36, height: 36, borderRadius: 18, marginLeft: 5, alignItems: 'center', justifyContent: 'center',
        backgroundColor: on ? tbg(COL[v]) : C.card, borderWidth: 1.5, borderColor: tbd(on ? COL[v] : C.line) }}>
      <Text style={{ fontWeight: '700', color: tfg(on ? '#fff' : COL[v]) }}>{v}</Text>
    </Pressable>
  );
}
