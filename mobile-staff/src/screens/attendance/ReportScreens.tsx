// Attendance reports: a day, a week (with a printable register), a term, and
// students below a threshold.
import React, { useEffect, useState } from 'react';
import { Alert, Linking, Platform, Pressable, ScrollView, TextInput, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import * as Print from 'expo-print';
import { api } from '../../api';
import { actJson, download, openUrl } from '../../site';
import { ActionMenu, Banner, Head, Meter, Search, Seg, Tiles } from '../../kit';
import { C, ErrorBox, F, Icon, Loading, s, Screen, Text } from '../../ui';
import { Panel } from '../results/charts';
import { useLoader } from './MarkScreens';
import { AttOfflineFallback, isNoNet } from '../OfflineScreens';
import {
  AttHero, bandOf, byGender, ClassChips, DateStepper, dateOf, Dot, fmtPct, GroupHead, niceDate, pctColor, pctOf, PctBar, PctColumns,
  PctText, pctTone, Person, Pick, Spread, UnmarkedNote, paramsOf, useAttCtx, useClassPick, WeekStepper,
} from './common';
import { tbg, tfg, tbd } from '../../theme';

function Round({ icon, color, bg, onPress, label }: { icon: any; color: string; bg: string; onPress: () => void; label: string }) {
  return (
    <Pressable onPress={onPress} accessibilityLabel={label} hitSlop={4}
      style={{ width: 38, height: 38, borderRadius: 19, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center', marginLeft: 6 }}>
      <Icon name={icon} size={18} color={tfg(color)} />
    </Pressable>
  );
}

function Chip({ text, on, onPress, icon }: { text: string; on?: boolean; onPress?: () => void; icon?: any }) {
  return (
    <Pressable onPress={onPress} disabled={!onPress} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, height: 34, borderRadius: 17,
      backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line), marginRight: 8, marginBottom: 8 }}>
      {icon ? <Icon name={icon} size={15} color={tfg(on ? '#fff' : C.brand)} style={{ marginRight: 5 }} /> : null}
      <Text style={{ fontWeight: '700', color: tfg(on ? '#fff' : C.slate), fontSize: 13 }}>{text}</Text>
    </Pressable>
  );
}

