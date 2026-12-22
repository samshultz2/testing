import React, { useEffect, useMemo, useRef, useState } from 'react';
import { TextInput, View } from 'react-native';
import { api, Form, seemsOffline } from '../api';
import { sendOrQueue } from '../outbox';
import { haptic } from '../native';
import { useLoad } from '../useLoad';
import { Button, C, Card, Choices, Empty, ErrorBox, F, Icon, Loading, Screen, Section, Text } from '../ui';
import { SaveBar } from '../kit';
import { tbg, tfg, tbd } from '../theme';
import { getScoreMeta, getSheet, onScoreStatus, saveScoresLocal, scoreStatus, syncScores, ScoreMeta, SheetDoc, sheetKey } from '../offline/scores';
import { ScoreStrip } from './OfflineScreens';
import { useLeaveGuard } from '../leaveGuard';

/** Score entry: class → subject → column (CA1, Exam…) → one score per student.
 *  The website's own score page decides what this person may enter. */
/** The score page built from the sheets kept on the phone: used for a kept
 *  sheet (instant, works offline) and for choosing a class with no connection. */
function useLocalScores(sel: { assignment_id?: number; class_subject_id?: number; assessment_type_id?: number }, onlineFailed: boolean) {
  const [meta, setMeta] = useState<ScoreMeta | null>(null);
  const [doc, setDoc] = useState<SheetDoc | null>(null);
  const [tick, setTick] = useState('');
  useEffect(() => onScoreStatus((x) => setTick(`${x.last_ok}|${x.sheets}|${x.pending}`)), []);
  const k = sel.assignment_id && sel.class_subject_id ? sheetKey(sel.assignment_id, sel.class_subject_id) : '';
  useEffect(() => {
    let live = true;
    Promise.all([getScoreMeta(), k ? getSheet(k) : Promise.resolve(null)])
      .then(([m, x]) => { if (live) { setMeta(m); setDoc(x); } }).catch(() => {});
    return () => { live = false; };
  }, [k, tick]);
  // opening a kept sheet: send anything waiting and refresh it if it's been a while
  useEffect(() => { if (doc?.key) syncScores(); }, [doc?.key]);
  const active = !!meta?.term && (!!doc || onlineFailed);
  const d = useMemo(() => {
    if (!active || !meta?.term) return null;
    const asg = new Map<number, string>();
    meta.sheets.forEach((x) => asg.set(x.assignment_id, x.class_name));
    const mine = meta.sheets.filter((x) => x.assignment_id === sel.assignment_id);
    const info = mine.find((x) => x.class_subject_id === sel.class_subject_id);
    const col = info?.columns.find((c) => c.id === sel.assessment_type_id);
    const has = !!(info && col && doc);
    return {
      offline: true, term_id: meta.term.id, terms: [{ id: meta.term.id, full_name: meta.term.name }], locked: meta.locked,
      may_edit: info?.may_edit ?? true,
      assignments: [...asg].map(([id, display_name]) => ({ id, display_name })),
      class_subjects: mine.map((x) => ({ id: x.class_subject_id, subject_name: x.subject, kept: !!doc && x.key === doc.key })),
      assessment_types: (info?.columns || []).map((c) => ({ id: c.id, name: c.name, max_score: c.max })),
      has_selection: has, max_score: col?.max || 0, selected_subject: info?.subject || '', selected_assessment: col?.name || '',
      students_data: has ? doc!.students.map((st) => {
        const v = doc!.scores[String(st.id)]?.[String(col!.id)];
        return { id: st.id, full_name: st.name, gender: st.gender, score: v && v[0] !== null ? v[0] : '' };
      }) : [],
      sheet_key: info?.key || '', missing: !!info && !doc,
    };
  }, [active, meta, doc, sel.assignment_id, sel.class_subject_id, sel.assessment_type_id]);
  return d;
}

