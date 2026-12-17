// The rest of the study area: the JAMB novel, topic notes, repeated questions,
// the weekly plan, the class leaderboard, the English sprint and offline sets.
import React, { useCallback, useState } from 'react';
import { Pressable, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api } from '../api';
import { useAuth } from '../auth';
import { confirm } from '../confirm';
import { deletePack, listPacks, MAX_PACKS, Pack, pendingCount, savePack, syncAnswers } from '../offline';
import { openPdf } from '../pdf';
import WebDoc from '../components/WebDoc';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, H1, H2, Loading, P, Pill, Row, Screen, Text } from '../ui';

export function Chips({ items, value, onChange }: { items: [string, string][]; value: string; onChange: (v: string) => void }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 6 }}>
      {items.map(([v, t]) => (
        <Pressable key={v} onPress={() => onChange(v)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: value === v ? C.brand : C.soft }}>
          <Text style={{ color: value === v ? '#fff' : C.brandDark, fontWeight: '600' }}>{t}</Text>
        </Pressable>
      ))}
    </View>
  );
}

// ---- the JAMB novel -------------------------------------------------------
export function NovelScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/novel'));
  const [n, setN] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  if (loading && !data) return <Loading />;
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
      {data.chapters.length ? (
        <>
          <H2>Read the novel</H2>
          <Card style={{ paddingVertical: 4 }}>
            {data.chapters.map((c: any) => (
              <Row key={c.number} title={`Chapter ${c.number}${c.title ? ' · ' + c.title : ''}`}
                sub={`${c.minutes} min read${c.questions ? ` · ${c.questions} questions` : ''}`}
                onPress={() => navigation.navigate('NovelChapter', { number: c.number })} />
            ))}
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

export function NovelChapterScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const [number, setNumber] = useState<number>(route.params.number);
  const [summary, setSummary] = useState(false);
  const { data, error, loading, reload } = useLoad(() => api.get(`/study/novel/chapters/${number}`), [number]);
  React.useEffect(() => { navigation.setOptions({ title: `Chapter ${number}` }); }, [navigation, number]);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data) return <Loading />;
  const body = `<h3 style="margin-top:0">${esc(data.chapter_title || 'Chapter ' + data.number)}</h3>`
    + `<p style="color:#64748b;font-size:14px">${summary ? data.summary_minutes : data.minutes} min read${summary ? ' · summary' : ''}</p>`
    + `<div style="-webkit-user-select:text;user-select:text">${summary ? data.summary_html : data.html}</div>`;
  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
      {data.summary_html ? (
        <View style={{ flexDirection: 'row', gap: 6, padding: 8 }}>
          <Chips items={[['full', 'Full chapter'], ['summary', 'Summary']]} value={summary ? 'summary' : 'full'} onChange={(v) => setSummary(v === 'summary')} />
        </View>
      ) : null}
      <WebDoc base={baseUrl} body={body} />
      <View style={{ flexDirection: 'row', padding: 10, gap: 8, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title="" label="Back" icon="chevron-back" kind="ghost" disabled={!data.prev} onPress={() => { setSummary(false); setNumber(data.prev); }} style={{ width: 56 }} />
        {data.questions
          ? <Button title={`${data.questions} question${data.questions === 1 ? '' : 's'} on this chapter`} style={{ flex: 1 }}
              onPress={() => navigation.navigate('Practice', { source: `/study/novel/questions?ch=${data.number}&n=${Math.min(data.questions, 60)}&shuffle=1`, title: `Chapter ${data.number}` })} />
          : <View style={{ flex: 1 }} />}
        <Button title="" label="Next" icon="chevron-forward" kind="ghost" disabled={!data.next} onPress={() => { setSummary(false); setNumber(data.next); }} style={{ width: 56 }} />
      </View>
    </View>
  );
}

// A plan block: its lesson note first when it has one not yet read, else the questions.
export function openPlanBlock(navigation: any, b: any) {
  if (b.kind === 'paper') navigation.navigate('PaperHome');
  else if (b.kind === 'review') navigation.navigate('Cards');
  else if (b.read_first) navigation.navigate('TopicNotes', { subjectId: b.subject_id, topic: b.topic, n: b.n || b.need });
  else navigation.navigate('Practice', { subjectId: b.subject_id, title: b.topic || b.subject, mode: 'practice',
    query: `mode=practice&pick=all&n=${b.n || 10}${b.topic ? '&topic=' + encodeURIComponent(b.topic) : ''}` });
}

// ---- topic notes and repeated questions --------------------------------------
export function TopicNotesScreen({ route, navigation }: any) {
  const { baseUrl } = useAuth();
  const { subjectId, topic, n } = route.params;
  const { data, error, loading, reload } = useLoad(
    () => api.get(`/study/subjects/${subjectId}/notes?topic=${encodeURIComponent(topic)}`), [subjectId, topic]);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data) return <Loading />;
  let h = data.lesson ? `<div class="passage" style="font-size:16px">${data.lesson}</div>` : '';
  h += `<h3>What JAMB asked (${data.total} past question${data.total === 1 ? '' : 's'})</h3>`;
  h += data.facts.map((f: any) => `<div class="review-item"><div class="qnum">${esc([f.body, f.year].filter(Boolean).join(' '))}</div>${f.html}`
    + (f.image ? `<p><img src="${esc(f.image)}"></p>` : '')
    + `<div class="extra"><b>Answer (${esc(f.letter)}):</b> ${f.answer}${f.why ? '<br>' + f.why : ''}</div></div>`).join('');
  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
      <WebDoc base={baseUrl} body={h} />
      <View style={{ padding: 10, borderTopWidth: 1, borderTopColor: C.line }}>
        <Button title={n ? `Start the ${n} questions` : 'Practise this topic'} onPress={() => navigation.navigate('Practice', {
          subjectId, title: topic, mode: 'practice', query: `mode=practice&pick=all&n=${n || 20}&topic=${encodeURIComponent(topic)}`,
        })} />
      </View>
    </View>
  );
}

