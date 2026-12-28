import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Platform, View } from 'react-native';
import { getBaseUrl } from '../api';
import { getWebView } from '../webview';
import { C, DARK } from '../ui';
import ZoomPicture from './ZoomPicture';

export type MathItem = {
  id: number; num: string; html: string; image?: string | null;
  /** ok: the right answer (green); bad: a wrong pick (red); mark: a word after the option, e.g. "42%". */
  options: { L: string; html: string; ok?: boolean; bad?: boolean; mark?: string }[];
  meta?: string; picked?: boolean;
  /** A coloured edge on the left (e.g. right/wrong), a badge top-right, a warning line. */
  edge?: string; badge?: { text: string; bg: string; fg: string }; note?: string;
  /** Buttons along the bottom of the card; a tap calls onAction(id, key). primary: filled. */
  actions?: { key: string; label: string; primary?: boolean }[];
};

/** Questions with their maths drawn by MathJax, exactly as the website shows
 *  them: one page for the whole list, as tall as its content. null when the
 *  app can't draw web pages (the caller then shows plain text). */
export function canDrawMaths() { return Platform.OS === 'web' || !!getWebView(); }

// Dark look: the app's dark palette (cards, ink, muted text, greens/reds).
const DARK_CSS = `html,body{color:${C.ink};color-scheme:dark}
.q{background:${C.card};box-shadow:none;border-color:${C.line}}
.q.picked{border-color:#818cf8}.n{color:#c7d2fe;background:#312e81}.m{border-color:${C.line}}.picked .box{background:#6366f1;border-color:#6366f1}
.box{border-color:#475569}img{border-color:${C.line};background:#fff}
.o{color:${C.slate}}.l{background:#1e293b;color:${C.ink}}
.o.ok{color:${C.good}}.o.ok .l{background:#059669;color:#fff}
.o.bad{color:${C.bad}}.o.bad .l{background:#dc2626;color:#fff}
.k,.m{color:${C.muted}}.w{color:${C.warn}}
.ab{background:transparent;color:${C.ink};border-color:${C.line}}.ab.p{background:#4f46e5;color:#fff;border-color:#4f46e5}
td,th{border-color:#334155}th{background:#1e2447!important;color:#e2e8f0!important}a{color:#a5b4fc}`;

