import React, { forwardRef, useImperativeHandle, useMemo, useRef } from 'react';
import { View } from 'react-native';
import { WebView } from 'react-native-webview';
import { shellHtml } from './shell';
import { isOnline } from '../offline/net';
import { localMath } from '../offline/maths';

export type WebDocHandle = { run: (js: string) => void };
type Props = { base: string; dollars?: boolean; body?: string; local?: boolean; selectable?: boolean; onMessage?: (m: any) => void };

/** A sandboxed page for question/answer HTML and maths. */
const WebDoc = forwardRef<WebDocHandle, Props>(({ base, dollars = false, body = '', local = false, selectable = false, onMessage }, ref) => {
  const wv = useRef<WebView>(null);
  // Offline (or an offline set): draw maths with the copy kept on the phone.
  const lm = local || !isOnline() ? localMath() : null;
  const html = useMemo(() => shellHtml(base, dollars, body, lm), [base, dollars, body, lm]);
  useImperativeHandle(ref, () => ({ run: (js: string) => wv.current?.injectJavaScript(js + ';true;') }), []);
  return (
    <View style={{ flex: 1, backgroundColor: '#fff' }}>
      <WebView ref={wv} originWhitelist={['*']} source={{ html, baseUrl: base + '/' }}
        javaScriptEnabled domStorageEnabled={false} setSupportMultipleWindows={false}
        allowsLinkPreview={false} textInteractionEnabled={selectable}
        onShouldStartLoadWithRequest={(r) => r.url === 'about:blank' || r.url.startsWith(base) || r.url.startsWith('data:')}
        onMessage={(e) => { try { onMessage && onMessage(JSON.parse(e.nativeEvent.data)); } catch { /* ignore */ } }} />
    </View>
  );
});
export default WebDoc;