export default function ScoresScreen({ navigation }: any) {
  const [sel, setSel] = useState<{ assignment_id?: number; class_subject_id?: number; assessment_type_id?: number }>({});
  const page = useLoad(() => api.web('scores', sel), [sel.assignment_id, sel.class_subject_id, sel.assessment_type_id]);
  // Known to be offline: the sheets on the phone at once, no wait for the school.
  const onlineFailed = (!!page.error && !page.data) || (!page.data && seemsOffline());
  const local: any = useLocalScores(sel, onlineFailed || /connection/i.test(page.error));
  const [vals, setVals] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const d: any = local || page.data;
  const dirty = useRef('');
  const selKey = `${sel.assignment_id}|${sel.class_subject_id}|${sel.assessment_type_id}`;
  useLeaveGuard(navigation, () => !!dirty.current, 'scores');

  useEffect(() => {
    if (!d) return;
    // a background sync must not wipe scores typed but not saved yet
    if (dirty.current !== selKey) {
      const v: Record<number, string> = {};
      (d.students_data || []).forEach((s: any) => { v[s.id] = s.score === '' || s.score === null ? '' : String(s.score); });
      setVals(v); setMsg(''); setErr('');
    }
    // a single class or subject is picked for you
    if (!sel.assignment_id && d.assignments?.length === 1) setSel({ assignment_id: d.assignments[0].id });
    else if (sel.assignment_id && !sel.class_subject_id && d.class_subjects?.length === 1)
      setSel({ ...sel, class_subject_id: d.class_subjects[0].id });
  }, [d]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { dirty.current = ''; }, [selKey]);

  const max = Number(d?.max_score || 0);
  const bad = Object.values(vals).some((v) => v.trim() !== '' && (isNaN(Number(v)) || Number(v) < 0 || Number(v) > max));

  const save = async () => {
    setBusy(true); setErr(''); setMsg('');
    try {
      if (local) {
        const n = await saveScoresLocal(local.sheet_key, Number(sel.assessment_type_id), (d.students_data || []).map((s: any) => {
          const v = (vals[s.id] || '').trim();
          return { student_id: s.id, score: v === '' ? null : Number(v) };
        }));
        dirty.current = ''; haptic.success();
        setMsg(n ? `${n} score${n === 1 ? '' : 's'} saved${scoreStatus().error === 'offline' || onlineFailed ? '. They will be sent when you\'re back online.' : '.'}` : 'Nothing changed.');
        return;
      }
      const f = new Form({ term_id: d.term_id, assignment_id: sel.assignment_id, class_subject_id: sel.class_subject_id,
        assessment_type_id: sel.assessment_type_id });
      (d.students_data || []).forEach((s: any) => { f.add('student_id[]', s.id); f.add('score[]', (vals[s.id] || '').trim()); });
      const subj = d.class_subjects?.find((c: any) => c.id === sel.class_subject_id)?.subject_name || 'Scores';
      const r = await sendOrQueue({ kind: 'web', url: 'scores/save', body: f.pairs, label: `Scores · ${subj}` });
      if (!r.ok) throw new Error(r.error);
      if (r.queued) haptic.warn(); else haptic.success();
      dirty.current = '';
      setMsg(r.message || 'Saved.');
    } catch (e: any) { haptic.error(); setErr(e.message); } finally { setBusy(false); }
  };

  if (page.loading && !d) return <Loading page />;
  if (page.error && !d) return <Screen><ErrorBox message={page.error} onRetry={page.reload} /></Screen>;
  if (!d) return null;
  const total = (d.students_data || []).length;
  const filled = (d.students_data || []).filter((x: any) => { const v = (vals[x.id] || '').trim(); return v !== '' && !isNaN(Number(v)) && Number(v) >= 0 && Number(v) <= max; }).length;
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
    <Screen>
      <Section title={(d.terms?.find((t: any) => t.id === d.term_id)?.full_name || 'This term') + (d.offline && onlineFailed ? ' · offline' : '')} />
      <ScoreStrip kept={!!local?.has_selection || !!local?.sheet_key && !local?.missing} onOpen={() => navigation.navigate('Offline')} />
      {d.locked ? <Text style={{ color: C.bad, marginBottom: 10 }}>Results for this term are published. Ask an admin to unlock them before changing scores.</Text> : null}
      {d.offline && onlineFailed && d.missing ? <Card><Empty icon="cloud-offline-outline" text="This score sheet isn't kept on the phone. Connect to the internet, then turn it on in Working offline." /></Card> : null}
      {d.assignments?.length && !(d.offline && onlineFailed) ? (
        <Button title="Import from Excel, photo or paste" icon="cloud-upload-outline" kind="soft" style={{ marginBottom: 12 }}
          onPress={() => navigation.navigate('ScoreImports', { term_id: d.term_id, assignment_id: sel.assignment_id, class_subject_id: sel.class_subject_id })} />
      ) : null}
      {d.assignments?.length ? <Step n={1} label="Class" /> : null}
      {d.assignments?.length ? (
        <Choices items={d.assignments.map((a: any) => ({ value: a.id, label: a.display_name }))} value={sel.assignment_id}
          onChange={(v) => setSel({ assignment_id: v })} />
      ) : <Card><Empty icon="school-outline" text="You have no classes to enter scores for this term." /></Card>}
      {sel.assignment_id && d.class_subjects?.length ? <Step n={2} label="Subject" /> : null}
      {sel.assignment_id ? (d.class_subjects?.length ? (
        <Choices items={d.class_subjects.map((c: any) => ({ value: c.id, label: c.subject_name }))} value={sel.class_subject_id}
          onChange={(v) => setSel({ assignment_id: sel.assignment_id, class_subject_id: v })} />
      ) : <Card><Empty icon="book-outline" text="No subjects of yours in this class." /></Card>) : null}
      {sel.class_subject_id ? <Step n={3} label="Score column" /> : null}
      {sel.class_subject_id ? (
        <Choices items={(d.assessment_types || []).map((a: any) => ({ value: a.id, label: `${a.name} /${a.max_score}` }))}
          value={sel.assessment_type_id} onChange={(v) => setSel({ ...sel, assessment_type_id: v })} />
      ) : null}
      {page.loading && !local ? <Loading /> : null}
      {d.has_selection && (local || !page.loading) ? (
        <>
          <Card style={{ paddingTop: 16, paddingBottom: 6 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 17 }} numberOfLines={1}>{d.selected_subject}</Text>
                <Text style={{ color: C.muted, fontSize: 13.5, marginTop: 1 }}>{d.selected_assessment} · out of {max}</Text>
              </View>
              <View style={{ alignItems: 'flex-end' }}>
                <Text style={{ fontFamily: F.head, fontSize: 20, color: filled === total && total ? tfg('#15803d') : C.ink }}>{filled}<Text style={{ fontSize: 13, color: C.faint }}> / {total}</Text></Text>
                <Text style={{ color: C.muted, fontSize: 12 }}>entered</Text>
              </View>
            </View>
            <View style={{ height: 6, borderRadius: 6, backgroundColor: C.line, marginTop: 12, marginBottom: 6, overflow: 'hidden' }}>
              <View style={{ width: `${total ? (filled / total) * 100 : 0}%`, height: '100%', borderRadius: 6, backgroundColor: filled === total ? tbg('#16a34a') : C.brand }} />
            </View>
            {(d.students_data || []).map((s: any, i: number) => {
              const v = vals[s.id] ?? '';
              const wrong = v.trim() !== '' && (isNaN(Number(v)) || Number(v) < 0 || Number(v) > max);
              const has = v.trim() !== '' && !wrong;
              return (
                <View key={s.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ width: 28, height: 28, borderRadius: 14, backgroundColor: tbg(has ? '#dcfce7' : '#f1f5f9'), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                    {has ? <Icon name="checkmark" size={14} color={tfg('#15803d')} />
                      : <Text style={{ color: C.muted, fontFamily: F.bold, fontSize: 11.5 }}>{i + 1}</Text>}
                  </View>
                  <Text style={{ flex: 1, color: C.ink, fontFamily: F.medium, fontSize: 15 }} numberOfLines={1}>{s.full_name}</Text>
                  <TextInput value={v} onChangeText={(t) => { dirty.current = selKey; setVals({ ...vals, [s.id]: t.replace(',', '.') }); }}
                    keyboardType="decimal-pad" placeholder="–" placeholderTextColor={C.faint} accessibilityLabel={`${s.full_name} score`}
                    style={{ width: 70, height: 42, borderRadius: 14, borderWidth: wrong ? 1.5 : 0, textAlign: 'center', fontSize: 17, fontFamily: F.bold,
                      color: wrong ? C.bad : C.ink, borderColor: C.bad, backgroundColor: tbg(wrong ? '#fff1f2' : has ? '#eef2ff' : '#f3f5f9'), outlineStyle: 'none' } as any} />
                </View>
              );
            })}
            {!d.students_data?.length ? <Empty icon="people-outline" text="No students in this class." /> : null}
          </Card>
          {bad ? <Text style={{ color: C.bad, textAlign: 'center', marginBottom: 10 }}>Scores must be between 0 and {max}.</Text> : null}
          {err ? <ErrorBox message={err} /> : null}
          {msg ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontFamily: F.semi }}>{msg}</Text> : null}
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: 4, marginBottom: 12 }}>Leave a box empty to skip that student.</Text>
        </>
      ) : null}
    </Screen>
    {d.has_selection && (local || !page.loading) && d.students_data?.length ? (
      <SaveBar text={`${filled} of ${total} entered`} sub={bad ? `Scores must be 0 to ${max}` : `${d.selected_subject} · ${d.selected_assessment}`}>
        <Button title="Save" icon="checkmark" busy={busy} disabled={bad} onPress={save} style={{ minWidth: 120 }} />
      </SaveBar>
    ) : null}
    </View>
  );
}

/** "① Class" — the step label above each row of choices. */
function Step({ n, label }: { n: number; label: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8, marginLeft: 2 }}>
      <View style={{ width: 20, height: 20, borderRadius: 10, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 7 }}>
        <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 11 }}>{n}</Text>
      </View>
      <Text style={{ color: C.muted, fontFamily: F.semi, fontSize: 13 }}>{label}</Text>
    </View>
  );
}
