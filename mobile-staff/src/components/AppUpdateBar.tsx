import React, { useState } from 'react';
import { Linking, Platform, View } from 'react-native';
import { hasWebView } from '../webview';
import * as Updates from 'expo-updates';
import { School } from '../api';
import { Button, C, Card, IconBox, Text } from '../ui';

/** Over-the-air updates download quietly and start on the next launch. This
 * bar lets staff start one now. When the app itself is too old for updates
 * (a new APK is out with a newer runtime), it offers the download. */
export default function AppUpdateBar({ school }: { school: School | null | undefined }) {
  const { isUpdatePending } = Updates.useUpdates();
  const [busy, setBusy] = useState(false);
  const mine = Number(Updates.runtimeVersion || 0);
  const latest = Number(school?.staff_app?.runtime || 0);
  const url = school?.staff_app?.download_url;
  const tooOld = !!mine && !!latest && latest > mine && !!url;
  // Installs from before the maths editor (no WebView inside) get it by a new APK.
  const noEditor = Platform.OS !== 'web' && !hasWebView() && !!url;
  const needsApk = tooOld || noEditor;
  if (!isUpdatePending && !needsApk) return null;
  return (
    <Card style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }}>
      <IconBox name={needsApk ? 'download' : 'sparkles'} tint="green" size={38} />
      <View style={{ flex: 1, marginHorizontal: 10 }}>
        <Text style={{ fontWeight: '700', color: C.ink }}>{needsApk ? 'New app version' : 'App updated'}</Text>
        <Text style={{ color: C.muted, fontSize: 13 }}>
          {tooOld ? 'Install the new version to keep getting updates.' : needsApk ? 'Install it for the CBT maths editor and formulas.' : 'Restart to use the new version.'}
        </Text>
      </View>
      <Button title={needsApk ? 'Get it' : 'Restart'} busy={busy} style={{ minWidth: 92 }} onPress={async () => {
        if (needsApk) { Linking.openURL(school!.staff_app!.download_url!); return; }
        setBusy(true);
        try { await Updates.reloadAsync(); } catch { setBusy(false); }
      }} />
    </Card>
  );
}
