import React, { useEffect, useState, useRef } from 'react';
import { Linking, View } from 'react-native';
import { afterTouch } from '../touch';
import { api, Form } from '../api';
import { useLoad } from '../useLoad';
import { confirm } from '../confirm';
import { Button, C, Card, Choices, Empty, ErrorBox, Field, Group, Loading, Pill, Row, Screen, Section, Text } from '../ui';
import { useLeaveGuard } from '../leaveGuard';

export default function MessagesScreen({ navigation }: any) {
  const list = useLoad(() => api.web('messages'));
  const items = (list.data?.items || []).filter((i: any) => i.kind === 'campaign');
  return (
    <Screen refreshing={list.loading && !!list.data} onRefresh={list.reload}>
      <Button title="New message to parents" icon="create-outline" style={{ marginBottom: 14 }}
        onPress={() => navigation.navigate('Compose', { onDone: list.reload })} />
      {list.error ? <ErrorBox message={list.error} onRetry={list.reload} /> : null}
      {list.loading && !list.data ? <Loading /> : null}
      <Section title="Recent messages" />
      <Group>
        {items.length ? items.map((m: any) => (
          <Row key={`${m.kind}-${m.id}`} title={m.title || m.subject || 'Message'}
            sub={[m.date, m.audience_label, m.type, `${m.sent_count}/${m.recipient_count} sent`].filter(Boolean).join(' · ')}
            icon="chatbubbles" tint="sky" right={m.status ? <Pill text={m.status} tint="slate" /> : undefined}
            onPress={() => navigation.navigate('Message', { id: m.id })} />
        )) : !list.loading ? <Empty icon="chatbubbles-outline" text="No messages sent yet." /> : null}
      </Group>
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
  return (
    <Screen refreshing={m.loading} onRefresh={m.reload}>
      <Card>
        <Text style={{ fontSize: 17, fontWeight: '700', color: C.ink }}>{msg.title}</Text>
        <Text style={{ color: C.muted, fontSize: 13, marginTop: 2 }}>{[msg.channel, msg.audience_label, msg.created_at].filter(Boolean).join(' · ')}</Text>
        <Text style={{ color: C.slate, marginTop: 10, lineHeight: 21 }}>{msg.body}</Text>
        <View style={{ flexDirection: 'row', marginTop: 12, gap: 6 }}>
          <Pill text={msg.status} tint="slate" />
          <Pill text={`${msg.sent_count}/${msg.recipient_count} sent`} tint={msg.sent_count >= msg.recipient_count ? 'green' : 'amber'} />
        </View>
      </Card>
      {note ? <Text style={{ color: C.good, textAlign: 'center', marginBottom: 10, fontWeight: '600' }}>{note}</Text> : null}
      {err ? <ErrorBox message={err} /> : null}
      {d.gateway_ready && d.pending_count ? <Button title={`Send to ${d.pending_count} now`} icon="send" busy={busy} onPress={sendAll} style={{ marginBottom: 14 }} /> : null}
      {!d.gateway_ready && d.pending_count ? (
        <Text style={{ color: C.muted, fontSize: 13, marginBottom: 10 }}>Tap a parent to open {msg.channel === 'SMS' ? 'SMS' : 'WhatsApp'} with the message ready. It’s marked sent when you come back.</Text>
      ) : null}
      <Section title={`Recipients (${d.rows?.length || 0})`} />
      <Group>
        {(d.rows || []).map((r: any) => (
          <Row key={r.id} title={r.parent_name || 'Parent'} sub={`${r.student_name} · ${r.phone || 'no number'}`}
            icon={r.status === 'Sent' ? 'checkmark-circle' : 'ellipse-outline'} tint={r.status === 'Sent' ? 'green' : 'slate'}
            onPress={!d.gateway_ready && r.status !== 'Sent' && r.phone ? () => viaPhone(r) : undefined} />
        ))}
      </Group>
    </Screen>
  );
}
