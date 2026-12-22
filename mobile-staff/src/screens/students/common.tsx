// Shared pieces for the student screens: passport photos, small chips, the
// labelled info rows and a three-part date picker.
import React, { useState } from 'react';
import { Image, Pressable, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import { useAuthSource } from '../../authImage';
import { Select } from '../../kit';
import { C, F, Icon, IconName, s, Text, TINT, Tint } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

export const initialsOf = (name?: string) =>
  (name || '?').split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase() || '?';

/** A student's passport photo (through the app's sign-in), else initials
 *  tinted by gender. */
export function StudentPhoto({ id, photo, name, gender, size = 44, radius }:
  { id?: number; photo?: string | null; name?: string; gender?: string | null; size?: number; radius?: number }) {
  const [bad, setBad] = useState(false);
  const r = radius ?? size / 2;
  const src = useAuthSource(photo && id ? `/staff/students/${id}/photo` : null);
  if (photo && id && !bad && src) {
    return <Image source={src} onError={() => setBad(true)}
      style={{ width: size, height: size, borderRadius: r, backgroundColor: tbg('#e2e8f0') }} />;
  }
  const bg = gender === 'Female' ? '#fce7f3' : gender === 'Male' ? '#dbeafe' : '#e2e8f0';
  const fg = gender === 'Female' ? '#be185d' : gender === 'Male' ? '#1d4ed8' : C.slate;
  return (
    <View style={{ width: size, height: size, borderRadius: r, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: tfg(fg), fontFamily: F.bold, fontSize: size * 0.34 }}>{initialsOf(name)}</Text>
    </View>
  );
}

/** Small rounded label with an optional icon. */
export function Chip({ text, icon, tint = 'slate', onPress, onClose }:
  { text: string; icon?: IconName; tint?: Tint; onPress?: () => void; onClose?: () => void }) {
  const [bg, fg] = TINT[tint];
  return (
    <Pressable disabled={!onPress && !onClose} onPress={onPress || onClose}
      accessibilityLabel={onClose ? `Remove ${text}` : text}
      style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(bg), borderRadius: 99, paddingHorizontal: 10,
        paddingVertical: 5, marginRight: 6, marginBottom: 6 }}>
      {icon ? <Icon name={icon} size={13} color={tfg(fg)} style={{ marginRight: 4 }} /> : null}
      <Text style={{ color: tfg(fg), fontSize: 12.5, fontWeight: '700' }} numberOfLines={1}>{text}</Text>
      {onClose ? <Icon name="close" size={14} color={tfg(fg)} style={{ marginLeft: 4 }} /> : null}
    </Pressable>
  );
}

