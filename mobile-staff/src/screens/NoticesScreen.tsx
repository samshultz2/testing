import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api, Form } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { Button, C, Card, Choices, Empty, ErrorBox, Field, Icon, Loading, Pill, Screen, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';
import { kept } from '../offline/kept';

const AUDIENCES = [
  { value: 'All', label: 'Everyone' }, { value: 'Staff', label: 'Staff' },
  { value: 'Students', label: 'Students' }, { value: 'Parents', label: 'Parents' },
];

export default function NoticesScreen({ navigation }: any) {
  const { features } = useAuth();
  const n = useLoad(() => kept('notices', () => api.web('notices')));
  const [open, setOpen] = useState<number | null>(null);
  if (n.loading && !n.data) return <Loading page />;
  const items = n.data?.items || [];
  return (
    <Screen refreshing={n.loading && !!n.data} onRefresh={n.reload}>
      {features.post_notice ? (
        <Button title="Post a notice" icon="add" onPress={() => navigation.navigate('NewNotice', { onDone: n.reload })} style={{ marginBottom: 14 }} />
      ) : null}
      {n.error ? <ErrorBox message={n.error} onRetry={n.reload} /> : null}
      {items.length ? items.map((a: any) => (
        <Pressable key={a.id} onPress={() => setOpen(open === a.id ? null : a.id)}>
          <Card>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6, gap: 6, flexWrap: 'wrap' }}>
              {a.is_pinned ? <Icon name="pin" size={15} color={C.brand} /> : null}
              <Pill text={AUDIENCES.find((x) => x.value === a.audience)?.label || a.audience} tint="slate" />
              {a.category && a.category !== 'Info' ? <Pill text={a.category} tint={a.category === 'Urgent' ? 'rose' : 'amber'} /> : null}
              {!a.is_active ? <Pill text="Not showing" tint="slate" /> : null}
            </View>
            <Text style={{ fontSize: 16.5, fontWeight: '700', color: C.ink }}>{a.title}</Text>
            {a.body ? <Text style={{ color: C.slate, marginTop: 6, lineHeight: 21 }} numberOfLines={open === a.id ? undefined : 3}>{a.body}</Text> : null}
            <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 8 }}>
              {[a.created_at, a.created_by].filter(Boolean).join(' · ')}{a.needs_ack ? ` · ${a.ack_count} read` : ''}
            </Text>
          </Card>
        </Pressable>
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
