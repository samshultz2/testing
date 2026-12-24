// "Study with no data": whole subjects kept on the phone, the Daily mixes saved
// ahead, what's waiting to be sent, and study reminders.
import React, { useCallback, useEffect, useState } from 'react';
import { Pressable, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { deletePack, listPacks, Pack, pendingCount, syncAnswers } from '../offline';
import { isOnline, onNet } from '../offline/net';
import {
  aheadDays, doneToday, downloadSubject, onStudyStatus, removeSubject, updateSubject, spaceUsed, stats, streak, StudyStatus,
  lessonFor, subjectList, SubjectStats, syncStudy,
} from '../offline/study';
import { prettyTime, remindersOn, remindTime, schedule, setReminders, testReminder } from '../remind';
import {
  Button, C, Card, Empty, Grid, Hero, HeroChips, HeroText, HeroTitle, Icon, Loading, P, Pill, Row, Screen, Section, Text, Tile,
} from '../ui';
import { Chips } from './StudyMoreScreens';

const ago = (ms: number) => {
  if (!ms) return 'not yet';
  const m = Math.round((Date.now() - ms) / 60000);
  return m < 1 ? 'just now' : m < 60 ? `${m} min ago` : m < 1440 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} days ago`;
};
const mb = (n: number) => (n / 1048576 < 0.1 ? '<0.1' : (n / 1048576).toFixed(1)) + ' MB';

export function useOnline() {
  const [on, setOn] = useState(isOnline());
  useEffect(() => onNet(setOn), []);
  return on;
}

export function useStudyStatus() {
  const [st, setSt] = useState<StudyStatus | null>(null);
  useEffect(() => onStudyStatus(setSt), []);
  return st;
}

/** A tick-box row. */
function Check({ on, label, onPress }: { on: boolean; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8 }} accessibilityRole="checkbox" accessibilityState={{ checked: on }}>
      <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={on ? C.brand : C.faint} style={{ marginRight: 10 }} />
      <Text style={{ flex: 1, color: C.ink }}>{label}</Text>
    </Pressable>
  );
}

export default function OfflineStudyScreen({ navigation }: any) {
  const { baseUrl } = useAuth();
  const online = useOnline();
  const st = useStudyStatus();
  const [subs, setSubs] = useState<any[] | null>(null);
  const [info, setInfo] = useState<{ ahead: number; streak: number; done: boolean; space: number; remind: boolean; time: string }>();
  const [server, setServer] = useState<any[] | null>(null);
  const [legacy, setLegacy] = useState<Pack[]>([]);
  const [legacyPending, setLegacyPending] = useState(0);
  const [pictures, setPictures] = useState(false);
  const [sizes, setSizes] = useState<Record<number, { text_mb: number; pictures_mb: number; pictures: number }>>({});
  const [prog, setProg] = useState('');
  const [msg, setMsg] = useState('');

  const refresh = useCallback(async () => {
    setSubs(await subjectList());
    setInfo({ ahead: await aheadDays(), streak: await streak(), done: await doneToday(), space: await spaceUsed(),
      remind: await remindersOn(), time: await remindTime() });
    setLegacy(await listPacks(baseUrl));
    setLegacyPending(await pendingCount(baseUrl));
  }, [baseUrl]);
  useFocusEffect(useCallback(() => { refresh(); }, [refresh]));
  useEffect(() => { refresh(); }, [st?.last_ok, st?.subjects, st?.pending, refresh]);
  useEffect(() => {
    if (!online) return;
    api.get('/study').then((d: any) => setServer(d.subjects || [])).catch(() => setServer(null));
  }, [online]);

  const sync = async () => {
    setMsg('');
    const ok = await syncStudy(true);
    try { if (legacyPending) await syncAnswers(baseUrl); } catch { /* next time */ }
    setMsg(ok ? 'Up to date with your school.' : online ? (st?.error || 'Could not reach your school. Try again soon.') : 'No connection — everything stays on this phone until you are online.');
    refresh();
  };

  // How much each subject takes to save (asked once each, while online).
  useEffect(() => {
    if (!online || !server) return;
    let live = true;
    (async () => {
      for (const x of server) {
        if (!live || sizes[x.id]) continue;
        try {
          const r: any = await api.get(`/study/offline/size/${x.id}`);
          if (live) setSizes((o) => ({ ...o, [x.id]: r }));
        } catch { /* size just isn't shown */ }
      }
    })();
    return () => { live = false; };
  }, [online, server]); // eslint-disable-line react-hooks/exhaustive-deps
  const sizeOf = (id: number) => {
    const z = sizes[id];
    if (!z) return '';
    const mbs = pictures ? z.text_mb + z.pictures_mb : z.text_mb;
    return ' · ' + (mbs < 0.1 ? 'under 0.1 MB' : `about ${mbs.toFixed(1)} MB`) + (pictures && z.pictures ? ` (${z.pictures} pictures)` : '');
  };

  const save = async (s: any) => {
    setMsg(''); setProg(`${s.name}: starting…`);
    try {
      await downloadSubject(s.id, s.name, pictures, (d, t) => setProg(`${s.name}: ${d} of ${t}`));
      setMsg(`${s.name} is on this phone. You can study it with no data.`);
    } catch (e: any) { setMsg(e.message); } finally { setProg(''); refresh(); }
  };

  const toggleRemind = async () => {
    const want = !info?.remind;
    const ok = await setReminders(want);
    if (!ok) setMsg('Notifications are off for EduSyncra. Turn them on in the phone’s Settings to get reminders.');
    refresh();
  };
  const tryReminder = async () => {
    const r = await testReminder();
    setMsg(r === 'ok' ? 'A test reminder will pop up in about 1 minute. You can leave the app.'
      : r === 'web' ? 'Reminders only work in the phone app.'
      : 'Notifications are off for EduSyncra. Turn them on in the phone’s Settings, then try again.');
  };

  if (!subs || !info) return <Loading page />;
  const have = new Set(subs.map((x) => x.id));
  const toAdd = (server || []).filter((x) => !have.has(x.id));
  const pending = (st?.pending || 0) + legacyPending;
  return (
    <Screen>
      <Hero compact>
        <HeroTitle>{subs.length ? `${subs.length} subject${subs.length === 1 ? '' : 's'} on this phone` : 'Study with no data'}</HeroTitle>
        <HeroText>{subs.length
          ? `${st?.questions || 0} questions, marked on the phone. ${online ? 'Synced ' + ago(st?.last_ok || 0) + '.' : 'You are offline — that’s fine.'}`
          : 'Save a subject once while you have data, then practise, sit timed papers and do your Daily mix with none.'}</HeroText>
        <HeroChips items={[[info.ahead, info.ahead === 1 ? 'Daily mix saved' : 'Daily mixes saved'], [info.streak, 'day streak'], [pending, 'waiting to send']]} />
        {info.ahead ? <Button title={info.done ? 'Do today’s Daily mix again' : 'Start today’s Daily mix'} kind="light" icon="flash" style={{ marginTop: 14 }}
          onPress={() => navigation.navigate('Practice', { daily: true, title: 'Daily mix' })} /> : null}
      </Hero>

      {msg ? <Card><P>{msg}</P></Card> : null}
      {prog ? <Card><View style={{ flexDirection: 'row', alignItems: 'center' }}><Loading /><Text style={{ marginLeft: 10, flex: 1 }}>{prog}</Text></View></Card> : null}

      {subs.length ? (
        <>
          <Section title="On this phone" />
          <Card style={{ paddingVertical: 4 }}>
            {subs.map((x) => (
              <Row key={x.id} icon="book" tint="orange" title={x.name}
                sub={`${x.count} questions · saved ${ago(x.saved_at)}${x.pictures ? ' · with pictures' : ''}`}
                onPress={() => navigation.navigate('OfflineSubject', { sid: x.id, name: x.name })} />
            ))}
          </Card>
        </>
      ) : <Empty icon="cloud-download-outline" text="Nothing saved yet. Choose a subject below while you have data." />}

      <Section title="Waiting to send" />
      <Card>
        <P muted>{pending ? `${pending} answer${pending === 1 ? '' : 's'}, report${pending === 1 ? '' : 's'} or finished mix${pending === 1 ? '' : 'es'} — sent by themselves when you are online.` : 'Nothing waiting. Your school has everything.'}</P>
        <Button title={st?.syncing ? 'Syncing…' : 'Sync now'} kind="ghost" icon="sync" busy={!!st?.syncing} onPress={sync} style={{ marginTop: 10 }} />
        <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 8 }}>Uses {mb(info.space)} on this phone · kept locked (encrypted) · removed when you sign out</Text>
      </Card>

      <Section title="Study reminders" />
      <Card>
        <Check on={info.remind} onPress={toggleRemind}
          label={`Remind me at ${prettyTime(info.time)} — ${info.time === '18:00' ? 'until we learn when you usually study' : 'when you usually study'}`} />
        <P muted style={{ marginTop: 4 }}>Days take turns: your Daily mix, the notes on your weakest topic, and carrying on with Learn in steps. No reminder on days you’ve already done your Daily mix. Works with no data.</P>
        <P muted style={{ marginTop: 4 }}>With this on, the school may also send one nudge a day at most: a practice paper left running, a streak about to break, or a “come back” after a few days away. Never after 9 pm or before 7 am.</P>
        <Button title="Send a test reminder in 1 minute" kind="ghost" icon="notifications-outline" onPress={tryReminder} style={{ marginTop: 10 }} />
      </Card>

      <Section title="Save a subject" />
      <Card>
        {!online ? <P muted>Connect to the internet to save more subjects.</P> : server === null ? <Loading /> : !toAdd.length
          ? <P muted>All your subjects are on this phone.</P> : (
          <>
            <Check on={pictures} onPress={() => setPictures(!pictures)} label="Include pictures (diagrams and graphs) — the sizes below change with this" />
            {toAdd.map((x) => (
              <Row key={x.id} icon="cloud-download" tint={x.mine ? 'indigo' : 'slate'} title={x.name}
                sub={`${x.questions} questions${sizeOf(x.id)}${x.mine ? ' · your subject' : ''}`}
                right={<Pill text="Save" tint="indigo" />} onPress={prog ? undefined : () => save(x)} />
            ))}
          </>
        )}
      </Card>

      {legacy.length ? (
        <>
          <Section title="Older saved sets" />
          <Card style={{ paddingVertical: 4 }}>
            {legacy.map((p) => (
              <Row key={p.key} title={`${p.subject} · ${p.items.length} questions`} sub={`Saved ${p.saved_at.slice(0, 10)}`}
                right={<Text style={{ color: C.bad, fontWeight: '700', padding: 6 }} onPress={async () => {
                  if (await confirm('Remove this set?', 'It will be deleted from this phone.', 'Remove')) { await deletePack(p.key); refresh(); }
                }}>Remove</Text>}
                onPress={() => navigation.navigate('Practice', { packKey: p.key, title: p.subject })} />
            ))}
          </Card>
        </>
      ) : null}
    </Screen>
  );
}

/** One subject kept on the phone: how it's going and ways to practise. */
export function OfflineSubjectScreen({ route, navigation }: any) {
  const { sid, name } = route.params;
  const online = useOnline();
  const [s, setS] = useState<SubjectStats | null>(null);
  const [meta, setMeta] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const [note, setNote] = useState('');
  const update = async () => {
    setBusy('update'); setNote('');
    try {
      const r = await updateSubject(sid);
      const bits = [r.added && `${r.added} new`, r.changed && `${r.changed} corrected`, r.removed && `${r.removed} removed`].filter(Boolean);
      setNote(bits.length ? 'Updated: ' + bits.join(', ') + '.' : 'Already up to date.');
      await load();
    } catch (e: any) { setNote(e?.message || 'Could not update.'); } finally { setBusy(''); }
  };
  const [hasSheet, setHasSheet] = useState(false);
  const load = useCallback(async () => {
    setHasSheet(!!(await lessonFor(sid, '__sheet__')));
    setS(await stats(sid));
    setMeta((await subjectList()).find((x) => x.id === sid) || null);
  }, [sid]);
  useFocusEffect(useCallback(() => { load(); }, [load]));
  useEffect(() => { navigation.setOptions({ title: name }); }, [name, navigation]);
  if (!s || !meta) return <Loading page />;
  const go = (set: string, extra: any = {}, title = name) => navigation.navigate('Practice', { local: { sid, set, n: 20, ...extra }, title, ...(extra.quiz ? { mode: 'quiz' } : {}) });
  const topics = s.topics.filter((t) => t.questions > 0);
  return (
    <Screen>
      <Hero compact>
        <HeroTitle>{name}</HeroTitle>
        <HeroText>{meta.count} questions on this phone. Stats below are from your answers here.</HeroText>
        <HeroChips items={[[s.answered, 'answered'], [s.accuracy != null ? s.accuracy + '%' : '—', 'correct'], [s.weak.length, s.weak.length === 1 ? 'weak topic' : 'weak topics']]} />
      </Hero>
      <Grid>
        <Tile icon="play" tint="indigo" title="Practise" sub="20 questions, new ones first" onPress={() => go('mixed')} />
        <Tile icon="timer" tint="rose" title="Timed paper" sub="40 questions in 30 minutes" onPress={() => go('mixed', { n: 40, minutes: 30, quiz: true }, name + ' · timed')} />
        <Tile icon="refresh" tint="amber" title="My mistakes" sub="Ones you got wrong here" onPress={() => go('mistakes', {}, name + ' · mistakes')} />
        <Tile icon="albums" tint="violet" title="Flash cards" sub="Missed ones first" onPress={() => navigation.navigate('Cards', { local: sid, title: name })} />
        {hasSheet ? <Tile icon="calculator" tint="cyan" title="Formula sheet" sub="Formulas and facts on one page" onPress={() => navigation.navigate('Sheet', { subjectId: sid, name })} /> : null}
      </Grid>

      {s.weak.length ? (
        <>
          <Section title="Weak topics" />
          <Card style={{ paddingVertical: 4 }}>
            <Row icon="trending-up" tint="rose" title="Practise all weak topics" sub={s.weak.map((w) => w.topic).slice(0, 3).join(', ')} onPress={() => go('weak', {}, name + ' · weak topics')} />
            {s.weak.map((w) => (
              <Row key={w.topic} title={w.topic} sub={`${w.accuracy}% right from ${w.tried} tries`} onPress={() => go('topic', { topic: w.topic }, w.topic)} />
            ))}
          </Card>
        </>
      ) : null}

      <Section title="By topic" />
      <Card style={{ paddingVertical: 4 }}>
        {topics.length ? topics.map((t) => (
          <Row key={t.topic} title={t.topic} sub={`${t.questions} questions${t.accuracy != null ? ` · ${t.accuracy}% right` : ''}`}
            onPress={() => go('topic', { topic: t.topic }, t.topic)} />
        )) : <P muted>Topics haven’t been set for these questions.</P>}
      </Card>

      {meta.years.length ? (
        <>
          <Section title="Past papers" />
          <Card>
            <P muted style={{ marginBottom: 8 }}>A year’s questions in order, timed like the real thing (1 minute a question).</P>
            <Chips items={meta.years.map((y: string) => [y, y] as [string, string])} value=""
              onChange={(y) => go('year', { year: y, minutes: 60, quiz: true, n: 60 }, `${name} ${y}`)} />
          </Card>
        </>
      ) : null}

      <Section title="This subject" />
      <Card>
        <Button title={busy === 'update' ? 'Updating…' : 'Update now'} kind="ghost" icon="cloud-download" disabled={!online || !!busy}
          onPress={update} />
        {note ? <P muted style={{ marginTop: 6 }}>{note}</P> : null}
        {!online ? <P muted style={{ marginTop: 6 }}>Connect to the internet to get new questions.</P>
          : <P muted style={{ marginTop: 6 }}>Only new and corrected questions are fetched. This also happens by itself once a week on Wi-Fi.</P>}
        <Button title="Remove from this phone" kind="ghost" style={{ marginTop: 8 }} onPress={async () => {
          if (await confirm('Remove ' + name + '?', 'Answers waiting to be sent are kept and still go to your school.', 'Remove')) {
            await removeSubject(sid); navigation.goBack();
          }
        }} />
      </Card>
      <View style={{ height: 20 }} />
    </Screen>
  );
}

/** Reschedule reminders when the school's view of the student changes. */
export function useReminderRefresh() {
  const st = useStudyStatus();
  useEffect(() => { if (st?.last_ok) schedule(); }, [st?.last_ok]);
}
