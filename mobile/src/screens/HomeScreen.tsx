import React from 'react';
import { Image, View } from 'react-native';
import { api, getBaseUrl, getToken } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import AppUpdateBar from '../components/AppUpdateBar';
import {
  Avatar, C, Card, Empty, ErrorBox, F, Grid, Group, Hero, HeroChips, HeroText, HeroTitle, Icon, IconBox, Loading,
  Row, Screen, Section, Text, Tile,
} from '../ui';

export default function HomeScreen({ navigation }: any) {
  const { student, school } = useAuth();
  const { data, error, loading, reload } = useLoad(() => api.get('/home'));
  const st = data?.student || student;
  const periods = (data?.today?.periods || []).filter((p: any) => p.subject || p.is_break);
  const lessons = periods.filter((p: any) => !p.is_break).length;
  const sch = data?.school || school;
  return (
    <Screen top refreshing={loading && !!data} onRefresh={reload}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 18 }}>
        {sch?.logo_url ? (
          <Image source={{ uri: sch.logo_url }} style={{ width: 42, height: 42, borderRadius: 12, backgroundColor: '#fff', marginRight: 10 }} resizeMode="contain" />
        ) : <View style={{ marginRight: 10 }}><IconBox name="school" tint="slate" size={42} /></View>}
        <Text style={{ flex: 1, fontFamily: F.head, fontSize: 17, color: C.ink }} numberOfLines={1}>{sch?.name || 'My school'}</Text>
        {st?.has_photo ? (
          <Image source={{ uri: getBaseUrl() + '/api/v1/me/photo', headers: { Authorization: 'Bearer ' + getToken() } }}
            style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: '#e2e8f0' }} />
        ) : <Avatar name={`${st?.first_name || ''} ${st?.surname || ''}`} />}
      </View>

      <Hero>
        <HeroTitle>Hi {st?.first_name || 'there'} 👋</HeroTitle>
        <HeroText>{[st?.class, st?.student_id].filter(Boolean).join(' · ') || 'Welcome back'}</HeroText>
        <HeroChips items={[
          [lessons, lessons === 1 ? 'lesson today' : 'lessons today'],
          [data?.notices?.length ?? 0, 'notices'],
          ...(data?.term ? [['', data.term.name] as [string, string]] : []),
        ]} />
      </Hero>

      <AppUpdateBar school={sch} />
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}

      <Grid>
        <Tile icon="create" tint="indigo" title="Tests" sub="Today's CBT & Mock JAMB" onPress={() => navigation.navigate('Exams')} />
        <Tile icon="book" tint="orange" title="Study" sub="Past questions & daily mix" onPress={() => navigation.navigate('Study')} />
        <Tile icon="ribbon" tint="violet" title="Results" sub="Your report cards" onPress={() => navigation.navigate('Results')} />
        <Tile icon="calendar" tint="cyan" title="Timetable" sub="Your class periods" onPress={() => navigation.navigate('Timetable')} />
      </Grid>

      {loading && !data ? <Loading /> : null}

      {data?.today ? (
        <>
          <Section title={`Today · ${data.today.name}`} action="Full week" onAction={() => navigation.navigate('Timetable')} />
          <Card style={{ paddingVertical: 8 }}>
            {periods.length ? periods.map((p: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9,
                borderBottomWidth: i < periods.length - 1 ? 1 : 0, borderBottomColor: '#f1f5f9' }}>
                <View style={{ width: 96 }}>
                  <Text style={{ color: C.muted, fontSize: 13, fontWeight: '600' }}>{p.start}–{p.end}</Text>
                </View>
                {p.is_break ? (
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Icon name="cafe-outline" size={16} color={C.faint} style={{ marginRight: 6 }} />
                    <Text style={{ color: C.muted }}>{p.slot || 'Break'}</Text>
                  </View>
                ) : (
                  <View style={{ flexDirection: 'row', alignItems: 'center', flex: 1 }}>
                    <View style={{ width: 4, height: 22, borderRadius: 2, backgroundColor: C.brand, marginRight: 10, opacity: 0.8 }} />
                    <Text style={{ fontWeight: '700', color: C.ink, flex: 1 }}>{p.subject}</Text>
                  </View>
                )}
              </View>
            )) : <Empty icon="sunny-outline" text="No lessons on the timetable today." />}
          </Card>
        </>
      ) : null}

      {data?.notices?.length ? (
        <>
          <Section title="Notices" action="See all" onAction={() => navigation.navigate('Notices')} />
          <Group>
            {data.notices.map((n: any) => (
              <Row key={n.id} icon={n.pinned ? 'pin' : 'megaphone'} tint={n.pinned ? 'rose' : 'amber'} title={n.title}
                sub={n.body ? (n.body.length > 110 ? n.body.slice(0, 110) + '…' : n.body) : undefined}
                onPress={() => navigation.navigate('Notices')} />
            ))}
          </Group>
        </>
      ) : null}
      {data?.term ? <Text style={{ color: C.faint, textAlign: 'center', fontSize: 12.5, marginTop: 6 }}>{data.term.full_name}</Text> : null}
    </Screen>
  );
}
