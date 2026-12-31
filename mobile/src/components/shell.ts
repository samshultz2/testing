import { DARK } from '../theme';
import { STEPS_CSS, DARK_STEPS_CSS } from './steps';
import { MATH_WRAP_JS } from './mathWrapJs';
// The HTML page questions are drawn in. MathJax and figures load from the
// school's own website (the same files its CBT pages use). With ``localMath``
// (the copy kept on the phone for offline sets) MathJax is written into the
// page instead and draws formulas as SVG, so nothing has to be fetched.
// Dark look (Me > Appearance): the app's dark palette. Pictures keep a white
// card behind them, so diagrams drawn on white stay readable.
const DARK_CSS = `:root{--ink:#e2e8f0;--muted:#9aa8bc;--line:#26324a;--brand:#a5b4fc;--soft:#1e2447;--bad:#f87171;--good:#34d399;color-scheme:dark}
html,body{background:#0b1220}
img{background:#fff}
.passage,.extra{background:#151e2e}
.opt{background:#151e2e;box-shadow:none}.opt .l{background:#1e293b;color:#cbd5e1}
.opt.sel .l{background:#6366f1}.opt.right{background:#0f2e26}.opt.right .l{background:#059669}.opt.wrong{background:#3a1717}.opt.wrong .l{background:#dc2626}
.tag.correct{background:#0f2e26}.tag.wrong{background:#3a1717}.tag.skipped{background:#1e293b}
td,th{border-color:#334155!important}#root th{background:#1e2447!important;color:#e2e8f0!important}a{color:#a5b4fc}
.whyb button{background:#151e2e!important;border-color:#26324a!important;color:#e2e8f0!important}
#root [style*="background:#fff;"],#root [style*="background: #fff;"],#root [style$="background:#fff"],#root [style$="background: #fff"],#root [style*="background:#ffffff"],#root [style*="background: #ffffff"],#root [style*="background:#f8fafc"],#root [style*="background: #f8fafc"],#root [style*="background:#f1f5f9"],#root [style*="background: #f1f5f9"],#root [style*="background:#eef2ff"],#root [style*="background: #eef2ff"],#root [style*="background:#f9fafb"],#root [style*="background: #f9fafb"],#root [style*="background:#f3f4f6"],#root [style*="background: #f3f4f6"],#root [style*="background:white"],#root [style*="background: white"]{background:#151e2e!important}
#root [style^="color:#000"],#root [style*=";color:#000"],#root [style*="; color:#000"],#root [style^="color: #000"],#root [style*=";color: #000"],#root [style*="; color: #000"],#root [style^="color:#0f172a"],#root [style*=";color:#0f172a"],#root [style*="; color:#0f172a"],#root [style^="color: #0f172a"],#root [style*=";color: #0f172a"],#root [style*="; color: #0f172a"],#root [style^="color:#111827"],#root [style*=";color:#111827"],#root [style*="; color:#111827"],#root [style^="color: #111827"],#root [style*=";color: #111827"],#root [style*="; color: #111827"],#root [style^="color:#1e293b"],#root [style*=";color:#1e293b"],#root [style*="; color:#1e293b"],#root [style^="color: #1e293b"],#root [style*=";color: #1e293b"],#root [style*="; color: #1e293b"],#root [style^="color:#334155"],#root [style*=";color:#334155"],#root [style*="; color:#334155"],#root [style^="color: #334155"],#root [style*=";color: #334155"],#root [style*="; color: #334155"],#root [style^="color:#374151"],#root [style*=";color:#374151"],#root [style*="; color:#374151"],#root [style^="color: #374151"],#root [style*=";color: #374151"],#root [style*="; color: #374151"],#root [style^="color:#475569"],#root [style*=";color:#475569"],#root [style*="; color:#475569"],#root [style^="color: #475569"],#root [style*=";color: #475569"],#root [style*="; color: #475569"],#root [style^="color:#333"],#root [style*=";color:#333"],#root [style*="; color:#333"],#root [style^="color: #333"],#root [style*=";color: #333"],#root [style*="; color: #333"],#root [style^="color:#222"],#root [style*=";color:#222"],#root [style*="; color:#222"],#root [style^="color: #222"],#root [style*=";color: #222"],#root [style*="; color: #222"]{color:#e2e8f0!important}
#root [style*="#e2e8f0"],#root [style*="#cbd5e1"]{border-top-color:#26324a!important;border-right-color:#26324a!important;border-bottom-color:#26324a!important}`;

