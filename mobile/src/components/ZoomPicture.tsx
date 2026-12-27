import React, { useState } from 'react';
import { Image, Modal, Platform, Pressable, ScrollView, StatusBar, Text, View } from 'react-native';
import { WebView as RNWebView } from 'react-native-webview';
import { tbd, tbg, tfg } from '../theme';

/** A question picture full screen: pinch to zoom (tap to zoom in or out where
 *  pinching isn't available), Close or the back button to leave. */
export default function ZoomPicture({ uri, onClose }: { uri: string | null; onClose: () => void }) {
  const [big, setBig] = useState(false);
  if (!uri) return null;
  const WebView: any = Platform.OS === 'web' ? null : RNWebView;
  const safe = uri.replace(/"/g, '%22');
  const html = `<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width,initial-scale=1,minimum-scale=1,maximum-scale=8,user-scalable=yes">
<style>html,body{margin:0;height:100%;background:#0f172a}body{display:flex;align-items:center;justify-content:center}
img{display:block;width:100%;height:auto;background:#fff;transition:width .15s}body.big{display:block}body.big img{width:250%}</style></head>
<body><img src="${safe}" alt="Picture"><script>document.querySelector('img').addEventListener('click',function(){document.body.classList.toggle('big')})</script></body></html>`;
  return (
    <Modal visible animationType="fade" onRequestClose={() => { setBig(false); onClose(); }} statusBarTranslucent>
      <StatusBar barStyle="light-content" />
      <View style={{ flex: 1, backgroundColor: tbg('#0f172a') }}>
        {WebView ? (
          <WebView originWhitelist={['*']} source={{ html }} style={{ flex: 1, backgroundColor: tbg('#0f172a') }}
            scalesPageToFit setBuiltInZoomControls setDisplayZoomControls={false} javaScriptEnabled setSupportMultipleWindows={false}
            onShouldStartLoadWithRequest={(r: any) => r.url === 'about:blank' || r.url.startsWith('data:')} />
        ) : (
          <ScrollView horizontal={big} contentContainerStyle={{ flexGrow: 1, justifyContent: 'center' }} maximumZoomScale={6}>
            <Pressable onPress={() => setBig(!big)}>
              <Image source={{ uri }} resizeMode="contain" accessibilityLabel="Picture, enlarged"
                style={{ width: big ? 1000 : '100%' as any, aspectRatio: 1.4, backgroundColor: tbg('#fff') }} />
            </Pressable>
          </ScrollView>
        )}
        <Pressable onPress={() => { setBig(false); onClose(); }} accessibilityRole="button" hitSlop={10}
          style={{ position: 'absolute', top: 44, right: 14, backgroundColor: tbg('#0f172a'), borderColor: tbd('#475569'), borderWidth: 1, borderRadius: 999, paddingVertical: 8, paddingHorizontal: 14 }}>
          <Text style={{ color: tfg('#fff'), fontWeight: '700' }}>Close ✕</Text>
        </Pressable>
        <Text style={{ position: 'absolute', bottom: 18, left: 0, right: 0, textAlign: 'center', color: tfg('#cbd5e1'), fontSize: 13 }}>
          {WebView ? 'Pinch or tap the picture to zoom' : 'Tap the picture to zoom in or out'}
        </Text>
      </View>
    </Modal>
  );
}
