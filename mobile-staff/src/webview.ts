import { NativeModules, Platform, TurboModuleRegistry } from 'react-native';

let cached: any | undefined;

/** The WebView component, or null when this build of the app doesn't have it
 *  (installs from before it was added get new screens by update, but not new
 *  native parts). Never imported up front: the library throws on import when
 *  its native part is missing. */
export function getWebView(): any | null {
  if (cached !== undefined) return cached;
  cached = null;
  if (Platform.OS === 'web') return cached;
  try {
    const has = (TurboModuleRegistry.get && TurboModuleRegistry.get('RNCWebViewModule')) || NativeModules.RNCWebViewModule;
    if (has) cached = require('react-native-webview').WebView;
  } catch { cached = null; }
  return cached;
}

/** True when the app can show the website's maths editor and formulas. */
export const hasWebView = () => !!getWebView();
