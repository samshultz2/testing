import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useSavedFn } from '../useSaved';
import { Button, C, Card, Empty, ErrorBox, Field, Icon, IconBox, Loading, P, PageHead, Pill, Screen, Text } from '../ui';
import { tbd } from '../theme';

export default function ResultsScreen({ navigation }: any) {
  // Terms, and released Mock WAEC ("competence") results for SSS3 (older servers have no list: none shown)
  const { data, error, loading, reload } = useSavedFn<any>('/results/terms', async () => {
    const [t, m] = await Promise.all([api.get('/results/terms'), api.get('/results/mocks').catch(() => ({ mocks: [] }))]);
    return { ...t, mocks: (m as any)?.mocks || [] };
  });
  const [open, setOpen] = useState<string | null>(null);
  const [pin, setPin] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');

  const unlock = async (termId: number) => {
    setBusy(true); setErr('');
    try {
      const r = await api.post('/results/check', { pin, term_id: termId });
      setPin(''); setOpen(null); reload();
      navigation.navigate('Report', { termId, initial: r });
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  const unlockMock = async (examId: number) => {
    setBusy(true); setErr('');
    try {
      const r = await api.post('/results/mock/check', { pin, exam_id: examId });
      setPin(''); setOpen(null); reload();
      navigation.navigate('MockWaecResult', { examId, initial: r });
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  const toggle = (k: string) => { setErr(''); setOpen(open === k ? null : k); };
  // One result row: tap to open (or show the card box when it still needs a card)
  const row = (k: string, title: string, sub: string, unlocked: boolean, go: () => void, check: () => void, note: string) => (
    <Card key={k} style={open === k ? { borderWidth: 1.5, borderColor: tbd('#c7d2fe') } : undefined}>
      <Pressable onPress={() => (unlocked ? go() : toggle(k))}
        style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.6 }]}>
        <IconBox name={unlocked ? 'ribbon' : 'lock-closed'} tint={unlocked ? 'violet' : 'amber'} size={46} />
        <View style={{ flex: 1, marginLeft: 14 }}>
          <Text style={{ fontSize: 17, fontWeight: '700', color: C.ink }}>{title}</Text>
          <Text style={{ color: C.muted, marginTop: 2 }}>{sub}</Text>
        </View>
        {unlocked ? <Pill text="Open" tint="green" /> : <Pill text="Needs card" tint="amber" />}
        <Icon name={open === k ? 'chevron-down' : 'chevron-forward'} size={18} color={C.faint} style={{ marginLeft: 6 }} />
      </Pressable>
      {open === k ? (
        <View style={{ paddingTop: 16, marginTop: 16, borderTopWidth: 1, borderTopColor: C.line }}>
          <P muted style={{ marginBottom: 12, fontSize: 14 }}>{note}</P>
          <Field label="Card PIN" icon="keypad-outline" value={pin} onChangeText={setPin} autoCapitalize="characters"
            autoCorrect={false} placeholder="12-character PIN" />
          {err ? <Text style={{ color: C.bad, marginBottom: 10 }}>{err}</Text> : null}
          <Button title="Check result" icon="lock-open-outline" onPress={check} busy={busy} disabled={pin.trim().length < 6} />
        </View>
      ) : null}
    </Card>
  );

  if (loading && !data) return <Loading page />;
  const terms = data?.terms || [];
  const mocks = data?.mocks || [];
  return (
    <Screen top refreshing={loading} onRefresh={reload}>
      <PageHead title="Results" sub={mocks.length ? "Your mock WAEC and term results" : "Your report cards, term by term"} />
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {data && !terms.length && !mocks.length ? (
        <Card><Empty icon="ribbon-outline" text="No results have been released for you yet. They show here when your school releases them." /></Card>
      ) : null}
      {mocks.length ? <Text style={{ fontSize: 13, fontWeight: '800', color: C.muted, letterSpacing: 0.6, marginTop: 6, marginBottom: 8 }}>MOCK WAEC · COMPETENCE</Text> : null}
      {mocks.map((m: any) => row('m' + m.id, m.title + ' Result', [m.name !== m.title ? m.name : '', m.session].filter(Boolean).join(' · '), m.unlocked,
        () => navigation.navigate('MockWaecResult', { examId: m.id }), () => unlockMock(m.id),
        'Enter the PIN on your result-checker card. You only need a card once for each mock.'))}
      {mocks.length && terms.length ? <Text style={{ fontSize: 13, fontWeight: '800', color: C.muted, letterSpacing: 0.6, marginTop: 6, marginBottom: 8 }}>TERM REPORT CARDS</Text> : null}
      {terms.map((t: any) => row('t' + t.id, t.name, t.session, t.unlocked, () => navigation.navigate('Report', { termId: t.id }), () => unlock(t.id),
        'Enter the PIN on your result-checker card. You only need a card once for each term.'))}
    </Screen>
  );
}
