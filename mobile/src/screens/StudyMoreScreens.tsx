// The rest of the study area: the JAMB novel, topic notes, repeated questions,
// due for revision, the weekly plan, the class leaderboard, the English sprint and offline sets.
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { formatSteps } from '../components/steps';
import { NOVEL_READER_CSS, NOVEL_READER_JS } from '../components/novelReader';
import {
  addSeconds, DEFAULT_PREFS, getReading, GOALS, ReadPrefs, Reading, removeBookmark, removeWord, restartChapter, savePrefs,
  saveSpot, saveWord, setGoal, syncReading, todayMinutes, toggleBookmark,
} from '../offline/reading';
import { speech } from '../offline/speech';
import { AppState, Modal, Pressable, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { openPdf } from '../pdf';
import WebDoc, { WebDocHandle } from '../components/WebDoc';
import { NOVEL_MARKS_JS } from '../components/novelMarksJs';
import { notePlaceJs } from '../components/notePlaceJs';
import { NOTE_SELECT_JS } from '../components/noteSelectJs';
import { QUICK_CHECK_JS } from '../components/quickCheckJs';
import { vault } from '../offline/vault';
import { flushMarks, marksWithPending, removeMark, saveMark } from '../offline/novelMarks';
import { useLoad } from '../useLoad';
import { useSavedFn, useSavedLoad } from '../useSaved';
import { isKept, keepAll, keptGet, peekKept } from '../offline/kept';
import { lessonFor, notesFromPack, subjectList } from '../offline/study';
import { Button, C, Card, ErrorBox, Field, Group, H1, H2, Icon, Loading, P, Pill, Row, Screen, Section, Text } from '../ui';
import { tbd, tbg, tfg } from '../theme';

export function Chips({ items, value, onChange }: { items: [string, string][]; value: string; onChange: (v: string) => void }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 6 }}>
      {items.map(([v, t]) => (
        <Pressable key={v} onPress={() => onChange(v)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: value === v ? C.brand : C.soft }}>
          <Text style={{ color: tfg(value === v ? '#fff' : C.brandDark), fontWeight: '600' }}>{t}</Text>
        </Pressable>
      ))}
    </View>
  );
}

// ---- the JAMB novel -------------------------------------------------------
const chQuiz = (navigation: any, c: any) => navigation.navigate('Practice', {
  source: `/study/novel/questions?ch=${c.number}&n=${Math.min(10, c.questions)}&shuffle=1`, title: `Chapter ${c.number} quiz` });

/** The novel reading plan: this week's chapters, each one's quiz once read,
 *  and in the final month every chapter once more. */
export function NovelPlanCard({ plan, line, navigation }: { plan: any; line?: string; navigation: any }) {
  if (!plan) return null;
  const fin = plan.final as any[] | null;
  return (
    <>
      {fin && fin.length ? (
        <>
          <H2>Final month: every chapter once more</H2>
          <Card style={{ paddingVertical: 4 }}>
            <P muted style={{ marginTop: 8 }}>{fin.filter((c) => c.done).length} of {fin.length} gone over. JAMB asks who did what and why — take each chapter's quiz once and look over who's who.</P>
            <Row icon="people" tint="violet" title="Who's who" sub="The characters" onPress={() => navigation.navigate('NovelPeople')} />
            {fin.map((c) => (
              <Row key={c.number} icon={c.done ? 'checkmark-circle' : 'refresh'} tint={c.done ? 'green' : 'amber'}
                title={`Chapter ${c.number}${c.title ? ' · ' + c.title : ''}`} sub={c.done ? 'Gone over ✓' : `Quiz: ${Math.min(10, c.questions)} questions`}
                onPress={() => chQuiz(navigation, c)} />
            ))}
          </Card>
        </>
      ) : null}
      {plan.finished ? (
        <Card><Text style={{ color: tfg('#059669'), fontWeight: '700' }}>{line}</Text></Card>
      ) : plan.this_week?.length ? (
        <>
          <H2>Your reading plan</H2>
          <Card style={{ paddingVertical: 4 }}>
            <Text style={{ color: C.ink, fontWeight: '700', marginTop: 10 }}>{line}</Text>
            <P muted>{plan.per_week} chapter{plan.per_week === 1 ? '' : 's'} a week{plan.finish_by ? ' gets you to the end in time to revise it before JAMB' : ''}. After each chapter, take its quiz: those questions come back later so you don't forget the story.</P>
            {plan.this_week.map((c: any) => {
              const quiz = c.read && c.questions && !c.quiz_done;
              const ok = c.read && (c.quiz_done || !c.questions);
              return (
                <Row key={c.number} icon={ok ? 'checkmark-circle' : quiz ? 'help-circle' : 'book'} tint={ok ? 'green' : quiz ? 'amber' : 'indigo'}
                  title={`Chapter ${c.number}${c.title ? ' · ' + c.title : ''}`}
                  sub={!c.read ? 'Read it' : quiz ? `Read ✓ · now take the chapter quiz (${Math.min(10, c.questions)} questions)` : `Read ✓${c.questions ? ' · quiz done ✓' : ''}`}
                  onPress={() => (quiz ? chQuiz(navigation, c) : navigation.navigate('NovelChapter', { number: c.number }))} />
              );
            })}
          </Card>
        </>
      ) : null}
    </>
  );
}

/** The oral-forms area the student misses most, with a way into that step of the note. */
export function WeakSoundRow({ sound, navigation }: { sound: any; navigation: any }) {
  if (!sound) return null;
  return (
    <Row icon="volume-high" tint="rose" title={`${sound.step_key ? 'Your weakest sound' : 'Your weakest oral form'}: ${sound.step || sound.topic}`}
      sub={`${sound.topic} · ${sound.accuracy}% right · ${sound.step_key ? `read step ${sound.num} of the note, then practise it` : 'practise it'}. Sprints and the Daily mix give you more of these.`}
      onPress={() => (sound.step_key ? navigation.navigate('TopicSteps', { subjectId: sound.subject_id, topic: sound.topic })
        : openPlanBlock(navigation, { kind: 'topic', subject_id: sound.subject_id, topic: sound.topic, n: 10 }))} />
  );
}

export function NovelScreen({ navigation }: any) {
  const { data, error, loading, reload } = useSavedFn<any>(null, () => keptGet<any>('/study/novel'), [], () => peekKept('/study/novel'));
  const [n, setN] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [saving, setSaving] = useState('');
  const [kept, setKept] = useState(false);
  const [rd, setRd] = useState<Reading | null>(null);
  // Re-read where they stopped each time they come back to this page
  useFocusEffect(useCallback(() => {
    if (data?.title) { getReading(data.title).then(setRd); syncReading(data.title).then((r) => setRd({ ...r })); }
  }, [data?.title]));
  React.useEffect(() => {
    if (data?.chapters?.length) isKept(`/study/novel/chapters/${data.chapters[data.chapters.length - 1].number}`).then(setKept);
  }, [data]);
  const saveNovel = async () => {
    setErr(''); setSaving('Saving…');
    try {
      await keepAll(['/study/novel', '/study/novel/characters', ...data.chapters.map((c: any) => `/study/novel/chapters/${c.number}`)],
        (d, t) => setSaving(`Saving ${d} of ${t}…`));
      setKept(true);
    } catch (e: any) { setErr(e.message); } finally { setSaving(''); }
  };
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const size = n ?? data.default;
  const p = data.progress;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <H1>{data.short}</H1>
      <P muted>{data.title.includes(' — ') ? 'by ' + data.title.split(' — ')[1] : 'The novel for this year’s JAMB English'}</P>
      {p.questions ? (
        <Card>
          <H2>Quick-fire questions</H2>
          <P muted style={{ marginBottom: 10 }}>{p.questions} questions · {p.tried} tried{p.accuracy != null ? ` · ${p.accuracy}% right` : ''}</P>
          <Chips items={data.sizes.map((x: number) => [String(x), String(x)])} value={String(size)} onChange={(v) => setN(Number(v))} />
          <Button title="Start" onPress={() => navigation.navigate('Practice', { source: `/study/novel/questions?n=${size}&shuffle=1`, title: 'Novel' })} />
        </Card>
      ) : null}
      {p.locked ? <P muted>🔒 {p.locked} more question{p.locked === 1 ? '' : 's'} unlock as you finish chapters: practice only asks about what you have read.</P> : null}
      {data._kept_at ? <P muted>You are offline — showing the copy saved on this phone.</P> : null}
      <NovelPlanCard plan={data.plan} line={data.plan_line} navigation={navigation} />
      {data.chapters.length ? (
        <>
          <H2>Read the novel</H2>
          {!data._kept_at ? (
            <Button title={saving || (kept ? 'Saved on this phone · save again' : 'Save the novel to read with no data')} kind="ghost"
              icon={kept ? 'checkmark-circle' : 'cloud-download-outline'} busy={!!saving} onPress={saveNovel} />
          ) : null}
          {(() => {
            // Continue reading: the last place read, or the next chapter once that one is finished
            const chs = data.chapters;
            const done = chs.filter((c: any) => rd?.chapters[String(c.number)]?.done).length;
            const last = rd?.last ? chs.find((c: any) => c.number === rd.last!.chapter) : null;
            const lastSpot = last ? rd!.chapters[String(last.number)] : null;
            let goTo: any = null, line = '';
            if (last && lastSpot && lastSpot.pct < 0.99) { goTo = last; line = `${Math.round(lastSpot.pct * 100)}% read · about ${Math.max(1, Math.ceil(last.minutes * (1 - lastSpot.pct)))} min left`; }
            else if (last) { goTo = chs[chs.indexOf(last) + 1] || null; line = goTo ? `You finished chapter ${last.number} · start the next one` : ''; }
            return (
              <Card>
                {goTo ? (
                  <>
                    <Text style={{ color: C.muted, fontSize: 12, fontWeight: '800', letterSpacing: 0.6 }}>CONTINUE READING</Text>
                    <Text style={{ color: C.ink, fontSize: 17, fontWeight: '700', marginTop: 4 }}>Chapter {goTo.number}{goTo.title ? ' · ' + goTo.title : ''}</Text>
                    <Text style={{ color: C.muted, marginTop: 2, marginBottom: 10 }}>{line}</Text>
                    <Button title={goTo === last ? 'Continue where I stopped' : 'Start the next chapter'} icon="book-outline"
                      onPress={() => navigation.navigate('NovelChapter', { number: goTo.number })} style={{ marginBottom: 10 }} />
                  </>
                ) : !last ? (
                  <Text style={{ color: C.muted, marginBottom: 10 }}>Your place is saved as you read, so you can always pick up where you stopped.</Text>
                ) : (
                  <Text style={{ color: tfg('#059669'), fontWeight: '700', marginBottom: 10 }}>🎉 You have read every chapter</Text>
                )}
                <View style={{ height: 8, borderRadius: 99, backgroundColor: C.line, overflow: 'hidden' }}>
                  <View style={{ height: 8, width: `${chs.length ? (done / chs.length) * 100 : 0}%`, backgroundColor: tbg('#10b981') }} />
                </View>
                <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>{done} of {chs.length} chapters finished</Text>
              </Card>
            );
          })()}
          {rd ? <DailyReading rd={rd} onGoal={async (g) => setRd({ ...(await setGoal(data.title, g)) })} /> : null}
          <View style={{ flexDirection: 'row', gap: 8, marginBottom: 8 }}>
            <Button title="Who's who" kind="soft" icon="people-outline" onPress={() => navigation.navigate('NovelPeople')} style={{ flex: 1, marginBottom: 0 }} />
            <Button title={`My words${rd?.words.length ? ` (${rd.words.length})` : ''}`} kind="soft" icon="book-outline" onPress={() => navigation.navigate('NovelWords')} style={{ flex: 1, marginBottom: 0 }} />
          </View>
          <Button title="My highlights and notes" kind="soft" icon="color-wand-outline" onPress={() => navigation.navigate('NovelMarks')} style={{ marginBottom: 8 }} />
          {rd?.bookmarks.length ? (
            <>
              <H2>Bookmarks</H2>
              <Card style={{ paddingVertical: 4 }}>
                {rd.bookmarks.filter((b) => data.chapters.some((c: any) => c.number === b.chapter)).map((b) => (
                  <Row key={b.id} title={`Chapter ${b.chapter}`} sub={b.text}
                    right={<Pressable accessibilityLabel="Remove bookmark" hitSlop={10} onPress={async () => { await removeBookmark(data.title, b.id); setRd({ ...(await getReading(data.title)) }); }}>
                      <Icon name="close-circle-outline" size={20} color={C.faint} /></Pressable>}
                    onPress={() => navigation.navigate('NovelChapter', { number: b.chapter, para: b.para })} />
                ))}
              </Card>
            </>
          ) : null}
          <Card style={{ paddingVertical: 4 }}>
            {data.chapters.map((c: any) => {
              const sp = rd?.chapters[String(c.number)];
              const here = rd?.last?.chapter === c.number && !(sp && sp.pct >= 0.99);
              const state = sp?.done ? '✓ Finished' : sp && sp.pct > 0.02 ? `${Math.round(sp.pct * 100)}% read` : '';
              return (
                <Row key={c.number} title={`Chapter ${c.number}${c.title ? ' · ' + c.title : ''}`}
                  sub={[state, `${c.minutes} min read`, c.questions ? `${c.questions} questions` : ''].filter(Boolean).join(' · ')}
                  right={here ? <Pill text="You stopped here" tint="amber" /> : sp?.done ? <Icon name="checkmark-circle" size={20} color="#10b981" /> : undefined}
                  onPress={() => navigation.navigate('NovelChapter', { number: c.number })} />
              );
            })}
          </Card>
        </>
      ) : null}
      {data.pdf ? (
        <Button title="Download the book (PDF)" kind="ghost" busy={busy} onPress={async () => {
          setBusy(true); setErr('');
          try { await openPdf('/study/novel/pdf', 'novel.pdf', 'Novel'); } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
        }} />
      ) : null}
      {err ? <Text style={{ color: C.bad, marginTop: 8 }}>{err}</Text> : null}
    </Screen>
  );
}

