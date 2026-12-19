import React, { useState } from 'react';
import { ActivityIndicator, Pressable, View } from 'react-native';
import { api, Form } from '../api';
import { confirm } from '../confirm';
import { C, F, Icon, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';

const mins = (hm?: string | null) => { const [h, m] = String(hm || '').split(':').map(Number); return isNaN(h) ? null : h * 60 + (m || 0); };

/** Clock-in, first thing on the Home screen on a school day. Big before you
 *  clock in, a slim "clock out" bar after, a one-line summary once done. */
export default function ClockCard({ data, reload }: { data: any; reload: () => any }) {
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  if (!data?.can_clock) return null;
  const a = data.clock_action;
  const t = data.today;
  // Weekends, holidays and breaks: stay out of the way unless a clock-out is open.
  if (!data.school_day && a !== 'out') return null;
  const tap = async () => {
    if (a === 'out' && !(await confirm('Clock out now?', `It's ${data.now}. You can't clock back in today after this.`, 'Clock out'))) return;
    setBusy(true); setMsg(null);
    try { const r = await api.webPost('me/clock', new Form({})); setMsg({ ok: true, text: r.message || 'Done.' }); await reload(); }
    catch (e: any) { setMsg({ ok: false, text: e.message || 'Could not reach the school. Try again.' }); }
    finally { setBusy(false); }
  };
  const note = msg ? <Text style={{ color: tfg(msg.ok ? (a === 'in' ? '#fff' : C.good) : (a === 'in' ? '#fecaca' : C.bad)), fontSize: 13, marginTop: 8, fontWeight: '600' }}>{msg.text}</Text> : null;

  if (a === 'in') {
    const late = mins(data.now)! - (mins(data.late_time) ?? 99999);
    return (
      <View style={{ backgroundColor: C.brand, borderRadius: 20, padding: 18, marginBottom: 16 }}>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <View style={{ width: 44, height: 44, borderRadius: 14, backgroundColor: 'rgba(255,255,255,0.18)', alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="finger-print" size={24} color={tfg('#fff')} />
          </View>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={{ color: '#fff', fontFamily: F.head, fontSize: 18 }}>You haven't clocked in</Text>
            <Text style={{ color: 'rgba(255,255,255,0.85)', fontSize: 13, marginTop: 2 }}>
              {data.late_time ? (late > 0 ? `It's ${data.now} · ${late} min past resumption (${data.late_time})` : `It's ${data.now} · resumption is ${data.late_time}`) : `It's ${data.now}`}
            </Text>
          </View>
        </View>
        <Pressable onPress={tap} disabled={busy} accessibilityRole="button" accessibilityLabel="Clock in"
          style={({ pressed }) => ({ marginTop: 14, backgroundColor: tbg('#fff'), borderRadius: 14, minHeight: 52, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', opacity: pressed || busy ? 0.85 : 1 })}>
          {busy ? <ActivityIndicator color={C.brand} /> : <><Icon name="time" size={20} color={C.brand} /><Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 16, marginLeft: 8 }}>Clock in now</Text></>}
        </Pressable>
        {note}
      </View>
    );
  }

  const status = t?.status === 'Late' ? `Late${t.minutes_late ? ` · ${t.minutes_late} min` : ''}` : t?.status || 'Present';
  return (
    <View style={{ backgroundColor: tbg('#fff'), borderRadius: 16, padding: 12, marginBottom: 14, borderWidth: 1, borderColor: tbd(a === 'out' ? '#bbf7d0' : '#e2e8f0') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: tbg(a === 'out' ? '#22c55e' : C.faint), marginHorizontal: 6 }} />
        <View style={{ flex: 1, marginLeft: 6 }}>
          <Text style={{ color: C.ink, fontWeight: '700' }}>{a === 'out' ? `Clocked in at ${t?.clock_in}` : `Done for today`}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>{a === 'out' ? status : `In ${t?.clock_in} · Out ${t?.clock_out} · ${status}`}</Text>
        </View>
        {a === 'out' ? (
          <Pressable onPress={tap} disabled={busy} accessibilityRole="button" accessibilityLabel="Clock out"
            style={{ backgroundColor: C.soft, borderRadius: 12, paddingHorizontal: 14, minHeight: 40, alignItems: 'center', justifyContent: 'center', flexDirection: 'row' }}>
            {busy ? <ActivityIndicator color={C.brand} /> : <><Icon name="log-out-outline" size={17} color={C.brand} /><Text style={{ color: C.brand, fontWeight: '700', marginLeft: 6 }}>Clock out</Text></>}
          </Pressable>
        ) : <Icon name="checkmark-circle" size={22} color={C.good} />}
      </View>
      {note}
    </View>
  );
}
