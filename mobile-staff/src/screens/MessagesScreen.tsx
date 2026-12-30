import React, { useEffect, useState, useRef } from 'react';
import { Linking, Pressable, View } from 'react-native';
import { afterTouch } from '../touch';
import { api, Form } from '../api';
import { useLoad } from '../useLoad';
import { useKeptLoad } from '../offline/kept';
import { confirm } from '../confirm';
import { Avatar, Button, C, Card, Choices, Empty, ErrorBox, F, Field, Icon, IconName, Loading, Pill, Row, Screen, Section, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';
import { LIFT } from './comms/NoticeCard';
import { useLeaveGuard } from '../leaveGuard';

const CH: Record<string, { icon: IconName; fg: string; bg: string }> = {
  SMS: { icon: 'chatbox-ellipses', fg: '#0369a1', bg: '#e0f2fe' },
  WhatsApp: { icon: 'logo-whatsapp', fg: '#15803d', bg: '#dcfce7' },
  Email: { icon: 'mail', fg: '#7c3aed', bg: '#ede9fe' },
};
const chOf = (t: string) => CH[t] || { icon: 'chatbubbles' as IconName, fg: '#4338ca', bg: '#e0e7ff' };

/** A big tappable card that starts something (new message, new notice). */
export function StartCard({ icon, title, sub, onPress }: { icon: IconName; title: string; sub: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button"
      style={({ pressed }) => [LIFT, { flexDirection: 'row', alignItems: 'center', backgroundColor: C.card, borderRadius: 22, padding: 14, marginBottom: 16 }, pressed && { opacity: 0.7 }]}>
      <View style={{ width: 42, height: 42, borderRadius: 14, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center' }}>
        <Icon name={icon} size={20} color="#fff" />
      </View>
      <View style={{ flex: 1, marginLeft: 12 }}>
        <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15.5 }}>{title}</Text>
        <Text style={{ color: C.muted, fontSize: 13 }}>{sub}</Text>
      </View>
      <Icon name="add-circle" size={24} color={C.brand} />
    </Pressable>
  );
}

function SentBar({ sent, total }: { sent: number; total: number }) {
  const p = total ? Math.min(100, Math.round((sent / total) * 100)) : 0;
  return (
    <View style={{ height: 6, borderRadius: 6, backgroundColor: tbg('#e2e8f0'), overflow: 'hidden', marginTop: 8 }}>
      <View style={{ width: `${p}%`, height: '100%', borderRadius: 6, backgroundColor: tbg(p >= 100 ? '#16a34a' : '#6366f1') }} />
    </View>
  );
}

export default function MessagesScreen({ navigation }: any) {
  const list = useKeptLoad<any>('msg_list', () => api.web('messages'), []);
  const items = (list.data?.items || []).filter((i: any) => i.kind === 'campaign');
  return (
    <Screen refreshing={list.loading && !!list.data} onRefresh={list.reload}>
      <StartCard icon="create" title="New message to parents" sub="SMS or WhatsApp, to everyone, a class or chosen students"
        onPress={() => navigation.navigate('Compose', { onDone: list.reload })} />
      {list.error ? <ErrorBox message={list.error} onRetry={list.reload} /> : null}
      {list.loading && !list.data ? <Loading /> : null}
      <Section title="Recent messages" />
      {items.length ? (
        <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, overflow: 'hidden', marginBottom: 16 }]}>
          {items.map((m: any, i: number) => {
            const ch = chOf(m.type);
            return (
              <Pressable key={`${m.kind}-${m.id}`} onPress={() => navigation.navigate('Message', { id: m.id })} accessibilityRole="button"
                style={({ pressed }) => [{ flexDirection: 'row', paddingHorizontal: 14, paddingVertical: 13, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { backgroundColor: C.soft }]}>
                <View style={{ width: 40, height: 40, borderRadius: 13, backgroundColor: tbg(ch.bg), alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name={ch.icon} size={19} color={tfg(ch.fg)} />
                </View>
                <View style={{ flex: 1, marginLeft: 12 }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Text style={{ flex: 1, fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{m.title || m.subject || 'Message'}</Text>
                    <Text style={{ color: C.faint, fontSize: 12, marginLeft: 8 }}>{m.date}</Text>
                  </View>
                  <Text style={{ color: C.muted, fontSize: 13 }} numberOfLines={1}>{[m.audience_label, m.type, m.status].filter(Boolean).join(' · ')}</Text>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ flex: 1 }}><SentBar sent={m.sent_count} total={m.recipient_count} /></View>
                    <Text style={{ color: C.slate, fontSize: 12, fontFamily: F.bold, marginLeft: 10, marginTop: 8 }}>{m.sent_count}/{m.recipient_count}</Text>
                  </View>
                </View>
              </Pressable>
            );
          })}
        </View>
      ) : !list.loading ? <Card><Empty icon="chatbubbles-outline" text="No messages sent yet." /></Card> : null}
    </Screen>
  );
}

export function ComposeScreen({ navigation, route }: any) {
  const form = useLoad(() => api.web('messages/compose'));
  // Other screens can open this with chosen students and a drafted message.
  const pre = route.params?.prefill || {};
  const [to, setTo] = useState<'all' | 'class' | 'students'>(pre.students?.length ? 'students' : 'all');
  const [classId, setClassId] = useState<number | null>(null);
  const [q, setQ] = useState('');
  const [found, setFound] = useState<any[]>([]);
  const [picked, setPicked] = useState<any[]>(pre.students || []);
  const [channel, setChannel] = useState('');
  const [body, setBody] = useState(pre.body || '');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const sent = useRef(false);
  useLeaveGuard(navigation, () => !sent.current && body.trim() !== String(pre.body || '').trim(), 'a message');
  const d = form.data;
  useEffect(() => { if (d && !channel) setChannel(d.pre_channel || d.channels?.[0] || 'SMS'); }, [d]);
  useEffect(() => {
    if (to !== 'students' || q.trim().length < 2) { setFound([]); return; }
    const t = setTimeout(() => afterTouch(async () => {
      try { const r = await api.web('messages/students', { q: q.trim() }); setFound(Array.isArray(r) ? r : []); } catch { /* ignore */ }
    }), 350);
    return () => clearTimeout(t);
  }, [q, to]);

  if (form.loading && !d) return <Loading page />;
  if (form.error) return <Screen><ErrorBox message={form.error} onRetry={form.reload} /></Screen>;
  const send = async () => {
    setBusy(true); setErr('');
    try {
      const f = new Form({ to: 'parents', channel, body: body.trim(), term_id: d.term_id,
        audience: to === 'class' ? 'class' : to === 'students' ? 'students' : 'all',
        class_id: to === 'class' ? classId : null });
      if (to === 'students') picked.forEach((s) => f.add('student_ids', s.id));
      const r = await api.webPost('messages/compose', f);
      route.params?.onDone?.();
      sent.current = true;
      const id = Number(String(r.redirect || '').match(/messages\/(\d+)/)?.[1] || 0);
      if (id) navigation.replace('Message', { id, note: r.message }); else navigation.goBack();
    } catch (e: any) { setErr(e.message); setBusy(false); }
  };
  const ready = body.trim() && (to === 'all' || (to === 'class' && classId) || (to === 'students' && picked.length));
  return (
    <Screen>
      <Card>
        <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Send to parents of</Text>
        <Choices items={[{ value: 'all', label: 'All students' }, { value: 'class', label: 'A class' }, { value: 'students', label: 'Chosen students' }]}
          value={to} onChange={(v) => setTo(v as any)} />
        {to === 'class' ? <Choices items={(d.classes || []).map((c: any) => ({ value: c.id, label: c.name }))} value={classId} onChange={setClassId} /> : null}
        {to === 'students' ? (
          <>
            <Field label="Find a student" icon="search" value={q} onChangeText={setQ} placeholder="Name or Student ID" />
            {found.filter((s) => !picked.some((p) => p.id === s.id)).slice(0, 6).map((s: any) => (
              <Row key={s.id} title={s.name} sub={s.sid} icon="add-circle" tint="indigo"
                onPress={() => { setPicked([...picked, s]); setQ(''); }} />
            ))}
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
              {picked.map((s) => <Text key={s.id} onPress={() => setPicked(picked.filter((p) => p.id !== s.id))}
                style={{ backgroundColor: C.soft, color: C.brand, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 5, fontSize: 13 }}>
                {s.name} ✕</Text>)}
            </View>
          </>
        ) : null}
        <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Send by</Text>
        <Choices items={(d.channels || ['SMS']).filter((c: string) => c !== 'In-app').map((c: string) => ({ value: c, label: c }))} value={channel} onChange={setChannel} />
        <Field label="Message" value={body} onChangeText={setBody} multiline placeholder="Dear {parent}, …"
          style={{ minHeight: 120, textAlignVertical: 'top', flex: 1, paddingVertical: 10, fontSize: 16, color: C.ink }} />
        <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 12 }}>
          You can use {['{parent}', '{student}', '{class}', '{balance}'].join(' ')} — each parent gets their own child’s details.
        </Text>
        {err ? <ErrorBox message={err} /> : null}
        <Button title="Create message" icon="send" busy={busy} disabled={!ready} onPress={send} />
        {!d.gateway_ready ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 10, textAlign: 'center' }}>
          No SMS service is set up, so you’ll send it from your phone (WhatsApp or SMS) on the next screen.</Text> : null}
      </Card>
    </Screen>
  );
}

