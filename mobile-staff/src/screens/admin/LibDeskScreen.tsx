import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { Pressable, View } from 'react-native';
import { confirm } from '../../confirm';
import { Banner, Check, Head, Seg, useNotice } from '../../kit';
import { Button, C, Empty, F, Field, Icon, naira, s, Screen, Text } from '../../ui';
import { DateParts } from '../students/common';
import { Line, Pill } from './HrScreens';
import { scanCode } from '../../native';
import { haptic } from '../../native';
import { ago } from '../OfflineScreens';
import {
  addDays, clearLibNotes, deskView, fineFor, lendLocal, LibPack, LibStatus, LLoan, LPerson, onLibStatus, returnLocal,
  syncLibrary, todayIso,
} from '../../offline/library';

/* The library desk: lend and take back books, with or without a connection.
 * Everything is worked out from the copy of the library kept on the phone,
 * and sent to the school in the background. */

const norm = (t: string) => t.toLowerCase().replace(/\s+/g, ' ').trim();
const hit = (q: string, ...xs: string[]) => { const n = norm(q); return xs.some((x) => norm(x || '').includes(n)); };

export function useLibStatus() {
  const [st, setSt] = useState<LibStatus | null>(null);
  useEffect(() => onLibStatus(setSt), []);
  return st;
}

function Pick<T extends { id: number }>({ label, items, value, onPick, render, match, placeholder, extra }:
  { label: string; items: T[]; value: T | null; onPick: (x: T | null) => void; render: (x: T) => [string, string];
    match: (q: string, x: T) => boolean; placeholder: string; extra?: React.ReactNode }) {
  const [q, setQ] = useState('');
  const found = q.trim().length >= 2 ? items.filter((x) => match(q, x)).slice(0, 8) : [];
  if (value) {
    const [t, sub] = render(value);
    return (
      <View style={{ marginBottom: 12 }}>
        <Text style={{ color: C.muted, fontSize: 12.5, fontFamily: F.semi, marginBottom: 6 }}>{label}</Text>
        <View style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }]}>
          <View style={{ flex: 1 }}>
            <Text style={{ fontFamily: F.semi }} numberOfLines={1}>{t}</Text>
            {sub ? <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{sub}</Text> : null}
          </View>
          <Pressable hitSlop={10} onPress={() => onPick(null)} accessibilityLabel={`Change ${label.toLowerCase()}`}>
            <Icon name="close-circle" size={20} color={C.faint} />
          </Pressable>
        </View>
      </View>
    );
  }
  return (
    <View style={{ marginBottom: 12 }}>
      <Field label={label} value={q} onChangeText={setQ} placeholder={placeholder} autoCorrect={false} />
      {extra}
      {found.length ? (
        <View style={[s.card, { paddingVertical: 4, marginTop: -4 }]}>
          {found.map((x, i) => { const [t, sub] = render(x); return <Line key={x.id} first={!i} title={t} sub={sub} onPress={() => { onPick(x); setQ(''); }} />; })}
        </View>
      ) : q.trim().length >= 2 ? <Text style={{ color: C.muted, fontSize: 13, marginTop: -4 }}>No match.</Text> : null}
    </View>
  );
}

