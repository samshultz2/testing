// Results Explorer (compare arms and classes, quick and custom filters) and
// Subject Combination (pick subjects, stack conditions, export or split into
// balanced groups). Both use the same class-and-arm picker.
import React, { useMemo, useRef, useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';
import { download, fmtNum, openUrl, pct, tone, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Blank, Head, Meter, PageView, Search, Select, Seg, Sheet, Tiles, toneColor, useNotice } from '../../kit';
import { Button, C, Card, Choices, Icon, s, Text } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

const hasScores = (r: any) => r.total > 0 || Object.keys(r.subjects || {}).length > 0;
const mean = (a: number[]) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : null);
const r1 = (x: any) => (x == null ? null : Math.round(x * 10) / 10);
const medal = (n?: number) => (n === 1 ? 'amber' : n === 2 ? 'slate' : n === 3 ? 'orange' : 'indigo') as any;

/** Term + "which classes and arms" picker; loads when the sheet is confirmed. */
function ScopePicker({ d, go, action = 'Show results' }: { d: any; go: (p: any) => void; action?: string }) {
  const loaded: string[] = (d.scopes || []).map(String);
  const [open, setOpen] = useState(false);
  const [sel, setSel] = useState<Set<string>>(new Set(loaded));
  const opts: any[] = d.scope_options || [];
  const allIds = opts.flatMap((c) => c.arms.map((a: any) => String(a.assignment_id)));
  const toggle = (k: string) => setSel((x) => { const n = new Set(x); n.has(k) ? n.delete(k) : n.add(k); return n; });
  const toggleClass = (cls: any, on: boolean) => setSel((x) => { const n = new Set(x); cls.arms.forEach((a: any) => { const k = String(a.assignment_id); on ? n.add(k) : n.delete(k); }); return n; });
  const scopes: any[] = d.scope_meta || [];
  const summary = scopes.length ? (scopes.length <= 3 ? scopes.map((x) => x.label).join(', ') : `${scopes.slice(0, 2).map((x) => x.label).join(', ')} +${scopes.length - 2} more`) : 'No classes chosen';
  const changed = [...sel].sort().join(',') !== loaded.slice().sort().join(',');
  return (
    <Card style={{ paddingBottom: 4 }}>
      <Select label="Term" value={d.term_id ?? ''} blank="Select term" options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name }))}
        onChange={(v) => go({ term_id: v, scopes: '' })} />
      <Text style={s.label}>Classes</Text>
      <Pressable disabled={!d.term_id} onPress={() => { setSel(new Set(loaded)); setOpen(true); }} style={[s.inputWrap, { justifyContent: 'space-between', marginBottom: 12, opacity: d.term_id ? 1 : 0.5 }]}>
        <Text style={{ flex: 1, fontWeight: '600', color: tfg(scopes.length ? C.ink : C.faint) }} numberOfLines={1}>{summary}</Text>
        <Icon name="chevron-down" size={18} color={C.muted} />
      </Pressable>
      <Sheet open={open} title="Classes & arms" onClose={() => setOpen(false)}>
        {opts.length ? opts.map((cls) => {
          const ids = cls.arms.map((a: any) => String(a.assignment_id));
          const on = ids.filter((i: string) => sel.has(i)).length;
          const all = on === ids.length;
          return (
            <View key={cls.class_id} style={{ paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
              <Pressable onPress={() => toggleClass(cls, !all)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4 }}>
                <Icon name={all ? 'checkbox' : on ? 'remove-circle' : 'square-outline'} size={22} color={tfg(on ? C.brand : C.faint)} />
                <Text style={{ marginLeft: 10, fontWeight: '700', fontSize: 16, color: C.ink, flex: 1 }}>{cls.class_name}</Text>
                {cls.arms.length > 1 ? <Text style={{ color: C.muted }}>{on}/{cls.arms.length}</Text> : null}
              </Pressable>
              {cls.arms.length > 1 ? (
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 6, marginLeft: 32 }}>
                  {cls.arms.map((a: any) => {
                    const k = String(a.assignment_id); const onA = sel.has(k);
                    return (
                      <Pressable key={k} onPress={() => toggle(k)} style={{ paddingHorizontal: 12, paddingVertical: 6, borderRadius: 99, borderWidth: 1.5,
                        borderColor: tbd(onA ? C.brand : C.line), backgroundColor: tbg(onA ? C.brand : '#fff') }}>
                        <Text style={{ color: tfg(onA ? '#fff' : C.slate), fontWeight: '600' }}>{a.arm_name || cls.class_name}</Text>
                      </Pressable>
                    );
                  })}
                </View>
              ) : null}
            </View>
          );
        }) : <Text style={{ color: C.muted }}>Choose a term to see its classes.</Text>}
        <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 14 }}>
          <Pressable onPress={() => setSel(new Set(sel.size === allIds.length ? [] : allIds))} hitSlop={8}>
            <Text style={{ color: C.brand, fontWeight: '700' }}>{sel.size === allIds.length ? 'Clear all' : 'Select all'}</Text></Pressable>
          <Text style={{ flex: 1, textAlign: 'center', color: C.muted }}>{sel.size} selected</Text>
        </View>
        <Button title={action} icon="checkmark" disabled={!sel.size || !changed} onPress={() => { setOpen(false); go({ scopes: [...sel].join(',') }); }} style={{ marginTop: 12 }} />
      </Sheet>
    </Card>
  );
}

