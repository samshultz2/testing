import React, { useEffect, useRef, useState } from 'react';
import * as Clipboard from 'expo-clipboard';
import { afterTouch } from '../../touch';
import { Image, Linking, Pressable, ScrollView, View } from 'react-native';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import ZoomPicture from '../../components/ZoomPicture';
import MathList, { canDrawMaths, figure } from '../../components/MathList';
import { hasWebView } from '../../webview';
import { confirm } from '../../confirm';
import { act, canWrite, download, saveImage, upload, useSite, withQuery } from '../../site';
import { api } from '../../api';
import { ActionMenu, Badge, Banner, Blank, Check, Head, Meter, PageView, SaveBar, Search, Seg, Select, Sheet, Tiles, useNotice, IconDot, GroupHead, LetterTile, StatStrip, LIST_CARD } from '../../kit';
import { Button, C, F, Field, Icon, s, Text } from '../../ui';
import { HBars, Panel } from '../results/charts';
import { plain } from './CbtScreens';
import { tbg, tfg, tbd } from '../../theme';

/* The Mock JAMB question bank: the past and practice questions every mock
 * draws from by JAMB's blueprint — browse and filter, write and edit,
 * passages, coverage per paper section, the coded JAMB syllabus, questions
 * still to code, questions waiting for a picture, students' reports, bank
 * analytics, and the recommended novels with their chapters. */

const M = '/mock-jamb';
const LETTERS = ['a', 'b', 'c', 'd', 'e'];

function useRefocus(navigation: any, refresh: () => any) {
  const first = useRef(true);
  const fn = useRef(refresh); fn.current = refresh;
  useEffect(() => navigation.addListener('focus', () => { if (first.current) { first.current = false; return; } fn.current(); }), [navigation]);
}

function Chips({ items, value, onChange }: { items: { value: any; label: string; count?: number }[]; value: any; onChange: (v: any) => void }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, flexGrow: 0 }} contentContainerStyle={{ gap: 6 }}>
      {items.map((it) => {
        const on = String(it.value ?? '') === String(value ?? '');
        return (
          <Pressable key={String(it.value)} onPress={() => onChange(it.value)} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 13, paddingVertical: 7, borderRadius: 99, backgroundColor: on ? C.ink : C.card, borderWidth: 1, borderColor: on ? C.ink : C.line }}>
            <Text style={{ color: (on ? C.bg : C.slate), fontWeight: '600' }}>{it.label}</Text>
            {it.count != null ? <Text style={{ color: on ? C.bg : tfg(C.muted), opacity: on ? 0.7 : 1, fontSize: 12, marginLeft: 5 }}>{it.count}</Text> : null}
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

function Pager({ page, pages, go }: { page: number; pages: number; go: (n: number) => void }) {
  if (!pages || pages <= 1) return null;
  return (
    <View style={{ flexDirection: 'row', justifyContent: 'space-between', marginBottom: 16 }}>
      <Button title="Previous" kind="ghost" disabled={page <= 1} onPress={() => go(page - 1)} />
      <Text style={{ alignSelf: 'center', color: C.muted }}>Page {page} of {pages}</Text>
      <Button title="Next" kind="ghost" disabled={page >= pages} onPress={() => go(page + 1)} />
    </View>
  );
}

const opts = (q: any) => LETTERS.filter((L) => q['option_' + L]).map((L) => ({ L: L.toUpperCase(), html: q['option_' + L], ok: (q.correct_option || '').toUpperCase() === L.toUpperCase() }));

/** Questions as cards: drawn with their maths where the app can, else as plain text. */
function QList({ qs, start = 0, sel, onTap, meta, badge }: { qs: any[]; start?: number; sel?: number[] | null; onTap: (id: number) => void; meta: (q: any) => string;
  badge?: (q: any) => { text: string; bg: string; fg: string } | undefined }) {
  if (!qs.length) return null;
  if (canDrawMaths()) {
    return <MathList select={!!sel} onTap={onTap} items={qs.map((q, i) => ({
      id: q.id, num: `${start + i + 1}.`, html: q.question_text || '', picked: !!sel?.includes(q.id), image: figure(q.image_url),
      edge: q.needs_image ? '#d97706' : undefined, options: opts(q), meta: meta(q), badge: badge?.(q),
    }))} />;
  }
  return (
    <>
      {qs.map((q, i) => {
        const on = sel?.includes(q.id);
        return (
          <Pressable key={q.id} onPress={() => onTap(q.id)} style={({ pressed }) => [s.card, { flexDirection: 'row' }, on && { borderWidth: 2, borderColor: C.brand }, pressed && { opacity: 0.75 }]}>
            {sel ? <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 8 }} /> : null}
            <View style={{ minWidth: 28, height: 28, paddingHorizontal: 6, borderRadius: 9, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
              <Text style={{ fontFamily: F.bold, color: C.brand, fontSize: 13 }}>{start + i + 1}</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={{ color: C.ink }}>{plain(q.question_text)}</Text>
              {opts(q).map((o) => <Text key={o.L} style={{ color: tfg(o.ok ? C.good : C.slate), fontWeight: o.ok ? '700' : '400', marginTop: 2 }}>{o.L}. {plain(o.html)}</Text>)}
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>{[badge?.(q)?.text, meta(q)].filter(Boolean).join(' · ')}</Text>
            </View>
          </Pressable>
        );
      })}
    </>
  );
}

/** Text that needs the maths page: formulas, formatting, tables, HTML or entities.
 *  Plain words are drawn natively, which is far quicker than starting a web page
 *  (and its maths engine) for every question on the screen. */
const RICH = /\\\(|\\\[|\$|<[a-z/!]|\[\/?(?:b|u|i|table|ul|ol|img)\b|&#?\w+;|\\[a-zA-Z]/i;
function needsMathPage(texts: (string | null | undefined)[], image?: string | null) {
  return texts.some((t) => RICH.test(t || '')) || /\.svg(?:[?#]|$)/i.test(image || '');
}

/** A bank question's text, picture and options: native when it's plain, the maths page when it isn't. */
function QBody({ x, theory }: { x: any; theory: boolean }) {
  const os = theory ? [] : opts(x);
  if (canDrawMaths() && needsMathPage([x.question_text, ...os.map((o) => o.html)], x.image_url)) {
    return <MathList items={[{ id: x.id, num: '', html: x.question_text || '', image: figure(x.image_url), options: os }]} flat={C.card} />;
  }
  return (
    <>
      <Text style={{ color: C.ink, lineHeight: 21 }}>{plain(x.question_text)}</Text>
      {x.image_url ? (
        <FitFigure uri={figure(x.image_url)!} />
      ) : null}
      {os.map((o) => (
        <View key={o.L} style={{ flexDirection: 'row', paddingVertical: 4, paddingHorizontal: 6, borderRadius: 8, marginTop: 2, backgroundColor: o.ok ? tbg('#dcfce7') : 'transparent' }}>
          <Text style={{ width: 22, fontWeight: '800', color: tfg(o.ok ? C.good : C.muted) }}>{o.L}</Text>
          <Text style={{ flex: 1, color: tfg(o.ok ? C.good : C.ink), fontWeight: o.ok ? '700' : '400' }}>{plain(o.html)}</Text>
        </View>
      ))}
    </>
  );
}

/** Explanation text arrives hard-wrapped mid-sentence: join those lines like the website does,
 *  keeping blank lines between paragraphs and breaks before numbered or bulleted steps. */
function flow(t: string) {
  return t.replace(/\r/g, '').replace(/[ \t]*\n(?!\n)(?!\s*(?:\d+[.)]|[-•]|Step\b|\[\*\]|\[\/?(?:ul|ol)))/g, (m, i, all) => (all[i - 1] === '\n' ? m : ' '));
}

/** "Why the answer is correct", with its maths drawn when the app can. */
function Why({ q }: { q: any }) {
  const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  return (
    <View style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 10, padding: 10, marginTop: 10 }}>
      <Text style={{ color: C.brand, fontWeight: '800', marginBottom: 4 }}>
        <Icon name="bulb-outline" size={14} color={C.brand} /> Why the answer is correct{q.explanation_source === 'ai' ? ' · by AI' : ''}
      </Text>
      {canDrawMaths() && needsMathPage([q.explanation])
        ? <MathList items={[{ id: q.id, num: '', html: esc(flow(String(q.explanation))).replace(/\n/g, '<br>'), options: [] }]} flat={tbg('#f8fafc')} />
        : <Text style={{ color: C.slate, lineHeight: 19 }}>{plain(flow(String(q.explanation)))}</Text>}
    </View>
  );
}

/** A theory question's model answer, drawn like the website and the student
 *  app: bold labels, bullet lists and maths (the AI writes it that way). */
function ModelAnswer({ text, flat }: { text: string; flat: string }) {
  const esc = (t: string) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  if (!canDrawMaths()) return <Text style={{ color: C.slate, lineHeight: 20, marginTop: 4 }}>{plain(text)}</Text>;
  return <MathList items={[{ id: 0, num: '', html: esc(String(text)).replace(/\r/g, '').replace(/\n/g, '<br>'), options: [] }]} flat={flat} />;
}

/** The AI answer check's verdict on a question, as a small badge. */
function aiBadge(v?: { v: string; ai?: string }) {
  if (!v) return undefined;
  if (v.v === 'agree') return { text: 'AI agrees', bg: tbg('#dcfce7'), fg: tfg('#166534') };
  if (v.v === 'differ') return { text: `AI says ${v.ai || '?'}`, bg: tbg('#fee2e2'), fg: tfg('#b91c1c') };
  if (v.v === 'kept') return { text: 'Key confirmed', bg: tbg('#e0e7ff'), fg: tfg('#3730a3') };
  if (v.v === 'unsure') return { text: 'AI unsure', bg: tbg('#f1f5f9'), fg: tfg('#475569') };
  return undefined;
}

type AiRun = { running: boolean; done: number; total: number; agree: number; differ: number; unsure: number; sol: number; stopped?: boolean; error?: string };

/** One bank question in full, with edit and delete. */
function QSheet({ q, onClose, onEdit, onDelete, extra }: { q: any; onClose: () => void; onEdit?: () => void; onDelete?: () => void; extra?: React.ReactNode }) {
  return (
    <Sheet open={!!q} title="Bank question" onClose={onClose}>
      {q ? (
        <>
          <Text style={{ color: C.ink, fontSize: 15, lineHeight: 21, marginBottom: 10 }}>{plain(q.question_text)}</Text>
          {q.question_type === 'theory' ? (
            <View style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 10, padding: 10 }}>
              <Text style={{ color: C.brand, fontWeight: '800', marginBottom: 4 }}>Model answer{q.answer_source === 'ai' ? ' · by AI' : ''}</Text>
              {q.answer_text ? <ModelAnswer text={q.answer_text} flat={tbg('#f8fafc')} /> : <Text style={{ color: C.muted }}>None saved yet.</Text>}
            </View>
          ) : opts(q).map((o) => (
            <View key={o.L} style={{ flexDirection: 'row', paddingVertical: 4 }}>
              <Text style={{ width: 22, fontWeight: '800', color: tfg(o.ok ? C.good : C.muted) }}>{o.L}</Text>
              <Text style={{ flex: 1, color: tfg(o.ok ? C.good : C.ink), fontWeight: o.ok ? '700' : '400' }}>{plain(o.html)}</Text>
            </View>
          ))}
          {q.explanation ? <Why q={q} /> : null}
          <Text style={{ color: C.muted, marginTop: 10 }}>{[q.subject_name, q.topic, q.subtopic, q.syllabus_item_code, q.exam_body, q.exam_year, q.difficulty, q.source && `from ${q.source}`].filter(Boolean).join(' · ')}</Text>
          {extra}
          <View style={{ flexDirection: 'row', gap: 8, marginTop: 14 }}>
            {onEdit ? <Button title="Edit" icon="create-outline" kind="soft" style={{ flex: 1 }} onPress={onEdit} /> : null}
            {onDelete ? <Button title="Delete" icon="trash" kind="danger" style={{ flex: 1 }} onPress={onDelete} /> : null}
          </View>
        </>
      ) : null}
    </Sheet>
  );
}


/** Download past questions from myschool.ng into the bank, as on the website:
 * exam, question kind, years and subjects. With the server's background
 * worker on it runs there (the app can close); otherwise the app drives it
 * in small steps while this card stays open. Stop and resume any time. */
function MyschoolDownload({ d, notify, onClose, onAdded }: { d: any; notify: (t: any, m: string) => void; onClose: () => void; onAdded: () => void }) {
  const subjects: any[] = d.subjects || [];
  const jambOk = new Set((d.jamb_ok_ids || []).map(Number));
  const [exam, setExam] = useState('jamb');
  const [kind, setKind] = useState('objective');
  const [y1, setY1] = useState('2010');
  const [y2, setY2] = useState('2023');
  const [picked, setPicked] = useState<number[]>(d.subject_id ? [d.subject_id] : []);
  const [st, setSt] = useState<any>(null);
  const [err, setErr] = useState('');
  const [busy, setBusy] = useState(false);
  const alive = useRef(true);
  const looping = useRef(false);
  const added = useRef<number | null>(null);
  const school = exam === 'waec' || exam === 'neco';
  const na = (id: number) => exam === 'jamb' && !jambOk.has(Number(id));
  useEffect(() => {
    alive.current = true;
    api.site(M + '/bank/scrape/status').then((s: any) => { if (alive.current) go(s); }).catch(() => {});
    return () => { alive.current = false; looping.current = false; };
  }, []);
  const show = (s: any) => {
    setSt(s);
    // refresh the list once a run stops (not every step: the card must stay put)
    if (s && s.status !== 'running' && added.current !== null && (s.added || 0) > added.current) { added.current = null; onAdded(); }
  };
  const go = (s: any) => {
    show(s);
    if (!s || s.status !== 'running') return;
    if (added.current === null) added.current = s.added || 0;
    if (s.runner === 'server') watch(); else loop();
  };
  const watch = async () => {
    while (alive.current) {
      await new Promise((r) => setTimeout(r, 4000));
      if (!alive.current) return;
      const s: any = await api.site(M + '/bank/scrape/status').catch(() => null);
      if (!s) continue;
      show(s);
      if (s.status !== 'running') return;
    }
  };
  const loop = async () => {
    if (looping.current) return;
    looping.current = true;
    while (alive.current && looping.current) {
      const r = await act(M + '/bank/scrape/step');
      if (!r.ok) { setErr('Network hiccup. Progress is saved; tap Resume to continue.'); setSt((x: any) => ({ ...(x || {}), status: 'paused' })); break; }
      show(r);
      if (r.status !== 'running') break;
    }
    looping.current = false;
  };
  const start = async () => {
    setErr('');
    const ids = picked.filter((id) => !na(id));
    if (!ids.length) return setErr('Pick at least one subject.');
    if (+y1 && +y2 && +y1 > +y2) return setErr('The start year is after the end year.');
    setBusy(true);
    const r = await act(M + '/bank/scrape/start', { subject_ids: ids.join(','), exam, kind: school ? kind : 'objective', year_from: y1, year_to: y2 });
    setBusy(false);
    if (!r.ok || r.error) return setErr(r.error || 'Could not start the download. Check your connection and try again.');
    added.current = 0;
    go(r);
  };
  const resume = async () => { setErr(''); added.current = st?.added || 0; const r = await act(M + '/bank/scrape/resume'); if (!r.ok || r.error) return setErr(r.error || 'Could not resume.'); go(r); };
  const stop = async () => { looping.current = false; const r = await act(M + '/bank/scrape/stop'); if (r.ok) show(r); notify('info', 'Download paused. Resume any time.'); };
  const status = st?.status || 'none';
  const running = status === 'running';
  const counts = (x: any) => [`${x.added || 0} added${x.theory ? ` (${x.theory} theory)` : ''}`, x.duplicates && `${x.duplicates} already banked`,
    x.needs_image && `${x.needs_image} need a figure (held for review)`, x.skipped && `${x.skipped} skipped`, x.tables && `${x.tables} with tables`, x.images && `${x.images} with images`].filter(Boolean).join(' · ');
  const eta = st?.eta_s;
  const etaTxt = running ? (eta == null ? 'working out time left…' : eta < 90 ? 'about a minute left' : eta < 3600 ? `about ${Math.round(eta / 60)} min left` : `about ${(eta / 3600).toFixed(1).replace('.0', '')} h left`) : '';
  let note = st?.last_error || '';
  if (!note && status === 'done' && (st?.empty_subjects || []).length) {
    note = `No ${(st.exam || 'JAMB').toUpperCase()} questions on myschool for: ${st.empty_subjects.join(', ')}. They may only be offered under a different exam (try WAEC or NECO), or they aren't on myschool.`;
  }
  return (
    <View style={[s.card, { borderWidth: 1, borderColor: tbd('#bae6fd') }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Icon name="cloud-download" size={18} color={tfg('#0369a1')} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, color: C.ink, fontWeight: '800' }}>Download from myschool.ng</Text>
        {!running ? <Pressable onPress={onClose} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={20} color={C.muted} /></Pressable> : null}
      </View>
      {!running ? (
        <>
          <Text style={{ color: C.slate, lineHeight: 19, marginTop: 6, fontSize: 13 }}>
            Downloads past questions for the ticked subjects across the chosen years, skipping duplicates. Each question is tagged with its section, topic and year. Questions that rely on a diagram it can't fetch are saved but held out of exams until you add the picture.
            {d.harvest_on_server ? ' It runs on the server: once started you can leave this page or close the app.' : ' It runs in steps from the app: keep this page open while it runs.'}
          </Text>
          {school ? <Text style={{ color: C.muted, lineHeight: 18, marginTop: 6, fontSize: 12.5 }}>WAEC and NECO questions are saved tagged with their exam and are not used in JAMB mocks unless you tick that exam on a mock's Paper blueprint. Theory questions never go into a JAMB mock.</Text> : null}
          <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
            <Select style={{ flex: 1 }} label="Exam" value={exam} options={[{ value: 'jamb', label: 'JAMB' }, { value: 'waec', label: 'WAEC' }, { value: 'neco', label: 'NECO' }, { value: 'post-utme', label: 'Post-UTME' }]}
              onChange={(v) => { setExam(v); if (v !== 'waec' && v !== 'neco') setKind('objective'); }} />
            <Select style={{ flex: 1 }} label="Questions" value={school ? kind : 'objective'}
              options={school ? [{ value: 'objective', label: 'Objective' }, { value: 'theory', label: 'Theory' }, { value: 'both', label: 'Objective & theory' }] : [{ value: 'objective', label: 'Objective' }]} onChange={setKind} />
          </View>
          {!school ? <Text style={{ color: C.muted, fontSize: 12, marginTop: -6, marginBottom: 6 }}>Theory papers are WAEC and NECO only</Text> : null}
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <View style={{ flex: 1 }}><Field label="Start year" value={y1} onChangeText={setY1} keyboardType="number-pad" /></View>
            <View style={{ flex: 1 }}><Field label="End year" value={y2} onChangeText={setY2} keyboardType="number-pad" /></View>
          </View>
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 4 }}>
            <Text style={{ flex: 1, fontWeight: '700', color: C.ink }}>Subjects</Text>
            <Pressable onPress={() => setPicked(subjects.filter((x) => !na(x.id)).map((x) => x.id))} hitSlop={8}><Text style={{ color: C.brand, fontWeight: '700', marginRight: 14 }}>All</Text></Pressable>
            <Pressable onPress={() => setPicked([])} hitSlop={8}><Text style={{ color: C.brand, fontWeight: '700' }}>None</Text></Pressable>
          </View>
          {subjects.map((x) => {
            const off = na(x.id);
            return (
              <View key={x.id} style={{ opacity: off ? 0.5 : 1 }}>
                <Check label={x.name} sub={off ? 'Not on myschool for JAMB' : undefined} value={!off && picked.includes(x.id)}
                  onChange={(v) => { if (!off) setPicked(v ? [...picked, x.id] : picked.filter((y) => y !== x.id)); }} />
              </View>
            );
          })}
          <Text style={{ color: C.muted, fontSize: 12, lineHeight: 17, marginTop: 4 }}>myschool draws most diagrams with JavaScript, so this download rarely captures them. Add those pictures from Questions needing images.</Text>
        </>
      ) : null}
      {status !== 'none' ? (
        <View style={{ marginTop: 12 }}>
          <View style={{ flexDirection: 'row', alignItems: 'baseline' }}>
            <Text style={{ fontWeight: '800', color: C.ink, marginRight: 8 }}>{`${(st.percent || 0) >= 10 ? Math.round(st.percent) : st.percent || 0}%`}</Text>
            <Text style={{ flex: 1, color: C.muted, fontSize: 12.5 }}>{etaTxt}</Text>
          </View>
          <View style={{ height: 8, borderRadius: 999, backgroundColor: C.line, marginTop: 6, overflow: 'hidden' }}>
            <View style={{ width: `${Math.min(100, st.percent || 0)}%`, height: '100%', backgroundColor: tfg('#0284c7'), borderRadius: 999 }} />
          </View>
          <Text style={{ color: C.ink, fontWeight: '700', marginTop: 8 }}>
            {running ? (st.runner === 'server' ? 'Downloading on the server: you can leave this page' : 'Downloading…') : status === 'paused' ? 'Paused' : status === 'done' ? 'Done ✓' : status}
          </Text>
          <Text style={{ color: C.slate, fontSize: 13, marginTop: 2, lineHeight: 18 }}>
            {`${counts(st)} (${st.cells_done || 0}/${st.cells_total || 0} subject-years)`}
            {st.current ? ` · now: ${st.current.subject} ${st.current.year}${st.cell_total ? ` (question ${Math.min((st.cell_done || 0) + 1, st.cell_total)} of ${st.cell_total})` : ''}` : ''}
          </Text>
        </View>
      ) : null}
      {err || note ? <Text style={{ color: tfg('#b45309'), marginTop: 8, lineHeight: 18 }}>{err || note}</Text> : null}
      <View style={{ flexDirection: 'row', gap: 8, marginTop: 12 }}>
        {running ? <Button title="Stop" icon="pause" kind="ghost" onPress={stop} style={{ flex: 1 }} /> : (
          <>
            <Button title={status === 'done' ? 'Restart' : 'Start download'} icon={status === 'done' ? 'refresh' : 'play'} busy={busy} onPress={start} style={{ flex: 1 }} />
            {status === 'paused' ? <Button title="Resume" icon="play" kind="soft" onPress={resume} style={{ flex: 1 }} /> : null}
          </>
        )}
      </View>
    </View>
  );
}

/** Tag the Novel section's questions with the JAMB-approved novel, as on the website. */
function NovelAssign({ d, notify, onDone }: { d: any; notify: (t: any, m: string) => void; onDone: () => void }) {
  const cards: any[] = d.novel_cards || [];
  const [pick, setPick] = useState<string>(cards[0]?.value || '');
  const [other, setOther] = useState('');
  const [scope, setScope] = useState('untagged');
  const [busy, setBusy] = useState(false);
  const untagged = (d.novel_untagged || [])[0] || 0;
  const assign = async () => {
    if (!pick || (pick === '__other__' && !other.trim())) return notify('error', 'Pick the novel first.');
    setBusy(true);
    const r = await act(M + '/bank/assign-novel', { subject_id: d.subject_id, novel_title: pick, novel_title_other: other, scope });
    setBusy(false);
    if (r.ok) { notify('success', r.message); onDone(); } else notify('error', r.error);
  };
  const card = (value: string, children: React.ReactNode) => {
    const on = pick === value;
    return (
      <Pressable key={value} onPress={() => setPick(value)} accessibilityRole="radio" accessibilityState={{ checked: on }}
        style={{ flexDirection: 'row', alignItems: 'flex-start', borderWidth: 1.5, borderColor: on ? C.brand : C.line, borderRadius: 14, padding: 11, marginBottom: 8, backgroundColor: tbg(on ? '#eef2ff' : '#fff') }}>
        <View style={{ flex: 1 }}>{children}</View>
        <Icon name={on ? 'checkmark-circle' : 'ellipse-outline'} size={20} color={on ? C.brand : C.faint} />
      </Pressable>
    );
  };
  return (
    <View style={s.card}>
      <Text style={{ fontWeight: '800', color: C.ink, fontSize: 15.5 }}><Icon name="book" size={15} color={C.brand} /> Assign the approved novel</Text>
      <Text style={{ color: C.slate, lineHeight: 19, marginTop: 6, marginBottom: 10, fontSize: 13 }}>
        Tag these Novel-section questions with the JAMB-approved novel they belong to. A mock that names this novel (in its Paper blueprint) draws its Novel questions only from the matching set, so each year's paper tests the correct text.
      </Text>
      {untagged ? (
        <View style={{ backgroundColor: tbg('#fffbeb'), borderRadius: 10, padding: 10, marginBottom: 10, flexDirection: 'row' }}>
          <Icon name="warning" size={17} color={tfg('#b45309')} style={{ marginRight: 7, marginTop: 1 }} />
          <Text style={{ flex: 1, color: tfg('#92400e'), lineHeight: 18 }}>
            <Text style={{ fontWeight: '800', color: tfg('#92400e') }}>{`${untagged} Novel question${untagged === 1 ? ' has' : 's have'} no novel title`}</Text>
            {` (blank or just “Recommended Novel”), so no mock can use ${untagged === 1 ? 'it' : 'them'} yet. Pick the novel below, set Apply to “Untagged novel questions”, then Assign.`}
          </Text>
        </View>
      ) : null}
      <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 6 }}>Which novel?</Text>
      {cards.map((c) => card(c.value, (
        <>
          <Text style={{ fontWeight: '700', color: C.ink }}>{c.title}</Text>
          {c.author ? <Text style={{ color: C.muted, fontSize: 13 }}>{c.author}</Text> : null}
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 5 }}>
            {c.years ? <Tag text={`JAMB ${c.years}`} bg="#e0e7ff" fg="#4338ca" /> : null}
            <Tag text={`${c.count || 'No'} question${c.count === 1 ? '' : 's'} in bank`} bg={c.count ? '#dcfce7' : '#f1f5f9'} fg={c.count ? '#166534' : '#64748b'} />
          </View>
        </>
      )))}
      {card('__other__', (
        <>
        <Text style={{ fontWeight: '700', color: C.ink }}>✎ Something else…</Text>
        <Text style={{ color: C.muted, fontSize: 13 }}>A newly announced text</Text>
        {pick === '__other__' ? <View style={{ marginTop: 8 }}><Field label="Title — Author" value={other} onChangeText={setOther} placeholder="e.g. The Lekki Headmaster — Kabir Alabi Garba" /></View> : null}
        </>
      ))}
      <Select label="Apply to" value={scope} options={[{ value: 'untagged', label: 'Untagged novel questions' }, { value: 'all', label: 'All novel questions' },
        { value: 'untagged_any', label: 'Untagged questions that mention a novel → make them Novel' }]} onChange={setScope} />
      <Button title="Assign novel" icon="pricetag" busy={busy} onPress={assign} />
    </View>
  );
}