export function MessageScreen({ route }: any) {
  const id = route.params.id;
  const m = useLoad(() => api.web(`messages/${id}`), [id]);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState(route.params.note || '');
  const [err, setErr] = useState('');
  if (m.loading && !m.data) return <Loading page />;
  if (m.error) return <Screen><ErrorBox message={m.error} onRetry={m.reload} /></Screen>;
  const d = m.data; const msg = d.msg;
  const sendAll = async () => {
    if (!(await confirm('Send now?', `Send to ${d.pending_count} recipient(s) through ${d.gateway_label}?`, 'Send'))) return;
    setBusy(true); setErr('');
    try { const r = await api.webPost(`messages/${id}/send`, new Form({})); setNote(r.message || 'Sent.'); m.reload(); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  const viaPhone = async (r: any) => {
    const text = encodeURIComponent(r.body || msg.body);
    const url = msg.channel === 'SMS' ? `sms:${r.phone}?body=${text}` : `https://wa.me/${(r.intl || '').replace('+', '')}?text=${text}`;
    await Linking.openURL(url);
    try { await api.webPost(`messages/${id}/recipient/${r.id}/sent`, new Form({})); m.reload(); } catch { /* ignore */ }
  };
  const ch = chOf(msg.channel);
  const done = msg.recipient_count && msg.sent_count >= msg.recipient_count;
  return (
    <Screen refreshing={m.loading} onRefresh={m.reload}>
      <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 14 }]}>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <View style={{ width: 42, height: 42, borderRadius: 14, backgroundColor: tbg(ch.bg), alignItems: 'center', justifyContent: 'center' }}>
            <Icon name={ch.icon} size={20} color={tfg(ch.fg)} />
          </View>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={{ fontFamily: F.headSemi, fontSize: 17, color: C.ink }}>{msg.title}</Text>
            <Text style={{ color: C.muted, fontSize: 13 }}>{[msg.channel, msg.audience_label, msg.created_at].filter(Boolean).join(' · ')}</Text>
          </View>
        </View>
        <View style={{ backgroundColor: C.bg, borderRadius: 16, borderTopLeftRadius: 4, padding: 12, marginTop: 14 }}>
          <Text style={{ color: C.ink, lineHeight: 21.5, fontSize: 14.5 }}>{msg.body}</Text>
        </View>
        <View style={{ flexDirection: 'row', alignItems: 'baseline', marginTop: 14 }}>
          <Text style={{ fontFamily: F.head, fontSize: 24, color: C.ink }}>{msg.sent_count}</Text>
          <Text style={{ color: C.muted, marginLeft: 5, flex: 1 }}>of {msg.recipient_count} sent</Text>
          <Pill text={done ? 'All sent' : msg.status} tint={done ? 'green' : 'slate'} />
        </View>
        <SentBar sent={msg.sent_count} total={msg.recipient_count} />
      </View>
      {note ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontFamily: F.semi }}>{note}</Text> : null}
      {err ? <ErrorBox message={err} /> : null}
      {d.gateway_ready && d.pending_count ? <Button title={`Send to ${d.pending_count} now`} icon="send" busy={busy} onPress={sendAll} style={{ marginBottom: 14 }} /> : null}
      {!d.gateway_ready && d.pending_count ? (
        <View style={{ flexDirection: 'row', backgroundColor: C.soft, borderRadius: 16, padding: 12, marginBottom: 14 }}>
          <Icon name="information-circle" size={18} color={C.brand} />
          <Text style={{ color: C.slate, fontSize: 13, marginLeft: 8, flex: 1, lineHeight: 19 }}>Tap a parent to open {msg.channel === 'SMS' ? 'SMS' : 'WhatsApp'} with the message ready. It’s marked sent when you come back.</Text>
        </View>
      ) : null}
      <Section title={`Recipients (${d.rows?.length || 0})`} />
      <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, overflow: 'hidden', marginBottom: 16 }]}>
        {(d.rows || []).map((r: any, i: number) => {
          const ok = r.status === 'Sent';
          const tap = !d.gateway_ready && !ok && r.phone ? () => viaPhone(r) : undefined;
          return (
            <Pressable key={r.id} onPress={tap} disabled={!tap} accessibilityRole={tap ? 'button' : undefined}
              style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { backgroundColor: C.soft }]}>
              <Avatar name={r.parent_name || r.student_name} size={38} />
              <View style={{ flex: 1, marginLeft: 12 }}>
                <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 14.5 }} numberOfLines={1}>{r.parent_name || 'Parent'}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{r.student_name} · {r.phone || 'no number'}</Text>
              </View>
              {ok ? <Icon name="checkmark-circle" size={22} color={tfg('#16a34a')} />
                : tap ? <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(ch.bg), borderRadius: 99, paddingHorizontal: 10, paddingVertical: 5 }}>
                    <Icon name={ch.icon} size={14} color={tfg(ch.fg)} /><Text style={{ color: tfg(ch.fg), fontFamily: F.bold, fontSize: 12, marginLeft: 4 }}>Send</Text></View>
                  : <Icon name="ellipse-outline" size={20} color={C.faint} />}
            </Pressable>
          );
        })}
      </View>
    </Screen>
  );
}
