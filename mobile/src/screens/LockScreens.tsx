import React, { useEffect, useState } from 'react';
import { Alert, Image, View } from 'react-native';
import { useAuth, OFFLINE_DAYS } from '../auth';
import { bioOn, bioReady, bioUnlock, checkPin, clearPin, goodPin, setBio, setPin } from '../offline/lock';
import { Button, C, Card, ErrorBox, F, Field, Hero, HeroText, HeroTitle, IconBox, Screen, Text } from '../ui';
import { tbg } from '../theme';

function SchoolHead() {
  const { school, student } = useAuth();
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 22, marginTop: 4 }}>
      {school?.logo_url ? (
        <Image source={{ uri: school.logo_url }} style={{ width: 52, height: 52, borderRadius: 14, backgroundColor: tbg('#fff'), marginRight: 12 }} resizeMode="contain" />
      ) : <View style={{ marginRight: 12 }}><IconBox name="school" tint="slate" size={52} /></View>}
      <View style={{ flex: 1 }}>
        <Text style={{ fontFamily: F.head, fontSize: 19, color: C.ink }} numberOfLines={2}>{school?.name || 'Your school'}</Text>
        {student ? <Text style={{ color: C.muted, fontSize: 13.5 }} numberOfLines={1}>{student.name}</Text> : null}
      </View>
    </View>
  );
}

