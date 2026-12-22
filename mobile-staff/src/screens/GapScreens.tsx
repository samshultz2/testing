import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { ActivityIndicator, Image, Platform, Pressable, ScrollView, View } from 'react-native';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import { api, getBaseUrl, getToken, getViewBranch, authHeaders } from '../api';
import { useAuthSource } from '../authImage';
import { confirm } from '../confirm';
import { act, actJson, download, useSite, withQuery } from '../site';
import { getWebView } from '../webview';
import { useLoad } from '../useLoad';
import ClockCard from '../components/ClockCard';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice } from '../kit';
import { Button, C, Field, Icon, s, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';
import { scanAndCheckIn } from '../scanActions';

/* Pages that each stand alone: study groups, support tickets, the timetable
 * designer, certificate checks, duplicate students and moving class records,
 * the remaining settings pages (exam subjects, performance, admissions data,
 * exam numbers), document designs, and staff check-in with its QR code. */

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

function Chips({ items, value, onChange }: { items: { value: any; label: string; count?: number }[]; value: any; onChange: (v: any) => void }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, flexGrow: 0 }} contentContainerStyle={{ gap: 6 }}>
      {items.map((it) => {
        const on = String(it.value ?? '') === String(value ?? '');
        return (
          <Pressable key={String(it.value)} onPress={() => onChange(it.value)} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 13, paddingVertical: 7, borderRadius: 99, backgroundColor: tbg(on ? C.brand : '#fff'), borderWidth: 1, borderColor: tbd(on ? C.brand : C.line) }}>
            <Text style={{ color: tfg(on ? '#fff' : C.slate), fontWeight: '600' }}>{it.label}</Text>
            {it.count != null ? <Text style={{ color: tfg(on ? '#e0e7ff' : C.muted), fontSize: 12, marginLeft: 5 }}>{it.count}</Text> : null}
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

function Pager({ page, pages, go }: { page: number; pages: number; go: (n: number) => void }) {
  if (!pages || pages <= 1) return null;
  return (
    <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginBottom: 16 }}>
      <Button title="Previous" kind="ghost" disabled={page <= 1} onPress={() => go(page - 1)} />
      <Text style={{ alignSelf: 'center', color: C.muted }}>Page {page} of {pages}</Text>
      <Button title="Next" kind="ghost" disabled={page >= pages} onPress={() => go(page + 1)} />
    </View>
  );
}

/* ───────────────────────── Study groups ───────────────────────── */

