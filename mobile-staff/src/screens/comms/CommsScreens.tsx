import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Alert, Image, KeyboardAvoidingView, Linking, Platform, Pressable, ScrollView, TextInput, View } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import { cameraAllowed } from '../../camera';
import { afterTouch } from '../../touch';
import * as DocumentPicker from 'expo-document-picker';
import * as Clipboard from 'expo-clipboard';
import { useFocusEffect } from '@react-navigation/native';
import { api, getBaseUrl } from '../../api';
import { act, download, openUrl, upload, useSite, withQuery } from '../../site';
import { ActionMenu, Badge, Banner, Blank, Check, Head, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, LIST_CARD } from '../../kit';
import { Avatar, Button, C, F, Field, Icon, IconName, Pill, s, Text } from '../../ui';
import { HBars, Panel, StackBar } from '../results/charts';
import { AudienceChips, LIFT, NoticeBody, NoticeCard, NoticeFiles } from './NoticeCard';
import { tbg, tfg, tbd } from '../../theme';
import { useLeaveGuard } from '../../leaveGuard';
import DateTimeField from '../../components/DateTimeField';

const todayYmd = () => { const t = new Date(); return `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`; };

/* Communication: the hub, the staff inbox (chats), the full message composer,
 * announcements, history, templates, parent contacts, reports and the
 * messaging settings — the website's /communication section. */

const CH_ICON: Record<string, IconName> = { SMS: 'chatbubble', WhatsApp: 'logo-whatsapp', Email: 'mail', 'In-app': 'notifications', Announcement: 'megaphone' };
const CH_COL: Record<string, string> = { SMS: '#4f46e5', WhatsApp: '#16a34a', Email: '#0ea5e9', 'In-app': '#f59e0b', Other: '#94a3b8', Announcement: '#db2777' };
const statusTint = (st: string) => (st === 'Sent' || st === 'Posted' ? 'green' : st === 'Scheduled' ? 'indigo' : st === 'Failed' ? 'rose' : 'amber') as any;
const isoDay = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;

async function pickFile() {
  const r = await DocumentPicker.getDocumentAsync({ copyToCacheDirectory: true });
  if (r.canceled || !r.assets?.[0]) return null;
  const a: any = r.assets[0];
  return { uri: a.uri, name: a.name || 'file', mimeType: a.mimeType, file: a.file };
}
async function uploadAttachment() {
  const f = await pickFile();
  if (!f) return null;
  const r: any = await upload('/communication/attachments', f, {}, 'file');
  if (!r.ok) { Alert.alert('Not attached', r.error || 'That file could not be attached.'); return null; }
  return r.attachment;
}

function AttachChip({ att, onRemove }: { att: any; onRemove?: () => void }) {
  if (!att) return null;
  return (
    <Pressable onPress={() => att.url && download(att.url, att.name)} style={{ flexDirection: 'row', alignItems: 'center', alignSelf: 'flex-start', backgroundColor: tbg('#eef2ff'), borderRadius: 10, paddingHorizontal: 10, paddingVertical: 6, marginTop: 6 }}>
      <Icon name="attach" size={16} color={C.brand} />
      <Text style={{ color: C.brand, fontWeight: '600', marginLeft: 4, maxWidth: 220 }} numberOfLines={1}>{att.name}</Text>
      {att.size ? <Text style={{ color: C.muted, fontSize: 12, marginLeft: 6 }}>{att.size}</Text> : null}
      {onRemove ? <Pressable accessibilityLabel="Remove attachment" onPress={onRemove} hitSlop={8} style={{ marginLeft: 8 }}><Icon name="close-circle" size={18} color={C.faint} /></Pressable> : null}
    </Pressable>
  );
}

