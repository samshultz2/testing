// Building blocks shared by the website-area screens: pickers, sheets, menus,
// stat tiles, progress bars, search, banners and section headers.
import React, { useMemo, useState } from 'react';
import { Modal, Pressable, ScrollView, TextInput, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Avatar, C, ErrorBox, F, fitValue, Hero, HeroChips, Icon, IconBox, IconName, Loading, s, Screen, Text, Tint, TINT } from './ui';
import { DARK, tbg, tfg, tbd } from './theme';
import { scanInto, ScanKind } from './native';

export type Opt = { value: string | number; label: string; sub?: string };

/** Bottom sheet that slides over the screen. */
export function Sheet({ open, title, onClose, children }:
  { open: boolean; title: string; onClose: () => void; children: React.ReactNode }) {
  const insets = useSafeAreaInsets();
  return (
    <Modal visible={open} transparent animationType="slide" onRequestClose={onClose}>
      <Pressable style={{ flex: 1, backgroundColor: 'rgba(15,23,42,0.45)' }} onPress={onClose} accessibilityLabel="Close" />
      <View style={{ backgroundColor: tbg('#fff'), borderTopLeftRadius: 24, borderTopRightRadius: 24, maxHeight: '82%',
        paddingBottom: insets.bottom + 12 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', padding: 18, paddingBottom: 10 }}>
          <Text style={{ flex: 1, fontFamily: F.head, fontSize: 18, color: C.ink }}>{title}</Text>
          <Pressable onPress={onClose} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={24} color={C.muted} /></Pressable>
        </View>
        <ScrollView contentContainerStyle={{ paddingHorizontal: 18, paddingBottom: 12 }} keyboardShouldPersistTaps="handled">
          {children}
        </ScrollView>
      </View>
    </Modal>
  );
}

/** A labelled drop-down: shows the choice, opens a searchable list. */
const PICK_PAGE = 60;
export function Select({ label, value, options, onChange, placeholder = 'Choose…', blank, style }:
  { label?: string; value: any; options: Opt[]; onChange: (v: any) => void; placeholder?: string; blank?: string; style?: any }) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState('');
  const [limit, setLimit] = useState(PICK_PAGE);
  const cur = options.find((o) => String(o.value) === String(value ?? ''));
  // Long lists (universities, courses) draw a page at a time, the current
  // choice first: drawing a thousand rows at once made the sheet slow to open.
  const matches = useMemo((): Opt[] => {
    const all = blank !== undefined ? [{ value: '', label: blank }, ...options] : options;
    const t = q.trim().toLowerCase();
    if (t) return all.filter((o) => (o.label + ' ' + (o.sub || '')).toLowerCase().includes(t));
    return cur ? [cur, ...all.filter((o) => o !== cur)] : all;
  }, [options, blank, q, cur]);
  const shown = matches.slice(0, limit);
  return (
    <View style={[{ marginBottom: 12 }, style]}>
      {label ? <Text style={s.label}>{label}</Text> : null}
      <Pressable accessibilityRole="button" accessibilityLabel={(label ? label + ': ' : '') + (cur?.label || placeholder)}
        onPress={() => { setQ(''); setLimit(PICK_PAGE); setOpen(true); }} style={[s.inputWrap, { justifyContent: 'space-between' }]}>
        <Text style={{ flex: 1, fontSize: 15.5, color: tfg(cur ? C.ink : C.faint) }} numberOfLines={1}>{cur?.label || (value === '' && blank) || placeholder}</Text>
        <Icon name="chevron-down" size={18} color={C.muted} />
      </Pressable>
      <Sheet open={open} title={label || placeholder} onClose={() => setOpen(false)}>
        {options.length > 8 ? <Search value={q} onChange={(v) => { setQ(v); setLimit(PICK_PAGE); }} placeholder="Search" /> : null}
        {shown.map((o) => {
          const on = String(o.value) === String(value ?? '');
          return (
            <Pressable key={String(o.value)} onPress={() => { onChange(o.value); setOpen(false); }}
              style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 14, borderBottomWidth: 1,
                borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
              <View style={{ flex: 1 }}>
                <Text style={{ fontSize: 16, color: tfg(on ? C.brand : C.ink), fontWeight: on ? '700' : '500' }}>{o.label}</Text>
                {o.sub ? <Text style={{ fontSize: 13, color: C.muted, marginTop: 2 }}>{o.sub}</Text> : null}
              </View>
              {on ? <Icon name="checkmark" size={20} color={C.brand} /> : null}
            </Pressable>
          );
        })}
        {!shown.length ? <Text style={{ color: C.muted, paddingVertical: 16 }}>Nothing matches.</Text> : null}
        {matches.length > shown.length ? (
          <Pressable onPress={() => setLimit((n) => n + PICK_PAGE * 2)} accessibilityRole="button"
            style={({ pressed }) => [{ paddingVertical: 14, alignItems: 'center' }, pressed && { opacity: 0.6 }]}>
            <Text style={{ color: C.brand, fontWeight: '700' }}>Show more ({matches.length - shown.length} left) · or type to search</Text>
          </Pressable>
        ) : null}
      </Sheet>
    </View>
  );
}

/** Term + class pickers used across the results screens. */
export function TermClass({ d, go, termBlank, children }:
  { d: any; go: (p: Record<string, any>) => void; termBlank?: boolean; children?: React.ReactNode }) {
  return (
    <View style={[s.card, { paddingBottom: 6 }]}>
      <Select label="Term" value={d.term_id ?? ''} blank={termBlank ? 'Select term' : undefined}
        options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name || t.name }))}
        onChange={(v) => go({ term_id: v, assignment_id: '' })} />
      <Select label="Class" value={d.assignment_id ?? ''} placeholder="Choose a class…"
        options={(d.assignments || []).map((a: any) => ({ value: a.id, label: a.display_name || a.name }))}
        onChange={(v) => go({ assignment_id: v })} />
      {children}
    </View>
  );
}

