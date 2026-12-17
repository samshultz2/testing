import React, { useEffect, useState } from 'react';
import { Image, Linking, View } from 'react-native';
import { api, authImage } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { Avatar, Button, C, Card, Empty, ErrorBox, Field, Group, Info, Loading, Pill, Row, Screen, Section, Text } from '../ui';

function Photo({ s, size = 42 }: { s: any; size?: number }) {
  const [bad, setBad] = useState(false);
  if (s.photo_url && !bad) {
    return <Image source={authImage(`/staff/students/${s.id}/photo`)} onError={() => setBad(true)}
      style={{ width: size, height: size, borderRadius: size / 2, backgroundColor: '#e2e8f0' }} />;
  }
  return <Avatar name={s.name || s.full_name} size={size} />;
}

export default function StudentsScreen({ navigation }: any) {
  const [q, setQ] = useState('');
  const [search, setSearch] = useState('');
  useEffect(() => { const t = setTimeout(() => setSearch(q.trim()), 350); return () => clearTimeout(t); }, [q]);
  const list = useLoad(() => api.web('students', { search, per_page: 40 }), [search]);
  const d = list.data;
  return (
    <Screen refreshing={list.loading && !!d} onRefresh={list.reload}>
      <Field label="Search" icon="search" value={q} onChangeText={setQ} placeholder="Name or Student ID" autoCorrect={false} />
      {list.error ? <ErrorBox message={list.error} onRetry={list.reload} /> : null}
      {list.loading && !d ? <Loading /> : null}
      {d ? (
        <>
          <Section title={`${d.total} student${d.total === 1 ? '' : 's'}`} />
          <Group>
            {d.students?.length ? d.students.map((s: any) => (
              <Row key={s.id} title={s.name} sub={[s.student_id, s.current_class].filter(Boolean).join(' · ')}
                lead={<Photo s={s} />} onPress={() => navigation.navigate('Student', { id: s.id, name: s.name })} />
            )) : <Empty icon="search-outline" text="No student matched." />}
          </Group>
          {d.has_next ? <Text style={{ color: C.muted, textAlign: 'center', fontSize: 13 }}>Showing the first {d.students.length}. Search to narrow it down.</Text> : null}
        </>
      ) : null}
    </Screen>
  );
}

export function StudentScreen({ route, navigation }: any) {
  const { features } = useAuth();
  const id = route.params.id;
  const v = useLoad(() => api.web(`students/${id}`), [id]);
  if (v.loading && !v.data) return <Loading />;
  if (v.error) return <Screen><ErrorBox message={v.error} onRetry={v.reload} /></Screen>;
  const d = v.data; const s = d.student;
  const enr = (d.enrollments || []).find((e: any) => e.active) || d.enrollments?.[0];
  const att = d.attendance;
  return (
    <Screen refreshing={v.loading} onRefresh={v.reload}>
      <Card style={{ alignItems: 'center' }}>
        <Photo s={{ ...s, name: s.full_name }} size={84} />
        <Text style={{ fontSize: 20, fontWeight: '700', color: C.ink, marginTop: 10, textAlign: 'center' }}>{s.full_name}</Text>
        <Text style={{ color: C.muted, marginTop: 2 }}>{[s.student_id, enr ? `${enr.class} ${enr.arm}`.trim() : ''].filter(Boolean).join(' · ')}</Text>
        <View style={{ flexDirection: 'row', gap: 6, marginTop: 10, flexWrap: 'wrap', justifyContent: 'center' }}>
          {s.gender ? <Pill text={s.gender} tint="slate" /> : null}
          {s.stream ? <Pill text={s.stream} tint="violet" /> : null}
          {s.boarding_status ? <Pill text={s.boarding_status} tint="sky" /> : null}
          {s.is_graduated ? <Pill text="Graduated" tint="green" /> : null}
        </View>
      </Card>
      {att ? (
        <Card>
          <Text style={{ color: C.muted, fontSize: 13 }}>Attendance{att.term ? ' · ' + att.term : ''}</Text>
          <Text style={{ fontSize: 26, fontWeight: '700', color: (att.percentage || 0) < (att.threshold || 75) ? C.warn : C.good }}>
            {Math.round(att.percentage || 0)}%
          </Text>
        </Card>
      ) : null}
      {d.contacts?.length ? (
        <>
          <Section title="Parents and guardians" />
          <Group>
            {d.contacts.map((c: any, i: number) => (
              <Row key={i} title={c.name || 'Contact'} sub={[c.relationship, c.phone_number].filter(Boolean).join(' · ')}
                icon="call" tint="green" onPress={c.phone_number ? () => Linking.openURL('tel:' + c.phone_number) : undefined} />
            ))}
          </Group>
        </>
      ) : null}
      <Section title="Details" />
      <Card style={{ paddingVertical: 4 }}>
        <Info label="Date of birth" value={s.date_of_birth ? `${s.date_of_birth}${s.age ? ` (${s.age})` : ''}` : ''} />
        <Info label="Religion" value={s.religion} />
        <Info label="House" value={s.house} />
        <Info label="Home address" value={s.home_address} />
        <Info label="JAMB subjects" value={(s.jamb_subjects || []).join(', ')} />
        <Info label="Target course" value={[s.target_course, s.target_university].filter(Boolean).join(' at ')} />
      </Card>
      {d.medical ? (
        <>
          <Section title="Medical" />
          <Card style={{ paddingVertical: 4 }}>
            <Info label="Blood group" value={d.medical.blood_group} />
            <Info label="Genotype" value={d.medical.genotype} />
            <Info label="Allergies" value={d.medical.allergies} />
            <Info label="Conditions" value={d.medical.medical_conditions} />
            <Info label="Emergency" value={d.medical.emergency_medical} />
          </Card>
        </>
      ) : null}
      {features.fees ? (
        <Button title="Fees and payments" icon="wallet-outline" kind="ghost"
          onPress={() => navigation.navigate('FeeStudent', { id: s.id, name: s.full_name })} />
      ) : null}
    </Screen>
  );
}
