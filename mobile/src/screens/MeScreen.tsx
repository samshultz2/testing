import React from 'react';
import { Alert, Platform, Text } from 'react-native';
import { useAuth } from '../auth';
import { APP_VERSION } from '../config';
import { Button, C, Card, H2, P, Row, Screen } from '../ui';

export default function MeScreen({ navigation }: any) {
  const { student, school, signOut, changeSchool } = useAuth();
  const confirm = (msg: string, fn: () => void) => {
    if (Platform.OS === 'web') { fn(); return; }
    Alert.alert('Are you sure?', msg, [{ text: 'Cancel', style: 'cancel' }, { text: 'Yes', onPress: fn }]);
  };
  return (
    <Screen>
      <Card>
        <H2>{student?.surname} {student?.first_name}</H2>
        <P muted>{student?.student_id}{student?.class ? ' · ' + student.class : ''}</P>
        <P muted>{school?.name}</P>
      </Card>
      <Card style={{ paddingVertical: 4 }}>
        <Row title="Timetable" onPress={() => navigation.navigate('Timetable')} right={<Text style={{ color: C.muted }}>›</Text>} />
        <Row title="Notices" onPress={() => navigation.navigate('Notices')} right={<Text style={{ color: C.muted }}>›</Text>} />
        <Row title="Study progress" onPress={() => navigation.navigate('Progress')} right={<Text style={{ color: C.muted }}>›</Text>} />
        <Row title="Calculator" onPress={() => navigation.navigate('Calculator')} right={<Text style={{ color: C.muted }}>›</Text>} />
      </Card>
      <Button title="Sign out" kind="ghost" onPress={() => confirm('Sign out of this phone?', signOut)} />
      <Button title="Change school" kind="ghost" style={{ marginTop: 10 }}
        onPress={() => confirm('Sign out and choose another school?', changeSchool)} />
      <P muted style={{ textAlign: 'center', marginTop: 18, fontSize: 12 }}>EduSyncra app {APP_VERSION}</P>
    </Screen>
  );
}