// Today's reading against the daily goal, the streak and the last seven days.
function DailyReading({ rd, onGoal }: { rd: Reading; onGoal: (g: number) => void }) {
  const st = rd.stats;
  const mins = todayMinutes(rd);
  const goal = st?.goal || rd.goal || 10;
  const week = (st?.week || []).map((d, i, a) => (i === a.length - 1 ? { ...d, minutes: Math.max(d.minutes, mins) } : d));
  const top = Math.max(goal, ...week.map((d) => d.minutes), 1);
  const streak = (st?.streak || 0) + (mins >= 1 && st && !(st.week.length && st.week[st.week.length - 1].minutes >= 1) ? 1 : 0);
  return (
    <Card>
      <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
        <View style={{ width: 54, height: 54, borderRadius: 27, borderWidth: 5, borderColor: tbd(mins >= goal ? '#10b981' : C.line), alignItems: 'center', justifyContent: 'center' }}>
          <Text style={{ fontWeight: '800', color: C.ink }}>{mins}m</Text>
        </View>
        <View style={{ flex: 1 }}>
          <Text style={{ color: C.ink, fontWeight: '700', fontSize: 16 }}>{mins >= goal ? '✓ Daily goal reached' : `${mins} of ${goal} minutes today`}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>
            {streak ? `🔥 ${streak}-day reading streak${mins < 1 ? ' · read today to keep it' : ''}` : 'Read a little every day to start a streak'}
          </Text>
        </View>
      </View>
      {week.length ? (
        <View style={{ flexDirection: 'row', gap: 5, alignItems: 'flex-end', height: 40, marginTop: 12 }}>
          {week.map((d) => (
            <View key={d.date} style={{ flex: 1, alignItems: 'center', gap: 3 }}>
              <View style={{ width: '100%', height: Math.max(3, (d.minutes / top) * 28), borderRadius: 4, backgroundColor: tbg(d.minutes >= goal ? '#10b981' : '#c7d2fe') }} />
              <Text style={{ fontSize: 10, color: C.faint }}>{d.day}</Text>
            </View>
          ))}
        </View>
      ) : null}
      <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 10, marginBottom: 4 }}>My daily goal</Text>
      <Chips items={GOALS.map((g) => [String(g), `${g} min`])} value={String(goal)} onChange={(v) => onGoal(Number(v))} />
    </Card>
  );
}

const MARK_COLORS: Record<string, string> = { key: 'Key point', quote: 'Quote to remember', char: 'Character', theme: 'Theme or lesson' };
const READ_CSS = '<style>#nrText{font-family:Georgia,serif;font-size:17px;line-height:1.75}'
  + '#nrText h3.nr-h{font-family:inherit;font-size:13px;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:#4338ca;margin:1.4em 0 .5em}'
  + '#nrText h3.nr-h:first-child{margin-top:0}#nrText ul,#nrText ol{margin:0 0 1em;padding-left:1.3em}#nrText li{margin:0 0 .45em}'
  + '#nrText hr.nr-break{border:0;text-align:center;margin:1.4em 0}#nrText hr.nr-break::after{content:"* * *";color:#94a3b8;letter-spacing:.5em}'
  + '.nm-tipline{color:#64748b;font-size:13px;margin:0 0 12px}</style>';
const jsonInScript = (v: any) => JSON.stringify(v).replace(/</g, '\\u003c');

