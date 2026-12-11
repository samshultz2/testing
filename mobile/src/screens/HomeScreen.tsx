import React from 'react';
import { Image, Pressable, Text, View } from 'react-native';
import { api, getBaseUrl, getToken } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { C, Card, ErrorBox, H1, H2, Loading, P, Screen } from '../ui';

function Tile({ title, sub, onPress }: { title: string; sub: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => ({
      width: '48%', backgroundColor: pressed ? C.soft : '#fff', borderRadius: 14, padding: 14,
      borderWidth: 1, borderColor: C.line, marginBottom: 12,
    })}>
      <Text style={{ fontSize: 16, fontWeight: '700', color: C.brandDark }}>{title}</Text>
      <Text style={{ fontSize: 13, color: C.muted, marginTop: 3 }}>{sub}</Text>
    </Pressable>
  );
}

export default function HomeScreen({ navigation }: any) {
  const { student } = useAuth();
  const { data, error, loading, reload } = useLoad(() => api.get('/home'));
  const st = data?.student || student;
  return (
    <Screen refreshing={loading && !!data} onRefresh={reload}>
      <Card style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: C.brand, borderColor: C.brand }}>
        {st?.has_photo ? (
          <Image source={{ uri: getBaseUrl() + '/api/v1/me/photo', headers: { Authorization: 'Bearer ' + getToken() } }}
            style={{ width: 58, height: 58, borderRadius: 29, marginRight: 14, backgroundColor: '#fff' }} />
        ) : null}
        <View style={{ flex: 1 }}>
          <Text style={{ color: '#d8f3ea', fontSize: 13 }}>Welcome</Text>
          <Text style={{ color: '#fff', fontSize: 20, fontWeight: '700' }}>{st?.first_name} {st?.surname}</Text>
          <Text style={{ color: '#d8f3ea', fontSize: 13 }}>
            {[st?.class, st?.student_id].filter(Boolean).join(' · ')}
          </Text>
        </View>
      </Card>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }}>
        <Tile title="Results" sub="Report cards" onPress={() => navigation.navigate('Results')} />
        <Tile title="Tests" sub="Today's CBT & Mock JAMB" onPress={() => navigation.navigate('Exams')} />
        <Tile title="Study" sub="Past questions & daily mix" onPress={() => navigation.navigate('Study')} />
        <Tile title="Timetable" sub="Your class periods" onPress={() => navigation.navigate('Timetable')} />
      </View>
      {loading && !data ? <Loading /> : null}
      {data?.today ? (
        <Card>
          <H2>Today · {data.today.name}</H2>
          {data.today.periods.filter((p: any) => p.subject || p.is_break).map((p: any, i: number) => (
            <View key={i} style={{ flexDirection: 'row', paddingVertical: 6 }}>
              <Text style={{ width: 110, color: C.muted }}>{p.start}–{p.end}</Text>
              <Text style={{ flex: 1, fontWeight: p.is_break ? '400' : '600', color: p.is_break ? C.muted : C.ink }}>
                {p.is_break ? (p.slot || 'Break') : p.subject}
              </Text>
            </View>
          ))}
        </Card>
      ) : null}
      {data?.notices?.length ? (
        <Card>
          <H2>Notices</H2>
          {data.notices.map((n: any) => (
            <Pressable key={n.id} onPress={() => navigation.navigate('Notices')} style={{ paddingVertical: 8 }}>
              <Text style={{ fontWeight: '700', color: C.ink }}>{n.pinned ? '📌 ' : ''}{n.title}</Text>
              {n.body ? <P muted style={{ fontSize: 14 }}>{n.body.length > 140 ? n.body.slice(0, 140) + '…' : n.body}</P> : null}
            </Pressable>
          ))}
        </Card>
      ) : null}
      {data?.term ? <P muted style={{ textAlign: 'center', fontSize: 13 }}>{data.term.full_name}</P> : null}
    </Screen>
  );
}
