// A student's study history by topic: tick topics and remove them (their
// questions stop coming back for review and stop counting as seen). Used on
// the Test student screen and on each student's activity page (admins).
import React, { useMemo, useState } from 'react';
import { View } from 'react-native';
import { confirm } from '../confirm';
import { act } from '../site';
import { Check, Search } from '../kit';
import { Button, C, Text } from '../ui';
import { Panel } from '../screens/results/charts';

type Topic = { key: string; subject: string; topic: string; answers: number; questions: number; last: string };

export default function StudyTopics({ topics, url, extra, who, onDone, notify }: {
  topics: Topic[]; url: string; extra?: Record<string, string>; who: string;
  onDone: () => void; notify: (kind: 'success' | 'error', msg: string) => void;
}) {
  const [q, setQ] = useState('');
  const [on, setOn] = useState<Record<string, boolean>>({});
  const [busy, setBusy] = useState(false);
  const shown = useMemo(() => {
    const w = q.trim().toLowerCase();
    return (topics || []).filter((t) => !w || `${t.subject} ${t.topic}`.toLowerCase().includes(w));
  }, [topics, q]);
  const picked = Object.keys(on).filter((k) => on[k]);
  const remove = async () => {
    if (!picked.length) return notify('error', 'Tick the topics to remove.');
    if (!(await confirm(`Remove ${picked.length} topic${picked.length === 1 ? '' : 's'}?`,
      `From ${who} study history. Their questions stop coming back for review and stop counting as seen. Other topics, streaks and badges stay.`, 'Remove'))) return;
    setBusy(true); const r = await act(url, { ...(extra || {}), topic: picked }); setBusy(false);
    notify(r.ok ? 'success' : 'error', r.ok ? r.message : r.error);
    if (r.ok) { setOn({}); onDone(); }
  };
  return (
    <Panel icon="layers-outline" title="Topics in the study history" sub={topics?.length ? 'Tick topics to remove them from the history' : undefined}>
      {!topics?.length ? <Text style={{ color: C.muted }}>No study questions answered yet.</Text> : (
        <>
          {topics.length > 8 ? <Search value={q} onChange={setQ} placeholder="Find a topic or subject" /> : null}
          {shown.length ? (
            <Check label={`Tick all ${q ? 'shown' : ''} (${shown.length})`.replace('  ', ' ')} value={shown.every((t) => on[t.key])}
              onChange={(v) => setOn({ ...on, ...Object.fromEntries(shown.map((t) => [t.key, v])) })} />
          ) : <Text style={{ color: C.muted }}>No topic matches.</Text>}
          {shown.map((t) => (
            <Check key={t.key} label={t.topic} value={!!on[t.key]} onChange={(v) => setOn({ ...on, [t.key]: v })}
              sub={`${t.subject} · ${t.questions} question${t.questions === 1 ? '' : 's'}${t.answers > t.questions ? ` (${t.answers} tries)` : ''}${t.last ? ` · last ${t.last}` : ''}`} />
          ))}
          <View style={{ height: 6 }} />
          <Button title={picked.length ? `Remove ${picked.length} ticked topic${picked.length === 1 ? '' : 's'}` : 'Remove ticked topics'}
            icon="trash-outline" kind="ghost" onPress={remove} busy={busy} />
        </>
      )}
    </Panel>
  );
}