/** Search box. */
export function Search({ value, onChange, placeholder = 'Search', scan }: { value: string; onChange: (v: string) => void; placeholder?: string; scan?: ScanKind }) {
  return (
    <View style={[s.inputWrap, { marginBottom: 12, backgroundColor: tbg('#fff') }]}>
      <Icon name="search" size={18} color={C.faint} style={{ marginRight: 10 }} />
      <TextInput value={value} onChangeText={onChange} placeholder={placeholder} placeholderTextColor={C.faint}
        style={s.input} autoCorrect={false} returnKeyType="search" accessibilityLabel={placeholder} />
      {value ? <Pressable onPress={() => onChange('')} hitSlop={10} accessibilityLabel="Clear"><Icon name="close-circle" size={18} color={C.faint} /></Pressable> : null}
      {scan ? <Pressable onPress={scanInto(onChange, { kind: scan })} hitSlop={10} accessibilityLabel="Scan" style={{ marginLeft: 10 }}>
        <Icon name={scan === 'qr' ? 'qr-code-outline' : 'barcode-outline'} size={20} color={C.brand} /></Pressable> : null}
    </View>
  );
}

/** Segmented control (two to four options). */
export function Seg({ options, value, onChange }: { options: { value: any; label: string; count?: number }[]; value: any; onChange: (v: any) => void }) {
  return (
    <View style={{ flexDirection: 'row', backgroundColor: tbg('#e4e8f0'), borderRadius: 14, padding: 4, marginBottom: 12 }}>
      {options.map((o) => {
        const on = o.value === value;
        return (
          <Pressable key={String(o.value)} onPress={() => onChange(o.value)} accessibilityRole="button" accessibilityState={{ selected: on }}
            style={[{ flex: 1, alignItems: 'center', paddingVertical: 9, borderRadius: 11, backgroundColor: on ? C.card : 'transparent' },
              on && { shadowColor: '#0f172a', shadowOpacity: 0.06, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 1 }]}>
            <Text style={{ fontFamily: on ? F.bold : F.medium, fontSize: 13.5, color: on ? C.ink : C.muted }} numberOfLines={1}>
              {o.label}{o.count !== undefined ? ` ${o.count}` : ''}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

const TONE = { good: '#059669', mid: '#b45309', bad: '#dc2626', '': C.ink } as const;
export const toneColor = (t: string) => (TONE as any)[t] || C.ink;

/** Stat tiles: one soft card holding a two-column grid of numbers, split by hairlines. */
export function Tiles({ items, hero }: { hero?: boolean; items: ({ label: string; value: any; unit?: string; sub?: string; tone?: string; onPress?: () => void } | false | null | undefined)[] }) {
  const all = items.filter(Boolean) as any[];
  if (!all.length) return null;
  if (hero) {
    // The first figure leads on the dark card (a ring when it is a percentage); the rest follow in the grid.
    const [h, ...more] = all;
    // A single plain second figure rides on the dark card as a chip rather than sitting alone below it.
    const fold = more.length === 1 && !more[0].onPress ? more[0] : null;
    const rest = fold ? [] : more;
    const pct = h.unit === '%' && Number.isFinite(Number(h.value)) ? Number(h.value) : null;
    const head = (
      <KeyHero kicker={String(h.label || '')} value={pct != null ? `${fitValue(h.value)}%` : `${fitValue(h.value) ?? '–'}${h.unit && h.unit !== '%' ? h.unit : ''}`}
        sub={h.sub} ring={pct} ringLabel={pct != null ? String(h.label || '').split(' ')[0] : undefined}
        chips={fold ? [[`${fitValue(fold.value) ?? '–'}${fold.unit || ''}`, String(fold.label || '').toLowerCase()]] : undefined} />
    );
    return h.onPress ? <><Pressable onPress={h.onPress} accessibilityRole="button">{head}</Pressable>{rest.length ? <Tiles items={rest} /> : null}</>
      : <>{head}{rest.length ? <Tiles items={rest} /> : null}</>;
  }
  const list = all;
  const rows: any[][] = [];
  // Three figures share one row; otherwise pairs, with an odd last figure filling its row.
  if (list.length === 3) rows.push(list);
  else list.forEach((t, i) => { if (i % 2 === 0) rows.push([t]); else rows[rows.length - 1].push(t); });
  return (
    <View style={{ backgroundColor: C.card, borderRadius: 22, marginBottom: 14, overflow: 'hidden', ...(DARK ? { borderWidth: 1, borderColor: C.line } : TILE_LIFT) }}>
      {rows.map((r, ri) => (
        <View key={ri} style={{ flexDirection: 'row', borderTopWidth: ri ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
          {r.map((t, ci) => {
            const Box: any = t.onPress ? Pressable : View;
            const col = tfg(toneColor(t.tone || ''));
            return (
              <Box key={ci} onPress={t.onPress} accessibilityRole={t.onPress ? 'button' : undefined}
                style={{ flex: 1, paddingHorizontal: 16, paddingVertical: 14, borderLeftWidth: ci ? 1 : 0, borderLeftColor: tbd('#f1f5f9') }}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  {t.tone ? <View style={{ width: 7, height: 7, borderRadius: 4, backgroundColor: col, marginRight: 6 }} /> : null}
                  <Text style={{ flex: 1, fontSize: 12.5, color: C.muted, fontFamily: F.semi }} numberOfLines={list.length === 3 ? 2 : 1}>{t.label}</Text>
                  {t.onPress ? <Icon name="chevron-forward" size={14} color={C.faint} /> : null}
                </View>
                <Text style={{ fontFamily: F.head, fontSize: 24, color: col, marginTop: 4, letterSpacing: -0.3 }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>
                  {fitValue(t.value) ?? '–'}{t.unit ? <Text style={{ fontSize: 14, color: C.muted }}>{t.unit}</Text> : null}</Text>
                {t.sub ? <Text style={{ fontSize: 12, color: C.muted, marginTop: 1 }} numberOfLines={2}>{t.sub}</Text> : null}
              </Box>
            );
          })}
        </View>
      ))}
    </View>
  );
}
const TILE_LIFT = { shadowColor: '#1e1b4b', shadowOpacity: 0.07, shadowRadius: 16, shadowOffset: { width: 0, height: 6 }, elevation: 2 };

/** Progress bar (green when full, amber from half, red below). */
export function Meter({ value, max, color }: { value: number; max: number; color?: string }) {
  const p = max ? Math.min(100, Math.round((value / max) * 100)) : 0;
  const c = color || (p >= 100 ? C.good : p >= 50 ? '#d97706' : C.bad);
  return (
    <View style={{ height: 7, backgroundColor: tbg('#e2e8f0'), borderRadius: 99, overflow: 'hidden', marginTop: 6 }}>
      <View style={{ width: `${p}%`, height: '100%', backgroundColor: tbg(c), borderRadius: 99 }} />
    </View>
  );
}

/** Big percentage in a ring-coloured circle. */
export function Ring({ value, label, size = 92, dark }: { value: number; label?: string; size?: number; dark?: boolean }) {
  const p = Math.max(0, Math.min(100, Math.round(value || 0)));
  const c = dark ? (p >= 100 ? '#4ade80' : '#a5b4fc') : p >= 50 ? (p >= 100 ? C.good : C.brand) : '#d97706';
  return (
    <View style={{ width: size, height: size, borderRadius: size / 2, borderWidth: 8, borderColor: dark ? 'rgba(255,255,255,0.12)' : tbd(c + '33'),
      alignItems: 'center', justifyContent: 'center' }}>
      {p > 0 ? <View style={{ position: 'absolute', top: -8, left: -8, right: -8, bottom: -8, borderRadius: size, borderWidth: 8,
        borderColor: dark ? c : tbd(c), borderLeftColor: p > 75 ? (dark ? c : tbd(c)) : 'transparent', borderBottomColor: p > 50 ? (dark ? c : tbd(c)) : 'transparent',
        borderRightColor: p > 25 ? (dark ? c : tbd(c)) : 'transparent', transform: [{ rotate: '45deg' }] }} /> : null}
      <Text style={{ fontFamily: F.head, fontSize: 20, color: dark ? '#fff' : C.ink }}>{p}%</Text>
      {label ? <Text style={{ fontSize: 11, color: dark ? 'rgba(255,255,255,0.65)' : C.muted }}>{label}</Text> : null}
    </View>
  );
}

/** A person's header on the dark card: picture, name, a line under it, see-through tags and round actions. */
export function ProfileHero({ picture, name, sub, tags, actions, menu, stats }:
  { picture: React.ReactNode; name: string; sub?: string; tags?: (string | false | null | undefined)[];
    stats?: ([React.ReactNode, string] | false | null | undefined)[];
    actions?: ({ icon: IconName; label: string; onPress: () => void; green?: boolean } | false | null | undefined)[]; menu?: MenuItem[] }) {
  const t = (tags || []).filter(Boolean) as string[];
  const a = (actions || []).filter(Boolean) as { icon: IconName; label: string; onPress: () => void; green?: boolean }[];
  const st = (stats || []).filter(Boolean) as [React.ReactNode, string][];
  const round = (green?: boolean) => ({ width: 50, height: 50, borderRadius: 17, alignItems: 'center' as const, justifyContent: 'center' as const,
    backgroundColor: green ? '#22c55e' : 'rgba(255,255,255,0.12)', borderWidth: green ? 0 : 1, borderColor: 'rgba(255,255,255,0.16)' });
  return (
    <Hero>
      <View style={{ alignItems: 'center' }}>
        <View style={{ padding: 3, borderRadius: 60, backgroundColor: 'rgba(255,255,255,0.18)' }}>{picture}</View>
        <Text style={{ fontFamily: F.head, fontSize: 22, color: '#fff', marginTop: 10, textAlign: 'center', letterSpacing: -0.3 }} selectable>{name}</Text>
        {sub ? <Text style={{ color: 'rgba(255,255,255,0.72)', marginTop: 2, fontSize: 14, textAlign: 'center' }}>{sub}</Text> : null}
        {t.length ? (
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'center', marginTop: 10 }}>
            {t.map((x, i) => (
              <View key={i} style={{ backgroundColor: 'rgba(255,255,255,0.12)', borderRadius: 99, paddingHorizontal: 10, paddingVertical: 4, marginHorizontal: 3, marginBottom: 6 }}>
                <Text style={{ color: '#fff', fontSize: 12.5, fontFamily: F.semi }} numberOfLines={1}>{x}</Text>
              </View>
            ))}
          </View>
        ) : null}
        {st.length ? (
          <View style={{ flexDirection: 'row', alignSelf: 'stretch', marginTop: 12, backgroundColor: 'rgba(255,255,255,0.10)', borderRadius: 16, paddingVertical: 10 }}>
            {st.map(([v, l], i) => (
              <View key={i} style={{ flex: 1, alignItems: 'center', borderLeftWidth: i ? 1 : 0, borderLeftColor: 'rgba(255,255,255,0.14)', paddingHorizontal: 4 }}>
                <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 20 }} numberOfLines={1}>{v}</Text>
                <Text style={{ color: 'rgba(255,255,255,0.7)', fontSize: 11.5, textAlign: 'center' }} numberOfLines={2}>{l}</Text>
              </View>
            ))}
          </View>
        ) : null}
        {a.length || menu ? (
          <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 8, marginTop: 12 }}>
            {a.map((x) => (
              <Pressable key={x.label} onPress={x.onPress} accessibilityLabel={x.label} style={({ pressed }) => [{ alignItems: 'center', width: 62 }, pressed && { opacity: 0.7 }]}>
                <View style={round(x.green)}><Icon name={x.icon} size={21} color="#fff" /></View>
                <Text style={{ fontSize: 12, color: 'rgba(255,255,255,0.75)', marginTop: 6, fontFamily: F.medium }}>{x.label}</Text>
              </Pressable>
            ))}
            {menu ? (
              <View style={{ alignItems: 'center', width: 62 }}>
                <ActionMenu title="More" items={menu} iconColor="#fff" buttonStyle={{ ...round(), shadowOpacity: 0, elevation: 0 }} />
                <Text style={{ fontSize: 12, color: 'rgba(255,255,255,0.75)', marginTop: 6, fontFamily: F.medium }}>More</Text>
              </View>
            ) : null}
          </View>
        ) : null}
      </View>
    </Hero>
  );
}

/** An icon for how a payment was made. */
export function payIcon(m: string): IconName {
  const x = (m || '').toLowerCase();
  if (x.includes('cash')) return 'cash-outline';
  if (x.includes('transfer') || x.includes('bank')) return 'swap-horizontal-outline';
  if (x.includes('pos') || x.includes('card')) return 'card-outline';
  if (x.includes('online') || x.includes('paystack') || x.includes('flutter')) return 'globe-outline';
  if (x.includes('cheque')) return 'document-text-outline';
  return 'wallet-outline';
}

/** The style of a soft card holding a list of rows. */
export const LIST_CARD = { backgroundColor: C.card, borderRadius: 22, paddingHorizontal: 16, paddingVertical: 4, marginBottom: 14,
  ...(DARK ? { borderWidth: 1, borderColor: C.line } : { shadowColor: '#1e1b4b', shadowOpacity: 0.07, shadowRadius: 16, shadowOffset: { width: 0, height: 6 }, elevation: 2 }) };
/** A round green square with the icon for how a payment was made. */
export function PayDot({ method, size = 40 }: { method: string; size?: number }) {
  return (
    <View style={{ width: size, height: size, borderRadius: size * 0.35, backgroundColor: tbg('#dcfce7'), alignItems: 'center', justifyContent: 'center' }}>
      <Icon name={payIcon(method)} size={size * 0.48} color={tfg('#15803d')} />
    </View>
  );
}

const DOT_TONES: Record<string, [string, string]> = {
  indigo: ['#e0e7ff', '#4338ca'], green: ['#dcfce7', '#15803d'], amber: ['#fef3c7', '#b45309'], rose: ['#ffe4e6', '#be123c'],
  sky: ['#e0f2fe', '#0369a1'], violet: ['#ede9fe', '#6d28d9'], slate: ['#f1f5f9', '#475569'], pink: ['#fce7f3', '#be185d'] };
/** A soft coloured square with an icon, to lead a row. */
export function IconDot({ icon, tone = 'indigo', size = 40 }: { icon: IconName; tone?: string; size?: number }) {
  const [bg, fg] = DOT_TONES[tone] || DOT_TONES.indigo;
  return (
    <View style={{ width: size, height: size, borderRadius: size * 0.35, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center' }}>
      <Icon name={icon} size={size * 0.48} color={tfg(fg)} />
    </View>
  );
}

/** Two to four small figures side by side in a soft strip, for a card. */
export function StatStrip({ items, style }: { items: ([React.ReactNode, string, string?] | null | false | undefined)[]; style?: any }) {
  const xs = items.filter(Boolean) as [React.ReactNode, string, string?][];
  return (
    <View style={[{ flexDirection: 'row', backgroundColor: C.bg, borderRadius: 14, paddingVertical: 10, marginTop: 12 }, style]}>
      {xs.map(([v, l, color], i) => (
        <View key={i} style={{ flex: 1, alignItems: 'center', borderLeftWidth: i ? 1 : 0, borderLeftColor: C.line }}>
          <Text style={{ fontFamily: F.head, fontSize: 16, color: color ? tfg(color) : C.ink }} numberOfLines={1}>{v}</Text>
          <Text style={{ fontSize: 11.5, color: C.muted, marginTop: 1 }} numberOfLines={1}>{l}</Text>
        </View>
      ))}
    </View>
  );
}

const SCORE_TONES: Record<string, [string, string]> = { good: ['#dcfce7', '#15803d'], mid: ['#e0e7ff', '#4338ca'], warn: ['#fef3c7', '#b45309'], bad: ['#ffe4e6', '#be123c'], none: ['#f1f5f9', '#64748b'] };

/** 1st, 2nd and 3rd in gold, silver and bronze; the rest as a plain number. */
export function RankBadge({ rank }: { rank: number | string | null | undefined }) {
  const n = Number(rank);
  const medal = n === 1 ? ['#fef3c7', '#b45309'] : n === 2 ? ['#e2e8f0', '#475569'] : n === 3 ? ['#ffedd5', '#c2410c'] : null;
  return (
    <View style={{ width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center', marginRight: 8,
      backgroundColor: medal ? tbg(medal[0]) : 'transparent' }}>
      <Text style={{ fontFamily: F.bold, fontSize: 13, color: medal ? tfg(medal[1]) : C.faint }}>{rank ?? '–'}</Text>
    </View>
  );
}

/** A student's result: rank, picture, name, a coloured score box, and whatever goes below (subject scores, grades). */
export function ResultCard({ rank, name, sub, extra, score, outOf, tone = 'mid', badge, menu, lead, onPress, children, checked }:
  { rank?: number | string | null; name: string; sub?: string; extra?: React.ReactNode; score?: React.ReactNode; outOf?: string; tone?: string;
    badge?: React.ReactNode; menu?: React.ReactNode; lead?: React.ReactNode; onPress?: () => void; children?: React.ReactNode; checked?: boolean }) {
  const [bg, fg] = SCORE_TONES[tone] || SCORE_TONES.mid;
  return (
    <Pressable onPress={onPress} disabled={!onPress} accessibilityState={checked != null ? { checked } : undefined}
      style={({ pressed }) => [LIST_CARD, { padding: 14, paddingVertical: 14 }, checked && { borderWidth: 2, borderColor: C.brand }, pressed && { opacity: 0.8 }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {lead}
        {rank !== undefined ? <RankBadge rank={rank} /> : null}
        <Avatar name={name} size={42} />
        <View style={{ flex: 1, marginLeft: 10 }}>
          <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{name}</Text>
          {sub ? <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>{sub}</Text> : null}
          {extra}
        </View>
        {badge}
        {score !== undefined ? (
          <View style={{ minWidth: 58, paddingHorizontal: 8, paddingVertical: 6, borderRadius: 14, backgroundColor: tbg(bg), alignItems: 'center', marginLeft: 8 }}>
            <Text style={{ fontFamily: F.head, fontSize: 20, color: tfg(fg) }}>{score}</Text>
            {outOf ? <Text style={{ fontSize: 10.5, color: tfg(fg), opacity: 0.8 }}>{outOf}</Text> : null}
          </View>
        ) : null}
        {menu ? <View style={{ marginLeft: 6 }}>{menu}</View> : null}
      </View>
      {children ? <View style={{ marginTop: 12 }}>{children}</View> : null}
    </Pressable>
  );
}

/** Subject scores side by side, each tinted by how good it is. */
export function ScoreCells({ items }: { items: { label: string; value: React.ReactNode; tone?: string }[] }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
      {items.map((x, i) => {
        const [bg, fg] = SCORE_TONES[x.tone || 'none'] || SCORE_TONES.none;
        return (
          <View key={i} style={{ flexGrow: 1, flexBasis: '22%', backgroundColor: tbg(bg), borderRadius: 12, paddingVertical: 7, alignItems: 'center' }}>
            <Text style={{ fontSize: 11, color: tfg(fg), opacity: 0.85 }} numberOfLines={1}>{x.label}</Text>
            <Text style={{ fontFamily: F.bold, fontSize: 15, color: tfg(fg) }}>{x.value}</Text>
          </View>
        );
      })}
    </View>
  );
}

const TILE_TONES = [['#e0e7ff', '#4338ca'], ['#fce7f3', '#be185d'], ['#dcfce7', '#15803d'], ['#fef3c7', '#b45309'], ['#e0f2fe', '#0369a1'], ['#ede9fe', '#6d28d9'], ['#ffe4e6', '#be123c']];
/** A coloured square with up to two letters, its colour fixed by the text (e.g. a product's category). */
export function LetterTile({ text, by, size = 44, radius }: { text: string; by?: string; size?: number; radius?: number }) {
  const k = by || text || '';
  let h = 0; for (let i = 0; i < k.length; i++) h = (h * 31 + k.charCodeAt(i)) >>> 0;
  const [bg, fg] = TILE_TONES[h % TILE_TONES.length];
  const words = (text || '?').split(/[\s(]+/).filter((w) => /[A-Za-z0-9]/.test(w[0] || ''));
  const letters = (words.length > 1 ? words.slice(0, 2).map((w) => w[0]).join('') : (words[0] || '?').slice(0, 2)).toUpperCase();
  return (
    <View style={{ width: size, height: size, borderRadius: radius ?? size * 0.32, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: tfg(fg), fontFamily: F.bold, fontSize: size * 0.36 }}>{letters}</Text>
    </View>
  );
}

/** A soft, borderless card for a list of rows. */
export function ListCard({ children, style }: { children: React.ReactNode; style?: any }) {
  return <View style={[{ backgroundColor: C.card, borderRadius: 22, paddingHorizontal: 16, paddingVertical: 4, marginBottom: 14 },
    DARK ? { borderWidth: 1, borderColor: C.line } : TILE_LIFT, style]}>{children}</View>;
}

/** A small heading above a group of rows, e.g. a day. */
export function GroupHead({ title, right }: { title: string; right?: React.ReactNode }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'baseline', marginTop: 6, marginBottom: 8, marginHorizontal: 4 }}>
      <Text style={{ flex: 1, fontFamily: F.headSemi, fontSize: 15, color: C.ink }}>{title}</Text>
      {typeof right === 'string' || typeof right === 'number' ? <Text style={{ color: C.muted, fontFamily: F.semi, fontSize: 13 }}>{right}</Text> : right || null}
    </View>
  );
}

/** A module's headline number on the dark Midnight card, with an optional ring and chips. */
export function KeyHero({ kicker, value, sub, ring, ringLabel, chips, children }:
  { kicker: string; value: any; sub?: string; ring?: number | null; ringLabel?: string; chips?: ([string | number, string] | null | false | undefined)[]; children?: React.ReactNode }) {
  const list = (chips || []).filter(Boolean) as [string | number, string][];
  return (
    <Hero compact>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <View style={{ flex: 1, paddingRight: 10 }}>
          <Text style={{ color: 'rgba(255,255,255,0.7)', fontFamily: F.semi, fontSize: 13 }}>{kicker}</Text>
          <Text style={{ fontFamily: F.head, fontSize: 32, color: '#fff', letterSpacing: -0.5, marginTop: 2 }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{fitValue(value) ?? '–'}</Text>
          {sub ? <Text style={{ color: 'rgba(255,255,255,0.72)', fontSize: 13 }}>{sub}</Text> : null}
        </View>
        {ring != null ? (
          <View style={{ alignItems: 'center' }}>
            <Ring value={ring} dark size={78} />
            {ringLabel ? <Text style={{ color: 'rgba(255,255,255,0.7)', fontSize: 11.5, marginTop: 4 }}>{ringLabel}</Text> : null}
          </View>
        ) : null}
      </View>
      {children}
      {list.length ? <HeroChips items={list} /> : null}
    </Hero>
  );
}

/** Centered empty / "choose first" state inside a card. */
export function Blank({ icon, title, text, children }: { icon: IconName; title: string; text?: string; children?: React.ReactNode }) {
  return (
    <View style={[s.card, { alignItems: 'center', paddingVertical: 28 }]}>
      <IconBox name={icon} tint="indigo" size={52} />
      <Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink, marginTop: 12 }}>{title}</Text>
      {text ? <Text style={{ color: C.muted, textAlign: 'center', marginTop: 6, lineHeight: 20 }}>{text}</Text> : null}
      {children ? <View style={{ marginTop: 14, alignSelf: 'stretch' }}>{children}</View> : null}
    </View>
  );
}

/** Success / error / warning line at the top of a screen. */
export function Banner({ tone = 'success', text, onClose }: { tone?: 'success' | 'error' | 'warn' | 'info'; text: string; onClose?: () => void }) {
  const t = { success: ['#ecfdf5', '#047857', 'checkmark-circle'], error: ['#fff1f2', '#be123c', 'alert-circle'],
    warn: ['#fffbeb', '#b45309', 'warning'], info: ['#eef2ff', '#4338ca', 'information-circle'] }[tone] as [string, string, IconName];
  return (
    <View style={{ flexDirection: 'row', alignItems: 'flex-start', backgroundColor: tbg(t[0]), borderRadius: 14, padding: 12, marginBottom: 12 }}>
      <Icon name={t[2]} size={19} color={tfg(t[1])} style={{ marginRight: 8, marginTop: 1 }} />
      <Text style={{ flex: 1, color: tfg(t[1]), lineHeight: 20 }}>{text}</Text>
      {onClose ? <Pressable onPress={onClose} hitSlop={10} accessibilityLabel="Dismiss"><Icon name="close" size={18} color={tfg(t[1])} /></Pressable> : null}
    </View>
  );
}

/** Notice state for a screen: [msg, notify(tone, text), banner element]. */
export function useNotice() {
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const notify = (tone: 'success' | 'error' | 'warn' | 'info', text: string) => setMsg({ tone, text });
  const el = msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null;
  return { notify, banner: el, clear: () => setMsg(null) };
}

export type MenuItem = { icon: IconName; label: string; onPress: () => void; danger?: boolean } | { heading: string } | false | null | undefined;

/** "⋯" button that opens a sheet of actions (headings group them). */
export function ActionMenu({ items, title = 'Actions', buttonStyle, iconColor, flat }: { items: MenuItem[]; title?: string; buttonStyle?: any; iconColor?: string; flat?: boolean }) {
  const [open, setOpen] = useState(false);
  const list = items.filter(Boolean) as any[];
  if (!list.some((x) => !x.heading)) return null;
  return (
    <>
      <Pressable onPress={() => setOpen(true)} hitSlop={8} accessibilityLabel={title}
        style={[{ width: 40, height: 40, borderRadius: 12, backgroundColor: C.card, alignItems: 'center', justifyContent: 'center',
          shadowColor: '#0f172a', shadowOpacity: 0.06, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 1 },
          flat && { width: 34, height: 34, borderRadius: 17, backgroundColor: C.bg, shadowOpacity: 0, elevation: 0 }, buttonStyle]}>
        <Icon name="ellipsis-horizontal" size={20} color={iconColor || C.slate} />
      </Pressable>
      <Sheet open={open} title={title} onClose={() => setOpen(false)}>
        {list.map((it, i) => it.heading ? (
          <Text key={i} style={[s.section, { marginTop: i ? 16 : 0, marginBottom: 4 }]}>{it.heading}</Text>
        ) : (
          <Pressable key={i} onPress={() => { setOpen(false); setTimeout(it.onPress, 250); }}
            style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 13 }, pressed && { opacity: 0.6 }]}>
            <Icon name={it.icon} size={20} color={tfg(it.danger ? C.bad : C.brand)} style={{ marginRight: 14 }} />
            <Text style={{ fontSize: 16, color: tfg(it.danger ? C.bad : C.ink) }}>{it.label}</Text>
          </Pressable>
        ))}
      </Sheet>
    </>
  );
}