function page(base: string) {
  return `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<style>
*{box-sizing:border-box}html,body{margin:0;background:transparent;color:#0f172a;font:15px/1.55 -apple-system,system-ui,Roboto,"Segoe UI",sans-serif;-webkit-tap-highlight-color:transparent}
.q{background:#fff;border-radius:22px;padding:16px;margin:0 0 12px;box-shadow:0 1px 3px rgba(15,23,42,.05),0 6px 16px rgba(15,23,42,.04);border:2px solid transparent}
.q.picked{border-color:#4f46e5}
.flat .q{background:transparent!important;border:0!important;box-shadow:none!important;padding:0 0 2px;margin:0;border-radius:0}
.h{display:flex;gap:10px}.n{flex:none;min-width:28px;height:28px;padding:0 7px;border-radius:9px;background:#eef2ff;color:#4f46e5;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center}.t{flex:1;min-width:0;overflow-wrap:anywhere}
.box{width:20px;height:20px;border-radius:5px;border:2px solid #cbd5e1;flex:none;margin-top:2px}.picked .box{background:#4f46e5;border-color:#4f46e5}
img{max-width:100%;max-height:220px;border-radius:8px;border:1px solid #e2e8f0;margin-top:8px;display:block}
img.fit{width:100%;height:auto;max-height:none;cursor:zoom-in}
.o{display:flex;gap:10px;align-items:flex-start;padding:4px 0 4px 38px;color:#475569}
.nn .o{padding-left:0}
.ql{margin:6px 0;padding-left:22px}.ql li{margin:3px 0}.qp{list-style:none;padding-left:4px}
.l{flex:none;width:24px;height:24px;border-radius:8px;background:#f1f5f9;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center;margin-top:1px}
.o.ok{color:#059669;font-weight:700}.o.ok .l{background:#059669;color:#fff}
.o.bad{color:#dc2626;font-weight:700}.o.bad .l{background:#dc2626;color:#fff}
.k{flex:none;margin-left:6px;font-size:12px;font-weight:700;color:#64748b}
.b{flex:none;align-self:flex-start;border-radius:999px;padding:2px 9px;font-size:11.5px;font-weight:800}
.w{color:#b45309;font-size:12.5px;margin-top:4px}
.m{color:#64748b;font-size:12.5px;margin-top:10px;padding-top:10px;border-top:1px solid #f1f5f9}
.acts{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.ab{font:inherit;font-size:13.5px;font-weight:700;padding:8px 14px;border-radius:999px;border:1.5px solid #e2e8f0;background:#fff;color:#1e293b;cursor:pointer}
.ab.p{background:#4f46e5;border-color:#4f46e5;color:#fff}.ab:active{opacity:.7}
mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}
table{border-collapse:collapse;margin:6px 0}td,th{border:1px solid #cbd5e1;padding:3px 8px}
${DARK ? DARK_CSS : ''}
</style>
<script>
window.MathJax={tex:{inlineMath:[['\\\\(','\\\\)'],['$','$']],displayMath:[['\\\\[','\\\\]'],['$$','$$']],
 macros:{exponentialE:'{e}',imaginaryI:'{i}',imaginaryJ:'{j}',differentialD:'{\\\\mathrm{d}}',placeholder:['',1],href:['{#2}',2],url:['{\\\\texttt{#1}}',1],style:['{#2}',2],class:['{#2}',2],cssId:['{#2}',2],data:['{#2}',2],tooltip:['{#1}',2],toggle:['{#1}',1],mathtip:['{#1}',2]}},
 options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']},
 chtml:{fontURL:'${base}/static/vendor/mathjax/output/chtml/fonts/woff-v2'},
 startup:{typeset:false,ready:function(){MathJax.startup.defaultReady();window.__mj=true;typeset();}}};
function post(m){var s=JSON.stringify(m);if(window.ReactNativeWebView){window.ReactNativeWebView.postMessage(s)}else if(window.parent!==window){window.parent.postMessage(s,'*')}}
function size(){post({type:'h',h:document.getElementById('root').getBoundingClientRect().height+4})}
function typeset(){if(!window.__mj){size();return}var r=document.getElementById('root');MathJax.typesetClear&&MathJax.typesetClear([r]);
 MathJax.typesetPromise([r]).then(size,size)}
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function li(h){return h.replace(/\\[(ul|ol)(-plain)?\\]([\\s\\S]*?)\\[\\/\\1\\]/g,function(m,t,pl,body){var it=body.split('[*]').slice(1);return '<'+t+' class="ql'+(pl?' qp':'')+'">'+it.map(function(x){return '<li>'+x.replace(/^(\\s|<br>)+|(\\s|<br>)+$/g,'')+'</li>'}).join('')+'</'+t+'>'})}
function pic(h){return h.replace(/\\[img:\\s*([^\\]\\s]+)\\s*\\](<br>)?/g,function(m,u){return /^(\\/static\\/|https:\\/\\/)/.test(u)&&!/["<>]/.test(u)?'<img src="'+u+'" alt="Diagram">':''})}
function tab(h){if(h.indexOf('\\\\begin{')<0)return h;  h=h.replace(/\\\\begin\\{table\\*?\\}(?:\\[[^\\]]*\\])?|\\\\end\\{table\\*?\\}|\\\\centering/g,'').replace(/\\\\caption\\{([^{}]*)\\}/g,'[b]$1[/b]');  return h.replace(/(?:<br>|\\n)?\\\\begin\\{(tabularx|tabular\\*?|longtable)\\}(?:\\[[a-z]\\])?(?:\\{[^{}]*\\})??\\{((?:[^{}]|\\{[^{}]*\\})*)\\}([\\s\\S]*?)\\\\end\\{\\1\\}(<br>|\\n)?/g,function(m,env,spec,body){   var al=spec.replace(/[@!>]\\{(?:[^{}]|\\{[^{}]*\\})*\\}/g,'').replace(/([pmb])\\{[^{}]*\\}/g,'$1').split('').filter(function(c){return 'lcrpmbX'.indexOf(c)>=0}).map(function(c){return c=='r'?'right':c=='c'?'center':'left'});   var rows=[],ruled=[],RU=/\\\\(?:hline|toprule|midrule|bottomrule|cline\\{[^{}]*\\}|cmidrule(?:\\([^)]*\\))?\\{[^{}]*\\})/g;   body.replace(/<br>|\\[br\\]/g,'\\n').split(/\\\\\\\\(?:[ \\t]*\\[[^\\]]*\\])?/).forEach(function(r){    if(rows.length&&/^\\s*\\\\(?:hline|toprule|midrule|bottomrule|cline|cmidrule)/.test(r))ruled[ruled.length-1]=1;    r=r.replace(RU,'').trim();if(r){rows.push(r);ruled.push(0)}});   var hd=rows.length>1&&ruled[0];   return '<div style="overflow-x:auto;max-width:100%"><table>'+rows.map(function(r,i){var col=0,tg=hd&&!i?'th':'td';    return '<tr>'+r.replace(/\\\\&amp;/g,'\\u0003').split('&amp;').map(function(c){c=c.replace(/\\u0003/g,'&amp;').trim();var sp=1,a=al[col]||'left',     mm=c.match(/^\\\\multicolumn\\{(\\d+)\\}\\{([^{}]*)\\}\\{((?:[^{}]|\\{[^{}]*\\})*)\\}$/);     if(mm){sp=Math.max(1,Math.min(+mm[1],30));a=/r/.test(mm[2])?'right':/c/.test(mm[2])?'center':'left';c=mm[3]}     for(var k=0;k<3;k++)c=c.replace(/\\\\(textbf|textit|emph|underline|textrm|text)\\s*\\{((?:[^{}]|\\{[^{}]*\\})*)\\}/g,function(x,cm,t){return cm=='textbf'?'[b]'+t+'[/b]':cm=='underline'?'[u]'+t+'[/u]':t});     c=c.replace(/\\\\([%#_])/g,'$1');col+=sp;     return '<'+tg+(sp>1?' colspan="'+sp+'"':'')+' style="text-align:'+a+'">'+c+'</'+tg+'>'}).join('')+'</tr>'}).join('')+'</table></div>'})}
function bu(h){h=tab(pic(String(h==null?'':h))).replace(/\\[br\\]/g,'<br>');if(h.indexOf('[*]')>=0)h=li(h.replace(/(<br>|\\n)*(\\[\\/?(?:ul|ol)(?:-plain)?\\])(<br>|\\n)*/g,'$2'));return h.replace(/\\[(\\/?)(b|u|i)\\]/g,'<$1$2>')}
window.renderList=function(items,select){var h='';items.forEach(function(q){
 h+='<div class="q'+(q.picked?' picked':'')+(q.num?'':' nn')+'" data-id="'+q.id+'"'+(q.edge?' style="border-left:4px solid '+esc(q.edge)+'"':'')+'><div class="h">'+(select?'<div class="box"></div>':'')+(q.num?'<span class="n">'+esc(String(q.num).replace(/[.]$/,''))+'</span>':'')+'<div class="t">'+bu(q.html)+'</div>'
  +(q.badge?'<span class="b" style="background:'+esc(q.badge.bg)+';color:'+esc(q.badge.fg)+'">'+esc(q.badge.text)+'</span>':'')+'</div>';
 if(q.image){h+='<img src="'+esc(q.image)+'" alt="Figure">'}
 q.options.forEach(function(o){h+='<div class="o'+(o.ok?' ok':o.bad?' bad':'')+'"><span class="l">'+esc(o.L)+'</span><div class="t">'+bu(o.html)+'</div>'+(o.mark?'<span class="k">'+esc(o.mark)+'</span>':'')+'</div>'});
 if(q.note){h+='<div class="w">'+esc(q.note)+'</div>'}
 if(q.meta){h+='<div class="m">'+esc(q.meta)+'</div>'}
 if(q.actions&&q.actions.length){h+='<div class="acts">'+q.actions.map(function(a){return '<button type="button" class="ab'+(a.primary?' p':'')+'" data-act="'+esc(a.key)+'">'+esc(a.label)+'</button>'}).join('')+'</div>'}h+='</div>'});
 var r=document.getElementById('root');r.innerHTML=h;
 r.querySelectorAll('.q').forEach(function(el){el.addEventListener('click',function(){post({type:'tap',id:+el.getAttribute('data-id')})})});
 r.querySelectorAll('[data-act]').forEach(function(b){b.addEventListener('click',function(e){e.stopPropagation();post({type:'act',id:+b.closest('.q').getAttribute('data-id'),key:b.getAttribute('data-act')})})});
 r.querySelectorAll('img').forEach(function(i){i.addEventListener('load',function(){if(i.naturalWidth>=80&&i.naturalHeight>=40)i.classList.add('fit');size()});
  i.addEventListener('click',function(e){if(i.classList.contains('fit')){e.stopPropagation();post({type:'zoom',src:i.src})}})});typeset();};
window.addEventListener('resize',size);
</script>
<script src="${base}/static/vendor/mathjax/tex-mml-chtml.js" async></script>
</head><body><div id="root"></div><script>post({type:'ready'})</script></body></html>`;
}

