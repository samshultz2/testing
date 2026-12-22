// Attendance follow-up: students below the attendance line this term and
// whether their parents have been called; the calls log underneath. The same
// page as the website's Attendance → Follow-up.
import React, { useState } from 'react';
import { Linking, Pressable, View } from 'react-native';
import { api } from '../../api';
import { download } from '../../site';
import { ActionMenu, Head, Seg } from '../../kit';
import { C, Card, ErrorBox, F, Icon, Loading, Screen, Stats, Text } from '../../ui';
import { studentDir } from '../../offline/students';
import { AttOfflineFallback, isNoNet } from '../OfflineScreens';
import { useLoader } from './MarkScreens';

export function AttFollowUpScreen({ navigation, route }: any) {
  const [tab, setTab] = useState<'students' | 'calls'>(route?.params?.tab === 'calls' ? 'calls' : 'students');
  const [status, setStatus] = useState<string>(route?.params?.status || 'not_called');
  const [cls, setCls] = useState<string>('');
  const r = useLoader<any>(() => api.site('/attendance/follow-up', { format: 'json', tab, status: tab === 'students' ? status : '', class_id: cls }), [tab, status, cls]);
  const d = r.data;
  const call = async (s: any) => {
    const dir = await studentDir();
    const st = dir?.students.find((x) => x.id === s.id);
    const p = st?.contacts.find((c) => c.is_primary) || st?.contacts[0];
    if (p?.phone_number) {
      Linking.openURL('tel:' + p.phone_number.replace(/\s+/g, ''));
      setTimeout(() => navigation.navigate('Student', { id: s.id, name: s.name, tab: 'contacts', logCall: Date.now() }), 400);
    } else navigation.navigate('Student', { id: s.id, name: s.name, tab: 'contacts' });
  };
  if (r.error) return <Screen>{isNoNet(r.error) ? <AttOfflineFallback navigation={navigation} /> : <ErrorBox message={r.error} onRetry={r.reload} />}</Screen>;
  if (!d) return <Loading page />;
  return (
    <Screen refreshing={r.loading} onRefresh={r.reload}>
      <Head title="Follow-up and calls" sub={`${d.term?.name || ''} · below ${d.threshold}%`}
        right={tab === 'calls' ? <ActionMenu title="Export" items={[{ icon: 'document-outline', label: 'Download calls (CSV)',
          onPress: () => download(`/attendance/follow-up/calls.csv?class_id=${cls}`, 'Parent calls') }]} /> : undefined} />
      <Card>
        <Stats items={[[d.total, `Below ${d.threshold}%`], [d.called, 'Called'], [d.not_called, 'Not called']]} />
        {d.critical_not_called ? <Text style={{ color: '#b91c1c', marginTop: 8, fontSize: 13 }}>{d.critical_not_called} below {d.critical}% with no call yet.</Text> : null}
      </Card>
      <Seg value={tab} onChange={setTab} options={[{ value: 'students', label: 'Students' }, { value: 'calls', label: 'Calls log' }]} />
      {d.classes?.length > 1 ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 10 }}>
          {[{ id: '', name: 'All classes' }, ...d.classes].map((c: any) => (
            <Chip key={String(c.id)} on={String(c.id) === cls} label={c.name} onPress={() => setCls(String(c.id))} />
          ))}
        </View>
      ) : null}
      {tab === 'students' ? (
        <>
          <View style={{ flexDirection: 'row', gap: 8, marginBottom: 10 }}>
            {[['not_called', 'Not called'], ['called', 'Called'], ['', 'Everyone']].map(([k, l]) => <Chip key={k} on={status === k} label={l} onPress={() => setStatus(k)} />)}
          </View>
          <Card style={{ paddingVertical: 4 }}>
            {d.students.length ? d.students.map((s: any) => (
              <Pressable key={s.id} onPress={() => navigation.navigate('Student', { id: s.id, name: s.name, tab: 'contacts' })}
                style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 10, borderTopWidth: 1, borderTopColor: C.line }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.bold, color: C.ink }} numberOfLines={1}>{s.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={2}>
                    {s.class} · {s.last_call ? `called ${s.last_call.when} · ${s.last_call.outcome_label}` : 'not called this term'}
                  </Text>
                </View>
                <Text style={{ fontFamily: F.head, fontSize: 16, color: s.critical ? '#b91c1c' : '#b45309', marginRight: 10 }}>{s.percentage}%</Text>
                <Pressable onPress={() => call(s)} hitSlop={8} accessibilityLabel={`Call ${s.name}'s parent`}
                  style={{ width: 38, height: 38, borderRadius: 12, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name="call-outline" size={18} color={C.brand} />
                </Pressable>
              </Pressable>
            )) : <Text style={{ color: C.muted, padding: 12 }}>{status ? 'Nobody here for this filter.' : `No student is below ${d.threshold}% this term.`}</Text>}
          </Card>
        </>
      ) : (
        <Card style={{ paddingVertical: 4 }}>
          {d.calls.length ? d.calls.map((c: any) => (
            <Pressable key={c.id} onPress={() => navigation.navigate('Student', { id: c.student_id, name: c.student, tab: 'contacts' })}
              style={{ paddingVertical: 10, borderTopWidth: 1, borderTopColor: C.line }}>
              <View style={{ flexDirection: 'row' }}>
                <Text style={{ flex: 1, fontFamily: F.bold, color: C.ink }} numberOfLines={1}>{c.student}</Text>
                <Text style={{ color: C.muted, fontSize: 12.5 }}>{c.when}</Text>
              </View>
              <Text style={{ color: C.slate, fontSize: 13 }}>{[c.class, c.contact_name || c.relationship, c.outcome_label, c.reason_label].filter(Boolean).join(' · ')}</Text>
              {c.note ? <Text style={{ color: C.muted, fontSize: 13 }}>{c.note}</Text> : null}
              <Text style={{ color: C.faint, fontSize: 12 }}>by {c.by}</Text>
            </Pressable>
          )) : <Text style={{ color: C.muted, padding: 12 }}>No calls logged this term.</Text>}
        </Card>
      )}
    </Screen>
  );
}

function Chip({ on, label, onPress }: { on: boolean; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="button" accessibilityState={{ selected: on }}
      style={{ paddingHorizontal: 12, paddingVertical: 7, borderRadius: 999, borderWidth: 1, borderColor: on ? C.brand : C.line, backgroundColor: on ? C.soft : 'transparent' }}>
      <Text style={{ color: on ? C.brand : C.slate, fontFamily: on ? F.bold : F.regular, fontSize: 13 }}>{label}</Text>
    </Pressable>
  );
}
