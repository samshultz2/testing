// Runs inside the novel chapter page: remembers where the student is,
// draws a progress bar, brings them back to where they stopped, and applies
// the reading settings (text size, page colour, reading guide) without a reload.
// Spots are block indexes (paragraph, list item, heading) so they still match
// after the text size changes.
export const NOVEL_READER_CSS = '<style>'
  + 'body.nr-sepia{background:#f6efe0!important}body.nr-sepia #nrText{color:#433422}'
  + 'body.nr-dark{background:#111827!important;color:#e5e7eb}body.nr-dark #nrText{color:#e5e7eb}body.nr-dark h3{color:#f3f4f6}'
  + 'body.nr-dark #nrText h3.nr-h{color:#a5b4fc}body.nr-dark .nm-tipline,body.nr-dark p[style]{color:#9ca3af!important}'
  + '#nrBar{position:fixed;top:0;left:0;height:4px;width:0;background:#4f46e5;z-index:50;border-radius:0 3px 3px 0;transition:width .15s}'
  + 'body.nr-dark #nrBar{background:#818cf8}'
  + '#nrText .nr-b{transition:opacity .25s, background-color .6s;border-radius:6px}'
  + 'body.nr-guide #nrText .nr-b{opacity:.45}body.nr-guide #nrText .nr-b.nr-now{opacity:1}'
  + '#nrText .nr-here{background:rgba(250,204,21,.28);box-shadow:-10px 0 0 rgba(250,204,21,.28),10px 0 0 rgba(250,204,21,.28)}'
  + '#nrToast{position:fixed;left:50%;bottom:18px;transform:translateX(-50%);background:#1e1b4b;color:#fff;font:600 14px/1.3 sans-serif;'
  + 'padding:10px 16px;border-radius:999px;z-index:60;opacity:0;transition:opacity .3s;pointer-events:none;white-space:nowrap}'
  + '#nrEnd{margin:28px 0 8px;padding:14px;border-radius:12px;background:#ecfdf5;color:#065f46;font:600 15px/1.4 sans-serif;text-align:center;display:none}'
  + 'body.nr-dark #nrEnd{background:#064e3b;color:#d1fae5}'
  + '#nrText .nr-say{background:rgba(129,140,248,.22);box-shadow:-10px 0 0 rgba(129,140,248,.22),10px 0 0 rgba(129,140,248,.22)}'
  + '#nrText .nr-bm{position:relative}#nrText .nr-bm::before{content:"";position:absolute;left:-11px;top:.35em;width:6px;height:14px;background:#e11d48;border-radius:1px 1px 0 0;'
  + '-webkit-clip-path:polygon(0 0,100% 0,100% 100%,50% 75%,0 100%);clip-path:polygon(0 0,100% 0,100% 100%,50% 75%,0 100%)}'
  + '#nrEnd button{display:block;width:100%;margin-top:10px;min-height:46px;border:0;border-radius:10px;background:#059669;color:#fff;font:700 15px sans-serif}'
  + '</style>';

