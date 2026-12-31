import React, { forwardRef, useImperativeHandle, useMemo, useRef, useState } from 'react';
import { View } from 'react-native';
import { WebView } from 'react-native-webview';
import { shellHtml } from './shell';
import { DARK } from '../theme';
import ZoomPicture from './ZoomPicture';
import { isOnline } from '../offline/net';
import { localMath } from '../offline/maths';

export type WebDocHandle = { run: (js: string) => void };
type Props = { base: string; dollars?: boolean; body?: string; local?: boolean; selectable?: boolean; onMessage?: (m: any) => void };

/** A sandboxed page for question/answer HTML and maths. */
const WebDoc = forwardRef<WebDocHandle, Props>(({ base, dollars = false, body = '', local = false, selectable = false, onMessage }, ref) => {
  const wv = useRef<WebView>(null);
  const [zoom, setZoom] = useState<string | null>(null);
  // Offline (or an offline set): draw maths with the copy kept on the phone.
  const lm = local || !isOnline() ? localMath() : null;
  const html = useMemo(() => shellHtml(base, dollars, body, lm), [base, dollars, body, lm]);
  useImperativeHandle(ref, () => ({ run: (js: string) => wv.current?.injectJavaScript(js + ';true;') }), []);
  return (
    <View style={{ flex: 1, backgroundColor: DARK ? '#0b1220' : '#fff' }}>
      <WebView ref={wv} originWhitelist={['*']} source={{ html, baseUrl: base + '/' }}
        javaScriptEnabled domStorageEnabled={false} setSupportMultipleWindows={false}
        allowsLinkPreview={false} textInteractionEnabled={selectable}
        nestedScrollEnabled // scrolls inside a scrolling sheet (report box previews) on Android
        onShouldStartLoadWithRequest={(r) => r.url === 'about:blank' || r.url.startsWith(base) || r.url.startsWith('data:')}
        onMessage={(e) => {
          let m: any; try { m = JSON.parse(e.nativeEvent.data); } catch { return; }
          // a tapped picture: full screen, pinch to zoom
          if (m && m.type === 'zoom') { if (typeof m.src === 'string' && /^(https?:|data:image\/)/.test(m.src)) setZoom(m.src); return; }
          onMessage && onMessage(m);
        }} />
      <ZoomPicture uri={zoom} onClose={() => setZoom(null)} />
    </View>
  );
});
export default WebDoc;
