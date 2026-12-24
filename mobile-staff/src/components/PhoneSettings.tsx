// Me > This phone: look (light/dark), fingerprint lock, notifications and
// saves waiting to send.
import React, { useEffect, useState } from 'react';
import { Alert, DevSettings, Linking, Platform, View } from 'react-native';
import * as Updates from 'expo-updates';
import { Seg } from '../kit';
import { biometricsReady, haptic, lockPref } from '../native';
import { Job, onOutbox } from '../outbox';
import { registerPush, testNotifications } from '../push';
import { saveThemeChoice, themeChoice, ThemeChoice } from '../theme';
import { C, Group, Row, Section, Text } from '../ui';

async function restart() {
  try { if (Platform.OS === 'web') { (globalThis as any).location?.reload(); return; } await Updates.reloadAsync(); }
  catch { try { DevSettings.reload(); } catch { Alert.alert('Restart the app', 'Close and reopen the app to see the new look.'); } }
}

export default function PhoneSettings({ navigation }: { navigation: any }) {
  const [theme, setTheme] = useState<ThemeChoice>(themeChoice);
  const [bio, setBio] = useState<{ ok: boolean; label: string; on: boolean }>({ ok: false, label: 'Fingerprint', on: false });
  const [jobs, setJobs] = useState<Job[]>([]);
  const [notif, setNotif] = useState('');
  const [testing, setTesting] = useState(false);
  const runTest = async () => {
    if (testing) return;
    setTesting(true);
    try {
      const r = await testNotifications();
      Alert.alert(r.title, r.message, r.settings
        ? [{ text: 'Open app settings', onPress: () => Linking.openSettings().catch(() => {}) }, { text: 'OK' }]
        : [{ text: 'OK' }]);
    } finally { setTesting(false); }
  };
  useEffect(() => onOutbox(setJobs), []);
  useEffect(() => { (async () => { const [b, on] = await Promise.all([biometricsReady(), lockPref.get()]); setBio({ ...b, on }); })(); }, []);
  const pickTheme = async (v: ThemeChoice) => {
    if (v === theme) return;
    haptic.tap(); setTheme(v); await saveThemeChoice(v);
    Alert.alert('New look', 'The app restarts to switch.', [{ text: 'Later', style: 'cancel' }, { text: 'Restart now', onPress: restart }]);
  };
  const toggleLock = async () => {
    if (!bio.ok) { Alert.alert(`${bio.label} not set up`, 'Add a fingerprint or face in your phone’s settings first.'); return; }
    const on = !bio.on;
    await lockPref.set(on); setBio({ ...bio, on }); haptic.success();
    Alert.alert(on ? 'App lock on' : 'App lock off', on ? `From next time, the app opens with your ${bio.label.toLowerCase()}, and locks again after a minute away.` : 'The app opens without unlocking.');
  };
  const turnOnNotifications = async () => {
    const r = await registerPush();
    setNotif(!r.allowed ? 'Notifications are off for this app. Turn them on in your phone’s settings.'
      : r.push ? 'On. You’ll get school updates even when the app is closed.'
        : 'On while the app is open. Your school can turn on closed-app notifications.');
  };
  const failed = jobs.filter((j) => j.error).length;
  return (
    <>
      <Section title="This phone" />
      <View style={{ marginBottom: 10 }}>
        <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6, marginLeft: 4 }}>Appearance</Text>
        <Seg value={theme} onChange={pickTheme} options={[{ value: 'system', label: 'Phone setting' }, { value: 'light', label: 'Light' }, { value: 'dark', label: 'Dark' }]} />
      </View>
      <Group>
        {Platform.OS !== 'web' ? (
          <Row title={`Unlock with ${bio.label.toLowerCase()}`} sub={bio.on ? 'On · locks after a minute away' : bio.ok ? 'Off' : 'Not set up on this phone'}
            icon="finger-print" tint="violet" onPress={toggleLock} />
        ) : null}
        <Row title="Notifications" sub={notif || 'School updates on this phone'} icon="notifications" tint="amber" onPress={turnOnNotifications} />
        <Row title={testing ? 'Testing…' : 'Test notifications'} sub="Sends one from the school to this phone and says what went wrong, if anything"
          icon="paper-plane-outline" tint="green" onPress={runTest} />
        <Row title="Waiting to send" sub={jobs.length ? `${jobs.length} save${jobs.length === 1 ? '' : 's'}${failed ? ` · ${failed} not accepted` : ''}` : 'Everything sent'}
          icon="cloud-upload" tint={failed ? 'rose' : 'green'} onPress={() => navigation.navigate('Outbox')} />
      </Group>
    </>
  );
}
