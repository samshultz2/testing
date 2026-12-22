// Shared pieces for the attendance screens: the term context, class chips,
// date and week steppers, people rows, gender groups and colour helpers.
import React, { useEffect, useRef, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { api, prefs } from '../../api';
import { queryOf } from '../../site';
import { getMeta, localToday } from '../../offline/attendance';
import { C, F, Hero, Icon, IconName, s, Text } from '../../ui';
import { Ring } from '../../kit';
import { tbg, tfg, tbd } from '../../theme';

/** Screen params, plus the query of a website link it was opened from
 *  (e.g. /attendance/app?student_id=4#/student). */
export function paramsOf(route: any): Record<string, any> {
  const p = route?.params || {};
  return { ...(p.url ? queryOf(String(p.url).split('#')[0]) : {}), ...p };
}

export type Ctx = {
  can_mark: boolean; classes: { id: number; name: string }[]; default_class: number | null; default_week: number | null;
  term: { id: number; name: string } | null; terms: { id: number; name: string; active?: boolean }[];
  today: string; weeks: { id: number; number: number; start: string; end: string }[];
  /** Built from the phone's copy because there's no connection. */
  offline?: boolean;
};

/** The attendance context for a term (null = the active term). */
export function useAttCtx(termId?: number | null) {
  const [d, setD] = useState<Ctx | null>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const load = async () => {
    setLoading(true); setError('');
    try { setD(await api.site<Ctx>('/attendance/api/context', { term_id: termId || '' })); }
    catch (e: any) {
      // No connection: work from the copy kept on this phone, if there is one.
      const m = e?.code === 'offline' && !termId ? await getMeta() : null;
      if (m && m.term) {
        const today = localToday();
        const wk = m.weeks.find((w) => w.start <= today && today <= w.end) || m.weeks[m.weeks.length - 1];
        setD({ can_mark: true, classes: m.classes, default_class: null, default_week: wk ? wk.id : null, term: m.term,
          terms: [{ ...m.term, active: true }], today, weeks: m.weeks, offline: true });
      } else setError(e?.message || 'Could not load attendance.');
    }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, [termId]); // eslint-disable-line react-hooks/exhaustive-deps
  return { data: d, error, loading, refresh: load };
}

/** The class to open first: the form teacher's own, the one asked for, else
 *  the last one this phone marked (if still on the list). */
export function useClassPick(ctx: Ctx | null, asked?: any): [string, (id: string) => void] {
  const [id, setId] = useState('');
  useEffect(() => {
    if (!ctx || id) return;
    const ids = new Set(ctx.classes.map((c) => String(c.id)));
    if (asked && ids.has(String(asked))) { setId(String(asked)); return; }
    if (ctx.default_class && ids.has(String(ctx.default_class))) { setId(String(ctx.default_class)); return; }
    prefs.get('att_class').then((v) => {
      if (v && ids.has(v)) setId(v);
      else if (ctx.classes.length === 1) setId(String(ctx.classes[0].id));
    });
  }, [ctx]); // eslint-disable-line react-hooks/exhaustive-deps
  return [id, (v: string) => { setId(v); prefs.set('att_class', v); }];
}

export const ymd = (x: Date) => `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}-${String(x.getDate()).padStart(2, '0')}`;
export const dateOf = (iso: string) => new Date(String(iso).slice(0, 10) + 'T12:00:00');
/** ±1 school day (skips Saturday and Sunday). */
export function stepDay(iso: string, dir: number) {
  const d = dateOf(iso);
  do { d.setDate(d.getDate() + dir); } while (d.getDay() === 0 || d.getDay() === 6);
  return ymd(d);
}
export const niceDate = (iso: string, long?: boolean) => dateOf(iso).toLocaleDateString('en-GB',
  long ? { weekday: 'long', day: 'numeric', month: 'long' } : { weekday: 'short', day: 'numeric', month: 'short' });
export const fmtPct = (v: any) => (v == null || Number.isNaN(Number(v)) ? '–' : `${Math.round(Number(v) * 10) / 10}%`);
export const pctTone = (p: number) => (p >= 75 ? 'good' : p >= 50 ? 'mid' : 'bad');
export const pctColor = (p: number) => (p >= 75 ? '#10b981' : p >= 50 ? '#f59e0b' : '#ef4444');
export const pctOf = (n: number, d: number) => (d > 0 ? Math.round((Math.min(n, d) / d) * 10000) / 100 : 0);
export const initials = (n: string) => (n || '?').trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join('').toUpperCase() || '?';

/** Horizontal, scrollable class chips (with a search sheet when there are many). */
export function ClassChips({ classes, value, onChange }: { classes: { id: number; name: string }[]; value: string; onChange: (id: string) => void }) {
  const ref = useRef<ScrollView>(null);
  const pos = useRef<Record<string, number>>({});
  useEffect(() => {
    const x = pos.current[value];
    if (x != null) ref.current?.scrollTo({ x: Math.max(0, x - 40), animated: true });
  }, [value]);
  if (!classes.length) return <Text style={{ color: C.muted, marginBottom: 10 }}>No classes for this term.</Text>;
  return (
    <ScrollView ref={ref} horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -16, marginBottom: 10 }}
      contentContainerStyle={{ paddingHorizontal: 16, gap: 8 }}>
      {classes.map((c) => {
        const on = String(c.id) === value;
        return (
          <Pressable key={c.id} onPress={() => onChange(String(c.id))} accessibilityRole="radio" accessibilityState={{ selected: on }}
            onLayout={(e) => { pos.current[String(c.id)] = e.nativeEvent.layout.x; }}
            style={{ paddingHorizontal: 15, height: 36, borderRadius: 18, justifyContent: 'center', backgroundColor: on ? C.ink : C.card }}>
            <Text style={{ fontFamily: on ? F.bold : F.medium, fontSize: 13.5, color: on ? C.bg : C.slate }}>{c.name}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

function StepBtn({ icon, onPress, label, disabled }: { icon: IconName; onPress: () => void; label: string; disabled?: boolean }) {
  return (
    <Pressable onPress={onPress} disabled={disabled} accessibilityLabel={label} hitSlop={6}
      style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: C.card, shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 10, shadowOffset: { width: 0, height: 3 }, elevation: 1,
        alignItems: 'center', justifyContent: 'center', opacity: disabled ? 0.4 : 1 }}>
      <Icon name={icon} size={20} color={C.brand} />
    </Pressable>
  );
}

/** ‹ Wed 16 Dec › with a "Today" shortcut. Days step over weekends. */
export function DateStepper({ date, setDate, today }: { date: string; setDate: (d: string) => void; today?: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 12 }}>
      <StepBtn icon="chevron-back" label="Previous school day" onPress={() => setDate(stepDay(date, -1))} />
      <View style={{ flex: 1, height: 44, borderRadius: 22, backgroundColor: C.card, shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 10, shadowOffset: { width: 0, height: 3 }, elevation: 1,
        flexDirection: 'row', alignItems: 'center', justifyContent: 'center' }}>
        <Icon name="calendar-outline" size={17} color={C.brand} style={{ marginRight: 8 }} />
        <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15 }}>{date ? niceDate(date) : 'Pick a date'}</Text>
      </View>
      <StepBtn icon="chevron-forward" label="Next school day" onPress={() => setDate(stepDay(date, 1))} />
      {today && date !== today ? (
        <Pressable onPress={() => setDate(today)} style={{ height: 44, paddingHorizontal: 14, borderRadius: 22, backgroundColor: C.soft, justifyContent: 'center' }}>
          <Text style={{ color: C.brand, fontWeight: '700' }}>Today</Text>
        </Pressable>
      ) : null}
    </View>
  );
}

