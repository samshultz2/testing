/* Study pages: keep the back key short.
 *
 * Moving around the study area (steps -> round -> steps -> round ...) used to
 * open a new page every time, so the phone's back key had to walk back
 * through every round before it reached the study page.
 *
 * This keeps a list of the study pages open in this tab (sessionStorage, page
 * paths only). Links marked
 *   data-nav="back"     jump back to that page if it is already in the tab's
 *                       history (and refresh it), otherwise open it in place
 *                       of the current page;
 *   data-nav="replace"  open in place of the current page (for "try again",
 *                       and notes -> steps, so back from the steps goes
 *                       straight to the study page).
 * A page with <meta name="sn-fresh"> reloads whenever it is shown again by
 * the back key, so its progress is never out of date.
 */
(function () {
  var K = 'sn-stack', ss;
  try { ss = window.sessionStorage; ss.setItem('sn-t', '1'); ss.removeItem('sn-t'); } catch (e) { return; }
  function key(u) { var a = new URL(u, location.href); return a.pathname + a.search; }
  function get() { try { return JSON.parse(ss.getItem(K)) || []; } catch (e) { return []; } }
  function put(s) { try { ss.setItem(K, JSON.stringify(s.slice(-60))); } catch (e) {} }
  function upTo(s, here) { var i = s.lastIndexOf(here); if (i >= 0) return s.slice(0, i + 1); s.push(here); return s; }

  var here = key(location.href), s = get();
  var nt = ((performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {}).type;
  var replaced = ss.getItem('sn-rep') === '1'; ss.removeItem('sn-rep');
  var ref = '';
  try { if (document.referrer && new URL(document.referrer).origin === location.origin) ref = key(document.referrer); } catch (e) {}

  if (nt === 'back_forward' || nt === 'reload') s = upTo(s, here);
  else {
    if (!s.length || s[s.length - 1] !== ref) s = [];   // came from outside the study pages: start afresh
    else if (replaced) s.pop();
    s.push(here);
  }
  put(s);

  function go(href, mode) {
    var t = key(href), st = get(), i = st.lastIndexOf(t);
    if (mode === 'back' && i >= 0 && i < st.length - 1) {
      ss.setItem('sn-fresh', '1');
      history.go(i - (st.length - 1));
      return;
    }
    ss.setItem('sn-rep', '1');
    location.replace(href);
  }

  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-nav]') : null;
    if (!a || e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    go(a.href, a.getAttribute('data-nav'));
  });

  // A page shown again from the back/forward cache: fix the list, and refresh
  // it when we jumped back on purpose (so step progress is up to date).
  var always = !!document.querySelector('meta[name="sn-fresh"]');   // pages that must never show old progress
  window.addEventListener('pageshow', function (e) {
    var fresh = ss.getItem('sn-fresh') === '1' || always;
    if (fresh) ss.removeItem('sn-fresh');
    if (e.persisted) {
      put(upTo(get(), key(location.href)));
      if (fresh) location.reload();
    } else if (fresh && nt === 'back_forward') {
      location.reload();
    }
  });
})();
