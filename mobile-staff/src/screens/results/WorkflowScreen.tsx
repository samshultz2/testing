import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { act, canWrite, openUrl, pct, useSite } from '../../site';
import { Banner, Blank, Check, Head, Meter, PageView, Ring, TermClass, useNotice } from '../../kit';
import { Button, C, Card, F, Hero, Icon, IconBox, IconName, Section, Text } from '../../ui';
import { confirm } from '../../confirm';
import { Flow, subLine } from './common';
import { tbg, tfg, tbd } from '../../theme';

/** Results overview: the checklist for a class's term results, scores still
 *  missing by subject, working out positions, printing and releasing. */
import { ResOfflineScreen } from './OfflineResultsScreens';

export default function WorkflowScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/workflow');
  const { notify, banner } = useNotice();
  const [busy, setBusy] = useState(false);
  const [showDone, setShowDone] = useState(false);
  const [notifyParents, setNotifyParents] = useState(false);
  // No connection: this term's results kept on the phone, to read.
  if ((!p.data && /no connection/i.test(p.error || '')) || p.keptAt) return <ResOfflineScreen navigation={navigation} />;
  return (
    <PageView p={p}>{() => {
      const d = p.data; const s = d.steps; const u = d.urls || {};
      const steps: { key: string; icon: IconName; title: string; done: number; total: number; text: string; todo: string; href: string; action: string }[] = s ? [
        { key: 'subjects', icon: 'book', title: 'Subjects set up', done: s.subjects > 0 ? 1 : 0, total: 1,
          text: s.subjects ? `${s.subjects} subjects on this class` : 'No subjects assigned to this class yet', todo: 'Add subjects to this class', href: u.class_subjects, action: 'Manage' },
        { key: 'students', icon: 'people', title: 'Students enrolled', done: s.students > 0 ? 1 : 0, total: 1,
          text: s.students ? `${s.students} students in this class` : 'No students enrolled yet', todo: 'Enrol students into this class', href: u.enrol, action: 'Enrol' },
        { key: 'scores', icon: 'create', title: 'Scores entered', done: s.scores_entered, total: s.scores_expected,
          text: `${s.scores_entered} of ${s.scores_expected} score boxes filled`, todo: `${Math.max(0, s.scores_expected - s.scores_entered)} scores still to enter`, href: u.scores || u.bulk_entry, action: 'Enter scores' },
        { key: 'positions', icon: 'podium', title: 'Results & positions', done: s.positions, total: s.students,
          text: `${s.positions} of ${s.students} students ranked`, todo: 'Work out results and class positions', href: u.broadsheet, action: 'Broadsheet' },
        { key: 'comments', icon: 'chatbox-ellipses', title: 'Report comments', done: s.comments, total: s.students,
          text: `${s.comments} of ${s.students} have a form-teacher comment`, todo: `${Math.max(0, s.students - s.comments)} report comments to write`, href: u.comments, action: 'Write' },
        { key: 'behaviour', icon: 'star-half', title: 'Behaviour ratings', done: s.behaviour, total: s.students,
          text: `${s.behaviour} of ${s.students} rated`, todo: `${Math.max(0, s.students - s.behaviour)} students to rate for behaviour`, href: u.affective, action: 'Rate' },
      ] : [];
      const frac = (st: any) => (st.total ? Math.min(1, st.done / st.total) : 0);
      const overall = steps.length ? (steps.reduce((a, st) => a + frac(st), 0) / steps.length) * 100 : 0;
      const doneCount = steps.filter((st) => frac(st) >= 1).length;
      const next = steps.find((st) => frac(st) < 1);
      const sp: any[] = (s && s.subjects_progress) || [];
      const behind = sp.filter((x) => x.entered < x.expected);
      const scoresPct = s ? pct(s.scores_entered, s.scores_expected) : 0;
      const compute = async () => {
        setBusy(true);
        const r = await act(u.compute, { term_id: d.term_id, assignment_id: d.assignment_id });
        setBusy(false);
        if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error || 'Could not compute.');
      };
      const release = async () => {
        const ok = await confirm(d.published ? 'Hide results?' : 'Release results?',
          d.published ? 'Parents and the result checker will no longer see this term’s results.' : 'Parents and the result checker will see this term’s results. This applies to every class.',
          d.published ? 'Hide' : 'Release');
        if (!ok) return;
        const r = await act(u.publish, { notify: !d.published && notifyParents ? 'on' : '' });
        if (!r.ok) return notify('error', r.error || 'Could not change the release.');
        notify('success', r.message);
        if (r.redirect && /\/messages\/\d+|\/compose/.test(r.redirect)) openUrl(navigation, r.redirect);
        p.refresh();
      };
      const go = (href?: string) => href && openUrl(navigation, href);
      return (
        <>
          <Head title="Results" sub={s ? subLine(d) : 'Pick a class to see where its results stand'} />
          {banner}
          <TermClass d={d} go={p.go} />
          <Flow d={d} current="workflow" navigation={navigation} />
          {!s ? (
            <Blank icon="hand-left-outline" title="Choose a class" text="Pick a term and class above to see its results checklist, which subjects are still missing scores, and to release results." />
          ) : (
            <>
              <Hero compact>
                <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                  <Ring value={overall} label="ready" dark size={84} />
                  <View style={{ flex: 1, marginLeft: 16 }}>
                    <Text style={{ fontFamily: F.head, fontSize: 19, color: '#fff', lineHeight: 24 }}>
                      {doneCount === steps.length ? 'Ready to print and release' : `${doneCount} of ${steps.length} steps done`}</Text>
                    <Text style={{ color: 'rgba(255,255,255,0.72)', marginTop: 5, lineHeight: 19, fontSize: 13.5 }}>
                      {next ? `Next: ${next.todo}.` : `Every step is complete for ${d.selected_label}.`}</Text>
                  </View>
                </View>
                {next && next.href ? (
                  <Pressable accessibilityRole="button" onPress={() => go(next.href)} style={({ pressed }) => [{ marginTop: 16, height: 46, borderRadius: 14,
                    backgroundColor: '#fff', flexDirection: 'row', alignItems: 'center', justifyContent: 'center' }, pressed && { opacity: 0.8 }]}>
                    <Text style={{ fontFamily: F.bold, color: '#15132b', fontSize: 15 }}>{next.action}</Text>
                    <Icon name="arrow-forward" size={17} color="#15132b" style={{ marginLeft: 6 }} />
                  </Pressable>
                ) : null}
              </Hero>
              <Section title="Steps" />
              <Card style={{ paddingVertical: 8 }}>
                {steps.map((st, i) => {
                  const ok = frac(st) >= 1; const isNext = next && next.key === st.key; const last = i === steps.length - 1;
                  return (
                    <Pressable key={st.key} onPress={() => go(st.href)} accessibilityRole="button" accessibilityLabel={`${st.title}. ${st.text}. ${st.action}`}
                      style={({ pressed }) => [{ flexDirection: 'row' }, pressed && { opacity: 0.6 }]}>
                      <View style={{ width: 34, alignItems: 'center' }}>
                        <View style={{ width: 30, height: 30, borderRadius: 15, marginTop: 10, alignItems: 'center', justifyContent: 'center',
                          backgroundColor: ok ? tbg('#16a34a') : isNext ? C.brand : tbg('#f1f5f9') }}>
                          {ok ? <Icon name="checkmark" size={16} color="#fff" />
                            : <Text style={{ fontFamily: F.bold, fontSize: 13, color: isNext ? '#fff' : C.muted }}>{i + 1}</Text>}
                        </View>
                        {!last ? <View style={{ flex: 1, width: 2, marginVertical: 3, borderRadius: 1, backgroundColor: ok ? tbg('#86efac') : C.line }} /> : null}
                      </View>
                      <View style={{ flex: 1, marginLeft: 12, paddingTop: 12, paddingBottom: last ? 10 : 16 }}>
                        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                          <Text style={{ flex: 1, fontFamily: F.semi, fontSize: 15.5, color: C.ink }}>{st.title}</Text>
                          <View style={{ paddingHorizontal: 11, paddingVertical: 5, borderRadius: 99, backgroundColor: isNext ? C.brand : C.soft }}>
                            <Text style={{ fontFamily: F.bold, fontSize: 12.5, color: isNext ? '#fff' : C.brand }}>{st.action}</Text>
                          </View>
                        </View>
                        <Text style={{ fontSize: 13, color: C.muted, marginTop: 2 }}>{st.text}</Text>
                        {st.total > 1 && !ok ? <Meter value={st.done} max={st.total} /> : null}
                      </View>
                    </Pressable>
                  );
                })}
              </Card>

              {sp.length > 0 ? (
                <>
                  <Section title="Scores by subject" action={behind.length && behind.length < sp.length ? (showDone ? 'Hide complete' : `Show all ${sp.length}`) : undefined}
                    onAction={() => setShowDone(!showDone)} />
                  <Card style={{ paddingVertical: 4 }}>
                    {behind.length === 0 ? <Text style={{ color: C.good, paddingVertical: 12 }}>Every subject has all its scores in.</Text> : null}
                    {(showDone || !behind.length ? sp : behind).map((x, i, arr) => {
                      const pc = pct(x.entered, x.expected);
                      return (
                        <Pressable key={x.id} onPress={() => go(x.url)} style={{ paddingVertical: 12, borderBottomWidth: i < arr.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9') }}>
                          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
                            <View style={{ flex: 1 }}>
                              <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{x.name}</Text>
                              <Text style={{ fontSize: 12.5, color: C.muted }}>{x.teacher || 'No teacher assigned'}</Text>
                            </View>
                            <View style={{ paddingHorizontal: 9, paddingVertical: 4, borderRadius: 99, backgroundColor: tbg(pc >= 100 ? '#dcfce7' : pc >= 50 ? '#fef3c7' : '#fee2e2') }}>
                              <Text style={{ fontFamily: F.bold, fontSize: 12.5, color: tfg(pc >= 100 ? '#15803d' : pc >= 50 ? '#b45309' : '#b91c1c') }}>{pc}%</Text>
                            </View>
                            <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginLeft: 6 }} />
                          </View>
                          <Meter value={x.entered} max={x.expected} />
                        </Pressable>
                      );
                    })}
                  </Card>
                </>
              ) : null}

              <Section title="Finish up" />
              <Card>
                {scoresPct < 100 ? <Banner tone="warn" text={`${100 - scoresPct}% of scores are still missing. Positions worked out now will change as scores come in.`} /> : null}
                {canWrite(d, 'scores_tools') ? <Button title="Work out results & positions" icon="podium" busy={busy} onPress={compute} /> : null}
                {canWrite(d, 'reportcard_batch') && canWrite(d, 'cards') && u.print_all ? (
                  <Button title="Print all report cards" icon="print" kind="ghost" onPress={() => go(u.print_all)} style={{ marginTop: 10 }} />
                ) : null}
              </Card>
              {canWrite(d, 'cards') && u.publish ? (
                <Card style={d.published ? { backgroundColor: tbg('#f0fdf4') } : undefined}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10 }}>
                    <IconBox name={d.published ? 'eye' : 'eye-off'} tint={d.published ? 'green' : 'slate'} size={42} />
                    <View style={{ flex: 1, marginLeft: 12 }}>
                      <Text style={{ fontFamily: F.headSemi, fontSize: 16.5, color: C.ink }}>{d.published ? 'Released' : 'Not released'}</Text>
                      <Text style={{ fontSize: 13, color: C.muted }}>{d.published ? 'Parents and the result checker can see this term’s results.' : 'Parents can’t see this term’s results yet.'}</Text>
                    </View>
                  </View>
                  {!d.published ? <Check label="Notify parents" value={notifyParents} onChange={setNotifyParents} /> : null}
                  <Button title={d.published ? 'Hide results' : 'Release results'} kind={d.published ? 'danger' : 'primary'} onPress={release} style={{ marginTop: 6 }} />
                  <Text style={{ fontSize: 12, color: C.muted, marginTop: 8, textAlign: 'center' }}>Applies to every class for this term.</Text>
                </Card>
              ) : null}
            </>
          )}
        </>
      );
    }}</PageView>
  );
}
