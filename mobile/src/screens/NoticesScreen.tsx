import React from 'react';
import { Text } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { C, Card, ErrorBox, Loading, P, Pill, Screen } from '../ui';

export default function NoticesScreen() {
  const { data, error, loading, reload } = useLoad(() => api.get('/notices'));
  if (loading && !data) return <Loading />;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {data && !data.notices.length ? <Card><P muted>No notices right now.</P></Card> : null}
      {data?.notices.map((n: any) => (
        <Card key={n.id}>
          <Text style={{ fontSize: 16, fontWeight: '700', color: C.ink, marginBottom: 4 }}>{n.pinned ? '📌 ' : ''}{n.title}</Text>
          <Text style={{ color: C.muted, fontSize: 12, marginBottom: 6 }}>{n.date}  {n.category !== 'Info' ? <Pill text={n.category} color={n.category === 'Important' ? C.bad : C.brand} /> : null}</Text>
          {n.body ? <P>{n.body}</P> : null}
        </Card>
      ))}
    </Screen>
  );
}
