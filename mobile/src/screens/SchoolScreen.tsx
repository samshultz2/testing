import React, { useEffect, useState } from 'react';
import { Image, Linking, Text, View } from 'react-native';
import { api, School, schoolUrlFrom } from '../api';
import { useAuth } from '../auth';
import { PLATFORM_DOMAIN } from '../config';
import { Button, C, Card, ErrorBox, Field, H1, P, Row, Screen } from '../ui';

export default function SchoolScreen() {
  const { setSchool } = useAuth();
  const [text, setText] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [found, setFound] = useState<{ name: string; code: string; base_url: string }[] | null>(null);
  const [fromLink, setFromLink] = useState(false);

  // "Open the app" on the school's Get-the-app page: edusyncra://school?u=<web address>.
  // Only fills the box in — the student sees the address and taps Continue.
  useEffect(() => {
    const take = (url: string | null) => {
      const m = (url || '').match(/^edusyncra:\/\/school\/?\?(?:.*&)?u=([^&#]+)/i);
      if (!m) return;
      let u = '';
      try { u = decodeURIComponent(m[1]); } catch { return; }
      const own = new RegExp('^https://([a-z0-9-]+)\\.' + PLATFORM_DOMAIN.replace(/\./g, '\\.') + '/?$', 'i');
      const code = (u.match(own) || [])[1];
      if (schoolUrlFrom(u)) { setText(code || u); setFromLink(true); }
    };
    Linking.getInitialURL().then(take).catch(() => {});
    const sub = Linking.addEventListener('url', (e) => take(e.url));
    return () => sub.remove();
  }, []);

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
    <Screen>
      <View style={{ alignItems: 'center', marginTop: 32, marginBottom: 20 }}>
        <Image source={require('../../assets/icon.png')} style={{ width: 76, height: 76, borderRadius: 18 }} />
        <H1>EduSyncra</H1>
        <P muted style={{ textAlign: 'center' }}>Results, tests, Mock JAMB and study — from your school.</P>
      </View>
      <Card>
        <Field label="Your school's code or web address" value={text} onChangeText={setText}
          autoCapitalize="none" autoCorrect={false} placeholder="e.g. pioneer" onSubmitEditing={go}
          returnKeyType="go" />
        {fromLink ? <P muted style={{ marginBottom: 8 }}>Filled in from your school’s page. Check it, then tap Continue.</P> : null}
        <Button title="Continue" onPress={go} busy={busy} disabled={!text.trim()} />
        <Button title="Search by school name" kind="ghost" onPress={search}
          disabled={text.trim().length < 3 || busy} style={{ marginTop: 10 }} />
      </Card>
      {err ? <ErrorBox message={err} /> : null}
      {found ? (
        <Card>
          {found.length ? found.map((f) => (
            <Row key={f.code} title={f.name} sub={f.code} onPress={() => open(f.base_url)}
              right={<Text style={{ color: C.brand, fontWeight: '700' }}>Open</Text>} />
          )) : <P muted>No school matched. Try its code instead.</P>}
        </Card>
      ) : null}
      <P muted style={{ textAlign: 'center', marginTop: 8, fontSize: 13 }}>
        Your school gives you the code — it is the first part of its EduSyncra web address.
      </P>
    </Screen>
  );
}