/** The Mock JAMB bank for one subject. */
const BG_ACTIVE = ['queued', 'checking', 'second', 'saving'];
const BG_STAGE: Record<string, string> = { queued: 'Waiting for the background worker', checking: 'Claude is checking the questions',
  second: 'Second, careful look', saving: 'Saving the results', done: 'Background check finished', cancelled: 'Background check stopped', failed: 'Background check failed' };

const CALC_ON = ['queued', 'writing', 'saving'];
const CALC_STAGE: Record<string, string> = { queued: 'Waiting for the background worker', writing: 'Claude is writing the explanations',
  saving: 'Saving the explanations', done: 'Finished', cancelled: 'Stopped', failed: 'Failed' };

/** Rewrite "Why the answer is correct": calculations step by step, other questions point by point. */
function CalcCard({ d, notify, refresh, onPick }: { d: any; notify: (k: any, m: string) => void; refresh: () => void; onPick: () => void }) {
  const c = d.calc || {};
  const [st, setSt] = useState<any>(c.state || null);
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const was = useRef('');
  useEffect(() => { setSt(c.state || null); }, [c.state?.updated_at, d.subject_id]);
  const on = !!st && CALC_ON.includes(st.stage);
  useEffect(() => {
    if (on) was.current = st.stage;
    else if (was.current && st?.stage === 'done') { was.current = ''; refresh(); }
    if (!on || !d.subject_id) return;
    const t = setTimeout(() => {
      api.site(withQuery(M + '/bank/calc-explain/status', { subject_id: d.subject_id }))
        .then((r: any) => setSt(r?.state || null)).catch(() => setSt({ ...st }));
    }, 15000);
    return () => clearTimeout(t);
  }, [st, d.subject_id]);
  const start = async (redo: boolean, aside = false) => {
    if (!(await confirm(redo ? 'Redo every explanation?' : aside ? `Send the ${c.aside} set-aside question${c.aside === 1 ? '' : 's'} again?` : `Rewrite up to ${c.pending} explanation${c.pending === 1 ? '' : 's'}?`,
      redo ? 'Every unreported, not-unsure question in this subject is sent again, including ones already rewritten. This uses more AI credit.'
        : aside ? 'These failed in 3 runs in a row. They get one more go; if one keeps failing, open it: a missing figure or a wrong key is the usual cause.'
        : 'Half the AI price, usually done within the hour. You can close the app and come back.', 'Start'))) return;
    setBusy(true);
    const r = await act(M + '/bank/calc-explain', { subject_id: d.subject_id || '', redo: redo ? '1' : '', aside: aside ? '1' : '' });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setSt(r.state); setOpen(true); notify('success', r.message);
  };
  const stop = async () => {
    if (!(await confirm('Stop rewriting?', 'Explanations already rewritten stay.', 'Stop'))) return;
    const r = await act(M + '/bank/calc-explain/cancel', { subject_id: d.subject_id || '' });
    if (r.ok) { setSt(r.state); notify('success', r.message); } else notify('error', r.error);
  };
  const tot = st?.batch_total || 0, dn = st?.done || 0;
  return (
    <View style={s.card}>
      <Pressable onPress={() => setOpen(!open)} style={{ flexDirection: 'row', alignItems: 'center' }} accessibilityRole="button">
        <View style={{ marginRight: 12 }}><IconDot icon="calculator-outline" tone="violet" /></View>
        <View style={{ flex: 1 }}>
          <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>AI explanations</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>{on ? `${CALC_STAGE[st.stage]}${tot ? ` · ${dn} of ${tot}` : ''}…` : c.pending ? `${c.pending} waiting · formula, symbols, values, working` : 'Formula, symbols, values, working'}</Text>
        </View>
        <Icon name={open || on ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} />
      </Pressable>
      {open || on ? (
        <View style={{ marginTop: 10 }}>
          {!on ? (
            <>
              <Text style={{ color: C.slate, lineHeight: 20 }}>
                {'Rewrites “Why the answer is correct” in a fixed layout. Calculations: the formula, what each symbol stands for, the given values, what we are finding, the working step by step, then the answer. Other questions: the key idea (or rule), why the answer is right, why the others are wrong where it helps, the answer, and a memory aid when there\'s a useful one.\n\nEvery question that is not reported and not marked “AI unsure” is taken as having the right answer: the AI explains it, replacing the explanation (a teacher\'s too). Ones it can\'t justify are left alone.'}
              </Text>
              {c.workers ? (
                <>
                <Button title="Try on some questions first" icon="flask-outline" kind="soft" onPress={onPick} style={{ marginTop: 12, minHeight: 44 }} />
                <Text style={{ color: C.muted, fontSize: 12, marginTop: 6, lineHeight: 17 }}>Tick a few questions, press “AI explanation” at the bottom, then open their “Why the answer is correct”.</Text>
                <View style={{ flexDirection: 'row', gap: 8, marginTop: 12 }}>
                  {c.pending ? <Button title={`Rewrite ${c.pending}`} icon="calculator-outline" busy={busy} onPress={() => start(false)} style={{ flex: 1.4, minHeight: 44 }} /> : null}
                  <Button title="Redo all" icon="refresh" kind="ghost" disabled={busy} onPress={() => start(true)} style={{ flex: 1, minHeight: 44 }} />
                </View>
                {c.aside ? <Button title={`Send the ${c.aside} set-aside again`} icon="reload" kind="soft" disabled={busy} onPress={() => start(false, true)} style={{ marginTop: 8, minHeight: 44 }} /> : null}
                {c.picture || c.aside ? (
                  <Text style={{ color: C.muted, fontSize: 12, marginTop: 8, lineHeight: 17 }}>
                    {`Not counted as waiting: ${[c.picture ? `${c.picture} waiting for a picture (sent once they have one)` : '', c.aside ? `${c.aside} set aside after failing in 3 runs in a row` : ''].filter(Boolean).join('; ')}.`}
                  </Text>
                ) : null}
                </>
              ) : <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>This needs the background worker turned on for this school.</Text>}
            </>
          ) : null}
          {st ? (
            <View style={{ marginTop: on ? 0 : 12, padding: 12, borderRadius: 14, backgroundColor: C.bg }}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, fontFamily: F.semi, color: C.ink }}>{CALC_STAGE[st.stage] || st.stage}</Text>
                {on ? <Button title="Stop" kind="ghost" onPress={stop} style={{ minHeight: 36 }} /> : null}
              </View>
              <View style={{ height: 6, borderRadius: 3, backgroundColor: C.line, marginTop: 8, overflow: 'hidden' }}>
                <View style={{ width: `${on ? (tot ? Math.round((dn / tot) * 100) : 3) : 100}%`, height: 6, borderRadius: 3, backgroundColor: C.brand }} />
              </View>
              <Text style={{ color: C.slate, fontSize: 12.5, marginTop: 8, lineHeight: 18 }}>{st.message}</Text>
            </View>
          ) : null}
        </View>
      ) : null}
    </View>
  );
}

const TH_STAGE: Record<string, string> = { queued: 'Waiting for the background worker', writing: 'Claude is writing model answers',
  done: 'Finished', cancelled: 'Stopped', failed: 'Failed' };

/** AI model answers for theory questions that have none (a teacher's is never replaced). */
function TheoryCard({ d, notify }: { d: any; notify: (k: any, m: string) => void }) {
  const c = d.theory || {};
  const [st, setSt] = useState<any>(c.state || null);
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [mode, setMode] = useState<'missing' | 'ai' | 'all'>('missing');
  useEffect(() => { setSt(c.state || null); }, [c.state?.updated_at, d.subject_id]);
  const on = !!st && (st.stage === 'queued' || st.stage === 'writing');
  const counts = c.counts || { missing: c.pending || 0, ai: c.pending || 0, all: c.pending || 0 };
  const n = counts[mode] || 0;
  useEffect(() => {
    if (!on || !d.subject_id) return;
    const t = setTimeout(() => {
      api.site(withQuery(M + '/bank/theory-answers/status', { subject_id: d.subject_id }))
        .then((r: any) => setSt(r?.state || null)).catch(() => setSt({ ...st }));
    }, 10000);
    return () => clearTimeout(t);
  }, [st, d.subject_id]);
  const start = async () => {
    const what = mode === 'all'
      ? 'This REPLACES every model answer in this subject, including ones teachers typed and imported ones. It can\'t be undone. This uses more AI credit.'
      : mode === 'ai' ? 'The AI\'s earlier answers are written again too. Teachers\' and imported answers are not touched. This uses more AI credit.'
        : 'Only questions without a model answer. Runs in the background; you can close the app and come back.';
    if (!(await confirm(`Write ${n} model answer${n === 1 ? '' : 's'}?`, what, mode === 'all' ? 'Replace all' : 'Start'))) return;
    setBusy(true);
    const r = await act(M + '/bank/theory-answers', { subject_id: d.subject_id || '', mode });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setSt(r.state); setOpen(true); notify('success', r.message);
  };
  const stop = async () => {
    if (!(await confirm('Stop writing?', 'Model answers already written stay.', 'Stop'))) return;
    const r = await act(M + '/bank/theory-answers/cancel', { subject_id: d.subject_id || '' });
    if (r.ok) { setSt(r.state); notify('success', r.message); } else notify('error', r.error);
  };
  const tot = st?.total || 0, dn = st?.done || 0;
  return (
    <View style={s.card}>
      <Pressable onPress={() => setOpen(!open)} style={{ flexDirection: 'row', alignItems: 'center' }} accessibilityRole="button">
        <View style={{ marginRight: 12 }}><IconDot icon="create-outline" tone="violet" /></View>
        <View style={{ flex: 1 }}>
          <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>Theory model answers</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }}>{on ? `${TH_STAGE[st.stage]}${tot ? ` · ${dn} of ${tot}` : ''}…` : c.pending ? `${c.pending} without a model answer` : 'Every theory question has one'}</Text>
        </View>
        <Icon name={open || on ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} />
      </Pressable>
      {open || on ? (
        <View style={{ marginTop: 10 }}>
          {!on ? (
            <>
              <Text style={{ color: C.slate, lineHeight: 20 }}>
                {'Writes the model answer for theory (written-paper) questions that have none: part by part with the marks for each, a point per mark, the key words markers look for, calculations laid out like the objective ones (Formula, Where, Given, Find, Solution step by step), what a diagram must show, how to score full marks under WAEC marking, and the common mistakes that lose marks. Students see it after marking their own answer, with a note that the AI wrote it.\n\nChoose which questions below. Only "Replace all" touches answers a teacher typed or an import brought. When a teacher changes an AI answer, it becomes theirs.'}
              </Text>
              {c.workers ? (
                <View style={{ marginTop: 12 }}>
                  <Text style={{ fontFamily: F.semi, color: C.ink, marginBottom: 6 }}>Which questions?</Text>
                  {([['missing', 'Only those without a model answer'], ['ai', "Also redo the AI's answers"], ['all', "Replace all, teachers' and imported too"]] as const).map(([v, t]) => (
                    <Pressable key={v} onPress={() => setMode(v)} accessibilityRole="radio" accessibilityState={{ checked: mode === v }}
                      style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, paddingHorizontal: 10, marginBottom: 6, borderRadius: 12, borderWidth: 1.5, borderColor: mode === v ? C.brand : C.line, backgroundColor: tbg(mode === v ? '#eef2ff' : '#fff') }}>
                      <Icon name={mode === v ? 'radio-button-on' : 'radio-button-off'} size={18} color={mode === v ? C.brand : C.faint} />
                      <Text style={{ flex: 1, marginLeft: 8, color: C.ink }}>{t}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{counts[v] || 0}</Text>
                    </Pressable>
                  ))}
                  <Button title={n ? `Write ${n} model answer${n === 1 ? '' : 's'}` : 'Nothing to write'} icon="create-outline" busy={busy} disabled={!n}
                    kind={mode === 'all' ? 'danger' : 'primary'} onPress={start} style={{ marginTop: 4, minHeight: 44 }} />
                </View>
              ) : <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>This needs the background worker turned on for this school.</Text>}
            </>
          ) : null}
          {st ? (
            <View style={{ marginTop: on ? 0 : 12, padding: 12, borderRadius: 14, backgroundColor: C.bg }}>
              <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                <Text style={{ flex: 1, fontFamily: F.semi, color: C.ink }}>{TH_STAGE[st.stage] || st.stage}</Text>
                {on ? <Button title="Stop" kind="ghost" onPress={stop} style={{ minHeight: 36 }} /> : null}
              </View>
              <View style={{ height: 6, borderRadius: 3, backgroundColor: C.line, marginTop: 8, overflow: 'hidden' }}>
                <View style={{ width: `${on ? (tot ? Math.max(3, Math.round((dn / tot) * 100)) : 3) : 100}%`, height: 6, borderRadius: 3, backgroundColor: C.brand }} />
              </View>
              <Text style={{ color: C.slate, fontSize: 12.5, marginTop: 8, lineHeight: 18 }}>{st.message}</Text>
            </View>
          ) : null}
        </View>
      ) : null}
    </View>
  );
}

