import React, { useEffect, useMemo, useState } from 'react';
import { View } from 'react-native';
import { WebView } from 'react-native-webview';
import { shellHtml } from './shell';
import { isOnline } from '../offline/net';
import { localMath } from '../offline/maths';

// Posts back once the maths drawer has loaded (or the page has nothing to load).
const WAIT = `(function w(n){var M=window.MathJax;
if(M&&M.startup&&M.startup.promise){M.startup.promise.then(function(){window.ReactNativeWebView.postMessage('{"type":"warm"}')});}
else if(n>60){window.ReactNativeWebView.postMessage('{"type":"warm"}');}else{setTimeout(function(){w(n+1)},500);}})(0);true;`;

/** A hidden one-pixel question page, opened a moment after sign-in and closed
 *  once it has loaded. The phone's web engine is then already started and the
 *  maths drawer already downloaded, so the first real question opens at once. */
export default function WarmWeb({ base }: { base: string }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setOn(true), 1500);        // after the first screen's own requests
    return () => clearTimeout(t);
  }, []);
  useEffect(() => {
    if (!on) return;
    const t = setTimeout(() => setOn(false), 30000);      // never kept longer than this
    return () => clearTimeout(t);
  }, [on]);
  const lm = isOnline() ? null : localMath();
  const html = useMemo(() => shellHtml(base, false, '', lm), [base, lm]);
  if (!on || !base) return null;
  return (
    <View pointerEvents="none" style={{ position: 'absolute', width: 1, height: 1, opacity: 0, left: -10, top: -10 }}>
      <WebView originWhitelist={['*']} source={{ html, baseUrl: base + '/' }} javaScriptEnabled domStorageEnabled={false}
        setSupportMultipleWindows={false} injectedJavaScript={WAIT}
        onShouldStartLoadWithRequest={(r) => r.url === 'about:blank' || r.url.startsWith(base) || r.url.startsWith('data:')}
        onMessage={(e) => { if (e.nativeEvent.data.includes('"warm"')) setOn(false); }} />
    </View>
  );
}