/** ‹ Week 3 · 14–18 Dec › over the term's weeks. */
export function WeekStepper({ weeks, value, onChange, current }: { weeks: Ctx['weeks']; value: string; onChange: (id: string) => void; current?: number | null }) {
  const i = weeks.findIndex((w) => String(w.id) === value);
  const w = weeks[i];
  const range = w ? `${dateOf(w.start).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })} – ${dateOf(w.end).toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}` : '';
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom: 12 }}>
      <StepBtn icon="chevron-back" label="Previous week" disabled={i <= 0} onPress={() => onChange(String(weeks[i - 1].id))} />
      <View style={{ flex: 1, minHeight: 44, borderRadius: 22, backgroundColor: C.card, shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 10, shadowOffset: { width: 0, height: 3 }, elevation: 1, alignItems: 'center', justifyContent: 'center', paddingVertical: 4 }}>
        <Text style={{ fontFamily: F.semi, color: C.ink }}>{w ? `Week ${w.number}${current && w.id === current ? ' (this week)' : ''}` : 'No weeks set up'}</Text>
        {range ? <Text style={{ fontSize: 12, color: C.muted }}>{range}</Text> : null}
      </View>
      <StepBtn icon="chevron-forward" label="Next week" disabled={i < 0 || i >= weeks.length - 1} onPress={() => onChange(String(weeks[i + 1].id))} />
    </View>
  );
}

