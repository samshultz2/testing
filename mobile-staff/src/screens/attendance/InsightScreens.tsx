// Attendance insights: one student's record, school-wide analytics, and
// intervention cases for students who keep missing school.
import React, { useEffect, useState } from 'react';
import { Image, Pressable, TextInput, View } from 'react-native';
import { api, getBaseUrl, getToken, authHeaders } from '../../api';
import { actJson, download, openUrl } from '../../site';
import { ActionMenu, Banner, Head, Search, Seg, Select, Sheet, Tiles } from '../../kit';
import { Button, C, ErrorBox, F, Field, Icon, Loading, Pill, s, Screen, Text } from '../../ui';
import { HBars, Panel } from '../results/charts';
import { useLoader } from './MarkScreens';
import { AttHero, dateOf, fmtPct, GroupHead, initials, pctColor, PctBar, PctColumns, PctText, pctTone, Person, Pick, Spread, UnmarkedNote, useAttCtx, paramsOf } from './common';
import { tbg, tfg, tbd } from '../../theme';
import { AttOfflineFallback, isNoNet } from '../OfflineScreens';

const STATUS = { present: ['#10b981', 'Present'], late: ['#f59e0b', 'Late / partial'], absent: ['#ef4444', 'Absent'], unmarked: ['#e2e8f0', 'Not marked'] } as Record<string, [string, string]>;
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const ivTint = (st: string) => (st === 'Resolved' ? 'green' : st === 'Escalated' ? 'rose' : 'amber') as any;

/** Month grids of a term's school days, coloured by attendance. */
function TermCalendar({ calendar }: { calendar: any[] }) {
  const byMonth: Record<string, { y: number; m: number; days: Record<number, any> }> = {};
  calendar.forEach((c) => {
    const dt = dateOf(c.date);
    const k = `${dt.getFullYear()}-${dt.getMonth()}`;
    (byMonth[k] = byMonth[k] || { y: dt.getFullYear(), m: dt.getMonth(), days: {} }).days[dt.getDate()] = c;
  });
  const months = Object.values(byMonth).sort((a, b) => a.y - b.y || a.m - b.m);
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 14 }}>
      {months.map((mo) => {
        const first = new Date(mo.y, mo.m, 1).getDay();
        const dim = new Date(mo.y, mo.m + 1, 0).getDate();
        const cells: (number | null)[] = [];
        for (let i = 0; i < first; i++) cells.push(null);
        for (let dd = 1; dd <= dim; dd++) cells.push(dd);
        return (
          <View key={`${mo.y}-${mo.m}`} style={{ width: 7 * 34 }}>
            <Text style={{ fontWeight: '800', color: C.ink, marginBottom: 4 }}>{MONTHS[mo.m]} {mo.y}</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
              {['S', 'M', 'T', 'W', 'T', 'F', 'S'].map((w, i) => <Text key={'h' + i} style={{ width: 34, textAlign: 'center', fontSize: 11, color: C.muted, fontWeight: '700' }}>{w}</Text>)}
              {cells.map((dd, i) => {
                const c = dd ? mo.days[dd] : null;
                const st = c ? STATUS[c.status] : null;
                return (
                  <View key={i} style={{ width: 34, height: 30, alignItems: 'center', justifyContent: 'center' }}>
                    {dd ? <View accessibilityLabel={c ? `${c.date} ${st![1]}` : undefined}
                      style={{ width: 28, height: 26, borderRadius: 7, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(st ? st[0] : 'transparent') }}>
                      <Text style={{ fontSize: 12, color: tfg(st && c.status !== 'unmarked' ? '#fff' : c ? C.slate : '#cbd5e1'), fontWeight: c ? '700' : '400' }}>{dd}</Text>
                    </View> : null}
                  </View>
                );
              })}
            </View>
          </View>
        );
      })}
    </View>
  );
}