/* ------------------------------------------------------------------ */
/* Hub                                                                  */
/* ------------------------------------------------------------------ */
export function CommsHubScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/communication/');
  const [unread, setUnread] = useState(0);
  useFocusEffect(React.useCallback(() => {
    p.refresh();
    api.site('/communication/inbox/unread-count').then((r: any) => setUnread(r?.unread || 0)).catch(() => {});
  }, [])); // eslint-disable-line
  const open = (u: string, t?: string) => openUrl(navigation, u, t);
  return (
    <PageView p={p}>{() => {
      const d = p.data;
      const st = d.stats || {};
      const cov = d.cov || {};
      const links: [IconName, string, string, string][] = [
        ['mail', 'Staff inbox', unread ? `${unread} unread` : 'Chat with colleagues', '/communication/inbox'],
        ['megaphone', 'Announcements', 'Notices for staff and parents', '/communication/announcements'],
        ['time', 'History', `${d.total_campaigns ?? 0} campaigns`, '/communication/messages'],
        ['document-text', 'Templates', `${d.template_count ?? 0} ready to use`, '/communication/templates'],
        ['call', 'Parent contacts', cov.without_contact ? `${cov.without_contact} students without a number` : 'Phone numbers by class', '/communication/contacts'],
        ['stats-chart', 'Reports', 'Delivery over any dates', '/communication/reports'],
        ['settings', 'Settings', 'SMS gateway and automations', '/communication/settings'],
      ];
      return (
        <>
          <Head title="Communication" sub="Messages to parents and staff" />
          <View style={{ flexDirection: 'row', gap: 8, marginBottom: 12 }}>
            <Button title="SMS" icon="chatbubble" onPress={() => open(withQuery('/communication/compose', { channel: 'SMS' }))} style={{ flex: 1 }} />
            <Button title="Email" kind="soft" icon="mail" onPress={() => open(withQuery('/communication/compose', { channel: 'Email' }))} style={{ flex: 1 }} />
            <Button title="Notice" kind="soft" icon="megaphone" onPress={() => open('/communication/announcements')} style={{ flex: 1 }} />
          </View>
          <Tiles hero items={[
            { label: 'Sent today', value: st.sent_today ?? 0, sub: `SMS ${st.sms_today ?? 0} · Email ${st.email_today ?? 0}` },
            { label: 'Delivery', value: st.success_rate == null ? '–' : st.success_rate, unit: st.success_rate == null ? '' : '%', tone: st.failed ? 'mid' : 'good', sub: st.failed ? `${st.failed} failed` : undefined },
            { label: 'Scheduled', value: st.scheduled ?? 0 },
            { label: 'Drafts', value: st.drafts ?? 0 },
          ]} />
          {cov.total ? (
            <Panel icon="call" title="Parent phone coverage" sub={`${cov.with_contact ?? 0} of ${cov.total} students have a number`}
              right={cov.without_contact ? <Pressable onPress={() => open(withQuery('/communication/contacts', { missing: 1 }))}><Text style={{ color: C.brand, fontWeight: '700' }}>Who's missing</Text></Pressable> : undefined}>
              <StackBar legend={false} parts={[{ label: 'With a number', value: cov.with_contact || 0, color: C.good }, { label: 'Missing', value: cov.without_contact || 0, color: C.bad }]} />
            </Panel>
          ) : null}
          <View style={LIST_CARD}>
            {links.map(([ic, t, sub, u], i) => (
              <Pressable key={u} onPress={() => open(u, t)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                <View style={{ width: 36, height: 36, borderRadius: 10, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}><Icon name={ic} size={18} color={C.brand} /></View>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{t}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text>
                </View>
                {ic === 'mail' && unread ? <Badge text={unread} tint="rose" /> : <Icon name="chevron-forward" size={18} color={C.faint} />}
              </Pressable>
            ))}
          </View>
          {(d.channel_chart || []).length ? (
            <Panel icon="pie-chart" title="Campaigns by channel">
              <HBars rows={d.channel_chart} max="auto" label={(r: any) => r.channel} value={(r: any) => r.count} />
            </Panel>
          ) : null}
          <Panel icon="time" title="Recent" right={<Pressable onPress={() => open('/communication/messages')}><Text style={{ color: C.brand, fontWeight: '700' }}>All</Text></Pressable>}>
            {!(d.recent || []).length ? <Text style={{ color: C.muted }}>Nothing sent yet.</Text> : d.recent.map((m: any, i: number) => (
              <Pressable key={m.id} onPress={() => open(m.url, m.title)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                <Icon name={CH_ICON[m.channel] || 'chatbubble'} size={18} color={tfg(CH_COL[m.channel] || C.slate)} />
                <View style={{ flex: 1, marginHorizontal: 10 }}>
                  <Text style={{ color: C.ink, fontWeight: '600' }} numberOfLines={1}>{m.title}</Text>
                  <Text style={{ color: C.muted, fontSize: 12 }} numberOfLines={1}>{m.date} · {m.audience_label}</Text>
                </View>
                <Text style={{ color: C.slate, fontSize: 12.5 }}>{m.sent_count}/{m.recipient_count}</Text>
              </Pressable>
            ))}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Staff inbox                                                          */
/* ------------------------------------------------------------------ */
function NewChatSheet({ open, onClose, onStarted }: { open: boolean; onClose: () => void; onStarted: (url: string) => void }) {
  const [q, setQ] = useState('');
  const [found, setFound] = useState<any[]>([]);
  const [picked, setPicked] = useState<any[]>([]);
  const [title, setTitle] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  useEffect(() => { if (!open) { setQ(''); setPicked([]); setTitle(''); setErr(''); } }, [open]);
  useEffect(() => {
    if (!open) return;
    const t = setTimeout(() => afterTouch(() => { api.site('/communication/inbox/users', { q: q.trim() }).then((r: any) => setFound(Array.isArray(r) ? r : [])).catch(() => setFound([])); }), 300);
    return () => clearTimeout(t);
  }, [q, open]);
  const start = async () => {
    if (!picked.length) return setErr('Pick at least one person.');
    setBusy(true);
    const r = await act('/communication/inbox/start', { user_ids: picked.map((x) => x.id), title: picked.length > 1 ? title : '' });
    setBusy(false);
    if (!r.ok) return setErr(r.error || 'Could not start that conversation.');
    onStarted(r.redirect);
  };
  return (
    <Sheet open={open} title="New conversation" onClose={onClose}>
      {err ? <Banner tone="error" text={err} /> : null}
      {picked.length ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 8 }}>
          {picked.map((u) => (
            <Pressable key={u.id} onPress={() => setPicked(picked.filter((x) => x.id !== u.id))} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#eef2ff'), borderRadius: 14, paddingHorizontal: 10, paddingVertical: 5, marginRight: 6, marginBottom: 6 }}>
              <Text style={{ color: C.brand, fontWeight: '600' }}>{u.name}</Text>
              <Icon name="close" size={14} color={C.brand} style={{ marginLeft: 4 }} />
            </Pressable>
          ))}
        </View>
      ) : null}
      {picked.length > 1 ? <Field label="Group name (optional)" value={title} onChangeText={setTitle} /> : null}
      <Search value={q} onChange={setQ} placeholder="Find a colleague" />
      {found.filter((u) => !picked.some((x) => x.id === u.id)).map((u) => (
        <Pressable key={u.id} onPress={() => setPicked([...picked, u])} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: C.line }}>
          <Avatar name={u.name} size={34} />
          <Text style={{ flex: 1, marginLeft: 10, color: C.ink }}>{u.label || u.name}</Text>
          <Icon name="add-circle" size={20} color={C.brand} />
        </Pressable>
      ))}
      <Button title={picked.length > 1 ? `Start group with ${picked.length}` : 'Start chat'} icon="chatbubbles" busy={busy} disabled={!picked.length} onPress={start} style={{ marginTop: 10 }} />
    </Sheet>
  );
}

export function InboxScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/communication/inbox');
  const [q, setQ] = useState('');
  const [newOpen, setNewOpen] = useState(false);
  useFocusEffect(React.useCallback(() => { p.refresh(); }, [])); // eslint-disable-line
  return (
    <PageView p={p}>{() => {
      const list = (p.data.conversations || []).filter((c: any) => !q.trim() || `${c.title} ${c.last}`.toLowerCase().includes(q.trim().toLowerCase()));
      const unread = (p.data.conversations || []).reduce((n: number, c: any) => n + (c.unread || 0), 0);
      return (
        <>
          <Head title="Staff inbox" sub={unread ? `${unread} unread` : 'Messages with your colleagues'}
            right={<Pressable accessibilityLabel="New conversation" onPress={() => setNewOpen(true)} style={{ width: 42, height: 42, borderRadius: 21, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center' }}><Icon name="create" size={20} color={tfg('#fff')} /></Pressable>} />
          {(p.data.conversations || []).length > 6 ? <Search value={q} onChange={setQ} placeholder="Search conversations" /> : null}
          {!list.length ? (
            <Blank icon="chatbubbles" title="No conversations yet" text="Start a chat with a colleague or a group.">
              <Button title="New conversation" icon="create" onPress={() => setNewOpen(true)} style={{ marginTop: 10 }} />
            </Blank>
          ) : (
            <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, overflow: 'hidden', marginBottom: 16 }]}>
              {list.map((c: any, i: number) => (
                <Pressable key={c.id} onPress={() => navigation.navigate('InboxThread', { url: `/communication/inbox/${c.id}`, title: c.title })}
                  accessibilityRole="button" accessibilityLabel={`${c.title}${c.unread ? `, ${c.unread} unread` : ''}`}
                  style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 13, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') },
                    c.unread ? { backgroundColor: tbg('#f5f7ff') } : null, pressed && { backgroundColor: C.soft }]}>
                  <View>
                    {c.kind === 'group'
                      ? <View style={{ width: 46, height: 46, borderRadius: 16, backgroundColor: tbg('#e0e7ff'), alignItems: 'center', justifyContent: 'center' }}><Icon name="people" size={21} color={C.brand} /></View>
                      : <Avatar name={c.title} size={46} />}
                    {c.unread ? <View style={{ position: 'absolute', right: -1, top: -1, width: 13, height: 13, borderRadius: 7, backgroundColor: C.brand, borderWidth: 2, borderColor: C.card }} /> : null}
                  </View>
                  <View style={{ flex: 1, marginHorizontal: 12 }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ flex: 1, fontFamily: c.unread ? F.bold : F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{c.title}</Text>
                      <Text style={{ color: c.unread ? C.brand : C.faint, fontSize: 11.5, fontFamily: c.unread ? F.bold : undefined, marginLeft: 8 }}>{c.last_at}</Text>
                    </View>
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 2 }}>
                      <Text style={{ flex: 1, color: tfg(c.unread ? C.ink : C.muted), fontSize: 13.5 }} numberOfLines={1}>{c.last || 'No messages yet'}</Text>
                      {c.unread ? <View style={{ minWidth: 20, height: 20, borderRadius: 10, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center', marginLeft: 8, paddingHorizontal: 6 }}><Text style={{ color: '#fff', fontSize: 11.5, fontFamily: F.bold }}>{c.unread}</Text></View> : null}
                    </View>
                  </View>
                </Pressable>
              ))}
            </View>
          )}
          <NewChatSheet open={newOpen} onClose={() => setNewOpen(false)} onStarted={(u) => { setNewOpen(false); navigation.navigate('InboxThread', { url: u }); }} />
        </>
      );
    }}</PageView>
  );
}

export function InboxThreadScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const [text, setText] = useState('');
  const [att, setAtt] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const scroll = useRef<ScrollView>(null);
  const active = p.data?.active;
  useEffect(() => { if (active?.title) navigation.setOptions({ title: active.title }); }, [active?.title]); // eslint-disable-line
  // New messages arrive while the chat is open: check quietly every 8 seconds.
  useFocusEffect(React.useCallback(() => {
    const t = setInterval(() => { api.site(p.url).then((d: any) => d?.active && p.setData(d)).catch(() => {}); }, 8000);
    return () => clearInterval(t);
  }, [p.url])); // eslint-disable-line
  const n = active?.messages?.length || 0;
  useEffect(() => { setTimeout(() => scroll.current?.scrollToEnd({ animated: false }), 50); }, [n]);
  const send = async () => {
    if (!text.trim() && !att) return;
    setBusy(true); setErr('');
    const r = await act(active.send_url, { body: text.trim(), attachment_id: att?.id || '' });
    setBusy(false);
    if (!r.ok) return setErr(r.error || 'Not sent.');
    setText(''); setAtt(null);
    const d: any = await api.site(p.url).catch(() => null);
    if (d?.active) p.setData(d);
  };
  if (!p.data) return <PageView p={p}>{() => null}</PageView>;
  return (
    <KeyboardAvoidingView style={{ flex: 1, backgroundColor: C.bg }} behavior={Platform.OS === 'ios' ? 'padding' : undefined} keyboardVerticalOffset={90}>
      <ScrollView ref={scroll} contentContainerStyle={{ padding: 14, paddingBottom: 20 }}>
        {active?.kind === 'group' ? <Text style={{ color: C.muted, textAlign: 'center', fontSize: 12.5, marginBottom: 8 }}>Group conversation</Text> : null}
        {!n ? <Text style={{ color: C.muted, textAlign: 'center', marginTop: 30 }}>Say hello 👋</Text> : active.messages.map((m: any, i: number) => {
          const prev = active.messages[i - 1];
          const showName = !m.mine && active.kind === 'group' && (!prev || prev.sender !== m.sender);
          return (
            <View key={m.id} style={{ alignItems: m.mine ? 'flex-end' : 'flex-start', marginTop: prev && prev.mine === m.mine ? 3 : 10 }}>
              {showName ? <Text style={{ color: C.muted, fontSize: 11.5, marginBottom: 2, marginLeft: 4 }}>{m.sender}</Text> : null}
              <View style={[!m.mine && LIFT, { maxWidth: '82%', backgroundColor: m.mine ? C.brand : C.card, borderRadius: 20, borderBottomRightRadius: m.mine ? 6 : 20, borderBottomLeftRadius: m.mine ? 20 : 6, paddingHorizontal: 14, paddingVertical: 9 }]}>
                {m.body ? <Text style={{ color: tfg(m.mine ? '#fff' : C.ink), fontSize: 15, lineHeight: 20 }}>{m.body}</Text> : null}
                {m.attachment ? <AttachChip att={m.attachment} /> : null}
                <Text style={{ color: tfg(m.mine ? '#c7d2fe' : C.faint), fontSize: 10.5, marginTop: 3, alignSelf: 'flex-end' }}>{m.at}</Text>
              </View>
            </View>
          );
        })}
      </ScrollView>
      {err ? <Banner tone="error" text={err} onClose={() => setErr('')} /> : null}
      <View style={{ backgroundColor: C.bg, paddingHorizontal: 10, paddingBottom: 10, paddingTop: 4 }}>
        {att ? <AttachChip att={att} onRemove={() => setAtt(null)} /> : null}
        <View style={[LIFT, { flexDirection: 'row', alignItems: 'flex-end', backgroundColor: C.card, borderRadius: 26, padding: 5 }]}>
          <Pressable accessibilityLabel="Attach a file" onPress={async () => { const a = await uploadAttachment(); if (a) setAtt(a); }} style={{ padding: 9 }}>
            <Icon name="attach" size={22} color={C.slate} />
          </Pressable>
          <TextInput value={text} onChangeText={setText} placeholder="Message" placeholderTextColor={C.faint} multiline accessibilityLabel="Message"
            style={{ flex: 1, maxHeight: 120, paddingHorizontal: 6, paddingVertical: 10, color: C.ink, fontSize: 15 }} />
          <Pressable accessibilityLabel="Send" disabled={busy || (!text.trim() && !att)} onPress={send}
            style={{ width: 42, height: 42, borderRadius: 21, backgroundColor: tbg(text.trim() || att ? C.brand : C.line), alignItems: 'center', justifyContent: 'center', marginLeft: 6 }}>
            <Icon name="send" size={18} color={tfg('#fff')} />
          </Pressable>
        </View>
      </View>
    </KeyboardAvoidingView>
  );
}

/* ------------------------------------------------------------------ */
/* Compose                                                              */
/* ------------------------------------------------------------------ */
const segInfo = (body: string) => {
  const chars = body.length;
  const uni = /[^\u0000-\u007f]/.test(body);
  const per = uni ? 70 : 160;
  return { chars, sms: chars ? Math.ceil(chars / per) : 0 };
};

export function CommsComposeScreen({ navigation, route }: any) {
  const pre = route.params?.prefill || {};
  const p = useSite(route.params?.url || withQuery('/communication/compose', {}));
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [q, setQ] = useState('');
  const [found, setFound] = useState<any[]>([]);
  const [prev, setPrev] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [att, setAtt] = useState<any>(null);
  const [groupName, setGroupName] = useState('');
  const [groupOpen, setGroupOpen] = useState(false);
  const bodyRef = useRef<TextInput>(null);
  const sel = useRef({ start: 0, end: 0 });
  const sent = useRef(false);
  useLeaveGuard(navigation, () => !sent.current && !!f && String(f.body || '').trim() !== String(pre.body || d?.pre_body || '').trim(), 'a message');
  useEffect(() => {
    if (!d || f) return;
    const students = pre.students?.length ? pre.students.map((x: any) => ({ id: x.id, label: x.name || x.label })) : (d.pre_students || []);
    setF({
      to: d.pre_to || (d.pre_staff?.length ? 'staff' : 'parents'), channel: d.pre_channel || route.params?.channel || 'SMS',
      audience: students.length ? 'students' : (d.pre_audience || 'all'), class_id: d.pre_class || '', arm_id: '', gender: '', stream: '',
      students, staff: d.pre_staff || [], staff_scope: 'all', department_id: '', term_id: d.term_id || '',
      title: '', body: pre.body || d.pre_body || '', tpl: d.pre_tpl || '', schedule: false, date: isoDay(new Date(Date.now() + 864e5)), time: '08:00',
    });
  }, [d]); // eslint-disable-line
  const set = (k: string, v: any) => setF((x: any) => ({ ...x, [k]: v }));
  const fields = useMemo(() => {
    if (!f) return {};
    const o: Record<string, any> = { to: f.to, channel: f.channel, body: f.body, title: f.title, term_id: f.term_id };
    if (f.to === 'staff') {
      o.staff_scope = f.staff.length ? 'selected' : f.staff_scope;
      if (f.staff_scope === 'department') o.department_id = f.department_id;
      if (f.staff.length) o.staff_ids = f.staff.map((x: any) => x.id);
    } else {
      o.audience = f.audience; o.gender = f.gender; o.stream = f.stream;
      if (['class', 'arm', 'defaulters'].includes(f.audience)) o.class_id = f.class_id;
      if (f.audience === 'arm' || (f.audience === 'class' && f.arm_id)) o.arm_id = f.arm_id;
      if (f.audience === 'students') o.student_ids = f.students.map((x: any) => x.id);
    }
    return o;
  }, [f]);
  // How many it reaches, and a sample with the placeholders filled in.
  useEffect(() => {
    if (!f) return;
    const t = setTimeout(async () => { const r = await act('/communication/compose/preview', fields); if (r.ok) setPrev(r); }, 500);
    return () => clearTimeout(t);
  }, [fields]); // eslint-disable-line
  useEffect(() => {
    if (f?.audience !== 'students' || q.trim().length < 2) { setFound([]); return; }
    const t = setTimeout(() => afterTouch(() => { api.site('/communication/students/search', { q: q.trim() }).then((r: any) => setFound(Array.isArray(r) ? r : [])).catch(() => {}); }), 300);
    return () => clearTimeout(t);
  }, [q, f?.audience]);
  const insert = (ph: string) => {
    const b = f.body || '';
    const { start, end } = sel.current;
    const a = Math.min(start, b.length), z = Math.min(end, b.length);
    set('body', b.slice(0, a) + ph + b.slice(z));
    sel.current = { start: a + ph.length, end: a + ph.length };
  };
  const applyGroup = (g: any) => {
    const sp = g.spec || {};
    setF((x: any) => ({ ...x, to: sp.to || 'parents', audience: sp.audience || 'all', class_id: sp.class_id || '', arm_id: sp.arm_id || '', gender: sp.gender || '', stream: sp.stream || '',
      staff_scope: sp.staff_scope || 'all', department_id: sp.department_id || '', students: (sp.student_ids || []).map((id: number) => ({ id, label: `Student #${id}` })), staff: [] }));
    notify('success', `Using “${g.name}”.`);
  };
  const saveGroup = async () => {
    if (!groupName.trim()) return;
    const r = await act('/communication/groups/save', { ...fields, name: groupName.trim(), overwrite: 1 });
    setGroupOpen(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    notify('success', r.message || 'Saved.'); setGroupName(''); p.refresh();
  };
  const send = async () => {
    if (!f.body.trim()) return notify('error', 'Write the message first.');
    const o: Record<string, any> = { ...fields, attachment_id: att?.id || '' };
    if (f.schedule) { o.schedule = 1; o.scheduled_at = `${f.date}T${f.time}`; }
    setBusy(true);
    const r = await act('/communication/compose', o);
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not created.');
    const url = r.redirect || '/communication/messages';
    sent.current = true;
    if (/\/messages\/\d+/.test(url)) navigation.replace('Campaign', { url }); else navigation.goBack();
  };
  return (
    <PageView p={p}>{() => !f ? null : (() => {
      const email = f.channel === 'Email', inapp = f.channel === 'In-app';
      const sg = segInfo(f.body);
      const ready = email ? d.email_ready : inapp ? true : d.gateway_ready;
      return (
        <>
          <Head title="New message" sub={inapp ? 'Appears on staff dashboards' : `To ${f.to === 'staff' ? 'staff' : 'parents'} by ${f.channel}`}
            right={(d.groups || []).length || true ? <ActionMenu title="Recipient groups" items={[
              ...(d.groups || []).map((g: any) => ({ icon: 'people' as IconName, label: `Use “${g.name}”`, onPress: () => applyGroup(g) })),
              { icon: 'bookmark', label: 'Save these recipients as a group', onPress: () => setGroupOpen(true) },
              ...(d.groups || []).length ? [{ heading: 'Delete a group' }] : [],
              ...(d.groups || []).map((g: any) => ({ icon: 'trash' as IconName, danger: true, label: g.name, onPress: async () => { const r = await act(g.delete_url); if (r.ok) { notify('success', r.message); p.refresh(); } } })),
            ]} /> : null} />
          {banner}
          <Seg value={f.channel} onChange={(v) => set('channel', v)} options={(d.channels || ['SMS']).map((c: string) => ({ value: c, label: c }))} />
          {!ready ? <Banner tone="warn" text={email ? 'Email sending isn’t set up for the school yet — the campaign is created and you can send each one from your phone.' : `No SMS gateway yet — the campaign is created and you can text or WhatsApp each parent from your phone.`} /> : null}
          <Panel icon="people" title="Recipients" sub={prev ? `${prev.reachable} reachable${prev.unreachable ? ` · ${prev.unreachable} without ${prev.by_email ? 'an email' : 'a number'}` : ''}` : undefined}>
            {d.is_admin ? <Seg value={f.to} onChange={(v) => set('to', v)} options={[{ value: 'parents', label: 'Parents' }, { value: 'staff', label: 'Staff' }]} /> : null}
            {f.to === 'staff' ? (
              <>
                {f.staff.length ? <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>{f.staff.map((x: any) => <Pill key={x.id} text={x.label} />)}<Pressable onPress={() => set('staff', [])}><Text style={{ color: C.brand, marginLeft: 6 }}>Clear</Text></Pressable></View> : (
                  <>
                    <Select label="Which staff" value={f.staff_scope} onChange={(v) => set('staff_scope', v)} options={[{ value: 'all', label: 'All staff' }, { value: 'teaching', label: 'Teaching staff' }, { value: 'non-teaching', label: 'Non-teaching staff' }, { value: 'department', label: 'A department' }]} />
                    {f.staff_scope === 'department' ? <Select label="Department" value={f.department_id} options={(d.departments || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('department_id', v)} /> : null}
                  </>
                )}
              </>
            ) : (
              <>
                <Select label="Send to parents of" value={f.audience} onChange={(v) => set('audience', v)} options={[
                  { value: 'all', label: 'All students' }, { value: 'class', label: 'A class' }, { value: 'arm', label: 'A class arm' },
                  { value: 'students', label: 'Chosen students' }, { value: 'defaulters', label: 'Fee defaulters' }]} />
                {['class', 'arm', 'defaulters'].includes(f.audience) ? <Select label="Class" value={f.class_id} blank={f.audience === 'defaulters' ? 'Every class' : undefined} options={(d.classes || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('class_id', v)} /> : null}
                {f.audience === 'arm' ? <Select label="Arm" value={f.arm_id} options={(d.arms || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => set('arm_id', v)} /> : null}
                {f.audience === 'students' ? (
                  <>
                    {f.students.length ? (
                      <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 6 }}>
                        {f.students.map((x: any) => (
                          <Pressable key={x.id} onPress={() => set('students', f.students.filter((y: any) => y.id !== x.id))} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#eef2ff'), borderRadius: 14, paddingHorizontal: 10, paddingVertical: 5, marginRight: 6, marginBottom: 6 }}>
                            <Text style={{ color: C.brand, fontWeight: '600' }}>{x.label}</Text><Icon name="close" size={14} color={C.brand} style={{ marginLeft: 4 }} />
                          </Pressable>
                        ))}
                      </View>
                    ) : null}
                    <Search value={q} onChange={setQ} placeholder="Add a student (name or ID)" />
                    {found.filter((x) => !f.students.some((y: any) => y.id === x.id)).slice(0, 8).map((x) => (
                      <Pressable key={x.id} onPress={() => { set('students', [...f.students, { id: x.id, label: x.name }]); setQ(''); }} style={{ flexDirection: 'row', paddingVertical: 8, borderBottomWidth: 1, borderBottomColor: C.line }}>
                        <Text style={{ flex: 1, color: C.ink }}>{x.name}</Text><Text style={{ color: C.muted }}>{x.sid}</Text>
                      </Pressable>
                    ))}
                  </>
                ) : (
                  <View style={{ flexDirection: 'row', gap: 8 }}>
                    <View style={{ flex: 1 }}><Select label="Gender" value={f.gender} blank="Any" options={(d.genders || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('gender', v)} /></View>
                    <View style={{ flex: 1 }}><Select label="Stream" value={f.stream} blank="Any" options={(d.streams || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => set('stream', v)} /></View>
                  </View>
                )}
                {(d.terms || []).length > 1 ? <Select label="Term (for {class}, {balance})" value={f.term_id} options={d.terms.map((x: any) => ({ value: x.id, label: x.full_name }))} onChange={(v) => set('term_id', v)} /> : null}
              </>
            )}
          </Panel>
          <Panel icon="create" title="Message">
            {email || inapp ? <Field label={email ? 'Subject' : 'Title'} value={f.title} onChangeText={(v) => set('title', v)} /> : <Field label="Title (for your records)" value={f.title} onChangeText={(v) => set('title', v)} />}
            {(d.templates || []).length ? <Select label="Start from a template" value={f.tpl} blank="None" options={d.templates.map((t: any) => ({ value: t.id, label: t.name, sub: t.category }))}
              onChange={(v) => { const t = d.templates.find((x: any) => x.id === v); setF((x: any) => ({ ...x, tpl: v, body: t ? t.body : x.body })); }} /> : null}
            <TextInput ref={bodyRef} value={f.body} onChangeText={(v) => set('body', v)} multiline placeholder="Dear {parent}, …" placeholderTextColor={C.faint} accessibilityLabel="Message text"
              onSelectionChange={(e) => { sel.current = e.nativeEvent.selection; }} textAlignVertical="top" style={[s.inputWrap, { minHeight: 150, color: C.ink, fontSize: 15, paddingTop: 10 }]} />
            <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>{sg.chars} characters{!email && !inapp ? ` · ${sg.sms} SMS per parent` : ''}</Text>
            <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginTop: 8 }}>
              {(d.placeholders || []).map((ph: string) => (
                <Pressable key={ph} onPress={() => insert(ph)} style={{ backgroundColor: C.bg, borderRadius: 12, paddingHorizontal: 10, paddingVertical: 6, marginRight: 6 }}>
                  <Text style={{ color: C.brand, fontWeight: '600', fontSize: 12.5 }}>{ph}</Text>
                </Pressable>
              ))}
            </ScrollView>
            {prev?.sample ? (
              <View style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 12, padding: 10, marginTop: 10 }}>
                <Text style={{ color: C.muted, fontSize: 11.5, marginBottom: 3 }}>FIRST RECIPIENT SEES</Text>
                <Text style={{ color: C.ink }}>{prev.sample}</Text>
              </View>
            ) : null}
            {att ? <AttachChip att={att} onRemove={() => setAtt(null)} /> : (email || inapp) ? <Button title="Attach a file" kind="ghost" icon="attach" onPress={async () => { const a = await uploadAttachment(); if (a) setAtt(a); }} style={{ marginTop: 8 }} /> : null}
          </Panel>
          {ready && !inapp ? (
            <Panel icon="time" title="Send later">
              <Check label="Schedule this message" sub={`Sent automatically through ${email ? 'email' : d.gateway_label}`} value={f.schedule} onChange={(v) => set('schedule', v)} />
              {f.schedule ? (
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <View style={{ flex: 1 }}><Field label="Date (YYYY-MM-DD)" value={f.date} onChangeText={(v) => set('date', v)} /></View>
                  <View style={{ width: 110 }}><Field label="Time" value={f.time} onChangeText={(v) => set('time', v)} placeholder="08:00" /></View>
                </View>
              ) : null}
            </Panel>
          ) : null}
          <SaveBar text={prev ? `${prev.reachable} recipient${prev.reachable === 1 ? '' : 's'}` : 'Counting…'} sub={f.schedule ? `Scheduled ${f.date} ${f.time}` : inapp ? 'Posts now' : 'Created as a campaign; you then send it'}>
            <Button title={f.schedule ? 'Schedule' : inapp ? 'Post' : 'Create'} icon="send" busy={busy} disabled={!f.body.trim() || (prev && !prev.reachable)} onPress={send} style={{ minHeight: 46 }} />
          </SaveBar>
          <Sheet open={groupOpen} title="Save recipient group" onClose={() => setGroupOpen(false)}>
            <Field label="Group name" value={groupName} onChangeText={setGroupName} placeholder="e.g. SSS3 Science parents" />
            <Text style={{ color: C.muted, marginBottom: 10 }}>Saves who this message goes to (not the text). A group with the same name is replaced.</Text>
            <Button title="Save group" icon="bookmark" onPress={saveGroup} />
          </Sheet>
        </>
      );
    })()}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Announcements                                                        */
/* ------------------------------------------------------------------ */
const CATS = ['Info', 'Urgent', 'Event', 'Academic', 'Holiday'];
const AUDS = ['All', 'Staff', 'Parents', 'Students'];

const FMT: [string, IconName, string, string, string][] = [
  ['Bold', 'text', '*', '*', 'bold words'],
  ['Italic', 'text-outline', '_', '_', 'slanted words'],
  ['Heading', 'reorder-four-outline', '\n## ', '\n', 'Heading'],
  ['List', 'list', '\n- ', '', 'item'],
  ['Numbers', 'list-circle-outline', '\n1. ', '', 'item'],
  ['Link', 'link', '[', '](https://)', 'words'],
  ['Maths', 'calculator-outline', '\\( ', ' \\)', 'x^2 + 1'],
  ['Table', 'grid-outline', '\n\\begin{tabular}{|l|l|}\n\\hline\n', '\n\\hline\n\\end{tabular}\n', 'Day & Time \\\\\n\\hline\nMonday & 8:00'],
];

async function pickPicture(kind: 'camera' | 'library') {
  if (kind === 'camera') { if (!(await cameraAllowed('photograph it'))) return null; } else {
    const perm = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!perm.granted) { Alert.alert('Photos', 'Allow access to your photos to choose one.'); return null; }
  }
  const r = kind === 'camera'
    ? await ImagePicker.launchCameraAsync({ mediaTypes: ['images'], quality: 0.8 })
    : await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.8 });
  if (r.canceled || !r.assets?.[0]) return null;
  const x: any = r.assets[0];
  const res: any = await upload('/communication/attachments', { uri: x.uri, name: x.fileName || 'picture.jpg', mimeType: x.mimeType || 'image/jpeg', file: x.file }, { kind: 'picture' }, 'file');
  if (!res.ok) { Alert.alert('Not added', res.error || 'That picture could not be added.'); return null; }
  return { id: res.attachment.id, name: res.attachment.name, url: res.attachment.view_url };
}

