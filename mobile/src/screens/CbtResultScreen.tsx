import React, { useEffect } from 'react';
import { View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import WebDoc from '../components/WebDoc';
import { reviewHtml } from '../components/review';
import { useSavedFn } from '../useSaved';
import { C, Card, ErrorBox, H1, Loading, P, Screen } from '../ui';

export default function CbtResultScreen({ route }: any) {
  const { baseUrl } = useAuth();
  const { data, error, loading, reload } = useSavedFn<any>(`/cbt/${route.params.examId}/result`, () => api.get(`/cbt/${route.params.examId}/result`));
  useEffect(() => {                                        // still being graded: check again shortly
    if (data?.status === 'grading') { const t = setTimeout(reload, 5000); return () => clearTimeout(t); }
  }, [data, reload]);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (loading && !data) return <Loading page />;
  if (data.status === 'grading') return <Loading page text="Marking your test…" />;
  const rows = data.review.map((r: any, i: number) => {
    const letters = 'ABCD';
    return {
      n: i + 1, html: r.html, image: r.image,
      state: !r.selected ? 'skipped' : r.is_correct ? 'correct' : 'wrong',
      options: r.options.map((o: any, j: number) => ({ label: letters[j], html: o.html, pick: o.value === r.selected, right: o.value === r.correct })),
    };
  });
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ padding: 16, paddingBottom: 0 }}>
        <H1>{data.exam.title}</H1>
        <Card style={{ alignItems: 'center' }}>
          <P muted>Your score</P>
          <H1>{data.score} / {data.total}</H1>
          <P muted>{data.raw_score} of {data.raw_total} marks</P>
        </Card>
      </View>
      <WebDoc base={baseUrl} dollars body={reviewHtml(rows)} />
    </View>
  );
}
