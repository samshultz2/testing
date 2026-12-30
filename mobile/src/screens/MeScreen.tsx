import React, { useEffect, useState } from 'react';
import { Alert, DevSettings, Linking, Platform, View } from 'react-native';
import * as Updates from 'expo-updates';
import { useAuth } from '../auth';
import { hasPin } from '../offline/lock';
import { registerPush, setPushOff, setUpdatesOn, testNotifications, updatesOn } from '../updates';
import { PinSettingsCard } from './LockScreens';
import { APP_VERSION } from '../config';
import UpdateCheck, { updateLabel } from '../components/UpdateCheck';
import { saveThemeChoice, themeChoice, ThemeChoice } from '../theme';
import { Avatar, C, Group, Hero, HeroChips, HeroText, HeroTitle, PageHead, Row, Screen, Section, Seg, Text } from '../ui';

// The look is set once when the app starts, so a new choice restarts it.
async function restart() {
  try { if (Platform.OS === 'web') { (globalThis as any).location?.reload(); return; } await Updates.reloadAsync(); }
  catch { try { DevSettings.reload(); } catch { Alert.alert('Restart the app', 'Close and reopen the app to see the new look.'); } }
}

export default function MeScreen({ navigation }: any) {
  const { student, school, signOut, changeSchool } = useAuth();
  const confirm = (msg: string, fn: () => void) => {
    if (Platform.OS === 'web') { fn(); return; }
    Alert.alert('Are you sure?', msg, [{ text: 'Cancel', style: 'cancel' }, { text: 'Yes', onPress: fn }]);
  };
  const [pinOn, setPinOn] = useState(false);
  const [news, setNews] = useState(true);
  useEffect(() => { hasPin().then(setPinOn); updatesOn().then(setNews); }, []);
  const flipNews = async () => {
    await setUpdatesOn(!news); setNews(!news);
    if (news) setPushOff(); else registerPush();     // the school's pushes follow this switch
  };
  const [testing, setTesting] = useState(false);
  const runTest = async () => {
    if (testing) return;
    setTesting(true);
    try {
      const r = await testNotifications();
      setNews(true);
      Alert.alert(r.title, r.message, r.settings
        ? [{ text: 'Open app settings', onPress: () => Linking.openSettings().catch(() => {}) }, { text: 'OK' }]
        : [{ text: 'OK' }]);
    } finally { setTesting(false); }
  };
  const [theme, setTheme] = useState<ThemeChoice>(themeChoice);
  const pickTheme = async (v: ThemeChoice) => {
    if (v === theme) return;
    setTheme(v); await saveThemeChoice(v);
    if (Platform.OS === 'web') { restart(); return; }
    Alert.alert('New look', 'The app restarts to switch.', [{ text: 'Later', style: 'cancel' }, { text: 'Restart now', onPress: restart }]);
  };
  const name = `${student?.first_name || ''} ${student?.surname || ''}`.trim();
  return (
    <Screen top>
      <PageHead title="Me" />
      <Hero compact>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Avatar name={name} size={58} light />
          <View style={{ flex: 1, marginLeft: 14 }}>
            <HeroTitle>{name || 'Student'}</HeroTitle>
            <HeroText style={{ marginTop: 2 }}>{student?.student_id}{student?.class ? ' · ' + student.class : ''}</HeroText>
          </View>
        </View>
        {school?.name ? <HeroChips items={[['', school.name]]} /> : null}
      </Hero>
      <Section title="My school day" />
      <Group>
        <Row icon="calendar" tint="cyan" title="Timetable" sub="Your class periods" onPress={() => navigation.navigate('Timetable')} />
        <Row icon="megaphone" tint="amber" title="Notices" sub="News from your school" onPress={() => navigation.navigate('Notices')} />
      </Group>
      <Section title="Tools" />
      <Group>
        <Row icon="stats-chart" tint="indigo" title="Study progress" sub="Scores, streaks and weak topics" onPress={() => navigation.navigate('Progress')} />
        <Row icon="calculator" tint="slate" title="Calculator" sub="The same one as in JAMB" onPress={() => navigation.navigate('Calculator')} />
      </Group>
      <Section title="Appearance" />
      <Seg value={theme} onChange={pickTheme} options={[{ value: 'system', label: 'Phone setting' }, { value: 'light', label: 'Light' }, { value: 'dark', label: 'Dark' }]} />
      <Section title="Notifications" />
      <Group>
        <Row icon={news ? 'notifications' : 'notifications-off-outline'} tint="amber" title={`School updates: ${news ? 'on' : 'off'}`}
          sub="Results released, new tests, study work and notices. Tap to turn them off or on." onPress={flipNews} />
        <Row icon="paper-plane-outline" tint="green" title={testing ? 'Testing…' : 'Test notifications'}
          sub="Sends one from the school to this phone and says what went wrong, if anything" onPress={runTest} />
        <Row icon="alarm-outline" tint="indigo" title="Study reminders" sub="Daily mix, weak-topic notes, Learn in steps and streak nudges" onPress={() => navigation.navigate('Offline')} />
      </Group>
      <Section title="Privacy" />
      <PinSettingsCard on={pinOn} onChange={setPinOn} />
      <Section title="Account" />
      <Group>
        <UpdateCheck />
        <Row icon="log-out-outline" tint="rose" title="Sign out" sub="Sign out of this phone" onPress={() => confirm('Sign out of this phone?', signOut)} />
        <Row icon="swap-horizontal" tint="slate" title="Change school" sub="Sign out and choose another school"
          onPress={() => confirm('Sign out and choose another school?', changeSchool)} />
      </Group>
      <Text style={{ textAlign: 'center', marginTop: 8, fontSize: 12.5, color: C.faint }}>EduSyncra app {APP_VERSION} · {updateLabel()}</Text>
    </Screen>
  );
}