export function MockBankScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/bank');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState<string | null>(null);
  const [sel, setSel] = useState<number[] | null>(null);
  const [view, setView] = useState<any>(null);
  const [passage, setPassage] = useState<any>(null);
  const [showCov, setShowCov] = useState(false);
  const timer = useRef<any>(null);
  // AI answer check: it solves the questions without the key; a different answer is reported.
  const [aiAsk, setAiAsk] = useState<{ ids: number[] | null } | null>(null);
  const [aiOpt, setAiOpt] = useState({ sol: false, rep: false, skip: true });
  const [ai, setAi] = useState<AiRun | null>(null);
  const [aiNotes, setAiNotes] = useState<Record<number, { v: string; ai?: string; key?: string; sure?: boolean; sol?: boolean; why?: string }>>({});
  const stopAi = useRef(false);
  const runAi = async (ids: number[] | null) => {
    if (ai?.running) return;
    if (!ids && !(await confirm(`Let AI check all ${d.filtered_total ?? ''} matching questions?`,
      `It goes a few at a time and uses AI credit. Questions where it gets a different answer are reported for you to check${aiOpt.sol ? '; where it agrees, it writes a step-by-step solution' : ''}.`, 'Check'))) return;
    setAiAsk(null); setSel(null); setView(null);
    stopAi.current = false;
    const size = aiOpt.sol ? 3 : 6;
    const t: AiRun = { running: true, done: 0, total: ids ? ids.length : 0, agree: 0, differ: 0, unsure: 0, sol: 0 };
    let after = 0, i = 0;
    setAi({ ...t });
    while (!stopAi.current) {
      const base = { solutions: aiOpt.sol ? '1' : '', replace_staff: aiOpt.sol && aiOpt.rep ? '1' : '' };
      let r: any;
      if (ids) {
        const chunk = ids.slice(i, i + size); i += chunk.length;
        if (!chunk.length) break;
        r = await act(M + '/bank/ai-answers', { ...base, question_ids: chunk.join(',') });
      } else {
        r = await act(M + '/bank/ai-answers', { ...base, scope: 'all', after, skip_checked: aiOpt.skip ? '1' : '', subject_id: d.subject_id || '',
          section: d.section || '', topic: d.f_topic || '', subtopic: d.f_subtopic || '', year: d.f_year || '', exam_body: d.f_body || '', q: d.q_search || '', ai: d.f_ai || '' });
      }
      if (!r.ok) { t.error = r.error; break; }
      t.done += r.checked || 0; t.sol += r.solutions || 0;
      if (!ids) { t.total = t.done + (r.remaining || 0); if (r.after) after = r.after; }
      const notes: Record<number, any> = {};
      (r.agree || []).forEach((x: any) => { t.agree++; notes[x.id] = { v: 'agree', sol: x.solution }; });
      (r.differ || []).forEach((x: any) => { t.differ++; notes[x.id] = { v: 'differ', ai: x.ai, key: x.key, sure: x.sure }; });
      (r.unsure || []).forEach((x: any) => { t.unsure++; notes[x.id] = { v: 'unsure', why: x.why }; });
      setAiNotes((n) => ({ ...n, ...notes }));
      setAi({ ...t });
      if (ids ? i >= ids.length : (r.done || !r.checked)) break;
    }
    t.running = false; t.stopped = stopAi.current;
    setAi({ ...t });
    if (t.error) notify('error', t.error);
    else notify(t.differ ? 'info' : 'success', `AI checked ${t.done}: ${t.agree} agree, ${t.differ} reported${t.unsure ? `, ${t.unsure} unsure` : ''}${aiOpt.sol ? `, ${t.sol} solution${t.sol === 1 ? '' : 's'} written` : ''}.`);
    if (t.done) p.refresh();
  };
  // The background run (half price, Claude's batch mode through the jobs worker): it keeps going if the app is closed.
  const [bg, setBg] = useState<any>(null);
  const bgWas = useRef('');
  useEffect(() => { if (d) setBg(d.ai_batch || null); }, [d?.ai_batch?.updated_at, d?.subject_id]);
  const bgOn = !!bg && BG_ACTIVE.includes(bg.stage);
  useEffect(() => {
    if (bgOn) bgWas.current = bg.stage;
    else if (bgWas.current && bg?.stage === 'done') { bgWas.current = ''; p.refresh(); }
    if (!bgOn || !d?.subject_id) return;
    const t = setTimeout(() => {
      api.site(withQuery(M + '/bank/ai-answers/batch-status', { subject_id: d.subject_id }))
        .then((r: any) => setBg(r?.state || null)).catch(() => setBg({ ...bg }));
    }, 15000);
    return () => clearTimeout(t);
  }, [bg, d?.subject_id]);
  const runBg = async (ids: number[] | null) => {
    const n = ids ? ids.length : d.filtered_total;
    if (!(await confirm(`Check ${n} question${n === 1 ? '' : 's'} in the background?`,
      `Half the AI price, usually done within the hour. You can close the app and come back${aiOpt.sol ? '. Solutions are written where it agrees with the key' : ''}.`, 'Start'))) return;
    const base: any = { subject_id: d.subject_id || '', solutions: aiOpt.sol ? '1' : '', replace_staff: aiOpt.sol && aiOpt.rep ? '1' : '' };
    const r = await act(M + '/bank/ai-answers/batch', ids ? { ...base, question_ids: ids.join(',') } : {
      ...base, skip_checked: aiOpt.skip ? '1' : '', section: d.section || '', topic: d.f_topic || '', subtopic: d.f_subtopic || '',
      year: d.f_year || '', exam_body: d.f_body || '', q: d.q_search || '', ai: d.f_ai || '' });
    if (!r.ok) return notify('error', r.error);
    setBg(r.state); setAiOpen(true); setSel(null); notify('success', r.message);
  };
  const tryCalc = async (ids: number[]) => {
    if (!(await confirm(`Try the AI explanation on ${ids.length} question${ids.length === 1 ? '' : 's'}?`,
      'Reported and “AI unsure” ones are left out. Up to 20 go straight to Claude and take a few minutes.', 'Start'))) return;
    const r = await act(M + '/bank/calc-explain', { subject_id: d.subject_id || '', question_ids: ids.join(',') });
    if (!r.ok) return notify('error', r.error);
    setSel(null); notify('success', r.message); p.refresh();
  };
  const stopBg = async () => {
    if (!(await confirm('Stop the background check?', 'Questions already settled keep their results.', 'Stop'))) return;
    const r = await act(M + '/bank/ai-answers/batch-cancel', { subject_id: d.subject_id || '' });
    if (r.ok) { setBg(r.state); notify('success', r.message); } else notify('error', r.error);
  };
  const verdict = (x: any) => aiNotes[x.id] || (x.ai_answer_check ? { v: x.ai_answer_check, ai: x.ai_answer } : undefined);
  const onSearch = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v, page: 1 })), 450); };
  const write = (extra: any = {}) => {
    if (!hasWebView()) return notify('error', 'Writing questions needs the maths editor, which this version of the app does not have. Install the newest app.');
    navigation.navigate('CbtQuestionEditor', { mock: { subjectId: d.subject_id, section: d.section || '', ...extra }, topic: d.f_topic || '' });
  };
  const edit = (x: any) => { setView(null); if (!hasWebView()) return notify('error', 'Editing needs the maths editor. Install the newest app.'); navigation.navigate('CbtQuestionEditor', { mock: { questionId: x.id } }); };
  const del = async (ids: number[]) => {
    if (!(await confirm(`Delete ${ids.length} question${ids.length === 1 ? '' : 's'} from the bank?`, 'Mocks already set keep their own copies.', 'Delete'))) return;
    const r = ids.length === 1 ? await act(`${M}/bank/question/${ids[0]}/delete`) : await act(`${M}/bank/delete-selected`, { ids });
    if (r.ok) { notify('success', r.message); setSel(null); setView(null); p.refresh(); } else notify('error', r.error);
  };
  const savePassage = async () => {
    if (!passage.body.trim()) return notify('error', 'Type or paste the passage.');
    const r = passage.id ? await act(`${M}/bank/passage/${passage.id}/edit`, passage) : await act(`${M}/bank/passage/add`, { ...passage, subject_id: d.subject_id });
    if (r.ok) { notify('success', r.message); setPassage(null); p.refresh(); } else notify('error', r.error);
  };
  const delPassage = async (x: any) => {
    if (await confirm('Delete this passage?', 'Its questions are deleted from the bank too.', 'Delete')) {
      const r = await act(`${M}/bank/passage/${x.id}/delete`);
      if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
    }
  };
  // website-style extras: the inline AI panel, open "Why" boxes and passages, import and delete sheets
  const [aiOpen, setAiOpen] = useState(false);
  const [openWhy, setOpenWhy] = useState<Record<number, boolean>>({});
  const [copied, setCopied] = useState<number | null>(null);
  const [saving, setSaving] = useState<number | null>(null);
  const copyQ = async (x: any) => {
    // a passage question copies with its passage
    const grp = (d?.passages || []).find((g: any) => (g.questions || []).some((y: any) => y.id === x.id));
    await copyQuestion(x, grp?.p);
    setCopied(x.id); setTimeout(() => setCopied((c) => (c === x.id ? null : c)), 1800);
  };
  const [openP, setOpenP] = useState<Record<number, boolean>>({});
  const [imp, setImp] = useState<any>(null);
  const [wipe, setWipe] = useState<any>(null);
  const [busy, setBusy] = useState('');
  const [dl, setDl] = useState(false);
  useEffect(() => {   // a download already running on the server shows straight away
    api.site(M + '/bank/scrape/status').then((x: any) => { if (x?.status === 'running') setDl(true); }).catch(() => {});
  }, []);
  const doImport = async () => {
    if (!imp.rows.trim()) return notify('error', 'Paste the questions, one per line.');
    setBusy('import');
    const r = await act(M + '/bank/import', { ...imp, subject_id: d.subject_id });
    setBusy('');
    if (r.ok) { notify('success', r.message); setImp(null); p.refresh(); } else notify('error', r.error);
  };
  const doWipe = async () => {
    const what = wipe.scope === 'all' ? `everything in ${d.subject?.name}` : wipe.scope === 'untagged' ? 'the untagged questions' : wipe.scope === 'source' ? `the questions from ${wipe.source || 'an unknown source'}` : `the ${wipe.year} questions`;
    if (wipe.scope === 'year' && !wipe.year.trim()) return notify('error', 'Type the year.');
    if (!(await confirm(`Delete ${what}?`, "Passages left empty go too. This can't be undone.", 'Delete'))) return;
    setBusy('wipe');
    const r = await act(M + '/bank/delete-bulk', { ...wipe, subject_id: d.subject_id });
    setBusy('');
    if (r.ok) { notify('success', r.message); setWipe(null); p.refresh(); } else notify('error', r.error);
  };
  const delMatching = async () => {
    if (!(await confirm(`Delete all ${d.filtered_total} ${d.subject?.name || ''} questions matching these filters?`, "Passages left empty go too. This can't be undone.", 'Delete all'))) return;
    const r = await act(M + '/bank/delete-bulk', { scope: 'filtered', subject_id: d.subject_id, section: d.section || '', q: d.q_search || '', topic: d.f_topic || '',
      subtopic: d.f_subtopic || '', year: d.f_year || '', exam_body: d.f_body || '', qtype: d.f_type || '', ai: d.f_ai || '' });
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
  };
  const repair = async () => {
    setBusy('repair');
    const r = await act(M + '/bank/images/repair');
    setBusy('');
    if (r.ok) { notify('success', r.message || 'Done.'); p.refresh(); } else notify('error', r.error);
  };

  return (
    <PageView p={p} footer={() => sel ? (
      <SaveBar text={`${sel.length} selected`} sub="Tick questions to act on them together" onClose={() => setSel(null)}>
        <Button title="Check with AI" icon="sparkles-outline" disabled={!sel.length} onPress={() => setAiAsk({ ids: sel })} style={{ minHeight: 46, flex: 1.4 }} />
        {d?.calc?.ok && d?.calc?.workers ? <Button title="AI explanation" icon="sparkles-outline" kind="soft" disabled={!sel.length} onPress={() => tryCalc(sel)} style={{ minHeight: 46, flex: 1.4 }} /> : null}
        {canWrite(d, 'mock_jamb_bank_delete') ? <Button title="Delete" icon="trash" kind="danger" disabled={!sel.length} onPress={() => del(sel)} style={{ minHeight: 46, flex: 1 }} /> : null}
      </SaveBar>
    ) : null}>{() => {
      const counts = d.subject_counts || {};
      const fo = d.filter_options || {};
      const pg = d.pager || {};
      const pagination = d.pagination || {};
      const all = [...(d.passages || []).flatMap((x: any) => x.questions || []), ...(d.standalone || [])];
      const secLabel = Object.fromEntries((d.sections || []).map((x: any) => [x.section, x.label]));
      const cov = d.coverage;
      const rows = cov?.rows || [];
      const short = rows.filter((r: any) => r.short).length;
      const subs = d.f_topic ? (fo.subtopics_by_topic || {})[d.f_topic] || [] : fo.all_subtopics || [];
      const filtered = d.f_topic || d.f_subtopic || d.f_year || d.f_body || d.f_type || d.q_search || d.f_ai;
      const secPassage = (d.sections || []).find((x: any) => x.section === d.section)?.passage;
      const canEdit = canWrite(d, 'mock_jamb_bank_edit');
      const canDel = canWrite(d, 'mock_jamb_bank_delete');
      const pageIds = all.filter((x: any) => x.question_type !== 'theory').map((x: any) => x.id);
      const start = ((pg.page || 1) - 1) * (d.has_passage_sections && !d.section ? 10 : 20);
      const newPassage = () => setPassage({ title: '', body: '', section: d.section && secPassage ? d.section : (d.sections || []).find((x: any) => x.passage)?.section || '', kind: 'comprehension' });

      const card = (x: any, n: number) => {
        const on = !!sel?.includes(x.id);
        const v = verdict(x);
        const theory = x.question_type === 'theory';
        const src = d.sources?.[x.id];
        const note = aiNotes[x.id];
        const tags: { text: string; bg?: string; fg?: string; onPress?: () => void }[] = [
          theory && { text: '✎ Theory', bg: '#ede9fe', fg: '#6d28d9' },
          x.section && { text: secLabel[x.section] || x.section.replace(/_/g, ' '), bg: '#e0e7ff', fg: '#4338ca' },
          d.labels?.[x.id] && { text: d.labels[x.id], ...(d.labels[x.id].startsWith('Not yet coded') ? { bg: '#fef3c7', fg: '#b45309' } : {}) },
          x.exam_body && { text: x.exam_body }, x.exam_year && { text: String(x.exam_year) },
          x.difficulty && { text: x.difficulty[0].toUpperCase() + x.difficulty.slice(1) },
          x.source && { text: String(x.source).toUpperCase() },
          { text: `${String(x.marks ?? 1).replace(/\.0$/, '')} mark${Number(x.marks ?? 1) === 1 ? '' : 's'}` },
          x.needs_image && { text: '🖼 needs image', bg: '#fef3c7', fg: '#b45309' },
          v?.v === 'agree' && { text: '✓ AI agrees', bg: '#dcfce7', fg: '#166534' },
          v?.v === 'differ' && { text: `AI says ${v.ai || '?'}`, bg: '#fee2e2', fg: '#b91c1c', onPress: () => navigation.navigate('MockReports', { url: M + '/bank/reports' }) },
          v?.v === 'kept' && { text: 'Key confirmed', bg: '#e0e7ff', fg: '#3730a3' },
          v?.v === 'unsure' && { text: 'AI unsure' },
          src && { text: d.source_exact?.[x.id] ? '↗ myschool.ng' : '↗ Find on myschool.ng', bg: '#e0f2fe', fg: '#0369a1', onPress: () => Linking.openURL(src) },
        ].filter(Boolean) as any[];
        const Card: any = sel ? Pressable : View;
        return (
          <Card key={x.id} {...(sel ? { onPress: () => setSel(on ? sel.filter((y) => y !== x.id) : [...sel, x.id]) } : {})}
            style={[s.card, { paddingBottom: 12 }, x.needs_image && { borderLeftWidth: 4, borderLeftColor: '#d97706' }, on && { borderWidth: 2, borderColor: C.brand }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
              {sel ? <Icon name={on ? 'checkbox' : 'square-outline'} size={20} color={C.brand} style={{ marginRight: 8 }} /> : null}
              <View style={{ minWidth: 30, height: 30, borderRadius: 10, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', paddingHorizontal: 7 }}>
                <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 13 }}>{n}</Text>
              </View>
              <View style={{ flex: 1 }} />
              {!sel && x.image_url ? (
                <Pressable onPress={async () => { setSaving(x.id); await saveImage(x.image_url, `question-${x.id}`); setSaving(null); }} disabled={saving === x.id}
                  hitSlop={8} accessibilityLabel={`Save the picture for question ${n}`} style={{ padding: 6, marginRight: 4, opacity: saving === x.id ? 0.4 : 1 }}>
                  <Icon name="download-outline" size={19} color={C.slate} />
                </Pressable>
              ) : null}
              {!sel ? (
                <Pressable onPress={() => copyQ(x)} hitSlop={8} accessibilityLabel={copied === x.id ? 'Copied' : `Copy question ${n}${theory ? '' : ' and its options'}`} style={{ padding: 6, marginRight: 4, flexDirection: 'row', alignItems: 'center' }}>
                  <Icon name={copied === x.id ? 'checkmark' : 'copy-outline'} size={19} color={copied === x.id ? C.good : C.slate} />
                  {copied === x.id ? <Text style={{ color: C.good, fontWeight: '700', fontSize: 12.5, marginLeft: 3 }}>Copied</Text> : null}
                </Pressable>
              ) : null}
              {canEdit && !sel && !theory ? (
                <Pressable onPress={() => setAiAsk({ ids: [x.id] })} hitSlop={8} accessibilityLabel={`Check question ${n} with AI`} style={{ padding: 6, marginRight: 4 }}><Icon name="sparkles-outline" size={19} color={C.brand} /></Pressable>
              ) : null}
              {canEdit && !sel ? (
                <Pressable onPress={() => edit(x)} hitSlop={8} accessibilityLabel={`Edit question ${n}`} style={{ padding: 6 }}><Icon name="create-outline" size={19} color={C.slate} /></Pressable>
              ) : null}
              {canDel && !sel ? (
                <Pressable onPress={() => del([x.id])} hitSlop={8} accessibilityLabel={`Delete question ${n}`} style={{ padding: 6, marginLeft: 4 }}><Icon name="trash-outline" size={19} color={tfg('#dc2626')} /></Pressable>
              ) : null}
            </View>
            <QBody x={x} theory={theory} />
            {theory ? (
              x.answer_text ? (
                <View style={{ marginTop: 8 }}>
                  <Pressable onPress={() => setOpenWhy({ ...openWhy, [x.id]: !openWhy[x.id] })} hitSlop={6}>
                    <Text style={{ color: C.brand, fontWeight: '700' }}>{openWhy[x.id] ? '▾' : '▸'} Model answer{x.answer_source === 'ai' ? <Text style={{ color: C.muted, fontWeight: '400' }}> · by AI</Text> : null}</Text>
                  </Pressable>
                  {openWhy[x.id] ? <View style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 10, padding: 10, marginTop: 6 }}><ModelAnswer text={x.answer_text} flat={tbg('#f8fafc')} /></View> : null}
                </View>
              ) : <Text style={{ color: C.muted, marginTop: 8, fontStyle: 'italic' }}>No model answer saved.</Text>
            ) : x.explanation ? (
              openWhy[x.id] ? <Pressable onPress={() => setOpenWhy({ ...openWhy, [x.id]: false })}><Why q={x} /></Pressable> : (
                <Pressable onPress={() => setOpenWhy({ ...openWhy, [x.id]: true })} style={{ marginTop: 8 }}>
                  <Text style={{ color: C.brand, fontWeight: '700' }}>▸ Why the answer is correct{x.explanation_source === 'ai' ? <Text style={{ color: C.muted, fontWeight: '400' }}> · by AI</Text> : null}</Text>
                </Pressable>
              )
            ) : null}
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 10 }}>
              {tags.map((t, i) => t.onPress
                ? <Pressable key={i} onPress={sel ? undefined : t.onPress}><Tag text={t.text} bg={t.bg} fg={t.fg} /></Pressable>
                : <Tag key={i} text={t.text} bg={t.bg} fg={t.fg} />)}
            </View>
            {note ? (
              <View style={{ backgroundColor: tbg(note.v === 'agree' ? '#dcfce7' : note.v === 'differ' ? '#fee2e2' : '#f1f5f9'), borderRadius: 10, padding: 9, marginTop: 10 }}>
                <Text style={{ color: tfg(note.v === 'agree' ? '#166534' : note.v === 'differ' ? '#b91c1c' : '#475569'), lineHeight: 19 }}>
                  {note.v === 'agree' ? `AI agrees with the key${note.sol ? ' · solution written' : ''}`
                    : note.v === 'differ' ? `AI thinks ${note.ai}, the key says ${note.key || '?'}${note.sure ? '' : ' (not sure)'} · reported for you to check`
                    : `AI unsure (${note.why || "it couldn't work it out"}). Left as it is; the next run tries it again.`}
                </Text>
              </View>
            ) : null}
          </Card>
        );
      };

      return (
        <>
          <Head title="Question Bank" sub={d.subject ? `${d.subject.name} · ${cov?.total ?? 0} banked · every mock draws a fresh JAMB-shaped paper per student from here` : 'One bank per subject. Every mock draws from it.'}
            right={<ActionMenu items={[
              d.subject && canEdit && { icon: 'add-circle-outline', label: 'Add question', onPress: () => write() },
              canWrite(d, 'mock_jamb_bank_scrape') && { icon: 'cloud-download-outline', label: 'Download from myschool.ng', onPress: () => setDl(true) },
              d.subject && canEdit && { icon: 'document-attach-outline', label: 'Bulk import (paste)', onPress: () => setImp({ rows: '', default_section: d.section || '', default_year: '', exam_body: 'JAMB' }) },
              d.subject && canEdit && d.has_passage_sections && { icon: 'document-text-outline', label: 'Add a passage', onPress: newPassage },
              d.subject && canDel && { icon: 'trash-outline', label: 'Delete questions', danger: true, onPress: () => setWipe({ scope: 'all', source: (d.bank_sources || [])[0]?.source || '', year: '' }) },
              all.length && { icon: 'checkbox-outline', label: 'Select questions', onPress: () => setSel([]) },
              { heading: 'Bank' },
              { icon: 'analytics-outline', label: 'Topic analytics', onPress: () => navigation.navigate('MockBankAnalytics', { url: d.analytics_url }) },
              { icon: 'git-network-outline', label: 'Coded syllabus', onPress: () => navigation.navigate('MockBankSyllabus', { url: d.coded_syllabus_url }) },
              { icon: 'pricetag-outline', label: 'Questions not yet coded', onPress: () => navigation.navigate('MockUncoded', { url: withQuery(M + '/bank/uncoded', { subject_id: d.subject_id || '' }) }) },
              { icon: 'image-outline', label: `Questions needing images${d.needs_image_count ? ` (${d.needs_image_count})` : ''}`, onPress: () => navigation.navigate('MockNeedsImages', { url: M + '/bank/needs-images' }) },
              { icon: 'flag-outline', label: 'Reported questions', onPress: () => navigation.navigate('MockReports', { url: M + '/bank/reports' }) },
              d.novel_section && { icon: 'book-outline', label: 'Recommended novels', onPress: () => navigation.navigate('MockNovels', { url: M + '/novels' }) },
            ]} />} />
          {banner}
          {dl ? <MyschoolDownload d={d} notify={notify} onClose={() => setDl(false)} onAdded={p.refresh} /> : null}
          <Chips value={d.subject_id ?? ''} onChange={(v) => p.go({ subject_id: v, section: '', topic: '', subtopic: '', ai: '', page: 1 })}
            items={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name, count: counts[x.id] || 0 }))} />
          {!d.subject ? <Blank icon="book-outline" title="No subjects" text="Add subjects first, then build each one's question bank here." /> : (
            <>
              <Tiles hero items={[
                { label: 'Banked', value: cov?.total ?? 0, sub: d.subject.name },
                { label: 'No section', value: cov?.untagged ?? 0, sub: 'not drawn by section', tone: cov?.untagged ? 'mid' : undefined },
                { label: 'Sections short', value: `${short} / ${rows.length}`, sub: short ? 'fewer than one paper needs' : 'every section covered', tone: short ? 'bad' : 'good' },
                { label: 'Need images', value: d.needs_image_count ?? 0, sub: 'all subjects · held out of exams', tone: d.needs_image_count ? 'mid' : undefined },
              ]} />
              {d.needs_image_count ? (
                <View style={[s.card, { backgroundColor: tbg('#fffbeb') }]}>
                  <View style={{ flexDirection: 'row' }}>
                    <View style={{ marginRight: 12 }}><IconDot icon="image-outline" tone="amber" /></View>
                    <Text style={{ flex: 1, color: tfg('#92400e'), lineHeight: 19 }}>
                      <Text style={{ fontWeight: '800', color: tfg('#92400e') }}>{d.needs_image_count}</Text>{` question${d.needs_image_count === 1 ? ' needs' : 's need'} a picture (diagram, graph, figure) and ${d.needs_image_count === 1 ? 'is' : 'are'} held out of exams until you add it.`}
                    </Text>
                  </View>
                  <Button title="Review & add images" icon="list-outline" kind="soft" onPress={() => navigation.navigate('MockNeedsImages', { url: M + '/bank/needs-images' })} style={{ marginTop: 10 }} />
                </View>
              ) : null}
              {d.external_images && canEdit ? (
                <View style={[s.card, { backgroundColor: tbg('#fffbeb') }]}>
                  <View style={{ flexDirection: 'row' }}>
                    <View style={{ marginRight: 12 }}><IconDot icon="unlink-outline" tone="amber" /></View>
                    <Text style={{ flex: 1, color: tfg('#92400e'), lineHeight: 19 }}>
                      {`${d.external_images} picture${d.external_images === 1 ? ' still links' : 's still link'} to another website (usually myschool.ng), which blocks them, so they show as broken images. Save copies on this server; any that can't be downloaded move to the needs-images list.`}
                    </Text>
                  </View>
                  <Button title="Fix broken pictures" icon="construct-outline" busy={busy === 'repair'} onPress={repair} style={{ marginTop: 10 }} />
                </View>
              ) : null}
              {rows.length ? (
                <View style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'baseline', marginBottom: 8 }}>
                    <Text style={{ flex: 1, fontFamily: F.headSemi, fontSize: 16, color: C.ink }}>Section coverage</Text>
                    <Text style={{ color: C.muted, fontSize: 12 }}>stock vs one JAMB paper · tap to filter</Text>
                  </View>
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
                    {[{ section: '', label: 'All sections', have: cov.total, need: 0 }, ...rows].map((r: any) => {
                      const on = (d.section || '') === r.section;
                      const pct = r.need ? Math.min(100, Math.max(3, Math.round((r.have / r.need) * 100))) : 100;
                      const col = r.short ? '#dc2626' : r.need ? '#16a34a' : C.brand;
                      return (
                        <Pressable key={r.section || 'all'} onPress={() => p.go({ section: r.section, page: 1 })}
                          style={{ width: '48%', flexGrow: 1, borderWidth: 2, borderColor: on ? C.ink : 'transparent', borderRadius: 14, padding: 10, backgroundColor: r.short ? tbg('#fef2f2') : C.bg }}>
                          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                            <Text style={{ flex: 1, color: C.slate, fontSize: 12.5 }} numberOfLines={2}>{r.label}{r.passage ? ' ¶' : ''}</Text>
                            <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink, marginLeft: 4 }}>{r.have}</Text>
                          </View>
                          <View style={{ height: 5, borderRadius: 99, backgroundColor: C.line, marginTop: 6, overflow: 'hidden' }}>
                            <View style={{ width: `${pct}%`, height: '100%', backgroundColor: tfg(col), borderRadius: 99 }} />
                          </View>
                          <Text style={{ color: tfg(r.short ? '#b91c1c' : C.muted), fontSize: 11, marginTop: 4 }}>{r.section === '' ? 'every section' : r.need ? `${r.short ? 'short — ' : ''}${r.need} per paper` : 'no fixed quota'}</Text>
                        </Pressable>
                      );
                    })}
                  </View>
                  {short ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 10, lineHeight: 17 }}>Sections in red have fewer questions than a single JAMB paper draws. Add more so each student still gets a varied paper.</Text> : null}
                </View>
              ) : null}
              <View style={s.card}>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Select style={{ flex: 1 }} label="Exam" value={d.f_body || ''} blank="Any exam" options={(fo.exam_bodies || []).map((t: string) => ({ value: t, label: t }))} onChange={(v) => p.go({ exam_body: v, page: 1 })} />
                  <Select style={{ flex: 1 }} label="Type" value={d.f_type || ''} blank="Objective & theory" options={[{ value: 'objective', label: 'Objective only' }, { value: 'theory', label: `Theory only${d.has_theory ? '' : ' (none yet)'}` }]} onChange={(v) => p.go({ qtype: v, page: 1 })} />
                </View>
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Select style={{ flex: 1 }} label="Year" value={d.f_year || ''} blank="Any year" options={(fo.years || []).map((t: string) => ({ value: t, label: t }))} onChange={(v) => p.go({ year: v, page: 1 })} />
                  <Select style={{ flex: 1 }} label="AI check" value={d.f_ai || ''} blank="Any AI check" options={Object.entries(d.ai_filters || {}).map(([k, l]: any) => ({ value: k, label: l }))} onChange={(v) => p.go({ ai: v, page: 1 })} />
                </View>
                <Select label="Topic" value={d.f_topic || ''} blank="All topics" options={(fo.topics || []).map((t: string) => ({ value: t, label: t }))} onChange={(v) => p.go({ topic: v, subtopic: '', page: 1 })} />
                <Select label="Sub-topic" value={d.f_subtopic || ''} blank="All sub-topics" options={subs.map((t: string) => ({ value: t, label: t }))} onChange={(v) => p.go({ subtopic: v, page: 1 })} />
                <Search value={q ?? d.q_search ?? ''} onChange={onSearch} placeholder="Search question text" />
                {filtered ? <Button title="Clear" icon="close" kind="ghost" onPress={() => { setQ(''); p.go({ topic: '', subtopic: '', year: '', exam_body: '', qtype: '', ai: '', q: '', page: 1 }); }} /> : null}
              </View>
              {canDel && d.filtered_total && !sel ? (
                <View style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
                  <Text style={{ flex: 1, color: C.slate }}><Text style={{ fontWeight: '800', color: C.ink }}>{d.filtered_total}</Text>{` question${d.filtered_total === 1 ? '' : 's'} match these filters`}</Text>
                  <Button title={`Delete all ${d.filtered_total}`} icon="trash" kind="danger" onPress={delMatching} style={{ minHeight: 38 }} />
                </View>
              ) : null}
              {canEdit && d.calc?.ok ? <CalcCard d={d} notify={notify} refresh={p.refresh} onPick={() => { setSel([]); notify('info', 'Tick the questions to try, then press “AI explanation” at the bottom.'); }} /> : null}
              {canEdit && d.theory?.ok ? <TheoryCard d={d} notify={notify} /> : null}
              {canEdit && all.length ? (
                <View style={[s.card, { borderWidth: 1, borderColor: tbd('#c7d2fe') }]}>
                  <Pressable onPress={() => setAiOpen(!aiOpen)} style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <Icon name="sparkles" size={18} color={C.brand} style={{ marginRight: 8 }} />
                    <Text style={{ flex: 1, color: C.ink, fontWeight: '800' }}>AI answer check <Text style={{ color: C.muted, fontWeight: '400', fontSize: 12.5 }}>· checks the keys, can write solutions</Text></Text>
                    <Icon name={aiOpen || ai ? 'chevron-up' : 'chevron-down'} size={18} color={C.muted} />
                  </Pressable>
                  {aiOpen && !ai?.running ? (
                    <View style={{ marginTop: 8 }}>
                      <Text style={{ color: C.slate, lineHeight: 20 }}>AI works out each question without seeing the key. A different answer is checked a second time; only when both runs agree is the question reported for you to check. The key is never changed. Novel, theory and picture-less questions are skipped.</Text>
                      <Check label="Write step-by-step solutions in “Why the answer is correct”" sub="Only where the AI agrees with the key. Easy-to-follow numbered steps, with the working shown." value={aiOpt.sol} onChange={(v) => setAiOpt({ ...aiOpt, sol: v })} />
                      {aiOpt.sol ? <View style={{ marginLeft: 30 }}><Check label="Also replace solutions written by staff" sub="Off: only empty ones and earlier AI ones are filled in." value={aiOpt.rep} onChange={(v) => setAiOpt({ ...aiOpt, rep: v })} /></View> : null}
                      <Check label="Skip questions already checked" sub="For “Check all”: saves time and AI credit on a re-run. Unsure ones are tried again." value={aiOpt.skip} onChange={(v) => setAiOpt({ ...aiOpt, skip: v })} />
                      <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                        <Button title={`Check this page (${pageIds.length})`} icon="sparkles" disabled={!pageIds.length} onPress={() => runAi(pageIds)} style={{ flex: 1 }} />
                        {d.filtered_total ? <Button title={`Check all ${d.filtered_total}`} icon="list-outline" kind="soft" onPress={() => runAi(null)} style={{ flex: 1 }} /> : null}
                      </View>
                      {d.ai_batch_ok ? (!bgOn ? (
                        <View style={{ marginTop: 12, padding: 12, borderRadius: 12, borderWidth: 1, borderStyle: 'dashed', borderColor: C.line }}>
                          <Text style={{ color: C.slate, lineHeight: 20 }}><Text style={{ fontWeight: '800', color: C.ink }}>Or run it in the background: </Text>half the AI price, usually done within the hour, and you can close the app and come back later. Same rules, including the second look.</Text>
                          <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
                            <Button title={`This page (${pageIds.length})`} icon="time-outline" kind="soft" disabled={!pageIds.length} onPress={() => runBg(pageIds)} style={{ flex: 1, minHeight: 40 }} />
                            {d.filtered_total ? <Button title={`All ${d.filtered_total}`} icon="time-outline" kind="soft" onPress={() => runBg(null)} style={{ flex: 1, minHeight: 40 }} /> : null}
                          </View>
                        </View>) : null
                      ) : <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 10 }}>Running it in the background (half price, you can leave) needs the background worker turned on for this school.</Text>}
                    </View>
                  ) : null}
                  {bg ? (
                    <View style={{ marginTop: 10, padding: 12, borderRadius: 12, backgroundColor: tbg('#f0f9ff'), borderWidth: 1, borderColor: tbd('#bae6fd') }}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <Icon name={bgOn ? 'time-outline' : bg.stage === 'done' ? 'checkmark-circle' : 'alert-circle-outline'} size={18} color={tfg('#0369a1')} style={{ marginRight: 8 }} />
                        <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{(BG_STAGE[bg.stage] || bg.stage) + (bgOn && bg.batch_total ? ` · ${bg.done || 0} of ${bg.batch_total}` : '') + (bgOn ? '…' : '')}</Text>
                        {bgOn ? <Button title="Stop" kind="ghost" onPress={stopBg} style={{ minHeight: 36 }} />
                          : <Pressable onPress={() => setBg(null)} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={20} color={C.muted} /></Pressable>}
                      </View>
                      <View style={{ height: 8, borderRadius: 999, backgroundColor: C.line, marginTop: 8, overflow: 'hidden' }}>
                        <View style={{ width: `${bgOn ? (bg.batch_total ? Math.max(3, Math.round(((bg.done || 0) / bg.batch_total) * 100)) : 3) : 100}%`, height: '100%', backgroundColor: tfg('#0284c7'), borderRadius: 999 }} />
                      </View>
                      <Text style={{ color: C.slate, fontSize: 13, marginTop: 8 }}>
                        {`${bg.agree || 0} agree · ${bg.differ || 0} reported${bg.unsure ? ` · ${bg.unsure} unsure` : ''}${bg.with_solutions ? ` · ${bg.solutions || 0} solutions` : ''}${bg.skipped ? ` · ${bg.skipped} skipped` : ''}`}
                      </Text>
                      <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>{`${bg.message || ''}${bgOn ? ' You can leave this screen; it keeps going.' : ''}${bg.updated_at ? ` · updated ${String(bg.updated_at).replace('T', ' ').slice(0, 16)}` : ''}`}</Text>
                      {!bgOn && bg.differ ? <Button title="See the reported questions" icon="flag-outline" kind="soft" onPress={() => navigation.navigate('MockReports', { url: M + '/bank/reports' })} style={{ marginTop: 10, minHeight: 40 }} /> : null}
                    </View>
                  ) : null}
                  {ai ? (
                    <View style={{ marginTop: 10 }}>
                      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                        <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{ai.running ? 'Checking…' : ai.error || ai.stopped ? 'AI check stopped' : 'AI check finished'}</Text>
                        {ai.running ? <Button title="Stop" kind="ghost" onPress={() => { stopAi.current = true; }} style={{ minHeight: 36 }} />
                          : <Pressable onPress={() => setAi(null)} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={20} color={C.muted} /></Pressable>}
                      </View>
                      <View style={{ height: 8, borderRadius: 999, backgroundColor: C.line, marginTop: 8, overflow: 'hidden' }}>
                        <View style={{ width: `${ai.total ? Math.round((ai.done / ai.total) * 100) : 0}%`, height: '100%', backgroundColor: C.brand, borderRadius: 999 }} />
                      </View>
                      <Text style={{ color: C.muted, fontSize: 13, marginTop: 8 }}>
                        {`${ai.done}${ai.total ? ` of ${ai.total}` : ''} checked · ${ai.agree} agree · ${ai.differ} reported${ai.unsure ? ` · ${ai.unsure} unsure` : ''}${ai.sol ? ` · ${ai.sol} solutions written` : ''}`}{ai.error ? ` · ${ai.error}` : ''}
                      </Text>
                      {!ai.running && ai.differ ? <Button title="See the reported questions" icon="flag-outline" kind="soft" onPress={() => navigation.navigate('MockReports', { url: M + '/bank/reports' })} style={{ marginTop: 10, minHeight: 40 }} /> : null}
                    </View>
                  ) : null}
                </View>
              ) : null}
              {sel ? (
                <Pressable onPress={() => setSel(sel.length === all.length ? [] : all.map((x: any) => x.id))} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                  <Icon name={sel.length === all.length && all.length ? 'checkbox' : 'square-outline'} size={22} color={C.brand} style={{ marginRight: 8 }} />
                  <Text style={{ color: C.ink, fontWeight: '600' }}>{`Select all ${all.length} on this page`}</Text>
                </Pressable>
              ) : null}
              {d.passage_total ? (
                <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 17, marginTop: 4, marginBottom: 8 }}>Passages ({d.passage_total}){d.section ? ` · ${secLabel[d.section] || d.section}` : ''}</Text>
              ) : null}
              {(d.passages || []).map((x: any) => (
                <View key={x.p.id} style={{ marginBottom: 6 }}>
                  <View style={[s.card, { backgroundColor: tbg('#f8fafc') }]}>
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                      <View style={{ flex: 1 }}>
                        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 4 }}>
                          <Tag text={d.passage_kinds?.[x.p.id] || 'Passage'} bg="#e0e7ff" fg="#4338ca" />
                          {x.p.section ? <Tag text={secLabel[x.p.section] || x.p.section} /> : null}
                          <Tag text={`${(x.questions || []).length} question${(x.questions || []).length === 1 ? '' : 's'}`} />
                        </View>
                        {x.p.title ? <Text style={{ fontWeight: '700', color: C.ink }}>{x.p.title}</Text> : null}
                      </View>
                      {canEdit || canDel ? (
                        <ActionMenu title="Passage" items={[
                          canEdit && { icon: 'add-outline', label: 'Add a question to this passage', onPress: () => write({ passageId: x.p.id, section: x.p.section }) },
                          canEdit && { icon: 'create-outline', label: 'Edit passage', onPress: () => setPassage({ id: x.p.id, title: x.p.title || '', body: x.p.body || '', section: x.p.section, kind: x.p.kind }) },
                          canDel && { icon: 'trash-outline', label: 'Delete passage', danger: true, onPress: () => delPassage(x.p) },
                        ]} />
                      ) : null}
                    </View>
                    <Pressable onPress={() => setOpenP({ ...openP, [x.p.id]: !openP[x.p.id] })}>
                      <Text style={{ color: C.slate, lineHeight: 20 }} numberOfLines={openP[x.p.id] ? undefined : 6}>{plain(x.p.body)}</Text>
                      <Text style={{ color: C.brand, fontWeight: '700', marginTop: 4 }}>{openP[x.p.id] ? 'Show less' : 'Read the whole passage'}</Text>
                    </Pressable>
                    {x.p.image_url && canDrawMaths() ? <MathList items={[{ id: -x.p.id, num: '', html: '', image: figure(x.p.image_url), options: [] }]} flat={tbg('#f8fafc')} /> : null}
                  </View>
                  {(x.questions || []).map((y: any, i: number) => card(y, i + 1))}
                  {!x.questions?.length ? <Text style={{ color: C.muted, marginBottom: 10 }}>No questions on this passage yet.</Text> : null}
                </View>
              ))}
              {d.section === 'novel' && canEdit && (d.novel_cards || []).length ? <NovelAssign d={d} notify={notify} onDone={p.refresh} /> : null}
              {(d.standalone || []).length || !(d.passages || []).length ? (
                <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4, marginBottom: 8 }}>
                  <Text style={{ flex: 1, fontFamily: F.headSemi, color: C.ink, fontSize: 17 }}>Stand-alone questions ({pagination.total ?? (d.standalone || []).length}){d.section ? ` · ${secLabel[d.section] || d.section}` : ''}</Text>
                  {canEdit ? <Button title="Add" icon="add" kind="soft" onPress={() => write()} style={{ minHeight: 36 }} /> : null}
                </View>
              ) : null}
              {(d.standalone || []).map((x: any, i: number) => card(x, start + i + 1))}
              {!all.length && !(d.passages || []).length ? (
                <Blank icon="library-outline" title={filtered || d.section ? 'No questions match' : 'No questions yet'} text={filtered || d.section ? 'Change or clear the filters.' : 'Add questions here, paste a batch with Bulk import, or download past questions on the website.'}>
                  {!filtered && canEdit ? <Button title="Add question" icon="add" onPress={() => write()} style={{ marginTop: 12 }} /> : null}
                </Blank>
              ) : null}
              <Pager page={pg.page} pages={pg.pages} go={(n) => p.go({ page: n })} />
            </>
          )}
          <Sheet open={!!aiAsk} title="AI answer check" onClose={() => setAiAsk(null)}>
            {aiAsk ? (
              <>
                <Text style={{ color: C.slate, lineHeight: 20, marginBottom: 6 }}>
                  AI works out each question without seeing the key. A different answer is checked a second time; only when both runs agree is the question reported for you to check.
                </Text>
                <Check label="Write step-by-step solutions" sub="In “Why the answer is correct”, only where the AI agrees with the key." value={aiOpt.sol} onChange={(v) => setAiOpt({ ...aiOpt, sol: v })} />
                {aiOpt.sol ? <View style={{ marginLeft: 30 }}><Check label="Also replace solutions staff wrote" sub="Off: only empty ones and earlier AI ones are filled in." value={aiOpt.rep} onChange={(v) => setAiOpt({ ...aiOpt, rep: v })} /></View> : null}
                <Button title={`Check ${aiAsk.ids && aiAsk.ids.length === 1 ? 'this question' : `${(aiAsk.ids || []).length} questions`}`} icon="sparkles" onPress={() => { setAiOpen(true); runAi(aiAsk.ids); }} style={{ marginTop: 12 }} />
                {d.ai_batch_ok && !bgOn && aiAsk.ids && aiAsk.ids.length > 1 ? <Button title="Check them in the background (half price)" icon="time-outline" kind="soft" onPress={() => { const ids = aiAsk.ids; setAiAsk(null); runBg(ids); }} style={{ marginTop: 8 }} /> : null}
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!imp} title="Bulk import questions" onClose={() => setImp(null)}>
            {imp ? (
              <>
                <Text style={{ color: C.slate, lineHeight: 20, marginBottom: 8 }}>Paste one question per line: question | A | B | C | D | correct letter | topic (optional). For example: What is 2+2? | 3 | 4 | 5 | 6 | B | number</Text>
                <Select label="Default section" value={imp.default_section} blank="— None —" options={(d.sections || []).map((x: any) => ({ value: x.section, label: x.label }))} onChange={(v) => setImp({ ...imp, default_section: v })} />
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <View style={{ flex: 1 }}><Field label="Default year" value={imp.default_year} onChangeText={(v: string) => setImp({ ...imp, default_year: v })} placeholder="e.g. 2019" /></View>
                  <Select style={{ flex: 1 }} label="Exam body" value={imp.exam_body} options={['JAMB', 'WAEC', 'Both'].map((x) => ({ value: x, label: x }))} onChange={(v) => setImp({ ...imp, exam_body: v })} />
                </View>
                <Field label="Questions" value={imp.rows} onChangeText={(v: string) => setImp({ ...imp, rows: v })} multiline style={{ minHeight: 160 }} placeholder="What is 2+2? | 3 | 4 | 5 | 6 | B | number" />
                <Button title="Import" icon="document-attach-outline" busy={busy === 'import'} onPress={doImport} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!wipe} title="Delete questions" onClose={() => setWipe(null)}>
            {wipe ? (
              <>
                <Text style={{ color: C.slate, lineHeight: 20, marginBottom: 8 }}>{`Clear ${d.subject?.name || 'this subject'} (or part of it) and start again. Mocks already set keep their own copies.`}</Text>
                {(d.bank_sources || []).length ? (
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 10 }}>
                    {d.bank_sources.map((r: any) => <Tag key={r.source || 'none'} text={`${String(r.label).toUpperCase()}: ${r.count}`} />)}
                  </View>
                ) : null}
                <Select label="What to delete" value={wipe.scope} options={[
                  { value: 'all', label: `Everything in ${d.subject?.name || 'this subject'}` },
                  { value: 'untagged', label: `Only untagged (no topic)${d.bank_untagged ? ` — ${d.bank_untagged}` : ''}` },
                  { value: 'source', label: 'Only from a source…' },
                  { value: 'year', label: 'Only a year…' },
                ]} onChange={(v) => setWipe({ ...wipe, scope: v })} />
                {wipe.scope === 'source' ? <Select label="Source" value={wipe.source} options={(d.bank_sources || []).map((r: any) => ({ value: r.source, label: `${String(r.label).toUpperCase()} (${r.count})` }))} onChange={(v) => setWipe({ ...wipe, source: v })} /> : null}
                {wipe.scope === 'year' ? <Field label="Year" value={wipe.year} onChangeText={(v: string) => setWipe({ ...wipe, year: v })} placeholder="e.g. 2019" /> : null}
                <Button title="Delete matching" icon="trash" kind="danger" busy={busy === 'wipe'} onPress={doWipe} />
              </>
            ) : null}
          </Sheet>
          <Sheet open={!!passage} title={passage?.id ? 'Edit passage' : 'New passage'} onClose={() => setPassage(null)}>
            {passage ? (
              <>
                {!passage.id ? (
                  <>
                    <Select label="Type" value={passage.kind} options={[['comprehension', 'Comprehension passage'], ['cloze', 'Cloze passage'], ['summary', 'Summary passage'], ['oral', 'Oral / register'], ['general', 'Shared instruction']].map(([v, l]) => ({ value: v, label: l }))} onChange={(v) => setPassage({ ...passage, kind: v })} />
                    <Select label="Section" value={passage.section} blank="— None —" options={(d.sections || []).filter((x: any) => x.passage).map((x: any) => ({ value: x.section, label: x.label }))} onChange={(v) => setPassage({ ...passage, section: v })} />
                  </>
                ) : null}
                <Field label="Title (optional)" value={passage.title} onChangeText={(v: string) => setPassage({ ...passage, title: v })} placeholder="e.g. Passage I" />
                <Field label="Passage / instruction text" value={passage.body} onChangeText={(v: string) => setPassage({ ...passage, body: v })} multiline style={{ minHeight: 160 }} />
                <Button title="Save" icon="checkmark" onPress={savePassage} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** JAMB's coded syllabus for a subject: sections, topics and items with how many questions each has. */
export function MockBankSyllabusScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/bank/syllabus');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [open, setOpen] = useState<Record<string, boolean>>({});
  const [busy, setBusy] = useState('');
  const [q, setQ] = useState('');
  const run = async (key: string, url: string, fields: any, ask?: [string, string, string]) => {
    if (ask && !(await confirm(...ask))) return;
    setBusy(key);
    const r = await act(url, fields);
    setBusy('');
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
  };
  const importFile = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['application/json', 'text/csv', '*/*'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    setBusy('file');
    const x = await upload(M + '/bank/syllabus/import', { uri: a.uri, name: a.name, mimeType: a.mimeType, file: a.file }, { subject_id: d.subject_id });
    setBusy('');
    if (x.ok) { notify('success', x.message); p.refresh(); } else notify('error', x.error);
  };
  return (
    <PageView p={p}>{() => {
      const tree = d.tree || [];
      const bundled = Object.entries(d.bundled || {}) as [string, any][];
      const match = bundled.find(([, b]) => (b.target || '').toLowerCase() === (d.subject?.name || '').toLowerCase());
      const term = q.trim().toLowerCase();
      const years = Object.entries(d.year_cov || {}).sort((a, b) => b[0].localeCompare(a[0])) as [string, any][];
      return (
        <>
          <Head title="JAMB syllabus" sub={d.subject?.name ? `${d.subject.name}: stable codes every question is filed under` : 'Codes for every topic JAMB sets'}
            right={<ActionMenu items={[
              d.subject_id && { icon: 'cloud-upload-outline', label: tree.length ? 'Replace from a file (JSON / CSV)' : 'Import from a file (JSON / CSV)', onPress: importFile },
              d.subject_id && { icon: 'pricetag-outline', label: 'Questions not yet coded', onPress: () => navigation.navigate('MockUncoded', { url: withQuery(M + '/bank/uncoded', { subject_id: d.subject_id }) }) },
              d.syllabus && { icon: 'trash-outline', label: 'Clear this syllabus', danger: true, onPress: () => run('clear', M + '/bank/syllabus/clear', { subject_id: d.subject_id }, ['Clear the coded syllabus?', 'Questions keep their topic text but lose their codes until a syllabus is imported again.', 'Clear']) },
            ]} />} />
          {banner}
          <Select label="Subject" value={d.subject_id ?? ''} options={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name }))} onChange={(v) => p.go({ subject_id: v })} />
          {!tree.length ? (
            <Blank icon="git-network-outline" title="No coded syllabus yet" text="Import JAMB's syllabus to file every question under a stable code; mocks then follow JAMB's blueprint.">
              {match ? <Button title={`Load the bundled ${match[1].label} syllabus`} icon="sparkles" busy={busy === 'b'} onPress={() => run('b', M + '/bank/syllabus/import', { subject_id: d.subject_id, bundled: match[0] })} style={{ marginTop: 12 }} /> : null}
              <Button title="Import from a file" icon="cloud-upload-outline" kind="ghost" busy={busy === 'file'} onPress={importFile} style={{ marginTop: 8 }} />
            </Blank>
          ) : (
            <>
              <Tiles hero items={[{ label: 'Items covered', value: d.cover?.covered, sub: `of ${d.cover?.items}`, tone: d.cover?.items && d.cover.covered / d.cover.items >= 0.7 ? 'good' : 'mid' },
                { label: 'Questions coded', value: d.tagged_count, sub: `of ${d.total_questions_q}` }, { label: 'Years fully coded', value: d.years_done, sub: `of ${d.years_with_q}` }]} />
              {(d.blueprint || []).length ? (
                <Panel title="Paper blueprint" sub="Questions per section in a full mock">
                  <HBars rows={d.blueprint} max="auto" label={(b: any) => b.label} value={(b: any) => b.count} sub={(b: any) => (b.passage ? `${b.per_passage} per passage` : '')} />
                </Panel>
              ) : null}
              {years.length ? (
                <Panel title="Coding by year" sub="Past questions filed under a code">
                  {years.map(([y, v]) => (
                    <View key={y} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 5 }}>
                      <Text style={{ width: 56, color: C.slate, fontWeight: '600' }}>{y}</Text>
                      <View style={{ flex: 1, marginRight: 10 }}><Meter value={v.coded} max={v.total || 1} color={tfg(v.coded >= v.total ? C.good : C.brand)} /></View>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{v.coded}/{v.total}</Text>
                    </View>
                  ))}
                </Panel>
              ) : null}
              <Search value={q} onChange={setQ} placeholder="Find a topic, item or code" />
              {tree.map((sec: any) => {
                const topics = (sec.topics || []).map((t: any) => {
                  if (!term || `${t.code} ${t.name}`.toLowerCase().includes(term)) return t;
                  const items = (t.items || []).filter((it: any) => `${it.code} ${it.name}`.toLowerCase().includes(term));
                  return items.length ? { ...t, items, _force: true } : null;
                }).filter(Boolean);
                if (term && !topics.length) return null;
                return (
                  <View key={sec.code} style={{ marginBottom: 8 }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginVertical: 6 }}>
                      <Text style={{ flex: 1, fontFamily: F.headSemi, fontSize: 16, color: C.ink }}>{sec.name}</Text>
                      <Badge text={`${sec.banked} questions`} tint={sec.banked ? 'indigo' : 'slate'} />
                    </View>
                    {topics.map((t: any) => {
                      const isOpen = open[t.code] || t._force;
                      return (
                        <View key={t.code} style={[s.card, { paddingVertical: 10 }]}>
                          <Pressable onPress={() => setOpen({ ...open, [t.code]: !open[t.code] })} style={{ flexDirection: 'row', alignItems: 'center' }}>
                            <View style={{ marginRight: 12 }}><LetterTile text={t.name} by={t.code} size={38} /></View>
                            <View style={{ flex: 1 }}>
                              <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{t.name}</Text>
                              <Text style={{ color: C.muted, fontSize: 12 }}>{t.code} · {t.items?.length || 0} items</Text>
                            </View>
                            <Text style={{ fontFamily: F.head, fontSize: 17, color: tfg(t.banked ? C.brand : C.faint) }}>{t.banked}</Text>
                            <Icon name={isOpen ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} style={{ marginLeft: 8 }} />
                          </Pressable>
                          {isOpen ? (t.items || []).map((it: any) => (
                            <Pressable key={it.code} onPress={() => navigation.navigate('MockBank', { url: withQuery(M + '/bank', { subject_id: d.subject_id, topic: t.name, subtopic: it.name }) })}
                              style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 9, marginLeft: 50, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9') }}>
                              <View style={{ flex: 1 }}>
                                <Text style={{ color: C.slate }}>{it.name}</Text>
                                <Text style={{ color: C.faint, fontSize: 11.5 }}>{it.code}</Text>
                              </View>
                              <Text style={{ fontWeight: '700', color: tfg(it.banked ? C.ink : C.bad), marginLeft: 8 }}>{it.banked || 'none'}</Text>
                            </Pressable>
                          )) : null}
                        </View>
                      );
                    })}
                  </View>
                );
              })}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

/** Questions with no syllabus code yet: tick some and file them under an item. */
export function MockUncodedScreen({ route }: any) {
  const p = useSite(route.params?.url || M + '/bank/uncoded');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [picked, setPicked] = useState<number[]>([]);
  const [code, setCode] = useState<string | null>(null);
  const [q, setQ] = useState<string | null>(null);
  const timer = useRef<any>(null);
  const onSearch = (v: string) => { setQ(v); clearTimeout(timer.current); timer.current = setTimeout(() => afterTouch(() => p.go({ q: v, page: 1 })), 450); };
  const assign = async (c: string) => {
    const r = await act(M + '/bank/uncoded/assign', { subject_id: d.subject_id, code: c, ids: picked });
    if (r.ok) { notify('success', r.message); setPicked([]); setCode(null); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p} footer={() => picked.length ? (
      <SaveBar text={`${picked.length} ticked`} sub="File them under a syllabus item">
        <Button title="Choose item" icon="pricetag" onPress={() => setCode('')} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const qs = d.questions || [];
      const pg = d.pagination || {};
      const tree = d.tree || [];
      const term = (code || '').trim().toLowerCase();
      return (
        <>
          <Head title="Not yet coded" sub={`${d.total_uncoded} question${d.total_uncoded === 1 ? '' : 's'} with no JAMB syllabus code`} />
          {banner}
          {(d.subjects || []).length ? <Chips value={d.subject_id ?? ''} onChange={(v) => { setPicked([]); p.go({ subject_id: v, page: 1, was: '', year: '' }); }} items={d.subjects.map((x: any) => ({ value: x.id, label: x.name, count: d.counts?.[x.id] || 0 }))} /> : null}
          {d.subject_id ? (
            <>
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Select style={{ flex: 1 }} label="Old topic" value={d.was || ''} blank="Any" options={(d.was_topics || []).map(([t, n]: any) => ({ value: t, label: `${t} (${n})` }))} onChange={(v) => p.go({ was: v, page: 1 })} />
                <Select style={{ flex: 1 }} label="Year" value={d.year || ''} blank="Any" options={(d.years || []).map((y: string) => ({ value: y, label: y }))} onChange={(v) => p.go({ year: v, page: 1 })} />
              </View>
              <Search value={q ?? d.search ?? ''} onChange={onSearch} placeholder="Search question text" />
              {qs.length ? (
                <View style={{ flexDirection: 'row', marginBottom: 8 }}>
                  <Text style={{ flex: 1, color: C.slate }}>{pg.total} to code</Text>
                  <Pressable hitSlop={8} onPress={() => setPicked(picked.length === qs.length ? [] : qs.map((x: any) => x.id))}><Text style={{ color: C.brand, fontWeight: '700' }}>{picked.length === qs.length ? 'Untick all' : 'Tick this page'}</Text></Pressable>
                </View>
              ) : null}
              <QList qs={qs} start={(pg.page - 1) * 25} sel={picked} onTap={(id) => setPicked(picked.includes(id) ? picked.filter((x) => x !== id) : [...picked, id])}
                meta={(x: any) => [x.topic && `was: ${x.topic}`, x.exam_year].filter(Boolean).join(' · ')} />
              {!qs.length ? <Blank icon="checkmark-done-outline" title="Everything here is coded" text={tree.length ? 'Every question in this subject has a syllabus code.' : 'Import this subject\'s JAMB syllabus first.'} /> : null}
              <Pager page={pg.page} pages={pg.pages} go={(n) => p.go({ page: n })} />
            </>
          ) : <Blank icon="git-network-outline" title="No coded syllabus yet" text="Import a subject's JAMB syllabus, then its questions show here to code." />}
          <Sheet open={code !== null} title="File under" onClose={() => setCode(null)}>
            <Search value={code || ''} onChange={setCode} placeholder="Find an item" />
            {tree.map((t: any) => {
              const items = (t.subtopics || []).filter((x: any) => !term || `${t.title} ${x.title} ${x.id}`.toLowerCase().includes(term));
              if (!items.length) return null;
              return (
                <View key={t.id} style={{ marginBottom: 8 }}>
                  <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 4 }}>{t.title}</Text>
                  {items.map((x: any) => (
                    <Pressable key={x.id} onPress={() => assign(x.id)} style={({ pressed }) => [{ paddingVertical: 8, paddingHorizontal: 10, borderRadius: 8, backgroundColor: tbg(pressed ? '#eef2ff' : '#f8fafc'), marginBottom: 4 }]}>
                      <Text style={{ color: C.slate }}>{x.title}</Text>
                      <Text style={{ color: C.faint, fontSize: 11.5 }}>{x.id}</Text>
                    </Pressable>
                  ))}
                </View>
              );
            })}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** How the bank spreads across topics, years and exams — and the gaps. */
export function MockBankAnalyticsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/bank/analytics');
  const d = p.data;
  const [tab, setTab] = useState('topics');
  return (
    <PageView p={p}>{() => {
      const a = d.data || {};
      return (
        <>
          <Head title="Bank analytics" sub={d.subject ? `${d.subject.name} · ${a.total || 0} questions` : 'Pick a subject'} />
          <Chips value={d.subject_id ?? ''} onChange={(v) => p.go({ subject_id: v })} items={(d.subjects || []).map((x: any) => ({ value: x.id, label: x.name, count: d.subject_counts?.[x.id] || 0 }))} />
          {a.total ? (
            <>
              <Tiles hero items={[{ label: 'Questions', value: a.total }, { label: 'No topic', value: a.untagged, tone: a.untagged ? 'mid' : 'good' }, { label: 'Years', value: (a.by_year || []).length }]} />
              {(a.by_year || []).length ? (
                <Panel title="By year" sub="Past questions banked per paper year">
                  <HBars rows={[...a.by_year].sort((x: any, y: any) => y.year - x.year)} max="auto" label={(r: any) => String(r.year || 'No year')} value={(r: any) => r.count} />
                </Panel>
              ) : null}
              {(a.by_exam_body || []).length > 1 ? (
                <Panel title="By exam">
                  <HBars rows={a.by_exam_body} max="auto" label={(r: any) => r.body || '—'} value={(r: any) => r.count} />
                </Panel>
              ) : null}
              {(a.gaps?.topics || []).length || (a.gaps?.subtopics || []).length ? (
                <Banner tone="warn" text={`Gaps: ${[...(a.gaps.topics || []), ...(a.gaps.subtopics || [])].slice(0, 8).map((g: any) => (typeof g === 'string' ? g : g.name || g.topic || g.subtopic)).join(', ')}${(a.gaps.topics.length + a.gaps.subtopics.length) > 8 ? '…' : ''} have no questions yet.`} />
              ) : null}
              {(a.cold_topics || []).length ? <Banner tone="info" text={`Not set recently: ${a.cold_topics.slice(0, 8).map((g: any) => (typeof g === 'string' ? g : g.topic)).join(', ')}.`} /> : null}
              <Seg value={tab} onChange={setTab} options={[{ value: 'topics', label: 'Topics', count: (a.topics || []).length }, { value: 'subtopics', label: 'Sub-topics', count: (a.subtopics || []).length }]} />
              {(tab === 'topics' ? a.topics || [] : a.subtopics || []).map((t: any, i: number) => (
                <Pressable key={i} onPress={() => navigation.navigate('MockBank', { url: withQuery(M + '/bank', { subject_id: d.subject_id, topic: t.topic, subtopic: t.subtopic || '' }) })} style={s.card}>
                  <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                    <View style={{ marginRight: 12 }}><LetterTile text={t.subtopic || t.topic} by={t.topic} size={38} /></View>
                    <View style={{ flex: 1 }}>
                      <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{t.subtopic || t.topic}</Text>
                      {t.subtopic ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{t.topic}</Text> : null}
                    </View>
                    {t.cold ? <Badge text="Not set lately" tint="amber" /> : null}
                    <Text style={{ fontFamily: F.head, fontSize: 18, color: C.brand, marginLeft: 8 }}>{t.count}</Text>
                  </View>
                  <View style={{ marginTop: 6 }}><Meter value={t.pct} max={Math.max(...(tab === 'topics' ? a.topics : a.subtopics).map((x: any) => x.pct), 1)} /></View>
                  <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>{t.pct}% of the bank{t.years?.length ? ` · set in ${t.years.slice(0, 6).join(', ')}${t.years.length > 6 ? '…' : ''}` : ''}</Text>
                </Pressable>
              ))}
            </>
          ) : <Blank icon="analytics-outline" title="Nothing banked yet" text="Analytics show once this subject has questions." />}
        </>
      );
    }}</PageView>
  );
}

/** Questions that need a picture before a mock can use them — laid out like
 * the website: tiles, filters, each question in full with its own actions,
 * fetching diagrams from myschool.ng and the AI check. */
type Fetched = { status: string; message?: string; url?: string; image_url?: string; busy?: boolean; tries?: number };

/** Put a question (with its passage) and its options on the clipboard as plain text. */
async function copyQuestion(q: any, passage?: any) {
  const lines = [
    passage?.body ? `${passage.title || 'Passage'}\n${plain(passage.body)}\n` : '',
    plain(q.question_text),
    ...(q.question_type === 'theory' ? [] : opts(q).map((o) => `${o.L}. ${plain(o.html)}`)),
  ].filter(Boolean);
  await Clipboard.setStringAsync(lines.join('\n'));
}

export function MockNeedsImagesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/bank/needs-images');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [sel, setSel] = useState<number[] | null>(null);
  const [q, setQ] = useState<string | null>(null);
  const [how, setHow] = useState(false);
  const [openPassage, setOpenPassage] = useState<Record<number, boolean>>({});
  const [busy, setBusy] = useState('');
  const [copied, setCopied] = useState<number | null>(null);
  const [saving, setSaving] = useState<number | null>(null);
  const copyQ = async (x: any) => {
    await copyQuestion(x, d.passages?.[x.id]);
    setCopied(x.id); setTimeout(() => setCopied((c) => (c === x.id ? null : c)), 1800);
  };
  useEffect(() => {
    if (q == null || q === (d?.search || '')) return;
    const t = setTimeout(() => afterTouch(() => p.go({ q, page: 1 })), 450);
    return () => clearTimeout(t);
  }, [q]);
  const done = (r: any) => { if (r.ok) { notify('success', r.message); setSel(null); p.refresh(); } else notify('error', r.error); };
  const addPicture = async (x: any) => {
    const r = await ImagePicker.launchImageLibraryAsync({ mediaTypes: ['images'], quality: 0.85 });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    setBusy(`${x.id}:up`);
    done(await upload(`${M}/bank/question/${x.id}/set-image`, { uri: a.uri, name: a.fileName || 'figure.jpg', mimeType: a.mimeType || 'image/jpeg', file: a.file }, {}, 'image'));
    setBusy('');
  };
  const notNeeded = async (x: any) => {
    setBusy(`${x.id}:no`);
    const r = await act(`${M}/bank/question/${x.id}/set-image`, { dismiss: '1' });
    setBusy('');
    done(r.ok ? { ...r, message: r.message || 'Marked as not needing a picture.' } : r);
  };
  const bulk = async (action: string, ids?: number[]) => {
    const ask: Record<string, [string, string, string]> = {
      dismiss: ['Mark as not needing a picture?', 'They go back into the exam pool as they are.', 'Mark'],
      delete: ['Delete these questions?', 'They are removed from the bank.', 'Delete'],
      dismiss_all: ['Mark every matching question as fine?', `All ${d.matching} go back into the exam pool as they are.`, 'Mark all'],
    };
    if (!(await confirm(...ask[action]))) return;
    done(await act(M + '/bank/needs-images/bulk', { action, question_ids: (ids || []).join(','), subject_id: d.subject_id || '', year: d.year || '', exam_body: d.exam_body || '', q: d.search || '' }));
  };
  const repair = async () => {
    setBusy('repair');
    const r = await act(M + '/bank/images/repair');
    setBusy('');
    if (r.ok) { notify('success', r.message || 'Done.'); p.refresh(); } else notify('error', r.error);
  };

  // Fetch diagrams from myschool.ng, one question at a time (like the website).
  const [fetched, setFetched] = useState<Record<number, Fetched>>({});
  const [fq, setFq] = useState<{ running: boolean; done: number; total: number; got: number; stopped?: boolean } | null>(null);
  const stopFetch = useRef(false);
  const fetchOne = async (id: number): Promise<string> => {
    for (let tries = 0; ; tries++) {
      setFetched((f) => ({ ...f, [id]: { status: 'busy', busy: true, tries } }));
      const r: any = await act(`${M}/bank/question/${id}/fetch-figure`);
      if (!r.ok && !r.status) { setFetched((f) => ({ ...f, [id]: { status: 'error', message: r.error || 'Network problem — try again.' } })); return 'error'; }
      if (r.status === 'searching' && tries < 12 && !stopFetch.current) continue;
      setFetched((f) => ({ ...f, [id]: { status: r.status, message: r.message, url: r.url, image_url: r.image_url } }));
      return r.status;
    }
  };
  const fetchMany = async (ids: number[]) => {
    if (fq?.running || !ids.length) return;
    stopFetch.current = false;
    setSel(null);
    let n = 0, got = 0;
    setFq({ running: true, done: 0, total: ids.length, got: 0 });
    for (const id of ids) {
      if (stopFetch.current) break;
      if ((await fetchOne(id)) === 'attached') got++;
      n++;
      setFq({ running: true, done: n, total: ids.length, got });
    }
    setFq({ running: false, done: n, total: ids.length, got, stopped: stopFetch.current });
    if (got) notify('success', `Added ${got} picture${got === 1 ? '' : 's'} from myschool.ng. Refresh to see the list without them.`);
  };
  const fetchSingle = async (id: number) => {
    stopFetch.current = false;
    await fetchOne(id);
  };

  // AI check: does each question really need a picture? Cleared ones leave the list.
  const [ai, setAi] = useState<{ running: boolean; done: number; total: number; cleared: number; stopped?: boolean; error?: string } | null>(null);
  const [aiNotes, setAiNotes] = useState<Record<number, { ok: boolean; why: string }>>({});
  const stopAi = useRef(false);
  const runAi = async (ids?: number[]) => {
    if (ai?.running) return;
    if (!ids && !(await confirm(`Ask AI about all ${d.matching ?? ''} matching questions?`, "The ones it is sure don't need a picture are cleared. The rest stay in the list.", 'Check'))) return;
    stopAi.current = false;
    setSel(null);
    let done = 0, cleared = 0, after = 0, i = 0, total = ids ? ids.length : 0, error = '';
    setAi({ running: true, done, total, cleared });
    while (!stopAi.current) {
      let r: any;
      if (ids) {
        const chunk = ids.slice(i, i + 8); i += chunk.length;
        if (!chunk.length) break;
        r = await act(M + '/bank/needs-images/ai-check', { question_ids: chunk.join(',') });
      } else {
        r = await act(M + '/bank/needs-images/ai-check', { scope: 'all', after, subject_id: d.subject_id || '', year: d.year || '', exam_body: d.exam_body || '', q: d.search || '' });
      }
      if (!r.ok) { error = r.error; break; }
      done += r.checked || 0;
      if (!ids) { total = done + (r.remaining || 0); if (r.after) after = r.after; }
      cleared += (r.cleared || []).length;
      const notes: Record<number, { ok: boolean; why: string }> = {};
      (r.cleared || []).forEach((x: any) => { notes[x.id] = { ok: true, why: x.why }; });
      (r.kept || []).forEach((x: any) => { notes[x.id] = { ok: false, why: x.why }; });
      setAiNotes((n) => ({ ...n, ...notes }));
      setAi({ running: true, done, total, cleared });
      if (ids ? i >= ids.length : r.done) break;
    }
    setAi({ running: false, done, total, cleared, stopped: stopAi.current, error });
    if (error) notify('error', error);
    else notify('success', cleared ? `AI cleared ${cleared} question${cleared === 1 ? '' : 's'} that don't need a picture. The rest stay here.` : 'AI found no false alarms: every checked question needs a picture.');
    if (cleared) p.refresh();
  };

  const Progress = ({ icon, title, running, pct, text, onStop, onClose }: any) => (
    <View style={[s.card, { borderWidth: 1, borderColor: tbd('#c7d2fe') }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Icon name={icon} size={18} color={C.brand} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{title}</Text>
        {running ? <Button title="Stop" kind="ghost" onPress={onStop} style={{ minHeight: 36 }} />
          : <Pressable onPress={onClose} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={20} color={C.muted} /></Pressable>}
      </View>
      <View style={{ height: 8, borderRadius: 999, backgroundColor: C.line, marginTop: 10, overflow: 'hidden' }}>
        <View style={{ width: `${pct}%`, height: '100%', backgroundColor: C.brand, borderRadius: 999 }} />
      </View>
      <Text style={{ color: C.muted, fontSize: 13, marginTop: 8 }}>{text}</Text>
    </View>
  );

  return (
    <PageView p={p} footer={() => sel ? (
      <SaveBar text={`${sel.length} selected`} sub="Tick questions to act on them together" onClose={() => setSel(null)}>
        <View style={{ flex: 1, gap: 8 }}>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button title="Fetch from myschool" icon="cloud-download-outline" disabled={!sel.length} onPress={() => fetchMany(sel)} style={{ minHeight: 46, flex: 1.4 }} />
            <Button title="Ask AI" icon="sparkles-outline" kind="soft" disabled={!sel.length} onPress={() => runAi(sel)} style={{ minHeight: 46, flex: 1 }} />
          </View>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button title="No image needed" icon="checkmark" kind="soft" disabled={!sel.length} onPress={() => bulk('dismiss', sel)} style={{ minHeight: 46, flex: 1.4 }} />
            <Button title="Delete" kind="danger" disabled={!sel.length} onPress={() => bulk('delete', sel)} style={{ minHeight: 46, flex: 1 }} />
          </View>
        </View>
      </SaveBar>
    ) : null}>{() => {
      const qs = d.questions || [];
      const pg = d.pagination || {};
      const edit = canWrite(d, 'mock_jamb_bank_edit');
      const counts: any[] = d.subject_counts || [];
      const top = counts.length ? counts.reduce((m: any, x: any) => (x[2] > m[2] ? x : m), counts[0]) : null;
      const filtered = !!(d.subject_id || d.year || d.exam_body || d.search);
      const running = !!(fq?.running || ai?.running);
      const ids = qs.map((x: any) => x.id);
      const Card: any = sel ? Pressable : View;   // a card only takes taps while selecting
      return (
        <>
          <Head title="Questions needing images" sub={d.total ? `${d.total} question${d.total === 1 ? '' : 's'} waiting for a picture` : 'Every question that needs a picture has one'}
            right={<ActionMenu items={[
              edit && qs.length && { icon: 'checkbox-outline', label: 'Select questions', onPress: () => setSel([]) },
              edit && qs.length && { icon: 'cloud-download-outline', label: `Fetch this page from myschool (${qs.length})`, onPress: () => fetchMany(ids) },
              edit && qs.length && { icon: 'sparkles-outline', label: `Check all ${d.matching ?? ''} with AI`, onPress: () => runAi() },
              edit && d.matching && !d.search && { icon: 'checkmark-done-outline', label: `Mark all ${d.matching} as fine`, onPress: () => bulk('dismiss_all') },
              edit && d.external && { icon: 'construct-outline', label: 'Fix broken pictures', onPress: repair },
              { icon: 'library-outline', label: 'Back to the question bank', onPress: () => navigation.navigate('MockBank', { url: M + '/bank' }) },
            ]} />} />
          {banner}
          {fq ? <Progress icon="cloud-download" title={fq.running ? 'Fetching from myschool.ng…' : fq.stopped ? 'Fetching stopped' : 'Fetching finished'} running={fq.running}
            pct={fq.total ? Math.round((fq.done / fq.total) * 100) : 0} text={`${fq.done} of ${fq.total} checked · ${fq.got} added`}
            onStop={() => { stopFetch.current = true; }} onClose={() => { setFq(null); if (fq.got) p.refresh(); }} /> : null}
          {ai ? <Progress icon="sparkles" title={ai.running ? 'AI is checking…' : ai.error || ai.stopped ? 'AI check stopped' : 'AI check finished'} running={ai.running}
            pct={ai.total ? Math.round((ai.done / ai.total) * 100) : 0}
            text={`${ai.done}${ai.total ? ` of ${ai.total}` : ''} checked · ${ai.cleared} don't need a picture${ai.error ? ` · ${ai.error}` : ''}`}
            onStop={() => { stopAi.current = true; }} onClose={() => setAi(null)} /> : null}
          <Tiles hero items={[
            { label: 'Need a picture', value: d.total ?? 0, sub: 'held out of exams', tone: d.total ? 'mid' : 'good' },
            { label: 'Subjects', value: counts.length, sub: top ? `${top[1]} has the most` : '—' },
            { label: 'Showing', value: d.matching ?? 0, sub: filtered ? 'with these filters' : 'all of them' },
            { label: 'Ruled not needed', value: d.dismissed ?? 0, sub: 'false alarms cleared' },
          ]} />
          {d.external ? (
            <View style={[s.card, { backgroundColor: tbg('#fffbeb') }]}>
              <View style={{ flexDirection: 'row' }}>
                <View style={{ marginRight: 12 }}><IconDot icon="warning-outline" tone="amber" /></View>
                <Text style={{ flex: 1, color: tfg('#92400e'), lineHeight: 19 }}>
                  {`${d.external} picture${d.external === 1 ? ' still links' : 's still link'} to another website, so ${d.external === 1 ? 'it shows' : 'they show'} as broken. Save copies on this server.`}
                </Text>
              </View>
              {edit ? <Button title="Fix broken pictures" icon="construct-outline" kind="soft" busy={busy === 'repair'} onPress={repair} style={{ marginTop: 10 }} /> : null}
            </View>
          ) : null}
          {counts.length ? <Chips value={d.subject_id ?? ''} onChange={(v) => p.go({ subject_id: v, page: 1 })}
            items={[{ value: '', label: 'All subjects', count: d.total }, ...counts.map((x: any) => ({ value: x[0], label: x[1] || d.subj_name?.[x[0]] || String(x[0]), count: x[2] }))]} /> : null}
          <Search value={q ?? d.search ?? ''} onChange={setQ} placeholder="Search the question text" />
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Select style={{ flex: 1 }} label="Year" value={d.year || ''} blank="Any" options={(d.years || []).map((y: any) => ({ value: y, label: String(y) }))} onChange={(v) => p.go({ year: v, page: 1 })} />
            <Select style={{ flex: 1 }} label="Exam" value={d.exam_body || ''} blank="Any" options={[{ value: 'JAMB', label: 'JAMB' }, { value: 'WAEC', label: 'WAEC' }, { value: 'Both', label: 'Both' }]} onChange={(v) => p.go({ exam_body: v, page: 1 })} />
            <Select style={{ flex: 0.8 }} label="Per page" value={String(d.per_page || 20)} options={[20, 40, 50, 100, 150, 200, 250, 300].map((n) => ({ value: String(n), label: String(n) }))} onChange={(v) => p.go({ per_page: v, page: 1 })} />
          </View>
          {filtered ? <Button title="Clear filters" icon="close" kind="ghost" onPress={() => { setQ(''); p.go({ subject_id: '', year: '', exam_body: '', q: '', page: 1 }); }} style={{ marginBottom: 10 }} /> : null}
          <Pressable onPress={() => setHow(!how)} style={[s.card, { paddingVertical: 12 }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ marginRight: 12 }}><IconDot icon="help-circle-outline" tone="sky" /></View>
              <Text style={{ flex: 1, color: C.ink, fontFamily: F.semi, fontSize: 15 }}>How this works</Text>
              <Icon name={how ? 'chevron-up' : 'chevron-down'} size={18} color={C.faint} />
            </View>
            {how ? (
              <Text style={{ color: C.slate, lineHeight: 20, marginTop: 6 }}>
                {'Questions that mention a diagram, graph or figure the bank doesn\'t have are kept out of mocks until a picture is added.\n\n• Fetch from myschool finds the same question on myschool.ng and attaches its diagram.\n• Upload adds a picture from your phone.\n• No image needed puts the question back into the exam pool as it is.\n• Ask AI checks whether a question really needs a picture and clears the false alarms.'}
              </Text>
            ) : null}
          </Pressable>
          {(pg.pages || 1) > 1 ? (
            <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
              <Pressable disabled={pg.page <= 1} onPress={() => p.go({ page: pg.page - 1 })} hitSlop={8} accessibilityLabel="Previous page"
                style={{ padding: 9, borderRadius: 12, backgroundColor: C.card, opacity: pg.page <= 1 ? 0.35 : 1 }}>
                <Icon name="chevron-back" size={18} color={C.ink} /></Pressable>
              <Text style={{ flex: 1, textAlign: 'center', color: C.slate, fontSize: 13 }}>
                {`${(pg.page - 1) * (d.per_page || 20) + 1}–${(pg.page - 1) * (d.per_page || 20) + qs.length} of ${pg.total} · page ${pg.page} of ${pg.pages}`}</Text>
              <Pressable disabled={pg.page >= pg.pages} onPress={() => p.go({ page: pg.page + 1 })} hitSlop={8} accessibilityLabel="Next page"
                style={{ padding: 9, borderRadius: 12, backgroundColor: C.card, opacity: pg.page >= pg.pages ? 0.35 : 1 }}>
                <Icon name="chevron-forward" size={18} color={C.ink} /></Pressable>
            </View>
          ) : null}
          {sel ? (
            <Pressable onPress={() => setSel(sel.length === ids.length ? [] : ids)} style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
              <Icon name={sel.length === ids.length && ids.length ? 'checkbox' : 'square-outline'} size={22} color={C.brand} style={{ marginRight: 8 }} />
              <Text style={{ color: C.ink, fontWeight: '600' }}>{`Select all ${ids.length} on this page`}</Text>
            </Pressable>
          ) : null}
          {qs.map((x: any, i: number) => {
            const passage = d.passages?.[x.id];
            const src = d.sources?.[x.id];
            const f = fetched[x.id];
            const note = aiNotes[x.id];
            const on = !!sel?.includes(x.id);
            const theory = x.question_type === 'theory';
            const chips = [d.subj_name?.[x.subject_id], (x.exam_body || x.exam_year) && `${x.exam_body || ''}${x.exam_year ? ` ${x.exam_year}` : ''}`.trim(), d.labels?.[x.id]].filter(Boolean);
            const tone = f && (f.status === 'attached' ? ['#dcfce7', '#15803d', 'checkmark-circle'] : f.status === 'busy' ? ['#eef2ff', C.brand, 'sync'] : ['no_image', 'not_found', 'searching'].includes(f.status) ? ['#fef3c7', '#b45309', 'warning'] : ['#fee2e2', '#b91c1c', 'close-circle']);
            return (
              <Card key={x.id} {...(sel ? { onPress: () => setSel(on ? sel.filter((y) => y !== x.id) : [...sel, x.id]) } : {})}
                style={[s.card, { paddingBottom: 12 }, on && { borderWidth: 2, borderColor: C.brand }]}>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                  {sel ? <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={C.brand} style={{ marginRight: 8 }} /> : null}
                  <View style={{ minWidth: 30, height: 30, paddingHorizontal: 6, borderRadius: 10, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center', marginRight: 10 }}>
                    <Text style={{ fontFamily: F.bold, color: C.brand, fontSize: 13 }}>{(pg.page - 1) * (d.per_page || 20) + i + 1}</Text>
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontFamily: F.semi, fontSize: 14.5, color: C.ink }} numberOfLines={1}>{chips[0] || 'Question'}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{[...chips.slice(1), `#${x.id}`].join(' · ')}</Text>
                  </View>
                </View>
                {d.reasons?.[x.id] ? (
                  <View style={{ flexDirection: 'row', alignItems: 'center', alignSelf: 'flex-start', backgroundColor: tbg('#fef3c7'), borderRadius: 10, paddingHorizontal: 10, paddingVertical: 5, marginBottom: 10 }}>
                    <Icon name="image-outline" size={14} color={tfg('#b45309')} />
                    <Text style={{ color: tfg('#b45309'), fontFamily: F.semi, fontSize: 12.5, marginLeft: 6 }}>{d.reasons[x.id]}</Text>
                  </View>
                ) : null}
                {passage ? (
                  <Pressable onPress={() => setOpenPassage({ ...openPassage, [x.id]: !openPassage[x.id] })} style={{ marginBottom: 6 }}>
                    <Text style={{ color: C.brand, fontWeight: '700' }}>{openPassage[x.id] ? '▾' : '▸'} {passage.title || 'Passage'}</Text>
                    {openPassage[x.id] ? <Text style={{ color: C.slate, lineHeight: 20, marginTop: 4 }}>{plain(passage.body)}</Text> : null}
                  </Pressable>
                ) : null}
                <QBody x={x} theory={theory} />
                {f && tone ? (
                  <View style={{ backgroundColor: tbg(tone[0]), borderRadius: 10, padding: 10, marginTop: 10 }}>
                    <View style={{ flexDirection: 'row' }}>
                      <Icon name={tone[2] as any} size={17} color={tfg(tone[1])} style={{ marginRight: 7, marginTop: 1 }} />
                      <Text style={{ flex: 1, color: tfg(tone[1]), lineHeight: 19, fontWeight: '600' }}>
                        {f.busy ? (f.tries ? 'Still searching myschool.ng…' : 'Looking for this question on myschool.ng…') : (f.message || 'Something went wrong.')}
                      </Text>
                    </View>
                    {f.url ? <Pressable onPress={() => Linking.openURL(f.url!)}><Text style={{ color: C.brand, fontWeight: '700', marginTop: 6 }}>Open on myschool.ng ›</Text></Pressable> : null}
                    {f.image_url && canDrawMaths() ? (
                      <MathList items={[{ id: -x.id, num: '', html: '', image: figure(f.image_url), options: [] }]} flat={tbg(tone[0])} />
                    ) : null}
                  </View>
                ) : null}
                {note ? (
                  <View style={{ backgroundColor: tbg(note.ok ? '#dcfce7' : '#eef2ff'), borderRadius: 10, padding: 10, marginTop: 10, flexDirection: 'row' }}>
                    <Icon name="sparkles" size={16} color={tfg(note.ok ? '#15803d' : C.brand)} style={{ marginRight: 7, marginTop: 1 }} />
                    <Text style={{ flex: 1, color: tfg(note.ok ? '#15803d' : '#3730a3'), lineHeight: 19 }}>{`AI: ${note.ok ? 'no picture needed' : 'needs a picture'} — ${note.why}`}</Text>
                  </View>
                ) : null}
                {!sel ? (
                  <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
                    <Button title={copied === x.id ? 'Copied' : theory ? 'Copy question' : 'Copy question & options'} icon={copied === x.id ? 'checkmark' : 'copy-outline'}
                      kind="ghost" onPress={() => copyQ(x)} style={{ flex: 1.4 }} />
                    {f?.image_url || x.image_url ? (
                      <Button title="Save picture" icon="download-outline" kind="ghost" busy={saving === x.id}
                        onPress={async () => { setSaving(x.id); await saveImage(f?.image_url || x.image_url, `question-${x.id}`); setSaving(null); }} style={{ flex: 1 }} />
                    ) : null}
                  </View>
                ) : null}
                {edit && !sel ? (
                  <View style={{ marginTop: 8, gap: 8 }}>
                    <View style={{ flexDirection: 'row', gap: 8 }}>
                      <Button title="Fetch from myschool" icon="cloud-download-outline" busy={!!f?.busy} disabled={running || f?.status === 'attached'} onPress={() => fetchSingle(x.id)} style={{ flex: 1.4 }} />
                      <Button title="Upload" icon="image-outline" kind="soft" busy={busy === `${x.id}:up`} onPress={() => addPicture(x)} style={{ flex: 1 }} />
                    </View>
                    <View style={{ flexDirection: 'row', gap: 8 }}>
                      <Button title="No image needed" icon="checkmark" kind="ghost" busy={busy === `${x.id}:no`} onPress={() => notNeeded(x)} style={{ flex: 1.4 }} />
                      <Button title="Ask AI" icon="sparkles-outline" kind="ghost" disabled={running} onPress={() => runAi([x.id])} style={{ flex: 1 }} />
                    </View>
                    <View style={{ flexDirection: 'row', gap: 8 }}>
                      {src ? <Button title={d.source_exact?.[x.id] ? 'myschool.ng' : 'Find on myschool.ng'} icon="open-outline" kind="ghost" onPress={() => Linking.openURL(src)} style={{ flex: 1.4 }} /> : null}
                      <Button title="Edit" icon="create-outline" kind="ghost" onPress={() => navigation.navigate('CbtQuestionEditor', { mock: { questionId: x.id } })} style={{ flex: 1 }} />
                    </View>
                  </View>
                ) : null}
              </Card>
            );
          })}
          {!qs.length ? <Blank icon="image-outline" title={filtered ? 'Nothing matches these filters' : 'Nothing waiting'} text="Questions that mention a figure the bank doesn't have show here." /> : null}
          <Pager page={pg.page} pages={pg.pages} go={(n) => p.go({ page: n })} />
        </>
      );
    }}</PageView>
  );
}

const REASON: Record<string, string> = { wrong_answer: 'Wrong answer', wrong_key: 'Wrong answer', typo: 'Typo', unclear: 'Unclear', missing_image: 'Picture missing', no_image: 'Picture missing', explanation: 'Bad explanation', other: 'Other', broken_text: 'Question poorly formatted', broken_options: 'Options poorly formatted', missing_picture: 'Picture missing', broken_picture: "Picture won't load", unclear_picture: 'Picture unclear', ai_key: 'AI thinks the key is wrong' };

/** Questions students reported while studying. */
/** A small rounded label, like the website's tags. */
function Tag({ text, bg = '#f1f5f9', fg = '#475569', bold }: { text: string; bg?: string; fg?: string; bold?: boolean }) {
  return (
    <View style={{ backgroundColor: tbg(bg), borderRadius: 8, paddingHorizontal: 8, paddingVertical: 4 }}>
      <Text style={{ color: tfg(fg), fontSize: bold ? 12.5 : 12, fontFamily: bold ? F.bold : F.semi }}>{text}</Text>
    </View>
  );
}

/** Questions students fixed with "Fix the formatting": before and after, and Undo. */
export function MockFormatFixesScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/bank/format-fixes');
  useRefocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState(0);
  const undo = async (id: number, pic = false) => {
    if (!(await confirm('Undo this fix?', pic ? 'The old picture goes back on the question.' : 'The question goes back to how it was before the student fixed it.', 'Undo'))) return;
    setBusy(pic ? -id : id);
    const r = await act(`${M}/bank/${pic ? 'picture' : 'format'}-fixes/${id}/undo`);
    setBusy(0);
    if (r.ok) { notify('success', r.message || 'Put back as it was.'); p.refresh(); } else notify('error', r.error);
  };
  const item = (x: any, v: any, title: string, undoable: boolean) => ({
    id: x.id, num: title, html: v.text,
    options: (v.options || []).map((o: any) => ({ L: o.letter, html: o.html })),
    actions: undoable ? [{ key: 'undo', label: busy === x.id ? 'Undoing…' : 'Undo' }] : undefined,
  });
  return (
    <PageView p={p}>{() => { const d: any = p.data; return (
      <>
        <Head title="Fixed by students" sub="Formatting and pictures students fixed from the report box" />
        {banner}
        {(d.pictures || []).length ? <GroupHead title="Pictures" /> : null}
        {(d.pictures || []).map((x: any) => (
          <View key={'p' + x.id} style={[s.card, { marginBottom: 12 }]}>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, alignItems: 'center', marginBottom: 6 }}>
              <Badge text={x.status === 'undone' ? 'Undone' : x.kind} tint={x.status === 'undone' ? 'slate' : 'green'} />
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{[x.subject, x.topic, x.student ? `by ${x.student}` : '', x.at].filter(Boolean).join(' · ')}</Text>
            </View>
            {canDrawMaths() ? (
              <MathList flat={C.card} onAction={(id) => undo(id, true)} items={[
                { id: x.id, num: 'Before', html: '', image: figure(x.before), options: [] },
                { id: x.id, num: 'After', html: '', image: figure(x.after), options: [], actions: x.can_undo ? [{ key: 'undo', label: busy === -x.id ? 'Undoing…' : 'Undo' }] : undefined },
              ]} />
            ) : x.can_undo ? <Button title="Undo" kind="ghost" busy={busy === -x.id} onPress={() => undo(x.id, true)} /> : null}
          </View>
        ))}
        {(d.pictures || []).length ? <GroupHead title={`Formatting${d.total ? ` (${d.total})` : ''}`} /> : null}
        <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18, marginBottom: 10 }}>Only the formatting changed: every word, number and option was checked to be the same, and the answer key is never touched.</Text>
        {(d.items || []).map((x: any) => (
          <View key={x.id} style={[s.card, { marginBottom: 12 }]}>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, alignItems: 'center', marginBottom: 6 }}>
              <Badge text={x.status === 'undone' ? 'Undone' : 'Fixed'} tint={x.status === 'undone' ? 'slate' : 'green'} />
              <Text style={{ color: C.muted, fontSize: 12.5 }}>{[x.subject, x.topic, x.student ? `by ${x.student}` : '', x.at].filter(Boolean).join(' · ')}</Text>
            </View>
            {canDrawMaths() ? (
              <MathList flat={C.card} onAction={(id) => undo(id)}
                items={[item(x, x.before, 'Before', false), ...(x.after ? [item(x, x.after, 'After', x.can_undo)] : [])]} />
            ) : (
              <>
                <Text style={{ fontWeight: '700' }}>Before</Text><Text>{plain(x.before.text)}</Text>
                {x.after ? <><Text style={{ fontWeight: '700', marginTop: 6 }}>After</Text><Text>{plain(x.after.text)}</Text></> : null}
                {x.can_undo ? <Button title="Undo" kind="ghost" busy={busy === x.id} onPress={() => undo(x.id)} style={{ marginTop: 8 }} /> : null}
              </>
            )}
          </View>
        ))}
        {d.pages > 1 ? (
          <View style={{ flexDirection: 'row', gap: 8 }}>
            {d.page > 1 ? <Button title="Newer" kind="ghost" onPress={() => p.go({ page: d.page - 1 })} style={{ flex: 1 }} /> : null}
            {d.page < d.pages ? <Button title="Older" kind="ghost" onPress={() => p.go({ page: d.page + 1 })} style={{ flex: 1 }} /> : null}
          </View>
        ) : null}
      </>
    ); }}</PageView>
  );
}

