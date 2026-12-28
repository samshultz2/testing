import React, { useMemo, useState } from 'react';
import { Modal, Pressable, ScrollView, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { Button, C, F, Icon, s, Text } from '../ui';
import { tbg, tfg } from '../theme';

/** A date (or date and time) chosen from a calendar instead of typed.
 *  Value: 'YYYY-MM-DD', or 'YYYY-MM-DDTHH:MM' with ``time``; '' = not set.
 *  Plain JavaScript, so it arrives with an app update (no new APK). */

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const DAYS = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'];
const MINS = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55];
const p2 = (n: number) => String(n).padStart(2, '0');
const ymd = (y: number, m: number, d: number) => `${y}-${p2(m + 1)}-${p2(d)}`;
const todayYmd = () => { const t = new Date(); return ymd(t.getFullYear(), t.getMonth(), t.getDate()); };

function parse(v: string) {
  const m = /^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2}))?/.exec(v || '');
  if (!m) return null;
  return { y: +m[1], m: +m[2] - 1, d: +m[3], h: m[4] ? +m[4] : 8, mi: m[5] ? +m[5] : 0 };
}

/** "Mon 5 Jan 2027" or "Mon 5 Jan 2027, 8:30 AM". */
export function niceDate(v: string, time?: boolean) {
  const x = parse(v);
  if (!x) return '';
  const dt = new Date(x.y, x.m, x.d);
  const day = `${DAYS[dt.getDay()]} ${x.d} ${MONTHS[x.m].slice(0, 3)} ${x.y}`.replace(/^(\w\w)/, (w) => ({ Su: 'Sun', Mo: 'Mon', Tu: 'Tue', We: 'Wed', Th: 'Thu', Fr: 'Fri', Sa: 'Sat' } as any)[w]);
  if (!time) return day;
  const h12 = x.h % 12 || 12;
  return `${day}, ${h12}:${p2(x.mi)} ${x.h < 12 ? 'AM' : 'PM'}`;
}

export default function DateTimeField({ label, value, onChange, time, placeholder = 'Choose', min, style }: {
  label: string; value: string; onChange: (v: string) => void; time?: boolean; placeholder?: string;
  /** Earliest day that can be picked ('YYYY-MM-DD'). */ min?: string; style?: any;
}) {
  const [open, setOpen] = useState(false);
  const shown = niceDate(value, time);
  return (
    <View style={[{ marginBottom: 14 }, style]}>
      <Text style={s.label} numberOfLines={1}>{label}</Text>
      <Pressable onPress={() => setOpen(true)} accessibilityRole="button" accessibilityLabel={`${label}: ${shown || placeholder}`}
        style={[s.inputWrap, { minHeight: 52 }]}>
        <Icon name={time ? 'time-outline' : 'calendar-outline'} size={18} color={tfg(C.faint)} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, color: shown ? C.ink : C.faint, fontSize: 15.5 }} numberOfLines={1}>{shown || placeholder}</Text>
        {value ? (
          <Pressable onPress={() => onChange('')} hitSlop={10} accessibilityLabel={`Clear ${label}`}>
            <Icon name="close-circle" size={19} color={C.faint} />
          </Pressable>
        ) : null}
      </Pressable>
      {open ? <Picker title={label} value={value} time={time} min={min} onClose={() => setOpen(false)}
        onPick={(v) => { onChange(v); setOpen(false); }} /> : null}
    </View>
  );
}

