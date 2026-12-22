// Scratch cards parents use to check results: generate and print, filter by
// batch and status, enable/disable/delete, release terms, and the check log.
import React, { useEffect, useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';
import * as Clipboard from 'expo-clipboard';
import { act, canWrite, printPage, useSite } from '../../site';
import { confirm } from '../../confirm';
import { ActionMenu, Banner, Blank, Head, Meter, PageView, SaveBar, Search, Select, Seg, Sheet, Tiles, useNotice } from '../../kit';
import { Button, C, Card, Choices, Icon, s, Text } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

function Switch({ on, onPress, label, disabled }: { on: boolean; onPress: () => void; label: string; disabled?: boolean }) {
  return (
    <Pressable onPress={onPress} disabled={disabled} accessibilityRole="switch" accessibilityState={{ checked: on, disabled }} accessibilityLabel={label} hitSlop={8}
      style={{ width: 46, height: 28, borderRadius: 14, padding: 3, backgroundColor: tbg(on ? '#10b981' : '#cbd5e1'), opacity: disabled ? 0.5 : 1 }}>
      <View style={{ width: 22, height: 22, borderRadius: 11, backgroundColor: tbg('#fff'), marginLeft: on ? 18 : 0 }} />
    </Pressable>
  );
}

function NumField({ label, value, onChange, hint }: { label: string; value: string; onChange: (v: string) => void; hint?: string }) {
  return (
    <View style={{ marginBottom: 12 }}>
      <Text style={s.label}>{label}</Text>
      <TextInput value={value} onChangeText={onChange} keyboardType="number-pad" style={[s.inputWrap, s.input]} accessibilityLabel={label} />
      {hint ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>{hint}</Text> : null}
    </View>
  );
}

function LogRow({ r, big }: { r: any; big?: boolean }) {
  const ok = !!r.success;
  const known = (x: any) => x && x !== '—';
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
      <View style={{ width: 30, height: 30, borderRadius: 15, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(ok ? '#dcfce7' : '#ffe4e6'), marginRight: 10 }}>
        <Icon name={ok ? 'checkmark' : 'close'} size={17} color={tfg(ok ? '#15803d' : '#e11d48')} /></View>
      <View style={{ flex: 1 }}>
        <Text style={{ fontWeight: '700', color: C.ink }}>{known(r.student) ? r.student : 'Unknown student'}</Text>
        <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>
          {big ? [known(r.term) && r.term, known(r.card) && `card ${r.card}`, r.detail].filter(Boolean).join(' · ') : ok ? r.card : (r.detail || 'Failed')}</Text>
      </View>
      <View style={{ alignItems: 'flex-end', marginLeft: 8 }}>
        <Text style={{ color: C.muted, fontSize: 12 }}>{r.when}</Text>
        {big && r.ip ? <Text style={{ color: C.faint, fontSize: 11.5 }}>{r.ip}</Text> : null}
      </View>
    </View>
  );
}

const STATUS = [{ value: '', label: 'All' }, { value: 'unused', label: 'Unused' }, { value: 'used', label: 'Used' }, { value: 'active', label: 'Active' }, { value: 'disabled', label: 'Off' }];