function NoRows({ d, title }: { d: any; title: string }) {
  const loaded = d.scopes || [];
  return loaded.length ? <Blank icon="grid-outline" title="No scores yet" text={`No scores have been entered for the chosen class arm${loaded.length === 1 ? '' : 's'} this term.`} />
    : <Blank icon="layers-outline" title={title} text={d.term_id ? 'Tap Classes above and choose the arms to include.' : 'Choose a term first.'} />;
}

function NumBox({ value, onChange, placeholder, label }: { value: string; onChange: (v: string) => void; placeholder?: string; label: string }) {
  return (
    <View style={[s.inputWrap, { minHeight: 46, flex: 1 }]}>
      <TextInput value={value} onChangeText={onChange} keyboardType="decimal-pad" placeholder={placeholder} placeholderTextColor={C.faint}
        style={s.input} accessibilityLabel={label} />
    </View>
  );
}

/** Student card: rank, name, average; expands to every subject. */
function StudentCard({ r, rank, subjects, pm, multi, value, sub, hi }: any) {
  const [open, setOpen] = useState(false);
  return (
    <Card style={{ padding: 14, marginBottom: 10 }}>
      <Pressable onPress={() => setOpen(!open)} accessibilityState={{ expanded: open }} style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Badge text={rank || '–'} tint={medal(rank)} />
        <View style={{ flex: 1, marginLeft: 12 }}>
          <Text style={{ fontWeight: '700', color: C.ink }}>{r.student}</Text>
          <Text style={{ fontSize: 12.5, color: C.muted }}>{multi ? r.scope_label + ' · ' : ''}{sub}</Text>
        </View>
        <Text style={{ fontWeight: '700', fontSize: 17, color: tfg(toneColor(value == null ? '' : tone(value, pm))) }}>{value == null ? '–' : fmtNum(value)}</Text>
        <Icon name={open ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} style={{ marginLeft: 6 }} />
      </Pressable>
      {open ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 12 }}>
          {subjects.filter((x: any) => r.subjects[String(x.id)] != null).map((x: any) => {
            const v = r.subjects[String(x.id)];
            return (
              <View key={x.id} style={{ width: '31%', backgroundColor: tbg(hi === String(x.id) ? '#eef2ff' : '#f8fafc'), borderRadius: 10, padding: 8 }}>
                <Text style={{ fontSize: 11.5, color: C.muted }} numberOfLines={1}>{x.name}</Text>
                <Text style={{ fontWeight: '700', color: tfg(toneColor(tone(v, pm))) }}>{fmtNum(v)}</Text>
              </View>
            );
          })}
          {!subjects.some((x: any) => r.subjects[String(x.id)] != null) ? <Text style={{ color: C.muted }}>No scores yet.</Text> : null}
        </View>
      ) : null}
    </Card>
  );
}

// ---- Results Explorer -------------------------------------------------------
const OPS: [string, string][] = [['gte', 'at least'], ['lte', 'at most'], ['between', 'between'], ['eq', 'exactly']];
const SIGN: Record<string, string> = { gte: '≥', lte: '≤', eq: '=', between: '' };