/** Who was in on a day, the week at a glance, and the absentees' parents. */
export function AttDailyScreen({ route, navigation }: any) {
  const p = paramsOf(route);
  const ctx = useAttCtx(p.term_id);
  const d = ctx.data;
  const [cls, setCls] = useClassPick(d, p.assignment_id);
  const [date, setDate] = useState<string>(p.date || '');
  const [show, setShow] = useState('all');
  const [copied, setCopied] = useState(false);
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d && !date) setDate(d.today); }, [d]); // eslint-disable-line react-hooks/exhaustive-deps
  const q = { assignment_id: cls, date };
  const sum = useLoader<any>(() => (cls && date ? api.site('/attendance/api/daily-summary', q) : null), [cls, date]);
  const week = useLoader<any>(() => (cls && date ? api.site('/attendance/api/report/week-totals', q) : null), [cls, date]);
  const abs = useLoader<any>(() => (cls && date ? api.site('/attendance/api/absentees', q) : null), [cls, date]);
  const reload = () => { sum.reload(); week.reload(); abs.reload(); };

  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  const x = sum.data;
  const total = x ? x.total_students : 0;
  const rate = x ? (x.attendance_percentage ?? (total ? ((x.morning_present + x.afternoon_present) / (2 * total)) * 100 : 0)) : 0;
  const isAbs = (st: any) => st.morning_present === false || st.afternoon_present === false;
  const absent = x ? x.students.filter(isAbs).length : 0;
  const shown = x ? x.students.filter((st: any) => (show === 'absent' ? isAbs(st) : show === 'present' ? !isAbs(st) : true)) : [];
  const a = abs.data;

  const notify = async () => {
    setBusy(true); setMsg(null);
    const r = await actJson('/attendance/api/notify/absentees', { assignment_id: cls, date });
    setBusy(false);
    if (!r.ok) { setMsg({ tone: 'error', text: r.error }); return; }
    setMsg({ tone: 'success', text: r.message || 'Drafted the notice.' });
    if (r.redirect) openUrl(navigation, r.redirect, 'Notice to parents');
  };

  return (
    <Screen refreshing={sum.loading} onRefresh={reload}>
      <Head title="Daily summary" sub="Who was present on a day" />
      <ClassChips classes={d.classes} value={cls} onChange={setCls} />
      {date ? <DateStepper date={date} setDate={setDate} today={d.today} /> : null}
      {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
      {!cls ? <Pick icon="hand-left-outline" title="Pick a class" text="Choose a class to see who was present." />
        : sum.error ? (isNoNet(sum.error) ? <AttOfflineFallback navigation={navigation} assignment_id={cls} /> : <ErrorBox message={sum.error} onRetry={reload} />)
        : !x ? <Loading />
        : (
          <>
            {week.data?.days?.length ? (
              <View style={{ flexDirection: 'row', gap: 6, marginBottom: 12 }}>
                {week.data.days.map((wd: any) => {
                  const pc = wd.pct ?? (wd.total ? ((wd.am_present + wd.pm_present) / (2 * wd.total)) * 100 : 0);
                  const on = wd.date === date;
                  return (
                    <Pressable key={wd.date} onPress={() => setDate(wd.date)} accessibilityState={{ selected: on }}
                      style={{ flex: 1, alignItems: 'center', paddingVertical: 8, borderRadius: 14, backgroundColor: tbg(on ? '#eef2ff' : '#fff'),
                        borderWidth: 1.5, borderColor: tbd(on ? C.brand : C.line) }}>
                      <Text style={{ fontSize: 11.5, color: C.muted, fontWeight: '700' }}>{dateOf(wd.date).toLocaleDateString('en-GB', { weekday: 'short' })}</Text>
                      <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink }}>{dateOf(wd.date).getDate()}</Text>
                      <View style={{ width: '70%', height: 5, backgroundColor: tbg('#eef2f7'), borderRadius: 9, marginVertical: 4, overflow: 'hidden' }}>
                        <View style={{ width: `${pc}%`, height: '100%', backgroundColor: tbg(pctColor(pc)) }} />
                      </View>
                      <Text style={{ fontSize: 11, color: C.slate, fontWeight: '700' }}>{wd.total ? `${Math.round(pc)}%` : '–'}</Text>
                    </Pressable>
                  );
                })}
              </View>
            ) : null}
            {x.school_day === false ? <Banner tone="warn" text={x.holiday ? `Holiday: ${x.holiday.reason}. Marks aren't expected on this day.` : 'This date is not a school day.'} /> : null}
            <Tiles items={[
              { label: 'Attendance', value: fmtPct(rate), sub: niceDate(x.date), tone: total ? pctTone(rate) : '' },
              { label: 'Students', value: total, sub: x.class_name },
              { label: 'Morning', value: x.morning_present, unit: `/${total}`, sub: `${x.morning_absent} absent`, tone: x.morning_absent ? 'mid' : 'good' },
              { label: 'Afternoon', value: x.afternoon_present, unit: `/${total}`, sub: `${x.afternoon_absent} absent`, tone: x.afternoon_absent ? 'mid' : 'good' },
            ]} />
            {a && a.absentees?.length ? (
              <Panel icon="person-remove-outline" title={`Absent (${a.absentees.length})`} sub="Reach parents in one tap" tone="warn">
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 4 }}>
                  <Chip icon="logo-whatsapp" text="Share list" onPress={() => Linking.openURL('https://wa.me/?text=' + encodeURIComponent(a.share_text))} />
                  <Chip icon={copied ? 'checkmark' : 'copy-outline'} text={copied ? 'Copied' : 'Copy list'} onPress={async () => { await Clipboard.setStringAsync(a.share_text); setCopied(true); setTimeout(() => setCopied(false), 1500); }} />
                  {d.can_mark ? <Chip icon="chatbubble-ellipses-outline" text={busy ? 'Drafting…' : 'Notify parents'} on onPress={busy ? undefined : notify} /> : null}
                </View>
                {a.absentees.map((st: any) => (
                  <Person key={st.student_id} name={st.student_name} tone="out"
                    sub={st.parent_name ? `${st.parent_name}${st.parent_relationship ? ` (${st.parent_relationship})` : ''}${st.parent_phone ? ` · ${st.parent_phone}` : ''}` : 'No parent contact'}
                    right={<>
                      {st.parent_phone ? <Round icon="call" color={tfg('#047857')} bg="#dcfce7" label={`Call ${st.parent_name || 'parent'}`} onPress={() => Linking.openURL('tel:' + st.parent_phone)} /> : null}
                      {st.wa_intl ? <Round icon="logo-whatsapp" color={tfg('#15803d')} bg="#dcfce7" label="WhatsApp this parent" onPress={() => Linking.openURL('https://wa.me/' + st.wa_intl)} /> : null}
                    </>} />
                ))}
              </Panel>
            ) : null}
            <Seg value={show} onChange={setShow} options={[{ value: 'all', label: 'All', count: x.students.length }, { value: 'absent', label: 'Absent', count: absent }, { value: 'present', label: 'Present', count: x.students.length - absent }]} />
            <View style={[s.card, { paddingVertical: 4 }]}>
              {!x.students.length ? <Text style={{ color: C.muted, paddingVertical: 14 }}>No students enrolled in this class.</Text>
                : !shown.length ? <Text style={{ color: C.muted, paddingVertical: 14 }}>{show === 'absent' ? 'Nobody was absent. 🎉' : 'No one here.'}</Text>
                : byGender(shown).map((g) => (
                  <View key={g.title}>
                    <GroupHead title={g.title} count={g.rows.length} />
                    {g.rows.map((st: any) => {
                      const both = st.morning_present === false && st.afternoon_present === false;
                      const none = st.morning_present == null && st.afternoon_present == null;
                      return (
                        <Person key={st.student_id} name={st.student_name} gender={st.gender} tone={both ? 'out' : isAbs(st) ? 'half' : ''}
                          sub={none ? 'Not marked' : both ? 'Absent all day' : isAbs(st) ? 'Absent half day' : 'Present'}
                          onPress={() => navigation.push('AttStudent', { student_id: st.student_id })}
                          right={<><Dot v={st.morning_present} label="AM" /><Dot v={st.afternoon_present} label="PM" /></>} />
                      );
                    })}
                  </View>
                ))}
            </View>
          </>
        )}
    </Screen>
  );
}

