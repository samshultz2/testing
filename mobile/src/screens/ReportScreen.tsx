import React, { useState } from 'react';
import { Platform, ScrollView, Text, View } from 'react-native';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';
import { api, getBaseUrl, getToken } from '../api';
import { useLoad } from '../useLoad';
import { Button, C, Card, ErrorBox, H1, H2, Loading, P, Screen } from '../ui';

function Stat({ label, value }: { label: string; value: any }) {
  return (
    <View style={{ width: '50%', paddingVertical: 6 }}>
      <Text style={{ color: C.muted, fontSize: 12 }}>{label}</Text>
      <Text style={{ fontSize: 18, fontWeight: '700', color: C.ink }}>{value ?? '—'}</Text>
    </View>
  );
}

export default function ReportScreen({ route }: any) {
  const { termId, initial } = route.params;
  const { data, error, loading, reload } = useLoad(async () => initial || api.get('/results/' + termId), [termId]);
  const [busy, setBusy] = useState(false);
  const [pdfErr, setPdfErr] = useState('');

  const download = async () => {
    setBusy(true); setPdfErr('');
    const url = `${getBaseUrl()}/api/v1/results/${termId}/pdf`;
    const headers = { Authorization: 'Bearer ' + getToken() };
    try {
      if (Platform.OS === 'web') {
        const r = await fetch(url, { headers });
        if (!r.ok) throw new Error('Could not download the report card.');
        window.open(URL.createObjectURL(await r.blob()));
        return;
      }
      const file = FileSystem.cacheDirectory + `report_${termId}.pdf`;
      const r = await FileSystem.downloadAsync(url, file, { headers });
      if (r.status !== 200) throw new Error('Could not download the report card.');
      await Sharing.shareAsync(r.uri, { mimeType: 'application/pdf', dialogTitle: 'Report card', UTI: 'com.adobe.pdf' });
    } catch (e: any) { setPdfErr(e.message || 'Could not download the report card.'); } finally { setBusy(false); }
  };

  if (loading && !data) return <Loading />;
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  const r = data.report;
  return (
    <Screen>
      <H1>{data.term.full_name}</H1>
      {data.uses_left !== undefined ? <P muted>Card checks left: {data.uses_left}</P> : null}
      <Card>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
          <Stat label="Average" value={r.average_pct != null ? r.average_pct + '%' : r.average} />
          <Stat label="Grade" value={r.overall_grade} />
          <Stat label="Position" value={r.position ? `${r.position}${r.no_in_class ? ' of ' + r.no_in_class : ''}` : null} />
          <Stat label="Total" value={r.scores_obtainable ? `${r.total_score} / ${r.scores_obtainable}` : r.total_score} />
          <Stat label="Passed" value={r.total_subjects ? `${r.subjects_passed} of ${r.total_subjects}` : r.subjects_passed} />
          <Stat label="Attendance" value={r.attendance?.pct != null ? r.attendance.pct + '%' : null} />
        </View>
      </Card>
      <Card style={{ padding: 0 }}>
        <ScrollView horizontal>
          <View>
            <View style={{ flexDirection: 'row', backgroundColor: C.soft, paddingVertical: 8 }}>
              <Text style={[cell, { width: 150, fontWeight: '700' }]}>Subject</Text>
              {r.columns.map((c: string, i: number) => <Text key={i} style={[cell, { fontWeight: '700' }]}>{c}</Text>)}
              <Text style={[cell, { fontWeight: '700' }]}>Total</Text>
              <Text style={[cell, { fontWeight: '700' }]}>Grade</Text>
              <Text style={[cell, { width: 110, fontWeight: '700' }]}>Remark</Text>
            </View>
            {r.subjects.map((s: any, i: number) => (
              <View key={i} style={{ flexDirection: 'row', paddingVertical: 8, borderTopWidth: 1, borderTopColor: C.line }}>
                <Text style={[cell, { width: 150 }]}>{s.subject}</Text>
                {s.cells.map((v: any, j: number) => <Text key={j} style={cell}>{v ?? '–'}</Text>)}
                <Text style={[cell, { fontWeight: '700' }]}>{s.total || '–'}</Text>
                <Text style={[cell, { fontWeight: '700' }]}>{s.grade}</Text>
                <Text style={[cell, { width: 110 }]}>{s.remark}</Text>
              </View>
            ))}
          </View>
        </ScrollView>
      </Card>
      {r.teacher_comment || r.principal_comment ? (
        <Card>
          {r.teacher_comment ? <><H2>Form teacher</H2><P>{r.teacher_comment}</P></> : null}
          {r.principal_comment ? <><H2>Principal</H2><P>{r.principal_comment}</P></> : null}
        </Card>
      ) : null}
      {r.next_term_begins ? <P muted>Next term begins: {r.next_term_begins}</P> : null}
      <Button title="Download report card (PDF)" onPress={download} busy={busy} style={{ marginTop: 12 }} />
      {pdfErr ? <Text style={{ color: C.bad, marginTop: 8 }}>{pdfErr}</Text> : null}
    </Screen>
  );
}

const cell = { width: 62, paddingHorizontal: 8, fontSize: 14, color: C.ink } as const;
