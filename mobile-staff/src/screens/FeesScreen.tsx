import React, { useEffect, useState } from 'react';
import { Pressable, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { afterTouch } from '../touch';
import { api, Form } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { useKeptLoad } from '../offline/kept';
import { Avatar, Button, C, Card, Choices, Empty, ErrorBox, F, Field, Hero, HeroChips, Icon, IconName, Loading, naira, Screen, Section, Text } from '../ui';
import { Search } from '../kit';
import { DARK, tbg, tfg, tbd } from '../theme';

export default function FeesScreen({ navigation }: any) {
  const [q, setQ] = useState('');
  const [found, setFound] = useState<any[] | null>(null);
  const [err, setErr] = useState('');
  useEffect(() => {
    const term = q.trim();
    if (term.length < 2) { setFound(null); return; }
    const t = setTimeout(() => afterTouch(async () => {
      try { setFound(await api.web('fees/search', { q: term })); setErr(''); } catch (e: any) { setErr(e.message); }
    }), 350);
    return () => clearTimeout(t);
  }, [q]);
  const recent = useKeptLoad<any>('fees_payments', () => api.web('fees/payments'), []);
  const r = recent.data;
  const termName = r?.terms?.find((t: any) => t.id === r.term_id)?.full_name || 'This term';
  const pays: any[] = r?.payments || [];
  // Group the latest payments by day, newest first (as the school lists them).
  const days: { day: string; items: any[]; sum: number }[] = [];
  pays.slice(0, 40).forEach((p) => {
    const last = days[days.length - 1];
    if (last && last.day === p.date) { last.items.push(p); last.sum += Number(p.amount) || 0; }
    else days.push({ day: p.date, items: [p], sum: Number(p.amount) || 0 });
  });
  return (
    <Screen refreshing={recent.loading && !!r} onRefresh={recent.reload}>
      <Hero compact>
        <Text style={{ color: 'rgba(255,255,255,0.7)', fontFamily: F.semi, fontSize: 13.5 }}>{termName}</Text>
        <Text style={{ fontFamily: F.head, color: '#fff', fontSize: 32, marginTop: 4 }} adjustsFontSizeToFit numberOfLines={1}>
          {r ? naira(r.total) : '—'}</Text>
        <Text style={{ color: 'rgba(255,255,255,0.7)', fontSize: 13.5 }}>received so far</Text>
        <HeroChips items={[[r ? pays.length : '…', pays.length === 1 ? 'payment' : 'payments'],
          [r && pays.length ? naira(Math.round((r.total || 0) / pays.length)) : '—', 'average']]} />
      </Hero>
      <Search value={q} onChange={setQ} placeholder="Find a student by name or ID" />
      {err ? <ErrorBox message={err} /> : null}
      {found ? (
        <View style={[LIFT, { backgroundColor: C.card, borderRadius: 20, marginBottom: 16, overflow: 'hidden' }]}>
          {found.length ? found.map((s, i) => (
            <Pressable key={s.id} accessibilityRole="button" onPress={() => navigation.navigate('FeeStudent', { id: s.id, name: s.name })}
              style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 12,
                borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { backgroundColor: C.soft }]}>
              <Avatar name={s.name} size={40} />
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{s.name}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }} numberOfLines={1}>{[s.cls, s.sid].filter(Boolean).join(' · ')}</Text>
              </View>
              <Icon name="chevron-forward" size={17} color={C.faint} />
            </Pressable>
          )) : <Empty icon="search-outline" text="No student matched." />}
        </View>
      ) : null}
      <Section title="Latest payments" />
      {recent.error ? <ErrorBox message={recent.error} onRetry={recent.reload} /> : null}
      {recent.loading && !r ? <Loading /> : null}
      {r && !pays.length ? <Card><Empty icon="wallet-outline" text="No payments recorded this term yet." /></Card> : null}
      {days.map((g) => (
        <View key={g.day} style={{ marginBottom: 14 }}>
          <View style={{ flexDirection: 'row', alignItems: 'baseline', marginBottom: 7, marginHorizontal: 4 }}>
            <Text style={{ flex: 1, fontFamily: F.semi, color: C.muted, fontSize: 13 }}>{g.day}</Text>
            <Text style={{ fontFamily: F.bold, color: C.slate, fontSize: 13 }}>{naira(g.sum)}</Text>
          </View>
          <View style={[LIFT, { backgroundColor: C.card, borderRadius: 20, overflow: 'hidden' }]}>
            {g.items.map((p, i) => (
              <View key={p.id} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 12,
                borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ width: 38, height: 38, borderRadius: 12, backgroundColor: tbg('#dcfce7'), alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name={methodIcon(p.method)} size={18} color={tfg('#15803d')} />
                </View>
                <View style={{ flex: 1, marginLeft: 12 }}>
                  <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{p.student}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{p.method} · {p.receipt_no}</Text>
                </View>
                <Text style={{ fontFamily: F.bold, color: tfg('#15803d'), fontSize: 15 }}>+{naira(p.amount)}</Text>
              </View>
            ))}
          </View>
        </View>
      ))}
    </Screen>
  );
}

