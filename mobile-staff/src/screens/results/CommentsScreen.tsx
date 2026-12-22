import React, { useEffect, useRef, useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';
import { act, canWrite, fmtNum, tone, useSite } from '../../site';
import { ActionMenu, Blank, Head, PageView, Ring, SaveBar, Search, Seg, TermClass, toneColor, useNotice } from '../../kit';
import { Avatar, Button, C, F, Hero, Icon, Text } from '../../ui';
import { LIFT } from '../comms/NoticeCard';
import { Flow, ordinal, subLine } from './common';
import { tbg, tfg, tbd } from '../../theme';

const PHRASES = [
  { min: 70, text: 'An excellent result. Keep it up!' },
  { min: 60, text: 'A very good performance. Keep working hard.' },
  { min: 50, text: 'A good result, but there is room to do better.' },
  { min: 40, text: 'A fair result. More effort is needed next term.' },
  { min: 0, text: 'A weak result. Needs to work much harder and seek help.' },
];
const EXTRAS = ['Hardworking and well-behaved.', 'Pays attention in class.', 'Should be more punctual.', 'Needs to improve in Mathematics.', 'Should read more at home.'];
const suggestFor = (avg: any) => (avg == null ? '' : (PHRASES.find((x) => avg >= x.min) || PHRASES[PHRASES.length - 1]).text);

/** Form-teacher and principal comments for every student in a class. */
export default function CommentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/comments');
  const { notify, banner } = useNotice();
  const d = p.data;
  const init = () => { const m: Record<string, string> = {}; (d?.students || []).forEach((s: any) => { m['t_' + s.id] = s.teacher_comment || ''; m['p_' + s.id] = s.principal_comment || ''; }); return m; };
  const [vals, setVals] = useState<Record<string, string>>({});
  const base = useRef<Record<string, string>>({});
  const [busy, setBusy] = useState(false);
  const [show, setShow] = useState('all');
  const [q, setQ] = useState('');
  useEffect(() => { const m = init(); setVals(m); base.current = { ...m }; }, [d]); // eslint-disable-line
  const changed = Object.keys(vals).filter((k) => (vals[k] || '') !== (base.current[k] || '')).length;
  const setV = (k: string, v: string) => setVals((m) => ({ ...m, [k]: v }));
  const append = (k: string, txt: string) => setVals((m) => { const cur = (m[k] || '').trim(); return { ...m, [k]: cur ? (/[.!]$/.test(cur) ? cur + ' ' : cur + '. ') + txt : txt }; });
  const fillSuggested = (which: string) => {
    let c = 0; const n = { ...vals };
    d.students.forEach((s: any) => { const k = which + '_' + s.id; if (!(n[k] || '').trim() && s.average != null) { n[k] = suggestFor(s.average); c += 1; } });
    setVals(n);
    notify(c ? 'success' : 'info', c ? `Suggested comments added for ${c} student(s) — review them, then save.` : 'Every student with results already has a comment.');
  };
  const save = async () => {
    setBusy(true);
    const fields: Record<string, any> = { term_id: d.term_id, assignment_id: d.assignment_id };
    d.students.forEach((s: any) => { fields['t_' + s.id] = vals['t_' + s.id] ?? ''; fields['p_' + s.id] = vals['p_' + s.id] ?? ''; });
    const r = await act(d.submit_url, fields);
    setBusy(false);
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error || 'Could not save.');
  };
  const n = d?.students?.length || 0;
  const tDone = (d?.students || []).filter((s: any) => (vals['t_' + s.id] || '').trim()).length;
  const pDone = (d?.students || []).filter((s: any) => (vals['p_' + s.id] || '').trim()).length;
  return (
    <PageView p={p} footer={() => d?.has_students && canWrite(d, 'scores_enter') ? (
      <SaveBar text={changed ? `${changed} unsaved` : 'All saved'} sub={`${tDone}/${n} teacher · ${pDone}/${n} principal`}>
        <Button title="Save" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const pm = Number(d.pass_mark) || 50;
      const term = q.trim().toLowerCase();
      const savedT = d.students.filter((s: any) => (base.current['t_' + s.id] || '').trim()).length;
      const savedP = d.students.filter((s: any) => (base.current['p_' + s.id] || '').trim()).length;
      const list = d.students.filter((s: any) => (!term || s.full_name.toLowerCase().includes(term))
        && (show === 'all' || (show === 't' && !(base.current['t_' + s.id] || '').trim()) || (show === 'p' && !(base.current['p_' + s.id] || '').trim())));
      return (
        <>
          <Head title="Report comments" sub={subLine(d) || 'Form teacher and principal comments'} right={d.has_students ? <ActionMenu title="Quick fill" items={[
            { icon: 'sparkles', label: 'Suggest form-teacher comments for empty boxes', onPress: () => fillSuggested('t') },
            { icon: 'sparkles', label: 'Suggest principal comments for empty boxes', onPress: () => fillSuggested('p') },
          ]} /> : undefined} />
          {banner}
          <TermClass d={d} go={p.go} />
          <Flow d={d} current="comments" navigation={navigation} />
          {d.has_students ? (
            <>
              <Hero compact>
                <Text style={{ color: 'rgba(255,255,255,0.7)', fontFamily: F.semi, fontSize: 13 }}>Comments written</Text>
                <View style={{ flexDirection: 'row', marginTop: 12 }}>
                  {[[tDone, 'Form teacher'], [pDone, 'Principal']].map(([x, l]) => (
                    <View key={String(l)} style={{ flex: 1, flexDirection: 'row', alignItems: 'center' }}>
                      <Ring value={n ? (Number(x) / n) * 100 : 0} dark size={64} />
                      <View style={{ marginLeft: 10, flex: 1 }}>
                        <Text style={{ fontFamily: F.head, color: '#fff', fontSize: 20 }}>{x}<Text style={{ fontSize: 14, color: 'rgba(255,255,255,0.65)' }}>/{n}</Text></Text>
                        <Text style={{ color: 'rgba(255,255,255,0.75)', fontSize: 12.5 }} numberOfLines={1}>{l}</Text>
                        <Text style={{ color: Number(x) === n ? '#86efac' : 'rgba(255,255,255,0.6)', fontSize: 12 }} numberOfLines={1}>{Number(x) === n ? 'All written' : `${n - Number(x)} to write`}</Text>
                      </View>
                    </View>
                  ))}
                </View>
              </Hero>
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <Seg value={show} onChange={setShow} options={[{ value: 'all', label: 'All', count: n }, { value: 't', label: 'No teacher', count: n - savedT }, { value: 'p', label: 'No principal', count: n - savedP }]} />
              {list.map((s: any) => {
                const sug = suggestFor(s.average);
                return (
                  <View key={s.id} style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 12 }]}>
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
                      <Avatar name={s.full_name} size={38} />
                      <View style={{ flex: 1, marginLeft: 10 }}>
                        <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{s.full_name}</Text>
                        <Text style={{ fontSize: 12.5, color: C.muted }}>
                          {s.average != null ? <>Average <Text style={{ fontWeight: '700', color: tfg(toneColor(tone(s.average, pm))) }}>{fmtNum(s.average)}</Text>{s.position ? ` · ${ordinal(s.position)} in class` : ''}</> : 'No results worked out yet'}</Text>
                      </View>
                      {(vals['t_' + s.id] || '').trim() && (vals['p_' + s.id] || '').trim() ? <Icon name="checkmark-circle" size={22} color={C.good} /> : null}
                    </View>
                    {[['t', 'Form teacher'], ['p', 'Principal']].map(([w, lbl]) => {
                      const k = w + '_' + s.id; const v = vals[k] ?? '';
                      return (
                        <View key={w} style={{ marginBottom: 8 }}>
                          <Text style={{ fontSize: 12.5, fontFamily: F.bold, color: C.muted, marginBottom: 6 }}>{lbl}</Text>
                          <TextInput value={v} onChangeText={(x) => setV(k, x)} multiline editable={canWrite(d, 'scores_enter')}
                            placeholder={sug ? `e.g. ${sug}` : 'Write a comment…'} placeholderTextColor={C.faint} accessibilityLabel={`${lbl} comment for ${s.full_name}`}
                            style={{ minHeight: 60, borderRadius: 16, padding: 12, fontSize: 15, color: C.ink, textAlignVertical: 'top', backgroundColor: C.bg }} />
                          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 6 }}>
                            {sug && !v.trim() ? <Chip text="Use suggestion" icon onPress={() => setV(k, sug)} /> : null}
                            {w === 't' ? EXTRAS.slice(0, 3).map((x) => <Chip key={x} text={'+ ' + x.replace(/\.$/, '')} onPress={() => append(k, x)} />) : null}
                          </View>
                        </View>
                      );
                    })}
                  </View>
                );
              })}
              {!list.length ? <Text style={{ color: C.muted, textAlign: 'center', padding: 16 }}>{show === 'all' ? 'No students match.' : 'Nothing missing here — well done.'}</Text> : null}
            </>
          ) : d.selected ? (
            <Blank icon="people-outline" title="No students" text="No students are enrolled in this class for the term." />
          ) : (
            <Blank icon="hand-left-outline" title="Choose a class" text="Pick a term and class to write report comments." />
          )}
        </>
      );
    }}</PageView>
  );
}

function Chip({ text, onPress, icon }: { text: string; onPress: () => void; icon?: boolean }) {
  return (
    <Pressable onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(icon ? C.soft : '#f1f5f9'), borderRadius: 999, paddingHorizontal: 10, paddingVertical: 5 }}>
      {icon ? <Icon name="sparkles" size={12} color={C.brand} style={{ marginRight: 4 }} /> : null}
      <Text style={{ fontSize: 12.5, color: tfg(icon ? C.brand : C.slate) }}>{text}</Text>
    </Pressable>
  );
}
