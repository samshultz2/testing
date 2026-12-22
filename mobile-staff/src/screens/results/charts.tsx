// Small charts for the analytics screens, drawn with plain views so labels
// never stretch: horizontal bars, columns, takeaways, student lists, trends.
import React, { useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { toneColor } from '../../kit';
import { Avatar, C, F, Icon, IconName, s, Text } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

export const r1 = (v: any) => (v == null ? null : Math.round(Number(v) * 10) / 10);
export const toneOf = (v: any, pm: number) => (v == null ? '' : v >= 70 ? 'good' : v >= pm ? 'mid' : 'bad');
/** One decimal place at most (89.6, 259.3, 12). */
export const f1 = (v: any) => { const x = r1(v); return x == null || !Number.isFinite(x) ? String(v ?? '') : Number.isInteger(x) ? String(x) : x.toFixed(1); };
export const n1 = (v: any) => (v == null ? '–' : f1(v));
const BAR = { good: '#10b981', mid: '#f59e0b', bad: '#ef4444', '': '#94a3b8', n: '#6366f1' } as any;

/** A titled block inside a screen. */
export function Panel({ icon, title, sub, right, children, tone }: { icon?: IconName; title: string; sub?: string; right?: React.ReactNode; children: React.ReactNode; tone?: 'warn' }) {
  const warn = tone === 'warn';
  return (
    <View style={[s.card, { borderRadius: 22, padding: 16 }, warn && { borderWidth: 1, borderColor: tbd('#fde68a') }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
        {icon ? (
          <View style={{ width: 32, height: 32, borderRadius: 11, backgroundColor: tbg(warn ? '#fef3c7' : C.soft), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
            <Icon name={icon} size={16} color={tfg(warn ? '#b45309' : C.brand)} />
          </View>
        ) : null}
        <View style={{ flex: 1 }}>
          <Text style={{ fontFamily: F.headSemi, fontSize: 16, color: C.ink }}>{title}</Text>
          {sub ? <Text style={{ fontSize: 12.5, color: C.muted, marginTop: 1 }}>{sub}</Text> : null}
        </View>
        {right}
      </View>
      {children}
    </View>
  );
}

/** Horizontal bars: label (and a small line), bar, value. */
export function HBars<T>({ rows, max = 100, pctSign, pm = 50, label, value, sub, onRow }:
  { rows: T[]; max?: number | 'auto'; pctSign?: boolean; pm?: number; label: (r: T) => string; value: (r: T) => number | null; sub?: (r: T) => string; onRow?: (r: T) => void }) {
  const m = Math.max(1, max === 'auto' ? Math.max(...rows.map((r) => Number(value(r)) || 0)) : max);
  return (
    <View>
      {rows.map((r, i) => {
        const v = value(r);
        const w = Math.max(0, Math.min(100, ((Number(v) || 0) / m) * 100));
        const t = max === 'auto' ? 'n' : toneOf(v, pm);
        return (
          <Pressable key={i} disabled={!onRow} onPress={() => onRow?.(r)} style={({ pressed }) => [{ paddingVertical: 7 }, pressed && { opacity: 0.6 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'baseline' }}>
              <Text style={{ flex: 1, fontWeight: '600', color: C.ink }} numberOfLines={1}>{label(r)}
                {sub ? <Text style={{ fontWeight: '400', color: C.muted, fontSize: 12.5 }}>  {sub(r)}</Text> : null}</Text>
              <Text style={{ fontWeight: '800', color: tfg(max === 'auto' ? C.ink : toneColor(t)), marginLeft: 8 }}>{v == null ? '–' : f1((v))}{pctSign ? '%' : ''}</Text>
              {onRow ? <Icon name="chevron-forward" size={15} color={C.faint} style={{ marginLeft: 4 }} /> : null}
            </View>
            <View style={{ height: 8, backgroundColor: tbg('#eef2f7'), borderRadius: 99, marginTop: 5, overflow: 'hidden' }}>
              <View style={{ width: `${w}%`, height: '100%', borderRadius: 99, backgroundColor: tbg(BAR[t]) }} />
            </View>
          </Pressable>
        );
      })}
    </View>
  );
}

/** Vertical columns (grade or score-band counts). */
export function Cols({ bars, pm = 50 }: { bars: { label: string; value: number; tone?: string }[]; pm?: number }) {
  const m = Math.max(1, ...bars.map((b) => b.value || 0));
  return (
    <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 150, paddingTop: 6 }}>
      {bars.map((b, i) => {
        const lo = parseInt(b.label, 10);
        const t = b.tone || (Number.isFinite(lo) ? (lo >= 70 ? 'good' : lo >= pm ? 'mid' : 'bad') : 'n');
        return (
          <View key={i} style={{ flex: 1, alignItems: 'center', marginHorizontal: 2 }}>
            <Text style={{ fontSize: 11.5, color: C.slate, fontWeight: '700' }}>{b.value || ''}</Text>
            <View style={{ height: 100, justifyContent: 'flex-end', width: '70%' }}>
              <View style={{ height: `${((b.value || 0) / m) * 100}%`, backgroundColor: tbg(BAR[t] || BAR.n), borderTopLeftRadius: 5, borderTopRightRadius: 5, minHeight: b.value ? 3 : 0 }} />
            </View>
            <Text style={{ fontSize: 10.5, color: C.muted, marginTop: 4 }} numberOfLines={1}>{b.label}</Text>
          </View>
        );
      })}
    </View>
  );
}

/** Passed vs below pass. */
export function PassSplit({ rate, assessed }: { rate: number; assessed: number }) {
  const passed = Math.round(((rate || 0) / 100) * (assessed || 0));
  return (
    <View>
      <View style={{ flexDirection: 'row', height: 16, borderRadius: 99, overflow: 'hidden', backgroundColor: tbg('#fee2e2') }}>
        <View style={{ width: `${Math.min(100, rate || 0)}%`, backgroundColor: tbg('#10b981') }} />
      </View>
      <View style={{ flexDirection: 'row', marginTop: 10, justifyContent: 'space-between' }}>
        <Text style={{ color: tfg('#047857'), fontWeight: '700' }}>● {passed} passed</Text>
        <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{n1(rate)}%</Text>
        <Text style={{ color: tfg('#b91c1c'), fontWeight: '700' }}>● {(assessed || 0) - passed} below</Text>
      </View>
    </View>
  );
}

export type Insight = { tone?: string; title: string; text: string };
const INS: Record<string, [string, string, IconName]> = {
  positive: ['#ecfdf5', '#047857', 'checkmark-circle'], negative: ['#fff1f2', '#be123c', 'warning'],
  watch: ['#fffbeb', '#b45309', 'eye'], insight: ['#eef2ff', '#4338ca', 'bulb'],
};
/** Takeaways / recommendations. */
export function Insights({ items, limit }: { items: Insight[]; limit?: number }) {
  const [all, setAll] = useState(false);
  if (!items.length) return null;
  const shown = limit && !all ? items.slice(0, limit) : items;
  return (
    <View style={{ marginBottom: 6 }}>
      {shown.map((it, i) => {
        const t = INS[it.tone || 'insight'] || INS.insight;
        return (
          <View key={i} style={{ flexDirection: 'row', backgroundColor: tbg(t[0]), borderRadius: 14, padding: 12, marginBottom: 8 }}>
            <Icon name={t[2]} size={19} color={tfg(t[1])} style={{ marginRight: 10, marginTop: 1 }} />
            <View style={{ flex: 1 }}>
              <Text style={{ fontWeight: '800', color: tfg(t[1]) }}>{it.title}</Text>
              <Text style={{ color: C.slate, marginTop: 2, lineHeight: 19 }}>{it.text}</Text>
            </View>
          </View>
        );
      })}
      {limit && items.length > limit ? (
        <Pressable onPress={() => setAll((v) => !v)} style={{ paddingVertical: 6 }}>
          <Text style={{ color: C.brand, fontWeight: '700' }}>{all ? 'Show fewer' : `Show all ${items.length} recommendations`}</Text>
        </Pressable>
      ) : null}
    </View>
  );
}

/** Ranked students with their average; tap opens the report card. */
export function StudentList({ rows, pm, onOpen, empty, showClass, good }:
  { rows: any[]; pm: number; onOpen?: ((id: number) => void) | null; empty: string; showClass?: boolean; good?: boolean }) {
  if (!rows.length) return <Text style={{ color: C.muted, paddingVertical: 8 }}>{empty}</Text>;
  return (
    <View>
      {rows.map((st, i) => (
        <Pressable key={st.id || i} disabled={!onOpen || !st.id} onPress={() => onOpen?.(st.id)}
          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
          <Text style={{ width: 24, color: C.muted, fontWeight: '700' }}>{i + 1}</Text>
          <Avatar name={st.name} size={34} />
          <View style={{ flex: 1, marginLeft: 10 }}>
            <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{st.name}</Text>
            {(showClass && st.class) || st.failed != null ? <Text style={{ color: C.muted, fontSize: 12.5 }}>
              {[showClass && st.class, st.failed != null && `${st.failed} subject${st.failed === 1 ? '' : 's'} failing`].filter(Boolean).join(' · ')}</Text> : null}
          </View>
          <Text style={{ fontWeight: '800', fontSize: 16, color: tfg(toneColor(good ? 'good' : toneOf(st.average, pm))) }}>{n1(st.average)}</Text>
          {onOpen && st.id ? <Icon name="id-card-outline" size={19} color={C.brand} style={{ marginLeft: 10 }} /> : null}
        </Pressable>
      ))}
    </View>
  );
}

/** League row: label, line, meter and value; optional pill. */
export function LeagueRow({ rank, title, sub, value, pm, pill, pillTone, onPress, lead }:
  { rank?: number; title: string; sub?: string; value: any; pm: number; pill?: string; pillTone?: string; onPress?: () => void; lead?: React.ReactNode }) {
  const medal = rank === 1 ? '#f59e0b' : rank === 2 ? '#94a3b8' : rank === 3 ? '#b45309' : '';
  return (
    <Pressable disabled={!onPress} onPress={onPress} style={({ pressed }) => [{ paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {rank ? <View style={{ width: 26, height: 26, borderRadius: 13, backgroundColor: tbg(medal || '#f1f5f9'), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
          <Text style={{ fontWeight: '800', fontSize: 12.5, color: tfg(medal ? '#fff' : C.slate) }}>{rank}</Text></View> : null}
        {lead ? <View style={{ marginRight: 10 }}>{lead}</View> : null}
        <View style={{ flex: 1 }}>
          <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{title}</Text>
          {sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={2}>{sub}</Text> : null}
        </View>
        {pill ? <View style={{ paddingHorizontal: 8, paddingVertical: 3, borderRadius: 99, backgroundColor: tbg((toneColor(pillTone || '') || C.slate) + '1f'), marginLeft: 6 }}>
          <Text style={{ fontSize: 11.5, fontWeight: '700', color: tfg(pillTone === 'muted' ? C.muted : toneColor(pillTone || '')) }}>{pill}</Text></View> : null}
        <Text style={{ fontWeight: '800', fontSize: 16, marginLeft: 10, color: tfg(toneColor(toneOf(value, pm))) }}>{n1(value)}</Text>
        {onPress ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 4 }} /> : null}
      </View>
      <View style={{ height: 6, backgroundColor: tbg('#eef2f7'), borderRadius: 99, marginTop: 7, overflow: 'hidden' }}>
        <View style={{ width: `${Math.max(0, Math.min(100, Number(value) || 0))}%`, height: '100%', backgroundColor: tbg(BAR[toneOf(value, pm)]) }} />
      </View>
    </Pressable>
  );
}

/** Averages over the last few terms (and per subject). */
export function Trend({ trends, pm, showPass }: { trends: any; pm: number; showPass?: boolean }) {
  const names: string[] = trends.term_names;
  return (
    <>
      <Panel icon="trending-up" title="Average score by term">
        <HBars pm={pm} rows={names.map((nm, i) => ({ nm, v: trends.averages[i] }))} label={(r) => r.nm} value={(r) => r.v} />
      </Panel>
      {showPass && trends.pass_rates ? (
        <Panel icon="stats-chart" title="Pass rate by term">
          <HBars pm={50} pctSign rows={names.map((nm, i) => ({ nm, v: trends.pass_rates[i] }))} label={(r) => r.nm} value={(r) => r.v} />
        </Panel>
      ) : null}
      {trends.subjects?.length ? (
        <Panel icon="book" title="Subjects across terms">
          <ScrollView horizontal showsHorizontalScrollIndicator={false}>
            <View>
              <View style={{ flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: C.line, paddingBottom: 6 }}>
                <Text style={{ width: 130, fontWeight: '700', color: C.muted, fontSize: 12.5 }}>Subject</Text>
                {names.map((nm) => <Text key={nm} style={{ width: 86, textAlign: 'right', fontWeight: '700', color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{nm}</Text>)}
              </View>
              {trends.subjects.map((sb: any) => (
                <View key={sb.name} style={{ flexDirection: 'row', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                  <Text style={{ width: 130, color: C.ink }} numberOfLines={1}>{sb.name}</Text>
                  {sb.values.map((v: any, i: number) => {
                    const p = i > 0 ? sb.values[i - 1] : null;
                    const dl = v != null && p != null ? v - p : null;
                    return (
                      <Text key={i} style={{ width: 86, textAlign: 'right', fontWeight: '700', color: tfg(toneColor(toneOf(v, pm))) }}>{n1(v)}
                        {dl != null && Math.abs(dl) >= 0.5 ? <Text style={{ fontSize: 11, color: tfg(dl > 0 ? '#059669' : '#dc2626') }}> {dl > 0 ? '▲' : '▼'}{n1(Math.abs(dl))}</Text> : null}
                      </Text>
                    );
                  })}
                </View>
              ))}
            </View>
          </ScrollView>
        </Panel>
      ) : null}
    </>
  );
}

const SERIES = ['#6366f1', '#10b981', '#f59e0b', '#ef4444', '#0ea5e9', '#a855f7'];
/** A line chart drawn with plain views: one or more series over the same
 *  labels, with dots, values on the last point and a light grid. */
export function LineChart({ labels, series, height = 160, suffix = '', min, max }:
  { labels: string[]; series: { name?: string; values: (number | null)[]; color?: string }[]; height?: number; suffix?: string; min?: number; max?: number }) {
  const [w, setW] = useState(0);
  const all = series.flatMap((sr) => sr.values).filter((v): v is number => v != null && Number.isFinite(Number(v))).map(Number);
  if (!all.length || !labels.length) return <Text style={{ color: C.muted, paddingVertical: 8 }}>Not enough data to draw a trend yet.</Text>;
  let lo = min ?? Math.min(...all), hi = max ?? Math.max(...all);
  if (hi === lo) { hi += 1; lo -= 1; }
  const pad = (hi - lo) * 0.12; if (min == null) lo -= pad; if (max == null) hi += pad;
  const n = labels.length, padX = 18, inner = Math.max(1, w - padX * 2);
  const x = (i: number) => padX + (n === 1 ? inner / 2 : (inner * i) / (n - 1));
  const y = (v: number) => height - ((v - lo) / (hi - lo)) * height;
  // Long series (e.g. 30 days): small dots, a date every few points, and
  // values only on the highest and the latest point.
  const dense = n > 10;
  const stride = Math.ceil(n / 5);
  const peak = (vals: (number | null)[]) => vals.reduce<number>((b, v, i) => (v != null && (b < 0 || Number(v) > Number(vals[b])) ? i : b), -1);
  return (
    <View>
      <View onLayout={(e) => setW(e.nativeEvent.layout.width)} style={{ height: height + 8, marginTop: 6 }}>
        {[0, 0.5, 1].map((g) => <View key={g} style={{ position: 'absolute', left: 0, right: 0, top: g * height, height: 1, backgroundColor: tbg('#eef2f7') }} />)}
        {w ? series.map((sr, si) => {
          const col = sr.color || SERIES[si % SERIES.length];
          const pts = sr.values.map((v, i) => (v == null ? null : { x: x(i), y: y(Number(v)), v: Number(v) }));
          return (
            <React.Fragment key={si}>
              {pts.map((p, i) => {
                const q = pts[i + 1];
                if (!p || !q) return null;
                const dx = q.x - p.x, dy = q.y - p.y, len = Math.sqrt(dx * dx + dy * dy);
                return <View key={'l' + i} style={{ position: 'absolute', left: (p.x + q.x) / 2 - len / 2, top: (p.y + q.y) / 2 - 1.5, width: len, height: 3, borderRadius: 2,
                  backgroundColor: tbg(col), transform: [{ rotate: `${Math.atan2(dy, dx)}rad` }] }} />;
              })}
              {pts.map((p, i) => p ? (dense ? (
                <View key={'d' + i} style={{ position: 'absolute', left: p.x - 2.5, top: p.y - 2.5, width: 5, height: 5, borderRadius: 3, backgroundColor: tbg(col) }} />
              ) : (
                <View key={'d' + i} style={{ position: 'absolute', left: p.x - 5, top: p.y - 5, width: 10, height: 10, borderRadius: 5, backgroundColor: tbg('#fff'), borderWidth: 2.5, borderColor: tbd(col) }} />
              )) : null)}
              {pts.map((p, i) => p && (dense ? (i === peak(sr.values) || i === pts.length - 1) : (series.length === 1 || i === pts.length - 1)) ? (
                <Text key={'v' + i} style={{ position: 'absolute', left: p.x - 30, width: 60, textAlign: 'center', top: p.y - 22, fontSize: 11, fontWeight: '800', color: tfg(col) }}>{f1((p.v))}{suffix}</Text>
              ) : null)}
            </React.Fragment>
          );
        }) : null}
      </View>
      <View style={{ height: 18, marginTop: 4 }}>
        {w ? labels.map((l, i) => (dense && i % stride && i !== n - 1) || (dense && i !== n - 1 && n - 1 - i < stride / 2) ? null : (
          <Text key={i} numberOfLines={1} style={{ position: 'absolute', left: x(i) - 40, width: 80, textAlign: 'center', fontSize: 11, color: C.muted }}>{l}</Text>
        )) : null}
      </View>
      {series.length > 1 ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6, gap: 12 }}>
          {series.map((sr, si) => (
            <View key={si} style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: tbg(sr.color || SERIES[si % SERIES.length]), marginRight: 5 }} />
              <Text style={{ fontSize: 12, color: C.slate }}>{sr.name}</Text>
            </View>
          ))}
        </View>
      ) : null}
    </View>
  );
}

/** One bar split into coloured parts (e.g. a grade spread), with a legend. */
export function StackBar({ parts, legend = true }: { parts: { label: string; value: number; color: string }[]; legend?: boolean }) {
  const total = parts.reduce((n, p) => n + (p.value || 0), 0) || 1;
  return (
    <View>
      <View style={{ flexDirection: 'row', height: 18, borderRadius: 99, overflow: 'hidden', backgroundColor: tbg('#eef2f7') }}>
        {parts.filter((p) => p.value).map((p, i) => <View key={i} style={{ width: `${(p.value / total) * 100}%`, backgroundColor: tbg(p.color) }} />)}
      </View>
      {legend ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 8, gap: 10 }}>
          {parts.map((p, i) => (
            <View key={i} style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ width: 9, height: 9, borderRadius: 3, backgroundColor: tbg(p.color), marginRight: 5 }} />
              <Text style={{ fontSize: 12, color: C.slate }}>{p.label} <Text style={{ fontWeight: '700', color: C.ink }}>{p.value}</Text></Text>
            </View>
          ))}
        </View>
      ) : null}
    </View>
  );
}

/** A change, coloured by whether up is good. */
export function Delta({ v, suffix = '', goodUp = true, small }: { v: number | null | undefined; suffix?: string; goodUp?: boolean | null; small?: boolean }) {
  if (v == null || !Number.isFinite(Number(v))) return <Text style={{ color: C.faint, fontSize: small ? 12 : 13 }}>–</Text>;
  const n = Number(v);
  const good = n === 0 || goodUp == null ? null : (n > 0) === goodUp;
  const col = good == null ? C.muted : good ? '#059669' : '#dc2626';
  return <Text style={{ color: tfg(col), fontWeight: '800', fontSize: small ? 12 : 13 }}>{n > 0 ? '▲' : n < 0 ? '▼' : '•'} {f1((Math.abs(n)))}{suffix}</Text>;
}

/** Two-column comparison rows (A vs B with the change). */
export function CompareRows({ rows, a, b }: { rows: { label: string; a: any; b: any; delta?: number | null; suffix?: string; goodUp?: boolean | null; sub?: string }[]; a: string; b: string }) {
  return (
    <View>
      <View style={{ flexDirection: 'row', paddingBottom: 6, borderBottomWidth: 1, borderBottomColor: C.line }}>
        <Text style={{ flex: 1, fontSize: 12, fontWeight: '700', color: C.muted }}>Measure</Text>
        <Text style={{ width: 62, textAlign: 'right', fontSize: 12, fontWeight: '700', color: C.muted }}>{a}</Text>
        <Text style={{ width: 62, textAlign: 'right', fontSize: 12, fontWeight: '700', color: C.muted }}>{b}</Text>
        <Text style={{ width: 66, textAlign: 'right', fontSize: 12, fontWeight: '700', color: C.muted }}>Change</Text>
      </View>
      {rows.map((r, i) => (
        <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
          <View style={{ flex: 1 }}>
            <Text style={{ color: C.ink, fontWeight: '600' }} numberOfLines={2}>{r.label}</Text>
            {r.sub ? <Text style={{ color: C.muted, fontSize: 11.5 }} numberOfLines={2}>{r.sub}</Text> : null}
          </View>
          <Text style={{ width: 62, textAlign: 'right', color: C.slate }}>{r.a == null ? '–' : `${f1((r.a))}${r.suffix || ''}`}</Text>
          <Text style={{ width: 62, textAlign: 'right', fontWeight: '800', color: C.ink }}>{r.b == null ? '–' : `${f1((r.b))}${r.suffix || ''}`}</Text>
          <View style={{ width: 66, alignItems: 'flex-end' }}><Delta v={r.delta ?? (r.a != null && r.b != null ? Number(r.b) - Number(r.a) : null)} suffix={r.suffix} goodUp={r.goodUp} small /></View>
        </View>
      ))}
    </View>
  );
}

/** Colour for a WAEC/NECO grade. */
export const GRADE_COL: Record<string, string> = { A1: '#059669', B2: '#10b981', B3: '#34d399', C4: '#0ea5e9', C5: '#38bdf8', C6: '#7dd3fc', D7: '#f59e0b', E8: '#f97316', F9: '#ef4444' };
/** Horizontally scrolling table: first column fixed width, then columns. */
export function Table({ head, rows, first = 140, col = 74, onRow }:
  { head: string[]; rows: { cells: React.ReactNode[]; key?: any }[]; first?: number; col?: number; onRow?: (i: number) => void }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false}>
      <View>
        <View style={{ flexDirection: 'row', borderBottomWidth: 1, borderBottomColor: C.line, paddingBottom: 6 }}>
          {head.map((h, i) => <Text key={i} numberOfLines={2} style={{ width: i ? col : first, textAlign: i ? 'center' : 'left', fontWeight: '700', color: C.muted, fontSize: 12 }}>{h}</Text>)}
        </View>
        {rows.map((r, ri) => (
          <Pressable key={r.key ?? ri} disabled={!onRow} onPress={() => onRow?.(ri)} style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
            {r.cells.map((c, i) => (
              <View key={i} style={{ width: i ? col : first, alignItems: i ? 'center' : 'flex-start' }}>
                {typeof c === 'string' || typeof c === 'number' ? <Text numberOfLines={1} style={{ color: tfg(i ? C.slate : C.ink), fontWeight: i ? '600' : '700' }}>{c}</Text> : c}
              </View>
            ))}
          </Pressable>
        ))}
      </View>
    </ScrollView>
  );
}
