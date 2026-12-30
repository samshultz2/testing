import React, { useEffect, useRef, useState } from 'react';
import { Pressable, View } from 'react-native';
import { useSavedLoad, fetchAhead } from '../useSaved';
import { Button, C, Card, ErrorBox, H1, H2, Icon, Loading, P, Row, Screen, Text } from '../ui';
import { DARK, tfg } from '../theme';

const MODE_LABEL: Record<string, string> = { practice: 'Practice (see answers as you go)', quiz: 'Timed quiz (JAMB pace)', drill: 'Quick drill' };
const PICK_LABEL: Record<string, string> = { all: 'Any', new: 'New to me', due: 'Due for review', mistakes: 'My mistakes', bookmarks: 'Bookmarked', weak: 'Weak topics', repeats: 'Often repeated' };

function Chips({ items, value, onChange, label }: { items: [string, string][]; value: string; onChange: (v: string) => void; label?: (v: string) => string }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 6 }}>
      {items.map(([v, t]) => (
        <Pressable key={v} onPress={() => onChange(v)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: value === v ? C.brand : C.soft }}>
          <Text style={{ color: tfg(value === v ? '#fff' : C.brandDark), fontWeight: '600' }}>{label ? label(v) : t}</Text>
        </Pressable>
      ))}
    </View>
  );
}

const LETTERS = 'abcdefghijklmnopqrstuvwxyz';
const NOTE_SUB = 'Lesson notes and what JAMB asked';

function Num({ n }: { n: number | null }) {
  return (
    <View style={{ minWidth: 30, height: 30, borderRadius: 9, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ color: tfg(C.brandDark), fontWeight: '800', fontSize: 13 }}>{n == null ? '•' : n}</Text>
    </View>
  );
}

/** Topic notes grouped as the JAMB syllabus groups them: numbered headings that
 *  fold open, (a) (b) (c) subtopics under them; a heading with one subtopic is
 *  one row. "A–Z" gives the plain list back. */
export function GroupedTopics({ groups, flat, onOpen }: { groups: any[] | null; flat: string[]; onOpen: (t: string) => void }) {
  const [az, setAz] = useState(false);
  const [open, setOpen] = useState<Record<string, boolean>>({});
  const multi = (groups || []).filter((g) => g.topics.length > 1);
  const allOpen = multi.length > 0 && multi.every((g) => open[g.name]);
  const chip = (label: string, on: boolean, press: () => void) => (
    <Pressable key={label} onPress={press} accessibilityRole="button" accessibilityState={{ selected: on }}
      style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
      <Text style={{ color: tfg(on ? '#fff' : C.brandDark), fontWeight: '700', fontSize: 13 }}>{label}</Text>
    </Pressable>
  );
  if (!groups || !groups.length) {
    return (
      <Card style={{ paddingVertical: 4 }}>
        {flat.map((t) => <Row key={t} title={t} sub={NOTE_SUB} onPress={() => onOpen(t)} />)}
      </Card>
    );
  }
  return (
    <>
      <View style={{ flexDirection: 'row', gap: 8, marginBottom: 10, flexWrap: 'wrap' }}>
        {chip('Syllabus order', !az, () => setAz(false))}
        {chip('A–Z', az, () => setAz(true))}
        {!az && multi.length ? chip(allOpen ? 'Fold all' : 'Expand all', false, () => {
          const next: Record<string, boolean> = {};
          if (!allOpen) multi.forEach((g) => { next[g.name] = true; });
          setOpen(next);
        }) : null}
      </View>
      <Card style={{ paddingVertical: 4 }}>
        {az ? flat.map((t) => <Row key={t} title={t} sub={NOTE_SUB} onPress={() => onOpen(t)} />)
          : groups.map((g) => {
            if (g.topics.length === 1 && g.n != null) {
              const t = g.topics[0];
              return <Row key={g.name} lead={<Num n={g.n} />} title={t} sub={NOTE_SUB} onPress={() => onOpen(t)} />;
            }
            const isOpen = !!open[g.name];
            // An opened topic becomes one tinted panel; its subtopics sit indented on a
            // guide line running down from the topic's number, labelled 20a, 20b, …
            return (
              <View key={g.name} style={isOpen ? { backgroundColor: DARK ? '#1d1838' : '#f5f3ff', borderRadius: 14, borderWidth: 1,
                borderColor: DARK ? '#3b3170' : '#ddd6fe', marginVertical: 6, paddingHorizontal: 8, paddingBottom: 8 } : null}>
                <Pressable onPress={() => setOpen({ ...open, [g.name]: !isOpen })} accessibilityRole="button"
                  accessibilityState={{ expanded: isOpen }} accessibilityLabel={`${g.name}, ${g.topics.length} subtopics`}
                  style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 13, borderBottomWidth: isOpen ? 0 : 1, borderBottomColor: C.line }}>
                  <View style={{ marginRight: 14 }}><Num n={g.n} /></View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontSize: 16.5, fontWeight: '800', color: C.ink }}>{g.name}</Text>
                    <Text style={{ fontSize: 13, color: C.muted, marginTop: 2 }}>{g.topics.length} subtopics</Text>
                  </View>
                  <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={20} color={C.brandDark} />
                </Pressable>
                {isOpen ? (
                  <View accessibilityLabel={`Subtopics of ${g.name}`}>
                    <Text style={{ marginLeft: 44, marginBottom: 4, fontSize: 11, fontWeight: '800', letterSpacing: 0.6, color: tfg(C.violet) }}>
                      {`SUBTOPICS IN ${String(g.name).toUpperCase()}`}
                    </Text>
                    <View style={{ marginLeft: 14, paddingLeft: 14, borderLeftWidth: 2, borderLeftColor: DARK ? '#5b4bb0' : '#c4b5fd' }}>
                      {g.topics.map((t: string, i: number) => (
                        <View key={t} style={{ marginVertical: 3 }}>
                          <View style={{ position: 'absolute', left: -14, top: '50%', width: 11, borderTopWidth: 2, borderTopColor: DARK ? '#5b4bb0' : '#c4b5fd' }} />
                          <Pressable onPress={() => onOpen(t)} accessibilityRole="button"
                            accessibilityLabel={`${g.n == null ? '' : `${g.n}${LETTERS[i] || ''} `}${t}`}
                            style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', backgroundColor: pressed ? C.soft : C.card,
                              borderRadius: 10, paddingVertical: 10, paddingHorizontal: 10 })}>
                            <View style={{ minWidth: 38, height: 24, borderRadius: 999, backgroundColor: DARK ? '#2e2560' : '#ede9fe',
                              alignItems: 'center', justifyContent: 'center', marginRight: 10, paddingHorizontal: 6 }}>
                              <Text style={{ color: tfg(C.violet), fontWeight: '800', fontSize: 12 }}>{g.n == null ? '·' : `${g.n}${LETTERS[i] || ''}`}</Text>
                            </View>
                            <View style={{ flex: 1 }}>
                              <Text style={{ fontSize: 15, fontWeight: '700', color: C.ink }}>{t}</Text>
                              <Text style={{ fontSize: 12.5, color: C.muted, marginTop: 1 }}>{NOTE_SUB}</Text>
                            </View>
                            <Icon name="chevron-forward" size={16} color={C.faint} />
                          </Pressable>
                        </View>
                      ))}
                    </View>
                  </View>
                ) : null}
              </View>
            );
          })}
      </Card>
    </>
  );
}

