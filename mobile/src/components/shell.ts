// The HTML page questions are drawn in. MathJax and figures load from the
// school's own website (the same files its CBT pages use).
export function shellHtml(base: string, dollars: boolean, body = '') {
  const inline = dollars ? "[['\\\\(','\\\\)'],['$','$']]" : "[['\\\\(','\\\\)']]";
  const display = dollars ? "[['\\\\[','\\\\]'],['$$','$$']]" : "[['\\\\[','\\\\]']]";
  return `<!doctype html><html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<base href="${base}/">
<style>
:root{--ink:#16211d;--muted:#5d6b66;--line:#dde5e2;--brand:#0e8a64;--soft:#e7f4ef;--bad:#c0392b;--good:#1e8e5a}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:#fff;color:var(--ink);font:17px/1.55 -apple-system,Roboto,"Segoe UI",sans-serif;
 -webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
#root{padding:14px 14px 28px}
img{max-width:100%;height:auto;border-radius:8px;border:1px solid var(--line);background:#fff}
.passage{background:#f7faf9;border:1px solid var(--line);border-radius:12px;padding:12px;margin-bottom:14px;font-size:16px}
.passage h4{margin:0 0 6px;font-size:14px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}
.q{margin-bottom:14px}.qnum{color:var(--muted);font-size:13px;font-weight:700;margin-bottom:4px}
.opt{display:flex;gap:12px;align-items:flex-start;border:1.5px solid var(--line);border-radius:12px;padding:12px;margin:10px 0;cursor:pointer;min-height:48px}
.opt .l{flex:0 0 30px;height:30px;border-radius:50%;border:1.5px solid var(--line);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
.opt .t{flex:1;padding-top:3px}
.opt.sel{border-color:var(--brand);background:var(--soft)}.opt.sel .l{background:var(--brand);color:#fff;border-color:var(--brand)}
.opt.right{border-color:var(--good);background:#eaf7f0}.opt.right .l{background:var(--good);color:#fff;border-color:var(--good)}
.opt.wrong{border-color:var(--bad);background:#fdf0ee}.opt.wrong .l{background:var(--bad);color:#fff;border-color:var(--bad)}
.locked .opt{cursor:default}
.extra{margin-top:12px;padding:12px;border-radius:12px;background:#f7faf9;border:1px dashed var(--line);font-size:15px}
.extra b{color:var(--brand)}
.review-item{border-bottom:1px solid var(--line);padding:14px 0}
.tag{display:inline-block;font-size:12px;font-weight:700;border-radius:999px;padding:2px 9px;margin-left:6px}
.tag.correct{background:#eaf7f0;color:var(--good)}.tag.wrong{background:#fdf0ee;color:var(--bad)}.tag.skipped{background:#f2f2f2;color:var(--muted)}
mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}
</style>
<script>
window.MathJax={tex:{inlineMath:${inline},displayMath:${display},
 macros:{exponentialE:'{e}',imaginaryI:'{i}',imaginaryJ:'{j}',differentialD:'{\\\\mathrm{d}}',placeholder:['',1]}},
 options:{skipHtmlTags:['script','noscript','style','textarea','pre','code']},
 chtml:{fontURL:'${base}/static/vendor/mathjax/output/chtml/fonts/woff-v2'},
 startup:{typeset:false,ready:function(){MathJax.startup.defaultReady();window.__mjReady=true;window.__typeset&&window.__typeset();}}};
function post(m){var s=JSON.stringify(m);if(window.ReactNativeWebView){window.ReactNativeWebView.postMessage(s)}else if(window.parent!==window){window.parent.postMessage(s,'*')}}
window.__typeset=function(){if(!window.__mjReady){return}var r=document.getElementById('root');
 MathJax.typesetClear&&MathJax.typesetClear([r]);MathJax.typesetPromise([r]).catch(function(){})};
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
 window.__typeset();};
document.addEventListener('copy',function(e){e.preventDefault()});
document.addEventListener('contextmenu',function(e){e.preventDefault()});
</script>
<script src="${base}/static/vendor/mathjax/tex-mml-chtml.js" async></script>
</head><body><div id="root">${body}</div>
<script>post({type:'ready'});if(document.getElementById('root').innerHTML){window.__typeset()}</script>
</body></html>`;
}
