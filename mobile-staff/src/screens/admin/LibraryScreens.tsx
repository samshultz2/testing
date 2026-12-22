import React, { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Image, Linking, Pressable, ScrollView, View } from 'react-native';
import { afterTouch } from '../../touch';
import * as ImagePicker from 'expo-image-picker';
import { cameraAllowed } from '../../camera';
import * as DocumentPicker from 'expo-document-picker';
import { confirm } from '../../confirm';
import { api } from '../../api';
import { act, canWrite, download, upload, useSite, withQuery } from '../../site';
import { ActionMenu, Blank, Check, Head, PageView, Search, Seg, Select, Sheet, Tiles, useNotice, KeyHero, LIST_CARD } from '../../kit';
import { Button, C, Field, Icon, IconName, naira, s, Text } from '../../ui';
import { HBars, Panel, Table } from '../results/charts';
import { ChoiceChips, DateParts } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { Line, Pill, useRefocus, useRun } from './HrScreens';
import { tbg, tfg, tbd } from '../../theme';
import { scanCode } from '../../native';
import { useAuth } from '../../auth';
import { LibDeskScreen } from './LibDeskScreen';

/* Library: the dashboard, catalogue (add, edit, copies, ISBN look-up),
 * issuing and returning books, renewals, lost and damaged books, borrowers,
 * reservations, class reading lists, reports and settings — the website's
 * Library section, screen for screen. */

const B = '/library';

const NAV: [string, string, string, IconName, string?][] = [
  ['dashboard', 'Overview', 'LibHome', 'grid-outline'],
  ['books', 'Books', 'LibBooks', 'book-outline', 'catalogue_view'],
  ['issue', 'Issue', 'LibIssue', 'arrow-forward-circle-outline', 'circulation_issue'],
  ['loans', 'Loans', 'LibLoans', 'swap-horizontal-outline', 'circulation_view'],
  ['borrowers', 'Borrowers', 'LibBorrowers', 'people-outline', 'borrowers_view'],
  ['reservations', 'Holds', 'LibReservations', 'bookmark-outline', 'reservations_view'],
  ['reading_lists', 'Reading lists', 'LibReadingLists', 'list-outline', 'reading_lists_view'],
  ['reports', 'Reports', 'LibReports', 'bar-chart-outline', 'reports_view'],
  ['settings', 'Settings', 'LibSettings', 'settings-outline', 'settings'],
];

/** May this person open a sub-section at all (view level or better)? */
const canSee = (d: any, sub?: string) => {
  const subs = d?.perms?.subs;
  if (!sub || !subs || !subs[sub]) return true;
  return subs[sub].level && subs[sub].level !== 'none';
};

function LibNav({ navigation, here, d }: { navigation: any; here: string; d: any }) {
  const urls = d?.urls || {};
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, marginHorizontal: -16 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 6 }}>
      {NAV.filter(([, , , , sub]) => canSee(d, sub) && (sub !== 'settings' || canWrite(d, 'settings'))).map(([k, label, screen, icon]) => {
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

/** Type to find a book, student or staff member (the website's look-ups). */
export function Lookup({ label, url, value, onPick, placeholder, extra }:
  { label: string; url: string; value: { id: any; label: string } | null; onPick: (v: { id: any; label: string } | null) => void;
    placeholder?: string; extra?: Record<string, any> }) {
  const [q, setQ] = useState('');
  const [hits, setHits] = useState<any[]>([]);
  const [busy, setBusy] = useState(false);
  const timer = useRef<any>(null);
  const seq = useRef(0);
  useEffect(() => () => clearTimeout(timer.current), []);
  const find = (v: string) => {
    setQ(v); clearTimeout(timer.current);
    if (v.trim().length < 2) { setHits([]); return; }
    timer.current = setTimeout(async () => {
      const n = ++seq.current; setBusy(true);
      try {
        const r: any = await api.site(withQuery(url, { ...(extra || {}), q: v.trim() }));
        if (n === seq.current) setHits(Array.isArray(r) ? r : r.students || r.results || []);
      } catch { if (n === seq.current) setHits([]); } finally { if (n === seq.current) setBusy(false); }
    }, 300);
  };
  if (value) {
    return (
      <View style={{ marginBottom: 12 }}>
        <Text style={s.label}>{label}</Text>
        <View style={[s.inputWrap, { backgroundColor: C.soft, borderColor: C.soft }]}>
          <Icon name="checkmark-circle" size={18} color={C.brand} style={{ marginRight: 8 }} />
          <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }} numberOfLines={1}>{value.label}</Text>
          <Pressable accessibilityLabel={`Change ${label.toLowerCase()}`} hitSlop={10} onPress={() => { onPick(null); setQ(''); setHits([]); }}>
            <Icon name="close-circle" size={20} color={C.muted} />
          </Pressable>
        </View>
      </View>
    );
  }
  return (
    <View style={{ marginBottom: 12 }}>
      <Field label={label} value={q} onChangeText={find} placeholder={placeholder || 'Type at least 2 letters'} autoCorrect={false} />
      {busy ? <ActivityIndicator color={C.brand} style={{ marginTop: -4, marginBottom: 6 }} /> : null}
      {hits.length ? (
        <View style={[s.card, { paddingVertical: 4, marginTop: -4 }]}>
          {hits.slice(0, 12).map((h: any, i: number) => (
            <Line key={h.id} first={!i} title={h.label} onPress={() => { onPick({ id: h.id, label: h.label }); setHits([]); }} />
          ))}
        </View>
      ) : q.trim().length >= 2 && !busy ? <Text style={{ color: C.muted, fontSize: 13, marginTop: -4 }}>No match.</Text> : null}
    </View>
  );
}

const LOAN_TINT: Record<string, any> = { Borrowed: 'indigo', Overdue: 'rose', Returned: 'green', Lost: 'rose', Damaged: 'amber' };

/** A loan line with return / renew / lost-or-damaged actions. */
function LoanLine({ l, d, first, navigation, onAct, showBorrower = true }:
  { l: any; d: any; first?: boolean; navigation: any; onAct: (k: 'return' | 'mark', l: any) => void; showBorrower?: boolean }) {
  const open = l.status === 'Borrowed';
  const tag = open && l.is_overdue ? 'Overdue' : l.status;
  return (
    <Line first={first} title={l.book}
      lead={<View style={{ width: 40, height: 40, borderRadius: 14, alignItems: 'center', justifyContent: 'center',
        backgroundColor: tbg(tag === 'Overdue' || tag === 'Lost' || tag === 'Damaged' ? '#ffe4e6' : open ? '#e0e7ff' : '#dcfce7') }}>
        <Icon name={tag === 'Overdue' ? 'alarm-outline' : tag === 'Lost' || tag === 'Damaged' ? 'alert-circle-outline' : open ? 'book-outline' : 'checkmark-done'} size={19}
          color={tfg(tag === 'Overdue' || tag === 'Lost' || tag === 'Damaged' ? '#be123c' : open ? '#4338ca' : '#15803d')} /></View>}
      sub={[showBorrower ? l.student : '', `Out ${l.borrowed}`, open ? `due ${l.due}` : l.returned ? `back ${l.returned}` : '',
        l.is_overdue && open ? `${l.days_overdue} day${l.days_overdue === 1 ? '' : 's'} late` : '',
        l.fine ? `fine ${naira(l.fine)}` : '', l.replacement_cost ? `cost ${naira(l.replacement_cost)}` : '',
        l.renew_count ? `renewed ${l.renew_count}×` : ''].filter(Boolean).join(' · ')}
      right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <View style={{ marginRight: 4 }}><Pill text={tag} tint={LOAN_TINT[tag]} /></View>
        <ActionMenu flat title={l.book} items={[
          open && canWrite(d, 'circulation_return') && { icon: 'arrow-undo-outline', label: 'Return', onPress: () => onAct('return', l) },
          open && canWrite(d, 'circulation_return') && { icon: 'refresh-outline', label: 'Renew', onPress: () => onAct('return', { ...l, renewOnly: true }) },
          open && canWrite(d, 'circulation_return') && { icon: 'alert-circle-outline', label: 'Lost or damaged', onPress: () => onAct('mark', l) },
          showBorrower && !!l.borrower_url && canSee(d, 'borrowers_view') && { icon: 'person-outline', label: 'Borrower history', onPress: () => navigation.push('LibBorrower', { url: l.borrower_url }) },
        ]} />
      </View>} />
  );
}