export function ExploreScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/broadsheet/explore');
  const d = p.data;
  const [quick, setQuick] = useState('all');
  const [field, setField] = useState('average');
  const [op, setOp] = useState('gte');
  const [v1, setV1] = useState('');
  const [v2, setV2] = useState('');
  const [focus, setFocus] = useState<number | null>(null);
  const [q, setQ] = useState('');
  const [sort, setSort] = useState('average|desc');
  return (
    <PageView p={p}>{() => {
      const rows: any[] = d.rows || [];
      const subjects: any[] = d.subjects_union || [];
      const scopes: any[] = d.scope_meta || [];
      const pm = Number(d.pass_mark) || 50;
      const u = d.urls || {};
      const loaded: string[] = (d.scopes || []).map(String);
      const termName = (d.terms.find((t: any) => String(t.id) === String(d.term_id)) || {}).full_name || '';
      const n1 = parseFloat(v1), n2 = parseFloat(v2);
      const customOn = quick === 'custom' && (op === 'between' ? !Number.isNaN(n1) && !Number.isNaN(n2) : !Number.isNaN(n1));
      const fieldVal = (r: any, f = field) => (f === 'average' ? r.average : f === 'total' ? r.total : r.subjects[String(f)]);
      const fieldName = (f = field) => (f === 'average' ? 'Average' : f === 'total' ? 'Total' : (subjects.find((x) => String(x.id) === String(f)) || {}).name || 'Subject');
      const passes = (r: any) => {
        if (quick === 'pass') return hasScores(r) && r.average >= pm;
        if (quick === 'fail') return hasScores(r) && r.average < pm;
        if (quick === 'dist') return hasScores(r) && r.average >= 70;
        if (!customOn) return true;
        const x = fieldVal(r);
        if (x == null) return false;
        if (op === 'gte') return x >= n1;
        if (op === 'lte') return x <= n1;
        if (op === 'eq') return x === n1;
        return x >= Math.min(n1, n2) && x <= Math.max(n1, n2);
      };
      const customLabel = customOn ? `${fieldName()} ${op === 'between' ? `${Math.min(n1, n2)}–${Math.max(n1, n2)}` : `${SIGN[op]} ${n1}`}` : 'Custom';
      const filter = quick === 'pass' ? { field: 'average', op: 'gte', v1: pm } : quick === 'fail' ? { field: 'average', op: 'lte', v1: pm - 0.01 }
        : quick === 'dist' ? { field: 'average', op: 'gte', v1: 70 } : customOn ? { field, op, v1, ...(op === 'between' ? { v2 } : {}) } : {};
      const exportUrl = (fmt: string) => withQuery(u.export, { term_id: d.term_id || '', scopes: loaded.join(','), format: fmt, ...filter });
      const [sortKey, sortDir] = sort.split('|');
      const sortVal = (r: any) => (sortKey === 'name' ? r.student : fieldVal(r, sortKey) ?? -1);
      const term = q.trim().toLowerCase();
      const filtered = rows.filter(passes);
      const shown = filtered.filter((r) => (focus == null || r.assignment_id === focus) && (!term || r.student.toLowerCase().includes(term)));
      shown.sort((a, b) => {
        if (hasScores(a) !== hasScores(b)) return hasScores(a) ? -1 : 1;
        const x = sortVal(a), y = sortVal(b);
        const c = typeof x === 'string' ? x.localeCompare(y) : x - y;
        return sortDir === 'desc' ? -c : c;
      });
      const rank = new Map<any, number>();
      rows.filter(hasScores).sort((a, b) => b.average - a.average).forEach((r, i) => rank.set(r, i + 1));
      const stat = (list: any[]) => {
        const sc = list.filter((r) => r.total > 0);
        const passN = sc.filter((r) => r.average >= pm).length;
        return { n: list.length, avg: mean(sc.map((r) => r.average)), pass: pct(passN, sc.length), passN, scored: sc.length, match: list.filter(passes).length };
      };
      const all = stat(rows);
      const byScope = scopes.map((sc) => ({ sc, st: stat(rows.filter((r) => r.assignment_id === sc.assignment_id)) }));
      const best = byScope.filter((x) => x.st.avg != null).sort((a, b) => (b.st.avg as number) - (a.st.avg as number))[0];
      const top = rows.slice().sort((a, b) => b.average - a.average)[0];
      const subjAvg = subjects.map((x) => ({ ...x, avg: mean(rows.map((r) => r.subjects[String(x.id)]).filter((v) => v != null)) })).filter((x) => x.avg != null);
      const weakest = subjAvg.slice().sort((a, b) => a.avg - b.avg)[0];
      const filtering = quick !== 'all' && (quick !== 'custom' || customOn);
      const count = (f: (r: any) => boolean) => rows.filter((r) => hasScores(r) && f(r)).length;
      return (
        <>
          <Head title="Results Explorer" sub={[termName, scopes.length ? `${scopes.length} class arm${scopes.length === 1 ? '' : 's'}` : ''].filter(Boolean).join(' · ') || 'Compare results across arms and classes'}
            right={<ActionMenu items={[
              rows.length && u.export && { heading: filtering ? `Download (${filtered.length} filtered)` : 'Download' },
              rows.length && u.export && { icon: 'grid', label: 'Excel', onPress: () => download(exportUrl('excel'), 'Results') },
              rows.length && u.export && { icon: 'document', label: 'PDF', onPress: () => download(exportUrl('pdf'), 'Results') },
              { heading: 'More' },
              u.combine && { icon: 'layers', label: 'Combine subjects', onPress: () => navigation.push('Combine', { url: u.combine }) },
              u.broadsheet && { icon: 'grid-outline', label: 'Class broadsheet', onPress: () => openUrl(navigation, u.broadsheet) },
            ]} />} />
          <ScopePicker d={d} go={p.go} />
          {rows.length ? (
            <>
              <Tiles hero items={[
                { label: 'Students', value: all.n, sub: `${scopes.length} arm${scopes.length === 1 ? '' : 's'} · ${all.scored} with scores` },
                all.avg != null && { label: 'Average', value: fmtNum(r1(all.avg)), unit: '%', tone: tone(all.avg, pm) },
                { label: 'Passing', value: all.pass, unit: '%', sub: `${all.passN} of ${all.scored} at ${pm}+`, tone: all.pass >= 50 ? 'good' : 'bad' },
                top && top.total > 0 && { label: 'Top student', value: fmtNum(top.average), unit: '%', sub: `${top.student} · ${top.scope_label}` },
                scopes.length > 1 && best && { label: 'Best arm', value: fmtNum(r1(best.st.avg)), unit: '%', sub: best.sc.label, tone: tone(best.st.avg, pm) },
                scopes.length <= 1 && weakest && { label: 'Weakest subject', value: fmtNum(r1(weakest.avg)), sub: weakest.name, tone: tone(weakest.avg, pm) },
              ]} />
              {scopes.length > 1 ? (
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }}>
                  {byScope.map(({ sc, st }) => {
                    const on = focus === sc.assignment_id;
                    return (
                      <Pressable key={sc.assignment_id} onPress={() => setFocus(on ? null : sc.assignment_id)} accessibilityState={{ selected: on }}
                        style={[s.card, { width: '48.5%', padding: 12, marginBottom: 10, borderWidth: 2, borderColor: tbd(on ? C.brand : 'transparent') }]}>
                        <Text style={{ fontWeight: '800', color: C.ink }} numberOfLines={1}>{sc.label}</Text>
                        <Text style={{ color: C.muted, fontSize: 12 }}>{st.n} students{filtering ? ` · ${st.match} match` : ''}</Text>
                        <View style={{ flexDirection: 'row', marginTop: 8 }}><Text style={{ flex: 1, color: C.slate, fontSize: 12.5 }}>Average</Text>
                          <Text style={{ fontWeight: '800', color: tfg(toneColor(tone(st.avg, pm))) }}>{st.avg == null ? '–' : fmtNum(r1(st.avg))}</Text></View>
                        <Meter value={st.avg || 0} max={100} color={tfg(toneColor(tone(st.avg, pm)))} />
                        <View style={{ flexDirection: 'row', marginTop: 8 }}><Text style={{ flex: 1, color: C.slate, fontSize: 12.5 }}>Passing</Text>
                          <Text style={{ fontWeight: '800', color: C.ink }}>{st.pass}%</Text></View>
                        <Meter value={st.pass} max={100} color={tfg(st.pass >= 50 ? '#10b981' : '#ef4444')} />
                      </Pressable>
                    );
                  })}
                </View>
              ) : null}
              <Choices value={quick} onChange={setQuick} items={[
                { value: 'all', label: `Everyone ${rows.length}` },
                { value: 'pass', label: `Passing (${pm}+) ${count((r) => r.average >= pm)}` },
                { value: 'fail', label: `Below ${pm} ${count((r) => r.average < pm)}` },
                { value: 'dist', label: `Distinction ${count((r) => r.average >= 70)}` },
                { value: 'custom', label: `⚙ ${customLabel}` },
              ]} />
              {quick === 'custom' ? (
                <Card>
                  <Select label="Show students whose" value={field} onChange={(v) => setField(String(v))}
                    options={[{ value: 'average', label: 'Average' }, { value: 'total', label: 'Total' }, ...subjects.map((x) => ({ value: String(x.id), label: x.name }))]} />
                  <Text style={s.label}>is</Text>
                  <Choices value={op} onChange={setOp} items={OPS.map(([v, l]) => ({ value: v, label: l }))} />
                  <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
                    <NumBox value={v1} onChange={setV1} placeholder={String(pm)} label={op === 'between' ? 'From' : 'Value'} />
                    {op === 'between' ? <><Text style={{ color: C.muted }}>and</Text><NumBox value={v2} onChange={setV2} placeholder="100" label="To" /></> : null}
                  </View>
                  {v1 || v2 ? <Button title="Clear" kind="ghost" onPress={() => { setV1(''); setV2(''); }} style={{ marginTop: 10 }} /> : null}
                </Card>
              ) : null}
              {focus != null ? (
                <Pressable onPress={() => setFocus(null)} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                  <Text style={{ color: C.muted }}>Showing only </Text>
                  <Badge text={`${(scopes.find((x) => x.assignment_id === focus) || {}).label} ✕`} tint="indigo" />
                </Pressable>
              ) : null}
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <Select label="Sort" value={sort} onChange={(v) => setSort(String(v))} options={[
                { value: 'average|desc', label: 'Highest average' }, { value: 'average|asc', label: 'Lowest average' },
                { value: 'total|desc', label: 'Highest total' }, { value: 'name|asc', label: 'Name A–Z' },
                ...subjects.map((x) => ({ value: `${x.id}|desc`, label: `${x.name} (highest)` }))]} />
              <Text style={{ color: C.muted, marginBottom: 8 }}>{shown.length === rows.length ? `${rows.length} students` : `${shown.length} of ${rows.length}`}</Text>
              {shown.map((r) => {
                const hi = quick === 'custom' && customOn ? String(field) : null;
                const extra = hi && r.subjects[hi] != null ? ` · ${(subjects.find((x) => String(x.id) === hi) || {}).short} ${fmtNum(r.subjects[hi])}` : '';
                return <StudentCard key={r.student_id + '-' + r.assignment_id} r={r} rank={rank.get(r)} subjects={subjects} pm={pm} multi={scopes.length > 1} hi={hi}
                  value={hasScores(r) ? r.average : null} sub={(hasScores(r) ? `${r.passed} passed${r.failed ? ` · ${r.failed} failed` : ''}` : 'No scores yet') + extra} />;
              })}
              {!shown.length ? <Text style={{ color: C.muted, textAlign: 'center', padding: 16 }}>No students match.</Text> : null}
              <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center' }}>Green 70 and above · amber {pm}–69 · red below {pm}</Text>
            </>
          ) : <NoRows d={d} title="Pick classes to compare" />}
        </>
      );
    }}</PageView>
  );
}