export function NovelChapterScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const [number, setNumber] = useState<number>(route.params.number);
  const [summary, setSummary] = useState(false);
  const [ready, setReady] = useState(0);                 // bumps when this chapter's marks are known
  const marks = useRef<any[]>([]);
  const doc = useRef<WebDocHandle>(null);
  // Reading aids: where they stopped, progress through the chapter, settings
  const reading = useRef<Reading | null>(null);
  const [prefs, setPrefs] = useState<ReadPrefs>(DEFAULT_PREFS);
  const [aids, setAids] = useState(false);
  const [pct, setPct] = useState(0);
  const [mins, setMins] = useState(0);
  const [note, setNote] = useState('');
  const [speaking, setSpeaking] = useState(false);
  const jump = useRef<number | null>(route.params.para ?? null);
  const lastAct = useRef(Date.now());
  const say = useRef<{ on: boolean; i: number; texts: string[]; from: number }>({ on: false, i: 0, texts: [], from: 0 });
  const voice = speech();
  const flash = (t: string) => { setNote(t); setTimeout(() => setNote((x) => (x === t ? '' : x)), 2600); };
  const { data, error, loading, reload } = useLoad(async () => {
    await flushMarks().catch(() => {});                   // highlights made offline go up first
    return keptGet<any>(`/study/novel/chapters/${number}`);
  }, [number]);
  const book = data?.title || 'novel';
  React.useEffect(() => { navigation.setOptions({ title: `Chapter ${number}` }); }, [navigation, number]);
  React.useEffect(() => {
    if (!data) return;
    let on = true;
    const sync = Promise.race([syncReading(data.title || 'novel'), new Promise<Reading>((ok) => setTimeout(() => getReading(data.title || 'novel').then(ok), 2500))]);
    Promise.all([marksWithPending(data.number, data.marks || []), sync]).then(([m, r]) => {
      if (!on) return;
      marks.current = m; reading.current = r; setPrefs(r.prefs);
      setPct(r.chapters[String(data.number)]?.pct || 0);
      setMins(todayMinutes(r));
      setReady((x) => x + 1);
    });
    return () => { on = false; };
  }, [data]);
  // Reading time for the daily goal: counted while this screen is open and the app is in
  // front, and they scrolled in the last 90 seconds (or it is reading aloud).
  useFocusEffect(useCallback(() => {
    if (!data) return;
    let active = AppState.currentState === 'active';
    const sub = AppState.addEventListener('change', (st) => { active = st === 'active'; if (!active) stopSay(); });
    const t = setInterval(() => {
      if (!active || (!say.current.on && Date.now() - lastAct.current > 90000)) return;
      addSeconds(book, 15, summary ? undefined : data.number, summary ? data.number : undefined).then((r) => setMins(todayMinutes(r)));
    }, 15000);
    return () => { clearInterval(t); sub.remove(); stopSay(); syncReading(book).catch(() => {}); };
  }, [data?.title, data?.number, summary]));
  const view = summary ? 'summary' : 'full';
  // Read aloud with the phone's voice, a paragraph at a time from where they are
  function stopSay() {
    if (!say.current.on) return;
    say.current.on = false; setSpeaking(false);
    voice?.stop().catch(() => {});
    doc.current?.run('NovelRead.unsay()');
  }
  function speakNext() {
    const s2 = say.current;
    if (!s2.on || !voice) return;
    const k = s2.i - s2.from;
    if (k >= s2.texts.length) { stopSay(); return; }
    doc.current?.run(`NovelRead.say(${s2.i})`);
    const text = s2.texts[k] || ' ';
    const next = () => { if (say.current.on) { say.current.i += 1; lastAct.current = Date.now(); speakNext(); } };
    voice.speak(text, { language: 'en-GB', rate: prefs.rate || 1, onDone: next, onError: next });
  }
  // Rebuilt only on a new chapter or view, so a highlight doesn't reload the page.
  const body = useMemo(() => {
    if (!data || !ready) return '';
    const spot = !summary ? reading.current?.chapters[String(data.number)] : null;
    const resume = spot && !(spot.pct >= 0.99) ? spot : null;   // a finished chapter opens at the top
    return READ_CSS + NOVEL_READER_CSS + `<h3 style="margin-top:0">${esc(data.chapter_title || 'Chapter ' + data.number)}</h3>`
      + `<p style="color:#64748b;font-size:14px">${summary ? data.summary_minutes : data.minutes} min read${summary ? ' · summary' : ''}</p>`
      + '<p class="nm-tipline">Press and hold to select text, then pick a colour to highlight it and add a note for the exam.</p>'
      + `<div id="nrText" style="-webkit-user-select:text;user-select:text">${summary ? data.summary_html : data.html}</div>`
      + '<script>window.__nmSelect=true;' + NOVEL_MARKS_JS.replace(/<\/script/gi, '<\\/script')
      + `\nNovelMarks.init({root:document.getElementById('nrText'),marks:${jsonInScript(marks.current)},chapter:${data.number},`
      + `view:${jsonInScript(view)},colors:${jsonInScript(MARK_COLORS)},bridge:true});`
      + NOVEL_READER_JS.replace(/<\/script/gi, '<\\/script')
      + `\nNovelRead.init({root:document.getElementById('nrText'),wpm:${Number(data.wpm) || 150},prefs:${jsonInScript(reading.current?.prefs || DEFAULT_PREFS)},spot:${jsonInScript(resume)},`
      + `check:${summary ? 0 : Math.min(3, data.questions || 0)},jump:${summary ? 'null' : jsonInScript(jump.current)},`
      + `bookmarks:${jsonInScript(summary ? [] : (reading.current?.bookmarks || []).filter((b) => b.chapter === data.number).map((b) => b.para))}});</script>`;
  }, [data, summary, ready]);
  const setPref = (p: Partial<ReadPrefs>) => {
    const next = { ...prefs, ...p };
    setPrefs(next);
    if (reading.current) reading.current.prefs = next;
    doc.current?.run(`NovelRead.prefs(${jsonInScript(next)})`);
    if (data) savePrefs(data.title || 'novel', next);
  };
  const onMessage = async (m: any) => {
    if (m?.type === 'here') {                                // the paragraph they are on: bookmark it
      if (!data) return;
      const on = await toggleBookmark(book, data.number, m.para, m.text || '');
      const r = await getReading(book); reading.current = r;
      doc.current?.run(`NovelRead.marks(${jsonInScript(r.bookmarks.filter((b) => b.chapter === data.number).map((b) => b.para))})`);
      flash(on ? 'Bookmarked · it is on the novel page' : 'Bookmark removed');
      return;
    }
    if (m?.type === 'texts') {                               // the paragraphs to read aloud
      say.current = { on: true, i: m.from, from: m.from, texts: m.texts || [] };
      setSpeaking(true); speakNext();
      return;
    }
    if (m?.type === 'check') {                               // the chapter check at the end
      if (data) navigation.navigate('Practice', { source: `/study/novel/questions?ch=${data.number}&n=${Math.min(3, data.questions)}&shuffle=1`, title: `Chapter ${data.number} check` });
      return;
    }
    if (m?.type === 'act') { lastAct.current = Date.now(); return; }
    if (m?.type === 'end') return;
    if (m?.type === 'rd') {                                  // where they are now (saved on the phone)
      lastAct.current = Date.now();
      if (summary || !data) return;
      setPct(m.pct);
      saveSpot(data.title || 'novel', data.number, m.para, m.pct).then(() => getReading(data.title || 'novel')).then((r) => { reading.current = r; });
      return;
    }
    if (m?.type !== 'nm') return;
    const reply = (res: any, err = '') => doc.current?.run(`NovelMarks.reply(${m.req},${jsonInScript(res)},${jsonInScript(err)})`);
    if (m.op === 'save') {
      const r = await saveMark(m.data);
      if (r.mark) {
        const i = marks.current.findIndex((x) => String(x.id) === String(r.mark!.id));
        marks.current = i >= 0 ? marks.current.map((x, k) => (k === i ? { ...x, ...r.mark } : x)) : [...marks.current, r.mark];
      }
      reply(r.mark || null, r.error || '');
    } else if (m.op === 'remove') {
      const ok = await removeMark(m.data);
      if (ok) marks.current = marks.current.filter((x) => String(x.id) !== String(m.data));
      reply(ok);
    } else if (m.op === 'define') {                         // a word's meaning in its sentence
      const w = String(m.data?.word || '');
      const mine = reading.current?.words.find((x) => x.word.toLowerCase() === w.toLowerCase());
      if (mine && mine.meaning && mine.source !== 'dict') { reply({ meaning: mine.meaning, saved: true }); return; }
      try {
        const r: any = await api.post('/study/novel/define', { word: w, sentence: m.data?.sentence || '' });
        reply({ meaning: r.meaning, saved: !!r.saved, note: r.note || '', pending: !!r.pending });
      } catch (e: any) {
        if (mine?.meaning) { reply({ meaning: mine.meaning, saved: true }); return; }
        reply(null, e?.code === 'offline' ? 'Meanings need a connection. Words you saved work with no data.' : (e?.message || 'Could not find the meaning.'));
      }
    } else if (m.op === 'word') {
      await saveWord(book, m.data.word, m.data.meaning, data?.number || 0);
      reading.current = await getReading(book);
      reply(true);
    }
  };
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data || !body) return <Loading page />;
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ flexDirection: 'row', gap: 6, padding: 8, alignItems: 'center' }}>
        {data.summary_html ? (
          <View style={{ flex: 1 }}>
            <Chips items={[['full', 'Full chapter'], ['summary', 'Summary']]} value={view} onChange={(v) => setSummary(v === 'summary')} />
          </View>
        ) : <View style={{ flex: 1 }} />}
        <Button title="" label="Reading settings" icon="text-outline" kind={aids ? 'primary' : 'soft'} onPress={() => setAids(!aids)} style={{ width: 48, minHeight: 40, marginBottom: 6 }} />
        <Button title="My highlights" kind="soft" icon="color-wand-outline" onPress={() => doc.current?.run('NovelMarks.list()')} style={{ minHeight: 40, marginBottom: 6 }} />
      </View>
      {!summary ? (
        <View style={{ flexDirection: 'row', gap: 6, paddingHorizontal: 8, paddingBottom: 6 }}>
          {voice ? (
            <Button title={speaking ? 'Stop' : 'Listen'} label={speaking ? 'Stop reading aloud' : 'Read aloud'} icon={speaking ? 'stop-circle-outline' : 'volume-high-outline'} kind={speaking ? 'primary' : 'soft'}
              onPress={() => { if (speaking) stopSay(); else { lastAct.current = Date.now(); doc.current?.run('NovelRead.texts(NovelRead.cur())'); } }}
              style={{ flex: 1, minHeight: 38, marginBottom: 0 }} />
          ) : null}
          <Button title="Bookmark" icon="bookmark-outline" kind="soft" onPress={() => doc.current?.run('NovelRead.here()')} style={{ flex: 1, minHeight: 38, marginBottom: 0 }} />
          <Button title="People" label="Who's who: the characters" icon="people-outline" kind="soft" onPress={() => { stopSay(); navigation.navigate('NovelPeople'); }} style={{ flex: 1, minHeight: 38, marginBottom: 0 }} />
        </View>
      ) : null}
      {aids ? (
        <View style={{ paddingHorizontal: 12, paddingBottom: 10, gap: 10, borderBottomWidth: 1, borderBottomColor: C.line }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <Text style={{ width: 92, color: C.muted, fontSize: 13 }}>Text size</Text>
            <Button title="A−" kind="ghost" disabled={prefs.size <= 14} onPress={() => setPref({ size: prefs.size - 2 })} style={{ width: 56, minHeight: 38, marginBottom: 0 }} />
            <Text style={{ width: 34, textAlign: 'center', color: C.ink, fontWeight: '700' }}>{prefs.size}</Text>
            <Button title="A+" kind="ghost" disabled={prefs.size >= 28} onPress={() => setPref({ size: prefs.size + 2 })} style={{ width: 56, minHeight: 38, marginBottom: 0 }} />
          </View>
          <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
            <Text style={{ width: 92, color: C.muted, fontSize: 13 }}>Page colour</Text>
            {([['light', 'White', '#ffffff', '#1e293b'], ['sepia', 'Sepia', '#f6efe0', '#433422'], ['dark', 'Night', '#111827', '#e5e7eb']] as const).map(([k, label, bg, fg]) => (
              <Pressable key={k} onPress={() => setPref({ theme: k })} accessibilityLabel={label + ' page'}
                style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 10, backgroundColor: bg, borderWidth: 2, borderColor: prefs.theme === k ? C.brand : C.line }}>
                <Text style={{ color: fg, fontWeight: '700', fontSize: 13 }}>{label}</Text>
              </Pressable>
            ))}
          </View>
          <Pressable onPress={() => setPref({ guide: !prefs.guide })} style={{ flexDirection: 'row', alignItems: 'center', gap: 10 }} accessibilityRole="switch" accessibilityState={{ checked: prefs.guide }}>
            <Icon name={prefs.guide ? 'checkbox' : 'square-outline'} size={22} color={prefs.guide ? C.brand : C.faint} />
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.ink, fontWeight: '700' }}>Reading guide</Text>
              <Text style={{ color: C.muted, fontSize: 12.5 }}>Fades the other paragraphs so your eyes stay on the one you are reading</Text>
            </View>
          </Pressable>
          {voice ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
              <Text style={{ width: 92, color: C.muted, fontSize: 13 }}>Voice speed</Text>
              {([[0.8, 'Slow'], [1, 'Normal'], [1.2, 'Fast']] as const).map(([r, label]) => (
                <Pressable key={label} onPress={() => setPref({ rate: r })} style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 10, borderWidth: 2, borderColor: (prefs.rate || 1) === r ? C.brand : C.line }}>
                  <Text style={{ color: C.ink, fontWeight: '700', fontSize: 13 }}>{label}</Text>
                </Pressable>
              ))}
            </View>
          ) : null}
          {!summary && pct > 0.02 ? (
            <Pressable onPress={() => { doc.current?.run('NovelRead.top()'); restartChapter(data.title || 'novel', data.number); setPct(0); }}>
              <Text style={{ color: C.brand, fontWeight: '700' }}>Start this chapter again from the top</Text>
            </Pressable>
          ) : null}
        </View>
      ) : null}
      <WebDoc ref={doc} key={`${data.number}-${view}`} base={baseUrl} body={body} selectable onMessage={onMessage} />
      {!summary ? (
        <View style={{ paddingHorizontal: 12, paddingTop: 8, borderTopWidth: 1, borderTopColor: C.line }}>
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center' }}>
            {note || ((pct >= 0.99 ? '✓ Chapter finished' : `${Math.round(pct * 100)}% read · about ${Math.max(1, data.words && data.wpm ? Math.ceil(data.words * (1 - pct) / data.wpm) : Math.ceil((data.minutes || 1) * (1 - pct)))} min left`)
              + ` · today ${mins} of ${reading.current?.stats?.goal || reading.current?.goal || 10} min`)}
          </Text>
        </View>
      ) : null}
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: summary ? 1 : 0, borderTopColor: C.line }}>
        <Button title="" label="Back" icon="chevron-back" kind="ghost" disabled={!data.prev} onPress={() => { stopSay(); jump.current = null; setSummary(false); setNumber(data.prev); }} style={{ width: 56 }} />
        {data.questions
          ? <Button title={`${data.questions} question${data.questions === 1 ? '' : 's'} on this chapter`} style={{ flex: 1 }}
              onPress={() => { stopSay(); navigation.navigate('Practice', { source: `/study/novel/questions?ch=${data.number}&n=${Math.min(data.questions, 60)}&shuffle=1`, title: `Chapter ${data.number}` }); }} />
          : <View style={{ flex: 1 }} />}
        <Button title="" label="Next" icon="chevron-forward" kind="ghost" disabled={!data.next} onPress={() => { stopSay(); jump.current = null; setSummary(false); setNumber(data.next); }} style={{ width: 56 }} />
      </View>
    </View>
  );
}