/** Group a register by gender (boys, then girls), as the website does. */
export function byGender<T extends { gender?: string | null }>(rows: T[]) {
  const out: { title: string; rows: T[] }[] = [];
  const label = (g?: string | null) => (g === 'Male' ? 'Boys' : g === 'Female' ? 'Girls' : 'Others');
  rows.forEach((r) => {
    const t = label(r.gender);
    const last = out[out.length - 1];
    if (last && last.title === t) last.rows.push(r); else out.push({ title: t, rows: [r] });
  });
  return out;
}

export function GroupHead({ title, count }: { title: string; count?: number }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', paddingTop: 14, paddingBottom: 6 }}>
      <Text style={{ flex: 1, fontFamily: F.bold, fontSize: 13, color: C.muted, letterSpacing: 0.3 }}>{title}</Text>
      {count != null ? (
        <View style={{ minWidth: 24, height: 22, borderRadius: 11, paddingHorizontal: 7, backgroundColor: tbg('#f1f5f9'), alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ color: C.slate, fontFamily: F.bold, fontSize: 12 }}>{count}</Text>
        </View>
      ) : null}
    </View>
  );
}

/** Round initials avatar tinted by gender. */
export function Av({ name, gender, tone }: { name: string; gender?: string | null; tone?: 'out' | 'half' | '' }) {
  const bg = tone === 'out' ? '#fee2e2' : tone === 'half' ? '#fef3c7' : gender === 'Female' ? '#fce7f3' : gender === 'Male' ? '#dbeafe' : '#e2e8f0';
  const fg = tone === 'out' ? '#b91c1c' : tone === 'half' ? '#b45309' : gender === 'Female' ? '#be185d' : gender === 'Male' ? '#1d4ed8' : C.slate;
  return (
    <View style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
      <Text style={{ color: tfg(fg), fontFamily: F.bold, fontSize: 13.5 }}>{initials(name)}</Text>
    </View>
  );
}

/** Present / absent / not-marked dot for one session. */
export function Dot({ v, label }: { v: boolean | null | undefined; label: string }) {
  const bg = v == null ? '#e2e8f0' : v ? '#dcfce7' : '#fee2e2';
  const fg = v == null ? C.faint : v ? '#15803d' : '#b91c1c';
  return (
    <View accessibilityLabel={`${label} ${v == null ? 'not marked' : v ? 'present' : 'absent'}`}
      style={{ width: 30, height: 24, borderRadius: 8, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center', marginLeft: 4 }}>
      <Text style={{ fontSize: 10.5, fontWeight: '800', color: tfg(fg) }}>{label}</Text>
    </View>
  );
}

/** A person row: avatar, name, a small line, and something on the right. */
export function Person({ name, sub, gender, tone, right, onPress }:
  { name: string; sub?: string; gender?: string | null; tone?: 'out' | 'half' | ''; right?: React.ReactNode; onPress?: () => void }) {
  return (
    <Pressable disabled={!onPress} onPress={onPress}
      style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      <Av name={name} gender={gender} tone={tone} />
      <View style={{ flex: 1, marginRight: 8 }}>
        <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{name}</Text>
        {sub ? <Text style={{ fontSize: 12.5, color: tfg(tone === 'out' ? '#b91c1c' : C.muted), marginTop: 1 }} numberOfLines={2}>{sub}</Text> : null}
      </View>
      {right}
      {onPress ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 4 }} /> : null}
    </Pressable>
  );
}

/** "62.5%" in its tone colour. */
export function PctText({ v, size = 15 }: { v: number | null | undefined; size?: number }) {
  const c = v == null ? C.muted : pctColor(v);
  return <Text style={{ fontWeight: '800', color: tfg(c === '#f59e0b' ? '#b45309' : c === '#10b981' ? '#047857' : c === '#ef4444' ? '#b91c1c' : c), fontSize: size }}>{fmtPct(v)}</Text>;
}

/** Thin coloured progress bar for a percentage. */
export function PctBar({ v, width = 70 }: { v: number; width?: number }) {
  return (
    <View style={{ width, height: 7, backgroundColor: tbg('#eef2f7'), borderRadius: 99, overflow: 'hidden', marginRight: 8 }}>
      <View style={{ width: `${Math.max(2, Math.min(100, v))}%`, height: '100%', backgroundColor: tbg(pctColor(v)), borderRadius: 99 }} />
    </View>
  );
}

