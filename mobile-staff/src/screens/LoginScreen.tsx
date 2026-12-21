import React, { useState } from 'react';
import { Image, Linking, Platform, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { APP_VERSION } from '../config';
import { Button, C, Card, ErrorBox, F, Field, Hero, HeroText, HeroTitle, Icon, IconBox, Screen, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';

const deviceInfo = () => ({ device: 'Staff app (' + Platform.OS + ')', platform: Platform.OS, app_version: APP_VERSION });

export default function LoginScreen() {
  const { school, baseUrl, signIn, changeSchool, offlineNote } = useAuth();
  const [username, setUsername] = useState('');
  const [pw, setPw] = useState('');
  const [ticket, setTicket] = useState('');        // two-step sign-in waiting for a code
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');

  const done = async (r: any) => { await signIn(baseUrl, r.token, r.school, r.user, r.features); };

  const submit = async () => {
    setBusy(true); setErr('');
    try {
      const r = await api.probe<any>(baseUrl, '/staff/login', { username: username.trim(), password: pw, ...deviceInfo() });
      if (r.mfa_required) { setTicket(r.ticket); setCode(''); setPw(''); return; }
      await done(r);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  const verify = async () => {
    setBusy(true); setErr('');
    try {
      await done(await api.probe<any>(baseUrl, '/staff/login/verify', { ticket, code: code.trim(), ...deviceInfo() }));
    } catch (e: any) {
      setErr(e.message);
      if (e.code === 'mfa_expired' || e.code === 'auth') setTicket('');
    } finally { setBusy(false); }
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
      {ticket ? (
        <>
          <Hero compact>
            <HeroTitle>Two-step sign-in</HeroTitle>
            <HeroText>Enter the 6-digit code from your authenticator app, or one of your backup codes.</HeroText>
          </Hero>
          <Card style={{ padding: 20 }}>
            <Field label="Code" icon="keypad-outline" value={code} onChangeText={setCode} keyboardType="number-pad"
              autoFocus placeholder="123456" onSubmitEditing={verify} returnKeyType="go" />
            <Button title="Verify" icon="shield-checkmark-outline" onPress={verify} busy={busy} disabled={code.trim().length < 6} />
          </Card>
          {err ? <ErrorBox message={err} /> : null}
          <Button title="Back" icon="arrow-back" kind="ghost" onPress={() => { setTicket(''); setErr(''); }} />
        </>
      ) : (
        <>
          {offlineNote ? (
            <Card style={{ flexDirection: 'row', alignItems: 'flex-start', backgroundColor: tbg('#fffbeb'), borderColor: tbd('#fde68a') }}>
              <Icon name="cloud-offline-outline" size={18} color={tfg('#b45309')} style={{ marginRight: 8, marginTop: 1 }} />
              <Text style={{ flex: 1, color: tfg('#92400e'), lineHeight: 19 }}>{offlineNote}</Text>
            </Card>
          ) : null}
          <Hero compact>
            <HeroTitle>Staff sign-in</HeroTitle>
            <HeroText>Use the username (or email) and password you use on the school website.</HeroText>
          </Hero>
          <Card style={{ padding: 20 }}>
            <Field label="Username or email" icon="person-outline" value={username} onChangeText={setUsername}
              autoCapitalize="none" autoCorrect={false} placeholder="Your username" returnKeyType="next" />
            <Field label="Password" icon="lock-closed-outline" value={pw} onChangeText={setPw} secureTextEntry
              placeholder="Your password" onSubmitEditing={submit} returnKeyType="go" />
            <Button title="Sign in" icon="log-in-outline" onPress={submit} busy={busy} disabled={!username.trim() || !pw} style={{ marginTop: 4 }} />
            <Text onPress={() => Linking.openURL(baseUrl + '/forgot-password')}
              style={{ color: C.brand, fontSize: 13.5, textAlign: 'center', marginTop: 14, fontFamily: F.semi }}>
              Forgot your password?
            </Text>
          </Card>
          {err ? <ErrorBox message={err} /> : null}
          <Button title="Choose a different school" icon="swap-horizontal" kind="ghost" onPress={changeSchool} />
        </>
      )}
      <View style={{ flexDirection: 'row', justifyContent: 'center', alignItems: 'center', marginTop: 18 }}>
        <Icon name="lock-closed" size={13} color={C.good} style={{ marginRight: 6 }} />
        <Text style={{ color: C.muted, fontSize: 12.5 }}>Secure, encrypted sign-in</Text>
      </View>
    </Screen>
  );
}