// Who's who: the characters, from the chapter summaries.
export function NovelPeopleScreen() {
  const { data, error, loading, reload } = useSavedFn<any>(null, () => keptGet<any>('/study/novel/characters'), [], () => peekKept('/study/novel/characters'));
  const [q, setQ] = useState('');
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data) return <Loading page />;
  const all: any[] = data.characters || [];
  const shown = all.filter((p) => !q || p.name.toLowerCase().includes(q.toLowerCase()));
  const COL = ['#6366f1', '#0ea5e9', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#14b8a6', '#ec4899'];
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <H1>Who's who</H1>
      <P muted>{String(data.book || '').split(' — ')[0]}</P>
      {all.length > 6 ? <Field label="Find a character" icon="search" value={q} onChangeText={setQ} /> : null}
      {!all.length ? <Card><P muted>No characters list yet. It comes from the chapter summaries your teachers write.</P></Card> : null}
      {shown.map((p, i) => (
        <Card key={p.name}>
          <View style={{ flexDirection: 'row', gap: 12 }}>
            <View style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: COL[all.indexOf(p) % COL.length], alignItems: 'center', justifyContent: 'center' }}>
              <Text style={{ color: tfg('#fff'), fontWeight: '800', fontSize: 16 }}>{p.name.slice(0, 1).toUpperCase()}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.ink, fontWeight: '700', fontSize: 16 }}>{p.name}</Text>
              <Text style={{ color: C.ink, marginTop: 3, lineHeight: 21 }}>{p.about}</Text>
              {(p.more || []).map((m: any) => (
                <Text key={m.chapter + m.about} style={{ color: C.muted, marginTop: 4, lineHeight: 20 }}>Chapter {m.chapter}: {m.about}</Text>
              ))}
              <Text style={{ color: C.faint, fontSize: 12, marginTop: 6 }}>In chapter{p.chapters.length === 1 ? '' : 's'} {p.chapters.join(', ')}</Text>
            </View>
          </View>
        </Card>
      ))}
    </Screen>
  );
}

// The words they looked up and saved, with a test-yourself mode.
export function NovelWordsScreen() {
  const [rd, setRd] = useState<Reading | null>(null);
  const [book, setBook] = useState('');
  const [test, setTest] = useState(false);
  const [i, setI] = useState(0);
  const [shown, setShown] = useState(false);
  const load = useCallback(async () => {
    const n = await keptGet<any>('/study/novel').catch(() => null);
    if (!n?.title) return;
    setBook(n.title);
    setRd(await getReading(n.title));
    setRd({ ...(await syncReading(n.title)) });
  }, []);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  const words = (rd?.words || []).filter((w) => w.meaning);
  const order = useMemo(() => words.map((_, k) => k).sort((a, b) => ((a * 7919 + 13) % 101) - ((b * 7919 + 13) % 101)), [words.length]);
  if (!rd) return <Loading page />;
  return (
    <Screen>
      <H1>My words</H1>
      <P muted>Words you looked up while reading. Select a word in a chapter and tap Meaning to add more.</P>
      {rd.words.length && words.length ? <Chips items={[['list', `List (${rd.words.length})`], ['test', 'Test myself']]} value={test ? 'test' : 'list'} onChange={(v) => { setTest(v === 'test'); setI(0); setShown(false); }} /> : null}
      {!rd.words.length ? <Card><P muted>No words yet. While reading, press and hold a word you don't know, then tap Meaning and save it.</P></Card> : null}
      {test && words.length ? (() => {
        const w = words[order[i % order.length]] || words[0];
        return (
          <>
            <Pressable onPress={() => setShown(!shown)} accessibilityRole="button" accessibilityLabel={shown ? w.meaning : `${w.word}. Tap to see the meaning`}>
              <Card style={{ minHeight: 170, alignItems: 'center', justifyContent: 'center' }}>
                <Text style={{ color: C.ink, fontSize: 26, fontWeight: '800' }}>{w.word}</Text>
                <Text style={{ color: C.ink, fontSize: 16, textAlign: 'center', marginTop: 10, lineHeight: 23 }}>{shown ? w.meaning : ''}</Text>
                <Text style={{ color: C.faint, fontSize: 12, marginTop: 10 }}>{shown ? `Word ${(i % order.length) + 1} of ${order.length}` : 'Tap to see the meaning'}</Text>
              </Card>
            </Pressable>
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Button title="Back" kind="ghost" onPress={() => { setI((i - 1 + order.length) % order.length); setShown(false); }} style={{ flex: 1 }} />
              <Button title="Next" onPress={() => { setI((i + 1) % order.length); setShown(false); }} style={{ flex: 1 }} />
            </View>
          </>
        );
      })() : rd.words.length ? (
        <Card style={{ paddingVertical: 4 }}>
          {rd.words.map((w) => (
            <Row key={w.word} title={w.word}
              sub={(w.meaning || 'Meaning coming soon: your teacher or the AI will add it')
                + (w.source === 'dict' ? ' · dictionary meaning, a better one will follow' : '') + (w.chapter ? ` · chapter ${w.chapter}` : '')}
              right={<Pressable accessibilityLabel={`Remove ${w.word}`} hitSlop={10} onPress={async () => { await removeWord(book, w.word); setRd({ ...(await getReading(book)) }); }}>
                <Icon name="trash-outline" size={19} color={C.faint} /></Pressable>} />
          ))}
        </Card>
      ) : null}
    </Screen>
  );
}

// Every highlight and note on the novel, for revision.
export function NovelMarksScreen({ navigation }: any) {
  const { baseUrl } = useAuth();
  const [color, setColor] = useState('');
  const { data, error, loading, reload } = useLoad(async () => {
    await flushMarks().catch(() => {});
    const d = await keptGet<any>('/study/novel/marks');
    return { ...d, marks: await marksWithPending(-1, d.marks || []) };
  }, []);
  useFocusEffect(useCallback(() => { reload(); }, []));
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data) return <Loading page />;
  const all: any[] = data.marks || [];
  const shown = all.filter((m) => !color || m.color === color);
  const DOT: Record<string, string> = { key: '#facc15', quote: '#4ade80', char: '#60a5fa', theme: '#f472b6' };
  let last = -1;
  const h = shown.length ? shown.map((m) => {
    let b = '';
    if (m.chapter !== last) { last = m.chapter; b += `<h3 style="font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:#64748b;margin:18px 0 6px">Chapter ${m.chapter}</h3>`; }
    return b + `<div style="border:1px solid #e2e8f0;border-left:5px solid ${DOT[m.color] || '#facc15'};border-radius:12px;padding:10px 12px;margin:8px 0">`
      + `<div style="color:#64748b;font-size:12px">${esc(MARK_COLORS[m.color] || '')}${m.view === 'summary' ? ' · in the summary' : ''}</div>`
      + `<div style="font-family:Georgia,serif;font-style:italic;line-height:1.55">“${esc(m.quote)}”</div>`
      + (m.note ? `<div style="margin-top:6px;color:#334155">${esc(m.note)}</div>` : '') + '</div>';
  }).join('') : `<p style="color:#64748b">${all.length ? 'None in this colour yet.' : 'No highlights yet. Open a chapter, press and hold to select some text, then pick a colour: a key point, a quote to remember, a character, or a theme or lesson. Add a note to say why it matters for the exam. They all come together here for revision.'}</p>`;
  const counts = (k: string) => all.filter((m) => m.color === k).length;
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View style={{ padding: 8 }}>
        <Chips items={[['', `All (${all.length})`], ...Object.keys(MARK_COLORS).map((k) => [k, `${MARK_COLORS[k]} (${counts(k)})`] as [string, string])]} value={color} onChange={setColor} />
      </View>
      {data._kept_at ? <View style={{ paddingHorizontal: 12 }}><P muted>Offline — showing what was saved on this phone.</P></View> : null}
      <WebDoc base={baseUrl} body={h} />
    </View>
  );
}

// A plan block: its lesson note first when it has one not yet read, else the questions.
export function openPlanBlock(navigation: any, b: any) {
  if (b.kind === 'rest' || b.kind === 'exam') return;
  if (b.kind === 'paper') navigation.navigate('PaperHome');
  else if (b.kind === 'review') navigation.navigate('Cards');
  else if (b.read_first) navigation.navigate('TopicNotes', { subjectId: b.subject_id, topic: b.topic, n: b.n || b.need });
  else navigation.navigate('Practice', { subjectId: b.subject_id, title: b.topic || b.subject, mode: 'practice',
    query: `mode=practice&pick=all&n=${b.n || 10}${b.topic ? '&topic=' + encodeURIComponent(b.topic) : ''}` });
}

