import React, { useEffect, useState } from 'react';
import { View } from 'react-native';
import { afterTouch } from '../touch';
import { api, Form } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { Button, C, Card, Choices, Empty, ErrorBox, Field, Group, Loading, naira, Pill, Row, Screen, Section, Stats, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';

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
  const recent = useLoad(() => api.web('fees/payments'));
  const r = recent.data;
  return (
    <Screen refreshing={recent.loading && !!r} onRefresh={recent.reload}>
      <Field label="Find a student" icon="search" value={q} onChangeText={setQ} placeholder="Name or Student ID" autoCorrect={false} />
      {err ? <ErrorBox message={err} /> : null}
      {found ? (
        <Group>
          {found.length ? found.map((s) => (
            <Row key={s.id} title={s.name} sub={[s.sid, s.cls].filter(Boolean).join(' · ')} icon="person" tint="amber"
              onPress={() => navigation.navigate('FeeStudent', { id: s.id, name: s.name })} />
          )) : <Empty icon="search-outline" text="No student matched." />}
        </Group>
      ) : null}
      <Section title={`Payments · ${r?.terms?.find((t: any) => t.id === r.term_id)?.full_name || 'this term'}`} />
      {recent.error ? <ErrorBox message={recent.error} onRetry={recent.reload} /> : null}
      {recent.loading && !r ? <Loading /> : null}
      {r ? (
        <>
          <Card><Stats items={[[naira(r.total), 'received'], [r.payments.length, 'payments']]} /></Card>
          <Group>
            {r.payments.length ? r.payments.slice(0, 40).map((p: any) => (
              <Row key={p.id} title={p.student} sub={`${p.date} · ${p.method} · ${p.receipt_no}`}
                right={<Text style={{ fontWeight: '700', color: C.ink }}>{naira(p.amount)}</Text>} />
            )) : <Empty icon="wallet-outline" text="No payments recorded this term yet." />}
          </Group>
        </>
      ) : null}
    </Screen>
  );
}

export function FeeStudentScreen({ route }: any) {
  const { features } = useAuth();
  const id = route.params.id;
  const st = useLoad(() => api.web(`fees/statement/${id}`), [id]);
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
  return (
    <Screen refreshing={st.loading} onRefresh={st.reload}>
      <Card>
        <Text style={{ fontSize: 18, fontWeight: '700', color: C.ink }}>{d.student.full_name}</Text>
        <Text style={{ color: C.muted, marginBottom: 14 }}>{d.student.student_id} · {d.terms?.find((t: any) => t.id === d.term_id)?.full_name}</Text>
        {b ? <Stats items={[[naira(b.payable), 'to pay'], [naira(b.paid), 'paid'], [naira(b.balance), 'balance']]} />
          : <Text style={{ color: C.muted }}>No fees set for this student’s class this term.</Text>}
        {b && b.balance <= 0 && b.payable > 0 ? <View style={{ alignItems: 'center', marginTop: 12 }}><Pill text="Fully paid" tint="green" /></View> : null}
      </Card>
      {b?.lines?.length ? (
        <>
          <Section title="Fee items" />
          <Card style={{ paddingVertical: 4 }}>
            {b.lines.map((l: any, i: number) => (
              <View key={l.id} style={{ flexDirection: 'row', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <Text style={{ flex: 1, color: C.ink }}>{l.name}</Text>
                <Text style={{ color: tfg(l.left > 0 ? C.warn : C.good), fontWeight: '600' }}>{l.left > 0 ? naira(l.left) + ' left' : 'paid'}</Text>
              </View>
            ))}
            {b.discount ? <Text style={{ color: C.muted, fontSize: 13, paddingVertical: 8 }}>Discount: {naira(b.discount)}</Text> : null}
          </Card>
        </>
      ) : null}
      {features.record_payment ? (
        <>
          <Section title="Record a payment" />
          <Card>
            <Field label="Amount (₦)" icon="cash-outline" value={amount} onChangeText={(t) => setAmount(t.replace(/[^0-9.]/g, ''))}
              keyboardType="decimal-pad" placeholder={b?.balance > 0 ? String(b.balance) : '0'} />
            <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Paid by</Text>
            <Choices items={methods.map((m) => ({ value: m, label: m }))} value={method} onChange={setMethod} />
            <Field label="Reference (optional)" icon="receipt-outline" value={reference} onChangeText={setReference}
              placeholder="Bank or POS reference" autoCapitalize="characters" />
            <Field label="Note (optional)" icon="document-text-outline" value={notes} onChangeText={setNotes} />
            {err ? <ErrorBox message={err} /> : null}
            {done ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontWeight: '600' }}>{done}</Text> : null}
            <Button title={amt > 0 ? `Record ${naira(amt)}` : 'Record payment'} icon="checkmark" busy={busy}
              disabled={!(amt > 0)} onPress={record} />
          </Card>
        </>
      ) : null}
      <Section title="Payments this term" />
      <Group>
        {d.payments?.length ? d.payments.map((p: any) => (
          <Row key={p.id} title={naira(p.amount)} sub={`${p.date} · ${p.method} · ${p.receipt_no}`} icon="receipt" tint="green" />
        )) : <Empty icon="wallet-outline" text="No payments yet this term." />}
      </Group>
    </Screen>
  );
}