export function LibDeskScreen({ navigation, route }: any) {
  const st = useLibStatus();
  const { notify, banner } = useNotice();
  const [v, setV] = useState<LibPack | null>(null);
  const [mode, setMode] = useState<'lend' | 'back'>(route?.params?.mode || 'lend');
  const [type, setType] = useState<'student' | 'staff'>('student');
  const [who, setWho] = useState<LPerson | null>(null);
  const [book, setBook] = useState<any>(null);
  const [due, setDue] = useState('');
  const [q, setQ] = useState('');
  const [waive, setWaive] = useState(false);
  const [busy, setBusy] = useState(false);
  const load = useCallback(async () => setV(await deskView()), []);
  useEffect(() => { load(); }, [load, st?.pending, st?.last_ok]);
  useEffect(() => { syncLibrary(); }, []);

  const people = useMemo(() => new Map([...(v?.students || []).map((p) => [`student|${p.id}`, p] as const),
    ...(v?.staff || []).map((p) => [`staff|${p.id}`, p] as const)]), [v]);
  const titles = useMemo(() => new Map((v?.books || []).map((b) => [b.id, b])), [v]);

  if (!st) return null;
  if (!v) {
    return (
      <Screen refreshing={st.syncing} onRefresh={() => syncLibrary({ full: true })}>
        <Head title="Library desk" sub="Lend and take back books, even with no internet" />
        <Empty icon="cloud-download-outline" text={st.syncing ? 'Downloading the library…' : st.error === 'offline'
          ? 'Connect to the internet once to keep the library on this phone.' : st.error || 'Pull down to download the library.'} />
        <Button title="Download now" icon="cloud-download-outline" busy={st.syncing} onPress={() => syncLibrary({ full: true })} />
      </Screen>
    );
  }
  const loanDays = v.settings.loan_days || 14;
  const perDay = v.settings.fine_per_day || 0;
  const dueDate = due || addDays(todayIso(), loanDays);
  const findCode = async (code: string) => {
    const c = code.trim(); if (!c) return null;
    return v.books.find((b) => b.barcode === c || b.isbn === c || b.isbn.replace(/-/g, '') === c.replace(/-/g, '')) || null;
  };
  const scan = async (then: (code: string) => void) => {
    const c = await scanCode(navigation, { kind: 'barcode', title: 'Scan the book' });
    if (c) then(c);
  };
  const open = v.loans.filter((l) => {
    if (!q.trim()) return true;
    const b = titles.get(l.book_id); const p = people.get(`${l.type}|${l.who}`);
    return hit(q, b?.title || '', b?.author || '', b?.barcode || '', b?.isbn || '', p?.name || '', p?.ref || '');
  }).sort((a, b) => (a.due || '9').localeCompare(b.due || '9'));
  const giveBack = async (l: LLoan) => {
    const b = titles.get(l.book_id); const p = people.get(`${l.type}|${l.who}`);
    const f = fineFor(l, perDay);
    const late = f.days ? ` ${f.days} day${f.days === 1 ? '' : 's'} late${perDay ? ` — fine ${naira(f.fine)}${waive ? ' (waived)' : ''}` : ''}.` : '';
    if (!(await confirm('Take this book back?', `${b?.title || 'Book'} from ${p?.name || 'the borrower'}.${late}`, 'Take back'))) return;
    await returnLocal(l, waive); haptic.success();
    notify('success', `Took back "${b?.title || 'book'}".${st.error === 'offline' ? ' It will be sent to the school when you\'re back online.' : ''}`);
    load();
  };
  const waiting = st.pending;
  const tone = st.syncing ? C.muted : waiting ? '#b45309' : '#15803d';
  return (
    <Screen refreshing={st.syncing} onRefresh={() => syncLibrary({ full: true })}>
      <Head title="Library desk" sub={`${v.books.length} titles · ${v.loans.length} out · works offline`} />
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10, paddingHorizontal: 4 }}>
        <Icon name={st.syncing ? 'sync' : waiting ? 'cloud-upload-outline' : 'cloud-done-outline'} size={15} color={tone} />
        <Text style={{ color: tone, fontSize: 12.5, marginLeft: 6, flex: 1 }} numberOfLines={1}>
          {st.syncing ? 'Syncing…' : waiting ? `${waiting} change${waiting === 1 ? '' : 's'} waiting to send` : `Synced ${ago(st.last_ok)}`}
        </Text>
      </View>
      {st.notes.map((n, i) => <Banner key={i} tone={n.tone} text={n.text} onClose={i === 0 ? clearLibNotes : undefined} />)}
      {banner}
      <Seg value={mode} onChange={setMode} options={[
        ...(v.can_issue ? [{ value: 'lend', label: 'Lend' }] : []),
        ...(v.can_return ? [{ value: 'back', label: 'Take back', count: v.loans.length }] : []),
      ]} />
      {mode === 'lend' && v.can_issue ? (
        <View style={s.card}>
          <Seg value={type} onChange={(x) => { setType(x); setWho(null); }} options={[{ value: 'student', label: 'Student' }, { value: 'staff', label: 'Staff' }]} />
          <Pick<LPerson> label={type === 'staff' ? 'Staff member' : 'Student'} items={type === 'staff' ? v.staff : v.students} value={who}
            onPick={setWho} placeholder="Name or ID" render={(p) => [p.name, p.ref]} match={(t, p) => hit(t, p.name, p.ref)} />
          <Pick<any> label="Book" items={v.books} value={book} onPick={setBook} placeholder="Title, author or barcode"
            render={(b) => [b.title, [b.author, b.ref ? 'reference only' : `${b.free} of ${b.total} free`].filter(Boolean).join(' · ')]}
            match={(t, b) => hit(t, b.title, b.author, b.barcode, b.isbn)}
            extra={<Button title="Scan the book's barcode" icon="barcode-outline" kind="ghost" style={{ marginTop: -4, marginBottom: 8 }}
              onPress={() => scan(async (c) => { const b = await findCode(c); if (b) setBook(b); else notify('error', 'No book in the catalogue has that code.'); })} />} />
          <DateParts label="Due back" value={dueDate} onChange={setDue} fromYear={new Date().getFullYear()} toYear={new Date().getFullYear() + 1} />
          <Button title="Lend book" icon="arrow-forward-circle" busy={busy} disabled={!who || !book} style={{ marginTop: 8 }} onPress={async () => {
            setBusy(true);
            try {
              await lendLocal(book.id, type, who!.id, dueDate); haptic.success();
              notify('success', `Lent "${book.title}" to ${who!.name}, due ${dueDate}.${st.error === 'offline' ? ' It will be sent to the school when you\'re back online.' : ''}`);
              setBook(null); setDue(''); load();
            } catch (e: any) { notify('error', e.message); } finally { setBusy(false); }
          }} />
        </View>
      ) : null}
      {mode === 'back' && v.can_return ? (
        <>
          <Field label="Find a book that's out" value={q} onChangeText={setQ} placeholder="Title, borrower or barcode" autoCorrect={false} />
          <Button title="Scan the book's barcode" icon="barcode-outline" kind="ghost" style={{ marginTop: -4, marginBottom: 8 }}
            onPress={() => scan(async (c) => { const b = await findCode(c); if (b) setQ(b.title); else notify('error', 'No book in the catalogue has that code.'); })} />
          {perDay ? <Check label="Waive late fines" sub={`Otherwise ${naira(perDay)} a day after the due date`} value={waive} onChange={setWaive} /> : null}
          <View style={[s.card, { paddingVertical: 4 }]}>
            {!open.length ? <Text style={{ color: C.muted, paddingVertical: 14, textAlign: 'center' }}>{q ? 'No book out matches.' : 'No books are out.'}</Text>
              : open.slice(0, 60).map((l, i) => {
                const b = titles.get(l.book_id); const p = people.get(`${l.type}|${l.who}`); const f = fineFor(l, perDay);
                return (
                  <Line key={l.id ?? l.key ?? i} first={!i} title={b?.title || 'Book'} onPress={() => giveBack(l)}
                    sub={[p?.name || '—', `out ${l.out}`, l.due ? `due ${l.due}` : '', f.days ? `${f.days} day${f.days === 1 ? '' : 's'} late` : ''].filter(Boolean).join(' · ')}
                    right={<Pill text={l.waiting ? 'Not sent' : f.days ? 'Overdue' : 'Out'} tint={l.waiting ? 'amber' : f.days ? 'rose' : 'indigo'} />} />
                );
              })}
          </View>
          {open.length > 60 ? <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 6, textAlign: 'center' }}>Showing 60 of {open.length}. Search to narrow it down.</Text> : null}
        </>
      ) : null}
      <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 12, marginHorizontal: 4, lineHeight: 18 }}>
        Lends and returns are recorded on the day they happen, even if the phone is offline for days. Fines are worked out from the day the book came back.
      </Text>
      <View style={{ height: 70 }} />
    </Screen>
  );
}
