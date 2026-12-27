import React from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { C, Card, Empty, ErrorBox, IconBox, Loading, P, Pill, Screen, Text } from '../ui';
import { tfg } from '../theme';

export default function NoticesScreen() {
  const { data, error, loading, reload } = useLoad(() => api.get('/notices'));
  if (loading && !data) return <Loading page />;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {data && !data.notices.length ? <Card><Empty icon="megaphone-outline" text="No notices right now." /></Card> : null}
      {data?.notices.map((n: any) => (
        <Card key={n.id}>
          <View style={{ flexDirection: 'row', alignItems: 'flex-start', marginBottom: n.body ? 10 : 0 }}>
            <IconBox name={n.pinned ? 'pin' : 'megaphone'} tint={n.pinned ? 'rose' : n.category === 'Important' ? 'rose' : 'amber'} size={42} />
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={{ fontSize: 16.5, fontWeight: '700', color: C.ink }}>{n.title}</Text>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4, gap: 8 }}>
                <Text style={{ color: C.muted, fontSize: 13 }}>{n.date}</Text>
                {n.category && n.category !== 'Info' ? <Pill text={n.category} tint={n.category === 'Important' ? 'rose' : 'indigo'} /> : null}
              </View>
            </View>
          </View>
          {n.body ? <P style={{ color: tfg('#334155') }}>{n.body}</P> : null}
        </Card>
      ))}
    </Screen>
  );
}