export const NOVEL_READER_JS = `
window.NovelRead=(function(){
 var root,blocks=[],t=null,cur=-1,lastSent='',cum=[],total=1,wpm=150,endAt=null,endT=null;
 function bl(){blocks=[].slice.call(root.querySelectorAll('p,li,h3,h4,blockquote')).filter(function(e){return !e.querySelector('p,li')});
  blocks.forEach(function(b){b.classList.add('nr-b')});
  var n=0;cum=[];blocks.forEach(function(b){cum.push(n);n+=((b.textContent||'').match(/[A-Za-z0-9\\u2019']+/g)||[]).length});total=Math.max(1,n)}
 function max(){return Math.max(1,document.documentElement.scrollHeight-window.innerHeight)}
 function pct(){return Math.min(1,Math.max(0,window.scrollY/max()))}
 function at(y){for(var i=0;i<blocks.length;i++){var r=blocks[i].getBoundingClientRect();if(r.bottom>y)return i}return Math.max(0,blocks.length-1)}
 function bar(){var b=document.getElementById('nrBar');if(b)b.style.width=(pct()*100).toFixed(1)+'%'}
 function focus(){var i=at(window.innerHeight*0.33);if(i===cur)return;if(blocks[cur])blocks[cur].classList.remove('nr-now');cur=i;if(blocks[i])blocks[i].classList.add('nr-now')}
 // % read counts words above the screen (the website counts the same way, so both agree).
 // The bottom isn't the end of reading: the last screen counts once there was time to read it.
 function send(){var para=window.scrollY<40?0:at(70);var p=window.scrollY<40?0:cum[para]/total;
  if(max()<=1||window.scrollY>=max()-4){var need=Math.max(4,(total-cum[para])*60/wpm*0.6)*1000;
   if(endAt===null){endAt=Date.now();clearTimeout(endT);endT=setTimeout(send,need+50)}
   if(Date.now()-endAt>=need)p=1}else{endAt=null;clearTimeout(endT)}
  var k=para+':'+p.toFixed(3);if(k===lastSent)return;lastSent=k;
  post({type:'rd',para:para,pct:p});
  var end=document.getElementById('nrEnd');if(end&&p>=0.99&&end.style.display!=='block'){end.style.display='block';post({type:'end'})}}
 function toast(s){var e=document.getElementById('nrToast');if(!e)return;e.textContent=s;e.style.opacity='1';setTimeout(function(){e.style.opacity='0'},2600)}
 function go(i,mark){var b=blocks[i];if(!b)return;window.scrollTo(0,Math.max(0,b.getBoundingClientRect().top+window.scrollY-70));
  if(mark){b.classList.add('nr-here');setTimeout(function(){b.classList.remove('nr-here')},4000)}bar();focus()}
 function marks(list){blocks.forEach(function(b){b.classList.remove('nr-bm')});(list||[]).forEach(function(i){if(blocks[i])blocks[i].classList.add('nr-bm')})}
 function prefs(p){var c=document.body.classList;c.remove('nr-sepia','nr-dark');if(p.theme==='sepia')c.add('nr-sepia');if(p.theme==='dark')c.add('nr-dark');
  c.toggle('nr-guide',!!p.guide);document.documentElement.style.background=p.theme==='sepia'?'#f6efe0':p.theme==='dark'?'#111827':'#fff';root.style.fontSize=(p.size||18)+'px'}
 return{
  init:function(o){root=o.root;if(o.wpm)wpm=o.wpm;bl();
   document.body.insertAdjacentHTML('beforeend','<div id="nrBar"></div><div id="nrToast"></div>');
   root.insertAdjacentHTML('afterend','<div id="nrEnd">\\u2713 You have finished this chapter'+(o.check?'<button type="button" id="nrCheck">Chapter check: '+o.check+' quick question'+(o.check===1?'':'s')+'</button>':'')+'</div>');
   var ck=document.getElementById('nrCheck');if(ck)ck.addEventListener('click',function(){post({type:'check'})});
   marks(o.bookmarks||[]);
   if(o.jump!=null&&blocks[o.jump]){o.spot=null;setTimeout(function(){go(o.jump,true)},140)}
   prefs(o.prefs||{});
   window.addEventListener('scroll',function(){bar();focus();clearTimeout(t);t=setTimeout(send,500)},{passive:true});
   var start=function(){if(o.spot&&o.spot.para>0){go(o.spot.para,true);toast('Continuing where you stopped')}bar();focus()};
   setTimeout(start,120);
  },
  prefs:function(p){var i=at(70);prefs(p);setTimeout(function(){go(i,false);send()},60)},
  top:function(){window.scrollTo(0,0);bar();focus();setTimeout(send,100)},
  // the paragraph being read now and its text (for a bookmark or reading aloud)
  here:function(){var i=at(window.innerHeight*0.33);post({type:'here',para:i,text:(blocks[i]&&blocks[i].textContent||'').replace(/\\s+/g,' ').trim().slice(0,140)})},
  texts:function(from){var out=[];for(var i=from;i<blocks.length&&i<from+400;i++)out.push((blocks[i].textContent||'').replace(/\\s+/g,' ').trim());post({type:'texts',from:from,texts:out})},
  say:function(i){blocks.forEach(function(b){b.classList.remove('nr-say')});var b=blocks[i];if(!b)return;b.classList.add('nr-say');
   var r=b.getBoundingClientRect();if(r.top<60||r.bottom>window.innerHeight-80)go(i,false)},
  unsay:function(){blocks.forEach(function(b){b.classList.remove('nr-say')})},
  marks:function(list){marks(list)},
  cur:function(){return at(window.innerHeight*0.33)},
  go:function(i){go(i,true)}
 }})();
`;
