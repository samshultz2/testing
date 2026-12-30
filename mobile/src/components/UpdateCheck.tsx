// Me > "App update": which over-the-air update this phone runs, and a button to
// fetch the newest one now (some phones keep an old copy running for days).
import React, { useState } from 'react';
import { Alert, Platform } from 'react-native';
import * as Updates from 'expo-updates';
import { Row } from '../ui';

export function updateLabel(): string {
  const id = (Updates.updateId || '').slice(0, 8);
  if (!id || Updates.isEmbeddedLaunch) return 'built-in version';
  const at = Updates.createdAt ? ` · ${Updates.createdAt.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' })}` : '';
  return `update ${id}${at}`;
}

const say = (t: string, m: string) => (Platform.OS === 'web' ? (globalThis as any).alert?.(`${t}\n${m}`) : Alert.alert(t, m));

export default function UpdateCheck() {
  const { isUpdatePending } = Updates.useUpdates();
  const [busy, setBusy] = useState('');
  const check = async () => {
    if (busy) return;
    if (isUpdatePending) { setBusy('Restarting…'); try { await Updates.reloadAsync(); } catch { setBusy(''); } return; }
    if (Platform.OS === 'web' || !Updates.isEnabled) { say('App update', 'Updates are not switched on in this copy of the app.'); return; }
    try {
      setBusy('Checking…');
      const r = await Updates.checkForUpdateAsync();
      if (!r.isAvailable) { setBusy(''); say('Up to date', `You have the newest update (${updateLabel()}).`); return; }
      setBusy('Downloading…');
      await Updates.fetchUpdateAsync();
      setBusy('Restarting…');
      await Updates.reloadAsync();
    } catch {
      setBusy('');
      say('Could not check', 'Check your internet connection and try again.');
    }
  };
  return (
    <Row icon={isUpdatePending ? 'sparkles' : 'refresh'} tint="green"
      title={busy || (isUpdatePending ? 'New update ready: tap to restart' : 'Check for updates')}
      sub={`Running ${updateLabel()}`} onPress={check} />
  );
}