/** Screen title with a sub-line and optional actions on the right. */
export function Head({ title, sub, right }: { title: string; sub?: string; right?: React.ReactNode }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 14 }}>
      <View style={{ flex: 1 }}>
        <Text style={{ fontFamily: F.head, fontSize: 24, color: C.ink, letterSpacing: -0.4 }}>{title}</Text>
        {sub ? <Text style={{ color: C.muted, marginTop: 2, fontSize: 14 }}>{sub}</Text> : null}
      </View>
      {right ? <View style={{ flexDirection: 'row', gap: 8, marginLeft: 8 }}>{right}</View> : null}
    </View>
  );
}

/** Small round score/position badge in a tone. */
export function Badge({ text, tint = 'slate' }: { text: string | number; tint?: Tint }) {
  const [bg, fg] = TINT[tint];
  return (
    <View style={{ minWidth: 34, height: 34, borderRadius: 17, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center', paddingHorizontal: 6 }}>
      <Text style={{ color: tfg(fg), fontWeight: '700', fontSize: 14 }}>{text}</Text>
    </View>
  );
}

/** Sticky save bar at the bottom of a long form. */
export function SaveBar({ text, sub, children, onClose }: { text: string; sub?: string; children: React.ReactNode; onClose?: () => void }) {
  const insets = useSafeAreaInsets();
  if (onClose) {
    // Two rows (count and ✕ on top, buttons sharing the width below) for bars
    // with more buttons than fit beside the text on a phone.
    return (
      <View style={{ backgroundColor: C.card, borderTopLeftRadius: 22, borderTopRightRadius: 22,
        shadowColor: '#1e1b4b', shadowOpacity: 0.1, shadowRadius: 16, shadowOffset: { width: 0, height: -4 }, elevation: 10,
        paddingHorizontal: 16, paddingTop: 12, paddingBottom: insets.bottom + 10 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontFamily: F.bold, color: C.ink, fontSize: 15 }}>{text}</Text>
            {sub ? <Text style={{ fontSize: 12, color: C.muted }}>{sub}</Text> : null}
          </View>
          <Pressable onPress={onClose} hitSlop={10} accessibilityRole="button" accessibilityLabel="Cancel">
            <Icon name="close" size={22} color={C.muted} />
          </Pressable>
        </View>
        <View style={{ flexDirection: 'row', gap: 8 }}>{children}</View>
      </View>
    );
  }
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: C.card, borderTopLeftRadius: 22, borderTopRightRadius: 22,
      shadowColor: '#1e1b4b', shadowOpacity: 0.1, shadowRadius: 16, shadowOffset: { width: 0, height: -4 }, elevation: 10,
      paddingHorizontal: 18, paddingTop: 12, paddingBottom: insets.bottom + 12 }}>
      <View style={{ flex: 1, marginRight: 10 }}>
        <Text style={{ fontFamily: F.bold, color: C.ink, fontSize: 15 }}>{text}</Text>
        {sub ? <Text style={{ fontSize: 12, color: C.muted }}>{sub}</Text> : null}
      </View>
      {children}
    </View>
  );
}

