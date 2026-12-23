/* Highlights and notes on a novel chapter, for exam revision. Shared by the
   website reader and the student app (mobile/src/components/novelMarksJs.ts is
   generated from this file: run `python3 scripts/sync_novel_marks.py`).

   NovelMarks.init({root, marks, chapter, view, colors, save, remove, define, saveWord})
     save(mark, done)   -> done(savedMark) or done(null, 'error text')
     remove(id, done)   -> done(true / false)
     define({word, sentence, chapter}, done) -> done({meaning, saved, note, pending}) or done(null, 'error text')   (optional)
     saveWord({word, meaning, chapter}, done) -> done(true) or done(false, 'error text')     (optional)
   Selecting a single word offers "Meaning" when define is given (or bridge).
   or {bridge: true} to talk to the app (postMessage; the app answers with
   NovelMarks.reply(req, result)).

   Plain ES5: it runs on old Android WebViews. */
(function (w) {
  'use strict';
  var d = w.document;
  var CSS = '' +
    'mark.nm{color:inherit;border-radius:3px;padding:0 1px;cursor:pointer;-webkit-box-decoration-break:clone;box-decoration-break:clone}' +
    'mark.nm-key{background:rgba(250,204,21,.45)}mark.nm-quote{background:rgba(74,222,128,.4)}' +
    'mark.nm-char{background:rgba(96,165,250,.4)}mark.nm-theme{background:rgba(244,114,182,.4)}' +
    'mark.nm.nm-noted{border-bottom:2px dotted rgba(0,0,0,.45)}' +
    'mark.nm.nm-flash{outline:3px solid #6366f1;outline-offset:1px}' +
    '.nm-bar,.nm-sheet{position:fixed;left:0;right:0;bottom:0;z-index:60;background:#fff;color:#0f172a;box-shadow:0 -8px 30px rgba(15,23,42,.18);' +
    'border-radius:18px 18px 0 0;padding:10px 12px calc(10px + env(safe-area-inset-bottom));font:15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}' +
    '.nm-bar{display:flex;gap:6px;align-items:center;overflow-x:auto}' +
    '.nm-bar button,.nm-sheet button{font:inherit;border:0;border-radius:12px;min-height:44px;padding:0 12px;cursor:pointer;display:inline-flex;align-items:center;gap:6px;white-space:nowrap}' +
    '.nm-dot{width:16px;height:16px;border-radius:50%;display:inline-block;flex:none}' +
    '.nm-d-key{background:#facc15}.nm-d-quote{background:#4ade80}.nm-d-char{background:#60a5fa}.nm-d-theme{background:#f472b6}' +
    '.nm-c{background:#f1f5f9;color:#0f172a;font-weight:600;font-size:13px}' +
    '.nm-x{background:transparent;color:#64748b;margin-left:auto}' +
    '.nm-sheet{max-height:80vh;overflow:auto}' +
    '.nm-sheet h4{margin:2px 0 8px;font-size:15px}' +
    '.nm-sheet blockquote{margin:0 0 10px;padding:8px 10px;border-left:4px solid #e2e8f0;background:#f8fafc;border-radius:8px;font-style:italic;max-height:7.5em;overflow:hidden}' +
    '.nm-sheet textarea{width:100%;box-sizing:border-box;min-height:84px;border:1.5px solid #e2e8f0;border-radius:12px;padding:10px;font:inherit;resize:vertical}' +
    '.nm-row{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0}' +
    '.nm-c.on{outline:2px solid #4f46e5;background:#eef2ff}' +
    '.nm-go{background:#4f46e5!important;color:#fff!important;font-weight:700}' +
    '.nm-del{background:#fef2f2!important;color:#b91c1c!important}' +
    '.nm-list{list-style:none;margin:0;padding:0}.nm-list li{padding:10px 0;border-top:1px solid #f1f5f9;cursor:pointer}' +
    '.nm-list q{display:block;font-style:italic}.nm-list small{display:flex;gap:6px;align-items:center;color:#64748b;font-size:12px;margin-bottom:3px}' +
    '.nm-list .nm-n{display:block;margin-top:3px;color:#334155}' +
    '.nm-empty{color:#64748b;margin:6px 0 10px}' +
    '.nm-tip{color:#64748b;font-size:13px;margin:0 0 8px}' +
    '.nm-err{color:#b91c1c;font-size:13px;margin:6px 0 0}' +
    '.nm-mean{background:#eef2ff;color:#3730a3;font-weight:700;font-size:13px}' +
    '.nm-word{font-size:20px;font-weight:800;margin:2px 0 6px}.nm-def{margin:0 0 10px;font-size:16px;line-height:1.5}';

  function el(tag, cls, text) {
    var e = d.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function norm(s) { return String(s || '').replace(/\s+/g, ' ').trim(); }

  var S = {cfg: null, marks: [], bar: null, sheet: null, range: null, pend: {}, seq: 0};

  // ---- text <-> offsets ----------------------------------------------------
  function textNodes() {
    var out = [], tw = d.createTreeWalker(S.cfg.root, 4, null, false), n, pos = 0;
    while ((n = tw.nextNode())) { out.push({n: n, s: pos}); pos += n.data.length; }
    return out;
  }
  // The root's text with whitespace runs collapsed, and for each character of
  // it the index in the raw text.
  function normText(nodes) {
    var raw = '', i, map = [], out = '', sp = true;
    for (i = 0; i < nodes.length; i++) raw += nodes[i].n.data;
    for (i = 0; i < raw.length; i++) {
      var c = raw.charAt(i);
      if (/\s/.test(c)) { if (!sp) { out += ' '; map.push(i); sp = true; } }
      else { out += c; map.push(i); sp = false; }
    }
    return {raw: raw, text: out, map: map};
  }
  function rawOffset(container, offset) {
    var r = d.createRange();
    r.setStart(S.cfg.root, 0);
    r.setEnd(container, offset);
    return r.toString().length;
  }
  function normIndex(nt, raw) {          // first normalised index at or after a raw index
    for (var i = 0; i < nt.map.length; i++) if (nt.map[i] >= raw) return i;
    return nt.map.length;
  }
  function find(nt, m) {
    var q = norm(m.quote), at = -1, i = nt.text.indexOf(q), pre = norm(m.prefix);
    if (!q) return null;
    while (i >= 0) {
      if (at < 0) at = i;
      if (pre && norm(nt.text.slice(Math.max(0, i - pre.length - 2), i)).slice(-pre.length) === pre) { at = i; break; }
      i = nt.text.indexOf(q, i + 1);
    }
    if (at < 0) return null;
    return {a: nt.map[at], b: nt.map[at + q.length - 1] + 1};
  }

  // ---- drawing ---------------------------------------------------------------
  function wrap(a, b, m) {
    var nodes = textNodes(), first = null;
    for (var i = 0; i < nodes.length; i++) {
      var t = nodes[i], s = t.s, e = s + t.n.data.length;
      if (e <= a || s >= b) continue;
      var p = t.n.parentNode;
      if (!p || /^(UL|OL|TABLE|TBODY|TR)$/.test(p.nodeName) || !/\S/.test(t.n.data)) continue;
      var node = t.n, from = Math.max(a, s) - s, to = Math.min(b, e) - s;
      if (to < node.data.length) node.splitText(to);
      if (from > 0) node = node.splitText(from);
      var mk = el('mark', 'nm nm-' + m.color + (m.note ? ' nm-noted' : ''));
      mk.setAttribute('data-nm', m.id);
      mk.title = (S.cfg.colors[m.color] || '') + (m.note ? ': ' + m.note : '');
      node.parentNode.insertBefore(mk, node);
      mk.appendChild(node);
      if (!first) first = mk;
    }
    return first;
  }
  function unwrap(id) {
    var ms = S.cfg.root.querySelectorAll('mark.nm[data-nm="' + id + '"]');
    for (var i = 0; i < ms.length; i++) {
      var mk = ms[i], p = mk.parentNode;
      while (mk.firstChild) p.insertBefore(mk.firstChild, mk);
      p.removeChild(mk);
      p.normalize();
    }
  }
  function restyle(m) {
    var ms = S.cfg.root.querySelectorAll('mark.nm[data-nm="' + m.id + '"]');
    for (var i = 0; i < ms.length; i++) {
      ms[i].className = 'nm nm-' + m.color + (m.note ? ' nm-noted' : '');
      ms[i].title = (S.cfg.colors[m.color] || '') + (m.note ? ': ' + m.note : '');
    }
  }
  function drawAll() {
    var nt = normText(textNodes());
    for (var i = 0; i < S.marks.length; i++) {
      var m = S.marks[i], at = find(nt, m);
      if (at) { m._found = true; wrap(at.a, at.b, m); nt = normText(textNodes()); }
      else m._found = false;
    }
  }
  function byId(id) {
    for (var i = 0; i < S.marks.length; i++) if (String(S.marks[i].id) === String(id)) return S.marks[i];
    return null;
  }

  // ---- talking to the app (phone WebView, or the frame in the web build) --------
  function send(m) {
    if (typeof w.post === 'function') { w.post(m); return; }
    if (w.ReactNativeWebView) w.ReactNativeWebView.postMessage(JSON.stringify(m));
    else if (w.parent !== w) w.parent.postMessage(JSON.stringify(m), '*');
  }

  // ---- talking to the school ---------------------------------------------------
  function call(op, data, done) {
    if (S.cfg.bridge) {
      var req = ++S.seq;
      S.pend[req] = done;
      send({type: 'nm', op: op, req: req, data: data});
      return;
    }
    if (op === 'save') S.cfg.save(data, done);
    else if (op === 'remove') S.cfg.remove(data, done);
    else if (op === 'define') S.cfg.define(data, done);
    else if (op === 'word') S.cfg.saveWord(data, done);
  }

  // ---- the bar shown over a selection ---------------------------------------
  function closeAll() {
    if (S.bar) { S.bar.parentNode && S.bar.parentNode.removeChild(S.bar); S.bar = null; }
    if (S.sheet) { S.sheet.parentNode && S.sheet.parentNode.removeChild(S.sheet); S.sheet = null; }
  }
  function keep(e) { e.preventDefault(); }       // tapping the bar must not drop the selection
  function selection() {
    var sel = w.getSelection && w.getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    var r = sel.getRangeAt(0);
    if (!S.cfg.root.contains(r.commonAncestorContainer)) return null;
    if (norm(r.toString()).length < 2) return null;
    return r;
  }
  function showBar() {
    if (S.sheet) return;
    var r = selection();
    if (!r) { if (S.bar) { S.bar.parentNode.removeChild(S.bar); S.bar = null; } return; }
    S.range = r.cloneRange();
    if (S.bar) return;
    var bar = S.bar = el('div', 'nm-bar');
    bar.setAttribute('role', 'toolbar');
    bar.setAttribute('aria-label', 'Highlight');
    var word = norm(r.toString());
    if ((S.cfg.bridge || S.cfg.define) && /^[A-Za-z][A-Za-z'\u2019-]{1,29}$/.test(word)) {
      var mb = el('button', 'nm-c nm-mean', '\ud83d\udcd6 Meaning');
      mb.type = 'button';
      mb.addEventListener('mousedown', keep);
      mb.addEventListener('click', function () { define(word, r); });
      bar.appendChild(mb);
    }
    Object.keys(S.cfg.colors).forEach(function (c) {
      var b = el('button', 'nm-c');
      b.type = 'button';
      b.appendChild(el('span', 'nm-dot nm-d-' + c));
      b.appendChild(d.createTextNode(S.cfg.colors[c]));
      b.addEventListener('mousedown', keep);
      b.addEventListener('click', function () { addMark(c, false); });
      bar.appendChild(b);
    });
    var n = el('button', 'nm-c', '+ Note');
    n.type = 'button';
    n.addEventListener('mousedown', keep);
    n.addEventListener('click', function () { addMark('key', true); });
    bar.appendChild(n);
    var x = el('button', 'nm-x', '✕');
    x.type = 'button';
    x.setAttribute('aria-label', 'Close');
    x.addEventListener('click', function () { try { w.getSelection().removeAllRanges(); } catch (e) {} closeAll(); });
    bar.appendChild(x);
    d.body.appendChild(bar);
  }
  function addMark(color, withNote) {
    var r = S.range;
    if (!r) return;
    var a = rawOffset(r.startContainer, r.startOffset), b = rawOffset(r.endContainer, r.endOffset);
    var nt = normText(textNodes()), na = normIndex(nt, a), nb = normIndex(nt, b);
    var quote = nt.text.slice(na, nb).trim();
    if (quote.length < 2) return;
    if (quote.length > 600) quote = quote.slice(0, 600);
    var mark = {chapter: S.cfg.chapter, view: S.cfg.view, quote: quote,
                prefix: nt.text.slice(Math.max(0, na - 40), na), color: color, note: ''};
    try { w.getSelection().removeAllRanges(); } catch (e) {}
    closeAll();
    call('save', mark, function (saved, err) {
      if (!saved) { toast(err || 'Could not save the highlight.'); return; }
      S.marks.push(saved);
      var at = find(normText(textNodes()), saved);
      if (at) { saved._found = true; wrap(at.a, at.b, saved); }
      if (withNote) openSheet(saved, true);
    });
  }

  // ---- a word's meaning (in the sense used in this sentence) ---------------------
  function define(word, r) {
    var blk = r.startContainer;
    while (blk && blk !== S.cfg.root && !/^(P|LI|BLOCKQUOTE|H3|H4)$/.test(blk.nodeName || '')) blk = blk.parentNode;
    var sentence = norm(blk && blk !== S.cfg.root ? blk.textContent : '').slice(0, 400);
    word = word.replace(/[\u2019']s$/, '');
    try { w.getSelection().removeAllRanges(); } catch (e) {}
    closeAll();
    var sh = S.sheet = el('div', 'nm-sheet');
    sh.setAttribute('role', 'dialog');
    sh.setAttribute('aria-label', 'Meaning of ' + word);
    sh.appendChild(el('div', 'nm-word', word));
    var p = el('p', 'nm-def', 'Looking it up\u2026');
    sh.appendChild(p);
    var row = el('div', 'nm-row');
    var close = el('button', 'nm-c', 'Close');
    close.type = 'button';
    close.addEventListener('click', closeAll);
    row.appendChild(close);
    sh.appendChild(row);
    d.body.appendChild(sh);
    call('define', {word: word, sentence: sentence, chapter: S.cfg.chapter}, function (res, err) {
      if (S.sheet !== sh) return;
      if (!res || (!res.meaning && !res.pending)) { p.textContent = err || 'Could not find the meaning. Try again.'; return; }
      p.textContent = res.meaning || '';
      if (res.note) sh.insertBefore(el('p', 'nm-tip', res.note), row);
      if (res.saved) { row.insertBefore(el('span', 'nm-tip', '\u2713 In My words'), close); return; }
      var save = el('button', 'nm-go', res.meaning ? '+ Save to My words' : '+ Save, meaning to follow');
      save.type = 'button';
      save.addEventListener('click', function () {
        save.disabled = true;
        call('word', {word: word, meaning: res.meaning || '', chapter: S.cfg.chapter}, function (ok, e) {
          if (ok) { save.textContent = '\u2713 Saved'; } else { save.disabled = false; toast(e || 'Could not save the word.'); }
        });
      });
      row.insertBefore(save, close);
    });
  }

  // ---- a highlight's sheet: colour, note, remove --------------------------------
  function openSheet(m, focusNote) {
    closeAll();
    var sh = S.sheet = el('div', 'nm-sheet');
    sh.setAttribute('role', 'dialog');
    sh.setAttribute('aria-label', 'Highlight');
    sh.appendChild(el('blockquote', null, m.quote));
    var row = el('div', 'nm-row'), pick = m.color;
    Object.keys(S.cfg.colors).forEach(function (c) {
      var b = el('button', 'nm-c' + (c === pick ? ' on' : ''));
      b.type = 'button';
      b.appendChild(el('span', 'nm-dot nm-d-' + c));
      b.appendChild(d.createTextNode(S.cfg.colors[c]));
      b.addEventListener('click', function () {
        pick = c;
        var all = row.querySelectorAll('.nm-c');
        for (var i = 0; i < all.length; i++) all[i].className = 'nm-c';
        b.className = 'nm-c on';
      });
      row.appendChild(b);
    });
    sh.appendChild(row);
    var ta = el('textarea');
    ta.placeholder = 'Note for the exam (why it matters, who said it, what it shows)…';
    ta.maxLength = 1000;
    ta.value = m.note || '';
    sh.appendChild(ta);
    var err = el('p', 'nm-err');
    var acts = el('div', 'nm-row');
    var save = el('button', 'nm-go', 'Save');
    save.type = 'button';
    save.addEventListener('click', function () {
      save.disabled = true;
      call('save', {id: m.id, color: pick, note: ta.value}, function (saved, e) {
        save.disabled = false;
        if (!saved) { err.textContent = e || 'Could not save.'; return; }
        m.color = saved.color; m.note = saved.note;
        restyle(m);
        closeAll();
      });
    });
    var del = el('button', 'nm-del', 'Remove highlight');
    del.type = 'button';
    del.addEventListener('click', function () {
      call('remove', m.id, function (ok) {
        if (!ok) { err.textContent = 'Could not remove it.'; return; }
        unwrap(m.id);
        S.marks = S.marks.filter(function (x) { return x !== m; });
        closeAll();
      });
    });
    var close = el('button', 'nm-c', 'Close');
    close.type = 'button';
    close.addEventListener('click', closeAll);
    acts.appendChild(save); acts.appendChild(del); acts.appendChild(close);
    sh.appendChild(acts);
    sh.appendChild(err);
    d.body.appendChild(sh);
    if (focusNote) ta.focus();
  }

  // ---- the list of this chapter's highlights --------------------------------------
  function openList() {
    closeAll();
    var sh = S.sheet = el('div', 'nm-sheet');
    sh.setAttribute('role', 'dialog');
    sh.setAttribute('aria-label', 'My highlights');
    var mine = S.marks.filter(function (m) { return (m.view || 'full') === S.cfg.view; });
    sh.appendChild(el('h4', null, 'My highlights on this page (' + mine.length + ')'));
    if (!mine.length) {
      sh.appendChild(el('p', 'nm-empty', 'None yet. Select some text (press and hold on a phone), then pick a colour: '
        + Object.keys(S.cfg.colors).map(function (c) { return S.cfg.colors[c]; }).join(', ') + '. Add a note to say why it matters for the exam.'));
    } else {
      var ul = el('ul', 'nm-list');
      mine.forEach(function (m) {
        var li = el('li'), sm = el('small');
        sm.appendChild(el('span', 'nm-dot nm-d-' + m.color));
        sm.appendChild(d.createTextNode((S.cfg.colors[m.color] || '') + (m._found === false ? ' · text changed since' : '')));
        li.appendChild(sm);
        li.appendChild(el('q', null, m.quote));
        if (m.note) li.appendChild(el('span', 'nm-n', m.note));
        li.addEventListener('click', function () { closeAll(); jump(m.id); });
        ul.appendChild(li);
      });
      sh.appendChild(ul);
    }
    var close = el('button', 'nm-c', 'Close');
    close.type = 'button';
    close.addEventListener('click', closeAll);
    var row = el('div', 'nm-row');
    row.appendChild(close);
    sh.appendChild(row);
    d.body.appendChild(sh);
  }
  function jump(id) {
    var mk = S.cfg.root.querySelector('mark.nm[data-nm="' + id + '"]');
    if (!mk) return;
    mk.scrollIntoView({block: 'center'});
    mk.className += ' nm-flash';
    setTimeout(function () { mk.className = mk.className.replace(' nm-flash', ''); }, 1600);
  }
  function toast(t) {
    var e = el('div', 'nm-bar', t);
    d.body.appendChild(e);
    setTimeout(function () { e.parentNode && e.parentNode.removeChild(e); }, 2600);
  }

  w.NovelMarks = {
    init: function (cfg) {
      S.cfg = cfg;
      S.marks = (cfg.marks || []).filter(function (m) { return (m.view || 'full') === cfg.view; });
      var st = el('style', null, CSS);
      d.head.appendChild(st);
      drawAll();
      d.addEventListener('selectionchange', function () { setTimeout(showBar, 0); });
      d.addEventListener('mouseup', function () { setTimeout(showBar, 0); });
      cfg.root.addEventListener('click', function (e) {
        var t = e.target;
        while (t && t !== cfg.root && !(t.nodeName === 'MARK' && t.getAttribute('data-nm'))) t = t.parentNode;
        if (!t || t === cfg.root || selection()) return;
        var m = byId(t.getAttribute('data-nm'));
        if (m) openSheet(m, false);
      });
      d.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(); });
      if (cfg.bridge) send({type: 'nm-ready'});
    },
    list: openList,
    jump: jump,
    count: function () { return S.marks.length; },
    reply: function (req, result, err) {
      var f = S.pend[req];
      delete S.pend[req];
      if (f) f(result, err);
    }
  };
})(window);
