// Carry on where you stopped in a topic's notes: the same block counting as
// the website (templates/mock_jamb/study_topic_notes.html), so a place saved on
// one device opens in the same paragraph on another.
export function notePlaceJs(tab: string, place: any): string {
  const p = place && place.tab === tab ? place : null;
  return `<script>(function(){
  var SEL='h3,h4,p,li,.tn-q,.review-item,.tn-table,.tn-step-h,.tn-mem,.tn-lbl,.tn-ex', TOP=8, P=${JSON.stringify(p).replace(/</g, '\\u003c')};
  function bs(){ return Array.prototype.slice.call(document.querySelectorAll(SEL)); }
  function here(){
    var b=bs(), i, r;
    for(i=0;i<b.length;i++){ r=b[i].getBoundingClientRect(); if(r.height && r.bottom>TOP) break; }
    if(i>=b.length) i=Math.max(0,b.length-1);
    r=b[i]?b[i].getBoundingClientRect():{top:0,height:1};
    var label='', k; for(k=i;k>=0;k--) if(/^H[34]$/.test(b[k].tagName)){ label=b[k].textContent; break; }
    var max=Math.max(1,document.documentElement.scrollHeight-window.innerHeight);
    return {type:'place', tab:${JSON.stringify(tab)}, block:i, frac:Math.max(0,Math.min(1,(TOP-r.top)/Math.max(1,r.height))),
      pct:Math.round(100*Math.min(1,window.scrollY/max)), label:label.trim().slice(0,150)};
  }
  var t=null, moved=false, jumping=false;
  window.addEventListener('scroll',function(){ if(!jumping) moved=true; clearTimeout(t); t=setTimeout(function(){
    window.ReactNativeWebView && window.ReactNativeWebView.postMessage(JSON.stringify(here())); },900); },{passive:true});
  if(!P) return;
  function jump(){
    if(moved) return;
    var b=bs(), e=b[Math.min(P.block,b.length-1)]; if(!e) return;
    var r=e.getBoundingClientRect(); jumping=true;
    window.scrollTo(0, window.scrollY + r.top - TOP + P.frac*r.height);
    setTimeout(function(){ jumping=false; },100);
  }
  jump(); window.addEventListener('load',function(){ jump(); setTimeout(jump,700); setTimeout(jump,2000); });
})();</script>`;
}