// ---- topic notes and repeated questions --------------------------------------
const NOTE_SIZES = [85, 100, 115, 130, 150];   // same as utils/note_places.py SIZES
const NOTE_SIZE_KEY = 'note_size';
// opened from a question they got wrong: scroll to the marked line (again once maths has taken its space)
const TO_HERE_JS = `<script>(function(){var moved=false,j=false;window.addEventListener('scroll',function(){if(!j)moved=true},{passive:true});
function go(){var e=document.getElementById('tn-here');if(!e||moved)return;j=true;window.scrollTo(0,window.scrollY+e.getBoundingClientRect().top-24);setTimeout(function(){j=false},100)}
go();setTimeout(go,400);setTimeout(go,1200);setTimeout(go,2500)})();</script>`;
export function TopicNotesScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  // q: a question they got wrong; the notes open at the line that answers it
  const { subjectId, topic, n, q: wrongQ } = route.params;
  const { data, error, loading, reload } = useLoad(async () => {
    const path = `/study/subjects/${subjectId}/notes?topic=${encodeURIComponent(topic)}${wrongQ ? `&q=${Number(wrongQ)}` : ''}`;
    try { return await keptGet<any>(path); } catch (e: any) {
      // offline and never opened: make it from the subject saved on this phone
      const local = e?.code === 'offline' ? await notesFromPack(subjectId, topic) : null;
      if (local) return local;
      throw e;
    }
  }, [subjectId, topic, wrongQ]);
  const [tab, setTab] = useState<'notes' | 'tricks' | 'fast' | 'past'>('notes');
  // text size (A− / A+ in the header): one setting for every topic, kept on the school's server
  // (so the website and other phones match) and on this phone for offline reading
  const [size, setSize] = useState<number | null>(null);
  const [keptSize, setKeptSize] = useState<number | null>(null);
  useEffect(() => { vault.get<number>(NOTE_SIZE_KEY).then((v) => { if (typeof v === 'number') setKeptSize(v); }).catch(() => {}); }, []);
  const fresh: number | null = data && !data._kept_at && !data.from_phone && NOTE_SIZES.includes(data.size) ? data.size : null;
  useEffect(() => { if (fresh) vault.set(NOTE_SIZE_KEY, fresh).catch(() => {}); }, [fresh]);
  const fs: number = size ?? fresh ?? keptSize ?? (data && NOTE_SIZES.includes(data.size) ? data.size : 100);
  const bump = (d: number) => {
    const i = NOTE_SIZES.indexOf(fs) + d;
    if (i < 0 || i >= NOTE_SIZES.length) return;
    const v = NOTE_SIZES[i];
    setSize(v);
    vault.set(NOTE_SIZE_KEY, v).catch(() => {});
    api.post('/study/notes/size', { size: v }).catch(() => {});
  };
  useEffect(() => {
    const at = NOTE_SIZES.indexOf(fs);
    const btn = (d: number, label: string, big: boolean, off: boolean) => (
      <Pressable onPress={() => bump(d)} disabled={off} accessibilityRole="button" accessibilityLabel={label} hitSlop={6}
        style={{ paddingHorizontal: 8, paddingVertical: 4, opacity: off ? 0.35 : 1 }}>
        <Text style={{ fontWeight: '800', fontSize: big ? 17 : 13, color: C.ink }}>{big ? 'A+' : 'A−'}</Text>
      </Pressable>
    );
    navigation.setOptions({ headerRight: () => (
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        {btn(-1, 'Smaller text', false, at <= 0)}{btn(1, 'Bigger text', true, at >= NOTE_SIZES.length - 1)}
      </View>
    ) });
  }, [fs, navigation]);
  // where they stopped last time (website or another phone): open that tab, then that paragraph
  const place = useRef<any>(undefined);
  const [top, setTop] = useState(0);
  const [resumed, setResumed] = useState<string | null>(null);
  // "Explain this": the line the student highlighted, and the AI's explanation of it
  const [sel, setSel] = useState<{ text: string; context: string } | null>(null);
  const [xp, setXp] = useState<{ text: string; html?: string; msg?: string } | null>(null);
  const explain = async () => {
    if (!sel) return;
    const p = sel;
    setXp({ text: p.text });
    try {
      const r = await api.post(`/study/subjects/${subjectId}/notes/explain`, { topic, text: p.text, context: p.context });
      setXp({ text: p.text, html: r.status === 'ok' ? r.html + (r.saved ? '<p style="color:#4f46e5;font-weight:700">💡 Kept in your notes, under this line.</p>' : '') : undefined,
        msg: r.status === 'ok' ? undefined : r.message });
    } catch (e: any) { setXp({ text: p.text, msg: e?.code === 'offline' ? 'You are offline. Explanations need the internet.' : (e?.message || 'Could not explain that.') }); }
  };
  if (data && place.current === undefined) {
    place.current = data.place || null;
    const t = data.place ? (data.place.tab === 'lesson' ? 'notes' : data.place.tab) : null;
    if (t && t !== tab) setTab(t);
    if (data.place) setResumed(data.place.label || '');
  }
  useEffect(() => {                                       // the "picked up" bar goes after a few seconds
    if (resumed === null) return;
    const id = setTimeout(() => setResumed(null), 9000);
    return () => clearTimeout(id);
  }, [resumed]);
  const onPlace = (m: any) => {
    if (m?.type === 'unsave' && m.id) { api.post(`/study/subjects/${subjectId}/notes/unsave`, { id: Number(m.id) }).catch(() => {}); return; }
    if (m?.type === 'sel') { setSel(m.text && m.text.length >= 3 ? { text: String(m.text).slice(0, 1200), context: String(m.context || '').slice(0, 1500) } : null); return; }
    if (m?.type !== 'place') return;
    place.current = { ...m, tab: m.tab };
    api.post(`/study/subjects/${subjectId}/notes/place`, { ...m, topic }).catch(() => {});
  };
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data) return <Loading page />;
  // a note may carry "Easy ways to remember" after the marker: its own tab
  const [full, tricksRaw] = String(data.lesson || '').split('<!--tn-tricks-->');
  const tricks = (tricksRaw || '').replace(/^\s*<h3 class="tn-tricks-h">[^]*?<\/h3>/, '');
  const tabs: [typeof tab, string, string][] = [];
  if (full) tabs.push(['notes', tricks ? 'Full notes' : 'Lesson', 'book-outline']);
  if (tricks) tabs.push(['tricks', 'Easy to remember', 'bulb-outline']);
  // Maths, Physics, Chemistry: competition-style shortcuts in their own tab
  const fast = String(data.shortcuts || '');
  if (fast && tabs.length) tabs.push(['fast', 'Shortcuts', 'flash-outline']);
  if (tabs.length) tabs.push(['past', tabs.length > 2 ? 'Past Qs' : 'Past questions', 'list-outline']);
  const cur = tabs.some((t) => t[0] === tab) ? tab : tabs.length ? tabs[0][0] : 'past';
  let h = '';
  if (cur === 'notes') h = `<div class="passage" style="font-size:${(16 * fs / 100).toFixed(1)}px">${full}</div>`;
  if (cur === 'tricks') h = `<p style="background:#faf5ff;color:#6b21a8;border-radius:12px;padding:9px 12px;font-weight:600">🧠 Easy ways to remember ${esc(topic)}: short rules and memory tricks.</p><div class="passage" style="font-size:${(16 * fs / 100).toFixed(1)}px">${tricks}</div>`;
  if (cur === 'fast') h = `<p style="background:#fff7ed;color:#9a3412;border-radius:12px;padding:9px 12px;font-weight:600">⚡ Exam shortcuts for ${esc(topic)}: the fastest way to each answer, as if you were in a competition.</p><div class="passage" style="font-size:${(16 * fs / 100).toFixed(1)}px">${fast}</div>`;
  if (cur === 'past') h += `<h3>What JAMB asked (${data.total} past question${data.total === 1 ? '' : 's'})</h3>` + data.facts.map((f: any) => `<div class="review-item"><div class="qnum">${esc([f.body, f.year].filter(Boolean).join(' '))}</div>${f.html}`
    + (f.image ? `<p><img src="${esc(f.image)}"></p>` : '')
    + `<div class="extra"><b>Answer (${esc(f.letter)}):</b> ${f.answer}${f.why ? '<br>' + formatSteps(f.why) : ''}</div></div>`).join('')
    + (data.facts.length ? '' : '<p style="color:#64748b">No past questions on this topic yet.</p>');
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      {data.steps ? (
        <Pressable onPress={() => navigation.replace('TopicSteps', { subjectId, topic })} accessibilityRole="button"
          accessibilityLabel={`Learn ${topic} in small steps`}
          style={({ pressed }) => [{ margin: 10, marginBottom: 0, borderRadius: 16, padding: 12, backgroundColor: tbg('#6d28d9'), flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.85 }]}>
          <View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: 'rgba(255,255,255,0.18)', alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="footsteps" size={20} color="#fff" />
          </View>
          <View style={{ flex: 1, marginLeft: 10 }}>
            <Text style={{ color: tfg('#fff'), fontWeight: '800', fontSize: 14.5 }}>
              {data.steps.mastered ? 'Mastered! Practise again in steps' : data.steps.done ? 'Carry on learning in steps' : 'Too much at once? Learn it in small steps'}</Text>
            <Text style={{ color: 'rgba(255,255,255,0.9)', fontSize: 12, marginTop: 2 }}>
              Each step, then real JAMB/WAEC questions on just that step · {data.steps.done} of {data.steps.total} done</Text>
          </View>
          <Icon name="arrow-forward" size={18} color="#fff" />
        </Pressable>
      ) : null}
      {tabs.length ? (
        <View style={{ flexDirection: 'row', gap: 4, margin: 10, marginBottom: 2, padding: 4, borderRadius: 14, backgroundColor: tbg('#e2e8f0') }}>
          {tabs.map(([k, label, icon]) => (
            <Pressable key={k} onPress={() => setTab(k)} accessibilityRole="tab" accessibilityState={{ selected: cur === k }}
              style={{ flex: 1, minHeight: 40, borderRadius: 11, alignItems: 'center', justifyContent: 'center', flexDirection: 'row', gap: 4, paddingHorizontal: 4,
                backgroundColor: tbg(cur === k ? '#fff' : 'transparent') }}>
              <Icon name={icon as any} size={15} color={tfg(cur === k ? (k === 'tricks' ? '#9333ea' : k === 'fast' ? '#ea580c' : C.brand) : C.muted)} />
              <Text numberOfLines={2} style={{ fontSize: tabs.length > 3 ? 11.5 : 12.5, fontWeight: '800', textAlign: 'center', color: tfg(cur === k ? '#0f172a' : C.muted), flexShrink: 1 }}>{label}</Text>
            </Pressable>
          ))}
        </View>
      ) : null}
      {resumed !== null ? (
        <Pressable onPress={() => { place.current = null; setResumed(null); api.post(`/study/subjects/${subjectId}/notes/place`, { topic, tab: 'lesson', block: 0, frac: 0, pct: 0 }).catch(() => {}); setTop((n) => n + 1); }}
          accessibilityRole="button" accessibilityLabel="Start from the top"
          style={{ marginHorizontal: 10, marginTop: 8, borderRadius: 12, paddingVertical: 8, paddingHorizontal: 12, backgroundColor: tbg('#1e1b4b'), flexDirection: 'row', alignItems: 'center', gap: 8 }}>
          <Icon name="bookmark" size={15} color="#fff" />
          <View style={{ flex: 1 }}>
            <Text style={{ color: tfg('#fff'), fontSize: 12.5 }}>Picked up where you stopped</Text>
            {resumed ? <Text numberOfLines={1} style={{ color: tfg('#fff'), opacity: 0.8, fontSize: 11.5 }}>{resumed}</Text> : null}
          </View>
          <Text style={{ color: tfg('#fff'), fontSize: 12.5, fontWeight: '800' }}>Start from the top</Text>
        </Pressable>
      ) : null}
      <WebDoc key={`${cur}-${top}`} base={baseUrl} onMessage={onPlace} selectable
        body={(data.ai_explain && cur !== 'past' ? `<div style="-webkit-user-select:text;user-select:text">${h}</div>` : h)
          + notePlaceJs(cur === 'notes' ? 'lesson' : cur, place.current) + (data.ai_explain && cur !== 'past' ? NOTE_SELECT_JS : '')
          + (cur === 'notes' ? QUICK_CHECK_JS : '') + (cur === 'notes' && data.jump ? TO_HERE_JS : '')} />
      {data.ai_explain && !sel && cur !== 'past' ? (
        <Text style={{ marginHorizontal: 12, marginTop: 6, color: C.faint, fontSize: 12.5 }}>✨ Press and hold a line to highlight it, or tap a formula, then tap “Explain this”.</Text>
      ) : null}
      {data.ai_explain && sel && cur !== 'past' ? (
        <Pressable onPress={explain} accessibilityRole="button" accessibilityLabel="Explain the highlighted text"
          style={({ pressed }) => [{ marginHorizontal: 10, marginTop: 6, borderRadius: 14, paddingVertical: 10, paddingHorizontal: 14, backgroundColor: tbg('#4f46e5'), flexDirection: 'row', alignItems: 'center', gap: 8 }, pressed && { opacity: 0.85 }]}>
          <Icon name="sparkles" size={18} color="#fff" />
          <View style={{ flex: 1 }}>
            <Text style={{ color: tfg('#fff'), fontWeight: '800', fontSize: 14.5 }}>Explain this</Text>
            <Text numberOfLines={1} style={{ color: tfg('#fff'), opacity: 0.85, fontSize: 12 }}>“{sel.text}”</Text>
          </View>
          <Icon name="arrow-forward" size={18} color="#fff" />
        </Pressable>
      ) : null}
      <Modal visible={!!xp} transparent animationType="slide" onRequestClose={() => setXp(null)}>
        <View style={{ flex: 1, backgroundColor: 'rgba(0,0,0,.4)', justifyContent: 'flex-end' }}>
          <View style={{ backgroundColor: tbg('#fff'), borderTopLeftRadius: 18, borderTopRightRadius: 18, height: '85%', overflow: 'hidden' }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', padding: 14, borderBottomWidth: 1, borderBottomColor: C.line }}>
              <Text style={{ flex: 1, fontWeight: '800', fontSize: 16, color: C.ink }}>✨ Explained</Text>
              <Pressable onPress={() => setXp(null)} accessibilityRole="button" accessibilityLabel="Close" hitSlop={10}>
                <Icon name="close" size={24} color={C.muted} />
              </Pressable>
            </View>
            {xp ? <WebDoc base={baseUrl} selectable body={explainHtml(xp)} /> : null}
          </View>
        </View>
      </Modal>
      <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title={n ? `Start the ${n} questions` : 'Practise this topic'} onPress={async () => {
          // offline: practise from the subject saved on this phone
          if ((data._kept_at || data.from_phone) && (await subjectList()).some((x) => x.id === subjectId)) {
            navigation.navigate('Practice', { local: { sid: subjectId, set: 'topic', topic, n: n || 20 }, title: topic });
            return;
          }
          navigation.navigate('Practice', {
            subjectId, title: topic, mode: 'practice', query: `mode=practice&pick=all&n=${n || 20}&topic=${encodeURIComponent(topic)}`,
          });
        }} />
      </View>
    </View>
  );
}