/** Return, renew and lost/damaged sheets shared by every list of loans. */
function useLoanActions(p: any, d: any, notify: (t: any, m: string) => void) {
  const run = useRun(p, notify);
  const [ret, setRet] = useState<any>(null);
  const [mark, setMark] = useState<any>(null);
  const onAct = async (k: 'return' | 'mark', l: any) => {
    if (k === 'mark') { setMark({ loan: l, kind: 'Lost', cost: '' }); return; }
    if (l.renewOnly) {
      if (await confirm('Renew this loan?', `${l.book} gets another ${d.settings?.loan_days || 14} days.`, 'Renew')) run(l.renew_url, {});
      return;
    }
    if (l.is_overdue && (d.settings?.fine_per_day || 0) > 0) { setRet({ loan: l, waive: false }); return; }
    if (await confirm('Return this book?', `${l.book} from ${l.student}.`, 'Return')) run(l.return_url, {});
  };
  const fine = ret ? Math.round(ret.loan.days_overdue * (d.settings?.fine_per_day || 0) * 100) / 100 : 0;
  const sheets = (
    <>
      <Sheet open={!!ret} title="Return a late book" onClose={() => setRet(null)}>
        {ret ? (
          <>
            <Text style={{ color: C.slate, marginBottom: 10 }}>{ret.loan.book} · {ret.loan.student}. {ret.loan.days_overdue} days late — fine {naira(fine)}.</Text>
            <Check label="Waive the fine" sub="No fine is charged for this return" value={ret.waive} onChange={(v) => setRet({ ...ret, waive: v })} />
            <Button title="Return book" icon="arrow-undo" onPress={async () => { const r = await run(ret.loan.return_url, ret.waive ? { waive: '1' } : {}); if (r) setRet(null); }} />
          </>
        ) : null}
      </Sheet>
      <Sheet open={!!mark} title="Lost or damaged" onClose={() => setMark(null)}>
        {mark ? (
          <>
            <Text style={{ color: C.slate, marginBottom: 10 }}>{mark.loan.book} · {mark.loan.student}. The copy leaves the shelf; a student is billed the cost.</Text>
            <Seg value={mark.kind} onChange={(v) => setMark({ ...mark, kind: v })} options={[{ value: 'Lost', label: 'Lost' }, { value: 'Damaged', label: 'Damaged' }]} />
            <Field label="Replacement cost (₦)" value={mark.cost} keyboardType="decimal-pad" placeholder="The book's price if left empty"
              onChangeText={(v) => setMark({ ...mark, cost: v.replace(/[^\d.]/g, '') })} />
            <Button title={`Mark as ${mark.kind.toLowerCase()}`} icon="alert-circle" kind="danger"
              onPress={async () => { const r = await run(mark.loan.mark_url, { kind: mark.kind, ...(mark.cost ? { cost: mark.cost } : {}) }); if (r) setMark(null); }} />
          </>
        ) : null}
      </Sheet>
    </>
  );
  return { onAct, sheets };
}

/* ───────────────────────── Dashboard ───────────────────────── */

