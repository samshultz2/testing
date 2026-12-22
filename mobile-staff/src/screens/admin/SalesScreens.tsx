import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Pressable, ScrollView, TextInput, View } from 'react-native';
import { afterTouch } from '../../touch';
import { confirm } from '../../confirm';
import { api } from '../../api';
import { act, actJson, canWrite, download, printPage, upload, useSite, withQuery } from '../../site';
import * as ImagePicker from 'expo-image-picker';
import { cameraAllowed } from '../../camera';
import { ActionMenu, Blank, Check, Head, Meter, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero, LIST_CARD, GroupHead, IconDot, LetterTile, PayDot } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, IconName, naira, s, Text } from '../../ui';
import { HBars, LineChart, Panel, StackBar, Table } from '../results/charts';
import { ChoiceChips, DateParts } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { groupBy, Line, Pill, useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';
import { scanCode } from '../../native';

/* Sales & inventory: the shop dashboard, ringing up a sale, products and
 * stock (restock, adjust, labels), sales history and analytics, stock
 * movements, suppliers and purchase orders, promo codes, stock counts,
 * reports, and the fixed-asset register (loans, maintenance, audits) — the
 * website's Sales section, screen for screen. */

const B = '/sales';
const n0 = (v: any) => naira(Math.round(Number(v) || 0));
const num = (v: string) => v.replace(/[^\d.]/g, '');
const int = (v: string) => v.replace(/\D/g, '');
const yr = new Date().getFullYear();
const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#0ea5e9', '#ec4899', '#94a3b8', '#14b8a6', '#a855f7'];

const NAV: [string, string, string, IconName, string?][] = [
  ['dashboard', 'Overview', 'SalesHome', 'grid-outline'],
  ['new_sale', 'Sell', 'SalesNew', 'cart-outline', 'pos_sell'],
  ['products', 'Products', 'SalesProducts', 'cube-outline', 'catalogue_view'],
  ['history', 'History', 'SalesHistory', 'receipt-outline', 'reports_view'],
  ['analytics', 'Analytics', 'SalesAnalytics', 'stats-chart-outline', 'reports_view'],
  ['movements', 'Stock moves', 'SalesMovements', 'swap-vertical-outline', 'stock_view'],
  ['purchases', 'Purchases', 'SalesPurchases', 'document-text-outline', 'purchasing_view'],
  ['suppliers', 'Suppliers', 'SalesSuppliers', 'business-outline', 'purchasing_view'],
  ['promos', 'Promo codes', 'SalesPromos', 'pricetag-outline', 'promos_view'],
  ['audits', 'Stock counts', 'SalesCounts', 'clipboard-outline', 'counts_view'],
  ['batches', 'Batches', 'SalesBatches', 'layers-outline', 'stock_view'],
  ['reports', 'Reports', 'SalesReports', 'bar-chart-outline', 'reports_view'],
  ['assets', 'Assets', 'SalesAssets', 'desktop-outline', 'assets_view'],
];

const canSee = (d: any, sub?: string) => {
  const subs = d?.perms?.subs;
  if (!sub || !subs || !subs[sub]) return true;
  return subs[sub].level && subs[sub].level !== 'none';
};

function SalesNav({ navigation, here, d }: { navigation: any; here: string; d: any }) {
  const urls = d?.salesnav || {};
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, marginHorizontal: -16 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 6 }}>
      {NAV.filter(([k, , , , sub]) => canSee(d, sub) && (!d?.salesnav || urls[k])).map(([k, label, screen, icon]) => {
        const on = k === here;
        return (
          <Pressable key={k} accessibilityRole="tab" accessibilityState={{ selected: on }}
            onPress={() => { if (!on) navigation.navigate(screen, { url: urls[k] }); }}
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

/** From / To dates that re-open the page once a whole date is chosen. */
function Range({ from, to, go }: { from: string; to: string; go: (x: any) => void }) {
  const ok = (v: string) => !v || /^\d{4}-\d{2}-\d{2}$/.test(v);
  return (
    <>
      <DateParts label="From" value={from || ''} onChange={(v) => { if (ok(v)) go({ from: v }); }} fromYear={yr - 4} toYear={yr} />
      <DateParts label="To" value={to || ''} onChange={(v) => { if (ok(v)) go({ to: v }); }} fromYear={yr - 4} toYear={yr} />
    </>
  );
}

const receipt = (url: string) => printPage(url, 'Receipt');

/* ───────────────────────── Dashboard ───────────────────────── */

export function SalesHomeScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Sales & stock" sub={`${d.product_count} products · stock worth ${n0(d.inventory_value)}`}
          right={<ActionMenu items={[
            canWrite(d, 'pos_sell') && { icon: 'cart-outline', label: 'New sale', onPress: () => navigation.navigate('SalesNew', { url: d.urls.new_sale }) },
            canWrite(d, 'catalogue_create') && { icon: 'add-circle-outline', label: 'Add a product', onPress: () => navigation.navigate('SalesProducts', { url: d.urls.products, add: 1 }) },
            canSee(d, 'purchasing_view') && { icon: 'document-text-outline', label: 'Purchase orders', onPress: () => navigation.navigate('SalesPurchases', { url: d.urls.purchases }) },
          ]} />} />
        <SalesNav navigation={navigation} here="dashboard" d={d} />
        <KeyHero kicker="Sold today" value={n0(d.today_total)} sub={`${d.today_count} sale${d.today_count === 1 ? '' : 's'}`}
          chips={[[n0(d.week_total), 'this week'], [n0(d.month_total), 'this month']]} />
        <Tiles items={[
          { label: 'This month', value: n0(d.month_total) },
          { label: 'Profit this month', value: n0(d.month_profit), tone: (d.month_profit || 0) >= 0 ? 'good' : 'bad' },
          { label: 'Low on stock', value: d.low_stock?.length || 0, tone: d.low_stock?.length ? 'mid' : 'good' },
          { label: 'Out of stock', value: d.out_of_stock_count || 0, tone: d.out_of_stock_count ? 'bad' : 'good' },
          d.awaiting_delivery ? { label: 'Orders awaiting delivery', value: d.awaiting_delivery } : null,
          d.supplier_payables ? { label: 'Owed to suppliers', value: n0(d.supplier_payables), tone: 'mid' } : null,
          d.expiring_soon ? { label: 'Expiring soon', value: d.expiring_soon, tone: 'mid' } : null,
        ]} />
        {canWrite(d, 'pos_sell') ? <Button title="New sale" icon="cart" onPress={() => navigation.navigate('SalesNew', { url: d.urls.new_sale })} style={{ marginBottom: 12 }} /> : null}
        {d.trend?.some((x: any) => x.revenue) ? (
          <Panel icon="trending-up-outline" title="Last 30 days">
            <LineChart labels={d.trend.map((x: any) => x.label)} series={[{ values: d.trend.map((x: any) => x.revenue), color: tfg('#22c55e') }]} />
          </Panel>
        ) : null}
        {d.low_stock?.length ? (
          <Panel icon="alert-circle-outline" title="Running low" tone="warn"
            right={<Pressable onPress={() => navigation.navigate('SalesProducts', { url: withQuery(d.urls.products, { stock: 'low' }) })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
            {d.low_stock.map((x: any, i: number) => (
              <Line key={x.name} first={!i} lead={<LetterTile text={x.name} by={x.category} size={40} />} title={x.name} sub={`${x.category} · reorder at ${x.reorder_level}`}
                right={<Pill text={`${x.stock_qty} left`} tint={x.stock_qty ? 'amber' : 'rose'} />} />
            ))}
          </Panel>
        ) : null}
        {d.top_products?.length ? (
          <Panel icon="trophy-outline" title="Best sellers this month">
            <HBars rows={d.top_products} max="auto" label={(r: any) => r.name} value={(r: any) => r.revenue} sub={(r: any) => `${n0(r.revenue)} · ${r.units} sold`} />
          </Panel>
        ) : null}
        {d.by_method?.length ? (
          <Panel icon="card-outline" title="How buyers paid">
            <StackBar parts={d.by_method.map((m: any, i: number) => ({ label: `${m.label} ${n0(m.revenue)}`, value: m.revenue, color: tfg(COLORS[i % COLORS.length]) }))} />
          </Panel>
        ) : null}
        {d.by_category?.length ? (
          <Panel icon="pricetags-outline" title="By category">
            <HBars rows={d.by_category} max="auto" label={(r: any) => r.label} value={(r: any) => r.revenue} sub={(r: any) => n0(r.revenue)} />
          </Panel>
        ) : null}
        <Panel icon="time-outline" title="Latest sales"
          right={canSee(d, 'reports_view') ? <Pressable onPress={() => navigation.navigate('SalesHistory', { url: d.urls.history })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable> : undefined}>
          {!d.recent?.length ? <Text style={{ color: C.muted }}>No sales yet.</Text> : d.recent.map((x: any, i: number) => (
            <Line key={x.id} first={!i} lead={<PayDot method={x.payment_method} />} title={x.buyer || 'Walk-in'}
              sub={`${x.when} · ${x.payment_method} · ${x.receipt_no} · ${x.item_count} item${x.item_count === 1 ? '' : 's'}`}
              onPress={() => receipt(x.receipt_url)} right={<Text style={{ fontWeight: '700', color: C.ink }}>{naira(x.total)}</Text>} />
          ))}
        </Panel>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── New sale (till) ───────────────────────── */

const TIER: Record<string, string> = { Student: 'student_price', Staff: 'staff_price', Parent: 'parent_price' };
const priceFor = (p: any, type: string) => {
  const t = TIER[type];
  return t && p[t] != null && p[t] !== '' ? Number(p[t]) : Number(p.unit_price) || 0;
};

export function SalesNewScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/new');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [q, setQ] = useState('');
  const [cart, setCart] = useState<Record<number, number>>({});
  const [type, setType] = useState('Walk-in');
  const [name, setName] = useState('');
  const [cls, setCls] = useState<any>('');
  const [arm, setArm] = useState<any>('');
  const [sq, setSq] = useState('');
  const [hits, setHits] = useState<any[]>([]);
  const [student, setStudent] = useState<any>(null);
  const [method, setMethod] = useState('Cash');
  const [promo, setPromo] = useState('');
  const [promoOk, setPromoOk] = useState<any>(null);
  const [manual, setManual] = useState('');
  const [paid, setPaid] = useState('');
  const [notes, setNotes] = useState('');
  const [checkout, setCheckout] = useState(false);
  const [busy, setBusy] = useState(false);
  const [done, setDone] = useState<any>(null);
  const timer = useRef<any>(null);

  const products: any[] = d?.products || [];
  const lines = products.filter((x) => cart[x.id]).map((x) => ({ ...x, qty: cart[x.id], price: priceFor(x, type) }));
  const subtotal = Math.round(lines.reduce((a, l) => a + l.price * l.qty, 0) * 100) / 100;
  const discount = Math.min(subtotal, (promoOk?.discount || 0) + (Number(manual) || 0));
  const total = Math.round((subtotal - discount) * 100) / 100;
  const items = lines.reduce((a, l) => a + l.qty, 0);

  const add = (x: any, n = 1) => setCart((c) => {
    const v = Math.max(0, Math.min((c[x.id] || 0) + n, x.stock_qty));
    const o = { ...c }; if (v) o[x.id] = v; else delete o[x.id];
    return o;
  });
  const findStudent = (v: string, c = cls, a = arm) => {
    setSq(v); clearTimeout(timer.current);
    if (!c) { setHits([]); return; }
    timer.current = setTimeout(async () => {
      try { const r: any = await api.site(withQuery(d.student_search_url, { class_id: c, arm_id: a, q: v })); setHits(r.students || []); } catch { setHits([]); }
    }, 300);
  };
  const checkPromo = async () => {
    try {
      const r: any = await api.site(withQuery(d.promo_check_url, { code: promo.trim(), subtotal }));
      if (r.ok) { setPromoOk(r); } else { setPromoOk(null); notify('error', r.error || 'That code cannot be used.'); }
    } catch (e: any) { setPromoOk(null); notify('error', e?.message || 'That code cannot be used.'); }
  };
  useEffect(() => { if (promoOk) checkPromo(); }, [subtotal]);   // keep a % discount in step with the cart

  const sell = async () => {
    setBusy(true);
    const ids = lines.map((l) => l.id), qty = lines.map((l) => l.qty);
    const r = await act(d.submit_url, {
      product_id: ids, quantity: qty, customer_type: student ? 'Student' : type, student_id: student?.id,
      customer_name: student ? '' : name, payment_method: method, promo_code: promoOk ? promo.trim() : '',
      discount_amount: manual || '', amount_paid: paid || '', notes,
    });
    setBusy(false);
    if (!r.ok) { notify('error', r.error); return; }
    setCheckout(false);
    setDone({ message: r.message, receipt: r.redirect, total });
    setCart({}); setPromo(''); setPromoOk(null); setManual(''); setPaid(''); setNotes(''); setStudent(null); setName('');
    p.refresh();
  };

  return (
    <PageView p={p} footer={items ? () => (
      <SaveBar text={`${items} item${items === 1 ? '' : 's'} · ${naira(total)}`} sub={discount ? `${naira(discount)} off` : undefined}>
        <Button title="Checkout" icon="arrow-forward" onPress={() => setCheckout(true)} />
      </SaveBar>
    ) : undefined}>{() => {
      const shown = q.trim() ? products.filter((x) => `${x.name} ${x.sku} ${x.barcode} ${x.category}`.toLowerCase().includes(q.trim().toLowerCase())) : products;
      return (
        <>
          <Head title="New sale" sub={`${products.length} product${products.length === 1 ? '' : 's'} in stock`} />
          <SalesNav navigation={navigation} here="new_sale" d={d} />
          {banner}
          {done ? (
            <View style={[LIST_CARD, { padding: 16, paddingVertical: 16 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ width: 44, height: 44, borderRadius: 22, backgroundColor: tbg('#dcfce7'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}><Icon name="checkmark" size={24} color={tfg('#15803d')} /></View>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontFamily: F.head, fontSize: 18 }}>{naira(done.total)}</Text>
                  <Text style={{ color: C.muted }}>{done.message}</Text>
                </View>
              </View>
              <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
                {done.receipt ? <Button title="Print receipt" icon="print-outline" kind="soft" style={{ flex: 1 }} onPress={() => receipt(done.receipt)} /> : null}
                <Button title="Next sale" icon="add" kind="ghost" style={{ flex: 1 }} onPress={() => setDone(null)} />
              </View>
            </View>
          ) : null}
          <Search value={q} onChange={setQ} placeholder="Product name, SKU or barcode" scan="barcode" />
          {!products.length ? <Blank icon="cube-outline" title="Nothing in stock" text="Add products or restock to start selling." /> : (
            <>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginHorizontal: -5 }}>
                {shown.map((x: any) => {
                  const n = cart[x.id] || 0;
                  return (
                    <View key={x.id} style={{ width: '50%', padding: 5 }}>
                      <Pressable onPress={() => add(x)} accessibilityLabel={`Add ${x.name}`}
                        style={({ pressed }) => [LIST_CARD, { marginBottom: 0, padding: 12, paddingVertical: 12, minHeight: 168 },
                          n ? { borderWidth: 2, borderColor: C.brand } : null, pressed && { opacity: 0.85 }]}>
                        <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
                          <LetterTile text={x.name} by={x.category} size={42} />
                          <View style={{ flex: 1 }} />
                          {n ? <View style={{ minWidth: 26, height: 26, borderRadius: 13, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 6 }}>
                            <Text style={{ color: '#fff', fontFamily: F.bold, fontSize: 13 }}>{n}</Text></View> : null}
                        </View>
                        <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 14.5, marginTop: 10, minHeight: 38 }} numberOfLines={2}>{x.name}</Text>
                        <Text style={{ color: C.ink, fontFamily: F.head, fontSize: 16, marginTop: 2 }}>{naira(priceFor(x, student ? 'Student' : type))}</Text>
                        <Text style={{ color: x.stock_qty <= (x.reorder_level || 0) ? tfg('#b45309') : C.muted, fontSize: 12 }}>{x.stock_qty} in stock</Text>
                        {n ? (
                          <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 8, backgroundColor: C.bg, borderRadius: 99 }}>
                            <Pressable accessibilityLabel={`One less ${x.name}`} hitSlop={6} onPress={() => add(x, -1)} style={{ padding: 6 }}><Icon name="remove" size={20} color={C.brand} /></Pressable>
                            <TextInput value={String(n)} keyboardType="number-pad" accessibilityLabel={`Quantity of ${x.name}`}
                              onChangeText={(v) => add(x, (Number(int(v)) || 0) - n)}
                              style={{ width: 40, textAlign: 'center', fontWeight: '700', fontSize: 15, color: C.ink, paddingVertical: 2 }} />
                            <Pressable accessibilityLabel={`One more ${x.name}`} hitSlop={6} disabled={n >= x.stock_qty} onPress={() => add(x, 1)} style={{ padding: 6, opacity: n >= x.stock_qty ? 0.35 : 1 }}><Icon name="add" size={20} color={C.brand} /></Pressable>
                          </View>
                        ) : (
                          <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'center', marginTop: 8, paddingVertical: 7, borderRadius: 99, backgroundColor: C.soft }}>
                            <Icon name="add" size={16} color={C.brand} /><Text style={{ color: C.brand, fontFamily: F.bold, marginLeft: 4 }}>Add</Text>
                          </View>
                        )}
                      </Pressable>
                    </View>
                  );
                })}
              </View>
              {!shown.length ? <Text style={{ color: C.muted, paddingVertical: 10, textAlign: 'center' }}>Nothing matches.</Text> : null}
              <View style={{ height: 12 }} />
            </>
          )}
          <Sheet open={checkout} title="Checkout" onClose={() => setCheckout(false)}>
            {lines.map((l) => (
              <View key={l.id} style={{ flexDirection: 'row', paddingVertical: 4 }}>
                <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{l.qty} × {l.name}</Text>
                <Text style={{ color: C.ink, fontWeight: '600' }}>{naira(priceFor(l, student ? 'Student' : type) * l.qty)}</Text>
              </View>
            ))}
            <View style={{ height: 1, backgroundColor: C.line, marginVertical: 8 }} />
            <Text style={s.label}>Buyer</Text>
            <ChoiceChips items={(d.customer_types || []).map((t: string) => ({ value: t, label: t }))} value={student ? 'Student' : type}
              onChange={(v) => { setType(v || 'Walk-in'); if (v !== 'Student') setStudent(null); }} />
            {(student || type === 'Student') ? (
              student ? (
                <View style={[s.inputWrap, { backgroundColor: C.soft, borderColor: C.soft, marginBottom: 12 }]}>
                  <Icon name="person" size={18} color={C.brand} style={{ marginRight: 8 }} />
                  <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{student.label}</Text>
                  <Pressable accessibilityLabel="Change student" onPress={() => setStudent(null)} hitSlop={8}><Icon name="close-circle" size={20} color={C.muted} /></Pressable>
                </View>
              ) : (
                <>
                  <F2 a={<Select label="Class" value={cls} placeholder="Class" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => { setCls(v); findStudent(sq, v, arm); }} />}
                    b={<Select label="Arm" value={arm} blank="Any" options={(d.arms || []).map((a: any) => ({ value: a.id, label: a.name }))} onChange={(v) => { setArm(v); findStudent(sq, cls, v); }} />} />
                  {cls ? <Field label="Student" value={sq} onChangeText={(v) => findStudent(v)} placeholder="Name or ID (or pick below)" /> : null}
                  {hits.slice(0, 10).map((h: any, i: number) => <Line key={h.id} first={!i} title={h.label} onPress={() => { setStudent(h); setHits([]); }} />)}
                </>
              )
            ) : (
              <Field label="Name (optional)" value={name} onChangeText={setName} placeholder="e.g. Mrs Bello" />
            )}
            <Text style={s.label}>Paid by</Text>
            <ChoiceChips items={(d.methods || []).map((m: string) => ({ value: m, label: m }))} value={method} onChange={(v) => setMethod(v || 'Cash')} />
            <F2 a={<Field label="Promo code" value={promo} autoCapitalize="characters" onChangeText={(v) => { setPromo(v); setPromoOk(null); }} />}
              b={<Button title={promoOk ? `−${naira(promoOk.discount)}` : 'Apply'} icon={promoOk ? 'checkmark' : 'pricetag-outline'} kind="soft" disabled={!promo.trim()} style={{ marginTop: 22 }} onPress={checkPromo} />} />
            <F2 a={<Field label="Extra discount (₦)" value={manual} keyboardType="decimal-pad" onChangeText={(v) => setManual(num(v))} />}
              b={<Field label="Amount paid (₦)" value={paid} keyboardType="decimal-pad" placeholder={String(total)} onChangeText={(v) => setPaid(num(v))} />} />
            {paid && Number(paid) > total ? <Text style={{ color: tfg('#059669'), fontWeight: '700', marginBottom: 8 }}>Change: {naira(Number(paid) - total)}</Text> : null}
            {paid && Number(paid) < total ? <Text style={{ color: tfg('#b45309'), fontWeight: '700', marginBottom: 8 }}>Still owed: {naira(total - Number(paid))}</Text> : null}
            <Field label="Note (optional)" value={notes} onChangeText={setNotes} />
            <View style={{ flexDirection: 'row', marginVertical: 8 }}>
              <Text style={{ flex: 1, fontFamily: F.head, fontSize: 18, color: C.ink }}>Total</Text>
              <Text style={{ fontFamily: F.head, fontSize: 18, color: C.ink }}>{naira(total)}</Text>
            </View>
            <Button title="Complete sale" icon="checkmark-circle" busy={busy} disabled={!lines.length || (type === 'Student' && !student)} onPress={sell} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Products ───────────────────────── */

const PRODUCT_FIELDS = ['name', 'category', 'sku', 'barcode', 'brand', 'description', 'unit_price', 'cost_price', 'student_price', 'staff_price',
  'parent_price', 'wholesale_price', 'reorder_level', 'reorder_qty', 'max_stock', 'unit', 'pack_size', 'storage_location', 'preferred_supplier', 'expiry_date'];
const blankProduct = (d: any) => ({ name: '', category: d.categories?.[0] || 'Other', unit_price: '', cost_price: '', stock_qty: '', reorder_level: '5', unit: 'Piece' });
const str = (v: any) => (v == null ? '' : String(v));

/** "Is it a book?" — fill a new product in from its ISBN/barcode or a photo
 *  (catalogues first, then the AI web search when the school has it on). */
function BookFill({ f, setF, d, onRestock }: { f: any; setF: (f: any) => void; d: any; onRestock: (x: any) => void }) {
  const [code, setCode] = useState('');
  const [look, setLook] = useState<any>(null);
  const fill = (r: any) => {
    const p = r.product || {};
    if (r.found) setF({ ...f, name: f.name?.trim() ? f.name : p.name, brand: f.brand || p.brand, description: f.description || p.description,
      category: (d.categories || []).includes(p.category) ? p.category : f.category, barcode: p.barcode || r.code || code });
    else setF({ ...f, barcode: r.code || code });
    setLook({ found: r.found, p: r.found ? p : null, existing: r.existing || [], aiUsed: r.ai_used, message: r.message, warning: r.warning });
  };
  const find = async (ai?: 'force', given?: string) => {
    setLook({ busy: ai === 'force' ? 'ai' : 'look' });
    try { fill(await api.site(withQuery(d.isbn_lookup_url, { isbn: given || code, ai }))); } catch (e: any) { setLook({ error: e?.message || 'Could not look that up.' }); }
  };
  const photo = async () => {
    if (!(await cameraAllowed('photograph the book'))) return;
    const r = await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    setLook({ busy: 'photo' });
    const res: any = await upload(d.book_photo_url, { uri: a.uri, name: a.fileName || 'book.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file }, {}, 'photo');
    if (res.ok) fill(res); else setLook({ error: res.error || 'Could not read that photo.' });
  };
  const p = look?.p;
  const short = code.replace(/\W/g, '').length < 8;
  return (
    <View style={[s.card, { padding: 12, marginBottom: 12, borderColor: C.brand, borderWidth: 1 }]}>
      <Text style={{ color: C.ink, fontWeight: '700', marginBottom: 6 }}>A book? Fill it in from the ISBN</Text>
      <F2 a={<Field label="ISBN or barcode" value={code} onChangeText={setCode} keyboardType="number-pad" />}
        b={<Button title="Look up" icon="search" kind="soft" busy={look?.busy === 'look'} disabled={!!look?.busy || short} style={{ marginTop: 22 }} onPress={() => find()} />} />
      <Button title="Scan the barcode" icon="barcode-outline" kind="ghost" disabled={!!look?.busy} style={{ marginBottom: 6 }}
        onPress={async () => { const c = await scanCode(undefined, { kind: 'barcode', title: 'Scan the book' }); if (c) { setCode(c); find(undefined, c); } }} />
      {d.book_ai ? (
        <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap' }}>
          <Button title={look?.busy === 'ai' ? 'Searching the web…' : 'Search the web with AI'} icon="globe-outline" kind="ghost" busy={look?.busy === 'ai'} disabled={!!look?.busy || short} onPress={() => find('force')} />
          <Button title={look?.busy === 'photo' ? 'Reading…' : 'Read from a photo'} icon="camera-outline" kind="ghost" busy={look?.busy === 'photo'} disabled={!!look?.busy} onPress={photo} />
        </View>
      ) : null}
      {look && !look.busy ? (
        <View style={{ marginTop: 6, gap: 4 }}>
          {look.warning ? <Text style={{ color: tfg('#b45309'), fontSize: 12.5 }}>{look.warning}</Text> : null}
          <Text style={{ color: tfg(look.error ? C.bad : look.found ? '#059669' : C.muted), fontSize: 12.5 }}>
            {look.error || (look.found ? `Filled in${(p?.sources || []).length ? ' from ' + p.sources.join(', ') : ''}.${p?.ai ? ' Found by the AI on the web — check it against the book.' : ''} Set your prices and save.`
              : `${look.message || 'Not in the online catalogues.'}${d.book_ai && !look.aiUsed ? ' Try the AI web search or a photo.' : ''} The barcode is kept — type the name.`)}</Text>
          {(look.existing || []).map((x: any) => (
            <View key={x.id} style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginTop: 4 }}>
              <Text style={{ flex: 1, color: C.ink, fontSize: 13 }}>Already stocked: <Text style={{ fontWeight: '700' }}>{x.name}</Text> ({x.stock_qty} in stock)</Text>
              {canWrite(d, 'stock_adjust') ? <Button title="Add stock" icon="add" kind="soft" onPress={() => onRestock(x)} /> : null}
            </View>
          ))}
        </View>
      ) : null}
    </View>
  );
}

function ProductForm({ f, setF, d, onSave, onRestock }: { f: any; setF: (f: any) => void; d: any; onSave: (f: any) => void; onRestock?: (x: any) => void }) {
  const [more, setMore] = useState(false);
  const set = (k: string, clean?: (v: string) => string) => (v: string) => setF({ ...f, [k]: clean ? clean(v) : v });
  return (
    <Sheet open={!!f} title={f?.id ? 'Edit product' : 'Add a product'} onClose={() => setF(null)}>
      {f ? (
        <>
          {!f.id && d.isbn_lookup_url ? <BookFill f={f} setF={setF} d={d} onRestock={(x) => { setF(null); onRestock?.(x); }} /> : null}
          <Field label="Name" value={f.name} onChangeText={set('name')} placeholder="e.g. Exercise book (40 leaves)" />
          <F2 a={<Select label="Category" value={f.category} options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={set('category')} />}
            b={<Select label="Unit" value={f.unit || 'Piece'} options={(d.units || []).map((c: string) => ({ value: c, label: c }))} onChange={set('unit')} />} />
          <F2 a={<Field label="Selling price (₦)" value={str(f.unit_price)} keyboardType="decimal-pad" onChangeText={set('unit_price', num)} />}
            b={<Field label="Cost price (₦)" value={str(f.cost_price)} keyboardType="decimal-pad" onChangeText={set('cost_price', num)} />} />
          <F2 a={!f.id ? <Field label="Opening stock" value={str(f.stock_qty)} keyboardType="number-pad" onChangeText={set('stock_qty', int)} />
              : <Field label="Barcode" value={str(f.barcode)} onChangeText={set('barcode')} />}
            b={<Field label="Reorder at" value={str(f.reorder_level)} keyboardType="number-pad" onChangeText={set('reorder_level', int)} />} />
          <Pressable onPress={() => setMore(!more)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }}>
            <Text style={{ color: C.brand, fontWeight: '700', flex: 1 }}>{more ? 'Fewer details' : 'More (price tiers, SKU, supplier, expiry…)'}</Text>
            <Icon name={more ? 'chevron-up' : 'chevron-down'} size={18} color={C.brand} />
          </Pressable>
          {more ? (
            <>
              <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>Leave a tier price empty to charge the selling price.</Text>
              <F2 a={<Field label="Student price" value={str(f.student_price)} keyboardType="decimal-pad" onChangeText={set('student_price', num)} />}
                b={<Field label="Staff price" value={str(f.staff_price)} keyboardType="decimal-pad" onChangeText={set('staff_price', num)} />} />
              <F2 a={<Field label="Parent price" value={str(f.parent_price)} keyboardType="decimal-pad" onChangeText={set('parent_price', num)} />}
                b={<Field label="Wholesale price" value={str(f.wholesale_price)} keyboardType="decimal-pad" onChangeText={set('wholesale_price', num)} />} />
              <F2 a={<Field label="SKU" value={str(f.sku)} onChangeText={set('sku')} />} b={!f.id ? <Field label="Barcode" value={str(f.barcode)} onChangeText={set('barcode')} /> : <Field label="Brand" value={str(f.brand)} onChangeText={set('brand')} />} />
              {!f.id ? <Field label="Brand" value={str(f.brand)} onChangeText={set('brand')} /> : null}
              <F2 a={<Field label="Reorder quantity" value={str(f.reorder_qty)} keyboardType="number-pad" onChangeText={set('reorder_qty', int)} />}
                b={<Field label="Most to hold" value={str(f.max_stock)} keyboardType="number-pad" onChangeText={set('max_stock', int)} />} />
              <F2 a={<Field label="Pack size" value={str(f.pack_size)} keyboardType="number-pad" onChangeText={set('pack_size', int)} />}
                b={<Field label="Kept at" value={str(f.storage_location)} onChangeText={set('storage_location')} placeholder="e.g. Store room" />} />
              <Field label="Usual supplier" value={str(f.preferred_supplier)} onChangeText={set('preferred_supplier')} />
              <DateParts label="Expires (optional)" value={str(f.expiry_date)} onChange={set('expiry_date')} fromYear={yr - 1} toYear={yr + 6} />
              <Field label="Description" value={str(f.description)} onChangeText={set('description')} multiline />
            </>
          ) : null}
          <Button title={f.id ? 'Save changes' : 'Add product'} icon="checkmark" disabled={!f.name?.trim()} onPress={() => onSave(f)} />
        </>
      ) : null}
    </Sheet>
  );
}

export function SalesProductsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/products');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const [f, setF] = useState<any>(null);
  const [stock, setStock] = useState<any>(null);
  const [asset, setAsset] = useState<any>(null);
  const [pick, setPick] = useState<number[] | null>(null);
  const timer = useRef<any>(null);
  const opened = useRef(false);
  useEffect(() => {
    if (d && route.params?.add && !opened.current && canWrite(d, 'catalogue_create')) { opened.current = true; setF(blankProduct(d)); }
  }, [d, route.params?.add]);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  const save = async (x: any) => {
    const fields: Record<string, any> = {};
    PRODUCT_FIELDS.forEach((k) => { if (x[k] !== undefined) fields[k] = x[k] ?? ''; });
    if (!x.id) fields.stock_qty = x.stock_qty || '0';
    const r = await run(x.id ? x.edit_url : d.add_url, fields);
    if (r) setF(null);
  };
  const saveStock = async () => {
    const x = stock;
    let r;
    if (x.mode === 'in') r = await run(x.p.restock_url, { qty: x.qty, reason: x.reason, unit_cost: x.unit_cost, reference: x.reference, batch_no: x.batch_no });
    else if (x.mode === 'out') r = await run(x.p.adjust_url, { mode: 'move', direction: 'out', reason: x.reason, quantity: x.qty, note: x.note, reference: x.reference });
    else r = await run(x.p.adjust_url, { mode: 'count', counted: x.counted, note: x.note });
    if (r) setStock(null);
  };
  return (
    <PageView p={p}>{() => {
      const list = d.products || [];
      const value = list.reduce((a: number, x: any) => a + (x.stock_value || 0), 0);
      return (
        <>
          <Head title="Products" sub={`${list.length} · stock worth ${n0(value)}`}
            right={<ActionMenu items={[
              canWrite(d, 'catalogue_create') && { icon: 'add-circle-outline', label: 'Add a product', onPress: () => setF(blankProduct(d)) },
              canWrite(d, 'catalogue_labels') && { icon: 'barcode-outline', label: 'Print price labels', onPress: () => setPick([]) },
              canWrite(d, 'catalogue_labels') && { icon: 'qr-code-outline', label: 'Give products without one a barcode', onPress: async () => {
                if (await confirm('Make barcodes?', 'Every product without a barcode gets an internal one, so its label scans back to it.', 'Make barcodes')) run(d.generate_barcodes_url, {});
              } },
              canSee(d, 'stock_view') && { icon: 'swap-vertical-outline', label: 'Stock movements', onPress: () => navigation.navigate('SalesMovements', { url: d.urls.movements }) },
            ]} />} />
          <SalesNav navigation={navigation} here="products" d={d} />
          {banner}
          <Search value={q ?? d.q ?? ''} onChange={onQ} placeholder="Name, SKU or barcode" scan="barcode" />
          <Select label="Category" value={d.category} blank="All" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} />
          <Seg value={d.stock || ''} onChange={(v) => p.go({ stock: v })} options={[{ value: '', label: 'All' }, { value: 'low', label: 'Low' }, { value: 'out', label: 'Out' }]} />
          {!list.length ? (
            <Blank icon="cube-outline" title="No products" text={d.q || d.category || d.stock ? 'Nothing matches these filters.' : 'Add what the school shop sells.'}>
              {canWrite(d, 'catalogue_create') && !d.q ? <Button title="Add a product" icon="add" onPress={() => setF(blankProduct(d))} /> : null}
            </Blank>
          ) : (
            <View style={LIST_CARD}>
              {list.map((x: any, i: number) => (
                <Line key={x.id} first={!i} title={x.name} lead={<LetterTile text={x.name} by={x.category} size={42} />}
                  sub={[x.category, naira(x.unit_price), x.cost_price ? `cost ${naira(x.cost_price)}` : '', x.margin_pct != null ? `${Math.round(x.margin_pct)}% margin` : '', x.sku].filter(Boolean).join(' · ')}
                  right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ marginRight: 4 }}><Pill text={`${x.stock_qty} ${x.unit ? x.unit.toLowerCase() : ''}`.trim()} tint={x.out_of_stock ? 'rose' : x.low_stock ? 'amber' : 'green'} /></View>
                    <ActionMenu flat title={x.name} items={[
                      canWrite(d, 'stock_adjust') && { icon: 'arrow-down-circle-outline', label: 'Restock', onPress: () => setStock({ p: x, mode: 'in', qty: '', reason: d.in_reasons?.[0], unit_cost: str(x.cost_price), reference: '', batch_no: '' }) },
                      canWrite(d, 'stock_adjust') && { icon: 'arrow-up-circle-outline', label: 'Take out of stock', onPress: () => setStock({ p: x, mode: 'out', qty: '', reason: d.out_reasons?.[0], note: '', reference: '' }) },
                      canWrite(d, 'stock_adjust') && { icon: 'calculator-outline', label: 'Correct to a count', onPress: () => setStock({ p: x, mode: 'count', counted: String(x.stock_qty), note: '' }) },
                      canWrite(d, 'catalogue_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => setF({ ...x }) },
                      canWrite(d, 'catalogue_labels') && { icon: 'barcode-outline', label: 'Print its label', onPress: () => printPage(withQuery(d.labels_url, { ids: x.id }), 'Labels') },
                      canWrite(d, 'assets_create') && { icon: 'desktop-outline', label: 'Turn into a fixed asset', onPress: () => setAsset({ p: x, quantity: '1', asset_category: d.asset_categories?.[0], custodian: '' }) },
                    ]} />
                  </View>} />
              ))}
            </View>
          )}
          <ProductForm f={f} setF={setF} d={d} onSave={save} onRestock={(x) => setStock({ p: x, mode: 'in', qty: '', reason: d.in_reasons?.[0], unit_cost: '', reference: '', batch_no: '' })} />
          <Sheet open={!!stock} title={stock?.mode === 'in' ? 'Restock' : stock?.mode === 'out' ? 'Take out of stock' : 'Correct to a count'} onClose={() => setStock(null)}>
            {stock ? (
              <>
                <Text style={{ color: C.slate, marginBottom: 10 }}>{stock.p.name} — {stock.p.stock_qty} in stock now.</Text>
                {stock.mode === 'count' ? (
                  <Field label="Counted on the shelf" value={stock.counted} keyboardType="number-pad" onChangeText={(v) => setStock({ ...stock, counted: int(v) })} />
                ) : (
                  <>
                    <Field label="Quantity" value={stock.qty} keyboardType="number-pad" onChangeText={(v) => setStock({ ...stock, qty: int(v) })} />
                    <Select label="Reason" value={stock.reason} options={((stock.mode === 'in' ? d.in_reasons : d.out_reasons) || []).map((r: string) => ({ value: r, label: r }))} onChange={(v) => setStock({ ...stock, reason: v })} />
                  </>
                )}
                {stock.mode === 'in' ? (
                  <>
                    <F2 a={<Field label="Cost each (₦)" value={stock.unit_cost} keyboardType="decimal-pad" onChangeText={(v) => setStock({ ...stock, unit_cost: num(v) })} />}
                      b={<Field label="Batch no." value={stock.batch_no} onChangeText={(v) => setStock({ ...stock, batch_no: v })} />} />
                    <Field label="Reference (invoice, delivery note)" value={stock.reference} onChangeText={(v) => setStock({ ...stock, reference: v })} />
                  </>
                ) : (
                  <Field label="Note" value={stock.note} onChangeText={(v) => setStock({ ...stock, note: v })} />
                )}
                <Button title="Save" icon="checkmark" disabled={stock.mode === 'count' ? stock.counted === '' : !Number(stock.qty)} onPress={saveStock} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!asset} title="Turn into a fixed asset" onClose={() => setAsset(null)}>
            {asset ? (
              <>
                <Text style={{ color: C.slate, marginBottom: 10 }}>{asset.p.name} leaves stock and joins the asset register.</Text>
                <Field label="How many" value={asset.quantity} keyboardType="number-pad" onChangeText={(v) => setAsset({ ...asset, quantity: int(v) })} />
                <Select label="Asset category" value={asset.asset_category} options={(d.asset_categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => setAsset({ ...asset, asset_category: v })} />
                <Field label="In the care of" value={asset.custodian} onChangeText={(v) => setAsset({ ...asset, custodian: v })} />
                <Button title="Convert" icon="desktop-outline" disabled={!Number(asset.quantity)} onPress={async () => {
                  const r = await run(asset.p.convert_url, { quantity: asset.quantity, category: asset.asset_category, custodian: asset.custodian });
                  if (r) setAsset(null);
                }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!pick} title="Price labels" onClose={() => setPick(null)}>
            {pick ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>Choose products, or print every product in this list.</Text>
                {list.map((x: any) => (
                  <Check key={x.id} label={x.name} sub={naira(x.unit_price)} value={pick.includes(x.id)} onChange={(v) => setPick(v ? [...pick, x.id] : pick.filter((y) => y !== x.id))} />
                ))}
                <Button title={pick.length ? `Print ${pick.length} label${pick.length === 1 ? '' : 's'}` : 'Print all in this list'} icon="print-outline" onPress={() => {
                  const ids = pick.length ? pick : list.map((x: any) => x.id);
                  printPage(withQuery(d.labels_url, { ids }), 'Labels'); setPick(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── History ───────────────────────── */

export function SalesHistoryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/history');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const [filters, setFilters] = useState(false);
  const [open, setOpen] = useState<any>(null);
  const timer = useRef<any>(null);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  return (
    <PageView p={p}>{() => {
      const a = d.applied || {};
      const o = d.options || {};
      const list = d.sales || [];
      const sm = d.summary || {};
      const n = ['from', 'to', 'method', 'cashier', 'buyer_type', 'product_id', 'category'].filter((k) => a[k]).length;
      return (
        <>
          <Head title="Sales history" sub={`${sm.count ?? list.length} sales · ${naira(sm.revenue ?? d.total)}`}
            right={<ActionMenu items={[
              canWrite(d, 'reports_export') && { icon: 'download-outline', label: 'Export (Excel)', onPress: () => download(withQuery(d.export_url, a), 'Sales history') },
              { icon: 'stats-chart-outline', label: 'Analytics', onPress: () => navigation.navigate('SalesAnalytics', { url: d.urls.analytics }) },
            ]} />} />
          <SalesNav navigation={navigation} here="history" d={d} />
          <Search value={q ?? a.q ?? ''} onChange={onQ} placeholder="Receipt number or buyer" />
          <Pressable onPress={() => setFilters(true)} style={[s.inputWrap, { marginBottom: 12, backgroundColor: tbg('#fff') }]}>
            <Icon name="funnel-outline" size={18} color={C.brand} style={{ marginRight: 8 }} />
            <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{n ? `${n} filter${n === 1 ? '' : 's'} on` : 'Filter by date, method, cashier, product…'}</Text>
            {n ? <Pressable onPress={() => p.go({ from: '', to: '', method: '', cashier: '', buyer_type: '', product_id: '', category: '' })} hitSlop={8}><Text style={{ color: C.muted }}>Clear</Text></Pressable> : <Icon name="chevron-down" size={18} color={C.muted} />}
          </Pressable>
          <Tiles hero items={[{ label: 'Revenue', value: n0(sm.revenue) }, { label: 'Items sold', value: sm.units ?? 0 }]} />
          {!list.length ? <Blank icon="receipt-outline" title="No sales" text="Nothing matches these filters." /> : (
            <>{groupBy(list, (x: any) => (x.when || '').split(' ').slice(0, 3).join(' ') || '—').map(([day, rows]) => (
              <View key={day}>
              <GroupHead title={day} right={naira(rows.reduce((t: number, x: any) => t + (Number(x.total) || 0), 0))} />
            <View style={LIST_CARD}>
              {rows.map((x: any, i: number) => (
                <Line key={x.id} first={!i} lead={<PayDot method={x.payment_method} />} title={x.buyer || 'Walk-in'}
                  sub={[(x.when || '').split(' ').slice(3).join(' '), x.payment_method, x.receipt_no, x.class_arm, x.cashier ? `by ${x.cashier}` : ''].filter(Boolean).join(' · ')}
                  onPress={() => setOpen(x)}
                  right={<View style={{ alignItems: 'flex-end' }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{naira(x.total)}</Text>
                    {x.balance > 0 ? <Text style={{ color: tfg('#b45309'), fontSize: 12 }}>owes {naira(x.balance)}</Text> : null}
                  </View>} />
              ))}
            </View>
              </View>
            ))}</>
          )}
          <Sheet open={filters} title="Filter sales" onClose={() => setFilters(false)}>
            <Range from={a.from} to={a.to} go={p.go} />
            <F2 a={<Select label="Paid by" value={a.method} blank="Any" options={(o.methods || []).map((m: string) => ({ value: m, label: m }))} onChange={(v) => p.go({ method: v })} />}
              b={<Select label="Cashier" value={a.cashier} blank="Anyone" options={(o.cashiers || []).map((m: string) => ({ value: m, label: m }))} onChange={(v) => p.go({ cashier: v })} />} />
            <Select label="Buyer" value={a.buyer_type} blank="Anyone" options={['Student', 'Staff', 'Parent', 'Visitor', 'Walk-in'].map((m) => ({ value: m, label: m }))} onChange={(v) => p.go({ buyer_type: v })} />
            <Select label="Product" value={a.product_id} blank="Any" options={(o.products || []).map((m: any) => ({ value: m.id, label: m.name }))} onChange={(v) => p.go({ product_id: v })} />
            <Select label="Category" value={a.category} blank="Any" options={(o.categories || []).map((m: string) => ({ value: m, label: m }))} onChange={(v) => p.go({ category: v })} />
            <Button title="Done" onPress={() => setFilters(false)} />
          </Sheet>
          <Sheet open={!!open} title={open ? `${open.receipt_no} · ${naira(open.total)}` : ''} onClose={() => setOpen(null)}>
            {open ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>{[open.when, open.buyer, open.buyer_type, open.payment_method].filter(Boolean).join(' · ')}</Text>
                {(open.items || []).map((it: any, i: number) => (
                  <View key={i} style={{ flexDirection: 'row', paddingVertical: 5 }}>
                    <Text style={{ flex: 1, color: C.ink }}>{it.quantity} × {it.name}</Text>
                    <Text style={{ color: C.ink }}>{naira(it.line_total)}</Text>
                  </View>
                ))}
                <Text style={{ color: C.slate, marginTop: 8 }}>Paid {naira(open.amount_paid)}{open.balance > 0 ? ` · still owes ${naira(open.balance)}` : ''}</Text>
                <Button title="Print receipt" icon="print-outline" style={{ marginTop: 12 }} onPress={() => receipt(open.receipt_url)} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Analytics ───────────────────────── */

export function SalesAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/analytics');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const sm = d.summary || {};
      return (
        <>
          <Head title="Sales analytics" sub={`${d.from} to ${d.to}`} />
          <SalesNav navigation={navigation} here="analytics" d={d} />
          <View style={[s.card, { paddingBottom: 4 }]}>
            <Range from={d.from} to={d.to} go={p.go} />
            <Select label="One product" value={d.product_id ?? ''} blank="All products" options={(d.products || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ product_id: v })} />
          </View>
          <Tiles hero items={[
            { label: 'Revenue', value: n0(sm.revenue) }, { label: 'Profit', value: n0(sm.profit), tone: (sm.profit || 0) >= 0 ? 'good' : 'bad' },
            { label: 'Sales', value: sm.count ?? 0 }, { label: 'Average sale', value: n0(sm.avg_sale) }, { label: 'Items sold', value: sm.units ?? 0 },
          ]} />
          {d.trend?.length > 1 ? (
            <Panel icon="trending-up-outline" title="Revenue by day">
              <LineChart labels={d.trend.map((x: any) => x.label)} series={[{ values: d.trend.map((x: any) => x.revenue), color: tfg('#22c55e') }]} />
            </Panel>
          ) : null}
          {d.top_products?.length ? (
            <Panel icon="trophy-outline" title="Best sellers">
              <HBars rows={d.top_products} max="auto" label={(r: any) => r.name} value={(r: any) => r.revenue} sub={(r: any) => `${n0(r.revenue)} · ${r.units} sold`} />
            </Panel>
          ) : null}
          {d.by_category?.length ? (
            <Panel icon="pricetags-outline" title="By category">
              <HBars rows={d.by_category} max="auto" label={(r: any) => r.label} value={(r: any) => r.revenue} sub={(r: any) => `${n0(r.revenue)}${r.units != null ? ` · ${r.units} sold` : ''}`} />
            </Panel>
          ) : null}
          {d.by_method?.length ? (
            <Panel icon="card-outline" title="How buyers paid">
              <StackBar parts={d.by_method.map((m: any, i: number) => ({ label: `${m.label} ${n0(m.revenue)}`, value: m.revenue, color: tfg(COLORS[i % COLORS.length]) }))} />
            </Panel>
          ) : null}
          {d.by_cashier?.length ? (
            <Panel icon="person-outline" title="By cashier">
              <HBars rows={d.by_cashier} max="auto" label={(r: any) => r.label} value={(r: any) => r.revenue} sub={(r: any) => `${n0(r.revenue)} · ${r.count} sales`} />
            </Panel>
          ) : null}
          {!sm.count ? <Blank icon="stats-chart-outline" title="No sales in this period" text="Pick other dates." /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Stock movements ───────────────────────── */

export function SalesMovementsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/movements');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const a = d.applied || {};
      const o = d.options || {};
      const sm = d.summary || {};
      const list = d.movements || [];
      return (
        <>
          <Head title="Stock movements" sub={`${sm.count ?? list.length} · ${sm.total_in ?? 0} in · ${sm.total_out ?? 0} out`} />
          <SalesNav navigation={navigation} here="movements" d={d} />
          <Seg value={a.direction || ''} onChange={(v) => p.go({ direction: v })} options={[{ value: '', label: 'All' }, { value: 'in', label: 'In' }, { value: 'out', label: 'Out' }]} />
          <F2 a={<Select label="Product" value={a.product_id} blank="Any" options={(o.products || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ product_id: v })} />}
            b={<Select label="Reason" value={a.reason} blank="Any" options={(o.reasons || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ reason: v })} />} />
          {!list.length ? <Blank icon="swap-vertical-outline" title="No movements" text="Sales, restocks and adjustments show here." /> : (
            <View style={LIST_CARD}>
              {list.map((x: any, i: number) => (
                <Line key={x.id} first={!i}
                  lead={<Icon name={x.direction === 'in' ? 'arrow-down-circle' : 'arrow-up-circle'} size={26} color={tfg(x.direction === 'in' ? '#16a34a' : '#ea580c')} />}
                  title={x.product} sub={[x.when, x.reason, x.reference, x.by ? `by ${x.by}` : '', x.note].filter(Boolean).join(' · ')}
                  right={<View style={{ alignItems: 'flex-end' }}>
                    <Text style={{ fontWeight: '700', color: tfg(x.direction === 'in' ? '#16a34a' : '#ea580c') }}>{x.direction === 'in' ? '+' : '−'}{x.quantity}</Text>
                    <Text style={{ color: C.faint, fontSize: 12 }}>{x.qty_after} after</Text>
                  </View>} />
              ))}
            </View>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Suppliers ───────────────────────── */

const SUPPLIER_FIELDS = ['company_name', 'contact_person', 'phone', 'email', 'address', 'products_supplied', 'bank_details', 'tax_id', 'notes'];

function SupplierForm({ f, setF, onSave }: { f: any; setF: (f: any) => void; onSave: (f: any) => void }) {
  const set = (k: string) => (v: string) => setF({ ...f, [k]: v });
  return (
    <Sheet open={!!f} title={f?.id ? 'Edit supplier' : 'Add a supplier'} onClose={() => setF(null)}>
      {f ? (
        <>
          <Field label="Company" value={str(f.company_name)} onChangeText={set('company_name')} />
          <F2 a={<Field label="Contact person" value={str(f.contact_person)} onChangeText={set('contact_person')} />} b={<Field label="Phone" value={str(f.phone)} keyboardType="phone-pad" onChangeText={set('phone')} />} />
          <Field label="Email" value={str(f.email)} keyboardType="email-address" autoCapitalize="none" onChangeText={set('email')} />
          <Field label="Address" value={str(f.address)} onChangeText={set('address')} />
          <Field label="What they supply" value={str(f.products_supplied)} onChangeText={set('products_supplied')} />
          <F2 a={<Field label="Bank details" value={str(f.bank_details)} onChangeText={set('bank_details')} />} b={<Field label="Tax ID" value={str(f.tax_id)} onChangeText={set('tax_id')} />} />
          <Field label="Notes" value={str(f.notes)} onChangeText={set('notes')} multiline />
          <Button title="Save" icon="checkmark" disabled={!str(f.company_name).trim()} onPress={() => onSave(f)} />
        </>
      ) : null}
    </Sheet>
  );
}

export function SalesSuppliersScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/suppliers');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const save = async (x: any) => {
    const fields: any = {}; SUPPLIER_FIELDS.forEach((k) => { fields[k] = x[k] ?? ''; });
    if (await run(x.id ? x.edit_url : d.add_url, fields)) setF(null);
  };
  return (
    <PageView p={p}>{() => {
      const list = d.suppliers || [];
      return (
        <>
          <Head title="Suppliers" sub={`${list.length} supplier${list.length === 1 ? '' : 's'}`}
            right={canWrite(d, 'purchasing_create') ? <ActionMenu items={[{ icon: 'add-circle-outline', label: 'Add a supplier', onPress: () => setF({ company_name: '' }) }]} /> : undefined} />
          <SalesNav navigation={navigation} here="suppliers" d={d} />
          {banner}
          {!list.length ? (
            <Blank icon="business-outline" title="No suppliers" text="Add the companies you buy stock from.">
              {canWrite(d, 'purchasing_create') ? <Button title="Add a supplier" icon="add" onPress={() => setF({ company_name: '' })} /> : null}
            </Blank>
          ) : (
            <View style={LIST_CARD}>
              {list.map((x: any, i: number) => (
                <Line key={x.id} first={!i} lead={<LetterTile text={x.company_name} size={40} />} title={x.company_name} sub={[x.contact_person, x.phone, `${x.orders} order${x.orders === 1 ? '' : 's'}`].filter(Boolean).join(' · ')}
                  onPress={() => navigation.push('SalesSupplier', { url: x.url })}
                  right={x.outstanding > 0 ? <Pill text={`owe ${n0(x.outstanding)}`} tint="amber" /> : undefined} />
              ))}
            </View>
          )}
          <SupplierForm f={f} setF={setF} onSave={save} />
        </>
      );
    }}</PageView>
  );
}

export function SalesSupplierScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [pay, setPay] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const sp = d.supplier || {};
      const st = d.stats || {};
      return (
        <>
          <Head title={sp.company_name} sub={[sp.contact_person, sp.phone, sp.email].filter(Boolean).join(' · ')}
            right={<ActionMenu items={[
              canWrite(d, 'purchasing_edit') && { icon: 'create-outline', label: 'Edit supplier', onPress: () => setF({ ...sp }) },
              canWrite(d, 'purchasing_pay') && { icon: 'cash-outline', label: 'Record a payment', onPress: () => setPay({ amount: st.outstanding ? String(st.outstanding) : '', method: d.methods?.[0] || 'Cash', reference: '', note: '', po_id: '' }) },
              canWrite(d, 'purchasing_create') && { icon: 'document-text-outline', label: 'New purchase order', onPress: () => navigation.navigate('SalesPurchases', { url: d.urls.purchases, newFor: sp.id }) },
              canWrite(d, 'purchasing_edit') && sp.archive_url && { icon: 'archive-outline', label: 'Remove from supplier list', danger: true, onPress: async () => {
                if (!(await confirm(`Remove ${sp.company_name}?`, 'They come off the supplier list. Their orders and payments stay on record.', 'Remove'))) return;
                const r = await act(sp.archive_url, {});
                notify(r.ok ? 'success' : 'error', r.ok ? r.message || 'Supplier removed.' : r.error);
                if (r.ok) navigation.goBack();
              } },
            ]} />} />
          {banner}
          <Tiles hero items={[
            { label: 'Owed to them', value: n0(st.outstanding), tone: st.outstanding ? 'mid' : 'good' }, { label: 'Paid', value: n0(st.paid) },
            { label: 'Received', value: n0(st.received_value) }, { label: 'Orders', value: st.orders ?? 0, sub: `${n0(st.ordered_value)} ordered` },
          ]} />
          {[sp.address, sp.products_supplied, sp.bank_details, sp.tax_id && `Tax ID ${sp.tax_id}`, sp.notes].some(Boolean) ? (
            <View style={s.card}>
              {[['Address', sp.address], ['Supplies', sp.products_supplied], ['Bank', sp.bank_details], ['Tax ID', sp.tax_id], ['Notes', sp.notes]].filter((x) => x[1]).map(([k, v]) => (
                <View key={k} style={{ flexDirection: 'row', paddingVertical: 4 }}><Text style={{ width: 80, color: C.muted }}>{k}</Text><Text style={{ flex: 1, color: C.ink }}>{v}</Text></View>
              ))}
            </View>
          ) : null}
          <Panel icon="document-text-outline" title="Purchase orders">
            {!d.orders?.length ? <Text style={{ color: C.muted }}>No orders yet.</Text> : d.orders.map((o: any, i: number) => (
              <Line key={o.id} first={!i} lead={<IconDot icon="document-text-outline" />} title={`${o.po_number} · ${naira(o.total)}`} sub={[o.created_at, o.status].filter(Boolean).join(' · ')}
                onPress={() => navigation.push('SalesPurchase', { url: o.url })} />
            ))}
          </Panel>
          <Panel icon="cash-outline" title="Payments">
            {!d.payments?.length ? <Text style={{ color: C.muted }}>No payments yet.</Text> : d.payments.map((x: any, i: number) => (
              <Line key={x.id ?? i} first={!i} lead={<PayDot method={x.method || ''} />} title={naira(x.amount)} sub={[x.date || x.when, x.method, x.reference, x.po_number, x.note].filter(Boolean).join(' · ')} />
            ))}
          </Panel>
          <SupplierForm f={f} setF={setF} onSave={async (x) => {
            const fields: any = {}; SUPPLIER_FIELDS.forEach((k) => { fields[k] = x[k] ?? ''; });
            if (await run(sp.edit_url, fields)) setF(null);
          }} />
          <Sheet open={!!pay} title="Pay supplier" onClose={() => setPay(null)}>
            {pay ? (
              <>
                <Field label="Amount (₦)" value={pay.amount} keyboardType="decimal-pad" onChangeText={(v) => setPay({ ...pay, amount: num(v) })} />
                <Text style={s.label}>Paid by</Text>
                <ChoiceChips items={(d.methods || []).map((m: string) => ({ value: m, label: m }))} value={pay.method} onChange={(v) => setPay({ ...pay, method: v || 'Cash' })} />
                {d.orders?.length ? <Select label="For order (optional)" value={pay.po_id} blank="—" options={d.orders.map((o: any) => ({ value: o.id, label: `${o.po_number} · ${naira(o.total)}` }))} onChange={(v) => setPay({ ...pay, po_id: v })} /> : null}
                <Field label="Reference" value={pay.reference} onChangeText={(v) => setPay({ ...pay, reference: v })} />
                <Field label="Note" value={pay.note} onChangeText={(v) => setPay({ ...pay, note: v })} />
                <Button title="Record payment" icon="checkmark" disabled={!Number(pay.amount)} onPress={async () => { if (await run(d.pay_url, pay)) setPay(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Purchase orders ───────────────────────── */

const PO_TINT: Record<string, any> = { Draft: 'slate', 'Pending Approval': 'amber', Approved: 'indigo', 'Partially Received': 'sky', Received: 'green', Cancelled: 'rose' };

export function SalesPurchasesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/purchases');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const opened = useRef(false);
  useEffect(() => {
    if (d && route.params?.newFor && !opened.current && canWrite(d, 'purchasing_create')) {
      opened.current = true; setF({ supplier_id: route.params.newFor, items: [{ product_id: '', description: '', quantity: '1', unit_cost: '' }], expected_date: '', invoice_number: '', notes: '' });
    }
  }, [d, route.params?.newFor]);
  const total = f ? f.items.reduce((a: number, it: any) => a + (Number(it.quantity) || 0) * (Number(it.unit_cost) || 0), 0) : 0;
  const save = async (submit: 'draft' | 'submit') => {
    setBusy(true);
    const r = await actJson(d.new_url, { ...f, submit, items: f.items.filter((it: any) => Number(it.quantity) > 0 && (it.product_id || it.description.trim())) });
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message || 'Order saved.' : r.error);
    if (r.ok) { setF(null); p.refresh(); if (r.redirect) navigation.push('SalesPurchase', { url: r.redirect }); }
  };
  const setItem = (i: number, patch: any) => setF({ ...f, items: f.items.map((it: any, j: number) => (j === i ? { ...it, ...patch } : it)) });
  return (
    <PageView p={p}>{() => {
      const list = d.orders || [];
      const a = d.applied || {};
      return (
        <>
          <Head title="Purchase orders" sub={d.awaiting_delivery ? `${d.awaiting_delivery} awaiting delivery` : `${list.length} order${list.length === 1 ? '' : 's'}`}
            right={canWrite(d, 'purchasing_create') ? <ActionMenu items={[
              { icon: 'add-circle-outline', label: 'New purchase order', onPress: () => setF({ supplier_id: '', items: [{ product_id: '', description: '', quantity: '1', unit_cost: '' }], expected_date: '', invoice_number: '', notes: '' }) },
              { icon: 'business-outline', label: 'Suppliers', onPress: () => navigation.navigate('SalesSuppliers', { url: d.urls.suppliers }) },
            ]} /> : undefined} />
          <SalesNav navigation={navigation} here="purchases" d={d} />
          {banner}
          <F2 a={<Select label="Status" value={a.status} blank="Any" options={(d.statuses || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ status: v })} />}
            b={<Select label="Supplier" value={a.supplier_id} blank="Any" options={(d.suppliers || []).map((x: any) => ({ value: x.id, label: x.company_name }))} onChange={(v) => p.go({ supplier_id: v })} />} />
          {!list.length ? (
            <Blank icon="document-text-outline" title="No purchase orders" text={!d.suppliers?.length ? 'Add a supplier first, then order stock from them.' : 'Orders you raise for suppliers show here.'} />
          ) : (
            <View style={LIST_CARD}>
              {list.map((o: any, i: number) => (
                <Line key={o.id} first={!i} lead={<IconDot icon="document-text-outline" tone={o.status === 'Received' ? 'green' : o.status === 'Cancelled' ? 'slate' : 'amber'} />} title={`${o.po_number} · ${o.supplier || ''}`} sub={[o.created_at, o.expected_date ? `expected ${o.expected_date}` : '', naira(o.total)].filter(Boolean).join(' · ')}
                  onPress={() => navigation.push('SalesPurchase', { url: o.url })} right={<Pill text={o.status} tint={PO_TINT[o.status]} />} />
              ))}
            </View>
          )}
          <Sheet open={!!f} title="New purchase order" onClose={() => setF(null)}>
            {f ? (
              <>
                <Select label="Supplier" value={f.supplier_id} options={(d.suppliers || []).map((x: any) => ({ value: x.id, label: x.company_name }))} onChange={(v) => setF({ ...f, supplier_id: v })} />
                {f.items.map((it: any, i: number) => (
                  <View key={i} style={[s.card, { padding: 12, backgroundColor: tbg('#f8fafc') }]}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ flex: 1, fontWeight: '700', color: C.slate }}>Item {i + 1}</Text>
                      {f.items.length > 1 ? <Pressable accessibilityLabel={`Remove item ${i + 1}`} hitSlop={8} onPress={() => setF({ ...f, items: f.items.filter((_: any, j: number) => j !== i) })}><Icon name="trash-outline" size={18} color={C.faint} /></Pressable> : null}
                    </View>
                    <Select label="Product" value={it.product_id} blank="Something new (describe it)" options={(d.products || []).map((x: any) => ({ value: x.id, label: x.name }))}
                      onChange={(v) => { const pr = (d.products || []).find((x: any) => String(x.id) === String(v)); setItem(i, { product_id: v, unit_cost: pr?.cost_price ? String(pr.cost_price) : it.unit_cost }); }} />
                    {!it.product_id ? <Field label="Description" value={it.description} onChangeText={(v) => setItem(i, { description: v })} /> : null}
                    <F2 a={<Field label="Quantity" value={it.quantity} keyboardType="number-pad" onChangeText={(v) => setItem(i, { quantity: int(v) })} />}
                      b={<Field label="Cost each (₦)" value={it.unit_cost} keyboardType="decimal-pad" onChangeText={(v) => setItem(i, { unit_cost: num(v) })} />} />
                  </View>
                ))}
                <Button title="Add another item" icon="add" kind="ghost" style={{ marginBottom: 12 }} onPress={() => setF({ ...f, items: [...f.items, { product_id: '', description: '', quantity: '1', unit_cost: '' }] })} />
                <DateParts label="Expected delivery (optional)" value={f.expected_date} onChange={(v) => setF({ ...f, expected_date: v })} fromYear={yr} toYear={yr + 1} />
                <Field label="Supplier's invoice no. (optional)" value={f.invoice_number} onChangeText={(v) => setF({ ...f, invoice_number: v })} />
                <Field label="Notes" value={f.notes} onChangeText={(v) => setF({ ...f, notes: v })} multiline />
                <Text style={{ fontFamily: F.head, fontSize: 17, color: C.ink, marginVertical: 8 }}>Total {naira(total)}</Text>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Button title="Save draft" kind="ghost" style={{ flex: 1 }} busy={busy} disabled={!f.supplier_id || !total} onPress={() => save('draft')} />
                  <Button title="Send for approval" style={{ flex: 1.4 }} busy={busy} disabled={!f.supplier_id || !total} onPress={() => save('submit')} />
                </View>
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function SalesPurchaseScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [recv, setRecv] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const po = d.po || {};
      const canReceive = ['Approved', 'Partially Received'].includes(po.status) && canWrite(d, 'purchasing_receive');
      return (
        <>
          <Head title={po.po_number} sub={`${po.supplier || ''} · ${naira(po.total)}`}
            right={<ActionMenu items={[
              d.can_approve && ['Draft', 'Pending Approval'].includes(po.status) && canWrite(d, 'purchasing_approve') && { icon: 'checkmark-done-outline', label: 'Approve', onPress: () => run(d.urls.approve, {}) },
              canReceive && { icon: 'download-outline', label: 'Receive goods', onPress: () => setRecv({ invoice_number: po.invoice_number || '', qty: Object.fromEntries((d.items || []).map((it: any) => [it.id, String(it.outstanding)])) }) },
              po.status !== 'Received' && po.status !== 'Cancelled' && canWrite(d, 'purchasing_cancel') && { icon: 'close-circle-outline', label: 'Cancel order', danger: true, onPress: async () => { if (await confirm('Cancel this order?', po.po_number, 'Cancel order')) run(d.urls.cancel, {}); } },
              { icon: 'business-outline', label: 'Supplier', onPress: () => navigation.push('SalesSupplier', { url: d.urls.supplier }) },
            ]} />} />
          {banner}
          <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.muted, fontSize: 13 }}>{[po.created_at, po.created_by && `by ${po.created_by}`, po.approved_by && `approved by ${po.approved_by}`].filter(Boolean).join(' · ')}</Text>
              {po.expected_date ? <Text style={{ color: C.muted, fontSize: 13 }}>Expected {po.expected_date}</Text> : null}
              {po.invoice_number ? <Text style={{ color: C.muted, fontSize: 13 }}>Invoice {po.invoice_number}</Text> : null}
            </View>
            <Pill text={po.status} tint={PO_TINT[po.status]} />
          </View>
          {po.status === 'Pending Approval' && !d.can_approve ? <Text style={{ color: tfg('#b45309'), marginBottom: 10 }}>Waiting for someone allowed to approve orders.</Text> : null}
          <Panel icon="list-outline" title="Items">
            {(d.items || []).map((it: any, i: number) => (
              <View key={it.id} style={{ paddingVertical: 8, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ flexDirection: 'row' }}>
                  <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{it.description}</Text>
                  <Text style={{ color: C.ink }}>{naira(it.line_total)}</Text>
                </View>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{it.quantity} × {naira(it.unit_cost)} · {it.quantity_received} received{it.outstanding ? ` · ${it.outstanding} to come` : ''}</Text>
                <View style={{ marginTop: 6 }}><Meter value={it.quantity_received} max={it.quantity || 1} color={tfg('#22c55e')} /></View>
              </View>
            ))}
          </Panel>
          {po.notes ? <View style={s.card}><Text style={{ color: C.slate }}>{po.notes}</Text></View> : null}
          {canReceive ? <Button title="Receive goods" icon="download-outline" onPress={() => setRecv({ invoice_number: po.invoice_number || '', qty: Object.fromEntries((d.items || []).map((it: any) => [it.id, String(it.outstanding)])) })} /> : null}
          <Sheet open={!!recv} title="Receive goods" onClose={() => setRecv(null)}>
            {recv ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>What arrived? It is added to stock.</Text>
                {(d.items || []).filter((it: any) => it.outstanding > 0).map((it: any) => (
                  <Field key={it.id} label={`${it.description} (${it.outstanding} to come)`} value={recv.qty[it.id]} keyboardType="number-pad"
                    onChangeText={(v) => setRecv({ ...recv, qty: { ...recv.qty, [it.id]: int(v) } })} />
                ))}
                <Field label="Supplier's invoice no." value={recv.invoice_number} onChangeText={(v) => setRecv({ ...recv, invoice_number: v })} />
                <Button title="Add to stock" icon="checkmark" onPress={async () => {
                  const r = await actJson(d.urls.receive, { invoice_number: recv.invoice_number, items: Object.entries(recv.qty).map(([item_id, q]) => ({ item_id, receive_qty: Number(q) || 0 })) });
                  notify(r.ok ? 'success' : 'error', r.ok ? r.message || 'Goods received.' : r.error);
                  if (r.ok) { setRecv(null); p.refresh(); }
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Promo codes ───────────────────────── */

export function SalesPromosScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/promos');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const list = d.promos || [];
      const w = canWrite(d, 'promos_manage');
      const blank = { code: '', kind: 'percent', value: '', description: '', min_purchase: '', category: '', expires_on: '', usage_limit: '' };
      return (
        <>
          <Head title="Promo codes" sub="Discounts buyers can use at the till"
            right={w ? <ActionMenu items={[{ icon: 'add-circle-outline', label: 'New promo code', onPress: () => setF(blank) }]} /> : undefined} />
          <SalesNav navigation={navigation} here="promos" d={d} />
          {banner}
          {!list.length ? (
            <Blank icon="pricetag-outline" title="No promo codes" text="Make a code for a back-to-school offer or staff discount.">
              {w ? <Button title="New promo code" icon="add" onPress={() => setF(blank)} /> : null}
            </Blank>
          ) : (
            <View style={LIST_CARD}>
              {list.map((x: any, i: number) => (
                <Line key={x.id} first={!i} lead={<IconDot icon="pricetag-outline" tone="pink" />} title={`${x.code} · ${x.kind === 'percent' ? `${x.value}% off` : `${naira(x.value)} off`}`}
                  sub={[x.description, x.category ? `${x.category} only` : '', x.min_purchase ? `min ${naira(x.min_purchase)}` : '', x.expires_on ? `until ${x.expires_on}` : '',
                    `used ${x.used_count}${x.usage_limit ? ` of ${x.usage_limit}` : ''}`].filter(Boolean).join(' · ')}
                  right={w ? (
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Pressable accessibilityRole="switch" accessibilityLabel={`${x.code} on`} accessibilityState={{ checked: x.is_active }} onPress={() => run(x.toggle_url, {})} style={{ marginRight: 4 }}>
                        <Pill text={x.is_active ? 'On' : 'Off'} tint={x.is_active ? 'green' : 'slate'} />
                      </Pressable>
                      <ActionMenu flat title={x.code} items={[
                        x.edit_url && { icon: 'create-outline', label: 'Edit', onPress: () => setF({ id: x.id, edit_url: x.edit_url, code: x.code, kind: x.kind, value: String(x.value ?? ''), description: x.description || '',
                          min_purchase: x.min_purchase ? String(x.min_purchase) : '', category: x.category || '', expires_on: x.expires_on || '', usage_limit: x.usage_limit != null ? String(x.usage_limit) : '' }) },
                        { icon: x.is_active ? 'pause-circle-outline' : 'play-circle-outline', label: x.is_active ? 'Turn off' : 'Turn on', onPress: () => run(x.toggle_url, {}) },
                        x.delete_url && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => {
                          if (await confirm(`Delete ${x.code}?`, 'Cashiers can no longer use it. Past sales keep their discount.', 'Delete')) run(x.delete_url, {});
                        } },
                      ]} />
                    </View>) : <Pill text={x.is_active ? 'On' : 'Off'} tint={x.is_active ? 'green' : 'slate'} />} />
              ))}
            </View>
          )}
          <Sheet open={!!f} title={f?.id ? `Edit ${f.code}` : 'New promo code'} onClose={() => setF(null)}>
            {f ? (
              <>
                <Field label="Code" value={f.code} autoCapitalize="characters" onChangeText={(v) => setF({ ...f, code: v.toUpperCase().replace(/\s/g, '') })} placeholder="e.g. BACK10" />
                <Seg value={f.kind} onChange={(v) => setF({ ...f, kind: v })} options={[{ value: 'percent', label: 'Percent off' }, { value: 'fixed', label: 'Naira off' }]} />
                <Field label={f.kind === 'percent' ? 'Percent off' : 'Amount off (₦)'} value={f.value} keyboardType="decimal-pad" onChangeText={(v) => setF({ ...f, value: num(v) })} />
                <Field label="Description" value={f.description} onChangeText={(v) => setF({ ...f, description: v })} />
                <F2 a={<Field label="Least spend (₦)" value={f.min_purchase} keyboardType="decimal-pad" onChangeText={(v) => setF({ ...f, min_purchase: num(v) })} />}
                  b={<Field label="Times it can be used" value={f.usage_limit} keyboardType="number-pad" onChangeText={(v) => setF({ ...f, usage_limit: int(v) })} placeholder="No limit" />} />
                <Select label="Only for a category" value={f.category} blank="Everything" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => setF({ ...f, category: v })} />
                <DateParts label="Expires (optional)" value={f.expires_on} onChange={(v) => setF({ ...f, expires_on: v })} fromYear={yr} toYear={yr + 2} />
                <Button title={f.id ? 'Save changes' : 'Create code'} icon="checkmark" disabled={!f.code || !Number(f.value)} onPress={async () => {
                  const { id, edit_url, ...fields } = f;
                  if (await run(id ? edit_url : d.add_url, fields)) setF(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Stock counts ───────────────────────── */

const COUNT_TINT: Record<string, any> = { Counting: 'amber', Completed: 'green', Cancelled: 'slate' };

export function SalesCountsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/audits');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [f, setF] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const list = d.audits || [];
      const w = canWrite(d, 'counts_create');
      return (
        <>
          <Head title="Stock counts" sub="Count the shelves and fix the books"
            right={w ? <ActionMenu items={[{ icon: 'add-circle-outline', label: 'Start a count', onPress: () => setF({ category: '', location: '', note: '' }) }]} /> : undefined} />
          <SalesNav navigation={navigation} here="audits" d={d} />
          {banner}
          {!list.length ? (
            <Blank icon="clipboard-outline" title="No stock counts" text="Start a count to check what is really on the shelves.">
              {w ? <Button title="Start a count" icon="add" onPress={() => setF({ category: '', location: '', note: '' })} /> : null}
            </Blank>
          ) : (
            <View style={LIST_CARD}>
              {list.map((x: any, i: number) => (
                <Line key={x.id} first={!i} lead={<IconDot icon="clipboard-outline" tone="sky" />} title={`${x.reference} · ${x.scope}`}
                  sub={[x.when, `${x.counted} of ${x.items} counted`, x.started_by && `by ${x.started_by}`, x.variance_value ? `difference ${naira(x.variance_value)}` : ''].filter(Boolean).join(' · ')}
                  onPress={() => navigation.push('SalesCount', { url: x.url })} right={<Pill text={x.status} tint={COUNT_TINT[x.status]} />} />
              ))}
            </View>
          )}
          <Sheet open={!!f} title="Start a stock count" onClose={() => setF(null)}>
            {f ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8 }}>A count sheet is made with what the system thinks is on the shelf now.</Text>
                <Select label="Category" value={f.category} blank="Every product" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => setF({ ...f, category: v })} />
                {d.locations?.length ? <Select label="Where" value={f.location} blank="Everywhere" options={d.locations.map((c: string) => ({ value: c, label: c }))} onChange={(v) => setF({ ...f, location: v })} /> : null}
                <Field label="Note" value={f.note} onChangeText={(v) => setF({ ...f, note: v })} />
                <Button title="Start counting" icon="clipboard" onPress={async () => {
                  const r = await act(d.new_url, f);
                  notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
                  if (r.ok) { setF(null); p.refresh(); if (r.redirect && /\/sales\/audits\/\d+/.test(r.redirect)) navigation.push('SalesCount', { url: r.redirect }); }
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function SalesCountScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [counts, setCounts] = useState<Record<number, string>>({});
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (d?.items) setCounts(Object.fromEntries(d.items.map((it: any) => [it.id, it.counted_qty == null ? '' : String(it.counted_qty)])));
  }, [d]);
  const body = () => ({ counts: Object.entries(counts).map(([item_id, v]) => ({ item_id, counted_qty: v })) });
  const net = useMemo(() => (d?.items || []).reduce((a: number, it: any) => {
    const v = counts[it.id]; if (v === '' || v == null) return a;
    return a + (Number(v) - (it.system_qty || 0)) * (it.unit_cost || 0);
  }, 0), [d, counts]);
  const done = (d?.items || []).filter((it: any) => counts[it.id] !== '' && counts[it.id] != null).length;
  const open = d?.status === 'Counting';
  const save = async (url: string, msg: string) => {
    setBusy(true);
    const r = await actJson(url, body());
    setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message || msg : r.error);
    if (r.ok) p.refresh();
  };
  return (
    <PageView p={p} footer={open && canWrite(d || {}, 'counts_create') ? () => (
      <SaveBar text={`${done} of ${d?.items?.length || 0} counted`} sub={`Difference ${naira(Math.round(net))}`}>
        <Button title="Save" busy={busy} onPress={() => save(d.save_url, 'Counts saved.')} />
      </SaveBar>
    ) : undefined}>{() => (
      <>
        <Head title={`Count ${d.reference}`} sub={`${d.scope} · ${d.status}`}
          right={<ActionMenu items={[
            open && d.can_signoff && canWrite(d, 'counts_signoff') && { icon: 'checkmark-done-outline', label: 'Sign off and fix stock', onPress: async () => {
              if (await confirm('Sign off this count?', `Stock is set to what you counted. Net difference ${naira(Math.round(net))} goes to the books.`, 'Sign off')) save(d.complete_url, 'Count signed off.');
            } },
            canWrite(d, 'counts_export') && { icon: 'download-outline', label: 'Export (Excel)', onPress: () => download(d.export_url, `Stock count ${d.reference}`) },
            open && canWrite(d, 'counts_cancel') && { icon: 'close-circle-outline', label: 'Cancel this count', danger: true, onPress: async () => {
              if (await confirm('Cancel this count?', 'Nothing in stock changes.', 'Cancel count')) { const r = await act(d.cancel_url, {}); notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error); if (r.ok) p.refresh(); }
            } },
          ]} />} />
        {banner}
        {!open ? <Tiles hero items={[{ label: 'Net difference', value: naira(d.variance_value), tone: d.variance_value < 0 ? 'bad' : 'good' }, { label: 'Signed off by', value: d.approved_by || '–' }]} /> : null}
        <View style={LIST_CARD}>
          {(d.items || []).map((it: any, i: number) => {
            const v = counts[it.id];
            const diff = v === '' || v == null ? null : Number(v) - (it.system_qty || 0);
            return (
              <View key={it.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>{it.product}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{it.category} · system says {it.system_qty}
                    {diff ? <Text style={{ color: tfg(diff < 0 ? C.bad : '#059669'), fontWeight: '700' }}> · {diff > 0 ? '+' : ''}{diff}</Text> : null}</Text>
                </View>
                {open ? (
                  <TextInput value={v} keyboardType="number-pad" placeholder="–" placeholderTextColor={C.faint} accessibilityLabel={`Counted ${it.product}`}
                    onChangeText={(x) => setCounts({ ...counts, [it.id]: int(x) })}
                    style={{ width: 70, borderWidth: 1.5, borderColor: C.line, borderRadius: 10, paddingVertical: 8, textAlign: 'center', fontSize: 16, color: C.ink }} />
                ) : <Text style={{ fontWeight: '700', color: C.ink }}>{it.counted_qty ?? '–'}</Text>}
              </View>
            );
          })}
        </View>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Reports ───────────────────────── */

export function SalesReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/reports');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const r = d.report || {};
      const cols = r.columns || [];
      const fmt = (c: any, v: any) => (v == null || v === '' ? '–' : c.money ? naira(Number(v)) : String(v));
      return (
        <>
          <Head title="Shop reports" sub={r.title}
            right={canWrite(d, 'reports_export') ? <ActionMenu items={[
              { icon: 'download-outline', label: 'Export (Excel)', onPress: () => download(withQuery(d.export_url, { kind: d.kind, from: d.from, to: d.to, category: d.category }), r.title || 'Report') },
            ]} /> : undefined} />
          <SalesNav navigation={navigation} here="reports" d={d} />
          <View style={[s.card, { paddingBottom: 4 }]}>
            <Select label="Report" value={d.kind} options={(d.report_kinds || []).map((k: any) => ({ value: k.key, label: k.label }))} onChange={(v) => p.go({ kind: v })} />
            <Select label="Category" value={d.category} blank="All" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} />
            {d.is_period ? <Range from={d.from} to={d.to} go={p.go} /> : null}
          </View>
          {r.totals && Object.keys(r.totals).length ? (
            <Tiles items={Object.entries(r.totals).map(([k, v]) => {
              const c = cols.find((x: any) => x.key === k) || { label: k, money: true };
              return { label: c.label, value: fmt(c, v) };
            })} />
          ) : null}
          {!r.rows?.length ? <Blank icon="bar-chart-outline" title="Nothing to show" text="Try another report, category or dates." /> : (
            <View style={s.card}>
              <Table head={cols.map((c: any) => c.label)} first={170} col={96}
                rows={r.rows.map((row: any, i: number) => ({ key: i, cells: cols.map((c: any) => fmt(c, row[c.key])) }))} />
            </View>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Fixed assets ───────────────────────── */

const ASSET_TINT: Record<string, any> = { 'In Use': 'green', 'In Store': 'indigo', 'Under Repair': 'amber', Disposed: 'slate', Lost: 'rose' };
const ASSET_FIELDS = ['name', 'category', 'description', 'asset_tag', 'serial_number', 'supplier', 'acquisition_cost', 'acquisition_date', 'salvage_value',
  'useful_life_years', 'section', 'class_id', 'arm_id', 'teacher_id'];

function AssetForm({ f, setF, d, onSave }: { f: any; setF: (f: any) => void; d: any; onSave: (f: any) => void }) {
  const [more, setMore] = useState(false);
  const set = (k: string, clean?: (v: string) => string) => (v: any) => setF({ ...f, [k]: clean ? clean(String(v)) : v });
  return (
    <Sheet open={!!f} title={f?.id ? 'Edit asset' : 'Register an asset'} onClose={() => setF(null)}>
      {f ? (
        <>
          <Field label="Name" value={str(f.name)} onChangeText={set('name')} placeholder="e.g. Projector" />
          <Select label="Category" value={f.category} options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={set('category')} />
          {!f.id ? (
            <>
              <Check label="Track each item separately" sub="For laptops, projectors, vehicles: each gets its own tag, serial, place and history. Can't be changed later."
                value={!!f.is_individually_tracked} onChange={(v) => setF({ ...f, is_individually_tracked: v })} />
              {f.is_individually_tracked ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>You add the units on the asset's page after saving.</Text> : (
                <F2 a={<Field label="Quantity" value={str(f.quantity)} keyboardType="number-pad" onChangeText={set('quantity', int)} />}
                  b={<Select label="Status" value={f.status} options={(d.statuses || []).filter((x: string) => x !== 'Disposed').map((c: string) => ({ value: c, label: c }))} onChange={set('status')} />} />
              )}
              <F2 a={<Field label="Where" value={str(f.location)} onChangeText={set('location')} placeholder="e.g. ICT lab" />} b={<Field label="In the care of" value={str(f.custodian)} onChangeText={set('custodian')} />} />
            </>
          ) : null}
          <F2 a={<Field label="Cost (₦)" value={str(f.acquisition_cost)} keyboardType="decimal-pad" onChangeText={set('acquisition_cost', num)} />}
            b={<Field label="Asset tag" value={str(f.asset_tag)} onChangeText={set('asset_tag')} />} />
          <Pressable onPress={() => setMore(!more)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }}>
            <Text style={{ color: C.brand, fontWeight: '700', flex: 1 }}>{more ? 'Fewer details' : 'More (serial, depreciation, class, teacher…)'}</Text>
            <Icon name={more ? 'chevron-up' : 'chevron-down'} size={18} color={C.brand} />
          </Pressable>
          {more ? (
            <>
              <F2 a={<Field label="Serial number" value={str(f.serial_number)} onChangeText={set('serial_number')} />} b={<Field label="Supplier" value={str(f.supplier)} onChangeText={set('supplier')} />} />
              <DateParts label="Bought on" value={str(f.acquisition_date)} onChange={set('acquisition_date')} fromYear={yr - 30} toYear={yr} />
              <F2 a={<Field label="Useful life (years)" value={str(f.useful_life_years)} keyboardType="number-pad" onChangeText={set('useful_life_years', int)} />}
                b={<Field label="Scrap value (₦)" value={str(f.salvage_value)} keyboardType="decimal-pad" onChangeText={set('salvage_value', num)} />} />
              <Select label="School section" value={f.section} blank="—" options={(d.sections || []).map((x: any) => ({ value: x.key, label: x.label }))} onChange={set('section')} />
              <F2 a={<Select label="Class" value={f.class_id} blank="—" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={set('class_id')} />}
                b={<Select label="Arm" value={f.arm_id} blank="—" options={(d.arms || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={set('arm_id')} />} />
              <Select label="Teacher responsible" value={f.teacher_id} blank="—" options={(d.teachers || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={set('teacher_id')} />
              <Field label="Description" value={str(f.description)} onChangeText={set('description')} multiline />
            </>
          ) : null}
          <Button title={f.id ? 'Save changes' : 'Register asset'} icon="checkmark" disabled={!str(f.name).trim() || (!f.id && !Number(f.quantity))} onPress={() => onSave(f)} />
        </>
      ) : null}
    </Sheet>
  );
}

export function SalesAssetsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/assets');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const [tab, setTab] = useState<'register' | 'loans' | 'audits' | 'snapshot'>('register');
  const [f, setF] = useState<any>(null);
  const [sheet, setSheet] = useState<any>(null);
  const [extra, setExtra] = useState<any>({});
  const [sel, setSel] = useState<number[] | null>(null);
  const [bulk, setBulk] = useState<any>(null);
  const timer = useRef<any>(null);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  const toggleSel = (id: number) => setSel((x) => (x ? (x.includes(id) ? x.filter((y) => y !== id) : [...x, id]) : [id]));
  const doBulk = async () => {
    const { kind, ...fields } = bulk;
    const url = { transfer: d.bulk_transfer_url, assign: d.bulk_assign_url, dispose: d.bulk_dispose_url, delete: d.bulk_delete_url }[kind as string];
    if (kind === 'delete' && !(await confirm(`Delete ${sel!.length} asset record${sel!.length === 1 ? '' : 's'}?`, 'The records and their history go for good. Dispose them instead to keep the history.', 'Delete'))) return;
    if (await run(url, { ...fields, asset_ids: sel })) { setBulk(null); setSel(null); }
  };
  const loadExtra = async (k: string, url: string) => {
    try { const r = await api.site(url); setExtra((e: any) => ({ ...e, [k]: r })); } catch (e: any) { notify('error', e?.message || 'Could not load.'); }
  };
  useEffect(() => {
    if (!d) return;
    if (tab === 'loans') loadExtra('loans', d.loans_url);
    if (tab === 'audits') loadExtra('audits', d.audits_url);
    if (tab === 'snapshot') { loadExtra('snapshot', d.snapshot_url); if (d.snapshot_terms_url) loadExtra('terms', d.snapshot_terms_url); }
  }, [tab, d]);
  const save = async (x: any) => {
    const fields: any = {};
    ASSET_FIELDS.forEach((k) => { if (x[k] !== undefined && x[k] !== null) fields[k] = x[k]; });
    if (!x.id) Object.assign(fields, x.is_individually_tracked ? { is_individually_tracked: 'on', location: x.location, custodian: x.custodian }
      : { quantity: x.quantity, status: x.status, location: x.location, custodian: x.custodian });
    if (await run(x.id ? x.edit_url : d.add_url, fields)) setF(null);
  };
  const doSheet = async () => {
    const x = sheet;
    const url = { transfer: x.a.transfer_url, assign: x.a.assign_url, status: x.a.move_status_url, dispose: x.a.dispose_url, checkout: x.a.checkout_url }[x.kind as string];
    const { a, kind, ...fields } = x;
    if (await run(url, fields)) { setSheet(null); if (tab === 'loans') loadExtra('loans', d.loans_url); }
  };
  return (
    <PageView p={p} footer={sel && tab === 'register' ? () => (
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
        <Button title="Cancel" kind="ghost" onPress={() => setSel(null)} />
        <Button title={sel.length ? `Act on ${sel.length} selected` : 'Tick assets above'} icon="layers-outline" style={{ flex: 1 }} disabled={!sel.length}
          onPress={() => setBulk({ kind: 'transfer', location: '', custodian: '', note: '', disposal_amount: '', disposal_note: '', method: 'Cash', disposed_on: '' })} />
      </View>
    ) : undefined}>{() => {
      const list = d.assets || [];
      const sm = d.summary || {};
      const pickable = list.filter((a: any) => !a.is_disposed);
      return (
        <>
          <Head title="Fixed assets" sub={`${sm.count ?? list.length} records · ${sm.quantity ?? 0} items`}
            right={<ActionMenu items={[
              canWrite(d, 'assets_create') && { icon: 'add-circle-outline', label: 'Register an asset', onPress: () => setF({ name: '', category: d.categories?.[0], quantity: '1', status: 'In Use', location: '', custodian: '' }) },
              canWrite(d, 'assets_bulk') && tab === 'register' && pickable.length > 1 && !sel && { icon: 'checkbox-outline', label: 'Select several', onPress: () => setSel([]) },
              canWrite(d, 'assets_export') && { icon: 'download-outline', label: 'Asset register (Excel)', onPress: () => download(d.export_url, 'Asset register') },
              d.analytics_url && { icon: 'analytics-outline', label: 'Asset analytics', onPress: () => navigation.push('SalesAssetAnalytics', { url: d.analytics_url }) },
            ]} />} />
          <SalesNav navigation={navigation} here="assets" d={d} />
          {banner}
          <Seg value={tab} onChange={setTab} options={[
            { value: 'register', label: 'Register' },
            ...(canSee(d, 'assets_loans') ? [{ value: 'loans', label: 'On loan' }] : []),
            ...(canSee(d, 'assets_audit') ? [{ value: 'audits', label: 'Audits' }] : []),
            ...(canSee(d, 'assets_snapshot') ? [{ value: 'snapshot', label: 'Summary' }] : []),
          ]} />
          {tab === 'register' ? (
            <>
              <Search value={q ?? d.q ?? ''} onChange={onQ} placeholder="Name, tag, serial or location" scan="any" />
              <F2 a={<Select label="Category" value={d.category} blank="All" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} />}
                b={<Select label="Status" value={d.status} blank="All" options={(d.statuses || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ status: v })} />} />
              <F2 a={<Select label="Section" value={d.section} blank="All" options={(d.sections || []).map((x: any) => ({ value: x.key, label: x.label }))} onChange={(v) => p.go({ section: v })} />}
                b={<Select label="Class" value={d.class_id} blank="All" options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ class_id: v })} />} />
              {sm.total_cost ? <Tiles hero items={[{ label: 'Cost', value: n0(sm.total_cost) }, { label: 'Book value now', value: n0(sm.total_book) }]} /> : null}
              {sel ? (
                <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                  <Text style={{ flex: 1, color: C.slate }}>{sel.length} of {pickable.length} ticked</Text>
                  <Pressable hitSlop={8} onPress={() => setSel(sel.length === pickable.length ? [] : pickable.map((a: any) => a.id))}>
                    <Text style={{ color: C.brand, fontWeight: '700' }}>{sel.length === pickable.length ? 'Untick all' : 'Tick all'}</Text>
                  </Pressable>
                </View>
              ) : null}
              {!list.length ? <Blank icon="desktop-outline" title="No assets" text="Register furniture, computers, lab equipment and vehicles here." /> : (
                <View style={LIST_CARD}>
                  {list.map((a: any, i: number) => (
                    <Line key={a.id} first={!i} title={`${a.name}${a.quantity > 1 ? ` × ${a.quantity}` : ''}`}
                      lead={sel && !a.is_disposed ? <Icon name={sel.includes(a.id) ? 'checkbox' : 'square-outline'} size={22} color={tfg(sel.includes(a.id) ? C.brand : C.faint)} /> : <LetterTile text={a.name} by={a.category} size={40} />}
                      sub={[a.category, a.location, a.custodian, a.class_name, a.asset_tag, a.is_individually_tracked ? 'tracked by unit' : '', a.on_loan_quantity ? `${a.on_loan_quantity} on loan` : '', a.maintenance_overdue ? 'service overdue' : ''].filter(Boolean).join(' · ')}
                      onPress={() => (sel ? (!a.is_disposed && toggleSel(a.id)) : navigation.push('SalesAsset', { url: a.detail_url, name: a.name }))}
                      right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <View style={{ marginRight: 4 }}><Pill text={a.status} tint={ASSET_TINT[a.status] || 'slate'} /></View>
                        {!a.is_disposed && !sel ? <ActionMenu flat title={a.name} items={[
                          canWrite(d, 'assets_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => setF({ ...a }) },
                          canWrite(d, 'assets_edit') && { icon: 'location-outline', label: 'Move to another place', onPress: () => setSheet({ a, kind: 'transfer', location: a.location, custodian: a.custodian, note: '', reference: '' }) },
                          canWrite(d, 'assets_edit') && { icon: 'person-outline', label: 'Hand to someone', onPress: () => setSheet({ a, kind: 'assign', custodian: a.custodian, note: '', reference: '' }) },
                          canWrite(d, 'assets_edit') && { icon: 'swap-horizontal-outline', label: 'Change status', onPress: () => setSheet({ a, kind: 'status', from_status: a.status_breakdown?.[0]?.status || a.status, to_status: 'Under Repair', quantity: '1' }) },
                          canWrite(d, 'assets_loans') && !a.is_individually_tracked && a.available_quantity > 0 && { icon: 'exit-outline', label: 'Lend out', onPress: () => setSheet({ a, kind: 'checkout', borrower: '', quantity: '1', purpose: '', due_back: '', note: '' }) },
                          canWrite(d, 'assets_dispose') && { icon: 'trash-bin-outline', label: 'Dispose', onPress: () => setSheet({ a, kind: 'dispose', quantity: String(a.active_quantity || a.quantity), disposal_amount: '', disposed_on: '', disposal_note: '' }) },
                          canWrite(d, 'assets_delete') && { icon: 'trash-outline', label: 'Delete record', danger: true, onPress: async () => {
                            if (await confirm(`Delete ${a.name}?`, 'The record and its history go for good. Dispose it instead to keep the history.', 'Delete')) run(a.delete_url, {});
                          } },
                        ]} /> : null}
                      </View>} />
                  ))}
                </View>
              )}
            </>
          ) : null}
          {tab === 'loans' ? (
            !extra.loans ? <Text style={{ color: C.muted }}>Loading…</Text> : !extra.loans.loans?.length ? <Blank icon="exit-outline" title="Nothing on loan" text="Lend an asset from the register's ⋯ menu." /> : (
              <View style={LIST_CARD}>
                {extra.loans.loans.map((l: any, i: number) => (
                  <Line key={l.id} first={!i} lead={<IconDot icon="swap-horizontal" tone="violet" />} title={`${l.asset_name}${l.quantity > 1 ? ` × ${l.quantity}` : ''}${l.unit_tag ? ` (${l.unit_tag})` : ''}`}
                    sub={[l.borrower, `out ${l.checked_out_at}`, l.due_back ? `due ${l.due_back}` : '', l.purpose].filter(Boolean).join(' · ')}
                    right={canWrite(d, 'assets_loans') ? (
                      <Button title="Returned" kind={l.is_overdue ? 'danger' : 'soft'} style={{ paddingHorizontal: 12, minHeight: 36 }} onPress={async () => {
                        if (await run(l.return_url, {})) loadExtra('loans', d.loans_url);
                      }} />) : l.is_overdue ? <Pill text="Late" tint="rose" /> : undefined} />
                ))}
              </View>
            )
          ) : null}
          {tab === 'audits' ? (
            !extra.audits ? <Text style={{ color: C.muted }}>Loading…</Text> : (
              <>
                {canWrite(d, 'assets_audit') ? <Button title="New physical audit" icon="add" kind="soft" style={{ marginBottom: 12 }} onPress={() => setSheet({ kind: 'audit', name: '', category_filter: '', description: '' })} /> : null}
                {!extra.audits.audits?.length ? <Blank icon="search-outline" title="No audits" text="Walk round and check every asset is where it should be." /> : (
                  <View style={LIST_CARD}>
                    {extra.audits.audits.map((x: any, i: number) => (
                      <Line key={x.id} first={!i} lead={<LetterTile text={x.name} by={x.category} size={40} />} title={x.name}
                        sub={[x.created_at, `${x.total_items} item${x.total_items === 1 ? '' : 's'}`, Object.entries(x.counts || {}).map(([k, v]) => `${v} ${k.toLowerCase()}`).join(', ')].filter(Boolean).join(' · ')}
                        onPress={() => navigation.push('SalesAssetAudit', { url: x.detail_url, perms: d.perms, states: d.audit_item_states })}
                        right={<Pill text={x.status} tint={x.status === 'Completed' ? 'green' : x.status === 'Draft' ? 'slate' : 'amber'} />} />
                    ))}
                  </View>
                )}
              </>
            )
          ) : null}
          {tab === 'snapshot' ? (
            !extra.snapshot ? <Text style={{ color: C.muted }}>Loading…</Text> : (
              <>
                <Tiles items={[{ label: 'Asset records', value: extra.snapshot.overview?.asset_records ?? 0 }, { label: 'Items in all', value: extra.snapshot.overview?.total_units ?? 0 }]} />
                <Panel icon="pie-chart-outline" title="By status">
                  <StackBar parts={Object.entries(extra.snapshot.overview?.by_status || {}).map(([k, v]: any, i) => ({ label: `${k} ${v}`, value: v, color: tfg(COLORS[i % COLORS.length]) }))} />
                </Panel>
                {[['by_category', 'By category', 'pricetags-outline'], ['by_section', 'By section', 'school-outline']].map(([k, t, ic]) => extra.snapshot[k]?.length ? (
                  <Panel key={k} icon={ic as IconName} title={t}>
                    <HBars rows={extra.snapshot[k]} max="auto" label={(r: any) => r.label} value={(r: any) => r.quantity}
                      sub={(r: any) => Object.entries(r.by_status || {}).map(([s2, v]) => `${v} ${s2.toLowerCase()}`).join(', ')} />
                  </Panel>
                ) : null)}
                {extra.terms?.columns?.length ? (
                  <Panel icon="calendar-outline" title={`Term by term · ${extra.terms.session}`} sub="Items in each state at the end of each term">
                    <Table head={['', ...extra.terms.columns.map((c: any) => String(c.term).split(' - ')[0].replace(' Term', ''))]} first={110} col={80}
                      rows={(extra.terms.statuses || []).map((st: string) => ({ key: st, cells: [st, ...extra.terms.columns.map((c: any) => String(c.totals?.[st] ?? 0))] }))} />
                  </Panel>
                ) : null}
              </>
            )
          ) : null}
          <AssetForm f={f} setF={setF} d={d} onSave={save} />
          <Sheet open={!!bulk} title={`${sel?.length || 0} asset${sel?.length === 1 ? '' : 's'} selected`} onClose={() => setBulk(null)}>
            {bulk ? (
              <>
                <Seg value={bulk.kind} onChange={(v) => setBulk({ ...bulk, kind: v })} options={[
                  { value: 'transfer', label: 'Move' }, { value: 'assign', label: 'Hand to' },
                  { value: 'dispose', label: 'Dispose' }, { value: 'delete', label: 'Delete' },
                ]} />
                {list.some((a: any) => sel?.includes(a.id) && a.is_individually_tracked) && bulk.kind !== 'delete' ? (
                  <Text style={{ color: C.warn, marginBottom: 10 }}>Assets tracked unit by unit are skipped — move or dispose their units from the asset's page.</Text>
                ) : null}
                {bulk.kind === 'transfer' ? <Field label="New place" value={bulk.location} onChangeText={(v) => setBulk({ ...bulk, location: v })} placeholder="e.g. Science lab" /> : null}
                {bulk.kind === 'assign' ? <Field label="In the care of" value={bulk.custodian} onChangeText={(v) => setBulk({ ...bulk, custodian: v })} placeholder="Leave blank to unassign" /> : null}
                {bulk.kind === 'transfer' || bulk.kind === 'assign' ? <Field label="Note" value={bulk.note} onChangeText={(v) => setBulk({ ...bulk, note: v })} /> : null}
                {bulk.kind === 'dispose' ? (
                  <>
                    <Text style={{ color: C.slate, marginBottom: 10 }}>Every item in each selected record is retired. To write off only some, use Dispose on that asset.</Text>
                    <F2 a={<Field label="Sold for, each (₦)" value={bulk.disposal_amount} keyboardType="decimal-pad" onChangeText={(v) => setBulk({ ...bulk, disposal_amount: num(v) })} />}
                      b={<Select label="Paid by" value={bulk.method} options={['Cash', 'Transfer', 'POS'].map((x) => ({ value: x, label: x }))} onChange={(v) => setBulk({ ...bulk, method: v || 'Cash' })} />} />
                    <DateParts label="On" value={bulk.disposed_on} onChange={(v) => setBulk({ ...bulk, disposed_on: v })} fromYear={yr - 2} toYear={yr} />
                    <Field label="Why" value={bulk.disposal_note} onChangeText={(v) => setBulk({ ...bulk, disposal_note: v })} />
                  </>
                ) : null}
                {bulk.kind === 'delete' ? <Text style={{ color: C.bad, marginBottom: 10 }}>Deleting removes the records and their history for good. Disposing keeps the history.</Text> : null}
                <Button title={({ transfer: 'Move them', assign: 'Hand them over', dispose: 'Dispose them', delete: 'Delete them' } as Record<string, string>)[bulk.kind]} icon="checkmark"
                  kind={bulk.kind === 'dispose' || bulk.kind === 'delete' ? 'danger' : 'primary'}
                  disabled={bulk.kind === 'transfer' && !bulk.location.trim()} onPress={doBulk} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!sheet} title={({ transfer: 'Move asset', assign: 'Hand to someone', status: 'Change status', dispose: 'Dispose', checkout: 'Lend out', audit: 'New physical audit' } as any)[sheet?.kind] || ''} onClose={() => setSheet(null)}>
            {sheet ? (
              <>
                {sheet.a ? <Text style={{ color: C.slate, marginBottom: 10 }}>{sheet.a.name} · {sheet.a.active_quantity ?? sheet.a.quantity} in service</Text> : null}
                {sheet.kind === 'transfer' ? <Field label="New place" value={str(sheet.location)} onChangeText={(v) => setSheet({ ...sheet, location: v })} /> : null}
                {sheet.kind === 'transfer' || sheet.kind === 'assign' ? (
                  <>
                    <Field label="In the care of" value={str(sheet.custodian)} onChangeText={(v) => setSheet({ ...sheet, custodian: v })} />
                    <Field label="Note" value={sheet.note} onChangeText={(v) => setSheet({ ...sheet, note: v })} />
                  </>
                ) : null}
                {sheet.kind === 'status' ? (
                  <>
                    <F2 a={<Select label="From" value={sheet.from_status} options={(sheet.a.status_breakdown || []).map((x: any) => ({ value: x.status, label: `${x.status} (${x.quantity})` }))} onChange={(v) => setSheet({ ...sheet, from_status: v })} />}
                      b={<Select label="To" value={sheet.to_status} options={(d.statuses || []).filter((x: string) => x !== 'Disposed').map((x: string) => ({ value: x, label: x }))} onChange={(v) => setSheet({ ...sheet, to_status: v })} />} />
                    <Field label="How many" value={sheet.quantity} keyboardType="number-pad" onChangeText={(v) => setSheet({ ...sheet, quantity: int(v) })} />
                  </>
                ) : null}
                {sheet.kind === 'dispose' ? (
                  <>
                    <F2 a={<Field label="How many" value={sheet.quantity} keyboardType="number-pad" onChangeText={(v) => setSheet({ ...sheet, quantity: int(v) })} />}
                      b={<Field label="Sold for (₦)" value={sheet.disposal_amount} keyboardType="decimal-pad" onChangeText={(v) => setSheet({ ...sheet, disposal_amount: num(v) })} />} />
                    <DateParts label="On" value={sheet.disposed_on} onChange={(v) => setSheet({ ...sheet, disposed_on: v })} fromYear={yr - 2} toYear={yr} />
                    <Field label="Why" value={sheet.disposal_note} onChangeText={(v) => setSheet({ ...sheet, disposal_note: v })} />
                  </>
                ) : null}
                {sheet.kind === 'checkout' ? (
                  <>
                    <Field label="Borrower" value={sheet.borrower} onChangeText={(v) => setSheet({ ...sheet, borrower: v })} placeholder="Name of the person" />
                    <F2 a={<Field label="How many" value={sheet.quantity} keyboardType="number-pad" onChangeText={(v) => setSheet({ ...sheet, quantity: int(v) })} />}
                      b={<Field label="What for" value={sheet.purpose} onChangeText={(v) => setSheet({ ...sheet, purpose: v })} />} />
                    <DateParts label="Due back" value={sheet.due_back} onChange={(v) => setSheet({ ...sheet, due_back: v })} fromYear={yr} toYear={yr + 1} />
                  </>
                ) : null}
                {sheet.kind === 'audit' ? (
                  <>
                    <Field label="Name" value={sheet.name} onChangeText={(v) => setSheet({ ...sheet, name: v })} placeholder="e.g. End of term check" />
                    <Select label="Only a category" value={sheet.category_filter} blank="Every asset" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => setSheet({ ...sheet, category_filter: v })} />
                    <Field label="Description" value={sheet.description} onChangeText={(v) => setSheet({ ...sheet, description: v })} />
                    <Button title="Create audit" icon="checkmark" disabled={!sheet.name.trim()} onPress={async () => {
                      const { kind, ...fields } = sheet;
                      if (await run(d.create_audit_url, fields)) { setSheet(null); loadExtra('audits', d.audits_url); }
                    }} />
                  </>
                ) : (
                  <Button title="Save" icon="checkmark" kind={sheet.kind === 'dispose' ? 'danger' : 'primary'} disabled={sheet.kind === 'checkout' && !sheet.borrower.trim()} onPress={doSheet} />
                )}
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** One asset: details, status split, units, maintenance and its history. */
export function SalesAssetScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [m, setM] = useState<any>(null);
  const [u, setU] = useState<any>(null);
  const unitRun = async (url: string, fields: any) => { const { kind, unit, ...rest } = fields; if (await run(url, rest)) setU(null); };
  const unitSave = () => {
    const x = u;
    if (x.kind === 'add') return unitRun(x.url, x.batch ? { count: x.count, prefix: x.prefix, status: x.status, condition: x.condition, location: x.location, custodian: x.custodian }
      : { unit_tag: x.unit_tag, serial_number: x.serial_number, status: x.status, condition: x.condition, location: x.location, custodian: x.custodian });
    const url = { edit: x.unit.edit_url, transfer: x.unit.transfer_url, assign: x.unit.assign_url, status: x.unit.status_url, checkout: x.unit.checkout_url, dispose: x.unit.dispose_url }[x.kind as string];
    return unitRun(url, x);
  };
  return (
    <PageView p={p}>{() => {
      const a = d.asset || {};
      const statuses: string[] = (d.statuses || ['In Use', 'In Store', 'Under Repair', 'Lost']).filter((x: string) => x !== 'Disposed');
      const conds: string[] = d.unit_conditions || ['Good', 'Fair', 'Poor'];
      const addUnits = () => setU({ kind: 'add', url: a.add_units_url, batch: false, count: '5', prefix: a.asset_tag || '', unit_tag: '', serial_number: '', status: 'In Use', condition: 'Good', location: a.location || '', custodian: '' });
      return (
        <>
          <Head title={a.name || route.params?.name} sub={[a.category, a.location, a.custodian].filter(Boolean).join(' · ')}
            right={!a.is_disposed ? <ActionMenu items={[
              canWrite(d, 'assets_create') && a.add_units_url && { icon: 'add-circle-outline', label: 'Add units', onPress: addUnits },
              { icon: 'construct-outline', label: 'Log maintenance', onPress: () => setM({ problem: '', status: 'Completed', technician: '', cost: '', started_on: '', completed_on: '', action_taken: '', next_maintenance_on: '' }) },
            ]} /> : undefined} />
          {banner}
          <Tiles hero items={[
            { label: 'Quantity', value: a.quantity, sub: a.on_loan_quantity ? `${a.on_loan_quantity} on loan` : undefined },
            { label: 'Status', value: a.status },
            a.acquisition_cost ? { label: 'Cost', value: n0(a.acquisition_cost) } : null,
            a.acquisition_cost ? { label: 'Book value', value: n0(a.book_value), sub: a.annual_depreciation ? `−${n0(a.annual_depreciation)} a year` : undefined } : null,
            a.total_maintenance_cost ? { label: 'Spent on repairs', value: n0(a.total_maintenance_cost), tone: a.possibly_uneconomical ? 'bad' : '' } : null,
            a.next_maintenance_due ? { label: 'Next service', value: a.next_maintenance_due, tone: a.maintenance_overdue ? 'bad' : '' } : null,
          ]} />
          {a.possibly_uneconomical ? <Text style={{ color: C.bad, marginBottom: 10 }}>Repairs now cost more than half its value — it may be cheaper to replace.</Text> : null}
          {a.status_breakdown?.length > 1 ? (
            <Panel icon="pie-chart-outline" title="Where they are">
              <StackBar parts={a.status_breakdown.map((x: any, i: number) => ({ label: `${x.status} ${x.quantity}`, value: x.quantity, color: tfg(COLORS[i % COLORS.length]) }))} />
            </Panel>
          ) : null}
          <View style={s.card}>
            {[['Tag', a.asset_tag], ['Serial', a.serial_number], ['Supplier', a.supplier], ['Bought', a.acquisition_date], ['Class', [a.class_name, a.arm_name].filter(Boolean).join(' ')],
              ['Section', a.effective_section_label], ['Teacher', a.teacher_name], ['Notes', a.description], ['Disposed', a.disposed_on && `${a.disposed_on}${a.disposal_amount ? ` for ${naira(a.disposal_amount)}` : ''}`]]
              .filter((x) => x[1]).map(([k, v]) => (
                <View key={k} style={{ flexDirection: 'row', paddingVertical: 4 }}><Text style={{ width: 80, color: C.muted }}>{k}</Text><Text style={{ flex: 1, color: C.ink }}>{v}</Text></View>
              ))}
          </View>
          {a.is_individually_tracked ? (
            <Panel icon="albums-outline" title={`Units (${a.units?.length || 0})`}>
              {!a.units?.length ? <Text style={{ color: C.muted }}>No units registered yet. Each one gets its own tag, place and history.</Text> : a.units.map((x: any, i: number) => (
                <Line key={x.id} first={!i} lead={<IconDot icon="barcode-outline" tone="slate" />} title={`${x.unit_tag}${x.serial_number ? ` · ${x.serial_number}` : ''}`}
                  sub={[x.location, x.custodian, x.condition, x.on_loan ? `lent to ${x.loan_borrower}${x.loan_due_back ? `, due ${x.loan_due_back}` : ''}${x.loan_overdue ? ' (overdue)' : ''}` : '', x.disposed_on && `disposed ${x.disposed_on}`].filter(Boolean).join(' · ')}
                  right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ marginRight: 4 }}><Pill text={x.is_disposed ? 'Disposed' : x.on_loan ? 'On loan' : x.status} tint={x.is_disposed ? 'slate' : x.on_loan ? (x.loan_overdue ? 'rose' : 'amber') : ASSET_TINT[x.status] || 'slate'} /></View>
                    {!x.is_disposed ? <ActionMenu flat title={x.unit_tag} items={[
                      canWrite(d, 'assets_edit') && { icon: 'create-outline', label: 'Edit tag or serial', onPress: () => setU({ kind: 'edit', unit: x, unit_tag: x.unit_tag, serial_number: x.serial_number }) },
                      canWrite(d, 'assets_edit') && { icon: 'location-outline', label: 'Move to another place', onPress: () => setU({ kind: 'transfer', unit: x, location: x.location, note: '' }) },
                      canWrite(d, 'assets_edit') && { icon: 'person-outline', label: 'Hand to someone', onPress: () => setU({ kind: 'assign', unit: x, custodian: x.custodian, note: '' }) },
                      canWrite(d, 'assets_edit') && { icon: 'swap-horizontal-outline', label: 'Status or condition', onPress: () => setU({ kind: 'status', unit: x, status: x.status, condition: x.condition, note: '' }) },
                      canWrite(d, 'assets_loans') && !x.on_loan && { icon: 'exit-outline', label: 'Lend out', onPress: () => setU({ kind: 'checkout', unit: x, borrower: '', purpose: '', due_back: '', note: '' }) },
                      canWrite(d, 'assets_loans') && x.on_loan && x.return_url && { icon: 'enter-outline', label: 'Mark returned', onPress: () => run(x.return_url, {}) },
                      canWrite(d, 'assets_dispose') && { icon: 'trash-bin-outline', label: 'Dispose', onPress: () => setU({ kind: 'dispose', unit: x, disposal_amount: '', disposed_on: '', disposal_note: '', method: 'Cash' }) },
                      canWrite(d, 'assets_delete') && { icon: 'trash-outline', label: 'Delete (registered by mistake)', danger: true, onPress: async () => {
                        if (await confirm(`Delete ${x.unit_tag}?`, 'The unit and its history go for good. Dispose it instead to keep the history.', 'Delete')) run(x.delete_url, {});
                      } },
                    ]} /> : null}
                  </View>} />
              ))}
              {canWrite(d, 'assets_create') && a.add_units_url && !a.is_disposed ? <Button title="Add units" icon="add" kind="soft" style={{ marginTop: 10 }} onPress={addUnits} /> : null}
            </Panel>
          ) : null}
          <Panel icon="construct-outline" title="Maintenance">
            {!a.maintenance?.length ? <Text style={{ color: C.muted }}>No repairs or services logged.</Text> : a.maintenance.map((x: any, i: number) => (
              <Line key={x.id} first={!i} lead={<IconDot icon="construct-outline" tone="amber" />} title={x.problem || x.action_taken || 'Service'}
                sub={[x.started_on || x.created_at, x.status, x.technician, x.cost ? naira(x.cost) : '', x.action_taken].filter(Boolean).join(' · ')}
                right={canWrite(d, 'assets_maintenance') && x.delete_url ? <Pressable accessibilityLabel="Delete this record" hitSlop={8} onPress={async () => {
                  if (await confirm('Delete this maintenance record?', x.problem || '', 'Delete')) run(x.delete_url, {});
                }}><Icon name="trash-outline" size={18} color={C.faint} /></Pressable> : undefined} />
            ))}
          </Panel>
          {a.timeline?.length ? (
            <Panel icon="time-outline" title="History">
              {a.timeline.map((x: any, i: number) => (
                <Line key={x.id} first={!i} title={`${x.event_type.replace(/_/g, ' ').replace(/^\w/, (c: string) => c.toUpperCase())}${x.unit_tag ? ` · ${x.unit_tag}` : ''}`}
                  sub={[x.created_at, x.created_by && `by ${x.created_by}`, x.status_before && x.status_after && x.status_before !== x.status_after ? `${x.status_before} → ${x.status_after}` : '',
                    x.location_before !== x.location_after && x.location_after ? `to ${x.location_after}` : '', x.quantity_delta ? `${x.quantity_delta > 0 ? '+' : ''}${x.quantity_delta}` : '', x.note].filter(Boolean).join(' · ')} />
              ))}
            </Panel>
          ) : null}
          <Sheet open={!!u} title={u ? ({ add: 'Add units', edit: `Edit ${u.unit?.unit_tag}`, transfer: `Move ${u.unit?.unit_tag}`, assign: `Hand ${u.unit?.unit_tag} to…`, status: u.unit?.unit_tag, checkout: `Lend ${u.unit?.unit_tag}`, dispose: `Dispose ${u.unit?.unit_tag}` } as any)[u.kind] : ''} onClose={() => setU(null)}>
            {u ? (
              <>
                {u.kind === 'add' ? (
                  <>
                    <Seg value={u.batch ? 'batch' : 'one'} onChange={(v) => setU({ ...u, batch: v === 'batch' })} options={[{ value: 'one', label: 'One unit' }, { value: 'batch', label: 'Several, numbered' }]} />
                    {u.batch ? (
                      <F2 a={<Field label="How many" value={u.count} keyboardType="number-pad" onChangeText={(v) => setU({ ...u, count: int(v) })} />}
                        b={<Field label="Tag starts with" value={u.prefix} autoCapitalize="characters" onChangeText={(v) => setU({ ...u, prefix: v.toUpperCase() })} placeholder="e.g. HPL" />} />
                    ) : (
                      <F2 a={<Field label="Tag" value={u.unit_tag} autoCapitalize="characters" onChangeText={(v) => setU({ ...u, unit_tag: v })} placeholder="Blank = next number" />}
                        b={<Field label="Serial number" value={u.serial_number} onChangeText={(v) => setU({ ...u, serial_number: v })} />} />
                    )}
                    {u.batch ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>Tags carry on from the last number used, e.g. {(u.prefix || 'TAG').trim()}-00001, -00002…</Text> : null}
                    <F2 a={<Select label="Status" value={u.status} options={statuses.map((x) => ({ value: x, label: x }))} onChange={(v) => setU({ ...u, status: v })} />}
                      b={<Select label="Condition" value={u.condition} options={conds.map((x) => ({ value: x, label: x }))} onChange={(v) => setU({ ...u, condition: v })} />} />
                    <F2 a={<Field label="Where" value={u.location} onChangeText={(v) => setU({ ...u, location: v })} />} b={<Field label="In the care of" value={u.custodian} onChangeText={(v) => setU({ ...u, custodian: v })} />} />
                  </>
                ) : null}
                {u.kind === 'edit' ? (
                  <>
                    <Field label="Tag" value={u.unit_tag} autoCapitalize="characters" onChangeText={(v) => setU({ ...u, unit_tag: v })} />
                    <Field label="Serial number" value={u.serial_number} onChangeText={(v) => setU({ ...u, serial_number: v })} />
                    <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 10 }}>The change is recorded in the unit's history.</Text>
                  </>
                ) : null}
                {u.kind === 'transfer' ? <Field label="New place" value={str(u.location)} onChangeText={(v) => setU({ ...u, location: v })} /> : null}
                {u.kind === 'assign' ? <Field label="In the care of" value={str(u.custodian)} onChangeText={(v) => setU({ ...u, custodian: v })} placeholder="Leave blank to unassign" /> : null}
                {u.kind === 'status' ? (
                  <>
                    <Text style={s.label}>Status</Text>
                    <ChoiceChips items={statuses.map((x) => ({ value: x, label: x }))} value={u.status} onChange={(v) => setU({ ...u, status: v || u.status })} />
                    <Text style={s.label}>Condition</Text>
                    <ChoiceChips items={conds.map((x) => ({ value: x, label: x }))} value={u.condition} onChange={(v) => setU({ ...u, condition: v || u.condition })} />
                  </>
                ) : null}
                {u.kind === 'checkout' ? (
                  <>
                    <Field label="Borrower" value={u.borrower} onChangeText={(v) => setU({ ...u, borrower: v })} placeholder="Name of the person" />
                    <Field label="What for" value={u.purpose} onChangeText={(v) => setU({ ...u, purpose: v })} />
                    <DateParts label="Due back" value={u.due_back} onChange={(v) => setU({ ...u, due_back: v })} fromYear={yr} toYear={yr + 1} />
                  </>
                ) : null}
                {u.kind === 'dispose' ? (
                  <>
                    <F2 a={<Field label="Sold for (₦)" value={u.disposal_amount} keyboardType="decimal-pad" onChangeText={(v) => setU({ ...u, disposal_amount: num(v) })} />}
                      b={<Select label="Paid by" value={u.method} options={['Cash', 'Transfer', 'POS'].map((x) => ({ value: x, label: x }))} onChange={(v) => setU({ ...u, method: v || 'Cash' })} />} />
                    <DateParts label="On" value={u.disposed_on} onChange={(v) => setU({ ...u, disposed_on: v })} fromYear={yr - 2} toYear={yr} />
                    <Field label="Why" value={u.disposal_note} onChangeText={(v) => setU({ ...u, disposal_note: v })} />
                  </>
                ) : null}
                {['transfer', 'assign', 'status', 'checkout'].includes(u.kind) ? <Field label="Note" value={u.note} onChangeText={(v) => setU({ ...u, note: v })} /> : null}
                <Button title={u.kind === 'add' ? (u.batch ? `Add ${Number(u.count) || 0} units` : 'Add unit') : 'Save'} icon="checkmark" kind={u.kind === 'dispose' ? 'danger' : 'primary'}
                  disabled={(u.kind === 'edit' && !str(u.unit_tag).trim()) || (u.kind === 'transfer' && !str(u.location).trim()) || (u.kind === 'checkout' && !u.borrower.trim()) || (u.kind === 'add' && u.batch && !(Number(u.count) > 0))}
                  onPress={unitSave} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!m} title="Log maintenance" onClose={() => setM(null)}>
            {m ? (
              <>
                <Field label="Problem" value={m.problem} onChangeText={(v) => setM({ ...m, problem: v })} placeholder="e.g. Lamp not working" />
                <Field label="What was done" value={m.action_taken} onChangeText={(v) => setM({ ...m, action_taken: v })} />
                <F2 a={<Select label="Status" value={m.status} options={['Scheduled', 'In Progress', 'Completed', 'Cancelled'].map((x) => ({ value: x, label: x }))} onChange={(v) => setM({ ...m, status: v })} />}
                  b={<Field label="Cost (₦)" value={m.cost} keyboardType="decimal-pad" onChangeText={(v) => setM({ ...m, cost: num(v) })} />} />
                <Field label="Technician" value={m.technician} onChangeText={(v) => setM({ ...m, technician: v })} />
                <DateParts label="Started" value={m.started_on} onChange={(v) => setM({ ...m, started_on: v })} fromYear={yr - 2} toYear={yr} />
                <DateParts label="Finished" value={m.completed_on} onChange={(v) => setM({ ...m, completed_on: v })} fromYear={yr - 2} toYear={yr} />
                <DateParts label="Next service due" value={m.next_maintenance_on} onChange={(v) => setM({ ...m, next_maintenance_on: v })} fromYear={yr} toYear={yr + 3} />
                <Button title="Save" icon="checkmark" disabled={!m.problem.trim() && !m.action_taken.trim()} onPress={async () => { if (await run(a.add_maintenance_url, m)) setM(null); }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

const AUDIT_STATE_TINT: Record<string, any> = { Pending: 'slate', Verified: 'green', Missing: 'rose', Damaged: 'amber', 'Wrong Location': 'sky', Unexpected: 'violet' };

/** A physical asset audit: start it, tick each asset off, complete it. */
export function SalesAssetAuditScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = { ...(p.data || {}), perms: route.params?.perms };
  const [mark, setMark] = useState<any>(null);
  const states: string[] = route.params?.states || ['Verified', 'Missing', 'Damaged', 'Wrong Location'];
  return (
    <PageView p={p}>{() => {
      const a = p.data.audit || {};
      const w = canWrite(d, 'assets_audit');
      const items = a.items || [];
      const checked = items.filter((x: any) => x.state !== 'Pending').length;
      return (
        <>
          <Head title={a.name} sub={`${a.status} · ${checked} of ${items.length} checked`}
            right={w ? <ActionMenu items={[
              a.status === 'Draft' && { icon: 'play-outline', label: 'Start the audit', onPress: () => run(a.start_url, {}) },
              a.status !== 'Completed' && { icon: 'checkmark-done-outline', label: 'Complete the audit', onPress: async () => { if (await confirm('Complete this audit?', 'Items left pending are counted as not checked.', 'Complete')) run(a.complete_url, {}); } },
              { icon: 'trash-outline', label: 'Delete audit', danger: true, onPress: async () => { if (await confirm('Delete this audit?', a.name, 'Delete')) { const r = await act(a.delete_url, {}); if (r.ok) navigation.goBack(); else notify('error', r.error); } } },
            ]} /> : undefined} />
          {banner}
          <View style={s.card}><Meter value={checked} max={items.length || 1} color={tfg('#22c55e')} /></View>
          {a.status === 'Draft' && w ? <Button title="Start the audit" icon="play" style={{ marginBottom: 12 }} onPress={() => run(a.start_url, {})} /> : null}
          <View style={LIST_CARD}>
            {items.map((x: any, i: number) => (
              <Line key={x.id} first={!i} lead={<IconDot icon="checkbox-outline" tone="green" />} title={`${x.asset_name}${x.unit_tag ? ` · ${x.unit_tag}` : ''}`}
                sub={[`expected at ${x.expected_location || '—'}`, x.quantity_expected ? `${x.quantity_found ?? '?'} of ${x.quantity_expected} found` : '', x.found_location && x.found_location !== x.expected_location ? `found at ${x.found_location}` : '', x.note].filter(Boolean).join(' · ')}
                onPress={w && a.status === 'In Progress' ? () => setMark({ x, state: x.state === 'Pending' ? 'Verified' : x.state, quantity_found: String(x.quantity_found ?? x.quantity_expected ?? ''), found_location: x.found_location || x.expected_location || '', note: x.note || '' }) : undefined}
                right={<Pill text={x.state} tint={AUDIT_STATE_TINT[x.state] || 'slate'} />} />
            ))}
          </View>
          {a.status === 'Draft' ? <Text style={{ color: C.muted, textAlign: 'center' }}>Start the audit to tick items off.</Text> : null}
          <Sheet open={!!mark} title={mark?.x.asset_name || ''} onClose={() => setMark(null)}>
            {mark ? (
              <>
                <ChoiceChips items={states.filter((s2) => s2 !== 'Pending' && s2 !== 'Unexpected').map((s2) => ({ value: s2, label: s2 }))} value={mark.state} onChange={(v) => setMark({ ...mark, state: v || 'Verified' })} />
                <F2 a={<Field label="How many found" value={mark.quantity_found} keyboardType="number-pad" onChangeText={(v) => setMark({ ...mark, quantity_found: int(v) })} />}
                  b={<Field label="Found at" value={mark.found_location} onChangeText={(v) => setMark({ ...mark, found_location: v })} />} />
                <Field label="Note" value={mark.note} onChangeText={(v) => setMark({ ...mark, note: v })} />
                <Button title="Save" icon="checkmark" onPress={async () => {
                  const { x, ...fields } = mark;
                  if (await run(x.mark_url, fields)) setMark(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Stock batches ───────────────────────── */

const BATCH_TINT: Record<string, any> = { ok: 'green', expiring: 'amber', expired: 'rose', empty: 'slate' };
const BATCH_LABEL: Record<string, string> = { ok: 'In date', expiring: 'Expires soon', expired: 'Expired', empty: 'Used up' };

/** Stock received in batches: batch numbers, serials, what is left and when it expires. */
export function SalesBatchesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/batches');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const [st, setSt] = useState('all');
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      const all: any[] = d.batches || [];
      const count = (k: string) => all.filter((b) => b.status === k).length;
      const list = all.filter((b) => (st === 'all' || b.status === st)
        && (!q.trim() || `${b.product} ${b.batch_no} ${b.serial_number} ${b.supplier} ${b.reference}`.toLowerCase().includes(q.trim().toLowerCase())));
      return (
        <>
          <Head title="Stock batches" sub={`${all.length} batch${all.length === 1 ? '' : 'es'} of batch-tracked products`} />
          <SalesNav navigation={navigation} here="batches" d={d} />
          <Tiles hero items={[
            { label: 'Expire within 30 days', value: count('expiring'), tone: count('expiring') ? 'bad' : 'good' },
            { label: 'Expired, still in stock', value: count('expired'), tone: count('expired') ? 'bad' : 'good' },
          ]} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Product" value={d.applied?.product_id ?? ''} blank="All products" options={(d.options?.products || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ product_id: v })} />
            <Select style={{ flex: 1 }} label="Show used up" value={d.applied?.empty ? '1' : ''} options={[{ value: '', label: 'No' }, { value: '1', label: 'Yes' }]} onChange={(v) => p.go({ empty: v })} />
          </View>
          <Seg value={st} onChange={setSt} options={[{ value: 'all', label: 'All', count: all.length }, { value: 'expiring', label: 'Soon', count: count('expiring') }, { value: 'expired', label: 'Expired', count: count('expired') }, { value: 'ok', label: 'In date' }]} />
          <Search value={q} onChange={setQ} placeholder="Product, batch, serial or supplier" scan="barcode" />
          {!list.length ? <Blank icon="layers-outline" title="No batches" text={all.length ? 'Nothing matches.' : 'Turn on batch tracking for a product, then restock it with a batch number.'} /> : list.map((b) => (
            <View key={b.id} style={s.card}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{b.product}</Text>
                <Pill text={BATCH_LABEL[b.status] || b.status} tint={BATCH_TINT[b.status] || 'slate'} />
              </View>
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>
                {[b.batch_no && `Batch ${b.batch_no}`, b.serial_number && `Serial ${b.serial_number}`, b.received_on && `received ${b.received_on}`, b.supplier].filter(Boolean).join(' · ')}</Text>
              <View style={{ flexDirection: 'row', marginTop: 6 }}>
                <Text style={{ flex: 1, color: C.slate }}>{b.quantity} of {b.original_qty} left{b.unit_cost ? ` · ${n0(b.unit_cost)} each` : ''}</Text>
                {b.expiry_date ? <Text style={{ color: tfg(b.status === 'expired' ? C.bad : b.status === 'expiring' ? C.warn : C.muted), fontWeight: '600' }}>Expires {b.expiry_date}</Text> : null}
              </View>
              <Meter value={b.quantity} max={b.original_qty || 1} color={C.brand} />
            </View>
          ))}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Asset analytics ───────────────────────── */

/** What the school owns: value, where it is, who holds it, what changed. */
export function SalesAssetAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/assets/analytics');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const o = d.overview || {};
      const al = d.alerts || {};
      const f = d.filters || {};
      const opts = d.options || {};
      const groups: [string, string, IconName][] = [['by_category', 'By category', 'pricetags-outline'], ['by_status', 'By status', 'pulse-outline'],
        ['by_section', 'By section', 'school-outline'], ['by_class', 'By class', 'people-outline'], ['by_teacher', 'By person holding them', 'person-outline']];
      return (
        <>
          <Head title="Asset analytics" sub="Value, placement and changes over time" />
          {opts.categories || opts.statuses ? (
            <View style={{ flexDirection: 'row', gap: 8 }}>
              {opts.categories ? <Select style={{ flex: 1 }} label="Category" value={f.category} blank="All" options={opts.categories.map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} /> : null}
              {opts.statuses ? <Select style={{ flex: 1 }} label="Status" value={f.status} blank="All" options={opts.statuses.map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ status: v })} /> : null}
            </View>
          ) : null}
          <Tiles hero items={[
            { label: 'Asset records', value: o.count ?? 0, sub: `${o.quantity ?? 0} items` },
            { label: 'Cost', value: n0(o.total_cost), sub: `book value ${n0(o.total_book)}` },
            o.unassigned_placement ? { label: 'Not placed', value: o.unassigned_placement, sub: 'no class, section or holder', tone: 'bad' } : null,
            o.disposed_units ? { label: 'Disposed', value: o.disposed_units } : null,
          ]} />
          {(al.lost?.length || al.under_repair?.length || al.maintenance_due?.length) ? (
            <Panel icon="warning-outline" title="Needs attention" tone="warn">
              {[['lost', 'Lost'], ['under_repair', 'Under repair'], ['maintenance_due', 'Service due']].map(([k, t]) => (al[k] || []).map((a: any, i: number) => (
                <Line key={`${k}${a.id ?? i}`} title={a.name} sub={[t, a.quantity ? `${a.quantity} item${a.quantity === 1 ? '' : 's'}` : '', a.next_maintenance_on ? `${a.overdue ? 'was due' : 'due'} ${a.next_maintenance_on}` : ''].filter(Boolean).join(' · ')}
                  onPress={a.id ? () => navigation.push('SalesAsset', { url: `/sales/assets/${a.id}/detail`, name: a.name }) : undefined} />
              )))}
            </Panel>
          ) : null}
          {(d.comparison || []).length ? (
            <Panel icon="git-compare-outline" title="Then and now" sub="Items in each category">
              <Table head={['', 'Now', d.comparison[0].last_week_label || 'Last week', d.comparison[0].last_term_label || 'Last term', d.comparison[0].last_session_label || 'Last session']} first={120} col={78}
                rows={d.comparison.map((r: any) => ({ key: r.category, cells: [r.category, String(r.now), r.last_week ?? '—', r.last_term ?? '—', r.last_session ?? '—'].map(String) }))} />
            </Panel>
          ) : null}
          {groups.map(([k, t, ic]) => (d[k] || []).length ? (
            <Panel key={k} icon={ic} title={t}>
              <HBars rows={d[k]} max="auto" label={(r: any) => r.label} value={(r: any) => r.quantity}
                sub={(r: any) => `${r.quantity} items · ${r.count} record${r.count === 1 ? '' : 's'}${r.cost ? ` · ${n0(r.cost)}` : ''}`} />
            </Panel>
          ) : null)}
          {d.recent?.acquired?.length || d.recent?.transferred?.length ? (
            <Panel icon="time-outline" title="Recently">
              {(d.recent.acquired || []).slice(0, 8).map((a: any, i: number) => <Line key={`a${i}`} first={!i} title={a.name} sub={`Added ${a.date} · ${a.quantity} · ${a.category}`} />)}
              {(d.recent.transferred || []).slice(0, 8).map((a: any, i: number) => <Line key={`t${i}`} title={a.name} sub={`Moved ${a.date}: ${a.from || '—'} → ${a.to || '—'}`} />)}
            </Panel>
          ) : null}
        </>
      );
    }}</PageView>
  );
}