function SeenSheet({ a, onClose }: { a: any; onClose: () => void }) {
  const [r, setR] = useState<any>(null);
  const [tab, setTab] = useState('not');
  useEffect(() => { if (a) { setR(null); api.site(a.report_url).then(setR).catch(() => setR({ ok: false })); } }, [a]);
  const list = !r || r.ok === false ? [] : tab === 'not' ? r.not_seen : tab === 'seen' ? r.seen_list : r.answers;
  return (
    <Sheet open={!!a} title="Seen by and replies" onClose={onClose}>
      {!r ? <Text style={{ color: C.muted }}>Loading…</Text> : r.ok === false ? <Text>Could not load.</Text> : (
        <>
          <Text style={{ color: C.ink, marginBottom: 6 }}><Text style={{ fontFamily: F.bold }}>{r.seen}</Text> of <Text style={{ fontFamily: F.bold }}>{r.total}</Text> students it is for have opened it.</Text>
          {r.tally?.length ? <Text style={{ color: C.muted, marginBottom: 8 }}>{r.tally.map((t: any) => `${t.label}: ${t.count}`).join(' · ')}</Text> : null}
          <Seg value={tab} onChange={setTab} options={[{ value: 'not', label: 'Not seen', count: r.not_seen.length }, { value: 'seen', label: 'Seen', count: r.seen_list.length },
            ...(r.reply_kind ? [{ value: 'ans', label: 'Replies', count: r.answers.length }] : [])]} />
          {list.map((x: any, i: number) => (
            <View key={i} style={{ flexDirection: 'row', paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: C.line }}>
              <Text style={{ flex: 1, color: C.ink }}><Text style={{ fontFamily: F.semi }}>{x.name}</Text>{x.class ? <Text style={{ color: C.muted }}> · {x.class}</Text> : null}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{tab === 'ans' ? `${x.answer} · ${x.at}` : x.seen || ''}</Text>
            </View>
          ))}
          {!list.length ? <Text style={{ color: C.muted, marginTop: 10 }}>Nobody here.</Text> : null}
        </>
      )}
    </Sheet>
  );
}

