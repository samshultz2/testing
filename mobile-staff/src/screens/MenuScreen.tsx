// "All features": every area of the website this person may use in the app,
// grouped as on the website. The server decides what to list from the
// person's website permissions, so nobody sees an area they can't open.
import React, { useState } from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { openUrl } from '../site';
import { Search } from '../kit';
import { C, Card, Empty, ErrorBox, F, Loading, Row, Screen, Text, Tint } from '../ui';

type Item = { key: string; title: string; sub: string; icon: any; url: string };
const TINTS: Tint[] = ['indigo', 'violet', 'sky', 'green', 'amber', 'orange', 'cyan', 'rose'];

export default function MenuScreen({ navigation }: any) {
  const menu = useLoad(() => api.get<{ sections: { title: string; items: Item[] }[] }>('/staff/menu'));
  const [q, setQ] = useState('');
  if (menu.loading && !menu.data) return <Loading />;
  if (menu.error && !menu.data) return <Screen top><ErrorBox message={menu.error} onRetry={menu.reload} /></Screen>;
  const t = q.trim().toLowerCase();
  const sections = (menu.data?.sections || []).map((s) => ({
    ...s, items: s.items.filter((i) => !t || (i.title + ' ' + i.sub + ' ' + s.title).toLowerCase().includes(t)),
  })).filter((s) => s.items.length);
  return (
    <Screen top refreshing={menu.loading} onRefresh={menu.reload}>
      <Text style={{ fontFamily: F.head, fontSize: 26, color: C.ink, marginBottom: 4 }}>All features</Text>
      <Text style={{ color: C.muted, marginBottom: 14 }}>Everything your account can use, as on the website.</Text>
      <Search value={q} onChange={setQ} placeholder="Find a feature" />
      {sections.map((s, si) => (
        <View key={s.title} style={{ marginBottom: 6 }}>
          <Text style={{ fontWeight: '800', color: C.muted, fontSize: 12.5, letterSpacing: 0.6, marginBottom: 6, marginLeft: 4 }}>{s.title.toUpperCase()}</Text>
          <Card style={{ paddingVertical: 2 }}>
            {s.items.map((i) => (
              <Row key={i.key} title={i.title} sub={i.sub} icon={i.icon} tint={TINTS[si % TINTS.length]} onPress={() => openUrl(navigation, i.url, i.title)} />
            ))}
          </Card>
        </View>
      ))}
      {!sections.length ? <Empty icon="search" text={t ? 'Nothing matches.' : 'Your account has no extra areas turned on. Ask your administrator for access.'} /> : null}
    </Screen>
  );
}
