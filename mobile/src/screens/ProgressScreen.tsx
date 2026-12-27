import React from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { LinearGradient } from 'expo-linear-gradient';
import {
  Button, C, Card, ErrorBox, F, H2, Hero, HeroChips, HeroText, HeroTitle, IconBox, Loading, P, Screen, Section, Stats, Text,
} from '../ui';
import { tfg } from '../theme';

export default function ProgressScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/progress'));
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const p = data.projection || {};
  const ov = data.overview || {};
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Hero>
        <HeroText style={{ marginTop: 0 }}>Projected JAMB score</HeroText>
        {p.ready ? (
          <Text style={{ fontFamily: F.head, color: tfg('#fff'), fontSize: 44, lineHeight: 52 }}>{p.total}<Text style={{ fontFamily: F.head, fontSize: 20, color: tfg('#c7d2fe') }}> / {p.out_of}</Text></Text>
        ) : <HeroTitle>Answer {p.need ?? 'a few'} more questions to see it</HeroTitle>}
        {p.tip ? <HeroText>Biggest gain: {p.tip.topic} in {p.tip.subject} (+{p.tip.points})</HeroText> : null}
        <HeroChips items={[
          ...(data.target ? [[data.target.score, 'target'] as [number, string]] : []),
          ...(p.confidence ? [['', p.confidence + ' estimate'] as [string, string]] : []),
        ]} />
      </Hero>
      {data.week ? (
        <>
          <Section title="Your last 7 days" />
          <Card>
            <View style={{ flexDirection: 'row', marginBottom: 12 }}>
              {Array.from({ length: 7 }).map((_, i) => (
                <View key={i} style={{ flex: 1, height: 8, marginRight: i < 6 ? 4 : 0, borderRadius: 4,
                  backgroundColor: i < data.week.days ? C.brand : C.soft }} />
              ))}
            </View>
            <Stats items={[[data.week.days + '/7', 'days studied'], [data.week.answered, 'questions'],
              [data.week.accuracy != null ? data.week.accuracy + '%' : '—', 'correct']]} />
            <P muted style={{ marginTop: 12, marginBottom: 0 }}>{data.week.text}</P>
          </Card>
        </>
      ) : null}
      <Section title="By subject" />
      <Card>
        {(p.subjects || []).map((s: any) => (
          <View key={s.id} style={{ paddingVertical: 8 }}>
            <View style={{ flexDirection: 'row' }}>
              <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{s.name}</Text>
              <Text style={{ color: C.ink, fontWeight: '700' }}>{s.score ?? '—'}</Text>
            </View>
            <View style={{ height: 8, backgroundColor: C.soft, borderRadius: 4, marginTop: 8, overflow: 'hidden' }}>
              <LinearGradient colors={['#6366f1', '#7c3aed']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }}
                style={{ height: 8, width: `${Math.min(100, s.score || 0)}%`, borderRadius: 4 }} />
            </View>
            <Text style={{ color: C.muted, fontSize: 12, marginTop: 3 }}>{s.answered} answered</Text>
          </View>
        ))}
      </Card>
      <Section title="Your practice" />
      <Card>
        <Stats items={[[ov.answered ?? 0, 'answered'], [ov.accuracy != null ? ov.accuracy + '%' : '—', 'correct'], [ov.this_week ?? 0, 'this week'], [ov.streak ?? 0, 'day streak']]} />
        <View style={{ borderTopWidth: 1, borderTopColor: C.line, marginTop: 14, paddingTop: 14 }}>
          <Stats items={[[ov.due ?? 0, 'due for review'], [ov.mistakes ?? 0, 'mistakes to fix'], [ov.bookmarks ?? 0, 'bookmarked']]} />
        </View>
      </Card>
      {data.confidence?.misconception_ids?.length ? (
        <Card>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
            <IconBox name="alert-circle" tint="rose" size={40} />
            <H2 style={{ marginBottom: 0, marginLeft: 12 }}>Sure, but wrong</H2>
          </View>
          <P muted style={{ marginBottom: 10 }}>{data.confidence.misconception_ids.length} question(s) you were sure of but got wrong. Fix these first.</P>
          <Button title="Practise them" onPress={() => navigation.navigate('Practice', { source: '/study/surewrong', title: 'Sure, but wrong' })} />
        </Card>
      ) : null}
    </Screen>
  );
}
