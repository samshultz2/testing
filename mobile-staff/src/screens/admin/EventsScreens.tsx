import React, { useState } from 'react';
import { ActivityIndicator, Pressable, View } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import { confirm } from '../../confirm';
import { act, canWrite, download, upload, useSite } from '../../site';
import { ActionMenu, Blank, Check, Head, PageView, Seg, Select, Sheet, Tiles, useNotice, LIST_CARD, GroupHead } from '../../kit';
import { Button, C, F, Field, Icon, IconName, s, Text } from '../../ui';
import { Panel } from '../results/charts';
import { ChoiceChips, DateParts } from '../students/common';
import { F2 } from './AdmissionsScreens';
import { useRefocus } from './HrScreens';
import { cameraAllowed } from '../../camera';
import { tbg, tfg, tbd } from '../../theme';

/* Calendar & events: the month calendar with each day's events, the agenda
 * list with filters, adding, editing, duplicating and deleting events, and
 * importing a term calendar (Word, PDF, photo or .ics) — the website's
 * Calendar section. */

const DOW = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
const CAT_ICON: Record<string, IconName> = {
  Holiday: 'sunny-outline', Exam: 'document-text-outline', Meeting: 'people-outline',
  Activity: 'color-palette-outline', Sport: 'football-outline', General: 'calendar-outline',
};
const blankEvent = (d: any, date?: string) => ({
  title: '', category: 'General', audience: 'All', start_date: date || d.today, end_date: '',
  all_day: true, start_time: '', end_time: '', location: '', term_id: '', description: '',
});

