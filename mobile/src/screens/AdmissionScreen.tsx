// My admission target: the aggregate for each choice (institution + course),
// the PUTME and JAMB scores needed, and Safe / Borderline / Risky. The school's
// admin sets each institution's formula; this screen redoes the sums as the
// student tries other JAMB and PUTME scores.
import React, { useMemo, useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, Field, H1, H2, Loading, P, Row, Screen, Text } from '../ui';

type Target = any;
const LABEL: Record<string, [string, string, string]> = {
  safe: ['Safe', '#dcfce7', '#166534'], borderline: ['Borderline', '#fef3c7', '#92400e'], risky: ['Risky', '#fee2e2', '#991b1b'],
};
const r2 = (x: number) => Math.round(x * 100) / 100;

// The formula is "JAMB × a + PUTME × b + O'level part" on the institution's
// own scale (UNN's is out of 400). An older server sends only weights out of 100.
function mults(f: any) {
  if (f.jamb_mult != null) return { jm: f.jamb_mult as number, pm: (f.putme_mult || 0) as number };
  return { jm: f.jamb_weight / 400, pm: f.putme_weight ? f.putme_weight / f.putme_max : 0 };
}

function sums(t: Target, j: number, pct: number, defMargin: number) {
  const f = t.formula, op = t.olevel.part as number;
  const { jm, pm } = mults(f);
  const margin: number = t.margin ?? defMargin;
  const pScore = Math.round((pct / 100) * f.putme_max);
  const jp = j * jm;
  const pp = pm ? pScore * pm : 0;
  const agg = jp + pp + op;
  const cut: number | null = t.cutoff ? t.cutoff.aggregate : null;
  const needP = (goal: number) => {
    if (!pm) return undefined;
    const rest = goal - (jp + op);
    if (rest <= 0) return 0;
    const n = Math.ceil(rest / pm - 1e-9);
    return n <= f.putme_max ? n : null;
  };
  const needJ = (goal: number) => {
    const rest = goal - (pp + op);
    const n = Math.max(Math.ceil(rest / jm - 1e-9), f.min_jamb || 0, 0);
    return n <= 400 ? n : null;
  };
  let label = '';
  if (cut != null) label = !t.eligible ? 'risky' : agg >= cut + margin ? 'safe' : agg >= cut - margin ? 'borderline' : 'risky';
  return {
    agg: r2(agg), jp: r2(jp), pp: r2(pp), op: r2(op), cut, label, pScore, hasP: !!pm,
    np: cut != null ? needP(cut) : undefined, sp: cut != null ? needP(cut + margin) : undefined,
    nj: cut != null ? needJ(cut) : null, sj: cut != null ? needJ(cut + margin) : null,
  };
}

function Stepper({ label, value, sub, onChange, step, min, max, unit = '' }:
  { label: string; value: number; sub?: string; onChange: (v: number) => void; step: number; min: number; max: number; unit?: string }) {
  const btn = (d: number, t: string) => (
    <Pressable accessibilityRole="button" accessibilityLabel={`${d > 0 ? 'More' : 'Less'} ${label}`} onPress={() => onChange(Math.max(min, Math.min(max, value + d)))}
      style={{ width: 44, height: 44, borderRadius: 12, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: C.brandDark, fontWeight: '800', fontSize: 18 }}>{t}</Text>
    </Pressable>
  );
  return (
    <View style={{ marginBottom: 12 }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }}>
        <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{label}</Text>
        {btn(-step, '−')}
        <Text style={{ minWidth: 54, textAlign: 'center', color: C.ink, fontWeight: '800', fontSize: 18 }}>{value}{unit}</Text>
        {btn(step, '+')}
      </View>
      {sub ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>{sub}</Text> : null}
    </View>
  );
}