export function MockReportsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/bank/reports');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState<string>('');
  const [keepAi, setKeepAi] = useState<Record<number, boolean>>({});     // unticked "also remove the AI explanation"
  const [openPassage, setOpenPassage] = useState<Record<number, boolean>>({});
  const resolve = async (q: any, action: string) => {
    setBusy(`${q.id}:${action}`);
    const fields: any = { action };
    if (action === 'fixed' && q.explanation_source === 'ai' && !keepAi[q.id]) fields.clear_ai = '1';
    const r = await act(`${M}/bank/reports/${q.id}/resolve`, fields);
    setBusy('');
    if (r.ok) { notify('success', action === 'dismissed' ? 'Report dismissed.' : action === 'needs_picture' ? 'Sent to the Need a picture list.' : 'Marked as fixed.'); p.refresh(); } else notify('error', r.error);
  };
  const accept = async (q: any, pick: string) => {
    if (!(await confirm(`Make ${pick} the correct answer?`, `Instead of ${(q.correct_option || '?').toUpperCase()}. The AI writes “Why the answer is correct” for ${pick}, and the question leaves this list. It can take up to a minute.`, `Accept ${pick}`))) return;
    setBusy(`${q.id}:accept`);
    const r = await act(`${M}/bank/reports/${q.id}/resolve`, { action: 'accept_ai', answer: pick });
    setBusy('');
    if (r.ok) { notify(r.notes?.length ? 'info' : 'success', [r.message, ...(r.notes || [])].filter(Boolean).join(' ')); p.refresh(); } else notify('error', r.error);
  };
  // Accept every AI answer on the list, a few at a time so it shows progress and can stop.
  const [bulk, setBulk] = useState<{ done: number; total: number; sol: number; running: boolean; error?: string } | null>(null);
  const stopBulk = useRef(false);
  const acceptAll = async (ids: number[]) => {
    if (!(await confirm(`Accept all ${ids.length} AI answers?`, 'Each becomes the correct answer, the AI writes “Why the answer is correct”, and the reports close as fixed. Look through them first: the AI can be wrong too. It goes a few at a time and you can stop it.', 'Accept all'))) return;
    stopBulk.current = false;
    const t = { done: 0, total: ids.length, sol: 0, running: true, error: undefined as string | undefined };
    setBulk({ ...t });
    for (let i = 0; i < ids.length && !stopBulk.current; i += 3) {
      const r = await act(`${M}/bank/reports/accept-ai`, { question_ids: ids.slice(i, i + 3).join(',') });
      if (!r.ok) { t.error = r.error; break; }
      t.done += (r.accepted || []).length; t.sol += r.solutions || 0;
      setBulk({ ...t });
    }
    t.running = false; setBulk({ ...t });
    if (t.error) notify('error', t.error);
    else notify('success', `${stopBulk.current ? 'Stopped. ' : ''}${t.done} answer${t.done === 1 ? '' : 's'} accepted, ${t.sol} solution${t.sol === 1 ? '' : 's'} written.`);
    p.refresh();
  };
  const [copied, setCopied] = useState<number | null>(null);
  /** The question (with its passage) and options as plain text, ready to paste. */
  const copyQ = async (q: any) => {
    await copyQuestion(q, d.passages?.[q.id]);
    setCopied(q.id); setTimeout(() => setCopied((c) => (c === q.id ? null : c)), 1800);
  };
  const [saving, setSaving] = useState<number | null>(null);
  const savePic = async (q: any) => { setSaving(q.id); await saveImage(q.image_url, `question-${q.id}`); setSaving(null); };
  const when = (t?: string) => {
    if (!t) return '';
    const x = new Date(t.replace(' ', 'T'));
    return isNaN(x.getTime()) ? t.slice(0, 16) : `${x.getDate()} ${['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][x.getMonth()]}, ${String(x.getHours()).padStart(2, '0')}:${String(x.getMinutes()).padStart(2, '0')}`;
  };
  return (
    <PageView p={p}>{() => {
      const groups = d.groups || [];
      const nopen = d.counts?.open || 0;
      const open = d.status === 'open';
      const edit = canWrite(d, 'mock_jamb_bank_edit');
      return (
        <>
          <Head title="Reported questions" sub={nopen ? `${nopen} question${nopen === 1 ? '' : 's'} waiting for a check` : 'Nothing waiting: students report problems from their study page'}
            right={<ActionMenu items={[{ icon: 'library-outline', label: 'Back to the question bank', onPress: () => navigation.navigate('MockBank', { url: M + '/bank' }) },
              { icon: 'color-wand-outline', label: 'Fixed by students', onPress: () => navigation.push('MockFormatFixes', { url: M + '/bank/format-fixes' }) }]} />} />
          {banner}
          <Seg value={d.status} onChange={(v) => p.go({ status: v === 'open' ? '' : v, subject_id: '', page: '' })}
            options={[{ value: 'open', label: 'Waiting', count: nopen }, { value: 'fixed', label: 'Fixed', count: d.counts?.fixed || 0 }, { value: 'dismissed', label: 'Dismissed', count: d.counts?.dismissed || 0 }]} />
          {(d.subject_counts || []).length > 0 ? <Chips value={d.subject_id ?? ''} onChange={(v) => p.go({ subject_id: v, page: '' })} items={[{ value: '', label: 'All subjects' }, ...d.subject_counts.map(([id, name, n]: any) => ({ value: id, label: name, count: n }))]} /> : null}
          {(() => {
            const pickIds: number[] = d.ai_pick_ids || Object.keys(d.ai_picks || {}).map(Number);
            if (!(edit && open && (pickIds.length || bulk))) return null;
            return (
              <View style={[s.card, { backgroundColor: tbg('#eef2ff') }]}>
                {pickIds.length && !bulk?.running ? (
                  <>
                    <Text style={{ color: C.ink, lineHeight: 20 }}><Text style={{ fontWeight: '800' }}>{pickIds.length}</Text>{` reported question${pickIds.length === 1 ? '' : 's'}${(d.pager?.pages || 1) > 1 ? ' (on every page)' : ''} ${pickIds.length === 1 ? 'has' : 'have'} an AI answer that differs from the key${d.subject_id ? ` in ${d.subject_names?.[d.subject_id] || 'this subject'}` : ''}.`}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5, lineHeight: 18, marginTop: 4 }}>Each AI answer becomes the key, the AI writes “Why the answer is correct”, and the reports close as fixed. Look through them first: the AI can be wrong too.</Text>
                    <Button title={`Accept all ${pickIds.length} AI answers`} icon="checkmark-done" disabled={!!busy} onPress={() => acceptAll(pickIds)} style={{ marginTop: 10 }} />
                  </>
                ) : null}
                {bulk ? (
                  <View style={{ marginTop: pickIds.length && !bulk.running ? 12 : 0 }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                      <Text style={{ flex: 1, color: C.ink, fontWeight: '700' }}>{bulk.running ? `Accepting… ${bulk.done} of ${bulk.total}` : bulk.error ? 'Stopped by an error' : `${bulk.done} accepted, ${bulk.sol} solution${bulk.sol === 1 ? '' : 's'} written`}</Text>
                      {bulk.running ? <Button title="Stop" kind="ghost" onPress={() => { stopBulk.current = true; }} style={{ minHeight: 36 }} />
                        : <Pressable onPress={() => setBulk(null)} hitSlop={10} accessibilityLabel="Close"><Icon name="close" size={20} color={C.muted} /></Pressable>}
                    </View>
                    <View style={{ height: 8, borderRadius: 999, backgroundColor: C.line, marginTop: 8, overflow: 'hidden' }}>
                      <View style={{ width: `${bulk.total ? Math.round((bulk.done / bulk.total) * 100) : 0}%`, height: '100%', backgroundColor: C.brand, borderRadius: 999 }} />
                    </View>
                    {bulk.error ? <Text style={{ color: tfg(C.bad), fontSize: 12.5, marginTop: 6 }}>{bulk.error}</Text> : null}
                  </View>
                ) : null}
              </View>
            );
          })()}
          {groups.map((g: any) => {
            const q = g.question;
            const passage = d.passages?.[q.id];
            const src = d.sources?.[q.id];
            const chips = [d.subject_names?.[q.subject_id], q.exam_body && `${q.exam_body}${q.exam_year ? ` ${q.exam_year}` : ''}`, q.topic, `#${q.id}`].filter(Boolean);
            const theory = q.question_type === 'theory';
            const pick: string = d.ai_picks?.[q.id] || '';
            return (
              <View key={q.id} style={[s.card, { paddingBottom: 12 }]}>
                {(() => {
                  const n = (g.reports || []).filter((r: any) => r.student_id).length;
                  const key = Object.keys(g.reasons || {}).some((k) => /answer|key|wrong/i.test(k));
                  return (
                    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                      <View style={{ marginRight: 12 }}><IconDot icon={n ? 'flag' : 'sparkles'} tone={key ? 'rose' : n ? 'amber' : 'indigo'} /></View>
                      <View style={{ flex: 1 }}>
                        <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{n ? `Reported by ${n} student${n === 1 ? '' : 's'}` : 'Flagged by the AI check'}</Text>
                        <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>{chips.join(' · ')}</Text>
                      </View>
                    </View>
                  );
                })()}
                {passage ? (
                  <Pressable onPress={() => setOpenPassage({ ...openPassage, [q.id]: !openPassage[q.id] })} style={{ marginBottom: 6 }}>
                    <Text style={{ color: C.brand, fontWeight: '700' }}>{openPassage[q.id] ? '▾' : '▸'} {passage.title || 'Passage'}</Text>
                    {openPassage[q.id] ? <Text style={{ color: C.slate, lineHeight: 20, marginTop: 4 }}>{plain(passage.body)}</Text> : null}
                  </Pressable>
                ) : null}
                <QBody x={q} theory={theory} />
                <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
                  <Button title={copied === q.id ? 'Copied' : theory ? 'Copy question' : 'Copy question & options'} icon={copied === q.id ? 'checkmark' : 'copy-outline'} kind="ghost"
                    onPress={() => copyQ(q)} style={{ flex: 1.5, minHeight: 40 }} />
                  {q.image_url ? <Button title="Save picture" icon="download-outline" kind="ghost" busy={saving === q.id} onPress={() => savePic(q)} style={{ flex: 1, minHeight: 40 }} /> : null}
                </View>
                {q.explanation ? <Why q={q} /> : null}
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 10 }}>
                  {Object.entries(g.reasons || {}).map(([k, n]: any) => <Tag key={k} text={`${REASON[k] || k}${n > 1 ? ` ×${n}` : ''}`} bg={/answer|key|wrong/i.test(k) ? '#fee2e2' : '#fef3c7'} fg={/answer|key|wrong/i.test(k) ? '#b91c1c' : '#b45309'} bold />)}
                </View>
                {pick ? (
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 10, padding: 12, borderRadius: 14, backgroundColor: tbg('#eef2ff') }}>
                    <Icon name="sparkles" size={16} color={tfg(C.brand)} style={{ marginRight: 8 }} />
                    <Text style={{ flex: 1, color: C.ink }}>The AI's answer is <Text style={{ fontWeight: '800' }}>{pick}</Text>{opts(q).find((o) => o.L === pick) ? <Text style={{ color: C.slate }}>{` (${plain(opts(q).find((o) => o.L === pick)!.html).slice(0, 60)})`}</Text> : null}; the key says <Text style={{ fontWeight: '800' }}>{(q.correct_option || '?').toUpperCase()}</Text>.</Text>
                  </View>
                ) : null}
                {!open && (g.resolved || g.reports?.[0]?.resolved_at) ? (
                  <Text style={{ color: d.status === 'fixed' ? C.good : C.muted, fontWeight: '700', fontSize: 12.5, marginTop: 8 }}>
                    {d.status === 'fixed' ? 'Fixed' : 'Dismissed'} {when(g.resolved || g.reports[0].resolved_at)}
                  </Text>
                ) : null}
                {(g.reports || []).map((r: any) => (
                  <View key={r.id} style={{ flexDirection: 'row', marginTop: 10 }}>
                    <View style={{ marginRight: 10 }}><LetterTile text={r.student_id ? (d.students?.[r.student_id]?.full_name || d.students?.[r.student_id]?.name || 'A student') : 'AI'} by={String(r.student_id || 'ai')} size={30} /></View>
                    <View style={{ flex: 1, backgroundColor: C.bg, borderRadius: 14, borderTopLeftRadius: 4, paddingHorizontal: 12, paddingVertical: 9 }}>
                      <Text style={{ color: C.muted, fontSize: 12 }}>{r.student_id ? (d.students?.[r.student_id]?.full_name || d.students?.[r.student_id]?.name || 'A student') : 'AI answer check'}{r.created_at ? ` · ${when(r.created_at)}` : ''}</Text>
                      <Text style={{ color: C.ink, marginTop: 2, lineHeight: 19 }}>{plain(r.note) || REASON[r.reason] || r.reason}</Text>
                      {d.shown?.[r.id] ? (() => {
                        const sv = d.shown[r.id];
                        return (
                          <View style={{ marginTop: 8, padding: 9, borderRadius: 10, borderWidth: 1, borderStyle: 'dashed', borderColor: '#818cf8' }}>
                            <Text style={{ color: C.ink, fontWeight: '800', fontSize: 12.5 }}>They saw it with new numbers:</Text>
                            <Text style={{ color: C.ink, marginTop: 3, lineHeight: 19 }}>{plain(sv.text)}</Text>
                            {(sv.plain_options || []).map(([L, t]: any) => (
                              <Text key={L} style={{ marginTop: 2, color: L === sv.correct ? C.good : L === sv.selected ? C.bad : C.slate, fontWeight: L === sv.correct ? '700' : '400' }}>
                                {L}. {plain(t)}{L === sv.correct ? '  ✓ marked right' : L === sv.selected ? '  ← they picked' : ''}
                              </Text>
                            ))}
                            {r.reason === 'wrong_answer' ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }}>New numbers for this question are taken out of use until you check them.</Text> : null}
                            <Button title="Check its new numbers" icon="shuffle-outline" kind="soft" style={{ marginTop: 8, minHeight: 38 }}
                              onPress={() => navigation.navigate('StudyVariantEdit', { url: `${M}/study/variants/${q.id}` })} />
                          </View>
                        );
                      })() : null}
                    </View>
                  </View>
                ))}
                {edit ? (
                  <View style={{ marginTop: 12 }}>
                    <Button title="Edit question" icon="create-outline" onPress={() => navigation.navigate('CbtQuestionEditor', { mock: { questionId: q.id } })} />
                    {open && pick ? (
                      <Button title={busy === `${q.id}:accept` ? 'Writing the solution…' : `Accept the AI's answer: ${pick}`} icon="sparkles" busy={busy === `${q.id}:accept`}
                        disabled={!!busy} onPress={() => accept(q, pick)} style={{ marginTop: 8 }} />
                    ) : null}
                    {open ? (
                      <>
                        <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                          <Button title="Fixed" icon="checkmark" kind="soft" busy={busy === `${q.id}:fixed`} onPress={() => resolve(q, 'fixed')} style={{ flex: 1 }} />
                          <Button title="Needs a picture" icon="image-outline" kind="ghost" busy={busy === `${q.id}:needs_picture`} onPress={() => resolve(q, 'needs_picture')} style={{ flex: 1.3 }} />
                        </View>
                        <Button title="Nothing wrong" icon="close" kind="ghost" busy={busy === `${q.id}:dismissed`} onPress={() => resolve(q, 'dismissed')} style={{ marginTop: 8 }} />
                        {q.explanation_source === 'ai' ? (
                          <Check label="Also remove the AI explanation when marking fixed" value={!keepAi[q.id]} onChange={(v) => setKeepAi({ ...keepAi, [q.id]: !v })} />
                        ) : null}
                      </>
                    ) : null}
                    {d.running?.[q.id]?.can_swap ? (() => { const n = d.running[q.id].can_swap; return (
                      <Button title={`Swap out of ${n} running paper${n === 1 ? '' : 's'}`} icon="shuffle-outline" kind="ghost" busy={busy === `${q.id}:swap`} disabled={!!busy}
                        style={{ marginTop: 8 }} onPress={async () => {
                          if (!(await confirm('Swap it out of running mocks?', `${n} student${n === 1 ? ' is' : 's are'} sitting a mock with this question and haven't answered it yet. Each gets a clean question on the same topic instead. Students who already answered it keep it.`, 'Swap'))) return;
                          setBusy(`${q.id}:swap`);
                          const r = await act(d.swap_urls?.[q.id] || `${M}/bank/question/${q.id}/swap-running`, {});
                          setBusy('');
                          if (r.ok) { notify(r.swapped ? 'success' : 'info', r.message); p.refresh(); } else notify('error', r.error);
                        }} />); })() : null}
                    {src ? <Button title="Source" icon="open-outline" kind="ghost" onPress={() => Linking.openURL(src)} style={{ marginTop: 8 }} /> : null}
                  </View>
                ) : null}
              </View>
            );
          })}
          {(d.pager?.pages || 1) > 1 ? (
            <>
              <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: 4 }}>{`${d.pager.total} questions · 20 a page`}</Text>
              <Pager page={d.pager.page} pages={d.pager.pages} go={(n) => p.go({ page: n })} />
            </>
          ) : null}
          {!groups.length ? <Blank icon="checkmark-circle-outline" title={open ? 'No reported questions waiting' : 'None here yet'} text="Students tap the flag on a question in their study page to report a wrong answer, a missing picture or a broken table. The AI answer check reports here too." /> : null}
        </>
      );
    }}</PageView>
  );
}

