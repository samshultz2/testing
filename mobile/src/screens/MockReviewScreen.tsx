import React, { useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import WebDoc from '../components/WebDoc';
import { reviewHtml } from '../components/review';
import { useSavedFn } from '../useSaved';
import { C, ErrorBox, Loading, Screen, Text } from '../ui';
import { tbg, tfg } from '../theme';

export default function MockReviewScreen({ route }: any) {
  const { baseUrl } = useAuth();
  const [sid, setSid] = useState<number | null>(null);
  const [show, setShow] = useState<'todo' | 'all'>('todo');
  const { data, error, loading, reload } = useSavedFn<any>(`/mock/${route.params.examId}/review?s=${sid || ''}`,
    () => api.get(`/mock/${route.params.examId}/review${sid ? '?s=' + sid : ''}`), [sid]);
  if (error) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (!data) return <Loading page />;
  const rows = show === 'all' ? data.rows : data.rows.filter((r: any) => r.state !== 'correct');
  const chip = (label: string, on: boolean, press: () => void, key?: any) => (
    <Pressable key={key ?? label} onPress={press} style={{ paddingHorizontal: 14, paddingVertical: 8, borderRadius: 999, backgroundColor: on ? C.brand : C.soft }}>
      <Text style={{ color: tfg(on ? '#fff' : C.brandDark), fontWeight: '700' }}>{label}</Text>
    </Pressable>
  );
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#fff') }}>
      <View>
        <ScrollView horizontal contentContainerStyle={{ padding: 8, gap: 6 }} showsHorizontalScrollIndicator={false}>
          {data.subjects.map((s: any) => chip(s.name, s.id === data.subject_id, () => setSid(s.id), s.id))}
        </ScrollView>
        <View style={{ flexDirection: 'row', gap: 6, paddingHorizontal: 8, paddingBottom: 8 }}>
          {chip('To look at again', show === 'todo', () => setShow('todo'))}
          {chip('All questions', show === 'all', () => setShow('all'))}
        </View>
      </View>
      {loading ? <Loading /> : rows.length
        ? <WebDoc base={baseUrl} body={reviewHtml(rows)} />
        : <Text style={{ padding: 20, color: C.muted }}>All correct in this subject — well done.</Text>}
    </View>
  );
}
