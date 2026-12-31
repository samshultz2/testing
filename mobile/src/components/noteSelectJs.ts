// Made by scripts/build_note_select.py from static/js/note_select.js: do not edit here.
// "Explain this" in topic notes: tells the app what is highlighted or which formula was tapped.
export const NOTE_SELECT_JS = `<script>window.__nmSelect=true;/* "Explain this" in topic notes: what the student highlighted, with formulas as
   their real TeX source (MathJax draws symbols that can't be selected as text),
   or a formula they tapped. Source for mobile/src/components/noteSelectJs.ts
   too: after changing this file run  python scripts/build_note_select.py  */
window.noteSelect = function (inNotes, SEND) {
  // "Explain this": what the student highlighted (formulas as their real TeX source), or a tapped formula.
  var BLOCK = 'p,li,h3,h4,td,.tn-mem,.tn-ex,.tn-lesson,.passage';
  function texOf(c){
    try { var it = window.MathJax && MathJax.startup.document.getMathItemsWithin(c); if (it && it.length) return it[0].math; } catch (e) {}
    var a = c.querySelector('mjx-assistive-mml'); return a ? a.textContent : (c.textContent || '');
  }
  // a long formula is drawn in pieces (so it can break onto the next line) inside one
  // <span class="mx-g" data-tex="whole formula">: any piece stands for the whole formula
  function group(c){ return c && c.closest ? c.closest('.mx-g') : null; }
  function wrap(c){
    var g = group(c);
    if (g) return g.getAttribute('data-display') ? '\\\\[' + g.getAttribute('data-tex') + '\\\\]' : '\\\\(' + g.getAttribute('data-tex') + '\\\\)';
    var d = c.getAttribute('display'); return (d === 'true' || d === 'block') ? '\\\\[' + texOf(c) + '\\\\]' : '\\\\(' + texOf(c) + '\\\\)';
  }
  function swap(orig, copy){
    var cs = copy.querySelectorAll('mjx-container');
    if (cs.length !== orig.length) return null;
    var done = [];
    for (var i = 0; i < cs.length; i++) {
      var g = group(orig[i]), txt = '';
      if (!g || done.indexOf(g) < 0) { txt = ' ' + wrap(orig[i]) + ' '; if (g) done.push(g); }
      cs[i].parentNode.replaceChild(document.createTextNode(txt), cs[i]);
    }
    return copy.textContent;
  }
  function clean(t){ return String(t || '').replace(/\\s+/g, ' ').trim(); }
  function blockText(n){
    var b = n && n.closest ? n.closest(BLOCK) : null; if (!b) return '';
    var t = swap([].slice.call(b.querySelectorAll('mjx-container')), b.cloneNode(true));
    return clean(t == null ? b.textContent : t).slice(0, 1500);
  }
  function selected(){
    var s = window.getSelection(); if (!s || !s.rangeCount || s.isCollapsed) return null;
    var r = s.getRangeAt(0), all = [].slice.call(document.querySelectorAll('mjx-container'));
    var orig = all.filter(function(c){ try { return r.intersectsNode(c); } catch (e) { return false; } });
    var t = orig.length ? swap(orig, r.cloneContents()) : null;
    t = clean(t == null ? String(s) : t);
    if (t.length < 3) return null;
    var n = r.startContainer.nodeType === 1 ? r.startContainer : r.startContainer.parentElement;
    if (!inNotes(n)) return null;
    return {text: t.slice(0, 1200), context: blockText(n)};
  }
  var on = null, tapped = null, timer = null;
  function mark(c){ if (on) on.classList.remove('nx-on'); on = c; if (c) c.classList.add('nx-on'); }
  var st = document.createElement('style');
  st.textContent = 'mjx-container{cursor:pointer}.nx-on{outline:2px solid #6366f1;outline-offset:2px;border-radius:4px;background:rgba(99,102,241,.14)}';
  document.head.appendChild(st);
  document.addEventListener('click', function(e){
    var c = e.target && e.target.closest ? e.target.closest('mjx-container') : null;
    if (!c || !inNotes(c)) { if (tapped) { tapped = null; mark(null); SEND(null); } return; }
    try { window.getSelection().removeAllRanges(); } catch (er) {}
    mark(group(c) || c);
    tapped = {text: wrap(c).slice(0, 1200), context: blockText(c)};
    SEND(tapped);
  });
  document.addEventListener('selectionchange', function(){
    clearTimeout(timer);
    timer = setTimeout(function(){
      var p = selected();
      if (p) { tapped = null; mark(null); SEND(p); }
      else if (!tapped) SEND(null);
    }, 300);
  });
};
noteSelect(function(n){return !!n},function(p){var k=p?p.text:'';if(k===window.__nxLast)return;window.__nxLast=k;window.ReactNativeWebView&&ReactNativeWebView.postMessage(JSON.stringify({type:'sel',text:k,context:p?p.context:''}))});</script>`;
