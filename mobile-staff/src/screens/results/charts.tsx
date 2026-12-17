// Small charts for the analytics screens, drawn with plain views so labels
// never stretch: horizontal bars, columns, takeaways, student lists, trends.
import React, { useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { fmtNum } from '../../site';
import { toneColor } from '../../kit';
import { Avatar, C, F, Icon, IconName, s, Text } from '../../ui';

export const r1 = (v: any) => (v == null ? null : Math.round(Number(v) * 10) / 10);
export const toneOf = (v: any, pm: number) => (v == null ? '' : v >= 70 ? 'good' : v >= pm ? 'mid' : 'bad');
export const n1 = (v: any) => (v == null ? '–' : fmtNum(r1(v)));
const BAR = { good: '#10b981', mid: '#f59e0b', bad: '#ef4444', '': '#94a3b8', n: '#6366f1' } as any;

/** A titled block inside a screen. */
export function Panel({ icon, title, sub, right, children, tone }: { icon?: IconName; title: string; sub?: string; right?: React.ReactNode; children: React.ReactNode; tone?: 'warn' }) {
  return (
    <View style={[s.card, tone === 'warn' && { borderWidth: 1, borderColor: '#fde68a' }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
        {icon ? <Icon name={icon} size={18} color={tone === 'warn' ? '#b45309' : C.brand} style={{ marginRight: 8 }} /> : null}
        <View style={{ flex: 1 }}>
          <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink }}>{title}</Text>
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
              <Text style={{ fontWeight: '800', color: max === 'auto' ? C.ink : toneColor(t), marginLeft: 8 }}>{v == null ? '–' : fmtNum(r1(v))}{pctSign ? '%' : ''}</Text>
              {onRow ? <Icon name="chevron-forward" size={15} color={C.faint} style={{ marginLeft: 4 }} /> : null}
            </View>
            <View style={{ height: 8, backgroundColor: '#eef2f7', borderRadius: 99, marginTop: 5, overflow: 'hidden' }}>
              <View style={{ width: `${w}%`, height: '100%', borderRadius: 99, backgroundColor: BAR[t] }} />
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
              <View style={{ height: `${((b.value || 0) / m) * 100}%`, backgroundColor: BAR[t] || BAR.n, borderTopLeftRadius: 5, borderTopRightRadius: 5, minHeight: b.value ? 3 : 0 }} />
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
      <View style={{ flexDirection: 'row', height: 16, borderRadius: 99, overflow: 'hidden', backgroundColor: '#fee2e2' }}>
        <View style={{ width: `${Math.min(100, rate || 0)}%`, backgroundColor: '#10b981' }} />
      </View>
      <View style={{ flexDirection: 'row', marginTop: 10, justifyContent: 'space-between' }}>
        <Text style={{ color: '#047857', fontWeight: '700' }}>● {passed} passed</Text>
        <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{n1(rate)}%</Text>
        <Text style={{ color: '#b91c1c', fontWeight: '700' }}>● {(assessed || 0) - passed} below</Text>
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
          <View key={i} style={{ flexDirection: 'row', backgroundColor: t[0], borderRadius: 14, padding: 12, marginBottom: 8 }}>
            <Icon name={t[2]} size={19} color={t[1]} style={{ marginRight: 10, marginTop: 1 }} />
            <View style={{ flex: 1 }}>
              <Text style={{ fontWeight: '800', color: t[1] }}>{it.title}</Text>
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
          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: '#f1f5f9' }, pressed && { opacity: 0.6 }]}>
          <Text style={{ width: 24, color: C.muted, fontWeight: '700' }}>{i + 1}</Text>
          <Avatar name={st.name} size={34} />
          <View style={{ flex: 1, marginLeft: 10 }}>
            <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{st.name}</Text>
            {(showClass && st.class) || st.failed != null ? <Text style={{ color: C.muted, fontSize: 12.5 }}>
              {[showClass && st.class, st.failed != null && `${st.failed} subject${st.failed === 1 ? '' : 's'} failing`].filter(Boolean).join(' · ')}</Text> : null}
          </View>
          <Text style={{ fontWeight: '800', fontSize: 16, color: toneColor(good ? 'good' : toneOf(st.average, pm)) }}>{n1(st.average)}</Text>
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
    <Pressable disabled={!onPress} onPress={onPress} style={({ pressed }) => [{ paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: '#f1f5f9' }, pressed && { opacity: 0.6 }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {rank ? <View style={{ width: 26, height: 26, borderRadius: 13, backgroundColor: medal || '#f1f5f9', alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
          <Text style={{ fontWeight: '800', fontSize: 12.5, color: medal ? '#fff' : C.slate }}>{rank}</Text></View> : null}
        {lead ? <View style={{ marginRight: 10 }}>{lead}</View> : null}
        <View style={{ flex: 1 }}>
          <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{title}</Text>
          {sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={2}>{sub}</Text> : null}
        </View>
        {pill ? <View style={{ paddingHorizontal: 8, paddingVertical: 3, borderRadius: 99, backgroundColor: (toneColor(pillTone || '') || C.slate) + '1f', marginLeft: 6 }}>
          <Text style={{ fontSize: 11.5, fontWeight: '700', color: pillTone === 'muted' ? C.muted : toneColor(pillTone || '') }}>{pill}</Text></View> : null}
        <Text style={{ fontWeight: '800', fontSize: 16, marginLeft: 10, color: toneColor(toneOf(value, pm)) }}>{n1(value)}</Text>
        {onPress ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 4 }} /> : null}
      </View>
      <View style={{ height: 6, backgroundColor: '#eef2f7', borderRadius: 99, marginTop: 7, overflow: 'hidden' }}>
        <View style={{ width: `${Math.max(0, Math.min(100, Number(value) || 0))}%`, height: '100%', backgroundColor: BAR[toneOf(value, pm)] }} />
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
                <View key={sb.name} style={{ flexDirection: 'row', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: '#f1f5f9' }}>
                  <Text style={{ width: 130, color: C.ink }} numberOfLines={1}>{sb.name}</Text>
                  {sb.values.map((v: any, i: number) => {
                    const p = i > 0 ? sb.values[i - 1] : null;
                    const dl = v != null && p != null ? v - p : null;
                    return (
                      <Text key={i} style={{ width: 86, textAlign: 'right', fontWeight: '700', color: toneColor(toneOf(v, pm)) }}>{n1(v)}
                        {dl != null && Math.abs(dl) >= 0.5 ? <Text style={{ fontSize: 11, color: dl > 0 ? '#059669' : '#dc2626' }}> {dl > 0 ? '▲' : '▼'}{n1(Math.abs(dl))}</Text> : null}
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