/** A printable class register for a week, built from the weekly report. */
function registerHtml(w: any, school: string) {
  const esc = (v: any) => String(v ?? '').replace(/[&<>"]/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[ch]);
  const days = w.school_days.map((dy: string) => dateOf(dy));
  const mark = (v: any) => (v == null ? '' : v ? '✓' : '✗');
  const rows = w.students.map((st: any, i: number) => `<tr><td>${i + 1}</td><td class="nm">${esc(st.student_name)}</td>${
    st.daily.map((dy: any) => `<td>${mark(dy.morning)}</td><td>${mark(dy.afternoon)}</td>`).join('')}<td><b>${st.weekly_total}</b></td></tr>`).join('');
  return `<!doctype html><html><head><meta charset="utf-8"><style>
    body{font-family:-apple-system,Roboto,Arial,sans-serif;margin:24px;color:#0f172a}
    h1{font-size:18px;margin:0}p{margin:2px 0 12px;color:#475569;font-size:12px}
    table{width:100%;border-collapse:collapse;font-size:11px}th,td{border:1px solid #94a3b8;padding:4px;text-align:center}
    td.nm{text-align:left;white-space:nowrap}th{background:#f1f5f9}.sig{margin-top:28px;display:flex;justify-content:space-between;font-size:12px}
  </style></head><body>
    <h1>${school ? esc(school) + ' — ' : ''}Attendance register</h1>
    <p>${esc(w.class_name)} · Week ${w.week_info.week_number} (${esc(w.week_info.start_date)} to ${esc(w.week_info.end_date)}) · ${w.total_students} students</p>
    <table><thead><tr><th rowspan="2">#</th><th rowspan="2">Student</th>${days.map((x: Date) => `<th colspan="2">${x.toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' })}</th>`).join('')}<th rowspan="2">Total</th></tr>
    <tr>${days.map(() => '<th>AM</th><th>PM</th>').join('')}</tr></thead><tbody>${rows}</tbody>
    <tfoot><tr><td></td><td class="nm"><b>Class total</b></td>${days.map(() => '<td></td><td></td>').join('')}<td><b>${w.class_totals.total_attendance}</b></td></tr></tfoot></table>
    <div class="sig"><span>Form teacher: ____________________</span><span>Signature / date: ____________________</span></div>
  </body></html>`;
}

/** A week: rate, counts, and each student's mornings and afternoons. */
export function AttWeeklyScreen({ route, navigation }: any) {
  const p = paramsOf(route);
  const ctx = useAttCtx(p.term_id);
  const d = ctx.data;
  const [cls, setCls] = useClassPick(d, p.assignment_id);
  const [week, setWeek] = useState('');
  useEffect(() => { if (d && !week) setWeek(String(p.week_id || d.default_week || d.weeks[0]?.id || '')); }, [d]); // eslint-disable-line react-hooks/exhaustive-deps
  const rep = useLoader<any>(() => (cls && week ? api.site('/attendance/api/report/weekly', { assignment_id: cls, week_id: week }) : null), [cls, week]);
  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  const w = rep.data;
  const ct = w?.class_totals;
  const maxPossible = w ? w.total_students * w.times_opened : 0;
  const nDays = w ? w.school_days.length : 0;
  const print = async () => {
    try {
      const html = registerHtml(w, '');
      if (Platform.OS === 'web') { const win = window.open(''); win?.document.write(html); win?.document.close(); return; }
      await Print.printAsync({ html });
    } catch { Alert.alert('Could not print', 'Try again.'); }
  };
  return (
    <Screen refreshing={rep.loading} onRefresh={rep.reload}>
      <Head title="Weekly report" sub="A week at a glance"
        right={w ? <ActionMenu title="Weekly report" items={[
          { icon: 'document-outline', label: 'Download Excel', onPress: () => download(`/attendance/weekly/export?assignment_id=${cls}&week_id=${week}`, 'Weekly attendance') },
          { icon: 'print-outline', label: 'Print the register', onPress: print },
        ]} /> : null} />
      <ClassChips classes={d.classes} value={cls} onChange={setCls} />
      <WeekStepper weeks={d.weeks} value={week} onChange={setWeek} current={d.default_week} />
      {!cls ? <Pick icon="hand-left-outline" title="Pick a class" text="Choose a class to see the week's attendance." />
        : !week ? <Pick icon="calendar-outline" title="No weeks set up" text="This term has no weeks set up yet." />
        : rep.error ? (isNoNet(rep.error) ? <AttOfflineFallback navigation={navigation} assignment_id={cls} /> : <ErrorBox message={rep.error} onRetry={rep.reload} />)
        : !w ? <Loading />
        : (
          <>
            <AttHero pct={ct.weekly_percentage} ringLabel="Attendance" kicker={`Week ${w.week_info.week_number} · ${niceDate(w.week_info.start_date)} – ${niceDate(w.week_info.end_date)}`} title={w.class_name}>
              <Text style={{ fontSize: 12.5, color: C.muted, marginTop: 6 }}>Morning {ct.total_morning}/{maxPossible}</Text>
              <Meter value={ct.total_morning} max={maxPossible} color={C.brand} />
              <Text style={{ fontSize: 12.5, color: C.muted, marginTop: 6 }}>Afternoon {ct.total_afternoon}/{maxPossible}</Text>
              <Meter value={ct.total_afternoon} max={maxPossible} color={C.brand} />
            </AttHero>
            <Tiles items={[
              { label: 'Students', value: w.total_students, sub: `${w.total_male} boys · ${w.total_female} girls` },
              { label: 'School days', value: w.school_days_count, sub: `${w.times_opened} roll calls` },
              { label: 'Boys present', value: ct.male_attendance, sub: 'sessions' },
              { label: 'Girls present', value: ct.female_attendance, sub: 'sessions' },
            ]} />
            <Panel icon="list" title="Students" sub="Each day shows morning, then afternoon">
              {!w.students.length ? <Text style={{ color: C.muted }}>No students enrolled.</Text> : (
                <ScrollView horizontal showsHorizontalScrollIndicator={false}>
                  <View>
                    <View style={{ flexDirection: 'row', paddingBottom: 6, borderBottomWidth: 1, borderBottomColor: C.line }}>
                      <Text style={{ width: 140, color: C.muted, fontWeight: '700', fontSize: 12 }}>Student</Text>
                      {w.school_days.map((dy: string) => (
                        <Text key={dy} style={{ width: 70, textAlign: 'center', color: C.muted, fontWeight: '700', fontSize: 12 }}>{dateOf(dy).toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric' })}</Text>
                      ))}
                      <Text style={{ width: 62, textAlign: 'center', color: C.muted, fontWeight: '700', fontSize: 12 }}>Total</Text>
                    </View>
                    {byGender(w.students).map((g: any) => (
                      <View key={g.title}>
                        <GroupHead title={g.title} count={g.rows.length} />
                        {g.rows.map((st: any) => {
                          const pc = nDays ? (st.weekly_total / (nDays * 2)) * 100 : 0;
                          return (
                            <View key={st.student_id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                              <View style={{ width: 140 }}>
                                <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13 }} numberOfLines={1}>{st.student_name}</Text>
                                <Text style={{ fontSize: 11, color: C.muted }}>AM {st.weekly_morning} · PM {st.weekly_afternoon}</Text>
                              </View>
                              {st.daily.map((dy: any) => (
                                <View key={dy.date} style={{ width: 70, flexDirection: 'row', justifyContent: 'center' }}>
                                  <Dot v={dy.morning} label="AM" /><Dot v={dy.afternoon} label="PM" />
                                </View>
                              ))}
                              <View style={{ width: 62, alignItems: 'center' }}>
                                <Text style={{ fontWeight: '800', color: C.ink }}>{st.weekly_total}</Text>
                                <PctText v={pc} size={11.5} />
                              </View>
                            </View>
                          );
                        })}
                      </View>
                    ))}
                    <View style={{ flexDirection: 'row', paddingTop: 8, borderTopWidth: 1, borderTopColor: C.line }}>
                      <Text style={{ width: 140 + 70 * nDays, fontWeight: '800', color: C.ink }}>Class total</Text>
                      <Text style={{ width: 62, textAlign: 'center', fontWeight: '800', color: C.ink }}>{ct.total_attendance}</Text>
                    </View>
                  </View>
                </ScrollView>
              )}
            </Panel>
          </>
        )}
    </Screen>
  );
}

/** One student's weeks as small coloured cells. */
function WeekCells({ weekly, weeks }: { weekly: any[]; weeks: any[] }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 5 }}>
      {weekly.map((w, i) => {
        const wk = weeks[i];
        if (!wk || !wk.days_so_far) return <View key={w.week_id} style={{ width: 14, height: 14, borderRadius: 4, marginRight: 3, marginBottom: 3, backgroundColor: tbg('#f1f5f9') }} />;
        const pc = pctOf(w.total, wk.days_so_far * 2);
        return <View key={w.week_id} accessibilityLabel={`Week ${wk.number}: ${fmtPct(pc)}`}
          style={{ width: 14, height: 14, borderRadius: 4, marginRight: 3, marginBottom: 3, backgroundColor: tbg(pctColor(pc)), opacity: 0.35 + (pc / 100) * 0.65 }} />;
      })}
    </View>
  );
}

/** A class over the term: week by week, the spread, and every student. */
export function AttTermlyScreen({ route, navigation }: any) {
  const p = paramsOf(route);
  const ctx = useAttCtx(p.term_id);
  const d = ctx.data;
  const [cls, setClsRaw] = useClassPick(d, p.assignment_id);
  const [band, setBand] = useState('');
  const [order, setOrder] = useState('roll');
  const [q, setQ] = useState('');
  const setCls = (v: string) => { setClsRaw(v); setBand(''); setQ(''); };
  const rep = useLoader<any>(() => (cls ? api.site('/attendance/api/report/termly', { assignment_id: cls }) : null), [cls]);
  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;

  const body = () => {
    if (!cls) return <Pick icon="hand-left-outline" title="Pick a class" text={`Choose a class to see its termly attendance${d.term ? ` for ${d.term.name}` : ''}.`} />;
    if (rep.error && isNoNet(rep.error)) return <AttOfflineFallback navigation={navigation} assignment_id={cls} />;
    if (rep.error) return /no weeks/i.test(rep.error) ? <Pick icon="calendar-outline" title="No weeks set up yet" text="Add this term's weeks in Term Setup, then the termly report fills in as attendance is marked." /> : <ErrorBox message={rep.error} onRetry={rep.reload} />;
    const r = rep.data;
    if (!r) return <Loading page />;
    const ct = r.class_totals; const ti = r.term_info;
    const soFar = ti.times_opened_so_far ?? ti.total_times_opened;
    const daysSoFar = ti.school_days_so_far ?? ti.total_school_days;
    const done = daysSoFar >= ti.total_school_days;
    const n = r.total_students;
    const pc = (st: any) => (st.pct_so_far != null ? st.pct_so_far : st.termly_percentage);
    const classPct = ct.pct_so_far != null ? ct.pct_so_far : ct.termly_percentage;
    const amPct = pctOf(ct.total_morning, n * daysSoFar);
    const pmPct = pctOf(ct.total_afternoon, n * daysSoFar);
    const boys = r.total_male_students, girls = r.total_female_students;
    const weeks = r.weeks || [];
    const curWeek = weeks.filter((w: any) => w.days_so_far > 0).length;
    const trend = weeks.map((w: any, i: number) => ({ w, i })).filter(({ w }: any) => w.days_so_far > 0)
      .map(({ w, i }: any) => ({ label: 'W' + w.number, percentage: pctOf(r.weekly_totals[i], n * w.days_so_far * 2) }));
    const dist: Record<string, number> = { excellent: 0, good: 0, fair: 0, poor: 0 };
    r.students.forEach((st: any) => { dist[bandOf(pc(st))] += 1; });
    const below = r.students.filter((st: any) => pc(st) < 75).length;
    const sorted = r.students.slice().sort((a: any, b: any) => pc(a) - pc(b));
    const low = sorted[0], high = sorted[sorted.length - 1];
    const say: string[] = [];
    if (n) {
      say.push(below ? `${below} of ${n} student${n === 1 ? ' is' : 's are'} below 75%.` : `All ${n} students are at 75% or more.`);
      if (Math.abs(amPct - pmPct) >= 3) say.push(`Afternoons are ${Math.round(Math.abs(amPct - pmPct) * 10) / 10} points ${pmPct < amPct ? 'lower' : 'higher'} than mornings.`);
      if (n > 1 && high && low && pc(high) !== pc(low)) say.push(`Highest ${high.student_name.split(' ')[0]} (${fmtPct(pc(high))}), lowest ${low.student_name.split(' ')[0]} (${fmtPct(pc(low))}).`);
    }
    const ql = q.trim().toLowerCase();
    let rows = r.students.filter((st: any) => (!band || bandOf(pc(st)) === band) && (!ql || `${st.student_name} ${st.admission_no || ''}`.toLowerCase().includes(ql)));
    if (order !== 'roll') rows = rows.slice().sort((a: any, b: any) => (order === 'low' ? 1 : -1) * (pc(a) - pc(b)));
    const groups = order === 'roll' ? byGender(rows) : [{ title: order === 'low' ? 'Lowest first' : 'Highest first', rows }];
    return (
      <>
        <AttHero pct={classPct} ringLabel={done ? 'This term' : 'So far'} warn={classPct < 75}
          kicker={done ? `Term complete · ${ti.total_school_days} school days` : `Week ${curWeek} of ${ti.total_weeks} · ${daysSoFar} of ${ti.total_school_days} days`} title={r.class_name}>
          {say.length ? <Text style={{ color: C.slate, marginTop: 4, lineHeight: 19, fontSize: 13 }}>{say.join(' ')}</Text> : null}
          <Text style={{ color: C.muted, marginTop: 6, fontSize: 12.5 }}>☀ Mornings <Text style={{ fontWeight: '800', color: C.ink }}>{fmtPct(amPct)}</Text>   ⛅ Afternoons <Text style={{ fontWeight: '800', color: C.ink }}>{fmtPct(pmPct)}</Text></Text>
        </AttHero>
        <Tiles items={[
          { label: 'On roll', value: n, sub: `${boys} boys · ${girls} girls` },
          { label: 'Present per day', value: daysSoFar ? Math.round((ct.total_attendance / (daysSoFar * 2)) * 10) / 10 : 0, sub: `of ${n} students` },
          boys ? { label: 'Boys', value: fmtPct(pctOf(ct.male_attendance, boys * soFar)), sub: `${ct.male_attendance} of ${boys * soFar} sessions`, tone: pctTone(pctOf(ct.male_attendance, boys * soFar)) } : null,
          girls ? { label: 'Girls', value: fmtPct(pctOf(ct.female_attendance, girls * soFar)), sub: `${ct.female_attendance} of ${girls * soFar} sessions`, tone: pctTone(pctOf(ct.female_attendance, girls * soFar)) } : null,
        ]} />
        <Panel icon="bar-chart-outline" title="Week by week" sub={done ? 'Class rate each week' : 'Weeks so far'}><PctColumns rows={trend} /></Panel>
        <Panel icon="people-circle-outline" title="How students are spread" sub="Tap a band to list those students">
          <Spread dist={dist} total={n} active={band} onPick={(k) => setBand(band === k ? '' : k)} />
        </Panel>
        <Panel icon="people-outline" title={band ? `${band[0].toUpperCase() + band.slice(1)} students` : 'Students'} sub={`${n} on roll · ${soFar} sessions each${done ? '' : ' so far'}`}
          right={band ? <Pressable onPress={() => setBand('')}><Text style={{ color: C.brand, fontWeight: '700' }}>Show all</Text></Pressable> : null}>
          <Seg value={order} onChange={setOrder} options={[{ value: 'roll', label: 'Register' }, { value: 'low', label: 'Lowest' }, { value: 'high', label: 'Highest' }]} />
          {n > 8 ? <Search value={q} onChange={setQ} placeholder="Find a student…" /> : null}
          {!rows.length ? <Text style={{ color: C.muted, paddingVertical: 8 }}>{n ? 'No student matches.' : 'No students on this class roll.'}</Text>
            : groups.map((g) => (
              <View key={g.title}>
                <GroupHead title={g.title} count={g.rows.length} />
                {g.rows.map((st: any) => (
                  <Pressable key={st.student_id} onPress={() => navigation.push('AttStudent', { student_id: st.student_id })}
                    style={({ pressed }) => [{ paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{st.student_name}</Text>
                        <Text style={{ fontSize: 12, color: C.muted }}>{st.termly_total} of {soFar} · AM {st.termly_morning} · PM {st.termly_afternoon}</Text>
                      </View>
                      <PctBar v={pc(st)} width={56} />
                      <PctText v={pc(st)} />
                      <Icon name="chevron-forward" size={15} color={C.faint} style={{ marginLeft: 4 }} />
                    </View>
                    <WeekCells weekly={st.weekly} weeks={weeks} />
                  </Pressable>
                ))}
              </View>
            ))}
          <Text style={{ fontSize: 12, color: C.muted, marginTop: 8 }}>Each square is one week, darker when more sessions were attended{done ? '' : '; rates count school days up to today'}.</Text>
        </Panel>
      </>
    );
  };

  return (
    <Screen refreshing={rep.loading} onRefresh={rep.reload}>
      <Head title="Termly report" sub={d.term?.name}
        right={rep.data && d.term ? <ActionMenu title="Termly report" items={[
          { icon: 'document-outline', label: 'Download Excel', onPress: () => download(`/attendance/termly/export?assignment_id=${rep.data.class_id || cls}&term_id=${d.term!.id}`, 'Termly attendance') },
        ]} /> : null} />
      <ClassChips classes={d.classes} value={cls} onChange={setCls} />
      {body()}
    </Screen>
  );
}

/** Students under a threshold across the classes this account can see. */
export function AttAlertsScreen({ route, navigation }: any) {
  const p = paramsOf(route);
  const ctx = useAttCtx(p.term_id);
  const d = ctx.data;
  const [thr, setThr] = useState(75);
  const [custom, setCustom] = useState('');
  const rep = useLoader<any>(() => (d ? api.site('/attendance/api/report/alerts', { threshold: thr, term_id: d.term?.id || '' }) : null), [d, thr]);
  if (!d) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  const r = rep.data;
  const critical = r ? r.alerts.filter((x: any) => x.status === 'critical').length : 0;
  const byClass: Record<string, any[]> = {};
  (r ? r.alerts : []).forEach((x: any) => { (byClass[x.class_name] = byClass[x.class_name] || []).push(x); });
  return (
    <Screen refreshing={rep.loading} onRefresh={rep.reload}>
      <Head title="Alerts" sub="Students below a threshold"
        right={r && d.term ? <ActionMenu title="Alerts" items={[
          { icon: 'document-outline', label: 'Download the list', onPress: () => download(`/attendance/alerts/export?term_id=${d.term!.id}&threshold=${thr}`, 'Attendance alerts') },
        ]} /> : null} />
      <Text style={s.label}>Flag students below</Text>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center' }}>
        {[50, 60, 75, 90].map((t) => <Chip key={t} text={`${t}%`} on={thr === t} onPress={() => { setThr(t); setCustom(''); }} />)}
        <View style={{ flexDirection: 'row', alignItems: 'center', height: 34, borderRadius: 17, borderWidth: 1, borderColor: tbd(custom ? C.brand : C.line), backgroundColor: tbg('#fff'), paddingHorizontal: 10, marginBottom: 8 }}>
          <TextInput value={custom} onChangeText={(v) => setCustom(v.replace(/[^0-9]/g, '').slice(0, 3))} placeholder="Other" keyboardType="number-pad"
            onSubmitEditing={() => { const n = Number(custom); if (n > 0 && n <= 100) setThr(n); }} onBlur={() => { const n = Number(custom); if (n > 0 && n <= 100) setThr(n); }}
            style={{ width: 48, fontSize: 14, color: C.ink, padding: 0 }} placeholderTextColor={C.faint} accessibilityLabel="Custom threshold" />
          <Text style={{ color: C.muted }}>%</Text>
        </View>
      </View>
      {rep.error ? (isNoNet(rep.error) ? <AttOfflineFallback navigation={navigation} /> : <ErrorBox message={rep.error} onRetry={rep.reload} />) : !r ? <Loading /> : (
        <>
          <Tiles items={[
            { label: 'Flagged', value: r.alerts.length, sub: `below ${r.threshold}%`, tone: r.alerts.length ? 'mid' : 'good' },
            { label: 'Critical', value: critical, sub: 'need urgent follow-up', tone: critical ? 'bad' : '' },
            { label: 'Warning', value: r.alerts.length - critical, sub: 'keep an eye on', tone: r.alerts.length - critical ? 'mid' : '' },
            { label: 'Classes affected', value: Object.keys(byClass).length, sub: r.term?.name },
          ]} />
          <UnmarkedNote classes={r.unmarked_classes} what="the alerts" />
          {!r.alerts.length ? <Pick icon="checkmark-circle-outline" title="No students flagged" text={`Every student you can see is at or above ${r.threshold}% for this term.`} /> : (
            <View style={[s.card, { paddingVertical: 4 }]}>
              {Object.entries(byClass).map(([c, list]) => (
                <View key={c}>
                  <GroupHead title={c} count={list.length} />
                  {list.map((a) => (
                    <Person key={a.student_id + c} name={a.student_name} tone={a.status === 'critical' ? 'out' : 'half'}
                      sub={`${a.present} of ${a.total} sessions · ${a.status}`}
                      onPress={a.id ? () => navigation.push('AttStudent', { student_id: a.id }) : undefined}
                      right={<><PctBar v={a.percentage} width={44} /><PctText v={a.percentage} /></>} />
                  ))}
                </View>
              ))}
            </View>
          )}
        </>
      )}
    </Screen>
  );
}
