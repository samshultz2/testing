// Browser preview only (used to test the app on a computer): an iframe stands
// in for the phone's WebView.
import React, { forwardRef, useEffect, useImperativeHandle, useMemo, useRef } from 'react';
import { shellHtml } from './shell';
import { DARK } from '../theme';
import { isOnline } from '../offline/net';
import { localMath } from '../offline/maths';

export type WebDocHandle = { run: (js: string) => void };
type Props = { base: string; dollars?: boolean; body?: string; local?: boolean; onMessage?: (m: any) => void };

const WebDoc = forwardRef<WebDocHandle, Props>(({ base, dollars = false, body = '', local = false, onMessage }, ref) => {
  const frame = useRef<HTMLIFrameElement | null>(null);
  // Offline (or an offline set): draw maths with the copy kept on the phone.
  const lm = local || !isOnline() ? localMath() : null;
  const html = useMemo(() => shellHtml(base, dollars, body, lm), [base, dollars, body, lm]);
  const cb = useRef(onMessage);
  cb.current = onMessage;
  useImperativeHandle(ref, () => ({
    run: (js: string) => { try { (frame.current?.contentWindow as any)?.eval(js); } catch { /* not ready */ } },
  }), []);
  useEffect(() => {
    const h = (e: MessageEvent) => {
      if (e.source !== frame.current?.contentWindow) return;
      try { cb.current && cb.current(JSON.parse(String(e.data))); } catch { /* ignore */ }
    };
    window.addEventListener('message', h);
    return () => window.removeEventListener('message', h);
  }, []);
  return <iframe ref={frame} srcDoc={html} style={{ flex: 1, border: 0, width: '100%', height: '100%', background: DARK ? '#0b1220' : '#fff' }} />;
});
export default WebDoc;
