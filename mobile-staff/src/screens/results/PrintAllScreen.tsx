import React, { useEffect, useState } from 'react';
import { Pressable, View } from 'react-native';
import { download, fmtNum, openUrl, tone, useSite } from '../../site';
import { Blank, Check, Head, PageView, SaveBar, Search, Seg, TermClass, Tiles, toneColor } from '../../kit';
import { Avatar, Button, C, Card, Icon, Pill, Text } from '../../ui';
import { ordinal, subLine } from './common';
import { tbg, tfg, tbd } from '../../theme';

/** A class's report cards: who is ready, pick students, one PDF. */
export default function PrintAllScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/report-cards/print-all');
  const d = p.data;
  const all: any[] = d?.students || [];
  const [picked, setPicked] = useState<Set<number>>(new Set());
  useEffect(() => { setPicked(new Set(all.filter((s) => s.scored > 0).map((s) => s.id))); }, [d]); // eslint-disable-line
  const [show, setShow] = useState('all');
  const [q, setQ] = useState('');
  const withScores = all.filter((s) => s.scored > 0);
  const everyone = withScores.length > 0 && withScores.every((s) => picked.has(s.id)) && picked.size === withScores.length;
  const pdf = () => `${d.pdf_url}${everyone ? '' : `&ids=${[...picked].join(',')}`}`;
  return (
    <PageView p={p} footer={() => d?.selected && all.length ? (
      <SaveBar text={`${picked.size} card${picked.size === 1 ? '' : 's'}`} sub={`${everyone ? 'Whole class' : 'Chosen students'} · one per page`}>
        <Button title="Get PDF" icon="download" disabled={!picked.size} onPress={() => download(pdf(), 'Report cards')} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => {
      const pm = Number(d.pass_mark) || 50;
      const ready = (s: any) => s.scored > 0 && s.teacher_comment && s.principal_comment;
      const noScores = all.filter((s) => !s.scored);
      const noComment = all.filter((s) => s.scored && !(s.teacher_comment && s.principal_comment));
      const partial = all.filter((s) => s.scored && d.n_subjects && s.scored < d.n_subjects);
      const nReady = all.filter(ready).length;
      const term = q.trim().toLowerCase();
      const list = all.filter((s) => (!term || (s.full_name + ' ' + s.student_id).toLowerCase().includes(term))
        && (show === 'all' || (show === 'ready' && ready(s)) || (show === 'attn' && !ready(s))));
      const toggle = (id: number) => setPicked((x) => { const n = new Set(x); if (n.has(id)) n.delete(id); else n.add(id); return n; });
      const allShownOn = list.length > 0 && list.filter((s) => s.scored).every((s) => picked.has(s.id));
      const toggleShown = () => setPicked((x) => { const n = new Set(x); list.filter((s) => s.scored).forEach((s) => (allShownOn ? n.delete(s.id) : n.add(s.id))); return n; });
      const f = (d.nav && d.nav.flow) || {};
      return (
        <>
          <Head title="Print report cards" sub={subLine(d) || 'A whole class in one PDF'} />
          <TermClass d={d} go={p.go} />
          {!d.selected ? (
            <Blank icon="hand-left-outline" title="Choose a class" text="Pick the term and class above. You’ll see who is ready, then print the whole class in one go." />
          ) : !all.length ? (
            <Blank icon="people-outline" title="No students in this class" text={`Add students to ${d.selected_label} first.`} />
          ) : (
            <>
              <Tiles hero items={[
                { label: 'Students', value: all.length, sub: d.n_subjects ? `${d.n_subjects} subjects` : '' },
                { label: 'Ready to print', value: `${nReady}/${all.length}`, sub: 'Scores + both comments', tone: nReady === all.length ? 'good' : '' },
                { label: 'No scores yet', value: noScores.length, sub: noScores.length ? 'Can’t be printed' : 'Everyone has results', tone: noScores.length ? 'bad' : 'good' },
                { label: 'Missing comments', value: noComment.length, tone: noComment.length ? 'mid' : 'good' },
              ]} />
              {noScores.length || noComment.length || partial.length ? (
                <Card>
                  <Text style={{ fontWeight: '700', color: C.ink, marginBottom: 6 }}>Before you print</Text>
                  {noScores.length ? <Fix icon="close-circle" color={C.bad} text={`${noScores.length} with no scores — their cards are left out.`} action="Enter scores" onPress={() => openUrl(navigation, f.scores)} /> : null}
                  {partial.length ? <Fix icon="warning" color={C.warn} text={`${partial.length} with scores in only some subjects.`} action="Broadsheet" onPress={() => openUrl(navigation, f.broadsheet)} /> : null}
                  {noComment.length ? <Fix icon="chatbox-outline" color={C.warn} text={`${noComment.length} missing a teacher or principal comment.`} action="Comments" onPress={() => openUrl(navigation, f.comments)} /> : null}
                </Card>
              ) : null}
              <Search value={q} onChange={setQ} placeholder="Find a student" />
              <Seg value={show} onChange={setShow} options={[{ value: 'all', label: 'All', count: all.length }, { value: 'ready', label: 'Ready', count: nReady }, { value: 'attn', label: 'To fix', count: all.length - nReady }]} />
              <Card style={{ paddingVertical: 6 }}>
                <Check label={`${allShownOn ? 'Untick' : 'Tick'} ${list.length === all.length ? 'everyone' : `these ${list.length}`}`} sub={`${picked.size} of ${all.length} chosen`} value={allShownOn} onChange={toggleShown} />
                {list.map((s) => (
                  <View key={s.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: 1, borderTopColor: tbd('#f1f5f9'), opacity: s.scored ? 1 : 0.55 }}>
                    <Pressable disabled={!s.scored} onPress={() => toggle(s.id)} hitSlop={8} accessibilityRole="checkbox" accessibilityState={{ checked: picked.has(s.id) }} accessibilityLabel={'Include ' + s.full_name}>
                      <Icon name={picked.has(s.id) ? 'checkbox' : 'square-outline'} size={22} color={tfg(picked.has(s.id) ? C.brand : C.faint)} />
                    </Pressable>
                    <View style={{ marginLeft: 10 }}><Avatar name={s.full_name} size={34} /></View>
                    <Pressable style={{ flex: 1, marginLeft: 10 }} onPress={() => openUrl(navigation, s.card_url)}>
                      <Text style={{ fontWeight: '700', color: C.ink }}>{s.full_name}</Text>
                      <Text style={{ fontSize: 12, color: C.muted }}>{s.student_id}{d.n_subjects ? ` · ${s.scored}/${d.n_subjects} subjects` : ''}</Text>
                      <View style={{ flexDirection: 'row', marginTop: 4 }}>
                        {!s.scored ? <Pill text="No scores" tint="rose" /> : ready(s) ? <Pill text="Ready" tint="green" />
                          : <Pill text={!s.teacher_comment && !s.principal_comment ? 'No comments' : !s.teacher_comment ? 'No teacher comment' : 'No principal comment'} tint="amber" />}
                      </View>
                    </Pressable>
                    <View style={{ alignItems: 'flex-end', marginLeft: 6 }}>
                      {s.average != null ? <>
                        <Text style={{ fontWeight: '700', color: tfg(toneColor(tone(s.average, pm))) }}>{fmtNum(s.average)}</Text>
                        <Text style={{ fontSize: 11.5, color: C.muted }}>{s.position ? ordinal(s.position) : 'average'}</Text>
                      </> : <Text style={{ color: C.faint }}>—</Text>}
                      {s.scored > 0 && s.pdf_url ? (
                        <Pressable onPress={() => download(s.pdf_url, `${s.full_name} report card`)} hitSlop={8} accessibilityLabel={`Download ${s.full_name}’s PDF`} style={{ marginTop: 4 }}>
                          <Icon name="document" size={20} color={C.brand} />
                        </Pressable>
                      ) : null}
                    </View>
                  </View>
                ))}
                {!list.length ? <Text style={{ color: C.muted, padding: 12 }}>No students match.</Text> : null}
              </Card>
            </>
          )}
        </>
      );
    }}</PageView>
  );
}

function Fix({ icon, color, text, action, onPress }: { icon: any; color: string; text: string; action: string; onPress: () => void }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 7 }}>
      <Icon name={icon} size={18} color={tfg(color)} />
      <Text style={{ flex: 1, marginHorizontal: 8, color: C.slate }}>{text}</Text>
      <Pressable onPress={onPress} hitSlop={6}><Text style={{ color: C.brand, fontWeight: '700' }}>{action}</Text></Pressable>
    </View>
  );
}