// ---- Subject Combination ----------------------------------------------------
const BASES: [string, string][] = [['combo_average', 'Chosen subjects · average'], ['combo_total', 'Chosen subjects · total'],
  ['all_average', 'All subjects · average'], ['all_total', 'All subjects · total']];
const COPS: [string, string][] = [['gte', 'at least'], ['lte', 'at most'], ['eq', 'exactly']];
const COLS: [string, string][] = [['student', 'Student'], ['class', 'Class'], ['arm', 'Arm'], ['subjects', 'Each subject'],
  ['total', 'Combined total'], ['average', 'Combined average'], ['missing', 'Missing count']];
const FORMATS: [string, string, any][] = [['pdf', 'PDF', 'document'], ['image', 'Image', 'image'], ['excel', 'Excel', 'grid'], ['word', 'Word', 'document-text'], ['csv', 'CSV', 'list']];

export function CombineScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/broadsheet/combine');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [subjSel, setSubjSel] = useState<Set<string>>(new Set());
  const condId = useRef(1);
  const [conds, setConds] = useState<any[]>([{ id: 0, basis: 'combo_average', component: '', op: 'gte', value: '' }]);
  const [q, setQ] = useState('');
  const [sort, setSort] = useState('combo_total|desc');
  const [showExport, setShowExport] = useState(false);
  const [expTitle, setExpTitle] = useState('');
  const [groupsN, setGroupsN] = useState(1);
  const [cols, setCols] = useState<Record<string, boolean>>({ student: true, class: true, arm: true, subjects: true, total: true, average: true, missing: false });
  const [busy, setBusy] = useState(false);
  const setCond = (id: number, k: string, v: any) => setConds((cs) => cs.map((c) => (c.id === id ? { ...c, [k]: v } : c)));
  const rows: any[] = d?.rows || [];
  const subjects: any[] = d?.subjects_union || [];
  const chosen = subjects.filter((x) => subjSel.has(String(x.id)));
  const computed = useMemo(() => rows.map((r) => {
    let total = 0, missing = 0;
    chosen.forEach((x) => { const v = r.subjects[String(x.id)]; if (v != null) total += v; else missing += 1; });
    total = Math.round(total * 10) / 10;
    return { ...r, combo_total: total, combo_average: chosen.length ? Math.round((total / chosen.length) * 100) / 100 : 0, combo_missing: missing };
  }), [d, subjSel]); // eslint-disable-line
  return (
    <PageView p={p} footer={() => chosen.length && rows.length ? (
      <View style={{ padding: 12, backgroundColor: tbg('#fff'), borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="Export…" icon="download" onPress={() => setShowExport(true)} />
      </View>
    ) : null}>{() => {
      const scopes: any[] = d.scope_meta || [];
      const ats: any[] = d.assessment_types || [];
      const pm = Number(d.pass_mark) || 50;
      const u = d.urls || {};
      const loaded: string[] = (d.scopes || []).map(String);
      const termName = (d.terms.find((t: any) => String(t.id) === String(d.term_id)) || {}).full_name || '';
      const condValue = (r: any, basis: string, component: string) => {
        if (basis === 'all_total') return r.total;
        if (basis === 'all_average') return r.average;
        if (!chosen.length) return null;
        let tot = 0;
        chosen.forEach((x) => {
          const sid = String(x.id);
          const v = component ? r.components?.[sid]?.[String(component)] : r.subjects[sid];
          tot += v != null ? v : 0;
        });
        tot = Math.round(tot * 10) / 10;
        return basis === 'combo_total' ? tot : Math.round((tot / chosen.length) * 100) / 100;
      };
      const activeConds = conds.filter((c) => c.value !== '' && !Number.isNaN(parseFloat(c.value)));
      const active = activeConds.length > 0 && chosen.length > 0;
      const passes = (r: any, c: any) => {
        const x = condValue(r, c.basis, c.basis.indexOf('combo') === 0 ? c.component : '');
        if (x == null) return false;
        const v = parseFloat(c.value);
        return c.op === 'gte' ? x >= v : c.op === 'lte' ? x <= v : x === v;
      };
      const matching = active ? computed.filter((r) => activeConds.every((c) => passes(r, c))) : computed;
      const [sortKey, sortDir] = sort.split('|');
      const sortVal = (r: any) => (sortKey === 'name' ? r.student : r[sortKey]);
      const term = q.trim().toLowerCase();
      const shown = matching.filter((r) => !term || r.student.toLowerCase().includes(term));
      shown.sort((a, b) => { const x = sortVal(a), y = sortVal(b); const c = typeof x === 'string' ? x.localeCompare(y) : x - y; return sortDir === 'desc' ? -c : c; });
      const avg = matching.length ? matching.reduce((a, r) => a + r.combo_average, 0) / matching.length : null;
      const best = matching.slice().sort((a, b) => b.combo_average - a.combo_average)[0];
      const exportUrl = (fmt: string) => {
        const keys: string[] = [];
        COLS.forEach(([k]) => { if (!cols[k]) return; if (k === 'subjects') chosen.forEach((x) => keys.push('subj:' + x.id)); else keys.push(k); });
        return withQuery(u.export, {
          term_id: d.term_id || '', scopes: loaded.join(','), subjects: chosen.map((x) => x.id).join(','),
          conditions: activeConds.length ? JSON.stringify(activeConds.map((c) => ({ basis: c.basis, component: c.basis.indexOf('combo') === 0 ? c.component : '', op: c.op, value: c.value }))) : '',
          columns: keys.join(','), title: expTitle.trim(), groups: groupsN >= 2 ? groupsN : '', format: fmt,
        });
      };
      const doExport = async (fmt: string) => {
        if (!chosen.length) { notify('error', 'Pick at least one subject to combine.'); return; }
        setBusy(true);
        try {
          if (fmt === 'image') {
            let page = 1, total = 1;
            do {
              const r = await download(withQuery(exportUrl(fmt), { page }), `Subject combination${page > 1 ? ` (page ${page})` : ''}`);
              if (!r.ok) break;
              total = r.pages || 1; page += 1;
            } while (page <= total);
          } else await download(exportUrl(fmt), 'Subject combination');
        } finally { setBusy(false); }
        setShowExport(false);
      };
      return (
        <>
          <Head title="Subject Combination" sub={[termName, scopes.length ? `${scopes.length} class arm${scopes.length === 1 ? '' : 's'}` : ''].filter(Boolean).join(' · ') || 'Find who qualifies across a set of subjects'}
            right={<ActionMenu items={[
              chosen.length && { icon: 'download', label: 'Export…', onPress: () => setShowExport(true) },
              { heading: 'More' },
              u.explore && { icon: 'funnel', label: 'Results Explorer', onPress: () => navigation.push('Explore', { url: u.explore }) },
              u.broadsheet && { icon: 'grid-outline', label: 'Class broadsheet', onPress: () => openUrl(navigation, u.broadsheet) },
            ]} />} />
          {banner}
          <Step n={1} text="Choose classes" />
          <ScopePicker d={d} go={p.go} action="Load students" />
          {rows.length ? (
            <>
              <Step n={2} text="Pick the subjects to combine" right={chosen.length ? <Pressable onPress={() => setSubjSel(new Set())}><Text style={{ color: C.brand, fontWeight: '700' }}>Clear</Text></Pressable> : undefined} />
              <Card>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                  {subjects.map((x) => {
                    const on = subjSel.has(String(x.id));
                    return (
                      <Pressable key={x.id} onPress={() => setSubjSel((set) => { const n = new Set(set); const k = String(x.id); n.has(k) ? n.delete(k) : n.add(k); return n; })}
                        accessibilityState={{ selected: on }} style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, borderWidth: 1.5,
                          borderColor: tbd(on ? C.brand : C.line), backgroundColor: tbg(on ? C.brand : '#fff') }}>
                        <Text style={{ color: tfg(on ? '#fff' : C.slate), fontWeight: '600' }}>{on ? '✓ ' : ''}{x.name}</Text>
                      </Pressable>
                    );
                  })}
                </View>
                {chosen.length ? <Text style={{ color: C.muted, marginTop: 10, lineHeight: 19 }}><Text style={{ fontWeight: '700', color: C.ink }}>{chosen.map((x) => x.name).join(' + ')}</Text> · averages divide by {chosen.length}; a missing score counts as 0.</Text> : null}
              </Card>
              {chosen.length ? (
                <>
                  <Step n={3} text="Who qualifies?" sub="all conditions must be met" />
                  <Card>
                    {conds.map((c, i) => {
                      const isCombo = c.basis.indexOf('combo') === 0;
                      return (
                        <View key={c.id} style={{ borderBottomWidth: i < conds.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9'), paddingBottom: 8, marginBottom: 8 }}>
                          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                            <Text style={{ fontWeight: '800', color: C.brand, flex: 1 }}>{i === 0 ? 'Where' : 'and'}</Text>
                            <Pressable onPress={() => setConds((cs) => (cs.length > 1 ? cs.filter((x) => x.id !== c.id) : cs.map((x) => ({ ...x, value: '' }))))} hitSlop={8} accessibilityLabel="Remove condition">
                              <Icon name="close-circle" size={20} color={C.faint} /></Pressable>
                          </View>
                          <Select value={c.basis} onChange={(v) => setCond(c.id, 'basis', v)} options={BASES.map(([v, l]) => ({ value: v, label: l }))} />
                          {isCombo && ats.length ? <Select value={c.component} onChange={(v) => setCond(c.id, 'component', v)}
                            options={[{ value: '', label: 'Whole score' }, ...ats.map((at) => ({ value: String(at.id), label: `${at.name} only` }))]} /> : null}
                          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                            <Select value={c.op} onChange={(v) => setCond(c.id, 'op', v)} options={COPS.map(([v, l]) => ({ value: v, label: `is ${l}` }))} style={{ flex: 1, marginBottom: 0 }} />
                            <View style={{ width: 100 }}><NumBox value={c.value} onChange={(v) => setCond(c.id, 'value', v)} placeholder={String(pm)} label="Value" /></View>
                          </View>
                        </View>
                      );
                    })}
                    <Button title="Add condition" icon="add" kind="ghost" onPress={() => setConds((cs) => [...cs, { id: condId.current++, basis: 'all_average', component: '', op: 'gte', value: String(pm) }])} />
                  </Card>
                  <Tiles hero items={[
                    { label: active ? 'Qualify' : 'Students', value: matching.length, sub: active ? `of ${rows.length} students` : `${scopes.length} arm${scopes.length === 1 ? '' : 's'}`, tone: active ? (matching.length ? 'good' : 'bad') : '' },
                    matching.length > 0 && avg != null && { label: 'Combined average', value: fmtNum(r1(avg)), unit: '%', tone: tone(avg, pm) },
                    best && { label: 'Best combined', value: fmtNum(best.combo_average), unit: '%', sub: best.student },
                  ]} />
                  <Search value={q} onChange={setQ} placeholder="Find a student" />
                  <Select label="Sort" value={sort} onChange={(v) => setSort(String(v))} options={[
                    { value: 'combo_total|desc', label: 'Highest combined' }, { value: 'combo_total|asc', label: 'Lowest combined' },
                    { value: 'average|desc', label: 'Highest overall' }, { value: 'name|asc', label: 'Name A–Z' }]} />
                  <Text style={{ color: C.muted, marginBottom: 8 }}>{shown.length === rows.length ? `${rows.length} students` : `${shown.length} of ${rows.length}`}</Text>
                  {shown.map((r, i) => <StudentCard key={r.student_id + '-' + r.assignment_id} r={r} rank={i + 1} subjects={chosen} pm={pm} multi={scopes.length > 1}
                    value={r.combo_average} sub={`Total ${fmtNum(r.combo_total)} · overall ${fmtNum(r.average)}${r.combo_missing ? ` · ${r.combo_missing} missing` : ''}`} />)}
                  {!shown.length ? <Text style={{ color: C.muted, textAlign: 'center', padding: 16 }}>No students meet {activeConds.length > 1 ? 'all these conditions' : 'this condition'}.</Text> : null}
                </>
              ) : <Blank icon="hand-left-outline" title="Pick some subjects" text="Tap the subjects above to combine them — e.g. Physics, Chemistry and Biology." />}
            </>
          ) : <NoRows d={d} title="Start with the classes" />}
          <Sheet open={showExport} title="Export the list" onClose={() => setShowExport(false)}>
            <Text style={s.label}>Heading (optional)</Text>
            <TextInput value={expTitle} onChangeText={setExpTitle} maxLength={120} placeholder="e.g. SSS2 SCIENCE CLASS MERIT LIST" placeholderTextColor={C.faint}
              style={[s.inputWrap, s.input, { marginBottom: 12 }]} />
            <Text style={s.label}>Columns</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
              {COLS.map(([k, l]) => (
                <Pressable key={k} onPress={() => setCols((c) => ({ ...c, [k]: !c[k] }))} style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, borderWidth: 1.5,
                  borderColor: tbd(cols[k] ? C.brand : C.line), backgroundColor: tbg(cols[k] ? C.soft : '#fff') }}>
                  <Text style={{ color: tfg(cols[k] ? C.brand : C.slate), fontWeight: '600' }}>{cols[k] ? '✓ ' : ''}{l}</Text>
                </Pressable>
              ))}
            </View>
            <Text style={s.label}>Split into balanced groups</Text>
            <Choices value={groupsN} onChange={setGroupsN} items={[1, 2, 3, 4, 5, 6].map((n) => ({ value: n, label: n === 1 ? 'One list' : `${n} groups` }))} />
            {groupsN >= 2 ? <Text style={{ color: C.muted, marginBottom: 12, lineHeight: 19 }}>Students are shared evenly across {groupsN} groups (A, B…) by combined average, so each group has a similar mix and size.</Text> : null}
            <Text style={s.label}>Download as</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              {FORMATS.map(([k, l, ic]) => <Button key={k} title={l} icon={ic} kind="soft" busy={busy} onPress={() => doExport(k)} style={{ width: '31%', minHeight: 46, paddingHorizontal: 6 }} />)}
            </View>
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

function Step({ n, text, sub, right }: { n: number; text: string; sub?: string; right?: React.ReactNode }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8, marginTop: 4 }}>
      <View style={{ width: 24, height: 24, borderRadius: 12, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center', marginRight: 8 }}>
        <Text style={{ color: '#fff', fontWeight: '800', fontSize: 13 }}>{n}</Text></View>
      <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15.5, flex: 1 }}>{text}{sub ? <Text style={{ color: C.muted, fontWeight: '500', fontSize: 13 }}>  {sub}</Text> : null}</Text>
      {right}
    </View>
  );
}
