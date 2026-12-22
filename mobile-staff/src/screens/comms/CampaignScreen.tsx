// A drafted or sent message campaign (e.g. "absent today" notices to parents):
// send it through the school's gateway, or reach each parent from the phone
// (SMS, WhatsApp, call) and tick them off.
import React, { useState } from 'react';
import { Alert, Linking, Platform, Pressable, View } from 'react-native';
import { act, download, useSite } from '../../site';
import { ActionMenu, Banner, Head, PageView, Search, Seg, Tiles } from '../../kit';
import { Button, C, Icon, Pill, s, Text } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

const statusTint = (st: string) => (st === 'Sent' ? 'green' : st === 'Failed' ? 'rose' : 'amber') as any;

export default function CampaignScreen({ route, navigation }: any) {
  const p = useSite<any>(route.params?.url);
  const [busy, setBusy] = useState('');
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const [show, setShow] = useState('all');
  const [q, setQ] = useState('');

  const run = async (key: string, url: string, after?: () => void, done = '') => {
    setBusy(key); setMsg(null);
    const r = await act(url);
    setBusy('');
    if (!r.ok) { setMsg({ tone: 'error', text: r.error }); return; }
    setMsg({ tone: 'success', text: r.message || done || 'Done.' });
    if (after) after(); else p.refresh();
  };
  const sms = (phone: string, body: string) => Linking.openURL(`sms:${phone}${Platform.OS === 'ios' ? '&' : '?'}body=${encodeURIComponent(body)}`);

  return (
    <PageView p={p}>{() => {
      const d = p.data;
      const m = d.msg;
      const email = String(m.channel || '').toLowerCase() === 'email';
      const ql = q.trim().toLowerCase();
      const rows = (d.rows || []).filter((r: any) => (show === 'all' || (show === 'sent' ? r.status === 'Sent' : r.status !== 'Sent'))
        && (!ql || `${r.parent_name} ${r.student_name} ${r.phone}`.toLowerCase().includes(ql)));
      return (
        <>
          <Head title={m.title} sub={`${m.channel} · ${m.audience_label || ''}`}
            right={<ActionMenu title="Campaign" items={[
              { icon: 'download-outline', label: 'Download recipients (CSV)', onPress: () => download(d.urls.export, 'Recipients') },
              m.status === 'Scheduled' ? { icon: 'time-outline', label: 'Cancel the schedule', onPress: () => run('cancel', d.urls.cancel_schedule) } : null,
              { icon: 'trash-outline', label: 'Delete campaign', danger: true, onPress: () => Alert.alert('Delete this campaign?', 'Its recipients list goes too.', [
                { text: 'Cancel', style: 'cancel' }, { text: 'Delete', style: 'destructive', onPress: () => run('delete', d.urls.delete, () => navigation.goBack()) }]) },
            ]} />} />
          {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
          <Tiles hero items={[
            { label: 'Recipients', value: m.recipient_count, sub: m.created_at ? `Created ${m.created_at}` : undefined },
            { label: 'Sent', value: m.sent_count, unit: `/${m.recipient_count}`, tone: d.pending_count ? 'mid' : 'good', sub: `${d.pending_count} pending` },
            d.failed_count ? { label: 'Failed', value: d.failed_count, tone: 'bad' } : null,
            { label: 'Status', value: m.status, sub: m.scheduled_at ? `Scheduled ${m.scheduled_at}` : m.created_by ? `By ${m.created_by}` : undefined },
          ]} />
          <View style={s.card}>
            <Text style={[s.section, { marginBottom: 6 }]}>MESSAGE</Text>
            <Text style={{ color: C.ink, lineHeight: 21 }}>{m.body}</Text>
            {!email && d.segments ? <Text style={{ fontSize: 12, color: C.muted, marginTop: 6 }}>{typeof d.segments === 'object' ? `${d.segments.chars} characters · ${d.segments.segments} SMS` : `${d.segments} SMS per parent`}</Text> : null}
          </View>
          {d.pending_count ? (
            <View style={[s.card, { gap: 10 }]}>
              <Text style={{ fontWeight: '800', color: C.ink }}>Send it</Text>
              <Text style={{ color: C.muted, lineHeight: 19 }}>{d.gateway_ready
                ? `Send all ${d.pending_count} pending through ${d.gateway_label}, or message parents one by one below.`
                : `${email ? 'Email' : 'An SMS gateway'} isn't set up for the school yet, so message each parent below from your phone, then tick them sent.`}</Text>
              {d.gateway_ready ? <Button title={`Send ${d.pending_count} via ${d.gateway_label}`} icon="send" busy={busy === 'send'} onPress={() => Alert.alert('Send now?', `This sends ${d.pending_count} message(s) through ${d.gateway_label}.`, [
                { text: 'Cancel', style: 'cancel' }, { text: 'Send', onPress: () => run('send', d.urls.send_gateway) }])} /> : null}
              <Button title="Mark all as sent" kind="ghost" icon="checkmark-done" busy={busy === 'all'} onPress={() => run('all', d.urls.mark_all_sent)} />
            </View>
          ) : null}
          <Seg value={show} onChange={setShow} options={[{ value: 'all', label: 'All', count: d.rows.length },
            { value: 'pending', label: 'Pending', count: d.pending_count }, { value: 'sent', label: 'Sent', count: d.rows.length - d.pending_count }]} />
          {d.rows.length > 8 ? <Search value={q} onChange={setQ} placeholder="Find a parent or student…" /> : null}
          <View style={[s.card, { paddingVertical: 4 }]}>
            {!rows.length ? <Text style={{ color: C.muted, paddingVertical: 14 }}>Nobody here.</Text> : rows.map((r: any) => (
              <View key={r.id} style={{ paddingVertical: 11, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontWeight: '700', color: C.ink }}>{r.parent_name || 'Parent'}</Text>
                    <Text style={{ fontSize: 12.5, color: C.muted }}>{r.student_name} · {r.phone || 'no contact'}</Text>
                    {r.error ? <Text style={{ fontSize: 12, color: tfg('#b91c1c') }}>{r.error}</Text> : null}
                  </View>
                  <Pill text={r.status} tint={statusTint(r.status)} />
                </View>
                {r.status !== 'Sent' && r.phone ? (
                  <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                    {email ? (
                      <Act icon="mail-outline" label="Email" onPress={() => Linking.openURL(`mailto:${r.email}?subject=${encodeURIComponent(m.title)}&body=${encodeURIComponent(r.body)}`)} />
                    ) : (
                      <>
                        <Act icon="chatbubble-outline" label="SMS" onPress={() => sms(r.phone, r.body)} />
                        {r.intl ? <Act icon="logo-whatsapp" label="WhatsApp" onPress={() => Linking.openURL(`https://wa.me/${r.intl}?text=${encodeURIComponent(r.body)}`)} /> : null}
                        <Act icon="call-outline" label="Call" onPress={() => Linking.openURL('tel:' + r.phone)} />
                      </>
                    )}
                    <Act icon="checkmark" label="Sent" tone onPress={() => run('r' + r.id, r.sent_url, undefined, `Marked ${r.parent_name || 'parent'} as sent.`)} />
                  </View>
                ) : null}
              </View>
            ))}
          </View>
        </>
      );
    }}</PageView>
  );
}

function Act({ icon, label, onPress, tone }: { icon: any; label: string; onPress: () => void; tone?: boolean }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', height: 34, paddingHorizontal: 11, borderRadius: 10,
      backgroundColor: tbg(tone ? '#dcfce7' : '#eef2ff') }, pressed && { opacity: 0.6 }]}>
      <Icon name={icon} size={15} color={tfg(tone ? '#15803d' : C.brand)} style={{ marginRight: 5 }} />
      <Text style={{ fontWeight: '700', fontSize: 13, color: tfg(tone ? '#15803d' : C.brand) }}>{label}</Text>
    </Pressable>
  );
}
