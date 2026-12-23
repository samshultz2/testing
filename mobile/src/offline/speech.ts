// Read aloud with the phone's own voice (works with no data). The voice is a
// native module that only APKs from 1.6.0 have: on an older install this says
// "not available" and the Read aloud button stays hidden, so the update
// still runs there. On the web build the browser's voice is used.
import { Platform } from 'react-native';
import { requireOptionalNativeModule } from 'expo-modules-core';

type Speech = {
  speak: (text: string, o?: any) => void;
  stop: () => Promise<void>;
};
let mod: Speech | null | undefined;

export function speech(): Speech | null {
  if (mod !== undefined) return mod;
  mod = null;
  try {
    if (Platform.OS === 'web') {
      if (typeof window !== 'undefined' && (window as any).speechSynthesis) mod = require('expo-speech');
    } else if (requireOptionalNativeModule('ExpoSpeech')) {
      mod = require('expo-speech');
    }
  } catch { mod = null; }
  return mod ?? null;
}
