import React, { useEffect, useMemo, useState } from 'react';
import { ScrollView, TextInput, View } from 'react-native';
import { act, canWrite, fmtNum, openUrl, pct, tone, useSite } from '../../site';
import { Blank, Head, PageView, SaveBar, TermClass, toneColor, useNotice } from '../../kit';
import { Button, C, Card, Choices, Text } from '../../ui';
import { Flow, subLine } from './common';
import { tbg, tfg, tbd } from '../../theme';
import { sendOrQueue } from '../../outbox';
import { haptic } from '../../native';

/** Whole-class grid: every assessment of a subject for every student, one
 *  subject at a time (as on a phone on the website), saved together. */
export default function BulkEntryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/bulk-entry');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [cells, setCells] = useState<Record<string, any>>({});
  const [only, setOnly] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) { setCells(d.scores || {}); if (d.class_subjects?.length && !d.class_subjects.some((c: any) => String(c.id) === only)) setOnly(String(d.class_subjects[0].id)); } }, [d]); // eslint-disable-line
  const key = (sid: number, csid: number, atid: number) => `${sid}_${csid}_${atid}`;
  const changed = useMemo(() => d ? Object.keys({ ...(d.scores || {}), ...cells }).filter((k) => String(cells[k] ?? '') !== String(d.scores?.[k] ?? '')).length : 0, [cells, d]);
  const colsOf = (cs: any) => cs.cols || d.assessment_types;
  const bad = (v: any, at: any) => v !== '' && v != null && (Number(v) < 0 || Number(v) > (Number(at.max_score) || 100) || !Number.isFinite(Number(v)));
  const save = async () => {
    const invalid = d.students.some((st: any) => d.class_subjects.some((cs: any) => colsOf(cs).some((at: any) => bad(cells[key(st.id, cs.id, at.id)], at))));
    if (invalid) return notify('error', 'Some scores are above the maximum or not numbers (shown in red). Fix them, then save.');
    setBusy(true);
    const fields: Record<string, any> = { term_id: d.term_id, assignment_id: d.assignment_id };
    d.students.forEach((st: any) => d.class_subjects.forEach((cs: any) => colsOf(cs).forEach((at: any) => {
      fields['s_' + key(st.id, cs.id, at.id)] = cells[key(st.id, cs.id, at.id)] ?? '';
    })));
    const r = await sendOrQueue({ kind: 'form', url: d.submit_url, body: fields, label: `Scores grid · ${subLine(d) || 'class'}` });
    setBusy(false);
    if (r.ok && r.queued) { haptic.warn(); notify('warn' as any, r.message); }
    else if (r.ok) { haptic.success(); notify('success', r.message); p.refresh(); } else { haptic.error(); notify('error', r.error || 'Could not save.'); }
  };
  return (
    <PageView p={p} footer={() => d && d.has_grid && canWrite(d, 'scores_enter') ? (
      <SaveBar text={changed ? `${changed} unsaved change${changed === 1 ? '' : 's'}` : 'All saved'} sub="Blank clears a score · positions update on save">
        <Button title="Save all" icon="save" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const cs = d.class_subjects.find((c: any) => String(c.id) === only);
      const filled = (c: any) => d.students.reduce((a: number, st: any) => a + colsOf(c).filter((at: any) => (cells[key(st.id, c.id, at.id)] ?? '') !== '').length, 0);
      return (
        <>
          <Head title="Whole-class grid" sub={subLine(d) || 'Every subject for a class on one screen'} />
          {banner}
          <TermClass d={d} go={p.go} />
          <Flow d={d} current="scores" navigation={navigation} />
          {d.assignment_id && d.nav?.flow?.scores ? (
            <Button title="One subject at a time" icon="create-outline" kind="ghost" onPress={() => openUrl(navigation, d.nav.flow.scores)} style={{ marginBottom: 12 }} />
          ) : null}
          {d.has_grid && cs ? (
            <>
              <Choices value={only} onChange={(v) => setOnly(String(v))}
                items={d.class_subjects.map((c: any) => ({ value: String(c.id), label: `${c.subject_name} · ${pct(filled(c), d.students.length * colsOf(c).length)}%` }))} />
              <Card style={{ padding: 0, overflow: 'hidden' }}>
                <ScrollView horizontal>
                  <View>
                    <View style={{ flexDirection: 'row', backgroundColor: tbg('#f8fafc'), borderBottomWidth: 1, borderBottomColor: C.line }}>
                      <Text style={{ width: 150, padding: 10, fontWeight: '700', color: C.slate }}>Student</Text>
                      {colsOf(cs).map((at: any) => (
                        <View key={at.id} style={{ width: 62, padding: 8, alignItems: 'center' }}>
                          <Text style={{ fontWeight: '700', color: C.slate, fontSize: 13 }}>{at.short_name}</Text>
                          <Text style={{ fontSize: 11, color: C.faint }}>/{at.max_score}</Text>
                        </View>
                      ))}
                      <Text style={{ width: 62, padding: 10, fontWeight: '700', color: C.slate, textAlign: 'center' }}>Total</Text>
                    </View>
                    {d.students.map((st: any, i: number) => {
                      let t = 0; let any = false;
                      const inputs = colsOf(cs).map((at: any) => {
                        const k = key(st.id, cs.id, at.id); const v = cells[k] ?? '';
                        if (v !== '' && Number.isFinite(Number(v))) { t += Number(v); any = true; }
                        return (
                          <View key={k} style={{ width: 62, padding: 4 }}>
                            <TextInput value={v === null ? '' : String(v)} keyboardType="decimal-pad" selectTextOnFocus
                              editable={canWrite(d, 'scores_enter')} accessibilityLabel={`${st.full_name} ${cs.subject_name} ${at.name}`}
                              onChangeText={(x) => setCells((m) => ({ ...m, [k]: x }))}
                              style={{ height: 40, borderRadius: 10, borderWidth: 1.5, textAlign: 'center', fontSize: 15, color: C.ink,
                                borderColor: tbd(bad(v, at) ? C.bad : C.line), backgroundColor: tbg(bad(v, at) ? '#fff1f2' : '#fff') }} />
                          </View>
                        );
                      });
                      return (
                        <View key={st.id} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(i % 2 ? '#fcfcfd' : '#fff') }}>
                          <Text style={{ width: 150, paddingHorizontal: 10, color: C.ink }} numberOfLines={2}>{st.full_name}</Text>
                          {inputs}
                          <Text style={{ width: 62, textAlign: 'center', fontWeight: '700', color: tfg(any ? toneColor(tone(t, d.pass_mark || 50)) : C.faint) }}>{any ? fmtNum(t) : '–'}</Text>
                        </View>
                      );
                    })}
                  </View>
                </ScrollView>
              </Card>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{colsOf(cs).map((at: any) => `${at.short_name} = ${at.name}`).join(' · ')}</Text>
            </>
          ) : d.assignment_id ? (
            <Blank icon="information-circle-outline" title="Nothing to enter" text="This class has no subjects you can enter, or no enrolled students yet." />
          ) : (
            <Blank icon="hand-left-outline" title="Choose a class" text="Pick a term and class to enter every subject’s scores on one grid." />
          )}
        </>
      );
    }}</PageView>
  );
}
