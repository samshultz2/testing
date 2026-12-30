import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api, Form } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { Button, C, Card, Choices, Empty, ErrorBox, F, Field, Icon, Loading, Screen, Text } from '../ui';
import { AudienceChips, LIFT, NoticeCard } from './comms/NoticeCard';
import { tbg, tfg, tbd } from '../theme';
import { kept, useKeptLoad } from '../offline/kept';

const AUDIENCES = [
  { value: 'All', label: 'Everyone' }, { value: 'Staff', label: 'Staff' },
  { value: 'Students', label: 'Students' }, { value: 'Parents', label: 'Parents' },
];

export default function NoticesScreen({ navigation }: any) {
  const { features } = useAuth();
  const n = useKeptLoad<any>('notices', () => api.web('notices'), []);
  const [aud, setAud] = useState('');
  if (n.loading && !n.data) return <Loading page />;
  const all = n.data?.items || [];
  const items = all.filter((a: any) => !aud || a.audience === aud);
  return (
    <Screen refreshing={n.loading && !!n.data} onRefresh={n.reload}>
      {features.post_notice ? (
        <Pressable onPress={() => navigation.navigate('NewNotice', { onDone: n.reload })} accessibilityRole="button"
          style={({ pressed }) => [LIFT, { flexDirection: 'row', alignItems: 'center', backgroundColor: C.card, borderRadius: 22, padding: 14, marginBottom: 14 }, pressed && { opacity: 0.7 }]}>
          <View style={{ width: 42, height: 42, borderRadius: 14, backgroundColor: C.brand, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="megaphone" size={20} color="#fff" />
          </View>
          <View style={{ flex: 1, marginLeft: 12 }}>
            <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15.5 }}>Post a notice</Text>
            <Text style={{ color: C.muted, fontSize: 13 }}>To everyone, staff, students or parents</Text>
          </View>
          <Icon name="add-circle" size={24} color={C.brand} />
        </Pressable>
      ) : null}
      {n.error ? <ErrorBox message={n.error} onRetry={n.reload} /> : null}
      <AudienceChips items={all} value={aud} onChange={setAud} />
      {items.length ? items.map((a: any) => (
        <NoticeCard key={a.id} a={a}>
          {a.needs_ack ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 12, paddingTop: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
              <Icon name="checkmark-done" size={15} color={tfg('#15803d')} />
              <Text style={{ color: tfg('#15803d'), fontSize: 12.5, fontFamily: F.bold, marginLeft: 5 }}>{a.ack_count} read it</Text>
            </View>
          ) : null}
        </NoticeCard>
      )) : !n.error ? <Card><Empty icon="megaphone-outline" text="No notices yet." /></Card> : null}
    </Screen>
  );
}

export function NewNoticeScreen({ navigation, route }: any) {
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [audience, setAudience] = useState('All');
  const [pinned, setPinned] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const post = async () => {
    setBusy(true); setErr('');
    try {
      await api.webPost('notices/add', new Form({ title: title.trim(), body: body.trim(), audience, category: 'Info',
        is_pinned: pinned ? '1' : '' }));
      route.params?.onDone?.();
      navigation.goBack();
    } catch (e: any) { setErr(e.message); setBusy(false); }
  };
  return (
    <Screen>
      <Card>
        <Field label="Title" icon="text" value={title} onChangeText={setTitle} placeholder="e.g. PTA meeting on Friday" />
        <Field label="Message" value={body} onChangeText={setBody} multiline placeholder="Details…"
          style={{ minHeight: 110, textAlignVertical: 'top', flex: 1, paddingVertical: 10, fontSize: 16, color: C.ink }} />
        <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Who sees it</Text>
        <Choices items={AUDIENCES} value={audience} onChange={setAudience} />
        <Pressable onPress={() => setPinned(!pinned)} accessibilityRole="checkbox" accessibilityState={{ checked: pinned }}
          style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 14 }}>
          <Icon name={pinned ? 'checkbox' : 'square-outline'} size={22} color={tfg(pinned ? C.brand : C.faint)} />
          <Text style={{ marginLeft: 8, color: C.ink }}>Pin to the top</Text>
        </Pressable>
        {err ? <ErrorBox message={err} /> : null}
        <Button title="Post notice" icon="megaphone-outline" busy={busy} disabled={!title.trim()} onPress={post} />
      </Card>
    </Screen>
  );
}