function ChoiceCard({ t, head, j, pct, margin }: { t: Target; head: string; j: number | null; pct: number; margin: number }) {
  const [open, setOpen] = useState(false);
  const f = t.formula;
  const s = j != null ? sums(t, j, pct, margin) : null;
  const scale: number = t.scale || 100;
  const L = s && s.label ? LABEL[s.label] : null;
  const lines: string[] = [];
  if (s && s.cut != null && j != null) {
    if (s.np !== undefined) {
      if (s.np === 0) lines.push('Your JAMB score already reaches the cut-off: just pass the PUTME well.');
      else if (s.np === null) lines.push(`With JAMB ${j}, even full marks in PUTME won't reach the cut-off.`);
      else lines.push(`You need about ${s.np}/${f.putme_max} in PUTME to reach the cut-off${s.sp != null && s.sp > s.np ? `, ${s.sp} to be safe` : ''}.`);
    }
    if (s.nj === null) lines.push(`Even 400 in JAMB won't reach it${s.hasP ? ` with ${pct}% in PUTME` : ''}.`);
    else lines.push(`Aim for JAMB ${s.nj}+${s.hasP ? ` (with ${pct}% in PUTME)` : ''}${s.sj != null && s.sj > s.nj ? `, ${s.sj}+ to be safe` : ''}.`);
  }
  return (
    <Card>
      <View style={{ flexDirection: 'row', alignItems: 'flex-start', gap: 8 }}>
        <View style={{ flex: 1 }}>
          <Text style={{ color: C.ink, fontWeight: '800', fontSize: 16 }}>{t.course}</Text>
          <Text style={{ color: C.muted, fontSize: 13 }}>{head} · {t.university}</Text>
        </View>
        {L ? <View style={{ backgroundColor: L[1], borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 }}>
          <Text style={{ color: L[2], fontWeight: '800', fontSize: 13 }}>{L[0]}</Text></View> : null}
      </View>
      {t.cutoff ? (
        <>
          <View style={{ flexDirection: 'row', gap: 24, marginTop: 10 }}>
            <View><Text style={{ fontSize: 26, fontWeight: '800', color: C.ink }}>{s ? s.agg : '—'}</Text><Text style={{ color: C.muted, fontSize: 12 }}>Your aggregate</Text></View>
            <View><Text style={{ fontSize: 26, fontWeight: '800', color: C.ink }}>{t.cutoff.aggregate}</Text><Text style={{ color: C.muted, fontSize: 12 }}>Cut-off{t.cutoff.estimated ? ' (estimated)' : ''}</Text></View>
            {scale !== 100 ? <View><Text style={{ fontSize: 26, fontWeight: '800', color: C.ink }}>{r2(scale)}</Text><Text style={{ color: C.muted, fontSize: 12 }}>Highest possible</Text></View> : null}
          </View>
          <View style={{ height: 12, borderRadius: 999, backgroundColor: '#eef2ff', marginTop: 10 }}>
            <View style={{ position: 'absolute', left: 0, top: 0, bottom: 0, borderRadius: 999, backgroundColor: '#6366f1', width: `${Math.min(100, s ? (s.agg / scale) * 100 : 0)}%` }} />
            <View style={{ position: 'absolute', top: -4, width: 3, height: 20, borderRadius: 2, backgroundColor: C.ink, left: `${Math.min(99, (t.cutoff.aggregate / scale) * 100)}%` }} />
          </View>
          {lines.map((x) => <Text key={x} style={{ color: C.ink, marginTop: 8, lineHeight: 21 }}>{x}</Text>)}
        </>
      ) : <P muted>No cut-off for this course yet. Your aggregate: {s ? s.agg : '—'}</P>}
      {t.reasons?.length ? (
        <View style={{ backgroundColor: '#fef2f2', borderRadius: 10, padding: 10, marginTop: 10 }}>
          {t.reasons.map((r: string) => <Text key={r} style={{ color: '#991b1b', lineHeight: 20 }}>⚠ {r}</Text>)}
        </View>
      ) : null}
      <Pressable onPress={() => setOpen(!open)} accessibilityRole="button" style={{ minHeight: 40, justifyContent: 'center', marginTop: 6 }}>
        <Text style={{ color: C.brand, fontWeight: '700' }}>{open ? 'Hide how this is worked out' : 'How this is worked out'}</Text>
      </Pressable>
      {open ? (
        <View>
          {f.text ? <Text style={{ color: C.ink, fontWeight: '700' }}>{f.text}{scale !== 100 ? ` (out of ${r2(scale)})` : ''}</Text> : null}
          <Text style={{ color: C.slate }}>{f.summary}{f.min_jamb ? ` · JAMB ${f.min_jamb} and above` : ''}{f.session ? ` · ${f.session}` : ''}</Text>
          <Text style={{ color: C.slate, marginTop: 4 }}>JAMB {j ?? ''} {f.jamb_text || ''}: {s ? s.jp : '—'}</Text>
          {s?.hasP || f.putme_mult ? <Text style={{ color: C.slate }}>PUTME {s ? s.pScore : ''}/{f.putme_max} {f.putme_text || ''}: {s ? s.pp : '—'}</Text> : null}
          {f.olevel_mult || f.olevel_weight ? <Text style={{ color: C.slate }}>O'level: {t.olevel.points} points{f.olevel_text ? ` ${f.olevel_text}` : ''} = {t.olevel.part} ({t.olevel.subjects.map((x: any) => `${x.subject.replace(' Language', '')} ${x.grade} = ${x.points}`).join(', ') || 'no grades yet'}{f.sitting_bonus ? `, +${f.sitting_bonus} for one sitting` : ''})</Text> : null}
          {(f.olevel_mult || f.olevel_weight) && t.olevel.rule_text ? <Text style={{ color: C.slate }}>Counts {f.olevel_count} subjects: {t.olevel.rule_text}.</Text> : null}
          {(t.tips || []).map((x: string) => <Text key={x} style={{ color: C.slate, marginTop: 4 }}>💡 {x}</Text>)}
          {f.note ? <Text style={{ color: C.slate, marginTop: 4 }}>{f.note}</Text> : null}
          {!f.set ? <Text style={{ color: C.warn, marginTop: 4 }}>Your school hasn't set how this institution calculates its aggregate, so the common method (JAMB ÷ 8 + PUTME ÷ 2) is used.</Text>
            : !f.confirmed ? <Text style={{ color: C.warn, marginTop: 4 }}>This formula is not yet confirmed by your school. Check the institution's admission notice.</Text> : null}
          {t.cutoff?.estimated ? <Text style={{ color: C.warn, marginTop: 4 }}>The cut-off is estimated from the JAMB cut-off ({t.cutoff.jamb}). Your school can enter the real one.</Text> : null}
        </View>
      ) : null}
    </Card>
  );
}

export function AdmissionTargetScreen() {
  const [tryU, setTryU] = useState<any>(null);
  const [tryC, setTryC] = useState<any>(null);
  const q = tryU && tryC ? `&university_id=${tryU.id}&course_id=${tryC.id}` : '';
  const { data, error, loading, reload } = useLoad(() => api.get<any>(`/study/admission?options=1${q}`), [q]);
  const [j, setJ] = useState<number | null>(null);
  const [pct, setPct] = useState<number | null>(null);
  const [pick, setPick] = useState<'' | 'u' | 'c'>('');
  const [find, setFind] = useState('');
  const list = useMemo(() => {
    const all: any[] = pick === 'u' ? data?.universities || [] : pick === 'c' ? data?.courses || [] : [];
    const w = find.trim().toLowerCase();
    return all.filter((x) => !w || x.name.toLowerCase().includes(w) || (x.abbreviation || '').toLowerCase() === w).slice(0, 60);
  }, [pick, find, data]);
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (!data) return <Loading page />;
  const jam = j ?? data.jamb_used ?? null;
  const p = pct ?? data.putme_pct ?? 60;

  if (pick) {
    return (
      <Screen>
        <H1>{pick === 'u' ? 'Choose an institution' : 'Choose a course'}</H1>
        <Field label="Search" icon="search" value={find} onChangeText={setFind} autoFocus />
        <Card style={{ paddingVertical: 4 }}>
          {list.map((x) => (
            <Row key={x.id} title={x.name} sub={pick === 'u' && !x.formula ? 'Common method (not set by your school)' : undefined}
              onPress={() => { if (pick === 'u') { setTryU(x); setPick('c'); } else { setTryC(x); setPick(''); } setFind(''); }} />
          ))}
          {!list.length ? <P muted>Nothing matches.</P> : null}
        </Card>
        <Button title="Cancel" kind="soft" onPress={() => { setPick(''); setFind(''); }} />
      </Screen>
    );
  }

  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <H1>My admission target</H1>
      <Card>
        <Stepper label="Your JAMB score" value={jam ?? 200} step={5} min={0} max={400} onChange={setJ}
          sub={data.jamb ? `${data.jamb.label}: ${data.jamb.score}. Change it to see "what if".` : 'No JAMB score yet: sit a Mock JAMB or practise more. Change it to try a score.'} />
        <Stepper label="PUTME you expect" value={p} unit="%" step={5} min={0} max={100} onChange={setPct}
          sub="Used where the institution sets a PUTME test." />
        <Text style={{ color: C.muted, fontSize: 12 }}>O'level grades: {({ actual: 'your WAEC results', mock: 'your latest Mock WAEC' } as any)[data.olevel_source] || 'none yet'}.</Text>
      </Card>
      {(data.choices || []).map((t: Target, i: number) => (
        <ChoiceCard key={`${t.university_id}-${t.course_id}`} t={t} head={i ? '2nd choice' : '1st choice'} j={j ?? (data.jamb ? jam : null)} pct={p} margin={data.margin} />
      ))}
      {!data.choices?.length ? <Card><P muted>Your school hasn't recorded your 1st and 2nd choice yet. Try any institution and course below, or ask your teacher to add your choices.</P></Card> : null}
      {data.tried ? <ChoiceCard t={data.tried} head="Trying" j={j ?? (data.jamb ? jam : null)} pct={p} margin={data.margin} /> : null}
      <H2>Try another</H2>
      <Button title={tryU && tryC ? `${tryC.name}, ${tryU.abbreviation || tryU.name}` : 'Choose an institution and course'} kind="soft" icon="school-outline"
        onPress={() => setPick('u')} />
      <P muted>Safe: {data.margin}% of the highest possible aggregate (3 points out of 100) or more above the cut-off. Borderline: within that. Risky: further below, or something would stop you being considered. Cut-offs change every year, so aim above them.</P>
    </Screen>
  );
}