/** How SSS3 students are reading the current novel: chapters finished,
 *  minutes this week, streak, last read and words saved. */
export function MockNovelReadingScreen({ navigation }: any) {
  const p = useSite(M + '/novels/reading');
  useRefocus(navigation, p.refresh);
  const [show, setShow] = useState('');
  const [q, setQ] = useState('');
  const d = p.data;
  return (
    <PageView p={p}>{() => {
      const rows: any[] = d.rows || [];
      const list = rows.filter((r) => (!q || r.name.toLowerCase().includes(q.toLowerCase()))
        && (show !== 'none' || !r.started) && (show !== 'idle' || !r.week_minutes));
      return (
        <>
          <Head title="How students are reading" sub={d.title ? `${String(d.title).split(' — ')[0]} · SSS3` : 'No novel chosen yet'} />
          {d.title ? (
            <>
              <StatStrip items={[[`${d.started}/${rows.length}`, 'Started'], [rows.filter((r) => d.total && r.finished >= d.total).length, 'Finished'],
                [rows.filter((r) => r.week_minutes > 0).length, 'Read this week'], [rows.filter((r) => !r.started).length, 'Not started']]} />
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginVertical: 12 }}>
                {[['', 'Everyone'], ['none', 'Not started'], ['idle', "Didn't read this week"]].map(([k, label]) => (
                  <Pressable key={k} onPress={() => setShow(k)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: show === k ? C.brand : C.soft }}>
                    <Text style={{ color: show === k ? '#fff' : C.ink, fontWeight: '600', fontSize: 13 }}>{label}</Text>
                  </Pressable>
                ))}
              </View>
              {rows.length > 8 ? <Field label="Find a student" icon="search" value={q} onChangeText={setQ} /> : null}
              {list.map((r) => (
                <View key={r.id} style={[s.card, { paddingVertical: 12 }]}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                    <Text style={{ flex: 1, fontFamily: F.headSemi, color: C.ink, fontSize: 15.5 }}>{r.name}</Text>
                    {!r.started ? <Badge text="Not started" tint="amber" /> : r.streak ? <Badge text={`🔥 ${r.streak} day${r.streak === 1 ? '' : 's'}`} tint="green" /> : null}
                  </View>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{r.class_name}</Text>
                  {r.started ? (
                    <>
                      <View style={{ height: 7, borderRadius: 99, backgroundColor: C.line, overflow: 'hidden', marginTop: 8 }}>
                        <View style={{ height: 7, width: `${d.total ? (r.finished / d.total) * 100 : 0}%`, backgroundColor: '#10b981' }} />
                      </View>
                      <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 6 }}>
                        {r.finished} of {d.total} chapters · {r.week_minutes} min this week{r.last_read ? ` · last read ${r.last_read}${r.last_chapter ? ` (ch. ${r.last_chapter})` : ''}` : ''}{r.words ? ` · ${r.words} words saved` : ''}
                      </Text>
                    </>
                  ) : null}
                </View>
              ))}
              {!list.length ? <Text style={{ color: C.muted }}>No students to show.</Text> : null}
            </>
          ) : <Text style={{ color: C.muted }}>Choose the novel students study first.</Text>}
        </>
      );
    }}</PageView>
  );
}

