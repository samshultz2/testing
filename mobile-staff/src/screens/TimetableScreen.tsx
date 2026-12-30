import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Select } from '../kit';
import { LinearGradient } from 'expo-linear-gradient';
import { C, Card, Empty, ErrorBox, F, Hero, HeroChips, Icon, Loading, Screen, Section, Text } from '../ui';
import { LIFT } from './comms/NoticeCard';
import { DayAgenda } from './admin/ClassTimetableScreens';
import { tbg, tfg, tbd } from '../theme';
import { kept, useKeptLoad } from '../offline/kept';

/** My timetable: what I teach now / next, lessons per day, and the week a day at a time. */
export default function TimetableScreen({ navigation }: any) {
  const [term, setTerm] = useState<any>('');
  const t = useKeptLoad<any>('tt_mine' + (term ? '_' + term : ''), () => api.web('timetable/mine', term ? { term_id: term } : {}), [term]);
  if (t.loading && !t.data) return <Loading page />;
  if (t.error) return <Screen><ErrorBox message={t.error} onRetry={t.reload} /></Screen>;
  const d: any = t.data;
  const clock = d.clock || { weekday: 0, minutes: 0 };
  const today = clock.weekday <= 4 ? clock.weekday : -1;
  const slots: any[] = d.slots || [];
  const todays = today >= 0 ? slots.filter((x) => d.grid?.[`${today}_${x.id}`]) : [];
  const cur = today >= 0 ? slots.find((x) => x.m0 != null && clock.minutes >= x.m0 && clock.minutes < x.m1) : null;
  const curE = cur && d.grid?.[`${today}_${cur.id}`];
  const nxt = todays.find((x) => x.m0 > clock.minutes);
  const nxtE = nxt && d.grid?.[`${today}_${nxt.id}`];
  const mins = nxt ? nxt.m0 - clock.minutes : 0;
  const inT = mins >= 60 ? `${Math.floor(mins / 60)}h ${mins % 60}m` : `${mins} min`;
  const maxD = Math.max(1, ...Object.values(d.by_day || {}).map(Number));
  const week = Object.values(d.by_day || {}).reduce((a: number, x: any) => a + (Number(x) || 0), 0);
  const hero = curE ? { k: `Teaching now · until ${cur.end}`, h: curE.name, p: curE.klass, live: true }
    : nxtE ? { k: `Next · ${nxt.start}${mins > 0 ? ` (in ${inT})` : ''}`, h: nxtE.name, p: nxtE.klass }
      : { k: today >= 0 ? 'Today' : 'Weekend', h: today >= 0 ? (todays.length ? 'Done for today' : 'No lessons today') : 'Enjoy the weekend', p: today >= 0 ? `${todays.length} lesson${todays.length === 1 ? '' : 's'} today` : '' };
  return (
    <Screen refreshing={t.loading} onRefresh={t.reload}>
      {(d.terms || []).length > 1 ? (
        <Select label="Term" value={d.term_id ?? ''} options={d.terms.map((x: any) => ({ value: x.id, label: x.full_name }))} onChange={setTerm} />
      ) : null}
      {!d.period_count ? <Card><Empty icon="calendar-outline" text={d.empty_message || 'No periods yet.'} /></Card> : (
        <>
          <Hero compact>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              {hero.live ? <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: '#4ade80', marginRight: 7 }} /> : null}
              <Text style={{ color: hero.live ? '#86efac' : 'rgba(255,255,255,0.7)', fontFamily: F.semi, fontSize: 13 }}>{hero.k}</Text>
            </View>
            <Text style={{ fontFamily: F.head, color: '#fff', fontSize: 26, marginTop: 6 }} numberOfLines={2}>{hero.h}</Text>
            {hero.p ? <Text style={{ color: 'rgba(255,255,255,0.75)', fontSize: 14, marginTop: 2 }}>{hero.p}</Text> : null}
            <HeroChips items={[[week, week === 1 ? 'lesson this week' : 'lessons this week'],
              ...(d.classes?.length ? [[d.classes.length, d.classes.length === 1 ? 'class' : 'classes'] as [number, string]] : [])]} />
          </Hero>
          <Section title="Lessons per day" />
          <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 16 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 96 }}>
              {(d.days || []).map(([n, name]: [number, string]) => {
                const c = d.by_day?.[n] || 0;
                const on = n === today;
                return (
                  <View key={n} style={{ flex: 1, alignItems: 'center' }} accessibilityLabel={`${name}: ${c}`}>
                    <Text style={{ fontSize: 12.5, fontFamily: F.bold, color: on ? C.brand : C.ink }}>{c}</Text>
                    <View style={{ width: 26, height: Math.max(6, (c / maxD) * 56), borderRadius: 9, marginTop: 4, overflow: 'hidden', backgroundColor: tbg('#e0e7ff') }}>
                      {on ? <LinearGradient colors={['#8B7CFF', '#6366f1']} style={{ flex: 1 }} /> : null}
                    </View>
                    <Text style={{ fontSize: 12, color: tfg(on ? C.brand : C.muted), marginTop: 5, fontFamily: on ? F.bold : F.medium }}>{name.slice(0, 3)}</Text>
                  </View>
                );
              })}
            </View>
          </View>
          <Section title="Day by day" />
          <DayAgenda d={d} line={(e) => ({ title: e.name, sub: e.klass })} />
        </>
      )}
      {d.classes?.length ? <Text style={{ color: C.muted, fontSize: 13, textAlign: 'center', marginBottom: 10 }}>You teach {d.classes.join(', ')}</Text> : null}
      <Pressable onPress={() => navigation.navigate('TtClass')} accessibilityRole="button"
        style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'center', padding: 12 }}>
        <Icon name="grid-outline" size={16} color={C.brand} />
        <Text style={{ color: C.brand, fontFamily: F.bold, marginLeft: 6 }}>Class timetables</Text>
      </Pressable>
    </Screen>
  );
}
