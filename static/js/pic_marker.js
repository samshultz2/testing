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

  function put(field, url) {
    var mark = '[img: ' + url + ']';
    var R = window.MathRich;
    if (field.mrEditor && R) {                       // the visual formula editor holds the text
      var v = R.serialize(field);
      field.value = v + (v && !/\n$/.test(v) ? '\n' : '') + mark + '\n';
      R.refresh(field);
    } else {
      var v2 = field.value, at = typeof field.selectionStart === 'number' && document.activeElement === field ? field.selectionStart : v2.length;
      var before = v2.slice(0, at), after = v2.slice(at);
      var ins = (before && !/\n$/.test(before) ? '\n' : '') + mark + (after && !/^\n/.test(after) ? '\n' : '');
      field.value = before + ins + after;
    }
    field.dispatchEvent(new Event('input', { bubbles: true }));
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
    note.textContent = 'It shows where [img: …] sits in the text. Move that line to place it.';
    btn.addEventListener('click', function () { input.click(); });
    input.addEventListener('change', function () {
      var f = input.files && input.files[0];
      input.value = '';
      if (!f) return;
      if (f.size > MAX) { note.textContent = 'That picture is over 10 MB. Choose a smaller one.'; return; }
      btn.disabled = true; var label = btn.textContent; btn.textContent = 'Uploading…';
      upload(f, function (url, err) {
        btn.disabled = false; btn.textContent = label;
        if (url) { put(field, url); note.textContent = 'Picture added. Save to keep it.'; }
        else note.textContent = err || 'Could not upload the picture.';
      });
    });
    wrap.appendChild(btn); wrap.appendChild(note); wrap.appendChild(input);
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

  window.PicMarker = { attach: attach, siteUpload: siteUpload, put: put };
})();