export function LibHomeScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/');
  const { offline, features } = useAuth();
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const loans = useLoanActions(p, d || {}, notify);
  const run = useRun(p, notify);
  if (!d && features.library_desk && (offline || /no connection/i.test(p.error))) return <LibDeskScreen navigation={navigation} route={route} />;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Library" sub={`${d.titles} titles · ${d.copies} copies`}
          right={<ActionMenu items={[
            canWrite(d, 'circulation_issue') && { icon: 'arrow-forward-circle-outline', label: 'Issue a book', onPress: () => navigation.navigate('LibIssue', { url: d.urls.issue }) },
            canWrite(d, 'catalogue_create') && { icon: 'add-circle-outline', label: 'Add a book', onPress: () => navigation.navigate('LibBooks', { url: d.urls.books, add: 1 }) },
            d.overdue > 0 && canWrite(d, 'circulation_remind') && { icon: 'chatbubbles-outline', label: 'Remind parents of late books', onPress: async () => {
              if (await confirm('Draft overdue reminders?', 'A message to the parents of students with late books is drafted for you to check and send.', 'Draft')) run(d.urls.remind_overdue, {});
            } },
            canWrite(d, 'catalogue_export') && { icon: 'download-outline', label: 'Catalogue (CSV)', onPress: () => download(d.urls.export, 'Library catalogue') },
          ]} />} />
        <LibNav navigation={navigation} here="dashboard" d={d} />
        {banner}
        <KeyHero kicker="Available on the shelf" value={d.available} sub={`of ${d.copies} copies`}
          ring={d.copies ? (d.available / d.copies) * 100 : 0} ringLabel="On shelf"
          chips={[[d.on_loan, 'on loan'], [d.active_borrowers, d.active_borrowers === 1 ? 'borrower' : 'borrowers'], [`${d.issued_today}/${d.returned_today}`, 'out/in today']]} />
        <Tiles items={[
          { label: 'Overdue', value: d.overdue, tone: d.overdue ? 'bad' : 'good' },
          (d.res_ready || d.res_queued) ? { label: 'Holds', value: `${d.res_ready} ready`, sub: `${d.res_queued} waiting` } : null,
          (d.lost || d.damaged) ? { label: 'Lost / damaged', value: `${d.lost} / ${d.damaged}`, tone: 'mid' } : null,
        ]} />
        {canWrite(d, 'circulation_issue') ? (
          <Button title="Issue a book" icon="arrow-forward-circle" onPress={() => navigation.navigate('LibIssue', { url: d.urls.issue })} style={{ marginBottom: 8 }} />
        ) : null}
        {features.library_desk ? (
          <Button title="Library desk · works offline" icon="cloud-done-outline" kind="ghost" onPress={() => navigation.navigate('LibDesk')} style={{ marginBottom: 12 }} />
        ) : null}
        {d.overdue_list?.length ? (
          <Panel icon="alert-circle-outline" title="Overdue" tone="warn"
            right={<Pressable onPress={() => navigation.navigate('LibLoans', { url: d.urls.loans + '?status=Overdue' })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
            {d.overdue_list.map((l: any, i: number) => <LoanLine key={l.id} l={l} d={d} first={!i} navigation={navigation} onAct={loans.onAct} />)}
          </Panel>
        ) : null}
        {d.due_soon?.length ? (
          <Panel icon="time-outline" title="Due in the next few days">
            {d.due_soon.map((l: any, i: number) => <LoanLine key={l.id} l={l} d={d} first={!i} navigation={navigation} onAct={loans.onAct} />)}
          </Panel>
        ) : null}
        <Panel icon="swap-horizontal-outline" title="Latest loans"
          right={<Pressable onPress={() => navigation.navigate('LibLoans', { url: d.urls.loans })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
          {!d.recent?.length ? <Text style={{ color: C.muted }}>No books out yet.</Text>
            : d.recent.map((l: any, i: number) => <LoanLine key={l.id} l={l} d={d} first={!i} navigation={navigation} onAct={loans.onAct} />)}
        </Panel>
        {d.most_borrowed?.length ? (
          <Panel icon="trophy-outline" title="Most borrowed">
            <HBars rows={d.most_borrowed} max="auto" label={(r: any) => r.title} value={(r: any) => r.count} sub={(r: any) => `${r.count}×`} />
          </Panel>
        ) : null}
        {d.cat_chart?.length ? (
          <Panel icon="pie-chart-outline" title="Books by category">
            <HBars rows={d.cat_chart} max="auto" label={(r: any) => r.name} value={(r: any) => r.count} sub={(r: any) => String(r.count)}
              onRow={(r: any) => navigation.navigate('LibBooks', { url: withQuery(d.urls.books, { category: r.name }) })} />
          </Panel>
        ) : null}
        <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center' }}>
          Loans last {d.settings?.loan_days} days{d.settings?.fine_per_day ? ` · late fine ${naira(d.settings.fine_per_day)} a day` : ' · no late fine'}</Text>
        {loans.sheets}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Catalogue ───────────────────────── */

const BOOK_FIELDS = ['title', 'subtitle', 'author', 'isbn', 'barcode', 'category', 'subject', 'keywords', 'publisher', 'edition',
  'language', 'shelf', 'rack', 'notes', 'supplier', 'donated_by', 'description', 'condition', 'status', 'source', 'price', 'publication_year'];
const blankBook = () => ({ title: '', author: '', isbn: '', category: '', copies_total: '1', condition: 'Good', status: 'Available', source: 'Purchase', reference_only: false, price: '' });

function BookForm({ f, setF, d, onSave }: { f: any; setF: (f: any) => void; d: any; onSave: (f: any) => Promise<any> }) {
  const [busy, setBusy] = useState(false);
  const [look, setLook] = useState<any>(null);
  const [more, setMore] = useState(false);
  const set = (k: string) => (v: string) => setF({ ...f, [k]: v });
  const fill = (r: any) => {
    const b = r.book || {};
    if (r.found) {
      const keep = (k: string) => (f[k] && String(f[k]).trim() ? f[k] : b[k] || f[k] || '');
      let keywords = keep('keywords');
      if (b.class_level && !String(keywords).toLowerCase().includes(b.class_level.toLowerCase())) keywords = [keywords, b.class_level].filter(Boolean).join(', ');
      setF({ ...f, isbn: r.isbn || b.isbn || f.isbn, barcode: f.barcode || (r.kind && r.kind !== 'isbn' ? r.code : '') || '',
        title: keep('title'), subtitle: keep('subtitle'), author: keep('author'), publisher: keep('publisher'),
        publication_year: f.publication_year || (b.publication_year ? String(b.publication_year) : ''),
        edition: keep('edition'), language: keep('language'), description: keep('description'), subject: keep('subject'), keywords,
        category: f.category || b.category || '' });
    } else if (r.isbn && !f.isbn) setF({ ...f, isbn: r.isbn });
    setLook({ found: r.found, book: r.found ? b : null, existing: r.existing || [], aiUsed: r.ai_used, message: r.message, warning: r.warning });
  };
  const isbn = async (ai?: 'force', code?: string) => {
    setLook({ busy: ai === 'force' ? 'ai' : 'look' });
    try {
      fill(await api.site(withQuery(d.urls.isbn_lookup, { isbn: code || f.isbn, ai })));
    } catch (e: any) { setLook({ error: e?.message || 'Could not look that up.' }); }
  };
  const photo = async (kind: 'camera' | 'library') => {
    if (kind === 'camera') { if (!(await cameraAllowed('photograph the book'))) return; } else {
      const perm = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!perm.granted) { setLook({ error: 'Allow access to your photos to choose one.' }); return; }
    }
    const r = kind === 'camera'
      ? await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.8 })
      : await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    setLook({ busy: 'photo' });
    const res: any = await upload(d.urls.book_photo, { uri: a.uri, name: a.fileName || 'book.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file }, {}, 'photo');
    if (res.ok) fill(res); else setLook({ error: res.error || 'Could not read that photo.' });
  };
  const bk = look?.book;
  const lookMsg = look?.error || (look?.found
    ? `Details filled in from ${(bk?.sources || [bk?.source]).filter(Boolean).join(', ')}.${bk?.ai ? ' The AI found this on the web — check it against the book.' : ''}`
    : look && !look.busy ? `${look.message || 'Not in the online catalogues — common for books published locally.'}${d.book_ai ? (look.aiUsed ? ' The AI web search did not find it either.' : ' Try the AI web search or read it from a photo.') : ''} Or type the details.` : '');
  return (
    <Sheet open={!!f} title={f?.id ? 'Edit book' : 'Add a book'} onClose={() => { setF(null); setLook(null); }}>
      {f ? (
        <>
          <F2 a={<Field label="ISBN or barcode" value={f.isbn} onChangeText={set('isbn')} keyboardType="number-pad" placeholder="Type the number under the barcode" />}
            b={<Button title="Look up" icon="search" kind="soft" busy={look?.busy === 'look'} disabled={!!look?.busy || (f.isbn || '').replace(/\W/g, '').length < 8} style={{ marginTop: 22 }} onPress={() => isbn()} />} />
          <Button title="Scan the barcode" icon="barcode-outline" kind="ghost" disabled={!!look?.busy} style={{ marginBottom: 8 }}
            onPress={async () => { const c = await scanCode(undefined, { kind: 'barcode', title: 'Scan the book', hint: 'The barcode on the back cover (ISBN)' }); if (c) { setF({ ...f, isbn: c }); isbn(undefined, c); } }} />
          {d.book_ai ? (
            <View style={{ flexDirection: 'row', gap: 8, flexWrap: 'wrap', marginBottom: 10 }}>
              <Button title={look?.busy === 'ai' ? 'Searching the web…' : 'Search the web with AI'} icon="globe-outline" kind="ghost" busy={look?.busy === 'ai'}
                disabled={!!look?.busy || (f.isbn || '').replace(/\W/g, '').length < 8} onPress={() => isbn('force')} />
              <Button title={look?.busy === 'photo' ? 'Reading…' : 'Read from a photo'} icon="camera-outline" kind="ghost" busy={look?.busy === 'photo'} disabled={!!look?.busy}
                onPress={() => photo('camera')} />
              <Button title="Choose photo" icon="images-outline" kind="ghost" disabled={!!look?.busy} onPress={() => photo('library')} />
            </View>
          ) : null}
          {look?.busy === 'ai' ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>Searching bookshops and publishers for this exact number — this can take up to a minute.</Text> : null}
          {look && !look.busy ? (
            <View style={{ marginBottom: 10 }}>
              {look.warning ? <Text style={{ color: tfg('#b45309'), fontSize: 13, marginBottom: 4 }}>{look.warning}</Text> : null}
              <Text style={{ color: tfg(look.error ? C.bad : look.found ? (bk?.ai && bk?.confidence === 'low' ? '#b45309' : '#059669') : C.muted), fontSize: 13 }}>{lookMsg}</Text>
              {bk ? (
                <View style={[s.card, { marginTop: 8, padding: 12, flexDirection: 'row', gap: 12 }]}>
                  {bk.cover_url ? <Image source={{ uri: bk.cover_url }} style={{ width: 54, height: 78, borderRadius: 6, backgroundColor: tbg('#f1f5f9') }} resizeMode="cover" />
                    : <View style={{ width: 54, height: 78, borderRadius: 6, backgroundColor: tbg('#f1f5f9'), alignItems: 'center', justifyContent: 'center' }}><Icon name="book-outline" size={24} color={C.muted} /></View>}
                  <View style={{ flex: 1, gap: 3 }}>
                    <Text style={{ color: C.ink, fontWeight: '700' }}>{bk.title}{bk.subtitle ? `: ${bk.subtitle}` : ''}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{[bk.author, bk.publisher, bk.edition, bk.publication_year, bk.page_count ? `${bk.page_count} pages` : '', bk.class_level].filter(Boolean).join(' · ')}</Text>
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 4 }}>
                      {(bk.sources || [bk.source]).filter(Boolean).map((x: string) => <Pill key={x} text={x} tint={/AI/.test(x) ? 'violet' : 'slate'} />)}
                      {bk.ai && bk.confidence ? <Pill text={`${bk.confidence} confidence`} tint={bk.confidence === 'high' ? 'green' : bk.confidence === 'low' ? 'rose' : 'amber'} /> : null}
                    </View>
                    {bk.evidence_url ? (
                      <Pressable onPress={() => Linking.openURL(bk.evidence_url).catch(() => {})} accessibilityRole="link">
                        <Text style={{ color: C.brand, fontSize: 12.5, fontWeight: '700', marginTop: 4 }}>Where it was found ›</Text></Pressable>) : null}
                  </View>
                </View>
              ) : null}
              {(look.existing || []).filter((x: any) => x.id !== f.id).map((x: any) => (
                <View key={x.id} style={[s.card, { marginTop: 8, padding: 12 }]}>
                  <Text style={{ color: C.ink, fontWeight: '700' }}>Already in the library: {x.title}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.copies_available} of {x.copies_total} copies on the shelf. Add copies instead of a second record?</Text>
                  <Button title="Add copies to it" icon="add" kind="soft" style={{ marginTop: 8 }} onPress={() => { setF(null); setLook(null); onSave({ __copies: x }); }} />
                </View>
              ))}
            </View>
          ) : null}
          <Field label="Title" value={f.title} onChangeText={set('title')} />
          <Field label="Author" value={f.author || ''} onChangeText={set('author')} />
          <Text style={s.label}>Category</Text>
          <ChoiceChips items={(d.categories || []).map((c: string) => ({ value: c, label: c }))} value={f.category || ''} onChange={(v) => setF({ ...f, category: v })} />
          <Field label="…or a new category" value={(d.categories || []).includes(f.category) ? '' : f.category || ''} onChangeText={set('category')} placeholder="e.g. Textbook" />
          <F2 a={!f.id ? <Field label="Copies" value={String(f.copies_total ?? '')} keyboardType="number-pad" onChangeText={(v) => setF({ ...f, copies_total: v.replace(/\D/g, '') })} />
              : <Field label="Shelf" value={f.shelf || ''} onChangeText={set('shelf')} />}
            b={<Field label="Price (₦)" value={String(f.price ?? '')} keyboardType="decimal-pad" onChangeText={(v) => setF({ ...f, price: v.replace(/[^\d.]/g, '') })} />} />
          {!f.id ? <Field label="Shelf" value={f.shelf || ''} onChangeText={set('shelf')} placeholder="e.g. A3" /> : null}
          <Check label="Reference only" sub="Read in the library, never borrowed" value={!!f.reference_only} onChange={(v) => setF({ ...f, reference_only: v })} />
          <Pressable onPress={() => setMore(!more)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }}>
            <Text style={{ color: C.brand, fontWeight: '700', flex: 1 }}>{more ? 'Fewer details' : 'More details (subject, publisher, barcode…)'}</Text>
            <Icon name={more ? 'chevron-up' : 'chevron-down'} size={18} color={C.brand} />
          </Pressable>
          {more ? (
            <>
              <Field label="Subtitle" value={f.subtitle || ''} onChangeText={set('subtitle')} />
              <F2 a={<Field label="Subject" value={f.subject || ''} onChangeText={set('subject')} />} b={<Field label="Barcode / accession no." value={f.barcode || ''} onChangeText={set('barcode')} />} />
              <F2 a={<Field label="Publisher" value={f.publisher || ''} onChangeText={set('publisher')} />} b={<Field label="Year" value={String(f.publication_year || '')} keyboardType="number-pad" onChangeText={set('publication_year')} />} />
              <F2 a={<Field label="Edition" value={f.edition || ''} onChangeText={set('edition')} />} b={<Field label="Language" value={f.language || ''} onChangeText={set('language')} />} />
              <F2 a={<Field label="Rack" value={f.rack || ''} onChangeText={set('rack')} />} b={<Field label="Keywords" value={f.keywords || ''} onChangeText={set('keywords')} />} />
              <Select label="Condition" value={f.condition || 'Good'} options={['Good', 'Fair', 'Poor'].map((x) => ({ value: x, label: x }))} onChange={set('condition')} />
              <F2 a={<Select label="Acquired by" value={f.source || 'Purchase'} options={['Purchase', 'Donation'].map((x) => ({ value: x, label: x }))} onChange={set('source')} />}
                b={<Select label="Status" value={f.status || 'Available'} options={['Available', 'Withdrawn'].map((x) => ({ value: x, label: x }))} onChange={set('status')} />} />
              <F2 a={<Field label="Supplier" value={f.supplier || ''} onChangeText={set('supplier')} />} b={<Field label="Donated by" value={f.donated_by || ''} onChangeText={set('donated_by')} />} />
              <Field label="Description" value={f.description || ''} onChangeText={set('description')} multiline />
              <Field label="Notes" value={f.notes || ''} onChangeText={set('notes')} multiline />
            </>
          ) : null}
          <Button title={f.id ? 'Save changes' : 'Add book'} icon="checkmark" busy={busy} disabled={!f.title?.trim()}
            onPress={async () => { setBusy(true); try { if (await onSave(f)) setLook(null); } finally { setBusy(false); } }} />
        </>
      ) : null}
    </Sheet>
  );
}