/** Columns for a % trend with 50% and 75% guides; tap a column to read it. */
export function PctColumns({ rows }: { rows: { label: string; percentage: number }[] }) {
  const [sel, setSel] = useState<number | null>(null);
  if (!rows.length) return <Text style={{ color: C.muted }}>No data yet.</Text>;
  const avg = rows.reduce((a, r) => a + (r.percentage || 0), 0) / rows.length;
  const cur = sel != null ? rows[sel] : null;
  const best = rows.reduce((b, r) => (r.percentage > b.percentage ? r : b), rows[0]);
  const worst = rows.reduce((b, r) => (r.percentage < b.percentage ? r : b), rows[0]);
  const every = rows.length > 12 ? Math.ceil(rows.length / 8) : 1;
  return (
    <View>
      <Text style={{ color: C.slate, fontSize: 13, marginBottom: 8 }}>
        {cur ? <Text style={{ fontWeight: '800', color: C.ink }}>{cur.label}: {fmtPct(cur.percentage)}  <Text style={{ fontWeight: '400', color: C.muted }}>
          {cur.percentage >= avg ? '+' : ''}{Math.round((cur.percentage - avg) * 10) / 10} vs average</Text></Text>
          : <>Average <Text style={{ fontWeight: '800', color: C.ink }}>{fmtPct(avg)}</Text>{rows.length > 1 ? <>  ·  Best {best.label} {fmtPct(best.percentage)}  ·  Lowest {worst.label} {fmtPct(worst.percentage)}</> : null}</>}
      </Text>
      <View style={{ height: 130, flexDirection: 'row', alignItems: 'flex-end' }}>
        {[75, 50].map((g) => (
          <View key={g} pointerEvents="none" style={{ position: 'absolute', left: 0, right: 0, bottom: (g / 100) * 130, borderTopWidth: 1, borderColor: tbd('#e2e8f0'), borderStyle: 'dashed' }}>
            <Text style={{ position: 'absolute', right: 0, top: -14, fontSize: 9.5, color: C.faint }}>{g}%</Text>
          </View>
        ))}
        {rows.map((r, i) => (
          <Pressable key={i} onPress={() => setSel(sel === i ? null : i)} accessibilityLabel={`${r.label} ${fmtPct(r.percentage)}`}
            style={{ flex: 1, height: '100%', justifyContent: 'flex-end', alignItems: 'center', paddingHorizontal: 2 }}>
            <View style={{ width: '72%', maxWidth: 26, height: `${Math.max(3, Math.min(100, r.percentage))}%`, borderTopLeftRadius: 5, borderTopRightRadius: 5,
              backgroundColor: tbg(pctColor(r.percentage)), opacity: sel == null || sel === i ? 1 : 0.4 }} />
          </Pressable>
        ))}
      </View>
      <View style={{ flexDirection: 'row', marginTop: 4 }}>
        {rows.map((r, i) => <Text key={i} style={{ flex: 1, fontSize: 10, color: C.muted, textAlign: 'center' }} numberOfLines={1}>{i % every === 0 ? r.label : ''}</Text>)}
      </View>
    </View>
  );
}

const BANDS = [
  { k: 'excellent', t: 'Excellent', r: '90% +', c: '#10b981' },
  { k: 'good', t: 'Good', r: '75–89%', c: '#84cc16' },
  { k: 'fair', t: 'Fair', r: '50–74%', c: '#f59e0b' },
  { k: 'poor', t: 'Poor', r: 'under 50%', c: '#ef4444' },
];
export const bandOf = (p: number) => (p >= 90 ? 'excellent' : p >= 75 ? 'good' : p >= 50 ? 'fair' : 'poor');

/** Students spread over the four attendance bands; tap a band to list them. */
export function Spread({ dist, total, active, onPick }: { dist: Record<string, number>; total: number; active?: string; onPick?: (k: string) => void }) {
  return (
    <View>
      <View style={{ flexDirection: 'row', height: 16, borderRadius: 99, overflow: 'hidden', backgroundColor: tbg('#eef2f7'), marginBottom: 8 }}>
        {BANDS.map((b) => (dist[b.k] ? <View key={b.k} style={{ flex: dist[b.k], backgroundColor: tbg(b.c) }} /> : null))}
      </View>
      {BANDS.map((b) => {
        const on = active === b.k;
        return (
          <Pressable key={b.k} disabled={!onPick || !dist[b.k]} onPress={() => onPick?.(b.k)}
            style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, paddingHorizontal: 6, borderRadius: 10,
              backgroundColor: tbg(on ? '#eef2ff' : 'transparent') }, pressed && { opacity: 0.6 }]}>
            <View style={{ width: 12, height: 12, borderRadius: 4, backgroundColor: tbg(b.c), marginRight: 10 }} />
            <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{b.t} <Text style={{ color: C.muted, fontWeight: '400', fontSize: 12.5 }}>{b.r}</Text></Text>
            <Text style={{ fontWeight: '800', color: C.ink, width: 34, textAlign: 'right' }}>{dist[b.k] || 0}</Text>
            <Text style={{ color: C.muted, width: 52, textAlign: 'right', fontSize: 12.5 }}>{total ? fmtPct(Math.round(((dist[b.k] || 0) / total) * 1000) / 10) : '–'}</Text>
            {onPick ? <Icon name={on ? 'checkmark' : 'chevron-forward'} size={15} color={tfg(dist[b.k] ? C.brand : 'transparent')} style={{ marginLeft: 4 }} /> : null}
          </Pressable>
        );
      })}
    </View>
  );
}