/** One event as a row: colour bar, title, when and where. */
function EventRow({ e, first, onPress }: { e: any; first?: boolean; onPress?: () => void }) {
  const dt = e.start_date ? new Date(e.start_date + 'T12:00:00') : null;
  const col = e.color || C.brand;
  return (
    <Pressable onPress={onPress} disabled={!onPress}
      style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: first ? 0 : 1, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      <View style={{ width: 50, height: 54, borderRadius: 15, backgroundColor: tbg(col + '1f'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
        {dt ? (
          <>
            <Text style={{ fontSize: 11, color: tfg(col), fontFamily: F.semi, textTransform: 'uppercase' }}>{dt.toLocaleDateString(undefined, { month: 'short' })}</Text>
            <Text style={{ fontSize: 20, color: tfg(col), fontFamily: F.head, marginTop: -2 }}>{dt.getDate()}</Text>
          </>
        ) : <Icon name="calendar-outline" size={20} color={tfg(col)} />}
      </View>
      <View style={{ flex: 1 }}>
        <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 15 }} numberOfLines={2}>{e.title}</Text>
        <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>
          {[e.date_label, e.time_label || (e.all_day ? 'All day' : ''), e.location].filter(Boolean).join(' · ')}</Text>
        <View style={{ flexDirection: 'row', marginTop: 5 }}>
          <View style={{ backgroundColor: tbg(col + '1f'), borderRadius: 99, paddingHorizontal: 8, paddingVertical: 2 }}>
            <Text style={{ color: tfg(col), fontFamily: F.semi, fontSize: 11.5 }}>{e.category}</Text>
          </View>
          {e.audience && e.audience !== 'All' ? <Text style={{ color: C.faint, fontSize: 11.5, marginLeft: 6, alignSelf: 'center' }}>{e.audience}</Text> : null}
        </View>
      </View>
      {onPress ? <Icon name="chevron-forward" size={16} color={C.faint} /> : null}
    </Pressable>
  );
}

/** Event details with what this person may do to it. */
function EventSheet({ e, d, onClose, onEdit, run }: { e: any; d: any; onClose: () => void; onEdit: (e: any) => void; run: (url: string, msg: string) => void }) {
  return (
    <Sheet open={!!e} title={e?.title || ''} onClose={onClose}>
      {e ? (
        <>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
            <View style={{ width: 36, height: 36, borderRadius: 10, backgroundColor: tbg((e.color || C.brand) + '22'), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
              <Icon name={CAT_ICON[e.category] || 'calendar-outline'} size={19} color={tfg(e.color || C.brand)} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.ink, fontWeight: '700' }}>{e.date_label}</Text>
              <Text style={{ color: C.muted, fontSize: 13 }}>{e.time_label || (e.all_day ? 'All day' : '')}</Text>
            </View>
          </View>
          {[['Category', e.category], ['For', e.audience], ['Where', e.location], ['Added by', e.created_by]].filter((x) => x[1]).map(([k, v]) => (
            <View key={k} style={{ flexDirection: 'row', paddingVertical: 6 }}>
              <Text style={{ width: 90, color: C.muted }}>{k}</Text><Text style={{ flex: 1, color: C.ink }}>{v}</Text>
            </View>
          ))}
          {e.description ? <Text style={{ color: C.slate, marginTop: 8, lineHeight: 21 }}>{e.description}</Text> : null}
          <View style={{ flexDirection: 'row', gap: 8, marginTop: 16 }}>
            {canWrite(d, 'edit') ? <Button title="Edit" icon="create-outline" kind="soft" style={{ flex: 1 }} onPress={() => onEdit(e)} /> : null}
            {canWrite(d, 'create') ? <Button title="Duplicate" icon="copy-outline" kind="soft" style={{ flex: 1 }} onPress={() => run(e.duplicate_url, 'Event duplicated.')} /> : null}
          </View>
          {canWrite(d, 'delete') ? (
            <Button title="Delete event" icon="trash-outline" kind="ghost" style={{ marginTop: 8 }} onPress={async () => {
              if (await confirm('Delete this event?', `${e.title} · ${e.date_label}`, 'Delete')) run(e.delete_url, 'Event deleted.');
            }} />
          ) : null}
        </>
      ) : null}
    </Sheet>
  );
}

/** Add or edit an event (the website's event form). */
function EventForm({ f, setF, d, onSave }: { f: any; setF: (f: any) => void; d: any; onSave: (f: any) => void }) {
  const [busy, setBusy] = useState(false);
  const yr = new Date().getFullYear();
  return (
    <Sheet open={!!f} title={f?.id ? 'Edit event' : 'Add an event'} onClose={() => setF(null)}>
      {f ? (
        <>
          <Field label="Title" value={f.title} onChangeText={(v) => setF({ ...f, title: v })} placeholder="e.g. Inter-house sports" />
          <Text style={s.label}>Category</Text>
          <ChoiceChips items={(d.categories || []).map((c: string) => ({ value: c, label: c }))} value={f.category} onChange={(v) => setF({ ...f, category: v || 'General' })} />
          <Text style={s.label}>For</Text>
          <ChoiceChips items={(d.audiences || []).map((c: string) => ({ value: c, label: c }))} value={f.audience} onChange={(v) => setF({ ...f, audience: v || 'All' })} />
          <DateParts label="Starts" value={f.start_date} onChange={(v) => setF({ ...f, start_date: v })} fromYear={yr - 1} toYear={yr + 2} />
          <DateParts label="Ends (optional, for several days)" value={f.end_date} onChange={(v) => setF({ ...f, end_date: v })} fromYear={yr - 1} toYear={yr + 2} />
          <Check label="All day" value={!!f.all_day} onChange={(v) => setF({ ...f, all_day: v })} />
          {!f.all_day ? (
            <F2 a={<Field label="From" value={f.start_time} placeholder="08:00" onChangeText={(v) => setF({ ...f, start_time: v })} />}
              b={<Field label="To" value={f.end_time} placeholder="10:00" onChangeText={(v) => setF({ ...f, end_time: v })} />} />
          ) : null}
          <Field label="Where" value={f.location} onChangeText={(v) => setF({ ...f, location: v })} placeholder="e.g. School hall" />
          <Select label="Term (optional)" value={f.term_id} blank="—" options={(d.terms || []).map((t: any) => ({ value: t.id, label: t.label }))} onChange={(v) => setF({ ...f, term_id: v })} />
          <Field label="Details" value={f.description} onChangeText={(v) => setF({ ...f, description: v })} multiline />
          <Button title={f.id ? 'Save changes' : 'Add event'} icon="checkmark" busy={busy}
            disabled={!f.title.trim() || !/^\d{4}-\d{2}-\d{2}$/.test(f.start_date || '')}
            onPress={async () => { setBusy(true); try { await onSave(f); } finally { setBusy(false); } }} />
        </>
      ) : null}
    </Sheet>
  );
}

/** What both pages share: the open event, the form and the actions. */
function useEvents(p: any, notify: (t: any, m: string) => void) {
  const [open, setOpen] = useState<any>(null);
  const [form, setForm] = useState<any>(null);
  const run = async (url: string, msg: string, fields: Record<string, any> = {}) => {
    const r = await act(url, fields);
    notify(r.ok ? 'success' : 'error', r.ok ? (r.message || msg) : r.error);
    if (r.ok) { setOpen(null); setForm(null); p.refresh(); }
    return r.ok;
  };
  const save = async (f: any) => {
    const { id, ...fields } = f;
    await run(id ? `/events/${id}/edit` : '/events/add', id ? 'Event saved.' : 'Event added.', { ...fields, all_day: fields.all_day ? '1' : '' });
  };
  const edit = (e: any) => {
    setOpen(null);
    setForm({ id: e.id, title: e.title, category: e.category, audience: e.audience, start_date: e.start_date, end_date: e.end_date,
      all_day: e.all_day, start_time: e.start_time, end_time: e.end_time, location: e.location, term_id: e.term_id, description: e.description });
  };
  const sheets = (d: any) => (
    <>
      <EventSheet e={open} d={d} onClose={() => setOpen(null)} onEdit={edit} run={(u, m) => run(u, m)} />
      <EventForm f={form} setF={setForm} d={d} onSave={save} />
    </>
  );
  return { setOpen, setForm, sheets };
}

/* ───────────────────────── Month calendar ───────────────────────── */

export function EvCalendarScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/events/');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const ev = useEvents(p, notify);
  const [day, setDay] = useState<string | null>(null);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const days = (d.weeks || []).flat();
      const inMonth = days.filter((x: any) => x.in_month);
      const sel = days.find((x: any) => x.iso === day) || days.find((x: any) => x.is_today) || inMonth[0];
      const monthEvents = new Map<number, any>();
      inMonth.forEach((x: any) => x.events.forEach((e: any) => monthEvents.set(e.id, e)));
      const counts: Record<string, number> = {};
      monthEvents.forEach((e) => { counts[e.category] = (counts[e.category] || 0) + 1; });
      return (
        <>
          <Head title="Calendar" sub="School events, holidays and exams"
            right={<ActionMenu items={[
              canWrite(d, 'create') && { icon: 'add-circle-outline', label: 'Add an event', onPress: () => ev.setForm(blankEvent(d, sel?.iso)) },
              canWrite(d, 'import') && { icon: 'cloud-upload-outline', label: 'Import a calendar', onPress: () => navigation.navigate('EvImport', { url: d.urls.import }) },
              { icon: 'list-outline', label: 'Agenda list', onPress: () => navigation.navigate('EvAgenda', { url: d.urls.agenda }) },
              { icon: 'download-outline', label: 'Calendar file (.ics)', onPress: () => download(d.ics_url, 'School calendar') },
            ]} />} />
          {banner}
          <View style={[s.card, { padding: 12 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
              <Pressable accessibilityLabel="Previous month" hitSlop={10} onPress={() => { setDay(null); p.goUrl(d.nav.prev_url); }} style={{ padding: 6 }}>
                <Icon name="chevron-back" size={22} color={C.slate} />
              </Pressable>
              <Text style={{ flex: 1, textAlign: 'center', fontFamily: F.head, fontSize: 18, color: C.ink }}>{d.month_name} {d.year}</Text>
              <Pressable accessibilityLabel="Next month" hitSlop={10} onPress={() => { setDay(null); p.goUrl(d.nav.next_url); }} style={{ padding: 6 }}>
                <Icon name="chevron-forward" size={22} color={C.slate} />
              </Pressable>
            </View>
            <View style={{ flexDirection: 'row' }}>
              {DOW.map((w) => <Text key={w} style={{ flex: 1, textAlign: 'center', color: C.faint, fontSize: 11.5, fontWeight: '700' }}>{w}</Text>)}
            </View>
            {(d.weeks || []).map((wk: any[], i: number) => (
              <View key={i} style={{ flexDirection: 'row', marginTop: 4 }}>
                {wk.map((x: any) => {
                  const on = sel && x.iso === sel.iso;
                  return (
                    <Pressable key={x.iso} onPress={() => setDay(x.iso)} accessibilityLabel={`${x.iso}, ${x.events.length} event${x.events.length === 1 ? '' : 's'}`}
                      style={{ flex: 1, alignItems: 'center', paddingVertical: 6, borderRadius: 10, minHeight: 46,
                        backgroundColor: tbg(on ? C.brand : x.is_today ? '#eef2ff' : 'transparent') }}>
                      <Text style={{ fontWeight: x.is_today || on ? '800' : '600', color: tfg(on ? '#fff' : x.in_month ? C.ink : C.faint), fontSize: 14 }}>{x.day}</Text>
                      <View style={{ flexDirection: 'row', marginTop: 4, gap: 2 }}>
                        {x.events.slice(0, 3).map((e: any) => (
                          <View key={e.id} style={{ width: 6, height: 6, borderRadius: 3, backgroundColor: tbg(on ? '#fff' : e.color || C.brand) }} />
                        ))}
                      </View>
                    </Pressable>
                  );
                })}
              </View>
            ))}
            <View style={{ flexDirection: 'row', justifyContent: 'center', marginTop: 8 }}>
              <Pressable onPress={() => { setDay(null); p.goUrl(d.nav.today_url); }} style={{ paddingHorizontal: 12, paddingVertical: 6 }}>
                <Text style={{ color: C.brand, fontWeight: '700' }}>Today</Text>
              </Pressable>
            </View>
          </View>
          {sel ? (
            <Panel icon="today-outline" title={new Date(sel.iso + 'T12:00:00').toLocaleDateString(undefined, { weekday: 'long', day: 'numeric', month: 'long' })}
              right={canWrite(d, 'create') ? (
                <Pressable accessibilityLabel="Add an event on this day" hitSlop={8} onPress={() => ev.setForm(blankEvent(d, sel.iso))}>
                  <Icon name="add-circle" size={24} color={C.brand} />
                </Pressable>) : undefined}>
              {!sel.events.length ? <Text style={{ color: C.muted }}>Nothing on this day.</Text>
                : sel.events.map((e: any, i: number) => <EventRow key={e.id} e={e} first={!i} onPress={() => ev.setOpen(e)} />)}
            </Panel>
          ) : null}
          {Object.keys(counts).length ? (
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 12 }}>
              {Object.entries(counts).map(([k, n]) => (
                <Pressable key={k} onPress={() => navigation.navigate('EvAgenda', { url: `/events/list?category=${encodeURIComponent(k)}` })}
                  style={{ flexDirection: 'row', alignItems: 'center', marginRight: 14, marginBottom: 6 }}>
                  <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: tbg(d.category_colors?.[k] || C.brand), marginRight: 5 }} />
                  <Text style={{ color: C.slate, fontSize: 13 }}>{k} {n}</Text>
                </Pressable>
              ))}
            </View>
          ) : null}
          <Panel icon="time-outline" title="Coming up"
            right={<Pressable onPress={() => navigation.navigate('EvAgenda', { url: d.urls.agenda })}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
            {!d.upcoming?.length ? <Text style={{ color: C.muted }}>No events coming up.</Text>
              : d.upcoming.map((e: any, i: number) => <EventRow key={e.id} e={e} first={!i} onPress={() => ev.setOpen(e)} />)}
          </Panel>
          {ev.sheets(d)}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Agenda ───────────────────────── */

export function EvAgendaScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/events/list');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const ev = useEvents(p, notify);
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const list = d.events || [];
      const groups: [string, any[]][] = [];
      list.forEach((e: any) => {
        const k = e.start_date ? new Date(e.start_date + 'T12:00:00').toLocaleDateString(undefined, { month: 'long', year: 'numeric' }) : '';
        const g = groups.find((x) => x[0] === k);
        if (g) g[1].push(e); else groups.push([k, [e]]);
      });
      return (
        <>
          <Head title="Events" sub={`${list.length} event${list.length === 1 ? '' : 's'}`}
            right={<ActionMenu items={[
              canWrite(d, 'create') && { icon: 'add-circle-outline', label: 'Add an event', onPress: () => ev.setForm(blankEvent(d)) },
              canWrite(d, 'import') && { icon: 'cloud-upload-outline', label: 'Import a calendar', onPress: () => navigation.navigate('EvImport', { url: d.urls.import }) },
              { icon: 'calendar-outline', label: 'Month calendar', onPress: () => navigation.navigate('EvCalendar', { url: d.urls.calendar }) },
              { icon: 'download-outline', label: 'Calendar file (.ics)', onPress: () => download(d.ics_url, 'School calendar') },
            ]} />} />
          {banner}
          <Seg value={d.upcoming === '1' ? '1' : '0'} onChange={(v) => p.go({ upcoming: v })}
            options={[{ value: '1', label: 'Coming up' }, { value: '0', label: 'All, past too' }]} />
          <ChoiceChips items={(d.categories || []).map((c: string) => ({ value: c, label: c }))} value={d.category} onChange={(v) => p.go({ category: v })} />
          {d.upcoming === '1' && list.length ? (
            <Tiles hero items={[
              { label: 'Coming up', value: list.length },
              { label: 'Holidays', value: list.filter((e: any) => e.category === 'Holiday').length },
            ]} />
          ) : null}
          {!list.length ? (
            <Blank icon="calendar-outline" title="No events" text={d.category ? 'Nothing in this category.' : 'Events you add show here.'}>
              {canWrite(d, 'create') ? <Button title="Add an event" icon="add" onPress={() => ev.setForm(blankEvent(d))} /> : null}
            </Blank>
          ) : groups.map(([k, rows]) => (
            <View key={k}>
              <GroupHead title={k} right={String(rows.length)} />
              <View style={LIST_CARD}>
                {rows.map((e: any, i: number) => <EventRow key={e.id} e={e} first={!i} onPress={() => ev.setOpen(e)} />)}
              </View>
            </View>
          ))}
          {ev.sheets(d)}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Import a calendar ───────────────────────── */

const SOURCES: { icon: IconName; title: string; sub: string; kind: 'file' | 'camera' | 'photo' }[] = [
  { icon: 'document-attach-outline', title: 'Choose a file', sub: 'Word (.docx), PDF, or an .ics file from Google, Outlook or Apple Calendar', kind: 'file' },
  { icon: 'camera-outline', title: 'Take a photo', sub: 'Of the printed term calendar — straight on, in good light', kind: 'camera' },
  { icon: 'image-outline', title: 'Pick a photo', sub: 'A picture of the calendar already on this phone', kind: 'photo' },
];

/** Read a school calendar into events: pick a file or photo, check every
 *  row (tick, fix the title, dates and category), then add them in one go. */
export function EvImportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/events/import');
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState<string | null>(null);
  const [rev, setRev] = useState<any>(null);
  const [saving, setSaving] = useState(false);
  const d = p.data;
  const yr = new Date().getFullYear();

  const read = async (file: { uri: string; name: string; mimeType?: string; file?: any }) => {
    setBusy(file.name);
    const r: any = await upload(d.upload_url || '/events/import', file);
    setBusy(null);
    if (!r.ok) { notify('error', r.error); return; }
    if (!r.rows?.length) { notify('error', 'No dated activities were found. Try a clearer copy, or add events by hand.'); return; }
    setRev({ rows: r.rows.map((x: any) => ({ ...x, include: true })), categories: r.categories || d.categories || [], terms: r.terms || d.terms || [], save_url: r.save_url, term_id: '' });
  };
  const pick = async (kind: 'file' | 'camera' | 'photo') => {
    if (kind === 'file') {
      const r = await DocumentPicker.getDocumentAsync({ copyToCacheDirectory: true,
        type: ['application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'application/pdf', 'text/calendar', 'image/*', '*/*'] });
      if (r.canceled || !r.assets?.[0]) return;
      const a: any = r.assets[0];
      return read({ uri: a.uri, name: a.name || 'calendar', mimeType: a.mimeType, file: a.file });
    }
    if (kind === 'camera') { if (!(await cameraAllowed())) return; } else {
      const perm = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!perm.granted) { notify('error', 'Allow access to your photos.'); return; }
    }
    const r = kind === 'camera'
      ? await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.85 })
      : await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.85 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    return read({ uri: a.uri, name: a.fileName || 'calendar.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file });
  };
  const setRow = (i: number, x: any) => setRev({ ...rev, rows: rev.rows.map((r: any, j: number) => (j === i ? { ...r, ...x } : r)) });
  const save = async () => {
    const fields: Record<string, any> = { term_id: rev.term_id, row_count: rev.rows.length };
    rev.rows.forEach((r: any, i: number) => {
      if (r.include) fields[`include_${i}`] = '1';
      fields[`title_${i}`] = r.title; fields[`start_${i}`] = r.start_date; fields[`end_${i}`] = r.end_date || ''; fields[`category_${i}`] = r.category;
    });
    setSaving(true);
    const r = await act(rev.save_url || '/events/import/save', fields);
    setSaving(false);
    if (!r.ok) { notify('error', r.error); return; }
    notify('success', r.message || 'Events added.');
    setRev(null);
    navigation.navigate('EvAgenda', { url: d.urls?.agenda || '/events/list' });
  };

  return (
    <PageView p={p} footer={rev ? () => {
      const n = rev.rows.filter((r: any) => r.include && r.title.trim() && r.start_date).length;
      return <Button title={n ? `Add ${n} event${n === 1 ? '' : 's'}` : 'Tick events to add'} icon="checkmark" busy={saving} disabled={!n} onPress={save} />;
    } : undefined}>{() => (
      <>
        <Head title="Import a calendar" sub={rev ? `${rev.rows.length} found · check each one` : 'Turn the term calendar into events, no typing'}
          right={rev ? <ActionMenu items={[{ icon: 'refresh-outline', label: 'Start again', onPress: () => setRev(null) }]} /> : undefined} />
        {banner}
        {!rev ? (
          busy ? (
            <View style={[s.card, { alignItems: 'center', paddingVertical: 28 }]}>
              <ActivityIndicator color={C.brand} />
              <Text style={{ color: C.ink, fontWeight: '700', marginTop: 12 }}>Reading {busy}…</Text>
              <Text style={{ color: C.muted, marginTop: 4, textAlign: 'center' }}>Photos and PDFs can take a little while.</Text>
            </View>
          ) : (
            <>
              <View style={LIST_CARD}>
                {SOURCES.map((x, i) => (
                  <Pressable key={x.kind} accessibilityRole="button" onPress={() => pick(x.kind)}
                    style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
                    <View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: tbg(C.brand + '14'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                      <Icon name={x.icon} size={20} color={C.brand} />
                    </View>
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{x.title}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{x.sub}</Text>
                    </View>
                    <Icon name="chevron-forward" size={18} color={C.faint} />
                  </Pressable>
                ))}
              </View>
              <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 19 }}>Best results: a Word table of Week / Activity / Dates, or a calendar exported as .ics. Nothing is added until you check the list and tap Add.</Text>
            </>
          )
        ) : (
          <>
            <Select label="Put them in term (optional)" value={rev.term_id} blank="No particular term" options={rev.terms.map((t: any) => ({ value: t.id, label: t.label }))} onChange={(v) => setRev({ ...rev, term_id: v })} />
            <View style={{ flexDirection: 'row', gap: 8, marginBottom: 10 }}>
              <Button title="Tick all" kind="soft" style={{ flex: 1 }} onPress={() => setRev({ ...rev, rows: rev.rows.map((r: any) => ({ ...r, include: true })) })} />
              <Button title="Untick all" kind="soft" style={{ flex: 1 }} onPress={() => setRev({ ...rev, rows: rev.rows.map((r: any) => ({ ...r, include: false })) })} />
            </View>
            {rev.rows.map((r: any, i: number) => (
              <View key={i} style={[s.card, !r.include && { opacity: 0.55 }]}>
                <Check label={r.include ? 'Add this event' : 'Leave out'} value={r.include} onChange={(v) => setRow(i, { include: v })} />
                {r.include ? (
                  <>
                    <Field label="Title" value={r.title} onChangeText={(v) => setRow(i, { title: v })} />
                    <DateParts label="Starts" value={r.start_date} onChange={(v) => setRow(i, { start_date: v })} fromYear={yr - 1} toYear={yr + 2} />
                    <DateParts label="Ends (optional)" value={r.end_date} onChange={(v) => setRow(i, { end_date: v })} fromYear={yr - 1} toYear={yr + 2} />
                    <ChoiceChips items={rev.categories.map((c: string) => ({ value: c, label: c }))} value={r.category} onChange={(v) => setRow(i, { category: v || 'General' })} />
                  </>
                ) : <Text style={{ color: C.ink, fontWeight: '700' }}>{r.title} <Text style={{ color: C.muted, fontWeight: '400' }}>· {r.start_date}</Text></Text>}
              </View>
            ))}
          </>
        )}
      </>
    )}</PageView>
  );
}