export function ScratchcardsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/scratch-cards/');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [sel, setSel] = useState<Set<number>>(new Set());
  const [sheet, setSheet] = useState<'' | 'gen' | 'rule'>('');
  const [gen, setGen] = useState({ count: '50', max_uses: '5', term_id: '', batch_label: '' });
  const [limit, setLimit] = useState('200');
  const [busy, setBusy] = useState(false);
  useEffect(() => { setSel(new Set()); }, [d]);
  useEffect(() => { if (d && !gen.term_id) { const cur = d.terms.find((t: any) => t.is_current); if (cur) setGen((g) => ({ ...g, term_id: String(cur.id) })); } }, [d]); // eslint-disable-line
  const run = async (url: string, fields: Record<string, any>, after?: (r: any) => void) => {
    setBusy(true);
    const r = await act(url, fields);
    setBusy(false);
    if (r.ok) { notify('success', r.message || 'Done.'); after?.(r); p.refresh(); } else notify('error', r.error || 'Could not do that.');
    return r;
  };
  const can = canWrite(d);
  const generate = () => run(d.generate_url, gen, async (r) => {
    setSheet('');
    if (r.redirect && /\/print/.test(r.redirect)) {
      if (await confirm('Print the new cards?', 'Open the print screen for the cards you just made? You can also save them as a PDF there.', 'Print')) printPage(r.redirect, 'Scratch cards');
    }
  });
  const ruleDelete = async () => {
    const scope = d.batch ? `batch “${d.batch}”` : 'all batches';
    const what = d.status ? `${d.status} cards` : 'cards';
    if (!(await confirm('Delete matching cards?', `Delete up to ${limit} ${what} in ${scope}, oldest first? This can't be undone.`, 'Delete'))) return;
    run(d.bulk_delete_url, { batch: d.batch || '', status: d.status || '', limit }, () => setSheet(''));
  };
  const bulkDelete = async () => {
    if (!(await confirm('Delete cards?', `Delete ${sel.size} selected card(s)? This can't be undone.`, 'Delete'))) return;
    run(d.bulk_delete_url, { ids: [...sel].join(',') });
  };
  const copy = async (pin: string) => { await Clipboard.setStringAsync(pin); notify('success', `Copied ${pin}`); };
  return (
    <PageView p={p} footer={() => sel.size ? (
      <SaveBar text={`${sel.size} selected`} sub="Tap cards to add or remove">
        <Button title="On" kind="ghost" busy={busy} onPress={() => run(d.bulk_toggle_url, { ids: [...sel].join(','), active: '1' })} style={{ minHeight: 44, paddingHorizontal: 12, marginRight: 6 }} label="Enable selected" />
        <Button title="Off" kind="ghost" busy={busy} onPress={() => run(d.bulk_toggle_url, { ids: [...sel].join(','), active: '0' })} style={{ minHeight: 44, paddingHorizontal: 12, marginRight: 6 }} label="Disable selected" />
        <Button title="" icon="trash" kind="danger" busy={busy} onPress={bulkDelete} style={{ minHeight: 44, width: 48 }} label="Delete selected" />
      </SaveBar>
    ) : null}>{() => {
      const st = d.stats;
      const pg = d.pg || { page: 1, pages: 1, total: d.cards.length, per_page: 50 };
      const usedPct = st.capacity ? Math.round((st.used / st.capacity) * 100) : 0;
      const current = d.terms.find((t: any) => t.is_current);
      const go = (over: any) => p.go({ batch: d.batch || '', status: d.status || '', per_page: pg.per_page, page: 1, ...over });
      const allOnPage = d.cards.length > 0 && d.cards.every((c: any) => sel.has(c.id));
      const n = Math.max(0, parseInt(gen.count, 10) || 0); const u = Math.max(0, parseInt(gen.max_uses, 10) || 0);
      return (
        <>
          <Head title="Scratch cards" sub="PINs parents use to check results online" right={<ActionMenu items={[
            can && { icon: 'add-circle', label: 'Generate cards', onPress: () => setSheet('gen') },
            { icon: 'list', label: 'Result check log', onPress: () => navigation.push('ScratchLogs', { url: d.logs_url }) },
            d.print_batch_url && { icon: 'print', label: `Print batch “${d.batch}”`, onPress: () => printPage(d.print_batch_url, 'Scratch cards') },
            can && { icon: 'trash', label: 'Delete matching cards…', onPress: () => setSheet('rule'), danger: true },
          ]} />} />
          {banner}
          {can ? <Button title="Generate cards" icon="add" onPress={() => setSheet('gen')} style={{ marginBottom: 12 }} /> : null}
          <Tiles hero items={[
            { label: 'Ready to sell', value: st.unused, sub: 'active, never used', tone: st.unused < 20 ? 'mid' : 'good' },
            { label: 'Checks used', value: st.used, sub: `${usedPct}% of ${st.capacity}` },
            { label: 'Used up', value: st.exhausted, sub: `of ${st.total} cards` },
            { label: 'Checks this week', value: st.checks_7d, sub: st.failed_7d ? `${st.failed_7d} failed attempts` : 'no failed attempts', tone: st.failed_7d > st.checks_7d && st.failed_7d > 5 ? 'bad' : '' },
          ]} />
          {current && !current.results_published ? (
            <Card style={{ backgroundColor: tbg('#fffbeb'), borderWidth: 1, borderColor: tbd('#fde68a'), shadowOpacity: 0 }}>
              <Text style={{ color: tfg('#92400e'), lineHeight: 20 }}><Text style={{ fontWeight: '800' }}>{current.name}</Text> isn’t released yet, so parents can’t check results with their cards.</Text>
              {can ? <Button title="Release now" icon="lock-open" onPress={() => run(current.publish_url, {})} style={{ marginTop: 10 }} /> : null}
            </Card>
          ) : null}
          {st.failed_7d > 10 && st.failed_7d > st.checks_7d ? (
            <Banner tone="error" text="More failed checks than successful ones this week — someone may be guessing PINs. Review the log." />
          ) : null}
          <Card>
            <Text style={{ fontWeight: '800', color: C.ink, fontSize: 16 }}>Release results</Text>
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>Parents can only check a released term</Text>
            {d.terms.map((t: any) => (
              <View key={t.id} style={[s.row, { paddingVertical: 11 }]}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{t.name}</Text>
                  <Text style={{ color: tfg(t.results_published ? '#047857' : C.muted), fontSize: 12.5 }}>{t.results_published ? 'Released — visible on the checker' : 'Hidden from parents'}{t.is_current ? ' · current term' : ''}</Text>
                </View>
                <Switch on={!!t.results_published} disabled={!can || busy} onPress={() => run(t.publish_url, {})} label={`${t.results_published ? 'Hide' : 'Release'} ${t.name}`} />
              </View>
            ))}
          </Card>
          <Card style={{ paddingBottom: 6 }}>
            <Select label="Batch" value={d.batch || ''} blank="All batches" options={(d.batches || []).map((b: string) => ({ value: b, label: b }))} onChange={(v) => go({ batch: v })} />
            <Seg value={d.status || ''} onChange={(v) => go({ status: v })} options={STATUS} />
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
              {can && d.cards.length ? <Pressable onPress={() => setSel(allOnPage ? new Set() : new Set(d.cards.map((c: any) => c.id)))} style={{ flexDirection: 'row', alignItems: 'center', flex: 1 }}>
                <Icon name={allOnPage ? 'checkbox' : 'square-outline'} size={21} color={tfg(allOnPage ? C.brand : C.faint)} />
                <Text style={{ marginLeft: 8, color: C.slate, fontWeight: '600' }}>Select page</Text></Pressable> : <View style={{ flex: 1 }} />}
              <Text style={{ color: C.muted }}>{pg.total} card{pg.total === 1 ? '' : 's'}</Text>
            </View>
          </Card>
          {d.cards.length ? d.cards.map((c: any) => {
            const on = sel.has(c.id);
            return (
              <Pressable key={c.id} onPress={() => can && setSel((x) => { const nn = new Set(x); nn.has(c.id) ? nn.delete(c.id) : nn.add(c.id); return nn; })}
                style={[s.card, { padding: 14, marginBottom: 10, borderWidth: 2, borderColor: tbd(on ? C.brand : 'transparent'), opacity: c.is_active ? 1 : 0.65 }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  {can ? <Icon name={on ? 'checkbox' : 'square-outline'} size={21} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} /> : null}
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '800', color: C.ink }}>{c.serial}</Text>
                    <Pressable onPress={() => copy(c.pin)} style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4, alignSelf: 'flex-start', backgroundColor: tbg('#f1f5f9'), borderRadius: 8, paddingHorizontal: 8, paddingVertical: 4 }} accessibilityLabel={`Copy PIN for ${c.serial}`}>
                      <Text style={{ fontFamily: 'monospace', color: C.ink, letterSpacing: 1 }}>{c.pin}</Text>
                      <Icon name="copy-outline" size={15} color={C.brand} style={{ marginLeft: 6 }} />
                    </Pressable>
                  </View>
                  <Switch on={!!c.is_active} disabled={!can || busy} onPress={() => run(c.toggle_url, {})} label={`${c.is_active ? 'Disable' : 'Enable'} ${c.serial}`} />
                </View>
                <Meter value={c.used_count} max={c.max_uses} color={tfg(c.uses_left === 0 ? '#ef4444' : c.used_count ? '#f59e0b' : '#10b981')} />
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 5 }}>
                  {c.used_count}/{c.max_uses} used{c.uses_left === 0 ? ' · used up' : ''} · {c.term_name === 'Any' ? 'Any term' : c.term_name} · {c.batch_label !== '—' ? c.batch_label : 'No batch'}{c.student_name ? ` · 🔒 ${c.student_name}` : ''}</Text>
              </Pressable>
            );
          }) : (
            <Blank icon="ticket-outline" title="No cards here" text={d.batch || d.status ? 'No cards match these filters.' : 'Generate your first batch of scratch cards to sell to parents.'} />
          )}
          {pg.pages > 1 ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12, gap: 8 }}>
              <Button title="" icon="chevron-back" kind="ghost" disabled={!pg.has_prev} onPress={() => go({ page: pg.page - 1 })} style={{ width: 48, minHeight: 44 }} label="Previous page" />
              <Text style={{ flex: 1, textAlign: 'center', color: C.slate }}>Page {pg.page} of {pg.pages}</Text>
              <Button title="" icon="chevron-forward" kind="ghost" disabled={!pg.has_next} onPress={() => go({ page: pg.page + 1 })} style={{ width: 48, minHeight: 44 }} label="Next page" />
            </View>
          ) : null}
          {pg.pages > 1 || pg.per_page !== 50 ? <Choices value={Number(pg.per_page)} onChange={(v) => go({ per_page: v })} items={[50, 100, 200].map((x) => ({ value: x, label: `${x} per page` }))} /> : null}
          {d.batch_summary?.length ? (
            <Card>
              <Text style={{ fontWeight: '800', color: C.ink, fontSize: 16 }}>Batches</Text>
              <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>Tap one to see its cards</Text>
              {d.batch_summary.map((b: any) => (
                <Pressable key={b.label || '_'} disabled={!b.label} onPress={() => go({ batch: b.label })} style={{ paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                  <View style={{ flexDirection: 'row' }}>
                    <Text style={{ flex: 1, fontWeight: '700', color: tfg((d.batch || '') === b.label ? C.brand : C.ink) }}>{b.label || 'No batch name'}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{b.checks}/{b.capacity}</Text>
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{b.cards} cards · {b.unused} unused · {b.created}</Text>
                  <Meter value={b.checks} max={b.capacity} color={tfg(b.capacity && b.checks / b.capacity > 0.8 ? '#ef4444' : C.brand)} />
                </Pressable>
              ))}
            </Card>
          ) : null}
          {d.recent?.length ? (
            <Card>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, fontWeight: '800', color: C.ink, fontSize: 16 }}>Latest checks</Text>
                <Pressable onPress={() => navigation.push('ScratchLogs', { url: d.logs_url })}><Text style={{ color: C.brand, fontWeight: '700' }}>See all</Text></Pressable>
              </View>
              {d.recent.map((r: any, i: number) => <LogRow key={i} r={r} />)}
            </Card>
          ) : null}
          <Sheet open={sheet === 'gen'} title="Generate scratch cards" onClose={() => setSheet('')}>
            <NumField label="How many cards" value={gen.count} onChange={(v) => setGen((g) => ({ ...g, count: v }))} />
            <Choices value={gen.count} onChange={(v) => setGen((g) => ({ ...g, count: v }))} items={['20', '50', '100', '200'].map((x) => ({ value: x, label: x }))} />
            <NumField label="Checks per card" value={gen.max_uses} onChange={(v) => setGen((g) => ({ ...g, max_uses: v }))} hint="How many times a parent can check results with one card." />
            <Select label="Works for" value={gen.term_id} blank="Any term" onChange={(v) => setGen((g) => ({ ...g, term_id: String(v) }))}
              options={d.terms.map((t: any) => ({ value: String(t.id), label: t.name + (t.is_current ? ' (current)' : '') }))} />
            <Text style={s.label}>Batch name (optional)</Text>
            <TextInput value={gen.batch_label} onChangeText={(v) => setGen((g) => ({ ...g, batch_label: v }))} maxLength={60} placeholder="e.g. Third term sales" placeholderTextColor={C.faint} style={[s.inputWrap, s.input, { marginBottom: 12 }]} />
            <Text style={{ color: C.slate, marginBottom: 12 }}>🎟 {n} card{n === 1 ? '' : 's'} · {n * u} result checks in total</Text>
            <Button title="Generate" icon="print" busy={busy} onPress={generate} />
          </Sheet>
          <Sheet open={sheet === 'rule'} title="Delete matching cards" onClose={() => setSheet('')}>
            <Text style={{ color: C.slate, marginBottom: 12, lineHeight: 20 }}>Deletes <Text style={{ fontWeight: '800' }}>{d.status ? `${d.status} cards` : 'cards'}</Text> in <Text style={{ fontWeight: '800' }}>{d.batch ? `batch “${d.batch}”` : 'all batches'}</Text> (your current filters), oldest first. The check log is kept.</Text>
            <NumField label="At most" value={limit} onChange={setLimit} />
            <Button title="Delete matching cards" icon="trash" kind="danger" busy={busy} onPress={ruleDelete} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