function explainHtml(x: { text: string; html?: string; msg?: string }) {
  const quote = `<blockquote style="margin:0 0 12px;padding:9px 12px;border-left:4px solid #6366f1;background:rgba(99,102,241,.1);border-radius:8px">${esc(x.text.length > 300 ? x.text.slice(0, 300) + '…' : x.text)}</blockquote>`;
  if (x.html) return quote + `<div class="passage" style="font-size:16px">${x.html}</div><p style="opacity:.65;font-size:13px;margin-top:16px">Explained by AI from your notes. If something looks wrong, ask your teacher.</p>`;
  if (x.msg) return quote + `<p>${esc(x.msg)}</p>`;
  return quote + '<p style="opacity:.75">Explaining… this can take up to a minute.</p>';
}

// ---- Learn in steps ----------------------------------------------------------
// A topic's notes one small step at a time; after each step, real past
// questions on just that step. Getting most of a round right opens the next.
export function TopicStepsScreen({ route, navigation }: any) {
  const { subjectId, topic } = route.params;
  const { data, error, loading, reload } = useLoad<any>(
    () => api.get(`/study/subjects/${subjectId}/steps?topic=${encodeURIComponent(topic)}`), [subjectId, topic]);
  const first = useRef(true);
  useFocusEffect(useCallback(() => { if (first.current) { first.current = false; return; } reload(); }, [reload]));
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (!data) return <Loading page />;
  const pct = Math.round((100 * data.done) / data.total);
  const open = (s: any) => navigation.navigate('TopicStep', { subjectId, topic, step: s, finalKey: data.final_key });
  const test = (s: any) => navigation.navigate('Practice', stepPractice(subjectId, topic, s, data.final_key));
  return (
    <Screen>
      {data.mastered ? (
        <Card style={{ backgroundColor: tbg('#059669') }}>
          <Text style={{ color: tfg('#fff'), fontWeight: '800', fontSize: 17 }}>🎉 You've mastered {topic}!</Text>
          <Text style={{ color: tfg('#ecfdf5'), marginTop: 4 }}>Come back in a few days and do the last step again to keep it fresh.</Text>
        </Card>
      ) : null}
      <Card>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'baseline' }}>
          <Text style={{ fontWeight: '800', color: C.ink, fontSize: 16 }}>{data.done} of {data.total} steps mastered</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>{data.questions} real questions</Text>
        </View>
        <View style={{ height: 10, borderRadius: 999, backgroundColor: tbg('#ede9fe'), marginTop: 10, overflow: 'hidden' }}>
          <View style={{ width: `${pct}%`, height: '100%', borderRadius: 999, backgroundColor: tbg('#7c3aed') }} />
        </View>
        <P muted style={{ marginTop: 10, fontSize: 13.5 }}>
          Read one small step, then answer real JAMB/WAEC questions on just that step. Each round is {data.master_of} questions (all of them when a step has fewer): most are fresh and count, and about 3 are review questions you have answered twice before, which are practice only. Get {data.master_right} of your last {data.master_of} counting answers right and the next step opens. Missed ones come back until you get them.</P>
      </Card>
      {data.steps.map((s: any) => {
        const fin = s.key === data.final_key;
        const cur = s.key === data.current;
        const locked = s.state === 'locked';
        const sub = s.state === 'done' ? `Mastered · ${s.right} of your last ${s.of} right`
          : locked ? 'Opens when you master the step above'
          : !s.n ? 'No past questions on this step yet'
          : s.tried && s.of ? (s.of < s.need ? `You answered ${s.of} of ${s.need}, ${s.right} right. Finish a round: you need ${s.want} of ${s.need}.` : `Last round: ${s.right} of ${s.of} right. You need ${s.want}.`)
          : fin ? `${s.need || Math.min(20, s.n)} mixed questions from every step` : `${s.n} real past question${s.n === 1 ? '' : 's'} on this step`;
        return (
          <Pressable key={s.key} accessibilityRole="button" accessibilityLabel={`${fin ? '' : `Step ${s.num}: `}${s.title}. ${sub}`}
            onPress={() => locked ? (s.n ? confirm('Test out of this step?', 'Answer its questions now. Get most of them right and it counts as mastered.', 'Test me').then((ok) => ok && test(s)) : null) : open(s)}
            style={({ pressed }) => [{ backgroundColor: tbg('#fff'), borderRadius: 18, padding: 14, marginBottom: 10, flexDirection: 'row', alignItems: 'center',
              borderWidth: 2, borderColor: tbd(cur ? '#a78bfa' : 'transparent'), opacity: locked ? 0.7 : 1 }, pressed && { opacity: 0.85 }]}>
            <View style={{ width: 40, height: 40, borderRadius: 20, alignItems: 'center', justifyContent: 'center',
              backgroundColor: tbg(s.state === 'done' ? '#10b981' : cur || s.state === 'read' ? '#7c3aed' : '#f1f5f9') }}>
              {s.state === 'done' ? <Icon name="checkmark" size={22} color="#fff" />
                : locked ? <Icon name="lock-closed" size={17} color="#64748b" />
                : fin ? <Icon name="flag" size={18} color={tfg(cur ? '#fff' : '#64748b')} />
                : <Text style={{ fontWeight: '800', color: tfg(cur || s.state === 'read' ? '#fff' : '#475569') }}>{s.num}</Text>}
            </View>
            <View style={{ flex: 1, marginLeft: 12 }}>
              <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15, lineHeight: 20 }}>{fin ? '' : `Step ${s.num}: `}{s.title}</Text>
              <Text style={{ color: tfg(s.tried && s.state === 'open' ? '#b45309' : C.muted), fontSize: 12.5, marginTop: 2 }}>{sub}</Text>
            </View>
            <Icon name={locked ? 'lock-closed-outline' : 'chevron-forward'} size={18} color="#94a3b8" />
          </Pressable>
        );
      })}
      {loading ? <P muted style={{ textAlign: 'center' }}>Updating…</P> : null}
      <Button title="Back to study" icon="home-outline" kind="ghost" onPress={() => navigation.navigate('Main', { screen: 'Study' })} />
    </Screen>
  );
}

function stepPractice(subjectId: number, topic: string, s: any, finalKey: string) {
  const fin = s.key === finalKey;
  return {
    subjectId, mode: 'practice', title: fin ? `${topic} · ${s.title}` : `${topic} · Step ${s.num}`,
    query: `mode=practice&topic=${encodeURIComponent(topic)}&step=${encodeURIComponent(s.key)}`,
    stepBack: { subjectId, topic },
  };
}

export function TopicStepScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const { subjectId, topic, step: s, finalKey } = route.params;
  const fin = s.key === finalKey;
  let h = s.html || (fin ? '<p>Questions from every step, mixed up, like in the real exam.</p>' : '');
  if (!s.n) h += '<p style="background:#f8fafc;color:#475569;border-radius:10px;padding:8px 12px">No past questions match this step yet. Read it, then go on to the next step.</p>';
  if (s.n && s.tried && s.of && s.state !== 'done')
    h = `<p style="background:#fff7ed;color:#9a3412;border-radius:10px;padding:8px 12px">${s.of < s.need ? `You answered ${s.of} of ${s.need}, ${s.right} right. You need ${s.want} of ${s.need}.` : `Last round: ${s.right} of ${s.of} right. You need ${s.want}.`} Read the step again, then try again.</p>` + h;
  const count = s.need || Math.min(10, s.n);
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <WebDoc base={baseUrl} body={`<div class="passage" style="font-size:16px">${h}</div>`} />
      <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
        {s.n ? <Button title={s.state === 'done' ? 'Practise this step again' : `Answer ${count} real question${count === 1 ? '' : 's'} on ${fin ? 'everything' : 'this step'}`}
          icon={s.state === 'done' ? 'refresh' : 'play'} onPress={() => navigation.navigate('Practice', stepPractice(subjectId, topic, s, finalKey))} />
          : <Button title="Back to my steps" icon="footsteps-outline" kind="ghost" onPress={() => navigation.goBack()} />}
      </View>
    </View>
  );
}

export function RepeatsScreen({ route }: any) {
  const { baseUrl } = useAuth();
  const { subjectId } = route.params;
  const [page, setPage] = useState(1);
  const { data, error, loading, reload } = useSavedLoad<any>(`/study/subjects/${subjectId}/repeats?page=${page}`);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading && !data) return <Loading page />;
  if (!data.groups.length) return <Screen><Card><P muted>No repeated questions found in {data.subject} yet.</P></Card></Screen>;
  const h = data.groups.map((g: any) => {
    const m = g.main;
    const ans = m.theory ? (m.model ? `<b>Model answer:</b> ${m.model}` : '') : (m.answer ? `<b>Answer (${esc(m.answer.letter)}):</b> ${m.answer.html}` : '');
    return `<div class="review-item"><div class="qnum">Asked ${g.count}× · ${esc(g.papers.join(', '))}${g.topic ? ' · ' + esc(g.topic) : ''}</div>${m.html}`
      + (m.image ? `<p><img src="${esc(m.image)}"></p>` : '') + (ans ? `<div class="extra">${ans}</div>` : '') + '</div>';
  }).join('');
  const pages = Math.ceil(data.total / data.per);
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <WebDoc base={baseUrl} body={`<p style="color:#64748b">Questions JAMB asked more than once — learn these first.</p>${h}`} />
      {pages > 1 ? (
        <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line, alignItems: 'center' }}>
          <Button title="" label="Back" icon="chevron-back" kind="ghost" disabled={page <= 1} onPress={() => setPage(page - 1)} style={{ width: 56 }} />
          <Text style={{ flex: 1, textAlign: 'center', color: C.muted }}>Page {page} of {pages}</Text>
          <Button title="" label="Next" icon="chevron-forward" kind="ghost" disabled={page >= pages} onPress={() => setPage(page + 1)} style={{ width: 56 }} />
        </View>
      ) : null}
    </View>
  );
}

// ---- the final month before JAMB -------------------------------------------------
/** "JAMB revision: 18 of 40 topics revised" — shown in the last 30 days. */
export function FinalMonthCard({ fm, onPress }: { fm: any; onPress?: () => void }) {
  if (!fm || !fm.studied) return null;
  const col = fm.left ? C.warn : C.good;
  return (
    <Pressable onPress={onPress}>
      <Card style={{ marginBottom: 12, borderLeftWidth: 4, borderLeftColor: col }}>
        <H2>JAMB revision: {fm.revised} of {fm.studied} topics revised</H2>
        <View style={{ height: 8, backgroundColor: C.soft, borderRadius: 4, marginVertical: 6 }}>
          <View style={{ height: 8, width: `${fm.pct}%`, backgroundColor: col, borderRadius: 4 }} />
        </View>
        <P muted style={{ fontSize: 13 }}>{fm.left
          ? `${fm.days_left} day${fm.days_left === 1 ? '' : 's'} to JAMB · ${fm.left} topic${fm.left === 1 ? '' : 's'} still to revise, in your plan most-forgotten first. Next: ${fm.next.map((t: any) => t.topic).join(' · ')}`
          : "Every topic you've studied has been revised this month. Keep the papers going and rest the day before JAMB."}</P>
      </Card>
    </Pressable>
  );
}

// ---- due for revision + the weekend review -----------------------------------------
const reviseWhen = (t: any) => t.status === 'due'
  ? (t.days_left === 0 ? 'Due today' : `Due ${-t.days_left} day${t.days_left === -1 ? '' : 's'} ago`)
  : t.status === 'soon' ? 'Tomorrow' : `In ${t.days_left} days`;