/** Find any student, then their full attendance record across terms. */
export function AttStudentScreen({ route, navigation }: any) {
  const [sid, setSid] = useState<string>(paramsOf(route).student_id ? String(paramsOf(route).student_id) : '');
  const [q, setQ] = useState('');
  const [hits, setHits] = useState<any[]>([]);
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  useEffect(() => {
    if (q.trim().length < 2) { setHits([]); return; }
    const t = setTimeout(() => { api.site<any[]>('/attendance/api/student-search', { q: q.trim() }).then(setHits).catch(() => setHits([])); }, 250);
    return () => clearTimeout(t);
  }, [q]);
  const prof = useLoader<any>(() => (sid ? api.site(`/attendance/api/student/${sid}`) : null), [sid]);
  const d = prof.data;
  const hasOpen = d && (d.interventions || []).some((i: any) => ['Open', 'In progress', 'Escalated'].includes(i.status));
  const openCase = async () => {
    const r = await actJson('/attendance/api/interventions/open', { student_id: Number(sid), term_id: d?.active_term_id });
    if (!r.ok) { setMsg({ tone: 'error', text: r.error }); return; }
    setMsg({ tone: 'success', text: 'Intervention opened. Log follow-ups under Interventions.' });
    prof.reload();
  };
  return (
    <Screen refreshing={prof.loading} onRefresh={prof.reload}>
      <Head title="Student attendance" sub="Any student's record across terms" />
      <Search value={q} onChange={setQ} placeholder="Search name or student ID…" />
      {hits.length ? (
        <View style={[s.card, { paddingVertical: 4, marginTop: -4 }]}>
          {hits.map((h) => (
            <Pressable key={h.id} onPress={() => { setSid(String(h.id)); setQ(''); setHits([]); }}
              style={({ pressed }) => [{ paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9'), flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.6 }]}>
              <Icon name="person-outline" size={18} color={C.brand} style={{ marginRight: 10 }} />
              <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{h.label}</Text>
            </Pressable>
          ))}
        </View>
      ) : null}
      {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
      {!sid ? <Pick icon="id-card-outline" title="Search for a student" text="Find any student to see their attendance across every term." />
        : prof.error ? <ErrorBox message={prof.error} onRetry={prof.reload} />
        : !d ? <Loading />
        : (
          <>
            <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }, d.warning && { borderWidth: 1, borderColor: tbd('#fecaca') }]}>
              {d.student.photo_url ? (
                <Image source={{ uri: `${getBaseUrl()}/api/v1/staff/site${d.student.photo_url}`, headers: authHeaders() }}
                  style={{ width: 56, height: 56, borderRadius: 28, marginRight: 12, backgroundColor: tbg('#e2e8f0') }} />
              ) : (
                <View style={{ width: 56, height: 56, borderRadius: 28, marginRight: 12, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center' }}>
                  <Text style={{ color: C.brand, fontWeight: '800', fontSize: 18 }}>{initials(d.student.name)}</Text>
                </View>
              )}
              <View style={{ flex: 1 }}>
                <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{d.student.name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{d.student.student_id}{d.student.gender ? ` · ${d.student.gender}` : ''} · {d.overall.terms} term{d.overall.terms === 1 ? '' : 's'}</Text>
                <Text style={{ marginTop: 4, fontWeight: '700', color: tfg(d.warning ? '#b91c1c' : '#047857'), fontSize: 12.5 }}>
                  {d.warning ? `Below the ${d.threshold}% threshold` : 'Attendance is on track'}</Text>
              </View>
              <View style={{ alignItems: 'center' }}>
                <Text style={{ fontFamily: F.head, fontSize: 22, color: tfg(pctColor(d.overall.percentage)) }}>{Math.round(d.overall.percentage)}%</Text>
                <Text style={{ fontSize: 11, color: C.muted }}>Overall</Text>
              </View>
            </View>
            {d.warning && !hasOpen ? <Button title="Open an intervention" icon="medkit-outline" onPress={openCase} style={{ marginBottom: 12 }} /> : null}
            <Tiles hero items={[
              { label: 'Full days', value: d.overall.full_days, tone: 'good' },
              { label: 'Late / partial', value: d.overall.late_days, tone: d.overall.late_days ? 'mid' : '' },
              { label: 'Absent days', value: d.overall.absent_days, tone: d.overall.absent_days ? 'bad' : '' },
              { label: 'Terms tracked', value: d.overall.terms },
            ]} />
            {d.focus ? (
              <Panel icon="calendar-outline" title={`${d.focus.term} calendar`} sub={d.focus.class}>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 10 }}>
                  {Object.entries(STATUS).map(([k, v]) => (
                    <View key={k} style={{ flexDirection: 'row', alignItems: 'center', marginRight: 12, marginBottom: 4 }}>
                      <View style={{ width: 10, height: 10, borderRadius: 3, backgroundColor: tbg(v[0]), marginRight: 5 }} /><Text style={{ fontSize: 12, color: C.muted }}>{v[1]}</Text>
                    </View>
                  ))}
                </View>
                <TermCalendar calendar={d.focus.calendar} />
              </Panel>
            ) : null}
            <Panel icon="albums-outline" title="Term by term">
              {!d.terms.length ? <Text style={{ color: C.muted }}>No attendance recorded yet.</Text> : d.terms.map((t: any) => (
                <View key={t.enrollment_id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{t.term} <Text style={{ color: C.muted, fontWeight: '400' }}>{t.session}</Text></Text>
                    <Text style={{ fontSize: 12, color: C.muted }}>{t.class} · {t.full_days} present · {t.late_days} late · {t.absent_days} absent</Text>
                  </View>
                  <PctText v={t.percentage} />
                </View>
              ))}
            </Panel>
            {d.trend.length > 1 ? <Panel icon="trending-up-outline" title="Trend by term"><PctColumns rows={d.trend} /></Panel> : null}
            {(d.interventions || []).length ? (
              <Panel icon="medkit-outline" title="Interventions">
                {d.interventions.map((iv: any) => <CaseCard key={iv.id} iv={iv} compact />)}
              </Panel>
            ) : null}
            {(d.notifications || []).length ? (
              <Panel icon="chatbubbles-outline" title="Messages to parents">
                {d.notifications.map((n: any, i: number) => (
                  <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flex: 1 }}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{String(n.title).replace('Attendance: ', '')}</Text>
                      <Text style={{ fontSize: 12, color: C.muted }}>{n.channel} · {n.date}</Text>
                    </View>
                    <Pill text={n.status} tint={n.status === 'Sent' ? 'green' : 'amber'} />
                  </View>
                ))}
              </Panel>
            ) : null}
          </>
        )}
    </Screen>
  );
}

/** One intervention case: before / now, timeline, and its actions. */
function CaseCard({ iv, compact, onFollow, onStatus, onOpen }:
  { iv: any; compact?: boolean; onFollow?: () => void; onStatus?: (st: string) => void; onOpen?: () => void }) {
  const up = iv.direction === 'up', down = iv.direction === 'down';
  return (
    <View style={[compact ? { paddingVertical: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') } : s.card,
      !compact && iv.status === 'Escalated' && { borderWidth: 1, borderColor: tbd('#fecaca') }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Pressable style={{ flex: 1 }} disabled={!onOpen} onPress={onOpen}>
          <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15 }}>{iv.name || iv.reason || 'Intervention'}</Text>
          <Text style={{ fontSize: 12, color: C.muted }}>{iv.class ? `${iv.class} · ` : ''}opened {iv.opened}{iv.opened_by ? ` by ${iv.opened_by}` : ''}</Text>
        </Pressable>
        <Pill text={iv.status} tint={ivTint(iv.status)} />
      </View>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 8 }}>
        <Text style={{ color: C.muted }}>Was <Text style={{ fontWeight: '800', color: C.ink }}>{iv.baseline != null ? fmtPct(iv.baseline) : '–'}</Text></Text>
        <Icon name="arrow-forward" size={14} color={C.faint} style={{ marginHorizontal: 8 }} />
        <Text style={{ color: C.muted }}>Now </Text><PctText v={iv.current} />
        {iv.delta != null ? <Text style={{ marginLeft: 10, fontWeight: '800', color: tfg(up ? '#047857' : down ? '#b91c1c' : C.muted) }}>{up ? '▲' : down ? '▼' : '•'} {iv.delta > 0 ? '+' : ''}{iv.delta}</Text> : null}
      </View>
      {iv.reason && iv.name ? <Text style={{ color: C.slate, marginTop: 6 }}>{iv.reason}</Text> : null}
      {iv.outcome ? <Text style={{ color: C.slate, marginTop: 4 }}>Outcome: {iv.outcome}</Text> : null}
      {(iv.notes || []).length ? (
        <View style={{ marginTop: 8, borderLeftWidth: 2, borderLeftColor: tbd('#c7d2fe'), paddingLeft: 10 }}>
          {iv.notes.map((n: any, i: number) => (
            <View key={i} style={{ marginBottom: 6 }}>
              <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13 }}>{n.kind} <Text style={{ fontWeight: '400', color: C.muted }}>· {n.date}{n.author ? ` · ${n.author}` : ''}</Text></Text>
              {n.body ? <Text style={{ color: C.slate, fontSize: 13 }}>{n.body}</Text> : null}
              {n.next_action ? <Text style={{ color: C.muted, fontSize: 12.5 }}>Next: {n.next_action}{n.next_date ? ` (by ${n.next_date})` : ''}</Text> : null}
            </View>
          ))}
        </View>
      ) : null}
      {onFollow && iv.status !== 'Resolved' ? (
        <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
          <Button title="Add note" onPress={onFollow} style={{ flex: 1, height: 42, paddingHorizontal: 6 }} />
          {iv.status !== 'Escalated' ? <Button title="Escalate" kind="ghost" onPress={() => onStatus?.('Escalated')} style={{ flex: 1, height: 42, paddingHorizontal: 6 }} /> : null}
          <Button title="Resolve" kind="soft" onPress={() => onStatus?.('Resolved')} style={{ flex: 1, height: 42, paddingHorizontal: 6 }} />
        </View>
      ) : null}
    </View>
  );
}

