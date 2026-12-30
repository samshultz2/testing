import React, { useState } from 'react';
// Same chart as the student app's practice paper History.
import { Pressable, View } from 'react-native';
import { C, Text } from '../ui';
import { tbg, tfg } from '../theme';

// Each subject's score (out of 100) across practice papers of one kind, drawn
// with plain views (lines are thin rotated bars), so no chart library is needed.
const COLS = ['#4f46e5', '#0d9488', '#d97706', '#db2777', '#2563eb', '#16a34a'];
const NAMES: Record<string, string> = { full: 'Full UTME', half: '1 hour', quick: '35 min' };
const H = 150;

export default function TrendChart({ rows }: { rows: any[] }) {
  const kinds = ['full', 'half', 'quick'].filter((k) => rows.some((r) => r.kind === k));
  const most = [...kinds].sort((a, b) => rows.filter((r) => r.kind === b).length - rows.filter((r) => r.kind === a).length)[0];
  const [kind, setKind] = useState(most);
  const [w, setW] = useState(0);
  const rs = rows.filter((r) => r.kind === kind);
  const subs: string[] = [];
  rs.forEach((r) => Object.keys(r.subjects || {}).forEach((n) => { if (!subs.includes(n)) subs.push(n); }));
  const x = (i: number) => (rs.length < 2 ? w / 2 : 8 + (i * (w - 16)) / (rs.length - 1));
  const y = (v: number) => H - (v / 100) * H;
  return (
    <View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 8 }}>
        {kinds.map((k) => (
          <Pressable key={k} onPress={() => setKind(k)} accessibilityRole="button" accessibilityState={{ selected: k === kind }}
            style={{ paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999, backgroundColor: k === kind ? C.brand : C.soft }}>
            <Text style={{ color: tfg(k === kind ? '#fff' : C.brandDark), fontWeight: '700', fontSize: 12.5 }}>
              {NAMES[k]} ({rows.filter((r) => r.kind === k).length})</Text>
          </Pressable>
        ))}
      </View>
      <View style={{ flexDirection: 'row' }}>
        <View style={{ width: 26, height: H, justifyContent: 'space-between' }}>
          {[100, 50, 0].map((v) => <Text key={v} style={{ fontSize: 10, color: C.muted }}>{v}</Text>)}
        </View>
        <View style={{ flex: 1, height: H }} onLayout={(e) => setW(e.nativeEvent.layout.width)}>
          {[0, 0.5, 1].map((f) => <View key={f} style={{ position: 'absolute', left: 0, right: 0, top: f * H, height: 1, backgroundColor: tbg('#e2e8f0') }} />)}
          {w > 0 && subs.map((n, si) => {
            const col = COLS[si % COLS.length];
            const pts = rs.map((r, i) => (n in (r.subjects || {}) ? { x: x(i), y: y(r.subjects[n]) } : null));
            const out: React.ReactNode[] = [];
            let prev: { x: number; y: number } | null = null;
            pts.forEach((p, i) => {
              if (!p) return;
              if (prev) {
                const dx = p.x - prev.x, dy = p.y - prev.y, len = Math.sqrt(dx * dx + dy * dy);
                out.push(<View key={`l${i}`} style={{ position: 'absolute', left: (prev.x + p.x) / 2 - len / 2, top: (prev.y + p.y) / 2 - 1,
                  width: len, height: 2, backgroundColor: col, transform: [{ rotate: `${Math.atan2(dy, dx)}rad` }] }} />);
              }
              out.push(<View key={`p${i}`} style={{ position: 'absolute', left: p.x - 3.5, top: p.y - 3.5, width: 7, height: 7, borderRadius: 4, backgroundColor: col }} />);
              prev = p;
            });
            return <React.Fragment key={n}>{out}</React.Fragment>;
          })}
        </View>
      </View>
      <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginLeft: 26, marginTop: 2 }}>
        {rs.length ? <Text style={{ fontSize: 10, color: C.muted }}>{rs[0].label}</Text> : null}
        {rs.length > 1 ? <Text style={{ fontSize: 10, color: C.muted }}>{rs[rs.length - 1].label}</Text> : null}
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 10, marginTop: 6 }}>
        {subs.map((n, si) => {
          const last = [...rs].reverse().find((r) => n in (r.subjects || {}));
          return (
            <View key={n} style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: COLS[si % COLS.length], marginRight: 4 }} />
              <Text style={{ fontSize: 12, color: C.ink }}>{n}{last ? ` ${last.subjects[n]}` : ''}</Text>
            </View>
          );
        })}
      </View>
      <Text style={{ fontSize: 11.5, color: C.muted, marginTop: 6 }}>
        {rs.length < 2 ? `Only one ${NAMES[kind]} paper so far.` : "Each subject out of 100. One paper type at a time, so a 35-minute score isn't compared with a 2-hour one."}
      </Text>
    </View>
  );
}