/** A figure path from the website as a full address. */
export function figure(url?: string | null) { return url ? (url.startsWith('http') ? url : getBaseUrl() + url) : null; }

export default function MathList({ items, select, onTap, onAction, flat }: { items: MathItem[]; select?: boolean; onTap?: (id: number) => void;
  /** A tap on one of an item's actions. */ onAction?: (id: number, key: string) => void;
  /** No card of its own, on this background colour: for a question shown inside another card. */ flat?: string }) {
  const base = getBaseUrl();
  const html = useMemo(() => page(base), [base]);
  const [h, setH] = useState(60);
  const ready = useRef(false);
  const wv = useRef<any>(null);
  const frame = useRef<any>(null);
  const tap = useRef(onTap); tap.current = onTap;
  const actRef = useRef(onAction); actRef.current = onAction;
  const [zoom, setZoom] = useState<string | null>(null);
  const js = `document.body.classList.toggle('flat',${flat ? 'true' : 'false'});document.documentElement.style.background=document.body.style.background=${JSON.stringify(flat || '')};window.renderList(${JSON.stringify(items)},${select ? 'true' : 'false'});true;`;
  const push = () => {
    if (!ready.current) return;
    if (Platform.OS === 'web') frame.current?.contentWindow?.eval?.(js);
    else wv.current?.injectJavaScript(js);
  };
  useEffect(push, [js]); // eslint-disable-line
  const onMsg = (raw: string) => {
    let m: any; try { m = JSON.parse(raw); } catch { return; }
    if (m.type === 'ready') { ready.current = true; push(); }
    else if (m.type === 'h' && m.h > 0) setH(Math.ceil(m.h));
    else if (m.type === 'tap') tap.current?.(m.id);
    else if (m.type === 'act' && typeof m.key === 'string') actRef.current?.(m.id, m.key);
    else if (m.type === 'zoom' && typeof m.src === 'string' && /^(https?:|data:image\/)/.test(m.src)) setZoom(m.src);
  };
  useEffect(() => {
    if (Platform.OS !== 'web') return;
    const f = (e: MessageEvent) => { if (frame.current && e.source === frame.current.contentWindow && typeof e.data === 'string') onMsg(e.data); };
    window.addEventListener('message', f);
    return () => window.removeEventListener('message', f);
  }, []); // eslint-disable-line
  if (Platform.OS === 'web') {
    return <View style={{ height: h }}>{React.createElement('iframe', { ref: frame, srcDoc: html, style: { border: 0, width: '100%', height: h, background: 'transparent' } })}
      <ZoomPicture uri={zoom} onClose={() => setZoom(null)} /></View>;
  }
  const WebView = getWebView();
  if (!WebView) return null;
  return (
    <View style={{ height: h }}>
      <WebView ref={wv} originWhitelist={['*']} source={{ html, baseUrl: base + '/' }} style={{ backgroundColor: 'transparent' }}
        scrollEnabled={false} javaScriptEnabled setSupportMultipleWindows={false} allowsLinkPreview={false}
        onShouldStartLoadWithRequest={(r: any) => r.url === 'about:blank' || r.url.startsWith(base) || r.url.startsWith('data:')}
        onMessage={(e: any) => onMsg(e.nativeEvent.data)} />
      <ZoomPicture uri={zoom} onClose={() => setZoom(null)} />
    </View>
  );
}