const KINDS = ['Note', 'Parent meeting', 'Counselling', 'Call', 'Follow-up'];

/** Cases for students who keep missing school. */
export function AttInterventionsScreen({ route, navigation }: any) {
  const ctx = useAttCtx(paramsOf(route).term_id);
  const t = ctx.data;
  const [tid, setTid] = useState('');
  useEffect(() => { if (t && !tid && t.term) setTid(String(t.term.id)); }, [t]); // eslint-disable-line react-hooks/exhaustive-deps
  const rep = useLoader<any>(() => (tid ? api.site('/attendance/api/interventions', { term_id: tid }) : null), [tid]);
  const [view, setView] = useState('');
  const [follow, setFollow] = useState<any>(null);
  const [f, setF] = useState({ kind: 'Note', body: '', next_action: '', next_date: '' });
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  if (!t) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  const d = rep.data;
  const v = view || (d && d.active.length ? 'active' : d && d.recommendations.length ? 'recommended' : 'active');
  const status = async (id: number, st: string) => {
    const r = await actJson(`/attendance/api/interventions/${id}/status`, { status: st });
    if (!r.ok) setMsg({ tone: 'error', text: r.error }); else { setMsg({ tone: 'success', text: `Case marked ${st.toLowerCase()}.` }); rep.reload(); }
  };
  const openFor = async (sid: number) => {
    const r = await actJson('/attendance/api/interventions/open', { student_id: sid, term_id: tid });
    if (!r.ok) setMsg({ tone: 'error', text: r.error }); else { setMsg({ tone: 'success', text: 'Case opened.' }); setView('active'); rep.reload(); }
  };
  const addNote = async () => {
    setBusy(true);
    const r = await actJson(`/attendance/api/interventions/${follow.id}/note`, f);
    setBusy(false);
    if (!r.ok) { setMsg({ tone: 'error', text: r.error }); return; }
    setFollow(null); setF({ kind: 'Note', body: '', next_action: '', next_date: '' });
    setMsg({ tone: 'success', text: 'Follow-up logged.' }); rep.reload();
  };
  return (
    <Screen refreshing={rep.loading} onRefresh={rep.reload}>
      <Head title="Interventions" sub="Follow up students who keep missing school" />
      {t.terms.length > 1 ? <Select label="Term" value={tid} onChange={(x) => setTid(String(x))}
        options={t.terms.map((x) => ({ value: String(x.id), label: x.name + (x.active ? ' (active)' : '') }))} /> : null}
      {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
      {rep.error ? <ErrorBox message={rep.error} onRetry={rep.reload} /> : !d ? <Loading /> : (
        <>
          <Tiles hero items={[
            { label: 'Active cases', value: d.counts.active, tone: d.counts.active ? 'mid' : '' },
            { label: 'Improving', value: d.counts.improved, tone: 'good' },
            { label: 'Declining', value: d.counts.declining, tone: d.counts.declining ? 'bad' : '' },
            { label: 'Resolved', value: d.counts.resolved },
          ]} />
          <Seg value={v} onChange={setView} options={[
            { value: 'recommended', label: 'Needs a case', count: d.recommendations.length },
            { value: 'active', label: 'Active', count: d.active.length },
            { value: 'resolved', label: 'Resolved', count: d.resolved.length }]} />
          {v === 'recommended' ? (
            !d.recommendations.length ? <Pick icon="checkmark-circle-outline" title="Nobody needs a new case" text="Every student under the threshold already has one." /> : (
              <View style={[s.card, { paddingVertical: 4 }]}>
                <GroupHead title={`Below ${d.threshold}% without an open case`} count={d.recommendations.length} />
                {d.recommendations.map((r: any) => (
                  <Person key={r.student_id} name={r.name} tone="out" sub={`${r.class} · ${r.student_id_str}`}
                    right={<><PctText v={r.percentage} />
                      <Pressable onPress={() => openFor(r.student_id)} style={{ marginLeft: 10, paddingHorizontal: 12, height: 34, borderRadius: 10, backgroundColor: C.brand, justifyContent: 'center' }}>
                        <Text style={{ color: '#fff', fontWeight: '700', fontSize: 13 }}>Open case</Text></Pressable></>} />
                ))}
              </View>
            )
          ) : (
            (v === 'active' ? d.active : d.resolved).length === 0
              ? <Pick icon={v === 'active' ? 'checkmark-circle-outline' : 'clipboard-outline'} title={v === 'active' ? 'No active interventions' : 'Nothing resolved yet'}
                  text={v === 'active' ? 'Open one from "Needs a case" or a student\'s attendance record.' : 'Resolved cases show here.'} />
              : (v === 'active' ? d.active : d.resolved).map((iv: any) => (
                <CaseCard key={iv.id} iv={iv} onFollow={() => setFollow(iv)} onStatus={(st) => status(iv.id, st)}
                  onOpen={() => navigation.push('AttStudent', { student_id: iv.student_id })} />
              ))
          )}
        </>
      )}
      <Sheet open={!!follow} title={follow ? `Follow-up · ${follow.name}` : ''} onClose={() => setFollow(null)}>
        <Text style={s.label}>What kind of follow-up?</Text>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 8 }}>
          {KINDS.map((k) => (
            <Pressable key={k} onPress={() => setF({ ...f, kind: k })} style={{ paddingHorizontal: 12, height: 34, borderRadius: 17, justifyContent: 'center', marginRight: 8, marginBottom: 8,
              backgroundColor: tbg(f.kind === k ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(f.kind === k ? C.brand : C.line) }}>
              <Text style={{ color: tfg(f.kind === k ? '#fff' : C.slate), fontWeight: '700', fontSize: 13 }}>{k}</Text>
            </Pressable>
          ))}
        </View>
        <Text style={s.label}>What happened?</Text>
        <TextInput value={f.body} onChangeText={(x) => setF({ ...f, body: x })} multiline placeholder="e.g. Spoke to mum — pupil has been unwell"
          placeholderTextColor={C.faint} style={[s.inputWrap, { height: 96, paddingTop: 12, textAlignVertical: 'top', fontSize: 15, color: C.ink, marginBottom: 12 }]} />
        <Field label="Next step (optional)" value={f.next_action} onChangeText={(x) => setF({ ...f, next_action: x })} placeholder="e.g. Check in on Friday" />
        <Field label="By (YYYY-MM-DD, optional)" value={f.next_date} onChangeText={(x) => setF({ ...f, next_date: x })} placeholder="2026-12-21" />
        <Button title="Log follow-up" icon="add" onPress={addNote} busy={busy} />
      </Sheet>
    </Screen>
  );
}