/** SSS3 students against their 1st choice: aggregate, cut-off, PUTME needed. */
export function MockAdmissionTargetsScreen({ navigation }: any) {
  const p = useSite(M + '/admission-targets');
  useRefocus(navigation, p.refresh);
  const [show, setShow] = useState('');
  const [q, setQ] = useState('');
  const d = p.data;
  const TINTS: Record<string, [string, any]> = { safe: ['Safe', 'green'], borderline: ['Borderline', 'amber'], risky: ['Risky', 'rose'] };
  return (
    <PageView p={p}>{() => {
      const rows: any[] = d.rows || [];
      const c = d.counts || {};
      const list = rows.filter((r) => (!q || r.name.toLowerCase().includes(q.toLowerCase()))
        && (!show || (show === 'none' ? !r.choice : r.label === show)));
      return (
        <>
          <Head title="Admission targets" sub="SSS3 · 1st choice, with an expected PUTME of 60%" />
          <StatStrip items={[[c.risky || 0, 'Risky'], [c.borderline || 0, 'Borderline'], [c.safe || 0, 'Safe'], [c.none || 0, 'No choice']]} />
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginVertical: 12 }}>
            {[['', 'Everyone'], ['risky', 'Risky'], ['borderline', 'Borderline'], ['safe', 'Safe'], ['none', 'No choice']].map(([k, label]) => (
              <Pressable key={k} onPress={() => setShow(k)} style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, backgroundColor: show === k ? C.brand : C.soft }}>
                <Text style={{ color: show === k ? '#fff' : C.ink, fontWeight: '600', fontSize: 13 }}>{label}</Text>
              </Pressable>
            ))}
          </View>
          {rows.length > 8 ? <Field label="Find a student" icon="search" value={q} onChangeText={setQ} /> : null}
          {list.map((r) => (
            <Pressable key={r.id} accessibilityRole="button" accessibilityLabel={`${r.name}: open exam report`}
              onPress={() => navigation.navigate('ExamReport', { id: r.id, tab: 'aspiration' })}
              style={({ pressed }) => [s.card, { paddingVertical: 12 }, pressed && { opacity: 0.75 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8 }}>
                <Text style={{ flex: 1, fontFamily: F.headSemi, color: C.ink, fontSize: 15.5 }}>{r.name}</Text>
                {r.label ? <Badge text={TINTS[r.label][0]} tint={TINTS[r.label][1]} /> : null}
              </View>
              <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{r.class}{r.choice ? ` · ${r.choice}` : ' · no 1st choice recorded'}</Text>
              {r.choice ? (
                <Text style={{ color: C.ink, fontSize: 13, marginTop: 6 }}>
                  {r.jamb ? `JAMB ${r.jamb.score} (${r.jamb.label})` : 'No JAMB score yet'}
                  {r.aggregate != null ? ` · aggregate ${r.aggregate}` : ''}{r.cutoff != null ? ` of ${r.cutoff}${r.estimated ? ' (est.)' : ''}` : ''}{r.scale && r.scale !== 100 && r.aggregate != null ? ` (out of ${r.scale})` : ''}
                  {r.putme_weight ? (r.need_putme == null ? (r.aggregate != null ? ' · PUTME: out of reach' : '') : r.need_putme === 0 ? ' · PUTME: any pass' : ` · PUTME needed ${r.need_putme}/${r.putme_max}`) : ' · no PUTME'}
                </Text>
              ) : null}
              {r.target != null && r.aggregate != null ? (
                <Text style={{ color: r.to_target >= 0 ? C.good : C.bad, fontSize: 13, fontWeight: '700', marginTop: 4 }}>
                  Target {r.target} · {r.to_target >= 0 ? `+${r.to_target} above` : `${Math.abs(r.to_target)} below`}
                </Text>
              ) : null}
              {(r.reasons || []).map((w: string) => <Text key={w} style={{ color: C.bad, fontSize: 12.5, marginTop: 4 }}>{w}</Text>)}
            </Pressable>
          ))}
          {!list.length ? <Text style={{ color: C.muted }}>No students to show.</Text> : null}
        </>
      );
    }}</PageView>
  );
}