export function RepeatsScreen({ route }: any) {
  const { baseUrl } = useAuth();
  const { subjectId } = route.params;
  const [page, setPage] = useState(1);
  const { data, error, loading, reload } = useLoad(() => api.get(`/study/subjects/${subjectId}/repeats?page=${page}`), [subjectId, page]);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading || !data) return <Loading />;
  if (!data.groups.length) return <Screen><Card><P muted>No repeated questions found in {data.subject} yet.</P></Card></Screen>;
  const h = data.groups.map((g: any) => {
    const m = g.main;
    const ans = m.theory ? (m.model ? `<b>Model answer:</b> ${m.model}` : '') : (m.answer ? `<b>Answer (${esc(m.answer.letter)}):</b> ${m.answer.html}` : '');
    return `<div class="review-item"><div class="qnum">Asked ${g.count}× · ${esc(g.papers.join(', '))}${g.topic ? ' · ' + esc(g.topic) : ''}</div>${m.html}`
      + (m.image ? `<p><img src="${esc(m.image)}"></p>` : '') + (ans ? `<div class="extra">${ans}</div>` : '') + '</div>';
  }).join('');
  const pages = Math.ceil(data.total / data.per);
  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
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

// ---- the weekly plan ------------------------------------------------------------
const DAY = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];

export function PlanScreen({ navigation }: any) {
  const { data, error, loading, reload, setData } = useLoad(() => api.get('/study/plan'));
  useFocusEffect(React.useCallback(() => { reload(); }, [reload]));
  const [busy, setBusy] = useState(false);
  if (loading && !data) return <Loading />;
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const open = (b: any) => openPlanBlock(navigation, b);
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      <Card>
        <H2>This week: {data.done} of {data.total} done</H2>
        <View style={{ height: 8, backgroundColor: C.soft, borderRadius: 4 }}>
          <View style={{ height: 8, width: `${data.total ? Math.round(100 * data.done / data.total) : 0}%`, backgroundColor: C.brand, borderRadius: 4 }} />
        </View>
        {data.countdown ? <P muted style={{ marginTop: 8 }}>{data.countdown.days} days to JAMB</P> : null}
        {!data.has_subjects ? <P muted style={{ marginTop: 8 }}>Your JAMB subjects aren't recorded yet. Ask your school to add them, and your plan will be made from just those subjects.</P> : null}
      </Card>
      {data.days.map((d: any) => (
        <Card key={d.date} style={d.is_today ? { borderColor: C.brand, borderWidth: 2 } : undefined}>
          <H2>{DAY[new Date(d.date + 'T12:00:00').getDay()]} {d.date.slice(8)}{d.is_today ? ' · Today' : ''}</H2>
          {!d.blocks.length ? <P muted>Rest day</P> : d.blocks.map((b: any, k: number) => (
            <Row key={k} title={b.topic || b.subject} sub={`${b.kind === 'topic' ? b.subject + ' · ' : ''}${b.read_first ? 'read the note, then ' + b.need + ' questions' : b.done + '/' + b.need}${!b.read_first && b.note && b.kind === 'topic' ? ' · note read ✓' : ''}`}
              right={<Pill text={b.state === 'done' ? 'Done' : b.state === 'missed' ? 'Missed' : b.state === 'today' ? 'Today' : 'Later'}
                color={b.state === 'done' ? C.good : b.state === 'missed' ? C.bad : b.state === 'today' ? C.brand : C.muted} />}
              onPress={b.state === 'done' ? undefined : () => open(b)} />
          ))}
        </Card>
      ))}
      <Button title="Rebuild from my latest results" kind="ghost" busy={busy} onPress={async () => {
        if (!(await confirm('Rebuild your plan?', 'Your plan for this week will be made again from your latest results.', 'Rebuild'))) return;
        setBusy(true);
        try { setData(await api.post('/study/plan/rebuild')); } catch { /* keep the old plan */ } finally { setBusy(false); }
      }} />
    </Screen>
  );
}

