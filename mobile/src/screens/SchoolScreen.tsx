import React, { useEffect, useState } from 'react';
import { Image, View } from 'react-native';
import { api, School, schoolUrlFrom } from '../api';
import { useAuth } from '../auth';
import { PLATFORM_DOMAIN } from '../config';
import { Button, C, Card, Empty, ErrorBox, Field, Group, H1, Hero, HeroChips, HeroText, HeroTitle, Icon, P, Row, Screen, Text } from '../ui';

export default function SchoolScreen() {
  const { setSchool, prefill } = useAuth();
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [found, setFound] = useState<{ name: string; code: string; base_url: string }[] | null>(null);
  const [fromLink, setFromLink] = useState(false);

  // Filled in by an "Open the app" link (see auth.tsx) for a school on its own web address.
  useEffect(() => {
    if (prefill.schoolText) { setText(prefill.schoolText); setFromLink(true); }
  }, [prefill]);

  const open = async (base: string) => {
    setBusy(true); setErr('');
    try {
      const r = await api.probe<{ school: School }>(base, '/school');
      setSchool(r.school, base);
    } catch (e: any) {
      setErr(e.status === 404 ? 'We could not find a school at that address. Check the code with your school.' : e.message);
    } finally { setBusy(false); }
  };

  const go = async () => {
    const base = schoolUrlFrom(text);
    if (!base) { setErr('Type your school code (for example: pioneer) or its web address.'); return; }
    await open(base);
  };

  const search = async () => {
    setBusy(true); setErr(''); setFound(null);
    try {
      const r = await api.probe<{ schools: any[] }>(`https://${PLATFORM_DOMAIN}`, '/schools?q=' + encodeURIComponent(text.trim()));
      setFound(r.schools);
    } catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };

  return (
    <Screen top>
      <Hero>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Image source={require('../../assets/icon.png')} style={{ width: 56, height: 56, borderRadius: 16, marginRight: 14 }} />
          <View style={{ flex: 1 }}>
            <HeroTitle>EduSyncra</HeroTitle>
            <HeroText style={{ marginTop: 0 }}>Your school, in your pocket</HeroText>
          </View>
        </View>
        <HeroChips items={[['', 'Results'], ['', 'Tests'], ['', 'Mock JAMB'], ['', 'Study']]} />
      </Hero>
      <Card>
        <H1>Find your school</H1>
        <P muted style={{ marginBottom: 16 }}>Type the code your school gave you, or its web address.</P>
        <Field label="School code or web address" icon="school-outline" value={text} onChangeText={setText}
          autoCapitalize="none" autoCorrect={false} placeholder="e.g. pioneer" onSubmitEditing={go}
          returnKeyType="go" />
        {fromLink ? (
          <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 12 }}>
            <Icon name="link" size={16} color={C.good} style={{ marginRight: 6 }} />
            <P muted style={{ flex: 1, fontSize: 14 }}>Filled in from your school’s page. Check it, then tap Continue.</P>
          </View>
        ) : null}
        <Button title="Continue" icon="arrow-forward" onPress={go} busy={busy} disabled={!text.trim()} />
        <Button title="Search by school name" icon="search" kind="ghost" onPress={search}
          disabled={text.trim().length < 3 || busy} style={{ marginTop: 10 }} />
      </Card>
      {err ? <ErrorBox message={err} /> : null}
      {found ? (
        <Group>
          {found.length ? found.map((f) => (
            <Row key={f.code} title={f.name} sub={f.code} icon="school" tint="indigo" onPress={() => open(f.base_url)} />
          )) : <Empty icon="search-outline" text="No school matched. Try its code instead." />}
        </Group>
      ) : null}
      <View style={{ flexDirection: 'row', justifyContent: 'center', alignItems: 'center', marginTop: 6, paddingHorizontal: 10 }}>
        <Icon name="information-circle-outline" size={16} color={C.faint} style={{ marginRight: 6 }} />
        <Text style={{ color: C.muted, fontSize: 13, textAlign: 'center', flexShrink: 1 }}>
          The code is the first part of your school’s EduSyncra web address.
        </Text>
      </View>
    </Screen>
  );
}