/** Split a class into balanced study groups. */
export function StudyGroupsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/tools/study-groups/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const make = async () => {
    if (!f.class_id || !f.arm_ids.length) return notify('error', 'Pick a class and at least one arm.');
    if (!(Number(f.size) >= 1)) return notify('error', 'Enter how many students per group.');
    setBusy(true);
    const r = await act('/tools/study-groups/generate', { class_id: f.class_id, 'arm_ids[]': f.arm_ids, group_size: f.size, title: f.title });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setF(null);
    const id = (/\/(\d+)\/?$/.exec(r.redirect || '') || [])[1];
    if (id) navigation.navigate('StudyGroupSet', { url: `/tools/study-groups/${id}` }); else p.refresh();
  };
  return (
    <PageView p={p}>{() => {
      const cls = (d.classes || []).find((c: any) => c.id === f?.class_id);
      return (
        <>
          <Head title="Study groups" sub="Balanced groups from each student's average"
            right={d.has_term ? <ActionMenu items={[{ icon: 'add-circle-outline', label: 'Make groups', onPress: () => setF({ class_id: null, arm_ids: [], size: '5', title: '' }) }]} /> : undefined} />
          {banner}
          {!d.has_term ? <Banner tone="warn" text="No active term is set, so groups can't be made yet." /> : null}
          {d.has_term ? <Button title="Make study groups" icon="people" onPress={() => setF({ class_id: null, arm_ids: [], size: '5', title: '' })} style={{ marginBottom: 14 }} /> : null}
          <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6 }}>Recent sets</Text>
          {(d.recent || []).map((x: any) => (
            <Pressable key={x.id} onPress={() => navigation.navigate('StudyGroupSet', { url: x.url })} style={({ pressed }) => [s.card, { flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.75 }]}>
              <Icon name="people-circle-outline" size={26} color={C.brand} style={{ marginRight: 10 }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: '700', color: C.ink }}>{x.title}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }}>{x.class_name} · {x.num_groups} groups of {x.group_size} · {x.created_at}</Text>
              </View>
              <Icon name="chevron-forward" size={18} color={C.faint} />
            </Pressable>
          ))}
          {!d.recent?.length ? <Blank icon="people-outline" title="No groups yet" text="Pick a class, its arms and a group size; strong and weaker students are spread evenly." /> : null}
          <Sheet open={!!f} title="Make study groups" onClose={() => setF(null)}>
            {f ? (
              <>
                <Select label="Class" value={f.class_id ?? ''} options={(d.classes || []).map((c: any) => ({ value: c.id, label: `${c.name} (${c.total})` }))} onChange={(v) => { const c = (d.classes || []).find((x: any) => x.id === v); setF({ ...f, class_id: v, arm_ids: (c?.arms || []).map((a: any) => a.id) }); }} />
                {cls ? (cls.arms || []).map((a: any) => (
                  <Check key={a.id} label={a.name} sub={`${a.count} students`} value={f.arm_ids.includes(a.id)} onChange={(v) => setF({ ...f, arm_ids: v ? [...f.arm_ids, a.id] : f.arm_ids.filter((x: number) => x !== a.id) })} />
                )) : null}
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Field label="Students per group" value={f.size} onChangeText={(v: string) => setF({ ...f, size: v.replace(/\D/g, '') })} keyboardType="number-pad" style={{ width: 150 }} />
                  <Field label="Name (optional)" value={f.title} onChangeText={(v: string) => setF({ ...f, title: v })} style={{ flex: 1 }} />
                </View>
                <Button title="Make groups" icon="sparkles" busy={busy} onPress={make} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** One set of study groups: move students, choose leaders, rename, export. */
export function StudyGroupSetScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [who, setWho] = useState<any>(null);
  const [rename, setRename] = useState<any>(null);
  const set = d?.data;
  const run = async (url: string, fields: any) => {
    const r = await act(url, fields);
    if (r.ok) { if (r.data) p.setData({ ...d, data: r.data }); else p.refresh(); setWho(null); setRename(null); } else notify('error', r.error);
    return r;
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={set.title || `${set.class_name} study groups`} sub={`${set.class_name} · ${set.term_name} · ${set.num_groups} groups of ${set.group_size}`}
          right={<ActionMenu items={[
            { icon: 'create-outline', label: 'Rename the set', onPress: () => setRename({ set: true, label: set.title || '' }) },
            { icon: 'document-outline', label: 'Download PDF', onPress: () => download(set.urls.pdf, 'Study groups') },
            { icon: 'grid-outline', label: 'Download Excel', onPress: () => download(set.urls.xlsx, 'Study groups') },
            { icon: 'image-outline', label: 'Download picture', onPress: () => download(set.urls.png, 'Study groups') },
            { icon: 'trash-outline', label: 'Delete this set', danger: true, onPress: async () => { if (await confirm('Delete these groups?', 'The set is removed for everyone.', 'Delete')) { const r = await act(set.urls.delete); if (r.ok) navigation.goBack(); else notify('error', r.error); } } },
          ]} />} />
        {banner}
        {set.basis_term_name ? <Text style={{ color: C.muted, marginBottom: 8 }}>Balanced on {set.basis_term_name} averages. Tap a student to move them or make them leader.</Text> : null}
        {(set.groups || []).map((g: any) => (
          <View key={g.id} style={s.card}>
            <Pressable onPress={() => setRename({ id: g.id, label: g.label })} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
              <Text style={{ flex: 1, fontWeight: '800', color: C.brand, fontSize: 15.5 }}>{g.label}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5, marginRight: 6 }}>{g.members.length}</Text>
              <Icon name="create-outline" size={16} color={C.faint} />
            </Pressable>
            {g.members.map((m: any) => (
              <Pressable key={m.student_id} onPress={() => setWho({ ...m, group: g })} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, borderTopWidth: 1, borderTopColor: C.line }}>
                {m.is_leader ? <Icon name="star" size={15} color={tfg('#d97706')} style={{ marginRight: 6 }} /> : null}
                <Text style={{ flex: 1, color: C.ink, fontWeight: m.is_leader ? '700' : '400' }}>{m.name}</Text>
                {m.basis_average != null ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{Number(m.basis_average).toFixed(1)}</Text> : null}
              </Pressable>
            ))}
          </View>
        ))}
        <Sheet open={!!who} title={who?.name || ''} onClose={() => setWho(null)}>
          {who ? (
            <>
              <Button title={who.is_leader ? 'Leader of this group' : 'Make group leader'} icon="star" kind={who.is_leader ? 'ghost' : 'soft'} disabled={who.is_leader}
                onPress={() => run(set.urls.leader, { group_id: who.group.id, student_id: who.student_id })} />
              <Text style={{ color: C.slate, fontWeight: '700', marginTop: 14, marginBottom: 6 }}>Move to</Text>
              {(set.groups || []).filter((g: any) => g.id !== who.group.id).map((g: any) => (
                <Pressable key={g.id} onPress={() => run(set.urls.move, { student_id: who.student_id, group_id: g.id })} style={({ pressed }) => [{ padding: 11, borderRadius: 10, backgroundColor: tbg(pressed ? '#eef2ff' : '#f8fafc'), marginBottom: 6, flexDirection: 'row' }]}>
                  <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{g.label}</Text>
                  <Text style={{ color: C.muted }}>{g.members.length} now</Text>
                </Pressable>
              ))}
            </>
          ) : null}
        </Sheet>
        <Sheet open={!!rename} title={rename?.set ? 'Name this set' : 'Rename group'} onClose={() => setRename(null)}>
          {rename ? (
            <>
              <Field label="Name" value={rename.label} onChangeText={(v: string) => setRename({ ...rename, label: v })} autoFocus />
              <Button title="Save" icon="checkmark" onPress={() => (rename.set ? run(set.urls.rename_set, { title: rename.label }) : run(set.urls.rename, { group_id: rename.id, label: rename.label }))} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Support ───────────────────────── */

const PRI: Record<string, any> = { low: 'slate', normal: 'sky', high: 'amber', urgent: 'rose' };

/** Support tickets with the EduSyncra team. */
export function SupportScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/support/');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const send = async () => {
    if (!f.subject.trim() || !f.body.trim()) return notify('error', 'Add a subject and a message.');
    setBusy(true);
    const r = await act('/support/new', f);
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setF(null);
    const id = (/\/support\/(\d+)/.exec(r.redirect || '') || [])[1];
    if (id) navigation.navigate('SupportThread', { url: `/support/${id}` }); else p.refresh();
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Help & support" sub="Questions and problems for the EduSyncra team"
          right={<ActionMenu items={[{ icon: 'add-circle-outline', label: 'New ticket', onPress: () => setF({ subject: '', body: '', priority: 'normal' }) }]} />} />
        {banner}
        {d.support?.support_email || d.support?.support_phone ? (
          <View style={[s.card, { backgroundColor: tbg('#eef2ff'), borderColor: tbd('#c7d2fe') }]}>
            <Text style={{ color: C.slate }}>Need us urgently?</Text>
            {d.support.support_email ? <Text selectable style={{ color: C.brand, fontWeight: '700', marginTop: 3 }}>{d.support.support_email}</Text> : null}
            {d.support.support_phone ? <Text selectable style={{ color: C.brand, fontWeight: '700', marginTop: 3 }}>{d.support.support_phone}</Text> : null}
          </View>
        ) : null}
        <Button title="New ticket" icon="add" onPress={() => setF({ subject: '', body: '', priority: 'normal' })} style={{ marginBottom: 14 }} />
        {(d.tickets || []).map((t: any) => (
          <Pressable key={t.id} onPress={() => navigation.navigate('SupportThread', { url: `/support/${t.id}` })} style={({ pressed }) => [s.card, pressed && { opacity: 0.75 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }} numberOfLines={2}>{t.subject}</Text>
              <Badge text={t.status === 'closed' ? 'Closed' : 'Open'} tint={t.status === 'closed' ? 'slate' : 'green'} />
            </View>
            <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>#{t.id} · {t.priority} priority · {(t.updated_at || t.created_at || '').slice(0, 16).replace('T', ' ')}</Text>
          </Pressable>
        ))}
        {!d.tickets?.length ? <Blank icon="help-buoy-outline" title="No tickets yet" text="Open a ticket and the EduSyncra team replies here." /> : null}
        <Sheet open={!!f} title="New support ticket" onClose={() => setF(null)}>
          {f ? (
            <>
              <Field label="Subject" value={f.subject} onChangeText={(v: string) => setF({ ...f, subject: v })} />
              <Text style={{ color: C.slate, fontWeight: '600', marginBottom: 6 }}>Priority</Text>
              <Seg value={f.priority} onChange={(v) => setF({ ...f, priority: v })} options={['low', 'normal', 'high', 'urgent'].map((x) => ({ value: x, label: x[0].toUpperCase() + x.slice(1) }))} />
              <Field label="Message" value={f.body} onChangeText={(v: string) => setF({ ...f, body: v })} multiline style={{ minHeight: 130 }} />
              <Button title="Send" icon="send" busy={busy} onPress={send} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/** One support conversation. */
export function SupportThreadScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [body, setBody] = useState('');
  const [busy, setBusy] = useState(false);
  const reply = async () => {
    if (!body.trim()) return;
    setBusy(true);
    const r = await act(`/support/${d.ticket.id}/reply`, { body });
    setBusy(false);
    if (r.ok) { setBody(''); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p} footer={() => d?.ticket && d.ticket.status !== 'closed' ? (
      <View style={{ flexDirection: 'row', alignItems: 'flex-end', padding: 10, backgroundColor: tbg('#fff'), borderTopWidth: 1, borderTopColor: C.line }}>
        <View style={{ flex: 1, marginRight: 8 }}><Field label="" value={body} onChangeText={setBody} placeholder="Write a reply" multiline style={{ marginBottom: 0 }} /></View>
        <Button title="Send" icon="send" busy={busy} disabled={!body.trim()} onPress={reply} style={{ minHeight: 46 }} />
      </View>
    ) : null}>{() => (
      <>
        <Head title={d.ticket.subject} sub={`#${d.ticket.id} · ${d.ticket.status === 'closed' ? 'closed' : 'open'} · ${d.ticket.priority} priority`} />
        {banner}
        {(d.messages || []).map((m: any) => {
          const us = !m.is_staff;
          return (
            <View key={m.id} style={{ alignSelf: us ? 'flex-end' : 'flex-start', maxWidth: '86%', marginBottom: 10 }}>
              <View style={{ backgroundColor: tbg(us ? C.brand : '#fff'), borderRadius: 14, padding: 11, borderWidth: us ? 0 : 1, borderColor: C.line }}>
                <Text style={{ color: tfg(us ? '#fff' : C.ink), lineHeight: 20 }}>{m.body}</Text>
              </View>
              <Text style={{ color: C.faint, fontSize: 11.5, marginTop: 3, textAlign: us ? 'right' : 'left' }}>{us ? m.author || 'You' : 'EduSyncra support'} · {(m.at || '').slice(0, 16).replace('T', ' ')}</Text>
            </View>
          );
        })}
        {d.ticket.status === 'closed' ? <Banner tone="info" text="This ticket is closed. Open a new one if you still need help." /> : null}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Timetable designer ───────────────────────── */

/** The website's timetable designer for one-off timetables (Saturday classes,
 *  holiday lessons, any custom grid), shown in the app. */
export function TimetableDesignerScreen({ navigation }: any) {
  const WebView = getWebView();
  const [failed, setFailed] = useState('');
  const [key, setKey] = useState(0);
  const { notify, banner } = useNotice();
  useLayoutEffect(() => { navigation.setOptions({ title: 'Timetable designer' }); }, [navigation]);
  if (!WebView) return <Blank icon="construct-outline" title="Install the latest app" text="This version of the app can't show the timetable designer. Install the newest EduSyncra Staff app to use it." />;
  const base = getBaseUrl();
  const uri = `${base}/api/v1/staff/timetable-designer`;
  const save = async (m: any) => {
    try {
      const name = String(m.name || 'timetable').replace(/[^\w.-]/g, '_');
      const data = String(m.data || '').split(',')[1] || '';
      const path = (FileSystem.cacheDirectory || '') + Date.now() + '-' + name;
      await FileSystem.writeAsStringAsync(path, data, { encoding: FileSystem.EncodingType.Base64 });
      await Sharing.shareAsync(path, { dialogTitle: 'Timetable' });
    } catch { notify('error', 'Could not save the file. Try again.'); }
  };
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#f1f5f9') }}>
      {banner}
      {failed ? (
        <Blank icon="cloud-offline-outline" title="Couldn't open the designer" text={failed}>
          <Button title="Try again" icon="refresh" onPress={() => { setFailed(''); setKey(key + 1); }} style={{ marginTop: 12 }} />
        </Blank>
      ) : (
        <WebView key={key} source={{ uri, headers: authHeaders() }}
          injectedJavaScriptBeforeContentLoaded={`window.__APP_TOKEN=${JSON.stringify(getToken())};window.__APP_BRANCH=${JSON.stringify(getViewBranch())};true;`}
          originWhitelist={[base + '*']} javaScriptEnabled domStorageEnabled setSupportMultipleWindows={false} allowFileAccess={false}
          startInLoadingState renderLoading={() => (
            <View style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg('#f1f5f9') }}>
              <ActivityIndicator color={C.brand} /><Text style={{ color: C.muted, marginTop: 8 }}>Opening the designer…</Text>
            </View>
          )}
          onShouldStartLoadWithRequest={(r: any) => r.url === uri || r.url.startsWith(base + '/static/') || r.url === 'about:blank' || r.url.startsWith('data:') || r.url.startsWith('blob:')}
          onHttpError={(e: any) => setFailed(e.nativeEvent.statusCode === 403 ? "You don't have permission to use the timetable designer." : `The school's website answered with an error (${e.nativeEvent.statusCode}).`)}
          onError={() => setFailed('Check your internet connection and try again.')}
          onMessage={(e: any) => { let m: any; try { m = JSON.parse(e.nativeEvent.data); } catch { return; } if (m.type === 'file') save(m); else if (m.type === 'print') notify('info', 'Use "Download PDF" to print or share the timetable.'); }} />
      )}
    </View>
  );
}

/* ───────────────────────── Certificate check ───────────────────────── */

/** Check a WAEC result certificate by its verification code. */
export function WaecVerifyScreen({ route }: any) {
  const p = useSite(route.params?.url || '/results/waec/verify');
  const d = p.data;
  const [code, setCode] = useState('');
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Check a certificate" sub="Confirm a result certificate this school issued" />
        <Field label="Verification code" value={code || d.code || ''} onChangeText={(v: string) => setCode(v.toUpperCase())} autoCapitalize="characters" placeholder="Printed on the certificate" />
        <Button title="Check" icon="shield-checkmark" disabled={!(code || d.code)} onPress={() => p.go({ code: (code || d.code).trim() })} style={{ marginBottom: 14 }} />
        {d.code ? (d.found ? (
          <View style={[s.card, { borderColor: tbd('#86efac'), backgroundColor: tbg('#f0fdf4') }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
              <Icon name="checkmark-circle" size={26} color={C.good} style={{ marginRight: 8 }} />
              <Text style={{ fontWeight: '800', color: C.good, fontSize: 16 }}>Genuine certificate</Text>
            </View>
            {[['Student', d.data.student], ['Exam', `${d.data.exam} ${d.data.year || ''}`], ['Issued by', d.data.school], ['Issued on', (d.data.issued_at || '').slice(0, 10)], ['Code', d.data.code]].map(([k, v]) => (
              <View key={k} style={{ flexDirection: 'row', paddingVertical: 4 }}>
                <Text style={{ width: 90, color: C.muted }}>{k}</Text>
                <Text style={{ flex: 1, color: C.ink, fontWeight: '600' }}>{v}</Text>
              </View>
            ))}
          </View>
        ) : (
          <Banner tone="error" text={d.revoked ? 'This certificate was withdrawn by the school and is no longer valid.' : `No certificate matches ${d.code}. Check the code and try again.`} />
        )) : null}
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Duplicate students ───────────────────────── */

/** Students who look like the same person: merge them into one record. */
export function DuplicatesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/students/duplicates');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [keep, setKeep] = useState<Record<string, number>>({});
  const [picked, setPicked] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const merge = async () => {
    if (!(await confirm(`Merge ${picked.length} group${picked.length === 1 ? '' : 's'}?`, 'The other records\' classes, scores, attendance and results move into the one you keep, and the others are removed.', 'Merge'))) return;
    setBusy(true);
    const fields: any = { group: picked, class_id: d.class_id || '', q: d.search || '', loose: d.loose ? '1' : '' };
    for (const k of picked) fields[`keep_${k}`] = keep[k] ?? (d.groups || []).find((g: any) => g.key === k)?.keeper_id;
    const r = await act('/students/duplicates/merge', fields);
    setBusy(false);
    if (r.ok) { notify('success', r.message); setPicked([]); p.refresh(); } else notify('error', r.error);
  };
  const notSame = async (g: any) => {
    const r = await act('/students/duplicates/not-same', { group: g.key });
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p} footer={() => picked.length ? (
      <SaveBar text={`${picked.length} group${picked.length === 1 ? '' : 's'} ticked`} sub="Each keeps the record you chose">
        <Button title="Merge" icon="git-merge" busy={busy} onPress={merge} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const groups = d.groups || [];
      return (
        <>
          <Head title="Possible duplicates" sub="Same pupil entered twice? Merge into one record"
            right={<ActionMenu items={[
              { icon: 'swap-horizontal-outline', label: 'Move class records', onPress: () => navigation.navigate('MoveRecords', { url: '/students/move-records' }) },
              d.not_dup_count && { icon: 'refresh-outline', label: `Suggest the ${d.not_dup_count} "different pupils" again`, onPress: async () => { const r = await act('/students/duplicates/not-same/reset'); if (r.ok) p.refresh(); else notify('error', r.error); } },
            ]} />} />
          {banner}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Class" value={d.class_id ?? ''} blank="All classes" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} />
            <Select style={{ flex: 1 }} label="Matching" value={d.loose ? '1' : ''} options={[{ value: '', label: 'Same names' }, { value: '1', label: 'Similar names too' }]} onChange={(v) => p.go({ loose: v })} />
          </View>
          <Search value={d.search || ''} onChange={(v) => p.go({ q: v })} placeholder="Find a name" />
          {groups.map((g: any) => {
            const on = picked.includes(g.key);
            const k = keep[g.key] ?? g.keeper_id;
            return (
              <View key={g.key} style={[s.card, on && { borderWidth: 2, borderColor: C.brand }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                  <Pressable hitSlop={8} onPress={() => setPicked(on ? picked.filter((x) => x !== g.key) : [...picked, g.key])} style={{ flexDirection: 'row', alignItems: 'center', flex: 1 }}>
                    <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 8 }} />
                    <Text style={{ fontWeight: '700', color: C.ink }}>{g.members[0]?.student?.name}</Text>
                  </Pressable>
                  <Badge text={`${g.score}% alike`} tint={g.score >= 90 ? 'rose' : 'amber'} />
                </View>
                {(g.warnings || []).map((w: string, i: number) => <Text key={i} style={{ color: C.warn, fontSize: 12.5, marginBottom: 4 }}>{w}</Text>)}
                {g.members.map((m: any) => (
                  <Pressable key={m.id} onPress={() => setKeep({ ...keep, [g.key]: m.id })} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7, borderTopWidth: 1, borderTopColor: C.line }}>
                    <Icon name={k === m.id ? 'radio-button-on' : 'radio-button-off'} size={18} color={tfg(k === m.id ? C.good : C.faint)} style={{ marginRight: 8 }} />
                    <View style={{ flex: 1 }}>
                      <Text style={{ color: C.ink, fontWeight: k === m.id ? '700' : '400' }}>{m.student.name} <Text style={{ color: C.muted }}>· {m.student.student_id}</Text></Text>
                      <Text style={{ color: C.muted, fontSize: 12 }}>{[m.class, `${m.total} records`, ...(m.summary || []).map(([a, n]: any) => `${a} ${n}`)].filter(Boolean).join(' · ')}</Text>
                    </View>
                    {k === m.id ? <Badge text="Keep" tint="green" /> : null}
                  </Pressable>
                ))}
                <Pressable onPress={() => notSame(g)} style={{ marginTop: 6 }}><Text style={{ color: C.muted, fontWeight: '600' }}>They are different pupils</Text></Pressable>
              </View>
            );
          })}
          {!groups.length ? <Blank icon="checkmark-done-outline" title="No duplicates found" text={d.loose ? 'Nothing looks alike.' : 'Try "Similar names too" to look wider.'} /> : null}
        </>
      );
    }}</PageView>
  );
}

/** Move class records (enrolment, attendance, scores, results) from one student to another. */
export function MoveRecordsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/students/move-records');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [pick, setPick] = useState<'from' | 'to' | null>(null);
  const [q, setQ] = useState('');
  const [ticked, setTicked] = useState<number[]>([]);
  const [busy, setBusy] = useState(false);
  const go = async () => {
    if (!(await confirm('Move these classes?', `Their attendance, scores and results move from ${d.src.name} to ${d.dst.name}.`, 'Move'))) return;
    setBusy(true);
    const r = await act('/students/move-records', { from: d.src.id, to: d.dst.id, enrollment: ticked });
    setBusy(false);
    if (r.ok) { notify('success', r.message); setTicked([]); p.refresh(); } else notify('error', r.error);
  };
  const Side = ({ who, rows, label, k }: any) => (
    <View style={{ marginBottom: 10 }}>
      <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6 }}>{label}</Text>
      <Pressable onPress={() => { setQ(''); setPick(k); }} style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
        <Icon name="person-circle-outline" size={24} color={tfg(who ? C.brand : C.faint)} style={{ marginRight: 10 }} />
        <View style={{ flex: 1 }}>
          <Text style={{ fontWeight: '700', color: tfg(who ? C.ink : C.muted) }}>{who ? who.name : 'Choose a student'}</Text>
          {who ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{who.student_id} · {d.classes?.[who.id] || 'not in a class now'}</Text> : null}
        </View>
        <Icon name="chevron-down" size={18} color={C.faint} />
      </Pressable>
      {who ? rows.map((r: any) => (
        k === 'from' ? <Check key={r.id} label={`${r.class} · ${r.term}`} sub={`${r.attendance} attendance day${r.attendance === 1 ? '' : 's'}${r.active ? ' · current' : ''}`} value={ticked.includes(r.id)} onChange={(v) => setTicked(v ? [...ticked, r.id] : ticked.filter((x) => x !== r.id))} />
          : <Text key={r.id} style={{ color: C.slate, paddingVertical: 4, marginLeft: 4 }}>• {r.class} · {r.term} ({r.attendance} days)</Text>
      )) : null}
      {who && !rows.length ? <Text style={{ color: C.muted, marginLeft: 4 }}>No class records.</Text> : null}
    </View>
  );
  return (
    <PageView p={p} footer={() => d?.src && d?.dst && ticked.length ? (
      <SaveBar text={`${ticked.length} class${ticked.length === 1 ? '' : 'es'}`} sub={`to ${d.dst.name}`}>
        <Button title="Move" icon="swap-horizontal" busy={busy} onPress={go} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Move class records" sub="e.g. to undo a merge of two different pupils" />
        {banner}
        <Side who={d.src} rows={d.src_rows || []} label="From" k="from" />
        <Side who={d.dst} rows={d.dst_rows || []} label="To" k="to" />
        <Sheet open={!!pick} title={pick === 'from' ? 'Move records from' : 'Move records to'} onClose={() => setPick(null)}>
          <Search value={q} onChange={setQ} placeholder="Find a student" />
          {(d.students || []).filter((x: any) => !q.trim() || `${x.name} ${x.student_id}`.toLowerCase().includes(q.trim().toLowerCase())).slice(0, 60).map((x: any) => (
            <Pressable key={x.id} onPress={() => { setPick(null); setTicked([]); p.go({ [pick as string]: x.id }); }} style={({ pressed }) => [{ paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.line }, pressed && { opacity: 0.6 }]}>
              <Text style={{ color: C.ink, fontWeight: '600' }}>{x.name}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_id} · {d.classes?.[x.id] || 'not in a class now'}</Text>
            </Pressable>
          ))}
        </Sheet>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Exam subjects ───────────────────────── */

const EXAMS = [{ value: 'waec', label: 'WAEC' }, { value: 'jamb', label: 'JAMB' }];

/** The WAEC and JAMB subjects each stream takes, and changes for one sitting. */
export function ExamSubjectsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/settings/exam-subjects');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [exam, setExam] = useState('waec');
  const [cfg, setCfg] = useState<any>(null);
  const [add, setAdd] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d?.config && !cfg) setCfg(JSON.parse(JSON.stringify(d.config))); }, [d]); // eslint-disable-line
  const save = async () => {
    setBusy(true);
    const f: any = { action: 'save' };
    for (const e of ['waec', 'jamb']) {
      f[`${e}_subject[]`] = cfg[e].catalog; f[`${e}_general[]`] = cfg[e].general;
      for (const st of d.streams) f[`${e}_stream_${st}[]`] = cfg[e].streams?.[st] || [];
    }
    const r = await act('/settings/exam-subjects', f);
    setBusy(false);
    if (r.ok) { notify('success', r.message); setCfg(null); p.refresh(); } else notify('error', r.error);
  };
  const toggle = (where: string, subj: string) => {
    const c = JSON.parse(JSON.stringify(cfg));
    const list: string[] = where === 'general' ? c[exam].general : (c[exam].streams[where] = c[exam].streams[where] || []);
    const i = list.indexOf(subj); if (i >= 0) list.splice(i, 1); else list.push(subj);
    setCfg(c);
  };
  const dirty = cfg && d?.config && JSON.stringify(cfg) !== JSON.stringify(d.config);
  return (
    <PageView p={p} footer={() => dirty ? (
      <SaveBar text="Unsaved changes" sub="The usual subjects for every sitting">
        <Button title="Undo" kind="ghost" onPress={() => setCfg(JSON.parse(JSON.stringify(d.config)))} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Save" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => cfg ? (
      <>
        <Head title="Exam subjects" sub="What each stream registers for WAEC and JAMB" />
        {banner}
        <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6 }}>Sittings</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 14, flexGrow: 0 }} contentContainerStyle={{ gap: 8 }}>
          {(d.sittings || []).map((x: any) => (
            <Pressable key={x.year} onPress={() => navigation.navigate('ExamSitting', { url: withQuery('/settings/exam-subjects', { year: x.year }) })} style={[s.card, { marginBottom: 0, minWidth: 140 }]}>
              <Text style={{ fontWeight: '700', color: C.ink }}>{x.label}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.who || 'Past sitting'}</Text>
              <View style={{ marginTop: 6, alignSelf: 'flex-start' }}><Badge text={x.custom ? 'Changed for this year' : 'Usual subjects'} tint={x.custom ? 'amber' : 'slate'} /></View>
            </Pressable>
          ))}
        </ScrollView>
        <Seg value={exam} onChange={setExam} options={EXAMS} />
        <Text style={{ color: C.muted, marginBottom: 10, lineHeight: 19 }}>Tick where each subject belongs: “Everyone” for compulsory subjects, or the streams that take it.</Text>
        {(cfg[exam].catalog || []).map((subj: string) => (
          <View key={subj} style={[s.card, { paddingVertical: 10 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{subj}</Text>
              <Pressable hitSlop={8} onPress={() => { const c = JSON.parse(JSON.stringify(cfg)); c[exam].catalog = c[exam].catalog.filter((x: string) => x !== subj); c[exam].general = c[exam].general.filter((x: string) => x !== subj); for (const st of d.streams) c[exam].streams[st] = (c[exam].streams[st] || []).filter((x: string) => x !== subj); setCfg(c); }}>
                <Icon name="close-circle-outline" size={19} color={C.faint} />
              </Pressable>
            </View>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
              {['general', ...d.streams].map((w: string) => {
                const on = (w === 'general' ? cfg[exam].general : cfg[exam].streams?.[w] || []).includes(subj);
                return (
                  <Pressable key={w} onPress={() => toggle(w, subj)} style={{ paddingHorizontal: 11, paddingVertical: 5, borderRadius: 99, backgroundColor: tbg(on ? (w === 'general' ? C.good : C.brand) : '#f1f5f9') }}>
                    <Text style={{ color: tfg(on ? '#fff' : C.slate), fontWeight: '600', fontSize: 13 }}>{w === 'general' ? 'Everyone' : w}</Text>
                  </Pressable>
                );
              })}
            </View>
          </View>
        ))}
        <View style={{ flexDirection: 'row', gap: 8, alignItems: 'flex-end', marginBottom: 20 }}>
          <View style={{ flex: 1 }}><Field label={`Add a ${exam === 'waec' ? 'WAEC' : 'JAMB'} subject`} value={add} onChangeText={setAdd} /></View>
          <Button title="Add" icon="add" disabled={!add.trim()} onPress={() => { const c = JSON.parse(JSON.stringify(cfg)); if (!c[exam].catalog.some((x: string) => x.toLowerCase() === add.trim().toLowerCase())) c[exam].catalog.push(add.trim()); setCfg(c); setAdd(''); }} style={{ marginBottom: 12 }} />
        </View>
      </>
    ) : null}</PageView>
  );
}

