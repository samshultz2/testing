import React, { useState } from 'react';
import { api } from '../api';
import { useAuth } from '../auth';
import { Button, Card, ErrorBox, Field, Hero, HeroText, HeroTitle, P, Screen } from '../ui';
import { tbg, tfg, tbd } from '../theme';

/** Change password. Also the first screen for an account that must change it. */
export default function PasswordScreen({ navigation }: any) {
  const { user, setUser, signOut } = useAuth();
  const forced = !!user?.must_change_password;
  const [cur, setCur] = useState('');
  const [pw, setPw] = useState('');
  const [pw2, setPw2] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [ok, setOk] = useState(false);

  const save = async () => {
    if (pw !== pw2) { setErr('The new passwords don’t match.'); return; }
    setBusy(true); setErr('');
    try {
      const r = await api.post('/staff/password', { current_password: cur, new_password: pw });
      setOk(true); setCur(''); setPw(''); setPw2('');
      setUser(r.user);
      if (!forced) setTimeout(() => navigation?.goBack?.(), 900);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  return (
    <Screen top={forced}>
      {forced ? (
        <Hero compact>
          <HeroTitle>Set a new password</HeroTitle>
          <HeroText>Your school asked you to choose a new password before you continue.</HeroText>
        </Hero>
      ) : null}
      <Card style={{ padding: 20 }}>
        <Field label="Current password" icon="lock-closed-outline" value={cur} onChangeText={setCur} secureTextEntry />
        <Field label="New password" icon="key-outline" value={pw} onChangeText={setPw} secureTextEntry />
        <Field label="New password again" icon="key-outline" value={pw2} onChangeText={setPw2} secureTextEntry
          onSubmitEditing={save} returnKeyType="go" />
        <Button title="Save new password" icon="checkmark" onPress={save} busy={busy} disabled={!cur || !pw || !pw2} />
        <P muted style={{ marginTop: 12, fontSize: 13.5 }}>
          Other phones and browsers signed in to your account will be signed out. This phone stays signed in.
        </P>
      </Card>
      {ok ? <P style={{ textAlign: 'center', color: tfg('#15803d') }}>Password changed.</P> : null}
      {err ? <ErrorBox message={err} /> : null}
      {forced ? <Button title="Sign out" icon="log-out-outline" kind="ghost" onPress={signOut} /> : null}
    </Screen>
  );
}