/** Every topic the student has studied, when each is due for revision, and
 *  this week's weekend review. Tapping a topic starts 15 questions on it. */
export function ReviseScreen({ navigation }: any) {
  const { data, error, loading, reload } = useSavedLoad<any>('/study/revise');
  const first = useRef(true);
  useFocusEffect(useCallback(() => { if (first.current) { first.current = false; return; } reload(); }, [reload]));
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading && !data) return <Loading page />;
  const rv = data.review || {};
  const due = data.topics.filter((t: any) => t.status === 'due');
  const later = data.topics.filter((t: any) => t.status !== 'due');
  const open = (t: any) => navigation.navigate('Practice', { subjectId: t.subject_id, title: t.topic, mode: 'practice',
    query: `mode=practice&pick=all&n=15&topic=${encodeURIComponent(t.topic)}` });
  const row = (t: any) => (
    <Row key={t.subject_id + '|' + t.topic} icon="git-branch-outline"
      tint={t.status === 'due' ? 'rose' : t.status === 'soon' ? 'amber' : 'green'} title={t.topic}
      sub={`${t.subject} · last studied ${t.last}${t.accuracy != null ? ` · ${t.accuracy}% right` : ''} · memory ${t.memory}%`}
      right={<Pill text={reviseWhen(t)} tint={t.status === 'due' ? 'rose' : t.status === 'soon' ? 'amber' : 'green'} />}
      onPress={() => open(t)} />
  );
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Card style={{ marginBottom: 12 }}>
        {rv.open ? (rv.done ? <P>Weekend review done ✓ — {rv.correct ?? 0} of {rv.total} correct.</P> : (rv.topics || rv.due) ? (
          <>
            <P>Your weekend review is ready: {rv.topics} topic{rv.topics === 1 ? '' : 's'} from this week{rv.due ? ` and ${rv.due} older topic${rv.due === 1 ? '' : 's'} due` : ''}.</P>
            <Button title="Start the weekend review" icon="refresh" style={{ marginTop: 10 }}
              onPress={() => navigation.navigate('Practice', { source: '/study/review', doneUrl: '/study/review/done', title: 'Weekend review' })} />
          </>
        ) : <P muted>Nothing to review this weekend yet.</P>) : (
          <P muted>Weekend review opens on Saturday.{rv.topics ? ` So far this week: ${rv.topics} topic${rv.topics === 1 ? '' : 's'}.` : ''} Every topic you practise this week goes into it, with the questions you missed.</P>
        )}
      </Card>
      <FinalMonthCard fm={data.final_month} />
      {!data.topics.length ? <Card><P muted>Practise a few topics first ({data.studied_min || 5} questions or more on a topic). Each topic you study shows here, with the day it's due for revision, so you don't forget what you've learnt before JAMB.</P></Card> : null}
      {due.length ? <><Section title={`Revise now · ${due.length}`} /><Group>{due.map(row)}</Group></> : null}
      {later.length ? <><Section title="Coming up" /><Group>{later.map(row)}</Group></> : null}
      {(data.not_learnt || []).length ? (
        <>
          <Section title="Not learnt yet" />
          <P muted style={{ fontSize: 13, marginBottom: 8 }}>Topics you've only met in practice papers, the Daily mix or challenges, or practised just a little. Learn them first: after {data.studied_min || 5} questions on a topic in practice, it moves up to revision.</P>
          <Group>{data.not_learnt.map((t: any) => (
            <Row key={'n' + t.subject_id + '|' + t.topic} icon="book-outline" tint="slate" title={t.topic}
              sub={`${t.subject} · ${t.tried} met${t.wrong ? `, ${t.wrong} missed` : ''}${t.on_purpose ? ` · ${t.need} more to go` : ''}`}
              right={<Pill text="Start" tint="slate" />} onPress={() => open(t)} />
          ))}</Group>
          {data.not_learnt_total > data.not_learnt.length ? <P muted style={{ fontSize: 12.5, marginTop: 6 }}>And {data.not_learnt_total - data.not_learnt.length} more.</P> : null}
        </>
      ) : null}
      <P muted style={{ marginTop: 14, fontSize: 13 }}>
        A topic shows here once you've answered {data.studied_min || 5} questions on it in practice, quizzes, drills or Learn in steps; a question or two in a paper or the Daily mix doesn't count as learning it. Each topic then comes back after a gap. Revise it well (60% or more right) and the gap grows: {(data.gaps || []).join(', ')} days. Do poorly and it comes back sooner. When your school has set the JAMB date, every topic you studied earlier comes back once in the last two weeks.
      </P>
    </Screen>
  );
}

// ---- questions I reported --------------------------------------------------------
const REP_STATUS: Record<string, string> = { fixed: 'Fixed', open: 'Being checked', dismissed: 'Checked: no change needed' };

export function MyReportsScreen({ navigation, route }: any) {
  const qid = Number(route?.params?.qid) || 0;     // from a "your question was fixed" notification
  const { baseUrl } = useAuth();
  const { data, error, loading, reload } = useSavedLoad<any>('/study/reports');
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading && !data) return <Loading page />;
  if (!data.items.length) return <Screen><Card><P muted>You haven't reported any questions lately. If a question looks wrong while you practise, tap Report on it.</P></Card></Screen>;
  const items = qid ? [...data.items].sort((a: any, b: any) => (b.question_id === qid ? 1 : 0) - (a.question_id === qid ? 1 : 0)) : data.items;
  const mine = qid ? items.find((x: any) => x.question_id === qid) : null;
  const h = items.map((x: any, i: number) => {
    const q = x.q || {};
    let b = (mine && i === 0 ? '<h3 style="margin:4px 0 8px">The question you reported</h3>' : '')
      + (mine && i === 1 ? '<h3 style="margin:18px 0 8px">Your other reported questions</h3>' : '')
      + `<div class="review-item"${mine && i === 0 ? ' style="border:2px solid #16a34a"' : ''}><div class="qnum">${esc(REP_STATUS[x.status] || x.status)}${x.new ? ' · New' : ''}</div>`
      + `<p style="color:#64748b;font-size:13px;margin:0 0 8px">You reported: ${esc(x.reason)} · ${esc(x.reported)}${x.resolved && x.status !== 'open' ? ` · ${x.status === 'fixed' ? 'fixed' : 'checked'} ${esc(x.resolved)}` : ''}</p>`;
    if (q.passage) b += `<div class="passage"><b>${esc(q.passage.title || '')}</b><br>${q.passage.html}</div>`;
    b += `<div class="q">${q.html || ''}</div>` + (q.image ? `<p><img src="${esc(q.image)}"></p>` : '');
    if (x.status === 'open') b += '<p style="color:#64748b">Your teacher hasn\'t looked at it yet. You\'ll get a notice when it\'s done.</p>';
    else if (q.theory) b += q.answer ? `<div class="extra"><b>Model answer:</b><br>${q.answer}</div>` : '';
    else {
      b += '<div class="locked">' + (q.options || []).map((o: any) => `<div class="opt${o[0] === q.correct ? ' right' : ''}"><span class="l">${esc(o[0])}</span><span class="t">${o[1]}</span></div>`).join('') + '</div>';
      if (q.explain) b += `<div class="extra"><b>Why:</b> ${formatSteps(q.explain)}</div>`;
    }
    if (x.note) b += `<p style="color:#64748b;font-size:13px">Your note: “${esc(x.note)}”</p>`;
    return b + '</div>';
  }).join('');
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <WebDoc base={baseUrl} body={(data.fixed ? '<p style="color:#64748b">Thanks for flagging these. Here they are as they are now, with the right answer.</p>' : '') + h} />
      {mine && mine.status === 'fixed' && !(mine.q && mine.q.theory) ? (
        <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
          <Button title="Answer this question" icon="play" onPress={() => navigation.navigate('Practice', { source: '/study/reports/practice?qid=' + qid, title: 'The question you reported' })} />
        </View>
      ) : data.items.some((x: any) => x.status === 'fixed' && !(x.q && x.q.theory)) ? (
        <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
          <Button title="Answer the fixed ones" icon="play" onPress={() => navigation.navigate('Practice', { source: '/study/reports/practice', title: 'Questions you reported' })} />
        </View>
      ) : null}
    </View>
  );
}

// ---- the weekly plan ------------------------------------------------------------
const DAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

export function PlanScreen({ navigation }: any) {
  const { data, error, loading, reload, setData } = useSavedLoad<any>('/study/plan');
  useFocusEffect(React.useCallback(() => { reload(); }, [reload]));
  const [busy, setBusy] = useState(false);
  if (loading && !data) return <Loading page />;
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const open = (b: any) => openPlanBlock(navigation, b);
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Card>
        {data.phase ? <Text style={{ color: C.brand, fontWeight: '800', fontSize: 12, letterSpacing: 0.5, marginBottom: 2 }}>{data.phase.label.toUpperCase()}</Text> : null}
        <H2>This week: {data.done} of {data.total} done</H2>
        <View style={{ height: 8, backgroundColor: C.soft, borderRadius: 4 }}>
          <View style={{ height: 8, width: `${data.total ? Math.round(100 * data.done / data.total) : 0}%`, backgroundColor: C.brand, borderRadius: 4 }} />
        </View>
        {data.countdown ? <P muted style={{ marginTop: 8 }}>{data.countdown.days} day{data.countdown.days === 1 ? '' : 's'} to JAMB{data.phase ? ' · ' + data.phase.about : ''}</P>
          : <P muted style={{ marginTop: 8 }}>When your school sets the JAMB date, your plan will count down to it.</P>}
        {data.catchup ? <P style={{ marginTop: 6, color: C.warn }}>{data.catchup} block{data.catchup === 1 ? '' : 's'} you missed last week {data.catchup === 1 ? 'is' : 'are'} at the start of this week.</P> : null}
        {data.focus?.length > 1 ? <P muted style={{ marginTop: 6 }}>This week: {data.focus.map((f: any) => `${f.subject} ×${f.blocks}`).join(' · ')} — weaker subjects get more days.</P> : null}
        {!data.has_subjects ? <P muted style={{ marginTop: 8 }}>Your JAMB subjects aren't recorded yet. Ask your school to add them, and your plan will be made from just those subjects.</P> : null}
      </Card>
      <FinalMonthCard fm={data.final} onPress={() => navigation.navigate('Revise')} />
      {data.days.map((d: any) => (
        <Card key={d.date} style={d.is_today ? { borderColor: C.brand, borderWidth: 2 } : undefined}>
          <H2>{DAY[new Date(d.date + 'T12:00:00').getDay()]} {d.date.slice(8)}{d.is_today ? ' · Today' : ''}</H2>
          {!d.blocks.length ? <P muted>Rest day</P> : d.blocks.map((b: any, k: number) => (b.kind === 'rest' || b.kind === 'exam') ? (
            <Row key={k} icon={b.kind === 'exam' ? 'flag' : 'bed-outline'} tint={b.kind === 'exam' ? 'green' : 'slate'} title={b.subject} sub={b.topic} />
          ) : (
            <Row key={k} title={b.topic || b.subject} sub={`${b.why ? b.why + ' · ' : ''}${b.kind === 'topic' ? b.subject + ' · ' : ''}${b.read_first ? 'read the note, then ' + b.need + ' questions' : b.done + '/' + b.need}${!b.read_first && b.note && b.kind === 'topic' ? ' · note read ✓' : ''}`}
              right={<Pill text={b.state === 'done' ? 'Done' : b.state === 'missed' ? 'Missed' : b.state === 'today' ? 'Today' : 'Later'}
                color={b.state === 'done' ? C.good : b.state === 'missed' ? C.bad : b.state === 'today' ? C.brand : C.muted} />}
              onPress={b.state === 'done' ? undefined : () => open(b)} />
          ))}
        </Card>
      ))}
      {data.road?.length ? (
        <Card>
          <H2>Your road to JAMB</H2>
          {data.road.map((r: any, k: number) => (
            <View key={k} style={{ flexDirection: 'row', alignItems: 'flex-start', paddingVertical: 6 }}>
              <View style={{ width: 12, height: 12, borderRadius: 6, marginTop: 4, marginRight: 10, backgroundColor: r.is_now ? C.brand : C.line }} />
              <View style={{ flex: 1 }}>
                <Text style={{ fontWeight: r.is_now ? '800' : '600', color: C.ink }}>{r.label}{r.is_now ? ' · now' : ''}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }}>From {fmtDay(r.from)} · {r.weeks} week{r.weeks === 1 ? '' : 's'}</Text>
              </View>
            </View>
          ))}
          <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6 }}>
            <Text style={{ marginRight: 8 }}>🏁</Text><Text style={{ fontWeight: '700', color: C.good }}>JAMB · {data.countdown ? fmtDay(data.countdown.date) : ''}</Text>
          </View>
        </Card>
      ) : null}
      <Button title="Rebuild from my latest results" kind="ghost" busy={busy} onPress={async () => {
        if (!(await confirm('Rebuild your plan?', 'Your plan for this week will be made again from your latest results.', 'Rebuild'))) return;
        setBusy(true);
        try { setData(await api.post('/study/plan/rebuild')); } catch { /* keep the old plan */ } finally { setBusy(false); }
      }} />
    </Screen>
  );
}