/** Small hero block: ring of a % on the left, title and lines on the right. */
export function AttHero({ pct, ringLabel, kicker, title, children, warn }:
  { pct: number; ringLabel: string; kicker?: string; title: string; children?: React.ReactNode; warn?: boolean }) {
  return (
    <Hero compact>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <View style={{ flex: 1, paddingRight: 12 }}>
          {kicker ? <Text style={{ fontSize: 12.5, color: 'rgba(255,255,255,0.7)', fontFamily: F.semi }}>{kicker}</Text> : null}
          <Text style={{ fontFamily: F.head, fontSize: 21, color: '#fff', marginTop: 2 }}>{title}</Text>
          {warn ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', alignSelf: 'flex-start', backgroundColor: 'rgba(248,113,113,0.2)', borderRadius: 99, paddingHorizontal: 9, paddingVertical: 3, marginTop: 6 }}>
              <Icon name="alert-circle" size={13} color="#fca5a5" style={{ marginRight: 4 }} />
              <Text style={{ color: '#fecaca', fontSize: 12, fontFamily: F.semi }}>Below target</Text>
            </View>
          ) : null}
        </View>
        <View style={{ alignItems: 'center' }}>
          <Ring value={pct} dark size={84} />
          <Text style={{ fontSize: 11.5, color: 'rgba(255,255,255,0.7)', marginTop: 4 }}>{ringLabel}</Text>
        </View>
      </View>
      {children}
    </Hero>
  );
}

/** A thin bar for use on the dark header. */
export function HeroBar({ label, value, max }: { label: string; value: number; max: number }) {
  const w = max ? Math.max(0, Math.min(100, (value / max) * 100)) : 0;
  return (
    <View style={{ marginTop: 10 }}>
      <View style={{ flexDirection: 'row' }}>
        <Text style={{ flex: 1, color: 'rgba(255,255,255,0.75)', fontSize: 12.5 }}>{label}</Text>
        <Text style={{ color: '#fff', fontSize: 12.5, fontFamily: F.bold }}>{value}/{max}</Text>
      </View>
      <View style={{ height: 6, borderRadius: 9, backgroundColor: 'rgba(255,255,255,0.12)', marginTop: 4, overflow: 'hidden' }}>
        <View style={{ width: `${w}%`, height: '100%', borderRadius: 9, backgroundColor: '#a5b4fc' }} />
      </View>
    </View>
  );
}

/** "Needs internet / nothing picked yet" style empty block. */
export function Pick({ icon, title, text }: { icon: IconName; title: string; text: string }) {
  return (
    <View style={[s.card, { alignItems: 'center', paddingVertical: 26 }]}>
      <View style={{ width: 52, height: 52, borderRadius: 16, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center' }}>
        <Icon name={icon} size={24} color={C.brand} />
      </View>
      <Text style={{ fontFamily: F.head, fontSize: 16.5, color: C.ink, marginTop: 12 }}>{title}</Text>
      <Text style={{ color: C.muted, textAlign: 'center', marginTop: 5, lineHeight: 20 }}>{text}</Text>
    </View>
  );
}

/** Classes whose register was never taken (left out of a report). */
export function UnmarkedNote({ classes, what }: { classes?: any[]; what: string }) {
  if (!classes || !classes.length) return null;
  const names = classes.map((c: any) => (typeof c === 'string' ? c : c.name || c.class)).filter(Boolean);
  return (
    <View style={{ flexDirection: 'row', backgroundColor: tbg('#fffbeb'), borderRadius: 14, padding: 12, marginBottom: 12 }}>
      <Icon name="warning" size={18} color={tfg('#b45309')} style={{ marginRight: 8 }} />
      <Text style={{ flex: 1, color: tfg('#92400e'), lineHeight: 19 }}>
        {names.length} class{names.length === 1 ? ' has' : 'es have'} no attendance marked yet, so {names.length === 1 ? 'it is' : 'they are'} left out of {what}: {names.slice(0, 6).join(', ')}{names.length > 6 ? '…' : ''}.
      </Text>
    </View>
  );
}