const LIFT = DARK ? { borderWidth: 1, borderColor: C.line } : { shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 14, shadowOffset: { width: 0, height: 4 }, elevation: 1 };

function methodIcon(m: string): IconName {
  const x = (m || '').toLowerCase();
  if (x.includes('cash')) return 'cash-outline';
  if (x.includes('pos') || x.includes('card')) return 'card-outline';
  if (x.includes('bank') || x.includes('transfer')) return 'swap-horizontal';
  return 'wallet-outline';
}

export function FeeStudentScreen({ route }: any) {
  const { features } = useAuth();
  const id = route.params.id;
  const st = useKeptLoad<any>(`fees_st_${id}`, () => api.web(`fees/statement/${id}`), [id]);
  const form = useLoad(() => (features.record_payment ? api.web('fees/record', { student_id: id }) : Promise.resolve(null)), [id]);
  const [amount, setAmount] = useState('');
  const [method, setMethod] = useState('Cash');
  const [reference, setReference] = useState('');
  const [notes, setNotes] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [done, setDone] = useState('');

  if (st.loading && !st.data) return <Loading page />;
  if (st.error) return <Screen><ErrorBox message={st.error} onRetry={st.reload} /></Screen>;
  const d = st.data; const b = d.bill;
  const methods: string[] = form.data?.methods || ['Cash', 'Bank Transfer', 'POS'];

  const record = async () => {
    setBusy(true); setErr(''); setDone('');
    try {
      const r = await api.webPost('fees/record', new Form({ student_id: id, term_id: d.term_id, amount: amount.trim(),
        method, reference: reference.trim(), notes: notes.trim() }));
      setDone(r.message || 'Payment recorded.');
      setAmount(''); setReference(''); setNotes('');
      st.reload();
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  const amt = Number(amount);
  const paidPct = b && b.payable > 0 ? Math.min(100, Math.round((b.paid / b.payable) * 100)) : 0;
  const clear = b && b.balance <= 0 && b.payable > 0;
  const termName = d.terms?.find((t: any) => t.id === d.term_id)?.full_name;
  return (
    <Screen refreshing={st.loading} onRefresh={st.reload}>
      <Hero compact>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Avatar name={d.student.full_name} size={46} light />
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={{ fontFamily: F.headSemi, color: '#fff', fontSize: 18 }} numberOfLines={1}>{d.student.full_name}</Text>
            <Text style={{ color: 'rgba(255,255,255,0.7)', fontSize: 13 }} numberOfLines={1}>{[d.student.student_id, termName].filter(Boolean).join(' · ')}</Text>
          </View>
          {clear ? <View style={{ backgroundColor: 'rgba(74,222,128,0.18)', paddingHorizontal: 10, paddingVertical: 5, borderRadius: 99 }}>
            <Text style={{ color: '#86efac', fontFamily: F.bold, fontSize: 12.5 }}>Fully paid</Text></View> : null}
        </View>
        {b ? (
          <>
            <Text style={{ color: 'rgba(255,255,255,0.7)', fontSize: 13, marginTop: 18 }}>{clear ? 'Balance' : 'Still to pay'}</Text>
            <Text style={{ fontFamily: F.head, color: '#fff', fontSize: 32 }} adjustsFontSizeToFit numberOfLines={1}>{naira(Math.max(0, b.balance))}</Text>
            <View style={{ height: 8, borderRadius: 8, backgroundColor: 'rgba(255,255,255,0.14)', marginTop: 12, overflow: 'hidden' }}>
              <LinearGradient colors={clear ? ['#4ade80', '#22c55e'] : ['#8B7CFF', '#22D3EE']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }}
                style={{ width: `${paidPct}%`, height: '100%', borderRadius: 8 }} />
            </View>
            <View style={{ flexDirection: 'row', marginTop: 8 }}>
              <Text style={{ flex: 1, color: 'rgba(255,255,255,0.75)', fontSize: 13 }}>{naira(b.paid)} paid</Text>
              <Text style={{ color: 'rgba(255,255,255,0.75)', fontSize: 13 }}>of {naira(b.payable)}</Text>
            </View>
          </>
        ) : <Text style={{ color: 'rgba(255,255,255,0.75)', marginTop: 14 }}>No fees set for this student’s class this term.</Text>}
      </Hero>
      {b?.lines?.length ? (
        <>
          <Section title="Fee items" />
          <View style={[LIFT, { backgroundColor: C.card, borderRadius: 20, overflow: 'hidden', marginBottom: 16 }]}>
            {b.lines.map((l: any, i: number) => (
              <View key={l.id} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 13,
                borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ width: 24, height: 24, borderRadius: 12, marginRight: 11, alignItems: 'center', justifyContent: 'center',
                  backgroundColor: tbg(l.left > 0 ? '#fef3c7' : '#dcfce7') }}>
                  <Icon name={l.left > 0 ? 'time-outline' : 'checkmark'} size={13} color={tfg(l.left > 0 ? '#b45309' : '#15803d')} />
                </View>
                <Text style={{ flex: 1, color: C.ink, fontFamily: F.medium, fontSize: 15 }}>{l.name}</Text>
                <Text style={{ color: tfg(l.left > 0 ? '#b45309' : '#15803d'), fontFamily: F.bold, fontSize: 13.5 }}>{l.left > 0 ? naira(l.left) + ' left' : 'Paid'}</Text>
              </View>
            ))}
            {b.discount ? (
              <View style={{ flexDirection: 'row', paddingHorizontal: 14, paddingVertical: 11, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                <Text style={{ flex: 1, color: C.muted, fontSize: 13.5 }}>Discount</Text>
                <Text style={{ color: C.muted, fontFamily: F.semi, fontSize: 13.5 }}>−{naira(b.discount)}</Text>
              </View>
            ) : null}
          </View>
        </>
      ) : null}
      {features.record_payment ? (
        <>
          <Section title="Record a payment" />
          <Card>
            <Field label="Amount (₦)" icon="cash-outline" value={amount} onChangeText={(t) => setAmount(t.replace(/[^0-9.]/g, ''))}
              keyboardType="decimal-pad" placeholder={b?.balance > 0 ? String(b.balance) : '0'} />
            {b?.balance > 0 ? (
              <View style={{ flexDirection: 'row', gap: 8, marginTop: -4, marginBottom: 12 }}>
                {[[b.balance, 'Full balance'], [Math.round(b.balance / 2), 'Half']].map(([v, l]) => (
                  <Pressable key={String(l)} onPress={() => setAmount(String(v))} accessibilityRole="button"
                    style={({ pressed }) => [{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, backgroundColor: C.soft }, pressed && { opacity: 0.6 }]}>
                    <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 13 }}>{l} · {naira(Number(v))}</Text>
                  </Pressable>
                ))}
              </View>
            ) : null}
            <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Paid by</Text>
            <Choices items={methods.map((m) => ({ value: m, label: m }))} value={method} onChange={setMethod} />
            <Field label="Reference (optional)" icon="receipt-outline" value={reference} onChangeText={setReference}
              placeholder="Bank or POS reference" autoCapitalize="characters" />
            <Field label="Note (optional)" icon="document-text-outline" value={notes} onChangeText={setNotes} />
            {err ? <ErrorBox message={err} /> : null}
            {done ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontFamily: F.semi }}>{done}</Text> : null}
            <Button title={amt > 0 ? `Record ${naira(amt)}` : 'Record payment'} icon="checkmark" busy={busy}
              disabled={!(amt > 0)} onPress={record} />
          </Card>
        </>
      ) : null}
      <Section title="Payments this term" />
      {d.payments?.length ? (
        <View style={[LIFT, { backgroundColor: C.card, borderRadius: 20, overflow: 'hidden', marginBottom: 16 }]}>
          {d.payments.map((p: any, i: number) => (
            <View key={p.id} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 12,
              borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
              <View style={{ width: 38, height: 38, borderRadius: 12, backgroundColor: tbg('#dcfce7'), alignItems: 'center', justifyContent: 'center' }}>
                <Icon name={methodIcon(p.method)} size={18} color={tfg('#15803d')} />
              </View>
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={{ fontFamily: F.bold, fontSize: 15, color: C.ink }}>{naira(p.amount)}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{p.date} · {p.method} · {p.receipt_no}</Text>
              </View>
            </View>
          ))}
        </View>
      ) : <Card><Empty icon="wallet-outline" text="No payments yet this term." /></Card>}
    </Screen>
  );
}
