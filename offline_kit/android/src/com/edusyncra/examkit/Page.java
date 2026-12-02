package com.edusyncra.examkit;

/** The page students' phones open from the teacher's hotspot during the test. */
final class Page {
    private Page() { }

    static String student() {
        return "<!doctype html><html lang=en><head><meta charset=utf-8>"
            + "<meta name=viewport content='width=device-width,initial-scale=1'>"
            + "<title>Exam Kit test</title><style>"
            + "body{margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:#eef2ff;color:#0f172a}"
            + ".w{max-width:30rem;margin:0 auto;padding:1.2rem 1rem 2rem}"
            + ".ok{background:#16a34a;color:#fff;border-radius:18px;padding:1.1rem 1rem;text-align:center;font-weight:800;font-size:1.15rem}"
            + ".ok small{display:block;font-weight:500;font-size:.85rem;opacity:.9;margin-top:.3rem}"
            + ".c{background:#fff;border-radius:18px;padding:1rem;margin-top:.9rem;box-shadow:0 6px 20px -12px rgba(15,23,42,.3)}"
            + "h2{font-size:1rem;margin:0 0 .6rem}label{display:block;font-size:.8rem;font-weight:700;color:#475569;margin-bottom:.3rem}"
            + "input{width:100%;box-sizing:border-box;height:46px;border:1.5px solid #cbd5e1;border-radius:12px;padding:0 .8rem;font:inherit;font-size:1rem}"
            + "button{width:100%;height:50px;border:0;border-radius:14px;background:#4f46e5;color:#fff;font:inherit;font-weight:800;font-size:1rem;margin-top:.7rem}"
            + "button:disabled{opacity:.6}.r{font-size:.9rem;margin-top:.6rem;color:#334155;min-height:1.2em}"
            + ".r.good{color:#15803d;font-weight:700}.r.bad{color:#dc2626;font-weight:700}"
            + "ul{margin:.4rem 0 0;padding-left:1.1rem;font-size:.85rem;color:#334155}"
            + "</style></head><body><div class=w>"
            + "<div class=ok>&#10003; Connected to the teacher's phone<small>No internet is being used</small></div>"
            + "<div class=c><h2>1. Download a test paper</h2>"
            + "<button id=dl>Download 1 MB test paper</button><div class=r id=dlr></div></div>"
            + "<div class=c><h2>2. Send a test result</h2><label for=nm>Your name</label>"
            + "<input id=nm maxlength=40 autocomplete=name placeholder='e.g. Amaka Obi'>"
            + "<button id=send>Send to the teacher's phone</button><div class=r id=sr></div></div>"
            + "<div class=c><h2>This phone can</h2><ul id=caps></ul></div>"
            + "</div><script>"
            + "var caps={};"
            + "function cap(k,v){caps[k]=v;var li=document.createElement('li');li.textContent=(v?'\\u2713 ':'\\u2717 ')+k;document.getElementById('caps').appendChild(li);}"
            + "try{localStorage.setItem('kit_t','1');cap('save answers (local storage)',localStorage.getItem('kit_t')==='1');}catch(e){cap('save answers (local storage)',false);}"
            + "cap('save a whole paper (IndexedDB)',!!window.indexedDB);"
            + "cap('work offline after closing (service worker)',('serviceWorker' in navigator)&&window.isSecureContext);"
            + "var dl=document.getElementById('dl'),dlr=document.getElementById('dlr');"
            + "dl.onclick=function(){dl.disabled=true;dlr.className='r';dlr.textContent='Downloading\\u2026';var t=Date.now();"
            + "fetch('/paper?kb=1024',{cache:'no-store'}).then(function(r){return r.arrayBuffer();}).then(function(b){"
            + "var s=(Date.now()-t)/1000;caps.download_seconds=s;"
            + "try{localStorage.setItem('kit_paper',String(b.byteLength));}catch(e){}"
            + "dlr.className='r good';dlr.textContent='Got '+(b.byteLength/1048576).toFixed(1)+' MB in '+s.toFixed(1)+' s';dl.disabled=false;"
            + "}).catch(function(){dlr.className='r bad';dlr.textContent='Download failed';dl.disabled=false;});};"
            + "var send=document.getElementById('send'),sr=document.getElementById('sr'),nm=document.getElementById('nm');"
            + "try{nm.value=localStorage.getItem('kit_name')||'';}catch(e){}"
            + "send.onclick=function(){var name=nm.value.trim();if(!name){sr.className='r bad';sr.textContent='Type your name first';return;}"
            + "try{localStorage.setItem('kit_name',name);}catch(e){}send.disabled=true;sr.className='r';sr.textContent='Sending\\u2026';"
            + "var body=JSON.stringify({name:name,answers:'BCADDACBAB',caps:caps,ua:navigator.userAgent.slice(0,120)});"
            + "fetch('/result',{method:'POST',headers:{'Content-Type':'application/json'},body:body}).then(function(r){return r.json();})"
            + ".then(function(j){sr.className='r good';sr.textContent='Received by the teacher\\'s phone (#'+j.n+')';send.disabled=false;})"
            + ".catch(function(){sr.className='r bad';sr.textContent='Could not reach the teacher\\'s phone';send.disabled=false;});};"
            + "</script></body></html>";
    }
}