export default function StudySubjectScreen({ route, navigation }: any) {
  const { subjectId, name } = route.params;
  const { data, error, loading, reload } = useSavedLoad(`/study/subjects/${subjectId}`);   // last copy at once, then fresh
  const [mode, setMode] = useState('practice');
  const [pick, setPick] = useState('all');
  const [n, setN] = useState(20);
  const [topic, setTopic] = useState('');
  const [allTopics, setAllTopics] = useState(false);
  // back from a set: load again so its score shows under "Your recent scores"
  const first = useRef(true);
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } reload(); }), [navigation, reload]);
  // the set for the options chosen is fetched while the student decides, so Start opens at once
  const query = `mode=${mode}&pick=${pick}&n=${n}${topic ? '&topic=' + encodeURIComponent(topic) : ''}`;
  useEffect(() => {
    if (!data) return;
    const t = setTimeout(() => fetchAhead(`/study/subjects/${subjectId}/questions?${query}`), 700);
    return () => clearTimeout(t);
  }, [data ? 1 : 0, subjectId, query]);  // eslint-disable-line react-hooks/exhaustive-deps
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  // every topic with questions to practise (not the "not coded yet" bucket), A–Z
  const topics: any[] = (data.topics || []).filter((t: any) => (t.topic || t.name) && !t.uncoded)
    .sort((a: any, b: any) => String(a.topic || a.name).localeCompare(String(b.topic || b.name)));
  const FEW = 12;
  const shown = allTopics || topics.length <= FEW + 2 ? topics
    : [...topics.slice(0, FEW), ...topics.slice(FEW).filter((t: any) => (t.topic || t.name) === topic)];
  const mem: any[] = topics.filter((t: any) => t.memorised);
  return (
    <Screen>
      <H1>{name}</H1>
      <P muted>{data.total} past questions · {data.due} due for review · {data.mistakes} to fix{data.bookmarks ? ` · ${data.bookmarks} saved` : ''}</P>
      <Card>
        <H2>How</H2>
        <Chips items={data.modes.map((m: string) => [m, MODE_LABEL[m] || m])} value={mode} onChange={setMode} />
        <H2>Which questions</H2>
        <Chips items={data.picks.map((p: string) => [p, PICK_LABEL[p] || p])} value={pick} onChange={setPick} />
        <H2>How many</H2>
        <Chips items={data.sizes.map((x: number) => [String(x), String(x)])} value={String(n)} onChange={(v) => setN(Number(v))} />
        {topics.length ? (
          <>
            <H2>Topic</H2>
            {topics.some((t: any) => t.revise === 'due') ? <P muted style={{ fontSize: 12.5, marginTop: -2, marginBottom: 6 }}>🔁 = due for revision</P> : null}
            <Chips items={[['', 'All topics'], ...shown.map((t: any) => [t.topic || t.name, `${t.revise === 'due' ? '🔁 ' : ''}${t.topic || t.name}${t.accuracy != null ? ` (${t.accuracy}%)` : ''}`] as [string, string]),
              ...(shown.length < topics.length ? [['__more', `Show all ${topics.length} topics`] as [string, string]] : [])]}
              value={topic} onChange={(v) => (v === '__more' ? setAllTopics(true) : setTopic(v))} />
          </>
        ) : null}
        <Button title="Start" style={{ marginTop: 10 }} onPress={() => navigation.navigate('Practice', {
          subjectId, title: name, mode, reasons: route.params.reasons, query,
        })} />
      </Card>
      {mem.length ? (
        <Card style={{ borderLeftWidth: 4, borderLeftColor: '#7c3aed' }}>
          <H2>Remembering answers, not the method?</H2>
          <P muted style={{ fontSize: 13 }}>You get questions you've seen before right much more often than new ones here. Practise with questions you haven't seen.</P>
          {mem.map((t: any) => (
            <Text key={t.topic} style={{ color: C.ink, marginTop: 8 }}
              onPress={() => navigation.navigate('Practice', { subjectId, title: name + ' · ' + t.topic, mode: 'practice',
                query: `mode=practice&pick=new&n=10&topic=${encodeURIComponent(t.topic)}` })}>
              <Text style={{ fontWeight: '800' }}>{t.topic}</Text> — {t.repeat}% seen before, {t.fresh}% new · <Text style={{ color: C.brand, fontWeight: '700' }}>10 new questions ›</Text>
            </Text>))}
        </Card>) : null}
      {(data.rounds || []).length ? (
        <>
          <H2>Your recent scores</H2>
          <Card style={{ paddingVertical: 4 }}>
            {data.rounds.map((r: any) => (
              <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
                <Text style={{ width: 58, fontWeight: '800', fontSize: 17, color: tfg(r.pct >= 70 ? C.good : r.pct >= 50 ? '#b45309' : C.bad) }}>{r.pct}%</Text>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontWeight: '700', color: C.ink }}>{r.correct} of {r.answered} right{r.answered < r.asked ? ` · ${r.asked - r.answered} skipped` : ''}</Text>
                  <Text style={{ color: C.slate, fontSize: 12.5 }}>{[r.label, r.topic, r.step].filter(Boolean).join(' · ')}</Text>
                  <Text style={{ color: C.slate, fontSize: 12, marginTop: 2 }}>{String(r.at || '').replace('T', ' ')}</Text>
                </View>
                <Pressable onPress={() => navigation.navigate('RoundReview', { id: r.id })} accessibilityRole="button"
                  accessibilityLabel={`Review this set: ${r.correct} of ${r.answered} right`} hitSlop={6}
                  style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: C.soft, marginLeft: 8 }}>
                  <Text style={{ color: tfg(C.brandDark), fontWeight: '700' }}>Review</Text>
                </Pressable>
              </View>
            ))}
          </Card>
        </>
      ) : null}
      {data.sheet ? (
        <Card style={{ paddingVertical: 4 }}>
          <Row title="Formula sheet" sub={`The formulas and facts ${name} questions keep using`}
            onPress={() => navigation.navigate('Sheet', { subjectId, name })} />
        </Card>
      ) : null}
      {data.repeats ? (
        <Card style={{ paddingVertical: 4 }}>
          <Row title="Often repeated questions" sub={`${data.repeats} questions JAMB asked more than once`}
            onPress={() => navigation.navigate('Repeats', { subjectId, name })} />
        </Card>
      ) : null}
      {(data.noted || []).length ? (
        <>
          <H2>Topic notes</H2>
          {data.reading ? (
            <Card style={{ paddingVertical: 4 }}>
              <Row title={`Continue reading: ${data.reading.topic}`}
                sub={`${data.reading.pct}% read${data.reading.label ? ` · stopped at ${data.reading.label}` : ''}`}
                onPress={() => navigation.navigate('TopicNotes', { subjectId, topic: data.reading.topic })} />
            </Card>
          ) : null}
          <GroupedTopics groups={data.noted_groups || null} flat={data.noted}
            onOpen={(t) => navigation.navigate('TopicNotes', { subjectId, topic: t })} />
        </>
      ) : null}
    </Screen>
  );
}
