import React, { useEffect, useMemo, useRef, useState } from 'react';
import { TextInput, View } from 'react-native';
import { api, Form, seemsOffline } from '../api';
import { sendOrQueue } from '../outbox';
import { haptic } from '../native';
import { useLoad } from '../useLoad';
import { Button, C, Card, Choices, Empty, ErrorBox, Loading, Screen, Section, Text } from '../ui';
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
  return (
    <Screen>
      <Section title={(d.terms?.find((t: any) => t.id === d.term_id)?.full_name || 'This term') + (d.offline && onlineFailed ? ' · offline' : '')} />
      <ScoreStrip kept={!!local?.has_selection || !!local?.sheet_key && !local?.missing} onOpen={() => navigation.navigate('Offline')} />
      {d.locked ? <Text style={{ color: C.bad, marginBottom: 10 }}>Results for this term are published. Ask an admin to unlock them before changing scores.</Text> : null}
      {d.offline && onlineFailed && d.missing ? <Card><Empty icon="cloud-offline-outline" text="This score sheet isn't kept on the phone. Connect to the internet, then turn it on in Working offline." /></Card> : null}
      {d.assignments?.length && !(d.offline && onlineFailed) ? (
        <Button title="Import from Excel, photo or paste" icon="cloud-upload-outline" kind="soft" style={{ marginBottom: 12 }}
          onPress={() => navigation.navigate('ScoreImports', { term_id: d.term_id, assignment_id: sel.assignment_id, class_subject_id: sel.class_subject_id })} />
      ) : null}
      {d.assignments?.length ? (
        <Choices items={d.assignments.map((a: any) => ({ value: a.id, label: a.display_name }))} value={sel.assignment_id}
          onChange={(v) => setSel({ assignment_id: v })} />
      ) : <Card><Empty icon="school-outline" text="You have no classes to enter scores for this term." /></Card>}
      {sel.assignment_id ? (d.class_subjects?.length ? (
        <Choices items={d.class_subjects.map((c: any) => ({ value: c.id, label: c.subject_name }))} value={sel.class_subject_id}
          onChange={(v) => setSel({ assignment_id: sel.assignment_id, class_subject_id: v })} />
      ) : <Card><Empty icon="book-outline" text="No subjects of yours in this class." /></Card>) : null}
      {sel.class_subject_id ? (
        <Choices items={(d.assessment_types || []).map((a: any) => ({ value: a.id, label: `${a.name} /${a.max_score}` }))}
          value={sel.assessment_type_id} onChange={(v) => setSel({ ...sel, assessment_type_id: v })} />
      ) : null}
      {page.loading && !local ? <Loading /> : null}
      {d.has_selection && (local || !page.loading) ? (
        <>
          <Card style={{ paddingVertical: 6 }}>
            <View style={{ flexDirection: 'row', paddingVertical: 8 }}>
              <Text style={{ flex: 1, color: C.muted, fontSize: 13 }}>{d.selected_subject} · {d.selected_assessment}</Text>
              <Text style={{ color: C.muted, fontSize: 13 }}>out of {max}</Text>
            </View>
            {(d.students_data || []).map((s: any, i: number) => {
              const v = vals[s.id] ?? '';
              const wrong = v.trim() !== '' && (isNaN(Number(v)) || Number(v) < 0 || Number(v) > max);
              return (
                <View key={s.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{i + 1}. {s.full_name}</Text>
                  <TextInput value={v} onChangeText={(t) => { dirty.current = selKey; setVals({ ...vals, [s.id]: t.replace(',', '.') }); }}
                    keyboardType="decimal-pad" placeholder="—" placeholderTextColor={C.faint} accessibilityLabel={`${s.full_name} score`}
                    style={{ width: 74, height: 40, borderRadius: 10, borderWidth: 1.5, textAlign: 'center', fontSize: 16, color: C.ink,
                      borderColor: tbd(wrong ? C.bad : C.line), backgroundColor: tbg(wrong ? '#fff1f2' : '#f8fafc') }} />
                </View>
              );
            })}
            {!d.students_data?.length ? <Empty icon="people-outline" text="No students in this class." /> : null}
          </Card>
          {bad ? <Text style={{ color: C.bad, textAlign: 'center', marginBottom: 10 }}>Scores must be between 0 and {max}.</Text> : null}
          {err ? <ErrorBox message={err} /> : null}
          {msg ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontWeight: '600' }}>{msg}</Text> : null}
          <Button title="Save scores" icon="save-outline" busy={busy} disabled={bad || !d.students_data?.length} onPress={save} />
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: 10 }}>Leave a box empty to skip that student.</Text>
        </>
      ) : null}
    </Screen>
  );
}