export function LibBooksScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/books');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const [f, setF] = useState<any>(null);
  const [copies, setCopies] = useState<any>(null);
  const [hold, setHold] = useState<any>(null);
  const timer = useRef<any>(null);
  const opened = useRef(false);
  useEffect(() => {
    if (d && route.params?.add && !opened.current && canWrite(d, 'catalogue_create')) { opened.current = true; setF(blankBook()); }
  }, [d, route.params?.add]);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  const importCsv = async () => {
    if (!(await confirm('Import books from a CSV file?', 'The first row names the columns: title (needed), author, isbn, category, subject, shelf, copies, price…', 'Choose file'))) return;
    const r = await DocumentPicker.getDocumentAsync({ type: ['text/csv', 'text/comma-separated-values', '*/*'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    const res = await upload(d.urls.import, { uri: a.uri, name: a.name || 'books.csv', mimeType: a.mimeType || 'text/csv', file: a.file });
    notify(res.ok ? 'success' : 'error', res.ok ? res.message || 'Books imported.' : res.error);
    if (res.ok) p.refresh();
  };
  const edit = async (b: any) => {
    try {
      const r: any = await api.site(b.edit_url);
      const x = r.book || {};
      setF({ ...x, id: b.id, price: x.price ? String(x.price) : '', publication_year: x.publication_year ? String(x.publication_year) : '' });
    } catch (e: any) { notify('error', e?.message || 'Could not open this book.'); }
  };
  const save = async (x: any) => {
    if (x.__copies) { setCopies({ book: { id: x.__copies.id, title: x.__copies.title, copies_total: x.__copies.copies_total }, count: '1' }); return false; }
    const fields: Record<string, any> = {};
    BOOK_FIELDS.forEach((k) => { if (x[k] !== undefined) fields[k] = x[k]; });
    if (x.reference_only) fields.reference_only = '1';
    if (!x.id) fields.copies_total = x.copies_total || '1';
    const r = await run(x.id ? `${B}/books/${x.id}/edit` : d.urls.add_book, fields);
    if (r) setF(null);
    return !!r;
  };
  return (
    <PageView p={p}>{() => {
      const list = d.books || [];
      return (
        <>
          <Head title="Books" sub={`${list.length} title${list.length === 1 ? '' : 's'}`}
            right={<ActionMenu items={[
              canWrite(d, 'catalogue_create') && { icon: 'add-circle-outline', label: 'Add a book', onPress: () => setF(blankBook()) },
              canWrite(d, 'catalogue_import') && { icon: 'cloud-upload-outline', label: 'Import books from a CSV file', onPress: importCsv },
              canWrite(d, 'catalogue_export') && { icon: 'download-outline', label: 'Catalogue (CSV)', onPress: () => download(d.urls.export, 'Library catalogue') },
            ]} />} />
          <LibNav navigation={navigation} here="books" d={d} />
          {banner}
          <Search value={q ?? d.q ?? ''} onChange={onQ} placeholder="Title, author, ISBN, barcode, subject" scan="barcode" />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Category" value={d.category} blank="All" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} />
            {d.subjects?.length ? <Select style={{ flex: 1 }} label="Subject" value={d.subject} blank="All" options={d.subjects.map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ subject: v })} /> : null}
          </View>
          <Check label="On the shelf now" sub="Only books with a copy to lend" value={d.avail === '1'} onChange={(v) => p.go({ avail: v ? '1' : '' })} />
          {!list.length ? (
            <Blank icon="book-outline" title="No books" text={d.q || d.category || d.avail ? 'Nothing matches these filters.' : 'Add the books in your library to lend them out.'}>
              {canWrite(d, 'catalogue_create') && !d.q ? <Button title="Add a book" icon="add" onPress={() => setF(blankBook())} /> : null}
            </Blank>
          ) : (
            <View style={LIST_CARD}>
              {list.map((b: any, i: number) => {
                const out = (b.copies_available || 0) <= 0;
                return (
                  <Line key={b.id} first={!i} title={b.title}
                    lead={<View style={{ width: 40, height: 48, borderRadius: 8, backgroundColor: tbg(b.reference_only ? '#e2e8f0' : out ? '#ffe4e6' : '#e0e7ff'), alignItems: 'center', justifyContent: 'center' }}>
                      <Icon name="book" size={19} color={tfg(b.reference_only ? '#475569' : out ? '#be123c' : '#4338ca')} /></View>}
                    sub={[b.author, b.category, b.shelf ? `shelf ${b.shelf}${b.rack ? '/' + b.rack : ''}` : '', b.isbn].filter(Boolean).join(' · ')}
                    right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ alignItems: 'flex-end', marginRight: 4 }}>
                        {b.reference_only ? <Pill text="Reference" tint="slate" /> : <Pill text={`${b.copies_available}/${b.copies_total}`} tint={out ? 'rose' : 'green'} />}
                      </View>
                      <ActionMenu flat title={b.title} items={[
                        !b.reference_only && !out && canWrite(d, 'circulation_issue') && { icon: 'arrow-forward-circle-outline', label: 'Issue this book', onPress: () => navigation.navigate('LibIssue', { url: `${B}/issue?book_id=${b.id}`, book: { id: b.id, label: b.title } }) },
                        !b.reference_only && canWrite(d, 'reservations_create') && { icon: 'bookmark-outline', label: 'Reserve for someone', onPress: () => setHold({ book: b, type: 'student', who: null }) },
                        canWrite(d, 'catalogue_edit') && { icon: 'create-outline', label: 'Edit', onPress: () => edit(b) },
                        canWrite(d, 'catalogue_create') && { icon: 'add-outline', label: 'Add copies', onPress: () => setCopies({ book: b, count: '1' }) },
                        canWrite(d, 'catalogue_delete') && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: async () => {
                          if (await confirm(`Delete "${b.title}"?`, 'It leaves the catalogue. Past loans stay in the records.', 'Delete')) run(b.delete_url, {});
                        } },
                      ]} />
                    </View>} />
                );
              })}
            </View>
          )}
          <BookForm f={f} setF={setF} d={d} onSave={save} />
          <Sheet open={!!copies} title="Add copies" onClose={() => setCopies(null)}>
            {copies ? (
              <>
                <Text style={{ color: C.slate, marginBottom: 10 }}>{copies.book.title} — {copies.book.copies_total} cop{copies.book.copies_total === 1 ? 'y' : 'ies'} now.</Text>
                <Field label="How many more" value={copies.count} keyboardType="number-pad" onChangeText={(v) => setCopies({ ...copies, count: v.replace(/\D/g, '') })} />
                <Button title="Add copies" icon="add" disabled={!Number(copies.count)} onPress={async () => { const r = await run(`${B}/books/${copies.book.id}/add-copies`, { count: copies.count }); if (r) setCopies(null); }} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!hold} title="Reserve a book" onClose={() => setHold(null)}>
            {hold ? (
              <>
                <Text style={{ color: C.slate, marginBottom: 10 }}>{hold.book.title}. The borrower is told when a copy is ready.</Text>
                <Seg value={hold.type} onChange={(v) => setHold({ ...hold, type: v, who: null })} options={[{ value: 'student', label: 'Student' }, { value: 'staff', label: 'Staff' }]} />
                <Lookup label={hold.type === 'staff' ? 'Staff member' : 'Student'} url={hold.type === 'staff' ? d.urls.staff_search : d.urls.student_search}
                  value={hold.who} onPick={(v) => setHold({ ...hold, who: v })} placeholder="Name or ID" />
                <Button title="Reserve" icon="bookmark" disabled={!hold.who} onPress={async () => {
                  const r = await run(d.urls.reserve, { book_id: hold.book.id, borrower_type: hold.type, [hold.type === 'staff' ? 'staff_id' : 'student_id']: hold.who.id });
                  if (r) setHold(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Issue ───────────────────────── */

export function LibIssueScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/issue');
  const { offline, features } = useAuth();
  const { notify, banner } = useNotice();
  const d = p.data;
  const [type, setType] = useState<'student' | 'staff'>('student');
  const [who, setWho] = useState<any>(null);
  const [book, setBook] = useState<any>(route.params?.book || null);
  const [code, setCode] = useState('');
  const [due, setDue] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d?.preset?.id && !book) setBook({ id: d.preset.id, label: d.preset.title || d.preset.label }); }, [d]);
  const scan = async (given?: string) => {
    const c = (given || code).trim();
    try {
      const r: any = await api.site(withQuery(d.urls.barcode_lookup, { code: c }));
      const b = r.book || r;
      if (b && b.id) { setBook({ id: b.id, label: b.title || b.label }); setCode(''); } else notify('error', r.error || 'No book has that code.');
    } catch (e: any) { notify('error', e?.message || 'No book has that code.'); }
  };
  if (!d && features.library_desk && (offline || /no connection/i.test(p.error))) return <LibDeskScreen navigation={navigation} route={route} />;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Issue a book" sub={`Due back in ${d.settings?.loan_days} days unless you change it`} />
        <LibNav navigation={navigation} here="issue" d={d} />
        {banner}
        <View style={s.card}>
          <Seg value={type} onChange={(v) => { setType(v); setWho(null); }} options={[{ value: 'student', label: 'Student' }, { value: 'staff', label: 'Staff' }]} />
          <Lookup label={type === 'staff' ? 'Staff member' : 'Student'} url={type === 'staff' ? d.urls.staff_search : d.urls.student_search}
            value={who} onPick={setWho} placeholder="Name or ID" />
          <Lookup label="Book" url={d.urls.book_search} value={book} onPick={setBook} placeholder="Title or author" />
          {!book ? (
            <F2 a={<Field label="…or type its barcode / ISBN" value={code} onChangeText={setCode} autoCapitalize="characters" />}
              b={<Button title="Find" icon="search" kind="soft" disabled={!code.trim()} style={{ marginTop: 22 }} onPress={() => scan()} />} />
          ) : null}
          {!book ? (
            <Button title="Scan the book's barcode" icon="barcode-outline" kind="ghost" style={{ marginBottom: 8 }}
              onPress={async () => { const c = await scanCode(navigation, { kind: 'barcode', title: 'Scan the book' }); if (c) { setCode(c); scan(c); } }} />
          ) : null}
          <DateParts label="Due back" value={due || d.default_due} onChange={setDue} fromYear={new Date().getFullYear()} toYear={new Date().getFullYear() + 1} />
          <Button title="Issue book" icon="arrow-forward-circle" busy={busy} disabled={!who || !book} style={{ marginTop: 8 }} onPress={async () => {
            setBusy(true);
            const r = await act(d.submit_url, { book_id: book.id, borrower_type: type, [type === 'staff' ? 'staff_id' : 'student_id']: who.id, due_date: due || d.default_due });
            setBusy(false);
            notify(r.ok ? 'success' : 'error', r.ok ? r.message || 'Issued.' : r.error);
            if (r.ok) { setBook(null); setDue(''); }
          }} />
        </View>
        <Button title="Books out now" icon="swap-horizontal-outline" kind="ghost" onPress={() => navigation.navigate('LibLoans', { url: d.urls.loans })} />
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Loans ───────────────────────── */

export function LibLoansScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/loans');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const loans = useLoanActions(p, d || {}, notify);
  const run = useRun(p, notify);
  return (
    <PageView p={p}>{() => {
      const list = d.loans || [];
      const c = d.counts || {};
      return (
        <>
          <Head title="Loans" sub={`${c.Borrowed || 0} out · ${c.Overdue || 0} overdue`}
            right={<ActionMenu items={[
              canWrite(d, 'circulation_issue') && { icon: 'arrow-forward-circle-outline', label: 'Issue a book', onPress: () => navigation.navigate('LibIssue', { url: d.urls.issue }) },
              (c.Overdue || 0) > 0 && canWrite(d, 'circulation_remind') && { icon: 'chatbubbles-outline', label: 'Remind parents of late books', onPress: async () => {
                if (await confirm('Draft overdue reminders?', 'A message to the parents of students with late books is drafted for you to check and send.', 'Draft')) run(d.urls.remind_overdue, {});
              } },
            ]} />} />
          <LibNav navigation={navigation} here="loans" d={d} />
          {banner}
          <ChoiceChips value={d.status} onChange={(v) => p.go({ status: v || 'all' })} items={[
            { value: 'Borrowed', label: `Out ${c.Borrowed ?? ''}` }, { value: 'Overdue', label: `Overdue ${c.Overdue ?? ''}` },
            { value: 'Returned', label: 'Returned' }, { value: 'Lost', label: `Lost ${c.Lost ?? ''}` },
            { value: 'Damaged', label: `Damaged ${c.Damaged ?? ''}` }, { value: 'all', label: 'All' }]} />
          {!list.length ? <Blank icon="swap-horizontal-outline" title="No loans here" text="Books issued from the library show here." /> : (
            <View style={LIST_CARD}>
              {list.map((l: any, i: number) => <LoanLine key={l.id} l={l} d={d} first={!i} navigation={navigation} onAct={loans.onAct} />)}
            </View>
          )}
          {loans.sheets}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Borrowers ───────────────────────── */

export function LibBorrowersScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/borrowers');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const [q, setQ] = useState<string | null>(null);
  const timer = useRef<any>(null);
  const onQ = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v })), 400); };
  return (
    <PageView p={p}>{() => {
      const list = d.borrowers || [];
      return (
        <>
          <Head title="Borrowers" sub={`${list.length} with library history`} />
          <LibNav navigation={navigation} here="borrowers" d={d} />
          <Search value={q ?? d.q ?? ''} onChange={onQ} placeholder="Name or ID" scan="barcode" />
          <Seg value={d.type || ''} onChange={(v) => p.go({ type: v })} options={[{ value: '', label: 'Everyone' }, { value: 'student', label: 'Students' }, { value: 'staff', label: 'Staff' }]} />
          {!list.length ? <Blank icon="people-outline" title="No borrowers" text="People who borrow books show here." /> : (
            <View style={LIST_CARD}>
              {list.map((b: any, i: number) => (
                <Line key={`${b.type}${b.id}`} first={!i} title={b.name} sub={[b.ref, b.class, `${b.total} borrowed`].filter(Boolean).join(' · ')}
                  onPress={() => navigation.push('LibBorrower', { url: b.url })}
                  right={<View style={{ alignItems: 'flex-end' }}>
                    {b.overdue ? <Pill text={`${b.overdue} late`} tint="rose" /> : b.active ? <Pill text={`${b.active} out`} tint="indigo" /> : <Icon name="chevron-forward" size={18} color={C.faint} />}
                  </View>} />
              ))}
            </View>
          )}
        </>
      );
    }}</PageView>
  );
}

export function LibBorrowerScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const loans = useLoanActions(p, d || {}, notify);
  return (
    <PageView p={p}>{() => {
      const b = d.borrower || {};
      const st = d.stats || {};
      return (
        <>
          <Head title={b.name} sub={[b.type === 'staff' ? 'Staff' : 'Student', b.ref, b.class].filter(Boolean).join(' · ')} />
          {banner}
          <Tiles hero items={[
            { label: 'Out now', value: st.out ?? 0 }, { label: 'Overdue', value: st.overdue ?? 0, tone: st.overdue ? 'bad' : 'good' },
            { label: 'Borrowed in all', value: st.total ?? 0 }, { label: 'Fines', value: naira(st.fines || 0), tone: st.fines ? 'mid' : '' },
            (st.lost || st.damaged) ? { label: 'Lost / damaged', value: `${st.lost} / ${st.damaged}`, tone: 'mid' } : null,
          ]} />
          <Panel icon="book-outline" title="Borrowed now">
            {!d.current?.length ? <Text style={{ color: C.muted }}>Nothing out.</Text>
              : d.current.map((l: any, i: number) => <LoanLine key={l.id} l={l} d={d} first={!i} navigation={navigation} onAct={loans.onAct} showBorrower={false} />)}
          </Panel>
          {d.past?.length ? (
            <Panel icon="time-outline" title="Past loans">
              {d.past.map((l: any, i: number) => <LoanLine key={l.id} l={l} d={d} first={!i} navigation={navigation} onAct={loans.onAct} showBorrower={false} />)}
            </Panel>
          ) : null}
          {loans.sheets}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Reservations ───────────────────────── */

const RES_TINT: Record<string, any> = { Ready: 'green', Queued: 'amber', Fulfilled: 'indigo', Cancelled: 'slate', Expired: 'rose' };

export function LibReservationsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/reservations');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const list = d.reservations || [];
      return (
        <>
          <Head title="Reservations" sub="Books held for borrowers" />
          <LibNav navigation={navigation} here="reservations" d={d} />
          {banner}
          <ChoiceChips value={d.status} onChange={(v) => p.go({ status: v || 'open' })} items={[
            { value: 'open', label: 'Open' }, { value: 'Ready', label: 'Ready' }, { value: 'Queued', label: 'Waiting' },
            { value: 'Fulfilled', label: 'Collected' }, { value: 'Cancelled', label: 'Cancelled' }, { value: 'Expired', label: 'Expired' }, { value: 'all', label: 'All' }]} />
          {!list.length ? <Blank icon="bookmark-outline" title="No reservations" text="Reserve a book from the catalogue when every copy is out." /> : (
            <View style={LIST_CARD}>
              {list.map((r: any, i: number) => {
                const open = r.status === 'Ready' || r.status === 'Queued';
                return (
                  <Line key={r.id} first={!i} title={r.book}
                    sub={[r.borrower, `placed ${r.created}`, r.status === 'Ready' && r.expires ? `collect by ${r.expires}` : '', r.status === 'Queued' ? `${r.available} on the shelf` : ''].filter(Boolean).join(' · ')}
                    right={<View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <View style={{ marginRight: 4 }}><Pill text={r.status} tint={RES_TINT[r.status]} /></View>
                      {open ? <ActionMenu flat title={r.book} items={[
                        r.status === 'Ready' && canWrite(d, 'reservations_fulfill') && { icon: 'arrow-forward-circle-outline', label: 'Issue it now', onPress: () => run(r.fulfill_url, {}) },
                        canWrite(d, 'reservations_cancel') && { icon: 'close-circle-outline', label: 'Cancel', danger: true, onPress: async () => { if (await confirm('Cancel this reservation?', `${r.book} for ${r.borrower}.`, 'Cancel it')) run(r.cancel_url, {}); } },
                      ]} /> : null}
                    </View>} />
                );
              })}
            </View>
          )}
          {canWrite(d, 'reservations_create') ? <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center' }}>To reserve, open Books and choose “Reserve for someone” on a title.</Text> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Reading lists ───────────────────────── */

export function LibReadingListsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/reading-lists');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [add, setAdd] = useState<any>(null);
  return (
    <PageView p={p}>{() => {
      const list = d.items || [];
      const groups: [string, any[]][] = [];
      list.forEach((x: any) => { const g = groups.find((y) => y[0] === x.class); if (g) g[1].push(x); else groups.push([x.class, [x]]); });
      const w = canWrite(d, 'reading_lists_manage');
      return (
        <>
          <Head title="Reading lists" sub="Books each class should read"
            right={w ? <ActionMenu items={[{ icon: 'add-circle-outline', label: 'Add a book to a list', onPress: () => setAdd({ class_id: d.class_id || '', book: null, note: '' }) }]} /> : undefined} />
          <LibNav navigation={navigation} here="reading_lists" d={d} />
          {banner}
          <Select label="Class" value={d.class_id} blank="All classes" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} />
          {!list.length ? (
            <Blank icon="list-outline" title="No books on the list" text="Add books for a class to read.">
              {w ? <Button title="Add a book" icon="add" onPress={() => setAdd({ class_id: d.class_id || '', book: null, note: '' })} /> : null}
            </Blank>
          ) : groups.map(([cls, rows]) => (
            <Panel key={cls} icon="school-outline" title={cls}>
              {rows.map((x: any, i: number) => (
                <Line key={x.id} first={!i} title={x.book} sub={[x.author, x.note, x.by ? `added by ${x.by}` : ''].filter(Boolean).join(' · ')}
                  right={w ? <Pressable accessibilityLabel={`Remove ${x.book}`} hitSlop={8} onPress={async () => {
                    if (await confirm('Remove from the list?', `${x.book} · ${cls}`, 'Remove')) run(x.remove_url, {});
                  }}><Icon name="trash-outline" size={18} color={C.faint} /></Pressable> : undefined} />
              ))}
            </Panel>
          ))}
          <Sheet open={!!add} title="Add to a reading list" onClose={() => setAdd(null)}>
            {add ? (
              <>
                <Select label="Class" value={add.class_id} options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => setAdd({ ...add, class_id: v })} />
                <Lookup label="Book" url={d.urls.book_search} value={add.book} onPick={(v) => setAdd({ ...add, book: v })} placeholder="Title or author" />
                <Field label="Note (optional)" value={add.note} onChangeText={(v) => setAdd({ ...add, note: v })} placeholder="e.g. Read chapters 1–5 by mid-term" />
                <Button title="Add to list" icon="add" disabled={!add.class_id || !add.book} onPress={async () => {
                  const r = await run(d.urls.add || d.urls.reading_list_add, { class_id: add.class_id, book_id: add.book.id, note: add.note });
                  if (r) setAdd(null);
                }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Reports ───────────────────────── */

export function LibReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/reports');
  const d = p.data;
  const yr = new Date().getFullYear();
  return (
    <PageView p={p}>{() => {
      const r = d.report || {};
      const cols = r.columns || [];
      const sel = d.sel || {};
      const fmt = (c: any, v: any) => (v == null || v === '' ? '–' : c.money ? naira(Number(v)) : String(v));
      return (
        <>
          <Head title="Library reports" sub={r.title}
            right={canWrite(d, 'reports_export') ? <ActionMenu items={[
              { icon: 'download-outline', label: 'Export (CSV)', onPress: () => download(withQuery(d.urls.export, sel), r.title || 'Library report') },
            ]} /> : undefined} />
          <LibNav navigation={navigation} here="reports" d={d} />
          <View style={[s.card, { paddingBottom: 4 }]}>
            <Select label="Report" value={sel.type} options={(d.report_types || []).map((t: any) => ({ value: t.key, label: t.label }))} onChange={(v) => p.go({ type: v })} />
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Select style={{ flex: 1 }} label="Category" value={sel.category} blank="All" options={(d.categories || []).map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} />
              {d.subjects?.length ? <Select style={{ flex: 1 }} label="Subject" value={sel.subject} blank="All" options={d.subjects.map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ subject: v })} /> : null}
            </View>
            <DateParts label="From" value={sel.from} onChange={(v) => { if (!v || /^\d{4}-\d{2}-\d{2}$/.test(v)) p.go({ from: v }); }} fromYear={yr - 5} toYear={yr} />
            <DateParts label="To" value={sel.to} onChange={(v) => { if (!v || /^\d{4}-\d{2}-\d{2}$/.test(v)) p.go({ to: v }); }} fromYear={yr - 5} toYear={yr} />
          </View>
          {r.summary?.length ? <Tiles items={r.summary.map((x: any) => ({ label: x.label, value: x.value }))} /> : null}
          {!r.rows?.length ? <Blank icon="bar-chart-outline" title="Nothing to show" text="Try another report or date range." /> : (
            <View style={s.card}>
              <Table head={cols.map((c: any) => c.label)} first={170} col={92}
                rows={r.rows.map((row: any, i: number) => ({ key: i, cells: cols.map((c: any) => fmt(c, row[c.key])) }))} />
            </View>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Settings ───────────────────────── */

export function LibSettingsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B + '/settings');
  const { notify, banner } = useNotice();
  const run = useRun(p, notify);
  const d = p.data;
  const [f, setF] = useState<any>(null);
  useEffect(() => { if (d?.settings) setF({ loan_days: String(d.settings.loan_days ?? 14), fine_per_day: String(d.settings.fine_per_day ?? 0) }); }, [d]);
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Library settings" />
        <LibNav navigation={navigation} here="settings" d={d} />
        {banner}
        {f ? (
          <View style={s.card}>
            <Field label="Loan period (days)" value={f.loan_days} keyboardType="number-pad" onChangeText={(v) => setF({ ...f, loan_days: v.replace(/\D/g, '') })} />
            <Field label="Late fine per day (₦)" value={f.fine_per_day} keyboardType="decimal-pad" onChangeText={(v) => setF({ ...f, fine_per_day: v.replace(/[^\d.]/g, '') })} />
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 12 }}>A student's fine or lost-book cost is added to their fees.</Text>
            {canWrite(d, 'settings') ? <Button title="Save" icon="checkmark" disabled={!Number(f.loan_days)} onPress={() => run(d.submit_url, f)} /> : null}
          </View>
        ) : null}
      </>
    )}</PageView>
  );
}
