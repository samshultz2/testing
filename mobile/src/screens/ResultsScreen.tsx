import React, { useState } from 'react';
import { Text, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, Field, H2, Loading, P, Pill, Row, Screen } from '../ui';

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

  if (loading && !data) return <Loading />;
  return (
    <Screen refreshing={loading} onRefresh={reload}>
      {error ? <ErrorBox message={error} onRetry={reload} /> : null}
      {data && !data.terms.length ? (
        <Card><P muted>No results have been released for you yet. They show here when your school releases them.</P></Card>
      ) : null}
      {data?.terms.map((t: any) => (
        <Card key={t.id} style={{ paddingVertical: 6 }}>
          <Row title={t.name} sub={t.session}
            right={t.unlocked ? <Pill text="Open" /> : <Pill text="Needs card" color={C.warn} />}
            onPress={() => (t.unlocked ? navigation.navigate('Report', { termId: t.id }) : setOpen(open === t.id ? null : t.id))} />
          {open === t.id ? (
            <View style={{ paddingTop: 12 }}>
              <P muted style={{ marginBottom: 10, fontSize: 14 }}>
                Enter the PIN on your result-checker card. You only need a card once for each term.
              </P>
              <Field label="Card PIN" value={pin} onChangeText={setPin} autoCapitalize="characters"
                autoCorrect={false} placeholder="12-character PIN" />
              {err ? <Text style={{ color: C.bad, marginBottom: 10 }}>{err}</Text> : null}
              <Button title="Check result" onPress={() => unlock(t.id)} busy={busy} disabled={pin.trim().length < 6} />
            </View>
          ) : null}
        </Card>
      ))}
      <H2> </H2>
    </Screen>
  );
}
