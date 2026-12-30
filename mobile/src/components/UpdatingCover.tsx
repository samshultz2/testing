// Covers the screen for a moment while the app restarts into a new update.
import React, { useEffect, useState } from 'react';
import { ActivityIndicator, View } from 'react-native';
import { onUpdating } from '../autoUpdate';
import { C, Text } from '../ui';

export default function UpdatingCover() {
  const [on, setOn] = useState(false);
  useEffect(() => onUpdating(setOn), []);
  if (!on) return null;
  return (
    <View style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, backgroundColor: C.bg,
      alignItems: 'center', justifyContent: 'center', padding: 32, zIndex: 999, elevation: 999 }}>
      <ActivityIndicator size="large" color={C.brand} />
      <Text style={{ marginTop: 16, fontSize: 17, fontWeight: '700', color: C.ink, textAlign: 'center' }}>Getting the new version…</Text>
      <Text style={{ marginTop: 6, fontSize: 14, color: C.muted, textAlign: 'center' }}>The app will be back in a moment.</Text>
    </View>
  );
}
