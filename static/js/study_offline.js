/* Offline study sets kept on the phone (localStorage), plus saving a new set
   while online: the questions, their pictures and the offline page itself are
   fetched once so the service worker keeps them. */
(function () {
  'use strict';
  var PKEY = 'sx-packs', MAX_PACKS = 8;

  function packs() { try { return JSON.parse(localStorage.getItem(PKEY) || '[]') || []; } catch (e) { return []; } }
  function store(list) {
    try { localStorage.setItem(PKEY, JSON.stringify(list.slice(0, MAX_PACKS))); return true; }
    catch (e) { return false; }                               // phone storage full
  }
  function esc(t) { var d = document.createElement('div'); d.textContent = t == null ? '' : t; return d.innerHTML; }

  // Fetch a page so the service worker stores it, and the CSS/JS it loads.
  function warm(pageUrl) {
    return fetch(pageUrl, {credentials: 'same-origin', headers: {'X-Requested-With': 'spa-nav'}})
      .then(function (r) { return r.text(); })
      .then(function (html) {
        var urls = [], re = /(?:src|href)="(\/static\/[^"]+)"/g, m;
        while ((m = re.exec(html))) urls.push(m[1].replace(/&amp;/g, '&'));
        return Promise.all(urls.map(function (u) { return fetch(u, {credentials: 'same-origin'}).catch(function () {}); }));
      }).catch(function () {});
  }

  // Save a set: packUrl returns {subject, items, ...}. Resolves with the pack.
  function save(packUrl, offlineUrl, label) {
    return fetch(packUrl, {credentials: 'same-origin', headers: {'Accept': 'application/json'}})
      .then(function (r) { if (!r.ok) throw r; return r.json(); })
      .then(function (p) {
        if (!p.items || !p.items.length) throw new Error('empty');
        var pack = {id: Date.now().toString(36), subject: p.subject, label: label || p.subject,
                    saved_at: new Date().toISOString(), items: p.items};
        var list = packs().filter(function (x) { return x.label !== pack.label; });
        list.unshift(pack);
        while (!store(list) && list.length > 1) list.pop();     // make room: drop the oldest
        var imgs = p.items.map(function (q) { return q.image; }).filter(Boolean);
        return Promise.all(imgs.map(function (u) { return fetch(u, {mode: 'no-cors'}).catch(function () {}); }))
          .then(function () { return warm(offlineUrl); })
          .then(function () { return pack; });
      });
  }

  function shuffle(a) { a = a.slice(); for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; } return a; }

  function home(cfg, csrf) {
    var list = document.getElementById('ofList'), qline = document.getElementById('ofQueue');
    var off = document.getElementById('sxOff');
    function net() { if (off) off.classList.toggle('on', navigator.onLine === false); }
    window.addEventListener('online', function () { net(); StudySession.flush(cfg.urls.sync, csrf, cfg.urls.fresh).then(queueLine); });
    window.addEventListener('offline', net); net();
    function queueLine() {
      var n = StudySession.queued();
      qline.hidden = !n; qline.className = 'of-status warn';
      qline.innerHTML = '<i class="fas fa-cloud-arrow-up"></i> ' + n + ' answer' + (n === 1 ? '' : 's') + ' waiting to be sent — they go when you\'re online.';
    }
    function draw() {
      var ps = packs();
      list.innerHTML = ps.length ? ps.map(function (p) {
        var d = new Date(p.saved_at);
        return '<div class="of-set"><span class="ic"><i class="fas fa-box-archive"></i></span><span class="tx"><b>' + esc(p.label) + '</b><small>'
          + p.items.length + ' questions · saved ' + (isNaN(d) ? '' : d.toLocaleDateString()) + '</small></span>'
          + '<button type="button" class="p-btn sm" data-run="' + esc(p.id) + '">Start</button>'
          + '<button type="button" class="del" data-del="' + esc(p.id) + '" aria-label="Remove this set"><i class="fas fa-trash"></i></button></div>';
      }).join('') : '<p class="of-empty">Nothing saved yet.</p>';
      queueLine();
    }
    list.addEventListener('click', function (e) {
      var t = e.target.closest('button'); if (!t) return;
      if (t.hasAttribute('data-del')) {
        if (!confirm('Remove this set from your phone?')) return;
        store(packs().filter(function (p) { return p.id !== t.getAttribute('data-del'); })); draw();
      } else if (t.hasAttribute('data-run')) {
        var p = packs().filter(function (x) { return x.id === t.getAttribute('data-run'); })[0];
        if (!p) return;
        document.getElementById('ofHome').hidden = true;
        document.getElementById('ofRun').hidden = false;
        document.getElementById('ofTitle').textContent = p.label;
        window.scrollTo(0, 0);
        StudySession.start({items: shuffle(p.items), mode: 'offline', urls: cfg.urls, csrf: csrf, ai: false, reasons: []});
      }
    });
    document.getElementById('ofBack').addEventListener('click', function () { location.reload(); });
    draw();
    StudySession.flush(cfg.urls.sync, csrf, cfg.urls.fresh).then(queueLine);
  }

  window.StudyOffline = {save: save, packs: packs, home: home};
})();