/** A label and its value on one line (long values drop below); long-press copies the value. */
export function InfoLine({ label, value, copy = true, children }:
  { label: string; value?: any; copy?: boolean; children?: React.ReactNode }) {
  const [done, setDone] = useState(false);
  const has = value !== null && value !== undefined && value !== '';
  const text = has ? String(value) : 'Not set';
  const stack = !!children || text.length > 26;
  return (
    <Pressable disabled={!copy || !has} onLongPress={async () => { await Clipboard.setStringAsync(text); setDone(true); setTimeout(() => setDone(false), 1200); }}
      style={{ paddingVertical: 11, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9'), flexDirection: stack ? 'column' : 'row', alignItems: stack ? 'stretch' : 'center' }}>
      <Text style={{ fontSize: 14, color: C.muted, flex: stack ? undefined : 1, marginRight: 12 }}>{label}{done ? '  · Copied' : ''}</Text>
      {children || <Text style={{ fontSize: 15, color: tfg(has ? C.ink : C.faint), fontFamily: has ? F.medium : F.regular, marginTop: stack ? 3 : 0, textAlign: stack ? 'left' : 'right', flexShrink: 1 }} selectable>{text}</Text>}
    </Pressable>
  );
}

/** A card with an icon heading and an optional action on the right. */
export function Block({ icon, title, count, action, onAction, children }:
  { icon: IconName; title: string; count?: number; action?: string; onAction?: () => void; children: React.ReactNode }) {
  return (
    <View style={[s.card, { marginBottom: 12, paddingTop: 16 }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 4 }}>
        <View style={{ width: 30, height: 30, borderRadius: 10, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
          <Icon name={icon} size={16} color={C.brand} />
        </View>
        <Text style={{ flex: 1, fontFamily: F.headSemi, fontSize: 16, color: C.ink }}>{title}
          {count ? <Text style={{ color: C.faint, fontSize: 14 }}>  {count}</Text> : null}</Text>
        {action && onAction ? (
          <Pressable onPress={onAction} hitSlop={8} style={{ paddingHorizontal: 12, paddingVertical: 6, borderRadius: 99, backgroundColor: C.soft }}>
            <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 13 }}>{action}</Text>
          </Pressable>
        ) : null}
      </View>
      <View style={{ marginBottom: -1, overflow: 'hidden' }}>{children}</View>
    </View>
  );
}

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

/** Day / month / year pickers for a YYYY-MM-DD date ('' = not set). */
export function DateParts({ label, value, onChange, fromYear = 1990, toYear }:
  { label: string; value: string; onChange: (v: string) => void; fromYear?: number; toYear?: number }) {
  const [y, m, d] = (value || '').split('-');
  const top = toYear || new Date().getFullYear();
  const years = Array.from({ length: top - fromYear + 1 }, (_, i) => String(top - i));
  const set = (ny: string, nm: string, nd: string) => {
    if (!ny || !nm || !nd) { onChange(ny || nm || nd ? `${ny || ''}-${nm || ''}-${nd || ''}` : ''); return; }
    const dim = new Date(Number(ny), Number(nm), 0).getDate();
    onChange(`${ny}-${nm}-${String(Math.min(Number(nd), dim)).padStart(2, '0')}`);
  };
  return (
    <View style={{ marginBottom: 4 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Text style={[s.label, { flex: 1 }]}>{label}</Text>
        {value ? <Pressable onPress={() => onChange('')} hitSlop={8}><Text style={{ color: C.muted, fontSize: 13 }}>Clear</Text></Pressable> : null}
      </View>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Select style={{ flex: 0.8 }} value={d || ''} placeholder="Day"
          options={Array.from({ length: 31 }, (_, i) => ({ value: String(i + 1).padStart(2, '0'), label: String(i + 1) }))}
          onChange={(v) => set(y, m, v)} />
        <Select style={{ flex: 1.4 }} value={m || ''} placeholder="Month"
          options={MONTHS.map((n, i) => ({ value: String(i + 1).padStart(2, '0'), label: n }))}
          onChange={(v) => set(y, v, d)} />
        <Select style={{ flex: 1 }} value={y || ''} placeholder="Year" options={years.map((v) => ({ value: v, label: v }))}
          onChange={(v) => set(v, m, d)} />
      </View>
    </View>
  );
}

/** Tappable choice chips (single or multiple choice). */
export function ChoiceChips({ items, value, onChange, multi }:
  { items: { value: string; label: string }[]; value: string | string[]; onChange: (v: any) => void; multi?: boolean }) {
  const sel = new Set(Array.isArray(value) ? value : value ? [value] : []);
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 8 }}>
      {items.map((o) => {
        const on = sel.has(o.value);
        return (
          <Pressable key={o.value} accessibilityRole={multi ? 'checkbox' : 'radio'} accessibilityState={{ checked: on }}
            onPress={() => {
              if (!multi) { onChange(on ? '' : o.value); return; }
              const n = new Set(sel); if (on) n.delete(o.value); else n.add(o.value);
              onChange(items.map((x) => x.value).filter((x) => n.has(x)).concat([...n].filter((x) => !items.some((i) => i.value === x))));
            }}
            style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 99, marginRight: 6, marginBottom: 6,
              backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
            {on && multi ? <Icon name="checkmark" size={14} color={tfg('#fff')} style={{ marginRight: 4 }} /> : null}
            <Text style={{ color: tfg(on ? '#fff' : C.slate), fontWeight: '700', fontSize: 13.5 }}>{o.label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export const opts = (list: any[] | undefined) => (list || []).map((x: any) =>
  typeof x === 'object' ? { value: String(x.id ?? x.value), label: x.label || x.name } : { value: String(x), label: String(x) });

/** "Updated 4, skipped 1 · WAEC subjects filled for 3." from a bulk reply. */
export function bulkText(r: any, fallback: string) {
  if (r && r.updated !== undefined) {
    return `Updated ${r.updated}${r.skipped ? `, skipped ${r.skipped}` : ''}${r.waec_filled ? ` · WAEC subjects filled for ${r.waec_filled}` : ''}.`;
  }
  return (r && (r.message || r.info)) || fallback;
}
