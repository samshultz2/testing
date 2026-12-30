/* Practice paper sitting (the student's own full JAMB paper). Subject tabs,
   one question at a time, a question map (side panel on desktop, a sheet on
   phones), a countdown, answers saved as you go (kept on the phone when
   offline) and a submit sheet. */
(function () {
  'use strict';
  function start(cfg, csrf) {
    var SUBJ = cfg.paper, ans = cfg.answers || {}, flags = {}, first = {}, LKEY = 'sx-paper-' + cfg.id;
    var s = 0, k = 0, dirty = false, saving = false, ended = false, saveT = null;
    var times = {}, curQ = null, since = Date.now();      // seconds spent on each question
    var card = document.getElementById('pqCard'), tabs = document.getElementById('pqTabs');
    var savedEl = document.getElementById('pqSaved'), countEl = document.getElementById('pqCount');
    try { var local = JSON.parse(localStorage.getItem(LKEY) || 'null'); if (local) { Object.assign(ans, local.answers || {}); flags = local.flags || {}; first = local.first || {}; times = local.times || {}; if (local.answers && Object.keys(local.answers).length) dirty = true; } } catch (e) {}
    SUBJ.forEach(function (sub) {
      sub.flat = [];
      sub.groups.forEach(function (g) { g.questions.forEach(function (q) { sub.flat.push({q: q, passage: g.passage || null}); }); });
    });

    function esc(t) { var d = document.createElement('div'); d.textContent = t == null ? '' : t; return d.innerHTML; }
    function saver() { try { return localStorage.getItem('sx-saver') === '1'; } catch (e) { return false; } }
    function keep() { try { localStorage.setItem(LKEY, JSON.stringify({answers: ans, flags: flags, first: first, times: times})); } catch (e) {} }
    function clock() {                                    // add the time since the last look to the question on screen
      var now = Date.now();
      if (curQ && since) times[curQ] = (times[curQ] || 0) + Math.min(now - since, 600000) / 1000;
      since = document.visibilityState === 'hidden' ? null : now;
    }
    function timesOut() { var o = {}; Object.keys(times).forEach(function (q) { if (times[q] >= 1) o[q] = Math.round(times[q]); }); return o; }
    function answeredIn(sub) { return sub.flat.filter(function (x) { return ans[x.q.id]; }).length; }
    function totalAnswered() { return SUBJ.reduce(function (n, sub) { return n + answeredIn(sub); }, 0); }
    function totalQs() { return SUBJ.reduce(function (n, sub) { return n + sub.flat.length; }, 0); }
    function post(url, body, keepalive) {
      return fetch(url, {method: 'POST', credentials: 'same-origin', keepalive: !!keepalive,
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf, 'X-Requested-With': 'fetch'},
        body: JSON.stringify(body)}).then(function (r) { if (!r.ok) throw r; return r.json(); });
    }
    function setSaved(t) { savedEl.textContent = t; }
    function save(keepalive) {
      if (!dirty || saving || ended) return;
      saving = true; dirty = false; setSaved('Saving…');
      clock();
      post(cfg.save, {answers: ans, times: timesOut(), flags: flags, first: first}, keepalive).then(function (r) {
        saving = false; setSaved('Saved');
        if (r.submitted) location.reload();
      }).catch(function () { saving = false; dirty = true; setSaved(navigator.onLine === false ? 'Kept on this phone' : 'Not saved yet'); });
    }
    function soon() { dirty = true; keep(); setSaved('…'); clearTimeout(saveT); saveT = setTimeout(save, 1200); }

    function renderTabs() {
      tabs.innerHTML = SUBJ.map(function (sub, i) {
        return '<button type="button" class="pq-tab' + (i === s ? ' on' : '') + '" data-tab="' + i + '"><b>' + esc(sub.name) + '</b><small>' + answeredIn(sub) + ' of ' + sub.flat.length + '</small></button>';
      }).join('');
    }
    function grid(el) {                                    // the current subject's questions
      var sub = SUBJ[s];
      el.innerHTML = '<div class="pq-subhd">' + esc(sub.name) + ' · ' + answeredIn(sub) + ' of ' + sub.flat.length + '</div><div class="pq-grid">'
        + sub.flat.map(function (x, j) {
          var c = (ans[x.q.id] ? 'done' : '') + (flags[x.q.id] ? ' flag' : '') + (j === k ? ' cur' : '');
          return '<button type="button" class="' + c + '" data-go="' + s + ':' + j + '" aria-label="Question ' + (j + 1) + '">' + (j + 1) + '</button>';
        }).join('') + '</div>';
    }
    function render() {
      var sub = SUBJ[s], x = sub.flat[k], q = x.q, prev = sub.flat[k - 1];
      var h = '<div class="sx-meta"><span class="n">' + (k + 1) + ' / ' + sub.flat.length + '</span><span>' + esc(sub.name) + '</span>'
        + '<button type="button" class="sx-flag' + (flags[q.id] ? ' on' : '') + '" data-flag aria-pressed="' + (flags[q.id] ? 'true' : 'false') + '" title="Flag if you're unsure or want to come back" aria-label="Flag if you're unsure or want to come back" style="margin-left:auto"><i class="fas fa-flag"></i></button></div>';
      if (x.passage) h += '<details class="sx-pass"' + (!prev || !prev.passage || prev.passage.html !== x.passage.html ? ' open' : '') + '><summary><i class="fas fa-book-open"></i> ' + esc(x.passage.title || 'Passage') + '</summary><div>' + x.passage.html + '</div></details>';
      h += '<div class="sx-q">' + q.html + '</div>';
      if (q.image) h += saver() && !q._show ? '<button type="button" class="sx-tool" data-img><i class="fas fa-image"></i> Show picture</button>'
        : '<img class="sx-img" src="' + esc(q.image) + '" alt="Figure for this question" loading="lazy" referrerpolicy="no-referrer">';
      h += '<div class="sx-opts">' + q.options.map(function (o, n) {
        var letter = 'ABCDE'[n];
        return '<button type="button" class="sx-opt' + (ans[q.id] === o[0] ? ' sel' : '') + '" data-opt="' + o[0] + '" data-key="' + letter + '"><span class="l">' + letter + '</span><span>' + o[1] + '</span></button>';
      }).join('') + '</div>';
      card.innerHTML = h;
      countEl.textContent = totalAnswered() + '/' + totalQs() + ' answered';
      document.getElementById('pqPrev').disabled = s === 0 && k === 0;
      var last = s === SUBJ.length - 1 && k === sub.flat.length - 1;
      document.getElementById('pqNext').innerHTML = last ? '<i class="fas fa-paper-plane"></i> Submit' : (k === sub.flat.length - 1 ? 'Next subject <i class="fas fa-arrow-right"></i>' : 'Next <i class="fas fa-arrow-right"></i>');
      renderTabs(); grid(document.getElementById('pqSideGrid'));
      if (window.renderMath) window.renderMath(card);
    }
    function go(si, ki) { clock(); s = si; k = ki; curQ = SUBJ[s].flat[k] ? SUBJ[s].flat[k].q.id : null; render(); window.scrollTo({top: 0}); }
    function next() {
      var sub = SUBJ[s];
      if (k + 1 < sub.flat.length) go(s, k + 1);
      else if (s + 1 < SUBJ.length) go(s + 1, 0);
      else openSubmit();
    }
    function prev() { if (k > 0) go(s, k - 1); else if (s > 0) go(s - 1, SUBJ[s - 1].flat.length - 1); }

    // sheets (question map on phones, submit confirmation)
    var bg = document.getElementById('pqBg');
    function openSheet(id) { closeSheets(); document.getElementById(id).classList.add('on'); document.body.classList.add('pq-open'); }
    function closeSheets() { document.querySelectorAll('.pq-sheet.on').forEach(function (e) { e.classList.remove('on'); }); document.body.classList.remove('pq-open'); }
    bg.addEventListener('click', closeSheets);
    document.querySelectorAll('[data-close]').forEach(function (b) { b.addEventListener('click', closeSheets); });
    function openSubmit() {
      var left = totalQs() - totalAnswered(), fl = Object.keys(flags).filter(function (q) { return flags[q]; }).length;
      document.getElementById('pqSubmitTx').innerHTML = (left ? '<b>' + left + ' question' + (left === 1 ? '' : 's') + ' not answered</b> — they count as wrong. ' : 'You answered every question. ')
        + (fl ? fl + ' flagged to check. ' : '') + 'You\'ll see your score and every answer straight away.';
      openSheet('pqSheetSubmit');
    }
    function submit(auto) {
      if (ended) return; clock(); ended = true; clearInterval(timer); closeSheets();
      card.innerHTML = '<p class="sa-muted" style="text-align:center;margin:1.5rem 0"><i class="fas fa-circle-notch fa-spin"></i> ' + (auto ? 'Time\'s up — marking your paper…' : 'Marking your paper…') + '</p>';
      (function attempt(n) {
        post(cfg.submit, {answers: ans, times: timesOut(), flags: flags, first: first}).then(function (r) {
          try { localStorage.removeItem(LKEY); } catch (e) {}
          location.href = r.url;
        }).catch(function () {
          if (n < 20) { setSaved('Waiting for a connection to submit…'); setTimeout(function () { attempt(n + 1); }, 5000); }
        });
      })(0);
    }

    // timer
    var end = Date.now() + (cfg.seconds_left || 0) * 1000, timer = null, tEl = document.querySelector('#pqTimer span'), pill = document.getElementById('pqTimer');
    function tick() {
      var ms = Math.max(0, end - Date.now()), m = Math.floor(ms / 60000), sec = Math.floor(ms / 1000) % 60;
      tEl.textContent = (m >= 60 ? Math.floor(m / 60) + ':' + ('0' + m % 60).slice(-2) : m) + ':' + ('0' + sec).slice(-2);
      pill.classList.toggle('warn', ms < 300000);
      // quietly amber when more than 3 minutes behind an even pace (no pop-ups)
      var all = (cfg.minutes || 120) * 60, per = all / Math.max(1, totalQs()), used = all - ms / 1000;
      var behind = (used / per - totalAnswered()) * per;
      pill.classList.toggle('behind', ms >= 300000 && behind > 180);
      pill.title = behind > 180 ? 'About ' + Math.round(behind / 60) + ' minutes behind an even pace' : '';
      if (ms <= 0) submit(true);
    }
    tick(); timer = setInterval(tick, 1000);

    // events
    document.addEventListener('click', function (e) {
      var t = e.target.closest('button'); if (!t || ended) return;
      if (t.hasAttribute('data-opt')) {
        var q = SUBJ[s].flat[k].q, v = t.getAttribute('data-opt');
        ans[q.id] = ans[q.id] === v ? '' : v;              // tap again to clear
        if (ans[q.id] && !first[q.id]) first[q.id] = v;    // the first answer, to spot changed answers
        if (!ans[q.id]) delete ans[q.id];
        soon(); render();
      } else if (t.hasAttribute('data-tab')) go(+t.getAttribute('data-tab'), 0);
      else if (t.hasAttribute('data-go')) { var p = t.getAttribute('data-go').split(':'); closeSheets(); go(+p[0], +p[1]); }
      else if (t.hasAttribute('data-flag')) { var fq = SUBJ[s].flat[k].q.id; flags[fq] = !flags[fq]; keep(); soon(); render(); }
      else if (t.hasAttribute('data-img')) { SUBJ[s].flat[k].q._show = true; render(); }
      else if (t.id === 'pqNext') next();
      else if (t.id === 'pqPrev') prev();
      else if (t.id === 'pqMap') { grid(document.getElementById('pqSheetGrid')); openSheet('pqSheetMap'); }
      else if (t.id === 'pqSubmitTop' || t.id === 'pqSubmitSide') openSubmit();
      else if (t.id === 'pqConfirm') submit(false);
    });
    // Keyboard, like the real JAMB CBT: A-D answer, N next, P previous, S submit,
    // then Y to end the exam or R to return and continue. Also: arrows, F to flag.
    document.addEventListener('keydown', function (e) {
      if (e.ctrlKey || e.metaKey || e.altKey || !e.key) return;
      var key = e.key.toUpperCase();
      if (document.body.classList.contains('pq-open')) {
        var confirming = document.getElementById('pqSheetSubmit').classList.contains('on');
        if (e.key === 'Escape' || (confirming && key === 'R')) { e.preventDefault(); closeSheets(); }
        else if (confirming && key === 'Y' && !ended) { e.preventDefault(); submit(false); }
        return;
      }
      if (ended || e.target.closest('input,textarea,select')) return;
      if ('ABCDE'.indexOf(key) >= 0 && key.length === 1) {
        var b = card.querySelector('[data-key="' + key + '"]');
        if (b) { e.preventDefault(); if (!b.classList.contains('sel')) b.click(); }   // a key only selects, never clears
      }
      else if (key === 'N' || e.key === 'ArrowRight') { e.preventDefault(); next(); }
      else if (key === 'P' || e.key === 'ArrowLeft') { e.preventDefault(); prev(); }
      else if (key === 'S') { e.preventDefault(); openSubmit(); }
      else if (key === 'F') { var fb = card.querySelector('[data-flag]'); if (fb) fb.click(); }
    });
    document.addEventListener('visibilitychange', function () {
      clock();                                            // time away from the page isn't counted
      if (document.visibilityState === 'hidden') { dirty = true; keep(); save(true); }
    });
    setInterval(function () { if (!ended && document.visibilityState !== 'hidden') { clock(); keep(); dirty = true; save(); } }, 30000);
    window.addEventListener('online', function () { document.getElementById('sxOff').classList.remove('on'); save(); });
    window.addEventListener('offline', function () { document.getElementById('sxOff').classList.add('on'); });
    if (navigator.onLine === false) document.getElementById('sxOff').classList.add('on');
    curQ = SUBJ[s].flat[k] ? SUBJ[s].flat[k].q.id : null; since = Date.now();
    render();
    if (dirty) save();
  }
  window.StudyPaper = {start: start};
})();
