import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Select } from '../kit';
import { C, Card, Empty, ErrorBox, Icon, Loading, Screen, Text } from '../ui';
import { DayAgenda } from './admin/ClassTimetableScreens';
import { tbg, tfg, tbd } from '../theme';
import { kept } from '../offline/kept';

/** My timetable: what I teach now / next, lessons per day, and the week a day at a time. */
export default function TimetableScreen({ navigation }: any) {
  const [term, setTerm] = useState<any>('');
  const t = useLoad(() => kept('tt_mine' + (term ? '_' + term : ''), () => api.web('timetable/mine', term ? { term_id: term } : {})), [term]);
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
          <Card style={{ backgroundColor: tbg(hero.live ? '#ecfdf5' : '#eef2ff') }}>
            <Text style={{ color: tfg(hero.live ? '#047857' : C.brand), fontSize: 12.5, fontWeight: '800', textTransform: 'uppercase' }}>{hero.k}</Text>
            <Text style={{ color: C.ink, fontSize: 22, fontWeight: '800', marginTop: 4 }}>{hero.h}</Text>
            {hero.p ? <Text style={{ color: C.slate, marginTop: 2 }}>{hero.p}</Text> : null}
          </Card>
          <Card>
            <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', marginBottom: 8 }}>LESSONS PER DAY</Text>
            <View style={{ flexDirection: 'row', alignItems: 'flex-end', height: 86 }}>
              {(d.days || []).map(([n, name]: [number, string]) => {
                const c = d.by_day?.[n] || 0;
                return (
                  <View key={n} style={{ flex: 1, alignItems: 'center' }} accessibilityLabel={`${name}: ${c}`}>
                    <Text style={{ fontSize: 12, fontWeight: '700', color: C.ink }}>{c}</Text>
                    <View style={{ width: 22, height: Math.max(4, (c / maxD) * 52), borderRadius: 6, marginTop: 3, backgroundColor: tbg(n === today ? C.brand : '#c7d2fe') }} />
                    <Text style={{ fontSize: 12, color: tfg(n === today ? C.brand : C.muted), marginTop: 4, fontWeight: n === today ? '800' : '500' }}>{name.slice(0, 3)}</Text>
                  </View>
                );
              })}
            </View>
          </Card>
          <DayAgenda d={d} line={(e) => ({ title: e.name, sub: e.klass })} />
        </>
      )}
      {d.classes?.length ? <Text style={{ color: C.muted, fontSize: 13, textAlign: 'center', marginBottom: 10 }}>You teach {d.classes.join(', ')}</Text> : null}
      <Pressable onPress={() => navigation.navigate('TtClass')} accessibilityRole="button"
        style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'center', padding: 12 }}>
        <Icon name="grid-outline" size={16} color={C.brand} />
        <Text style={{ color: C.brand, fontWeight: '700', marginLeft: 6 }}>Class timetables</Text>
      </Pressable>
    </Screen>
  );
}