/** JAMB's recommended novels. */
export function MockNovelsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || M + '/novels');
  useRefocus(navigation, p.refresh);
  const d = p.data;
  return (
    <PageView p={p}>{() => (
      <>
        <Head title="Recommended novels" sub="Chapters, summaries and questions students study" />
        <Button title="How students are reading" icon="reader-outline" kind="ghost" onPress={() => navigation.navigate('MockNovelReading')} style={{ marginBottom: 12 }} />
        {(d.items || []).map((n: any) => (
          <Pressable key={n.key} onPress={() => navigation.navigate('MockNovel', { url: `${M}/novels/${n.key}` })} style={({ pressed }) => [s.card, pressed && { opacity: 0.75 }, n.current && { borderWidth: 2, borderColor: C.brand }]}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <View style={{ width: 54, height: 72, borderRadius: 10, backgroundColor: n.current ? C.ink : tbg('#e0e7ff'), alignItems: 'center', justifyContent: 'center', marginRight: 14, borderLeftWidth: 5, borderLeftColor: n.current ? '#6366f1' : tbd('#a5b4fc') }}>
                <Icon name="book" size={22} color={n.current ? C.bg : tfg(C.brand)} />
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 16.5 }}>{n.title}</Text>
                <Text style={{ color: C.muted, fontSize: 13 }}>{n.author}{n.years ? ` · JAMB ${n.years}` : ''}</Text>
                <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginTop: 6 }}>
                  {n.current ? <Badge text="Current" tint="green" /> : null}
                  {n.has_pdf ? <Badge text="PDF" tint="sky" /> : null}
                </View>
              </View>
              <Icon name="chevron-forward" size={18} color={C.faint} />
            </View>
            <StatStrip style={{ marginTop: 12 }} items={[[n.chapters, n.chapters === 1 ? 'Chapter' : 'Chapters'], [n.jamb, 'Past JAMB Qs'], [n.practice, 'Practice Qs']]} />
          </Pressable>
        ))}
      </>
    )}</PageView>
  );
}

