import React from 'react';
import { ScrollView, View } from 'react-native';
import { download, fmtNum, tone, useSite } from '../../site';
import { Blank, Head, PageView, Select, Tiles, toneColor } from '../../kit';
import { Avatar, Button, C, Card, Info, Section, Text } from '../../ui';
import { ordinal } from './common';
import { tbg, tfg, tbd } from '../../theme';

/** One student's term report card: subjects with every column, grade and
 *  remark, summary, attendance, behaviour, comments; PDF download. */
export default function ReportCardScreen({ route }: any) {
  const p = useSite(route.params?.url);
  return (
    <PageView p={p}>{() => {
      const d = p.data; const r = d.report;
      return (
        <>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
            <Avatar name={d.student.name} size={48} />
            <View style={{ marginLeft: 12, flex: 1 }}>
              <Head title={d.student.name} sub={[d.student.student_id, r?.class].filter(Boolean).join(' · ')} />
            </View>
          </View>
          <Card style={{ paddingBottom: 6 }}>
            <Select label="Term" value={d.term_id} options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => p.go({ term_id: v })} />
          </Card>
          {!r ? (
            <Blank icon="document-outline" title="No results for this term" text="No scores have been entered for this student in this term yet." />
          ) : (
            <>
              <Tiles hero items={[
                { label: 'Average', value: fmtNum(r.average_pct), unit: '%', tone: tone(r.average_pct), sub: `Grade ${r.overall_grade} · ${r.result_status}` },
                { label: 'Position', value: r.position_in_class ? ordinal(r.position_in_class) : '–', sub: `of ${r.no_in_class} in class${r.position_in_arm ? ` · ${ordinal(r.position_in_arm)} in arm` : ''}` },
                { label: 'Total score', value: fmtNum(r.total_score), sub: `out of ${r.scores_obtainable}` },
                { label: 'Subjects', value: `${r.subjects_passed}/${r.total_subjects}`, sub: r.subjects_failed ? `${r.subjects_failed} failed` : 'All passed', tone: r.subjects_failed ? 'bad' : 'good' },
              ]} />
              {d.pdf_url ? <Button title="Download PDF" icon="document" onPress={() => download(d.pdf_url, 'Report card')} style={{ marginBottom: 14 }} /> : null}
              <Section title="Subjects" />
              <Card style={{ padding: 0, overflow: 'hidden' }}>
                <ScrollView horizontal>
                  <View>
                    <View style={{ flexDirection: 'row', backgroundColor: tbg('#f8fafc'), borderBottomWidth: 1, borderBottomColor: C.line }}>
                      <Text style={[cell, { width: 140, fontWeight: '700', color: C.slate }]}>Subject</Text>
                      {r.columns.map((c: any, i: number) => <Text key={i} style={[cell, head]}>{c.label}</Text>)}
                      <Text style={[cell, head]}>Total</Text>
                      <Text style={[cell, head]}>Grade</Text>
                      <Text style={[cell, { width: 110, fontWeight: '700', color: C.slate }]}>Remark</Text>
                    </View>
                    {r.subjects.map((x: any, i: number) => (
                      <View key={i} style={{ flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                        <Text style={[cell, { width: 140, color: C.ink }]} numberOfLines={2}>{x.name}</Text>
                        {x.cells.map((v: any, j: number) => <Text key={j} style={[cell, num]}>{v != null ? fmtNum(v) : '–'}</Text>)}
                        <Text style={[cell, num, { fontWeight: '700', color: tfg(toneColor(tone(x.total))) }]}>{x.total ? fmtNum(x.total) : '–'}</Text>
                        <Text style={[cell, num, { fontWeight: '700' }]}>{x.grade}</Text>
                        <Text style={[cell, { width: 110, color: C.slate }]}>{x.remark}</Text>
                      </View>
                    ))}
                  </View>
                </ScrollView>
              </Card>
              <Section title="Attendance" />
              <Card>
                <Info label="Days present" value={r.attendance.days_opened != null ? `${r.attendance.days_present} of ${r.attendance.days_opened}` : 'Not recorded'} />
                <Info label="Times present (morning and afternoon)" value={r.attendance.present} />
                <Info label="Attendance" value={r.attendance.pct != null ? `${fmtNum(r.attendance.pct)}%` : null} />
              </Card>
              {r.affective.some((a: any) => a.rating) ? (
                <>
                  <Section title="Behaviour" />
                  <Card style={{ paddingVertical: 6 }}>
                    {r.affective.map((a: any, i: number) => (
                      <View key={i} style={{ flexDirection: 'row', paddingVertical: 7 }}>
                        <Text style={{ flex: 1, color: C.slate }}>{a.label}</Text>
                        <Text style={{ color: C.ink, fontWeight: '600' }}>{a.text || '–'}</Text>
                      </View>
                    ))}
                  </Card>
                </>
              ) : null}
              <Section title="Comments" />
              <Card>
                <Info label="Form teacher" value={r.teacher_comment || 'Not written yet'} />
                <Info label="Principal" value={r.principal_comment || 'Not written yet'} />
                <Info label="Next term begins" value={r.next_term_begins} />
                <Info label="Next term fees" value={r.next_term_fees} />
              </Card>
              {r.grade_scale.length ? (
                <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center' }}>
                  {r.grade_scale.map((g: any) => `${g.grade} ${g.min}–${g.max}`).join(' · ')}</Text>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

const cell = { paddingHorizontal: 8, paddingVertical: 10, fontSize: 14 } as const;
const head = { width: 56, textAlign: 'center', fontWeight: '700', color: C.slate } as const;
const num = { width: 56, textAlign: 'center', color: C.ink } as const;
