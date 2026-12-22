import React, { useEffect, useRef, useState } from 'react';
import { Linking, Pressable, ScrollView, View } from 'react-native';
import { afterTouch } from '../../touch';
import { confirm } from '../../confirm';
import { api } from '../../api';
import { act, canWrite, download, printPage, useSite, withQuery } from '../../site';
import { ActionMenu, MenuItem, Blank, Check, GroupHead, Head, ListCard, Meter, PageView, payIcon, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero, LIST_CARD } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, IconName, naira, s, Text, TINT } from '../../ui';
import { HBars, LineChart, Panel, StackBar, Table } from '../results/charts';
import { ChoiceChips, DateParts } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { Line, Pill, useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';
import { useLeaveGuard } from '../../leaveGuard';

/* Finance: the fees dashboard, fee items and structure, recording payments
 * (one student, a split across fee items, or a whole class at once), receipts,
 * statements and discounts, defaulters, expenses, collections, reports, the
 * school-wide ledger and accounting statements, billing tools and instalment
 * plans — the website's Finance section, screen for screen. */

const B = '/finance';
const n0 = (v: any) => naira(Math.round(Number(v) || 0));
const num = (v: string) => v.replace(/[^\d.]/g, '');

const NAV: [string, string, string, IconName][] = [
  ['dashboard', 'Overview', 'FinHome', 'grid-outline'], ['payments', 'Payments', 'FinPayments', 'receipt-outline'],
  ['record_payment', 'Record', 'FinRecord', 'add-circle-outline'], ['defaulters', 'Owing', 'FinDefaulters', 'alert-circle-outline'],
  ['structure', 'Fee structure', 'FinStructure', 'layers-outline'], ['items', 'Fee items', 'FinItems', 'pricetags-outline'],
  ['expenses', 'Expenses', 'FinExpenses', 'cart-outline'], ['collections', 'Collections', 'FinCollections', 'calendar-outline'],
  ['reports', 'Reports', 'FinReports', 'bar-chart-outline'], ['overview', 'Ledger', 'FinLedger', 'book-outline'],
  ['accounting', 'Accounts', 'FinAccounting', 'calculator-outline'], ['billing_tools', 'Billing tools', 'FinBilling', 'construct-outline'],
  ['installments', 'Instalments', 'FinInstallments', 'git-commit-outline'], ['search', 'Search', 'FinSearch', 'search-outline'],
];

/** The Finance sections as a strip of chips (the website's Finance tabs). */
function FinNav({ navigation, here, nav }: { navigation: any; here: string; nav?: Record<string, string> }) {
  const list = NAV.filter(([k]) => !nav || nav[k]);
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, marginHorizontal: -16 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 6 }}>
      {list.map(([k, label, screen, icon]) => {
        const on = k === here;
        return (
          <Pressable key={k} accessibilityRole="tab" accessibilityState={{ selected: on }}
            onPress={() => { if (!on) navigation.navigate(screen, { url: nav?.[k] }); }}
            style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 12, paddingVertical: 8, borderRadius: 99,
              backgroundColor: on ? C.ink : C.card, borderWidth: 0, borderColor: 'transparent' }}>
            <Icon name={icon} size={15} color={(on ? C.bg : C.slate)} style={{ marginRight: 5 }} />
            <Text style={{ color: (on ? C.bg : C.slate), fontWeight: '700', fontSize: 13 }}>{label}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

const TermPick = ({ d, go, blank }: { d: any; go: (x: any) => void; blank?: string }) => (
  <Select label="Term" value={d.term_id} blank={blank} options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => go({ term_id: v })} />
);

/** Charges (or credits) added on top of the fee structure, e.g. by billing tools. */
const extra = (b: any) => Math.round(((b.payable || 0) + (b.discount || 0) - (b.billed || 0)) * 100) / 100;

const statement = (navigation: any, url: string, name?: string) => navigation.push('FinStatement', { url, name });
const receiptMenu = (p: { receipt_url?: string; id?: number; receipt_no?: string }): MenuItem[] => [
  !!p.receipt_url && { icon: 'print-outline' as IconName, label: 'Print receipt', onPress: () => printPage(p.receipt_url!, 'Receipt') },
  !!p.id && { icon: 'document-outline' as IconName, label: 'Receipt (PDF)', onPress: () => download(`${B}/payments/${p.id}/receipt.pdf`, `Receipt ${p.receipt_no || ''}`) },
];

/* ───────────────────────── Dashboard ───────────────────────── */

export function FinHomeScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const w = canWrite(d, 'payments_create');
      return (
        <>
          <Head title="Finance" sub={d.selected_term}
            right={<ActionMenu items={[
              w && { icon: 'add-circle-outline', label: 'Record a payment', onPress: () => navigation.navigate('FinRecord', { url: d.urls.record_payment }) },
              { icon: 'alert-circle-outline', label: 'Who owes', onPress: () => navigation.navigate('FinDefaulters', { url: d.urls.defaulters }) },
              { icon: 'layers-outline', label: 'Fee structure', onPress: () => navigation.navigate('FinStructure', { url: d.urls.structure }) },
              { icon: 'search-outline', label: 'Search finance', onPress: () => navigation.navigate('FinSearch', {}) },
            ]} />} />
          <FinNav navigation={navigation} here="dashboard" nav={d.nav} />
          <TermPick d={d} go={p.go} />
          {!d.has_structure ? (
            <Blank icon="layers-outline" title="No fees set for this term" text="Set what each class pays in the fee structure — then balances, defaulters and reports work.">
              {canWrite(d, 'structure_edit') ? <Button title="Set up fees" icon="layers-outline" onPress={() => navigation.navigate('FinStructure', { url: d.urls.structure })} /> : null}
            </Blank>
          ) : null}
          <KeyHero kicker="Collected this term" value={n0(d.collected)} sub={`of ${n0(d.payable_total ?? d.expected)} expected`}
            ring={d.rate ?? 0} ringLabel="Collected"
            chips={[[n0(d.outstanding), 'still owed'], [d.enrolled ?? 0, 'billed'], [d.defaulter_count ?? 0, 'owing']]} />
          <Tiles items={[
            { label: 'Expenses', value: n0(d.expenses) },
            { label: 'Net (in − out)', value: n0(d.net), tone: (d.net || 0) >= 0 ? 'good' : 'bad' },
            d.discounts ? { label: 'Discounts given', value: n0(d.discounts) } : null,
          ]} />
          {w ? <Button title="Record a payment" icon="add" onPress={() => navigation.navigate('FinRecord', { url: d.urls.record_payment })} style={{ marginBottom: 12 }} /> : null}
          {d.class_chart?.length ? (
            <Panel icon="school-outline" title="Collected by class" sub="Tap a class to see who owes">
              {d.class_chart.map((c: any, i: number) => {
                const pc = c.expected ? Math.round((c.collected / c.expected) * 100) : 0;
                return (
                  <Pressable key={c.name} onPress={() => navigation.navigate('FinDefaulters', { url: d.urls.defaulters })} style={{ paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <View style={{ flexDirection: 'row', marginBottom: 4 }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{c.name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{n0(c.collected)} of {n0(c.expected)} · {pc}%</Text>
                    </View>
                    <Meter value={c.collected} max={c.expected || 1} color={tfg(pc >= 70 ? '#22c55e' : pc >= 40 ? '#f59e0b' : '#ef4444')} />
                  </Pressable>
                );
              })}
            </Panel>
          ) : null}
          {d.trend_chart?.length > 1 ? (
            <Panel icon="trending-up-outline" title="Payments week by week">
              <LineChart labels={d.trend_chart.map((x: any) => x.label)} series={[{ values: d.trend_chart.map((x: any) => x.amount), color: tfg('#22c55e') }]} />
            </Panel>
          ) : null}
          {d.method_chart?.length ? (
            <Panel icon="card-outline" title="How families paid">
              <StackBar parts={d.method_chart.map((m: any, i: number) => ({ label: `${m.method} ${n0(m.amount)}`, value: m.amount, color: tfg(['#6366f1', '#22c55e', '#f59e0b', '#0ea5e9', '#ec4899', '#94a3b8'][i % 6]) }))} />
            </Panel>
          ) : null}
          {d.item_chart?.length ? (
            <Panel icon="pricetags-outline" title="Billed by fee item">
              <HBars rows={d.item_chart} max="auto" label={(r: any) => r.name} value={(r: any) => r.amount} sub={(r: any) => n0(r.amount)} />
            </Panel>
          ) : null}
          {d.expense_chart?.length ? (
            <Panel icon="cart-outline" title="Spending by category">
              <HBars rows={d.expense_chart} max="auto" label={(r: any) => r.name || r.category} value={(r: any) => r.amount} sub={(r: any) => n0(r.amount)} />
            </Panel>
          ) : null}
          <Panel icon="time-outline" title="Latest payments" right={<Pressable onPress={() => navigation.navigate('FinPayments', { url: d.urls.payments })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
            {!d.recent?.length ? <Text style={{ color: C.muted }}>No payments this term yet.</Text> : d.recent.map((x: any, i: number) => (
              <Line key={x.id} first={!i} lead={<Avatar name={x.student} size={34} />} title={x.student} sub={`${x.date} · ${x.method} · ${x.receipt_no}`}
                onPress={() => printPage(x.receipt_url, 'Receipt')} right={<Text style={{ fontWeight: '700', color: C.ink }}>{naira(x.amount)}</Text>} />
            ))}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Payments ───────────────────────── */

export function FinPaymentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/payments');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const timer = useRef<any>(null);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  const remove = async (x: any) => {
    if (!(await confirm('Delete this payment?', `${naira(x.amount)} from ${x.student} (${x.receipt_no}). The student's balance goes back up.`, 'Delete'))) return;
    const r = await act(x.delete_url, { reason: 'Deleted from the staff app' });
    notify(r.ok ? 'success' : 'error', r.ok ? (r.message || 'Payment deleted.') : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p}>{() => {
      const list = d.payments || [];
      return (
        <>
          <Head title="Payments" sub={`${list.length} payment${list.length === 1 ? '' : 's'} · ${naira(d.total)}`}
            right={<ActionMenu items={[
              canWrite(d, 'payments_create') && { icon: 'add-circle-outline', label: 'Record a payment', onPress: () => navigation.navigate('FinRecord', { url: d.record_url }) },
              list.length > 0 && { icon: 'documents-outline', label: 'All these receipts (PDF)', onPress: () => download(withQuery(B + '/payments/receipts.pdf', { ids: list.map((x: any) => x.id).join(',') }), 'Receipts') },
            ]} />} />
          <FinNav navigation={navigation} here="payments" nav={d.nav} />
          {banner}
          <Search value={q ?? d.q ?? ''} onChange={onQ} placeholder="Student name, ID or receipt number" />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1.3 }}><TermPick d={d} go={p.go} /></View>
            <Select style={{ flex: 1 }} label="Class" value={d.class_id} blank="All" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} />
          </View>
          {!list.length ? <Blank icon="receipt-outline" title="No payments" text={d.q || d.class_id ? 'Nothing matches these filters.' : 'Payments recorded this term show here.'} /> : (
            <>
              <KeyHero kicker={d.q || d.class_id ? 'Matching payments' : 'Payments this term'} value={naira(d.total)} sub={`${list.length} payment${list.length === 1 ? '' : 's'}`}
                chips={byMethod(list).slice(0, 3).map(([m, n]) => [naira(n), m] as [string, string])} />
              {byDay(list).map(([day, rows]) => (
                <View key={day}>
                  <GroupHead title={day} right={naira(rows.reduce((t: number, x: any) => t + (Number(x.amount) || 0), 0))} />
                  <ListCard>
                    {rows.map((x: any, i: number) => (
                      <Line key={x.id} first={!i} lead={<MethodDot method={x.method} />} title={x.student}
                        sub={`${x.method} · ${x.receipt_no}${x.received_by && x.received_by !== '—' ? ` · by ${x.received_by}` : ''}`}
                        right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <Text style={{ fontFamily: F.bold, color: C.ink, marginRight: 4 }}>{naira(x.amount)}</Text>
                          <ActionMenu flat title={`${x.student} · ${x.receipt_no}`} buttonStyle={{ backgroundColor: 'transparent', shadowOpacity: 0, elevation: 0, width: 32, height: 32 }} items={[
                            ...receiptMenu(x),
                            { icon: 'document-text-outline', label: 'Statement', onPress: () => statement(navigation, x.statement_url, x.student) },
                            canWrite(d, 'payments_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => navigation.navigate('FinPaymentEdit', { url: x.edit_url }) },
                            canWrite(d, 'payments_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => remove(x) },
                          ]} />
                        </View>} />
                    ))}
                  </ListCard>
                </View>
              ))}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Payments in date order, grouped under their day. */
function byDay(list: any[]): [string, any[]][] {
  const m = new Map<string, any[]>();
  list.forEach((x) => { const k = x.date || '—'; if (!m.has(k)) m.set(k, []); m.get(k)!.push(x); });
  return [...m.entries()];
}
/** Totals per payment method, largest first. */
function byMethod(list: any[]): [string, number][] {
  const m = new Map<string, number>();
  list.forEach((x) => m.set(x.method || 'Other', (m.get(x.method || 'Other') || 0) + (Number(x.amount) || 0)));
  return [...m.entries()].sort((a, b) => b[1] - a[1]);
}
function MethodDot({ method }: { method: string }) {
  return (
    <View style={{ width: 40, height: 40, borderRadius: 14, backgroundColor: tbg('#dcfce7'), alignItems: 'center', justifyContent: 'center' }}>
      <Icon name={payIcon(method)} size={19} color={tfg('#15803d')} />
    </View>
  );
}

/* ───────────────────────── Record a payment ───────────────────────── */

export function FinRecordScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/payments/record');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [mode, setMode] = useState<'one' | 'class'>('one');
  const [q, setQ] = useState('');
  const [hits, setHits] = useState<any[]>([]);
  const [f, setF] = useState<any>(null);
  const [split, setSplit] = useState<Record<number, string>>({});
  const [pick, setPick] = useState<string[]>([]);
  const [bulk, setBulk] = useState<any>({ mode: 'balance', amount: '', fee_item_id: '' });
  const [busy, setBusy] = useState(false);
  const [feeItems, setFeeItems] = useState<any[]>([]);
  const timer = useRef<any>(null);
  useLeaveGuard(navigation, () => !busy && mode === 'one' && !!f?.amount, 'a payment');
  useEffect(() => {
    // The fee items on the chosen students' bills (for "the same amount for one item").
    if (!d || mode !== 'class' || bulk.mode !== 'fixed' || !pick.length) { setFeeItems([]); return; }
    let live = true;
    api.site<any>(withQuery(d.preview_url, { term_id: d.term_id, ids: pick.join(',') })).then((x) => {
      if (!live) return;
      const m = new Map<number, string>();
      (x.students || []).forEach((st: any) => (st.items || []).forEach((it: any) => m.set(it.id, it.name)));
      setFeeItems([...m].map(([id, name]) => ({ id, name })));
    }).catch(() => live && setFeeItems([]));
    return () => { live = false; };
  }, [d, mode, bulk.mode, pick.join(',')]); // eslint-disable-line
  useEffect(() => {
    if (!d) return;
    setF((x: any) => ({ amount: '', method: x?.method || 'Cash', payment_date: d.today, reference: '', received_by: x?.received_by ?? (d.current_user || ''), notes: '' }));
    setSplit({});
    if (d.assignment_id && !d.student) setMode('class');
  }, [d]);
  const search = (v: string) => {
    setQ(v); clearTimeout(timer.current);
    if (v.trim().length < 2) { setHits([]); return; }
    timer.current = setTimeout(async () => {
      try { setHits(await api.site<any[]>(withQuery(d.search_url, { q: v, term_id: d.term_id }))); } catch { setHits([]); }
    }, 300);
  };
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const splitTotal = Object.values(split).reduce((a, v) => a + (Number(v) || 0), 0);
  const saveOne = async () => {
    const amount = Number(f.amount);
    if (!amount) return notify('error', 'Enter the amount paid.');
    const items = Object.entries(split).filter(([, v]) => Number(v) > 0).map(([id, v]) => ({ id: Number(id), amount: Number(v) }));
    setBusy(true);
    const r = await act(d.submit_url, { ...f, student_id: d.student.id, term_id: d.term_id, items: items.length ? JSON.stringify(items) : '' });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    notify('success', r.message || 'Payment recorded.');
    setF((x: any) => ({ ...x, amount: '' }));         // recorded: nothing left unsaved
    const id = /\/payments\/(\d+)\//.exec(r.redirect || '')?.[1];
    if (id) printPrompt(Number(id));
    p.refresh();
  };
  const printPrompt = async (id: number) => {
    if (await confirm('Payment recorded', 'Print or share the receipt now?', 'Receipt')) printPage(`${B}/payments/${id}/receipt`, 'Receipt');
  };
  const saveBulk = async () => {
    if (!pick.length) return notify('error', 'Choose at least one student.');
    if (bulk.mode === 'fixed' && !Number(bulk.amount)) return notify('error', 'Enter the amount each student paid.');
    if (!(await confirm(`Record ${pick.length} payment${pick.length === 1 ? '' : 's'}?`, bulk.mode === 'balance' ? 'Each student pays off their full balance.' : `${naira(Number(bulk.amount))} each.`, 'Record'))) return;
    setBusy(true);
    const r = await act(d.bulk_url, { term_id: d.term_id, student_ids: pick.join(','), mode: bulk.mode, amount: bulk.amount, fee_item_id: bulk.fee_item_id,
      payment_date: f.payment_date, method: f.method, reference: f.reference, received_by: f.received_by, notes: f.notes });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setPick([]);
    if (r.redirect && /batch/.test(r.redirect)) navigation.navigate('FinBatch', { url: r.redirect }); else { notify('success', r.message); p.refresh(); }
  };
  return (
    <PageView p={p} footer={() => d && f && ((mode === 'one' && d.student) || (mode === 'class' && pick.length)) ? (
      <SaveBar text={mode === 'one' ? `${naira(Number(f.amount) || 0)} from ${d.student?.full_name}` : `${pick.length} student${pick.length === 1 ? '' : 's'}`}
        sub={mode === 'one' ? `Balance ${naira(d.bill?.balance)}` : bulk.mode === 'balance' ? 'Each pays their full balance' : `${naira(Number(bulk.amount) || 0)} each`}>
        <Button title="Record" icon="checkmark" busy={busy} onPress={mode === 'one' ? saveOne : saveBulk} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => f ? (
      <>
        <Head title="Record a payment" sub={(d.terms || []).find((t: any) => t.id === d.term_id)?.full_name} />
        <FinNav navigation={navigation} here="record_payment" nav={d.nav} />
        {banner}
        <TermPick d={d} go={(x) => p.go({ ...x })} />
        <Seg value={mode} onChange={(v) => setMode(v)} options={[{ value: 'one', label: 'One student' }, { value: 'class', label: 'A class at once' }]} />
        {mode === 'one' ? (
          <>
            {!d.student ? (
              <>
                <Search value={q} onChange={search} placeholder="Type a student's name or ID" />
                {hits.length ? (
                  <View style={LIST_CARD}>
                    {hits.map((h: any, i: number) => (
                      <Line key={h.id} first={!i} lead={<Avatar name={h.name} size={34} />} title={h.name} sub={[h.sid, h.cls].filter(Boolean).join(' · ')}
                        onPress={() => { setQ(''); setHits([]); p.go({ student_id: h.id, assignment_id: '' }); }} />
                    ))}
                  </View>
                ) : q.length >= 2 ? <Text style={{ color: C.muted, marginBottom: 10 }}>No student found.</Text> : (
                  <>
                    <Text style={{ color: C.muted, marginBottom: 6 }}>Or pick from a class:</Text>
                    <Select label="Class" value={d.assignment_id} blank="Choose a class" options={(d.assignments || []).map((a: any) => ({ value: a.id, label: `${a.display_name} (${a.students})` }))}
                      onChange={(v) => p.go({ assignment_id: v })} />
                    {(d.roster || []).length ? (
                      <View style={LIST_CARD}>
                        {d.roster.map((r: any, i: number) => (
                          <Line key={r.id} first={!i} lead={<Avatar name={r.full_name} size={34} />} title={r.full_name} sub={`${r.student_id} · paid ${n0(r.paid)}`}
                            onPress={() => p.goUrl(r.pick_url)}
                            right={<Text style={{ fontWeight: '700', color: tfg(r.balance > 0 ? C.bad : C.good) }}>{r.balance > 0 ? n0(r.balance) : 'Paid'}</Text>} />
                        ))}
                      </View>
                    ) : null}
                  </>
                )}
              </>
            ) : (
              <>
                <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
                  <Avatar name={d.student.full_name} size={44} />
                  <View style={{ flex: 1, marginLeft: 10 }}>
                    <Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink }}>{d.student.full_name}</Text>
                    <Text style={{ color: C.muted }}>{d.student.student_id}</Text>
                  </View>
                  <Button title="Change" kind="ghost" style={{ minHeight: 36 }} onPress={() => p.goUrl(withQuery(B + '/payments/record', { term_id: d.term_id }))} />
                </View>
                {d.bill ? (
                  <View style={s.card}>
                    <View style={{ flexDirection: 'row', alignItems: 'flex-end', marginBottom: 8 }}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.muted }}>Balance</Text>
                        <Text style={{ fontFamily: F.head, fontSize: 26, color: tfg(d.bill.balance > 0 ? C.bad : C.good) }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{naira(d.bill.balance)}</Text>
                      </View>
                      <Pressable onPress={() => statement(navigation, d.urls.statement, d.student.full_name)}><Text style={{ color: C.brand, fontWeight: '700' }}>Statement</Text></Pressable>
                    </View>
                    <Meter value={d.bill.paid} max={d.bill.payable || 1} color={tfg('#22c55e')} />
                    <Text style={{ color: C.muted, marginTop: 6 }}>Paid {naira(d.bill.paid)} of {naira(d.bill.payable)}{d.bill.discount ? ` (after ${naira(d.bill.discount)} discount)` : ''}</Text>
                    {d.bill.balance > 0 ? <Button title={`Pay the full ${naira(d.bill.balance)}`} kind="soft" style={{ marginTop: 10, minHeight: 38 }} onPress={() => { set('amount', String(d.bill.balance)); setSplit({}); }} /> : null}
                  </View>
                ) : <View style={[s.card, { backgroundColor: tbg('#fffbeb'), borderColor: tbd('#fde68a') }]}><Text style={{ color: tfg('#92400e') }}>No fees are set for this student's class this term — the payment is recorded without a bill.</Text></View>}
                <Text style={s.section}>Payment</Text>
                <View style={s.card}>
                  <Field label="Amount paid (₦)" value={f.amount} keyboardType="decimal-pad" onChangeText={(v) => set('amount', num(v))} />
                  <Text style={s.label}>Method</Text>
                  <ChoiceChips items={(d.methods || []).map((m: string) => ({ value: m, label: m }))} value={f.method} onChange={(v) => set('method', v || 'Cash')} />
                  <DateParts label="Date paid" value={f.payment_date} onChange={(v) => set('payment_date', v)} fromYear={new Date().getFullYear() - 2} />
                  <F2 a={<Field label="Reference / teller" value={f.reference} onChangeText={(v) => set('reference', v)} autoCapitalize="characters" />}
                    b={<Field label="Received by" value={f.received_by} onChangeText={(v) => set('received_by', v)} />} />
                  <Field label="Notes" value={f.notes} onChangeText={(v) => set('notes', v)} multiline />
                </View>
                {d.bill?.lines?.length ? (
                  <>
                    <Text style={s.section}>For specific fee items (optional)</Text>
                    <View style={s.card}>
                      <Text style={{ color: C.muted, marginBottom: 6 }}>Leave empty to pay toward the whole bill. Anything not given to an item goes to the bill.</Text>
                      {d.bill.lines.map((l: any) => (
                        <View key={l.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4 }}>
                          <View style={{ flex: 1 }}>
                            <Text style={{ color: C.ink, fontWeight: '700' }}>{l.name}</Text>
                            <Text style={{ color: C.muted, fontSize: 12 }}>{naira(l.left)} left of {naira(l.amount)}</Text>
                          </View>
                          <View style={{ width: 120 }}>
                            <Field label="₦" value={split[l.id] || ''} keyboardType="decimal-pad" placeholder="0" onChangeText={(v) => setSplit({ ...split, [l.id]: num(v) })} />
                          </View>
                        </View>
                      ))}
                      {splitTotal ? <Text style={{ color: tfg(splitTotal > (Number(f.amount) || 0) ? C.bad : C.muted) }}>{naira(splitTotal)} given to items{splitTotal > (Number(f.amount) || 0) ? ' — more than the amount paid' : ''}</Text> : null}
                    </View>
                  </>
                ) : null}
              </>
            )}
          </>
        ) : (
          <>
            <Select label="Class" value={d.assignment_id} blank="Choose a class" options={(d.assignments || []).map((a: any) => ({ value: a.id, label: `${a.display_name} (${a.students})` }))}
              onChange={(v) => { setPick([]); p.go({ assignment_id: v, student_id: '' }); }} />
            {(d.roster || []).length ? (
              <>
                <View style={[s.card, { paddingVertical: 4 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }}>
                    <Text style={{ flex: 1, color: C.muted }}>{pick.length} of {d.roster.length} chosen</Text>
                    <Pressable onPress={() => setPick(pick.length ? [] : d.roster.filter((r: any) => r.balance > 0).map((r: any) => String(r.id)))}>
                      <Text style={{ color: C.brand, fontWeight: '700' }}>{pick.length ? 'Clear' : 'Choose all who owe'}</Text>
                    </Pressable>
                  </View>
                  {d.roster.map((r: any) => {
                    const on = pick.includes(String(r.id));
                    return (
                      <Pressable key={r.id} accessibilityRole="checkbox" accessibilityState={{ checked: on }} onPress={() => setPick(on ? pick.filter((x) => x !== String(r.id)) : [...pick, String(r.id)])}
                        style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                        <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} />
                        <View style={{ flex: 1 }}>
                          <Text style={{ color: C.ink, fontWeight: '700' }}>{r.full_name}</Text>
                          <Text style={{ color: C.muted, fontSize: 12 }}>{r.student_id} · paid {n0(r.paid)}</Text>
                        </View>
                        <Text style={{ fontWeight: '700', color: tfg(r.balance > 0 ? C.bad : C.good) }}>{r.balance > 0 ? n0(r.balance) : 'Paid'}</Text>
                      </Pressable>
                    );
                  })}
                </View>
                <Text style={s.section}>What each one paid</Text>
                <View style={s.card}>
                  <ChoiceChips items={[{ value: 'balance', label: 'Their full balance' }, { value: 'fixed', label: 'The same amount' }]} value={bulk.mode} onChange={(v) => setBulk({ ...bulk, mode: v || 'balance' })} />
                  {bulk.mode === 'fixed' ? (
                    <F2 a={<Field label="Amount each (₦)" value={bulk.amount} keyboardType="decimal-pad" onChangeText={(v) => setBulk({ ...bulk, amount: num(v) })} />}
                      b={<Select label="For fee item" value={bulk.fee_item_id} blank="Whole bill" options={feeItems.map((it: any) => ({ value: it.id, label: it.name }))} onChange={(v) => setBulk({ ...bulk, fee_item_id: v })} />} />
                  ) : null}
                  <Text style={s.label}>Method</Text>
                  <ChoiceChips items={(d.methods || []).map((m: string) => ({ value: m, label: m }))} value={f.method} onChange={(v) => set('method', v || 'Cash')} />
                  <DateParts label="Date paid" value={f.payment_date} onChange={(v) => set('payment_date', v)} fromYear={new Date().getFullYear() - 2} />
                  <F2 a={<Field label="Reference" value={f.reference} onChangeText={(v) => set('reference', v)} />} b={<Field label="Received by" value={f.received_by} onChangeText={(v) => set('received_by', v)} />} />
                </View>
              </>
            ) : d.assignment_id ? <Blank icon="people-outline" title="No students in this class" /> : null}
          </>
        )}
      </>
    ) : null}</PageView>
  );
}

/** Receipts for a batch of payments just recorded together. */
export function FinBatchScreen({ route }: any) {
  const p = useSite(route.params.url);
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Payments recorded" sub={`${(d.payments || []).length} receipts · ${naira(d.total)} · ${d.term_name}`}
          right={<Button title="All (PDF)" icon="documents-outline" kind="soft" style={{ minHeight: 40 }}
            onPress={() => download(withQuery(d.pdf_all_url, { ids: (d.payments || []).map((x: any) => x.id).join(',') }), 'Receipts')} />} />
        <View style={LIST_CARD}>
          {(d.payments || []).map((x: any, i: number) => (
            <Line key={x.id} first={!i} title={x.student} sub={`${x.receipt_no} · balance now ${naira(x.balance)}${x.item ? ` · ${x.item}` : ''}`}
              right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ fontWeight: '700', color: C.ink, marginRight: 6 }}>{naira(x.amount)}</Text>
                <ActionMenu flat title={x.receipt_no} items={receiptMenu(x)} />
              </View>} />
          ))}
        </View>
      </>
    )}</PageView>
  );
}

export function FinPaymentEditScreen({ navigation, route }: any) {
  const p = useSite(route.params.url);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [reason, setReason] = useState<string | null>(null);
  useEffect(() => {
    if (d && !f) { const x = d.payment; setF({ amount: String(x.amount), payment_date: x.payment_date, method: x.method, reference: x.reference || '', received_by: x.received_by || '', notes: x.notes || '' }); }
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF({ ...f, [k]: v });
  const save = async () => {
    setBusy(true);
    const r = await act(d.submit_url, f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    navigation.goBack();
  };
  return (
    <PageView p={p} footer={() => f ? <SaveBar text={d.payment.receipt_no} sub={d.payment.student}><Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} /></SaveBar> : null}>{() => f ? (
      <>
        <Head title="Edit payment" sub={`${d.payment.student} · ${d.payment.term}`}
          right={<ActionMenu items={[...receiptMenu({ receipt_url: d.receipt_url, id: d.payment.id, receipt_no: d.payment.receipt_no }),
            canWrite(d, 'payments_delete') && { icon: 'trash-outline', label: 'Delete payment', danger: true, onPress: () => setReason('') }]} />} />
        {banner}
        <View style={s.card}>
          <Field label="Amount (₦)" value={f.amount} keyboardType="decimal-pad" onChangeText={(v) => set('amount', num(v))} />
          <Text style={s.label}>Method</Text>
          <ChoiceChips items={(d.methods || []).map((m: string) => ({ value: m, label: m }))} value={f.method} onChange={(v) => set('method', v || 'Cash')} />
          <DateParts label="Date paid" value={f.payment_date} onChange={(v) => set('payment_date', v)} fromYear={new Date().getFullYear() - 3} />
          <F2 a={<Field label="Reference" value={f.reference} onChangeText={(v) => set('reference', v)} />} b={<Field label="Received by" value={f.received_by} onChangeText={(v) => set('received_by', v)} />} />
          <Field label="Notes" value={f.notes} onChangeText={(v) => set('notes', v)} multiline />
        </View>
        {d.bill ? <Text style={{ color: C.muted }}>Bill {naira(d.bill.payable)} · paid {naira(d.bill.paid)} · balance {naira(d.bill.balance)}</Text> : null}
        <Sheet open={reason !== null} title="Delete payment" onClose={() => setReason(null)}>
          <Field label="Why? (kept in the audit log)" value={reason || ''} onChangeText={setReason} />
          <Button title="Delete" icon="trash-outline" kind="danger" disabled={!reason?.trim()} onPress={async () => {
            const r = await act(d.delete_url, { reason }); setReason(null);
            if (!r.ok) return notify('error', r.error); navigation.goBack();
          }} />
        </Sheet>
      </>
    ) : null}</PageView>
  );
}

/* ───────────────────────── Statement ───────────────────────── */

export function FinStatementScreen({ navigation, route }: any) {
  const p = useSite(route.params.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [disc, setDisc] = useState<any>(null);
  const [link, setLink] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const b = d.bill;
      return (
        <>
          <Head title={d.student.full_name} sub={`${d.student.student_id} · fee statement`}
            right={<ActionMenu items={[
              canWrite(d, 'payments_create') && { icon: 'add-circle-outline', label: 'Record a payment', onPress: () => navigation.navigate('FinRecord', { url: d.urls.record_payment }) },
              canWrite(d, 'discounts_create') && { icon: 'pricetag-outline', label: 'Give a discount or waiver', onPress: () => setDisc({ amount: '', reason: '' }) },
              d.pay_enabled && b?.balance > 0 && { icon: 'link-outline', label: 'Send an online payment link', onPress: () => setLink({ amount: String(b.balance), email: '' }) },
            ]} />} />
          {banner}
          <TermPick d={d} go={p.go} />
          {d.paylink ? (
            <View style={[s.card, { backgroundColor: tbg('#ecfdf5'), borderColor: tbd('#a7f3d0') }]}>
              <Text style={{ color: tfg('#065f46'), fontWeight: '700' }}>Payment link ready</Text>
              <Text style={{ color: tfg('#065f46') }} selectable>{d.paylink}</Text>
              <Button title="Share" icon="share-outline" kind="soft" style={{ marginTop: 8, minHeight: 36 }} onPress={() => Linking.openURL(`https://wa.me/?text=${encodeURIComponent(d.paylink)}`)} />
            </View>
          ) : null}
          {!b ? <Blank icon="layers-outline" title="No bill this term" text="No fees are set for this student's class this term." /> : (
            <>
              <KeyHero kicker={b.balance > 0 ? 'Balance to pay' : 'Fully paid'} value={naira(b.balance)}
                sub={`Paid ${naira(b.paid)} of ${naira(b.payable)}`} ring={b.payable ? (b.paid / b.payable) * 100 : 100} ringLabel="Paid"
                chips={[[naira(b.billed), 'fees'], extra(b) ? [`${extra(b) > 0 ? '+' : '−'}${naira(Math.abs(extra(b)))}`, 'extra charges'] : null, b.discount ? [naira(b.discount), 'discount'] : null]} />
              <GroupHead title="Fee items" right={`${b.lines.length}`} />
              <ListCard>
                {b.lines.map((l: any, i: number) => {
                  const full = l.amount > 0 && l.paid >= l.amount;
                  const part = !full && l.paid > 0;
                  return (
                    <View key={l.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                      <Icon name={full ? 'checkmark-circle' : part ? 'time' : 'ellipse-outline'} size={22} color={tfg(full ? '#16a34a' : part ? '#d97706' : '#94a3b8')} style={{ marginRight: 12 }} />
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 15 }}>{l.name}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{full ? 'Paid' : part ? `${naira(l.paid)} paid · ${naira(l.left)} left` : 'Not paid yet'}</Text>
                      </View>
                      <Text style={{ fontFamily: F.bold, color: C.ink }}>{naira(l.amount)}</Text>
                    </View>
                  );
                })}
                {b.general_paid ? <Text style={{ color: C.muted, paddingVertical: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>{naira(b.general_paid)} paid toward the bill as a whole</Text> : null}
              </ListCard>
            </>
          )}
          <GroupHead title="Payments" right={d.payments?.length ? `${d.payments.length}` : undefined} />
          <ListCard>
            {!d.payments?.length ? <Text style={{ color: C.muted, paddingVertical: 14 }}>No payments this term.</Text> : d.payments.map((x: any, i: number) => (
              <Line key={x.id} first={!i} lead={<MethodDot method={x.method} />} title={naira(x.amount)} sub={`${x.date} · ${x.method} · ${x.receipt_no}`}
                right={<ActionMenu flat title={x.receipt_no} buttonStyle={{ backgroundColor: 'transparent', shadowOpacity: 0, elevation: 0, width: 32, height: 32 }} items={[...receiptMenu(x),
                  canWrite(d, 'payments_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => navigation.navigate('FinPaymentEdit', { url: x.edit_url }) }]} />} />
            ))}
          </ListCard>
          {d.discounts?.length ? (
            <Panel icon="pricetag-outline" title="Discounts and waivers">
              {d.discounts.map((x: any, i: number) => (
                <Line key={x.id} first={!i} title={naira(x.amount)} sub={x.reason}
                  right={<ActionMenu title="Discount" items={[
                    canWrite(d, 'discounts_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => setDisc({ ...x, amount: String(x.amount) }) },
                    canWrite(d, 'discounts_delete') && { icon: 'trash-outline', label: 'Remove', danger: true, onPress: async () => { if (await confirm('Remove this discount?', 'The balance goes back up.', 'Remove')) run(x.delete_url, {}); } },
                  ]} />} />
              ))}
            </Panel>
          ) : null}
          <Sheet open={!!disc} title={disc?.id ? 'Edit discount' : 'Discount or waiver'} onClose={() => setDisc(null)}>
            {disc ? (
              <>
                <Field label="Amount off (₦)" value={disc.amount} keyboardType="decimal-pad" onChangeText={(v) => setDisc({ ...disc, amount: num(v) })} />
                <Field label="Reason" value={disc.reason} onChangeText={(v) => setDisc({ ...disc, reason: v })} placeholder="e.g. Sibling discount, scholarship" />
                <Button title="Save" icon="checkmark" disabled={!Number(disc.amount)} onPress={async () => {
                  const r = await run(disc.id ? disc.edit_url : d.urls.add_discount, disc.id ? { amount: disc.amount, reason: disc.reason } : { student_id: d.student_id, term_id: d.term_id, amount: disc.amount, reason: disc.reason });
                  if (r) setDisc(null);
                }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!link} title="Online payment link" onClose={() => setLink(null)}>
            {link ? (
              <>
                <Field label="Amount (₦)" value={link.amount} keyboardType="decimal-pad" onChangeText={(v) => setLink({ ...link, amount: num(v) })} />
                <Field label="Parent's email (optional)" value={link.email} keyboardType="email-address" autoCapitalize="none" onChangeText={(v) => setLink({ ...link, email: v })} />
                <Button title="Make the link" icon="link-outline" disabled={!Number(link.amount)} onPress={async () => {
                  const r = await act(d.urls.payment_link, { term_id: d.term_id, ...link }); setLink(null);
                  if (!r.ok) return notify('error', r.error);
                  if (r.redirect) p.goUrl(r.redirect); else { notify('success', r.message); p.refresh(); }
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Defaulters ───────────────────────── */

export function FinDefaultersScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/defaulters');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [q, setQ] = useState('');
  const [remind, setRemind] = useState<string | null>(null);
  const draft = async () => {
    const r = await act(B + '/reminders/draft', { term_id: d.term_id, class_id: d.class_id, channel: remind });
    setRemind(null);
    notify(r.ok ? 'success' : 'error', r.ok ? (r.message || 'Reminder drafted in Communication — review it there and send.') : r.error);
  };
  return (
    <PageView p={p}>{() => {
      const t = d.totals || {};
      const rows = (d.rows || []).filter((r: any) => !q || (r.student + ' ' + r.student_id).toLowerCase().includes(q.toLowerCase()));
      return (
        <>
          <Head title="Who owes" sub={`${(d.rows || []).length} student${(d.rows || []).length === 1 ? '' : 's'} · ${n0(t.balance)} owed`}
            right={<ActionMenu items={[
              canWrite(d, 'defaulters_notify') && { icon: 'chatbubbles-outline', label: 'Remind parents by SMS', onPress: () => setRemind('SMS') },
              canWrite(d, 'defaulters_notify') && { icon: 'mail-outline', label: 'Remind parents by email', onPress: () => setRemind('Email') },
              { icon: 'layers-outline', label: 'Fee structure', onPress: () => navigation.navigate('FinStructure', { url: d.structure_url }) },
            ]} />} />
          <FinNav navigation={navigation} here="defaulters" nav={d.nav} />
          {banner}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1.3 }}><TermPick d={d} go={p.go} /></View>
            <Select style={{ flex: 1 }} label="Class" value={d.class_id} blank="All" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} />
          </View>
          <Tiles hero items={[{ label: 'Still owed', value: n0(t.balance), tone: t.balance ? 'bad' : 'good' }, { label: 'Paid in full', value: `${t.cleared ?? 0} of ${t.enrolled ?? 0}`, tone: 'good' },
            { label: 'Collected', value: n0(t.all_paid ?? t.paid) }, t.no_fee ? { label: 'No fees set', value: t.no_fee, tone: 'mid' } : null]} />
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          {!rows.length ? <Blank icon="happy-outline" title={q ? 'No match' : 'Nobody owes'} text={q ? undefined : 'Every student is paid up for this term.'} /> : (
            <ListCard>
              {rows.map((r: any, i: number) => (
                <Pressable key={r.student_id} onPress={() => statement(navigation, r.statement_url, r.student)} style={({ pressed }) => [{ paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Avatar name={r.student} size={36} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 15 }}>{r.student}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.class_name} {r.arm_name} · paid {n0(r.paid)} of {n0(r.billed)}</Text>
                    </View>
                    <Text style={{ fontWeight: '700', color: C.bad, marginRight: 4 }}>{n0(r.balance)}</Text>
                    {canWrite(d, 'payments_create') ? (
                      <Pressable accessibilityLabel={`Record a payment for ${r.student}`} hitSlop={8} onPress={() => navigation.navigate('FinRecord', { url: r.record_url })} style={{ padding: 4 }}>
                        <Icon name="add-circle" size={24} color={C.brand} />
                      </Pressable>
                    ) : null}
                  </View>
                  <View style={{ marginTop: 8, marginLeft: 48 }}><Meter value={r.paid} max={r.billed || 1} color={tfg('#22c55e')} /></View>
                </Pressable>
              ))}
            </ListCard>
          )}
          <Sheet open={!!remind} title={`Remind parents (${remind})`} onClose={() => setRemind(null)}>
            <Text style={{ color: C.ink, marginBottom: 12 }}>A reminder with each child's balance is drafted in Communication for every parent{d.class_id ? ' in this class' : ''} who still owes. Nothing is sent until you check it there.</Text>
            <Button title="Draft the reminder" icon="create-outline" onPress={draft} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Fee items & structure ───────────────────────── */

export function FinItemsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/items');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Fee items" sub="What families can be billed for"
          right={canWrite(d, 'structure_create') ? <Button title="Add" icon="add" kind="soft" style={{ minHeight: 40 }} onPress={() => setF({ name: '', description: '' })} /> : null} />
        <FinNav navigation={navigation} here="items" nav={d.nav} />
        {banner}
        <View style={s.card}>
          {!(d.items || []).length ? <Text style={{ color: C.muted }}>No fee items yet — e.g. Tuition, Books, Uniform.</Text> : d.items.map((x: any, i: number) => (
            <Line key={x.id} first={!i} title={x.name} sub={[x.description, x.is_active ? '' : 'Not in use'].filter(Boolean).join(' · ')}
              right={<ActionMenu flat title={x.name} items={[
                canWrite(d, 'structure_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => setF({ ...x }) },
                canWrite(d, 'structure_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => { if (await confirm(`Delete ${x.name}?`, 'It is removed from every fee structure.', 'Delete')) run(x.delete_url, {}); } },
              ]} />} />
          ))}
        </View>
        <Button title="Set amounts per class" icon="layers-outline" kind="soft" onPress={() => navigation.navigate('FinStructure', { url: d.structure_url })} />
        <Sheet open={!!f} title={f?.id ? 'Edit fee item' : 'New fee item'} onClose={() => setF(null)}>
          {f ? (
            <>
              <Field label="Name" value={f.name} onChangeText={(v) => setF({ ...f, name: v })} />
              <Field label="Description" value={f.description || ''} onChangeText={(v) => setF({ ...f, description: v })} />
              {f.id ? <Check label="In use" value={!!f.is_active} onChange={(v) => setF({ ...f, is_active: v })} /> : null}
              <Button title="Save" icon="checkmark" disabled={!f.name.trim()} onPress={async () => {
                const r = await run(f.id ? f.edit_url : d.add_url, f.id ? { name: f.name, description: f.description, is_active: !!f.is_active } : { name: f.name, description: f.description });
                if (r) setF(null);
              }} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

export function FinStructureScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/structure');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [vals, setVals] = useState<Record<number, string>>({});
  const [copy, setCopy] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d) { const m: any = {}; (d.items || []).forEach((it: any) => { m[it.id] = it.amount === '' || it.amount == null ? '' : String(it.amount); }); setVals(m); } }, [d]);
  const w = canWrite(d, 'structure_edit');
  const total = Object.values(vals).reduce((a, v) => a + (Number(v) || 0), 0);
  const save = async () => {
    setBusy(true);
    const fields: any = { term_id: d.term_id, class_id: d.class_id, arm_id: d.arm_id };
    Object.entries(vals).forEach(([k, v]) => { fields[`amount_${k}`] = v; });
    await run(d.urls.save, fields, 'Fee structure saved.');
    setBusy(false);
  };
  return (
    <PageView p={p} footer={() => d && w && d.class_id ? (
      <SaveBar text={`${naira(total)} a term`} sub={`${(d.classes || []).find((c: any) => String(c.id) === String(d.class_id))?.name || ''}${d.arm_id ? ' ' + ((d.arms || []).find((a: any) => String(a.id) === String(d.arm_id))?.name || '') : ' · all arms'}`}>
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Fee structure" sub="What each class pays per term"
          right={<ActionMenu items={[
            canWrite(d, 'structure_bulk') && { icon: 'copy-outline', label: 'Copy from another term', onPress: () => setCopy({ from_term_id: '', to_term_id: d.term_id }) },
            canWrite(d, 'structure_delete') && d.class_id && d.has_current && { icon: 'trash-outline', label: 'Clear this class', danger: true, onPress: async () => {
              if (await confirm('Clear these fees?', 'The amounts for this class (and arm) this term are removed.', 'Clear')) run(d.urls.clear, { term_id: d.term_id, class_id: d.class_id, arm_id: d.arm_id });
            } },
            { icon: 'pricetags-outline', label: 'Fee items', onPress: () => navigation.navigate('FinItems', { url: d.items_url }) },
          ]} />} />
        <FinNav navigation={navigation} here="structure" nav={d.nav} />
        {banner}
        <TermPick d={d} go={p.go} />
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Select style={{ flex: 1 }} label="Class" value={d.class_id} blank="Choose" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} />
          <Select style={{ flex: 1 }} label="Arm" value={d.arm_id} blank="All arms" options={(d.arms || []).map((a: any) => ({ value: a.id, label: a.name }))} onChange={(v) => p.go({ arm_id: v })} />
        </View>
        {!d.class_id ? <Blank icon="layers-outline" title="Choose a class" text="Then set an amount for each fee item. An arm's own amounts override the class's." /> : (
          <View style={s.card}>
            {!d.has_current ? <Text style={{ color: C.muted, marginBottom: 6 }}>No fees set here yet{d.arm_id ? ' — the class-wide amounts apply' : ''}.</Text> : null}
            {(d.items || []).map((it: any, i: number) => (
              <View key={it.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{it.name}</Text>
                  {it.description ? <Text style={{ color: C.muted, fontSize: 12 }}>{it.description}</Text> : null}
                </View>
                <View style={{ width: 140 }}>
                  <Field label="₦" value={vals[it.id] ?? ''} placeholder="Not charged" editable={w} keyboardType="decimal-pad" onChangeText={(v) => setVals({ ...vals, [it.id]: num(v) })} />
                </View>
              </View>
            ))}
          </View>
        )}
        <Sheet open={!!copy} title="Copy fees between terms" onClose={() => setCopy(null)}>
          {copy ? (
            <>
              <Select label="From" value={copy.from_term_id} blank="Choose" options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => setCopy({ ...copy, from_term_id: v })} />
              <Select label="To" value={copy.to_term_id} options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => setCopy({ ...copy, to_term_id: v })} />
              <Text style={{ color: C.muted, marginBottom: 10 }}>Every class's amounts are copied. Fees already set in the target term are replaced.</Text>
              <Button title="Copy" icon="copy-outline" disabled={!copy.from_term_id || String(copy.from_term_id) === String(copy.to_term_id)} onPress={async () => { const r = await run(d.urls.copy, copy); if (r) setCopy(null); }} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Expenses ───────────────────────── */

export function FinExpensesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/expenses');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [cats, setCats] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const list = d.expenses || [];
      return (
        <>
          <Head title="Expenses" sub={`${list.length} · ${naira(d.total)}`}
            right={<ActionMenu items={[
              canWrite(d, 'expenses_create') && { icon: 'add-circle-outline', label: 'Record an expense', onPress: () => setF({ description: '', amount: '', category_id: '', expense_date: d.today, payee: '', method: 'Cash', reference: '', notes: '' }) },
              canWrite(d, 'expenses_create') && { icon: 'folder-outline', label: 'Categories', onPress: () => setCats({ name: '' }) },
              { icon: 'bar-chart-outline', label: 'Finance reports', onPress: () => navigation.navigate('FinReports', { url: d.reports_url }) },
            ]} />} />
          <FinNav navigation={navigation} here="expenses" nav={d.nav} />
          {banner}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1.3 }}><TermPick d={d} go={p.go} /></View>
            <Select style={{ flex: 1 }} label="Category" value={d.category_id} blank="All" options={(d.categories || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ category_id: v })} />
          </View>
          {list.length ? (
            <KeyHero kicker={d.category_id ? 'Spent in this category' : 'Spent this term'} value={naira(d.total)} sub={`${list.length} expense${list.length === 1 ? '' : 's'}`}
              chips={(d.cat_summary || []).slice(0, 3).map((c: any) => [n0(c.amount), c.name] as [string, string])} />
          ) : null}
          {d.cat_summary?.length > 0 ? (
            <Panel icon="pie-chart-outline" title="By category">
              <HBars rows={d.cat_summary} max="auto" label={(r: any) => r.name} value={(r: any) => r.amount} sub={(r: any) => n0(r.amount)}
                onRow={(r: any) => { const c = (d.categories || []).find((x: any) => x.name === r.name); if (c) p.go({ category_id: c.id }); }} />
            </Panel>
          ) : null}
          {!list.length ? <Blank icon="cart-outline" title="No expenses" text="Record what the school spends to see net income in reports." /> : (
            <View style={LIST_CARD}>
              {list.map((x: any, i: number) => (
                <Line key={x.id} first={!i} lead={<View style={{ width: 40, height: 40, borderRadius: 14, backgroundColor: tbg('#fef3c7'), alignItems: 'center', justifyContent: 'center' }}><Icon name="cart-outline" size={19} color={tfg('#b45309')} /></View>}
                  title={x.description} sub={[x.date, x.category, x.payee, x.method].filter(Boolean).join(' · ')}
                  right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ fontWeight: '700', color: C.ink, marginRight: 6 }}>{naira(x.amount)}</Text>
                    <ActionMenu flat title={x.description} items={[
                      canWrite(d, 'expenses_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => setF({ ...x, amount: String(x.amount), category_id: x.category_id || '', reference: x.reference || '', notes: x.notes || '' }) },
                      canWrite(d, 'expenses_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => { if (await confirm('Delete this expense?', `${x.description} · ${naira(x.amount)}`, 'Delete')) run(x.delete_url, {}); } },
                    ]} />
                  </View>} />
              ))}
            </View>
          )}
          <Sheet open={!!f} title={f?.id ? 'Edit expense' : 'Record an expense'} onClose={() => setF(null)}>
            {f ? (
              <>
                <Field label="What for" value={f.description} onChangeText={(v) => setF({ ...f, description: v })} placeholder="e.g. Diesel for the generator" />
                <F2 a={<Field label="Amount (₦)" value={f.amount} keyboardType="decimal-pad" onChangeText={(v) => setF({ ...f, amount: num(v) })} />}
                  b={<Select label="Category" value={f.category_id} blank="—" options={(d.categories || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => setF({ ...f, category_id: v })} />} />
                <DateParts label="Date" value={f.expense_date} onChange={(v) => setF({ ...f, expense_date: v })} fromYear={new Date().getFullYear() - 2} />
                <F2 a={<Field label="Paid to" value={f.payee} onChangeText={(v) => setF({ ...f, payee: v })} />}
                  b={<Select label="Method" value={f.method} options={(d.methods || []).map((m: string) => ({ value: m, label: m }))} onChange={(v) => setF({ ...f, method: v })} />} />
                <Field label="Reference" value={f.reference} onChangeText={(v) => setF({ ...f, reference: v })} />
                <Field label="Notes" value={f.notes} onChangeText={(v) => setF({ ...f, notes: v })} multiline />
                <Button title="Save" icon="checkmark" disabled={!f.description?.trim() || !Number(f.amount)} onPress={async () => {
                  const { edit_url, delete_url, id, date, category, ...fields } = f;
                  const r = await run(id ? edit_url : d.urls.add, id ? fields : { ...fields, term_id: d.term_id });
                  if (r) setF(null);
                }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!cats} title="Expense categories" onClose={() => setCats(null)}>
            {cats ? (
              <>
                {(d.categories || []).map((c: any, i: number) => (
                  <Line key={c.id} first={!i} title={c.name} right={canWrite(d, 'expenses_delete') ? (
                    <Pressable accessibilityLabel={`Delete ${c.name}`} hitSlop={8} onPress={async () => { if (await confirm(`Delete ${c.name}?`, 'Expenses in it keep their amounts.', 'Delete')) run(c.delete_url, {}); }}>
                      <Icon name="trash-outline" size={18} color={C.faint} />
                    </Pressable>) : undefined} />
                ))}
                <F2 a={<Field label="New category" value={cats.name} onChangeText={(v) => setCats({ name: v })} />}
                  b={<Button title="Add" icon="add" kind="soft" disabled={!cats.name.trim()} style={{ marginTop: 22 }} onPress={async () => { const r = await run(d.urls.add_category, cats); if (r) setCats({ name: '' }); }} />} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Collections & reports ───────────────────────── */

export function FinCollectionsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/collections');
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Collections" sub={`${d.from_label} – ${d.to_label}`}
          right={canWrite(d, 'payments_export') ? <Button title="Export" icon="download-outline" kind="soft" style={{ minHeight: 40 }} onPress={() => download(d.export_url, 'Collections')} /> : null} />
        <FinNav navigation={navigation} here="collections" nav={d.nav} />
        <View style={s.card}>
          <Seg value="" onChange={(v) => {
            const t = new Date(); const iso = (x: Date) => x.toISOString().slice(0, 10);
            if (v === 'today') p.go({ from: iso(t), to: iso(t), term_id: '' });
            if (v === 'week') { const m = new Date(t); m.setDate(t.getDate() - ((t.getDay() + 6) % 7)); p.go({ from: iso(m), to: iso(t), term_id: '' }); }
            if (v === 'month') p.go({ from: iso(new Date(t.getFullYear(), t.getMonth(), 1)), to: iso(t), term_id: '' });
          }} options={[{ value: 'today', label: 'Today' }, { value: 'week', label: 'This week' }, { value: 'month', label: 'This month' }]} />
          <DateParts label="From" value={d.from_date} onChange={(v) => /^\d{4}-\d{2}-\d{2}$/.test(v) && p.go({ from: v })} fromYear={new Date().getFullYear() - 3} />
          <DateParts label="To" value={d.to_date} onChange={(v) => /^\d{4}-\d{2}-\d{2}$/.test(v) && p.go({ to: v })} fromYear={new Date().getFullYear() - 3} />
          <TermPick d={d} go={p.go} blank="Any term" />
        </View>
        <Tiles hero items={[{ label: 'Collected', value: naira(d.total), tone: 'good' }, { label: 'Payments', value: d.count ?? 0 }]} />
        {d.day_chart?.length > 1 ? (
          <Panel icon="calendar-outline" title="Day by day">
            <LineChart labels={d.day_chart.map((x: any) => x.label.slice(5))} series={[{ values: d.day_chart.map((x: any) => x.amount), color: tfg('#22c55e') }]} />
          </Panel>
        ) : null}
        {d.method_rows?.length ? (
          <Panel icon="card-outline" title="By method">
            <HBars rows={d.method_rows} max="auto" label={(r: any) => r.method} value={(r: any) => r.amount} sub={(r: any) => n0(r.amount)} />
          </Panel>
        ) : null}
        <Panel icon="receipt-outline" title="Payments">
          {!d.payments?.length ? <Text style={{ color: C.muted }}>No payments in this period.</Text> : d.payments.map((x: any, i: number) => (
            <Line key={x.id} first={!i} title={x.student} sub={`${x.date} · ${x.method} · ${x.receipt_no}`} onPress={() => printPage(x.receipt_url, 'Receipt')}
              right={<Text style={{ fontWeight: '700', color: C.ink }}>{naira(x.amount)}</Text>} />
          ))}
        </Panel>
      </>
    )}</PageView>
  );
}

export function FinReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/reports');
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Finance reports" sub={d.selected_term}
          right={canWrite(d, 'reports_export') ? <Button title="Export" icon="download-outline" kind="soft" style={{ minHeight: 40 }} onPress={() => download(d.export_url, 'Finance report')} /> : null} />
        <FinNav navigation={navigation} here="reports" nav={d.nav} />
        <TermPick d={d} go={p.go} />
        <Tiles hero items={[{ label: 'Expected', value: n0(d.payable ?? d.expected) }, { label: 'Collected', value: n0(d.collected), sub: `${d.rate ?? 0}%`, tone: 'good' },
          { label: 'Outstanding', value: n0(d.outstanding), tone: d.outstanding ? 'bad' : '' }, { label: 'Expenses', value: n0(d.expenses) },
          { label: 'Net', value: n0(d.net), tone: (d.net || 0) >= 0 ? 'good' : 'bad' }, d.discounts ? { label: 'Discounts', value: n0(d.discounts) } : null]} />
        <Panel icon="school-outline" title="By class">
          {!d.class_rows?.length ? <Text style={{ color: C.muted }}>No classes billed this term.</Text> : (
            <Table head={['Class', 'Students', 'Expected', 'Collected', 'Owed', '%']} first={90} col={96}
              rows={d.class_rows.map((r: any) => ({ key: r.name, cells: [r.name, r.students, n0(r.expected), n0(r.collected), n0(r.outstanding),
                <Pill key="r" text={`${r.rate}%`} tint={r.rate >= 70 ? 'green' : r.rate >= 40 ? 'amber' : 'rose'} />] }))} />
          )}
        </Panel>
        {d.item_breakdown?.length ? (
          <Panel icon="pricetags-outline" title="Billed by fee item">
            <HBars rows={d.item_breakdown} max="auto" label={(r: any) => r.name} value={(r: any) => r.amount} sub={(r: any) => n0(r.amount)} />
          </Panel>
        ) : null}
        {d.method_rows?.length ? (
          <Panel icon="card-outline" title="By payment method">
            {d.method_rows.map((m: any, i: number) => <Line key={m.method} first={!i} title={m.method} sub={`${m.count} payment${m.count === 1 ? '' : 's'}`} right={<Text style={{ fontWeight: '700', color: C.ink }}>{n0(m.amount)}</Text>} />)}
          </Panel>
        ) : null}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Ledger & accounting ───────────────────────── */

function LedgerFilters({ d, go }: { d: any; go: (x: any) => void }) {
  const [open, setOpen] = useState(false);
  const sel = d.sel || {};
  const o = d.opts || {};
  const n = ['direction', 'source', 'method', 'term_id', 'session_id', 'from', 'to'].filter((k) => sel[k]).length + ((sel.branch || []).length ? 1 : 0);
  return (
    <>
      <Button title={n ? `Filters (${n})` : 'Filter'} icon="options-outline" kind="soft" onPress={() => setOpen(true)} style={{ marginBottom: 12, minHeight: 40 }} />
      <Sheet open={open} title="Filter the ledger" onClose={() => setOpen(false)}>
        <Seg value={sel.direction || ''} onChange={(v) => go({ direction: v })} options={[{ value: '', label: 'All' }, { value: 'in', label: 'Money in' }, { value: 'out', label: 'Money out' }]} />
        <Select label="Session" value={sel.session_id} blank="Any" options={(o.sessions || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => go({ session_id: v })} />
        <Select label="Term" value={sel.term_id} blank="Any" options={(o.terms || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => go({ term_id: v })} />
        <F2 a={<Select label="Source" value={sel.source} blank="Any" options={(o.sources || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => go({ source: v })} />}
          b={<Select label="Method" value={sel.method} blank="Any" options={(o.methods || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => go({ method: v })} />} />
        {(o.branches || []).length > 1 ? (
          <>
            <Text style={s.label}>Branches</Text>
            <ChoiceChips multi items={o.branches.map((b: any) => ({ value: String(b.id), label: b.name }))} value={(sel.branch || []).map(String)} onChange={(v) => go({ branch: v })} />
          </>
        ) : null}
        <DateParts label="From" value={sel.from || ''} onChange={(v) => (!v || /^\d{4}-\d{2}-\d{2}$/.test(v)) && go({ from: v })} fromYear={new Date().getFullYear() - 5} />
        <DateParts label="To" value={sel.to || ''} onChange={(v) => (!v || /^\d{4}-\d{2}-\d{2}$/.test(v)) && go({ to: v })} fromYear={new Date().getFullYear() - 5} />
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Button title="Clear" kind="ghost" style={{ flex: 1 }} onPress={() => { go({ direction: '', source: '', method: '', term_id: '', session_id: '', from: '', to: '', branch: [] }); setOpen(false); }} />
          <Button title="Done" style={{ flex: 1 }} onPress={() => setOpen(false)} />
        </View>
      </Sheet>
    </>
  );
}

export function FinLedgerScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/overview');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const L = d.ledger || {};
      const COL = ['#6366f1', '#22c55e', '#f59e0b', '#0ea5e9', '#ec4899', '#94a3b8'];
      return (
        <>
          <Head title="Ledger" sub="Every naira in and out, across the school"
            right={<ActionMenu items={[
              canWrite(d, 'overview_sync') && { icon: 'sync-outline', label: 'Sync the ledger', onPress: () => run(d.sync_url, {}) },
              canWrite(d, 'overview_export') && { icon: 'download-outline', label: 'Export (CSV)', onPress: () => download(withQuery(d.export_url, d.sel || {}), 'Ledger') },
              canWrite(d, 'overview_export') && { icon: 'document-outline', label: 'Export (Excel)', onPress: () => download(withQuery(d.export_url, { ...(d.sel || {}), format: 'xlsx' }), 'Ledger') },
            ]} />} />
          <FinNav navigation={navigation} here="overview" nav={d.nav} />
          {banner}
          <LedgerFilters d={d} go={p.go} />
          <Tiles hero items={[{ label: 'Money in', value: n0(L.revenue), tone: 'good' }, { label: 'Money out', value: n0(L.expense), tone: L.expense ? 'bad' : '' },
            { label: 'Net', value: n0(L.net), tone: (L.net || 0) >= 0 ? 'good' : 'bad' }, { label: 'Entries', value: L.count ?? 0 }]} />
          <View style={[s.card, { flexDirection: 'row', justifyContent: 'space-between' }]}>
            {[['Today', L.today], ['This week', L.week], ['This month', L.month], ['This year', L.year]].map(([k, v]: any) => (
              <View key={k} style={{ alignItems: 'center', flex: 1 }}>
                <Text style={{ color: C.muted, fontSize: 12 }}>{k}</Text>
                <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13.5 }}>{n0(v)}</Text>
              </View>
            ))}
          </View>
          {L.trend?.length > 1 ? (
            <Panel icon="trending-up-outline" title="Month by month">
              <LineChart labels={L.trend.map((x: any) => x.label)} series={[{ name: 'In', values: L.trend.map((x: any) => x.revenue), color: tfg('#22c55e') }, { name: 'Out', values: L.trend.map((x: any) => x.expense), color: tfg('#ef4444') }]} />
            </Panel>
          ) : null}
          {L.by_source?.length ? (
            <Panel icon="git-merge-outline" title="Where money came from">
              <StackBar parts={L.by_source.map((x: any, i: number) => ({ label: `${x.key} ${n0(x.total)}`, value: x.total, color: tfg(COL[i % 6]) }))} />
            </Panel>
          ) : null}
          {L.by_expense?.length ? (
            <Panel icon="cart-outline" title="Where money went">
              <HBars rows={L.by_expense} max="auto" label={(r: any) => r.key} value={(r: any) => r.total} sub={(r: any) => n0(r.total)} />
            </Panel>
          ) : null}
          {L.by_method?.length ? (
            <Panel icon="card-outline" title="By method">
              <HBars rows={L.by_method} max="auto" label={(r: any) => r.key} value={(r: any) => r.total} sub={(r: any) => n0(r.total)} />
            </Panel>
          ) : null}
          {(L.by_branch || []).length > 1 ? (
            <Panel icon="git-branch-outline" title="By branch">
              {L.by_branch.map((b: any, i: number) => <Line key={b.key} first={!i} title={b.label} sub={`In ${n0(b.revenue)} · out ${n0(b.expense)}`} right={<Text style={{ fontWeight: '700', color: C.ink }}>{n0(b.revenue - b.expense)}</Text>} />)}
            </Panel>
          ) : null}
          <Panel icon="list-outline" title="Latest entries">
            {!L.recent?.length ? <Text style={{ color: C.muted }}>No entries for these filters.</Text> : L.recent.map((x: any, i: number) => (
              <Line key={i} first={!i} lead={<View style={{ width: 34, height: 34, borderRadius: 10, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(x.direction === 'in' ? TINT.green[0] : TINT.rose[0]) }}>
                <Icon name={x.direction === 'in' ? 'arrow-down' : 'arrow-up'} size={17} color={tfg(x.direction === 'in' ? TINT.green[1] : TINT.rose[1])} /></View>}
                title={x.description} sub={[x.date, x.category, x.method, x.reference, (L.by_branch || []).length > 1 ? x.branch : ''].filter(Boolean).join(' · ')}
                right={<Text style={{ fontWeight: '700', color: tfg(x.direction === 'in' ? C.good : C.bad) }}>{x.direction === 'in' ? '+' : '−'}{naira(x.amount)}</Text>} />
            ))}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

function Rows({ rows, total, label }: { rows: { name: string; amount: number }[]; total?: number; label?: string }) {
  return (
    <>
      {rows.map((r, i) => (
        <View key={r.name + i} style={{ flexDirection: 'row', paddingVertical: 6, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
          <Text style={{ flex: 1, color: C.slate }}>{r.name}</Text><Text style={{ color: C.ink }}>{naira(r.amount)}</Text>
        </View>
      ))}
      {!rows.length ? <Text style={{ color: C.muted }}>None.</Text> : null}
      {label ? (
        <View style={{ flexDirection: 'row', paddingVertical: 8, borderTopWidth: 2, borderTopColor: C.line, marginTop: 2 }}>
          <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{label}</Text><Text style={{ color: C.ink, fontWeight: '700' }}>{naira(total)}</Text>
        </View>
      ) : null}
    </>
  );
}

export function FinAccountingScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/accounting');
  const d = p.data;
  const [tab, setTab] = useState('income');
  return (
    <PageView p={p}>{() => {
      const st = d.statements || {};
      const is = st.income_statement || {}; const bs = st.balance_sheet || {}; const cf = st.cash_flow || {}; const tb = st.trial_balance || {};
      return (
        <>
          <Head title="Accounts" sub="Financial statements from the ledger"
            right={canWrite(d, 'accounting_export') ? <Button title="Export" icon="download-outline" kind="soft" style={{ minHeight: 40 }} onPress={() => download(withQuery(d.export_url, d.sel || {}), 'Financial statements')} /> : null} />
          <FinNav navigation={navigation} here="accounting" nav={d.nav} />
          <LedgerFilters d={d} go={p.go} />
          <Seg value={tab} onChange={setTab} options={[{ value: 'income', label: 'Income' }, { value: 'balance', label: 'Balance' }, { value: 'cash', label: 'Cash flow' }, { value: 'trial', label: 'Trial' }, { value: 'coa', label: 'Accounts' }]} />
          {tab === 'income' ? (
            <>
              <Tiles hero items={[{ label: 'Income', value: n0(is.total_income), tone: 'good' }, { label: 'Expenses', value: n0(is.total_expense) }, { label: 'Surplus', value: n0(is.net), tone: (is.net || 0) >= 0 ? 'good' : 'bad' }]} />
              <Panel icon="arrow-down-circle-outline" title="Income"><Rows rows={is.income || []} total={is.total_income} label="Total income" /></Panel>
              {is.cogs ? <Panel icon="cube-outline" title="Cost of sales"><Rows rows={[]} total={is.cogs} label="Cost of goods sold" /><Text style={{ color: C.muted }}>Gross profit {naira(is.gross_profit)}</Text></Panel> : null}
              <Panel icon="arrow-up-circle-outline" title="Operating expenses"><Rows rows={is.operating_expense || is.expense || []} total={is.total_operating_expense ?? is.total_expense} label="Total expenses" /></Panel>
              <View style={[s.card, { flexDirection: 'row' }]}><Text style={{ flex: 1, fontFamily: F.head, fontSize: 16, color: C.ink }}>{(is.net || 0) >= 0 ? 'Surplus' : 'Deficit'}</Text><Text style={{ fontFamily: F.head, fontSize: 16, color: tfg((is.net || 0) >= 0 ? C.good : C.bad) }}>{naira(is.net)}</Text></View>
            </>
          ) : null}
          {tab === 'balance' ? (
            <>
              <View style={[s.card, { backgroundColor: tbg(bs.balanced ? '#ecfdf5' : '#fef2f2'), borderColor: tbd(bs.balanced ? '#a7f3d0' : '#fecaca') }]}>
                <Text style={{ color: tfg(bs.balanced ? '#065f46' : '#991b1b'), fontWeight: '700' }}>{bs.balanced ? 'Balanced' : 'Not balanced'} · assets {naira(bs.total_assets)} = liabilities + equity {naira(bs.total_liab_equity)}</Text>
              </View>
              <Panel icon="wallet-outline" title="Assets"><Rows rows={bs.assets || []} total={bs.total_assets} label="Total assets" /></Panel>
              <Panel icon="alert-circle-outline" title="Liabilities"><Rows rows={bs.liabilities || []} total={(bs.total_liab_equity || 0) - (bs.total_equity || 0)} label="Total liabilities" /></Panel>
              <Panel icon="shield-outline" title="Equity"><Rows rows={bs.equity || []} total={bs.total_equity} label="Total equity" /></Panel>
              {bs.memo_receivable ? <Text style={{ color: C.muted }}>Memo: {naira(bs.memo_receivable)} in fees still owed (not counted above).</Text> : null}
            </>
          ) : null}
          {tab === 'cash' ? (
            <>
              <Tiles items={[{ label: 'Cash in', value: n0(cf.total_in), tone: 'good' }, { label: 'Cash out', value: n0(cf.total_out), tone: cf.total_out ? 'bad' : '' }, { label: 'Net change', value: n0(cf.net_change), tone: (cf.net_change || 0) >= 0 ? 'good' : 'bad' }]} />
              <Panel icon="arrow-down-circle-outline" title="Inflows"><Rows rows={cf.inflows || []} total={cf.total_in} label="Total in" /></Panel>
              <Panel icon="arrow-up-circle-outline" title="Outflows"><Rows rows={cf.outflows || []} total={cf.total_out} label="Total out" /></Panel>
            </>
          ) : null}
          {tab === 'trial' ? (
            <Panel icon="scale-outline" title="Trial balance" sub={tb.balanced ? 'Debits equal credits' : 'Debits and credits differ'}>
              <Table head={['Account', 'Debit', 'Credit']} first={150} col={100}
                rows={[...(tb.accounts || []).map((a: any) => ({ key: a.code, cells: [`${a.code} ${a.name}`, a.debit ? n0(a.debit) : '', a.credit ? n0(a.credit) : ''] })),
                  { key: 'tot', cells: [<Text key="t" style={{ fontWeight: '700', color: C.ink }}>Total</Text>, n0(tb.total_debit), n0(tb.total_credit)] }]} />
            </Panel>
          ) : null}
          {tab === 'coa' ? (
            <Panel icon="book-outline" title="Chart of accounts">
              {(st.chart_of_accounts || []).map((a: any, i: number) => <Line key={a.code} first={!i} title={`${a.code} · ${a.name}`} right={<Pill text={a.type} tint={({ Asset: 'sky', Liability: 'amber', Equity: 'violet', Income: 'green', Expense: 'rose' } as any)[a.type] || 'slate'} />} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Billing tools & instalments ───────────────────────── */

export function FinBillingScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/billing-tools');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [ch, setCh] = useState<any>({ kind: 'charge', class_id: '', amount: '', category: '', description: '' });
  const [pen, setPen] = useState<any>({ ptype: 'fixed', value: '' });
  return (
    <PageView p={p}>{() => {
      const w = canWrite(d, 'billing_tools_create');
      return (
        <>
          <Head title="Billing tools" sub="Extra charges, credit notes and late penalties" />
          <FinNav navigation={navigation} here="billing_tools" nav={d.nav} />
          {banner}
          <TermPick d={d} go={p.go} />
          {w ? (
            <>
              <Text style={s.section}>Charge or credit a whole class</Text>
              <View style={s.card}>
                <Seg value={ch.kind} onChange={(v) => setCh({ ...ch, kind: v })} options={[{ value: 'charge', label: 'Extra charge' }, { value: 'credit', label: 'Credit note' }]} />
                <F2 a={<Select label="Class" value={ch.class_id} blank="Every class" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => setCh({ ...ch, class_id: v })} />}
                  b={<Field label="Amount each (₦)" value={ch.amount} keyboardType="decimal-pad" onChangeText={(v) => setCh({ ...ch, amount: num(v) })} />} />
                <F2 a={<Field label="Category" value={ch.category} onChangeText={(v) => setCh({ ...ch, category: v })} placeholder={ch.kind === 'credit' ? 'Credit Note' : 'e.g. Excursion'} />}
                  b={<Field label="Description" value={ch.description} onChangeText={(v) => setCh({ ...ch, description: v })} />} />
                <Button title={ch.kind === 'credit' ? 'Apply credit' : 'Add charge'} icon="checkmark" disabled={!Number(ch.amount)} onPress={async () => {
                  const cls = (d.classes || []).find((c: any) => String(c.id) === String(ch.class_id))?.name || 'every class';
                  if (!(await confirm(ch.kind === 'credit' ? 'Apply this credit?' : 'Add this charge?', `${naira(Number(ch.amount))} for every student in ${cls} this term.`, 'Apply'))) return;
                  const r = await run(B + '/billing-tools/bulk-charge', { ...ch, term_id: d.term_id }); if (r) setCh({ ...ch, amount: '', description: '' });
                }} />
              </View>
              <Text style={s.section}>Late payment penalty</Text>
              <View style={s.card}>
                <Text style={{ color: C.muted, marginBottom: 8 }}>Added once per student who still owes this term — running it again never charges twice.</Text>
                <ChoiceChips items={[{ value: 'fixed', label: 'Fixed amount' }, { value: 'percent', label: '% of balance' }, { value: 'installment', label: 'Behind on instalments' }]} value={pen.ptype} onChange={(v) => setPen({ ...pen, ptype: v || 'fixed' })} />
                <Field label={pen.ptype === 'percent' ? 'Percent of what they owe' : 'Amount (₦)'} value={pen.value} keyboardType="decimal-pad" onChangeText={(v) => setPen({ ...pen, value: num(v) })} />
                <Button title="Apply penalty" icon="alert-circle-outline" kind="soft" disabled={!Number(pen.value)} onPress={async () => {
                  if (await confirm('Apply the penalty?', 'Every student who still owes this term is charged.', 'Apply')) run(B + '/billing-tools/penalties', { ...pen, term_id: d.term_id });
                }} />
              </View>
            </>
          ) : null}
          <Panel icon="list-outline" title="Charges and credits this term" sub={d.charges?.length ? `Latest ${d.charges.length}` : undefined}>
            {!d.charges?.length ? <Text style={{ color: C.muted }}>None yet.</Text> : d.charges.map((c: any, i: number) => (
              <Line key={c.id} first={!i} title={`${c.student} · ${c.description || c.category}`} sub={[c.category, c.date, c.by && `by ${c.by}`].filter(Boolean).join(' · ')}
                right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <Text style={{ fontWeight: '700', color: tfg(c.kind === 'credit' ? C.good : C.ink), marginRight: 6 }}>{c.kind === 'credit' ? '−' : '+'}{naira(c.amount)}</Text>
                  {canWrite(d, 'billing_tools_delete') ? <Pressable accessibilityLabel="Remove" hitSlop={8} onPress={async () => { if (await confirm('Remove this?', `${c.student}: ${naira(c.amount)}`, 'Remove')) run(`${B}/billing-tools/charge/${c.id}/remove`, {}); }}>
                    <Icon name="close-circle-outline" size={20} color={C.faint} /></Pressable> : null}
                </View>} />
            ))}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

export function FinInstallmentsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/installments');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [rows, setRows] = useState<any[]>([]);
  useEffect(() => { if (d) setRows((d.plan_rows || []).map((r: any) => ({ label: r.label || '', due: r.due || '', percent: r.percent === '' || r.percent == null ? '' : String(r.percent) }))); }, [d]);
  const total = rows.reduce((a, r) => a + (Number(r.percent) || 0), 0);
  const w = canWrite(d, 'installments_edit');
  const setRow = (i: number, k: string, v: string) => setRows(rows.map((r, j) => (j === i ? { ...r, [k]: v } : r)));
  return (
    <PageView p={p} footer={() => d && w ? (
      <SaveBar text={`${Math.round(total * 100) / 100}% scheduled`} sub={total > 100 ? 'More than 100% — fix before saving' : d.class_id ? 'For this class only' : 'For every class this term'}>
        <Button title="Save" icon="checkmark" disabled={total > 100.5} onPress={() => run(B + '/installments/save', { term_id: d.term_id, class_id: d.class_id, label: rows.map((r) => r.label), due: rows.map((r) => r.due), percent: rows.map((r) => r.percent) })} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Instalment plans" sub="Let families pay in parts, by set dates"
          right={<ActionMenu items={[
            canWrite(d, 'defaulters_notify') && { icon: 'notifications-outline', label: 'Alert admins about who is behind', onPress: () => run(B + '/installments/notify-overdue', { term_id: d.term_id }) },
            canWrite(d, 'installments_delete') && d.total_pct > 0 && { icon: 'trash-outline', label: 'Clear this plan', danger: true, onPress: async () => { if (await confirm('Clear this plan?', 'The instalment dates are removed.', 'Clear')) run(B + '/installments/clear', { term_id: d.term_id, class_id: d.class_id }); } },
          ]} />} />
        <FinNav navigation={navigation} here="installments" nav={d.nav} />
        {banner}
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <View style={{ flex: 1.3 }}><TermPick d={d} go={p.go} /></View>
          <Select style={{ flex: 1 }} label="Class" value={d.class_id} blank="All classes" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} />
        </View>
        <Text style={{ color: C.muted, marginBottom: 8 }}>{d.class_id ? "This class's own plan replaces the term-wide plan." : 'The term-wide plan applies to every class without its own.'}</Text>
        {rows.map((r, i) => (
          <View key={i} style={s.card}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 4 }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>Instalment {i + 1}</Text>
              {w && rows.length > 1 ? <Pressable accessibilityLabel={`Remove instalment ${i + 1}`} hitSlop={8} onPress={() => setRows(rows.filter((_, j) => j !== i))}><Icon name="close" size={20} color={C.faint} /></Pressable> : null}
            </View>
            <F2 a={<Field label="Name" value={r.label} editable={w} onChangeText={(v) => setRow(i, 'label', v)} placeholder={i ? 'e.g. Balance' : 'e.g. First part'} />}
              b={<Field label="% of fees" value={r.percent} editable={w} keyboardType="decimal-pad" onChangeText={(v) => setRow(i, 'percent', num(v))} />} />
            <DateParts label="Due by" value={r.due} onChange={(v) => setRow(i, 'due', v)} toYear={new Date().getFullYear() + 1} fromYear={new Date().getFullYear() - 1} />
          </View>
        ))}
        {w ? <Button title="Add an instalment" icon="add" kind="soft" onPress={() => setRows([...rows, { label: '', due: '', percent: '' }])} style={{ marginBottom: 12 }} /> : null}
        {d.roster?.length ? (
          <Panel icon="people-outline" title="How families are doing" sub={`${d.roster.filter((r: any) => !r.on_track).length} behind`}>
            {[...d.roster].sort((a: any, b: any) => b.behind - a.behind).map((r: any, i: number) => (
              <Line key={r.sid} first={!i} title={r.name} sub={`${r.sid} · paid ${n0(r.paid)} of ${n0(r.payable)} · next due ${r.next_due}`}
                right={r.on_track ? <Pill text="On track" tint="green" /> : <Text style={{ color: C.bad, fontWeight: '700' }}>{n0(r.behind)} behind</Text>} />
            ))}
          </Panel>
        ) : null}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Search ───────────────────────── */

export function FinSearchScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/search');
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const timer = useRef<any>(null);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  return (
    <PageView p={p}>{() => {
      const r = d.results || {};
      return (
        <>
          <Head title="Search finance" sub={d.q ? `${d.total} result${d.total === 1 ? '' : 's'}` : 'Students, receipts, expenses and charges'} />
          <FinNav navigation={navigation} here="search" nav={d.nav} />
          <Search value={q ?? d.q ?? ''} onChange={onQ} placeholder="Name, receipt number, reference, payee…" />
          {r.students?.length ? (
            <Panel icon="people-outline" title="Students">
              {r.students.map((x: any, i: number) => <Line key={x.sid} first={!i} lead={<Avatar name={x.name} size={34} />} title={x.name} sub={x.sid} onPress={() => navigation.navigate('FinRecord', { url: x.url })} />)}
            </Panel>
          ) : null}
          {r.payments?.length ? (
            <Panel icon="receipt-outline" title="Payments">
              {r.payments.map((x: any, i: number) => (
                <Line key={x.id ?? i} first={!i} title={`${x.student || x.name || ''} · ${naira(x.amount)}`} sub={[x.receipt_no, x.date, x.method, x.reference].filter(Boolean).join(' · ')}
                  onPress={x.receipt_url ? () => printPage(x.receipt_url, 'Receipt') : undefined} />
              ))}
            </Panel>
          ) : null}
          {r.expenses?.length ? (
            <Panel icon="cart-outline" title="Expenses">
              {r.expenses.map((x: any, i: number) => <Line key={x.id ?? i} first={!i} title={`${x.description} · ${naira(x.amount)}`} sub={[x.date, x.category, x.payee].filter(Boolean).join(' · ')} />)}
            </Panel>
          ) : null}
          {r.charges?.length ? (
            <Panel icon="pricetag-outline" title="Charges and credits">
              {r.charges.map((x: any, i: number) => <Line key={x.id ?? i} first={!i} title={`${x.student || ''} · ${naira(x.amount)}`} sub={[x.kind, x.category, x.description].filter(Boolean).join(' · ')} />)}
            </Panel>
          ) : null}
          {d.q && !d.total ? <Blank icon="search-outline" title="Nothing found" text="Try part of a name or a receipt number." /> : null}
        </>
      );
    }}</PageView>
  );
}