function Picker({ title, value, time, min, onClose, onPick }: {
  title: string; value: string; time?: boolean; min?: string; onClose: () => void; onPick: (v: string) => void;
}) {
  const insets = useSafeAreaInsets();
  const start = parse(value) || parse(min && min > todayYmd() ? min : todayYmd())!;
  const [y, setY] = useState(start.y);
  const [m, setM] = useState(start.m);
  const [day, setDay] = useState<string>(value ? ymd(start.y, start.m, start.d) : '');
  const [h, setH] = useState(value ? start.h : 8);
  const [mi, setMi] = useState(value ? start.mi - (start.mi % 5) : 0);
  const cells = useMemo(() => {
    const first = new Date(y, m, 1).getDay();
    const n = new Date(y, m + 1, 0).getDate();
    return [...Array(first).fill(0), ...Array.from({ length: n }, (_, i) => i + 1)];
  }, [y, m]);
  const today = todayYmd();
  const step = (k: number) => { const t = new Date(y, m + k, 1); setY(t.getFullYear()); setM(t.getMonth()); };
  const pm = h >= 12;
  const h12 = h % 12 || 12;
  const done = () => { if (day) onPick(time ? `${day}T${p2(h)}:${p2(mi)}` : day); };
  const chip = (on: boolean) => ({ paddingVertical: 8, borderRadius: 10, alignItems: 'center' as const, justifyContent: 'center' as const,
    backgroundColor: on ? C.brand : tbg('#f1f5f9'), marginBottom: 6 });
  return (
    <Modal visible transparent animationType="slide" onRequestClose={onClose}>
      <Pressable style={{ flex: 1, backgroundColor: 'rgba(15,23,42,0.45)' }} onPress={onClose} accessibilityLabel="Close" />
      <View style={{ backgroundColor: tbg('#fff'), borderTopLeftRadius: 24, borderTopRightRadius: 24, maxHeight: '88%', paddingBottom: insets.bottom + 12 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center', padding: 18, paddingBottom: 6 }}>
          <Text style={{ flex: 1, fontFamily: F.head, fontSize: 18, color: C.ink }} numberOfLines={1}>{title}</Text>
          <Pressable onPress={onClose} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={24} color={C.muted} /></Pressable>
        </View>
        <ScrollView contentContainerStyle={{ paddingHorizontal: 18, paddingBottom: 8 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
            <Pressable onPress={() => step(-1)} hitSlop={10} accessibilityLabel="Previous month" style={{ padding: 6 }}><Icon name="chevron-back" size={22} color={C.ink} /></Pressable>
            <Text style={{ flex: 1, textAlign: 'center', fontFamily: F.bold, fontSize: 16, color: C.ink }}>{MONTHS[m]} {y}</Text>
            <Pressable onPress={() => step(1)} hitSlop={10} accessibilityLabel="Next month" style={{ padding: 6 }}><Icon name="chevron-forward" size={22} color={C.ink} /></Pressable>
          </View>
          <View style={{ flexDirection: 'row' }}>
            {DAYS.map((d) => <Text key={d} style={{ width: `${100 / 7}%`, textAlign: 'center', color: C.muted, fontSize: 12, fontFamily: F.semi, marginBottom: 4 }}>{d}</Text>)}
          </View>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
            {cells.map((d, i) => {
              if (!d) return <View key={'b' + i} style={{ width: `${100 / 7}%`, height: 42 }} />;
              const v = ymd(y, m, d);
              const off = !!min && v < min;
              const on = v === day;
              return (
                <View key={v} style={{ width: `${100 / 7}%`, height: 42, alignItems: 'center', justifyContent: 'center' }}>
                  <Pressable disabled={off} onPress={() => setDay(v)} accessibilityRole="button" accessibilityState={{ selected: on, disabled: off }}
                    accessibilityLabel={niceDate(v)}
                    style={{ width: 38, height: 38, borderRadius: 19, alignItems: 'center', justifyContent: 'center',
                      backgroundColor: on ? C.brand : 'transparent', borderWidth: v === today && !on ? 1.5 : 0, borderColor: C.brand }}>
                    <Text style={{ color: on ? '#fff' : off ? C.line : C.ink, fontFamily: on ? F.bold : undefined, fontSize: 15 }}>{d}</Text>
                  </Pressable>
                </View>
              );
            })}
          </View>
          {time ? (
            <>
              <Text style={[s.label, { marginTop: 12 }]}>Time</Text>
              <View style={{ flexDirection: 'row', marginBottom: 6 }}>
                {['AM', 'PM'].map((x) => {
                  const on = (x === 'PM') === pm;
                  return (
                    <Pressable key={x} onPress={() => setH((h % 12) + (x === 'PM' ? 12 : 0))} accessibilityRole="button" accessibilityState={{ selected: on }}
                      style={[chip(on), { flex: 1, marginRight: x === 'AM' ? 6 : 0 }]}>
                      <Text style={{ color: on ? '#fff' : C.ink, fontFamily: F.semi }}>{x}</Text>
                    </Pressable>
                  );
                })}
              </View>
              <Text style={{ color: C.muted, fontSize: 12, marginBottom: 4 }}>Hour</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }}>
                {[12, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map((x) => {
                  const on = x === h12;
                  return (
                    <Pressable key={x} onPress={() => setH((x % 12) + (pm ? 12 : 0))} accessibilityRole="button" accessibilityState={{ selected: on }}
                      accessibilityLabel={`${x} o'clock`} style={[chip(on), { width: '15.5%' }]}>
                      <Text style={{ color: on ? '#fff' : C.ink, fontFamily: F.semi }}>{x}</Text>
                    </Pressable>
                  );
                })}
              </View>
              <Text style={{ color: C.muted, fontSize: 12, marginBottom: 4, marginTop: 4 }}>Minute</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }}>
                {MINS.map((x) => {
                  const on = x === mi;
                  return (
                    <Pressable key={x} onPress={() => setMi(x)} accessibilityRole="button" accessibilityState={{ selected: on }}
                      accessibilityLabel={`${x} minutes`} style={[chip(on), { width: '15.5%' }]}>
                      <Text style={{ color: on ? '#fff' : C.ink, fontFamily: F.semi }}>:{p2(x)}</Text>
                    </Pressable>
                  );
                })}
              </View>
            </>
          ) : null}
          <Text style={{ color: C.muted, textAlign: 'center', marginTop: 10 }}>
            {day ? niceDate(time ? `${day}T${p2(h)}:${p2(mi)}` : day, time) : 'Tap a day'}
          </Text>
          <Button title="Done" icon="checkmark" onPress={done} disabled={!day} style={{ marginTop: 10 }} />
        </ScrollView>
      </View>
    </Modal>
  );
}