/** The student's app PIN, asked for when the app opens. */
export function PinLockScreen() {
  const { unlock, signOut } = useAuth();
  const [pin, setPinText] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [bio, setBioLabel] = useState('');
  const tryBio = async () => { if (await bioUnlock()) unlock(); };
  useEffect(() => {
    (async () => {
      const r = await bioReady();
      if (r.ok && (await bioOn())) { setBioLabel(r.label); tryBio(); }
    })();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const go = async (p = pin) => {
    if (!goodPin(p)) return;
    setBusy(true); setErr('');
    const r = await checkPin(p);
    setBusy(false); setPinText('');
    if (r.result === 'ok') unlock();
    else if (r.result === 'out') { await signOut(); }
    else setErr(`That PIN is not right. ${r.left} ${r.left === 1 ? 'try' : 'tries'} left before you are signed out.`);
  };
  const forgot = () => Alert.alert('Forgot your PIN?', 'Sign out and sign in again with your Student ID and password. Offline study saved on this phone will be removed.', [
    { text: 'Cancel', style: 'cancel' }, { text: 'Sign out', style: 'destructive', onPress: () => { signOut(); } },
  ]);

  return (
    <Screen top>
      <SchoolHead />
      <Hero compact>
        <HeroTitle>Enter your app PIN 🔒</HeroTitle>
        <HeroText>You turned on a PIN so only you can open this app.</HeroText>
      </Hero>
      <Card style={{ padding: 20 }}>
        <Field label="App PIN" icon="keypad-outline" value={pin} autoFocus keyboardType="number-pad" secureTextEntry
          onChangeText={(t) => { const v = t.replace(/\D/g, '').slice(0, 6); setPinText(v); }}
          onSubmitEditing={() => go()} returnKeyType="go" placeholder="4 to 6 digits" />
        <Button title="Unlock" icon="lock-open-outline" onPress={() => go()} busy={busy} disabled={!goodPin(pin)} />
        {bio ? <Button title={`Use ${bio.toLowerCase()}`} kind="soft" icon="finger-print" onPress={tryBio} style={{ marginTop: 10 }} /> : null}
      </Card>
      {err ? <ErrorBox message={err} /> : null}
      <Button title="Forgot PIN" kind="ghost" icon="help-circle-outline" onPress={forgot} />
    </Screen>
  );
}

/** Opened with no connection, but the phone hasn't reached the school for
 *  more than 30 days: connect once to carry on. Nothing saved is removed. */
export function ReconnectScreen() {
  const { retry, signOut } = useAuth();
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const go = async () => {
    setBusy(true); setErr('');
    try { await retry(); } catch (e: any) { setErr(e?.message || 'Still no connection.'); } finally { setBusy(false); }
  };
  return (
    <Screen top>
      <SchoolHead />
      <Hero compact>
        <HeroTitle>Connect to carry on 📶</HeroTitle>
        <HeroText>
          This phone has not reached your school for more than {OFFLINE_DAYS} days. Turn on data or Wi-Fi once so the app can
          check you are still a student here. Your saved subjects and study are kept.
        </HeroText>
      </Hero>
      <Button title="Try again" icon="refresh" onPress={go} busy={busy} />
      {err ? <ErrorBox message={err} /> : null}
      <Button title="Sign out" kind="ghost" icon="log-out-outline" onPress={() => { signOut(); }} />
    </Screen>
  );
}

/** Me → App PIN: set, change or turn off. */
export function PinSettingsCard({ on, onChange }: { on: boolean; onChange: (on: boolean) => void }) {
  const [bio, setBioState] = useState<{ ok: boolean; label: string; on: boolean }>({ ok: false, label: 'Fingerprint', on: false });
  useEffect(() => { (async () => { const r = await bioReady(); setBioState({ ...r, on: await bioOn() }); })(); }, [on]);
  const flipBio = async () => {
    if (!bio.on && !(await bioUnlock())) return;          // prove it works before turning it on
    await setBio(!bio.on); setBioState({ ...bio, on: !bio.on });
  };
  const [a, setA] = useState('');
  const [b, setB] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [open, setOpen] = useState(false);
  const digits = (t: string) => t.replace(/\D/g, '').slice(0, 6);
  const save = async () => {
    setErr('');
    if (!goodPin(a)) { setErr('Use 4 to 6 digits.'); return; }
    if (a !== b) { setErr('The two PINs are not the same.'); return; }
    setBusy(true);
    try { await setPin(a); setA(''); setB(''); setOpen(false); onChange(true); } finally { setBusy(false); }
  };
  const off = async () => { await clearPin(); onChange(false); setOpen(false); };
  return (
    <Card style={{ padding: 16 }}>
      <Text style={{ fontFamily: F.semi, fontSize: 15.5, color: C.ink }}>App PIN {on ? '· on' : '· off'}</Text>
      <Text style={{ color: C.muted, fontSize: 13.5, marginTop: 4, lineHeight: 19 }}>
        Ask for a PIN when the app opens, so nobody else using this phone can see your results or study.
      </Text>
      {open ? (
        <View style={{ marginTop: 12 }}>
          <Field label={on ? 'New PIN' : 'Choose a PIN'} icon="keypad-outline" value={a} onChangeText={(t) => setA(digits(t))}
            keyboardType="number-pad" secureTextEntry placeholder="4 to 6 digits" />
          <Field label="Type it again" icon="keypad-outline" value={b} onChangeText={(t) => setB(digits(t))}
            keyboardType="number-pad" secureTextEntry onSubmitEditing={save} />
          {err ? <Text style={{ color: C.bad, marginBottom: 8 }}>{err}</Text> : null}
          <Button title="Save PIN" icon="checkmark" onPress={save} busy={busy} />
          <Button title="Cancel" kind="ghost" onPress={() => { setOpen(false); setErr(''); }} />
        </View>
      ) : (
        <View style={{ flexDirection: 'row', gap: 10, marginTop: 12 }}>
          <Button title={on ? 'Change PIN' : 'Turn on'} icon="keypad-outline" kind={on ? 'soft' : 'primary'} onPress={() => setOpen(true)} style={{ flex: 1 }} />
          {on ? <Button title="Turn off" kind="ghost" onPress={off} style={{ flex: 1 }} /> : null}
        </View>
      )}
      {on && bio.ok && !open ? (
        <Button title={bio.on ? `${bio.label}: on (tap to turn off)` : `Also unlock with ${bio.label.toLowerCase()}`}
          kind="ghost" icon="finger-print" onPress={flipBio} style={{ marginTop: 10 }} />
      ) : null}
    </Card>
  );
}
