// Updates: everything the school has told this student lately, in one list
// (results, new tests, study work, challenges, the weekly report, notices and
// study nudges). The same items arrive as notifications; this list keeps them
// after a notification is swiped away. New ones are marked until opened here.
import React, { useCallback, useEffect, useState } from 'react';
import { Pressable, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { vault } from '../offline/vault';
import { useSavedFn } from '../useSaved';
import { C, Card, Empty, ErrorBox, IconBox, Loading, Screen, Text } from '../ui';
import type { IconName, Tint } from '../ui';

const READ = 'upd_inbox_read';
const LOOK: Record<string, [IconName, Tint]> = {
  result: ['ribbon', 'green'], test: ['create', 'rose'], work: ['book', 'indigo'], challenge: ['flash', 'orange'],
  week: ['stats-chart', 'cyan'], plan: ['map', 'violet'], notice: ['megaphone', 'amber'], nudge: ['alarm', 'indigo'], fixed: ['checkmark-circle', 'green'],
};

async function readKeys(): Promise<string[]> { return (await vault.get<string[]>(READ).catch(() => null)) || []; }

/** How many updates this student hasn't looked at yet (for the bell on Home). */
export async function unreadUpdates(): Promise<number> {
  try {
    const r: any = await api.get('/updates');
    const read = new Set(await readKeys());
    return (r?.items || []).filter((x: any) => !read.has(x.key)).length;
  } catch { return 0; }
}

export default function UpdatesScreen({ navigation }: any) {
  const { data, error, loading, reload } = useSavedFn<any>('/updates', () => api.get('/updates'));
  const [read, setRead] = useState<Set<string> | null>(null);
  useEffect(() => { readKeys().then((k) => setRead(new Set(k))); }, []);
  // Opening the list counts as seeing them; the marks stay until the next visit.
  useEffect(() => {
    const items: any[] = data?.items || [];
    if (!items.length || read === null) return;
    vault.set(READ, Array.from(new Set([...read, ...items.map((x) => x.key)])).slice(-500)).catch(() => {});
  }, [data, read]);
  useFocusEffect(useCallback(() => { reload(); }, []));
  if (loading && !data) return <Loading page />;
  const items: any[] = data?.items || [];
  const fresh = items.filter((x) => read && !read.has(x.key));
  const old = items.filter((x) => !read || read.has(x.key));
  const open = (x: any) => {
    const s = String(x.screen || '');
    if (['Home', 'Exams', 'Study', 'Results', 'Me'].includes(s)) navigation.navigate('Main', { screen: s });
    else if (s) navigation.navigate(s, x.params || {});
  };
  const row = (x: any, isNew: boolean) => {
    const [icon, tint] = LOOK[x.kind] || ['notifications', 'slate'];
    return (
      <Pressable key={x.key} onPress={() => open(x)} accessibilityRole="button" accessibilityLabel={x.title}
        style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'flex-start', paddingVertical: 12, borderTopWidth: 1, borderTopColor: C.line }, pressed && { opacity: 0.6 }]}>
        <IconBox name={icon} tint={tint} size={40} />
        <View style={{ flex: 1, marginLeft: 12 }}>
          <Text style={{ fontSize: 15.5, fontWeight: isNew ? '800' : '600', color: C.ink }}>{x.title}</Text>
          {x.body ? <Text style={{ color: C.muted, fontSize: 13.5, marginTop: 2 }}>{x.body}</Text> : null}
        </View>
        {isNew ? <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: C.brand, marginTop: 6, marginLeft: 8 }} /> : null}
      </Pressable>
    );
  };
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {data && !items.length ? <Card><Empty icon="notifications-outline" text="Nothing new from school right now." /></Card> : null}
      {fresh.length ? (
        <Card>
          <Text style={{ fontWeight: '800', color: C.brand, fontSize: 12.5, letterSpacing: 0.8, marginBottom: 2 }}>NEW</Text>
          {fresh.map((x) => row(x, true))}
        </Card>
      ) : null}
      {old.length ? (
        <Card>
          <Text style={{ fontWeight: '800', color: C.muted, fontSize: 12.5, letterSpacing: 0.8, marginBottom: 2 }}>EARLIER</Text>
          {old.map((x) => row(x, false))}
        </Card>
      ) : null}
    </Screen>
  );
}