// ---- class leaderboard -------------------------------------------------------------
export function LeaderboardScreen() {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/leaderboard'));
  if (loading && !data) return <Loading />;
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
    </Screen>
  );
}

// ---- English sprint ---------------------------------------------------------------
export function SprintScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/study/sprint'));
  const [section, setSection] = useState('');
  const [n, setN] = useState<number | null>(null);
  if (loading && !data) return <Loading />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const size = n ?? data.size;
  return (
    <Screen>
      <P muted style={{ marginBottom: 10 }}>Quick English questions — synonyms, antonyms, sentences and orals. New and missed ones first.</P>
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

// ---- offline sets ---------------------------------------------------------------------
export function OfflineScreen({ navigation }: any) {
  const { baseUrl } = useAuth();
  const [packs, setPacks] = useState<Pack[] | null>(null);
  const [pending, setPending] = useState(0);
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const [subject, setSubject] = useState<number | null>(null);
  const [n, setN] = useState(40);
  const subjects = useLoad(() => api.get('/study').then((d: any) => d.subjects).catch(() => []));

  const refresh = useCallback(async () => {
    setPacks(await listPacks(baseUrl));
    setPending(await pendingCount(baseUrl));
  }, [baseUrl]);
  const sync = useCallback(async (quiet = false) => {
    try {
      const sent = await syncAnswers(baseUrl);
      if (sent && !quiet) setMsg(`${sent} answer${sent === 1 ? '' : 's'} sent to your school.`);
    } catch (e: any) { if (!quiet) setMsg(e.code === 'offline' ? 'No connection — answers are kept on this phone.' : e.message); }
    refresh();
  }, [baseUrl, refresh]);
  useFocusEffect(React.useCallback(() => { sync(true); }, [sync]));

  const download = async () => {
    if (!subject) { setMsg('Choose a subject first.'); return; }
    setBusy(true); setMsg('');
    try {
      const d = await api.get(`/study/subjects/${subject}/pack?n=${n}`);
      await savePack({ subject: d.subject, subject_id: d.subject_id, topic: d.topic, pick: d.pick, saved_at: d.saved_at,
        items: d.items, school: baseUrl });
      setMsg(`${d.items.length} ${d.subject} questions saved. You can answer them with no data.`);
      refresh();
    } catch (e: any) { setMsg(e.message); } finally { setBusy(false); }
  };

  const list: any[] = (subjects.data as any) || [];
  return (
    <Screen>
      <P muted style={{ marginBottom: 10 }}>Save a set of questions while you have data, then practise with none. Your answers are sent to the school next time you are online.</P>
      {pending ? (
        <Card style={{ borderColor: C.warn }}>
          <P>{pending} answer{pending === 1 ? '' : 's'} waiting to be sent.</P>
          <Button title="Send now" kind="ghost" style={{ marginTop: 8 }} onPress={() => sync()} />
        </Card>
      ) : null}
      {msg ? <Card><P>{msg}</P></Card> : null}
      <H2>On this phone</H2>
      <Card style={{ paddingVertical: 4 }}>
        {packs && !packs.length ? <P muted>No sets saved yet.</P> : null}
        {(packs || []).map((p) => (
          <Row key={p.key} title={`${p.subject} · ${p.items.length} questions`} sub={`Saved ${p.saved_at.slice(0, 10)}`}
            right={<Text style={{ color: C.bad, fontWeight: '700', padding: 6 }} onPress={async () => {
              if (await confirm('Remove this set?', 'It will be deleted from this phone.', 'Remove')) { await deletePack(p.key); refresh(); }
            }}>Remove</Text>}
            onPress={() => navigation.navigate('Practice', { packKey: p.key, title: p.subject })} />
        ))}
      </Card>
      <H2>Save a new set</H2>
      <Card>
        {subjects.loading ? <Loading /> : null}
        <Chips items={list.map((s: any) => [String(s.id), s.name] as [string, string])} value={String(subject ?? '')} onChange={(v) => setSubject(Number(v))} />
        <Chips items={[['20', '20'], ['40', '40'], ['60', '60']]} value={String(n)} onChange={(v) => setN(Number(v))} />
        <Button title="Save for offline" busy={busy} disabled={(packs?.length || 0) >= MAX_PACKS} onPress={download} />
        {(packs?.length || 0) >= MAX_PACKS ? <P muted style={{ marginTop: 6 }}>Remove a set to save another (up to {MAX_PACKS}).</P> : null}
      </Card>
    </Screen>
  );
}

function esc(t: any) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
}