export function shellHtml(base: string, dollars: boolean, body = '', localMath: string | null = null) {
  const inline = dollars ? "[['\\\\(','\\\\)'],['$','$']]" : "[['\\\\(','\\\\)']]";
  const display = dollars ? "[['\\\\[','\\\\]'],['$$','$$']]" : "[['\\\\[','\\\\]']]";
  return `<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<base href="${base}/">
<style>
:root{--ink:#1e293b;--muted:#64748b;--line:#e2e8f0;--brand:#4f46e5;--soft:#eef2ff;--bad:#dc2626;--good:#059669}
@font-face{font-family:'DM Sans';src:url('${base}/static/vendor/fonts/dm-sans-var.woff2') format('woff2');font-weight:100 1000;font-display:swap}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#fff;color:var(--ink);font:17px/1.6 'DM Sans',-apple-system,Roboto,"Segoe UI",sans-serif;
 -webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
#root{padding:16px 16px 28px}
img{max-width:100%;height:auto;border-radius:10px;border:1px solid var(--line);background:#fff}
img.fit{display:block;width:100%;margin:6px 0}
#zoom{position:fixed;inset:0;background:rgba(15,23,42,.94);z-index:99;overflow:auto;display:none;flex-direction:column}
#zoom img{display:block;width:100%;border:0;border-radius:0;margin:auto;transition:width .15s}#zoom.big img{width:250%;max-width:none}
#zoom .x{position:fixed;top:10px;right:12px;color:#fff;font:700 15px sans-serif;background:#0f172a;border:1px solid #475569;border-radius:999px;padding:8px 14px;z-index:100}
#zoom .hint{position:fixed;bottom:14px;left:0;right:0;text-align:center;color:#cbd5e1;font-size:13px}
.passage{background:#f8fafc;border:1px solid var(--line);border-radius:14px;padding:14px;margin-bottom:16px;font-size:16px}
.passage h4{margin:0 0 6px;font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
.q{margin-bottom:16px;font-weight:500}.qnum{display:table;color:var(--brand);background:var(--soft);border-radius:999px;padding:2px 10px;font-size:12.5px;font-weight:700;margin-bottom:8px}
.opt{display:flex;gap:12px;align-items:flex-start;border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;margin:10px 0;cursor:pointer;min-height:52px;background:#fff;box-shadow:0 2px 6px rgba(15,23,42,.04);transition:all .12s}
.opt .l{flex:0 0 30px;height:30px;border-radius:10px;background:#f1f5f9;color:#334155;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
.opt .t{flex:1;padding-top:3px}
.opt.sel{border-color:var(--brand);background:var(--soft)}.opt.sel .l{background:var(--brand);color:#fff}
.opt.right{border-color:var(--good);background:#ecfdf5}.opt.right .l{background:var(--good);color:#fff}
.opt.wrong{border-color:var(--bad);background:#fef2f2}.opt.wrong .l{background:var(--bad);color:#fff}
.locked .opt{cursor:default}
.extra{margin-top:14px;padding:14px;border-radius:14px;background:#f8fafc;border:1px solid var(--line);font-size:15px}
.extra b{color:var(--brand)}
${STEPS_CSS}
.review-item{border-bottom:1px solid var(--line);padding:16px 0}
.tag{display:inline-block;font-size:12px;font-weight:700;border-radius:999px;padding:2px 9px;margin-left:6px}
.tag.correct{background:#ecfdf5;color:var(--good)}.tag.wrong{background:#fef2f2;color:var(--bad)}.tag.skipped{background:#f1f5f9;color:var(--muted)}
h1,h2,h3{color:var(--ink);line-height:1.3}
mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}
.mx-g{white-space:normal}.mx-d{display:block;text-align:center;margin:.6em 0}
${DARK ? DARK_CSS + DARK_STEPS_CSS : ''}
</style>
<script>${MATH_WRAP_JS.replace(/<\/script/gi, '<\\/script')}</script>
<script>
window.MathJax={tex:{inlineMath:${inline},displayMath:${display},
 macros:{exponentialE:'{e}',imaginaryI:'{i}',imaginaryJ:'{j}',differentialD:'{\\\\mathrm{d}}',placeholder:['',1],href:['{#2}',2],url:['{\\\\texttt{#1}}',1],style:['{#2}',2],class:['{#2}',2],cssId:['{#2}',2],data:['{#2}',2],tooltip:['{#1}',2],toggle:['{#1}',1],mathtip:['{#1}',2]}},
 options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']},
 chtml:{fontURL:'${base}/static/vendor/mathjax/output/chtml/fonts/woff-v2'},svg:{fontCache:'global'},
 startup:{typeset:false,ready:function(){MathJax.startup.defaultReady();window.__mjReady=true;window.__typeset&&window.__typeset();}}};
function post(m){var s=JSON.stringify(m);if(window.ReactNativeWebView){window.ReactNativeWebView.postMessage(s)}else if(window.parent!==window){window.parent.postMessage(s,'*')}}
window.__typeset=function(){var r=document.getElementById('root');window.mathWrap&&mathWrap(r);if(!window.__mjReady){return}
 MathJax.typesetClear&&MathJax.typesetClear([r]);MathJax.typesetPromise([r]).then(function(){fitMath(r)}).catch(function(){})};
// a formula that can't break and is wider than its line: shrink it a little, then let it scroll in its own box
function fitMath(root){var l=(root||document).querySelectorAll('mjx-container');for(var i=0;i<l.length;i++){var c=l[i],b=c.parentElement;
 while(b&&getComputedStyle(b).display.indexOf('inline')===0)b=b.parentElement;if(!b)continue;var room=b.clientWidth,w=c.getBoundingClientRect().width;
 if(!room||w<=room+1)continue;c.style.fontSize=Math.max(72,Math.floor(100*room/w))+'%';
 if(c.getBoundingClientRect().width>room+1){c.style.display=c.getAttribute('display')==='true'?'block':'inline-block';c.style.maxWidth='100%';c.style.overflowX='auto';c.style.verticalAlign='middle'}}}
function esc(t){return String(t==null?'':t).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
// A single question with tappable options. q: {num, passage, html, image, options:[{key,label,html,state}], selected, locked, extra}
window.renderQ=function(q){var h='';
 if(q.passage){h+='<div class="passage">'+(q.passage.title?'<h4>'+esc(q.passage.title)+'</h4>':'')+q.passage.html+(q.passage.image?'<p><img src="'+esc(q.passage.image)+'"></p>':'')+'</div>'}
 h+='<div class="q">'+(q.num?'<div class="qnum">'+esc(q.num)+'</div>':'')+q.html+(q.image?'<p><img src="'+esc(q.image)+'"></p>':'')+'</div>';
 h+='<div class="'+(q.locked?'locked':'')+'">';
 (q.options||[]).forEach(function(o){var c=o.state?o.state:(q.selected===o.key?'sel':'');
  h+='<div class="opt '+c+'" data-k="'+esc(o.key)+'"><div class="l">'+esc(o.label)+'</div><div class="t">'+o.html+'</div></div>'});
 h+='</div>';if(q.extra){h+='<div class="extra">'+q.extra+'</div>'}
 var r=document.getElementById('root');r.innerHTML=h;window.scrollTo(0,0);
 r.querySelectorAll('.opt').forEach(function(el){el.addEventListener('click',function(){if(q.locked)return;
  r.querySelectorAll('.opt').forEach(function(x){x.classList.remove('sel')});el.classList.add('sel');q.selected=el.getAttribute('data-k');
  post({type:'pick',key:q.selected})})});
 window.__fitImgs(r);window.__typeset();};
// Pictures: scanned diagrams are often small, so any real picture (not a tiny
// inline symbol) fills the width; tapping one outside an option opens it large
// (in the app: full screen with pinch to zoom; on the web: in the page).
window.__fitImgs=function(r){(r||document).querySelectorAll('img').forEach(function(im){
 if(im.getAttribute('width')||im.getAttribute('height')||im.style.width||im.style.height)return;
 var f=function(){if(im.naturalWidth>=80&&im.naturalHeight>=40)im.classList.add('fit')};
 if(im.complete&&im.naturalWidth)f();else im.addEventListener('load',f)})};
document.addEventListener('click',function(e){var im=e.target;
 if(!im||im.tagName!=='IMG'||!im.classList.contains('fit')||im.closest('.opt')||im.closest('#zoom'))return;
 if(window.ReactNativeWebView){post({type:'zoom',src:im.src});return}
 var z=document.getElementById('zoom');if(!z){z=document.createElement('div');z.id='zoom';
  z.innerHTML='<span class="x">Close ✕</span><img><div class="hint">Tap the picture to zoom in or out</div>';document.body.appendChild(z);
  z.addEventListener('click',function(ev){if(ev.target.tagName==='IMG'){z.classList.toggle('big')}else{z.style.display='none'}})}
 z.classList.remove('big');z.querySelector('img').src=im.src;z.style.display='flex';z.scrollTo(0,0)});
document.addEventListener('copy',function(e){e.preventDefault()});
document.addEventListener('contextmenu',function(e){if(!window.__nmSelect)e.preventDefault()});
</script>
${localMath ? '<script>' + localMath.replace(/<\/script/gi, '<\\/script') + '</script>' : `<script src="${base}/static/vendor/mathjax/tex-mml-chtml.js" async></script>`}
</head><body><div id="root">${body}</div>
<script>post({type:'ready'});if(document.getElementById('root').innerHTML){window.__fitImgs(document.getElementById('root'));window.__typeset()}</script>
</body></html>`;
}
