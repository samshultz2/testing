/* "Add a picture or diagram" under a text box (an explanation or a model
 * answer). The picture is uploaded, and its marker [img: url] goes into the
 * text where the cursor was (or at the end), on a line of its own; students
 * see the picture there.
 *
 *   PicMarker.attach(textarea, upload)
 *   upload(file, done): send the file, then done(url) or done(null, error)
 */
(function () {
  'use strict';
  var MAX = 10 * 1024 * 1024;

  // Parts of a theory answer: "(a)" at the start of a line or after [br],
  // or bold "[b](a)[/b]" (the AI's layout). Same rules as utils/mathtext.py.
  var PART = /(?:^|\n|\[br\]|\[b\])[ \t]*\(([a-h])\)/gi;
  var TAIL = /\[b\](?:How to score full marks|Common mistakes to avoid|Examiner's tip)|\(Model answer written by AI/;
  function parts(text) {
    var marks = [], m; PART.lastIndex = 0;
    while ((m = PART.exec(text))) { marks.push([m[1].toLowerCase(), m.index]); if (m[0] === '') PART.lastIndex++; }
    var out = [], seen = {};
    marks.forEach(function (x, k) {
      var end = k + 1 < marks.length ? marks[k + 1][1] : text.length;
      var t = text.slice(x[1] + 1, end).search(TAIL);
      if (!seen[x[0]]) { seen[x[0]] = 1; out.push({ label: x[0], start: x[1], end: t >= 0 ? x[1] + 1 + t : end }); }
    });
    return out;
  }
  function inPart(text, label, piece) {
    var sep = text.indexOf('[br]') >= 0 && text.indexOf('\n') < 0 ? '[br]' : '\n';
    var p = parts(text).filter(function (x) { return x.label === label; })[0];
    if (!p) return text + (!text || /(\[\/ul\]|\[\/ol\]|\n)$/.test(text) ? '' : sep) + piece;
    var before = text.slice(0, p.end).replace(/\s+$/, ''), rest = text.slice(p.end).replace(/^[ \t]+/, '');
    while (/\[br\]$/.test(before)) before = before.slice(0, -4);
    return before + (/\[\/(ul|ol)\]$/.test(before) ? '' : sep) + piece + (!rest || /^(\[br\]|\n)/.test(rest) ? rest : sep + rest);
  }
  function value(field) { return field.mrEditor && window.MathRich ? window.MathRich.serialize(field) : field.value; }
  function setValue(field, v) {
    field.value = v;
    if (field.mrEditor && window.MathRich) window.MathRich.refresh(field);
    field.dispatchEvent(new Event('input', { bubbles: true }));
  }

  // Where the cursor is in the visual editor, as a place in the saved text:
  // drop a marker at the remembered cursor, read the text, take it out again.
  function visualCaret(field) {
    var ed = field.mrEditor, r = field._pmRange || ed._mrRange;
    if (!ed || !window.MathRich || !r || !ed.contains(r.startContainer)) return -1;
    var tok = '\uE000pm\uE000', t = document.createTextNode(tok), rr = r.cloneRange();
    rr.collapse(true);
    try { rr.insertNode(t); } catch (e) { return -1; }
    var s = window.MathRich.serialize(field);
    t.parentNode.removeChild(t);
    return s.indexOf(tok);
  }
  // The cursor's place in the text (-1 when the box was never clicked).
  function caretAt(field) {
    if (field.mrEditor) return visualCaret(field);
    return typeof field._pmCaret === 'number' ? field._pmCaret : -1;
  }

  // Never inside maths or a LaTeX block (\( … \), \[ … \], $…$, a table,
  // align …): a picture there breaks the formula. Move ``at`` to just after it.
  var LATEX_SPAN = /\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]+?\$\$|\$[^$\n]+?\$|\\begin\{([a-zA-Z*]+)\}[\s\S]*?\\end\{\1\}/g;
  function outsideLatex(v, at) {
    var m, moved = true;
    while (moved) {
      moved = false;
      LATEX_SPAN.lastIndex = 0;
      while ((m = LATEX_SPAN.exec(v))) {
        var end = m.index + m[0].length;
        if (at > m.index && at < end) { at = end; moved = true; break; }
        if (m.index >= at) break;
      }
    }
    return at;
  }

  /** Put the picture in part ``label`` ('a', 'b' …), else at ``at`` (where
   *  the cursor was), else at the end. */
  function put(field, url, label, at) {
    var mark = '[img: ' + url + ']', v = value(field);
    if (label) return setValue(field, inPart(v, label, mark));
    at = typeof at === 'number' && at >= 0 ? outsideLatex(v, Math.min(at, v.length)) : v.length;
    var before = v.slice(0, at), after = v.slice(at);
    setValue(field, before + (before && !/\n$/.test(before) ? '\n' : '') + mark + (after && !/^\n/.test(after) ? '\n' : '') + after);
  }

  function attach(field, upload) {
    if (!field || field._picMarker) return;
    field._picMarker = true;
    var wrap = document.createElement('div');
    wrap.className = 'pm-row';
    wrap.style.cssText = 'display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:6px';
    var input = document.createElement('input');
    input.type = 'file'; input.accept = 'image/png,image/jpeg,image/gif,image/webp'; input.hidden = true;
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'pm-btn';
    btn.style.cssText = 'border:1px dashed #94a3b8;background:transparent;color:inherit;border-radius:10px;padding:6px 12px;font:inherit;font-size:.85rem;cursor:pointer';
    btn.textContent = '\uD83D\uDDBC\uFE0F Add a picture or diagram';
    var note = document.createElement('small');
    note.style.cssText = 'opacity:.75';
    note.textContent = 'Tap where the picture should go first, then add it. Its [img: …] line shows where it sits.';
    ['keyup', 'click', 'select', 'blur'].forEach(function (e) { field.addEventListener(e, function () { field._pmCaret = field.selectionStart; }); });
    // the visual editor: remember the cursor whenever it moves inside the box
    document.addEventListener('selectionchange', function () {
      var ed = field.mrEditor, sel = window.getSelection();
      if (!ed || !sel || !sel.rangeCount) return;
      var r = sel.getRangeAt(0), n = r.startContainer;
      if (!ed.contains(n) || (n.nodeType === 1 ? n : n.parentNode).closest('.mr-chip')) return;
      field._pmRange = r.cloneRange();
    });
    var caret = -1;
    var choose = document.createElement('div');
    choose.style.cssText = 'display:none;width:100%;gap:6px;flex-wrap:wrap;align-items:center';
    function ask(url) {
      // the cursor was placed in the box: the picture goes exactly there
      if (caret >= 0) { put(field, url, '', caret); note.textContent = 'Picture added where the cursor was. Save to keep it.'; return; }
      var ps = parts(value(field));
      if (!ps.length) { put(field, url); note.textContent = 'Picture added at the end. Save to keep it.'; return; }
      choose.innerHTML = '';
      var lab = document.createElement('span'); lab.textContent = 'Put the picture in:'; lab.style.fontWeight = '600'; choose.appendChild(lab);
      ps.map(function (p) { return ['(' + p.label + ')', p.label]; }).concat([['At the end', '']]).forEach(function (x) {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = x[0];
        b.style.cssText = 'border:1px solid #6366f1;color:#4f46e5;background:transparent;border-radius:999px;padding:4px 12px;font:inherit;font-size:.85rem;cursor:pointer';
        b.addEventListener('click', function () {
          put(field, url, x[1]); choose.style.display = 'none';
          note.textContent = 'Picture added' + (x[1] ? ' to part (' + x[1] + ')' : '') + '. Save to keep it.';
        });
        choose.appendChild(b);
      });
      choose.style.display = 'flex';
      note.textContent = 'Which part is this picture for?';
    }
    // read the cursor now: choosing a file takes the focus away
    btn.addEventListener('pointerdown', function () { caret = caretAt(field); });
    btn.addEventListener('click', function () { if (caret < 0) caret = caretAt(field); input.click(); });
    input.addEventListener('change', function () {
      var f = input.files && input.files[0];
      input.value = '';
      if (!f) return;
      if (f.size > MAX) { note.textContent = 'That picture is over 10 MB. Choose a smaller one.'; return; }
      btn.disabled = true; var label = btn.textContent; btn.textContent = 'Uploading…';
      upload(f, function (url, err) {
        btn.disabled = false; btn.textContent = label;
        if (url) ask(url);
        else note.textContent = err || 'Could not upload the picture.';
      });
    });
    wrap.appendChild(btn); wrap.appendChild(note); wrap.appendChild(choose); wrap.appendChild(input);
    var after = field.mrEditor || field;
    var help = after.nextElementSibling && after.nextElementSibling.classList.contains('mx-help') ? after.nextElementSibling : null;
    (help || after).insertAdjacentElement('afterend', wrap);
  }

  /** Upload through the website (signed-in staff). */
  function siteUpload(url) {
    return function (file, done) {
      var fd = new FormData(); fd.append('image', file);
      var meta = document.querySelector('meta[name=csrf-token]');
      fetch(url, { method: 'POST', body: fd, credentials: 'same-origin',
        headers: { 'X-CSRFToken': meta ? meta.content : '', 'X-Requested-With': 'fetch', Accept: 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (d) { d && d.ok ? done(d.url) : done(null, d && d.error); })
        .catch(function () { done(null, 'No connection. Try again.'); });
    };
  }

  window.PicMarker = { attach: attach, siteUpload: siteUpload, put: put, parts: parts };
})();