/** One sitting's subjects (when a year differs from the usual), and its students. */
export function ExamSittingScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [exam, setExam] = useState('waec');
  const [v, setV] = useState<any>(null);
  const [busy, setBusy] = useState('');
  useEffect(() => { if (d?.view && !v) setV({ waec: d.view.waec, jamb: d.view.jamb }); }, [d]); // eslint-disable-line
  const run = async (action: string, extra: any = {}) => {
    setBusy(action);
    const r = await act('/settings/exam-subjects', { year: d.view.year, action, ...extra });
    setBusy('');
    if (r.ok) { notify('success', r.message); setV(null); p.refresh(); } else notify('error', r.error);
  };
  const save = () => {
    const f: any = {};
    for (const e of ['waec', 'jamb']) {
      f[`${e}_general[]`] = v[e].general;
      for (const st of d.streams) f[`${e}_stream_${st}[]`] = v[e].streams?.[st] || [];
      const known = new Set((d.config?.[e]?.catalog || []).map((x: string) => x.toLowerCase()));
      f[`${e}_new[]`] = [...v[e].general, ...Object.values(v[e].streams || {}).flat()].filter((x: any) => !known.has(String(x).toLowerCase()));
    }
    run('save_year', f);
  };
  return (
    <PageView p={p}>{() => {
      const vw = d.view;
      if (!vw || !v) return <Blank icon="calendar-outline" title="Choose a sitting" text="Open a sitting from the exam subjects page." />;
      const catalog = Array.from(new Set([...(d.config?.[exam]?.catalog || []), ...v[exam].general, ...Object.values(v[exam].streams || {}).flat() as string[]]));
      const toggle = (where: string, subj: string) => {
        const c = JSON.parse(JSON.stringify(v));
        const list: string[] = where === 'general' ? c[exam].general : (c[exam].streams[where] = c[exam].streams[where] || []);
        const i = list.indexOf(subj); if (i >= 0) list.splice(i, 1); else list.push(subj);
        setV(c);
      };
      const ch = vw.changes?.[exam] || [];
      return (
        <>
          <Head title={`${vw.label} sitting`} sub={vw.waec?.custom || vw.jamb?.custom ? 'Changed from the usual subjects' : 'Uses the usual subjects'}
            right={<ActionMenu items={[
              (vw.waec?.custom || vw.jamb?.custom) && { icon: 'refresh-outline', label: 'Go back to the usual subjects', onPress: async () => { if (await confirm('Use the usual subjects?', 'This sitting\'s changes are dropped.', 'Reset')) run('clear_year'); } },
              vw.students?.length && { icon: 'people-outline', label: `Update ${vw.students.length} students' subject lists`, onPress: async () => { if (await confirm('Update students?', 'Each student\'s WAEC/JAMB subjects are set from this sitting.', 'Update')) run('apply_year'); } },
            ]} />} />
          {banner}
          {(vw.stale?.waec || vw.stale?.jamb) ? <Banner tone="warn" text={`${(vw.stale.waec || 0) + (vw.stale.jamb || 0)} student subject list(s) don't match this sitting yet. Use "Update students" in the menu.`} /> : null}
          <Seg value={exam} onChange={setExam} options={EXAMS} />
          {ch.length ? <Banner tone="info" text={`Changes: ${ch.map((x: any) => (typeof x === 'string' ? x : x.text || x.label || JSON.stringify(x))).join('; ')}`} /> : null}
          {catalog.map((subj: string) => (
            <View key={subj} style={[s.card, { paddingVertical: 10 }]}>
              <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 6 }}>{subj}</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
                {['general', ...d.streams].map((w: string) => {
                  const on = (w === 'general' ? v[exam].general : v[exam].streams?.[w] || []).includes(subj);
                  return (
                    <Pressable key={w} onPress={() => toggle(w, subj)} style={{ paddingHorizontal: 11, paddingVertical: 5, borderRadius: 99, backgroundColor: tbg(on ? (w === 'general' ? C.good : C.brand) : '#f1f5f9') }}>
                      <Text style={{ color: tfg(on ? '#fff' : C.slate), fontWeight: '600', fontSize: 13 }}>{w === 'general' ? 'Everyone' : w}</Text>
                    </Pressable>
                  );
                })}
              </View>
            </View>
          ))}
          <Button title="Save for this sitting" icon="checkmark" busy={busy === 'save_year'} onPress={save} style={{ marginBottom: 14 }} />
          {vw.students?.length ? (
            <>
              <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6 }}>{vw.students.length} students sit this</Text>
              <Text style={{ color: C.muted, marginBottom: 20 }}>{vw.students.slice(0, 40).map((x: any) => x.name).join(', ')}{vw.students.length > 40 ? '…' : ''}</Text>
            </>
          ) : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Performance ───────────────────────── */

/** Slow pages and database queries the server noticed. */
export function PerformanceScreen({ route }: any) {
  const p = useSite(route.params?.url || '/settings/performance');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [tab, setTab] = useState('pages');
  return (
    <PageView p={p}>{() => {
      const groups = tab === 'pages' ? d.req_groups || [] : d.query_groups || [];
      const raw = tab === 'pages' ? d.slow_requests || [] : d.slow_queries || [];
      return (
        <>
          <Head title="Performance" sub={`Pages slower than ${d.req_ms} ms and queries slower than ${d.query_ms} ms`}
            right={<ActionMenu items={[{ icon: 'trash-outline', label: 'Clear the samples', danger: true, onPress: async () => { const r = await act('/settings/performance', {}); if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error); } }]} />} />
          {banner}
          <Tiles hero items={[{ label: 'Slow pages', value: (d.slow_requests || []).length, tone: (d.slow_requests || []).length ? 'mid' : 'good' }, { label: 'Slow queries', value: (d.slow_queries || []).length, tone: (d.slow_queries || []).length ? 'mid' : 'good' }]} />
          <Seg value={tab} onChange={setTab} options={[{ value: 'pages', label: 'Pages' }, { value: 'queries', label: 'Queries' }]} />
          {(groups.length ? groups : raw).map((g: any, i: number) => {
            const label = g.key || `${g.method || ''} ${g.path || g.sql || ''}`.trim();
            const sec = (ms: number) => (tab === 'pages' ? `${(ms / 1000).toFixed(1)} s` : `${Math.round(ms)} ms`);
            const bits = g.key ? [`${g.n}×`, `avg ${sec(g.avg)}`, `worst ${sec(g.worst)}`, `${sec(g.total)} lost`, g.last && `last ${g.last}`] : [sec(g.ms), g.status, g.user, g.at];
            return (
              <View key={i} style={s.card}>
                <Text style={{ color: C.ink, fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace', fontSize: 12.5 }} numberOfLines={4}>{label}</Text>
                <Text style={{ color: tfg(g.avg >= 2 * (tab === 'pages' ? d.req_ms : d.query_ms) ? C.bad : C.muted), fontSize: 12.5, marginTop: 4 }}>{bits.filter(Boolean).join(' · ')}</Text>
              </View>
            );
          })}
          {!groups.length && !raw.length ? <Blank icon="speedometer-outline" title="Nothing slow" text="No slow pages or queries have been noticed since the last clear." /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Admissions data ───────────────────────── */

/** Universities, courses and cut-off marks the admission predictions use. */
export function AdmissionsDataScreen({ route }: any) {
  const p = useSite(route.params?.url || '/settings/admissions');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [tab, setTab] = useState('uni');
  const [edit, setEdit] = useState<any>(null);
  const run = async (fields: any, ask?: [string, string, string]) => {
    if (ask && !(await confirm(...ask))) return;
    const r = await act('/settings/admissions', fields);
    if (r.ok) { notify('success', r.message || 'Saved.'); setEdit(null); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => {
      const f = d.filters || {};
      return (
        <>
          <Head title="Admissions data" sub="Institutions, courses and cut-off marks"
            right={<ActionMenu items={[
              { icon: 'add-circle-outline', label: 'Add an institution', onPress: () => { setTab('uni'); setEdit({ kind: 'uni', name: '', abbreviation: '', state: '', ownership: '', cutoff_bump: '0', is_active: true }); } },
              { icon: 'add-circle-outline', label: 'Add a course', onPress: () => { setTab('course'); setEdit({ kind: 'course', name: '', department: '', base_cutoff: '180', jamb_subjects: '', waec_subjects: '', is_active: true }); } },
              { icon: 'add-circle-outline', label: 'Add a cut-off', onPress: () => { setTab('cut'); setEdit({ kind: 'cut', university: '', course: '', jamb_cutoff: '' }); } },
              { icon: 'sparkles-outline', label: 'Load the starter list', onPress: () => run({ action: 'seed' }, ['Load the starter list?', 'Adds the standard institutions and courses that are missing. Nothing is removed.', 'Load']) },
            ]} />} />
          {banner}
          <Seg value={tab} onChange={setTab} options={[{ value: 'uni', label: 'Institutions', count: d.uni_total }, { value: 'course', label: 'Courses', count: d.course_total }, { value: 'cut', label: 'Cut-offs', count: d.override_total }]} />
          {tab === 'uni' ? (
            <>
              <Chips value={f.itype || ''} onChange={(v) => p.go({ itype: v, page: 1 })} items={Object.entries(d.type_counts || {}).map(([k, n]) => ({ value: k === 'All' ? '' : k, label: k, count: n as number }))} />
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <View style={{ flex: 1 }}><Search value={f.q || ''} onChange={(v) => p.go({ q: v, page: 1 })} placeholder="Find an institution" /></View>
                <Select style={{ width: 130 }} value={f.ownership || ''} blank="Any" options={['Federal', 'State', 'Private'].map((x) => ({ value: x, label: x }))} onChange={(v) => p.go({ ownership: v, page: 1 })} />
              </View>
              {(d.universities || []).map((u: any) => (
                <Pressable key={u.id} onPress={() => setEdit({ kind: 'uni', ...u, cutoff_bump: String(u.cutoff_bump || 0), abbreviation: u.abbreviation || '', state: u.state || '', ownership: u.ownership || '' })} style={[s.card, { paddingVertical: 10 }, !u.is_active && { opacity: 0.55 }]}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{u.name}{u.abbreviation ? ` (${u.abbreviation})` : ''}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{[u.ownership, u.state, u.cutoff_bump ? `cut-off ${u.cutoff_bump > 0 ? '+' : ''}${u.cutoff_bump}` : null, d.uni_use?.[u.id] ? `${d.uni_use[u.id]} students aiming` : null, !u.is_active && 'hidden'].filter(Boolean).join(' · ')}</Text>
                </Pressable>
              ))}
              <Pager page={d.upage} pages={d.uni_pages} go={(n) => p.go({ page: n })} />
            </>
          ) : tab === 'course' ? (
            <>
              <Search value={f.cq || ''} onChange={(v) => p.go({ cq: v, cpage: 1 })} placeholder="Find a course" />
              {(d.courses || []).map((c: any) => (
                <Pressable key={c.id} onPress={() => setEdit({ kind: 'course', ...c, base_cutoff: String(c.base_cutoff || ''), department: c.department || '', jamb_subjects: c.jamb_subjects || '', waec_subjects: c.waec_subjects || '' })} style={[s.card, { paddingVertical: 10 }, !c.is_active && { opacity: 0.55 }]}>
                  <View style={{ flexDirection: 'row' }}>
                    <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{c.name}</Text>
                    <Text style={{ fontWeight: '800', color: C.brand }}>{c.base_cutoff}</Text>
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>{[c.department, c.jamb_subjects && `JAMB: ${c.jamb_subjects}`].filter(Boolean).join(' · ')}</Text>
                </Pressable>
              ))}
              <Pager page={d.cpage} pages={d.course_pages} go={(n) => p.go({ cpage: n })} />
            </>
          ) : (
            <>
              {(d.overrides || []).map((o: any) => (
                <View key={o.id} style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 10 }]}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{o.course_name}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{o.university_name}</Text>
                  </View>
                  <Text style={{ fontWeight: '800', color: C.brand, marginRight: 10 }}>{o.jamb_cutoff}</Text>
                  <Pressable hitSlop={8} onPress={() => run({ action: 'delete_override', id: o.id }, ['Remove this cut-off?', 'The course\'s usual cut-off applies again.', 'Remove'])}><Icon name="trash-outline" size={18} color={C.bad} /></Pressable>
                </View>
              ))}
              <Pager page={d.opage} pages={d.override_pages} go={(n) => p.go({ opage: n })} />
            </>
          )}
          <Sheet open={!!edit} title={edit?.kind === 'uni' ? (edit.id ? 'Edit institution' : 'New institution') : edit?.kind === 'course' ? (edit.id ? 'Edit course' : 'New course') : 'New cut-off'} onClose={() => setEdit(null)}>
            {edit?.kind === 'uni' ? (
              <>
                <Field label="Name" value={edit.name} onChangeText={(v: string) => setEdit({ ...edit, name: v })} />
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Field label="Short name" value={edit.abbreviation} onChangeText={(v: string) => setEdit({ ...edit, abbreviation: v })} style={{ flex: 1 }} />
                  <Field label="State" value={edit.state} onChangeText={(v: string) => setEdit({ ...edit, state: v })} style={{ flex: 1 }} />
                </View>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Select style={{ flex: 1 }} label="Ownership" value={edit.ownership} blank="—" options={['Federal', 'State', 'Private'].map((x) => ({ value: x, label: x }))} onChange={(v) => setEdit({ ...edit, ownership: v })} />
                  <Field label="Cut-off +/-" value={edit.cutoff_bump} onChangeText={(v: string) => setEdit({ ...edit, cutoff_bump: v.replace(/[^\d-]/g, '') })} keyboardType="numbers-and-punctuation" style={{ width: 110 }} />
                </View>
                <Check label="Show to students" value={edit.is_active} onChange={(v) => setEdit({ ...edit, is_active: v })} />
                <Button title="Save" icon="checkmark" onPress={() => run({ action: 'save_university', id: edit.id || '', name: edit.name, abbreviation: edit.abbreviation, state: edit.state, ownership: edit.ownership, cutoff_bump: edit.cutoff_bump, is_active: edit.is_active ? '1' : '0' })} />
                {edit.id ? <Button title="Delete" icon="trash" kind="danger" style={{ marginTop: 8 }} onPress={() => run({ action: 'delete_university', id: edit.id }, ['Delete this institution?', 'Its cut-offs are removed too.', 'Delete'])} /> : null}
              </>
            ) : edit?.kind === 'course' ? (
              <>
                <Field label="Course" value={edit.name} onChangeText={(v: string) => setEdit({ ...edit, name: v })} />
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Field label="Department" value={edit.department} onChangeText={(v: string) => setEdit({ ...edit, department: v })} style={{ flex: 1 }} />
                  <Field label="Cut-off" value={edit.base_cutoff} onChangeText={(v: string) => setEdit({ ...edit, base_cutoff: v.replace(/\D/g, '') })} keyboardType="number-pad" style={{ width: 100 }} />
                </View>
                <Field label="JAMB subjects (comma-separated)" value={edit.jamb_subjects} onChangeText={(v: string) => setEdit({ ...edit, jamb_subjects: v })} multiline />
                <Field label="WAEC subjects" value={edit.waec_subjects} onChangeText={(v: string) => setEdit({ ...edit, waec_subjects: v })} multiline />
                <Check label="Show to students" value={edit.is_active} onChange={(v) => setEdit({ ...edit, is_active: v })} />
                <Button title="Save" icon="checkmark" onPress={() => run({ action: 'save_course', id: edit.id || '', name: edit.name, department: edit.department, base_cutoff: edit.base_cutoff, jamb_subjects: edit.jamb_subjects, waec_subjects: edit.waec_subjects, is_active: edit.is_active ? '1' : '0' })} />
                {edit.id ? <Button title="Delete" icon="trash" kind="danger" style={{ marginTop: 8 }} onPress={() => run({ action: 'delete_course', id: edit.id }, ['Delete this course?', 'Its cut-offs are removed too.', 'Delete'])} /> : null}
              </>
            ) : edit?.kind === 'cut' ? (
              <>
                <Field label="Institution" value={edit.university} onChangeText={(v: string) => setEdit({ ...edit, university: v })} placeholder="Name as listed" />
                <Field label="Course" value={edit.course} onChangeText={(v: string) => setEdit({ ...edit, course: v })} placeholder="Name as listed" />
                <Field label="JAMB cut-off" value={edit.jamb_cutoff} onChangeText={(v: string) => setEdit({ ...edit, jamb_cutoff: v.replace(/\D/g, '') })} keyboardType="number-pad" />
                <Button title="Save" icon="checkmark" onPress={() => run({ action: 'save_override', university: edit.university, course: edit.course, jamb_cutoff: edit.jamb_cutoff })} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Exam numbers ───────────────────────── */

const STATUS: Record<string, [string, any]> = { keep: ['Keeps', 'slate'], new: ['New', 'green'], change: ['Changes', 'amber'] };

/** WAEC candidate numbers (made from the centre number) and NECO numbers (recorded). */
export function WaecNumbersScreen({ route }: any) {
  const p = useSite(route.params?.url || '/settings/waec-numbers');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [centres, setCentres] = useState<any>(null);
  const [neco, setNeco] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState('');
  const board = d?.bcfg?.name === 'NECO' ? 'neco' : 'waec';
  const run = async (fields: any) => {
    setBusy(fields.action);
    const r = await act(withQuery('/settings/waec-numbers', { board, mode: d.mode }), fields);
    setBusy('');
    if (r.ok) { notify('success', r.message); setCentres(null); setNeco({}); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => {
      const plan = d.plan || {};
      const c = centres || { school_centre: d.school_centre || '', ...Object.fromEntries((d.branches || []).map((b: any) => [`centre_${b.id}`, b[d.branch_attr] || ''])) };
      return (
        <>
          <Head title="Exam numbers" sub={`${d.bcfg?.name} numbers for the ${d.year} sitting · ${d.total} students`} />
          {banner}
          <Seg value={board} onChange={(v) => p.go({ board: v })} options={[{ value: 'waec', label: 'WAEC' }, { value: 'neco', label: 'NECO' }]} />
          <View style={s.card}>
            <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 4 }}>Centre numbers</Text>
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>{d.bcfg?.hint}</Text>
            <Field label="School centre" value={c.school_centre} onChangeText={(v: string) => setCentres({ ...c, school_centre: v })} keyboardType="number-pad" placeholder={d.bcfg?.example} />
            {(d.branches || []).length > 1 ? d.branches.map((b: any) => (
              <Field key={b.id} label={`${b.name} (if different)`} value={c[`centre_${b.id}`]} onChangeText={(v: string) => setCentres({ ...c, [`centre_${b.id}`]: v })} keyboardType="number-pad" />
            )) : null}
            {centres ? <Button title="Save centres" icon="checkmark" busy={busy === 'centres'} onPress={() => run({ action: 'centres', ...c })} /> : null}
          </View>
          {board === 'waec' ? (
            <>
              <Seg value={d.mode} onChange={(v) => p.go({ mode: v, board })} options={[{ value: 'fill', label: 'Fill missing only' }, { value: 'renumber', label: 'Renumber everyone' }]} />
              <Tiles hero items={[{ label: 'New', value: plan.counts?.new, tone: 'good' }, { label: 'Change', value: plan.counts?.change, tone: plan.counts?.change ? 'mid' : '' }, { label: 'Keep', value: plan.counts?.keep }]} />
              {(plan.missing || []).length ? <Banner tone="warn" text={`${plan.missing.length} student(s) have no centre (set one above): ${plan.missing.slice(0, 5).map((x: any) => x.name).join(', ')}${plan.missing.length > 5 ? '…' : ''}`} /> : null}
              {(plan.centres || []).map((g: any) => (
                <View key={g.centre} style={{ marginBottom: 8 }}>
                  <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6 }}>Centre {g.centre}{g.label ? ` · ${g.label}` : ''}</Text>
                  {(g.issues || []).map((x: string, i: number) => <Banner key={i} tone="warn" text={x} />)}
                  {(g.rows || []).map((r: any) => (
                    <View key={r.student.id} style={[s.card, { flexDirection: 'row', alignItems: 'center', paddingVertical: 9 }]}>
                      <View style={{ flex: 1 }}>
                        <Text style={{ color: C.ink, fontWeight: '600' }}>{r.student.name}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.current ? `${r.current} → ` : ''}{r.proposed}</Text>
                      </View>
                      <Badge text={STATUS[r.status]?.[0] || r.status} tint={STATUS[r.status]?.[1] || 'slate'} />
                    </View>
                  ))}
                </View>
              ))}
              {(plan.counts?.new || plan.counts?.change) ? <Button title={`Save ${(plan.counts.new || 0) + (plan.counts.change || 0)} numbers`} icon="checkmark" busy={busy === 'generate'} onPress={() => run({ action: 'generate', mode: d.mode })} style={{ marginBottom: 20 }} /> : null}
            </>
          ) : (
            <>
              <Text style={{ color: C.muted, marginBottom: 8 }}>NECO issues its own numbers; record each student's here and they are checked as you save.</Text>
              {(d.neco_rows || []).map((r: any) => (
                <View key={r.student.id} style={[s.card, { paddingVertical: 8 }]}>
                  <Text style={{ color: C.ink, fontWeight: '600', marginBottom: 4 }}>{r.student.name}</Text>
                  <Field label="" value={neco[r.student.id] ?? r.current ?? ''} onChangeText={(v: string) => setNeco({ ...neco, [r.student.id]: v.toUpperCase() })} autoCapitalize="characters" placeholder="NECO number" style={{ marginBottom: 0 }} />
                  {r.problem ? <Text style={{ color: C.bad, fontSize: 12.5, marginTop: 4 }}>{r.problem}</Text> : null}
                </View>
              ))}
              {Object.keys(neco).length ? <Button title="Save NECO numbers" icon="checkmark" busy={busy === 'save_neco'} onPress={() => run({ action: 'save_neco', ...Object.fromEntries(Object.entries(neco).map(([k, v]) => [`neco_${k}`, v])) })} style={{ marginBottom: 20 }} /> : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/* ───────────────────────── Document designs ───────────────────────── */

function Thumb({ url, big }: { url: string; big?: boolean }) {
  const src = useAuthSource('/staff/site' + url);
  return src ? <Image source={src} style={{ width: '100%', aspectRatio: 0.72, borderRadius: 8, backgroundColor: tbg('#f8fafc'), marginBottom: big ? 12 : 8 }} resizeMode="contain" /> : <View style={{ width: '100%', aspectRatio: 0.72, borderRadius: 8, backgroundColor: tbg('#f1f5f9'), marginBottom: 8 }} />;
}

/** The look of transcripts, testimonials and other documents, and their colours. */
export function DocTemplatesScreen({ route }: any) {
  const p = useSite(route.params?.url || '/promotion/doc-templates');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [brand, setBrand] = useState<any>(null);
  const [view, setView] = useState<any>(null);
  const choose = async (t: any) => {
    const r = await actJson(t.set_url, { template_key: t.key });
    if (r.ok) { notify('success', r.message || 'Saved.'); setView(null); p.refresh(); } else notify('error', r.error);
  };
  const saveBrand = async () => {
    const r = await actJson(d.branding_save_url, brand);
    if (r.ok) { notify('success', r.message || 'Saved.'); setBrand(null); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Document designs" sub="How transcripts, testimonials and letters look"
          right={<ActionMenu items={[{ icon: 'color-palette-outline', label: 'Colours & motto', onPress: () => setBrand({ ...d.branding }) }]} />} />
        {banner}
        <Select label="Document" value={d.doc_type} options={(d.doc_types_grouped || []).flatMap((g: any) => g.items.map((x: any) => ({ value: x.key, label: `${x.label} · ${g.category}` })))} onChange={(v) => p.go({ doc_type: v })} />
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginHorizontal: -5 }}>
          {(d.templates || []).map((t: any) => {
            const on = t.key === d.current;
            return (
              <Pressable key={t.key} onPress={() => setView(t)} style={{ width: '50%', padding: 5 }}>
                <View style={[s.card, { padding: 8, marginBottom: 0 }, on && { borderWidth: 2, borderColor: C.brand }]}>
                  <Thumb url={t.thumb_url} />
                  <Text style={{ fontWeight: '700', color: C.ink, fontSize: 13.5 }} numberOfLines={1}>{t.name}</Text>
                  {on ? <Text style={{ color: C.brand, fontSize: 12, fontWeight: '700' }}>In use</Text> : <Text style={{ color: C.muted, fontSize: 12 }} numberOfLines={1}>Tap to preview</Text>}
                </View>
              </Pressable>
            );
          })}
        </View>
        <View style={{ height: 20 }} />
        <Sheet open={!!view} title={view?.name || ''} onClose={() => setView(null)}>
          {view ? (
            <>
              <Thumb url={view.thumb_url} big />
              <Text style={{ color: C.slate, marginBottom: 12 }}>{view.description}</Text>
              {view.key === d.current ? <Banner tone="success" text={`This is the ${d.doc_type_label} design in use.`} /> : <Button title={`Use for ${d.doc_type_label}`} icon="checkmark" onPress={() => choose(view)} />}
            </>
          ) : null}
        </Sheet>
        <Sheet open={!!brand} title="Colours & motto" onClose={() => setBrand(null)}>
          {brand ? (
            <>
              <Text style={{ color: C.muted, marginBottom: 8 }}>Colours as #RRGGBB, e.g. #1e3a8a. Leave blank for the design's own colours.</Text>
              {[['primary_color', 'Main colour'], ['accent_color', 'Accent'], ['secondary_color', 'Second colour']].map(([k, l]) => (
                <View key={k} style={{ flexDirection: 'row', alignItems: 'flex-end', gap: 8 }}>
                  <View style={{ flex: 1 }}><Field label={l} value={brand[k] || ''} onChangeText={(v: string) => setBrand({ ...brand, [k]: v.trim() })} autoCapitalize="none" placeholder="#1e3a8a" /></View>
                  <View style={{ width: 36, height: 36, borderRadius: 8, marginBottom: 14, borderWidth: 1, borderColor: C.line, backgroundColor: tbg(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(brand[k] || '') ? brand[k] : '#fff') }} />
                </View>
              ))}
              <Field label="Motto" value={brand.motto || ''} onChangeText={(v: string) => setBrand({ ...brand, motto: v })} />
              <Check label="Print a verification QR code" sub="Anyone can scan it to check the document is genuine" value={!!brand.verify_enabled} onChange={(v) => setBrand({ ...brand, verify_enabled: v })} />
              <Button title="Save" icon="checkmark" onPress={saveBrand} />
            </>
          ) : null}
        </Sheet>
      </>
    )}</PageView>
  );
}

/* ───────────────────────── Staff check-in ───────────────────────── */

/** My check-in today and this week. */
export function CheckinScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/hr/checkin');
  const clock = useLoad(() => api.get('/staff/me/today').catch(() => null), []);
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Check in" sub={d.today_label}
          right={d.can_show_qr ? <ActionMenu items={[{ icon: 'qr-code-outline', label: "Show today's QR code", onPress: () => navigation.navigate('CheckinQr', { url: '/hr/attendance/qr' }) }]} /> : undefined} />
        <ClockCard data={clock.data} reload={() => { clock.reload(); p.refresh(); }} />
        {!d.today?.clock_in ? <Button title="Scan the gate QR code" icon="qr-code-outline" kind="soft" style={{ marginBottom: 12 }}
          onPress={async () => { const r = await scanAndCheckIn(navigation); if (r?.ok) { clock.reload(); p.refresh(); } }} /> : null}
        {d.today ? (
          <Tiles hero items={[{ label: 'Status', value: d.today.status || '—', tone: d.today.status === 'Present' ? 'good' : d.today.status === 'Late' ? 'mid' : '' }, { label: 'Clocked in', value: d.today.clock_in || '—' },
            d.today.minutes_late ? { label: 'Late by', value: d.today.minutes_late, unit: ' min', tone: 'bad' } : { label: 'Late after', value: d.settings?.late_time || '—' }]} />
        ) : null}
        <Text style={{ color: C.slate, fontWeight: '700', marginBottom: 6 }}>This week</Text>
        <View style={[s.card, { flexDirection: 'row', justifyContent: 'space-between' }]}>
          {(d.week || []).map((w: any) => (
            <View key={w.date} style={{ alignItems: 'center', flex: 1 }}>
              <Text style={{ color: tfg(w.today ? C.brand : C.muted), fontWeight: '700', fontSize: 12.5 }}>{w.day}</Text>
              <View style={{ width: 30, height: 30, borderRadius: 15, marginVertical: 5, alignItems: 'center', justifyContent: 'center', backgroundColor: tbg(w.status === 'Present' ? '#dcfce7' : w.status === 'Late' ? '#fef3c7' : w.status === 'Absent' ? '#ffe4e6' : '#f1f5f9') }}>
                <Icon name={w.status === 'Present' ? 'checkmark' : w.status === 'Late' ? 'time-outline' : w.status === 'Absent' ? 'close' : 'remove'} size={16} color={tfg(w.status === 'Present' ? C.good : w.status === 'Late' ? '#b45309' : w.status === 'Absent' ? C.bad : C.faint)} />
              </View>
              <Text style={{ color: C.faint, fontSize: 11 }}>{w.clock_in || w.date}</Text>
            </View>
          ))}
        </View>
        {d.geo?.enabled ? <Text style={{ color: C.muted, marginTop: 4 }}>Check-in needs you on the school premises (within {d.geo.radius} m).</Text> : null}
        {d.can_show_qr ? <Button title="Show today's QR code" icon="qr-code" kind="soft" onPress={() => navigation.navigate('CheckinQr', { url: '/hr/attendance/qr' })} style={{ marginTop: 12 }} /> : null}
      </>
    )}</PageView>
  );
}

/** Today's check-in QR code, for staff to scan at the gate. */
export function CheckinQrScreen({ route }: any) {
  const p = useSite(route.params?.url || '/hr/attendance/qr');
  const d = p.data;
  const WebView = getWebView();
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Today's check-in code" sub={d.today_label} />
        <View style={[s.card, { alignItems: 'center', paddingVertical: 20 }]}>
          {Platform.OS === 'web' ? (
            <Image source={{ uri: d.qr }} style={{ width: 260, height: 260 }} resizeMode="contain" />
          ) : WebView ? (
            <View style={{ width: 270, height: 270 }}>
              <WebView originWhitelist={['*']} scrollEnabled={false} javaScriptEnabled={false} style={{ backgroundColor: 'transparent' }}
                source={{ html: `<html><head><meta name="viewport" content="width=device-width,initial-scale=1"></head><body style="margin:0;display:flex;align-items:center;justify-content:center;height:100vh;background:#fff"><img src="${d.qr}" style="width:260px;height:260px"></body></html>` }} />
            </View>
          ) : <Text style={{ color: C.muted }}>Install the newest app to show the QR code here.</Text>}
          <Text style={{ color: C.muted, marginTop: 12, textAlign: 'center' }}>Staff scan this with their phone camera to check in. It changes every day.</Text>
        </View>
      </>
    )}</PageView>
  );
}
