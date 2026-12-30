// "Keep screen on" for study screens: one button in the top bar, on by default.
// The choice is remembered on the phone; while it is on and a study screen is open the screen
// does not dim or lock. (Test, Mock JAMB and paper screens always stay on.)
import React, { useEffect, useRef, useState } from 'react';
import { Platform, Pressable, ToastAndroid, View } from 'react-native';
import * as SecureStore from 'expo-secure-store';
import { activateKeepAwakeAsync, deactivateKeepAwake } from 'expo-keep-awake';
import { C, Icon, Text } from './ui';
import { tbg } from './theme';

const KEY = 'ess_pref_awake';
// On unless the student has turned it off (saved as '0').
let on = (() => {
  try { return (Platform.OS === 'web' ? globalThis.localStorage?.getItem(KEY) : SecureStore.getItem(KEY)) !== '0'; } catch { return true; }
})();
const subs = new Set<(v: boolean) => void>();

function setAwake(v: boolean) {
  on = v;
  subs.forEach(f => f(v));
  try {
    if (Platform.OS === 'web') globalThis.localStorage?.setItem(KEY, v ? '1' : '0');
    else SecureStore.setItemAsync(KEY, v ? '1' : '0').catch(() => {});
  } catch { /* keep it for this session only */ }
  if (Platform.OS === 'android') ToastAndroid.show(v ? 'Screen will stay on while you study' : 'Screen can turn off again', ToastAndroid.SHORT);
}

let n = 0;
/** The top-bar button. While it is shown and switched on, the screen stays on. */
export function AwakeButton() {
  const [v, setV] = useState(on);
  const tag = useRef(`study-awake-${++n}`).current;
  useEffect(() => { subs.add(setV); return () => { subs.delete(setV); }; }, []);
  useEffect(() => {
    if (!v) return;
    activateKeepAwakeAsync(tag).catch(() => {});
    return () => { try { deactivateKeepAwake(tag); } catch { /* already off */ } };
  }, [v, tag]);
  return (
    <Pressable accessibilityRole="switch" accessibilityState={{ checked: v }} accessibilityLabel="Keep screen on"
      onPress={() => setAwake(!v)} hitSlop={6}
      style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', borderRadius: 999, paddingHorizontal: 10, paddingVertical: 6, marginRight: 10,
        backgroundColor: v ? C.brand : tbg(pressed ? '#e0e7ff' : C.soft) })}>
      <Icon name={v ? 'sunny' : 'sunny-outline'} size={15} color={v ? '#fff' : C.brand} />
      {v ? <Text style={{ color: '#fff', fontWeight: '700', fontSize: 12.5, marginLeft: 4 }}>On</Text> : null}
    </Pressable>
  );
}

/** For screens that already put something in the top bar (e.g. the calculator). */
export function WithAwake({ children }: { children?: React.ReactNode }) {
  return <View style={{ flexDirection: 'row', alignItems: 'center' }}>{children}<AwakeButton /></View>;
}
