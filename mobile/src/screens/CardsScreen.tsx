import React, { useEffect, useRef, useState } from 'react';
import { formatSteps } from '../components/steps';
import { View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import QuestionView from '../components/QuestionView';
import { useLoad } from '../useLoad';
import { cardSet } from '../offline/study';
import { Button, C, CalcButton, Card, ErrorBox, H2, Loading, P, Screen, Text } from '../ui';
import { tbg } from '../theme';
import { WithAwake } from '../awake';
import CalcFloat from '../components/CalcFloat';

/** Flash cards from the school (spaced out by box) or, with route.params.local
 *  (a subject id), from a subject kept on the phone: missed ones first. */
export default function CardsScreen({ navigation, route }: any) {
  const { baseUrl } = useAuth();
  const local: number | undefined = route?.params?.local;
  const { data, error, loading, reload } = useLoad(async () => {
    if (!local) return api.get('/study/cards');
    const list = await cardSet(local, 20);
    return { local: true, cards: list.map((x) => ({ id: x.id, front: x.html, options: x.options, correct: x.correct,
      why: x.explain, why_ai: !!(x as any).explain_ai, topic: x.topic, image: x.image, box: 0 })) };
  });
  const [i, setI] = useState(0);
  const [calc, setCalc] = useState(false);   // the floating calculator
  // each card's options in a random order (kept while it's on screen), labelled A, B, C… by position
  const orders = useRef<Record<string, [string, string][]>>({});
  useEffect(() => {
    navigation.setOptions({ headerRight: () => <WithAwake>{data?.calculator ? <CalcButton onPress={() => setCalc((v) => !v)} /> : null}</WithAwake> });
  }, [data, navigation]);
  const [flipped, setFlipped] = useState(false);
  const [picked, setPicked] = useState<string | null>(null);
  const [tally, setTally] = useState({ knew: 0, again: 0 });
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const cards = data.cards || [];
  if (!cards.length || i >= cards.length) {
    return (
      <Screen>
        <Card>
          <H2>{cards.length ? 'All done for today' : 'No flashcards yet'}</H2>
          <P muted>{cards.length ? `You knew ${tally.knew}, and ${tally.again} will come back sooner.` :
            'Cards are made from questions you miss and key facts. Practise a little and come back.'}</P>
        </Card>
      </Screen>
    );
  }
  const c = cards[i];
  const opts: [string, string][] = c.options && c.options.length
    ? (orders.current[c.id] = orders.current[c.id] || mix([...c.options])) : [];
  const pos = (L: string | null) => { const n = opts.findIndex(([k]) => k === L); return n < 0 ? (L || '') : 'ABCDEFGH'.charAt(n); };
  // After answering: the explanation, or the right answer when there is none yet.
  const whyHtml = (x: any, pick: string | null) => {
    const right = x.correct ? `<b>Answer: ${pos(x.correct)}</b>${pick && pick !== x.correct ? ` (you picked ${pos(pick)})` : pick ? ' ✓' : ''}` : '';
    if (x.why) return `${right}<br><br><b>Why:</b> ${formatSteps(x.why)}`;
    return `${right}<br><br><span style="color:#64748b">No explanation has been added for this question yet.</span>`;
  };
  const grade = async (knew: boolean) => {
    setTally((t) => ({ knew: t.knew + (knew ? 1 : 0), again: t.again + (knew ? 0 : 1) }));
    if (!data.local) { try { await api.post(`/study/cards/${c.id}`, { knew }); } catch { /* try again next time */ } }
    setI(i + 1); setFlipped(false); setPicked(null);
  };
  const hasOptions = c.options && c.options.length;
  const front = { num: `${i + 1} of ${cards.length}${c.topic ? ' · ' + c.topic : ''}`, html: c.front, image: c.image || null,
    selected: picked, locked: flipped,
    options: hasOptions ? opts.map(([L, h], n) => ({ key: L, label: 'ABCDEFGH'.charAt(n), html: h,
      state: flipped ? (L === c.correct ? 'right' : L === picked ? 'wrong' : null) : null })) : [],
    extra: flipped ? (hasOptions ? whyHtml(c, picked) : c.back) : '' };
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <QuestionView base={baseUrl} local={!!data.local} q={front as any} onPick={(k) => { setPicked(k); setFlipped(true); }} />
      <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
        {!flipped ? <Button title={hasOptions ? 'Show answer' : 'Flip card'} onPress={() => setFlipped(true)} /> : (
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button title="Didn’t know" kind="ghost" style={{ flex: 1 }} onPress={() => grade(false)} />
            <Button title="Knew it" style={{ flex: 1 }} onPress={() => grade(true)} />
          </View>
        )}
        <Text style={{ textAlign: 'center', color: C.muted, marginTop: 6, fontSize: 12 }}>{data.local ? 'From this phone · works with no data' : `${c.box ? `Box ${c.box}` : 'New card'} · cards you know come back less often`}</Text>
      </View>
      <CalcFloat open={calc} onClose={() => setCalc(false)} />
    </View>
  );
}

function mix<T>(a: T[]) {
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}
