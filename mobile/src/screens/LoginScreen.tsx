import React, { useEffect, useState } from 'react';
import { Image, Platform, View } from 'react-native';
import * as Device from 'expo-device';
import { api } from '../api';
import { useAuth } from '../auth';
import { APP_VERSION } from '../config';
import { Button, Card, ErrorBox, Field, H1, P, Screen } from '../ui';

export default function LoginScreen() {
  const { school, baseUrl, signIn, changeSchool, prefill } = useAuth();
  const [sid, setSid] = useState(prefill.studentId);
  useEffect(() => { if (prefill.studentId) setSid(prefill.studentId); }, [prefill]);
  const [pw, setPw] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');

  const submit = async () => {
    setBusy(true); setErr('');
    try {
      const r = await api.probe<any>(baseUrl, '/auth/login', {
        student_id: sid.trim(), password: pw,
        device: [Device.manufacturer, Device.modelName].filter(Boolean).join(' ').slice(0, 100),
        platform: Platform.OS, app_version: APP_VERSION,
      });
      await signIn(baseUrl, r.token, r.school, r.student);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  return (
    <Screen>
      <View style={{ alignItems: 'center', marginTop: 28, marginBottom: 18 }}>
        {school?.logo_url ? <Image source={{ uri: school.logo_url }} style={{ width: 80, height: 80, marginBottom: 10 }} resizeMode="contain" /> : null}
        <H1>{school?.name || 'Your school'}</H1>
        {school?.motto ? <P muted style={{ textAlign: 'center', fontStyle: 'italic' }}>{school.motto}</P> : null}
      </View>
      <Card>
        <Field label="Student ID" value={sid} onChangeText={setSid} autoCapitalize="characters"
          autoCorrect={false} placeholder="Your Student ID" returnKeyType="next" />
        <Field label="Password" value={pw} autoFocus={!!prefill.studentId} onChangeText={setPw} secureTextEntry placeholder="Your portal password"
          onSubmitEditing={submit} returnKeyType="go" />
        <Button title="Sign in" onPress={submit} busy={busy} disabled={!sid.trim() || !pw} />
      </Card>
      {err ? <ErrorBox message={err} /> : null}
      <P muted style={{ textAlign: 'center', fontSize: 13 }}>Use the same Student ID and password as your school’s exam portal.</P>
      <Button title="Choose a different school" kind="ghost" onPress={changeSchool} style={{ marginTop: 18 }} />
    </Screen>
  );
}