export function ScratchLogsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/scratch-cards/logs');
  const [show, setShow] = useState('all');
  const [q, setQ] = useState('');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const ok = d.rows.filter((r: any) => r.success).length;
      const t = q.trim().toLowerCase();
      const rows = d.rows.filter((r: any) => (show === 'all' || (show === 'ok' ? r.success : !r.success))
        && (!t || [r.student, r.card, r.ip, r.detail].join(' ').toLowerCase().includes(t)));
      return (
        <>
          <Head title="Result check log" sub="Every attempt on the public result checker (latest 500)" />
          <Tiles hero items={[
            { label: 'Attempts', value: d.rows.length },
            { label: 'Successful', value: ok, tone: 'good' },
            { label: 'Failed', value: d.rows.length - ok, tone: d.rows.length - ok ? 'bad' : '' },
          ]} />
          <Search value={q} onChange={setQ} placeholder="Student, card, IP…" />
          <Seg value={show} onChange={setShow} options={[{ value: 'all', label: 'All' }, { value: 'ok', label: 'Successful' }, { value: 'fail', label: 'Failed' }]} />
          {rows.length ? <Card style={{ paddingVertical: 4 }}>{rows.map((r: any, i: number) => <LogRow key={i} r={r} big />)}</Card>
            : <Blank icon="list-outline" title={d.rows.length ? 'Nothing matches' : 'No checks yet'} text={d.rows.length ? 'Try a different search or filter.' : 'Checks appear here once parents start using their cards.'} />}
        </>
      );
    }}</PageView>
  );
}
