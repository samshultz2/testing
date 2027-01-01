// Made by scripts/build_note_select.py from static/js/quick_check.js: do not edit here.
// Quick check under each notes section: tap an option to mark it.
export const QUICK_CHECK_JS = `<script>/* Quick check under each notes section (utils/quick_check.py): tap an option,
   (also the ✕ that removes a saved "Explain this" answer, utils/note_saved.py)
   it turns green or red, the right answer and its explanation show, and the
   card shows "2 of 3 right" when all are done. Source for
   mobile/src/components/quickCheckJs.ts too: after changing this file run
   python scripts/build_note_select.py  */
(function () {
  if (window.__qcOn) return;
  window.__qcOn = true;
  document.addEventListener('click', function (e) {
    // ✕ on a saved "Explain this" answer: remove it from their notes
    var x = e.target && e.target.closest ? e.target.closest('[data-unsave]') : null;
    if (x) {
      e.preventDefault();
      var id = Number(x.getAttribute('data-unsave')), box = x.closest('.tn-saved');
      if (window.ReactNativeWebView) window.ReactNativeWebView.postMessage(JSON.stringify({type: 'unsave', id: id}));
      else if (window.__unsaveUrl) {
        try { fetch(window.__unsaveUrl, {method: 'POST', credentials: 'same-origin', headers: {'Content-Type': 'application/json',
          'X-CSRFToken': (document.querySelector('meta[name=csrf-token]') || {}).content}, body: JSON.stringify({id: id})}); } catch (er) {}
      }
      if (box) box.remove();
      return;
    }
    var b = e.target && e.target.closest ? e.target.closest('.tn-qo') : null;
    if (!b) return;
    var q = b.closest('.tn-qq');
    if (!q || q.classList.contains('done')) return;
    e.preventDefault();
    var right = q.getAttribute('data-right'), ok = b.getAttribute('data-l') === right;
    q.classList.add('done');
    q.setAttribute('data-ok', ok ? '1' : '0');
    b.classList.add(ok ? 'ok' : 'bad');
    if (!ok) { var r = q.querySelector('.tn-qo[data-l="' + right + '"]'); if (r) r.classList.add('ok'); }
    var w = q.querySelector('.tn-qw'); if (w) w.hidden = false;
    var card = q.closest('.tn-qc'), all = card.querySelectorAll('.tn-qq'), done = card.querySelectorAll('.tn-qq.done');
    if (all.length === done.length) {
      var n = card.querySelectorAll('.tn-qq[data-ok="1"]').length, s = card.querySelector('.tn-qc-score');
      if (s) { s.textContent = n + ' of ' + all.length + ' right' + (n === all.length ? ' 🎉' : ' — read the section above again'); s.hidden = false; }
    }
    if (window.renderMath && w) window.renderMath(w);
  }, true);
})();
</script>`;
