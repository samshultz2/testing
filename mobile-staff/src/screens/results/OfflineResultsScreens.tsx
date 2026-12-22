// This term's results, read from the copy kept on the phone (works with no
// connection): the classes, a class's ranked list, and one student's report.
// Read-only; comments, printing and changes are on the online screens.
import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, View } from 'react-native';
import { Head } from '../../kit';
import { C, Card, Empty, F, Loading, Row, Screen, Stats, Text } from '../../ui';
import { ResClass, ResMeta, resultsClass, resultsMeta, syncResults } from '../../offline/results';
import { ago } from '../OfflineScreens';

const ord = (n: number) => n + (['th', 'st', 'nd', 'rd'][(n % 100 - 20) % 10] || ['th', 'st', 'nd', 'rd'][n % 100] || 'th');

export function ResOfflineScreen({ navigation }: any) {
  const [m, setM] = useState<ResMeta | null | undefined>(undefined);
  const load = () => resultsMeta().then(setM);
  useEffect(() => { load(); }, []);
  if (m === undefined) return <Loading page />;
  return (
    <Screen onRefresh={async () => { await syncResults(true); await load(); }}>
      <Head title="Results on this phone" sub={m?.term ? `${m.term.name} · saved ${ago(m.at)}` : 'Not downloaded yet'} />
      {!m?.classes.length ? <Empty icon="ribbon-outline" text="No results kept yet. Connect to the internet; your classes' results download on their own." /> : (
        <Card style={{ paddingVertical: 4 }}>
          {m.classes.map((c) => <Row key={c.id} icon="people-outline" title={c.name} onPress={() => navigation.navigate('ResOfflineClass', { id: c.id, name: c.name })} />)}
        </Card>
      )}
    </Screen>
  );
}

export function ResOfflineClassScreen({ navigation, route }: any) {
  const [d, setD] = useState<ResClass | null | undefined>(undefined);
  useEffect(() => { resultsClass(Number(route.params.id)).then(setD); }, [route.params.id]);
  if (d === undefined) return <Loading page />;
  if (!d) return <Screen><Empty icon="ribbon-outline" text="Not on this phone. Connect to the internet to download this class's results." /></Screen>;
  const avg = d.rows.length ? Math.round((d.rows.reduce((n, r) => n + r.average, 0) / d.rows.length) * 10) / 10 : 0;
  return (
    <Screen>
      <Head title={d.name} sub={`${d.term.name} · saved ${ago(d.kept_at || 0)}`} />
      <Card><Stats items={[[d.rows.length, 'Students'], [d.subjects.length, 'Subjects'], [avg, 'Class average']]} /></Card>
      <Card style={{ paddingVertical: 4 }}>
        {d.rows.map((r) => (
          <Pressable key={r.id} onPress={() => navigation.navigate('ResOfflineStudent', { cls: d.id, id: r.id, name: r.name })}
            style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: 1, borderTopColor: C.line }}>
            <Text style={{ width: 40, fontFamily: F.head, color: C.brand }}>{ord(r.position)}</Text>
            <View style={{ flex: 1 }}>
              <Text style={{ fontFamily: F.bold, color: C.ink }} numberOfLines={1}>{r.name}</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.passed} passed{r.failed ? ` · ${r.failed} below ${d.pass_mark}` : ''} · total {r.total}</Text>
            </View>
            <Text style={{ fontFamily: F.head, fontSize: 16, color: r.average >= d.pass_mark ? '#15803d' : '#b91c1c' }}>{r.average}</Text>
          </Pressable>
        ))}
      </Card>
    </Screen>
  );
}

export function ResOfflineStudentScreen({ route }: any) {
  const [d, setD] = useState<ResClass | null | undefined>(undefined);
  useEffect(() => { resultsClass(Number(route.params.cls)).then(setD); }, [route.params.cls]);
  const r = useMemo(() => d?.rows.find((x) => x.id === Number(route.params.id)), [d, route.params.id]);
  if (d === undefined) return <Loading page />;
  if (!d || !r) return <Screen><Empty icon="ribbon-outline" text="Not on this phone. Connect to the internet to see this report." /></Screen>;
  return (
    <Screen>
      <Head title={r.name} sub={`${d.name} · ${d.term.name}`} />
      <Card>
        <Stats items={[[ord(r.position), `of ${d.rows.length}`], [r.average, 'Average'], [r.total, 'Total']]} />
      </Card>
      <Card style={{ paddingVertical: 4 }}>
        {d.subjects.map((s) => {
          const [score, grade] = r.scores[String(s.id)] || [0, '-'];
          return (
            <View key={s.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: 1, borderTopColor: C.line }}>
              <Text style={{ flex: 1, color: C.ink }} numberOfLines={1}>{s.name}</Text>
              <Text style={{ width: 54, textAlign: 'right', fontFamily: F.bold, color: score >= d.pass_mark ? C.ink : '#b91c1c' }}>{score || '–'}</Text>
              <Text style={{ width: 44, textAlign: 'right', fontFamily: F.head, color: C.brand }}>{grade}</Text>
            </View>
          );
        })}
      </Card>
      <Text style={{ color: C.faint, fontSize: 12, textAlign: 'center' }}>Saved {ago(d.kept_at || 0)}. Comments and the printed report card need the internet.</Text>
    </Screen>
  );
}