/** Check box with a label. */
export function Check({ label, value, onChange, sub, left }: { label: string; value: boolean; onChange: (v: boolean) => void; sub?: string; left?: React.ReactNode }) {
  return (
    <Pressable onPress={() => onChange(!value)} accessibilityRole="checkbox" accessibilityState={{ checked: value }}
      style={{ flexDirection: 'row', alignItems: left ? 'center' : 'flex-start', paddingVertical: 8 }}>
      <Icon name={value ? 'checkbox' : 'square-outline'} size={22} color={tfg(value ? C.brand : C.faint)} />
      {left ? <View style={{ marginLeft: 10 }}>{left}</View> : null}
      <View style={{ marginLeft: 10, flex: 1 }}>
        <Text style={{ color: C.ink, fontSize: 15 }}>{label}</Text>
        {sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }}>{sub}</Text> : null}
      </View>
    </Pressable>
  );
}

/** A website page screen: loading, error with retry, pull to refresh, and an
 *  optional bar pinned under the scrolling content. */
function keptWhen(at: number) {
  const d = new Date(at), now = new Date();
  const t = d.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  if (d.toDateString() === now.toDateString()) return `today at ${t}`;
  return `on ${d.toLocaleDateString([], { day: 'numeric', month: 'short' })} at ${t}`;
}

export function PageView({ p, children, footer }: { p: { data: any; error: string; loading: boolean; refresh: () => any; keptAt?: number }; children: () => React.ReactNode; footer?: () => React.ReactNode }) {
  if (!p.data) {
    if (p.error) return <Screen><ErrorBox message={p.error} onRetry={p.refresh} /></Screen>;
    return <Loading page />;
  }
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <Screen refreshing={p.loading} onRefresh={p.refresh}>
        {p.error ? <Banner tone="error" text={p.error} /> : null}
        {p.keptAt ? <Banner tone="info" text={`No connection. This is the copy saved ${keptWhen(p.keptAt)}, to read; changes need the internet.`} /> : null}
        {children()}
      </Screen>
      {footer ? footer() : null}
    </View>
  );
}