/** School-wide attendance: overview, every class, and students to watch. */
export function AttAnalyticsScreen({ route, navigation }: any) {
  const ctx = useAttCtx(paramsOf(route).term_id);
  const t = ctx.data;
  const tid = t?.term ? String(t.term.id) : '';
  const rep = useLoader<any>(() => (tid ? api.site('/attendance/api/analytics', { term_id: tid }) : null), [tid]);
  const [view, setView] = useState('overview');
  const [who, setWho] = useState('chronic');
  const [sort, setSort] = useState('high');
  const [q, setQ] = useState('');
  const [channel, setChannel] = useState('SMS');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  if (!t) return ctx.error ? <Screen><ErrorBox message={ctx.error} onRetry={ctx.refresh} /></Screen> : <Loading page />;
  const d = rep.data;
  const head = (
    <Head title="Attendance analytics" sub={t.term?.name}
      right={d ? <ActionMenu title="Export" items={[
        { icon: 'document-outline', label: 'Download Excel', onPress: () => download(`/attendance/analytics/export?term_id=${tid}&format=xlsx`, 'Attendance analytics') },
        { icon: 'document-text-outline', label: 'Download CSV', onPress: () => download(`/attendance/analytics/export?term_id=${tid}&format=csv`, 'Attendance analytics') },
      ]} /> : null} />
  );
  if (!tid) return <Screen>{head}<Pick icon="analytics-outline" title="No term" text="Set up a term to see analytics." /></Screen>;
  if (rep.error) return <Screen>{head}{isNoNet(rep.error) ? <AttOfflineFallback navigation={navigation} /> : <ErrorBox message={rep.error} onRetry={rep.reload} />}</Screen>;
  if (!d) return <Loading page text="Crunching attendance…" />;

  const k = d.kpis; const dist = d.distribution;
  const total = dist.excellent + dist.good + dist.fair + dist.poor;
  const below: any[] = d.below_list || d.chronic_list || [];
  const chronic = below.filter((x) => x.percentage < d.critical);
  const risk = below.filter((x) => x.percentage >= d.critical);
  const improved: any[] = d.most_improved || [];
  const declined: any[] = d.most_declined || [];
  const trend: any[] = d.trend || [];
  const wk = trend[trend.length - 1]; const wkPrev = trend.length > 1 ? trend[trend.length - 2] : null;
  const vsPrev = k.prev_overall != null ? Math.round((k.overall - k.prev_overall) * 100) / 100 : null;
  const days = (d.heatmap || []).filter((h: any) => h.percentage > 0);
  const lowDay = days.length > 1 ? days.reduce((a: any, b: any) => (b.percentage < a.percentage ? b : a)) : null;
  const topDay = days.length > 1 ? days.reduce((a: any, b: any) => (b.percentage > a.percentage ? b : a)) : null;
  const ranked: any[] = d.class_rank || [];
  const DAYN: Record<string, string> = { Mon: 'Mondays', Tue: 'Tuesdays', Wed: 'Wednesdays', Thu: 'Thursdays', Fri: 'Fridays' };
  const say: string[] = [];
  if (vsPrev != null && d.prev_term) say.push(vsPrev === 0 ? `Level with ${d.prev_term}.` : `${vsPrev > 0 ? 'Up' : 'Down'} ${Math.abs(vsPrev)} points on ${d.prev_term}.`);
  if (below.length) say.push(`${k.below_threshold || below.length} student${(k.below_threshold || below.length) === 1 ? ' is' : 's are'} below the ${d.threshold}% target${chronic.length ? `, ${chronic.length} under ${d.critical}%` : ''}.`);
  else if (k.students) say.push(`Every student is at or above the ${d.threshold}% target.`);
  if (lowDay && topDay && topDay.percentage - lowDay.percentage >= 2) say.push(`${DAYN[lowDay.label] || lowDay.label} are the weakest day.`);
  const lists: Record<string, { rows: any[]; empty: string }> = {
    chronic: { rows: chronic, empty: `No student is under ${d.critical}% this term.` },
    risk: { rows: risk, empty: `No student is between ${d.critical}% and ${d.threshold}%.` },
    improved: { rows: improved, empty: d.prev_term ? `Nobody improved on ${d.prev_term}.` : 'No previous term to compare with.' },
    declined: { rows: declined, empty: d.prev_term ? `Nobody slipped since ${d.prev_term}.` : 'No previous term to compare with.' },
  };
  const ql = q.trim().toLowerCase();
  const cur = lists[who];
  const rows = cur.rows.filter((x) => !ql || `${x.name} ${x.class} ${x.student_id || ''}`.toLowerCase().includes(ql));
  const classes = ranked.filter((c) => !ql || c.class.toLowerCase().includes(ql)).slice()
    .sort(sort === 'low' ? (a, b) => a.percentage - b.percentage : sort === 'az' ? (a, b) => a.class.localeCompare(b.class, undefined, { numeric: true }) : (a, b) => b.percentage - a.percentage);
  const rankOf = new Map(ranked.map((c, i) => [c.caa_id, i + 1]));
  const goStudents = (w: string) => { setWho(w); setQ(''); setView('students'); };
  const classRow = (c: any) => (
    <Pressable key={c.caa_id} onPress={() => navigation.push('AttTermly', { assignment_id: c.caa_id })}
      style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      <Text style={{ width: 28, color: C.muted, fontWeight: '800' }}>{rankOf.get(c.caa_id)}</Text>
      <View style={{ flex: 1 }}>
        <Text style={{ fontWeight: '700', color: C.ink }}>{c.class}</Text>
        <Text style={{ fontSize: 12, color: C.muted }}>{c.students} students{c.below ? ` · ${c.below} below target` : ''}{c.chronic ? ` · ${c.chronic} chronic` : ''}</Text>
      </View>
      <PctBar v={c.percentage} width={50} /><PctText v={c.percentage} />
      <Icon name="chevron-forward" size={15} color={C.faint} style={{ marginLeft: 4 }} />
    </Pressable>
  );
  const notifyLow = async () => {
    setBusy(true); setMsg(null);
    const r = await actJson('/attendance/api/notify/low', { term_id: tid, channel });
    setBusy(false);
    if (!r.ok) { setMsg({ tone: 'error', text: r.error }); return; }
    setMsg({ tone: 'success', text: r.message || 'Drafted the notice.' });
    if (r.redirect) openUrl(navigation, r.redirect, 'Notice to parents');
  };

  return (
    <Screen refreshing={rep.loading} onRefresh={rep.reload}>
      {head}
      <AttHero pct={k.overall} ringLabel="Overall" warn={k.overall < d.threshold}
        kicker={`${k.school_days} school days · ${k.students} students · ${k.classes} classes`} title="School attendance">
        {say.length ? <Text style={{ color: 'rgba(255,255,255,0.8)', marginTop: 10, lineHeight: 19, fontSize: 13 }}>{say.join(' ')}</Text> : null}
      </AttHero>
      <UnmarkedNote classes={d.unmarked_classes} what="the analytics" />
      {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
      <Seg value={view} onChange={(x) => { setView(x); setQ(''); }} options={[
        { value: 'overview', label: 'Overview' }, { value: 'classes', label: 'Classes', count: ranked.length }, { value: 'students', label: 'Students', count: below.length || undefined }]} />
      {view === 'overview' ? (
        <>
          <Tiles items={[
            wk ? { label: 'This week', value: fmtPct(wk.percentage), sub: wkPrev ? `${wk.percentage >= wkPrev.percentage ? '+' : ''}${Math.round((wk.percentage - wkPrev.percentage) * 10) / 10} pts on last week` : wk.label, tone: pctTone(wk.percentage) } : null,
            { label: `Below ${d.threshold}%`, value: k.below_threshold ?? below.length, sub: 'need watching', tone: below.length ? 'mid' : 'good' },
            { label: `Chronic (<${d.critical}%)`, value: k.chronic, sub: 'need follow-up', tone: k.chronic ? 'bad' : 'good' },
            d.prev_term ? { label: 'Improved', value: improved.length, sub: `vs ${d.prev_term}`, tone: improved.length ? 'good' : '' }
              : { label: 'Present sessions', value: (k.present_sessions || 0).toLocaleString(), sub: `of ${(k.total_opened || 0).toLocaleString()}` },
          ]} />
          <Panel icon="bar-chart-outline" title="Week by week" sub="Attendance rate each week"><PctColumns rows={trend} /></Panel>
          <Panel icon="people-circle-outline" title="How students are spread" sub={`${total} students by their term rate · tap to list`}>
            <Spread dist={dist} total={total} onPick={(b) => goStudents(b === 'poor' ? 'chronic' : 'risk')} />
          </Panel>
          <Panel icon="calendar-outline" title="By weekday" sub={lowDay ? `Lowest on ${DAYN[lowDay.label] || lowDay.label}` : 'Which days pupils miss most'}>
            <View style={{ flexDirection: 'row', gap: 6 }}>
              {(d.heatmap || []).map((h: any) => (
                <View key={h.label} style={{ flex: 1, alignItems: 'center', padding: 6, borderRadius: 12, backgroundColor: tbg(lowDay && h.label === lowDay.label ? '#fff1f2' : '#f8fafc') }}>
                  <Text style={{ fontSize: 12, fontWeight: '700', color: C.muted }}>{h.label}</Text>
                  <View style={{ height: 60, width: 14, justifyContent: 'flex-end', marginVertical: 4, backgroundColor: tbg('#eef2f7'), borderRadius: 6, overflow: 'hidden' }}>
                    <View style={{ height: `${Math.max(3, Math.min(100, h.percentage))}%`, backgroundColor: tbg(h.percentage ? pctColor(h.percentage) : 'transparent') }} />
                  </View>
                  <Text style={{ fontSize: 12, fontWeight: '800', color: C.ink }}>{h.percentage ? `${Math.round(h.percentage)}%` : '–'}</Text>
                </View>
              ))}
            </View>
          </Panel>
          <Panel icon="trophy-outline" title="Classes" sub={ranked.length > 6 ? 'Top and bottom three' : 'Highest to lowest'}>
            {!ranked.length ? <Text style={{ color: C.muted }}>No class has marked attendance yet.</Text>
              : (ranked.length > 6 ? [...ranked.slice(0, 3), null, ...ranked.slice(-3)] : ranked).map((c, i) => (c ? classRow(c) : <Text key={'g' + i} style={{ textAlign: 'center', color: C.faint }}>⋯</Text>))}
            {ranked.length ? <Pressable onPress={() => setView('classes')} style={{ paddingTop: 10 }}><Text style={{ color: C.brand, fontWeight: '700' }}>See all {ranked.length} classes ›</Text></Pressable> : null}
          </Panel>
          {d.branch_rank?.length > 1 ? (
            <Panel icon="git-branch-outline" title="Branches" sub="Highest to lowest">
              <HBars rows={d.branch_rank} pctSign pm={50} label={(r: any) => r.branch} value={(r: any) => r.percentage} />
            </Panel>
          ) : null}
        </>
      ) : view === 'classes' ? (
        <Panel icon="trophy-outline" title="All classes" sub="Tap one for its termly report">
          <Seg value={sort} onChange={setSort} options={[{ value: 'high', label: 'Highest' }, { value: 'low', label: 'Lowest' }, { value: 'az', label: 'A–Z' }]} />
          {ranked.length > 8 ? <Search value={q} onChange={setQ} placeholder="Find a class…" /> : null}
          {!classes.length ? <Text style={{ color: C.muted }}>{ranked.length ? 'No class matches.' : 'No class has marked attendance yet.'}</Text> : classes.map(classRow)}
        </Panel>
      ) : (
        <Panel icon="people-outline" title="Students to watch">
          <Seg value={who} onChange={setWho} options={[
            { value: 'chronic', label: `<${d.critical}%`, count: chronic.length }, { value: 'risk', label: 'At risk', count: risk.length },
            { value: 'improved', label: 'Up', count: improved.length }, { value: 'declined', label: 'Down', count: declined.length }]} />
          {(who === 'chronic' || who === 'risk') && below.length ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
              <View style={{ flexDirection: 'row', backgroundColor: tbg('#e2e8f0'), borderRadius: 12, padding: 3, marginRight: 8 }}>
                {['SMS', 'Email'].map((c) => (
                  <Pressable key={c} onPress={() => setChannel(c)} style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 9, backgroundColor: tbg(channel === c ? '#fff' : 'transparent') }}>
                    <Text style={{ fontWeight: '700', color: tfg(channel === c ? C.brand : C.slate), fontSize: 13 }}>{c}</Text></Pressable>
                ))}
              </View>
              <Button title="Notify parents" icon="chatbubble-ellipses-outline" onPress={notifyLow} busy={busy} style={{ flex: 1, height: 42 }} />
            </View>
          ) : null}
          {cur.rows.length > 6 ? <Search value={q} onChange={setQ} placeholder="Find a student or class…" /> : null}
          {!cur.rows.length ? <Text style={{ color: C.muted, paddingVertical: 8 }}>{cur.empty}</Text>
            : !rows.length ? <Text style={{ color: C.muted }}>No student matches “{q}”.</Text>
            : rows.map((x) => (who === 'improved' || who === 'declined'
              ? <Person key={x.id + x.class} name={x.name} sub={`${x.class} · ${fmtPct(x.from)} → ${fmtPct(x.to)}`} onPress={() => navigation.push('AttStudent', { student_id: x.id })}
                  right={<Text style={{ fontWeight: '800', color: tfg(x.delta > 0 ? '#047857' : '#b91c1c') }}>{x.delta > 0 ? '+' : ''}{Math.round(x.delta * 10) / 10}</Text>} />
              : <Person key={x.id + x.class} name={x.name} gender={x.gender} sub={`${x.class}${x.student_id ? ` · ${x.student_id}` : ''}`} tone={x.percentage < d.critical ? 'out' : ''}
                  onPress={() => navigation.push('AttStudent', { student_id: x.id })} right={<PctText v={x.percentage} />} />))}
          {(who === 'chronic' || who === 'risk') && below.length ? <Text style={{ fontSize: 12, color: C.muted, marginTop: 8 }}>Notify parents drafts a message for you to review — nothing sends automatically.</Text> : null}
        </Panel>
      )}
    </Screen>
  );
}
