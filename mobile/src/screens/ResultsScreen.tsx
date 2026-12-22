import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, Empty, ErrorBox, Field, Icon, IconBox, Loading, P, PageHead, Pill, Screen, Text } from '../ui';

export default function ResultsScreen({ navigation }: any) {
  const { data, error, loading, reload } = useLoad(() => api.get('/results/terms'));
  const [open, setOpen] = useState<number | null>(null);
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

  if (loading && !data) return <Loading page />;
  const terms = data?.terms || [];
  return (
    <Screen top refreshing={loading} onRefresh={reload}>
      <PageHead title="Results" sub="Your report cards, term by term" />
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {data && !terms.length ? (
        <Card><Empty icon="ribbon-outline" text="No results have been released for you yet. They show here when your school releases them." /></Card>
      ) : null}
      {terms.map((t: any) => (
        <Card key={t.id} style={open === t.id ? { borderWidth: 1.5, borderColor: '#c7d2fe' } : undefined}>
          <Pressable onPress={() => (t.unlocked ? navigation.navigate('Report', { termId: t.id }) : setOpen(open === t.id ? null : t.id))}
            style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center' }, pressed && { opacity: 0.6 }]}>
            <IconBox name={t.unlocked ? 'ribbon' : 'lock-closed'} tint={t.unlocked ? 'violet' : 'amber'} size={46} />
            <View style={{ flex: 1, marginLeft: 14 }}>
              <Text style={{ fontSize: 17, fontWeight: '700', color: C.ink }}>{t.name}</Text>
              <Text style={{ color: C.muted, marginTop: 2 }}>{t.session}</Text>
            </View>
            {t.unlocked ? <Pill text="Open" tint="green" /> : <Pill text="Needs card" tint="amber" />}
            <Icon name={open === t.id ? 'chevron-down' : 'chevron-forward'} size={18} color={C.faint} style={{ marginLeft: 6 }} />
          </Pressable>
          {open === t.id ? (
            <View style={{ paddingTop: 16, marginTop: 16, borderTopWidth: 1, borderTopColor: C.line }}>
              <P muted style={{ marginBottom: 12, fontSize: 14 }}>
                Enter the PIN on your result-checker card. You only need a card once for each term.
              </P>
              <Field label="Card PIN" icon="keypad-outline" value={pin} onChangeText={setPin} autoCapitalize="characters"
                autoCorrect={false} placeholder="12-character PIN" />
              {err ? <Text style={{ color: C.bad, marginBottom: 10 }}>{err}</Text> : null}
              <Button title="Check result" icon="lock-open-outline" onPress={() => unlock(t.id)} busy={busy} disabled={pin.trim().length < 6} />
            </View>
          ) : null}
        </Card>
      ))}
    </Screen>
  );
}