function fmtDay(iso: string) {
  const d = new Date(String(iso).slice(0, 10) + 'T12:00:00');
  return `${d.getDate()} ${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][d.getMonth()]}`;
}

// ---- class leaderboard -------------------------------------------------------------
export function LeaderboardScreen({ navigation }: any) {
  const { data, error, loading, reload } = useSavedLoad<any>('/study/leaderboard');
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <P muted style={{ marginBottom: 10 }}>This week in your class: 1 point for each question answered, 5 for each Daily mix finished. It counts effort, not marks.</P>
      <Card style={{ paddingVertical: 4 }}>
        {!data.rows.length ? <P muted>No one has studied yet this week. Be the first!</P> : null}
        {data.rows.map((r: any) => (
          <Row key={r.id} title={`${r.rank}. ${r.name}${r.me ? ' (you)' : ''}`} sub={`${r.answered} answered · ${r.dailies} Daily mix`}
            right={<Text style={{ fontWeight: '800', color: r.me ? C.brand : C.ink }}>{r.points}</Text>} />
        ))}
      </Card>
      {data.me && !data.me_shown ? <Card><P>You: #{data.me.rank} of {data.size} with {data.me.points} points.</P></Card> : null}
      <Button title="Challenge a classmate" icon="flash" kind="ghost" style={{ marginTop: 10 }} onPress={() => navigation.navigate('Challenges')} />
    </Screen>
  );
}

// ---- English sprint ---------------------------------------------------------------
export function SprintScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/sprint'));
  const [section, setSection] = useState('');
  const [n, setN] = useState<number | null>(null);
  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const size = n ?? data.size;
  return (
    <Screen>
      <P muted style={{ marginBottom: 10 }}>Quick English questions — synonyms, antonyms, sentences and orals. New and missed ones first.</P>
      {data.sound ? <Card style={{ paddingVertical: 4 }}><WeakSoundRow sound={data.sound} navigation={navigation} /></Card> : null}
      <Card>
        <H2>Which part</H2>
        <Chips items={[['', 'Mixed'], ...data.sections.map((s: any) => [s.key, `${s.label} (${s.count})`] as [string, string])]} value={section} onChange={setSection} />
        <H2>How many</H2>
        <Chips items={data.sizes.map((x: number) => [String(x), String(x)])} value={String(size)} onChange={(v) => setN(Number(v))} />
        <Button title="Start sprint" style={{ marginTop: 8 }} onPress={() => navigation.navigate('Practice', {
          source: `/study/sprint?section=${encodeURIComponent(section)}&n=${size}`, title: 'English sprint' })} />
      </Card>
    </Screen>
  );
}

function esc(t: any) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
}

/** A subject's formula / fact sheet: from the school, else the copy saved on the phone. */
export function SheetScreen({ route }: any) {
  const { baseUrl } = useAuth();
  const { subjectId } = route.params;
  const { data, error, loading, reload } = useLoad(async () => {
    try {
      const r = await api.get(`/study/subjects/${subjectId}/sheet`);
      return { html: r.html as string, local: false };
    } catch (e: any) {
      const saved = await lessonFor(subjectId, '__sheet__');
      if (saved) return { html: saved, local: true };
      throw e;
    }
  }, [subjectId]);
  if (loading && !data) return <Loading page />;
  if (error || !data) return <Screen><ErrorBox message={error || 'No formula sheet.'} onRetry={reload} /></Screen>;
  return <WebDoc base={baseUrl} local={data.local} body={`<div class="passage" style="font-size:16px">${data.html}</div>`} />;
}

/** Badges and milestones, earned from studying. */
export function BadgesScreen() {
  const { data, error, loading, reload } = useSavedLoad<any>('/study/badges');
  if (loading && !data) return <Loading page />;
  if (error || !data) return <Screen><ErrorBox message={error || 'Could not load badges.'} onRetry={reload} /></Screen>;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <H1>Badges</H1>
      <P>{data.earned} of {data.of} earned — from the studying you've done.</P>
      {data.new.length ? (
        <Card style={{ backgroundColor: tbg('#fff7ed') }}>
          <Text style={{ fontWeight: '800', color: tfg('#c2410c'), marginBottom: 4 }}>New since you last looked 🎉</Text>
          {data.new.map((n: any) => <Text key={n.key} style={{ color: tfg('#9a3412') }}>• {n.title} — {n.line}</Text>)}
        </Card>
      ) : null}
      {data.families.map((f: any) => (
        <Card key={f.family}>
          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
            <Text style={{ flex: 1, fontWeight: '800', fontSize: 16, color: C.ink }}>{f.title}</Text>
            <Text style={{ color: C.slate }}>{f.earned}/{f.tiers.length}</Text>
          </View>
          <Text style={{ color: C.slate, marginBottom: 8 }}>{f.what.charAt(0).toUpperCase() + f.what.slice(1)}: {f.count}</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
            {f.tiers.map((t: any) => (
              <View key={t.key} accessibilityLabel={`${t.name}: ${t.tier}${t.earned ? ', earned' : ', not yet'}`}
                style={{ width: 70, height: 70, borderRadius: 16, alignItems: 'center', justifyContent: 'center',
                  backgroundColor: tbg(t.earned ? '#ede9fe' : '#f1f5f9'), borderWidth: t.earned ? 2 : 0, borderColor: tbd('#a5b4fc') }}>
                <Icon name={t.earned ? 'medal' : 'lock-closed'} size={16} color={tfg(t.earned ? '#4338ca' : '#94a3b8')} />
                <Text style={{ fontWeight: '800', color: tfg(t.earned ? '#3730a3' : '#94a3b8') }}>{t.tier}</Text>
                <Text style={{ fontSize: 10, color: tfg(t.earned ? '#3730a3' : '#94a3b8') }}>{t.name}</Text>
              </View>
            ))}
          </View>
          {f.next ? (
            <>
              <View style={{ height: 6, borderRadius: 3, backgroundColor: tbg('#eef2f7'), marginTop: 10, overflow: 'hidden' }}>
                <View style={{ width: `${f.pct}%`, height: 6, backgroundColor: tbg('#7c3aed') }} />
              </View>
              <Text style={{ color: C.slate, fontSize: 13, marginTop: 4 }}>Next: {f.next} — {f.next - f.count} to go</Text>
            </>
          ) : <Text style={{ color: C.slate, marginTop: 6 }}>All earned. 🏆</Text>}
        </Card>
      ))}
    </Screen>
  );
}

/** Study with a friend: classmates see each other's effort (never scores). */
export function FriendsScreen() {
  const { data, error, loading, reload } = useSavedLoad<any>('/study/friends');
  const [busy, setBusy] = useState<number | null>(null);
  const act = async (key: number, fn: () => Promise<any>) => {
    setBusy(key);
    try { await fn(); await reload(); } catch (e: any) { await confirm('Study friends', e?.message || 'That did not work.', 'OK'); }
    finally { setBusy(null); }
  };
  if (loading && !data) return <Loading page />;
  if (error || !data) return <Screen><ErrorBox message={error || 'Could not load study friends.'} onRetry={reload} /></Screen>;
  const line = (f: any) => `🔥 ${f.streak} day${f.streak === 1 ? '' : 's'} in a row · ${f.week} question${f.week === 1 ? '' : 's'} this week`
    + (f.goal ? ` · goal ${f.goal.pct}%${f.goal.met ? ' ✅' : ''}` : '') + (f.today ? ' · studied today' : ' · not yet today');
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <H1>Study friends</H1>
      <P>Keep each other going — up to {data.max} classmates.</P>
      {data.incoming.length ? (
        <>
          <H2>Asking you</H2>
          <Card>
            {data.incoming.map((r: any) => (
              <View key={r.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6, gap: 8 }}>
                <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>{r.name}</Text>
                <Button title="Yes" busy={busy === r.id} onPress={() => act(r.id, () => api.post(`/study/friends/${r.id}/accept`, {}))} />
                <Button title="No" kind="ghost" onPress={() => act(r.id, () => api.post(`/study/friends/${r.id}/remove`, {}))} />
              </View>
            ))}
          </Card>
        </>
      ) : null}
      <H2>This week</H2>
      <Card style={{ paddingVertical: 4 }}>
        <Row title="You" sub={line(data.me)} />
        {data.friends.map((f: any) => (
          <Row key={f.id} title={f.name} sub={line(f)} onPress={async () => {
            if (await confirm('Stop being study friends?', `${f.name} will no longer see your streak, and you won't see theirs.`, 'Stop'))
              act(f.id, () => api.post(`/study/friends/${f.id}/remove`, {}));
          }} />
        ))}
        {!data.friends.length ? <P>{data.classmates.length ? 'No study friends yet — ask a classmate below.' : 'No study friends yet.'}</P> : null}
      </Card>
      {data.outgoing.length ? (
        <>
          <H2>Waiting for a yes</H2>
          <Card style={{ paddingVertical: 4 }}>
            {data.outgoing.map((r: any) => (
              <Row key={r.id} title={r.name} sub="Asked · tap to take back" onPress={() => act(r.id, () => api.post(`/study/friends/${r.id}/remove`, {}))} />
            ))}
          </Card>
        </>
      ) : null}
      {data.classmates.length ? (
        <>
          <H2>Ask a classmate</H2>
          <Card style={{ paddingVertical: 4 }}>
            {data.classmates.map((m: any) => (
              <Row key={m.id} title={m.name} sub={busy === -m.id ? 'Asking…' : 'Tap to ask'}
                onPress={() => act(-m.id, () => api.post('/study/friends', { friend_id: m.id }))} />
            ))}
          </Card>
        </>
      ) : null}
      <P>Study friends see only your streak, how many questions you did this week, whether you studied today and your weekly goal — never your scores or answers.</P>
    </Screen>
  );
}