/** One novel: which questions students get, its chapters, the PDF and practice questions. */
export function MockNovelScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  useRefocus(navigation, p.refresh);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [paste, setPaste] = useState<any>(null);
  const [sel, setSel] = useState<number[] | null>(null);
  const [view, setView] = useState<any>(null);
  const key = d?.e?.key;
  const run = async (url: string, fields: any = {}, ask?: [string, string, string]) => {
    if (ask && !(await confirm(...ask))) return null;
    const r = await act(url, fields);
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
    return r;
  };
  const pickPdf = async () => {
    const r = await DocumentPicker.getDocumentAsync({ type: ['application/pdf'], copyToCacheDirectory: true });
    if (r.canceled || !r.assets?.[0]) return;
    const a: any = r.assets[0];
    const x = await upload(`${M}/novels/${key}/pdf`, { uri: a.uri, name: a.name, mimeType: a.mimeType || 'application/pdf', file: a.file }, {}, 'pdf');
    if (x.ok) { notify('success', x.message); p.refresh(); } else notify('error', x.error);
  };
  const check = async (save: boolean) => {
    const r: any = await act(`${M}/novels/${key}/questions`, { raw: paste.raw, chapter: paste.chapter || '', action: save ? 'save' : 'check' });
    if (!r.ok) return notify('error', r.error);
    if (save) { notify('success', r.message); setPaste(null); p.refresh(); } else setPaste({ ...paste, preview: r.data?.preview || r.preview || [], errors: r.data?.errors || r.errors || [] });
  };
  return (
    <PageView p={p} footer={() => sel ? (
      <SaveBar text={`${sel.length} selected`}>
        <Button title="Cancel" kind="ghost" onPress={() => setSel(null)} style={{ minHeight: 46, marginRight: 8 }} />
        <Button title="Delete" icon="trash" kind="danger" disabled={!sel.length} onPress={async () => { if (await run(`${M}/novels/${key}/questions/delete`, { ids: sel }, ['Delete these practice questions?', 'Students stop seeing them.', 'Delete'])) setSel(null); }} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const e = d.e || {};
      const chapters = d.chapters || [];
      const practice = d.practice || [];
      return (
        <>
          <Head title={e.title} sub={`${e.author}${e.years ? ` · JAMB ${e.years}` : ''}`}
            right={<ActionMenu items={[
              { icon: 'add-circle-outline', label: 'Add a chapter', onPress: () => navigation.navigate('MockNovelChapter', { url: `${M}/novels/${key}/chapter/new` }) },
              { icon: 'clipboard-outline', label: 'Add practice questions', onPress: () => setPaste({ raw: '', chapter: '' }) },
              practice.length && { icon: 'checkbox-outline', label: 'Select practice questions', onPress: () => setSel([]) },
              { icon: 'document-outline', label: 'Questions as PDF', onPress: () => download(`${M}/novels/${key}/questions.pdf`, `${e.title} questions`) },
              { heading: 'The book' },
              { icon: 'cloud-upload-outline', label: e.has_pdf ? 'Replace the PDF' : 'Upload the book (PDF)', onPress: pickPdf },
              e.has_pdf && { icon: 'trash-outline', label: 'Remove the PDF', danger: true, onPress: () => run(`${M}/novels/${key}/pdf/remove`, {}, ['Remove the PDF?', 'Students can no longer open the book.', 'Remove']) },
            ]} />} />
          {banner}
          {d.is_current ? <Banner tone="success" text="This is the novel students are studying now." /> : null}
          <Tiles hero items={[{ label: 'Chapters', value: chapters.length }, { label: 'Past JAMB Qs', value: e.jamb }, { label: 'Practice Qs', value: practice.length }]} />
          <GroupHead title="Questions students practise" />
          <View style={LIST_CARD}>
          {(d.sources || []).map(([v, label, sub]: any, i: number) => (
            <Pressable key={v} onPress={() => run(`${M}/novels/${key}/source`, { question_source: v })} accessibilityRole="radio" accessibilityState={{ checked: e.mode === v }}
              style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.7 }]}>
              <View style={{ width: 22, height: 22, borderRadius: 11, borderWidth: 2, borderColor: e.mode === v ? C.brand : C.line, alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                {e.mode === v ? <View style={{ width: 10, height: 10, borderRadius: 5, backgroundColor: C.brand }} /> : null}
              </View>
              <View style={{ flex: 1 }}>
                <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{label}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text>
              </View>
            </Pressable>
          ))}
          </View>
          <GroupHead title="Chapters" right={<Pressable hitSlop={8} onPress={() => navigation.navigate('MockNovelChapter', { url: `${M}/novels/${key}/chapter/new` })}><Text style={{ color: C.brand, fontFamily: F.bold }}>+ Add</Text></Pressable>} />
          {chapters.length ? (
            <View style={LIST_CARD}>
              {chapters.map((c: any, i: number) => (
                <Pressable key={c.id} onPress={() => navigation.navigate('MockNovelChapter', { url: `${M}/novels/${key}/chapter/${c.id}` })}
                  style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }, pressed && { opacity: 0.7 }]}>
                  <View style={{ width: 40, height: 40, borderRadius: 12, backgroundColor: c.published ? C.soft : tbg('#fef3c7'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                    <Text style={{ fontFamily: F.head, fontSize: 16, color: c.published ? C.brand : tfg('#b45309') }}>{c.number}</Text>
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }} numberOfLines={1}>{c.title || `Chapter ${c.number}`}</Text>
                    <Text style={{ color: C.muted, fontSize: 12.5 }}>{c.words} words{c.summary ? ' · has a summary' : ''}{d.ch_counts?.[c.number] ? ` · ${d.ch_counts[c.number]} questions` : ''}</Text>
                  </View>
                  {!c.published ? <Badge text="Hidden" tint="amber" /> : <Icon name="chevron-forward" size={18} color={C.faint} />}
                </Pressable>
              ))}
            </View>
          ) : null}
          {!chapters.length ? <Text style={{ color: C.muted, marginBottom: 10 }}>No chapters yet. Add them so students can read and study by chapter.</Text> : null}
          <GroupHead title="Practice questions" right={<Pressable hitSlop={8} onPress={() => setPaste({ raw: '', chapter: '' })}><Text style={{ color: C.brand, fontFamily: F.bold }}>+ Add</Text></Pressable>} />
          <QList qs={practice} sel={sel} onTap={(id) => { if (sel) setSel(sel.includes(id) ? sel.filter((x) => x !== id) : [...sel, id]); else setView(practice.find((x: any) => x.id === id)); }}
            meta={(x: any) => [x.subtopic].filter(Boolean).join(' · ')} />
          {!practice.length ? <Text style={{ color: C.muted, marginBottom: 16 }}>None yet.</Text> : null}
          <QSheet q={view} onClose={() => setView(null)}
            onEdit={() => { const x = view; setView(null); navigation.navigate('CbtQuestionEditor', { mock: { questionId: x.id } }); }}
            onDelete={async () => { if (await run(`${M}/novels/${key}/questions/delete`, { ids: [view.id] }, ['Delete this question?', 'Students stop seeing it.', 'Delete'])) setView(null); }} />
          <Sheet open={!!paste} title="Add practice questions" onClose={() => setPaste(null)}>
            {paste ? (
              <>
                <Text style={{ color: C.muted, marginBottom: 8, lineHeight: 19 }}>Paste numbered questions with options A–D, then the answer, e.g.{'\n'}1. Why did Tola leave?{'\n'}A. … B. … C. … D. …{'\n'}Answer: B</Text>
                <Select label="Chapter (optional)" value={paste.chapter} blank="No chapter" options={chapters.map((c: any) => ({ value: c.number, label: `${c.number}. ${c.title || 'Chapter ' + c.number}` }))} onChange={(v) => setPaste({ ...paste, chapter: v })} />
                <Field label="Questions" value={paste.raw} onChangeText={(v: string) => setPaste({ ...paste, raw: v, preview: null })} multiline style={{ minHeight: 160 }} />
                {paste.errors?.length ? <Banner tone="error" text={paste.errors.slice(0, 4).join(' ')} /> : null}
                {paste.preview ? <Banner tone={paste.preview.length ? 'success' : 'warn'} text={`${paste.preview.length} question${paste.preview.length === 1 ? '' : 's'} read correctly.`} /> : null}
                <View style={{ flexDirection: 'row', gap: 8 }}>
                  <Button title="Check" kind="ghost" style={{ flex: 1 }} onPress={() => check(false)} />
                  <Button title="Save" icon="checkmark" style={{ flex: 1 }} disabled={!paste.raw.trim()} onPress={() => check(true)} />
                </View>
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Write or edit one chapter of a novel. */
export function MockNovelChapterScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [f, setF] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d || f) return;
    const c = d.ch;
    setF({ number: String(c?.number ?? d.next_number ?? 1), title: c?.title || '', summary: c?.summary || '', body: c?.body || '', published: c ? !!c.published : true });
  }, [d]); // eslint-disable-line
  const save = async (next?: string) => {
    if (!f.body.trim() || !f.number) return notify('error', 'Give the chapter a number and paste its text.');
    setBusy(true);
    const r = await act(p.url.split('?')[0], { ...f, published: f.published ? '1' : '', next: next || '' });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    if (next === 'new') { notify('success', r.message); setF({ number: String(Number(f.number) + 1), title: '', summary: '', body: '', published: true }); return; }
    navigation.goBack();
  };
  const del = async () => {
    if (!(await confirm('Delete this chapter?', 'Students can no longer read it.', 'Delete'))) return;
    const r = await act(`${M}/novels/${d.e.key}/chapter/${d.ch.id}/delete`);
    if (r.ok) navigation.goBack(); else notify('error', r.error);
  };
  const words = f ? (f.body.trim() ? f.body.trim().split(/\s+/).length : 0) : 0;
  return (
    <PageView p={p} footer={() => f ? (
      <SaveBar text={`${words} words`} sub={d?.e?.title}>
        {!d.ch ? <Button title="Save & next" kind="ghost" busy={busy} onPress={() => save('new')} style={{ minHeight: 46, marginRight: 8 }} /> : null}
        <Button title="Save" icon="checkmark" busy={busy} onPress={() => save()} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => f ? (
      <>
        <Head title={d.ch ? `Chapter ${d.ch.number}` : 'New chapter'} sub={d.e?.title}
          right={d.ch ? <ActionMenu items={[{ icon: 'trash-outline', label: 'Delete chapter', danger: true, onPress: del }]} /> : undefined} />
        {banner}
        <View style={s.card}>
        <Text style={[s.section, { marginBottom: 8 }]}>Chapter</Text>
        <View style={{ flexDirection: 'row', gap: 8 }}>
          <Field label="Number" value={f.number} onChangeText={(v: string) => setF({ ...f, number: v.replace(/\D/g, '') })} keyboardType="number-pad" style={{ width: 90 }} />
          <Field label="Title (optional)" value={f.title} onChangeText={(v: string) => setF({ ...f, title: v })} style={{ flex: 1 }} />
        </View>
        <Check label="Students can read it" value={f.published} onChange={(v) => setF({ ...f, published: v })} />
        </View>
        <View style={s.card}>
        <Text style={[s.section, { marginBottom: 8 }]}>Text</Text>
        <Field label="Chapter text" value={f.body} onChangeText={(v: string) => setF({ ...f, body: v })} multiline style={{ minHeight: 260 }} />
        </View>
        <View style={s.card}>
        <Text style={[s.section, { marginBottom: 8 }]}>Summary</Text>
        <Field label="Summary (optional)" value={f.summary} onChangeText={(v: string) => setF({ ...f, summary: v })} multiline style={{ minHeight: 100 }} />
        </View>
      </>
    ) : null}</PageView>
  );
}

/** A question picture at the full width, as tall as its shape needs (small
 *  scanned diagrams used to sit tiny in a fixed 200-high box). */
function FitFigure({ uri }: { uri: string }) {
  const [ratio, setRatio] = useState(1.6);
  useEffect(() => { Image.getSize(uri, (w, h) => { if (w && h) setRatio(Math.max(0.5, w / h)); }, () => {}); }, [uri]);
  const [zoom, setZoom] = useState(false);
  return (
    <>
      <Pressable onPress={() => setZoom(true)} accessibilityRole="imagebutton" accessibilityLabel="Question figure, tap to enlarge">
        <Image source={{ uri }} resizeMode="contain" style={{ width: '100%', aspectRatio: ratio, marginTop: 8, borderRadius: 8, backgroundColor: '#fff' }} />
      </Pressable>
      <ZoomPicture uri={zoom ? uri : null} onClose={() => setZoom(false)} />
    </>
  );
}
