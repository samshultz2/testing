/* Study pages on a phone: an app bar and a bottom tab bar like the mobile app's
   (styles in study_native.css; on wider screens the website looks as before).
 *
 * - The website header becomes an app bar: a back button and the page's title.
 *   Back does what the page's own back link did (that link is then hidden, the
 *   app bar's button takes its place); with none, it goes back in the tab, or
 *   to the study home.
 * - A tab bar: Home, Revise, Plan, Progress, Settings. Pages where a student
 *   is answering or reading (a set, a paper, the novel) keep the whole screen.
 * - A thin bar at the top while the next page loads.
 */
(function () {
  var root = document.documentElement;
  var path = location.pathname.replace(/\/+$/, '');
  var at = path.indexOf('/study');
  if (at < 0) return;
  var base = path.slice(0, at) + '/study';
  var rest = path.slice(base.length);           // '' on the study home
  var NOTABS = [/^\/\d+\/go$/, /^\/daily$/, /^\/review$/, /^\/paper\/\d+$/, /^\/novel\/read\//, /^\/sprint$/];
  var TABS = [['', 'Home', 'fa-house'], ['/revise', 'Revise', 'fa-rotate'], ['/plan', 'Plan', 'fa-calendar-check'],
              ['/progress', 'Progress', 'fa-chart-line'], ['/settings', 'Settings', 'fa-gear']];

  function ready(fn) { if (document.readyState !== 'loading') fn(); else document.addEventListener('DOMContentLoaded', fn); }

  root.classList.add('sn-app');
  if (rest) root.classList.add('sn-inner');
  if (NOTABS.some(function (r) { return r.test(rest); })) root.classList.add('sn-notabs');

  ready(function () {
    var top = document.querySelector('.portal-top');
    if (top && rest) {
      // the page's own back link (hero arrow or app-style bar), if it has one
      var own = null;
      document.querySelectorAll('.p-hero a, .sa-bar a.ic-btn, a.ic-btn').forEach(function (a) {
        if (!own && a.querySelector('.fa-arrow-left, .fa-chevron-left')) own = a;
      });
      if (own) own.classList.add('sn-hidden-back');
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'sn-back'; b.setAttribute('aria-label', 'Back');
      b.innerHTML = '<i class="fas fa-arrow-left" aria-hidden="true"></i>';
      b.addEventListener('click', function () {
        if (own) { own.click(); return; }
        var same = false;
        try { same = document.referrer && new URL(document.referrer).origin === location.origin; } catch (e) {}
        if (same && history.length > 1) history.back(); else location.href = base;
      });
      var t = document.createElement('div');
      t.className = 'sn-title';
      t.textContent = (document.title || '').split(' · ')[0];
      top.insertBefore(t, top.firstChild);
      top.insertBefore(b, t);
    }
    if (top) {
      // a page with its own big title (a banner or title bar) shows it in the app bar only once
      // that title has scrolled away, like a native app's large title
      var big = rest && document.querySelector('.p-hero h1, .sa-bar h1');
      if (big) root.classList.add('sn-bigtitle');
      var onScroll = function () {
        top.classList.toggle('sn-scrolled', window.scrollY > 4);
        if (big) top.classList.toggle('sn-showtitle', big.getBoundingClientRect().bottom < top.getBoundingClientRect().bottom);
      };
      window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
    }

    var nav = document.createElement('nav');
    nav.className = 'sn-tabs'; nav.setAttribute('aria-label', 'Study');
    TABS.forEach(function (tb) {
      var a = document.createElement('a');
      a.href = base + tb[0];
      a.innerHTML = '<i class="fas ' + tb[2] + '" aria-hidden="true"></i><span>' + tb[1] + '</span>';
      if (rest === tb[0] || (!tb[0] && !TABS.some(function (o) { return o[0] && rest.indexOf(o[0]) === 0; }) && rest === '')) {
        a.setAttribute('aria-current', 'page');
      }
      nav.appendChild(a);
    });
    document.body.appendChild(nav);

    var bar = document.createElement('div');
    bar.className = 'sn-load'; bar.setAttribute('aria-hidden', 'true');
    document.body.appendChild(bar);
    document.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
      if (!a || a.target || a.hasAttribute('download') || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      var u; try { u = new URL(a.href, location.href); } catch (x) { return; }
      if (u.origin !== location.origin || (u.pathname === location.pathname && u.search === location.search)) return;
      setTimeout(function () { if (!e.defaultPrevented || a.hasAttribute('data-nav')) bar.classList.add('go'); }, 0);
    });
    window.addEventListener('pageshow', function () { bar.classList.remove('go'); });
  });
})();