export function AnnouncementsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/communication/announcements');
  const { notify, banner } = useNotice();
  const [edit, setEdit] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const [q, setQ] = useState('');
  const [aud, setAud] = useState('');
  const [seen, setSeen] = useState<any>(null);
  const [prev, setPrev] = useState<any>(null);
  const [sel, setSel] = useState({ start: 0, end: 0 });
  const write = !p.data?.perms?.read_only;
  const forStudents = (x: any) => ['All', 'Students', 'Parents'].includes(x?.audience);
  const save = async () => {
    if (!edit.title.trim()) return notify('error', 'Give it a title.');
    setBusy(true);
    const r = await act(edit.id ? edit.edit_url : p.data.add_url, {
      title: edit.title, body: edit.body, audience: edit.audience, category: edit.category, is_pinned: edit.is_pinned ? 1 : '', needs_ack: edit.needs_ack ? 1 : '',
      starts_on: edit.starts_iso, ends_on: edit.ends_iso, attachment_id: '',
      picture_ids: (edit.pictures || []).map((x: any) => x.id).join(','), file_ids: (edit.files || []).map((x: any) => x.id).join(','),
      targets: forStudents(edit) ? (edit.targets || []).join(',') : '', jamb_only: forStudents(edit) && edit.jamb_only ? 1 : '',
      post_at: edit.post_at_iso || '', reply_kind: edit.reply_kind || '' });
    setBusy(false);
    if (!r.ok) return notify('error', r.error || 'Not saved.');
    setEdit(null); setPrev(null); notify('success', r.message || 'Saved.'); p.refresh();
  };
  const showPreview = async () => {
    const r = await act(p.data.preview_url, { title: edit.title, body: edit.body });
    if (r.ok) setPrev(r); else notify('error', r.error || 'No preview.');
  };
  const insert = ([, , before, after, ph]: [string, IconName, string, string, string]) => {
    const v = edit.body || '';
    const st = Math.min(sel.start, v.length), en = Math.min(sel.end, v.length);
    const mid = v.slice(st, en) || ph;
    setEdit({ ...edit, body: v.slice(0, st) + before + mid + after + v.slice(en) });
  };
  const del = (a: any) => Alert.alert('Delete announcement?', a.title_plain || a.title, [{ text: 'Cancel', style: 'cancel' }, { text: 'Delete', style: 'destructive', onPress: async () => {
    const r = await act(a.delete_url); if (!r.ok) return notify('error', r.error); notify('success', r.message || 'Deleted.'); p.refresh(); } }]);
  const blank = { id: 0, title: '', body: '', audience: 'All', category: 'Info', is_pinned: false, needs_ack: false, starts_iso: '', ends_iso: '',
    pictures: [], files: [], targets: [], jamb_only: false, post_at_iso: '', reply_kind: '' };
  const flip = (v: string) => setEdit((x: any) => ({ ...x, targets: (x.targets || []).includes(v) ? x.targets.filter((t: string) => t !== v) : [...(x.targets || []), v] }));
  const chip = (v: string, label: string) => {
    const on = (edit?.targets || []).includes(v);
    return (
      <Pressable key={v} onPress={() => flip(v)} accessibilityRole="button" accessibilityState={{ selected: on }}
        style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 99, marginRight: 6, marginBottom: 6, borderWidth: 1.5, borderColor: on ? C.brand : C.line, backgroundColor: on ? C.brand : 'transparent' }}>
        <Text style={{ color: on ? '#fff' : C.ink, fontSize: 13 }}>{label}</Text>
      </Pressable>
    );
  };
  return (
    <PageView p={p}>{() => {
      const ql = q.trim().toLowerCase();
      const items = (p.data.items || []).filter((a: any) => (!aud || a.audience === aud) && (!ql || `${a.title} ${a.body}`.toLowerCase().includes(ql)));
      return (
        <>
          <Head title="Announcements" sub={`${(p.data.items || []).length} posted`} right={write ? <Button title="Post" icon="add" onPress={() => { setPrev(null); setEdit({ ...blank }); }} /> : undefined} />
          {banner}
          {(p.data.items || []).length > 5 ? <Search value={q} onChange={setQ} placeholder="Search announcements" /> : null}
          <AudienceChips items={p.data.items || []} value={aud} onChange={setAud} />
          {!items.length ? <Blank icon="megaphone" title="No announcements" text="Post a notice for staff, parents or students." /> : items.map((a: any) => (
            <NoticeCard key={a.id} a={a}
              right={write ? <ActionMenu items={[{ icon: 'create', label: 'Edit', onPress: () => { setPrev(null); setEdit({ ...a, pictures: a.pictures || [], files: a.files || [], targets: a.targets || [] }); } },
                ...(a.counts_students ? [{ icon: 'eye' as IconName, label: 'Seen by and replies', onPress: () => setSeen(a) }] : []),
                { icon: 'trash', label: 'Delete', danger: true, onPress: () => del(a) }]} /> : undefined}>
              {a.starts_on || a.ends_on || a.needs_ack || (a.counts_students && a.is_posted) || a.reply_counts?.length ? (
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', marginTop: 12, paddingTop: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                  {a.starts_on || a.ends_on ? (
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginRight: 14 }}>
                      <Icon name="calendar-outline" size={14} color={C.muted} />
                      <Text style={{ color: C.muted, fontSize: 12.5, marginLeft: 5 }}>{a.starts_on || 'Now'} – {a.ends_on || 'until removed'}</Text>
                    </View>) : null}
                  {a.needs_ack ? (
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginRight: 14 }}>
                      <Icon name="checkmark-done" size={15} color={tfg('#15803d')} />
                      <Text style={{ color: tfg('#15803d'), fontSize: 12.5, fontFamily: F.bold, marginLeft: 5 }}>{a.ack_count} read it</Text>
                    </View>) : null}
                  {a.counts_students && a.is_posted ? (
                    <Pressable onPress={() => setSeen(a)} style={{ flexDirection: 'row', alignItems: 'center', marginRight: 14 }} accessibilityRole="button">
                      <Icon name="eye-outline" size={15} color={C.brand} />
                      <Text style={{ color: C.brand, fontSize: 12.5, fontFamily: F.bold, marginLeft: 5 }}>Seen by {a.seen_count}</Text>
                    </Pressable>) : null}
                  {(a.reply_counts || []).map((rc: any) => <Text key={rc.label} style={{ color: C.muted, fontSize: 12.5, marginRight: 12 }}>{rc.label}: {rc.count}</Text>)}
                </View>
              ) : null}
              {a.needs_ack ? <Button title="I've read this" kind="soft" icon="checkmark-done" onPress={async () => { const r = await act(`/communication/announcements/${a.id}/ack`); notify(r.ok ? 'success' : 'error', r.ok ? 'Acknowledged.' : r.error); p.refresh(); }} style={{ marginTop: 10 }} /> : null}
            </NoticeCard>
          ))}
          <SeenSheet a={seen} onClose={() => setSeen(null)} />
          <Sheet open={!!edit} title={edit?.id ? 'Edit announcement' : 'New announcement'} onClose={() => { setEdit(null); setPrev(null); }}>
            {edit ? (
              <>
                <Field label="Title (*bold*, _italic_, ~crossed out~ and \( x^2 \) work)" value={edit.title} onChangeText={(v) => setEdit({ ...edit, title: v })} />
                <Text style={s.label}>Message</Text>
                <ScrollView horizontal showsHorizontalScrollIndicator={false} keyboardShouldPersistTaps="handled" style={{ marginBottom: 6 }}>
                  {FMT.map((f) => (
                    <Pressable key={f[0]} onPress={() => insert(f)} accessibilityLabel={f[0]} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 10, paddingVertical: 7, borderRadius: 10, backgroundColor: tbg('#f1f5f9'), marginRight: 6 }}>
                      <Icon name={f[1]} size={15} color={C.slate} /><Text style={{ color: C.slate, fontSize: 12.5, marginLeft: 4 }}>{f[0]}</Text>
                    </Pressable>))}
                </ScrollView>
                <TextInput value={edit.body} onChangeText={(v) => setEdit({ ...edit, body: v })} multiline accessibilityLabel="Announcement text" textAlignVertical="top"
                  onSelectionChange={(e) => setSel(e.nativeEvent.selection)}
                  style={[s.inputWrap, { minHeight: 140, color: C.ink, fontSize: 15, paddingTop: 10, marginBottom: 6 }]} />
                <Text style={{ color: C.faint, fontSize: 12, marginBottom: 10 }}>*bold* · _italic_ · ~crossed out~ · ## heading · - list · [words](https://…) · \( maths \) · \[ maths \]</Text>
                <Button title={prev ? 'Refresh preview' : 'Preview'} kind="ghost" icon="eye-outline" onPress={showPreview} />
                {prev ? (
                  <View style={{ borderWidth: 1, borderStyle: 'dashed', borderColor: C.line, borderRadius: 14, padding: 10, marginVertical: 8 }}>
                    <Text style={{ color: C.muted, fontSize: 11.5, fontFamily: F.bold }}>HOW IT WILL LOOK</Text>
                    <NoticeBody a={{ title_html: prev.title_html, html: prev.html, pictures: edit.pictures }} preview />
                    <NoticeFiles files={edit.files} />
                    <Text style={{ color: C.muted, fontSize: 12, marginTop: 6 }}>Phone notification: {prev.title_plain} — {prev.plain}</Text>
                  </View>) : null}
                <Text style={[s.label, { marginTop: 8 }]}>Pictures ({(edit.pictures || []).length}/{p.data.max_pictures || 6})</Text>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center' }}>
                  {(edit.pictures || []).map((x: any) => (
                    <View key={x.id} style={{ marginRight: 8, marginBottom: 8 }}>
                      <Image source={{ uri: /^https?:|^data:/.test(x.url) ? x.url : getBaseUrl() + x.url }} style={{ width: 76, height: 58, borderRadius: 10 }} />
                      <Pressable accessibilityLabel="Remove picture" onPress={() => setEdit((e: any) => ({ ...e, pictures: e.pictures.filter((y: any) => y.id !== x.id) }))} hitSlop={8}
                        style={{ position: 'absolute', top: -6, right: -6 }}><Icon name="close-circle" size={20} color={C.ink} /></Pressable>
                    </View>))}
                </View>
                {(edit.pictures || []).length < (p.data.max_pictures || 6) ? (
                  <View style={{ flexDirection: 'row', gap: 8 }}>
                    <Button title="Camera" kind="ghost" icon="camera" onPress={async () => { const x = await pickPicture('camera'); if (x) setEdit((e: any) => ({ ...e, pictures: [...(e.pictures || []), x] })); }} style={{ flex: 1 }} />
                    <Button title="Gallery" kind="ghost" icon="images" onPress={async () => { const x = await pickPicture('library'); if (x) setEdit((e: any) => ({ ...e, pictures: [...(e.pictures || []), x] })); }} style={{ flex: 1 }} />
                  </View>) : null}
                <Text style={[s.label, { marginTop: 10 }]}>Files</Text>
                {(edit.files || []).map((f: any) => <AttachChip key={f.id} att={f} onRemove={() => setEdit((e: any) => ({ ...e, files: e.files.filter((y: any) => y.id !== f.id) }))} />)}
                {(edit.files || []).length < (p.data.max_files || 5) ? <Button title="Attach a file" kind="ghost" icon="attach" onPress={async () => { const x = await uploadAttachment(); if (x) setEdit((e: any) => ({ ...e, files: [...(e.files || []), x] })); }} style={{ marginTop: 6 }} /> : null}
                <View style={{ height: 10 }} />
                <Select label="Who sees it" value={edit.audience} options={AUDS.map((x) => ({ value: x, label: x }))} onChange={(v) => setEdit({ ...edit, audience: v })} />
                {forStudents(edit) && (p.data.class_options || []).length ? (
                  <>
                    <Text style={s.label}>Only these classes (none = every class)</Text>
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginBottom: 6 }}>
                      {(p.data.class_options || []).map((c: any) => [chip(c.value, c.label), ...((edit.targets || []).includes(c.value) ? [] : (c.arms || []).map((x: any) => chip(x.value, x.label)))])}
                    </View>
                  </>) : null}
                {forStudents(edit) ? <Check label="Only JAMB students" sub="Students who have JAMB subjects" value={!!edit.jamb_only} onChange={(v) => setEdit({ ...edit, jamb_only: v })} /> : null}
                <Select label="Category" value={edit.category} options={Array.from(new Set([...CATS, edit.category])).map((x) => ({ value: x, label: x }))} onChange={(v) => setEdit({ ...edit, category: v })} />
                <DateTimeField label="Post later" time value={edit.post_at_iso || ''} onChange={(v) => setEdit((e: any) => ({ ...e, post_at_iso: v }))}
                  placeholder="Now (tap to choose a time)" min={edit.id ? undefined : todayYmd()} />
                <View style={{ flexDirection: 'row', gap: 8, alignItems: 'flex-start' }}>
                  <DateTimeField label="Show from" value={edit.starts_iso || ''} onChange={(v) => setEdit((e: any) => ({ ...e, starts_iso: v }))} placeholder="Now" style={{ flex: 1 }} />
                  <DateTimeField label="Until" value={edit.ends_iso || ''} onChange={(v) => setEdit((e: any) => ({ ...e, ends_iso: v }))} placeholder="No end"
                    min={edit.starts_iso || undefined} style={{ flex: 1 }} />
                </View>
                <Select label="Ask staff for a reply (students and parents only read)" value={edit.reply_kind || ''} options={(p.data.reply_kinds || [{ value: '', label: 'No reply needed' }]).map((k: any) => ({ value: k.value, label: k.label }))} onChange={(v) => setEdit({ ...edit, reply_kind: v })} />
                <Check label="Pin to the top" value={!!edit.is_pinned} onChange={(v) => setEdit({ ...edit, is_pinned: v })} />
                <Check label="Ask people to acknowledge" sub="Shows who has read it" value={!!edit.needs_ack} onChange={(v) => setEdit({ ...edit, needs_ack: v })} />
                <Button title={edit.id ? 'Save changes' : (edit.post_at_iso ? 'Schedule announcement' : 'Post announcement')} icon="megaphone" busy={busy} onPress={save} style={{ marginTop: 10 }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* History                                                              */
/* ------------------------------------------------------------------ */
export function CommsHistoryScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/communication/messages');
  const { notify, banner } = useNotice();
  const [filters, setFilters] = useState(false);
  const [q, setQ] = useState('');
  useFocusEffect(React.useCallback(() => { p.refresh(); }, [])); // eslint-disable-line
  return (
    <PageView p={p}>{() => {
      const d = p.data;
      const sl = d.sel || {};
      const nf = ['type', 'status', 'sender', 'from', 'to'].filter((k) => sl[k]).length;
      return (
        <>
          <Head title="Message history" sub={`${d.total} item${d.total === 1 ? '' : 's'}`}
            right={<ActionMenu items={[
              { icon: 'create', label: 'New message', onPress: () => openUrl(navigation, '/communication/compose') },
              { icon: 'stats-chart', label: 'Reports', onPress: () => openUrl(navigation, '/communication/reports') },
              d.is_admin && { icon: 'play', label: 'Send scheduled messages that are due', onPress: async () => { const r = await act(d.urls.process_scheduled); notify(r.ok ? 'success' : 'error', r.message || r.error); p.refresh(); } },
            ]} />} />
          {banner}
          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
            <View style={{ flex: 1 }}><Search value={q || sl.q || ''} onChange={setQ} placeholder="Search titles and text" /></View>
            {q && q !== sl.q ? <Button title="Go" kind="soft" onPress={() => p.go({ q, page: 1 })} style={{ marginLeft: 6, marginBottom: 10 }} /> : null}
          </View>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
            <Pressable onPress={() => setFilters(true)} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 4 }}>
              <Icon name="options" size={18} color={C.brand} /><Text style={{ color: C.brand, fontWeight: '700', marginLeft: 5 }}>Filters{nf ? ` (${nf})` : ''}</Text>
            </Pressable>
            {nf || sl.q ? <Pressable onPress={() => { setQ(''); p.go({ type: '', status: '', sender: '', from: '', to: '', q: '', page: 1 }); }} style={{ marginLeft: 12 }}><Text style={{ color: C.muted }}>Clear</Text></Pressable> : null}
          </View>
          {!(d.items || []).length ? <Blank icon="time" title="Nothing found" /> : d.items.map((m: any) => (
            <Pressable key={`${m.kind}${m.id}`} onPress={() => m.kind === 'campaign' ? navigation.navigate('Campaign', { url: m.url }) : openUrl(navigation, '/communication/announcements')} style={[s.card, { paddingVertical: 12 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <View style={{ width: 36, height: 36, borderRadius: 10, backgroundColor: tbg('#f1f5f9'), alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                  <Icon name={CH_ICON[m.type] || 'chatbubble'} size={18} color={tfg(CH_COL[m.type] || C.slate)} />
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }} numberOfLines={1}>{m.title}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{m.date} · {m.audience_label}{m.by ? ` · ${m.by}` : ''}</Text>
                  {m.scheduled_at ? <Text style={{ color: C.brand, fontSize: 12 }}>Scheduled {m.scheduled_at}</Text> : null}
                </View>
                <View style={{ alignItems: 'flex-end' }}>
                  <Pill text={m.status} tint={statusTint(m.status)} />
                  {m.kind === 'campaign' ? <Text style={{ color: C.slate, fontSize: 12, marginTop: 3 }}>{m.sent_count}/{m.recipient_count} sent</Text> : null}
                </View>
              </View>
            </Pressable>
          ))}
          {d.pages > 1 ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 4 }}>
              <Button title="Newer" kind="ghost" icon="chevron-back" disabled={!d.has_prev} onPress={() => p.go({ page: d.page_no - 1 })} />
              <Text style={{ color: C.muted }}>Page {d.page_no} of {d.pages}</Text>
              <Button title="Older" kind="ghost" iconRight="chevron-forward" disabled={!d.has_next} onPress={() => p.go({ page: d.page_no + 1 })} />
            </View>
          ) : null}
          <Sheet open={filters} title="Filter history" onClose={() => setFilters(false)}>
            <Select label="Type" value={sl.type || ''} blank="Everything" options={(d.types || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ type: v, page: 1 })} />
            <Select label="Status" value={sl.status || ''} blank="Any" options={(d.statuses || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ status: v, page: 1 })} />
            <Select label="Sent by" value={sl.sender || ''} blank="Anyone" options={(d.senders || []).map((x: string) => ({ value: x, label: x }))} onChange={(v) => p.go({ sender: v, page: 1 })} />
            <DateRange from={sl.from} to={sl.to} onApply={(a, b) => p.go({ from: a, to: b, page: 1 })} />
            <Button title="Done" onPress={() => setFilters(false)} style={{ marginTop: 8 }} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

function DateRange({ from, to, onApply }: { from?: string; to?: string; onApply: (a: string, b: string) => void }) {
  const [a, setA] = useState(from || '');
  const [b, setB] = useState(to || '');
  useEffect(() => { setA(from || ''); setB(to || ''); }, [from, to]);
  const quick = (days: number) => { const t = new Date(); const s0 = new Date(Date.now() - days * 864e5); onApply(isoDay(s0), isoDay(t)); };
  return (
    <>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <View style={{ flex: 1 }}><Field label="From (YYYY-MM-DD)" value={a} onChangeText={setA} /></View>
        <View style={{ flex: 1 }}><Field label="To" value={b} onChangeText={setB} /></View>
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
        <Button title="Apply dates" kind="soft" onPress={() => onApply(a, b)} />
        <Button title="7 days" kind="ghost" onPress={() => quick(7)} />
        <Button title="30 days" kind="ghost" onPress={() => quick(30)} />
        <Button title="This term (90)" kind="ghost" onPress={() => quick(90)} />
      </View>
    </>
  );
}

/* ------------------------------------------------------------------ */
/* Templates                                                            */
/* ------------------------------------------------------------------ */
export function TemplatesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/communication/templates');
  const { notify, banner } = useNotice();
  const [edit, setEdit] = useState<any>(null);
  const [q, setQ] = useState('');
  const [busy, setBusy] = useState(false);
  const write = !p.data?.perms?.read_only;
  const run = async (url: string, fields: any = {}) => { const r = await act(url, fields); notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error); if (r.ok) p.refresh(); return r.ok; };
  const save = async () => {
    if (!edit.name.trim() || !edit.body.trim()) return notify('error', 'A template needs a name and a message.');
    setBusy(true);
    const ok = await run(edit.id ? edit.edit_url : p.data.add_url, { name: edit.name, body: edit.body, category: edit.category || 'General', is_active: edit.is_active ? 1 : '' });
    setBusy(false);
    if (ok) setEdit(null);
  };
  return (
    <PageView p={p}>{() => {
      const d = p.data;
      const ql = q.trim().toLowerCase();
      const list = (d.templates || []).filter((t: any) => !ql || `${t.name} ${t.body} ${t.category}`.toLowerCase().includes(ql));
      return (
        <>
          <Head title="Message templates" sub={`${(d.templates || []).length} templates`} right={write ? <Button title="New" icon="add" onPress={() => setEdit({ id: 0, name: '', body: '', category: d.sel?.category || 'General', is_active: true })} /> : undefined} />
          {banner}
          <Search value={q} onChange={setQ} placeholder="Search templates" />
          {(d.categories || []).length ? <Select label="Category" value={d.sel?.category || ''} blank="All categories" options={d.categories.map((c: string) => ({ value: c, label: c }))} onChange={(v) => p.go({ category: v })} /> : null}
          {!list.length ? <Blank icon="document-text" title="No templates" text="Save messages you send often, with placeholders like {parent} and {student}." /> : list.map((t: any) => (
            <View key={t.id} style={[s.card, !t.is_active && { opacity: 0.6 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Pressable accessibilityLabel={t.is_favorite ? 'Remove from favourites' : 'Add to favourites'} onPress={() => write && run(t.favorite_url)} hitSlop={8} style={{ marginRight: 8 }}>
                  <Icon name={t.is_favorite ? 'star' : 'star-outline'} size={20} color={tfg(t.is_favorite ? '#f59e0b' : C.faint)} />
                </Pressable>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{t.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12 }}>{t.category}{!t.is_active ? ' · switched off' : ''}</Text>
                </View>
                <ActionMenu items={[
                  { icon: 'send', label: 'Use in a new message', onPress: () => openUrl(navigation, t.use_url) },
                  { icon: 'copy', label: 'Copy the text', onPress: async () => { await Clipboard.setStringAsync(t.body); notify('success', 'Copied.'); } },
                  write && { icon: 'create', label: 'Edit', onPress: () => setEdit({ ...t }) },
                  write && { icon: 'duplicate', label: 'Duplicate', onPress: () => run(t.duplicate_url) },
                  write && { icon: 'trash', label: 'Delete', danger: true, onPress: () => Alert.alert('Delete template?', t.name, [{ text: 'Cancel', style: 'cancel' }, { text: 'Delete', style: 'destructive', onPress: () => run(t.delete_url) }]) },
                ]} />
              </View>
              <Text style={{ color: C.slate, marginTop: 6, lineHeight: 19 }} numberOfLines={4}>{t.body}</Text>
            </View>
          ))}
          <Sheet open={!!edit} title={edit?.id ? 'Edit template' : 'New template'} onClose={() => setEdit(null)}>
            {edit ? (
              <>
                <Field label="Name" value={edit.name} onChangeText={(v) => setEdit({ ...edit, name: v })} />
                <Field label="Category" value={edit.category} onChangeText={(v) => setEdit({ ...edit, category: v })} placeholder="General" />
                <Text style={s.label}>Message</Text>
                <TextInput value={edit.body} onChangeText={(v) => setEdit({ ...edit, body: v })} multiline accessibilityLabel="Template text" textAlignVertical="top"
                  style={[s.inputWrap, { minHeight: 140, color: C.ink, fontSize: 15, paddingTop: 10 }]} />
                <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginVertical: 8 }}>
                  {(d.placeholders || []).map((ph: string) => (
                    <Pressable key={ph} onPress={() => setEdit({ ...edit, body: `${edit.body}${ph}` })} style={{ backgroundColor: C.bg, borderRadius: 12, paddingHorizontal: 10, paddingVertical: 6, marginRight: 6 }}>
                      <Text style={{ color: C.brand, fontWeight: '600', fontSize: 12.5 }}>{ph}</Text>
                    </Pressable>
                  ))}
                </ScrollView>
                {edit.id ? <Check label="In use" sub="Switched-off templates don't show in the composer" value={!!edit.is_active} onChange={(v) => setEdit({ ...edit, is_active: v })} /> : null}
                <Button title="Save template" icon="save" busy={busy} onPress={save} style={{ marginTop: 8 }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Parent contacts                                                      */
/* ------------------------------------------------------------------ */
export function ContactsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/communication/contacts');
  const [q, setQ] = useState('');
  return (
    <PageView p={p}>{() => {
      const d = p.data;
      const cov = d.cov || {};
      const ql = q.trim().toLowerCase();
      const rows = (d.rows || []).filter((r: any) => !ql || `${r.student.full_name} ${r.student.student_id} ${r.contacts.map((c: any) => `${c.name} ${c.phone_number}`).join(' ')}`.toLowerCase().includes(ql));
      return (
        <>
          <Head title="Parent contacts" sub={cov.total ? `${cov.with_contact ?? 0} of ${cov.total} students have a parent's number` : undefined} />
          <Seg value={d.missing ? 'missing' : 'all'} onChange={(v) => p.go({ missing: v === 'missing' ? 1 : '' })} options={[{ value: 'all', label: 'Everyone' }, { value: 'missing', label: 'No number' }]} />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1 }}><Select label="Class" value={d.class_id} blank="All classes" options={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} onChange={(v) => p.go({ class_id: v })} /></View>
            {(d.terms || []).length > 1 ? <View style={{ flex: 1 }}><Select label="Term" value={d.term_id} options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name }))} onChange={(v) => p.go({ term_id: v })} /></View> : null}
          </View>
          <Search value={q} onChange={setQ} placeholder="Student, parent or number" />
          <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>{rows.length} student{rows.length === 1 ? '' : 's'}</Text>
          {rows.map((r: any) => (
            <View key={r.student.id} style={[s.card, { paddingVertical: 11 }]}>
              <Pressable onPress={() => openUrl(navigation, r.student.view_url, r.student.full_name)} style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{r.student.full_name}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.student.student_id}</Text>
              </Pressable>
              {!r.contacts.length ? <Text style={{ color: C.bad, fontSize: 12.5, marginTop: 4 }}>No parent phone number</Text> : r.contacts.map((c: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', alignItems: 'center', marginTop: 8 }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ color: C.ink }}>{c.name}{c.relationship ? ` (${c.relationship})` : ''}{c.is_primary ? ' · primary' : ''}</Text>
                    <Text style={{ color: C.slate, fontSize: 13 }}>{c.phone_number}</Text>
                  </View>
                  <Pressable accessibilityLabel={`Call ${c.name}`} onPress={() => Linking.openURL(`tel:${c.phone_number}`)} style={{ padding: 8 }}><Icon name="call" size={20} color={C.brand} /></Pressable>
                  <Pressable accessibilityLabel={`Text ${c.name}`} onPress={() => Linking.openURL(`sms:${c.phone_number}`)} style={{ padding: 8 }}><Icon name="chatbubble" size={20} color={C.brand} /></Pressable>
                  {c.wa_intl ? <Pressable accessibilityLabel={`WhatsApp ${c.name}`} onPress={() => Linking.openURL(`https://wa.me/${c.wa_intl}`)} style={{ padding: 8 }}><Icon name="logo-whatsapp" size={20} color={tfg('#16a34a')} /></Pressable> : null}
                </View>
              ))}
            </View>
          ))}
          {rows.length >= 400 ? <Banner tone="info" text="Showing the first 400 — pick a class to narrow it down." /> : null}
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Reports                                                              */
/* ------------------------------------------------------------------ */
export function CommsReportsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/communication/reports');
  return (
    <PageView p={p}>{() => {
      const d = p.data.data || {};
      const u = p.data.urls || {};
      return (
        <>
          <Head title="Messaging reports" sub={`${d.from} to ${d.to}`}
            right={<ActionMenu items={[
              { icon: 'download', label: 'Download Excel', onPress: () => download(withQuery(u.export_xlsx, { from: d.from, to: d.to }), 'Messaging report') },
              { icon: 'document', label: 'Download CSV', onPress: () => download(withQuery(u.export_csv, { from: d.from, to: d.to }), 'Messaging report') },
            ]} />} />
          <View style={s.card}><DateRange from={d.from} to={d.to} onApply={(a, b) => p.go({ from: a, to: b })} /></View>
          <Tiles hero items={[
            { label: 'Campaigns', value: d.total_campaigns ?? 0 },
            { label: 'Recipients', value: d.recipients ?? 0 },
            { label: 'Delivered', value: d.delivery_rate == null ? '–' : d.delivery_rate, unit: d.delivery_rate == null ? '' : '%', sub: `${d.sent ?? 0} sent · ${d.failed ?? 0} failed`, tone: d.failed ? 'mid' : 'good' },
            { label: 'Read', value: d.read_rate == null ? '–' : d.read_rate, unit: d.read_rate == null ? '' : '%', sub: `${d.read ?? 0} read` },
            { label: 'Pending', value: d.pending ?? 0 },
            { label: 'Announcements', value: d.announcements ?? 0 },
            { label: 'Scheduled', value: d.scheduled ?? 0 },
            { label: 'Drafts', value: d.drafts ?? 0 },
          ]} />
          {(d.sent || d.failed || d.pending) ? (
            <Panel icon="pie-chart" title="Delivery">
              <StackBar parts={[{ label: 'Sent', value: d.sent || 0, color: C.good }, { label: 'Failed', value: d.failed || 0, color: C.bad }, { label: 'Pending', value: d.pending || 0, color: tfg('#f59e0b') }]} />
            </Panel>
          ) : null}
          <Panel icon="layers" title="By channel">
            {!(d.by_channel || []).length ? <Text style={{ color: C.muted }}>No campaigns in these dates.</Text> : d.by_channel.map((c: any, i: number) => (
              <View key={c.channel} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, borderTopWidth: i ? 1 : 0, borderTopColor: C.line }}>
                <Icon name={CH_ICON[c.channel] || 'chatbubble'} size={18} color={tfg(CH_COL[c.channel] || C.slate)} />
                <Text style={{ flex: 1, marginLeft: 10, color: C.ink, fontWeight: '600' }}>{c.channel}</Text>
                <Text style={{ color: C.slate, fontSize: 13 }}>{c.campaigns} campaigns · {c.sent}/{c.recipients} sent</Text>
              </View>
            ))}
          </Panel>
        </>
      );
    }}</PageView>
  );
}

/* ------------------------------------------------------------------ */
/* Settings                                                             */
/* ------------------------------------------------------------------ */
export function CommsSettingsScreen({ route }: any) {
  const p = useSite(route.params?.url || '/communication/settings');
  const { notify, banner } = useNotice();
  const [cfg, setCfg] = useState<any>(null);
  const [auto, setAuto] = useState<Record<string, boolean>>({});
  const [phone, setPhone] = useState('');
  const [busy, setBusy] = useState('');
  useEffect(() => {
    if (!p.data) return;
    setCfg({ ...p.data.cfg });
    setAuto(Object.fromEntries((p.data.automations || []).map((a: any) => [a.key, !!a.enabled])));
  }, [p.data]);
  const d = p.data;
  const write = !d?.perms?.read_only;
  const save = async () => {
    setBusy('save');
    const r = await act(d.urls.save, { provider: cfg.provider, sender: cfg.sender, termii_key: cfg.termii_key, twilio_sid: cfg.twilio_sid, twilio_token: cfg.twilio_token, keep_secrets: 1 });
    setBusy('');
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error); if (r.ok) p.refresh();
  };
  const test = async () => {
    if (!phone.trim()) return notify('error', 'Enter a phone number.');
    setBusy('test');
    const r = await act(d.urls.test, { phone: phone.trim() });
    setBusy('');
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
  };
  const saveAuto = async () => {
    setBusy('auto');
    const f: Record<string, any> = {};
    Object.entries(auto).forEach(([k, v]) => { if (v) f[k] = 'on'; });
    const r = await act(d.urls.save_automations, f);
    setBusy('');
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
  };
  return (
    <PageView p={p}>{() => !cfg ? null : (() => {
      const cats = Array.from(new Set((d.automations || []).map((a: any) => a.category || 'Other'))) as string[];
      return (
        <>
          <Head title="Messaging settings" sub={d.configured ? `Sending through ${d.provider_label}` : 'No SMS gateway yet'} />
          {banner}
          <Panel icon="cellular" title="SMS gateway" sub={d.configured ? (d.balance_ok ? `Balance: ${d.balance}` : 'Connected') : 'Messages are sent from staff phones until this is set up'}>
            <Select label="Provider" value={cfg.provider} options={(d.providers || []).map((x: any) => ({ value: x.key, label: x.label }))} onChange={(v) => setCfg({ ...cfg, provider: v })} />
            {cfg.provider !== 'none' ? <Field label="Sender ID" value={cfg.sender} onChangeText={(v) => setCfg({ ...cfg, sender: v })} editable={write} placeholder="e.g. MYSCHOOL" /> : null}
            {cfg.provider === 'termii' ? <Field label={cfg.termii_key_set ? 'API key (saved — type to replace)' : 'API key'} value={cfg.termii_key} onChangeText={(v) => setCfg({ ...cfg, termii_key: v })} secureTextEntry autoCapitalize="none" editable={write} /> : null}
            {cfg.provider === 'twilio' ? (
              <>
                <Field label="Account SID" value={cfg.twilio_sid} onChangeText={(v) => setCfg({ ...cfg, twilio_sid: v })} autoCapitalize="none" editable={write} />
                <Field label={cfg.twilio_token_set ? 'Auth token (saved — type to replace)' : 'Auth token'} value={cfg.twilio_token} onChangeText={(v) => setCfg({ ...cfg, twilio_token: v })} secureTextEntry autoCapitalize="none" editable={write} />
              </>
            ) : null}
            {write ? <Button title="Save gateway" icon="save" busy={busy === 'save'} onPress={save} /> : null}
          </Panel>
          {d.configured ? (
            <Panel icon="paper-plane" title="Send a test SMS">
              <Field label="Phone number" value={phone} onChangeText={setPhone} keyboardType="phone-pad" placeholder="080…" />
              <Button title="Send test" kind="soft" icon="send" busy={busy === 'test'} onPress={test} />
            </Panel>
          ) : null}
          {(d.automations || []).length ? (
            <Panel icon="flash" title="Automatic messages" sub="Sent by the system when something happens">
              {cats.map((c) => (
                <View key={c}>
                  <Text style={[s.section, { marginTop: 8 }]}>{c}</Text>
                  {d.automations.filter((a: any) => (a.category || 'Other') === c).map((a: any) => (
                    <Check key={a.key} label={a.label} sub={a.description} value={!!auto[a.key]} onChange={(v) => write && setAuto({ ...auto, [a.key]: v })} />
                  ))}
                </View>
              ))}
              {d.is_admin ? <Button title="Save automations" icon="save" busy={busy === 'auto'} onPress={saveAuto} style={{ marginTop: 8 }} /> : <Text style={{ color: C.muted, marginTop: 6 }}>Only administrators can change these.</Text>}
            </Panel>
          ) : null}
        </>
      );
    })()}</PageView>
  );
}
