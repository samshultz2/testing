import React, { useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';
import { act, canWrite, fmtNum, openUrl, pct, tone, useSite } from '../../site';
import { ActionMenu, Badge, Blank, Head, PageView, Search, Select, TermClass, Tiles, toneColor, useNotice } from '../../kit';
import { Button, C, Card, Icon, s, Text } from '../../ui';
import { confirm } from '../../confirm';
import { Flow, subLine } from './common';
import { ExportSheet } from './ExportSheet';
import { tbg, tfg, tbd } from '../../theme';

/** Broadsheet: every subject, total, average and position for a class, with
 *  search, a minimum-score filter, export and the class's key numbers. */
export default function BroadsheetScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/broadsheet');
  const { notify, banner } = useNotice();
  const [field, setField] = useState<string>('average');
  const [minScore, setMinScore] = useState('');
  const [q, setQ] = useState('');
  const [open, setOpen] = useState<number | null>(null);
  const [showFilter, setShowFilter] = useState(false);
  const [showExport, setShowExport] = useState(false);
  return (
    <PageView p={p}>{() => {
      const d = p.data; const u = d.urls || {};
      const pm = Number(d.pass_mark) || 50;
      const minVal = parseFloat(minScore); const hasFilter = !Number.isNaN(minVal);
      const valueFor = (r: any) => (field === 'average' ? r.average : field === 'total' ? r.total : r.subjects[String(field)]);
      const term = q.trim().toLowerCase();
      const rows = d.rows.filter((r: any) => (!hasFilter || (valueFor(r) != null && valueFor(r) >= minVal)) && (!term || r.student.toLowerCase().includes(term)));
      const fieldLabel = field === 'average' ? 'Average' : field === 'total' ? 'Total' : (d.class_subjects.find((cs: any) => String(cs.id) === String(field)) || {}).name || 'Subject';
      const n = d.rows.length;
      const scored = d.rows.filter((r: any) => r.total > 0);
      const avg = scored.length ? scored.reduce((a: number, r: any) => a + r.average, 0) / scored.length : 0;
      const passing = scored.filter((r: any) => r.average >= pm).length;
      const top = d.rows[0];
      const subjAvg = d.class_subjects.map((cs: any) => {
        const v = d.rows.map((r: any) => r.subjects[String(cs.id)]).filter((x: any) => x != null);
        return { ...cs, avg: v.length ? v.reduce((a: number, x: number) => a + x, 0) / v.length : null };
      }).filter((x: any) => x.avg != null);
      const weakest = subjAvg.slice().sort((a: any, b: any) => a.avg - b.avg)[0];
      const compute = async () => {
        if (!(await confirm('Work out results?', "Work out and save term results and class positions for this class? This updates each student's report card.", 'Work out'))) return;
        const r = await act(u.compute, { term_id: d.term_id, assignment_id: d.assignment_id });
        if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error || 'Could not compute.');
      };
      const medal = (pos: number) => (pos === 1 ? 'amber' : pos === 2 ? 'slate' : pos === 3 ? 'orange' : 'indigo') as any;
      return (
        <>
          <Head title="Broadsheet" sub={subLine(d) || 'Every subject and position for a class'} right={n ? <ActionMenu items={[
            canWrite(d, 'scores_tools') && { icon: 'podium', label: 'Work out results & positions', onPress: compute },
            { heading: hasFilter ? `Download (${rows.length} filtered)` : 'Download' },
            u.export && { icon: 'download', label: 'Export: PDF, image, Word, Excel…', onPress: () => setShowExport(true) },
            { heading: 'More' },
            canWrite(d, 'scores_tools') && u.blank_sheet && { icon: 'document-text', label: 'Blank score sheet', onPress: () => openUrl(navigation, u.blank_sheet, 'Score sheet') },
            u.analytics && { icon: 'bar-chart', label: 'Class analytics', onPress: () => openUrl(navigation, u.analytics) },
            u.explore && { icon: 'filter', label: 'Explore / compare classes', onPress: () => openUrl(navigation, u.explore) },
          ]} /> : undefined} />
          {banner}
          <TermClass d={d} go={p.go} termBlank />
          <Flow d={d} current="broadsheet" navigation={navigation} />
          {n ? (
            <>
              <Tiles items={[
                { label: 'Students', value: n, sub: `${scored.length} with scores` },
                { label: 'Class average', value: fmtNum(Math.round(avg * 10) / 10), unit: '%', tone: tone(avg, pm) },
                { label: 'Passing', value: pct(passing, scored.length), unit: '%', sub: `${passing} of ${scored.length} at ${pm}+`, tone: pct(passing, scored.length) >= 50 ? 'good' : 'bad' },
                top && top.total > 0 && { label: 'Top student', value: fmtNum(top.average), unit: '%', sub: top.student },
                weakest && { label: 'Weakest subject', value: fmtNum(Math.round(weakest.avg * 10) / 10), sub: weakest.name, tone: tone(weakest.avg, pm) },
              ]} />
              {u.export ? <Button title="Export broadsheet" icon="download" kind="ghost" onPress={() => setShowExport(true)} style={{ marginBottom: 12 }} /> : null}
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <Pressable onPress={() => setShowFilter(!showFilter)} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                <Icon name="options" size={18} color={tfg(hasFilter ? C.brand : C.slate)} />
                <Text style={{ marginLeft: 6, color: tfg(hasFilter ? C.brand : C.slate), fontWeight: '600', flex: 1 }}>
                  {hasFilter ? `${fieldLabel} ≥ ${minVal}` : 'Filter'}</Text>
                <Text style={{ color: C.muted }}>{rows.length === n ? `${n} students` : `${rows.length} of ${n}`}</Text>
              </Pressable>
              {showFilter || hasFilter ? (
                <Card>
                  <Select label="Show students whose" value={field} onChange={(v) => setField(String(v))}
                    options={[{ value: 'average', label: 'Average' }, { value: 'total', label: 'Total' },
                      ...d.class_subjects.map((cs: any) => ({ value: String(cs.id), label: cs.name }))]} />
                  <Text style={s.label}>is at least</Text>
                  <View style={s.inputWrap}>
                    <TextInput value={minScore} onChangeText={setMinScore} keyboardType="decimal-pad" placeholder={String(pm)}
                      placeholderTextColor={C.faint} style={s.input} accessibilityLabel="Minimum score" />
                  </View>
                  {hasFilter ? <Button title="Clear filter" kind="ghost" onPress={() => setMinScore('')} style={{ marginTop: 10 }} /> : null}
                </Card>
              ) : null}
              {rows.map((r: any) => {
                const isOpen = open === r.student_id;
                return (
                  <Card key={r.student_id} style={{ padding: 14, marginBottom: 10 }}>
                    <Pressable onPress={() => setOpen(isOpen ? null : r.student_id)} accessibilityState={{ expanded: isOpen }}
                      style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Badge text={r.position || '–'} tint={medal(r.position)} />
                      <View style={{ flex: 1, marginLeft: 12 }}>
                        <Text style={{ fontWeight: '700', color: C.ink }}>{r.student}</Text>
                        <Text style={{ fontSize: 12.5, color: C.muted }}>Total {fmtNum(r.total)} · {r.passed} passed{r.failed ? ` · ${r.failed} failed` : ''}</Text>
                      </View>
                      <Text style={{ fontWeight: '700', fontSize: 17, color: tfg(toneColor(tone(r.average, pm))) }}>{fmtNum(r.average)}</Text>
                      <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} style={{ marginLeft: 6 }} />
                    </Pressable>
                    {isOpen ? (
                      <View style={{ marginTop: 12 }}>
                        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                          {d.class_subjects.map((cs: any) => {
                            const v = r.subjects[String(cs.id)];
                            return (
                              <View key={cs.id} style={{ width: '31%', backgroundColor: tbg('#f8fafc'), borderRadius: 10, padding: 8 }}>
                                <Text style={{ fontSize: 11.5, color: C.muted }} numberOfLines={1}>{cs.name}</Text>
                                <Text style={{ fontWeight: '700', color: tfg(toneColor(tone(v, pm))) }}>{v != null ? fmtNum(v) : '–'}</Text>
                              </View>
                            );
                          })}
                        </View>
                        {r.card_url ? <Button title="Report card" icon="id-card" kind="ghost" onPress={() => openUrl(navigation, r.card_url)} style={{ marginTop: 10 }} /> : null}
                      </View>
                    ) : null}
                  </Card>
                );
              })}
              {!rows.length ? <Text style={{ color: C.muted, textAlign: 'center', padding: 16 }}>No students match.</Text> : null}
              {subjAvg.length && !hasFilter && !term ? (
                <Card>
                  <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 8 }}>Subject averages</Text>
                  {subjAvg.map((x: any) => (
                    <View key={x.id} style={{ flexDirection: 'row', paddingVertical: 5 }}>
                      <Text style={{ flex: 1, color: C.slate }}>{x.name}</Text>
                      <Text style={{ fontWeight: '700', color: tfg(toneColor(tone(x.avg, pm))) }}>{fmtNum(Math.round(x.avg * 10) / 10)}</Text>
                    </View>
                  ))}
                </Card>
              ) : null}
              <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center' }}>
                Green 70 and above · amber {pm}–69 · red below {pm} (fail)</Text>
              {u.export ? <ExportSheet open={showExport} onClose={() => setShowExport(false)} url={u.export} options={d.export_options || []}
                rowsShown={rows.length} filter={hasFilter ? { min: minVal, field, label: `${fieldLabel} ≥ ${minVal}` } : null} /> : null}
            </>
          ) : d.has_selection ? (
            <Blank icon="grid-outline" title="No scores yet" text="No scores have been entered for this class yet.">
              {canWrite(d, 'scores_enter') && u.scores ? <Button title="Enter scores" icon="create" onPress={() => openUrl(navigation, u.scores)} /> : null}
            </Blank>
          ) : (
            <Blank icon="hand-left-outline" title="Choose a class" text="Pick a term and class to see its broadsheet." />
          )}
        </>
      );
    }}</PageView>
  );
}
