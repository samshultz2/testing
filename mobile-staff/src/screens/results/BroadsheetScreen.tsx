import React, { useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';
import { act, canWrite, fmtNum, openUrl, pct, tone, useSite } from '../../site';
import { ActionMenu, Blank, Head, PageView, Ring, Search, Select, TermClass, toneColor, useNotice } from '../../kit';
import { Button, C, Card, F, Hero, HeroChips, Icon, s, Section, Text } from '../../ui';
import { LIFT } from '../comms/NoticeCard';
import { confirm } from '../../confirm';
import { Flow, subLine } from './common';
import { ExportSheet } from './ExportSheet';
import { tbg, tfg, tbd } from '../../theme';

const MEDAL = [{ fg: '#b45309', bg: '#fef3c7' }, { fg: '#475569', bg: '#e2e8f0' }, { fg: '#c2410c', bg: '#ffedd5' }];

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
      const podium = !hasFilter && !term ? d.rows.filter((r: any) => r.total > 0 && r.position >= 1 && r.position <= 3)
        .sort((a: any, b: any) => a.position - b.position).slice(0, 3) : [];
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
              <Hero compact>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: 'rgba(255,255,255,0.7)', fontFamily: F.semi, fontSize: 13 }}>Class average</Text>
                    <Text style={{ fontFamily: F.head, color: '#fff', fontSize: 34 }}>{fmtNum(Math.round(avg * 10) / 10)}<Text style={{ fontSize: 18, color: 'rgba(255,255,255,0.7)' }}>%</Text></Text>
                    <Text style={{ color: 'rgba(255,255,255,0.75)', fontSize: 13 }}>{n} students · {scored.length} with scores</Text>
                  </View>
                  <Ring value={pct(passing, scored.length)} label="passing" dark size={84} />
                </View>
                <HeroChips items={[[passing, `of ${scored.length} at ${pm}+`],
                  ...(weakest ? [[fmtNum(Math.round(weakest.avg)), `weakest: ${weakest.name}`] as [string, string]] : [])]} />
              </Hero>
              {podium.length ? (
                <View style={{ flexDirection: 'row', gap: 8, marginBottom: 16 }}>
                  {podium.map((r: any) => (
                    <View key={r.student_id} style={[LIFT, { flex: 1, backgroundColor: C.card, borderRadius: 20, padding: 12, alignItems: 'center' }]}>
                      <View style={{ width: 34, height: 34, borderRadius: 17, backgroundColor: tbg(MEDAL[r.position - 1].bg), alignItems: 'center', justifyContent: 'center' }}>
                        <Icon name={r.position === 1 ? 'trophy' : 'medal'} size={17} color={tfg(MEDAL[r.position - 1].fg)} />
                      </View>
                      <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 13, textAlign: 'center', marginTop: 8 }} numberOfLines={2}>{r.student}</Text>
                      <Text style={{ fontFamily: F.bold, color: tfg(MEDAL[r.position - 1].fg), fontSize: 15, marginTop: 2 }}>{fmtNum(r.average)}%</Text>
                    </View>
                  ))}
                </View>
              ) : null}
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
              {rows.length ? (
                <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, overflow: 'hidden', marginBottom: 16 }]}>
                  {rows.map((r: any, i: number) => {
                    const isOpen = open === r.student_id;
                    const col = tfg(toneColor(tone(r.average, pm)));
                    const md = r.position >= 1 && r.position <= 3 ? MEDAL[r.position - 1] : null;
                    return (
                      <View key={r.student_id} style={{ borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                        <Pressable onPress={() => setOpen(isOpen ? null : r.student_id)} accessibilityRole="button" accessibilityState={{ expanded: isOpen }}
                          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 12 }, pressed && { backgroundColor: C.soft }]}>
                          <View style={{ width: 34, height: 34, borderRadius: 17, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(md ? md.bg : '#f1f5f9') }}>
                            <Text style={{ fontFamily: F.bold, fontSize: 13, color: tfg(md ? md.fg : '#475569') }}>{r.position || '–'}</Text>
                          </View>
                          <View style={{ flex: 1, marginLeft: 12 }}>
                            <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{r.student}</Text>
                            <Text style={{ fontSize: 12.5, color: C.muted }}>Total {fmtNum(r.total)} · {r.passed} passed{r.failed ? ` · ${r.failed} failed` : ''}</Text>
                            <View style={{ height: 5, borderRadius: 5, backgroundColor: tbg('#eef2f7'), marginTop: 6, overflow: 'hidden' }}>
                              <View style={{ width: `${Math.max(0, Math.min(100, r.average || 0))}%`, height: '100%', borderRadius: 5, backgroundColor: col }} />
                            </View>
                          </View>
                          <Text style={{ fontFamily: F.bold, fontSize: 17, color: col, marginLeft: 12, minWidth: 44, textAlign: 'right' }}>{fmtNum(r.average)}</Text>
                          <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={17} color={C.faint} style={{ marginLeft: 4 }} />
                        </Pressable>
                        {isOpen ? (
                          <View style={{ paddingHorizontal: 14, paddingBottom: 14 }}>
                            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                              {d.class_subjects.map((cs: any) => {
                                const v = r.subjects[String(cs.id)];
                                return (
                                  <View key={cs.id} style={{ width: '31%', backgroundColor: C.bg, borderRadius: 14, padding: 9 }}>
                                    <Text style={{ fontSize: 11.5, color: C.muted }} numberOfLines={1}>{cs.name}</Text>
                                    <Text style={{ fontFamily: F.bold, fontSize: 15, color: v != null ? tfg(toneColor(tone(v, pm))) : C.faint }}>{v != null ? fmtNum(v) : '–'}</Text>
                                  </View>
                                );
                              })}
                            </View>
                            {r.card_url ? <Button title="Report card" icon="id-card" kind="soft" onPress={() => openUrl(navigation, r.card_url)} style={{ marginTop: 12 }} /> : null}
                          </View>
                        ) : null}
                      </View>
                    );
                  })}
                </View>
              ) : null}
              {!rows.length ? <Text style={{ color: C.muted, textAlign: 'center', padding: 16 }}>No students match.</Text> : null}
              {subjAvg.length && !hasFilter && !term ? (
                <>
                  <Section title="Subject averages" />
                  <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 14 }]}>
                    {subjAvg.slice().sort((x: any, y: any) => y.avg - x.avg).map((x: any) => {
                      const col = tfg(toneColor(tone(x.avg, pm)));
                      return (
                        <View key={x.id} style={{ marginBottom: 11 }}>
                          <View style={{ flexDirection: 'row', marginBottom: 5 }}>
                            <Text style={{ flex: 1, color: C.ink, fontFamily: F.medium, fontSize: 14 }} numberOfLines={1}>{x.name}</Text>
                            <Text style={{ fontFamily: F.bold, color: col, fontSize: 14 }}>{fmtNum(Math.round(x.avg * 10) / 10)}</Text>
                          </View>
                          <View style={{ height: 8, borderRadius: 8, backgroundColor: tbg('#eef2f7'), overflow: 'hidden' }}>
                            <View style={{ width: `${Math.max(0, Math.min(100, x.avg))}%`, height: '100%', borderRadius: 8, backgroundColor: col }} />
                          </View>
                        </View>
                      );
                    })}
                  </View>
                </>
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
