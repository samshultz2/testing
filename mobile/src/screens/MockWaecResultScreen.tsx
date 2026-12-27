import React, { useState } from 'react';
import { ActivityIndicator, Image, Pressable, View } from 'react-native';
import { api, getBaseUrl, getToken } from '../api';
import { openPdf } from '../pdf';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, H1, Loading, P, Pill, Screen, Text } from '../ui';
import { tbg, tfg } from '../theme';

/** An SSS3 student's Mock WAEC ("competence") result: subjects with score,
 *  grade and remark, the credits summary, and the printed slip as a PDF. */
function Stat({ label, value }: { label: string; value: any }) {
  return (
    <View style={{ width: '50%', paddingVertical: 6 }}>
      <Text style={{ color: C.muted, fontSize: 12 }}>{label}</Text>
      <Text style={{ fontSize: 18, fontWeight: '700', color: C.ink }}>{value ?? '—'}</Text>
    </View>
  );
}

const GOOD = ['A1', 'B2', 'B3', 'C4', 'C5', 'C6'];

export default function MockWaecResultScreen({ route }: any) {
  const { examId, initial } = route.params;
  const { data, error, loading, reload } = useLoad(async () => initial || api.get('/results/mock/' + examId), [examId]);
  const [busy, setBusy] = useState(false);
  const [pdfErr, setPdfErr] = useState('');
  const [slipState, setSlipState] = useState<'loading' | 'ok' | 'error'>('loading');

  const download = async () => {
    setBusy(true); setPdfErr('');
    try {
      await openPdf(`/results/mock/${examId}/pdf`, `competence_result_${examId}.pdf`, 'Competence result');
    } catch (e: any) { setPdfErr(e.message || 'Could not download the result.'); } finally { setBusy(false); }
  };

  if (loading && !data) return <Loading page />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const m = data.mock, r = data.result;
  return (
    <Screen>
      <H1>{m.title} Result</H1>
      <P muted>{[m.name !== m.title ? m.name : '', m.session, m.date].filter(Boolean).join(' · ')}</P>
      {data.uses_left !== undefined ? <P muted>Card checks left: {data.uses_left}</P> : null}
      {/* The result slip as the school prints it (drawn by the server for this student only); tap for the PDF */}
      {slipState !== 'error' ? (
        <Card style={{ padding: 8 }}>
          <Pressable onPress={download} accessibilityLabel="Open your result slip as a PDF"
            style={({ pressed }) => [pressed && { opacity: 0.8 }]}>
            <View style={{ width: '100%', aspectRatio: 210 / 297, borderRadius: 8, overflow: 'hidden', backgroundColor: tbg('#fff') }}>
              <Image source={{ uri: `${getBaseUrl()}/api/v1/results/mock/${examId}/slip.png?w=1000`, headers: { Authorization: 'Bearer ' + getToken() } }}
                style={{ width: '100%', height: '100%' }} resizeMode="contain"
                onLoad={() => setSlipState('ok')} onError={() => setSlipState('error')} />
              {slipState === 'loading' ? (
                <View style={{ position: 'absolute', top: 0, bottom: 0, left: 0, right: 0, alignItems: 'center', justifyContent: 'center' }}>
                  <ActivityIndicator color={C.brand} />
                  <Text style={{ color: C.muted, marginTop: 8, fontSize: 13 }}>Drawing your result slip…</Text>
                </View>
              ) : null}
            </View>
          </Pressable>
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: 6 }}>Tap the slip to open it as a PDF</Text>
        </Card>
      ) : null}
      <Card>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
          <Stat label="Credits (A1–C6)" value={r.credits} />
          <Stat label="Distinctions" value={r.distinctions} />
          <Stat label="Average score" value={r.average != null ? r.average : null} />
          <Stat label="Papers sat" value={r.sat} />
        </View>
        <View style={{ marginTop: 8 }}>
          {r.five_credits_with_core
            ? <Pill text="5 credits including English and Maths" tint="green" />
            : <Pill text={r.missing_core?.length ? 'No credit yet in ' + r.missing_core.join(' and ') : 'Fewer than 5 credits'} tint="amber" />}
        </View>
      </Card>
      <Card style={{ padding: 0 }}>
        <View style={{ flexDirection: 'row', backgroundColor: C.soft, paddingVertical: 8 }}>
          <Text style={[cell, { flex: 1, fontWeight: '700' }]}>Subject</Text>
          <Text style={[cell, num, { fontWeight: '700' }]}>Score</Text>
          <Text style={[cell, num, { fontWeight: '700' }]}>Grade</Text>
          <Text style={[cell, { width: 92, fontWeight: '700' }]}>Remark</Text>
        </View>
        {r.subjects.map((s: any, i: number) => (
          <View key={i} style={{ flexDirection: 'row', paddingVertical: 9, borderTopWidth: 1, borderTopColor: C.line, alignItems: 'center' }}>
            <Text style={[cell, { flex: 1 }]}>{s.subject}</Text>
            <Text style={[cell, num]}>{s.absent ? '–' : s.score ?? '–'}</Text>
            <Text style={[cell, num, { fontWeight: '800', color: tfg(s.absent ? C.muted : GOOD.includes(s.grade) ? '#059669' : s.grade === 'F9' ? C.bad : C.ink) }]}>{s.absent ? 'ABS' : s.grade || '–'}</Text>
            <Text style={[cell, { width: 92, color: C.muted }]}>{s.remark}</Text>
          </View>
        ))}
      </Card>
      <Button title="Download result (PDF)" icon="download-outline" onPress={download} busy={busy} style={{ marginTop: 12 }} />
      {pdfErr ? <Text style={{ color: C.bad, marginTop: 8 }}>{pdfErr}</Text> : null}
    </Screen>
  );
}

const cell = { paddingHorizontal: 10, fontSize: 14, color: C.ink } as const;
const num = { width: 58, textAlign: 'center' } as const;
