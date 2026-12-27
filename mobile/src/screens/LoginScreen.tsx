import React, { useEffect, useState } from 'react';
import { Image, Platform, View } from 'react-native';
import * as Device from 'expo-device';
import { api } from '../api';
import { useAuth } from '../auth';
import { APP_VERSION } from '../config';
import { Button, C, Card, ErrorBox, F, Field, Hero, HeroText, HeroTitle, Icon, IconBox, Screen, Text } from '../ui';
import { tbg } from '../theme';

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
    <Screen top>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 22, marginTop: 4 }}>
        {school?.logo_url ? (
          <Image source={{ uri: school.logo_url }} style={{ width: 52, height: 52, borderRadius: 14, backgroundColor: tbg('#fff'), marginRight: 12 }} resizeMode="contain" />
        ) : <View style={{ marginRight: 12 }}><IconBox name="school" tint="slate" size={52} /></View>}
        <View style={{ flex: 1 }}>
          <Text style={{ fontFamily: F.head, fontSize: 19, color: C.ink }} numberOfLines={2}>{school?.name || 'Your school'}</Text>
          {school?.motto ? <Text style={{ color: C.muted, fontStyle: 'italic', fontSize: 13.5 }} numberOfLines={1}>{school.motto}</Text> : null}
        </View>
      </View>
      <Hero compact>
        <HeroTitle>Welcome back 👋</HeroTitle>
        <HeroText>Sign in with the Student ID and password you use on your school’s exam portal.</HeroText>
      </Hero>
      <Card style={{ padding: 20 }}>
        <Field label="Student ID" icon="id-card-outline" value={sid} onChangeText={setSid} autoCapitalize="characters"
          autoCorrect={false} placeholder="e.g. STU00001" returnKeyType="next" />
        <Field label="Password" icon="lock-closed-outline" value={pw} autoFocus={!!prefill.studentId} onChangeText={setPw} secureTextEntry placeholder="Your portal password"
          onSubmitEditing={submit} returnKeyType="go" />
        <Button title="Sign in" icon="log-in-outline" onPress={submit} busy={busy} disabled={!sid.trim() || !pw} style={{ marginTop: 4 }} />
        <Text style={{ color: C.muted, fontSize: 13.5, textAlign: 'center', marginTop: 14, lineHeight: 19 }}>
          Forgot your password? Ask your teacher or the school office.
        </Text>
      </Card>
      {err ? <ErrorBox message={err} /> : null}
      <Button title="Choose a different school" icon="swap-horizontal" kind="ghost" onPress={changeSchool} />
      <View style={{ flexDirection: 'row', justifyContent: 'center', alignItems: 'center', marginTop: 18 }}>
        <Icon name="lock-closed" size={13} color={C.good} style={{ marginRight: 6 }} />
        <Text style={{ color: C.muted, fontSize: 12.5 }}>Secure, encrypted sign-in</Text>
      </View>
    </Screen>
  );
}
