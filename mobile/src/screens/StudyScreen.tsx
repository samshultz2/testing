import React, { useEffect } from 'react';
import { View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { useSavedLoad, warm } from '../useSaved';
import { FinalMonthCard, WeakSoundRow, openPlanBlock } from './StudyMoreScreens';
import {
  Button, C, Card, Empty, ErrorBox, F, Grid, Group, Hero, HeroChips, HeroText, HeroTitle, IconButton, Loading, P, PageHead,
  Pill, Row, Screen, Section, Stats, Text, Tile, TINT, Tint,
} from '../ui';
import { tfg } from '../theme';

const abbr = (n: string) => n.replace(/[^A-Za-z ]/g, '').split(' ').filter(Boolean)[0]?.slice(0, 2) || '?';
const TINTS: Tint[] = ['indigo', 'orange', 'cyan', 'violet', 'green', 'rose', 'amber', 'sky'];
function Abbr({ name, i }: { name: string; i: number }) {
  const [bg, fg] = TINT[TINTS[i % TINTS.length]];
  return (
    <View style={{ width: 42, height: 42, borderRadius: 13, backgroundColor: bg, alignItems: 'center', justifyContent: 'center' }}>
      <Text style={{ fontWeight: '700', color: fg, fontSize: 15 }}>{abbr(name)}</Text>
    </View>
  );
}

/** A ring of small segments filling with progress (plain views, so it works on old phones too). */
function Ring({ pct, size = 64, color }: { pct: number; size?: number; color: string }) {
  const N = 24, r = size / 2 - 5, on = Math.round((Math.max(0, Math.min(100, pct)) / 100) * N);
  return (
    <View style={{ width: size, height: size }} accessibilityRole="progressbar" accessibilityValue={{ min: 0, max: 100, now: pct }}>
      {Array.from({ length: N }).map((_, i) => {
        const a = (i / N) * 2 * Math.PI - Math.PI / 2;
        return <View key={i} style={{ position: 'absolute', width: 4, height: 10, borderRadius: 2,
          left: size / 2 + r * Math.cos(a) - 2, top: size / 2 + r * Math.sin(a) - 5,
          backgroundColor: i < on ? color : C.line, transform: [{ rotate: `${(i / N) * 360}deg` }] }} />;
      })}
      <View style={{ position: 'absolute', left: 0, right: 0, top: 0, bottom: 0, alignItems: 'center', justifyContent: 'center' }}>
        <Text style={{ fontFamily: F.bold, fontSize: 14, color: C.ink }}>{pct}%</Text>
      </View>
    </View>
  );
}

function GoalCard({ g, onPress }: { g: any; onPress: () => void }) {
  const col = g.met ? tfg('#16a34a') : C.brand;
  return (
    <Card style={{ marginBottom: 12 }}>
      <Row lead={<Ring pct={g.pct} color={col} />} onPress={onPress}
        title={g.met ? `Goal met · ${g.subject} 🎉` : `This week: ${g.target} ${g.subject} questions`}
        sub={`${g.done} of ${g.target} done · ${g.line}`} />
    </Card>
  );
}

/** Word of the day: the word and its sentence first; the meaning after a tap. */
function WordCard({ w, onTry }: { w: any; onTry: () => void }) {
  const [open, setOpen] = React.useState(false);
  return (
    <Card style={{ marginBottom: 12 }}>
      <Text style={{ fontSize: 11, fontWeight: '800', letterSpacing: 0.8, color: tfg('#7c3aed') }}>
        WORD OF THE DAY · {w.kind === 'antonym' ? 'OPPOSITE' : 'SAME MEANING'}</Text>
      <Text style={{ fontSize: 26, fontWeight: '800', color: C.ink, marginTop: 2 }}>{w.word}</Text>
      {w.sentence ? <Text style={{ color: C.slate, fontStyle: 'italic', marginTop: 4 }}>“{w.sentence}”</Text> : null}
      {open ? (
        <View style={{ marginTop: 8 }}>
          <Text style={{ fontSize: 16, color: C.ink }}><Text style={{ fontWeight: '800' }}>{w.word}</Text> {w.link} <Text style={{ fontWeight: '800' }}>{w.answer}</Text>.</Text>
          {w.explanation ? <Text style={{ color: C.slate, marginTop: 4 }}>{w.explanation}</Text> : null}
        </View>
      ) : (
        <Button title={w.kind === 'antonym' ? 'Think of its opposite, then check' : 'Think of a word like it, then check'}
          kind="ghost" style={{ marginTop: 10 }} onPress={() => setOpen(true)} />
      )}
      <Button title="Answer the real JAMB question" icon="play" style={{ marginTop: 8 }} onPress={onTry} />
    </Card>
  );
}

type TodayItem = { key: string; done?: boolean; info?: boolean; el: React.ReactElement };

// Today's to-dos. A finished one (Daily mix done, weekend review done,
// this week's chapters read, no cards or topics due...) folds into "Done
// today"; it comes back when it is due again (tomorrow, next weekend...).
function todayItems(d: any, { go, navigation, hasJamb, work, dueText }: any): TodayItem[] {
  const out: TodayItem[] = [];
  (d.plan_today || []).forEach((b: any, k: number) => {
    if (b.kind === 'rest' || b.kind === 'exam') {
      out.push({ key: 'p' + k, info: true, el: <Row key={'p' + k} icon={b.kind === 'exam' ? 'flag' : 'bed-outline'} tint={b.kind === 'exam' ? 'green' : 'slate'} title={b.subject} sub={b.topic} /> });
      return;
    }
    out.push({ key: 'p' + k, done: !!b.complete, el: (
      <Row key={'p' + k} icon={b.complete ? 'checkmark-circle' : b.read_first ? 'book-outline' : 'git-branch-outline'}
        tint={b.complete ? 'green' : 'indigo'} title={b.topic || b.subject}
        sub={b.kind === 'topic'
          ? `${b.read_first ? `Read the note, then ${b.need} questions` : b.note ? `Note read ✓ · ${b.need} questions` : `Your plan for today · ${b.need} questions`}${b.topic ? ' · ' + b.subject : ''}`
          : `Your plan for today${b.kind === 'paper' ? ' · a practice paper' : ' · flashcards and mistakes'}`}
        right={<Pill text={b.complete ? 'Done' : b.read_first ? 'Read first' : `${b.done}/${b.need}`} tint={b.complete ? 'green' : b.read_first ? 'indigo' : 'slate'} />}
        onPress={() => openPlanBlock(navigation, b)} />) });
  });
  if (hasJamb) {
    out.push({ key: 'mix', done: !!d.daily.done, el: (
      <Row key="mix" icon={d.daily.done ? 'checkmark-circle' : 'calendar'} tint={d.daily.done ? 'green' : 'orange'} title="Daily mix"
        sub={d.daily.done ? `Done today — ${d.daily.correct ?? 0}/${d.daily.size} correct · a new one tomorrow` : `${d.daily.size} questions · reviews, weak topics and new`}
        right={d.daily.streak ? <Pill text={`🔥 ${d.daily.streak}`} tint="amber" /> : undefined}
        onPress={() => go('Practice', { daily: true, title: 'Daily mix' })} />) });
  } else {
    out.push({ key: 'nojamb', info: true, el: <Row key="nojamb" icon="list" tint="slate" title="Your JAMB subjects aren't recorded yet"
      sub="Ask your school to add them. Your plan and Daily mix then use just those subjects." /> });
  }
  const rv = d.revise?.review;
  if (rv?.open && (rv.topics || rv.due || rv.done)) {
    const title = rv.catch_up ? "Catch up on last weekend's review" : 'Weekend review';
    out.push({ key: 'review', done: !!rv.done, el: (
      <Row key="review" icon={rv.done ? 'checkmark-circle' : 'refresh'} tint={rv.done ? 'green' : 'violet'} title={title}
        sub={rv.done ? `Done — ${rv.correct ?? 0} of ${rv.total} correct · the next one opens on Saturday`
          : `${rv.topics} topic${rv.topics === 1 ? '' : 's'} from ${rv.catch_up ? 'last week' : 'this week'}${rv.due ? ` + ${rv.due} older due` : ''} · about 15 min`}
        right={<Pill text={rv.done ? 'Done' : rv.catch_up ? 'Today only' : 'This weekend'} tint={rv.done ? 'green' : rv.catch_up ? 'rose' : 'amber'} />}
        onPress={() => (rv.done ? go('Revise') : go('Practice', { source: '/study/review', doneUrl: '/study/review/done', title }))} />) });
  }
  const nv = d.english?.novel;
  if (nv && !nv.finished) {
    const quiz = (nv.this_week || []).some((c: any) => c.read && c.questions && !c.quiz_done);
    out.push({ key: 'novel', done: !nv.week_left && !quiz, el: (
      <Row key="novel" icon={!nv.week_left && !quiz ? 'checkmark-circle' : 'book'} tint={!nv.week_left && !quiz ? 'green' : 'cyan'} title="Novel reading plan"
        sub={d.english.novel_line + (quiz ? ' · a chapter quiz is waiting' : '')}
        right={<Pill text={`${nv.read}/${nv.total}`} tint={nv.week_left ? 'amber' : 'green'} />}
        onPress={() => go('Novel')} />) });
  }
  if (d.english?.sound) out.push({ key: 'sound', done: !!d.english.sound.done_today, el: <WeakSoundRow key="sound" sound={d.english.sound} navigation={navigation} /> });
  if (d.revise?.total) {
    out.push({ key: 'due', done: !d.revise.due, el: (
      <Row key="due" icon={d.revise.due ? 'bulb' : 'checkmark-circle'} tint={d.revise.due ? 'rose' : 'green'} title="Due for revision"
        sub={d.revise.due ? d.revise.top.map((t: any) => t.topic).join(' · ') + (d.revise.due > d.revise.top.length ? ` and ${d.revise.due - d.revise.top.length} more` : '')
          : `All ${d.revise.total} topic${d.revise.total === 1 ? '' : 's'} you've studied are fresh${!rv?.open && rv?.topics ? ` · weekend review: ${rv.topics} so far` : ''}`}
        right={<Pill text={d.revise.due ? `${d.revise.due} due` : 'Fresh'} tint={d.revise.due ? 'rose' : 'green'} />}
        onPress={() => go('Revise')} />) });
  }
  if (d.cards?.due) {
    out.push({ key: 'cards', el: <Row key="cards" icon="layers" tint="green" title="Flashcards"
      sub={`${d.cards.due} card${d.cards.due === 1 ? '' : 's'} due today · a few minutes`} onPress={() => go('Cards')} /> });
  }
  work.forEach((w: any) => out.push({ key: 'w' + w.id, el: (
    <Row key={'w' + w.id} icon="easel" tint="cyan" title={w.title}
      sub={`From your teacher · ${w.subject} · ${w.total} questions${w.note ? '\n' + w.note : ''}`}
      right={w.due ? <Pill text={dueText(w)} tint={w.overdue ? 'rose' : 'amber'} /> : undefined}
      onPress={() => go('Practice', { source: `/study/work/${w.id}`, workId: w.id, title: w.title })} />) }));
  if (d.fix && d.fix.left) {
    out.push({ key: 'fix', el: <Row key="fix" icon="construct" tint="rose" title="Fix your mock"
      sub={`${d.fix.left} of ${d.fix.total} missed in ${d.fix.name} still to put right`}
      onPress={() => go('Practice', { source: '/study/fix', title: 'Fix your mock' })} /> });
  }
  if (d.fixed?.count) {
    out.push({ key: 'fixed', info: true, el: (
      <Row key="fixed" icon="flag" tint="green"
        title={`${d.fixed.count} question${d.fixed.count === 1 ? '' : 's'} you reported ${d.fixed.count === 1 ? 'was' : 'were'} fixed`}
        sub={`Thanks for flagging ${d.fixed.count === 1 ? 'it' : 'them'}${d.fixed.items?.[0] ? ' · “' + d.fixed.items[0].question + '”' : ''}`}
        right={<Pill text={d.fixed.count === 1 ? 'See it' : 'See them'} tint="green" />}
        onPress={() => go('MyReports', d.fixed.count === 1 && d.fixed.items?.[0]?.question_id ? { qid: d.fixed.items[0].question_id } : {})} />) });
  } else if (d.fixed?.any) {
    out.push({ key: 'reports', info: true, el: <Row key="reports" icon="flag-outline" tint="slate" title="Questions you reported" sub="See what was fixed, with the right answers"
      onPress={() => go('MyReports')} /> });
  }
  return out;
}

function TodayList({ items, streak }: { items: TodayItem[]; streak?: number }) {
  const [open, setOpen] = React.useState(false);
  const left = items.filter((i) => !i.done && !i.info);
  const info = items.filter((i) => i.info);
  const done = items.filter((i) => i.done);
  return (
    <Group>
      {!left.length && done.length ? (
        <Row icon="trophy" tint="green" title="All done for today 🎉"
          sub={`Everything on today's list is finished${streak ? ` · 🔥 ${streak}-day streak` : ''}. New ones come tomorrow.`} />
      ) : null}
      {left.map((i) => i.el)}
      {info.map((i) => i.el)}
      {done.length ? (
        <Row icon={open ? 'chevron-up' : 'checkmark-done'} tint="green" title={`Done today (${done.length})`}
          sub={open ? 'Tap to fold away' : 'Tap to see what you finished'} onPress={() => setOpen(!open)} />
      ) : null}
      {open ? done.map((i) => i.el) : null}
    </Group>
  );
}

export default function StudyScreen({ navigation }: any) {
  // two parts at once: the page itself, then the slower cards (revision, English, badges)
  const { data: main, error, code, loading, saved, reload: reloadMain } = useSavedLoad<any>('/study?part=1');   // last copy at once, then fresh
  const { data: more, reload: reloadMore } = useSavedLoad<any>('/study/more');
  const data = React.useMemo(() => (main ? { ...main, ...(more || {}) } : main), [main, more]);
  const reload = React.useCallback(() => { reloadMain(); reloadMore(); }, [reloadMain, reloadMore]);
  // the student's own subjects are fetched quietly too, so tapping one opens at once
  useEffect(() => {
    if (data && !saved) (data.subjects || []).filter((s: any) => s.mine).slice(0, 6).forEach((s: any) => warm(`/study/subjects/${s.id}`));
  }, [data, saved]);
  const firstFocus = React.useRef(true);   // the first focus is the load itself
  useFocusEffect(React.useCallback(() => { if (firstFocus.current) { firstFocus.current = false; return; } reload(); }, [reload]));
  if (loading && !data) return <Loading page />;
  if (error && !data) {
    const off = code === 'offline';
    return (
      <Screen top refreshing={loading} onRefresh={reload}>
        <PageHead title="Study" sub="JAMB & WAEC past questions" />
        {off ? (
          <Hero compact>
            <HeroTitle>No connection — keep studying</HeroTitle>
            <HeroText>Subjects saved on this phone work with no data: practice, timed papers, flash cards and your Daily mix. Everything is sent to your school when you’re back online.</HeroText>
            <Button title="Start today’s Daily mix" kind="light" icon="flash" style={{ marginTop: 14 }}
              onPress={() => navigation.navigate('Practice', { daily: true, title: 'Daily mix' })} />
          </Hero>
        ) : <ErrorBox message={error} onRetry={reload} />}
        <Button title="Study with no data" icon="cloud-download" kind={off ? 'primary' : 'ghost'} onPress={() => navigation.navigate('Offline')} />
      </Screen>
    );
  }
  const d = data, ov = d.overview || {};
  const reasons = d.report_reasons;
  const go = (screen: string, params: any = {}) => navigation.navigate(screen, { reasons, ...params });
  const work = (d.work || []).filter((w: any) => !w.done);
  const dueText = (w: any) => w.overdue ? 'Late' : w.days_left === 0 ? 'Today' : w.days_left != null ? `${w.days_left} day${w.days_left === 1 ? '' : 's'}` : '';
  const proj = d.projection;
  const hasJamb = !!(d.daily && d.daily.subjects && d.daily.subjects.length);
  return (
    <Screen top refreshing={loading} onRefresh={reload}>
      <PageHead title="Study" sub="JAMB & WAEC past questions"
        right={<View style={{ flexDirection: 'row' }}>
          <IconButton name="stats-chart" label="Progress" onPress={() => go('Progress')} />
          <IconButton name="calendar-outline" label="Study plan" onPress={() => go('Plan')} />
        </View>} />

      <Hero compact>
        <HeroTitle>{d.countdown ? `${d.countdown.days} days to JAMB` : d.daily.done ? 'Daily mix done ✓' : 'Ready for today?'}</HeroTitle>
        <HeroText>
          {!hasJamb ? 'Ask your school to record your JAMB subjects to get your plan and Daily mix.' : d.daily.done ? `You got ${d.daily.correct ?? 0} of ${d.daily.size} right today.` : `${d.daily.size} questions picked for you — reviews, weak topics and new ones.`}
          {d.target ? `  Target ${d.target.score}${d.target.course ? ' · ' + d.target.course : ''}.` : ''}
        </HeroText>
        <HeroChips items={[[ov.answered ?? 0, 'answered'], [ov.accuracy != null ? ov.accuracy + '%' : '—', 'correct'], [d.daily.streak || 0, 'day streak']]} />
        {hasJamb ? <Button title={d.daily.done ? 'Do the Daily mix again' : 'Start Daily mix'} kind="light" icon="flash"
          onPress={() => go('Practice', { daily: true, title: 'Daily mix' })} style={{ marginTop: 16 }} /> : null}
      </Hero>

      {d.badges?.new ? (
        <Card style={{ marginBottom: 12 }}>
          <Row title={`New badge${d.badges.new > 1 ? 's' : ''}! 🎉`} sub={d.badges.names.join(' · ')} onPress={() => go('Badges')} />
        </Card>
      ) : null}
      {d.word ? <WordCard w={d.word} onTry={() => go('Practice', { subjectId: d.word.subject_id, title: 'Word of the day', mode: 'practice',
        query: `mode=practice&word=${d.word.question_id}` })} /> : null}
      {d.week_goal ? <GoalCard g={d.week_goal} onPress={() => go('StudySubject', { subjectId: d.week_goal.subject_id, name: d.week_goal.subject })} /> : null}

      <FinalMonthCard fm={d.final_month} onPress={() => go('Revise')} />
      <Section title="Today" action="My week" onAction={() => go('Plan')} />
      <TodayList items={todayItems(d, { go, navigation, hasJamb, work, dueText })} streak={d.daily?.streak} />

      <Section title="Practise" />
      <Grid>
        <Tile icon="document-text" tint="indigo" title={d.paper_open ? 'Paper — carry on' : 'Practice paper'}
          sub={d.past_papers?.length ? `Last: ${d.past_papers[0].total}/${d.past_papers[0].out_of}` : 'Full JAMB · 4 subjects · timed'}
          onPress={() => (d.paper_open ? go('PaperSit', { id: d.paper_open }) : go('PaperHome'))} />
        {d.sprint ? <Tile icon="flash" tint="violet" title="English sprint" sub="Lexis, grammar and oral forms — quick-fire" onPress={() => go('Sprint')} /> : null}
        {d.novel ? <Tile icon="book" tint="sky" title="Novel" sub={d.novel.split(' — ')[0]} onPress={() => go('Novel')} /> : null}
        <Tile icon="school" tint="cyan" title="Admission target" sub="PUTME & aggregate" onPress={() => go('AdmissionTarget')} />
        <Tile icon="layers" tint="green" title="Flashcards" sub={d.cards?.due ? `${d.cards.due} due today` : 'A few minutes a day'} onPress={() => go('Cards')} />
        {d.leaderboard ? <Tile icon="trophy" tint="amber" title="Leaderboard" sub={d.leaderboard.me ? `You: #${d.leaderboard.me.rank} of ${d.leaderboard.size}` : 'This week in your class'} onPress={() => go('Leaderboard')} /> : null}
        {d.challenges ? <Tile icon="flash" tint="rose" title="Challenge a friend" sub={d.challenges.waiting ? `${d.challenges.waiting} waiting for you` : 'Same 10 questions — who wins?'} onPress={() => go('Challenges')} /> : null}
        {d.friends ? <Tile icon="people" tint="green" title="Study friends" sub={d.friends.waiting ? `${d.friends.waiting} asking you` : 'Keep each other going'} onPress={() => go('Friends')} /> : null}
        <Tile icon="medal" tint="orange" title="Badges" sub={d.badges ? `${d.badges.earned} earned${d.badges.new ? ` · ${d.badges.new} new` : ''}` : 'Earn them as you study'} onPress={() => go('Badges')} />
        <Tile icon="cloud-download" tint="slate" title="No-data study" sub="Save subjects, study offline" onPress={() => go('Offline')} />
      </Grid>

      <Section title="Subjects" />
      {d.jamb_focus ? <P muted style={{ marginTop: -4, marginBottom: 8, fontSize: 13 }}>Just your JAMB subjects until JAMB is over. The other subjects come back after the exam.</P> : null}
      <Group>
        {!d.subjects.length ? <Empty icon="library-outline" text="No past questions yet. Ask your school to add them." /> : null}
        {d.subjects.map((s: any, i: number) => (
          <Row key={s.id} lead={<Abbr name={s.name} i={i} />} title={s.name}
            sub={`${s.tried || 0} of ${s.questions} tried${s.accuracy != null ? ` · ${s.accuracy}% right` : ''}`}
            right={s.mine ? <Pill text="Mine" tint="indigo" /> : undefined}
            onPress={() => go('StudySubject', { subjectId: s.id, name: s.name })} />
        ))}
      </Group>

      <Section title="Projected JAMB score" action="Progress" onAction={() => go('Progress')} />
      <Card>
        {proj?.ready ? (
          <View style={{ flexDirection: 'row', alignItems: 'flex-end', marginBottom: 14 }}>
            <Text style={{ fontFamily: F.head, fontSize: 40, color: C.brand, lineHeight: 44 }}>{proj.total}</Text>
            <Text style={{ color: C.muted, fontSize: 15, marginLeft: 6, marginBottom: 5 }}>/ {proj.out_of} · {proj.confidence} estimate</Text>
          </View>
        ) : (
          <P muted style={{ marginBottom: 14 }}>
            Answer {proj?.need ?? 'a few'} more questions in your JAMB subjects and we’ll estimate your JAMB score. The Daily mix is the quickest way.
          </P>
        )}
        <View style={{ borderTopWidth: 1, borderTopColor: C.line, paddingTop: 14 }}>
          <Stats items={[[ov.answered ?? 0, 'answered'], [ov.accuracy != null ? ov.accuracy + '%' : '—', 'correct'], [ov.this_week ?? 0, 'this week'], [ov.streak ?? 0, 'day streak']]} />
        </View>
      </Card>
    </Screen>
  );
}
