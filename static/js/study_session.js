/* Study session engine for the student portal: practice (instant feedback),
   timed quiz, Daily mix, teacher-set study work and offline sets.
   StudySession.start(cfg) — cfg: {items, mode, minutes, urls, csrf, ai, reasons}.
   Answers that can't reach the server are queued on the phone and sent later. */
(function () {
  'use strict';
  var QKEY = 'sx-queue';

  function readQueue() { try { return JSON.parse(localStorage.getItem(QKEY) || '[]') || []; } catch (e) { return []; } }
  function writeQueue(q) { try { localStorage.setItem(QKEY, JSON.stringify(q.slice(-500))); } catch (e) { /* full / blocked */ } }
  function queue(row) { var q = readQueue(); q.push(row); writeQueue(q); }

  function post(url, body, csrf) {
    return fetch(url, {method: 'POST', credentials: 'same-origin',
      headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf, 'X-Requested-With': 'fetch'},
      body: JSON.stringify(body)}).then(function (r) { if (!r.ok) throw r; return r.json(); });
  }

  // Send queued offline answers. A cached page may hold an old security token,
  // so on a refusal fetch the offline page again for a fresh one and retry once.
  var flushing = false;
  function flush(syncUrl, csrf, freshUrl) {
    var q = readQueue();
    if (flushing || !q.length || !syncUrl || navigator.onLine === false) return Promise.resolve(0);
    flushing = true;
    function send(tok) { return post(syncUrl, {answers: q}, tok); }
    return send(csrf).catch(function (e) {
      if (!freshUrl || !(e && (e.status === 400 || e.status === 403))) throw e;
      return fetch(freshUrl, {credentials: 'same-origin', cache: 'no-store'}).then(function (r) { return r.text(); })
        .then(function (html) { var m = /name="csrf-token" content="([^"]+)"/.exec(html); if (!m) throw e; return send(m[1]); });
    }).then(function (r) {
      var left = readQueue().slice(q.length); writeQueue(left); flushing = false; return (r && r.saved) || 0;
    }).catch(function () { flushing = false; return 0; });
  }

  function start(cfg) {
    var ITEMS = cfg.items || [], MODE = cfg.mode || 'practice', MINUTES = cfg.minutes || 0;
    var U = cfg.urls || {}, CSRF = cfg.csrf || '', AI = !!cfg.ai, REASONS = cfg.reasons || [];
    var LIKE_PRACTICE = MODE !== 'quiz';
    var ASK_SURE = MODE !== 'sprint' && MODE !== 'offline';
    var app = document.getElementById('sxApp'), bar = document.getElementById('sxBar'), count = document.getElementById('sxCount');
    var offBar = document.getElementById('sxOff');
    var i = 0, finished = false, busy = false, doneSent = false;
    var state = ITEMS.map(function () { return {sel: null, done: false, ok: null, sure: null, spent: 0}; });
    var PACE = 40, viewAt = Date.now(), viewIdx = -1;
    // Time on a question: counted while it is on screen (and the page visible).
    function leaveView() {
      if (viewIdx >= 0 && state[viewIdx] && !document.hidden) state[viewIdx].spent += (Date.now() - viewAt) / 1000;
      viewAt = Date.now();
    }
    function enterView(k) { if (k !== viewIdx) { leaveView(); viewIdx = k; } viewAt = Date.now(); }
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { if (viewIdx >= 0 && state[viewIdx]) state[viewIdx].spent += (Date.now() - viewAt) / 1000; }
      viewAt = Date.now();
    });
    function secondsOn(k) { var s = state[k]; var t = s.spent + (k === viewIdx && !document.hidden ? (Date.now() - viewAt) / 1000 : 0); return Math.max(1, Math.round(t)); }
    // "How sure are you?" — optional; drives the confidence insights.
    function sureRow(s) {
      return '<div class="sx-sure" role="group" aria-label="How sure are you?"><span>How sure?</span>'
        + '<button type="button" data-sure="1" class="' + (s.sure === true ? 'on' : '') + '" aria-pressed="' + (s.sure === true) + '"><i class="fas fa-circle-check"></i> Sure</button>'
        + '<button type="button" data-sure="0" class="g' + (s.sure === false ? ' on' : '') + '" aria-pressed="' + (s.sure === false) + '"><i class="fas fa-circle-question"></i> Guessing</button></div>';
    }

    function online() { return navigator.onLine !== false; }
    function saver() { try { return localStorage.getItem('sx-saver') === '1'; } catch (e) { return false; } }
    function showOffline() { if (offBar) offBar.classList.toggle('on', !online()); }
    window.addEventListener('online', function () { showOffline(); flush(U.sync, CSRF, U.fresh); });
    window.addEventListener('offline', showOffline);
    showOffline();
    flush(U.sync, CSRF, U.fresh);

    function send(url, body) { return post(url, body, CSRF); }
    function esc(t) { var d = document.createElement('div'); d.textContent = t == null ? '' : t; return d.innerHTML; }
    function math(el) { if (window.renderMath) window.renderMath(el); }
    function score() { return state.filter(function (s) { return s.ok === true; }).length; }
    function answered() { return state.filter(function (s) { return MODE === 'quiz' ? s.sel : s.done; }).length; }
    function header() {
      count.textContent = finished ? 'Finished' : ('Question ' + (i + 1) + ' of ' + ITEMS.length
        + (cfg.step ? ' · ' + (ITEMS.length - answered()) + '\u00a0left' : ''));
      var live = document.getElementById('sxStepLive');
      if (live && cfg.step) {
        var revN = ITEMS.filter(function (q) { return q.review; }).length;
        var cr = ITEMS.filter(function (q, k) { return !q.review && state[k].done && state[k].ok; }).length;
        live.textContent = revN ? cr + ' of ' + (ITEMS.length - revN) + ' counting questions right so far' : score() + ' right so far · need ' + cfg.step.want + ' of ' + cfg.step.need;
      }
      bar.style.width = (100 * (finished ? ITEMS.length : answered()) / ITEMS.length) + '%';
      var sc = document.querySelector('#sxScore span');
      if (sc) sc.textContent = score() + ' / ' + state.filter(function (s) { return s.done; }).length;
    }
    // Save one answer; queue it on the phone when it can't be sent now.
    // Options are labelled A, B, C... by position. Novel sets list them in a
    // new order each time; each option still carries its real letter (o[0]),
    // which is what is saved and marked.
    function lab(q, L) {
      for (var n = 0; n < q.options.length; n++) if (q.options[n][0] === L) return 'ABCDEFGH'.charAt(n);
      return L;
    }
    function saveAnswer(q, body) {
      var row = {qid: q.id, selected: body.selected || '', variant: q.variant || '', at: new Date().toISOString().slice(0, 19)};
      if (MODE === 'offline' || !U.answer) { if (!q.theory) { queue(row); flush(U.sync, CSRF, U.fresh); } return; }
      send(U.answer, body).catch(function () { if (!q.theory) queue(row); });
    }

    function card(q, n) {
      var s = state[n];
      var h = '<div class="sx-meta"><span class="n">' + (n + 1) + ' / ' + ITEMS.length + '</span>'
        + (q.body ? '<span>' + esc(q.body) + (q.year ? ' ' + esc(q.year) : '') + '</span>' : (q.year ? '<span>' + esc(q.year) + '</span>' : ''))
        + (q.variant_note ? '<span title="You have seen this question before, so the numbers are new. Work it out again."><i class="fas fa-shuffle" aria-hidden="true"></i> ' + esc(q.variant_note) + '</span>' : '')
        + ((MODE === 'daily' || MODE === 'review' || MODE === 'offline' || MODE === 'fix') && q.subject ? '<span class="n">' + esc(q.subject) + '</span>' : '')
        + (q.why === 'review' ? '<span class="rv"><i class="fas fa-rotate"></i> Review</span>' : '')
        + (q.repeat >= 2 ? '<span class="rp" title="This question has been set in ' + q.repeat + ' different papers"><i class="fas fa-repeat"></i> Asked ' + q.repeat + '×</span>' : '')
        + (MODE === 'sprint' && streak >= 3 ? '<span class="rv"><i class="fas fa-fire"></i> ' + streak + ' in a row</span>' : '')
        + (q.topic ? '<span>' + esc(q.topic) + '</span>' : '') + (q.theory ? '<span>Theory</span>' : '')
        + (cfg.step && q.review ? '<span class="sx-review" title="You have answered this one twice before: practice only, it doesn\'t count for or against this step">Review · practice only</span>' : '')
        + (U.report ? '<button type="button" class="sx-flag' + (s.reported ? ' on' : '') + '" data-flag title="Report a problem with this question" aria-label="Report a problem with this question"><i class="fas fa-flag"></i></button>' : '')
        + (U.bookmark ? '<button type="button" class="sx-bm' + (q.bookmarked ? ' on' : '') + '" data-bm aria-pressed="' + (q.bookmarked ? 'true' : 'false') + '" title="Save this question" aria-label="Save this question"><i class="fas fa-bookmark"></i></button>' : '')
        + '</div>';
      if (q.passage) h += '<details class="sx-pass"' + (n === 0 || !ITEMS[n - 1].passage || ITEMS[n - 1].passage.html !== q.passage.html ? ' open' : '') + '><summary><i class="fas fa-book-open"></i> ' + esc(q.passage.title || 'Passage') + '</summary><div>' + q.passage.html + '</div></details>';
      h += '<div class="sx-q' + (q.theory ? ' pre' : '') + '">' + q.html + '</div>';
      if (q.image) h += saver() && !s.showImg
        ? '<button type="button" class="sx-tool sx-imgbtn" data-img><i class="fas fa-image"></i> Show picture</button>'
        : '<img class="sx-img" src="' + esc(q.image) + '" alt="Figure for this question" loading="lazy" referrerpolicy="no-referrer">';
      if (q.note && s.panel !== 'note') h += '<div class="sx-note"><b><i class="fas fa-note-sticky"></i> Your note</b>' + esc(q.note) + '</div>';
      return h;
    }

    // The report form, the note editor and "why" under the question.
    function panels(q, s) {
      var h = '';
      if (s.panel === 'report') {
        h += '<div class="sx-panel"><h4>What\'s wrong with this question?</h4>' + REASONS.map(function (r, k) {
          var fixable = (U.fmt && AI && !q.theory && (r[0] === 'broken_text' || r[0] === 'broken_options')) || (U.pic && q.image && r[0] === 'unclear_picture');
          return '<label class="r"><input type="radio" name="sxReason" value="' + esc(r[0]) + '"' + (k === 0 ? ' checked' : '') + '> ' + esc(r[1]) + (fixable ? ' <small class="sx-canfix">✨ fix it yourself</small>' : '') + '</label>';
        }).join('') + '<textarea id="sxRepNote" maxlength="500" placeholder="Tell us more (optional)"></textarea>'
          + '<div class="row"><button class="p-btn ghost" data-cancel>Cancel</button>'
          + (U.fmt && AI && !q.theory ? '<button class="p-btn ghost" data-fmt data-for="broken_text broken_options" hidden title="The maths or symbols look wrong"><i class="fas fa-wand-magic-sparkles"></i> Fix the formatting</button>' : '')
          + (U.pic && q.image ? '<button class="p-btn ghost" data-pic data-for="unclear_picture" hidden title="The picture is unclear"><i class="fas fa-image"></i> Fix the picture</button>' : '')
          + '<button class="p-btn" data-send-report><i class="fas fa-paper-plane"></i> Send</button></div></div>';
      } else if (s.panel === 'fmt' && s.fix) {
        var blk = function (title, v) {
          return '<h5>' + esc(title) + '</h5><div class="sx-q">' + v.text + '</div><ul class="sx-fmtopts">'
            + v.options.map(function (o) { return '<li><b>' + esc(o.letter) + '.</b> ' + o.html + '</li>'; }).join('') + '</ul>';
        };
        h += '<div class="sx-panel sx-fmt"><h4>Does the fixed version look right?</h4><div class="sx-fmtgrid"><div>' + blk('Now', s.fix.before)
          + '</div><div>' + blk('Fixed', s.fix.after) + '</div></div><p class="sx-msg">Only the formatting was changed: the words, numbers and answer are the same.</p>'
          + '<div class="row"><button class="p-btn ghost" data-fmt-no>Still wrong</button><button class="p-btn" data-fmt-yes><i class="fas fa-check"></i> Yes, that\'s right</button></div></div>';
      } else if (s.panel === 'pic' && s.pic) {
        h += '<div class="sx-panel sx-fmt"><h4>Which picture is clearer?</h4><div class="sx-fmtgrid"><div><h5>Now</h5><img class="sx-picimg" src="' + esc(s.pic.before) + '" alt="The picture now"></div>'
          + s.pic.choices.map(function (c) {
            return '<div class="sx-pick' + (s.pick === c.key ? ' on' : '') + '" data-pick="' + esc(c.key) + '" role="button" tabindex="0"><h5>' + esc(c.label) + (s.pick === c.key ? ' ✓' : '') + '</h5><img class="sx-picimg" src="' + esc(c.url) + '" alt="' + esc(c.label) + ' picture"></div>';
          }).join('') + '</div><p class="sx-msg">Tap the clearer one. Only that picture is kept for this question.</p>'
          + '<div class="row"><button class="p-btn ghost" data-pic-no>Still unclear</button><button class="p-btn" data-pic-yes' + (s.pick ? '' : ' disabled') + '><i class="fas fa-check"></i> Use this picture</button></div></div>';
      } else if (s.panel === 'note') {
        h += '<div class="sx-panel"><h4>Your note on this question</h4><textarea id="sxNote" maxlength="500" placeholder="e.g. Remember: the angle at the centre is twice the angle at the circumference">' + esc(q.note || '') + '</textarea>'
          + '<div class="row"><button class="p-btn ghost" data-cancel>Cancel</button><button class="p-btn" data-save-note><i class="fas fa-check"></i> Save note</button></div></div>';
      }
      if (s.msg) h += '<p class="sx-msg ' + (s.msgCls || '') + '">' + s.msg + '</p>';
      return h;
    }
    // a question they got wrong: open its topic's notes at the line that answers it
    function notesLink(q) {
      if (!U.notes || !q.has_notes || q.theory || q.novel || !q.subject_id) return '';
      return '<a class="sx-tool sx-tonotes" href="' + esc(U.notes.replace('987654321', q.subject_id) + '?topic='
        + encodeURIComponent(q.notes_topic || q.topic || '') + '&q=' + q.id) + '"><i class="fas fa-book-open"></i> Read this in the notes</a>';
    }
    function whyBlock(q, s) {
      if (q.theory || !LIKE_PRACTICE || !s.done) return '';
      var nl = s.ok ? '' : notesLink(q);
      if (nl) nl = '<div class="sx-tools">' + nl + '</div>';
      if (q.explain) return '<div class="sx-why"><h4><i class="fas fa-lightbulb"></i> Why ' + esc(lab(q, q.correct)) + '?</h4>' + q.explain + '</div>' + nl;
      if (nl && !s.whyLoading) return (s.whyMsg ? '<p class="sx-msg ' + (s.whyCls || '') + '">' + s.whyMsg + '</p>' : '') + nl;
      if (s.whyLoading) return '<p class="sx-msg"><i class="fas fa-circle-notch fa-spin"></i> Getting an explanation…</p>';
      if (s.whyMsg) return '<p class="sx-msg ' + (s.whyCls || '') + '">' + s.whyMsg + '</p>';
      return '';
    }
    function tools(q, s) {
      if (!s.done || MODE === 'quiz') return '';
      var t = '';
      if (!q.theory && !q.explain && !q.novel && AI && U.explain && !s.whyLoading && !s.whyMsg) t += '<button type="button" class="sx-tool why" data-why><i class="fas fa-lightbulb"></i> Why is it ' + esc(lab(q, q.correct)) + '?</button>';
      if (U.note && s.panel !== 'note') t += '<button type="button" class="sx-tool" data-note><i class="fas fa-note-sticky"></i> ' + (q.note ? 'Edit note' : 'Add a note') + '</button>';
      return t ? '<div class="sx-tools">' + t + '</div>' : '';
    }

    // ---- practice (also Daily mix, study work and offline sets) ----------
    function renderPractice() {
      var q = ITEMS[i], s = state[i], h = card(q, i);
      if (q.theory) {
        if (!s.shown) {
          h += '<div class="sx-write"><small>Write your answer first (only you see it), then compare it with the model answer.</small><textarea id="sxMine" placeholder="Your answer…">' + esc(s.mine || '') + '</textarea></div>'
            + '<div class="sx-nav"><button class="p-btn" data-show><i class="fas fa-eye"></i> Show model answer</button></div>';
        } else {
          if (s.mine) h += '<div class="sx-mine"><h4>Your answer</h4>' + esc(s.mine) + '</div>';
          h += '<div class="sx-ans"><h4>Model answer</h4>' + (q.answer || '<span class="p-muted">No model answer saved for this question — check with your teacher.</span>') + '</div>';
          if (!s.done) h += '<p class="p-muted" style="margin:.8rem 0 0;font-size:.88rem">How did you do? This decides when the question comes back.</p><div class="sx-self">'
            + '<button class="p-btn ghost" data-self="1"><i class="fas fa-check" style="color:#16a34a"></i> Got it</button>'
            + '<button class="p-btn ghost" data-self="partly"><i class="fas fa-circle-half-stroke" style="color:#d97706"></i> Partly</button>'
            + '<button class="p-btn ghost" data-self="0"><i class="fas fa-xmark" style="color:#dc2626"></i> Missed it</button></div>';
          else h += '<p class="sx-picked ' + (s.ok ? 'good' : (s.partly ? 'mid' : 'bad')) + '">' + (s.ok ? 'Got it — it comes back in a few days.' : (s.partly ? 'Partly — it comes back in two days.' : 'Missed — it comes back tomorrow.')) + '</p>';
        }
      } else {
        if (!s.done && ASK_SURE) h += sureRow(s);
        h += '<div class="sx-opts">' + q.options.map(function (o, n) {
          var cls = '';
          if (s.done) cls = o[0] === q.correct ? ' right' : (o[0] === s.sel ? ' wrong' : '');
          return '<button type="button" class="sx-opt' + cls + '" data-opt="' + o[0] + '"' + (s.done ? ' disabled' : '') + '><span class="l">' + 'ABCDEFGH'.charAt(n) + '</span><span>' + o[1] + '</span></button>';
        }).join('') + '</div>';
        if (s.done) h += '<div class="sx-fb ' + (s.ok ? 'ok' : 'no') + '">' + (s.ok ? '<i class="fas fa-circle-check"></i> Correct!' : '<i class="fas fa-circle-xmark"></i> Not quite — the answer is ' + esc(lab(q, q.correct)) + '.')
          + (s.ok && s.sure === false ? '<small>A lucky guess? It comes back in a few days to make sure it sticks.</small>' : '')
          + (!s.ok && s.sure === true ? '<small>You were sure — read why below; this is worth fixing.</small>' : '')
          + (MODE === 'drill' && s.secs ? '<small>' + s.secs + 's · ' + (s.secs <= PACE ? 'within JAMB pace' : (s.secs - PACE) + 's over pace') + '</small>' : '') + '</div>';
      }
      h += whyBlock(q, s) + tools(q, s) + panels(q, s);
      if (s.done) h += '<div class="sx-nav">' + (i > 0 ? '<button class="p-btn ghost" data-prev aria-label="Previous"><i class="fas fa-arrow-left"></i></button>' : '')
        + '<button class="p-btn" data-next>' + (i + 1 < ITEMS.length ? 'Next <i class="fas fa-arrow-right"></i>' : 'See my results <i class="fas fa-flag-checkered"></i>') + '</button></div>';
      else if (i > 0 && !q.theory) h += '<div class="sx-nav"><button class="p-btn ghost" data-prev><i class="fas fa-arrow-left"></i> Back</button><button class="p-btn ghost" data-skip>Skip <i class="fas fa-forward"></i></button></div>';
      else if (!q.theory) h += '<div class="sx-nav"><button class="p-btn ghost" data-skip>Skip <i class="fas fa-forward"></i></button></div>';
      app.innerHTML = h; header(); math(app);
      if (!s.done) enterView(i); else leaveView();
    }
    function answerPractice(letter) {
      var q = ITEMS[i], s = state[i]; if (s.done || busy) return;
      s.secs = secondsOn(i); leaveView(); viewIdx = -1;
      s.sel = letter; s.done = true; s.ok = letter === q.correct; renderPractice();     // instant: the key is on the page
      saveAnswer(q, {qid: q.id, selected: letter, mode: MODE === 'sprint' ? 'practice' : MODE, variant: q.variant || '',
                     sure: s.sure === null ? '' : (s.sure ? 'sure' : 'guess'), seconds: s.secs});
      if (MODE === 'sprint') {                              // keep the pace: move on by itself
        if (s.ok) streak++; else streak = 0;
        var at = i; clearTimeout(autoNext);
        autoNext = setTimeout(function () { if (i === at && !finished) next(); }, s.ok ? 650 : 1800);
      }
    }
    var streak = 0, autoNext = null, sprintStart = Date.now();
    function selfMark(v) {
      var q = ITEMS[i], s = state[i]; if (s.done) return;
      s.done = true; s.ok = v === '1'; s.partly = v === 'partly'; renderPractice();
      saveAnswer(q, {qid: q.id, correct: v === 'partly' ? 'partly' : (v === '1' ? 1 : 0), mode: MODE});
    }

    // ---- quiz -------------------------------------------------------------
    function renderQuiz() {
      var q = ITEMS[i], s = state[i], h = card(q, i);
      h += sureRow(s);
      h += '<div class="sx-opts">' + q.options.map(function (o, n) {
        return '<button type="button" class="sx-opt' + (s.sel === o[0] ? ' sel' : '') + '" data-opt="' + o[0] + '"><span class="l">' + 'ABCDEFGH'.charAt(n) + '</span><span>' + o[1] + '</span></button>';
      }).join('') + '</div>' + panels(q, s);
      h += '<div class="sx-nav"><button class="p-btn ghost" data-prev' + (i === 0 ? ' disabled' : '') + ' aria-label="Previous"><i class="fas fa-arrow-left"></i></button>'
        + (i + 1 < ITEMS.length ? '<button class="p-btn" data-next>Next <i class="fas fa-arrow-right"></i></button>' : '<button class="p-btn" data-submit><i class="fas fa-paper-plane"></i> Submit</button>') + '</div>';
      h += '<div class="sx-map" aria-label="Questions">' + ITEMS.map(function (_q, k) {
        return '<button type="button" data-go="' + k + '" class="' + (state[k].sel ? 'done' : '') + (k === i ? ' cur' : '') + '" aria-label="Question ' + (k + 1) + '">' + (k + 1) + '</button>';
      }).join('') + '</div>'
        + '<div class="sx-nav"><button class="p-btn ghost wide" data-submit><i class="fas fa-paper-plane"></i> Submit quiz (' + answered() + ' of ' + ITEMS.length + ' answered)</button></div>';
      app.innerHTML = h; header(); math(app); enterView(i);
    }
    function submitQuiz(force) {
      if (finished || busy) return;
      var left = ITEMS.length - answered();
      if (!force && left && !confirm(left + ' question' + (left === 1 ? ' is' : 's are') + ' unanswered. Submit anyway?')) return;
      busy = true; clearInterval(timer); leaveView(); viewIdx = -1;
      app.innerHTML = '<p class="p-muted" style="text-align:center;margin:1rem 0"><i class="fas fa-circle-notch fa-spin"></i> Marking…</p>';
      send(U.submit, {answers: ITEMS.map(function (q, k) { var st = state[k];
        return {qid: q.id, selected: st.sel || '', variant: q.variant || '', sure: st.sure === null ? '' : (st.sure ? 'sure' : 'guess'),
                seconds: st.sel ? Math.max(1, Math.round(st.spent)) : ''}; })}).then(function (r) {
        ITEMS.forEach(function (q, k) { var x = (r.results || {})[q.id]; state[k].done = true; state[k].ok = !!(x && x.correct); });
        finished = true; busy = false; results();
      }).catch(function () {
        busy = false;
        var at = new Date().toISOString().slice(0, 19);
        ITEMS.forEach(function (q, k) {              // mark here and keep the answers to send later
          state[k].done = true; state[k].ok = state[k].sel === q.correct;
          queue({qid: q.id, selected: state[k].sel || '', variant: q.variant || '', at: at});
        });
        finished = true; results(true);
      });
    }
    var timer = null;
    function startTimer() {
      var end = Date.now() + MINUTES * 60000, el = document.querySelector('#sxTimer span'), pill = document.getElementById('sxTimer');
      function tick() {
        var ms = Math.max(0, end - Date.now()), m = Math.floor(ms / 60000), sec = Math.floor(ms / 1000) % 60;
        el.textContent = m + ':' + (sec < 10 ? '0' : '') + sec;
        pill.classList.toggle('warn', ms < 60000);
        if (ms <= 0) { clearInterval(timer); submitQuiz(true); }
      }
      tick(); timer = setInterval(tick, 1000);
    }

    // one answered question in the results review
    function revItem(q, k) {
      var s = state[k];
      if (q.theory) return '<article id="sxRv' + k + '"><div class="rq">' + (k + 1) + '. ' + q.html + '</div><div class="ro">'
        + '<b class="' + (s.ok ? 'ok' : 'no') + '">' + (s.ok ? 'You marked it right.' : (s.partly ? 'You marked it partly right.' : 'You marked it wrong.')) + '</b></div>'
        + (q.answer ? '<div class="sx-why"><h4><i class="fas fa-pen-nib"></i> Model answer</h4>' + q.answer + '</div>' : '') + '</article>';
      var mine = s.sel ? (q.options.filter(function (o) { return o[0] === s.sel; })[0] || [s.sel, ''])[1] : '';
      var key = (q.options.filter(function (o) { return o[0] === q.correct; })[0] || [q.correct, ''])[1];
      var why = q.explain ? '<div class="sx-why"><h4><i class="fas fa-lightbulb"></i> Why</h4>' + q.explain + '</div>'
        : s.whyLoading ? '<p class="sx-msg"><i class="fas fa-circle-notch fa-spin"></i> Getting an explanation…</p>'
        : (s.whyMsg ? '<p class="sx-msg ' + (s.whyCls || '') + '">' + s.whyMsg + '</p>' : '')
          + (U.explain && !s.whyMsg ? '<button type="button" class="sx-tool" data-rev-why="' + k + '"><i class="fas fa-lightbulb"></i> Why is that the answer?</button>' : '');
      return '<article id="sxRv' + k + '"><div class="rq">' + (k + 1) + '. ' + q.html + '</div><div class="ro">'
        + (s.ok ? '<b class="ok"><i class="fas fa-check"></i> ' + esc(lab(q, q.correct)) + '.</b> ' + key
                : (s.sel ? '<b class="no"><i class="fas fa-xmark"></i> You chose ' + esc(lab(q, s.sel)) + '.</b> ' + mine + '<br>' : '<b class="no">Not answered.</b><br>')
                  + '<b class="ok">Answer ' + esc(lab(q, q.correct)) + '.</b> ' + key) + '</div>' + why
        + (s.ok ? '' : notesLink(q)) + '</article>';
    }

    // ---- results ----------------------------------------------------------
    function results(offline) {
      finished = true;
      var done = state.filter(function (s) { return s.done; }).length, ok = score(), pct = done ? Math.round(100 * ok / done) : 0;
      function notesPick() {
        // topics by subject: one topic under 65% → that one; mixed → the weakest under
        // 65%, preferring topics with published notes and at least two questions
        var by = {};
        ITEMS.forEach(function (q, k) { if (!state[k].done || !q.topic || !q.subject_id) return;
          var nt = q.notes_topic || q.topic, key = q.subject_id + '|' + nt, t = by[key] = by[key] || {sid: q.subject_id, topic: nt, ok: 0, n: 0, notes: !!q.has_notes};
          t.n++; if (state[k].ok) t.ok++; });
        var all = Object.keys(by).map(function (k) { var t = by[k]; t.pct = Math.round(100 * t.ok / t.n); return t; });
        var weak = all.filter(function (t) { return t.pct < 65; });
        if (!weak.length) return null;
        weak.sort(function (a, b) { return (b.notes - a.notes) || ((b.n >= 2) - (a.n >= 2)) || (a.pct - b.pct) || (b.n - a.n); });
        var f = weak[0]; f.single = all.length === 1; return f;
      }
      var tops = {};
      ITEMS.forEach(function (q, k) { if (!state[k].done || !q.topic) return; var t = tops[q.topic] = tops[q.topic] || [0, 0]; t[1]++; if (state[k].ok) t[0]++; });
      var tk = Object.keys(tops).sort(function (a, b) { return tops[a][0] / tops[a][1] - tops[b][0] / tops[b][1]; });
      var cls = pct >= 70 ? 'good' : pct >= 50 ? 'mid' : 'bad', wrong = done - ok;
      var focus = notesPick();
      var h = '<div class="sx-res"><div class="big ' + cls + '">' + pct + '%</div><p>' + ok + ' of ' + done + ' correct'
        + (done < ITEMS.length ? ' · ' + (ITEMS.length - done) + ' skipped' : '') + '</p>'
        + '<p style="font-weight:700">' + (pct >= 70 ? 'Great work — keep it up!' : pct >= 50 ? 'Good effort — review the ones you missed.' : 'Keep going — practise the topics below.') + '</p>'
        + (done ? '<p><a href="#sxReview" class="sx-jump"><i class="fas fa-list-check"></i> ' + (wrong ? 'See the ' + wrong + ' you got wrong, with explanations' : 'Go through your answers') + ' <i class="fas fa-arrow-down"></i></a></p>' : '')
        + (offline || MODE === 'offline' ? '<p class="mid" style="font-size:.85rem">' + (online() && MODE !== 'offline' ? 'Your answers couldn\'t be saved just now' : 'You\'re studying offline') + ' — they\'re kept on this phone and sent when you\'re back online.</p>' : '') + '</div>';
      if (tk.length) h += '<div class="sx-tops">' + tk.map(function (t) { var a = tops[t], p = Math.round(100 * a[0] / a[1]);
        return '<div><span>' + esc(t) + '</span><b class="' + (p >= 70 ? 'good' : p >= 50 ? 'mid' : 'bad') + '">' + a[0] + '/' + a[1] + '</b></div>'; }).join('') + '</div>';
      var STEP = cfg.step;
      if (STEP) {
        // Learn in steps: did this round open the next step?
        // (the server's verdict replaces this when the round is saved; review questions count neither way)
        var revK = ITEMS.filter(function (q) { return q.review; }).length;
        var okC = ITEMS.filter(function (q, k) { return !q.review && state[k].done && state[k].ok; }).length;
        var passed = okC >= STEP.want && done - revK >= STEP.need;
        h += '<div id="sxStepRes" class="sx-stepres ' + (passed ? 'good' : 'bad') + '"><b>' + (passed
            ? (STEP.last ? '🎉 Topic mastered!' : '🎉 Step mastered! The next step is open.')
            : 'Almost there: you need ' + STEP.want + ' of ' + STEP.need + ' right.') + '</b><small>' + (passed
            ? (STEP.last ? 'You can answer every kind of question on this topic. Come back in a few days to keep it fresh.' : 'Well done. Go back to your steps for the next small piece.')
            : 'Read the step again (look at the ones you missed below), then try a new round. Questions you missed come back.') + '</small></div>'
          + '<div class="sx-acts"><a class="p-btn" data-nav="back" href="' + esc(STEP.url) + '"><i class="fas fa-stairs"></i> ' + (passed ? 'Back to my steps' : 'Read the step again') + '</a>'
          + '<a id="sxStepAgain" class="p-btn ghost" data-nav="replace" href="' + esc(U.again) + '"' + (passed ? ' hidden' : '') + '><i class="fas fa-rotate"></i> Try a new round</a>'
          + '<a class="p-btn ghost" data-nav="back" href="' + esc(U.home) + '"><i class="fas fa-house"></i> Back to study</a></div>';
      }
      if (focus && U.notes && MODE !== 'offline' && !STEP) {
        // under 65% in a topic: a big, friendly push to that topic's notes
        h += '<a class="sx-boost" href="' + esc(U.notes.replace('987654321', focus.sid) + '?topic=' + encodeURIComponent(focus.topic)) + '">'
          + '<span class="ic"><i class="fas fa-book-open-reader"></i></span><span class="tx"><b>'
          + (focus.single ? 'Boost your score: study the notes on ' : 'Your next step: study the notes on ') + esc(focus.topic) + '</b>'
          + '<small>You got ' + focus.pct + '% in ' + (focus.single ? 'this topic' : 'it') + '. Read the notes, then try again, and watch your score climb!</small></span>'
          + '<span class="go">Study notes <i class="fas fa-arrow-right"></i></span></a>';
      }
      if (STEP) { /* buttons above */ } else if (MODE === 'daily' || MODE === 'work' || MODE === 'review') {
        h += '<p class="sx-streak" id="sxStreak"></p><div class="sx-acts"><a class="p-btn" data-nav="back" href="' + esc(U.home) + '"><i class="fas fa-house"></i> Back to study</a>'
          + (MODE === 'work' ? '<a class="p-btn ghost" data-nav="replace" href="' + esc(U.again) + '"><i class="fas fa-rotate"></i> Try it again</a>' : '') + '</div>'
          + '<p class="p-muted" style="font-size:.85rem;text-align:center;margin:.7rem 0 0">' + (MODE === 'work' ? 'Your teacher sees your best score.' : MODE === 'review' ? 'Topics you got right now wait longer before they come back; the ones you missed come back sooner. See them on Due for revision.' : 'Questions you missed come back tomorrow; the ones you got right return later, to make them stick.') + '</p>';
        if (!offline && !doneSent && U.done) {
          doneSent = true;
          send(U.done, {correct: ok}).then(function (r) {
            var el = document.getElementById('sxStreak'); if (!el) return;
            if (r.streak) el.innerHTML = '<i class="fas fa-fire"></i> ' + r.streak + '-day streak';
            else if (r.total && MODE === 'review') el.textContent = 'Weekend review done: ' + r.correct + ' of ' + r.total;
            else if (r.total) el.textContent = 'Best score: ' + r.best + ' of ' + r.total;
          }).catch(function () {});
        }
      } else if (MODE === 'drill') {
        var timed = state.filter(function (s) { return s.done && s.secs; });
        var avg = timed.length ? Math.round(timed.reduce(function (a, s) { return a + s.secs; }, 0) / timed.length) : 0;
        var inPace = timed.filter(function (s) { return s.secs <= PACE; }).length;
        h += '<p class="sx-streak"><i class="fas fa-stopwatch"></i> ' + avg + 's a question · ' + inPace + ' of ' + timed.length + ' within ' + PACE + 's</p>'
          + '<p class="p-muted" style="text-align:center;font-size:.85rem;margin:.2rem 0 .8rem">' + (avg && avg <= PACE ? 'On JAMB pace — now keep the accuracy up.' : 'JAMB gives about ' + PACE + ' seconds a question. Spot the method, don\'t work everything out in full.') + '</p>'
          + '<div class="sx-acts"><a class="p-btn" data-nav="replace" href="' + esc(U.again) + '"><i class="fas fa-rotate"></i> Another drill</a>'
          + '<a class="p-btn ghost" href="' + esc(U.progress || U.subject) + '"><i class="fas fa-gauge-high"></i> My speed</a></div>';
      } else if (MODE === 'sprint' || MODE === 'fix') {
        var secs = Math.round((Date.now() - sprintStart) / 1000);
        h += (MODE === 'sprint' ? '<p class="sx-streak">' + Math.floor(secs / 60) + ':' + ('0' + secs % 60).slice(-2) + ' for ' + done + ' questions</p>' : '')
          + '<div class="sx-acts"><a class="p-btn" data-nav="replace" href="' + esc(U.again) + '"><i class="fas fa-rotate"></i> ' + (MODE === 'sprint' ? 'Another sprint' : 'Try them again') + '</a>'
          + '<a class="p-btn ghost" data-nav="back" href="' + esc(U.subject) + '"><i class="fas fa-arrow-left"></i> Back</a></div>';
      } else if (MODE === 'offline') {
        h += '<div class="sx-acts"><a class="p-btn" data-nav="back" href="' + esc(U.home) + '"><i class="fas fa-box-archive"></i> Back to my offline sets</a></div>';
      } else {
        h += '<div class="sx-acts">' + (wrong && U.mistakes ? '<a class="p-btn" data-nav="replace" href="' + esc(U.mistakes) + '"><i class="fas fa-rotate-left"></i> Practise my mistakes</a>' : '')
          + '<a class="p-btn ghost" data-nav="replace" href="' + esc(U.again) + '"><i class="fas fa-shuffle"></i> Another set like this</a>'
          + '<a class="p-btn ghost" data-nav="back" href="' + esc(U.subject) + '"><i class="fas fa-sliders"></i> Choose something else</a></div>';
      }
      var bad = [], good = [];
      ITEMS.forEach(function (q, k) { if (state[k].done) (state[k].ok ? good : bad).push(revItem(q, k)); });
      if (bad.length || good.length) {
        h += '<div class="sx-rev" id="sxReview">'
          + (bad.length ? '<h3><i class="fas fa-xmark" style="color:#b91c1c"></i> What you got wrong (' + bad.length + ')</h3>' + bad.join('') : '<h3>Every answer right 🎉</h3>')
          + (good.length ? '<details class="sx-revok"' + (bad.length ? '' : ' open') + '><summary>What you got right (' + good.length + ')</summary>' + good.join('') + '</details>' : '')
          + '</div>';
      }
      app.innerHTML = h; header(); math(app);
      saveRound(done, ok, offline);
      window.scrollTo({top: 0, behavior: 'smooth'});
    }

    // The score for the whole set, saved once so it shows under "Your recent scores".
    // Kept on the phone and sent later when there's no connection.
    var roundSent = false, RKEY = 'sx-rounds';
    function sendRounds() {
      var list; try { list = JSON.parse(localStorage.getItem(RKEY) || '[]') || []; } catch (e) { list = []; }
      if (!list.length || !U.round || !online()) return;
      var row = list[0];
      send(U.round, row).then(function () {
        try { var l = JSON.parse(localStorage.getItem(RKEY) || '[]') || []; l.shift(); localStorage.setItem(RKEY, JSON.stringify(l)); } catch (e) { /* blocked */ }
        sendRounds();
      }).catch(function () {});
    }
    function saveRound(done, ok, offline) {
      if (roundSent || !U.round || !done) return;
      roundSent = true;
      var row = {subject_id: cfg.subject_id, mode: cfg.step ? 'steps' : MODE, correct: ok, answered: done, asked: ITEMS.length,
                 topic: cfg.topic || '', step: cfg.step ? (cfg.step.label || '') : '', step_key: cfg.step ? (cfg.step.key || '') : '',
                 qids: ITEMS.filter(function (q, k) { return state[k] && state[k].done; }).map(function (q) { return q.id; })};
      var note = function (t) { var el = app.querySelector('.sx-res'); if (el) { var p = document.createElement('p'); p.className = 'p-muted sx-saved'; p.style.fontSize = '.85rem'; p.innerHTML = t; el.appendChild(p); } };
      if (offline || !online()) {
        try { var l = JSON.parse(localStorage.getItem(RKEY) || '[]') || []; l.push(row); localStorage.setItem(RKEY, JSON.stringify(l.slice(-50))); } catch (e) { /* blocked */ }
        return;
      }
      send(U.round, row).then(function (r) {
        if (r && r.ok) note('<i class="fas fa-circle-check"></i> Score saved to your recent scores.');
        if (r && r.step) stepVerdict(r.step, ok);
      }).catch(function () {
        try { var l = JSON.parse(localStorage.getItem(RKEY) || '[]') || []; l.push(row); localStorage.setItem(RKEY, JSON.stringify(l.slice(-50))); } catch (e) { /* blocked */ }
      });
    }
    // Learn in steps: the server's word on the step after this round, so the card
    // matches the steps page (right answers on questions already answered twice
    // don't count towards a step while fresh ones are left).
    function stepVerdict(sr, ok) {
      var el = document.getElementById('sxStepRes'), again = document.getElementById('sxStepAgain');
      if (!el || !cfg.step) return;
      var last = cfg.step.last, title, small;
      if (sr.done) {
        title = last ? '🎉 Topic mastered!' : '🎉 Step mastered! The next step is open.';
        small = last ? 'You can answer every kind of question on this topic. Come back in a few days to keep it fresh.' : 'Well done. Go back to your steps for the next small piece.';
      } else if (sr.review_of > 0) {
        title = sr.counting_right + ' of ' + sr.counting_of + ' counting questions right, plus ' + sr.review_right + ' of ' + sr.review_of + ' review.';
        small = 'Your last ' + sr.of + ' counting answers: ' + sr.right + ' right, you need ' + sr.want + '. Review questions (ones you had already answered twice) are practice only: they don\'t count for or against the step. Read the step again, then try a new round. Questions you missed keep coming back.';
      } else if (sr.repeats > 0) {
        title = ok + ' right, but ' + sr.repeats + (sr.repeats === 1 ? ' was a repeat' : ' were repeats') + '. Counting: ' + sr.right + ' of ' + sr.of + ', you need ' + sr.want + '.';
        small = sr.repeats + ' of your right answers ' + (sr.repeats === 1 ? 'was on a question' : 'were on questions')
          + ' you had already answered twice, so ' + (sr.repeats === 1 ? 'it was' : 'they were') + ' left out: you may remember the answer rather than know the rule. The step looks at your last ' + sr.need + ' answers that count.'
          + (sr.fresh_left > 0 ? ' Your next round starts with questions you haven\'t answered twice yet.' : ' You have now answered every question in this step twice, so from your next round every right answer counts.');
      } else {
        title = 'Almost there: you need ' + sr.want + ' of ' + sr.need + ' right.';
        small = 'Read the step again (look at the ones you missed below), then try a new round. Questions you missed come back.';
      }
      el.className = 'sx-stepres ' + (sr.done ? 'good' : 'bad');
      el.innerHTML = '<b>' + esc(title) + '</b><small>' + esc(small) + '</small>';
      if (again) again.hidden = !!sr.done;
    }
    window.addEventListener('online', sendRounds);
    sendRounds();

    function render() { if (finished) return results(); (MODE === 'quiz' ? renderQuiz : renderPractice)(); }
    function go(k) { i = Math.max(0, Math.min(ITEMS.length - 1, k)); render(); app.scrollIntoView({block: 'nearest'}); }
    function next() { if (i + 1 < ITEMS.length) go(i + 1); else results(); }
    function needNet(s) { s.msg = 'This needs a connection — try again when you\'re online.'; s.msgCls = 'bad'; render(); }

    app.addEventListener('input', function (e) { if (e.target.id === 'sxMine') state[i].mine = e.target.value; });
    // the "Fix" buttons show only for the reason they can help with
    function fixButtons() {
      var rr = app.querySelector('input[name=sxReason]:checked'), v = rr ? rr.value : '';
      app.querySelectorAll('[data-for]').forEach(function (b) { b.hidden = b.getAttribute('data-for').split(' ').indexOf(v) < 0; });
    }
    app.addEventListener('change', function (e) { if (e.target.name === 'sxReason') fixButtons(); });
    app.addEventListener('click', function (e) {
      var pk = e.target.closest('[data-pick]');
      if (pk) { state[i].pick = pk.getAttribute('data-pick'); render(); return; }
      var t = e.target.closest('button'); if (!t || t.disabled) return;
      var q = ITEMS[i], s = state[i];
      if (t.hasAttribute('data-sure')) { var v = t.getAttribute('data-sure') === '1'; s.sure = s.sure === v ? null : v; render(); return; }
      if (t.hasAttribute('data-opt')) { if (MODE === 'quiz') { s.sel = t.getAttribute('data-opt'); renderQuiz(); } else answerPractice(t.getAttribute('data-opt')); }
      else if (t.hasAttribute('data-next')) next();
      else if (t.hasAttribute('data-prev')) go(i - 1);
      else if (t.hasAttribute('data-skip')) { if (i + 1 < ITEMS.length) go(i + 1); else results(); }
      else if (t.hasAttribute('data-go')) go(+t.getAttribute('data-go'));
      else if (t.hasAttribute('data-submit')) submitQuiz(false);
      else if (t.hasAttribute('data-show')) { var m = document.getElementById('sxMine'); s.mine = m ? m.value.trim() : ''; s.shown = true; renderPractice(); }
      else if (t.hasAttribute('data-self')) selfMark(t.getAttribute('data-self'));
      else if (t.hasAttribute('data-cancel')) { s.panel = null; render(); }
      else if (t.hasAttribute('data-img')) { s.showImg = true; render(); }
      else if (t.hasAttribute('data-flag')) { s.msg = null; s.panel = s.panel === 'report' ? null : 'report'; render(); fixButtons(); }
      else if (t.hasAttribute('data-note')) { s.msg = null; s.panel = 'note'; render(); var ta = document.getElementById('sxNote'); if (ta) ta.focus(); }
      else if (t.hasAttribute('data-send-report')) {
        if (!online()) return needNet(s);
        var r = app.querySelector('input[name=sxReason]:checked'), note = document.getElementById('sxRepNote');
        t.disabled = true;
        send(U.report, {qid: q.id, reason: r ? r.value : 'other', note: note ? note.value : ''}).then(function () {
          s.panel = null; s.reported = true; s.msg = '<i class="fas fa-circle-check"></i> Thanks — your teachers will check this question.'; s.msgCls = 'ok'; render();
        }).catch(function () { t.disabled = false; needNet(s); });
      }
      else if (t.hasAttribute('data-fmt') || t.hasAttribute('data-fmt-yes') || t.hasAttribute('data-fmt-no')) {
        if (!online()) return needNet(s);
        var act = t.hasAttribute('data-fmt') ? 'propose' : (t.hasAttribute('data-fmt-yes') ? 'accept' : 'reject');
        var fnote = document.getElementById('sxRepNote');
        t.disabled = true; t.innerHTML = act === 'propose' ? '<i class="fas fa-spinner fa-spin"></i> Fixing…' : t.innerHTML;
        if (act === 'propose') { var rr = app.querySelector('input[name=sxReason]:checked'); s.fmtReason = rr ? rr.value : 'broken_text'; }
        send(U.fmt, {action: act, qid: q.id, fix_id: s.fix ? s.fix.fix_id : null, note: fnote ? fnote.value : '', reason: s.fmtReason || 'broken_text'}).then(function (r) {
          if (act === 'propose' && r.status === 'preview') { s.fix = r; s.panel = 'fmt'; s.msg = null; render(); math(app); return; }
          if (act === 'accept' && r.status === 'applied' && s.fix) {      // show the fixed version straight away
            q.html = s.fix.after.text;
            s.fix.after.options.forEach(function (o) { q.options.forEach(function (x) { if (x[0] === o.letter) x[1] = o.html; }); });
          }
          if (act === 'reject') s.reported = true;
          s.fix = null; s.panel = null; s.msg = esc(r.message || ''); s.msgCls = r.status === 'applied' || r.status === 'reported' ? 'ok' : 'bad'; render(); math(app);
        }).catch(function () { t.disabled = false; needNet(s); });
      }
      else if (t.hasAttribute('data-pic') || t.hasAttribute('data-pic-yes') || t.hasAttribute('data-pic-no')) {
        if (!online()) return needNet(s);
        var pact = t.hasAttribute('data-pic') ? 'propose' : (t.hasAttribute('data-pic-yes') ? 'accept' : 'reject');
        var pnote = document.getElementById('sxRepNote');
        t.disabled = true; if (pact === 'propose') t.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Making it clearer…';
        send(U.pic, {action: pact, qid: q.id, fix_id: s.pic ? s.pic.fix_id : null, choice: s.pick || '', note: pnote ? pnote.value : ''}).then(function (r) {
          if (pact === 'propose' && r.status === 'preview') { s.pic = r; s.pick = r.choices.length === 1 ? r.choices[0].key : ''; s.panel = 'pic'; s.msg = null; render(); return; }
          if (pact === 'accept' && r.status === 'applied' && s.pic) {
            var ch = s.pic.choices.filter(function (c) { return c.key === s.pick; })[0];
            if (ch) { q.image = ch.url; s.showImg = true; }
          }
          if (pact === 'reject') s.reported = true;
          s.pic = null; s.pick = ''; s.panel = null; s.msg = esc(r.message || ''); s.msgCls = r.status === 'applied' || r.status === 'reported' ? 'ok' : 'bad'; render();
        }).catch(function () { t.disabled = false; needNet(s); });
      }
      else if (t.hasAttribute('data-save-note')) {
        if (!online()) return needNet(s);
        var ta2 = document.getElementById('sxNote'); t.disabled = true;
        send(U.note, {qid: q.id, text: ta2 ? ta2.value : ''}).then(function (r) {
          q.note = r.note || ''; s.panel = null; s.msg = q.note ? '<i class="fas fa-circle-check"></i> Note saved — you\'ll see it when this question comes back.' : 'Note removed.'; s.msgCls = 'ok'; render();
        }).catch(function () { t.disabled = false; needNet(s); });
      }
      else if (t.hasAttribute('data-rev-why')) {
        var rk = +t.getAttribute('data-rev-why'), rq = ITEMS[rk], rs = state[rk];
        var redraw = function () {
          var el = document.getElementById('sxRv' + rk); if (!el) return;
          var tmp = document.createElement('div'); tmp.innerHTML = revItem(rq, rk); el.replaceWith(tmp.firstChild); math(document.getElementById('sxRv' + rk));
        };
        if (!online()) { rs.whyMsg = 'Explanations need a connection.'; rs.whyCls = 'bad'; return redraw(); }
        rs.whyLoading = true; redraw();
        send(U.explain, {qid: rq.id}).then(function (r) {
          rs.whyLoading = false;
          if (r.html) { rq.explain = r.html; rq.explain_ai = !!r.ai; }
          else if (r.error === 'disputed') { rs.whyMsg = '<i class="fas fa-triangle-exclamation"></i> The marked answer to this question may be wrong — your teachers have been asked to check it.'; rs.whyCls = 'bad'; }
          else if (r.error === 'novel' || r.error === 'needs_text') { rs.whyMsg = 'This one depends on the set text, so it can\'t be explained automatically — ask your teacher.'; }
          else if (r.error === 'limit') { rs.whyMsg = 'You\'ve asked for a lot of explanations today — try again tomorrow, or ask your teacher.'; }
          else { rs.whyMsg = 'Couldn\'t get an explanation just now — try again later.'; }
          redraw();
        }).catch(function () { rs.whyLoading = false; rs.whyMsg = 'Couldn\'t get an explanation just now — try again later.'; redraw(); });
      }
      else if (t.hasAttribute('data-why')) {
        if (!online()) { s.whyMsg = 'Explanations need a connection.'; s.whyCls = 'bad'; return render(); }
        s.whyLoading = true; render();
        send(U.explain, {qid: q.id}).then(function (r) {
          s.whyLoading = false;
          if (r.html) { q.explain = r.html; q.explain_ai = !!r.ai; }
          else if (r.error === 'disputed') { s.whyMsg = '<i class="fas fa-triangle-exclamation"></i> The marked answer to this question may be wrong — your teachers have been asked to check it.'; s.whyCls = 'bad'; }
          else if (r.error === 'novel' || r.error === 'needs_text') { s.whyMsg = 'This one depends on the set text, so it can\'t be explained automatically — find the part of the book it asks about, or ask your teacher.'; }
          else if (r.error === 'limit') { s.whyMsg = 'You\'ve asked for a lot of explanations today — try again tomorrow, or ask your teacher.'; }
          else { s.whyMsg = 'Couldn\'t get an explanation just now — try again later.'; }
          render();
        }).catch(function () { s.whyLoading = false; s.whyMsg = 'Couldn\'t get an explanation just now — try again later.'; render(); });
      }
      else if (t.hasAttribute('data-bm')) {
        if (!online()) return needNet(s);
        q.bookmarked = !q.bookmarked; t.classList.toggle('on', q.bookmarked); t.setAttribute('aria-pressed', q.bookmarked);
        send(U.bookmark, {qid: q.id}).then(function (r) { q.bookmarked = r.bookmarked; t.classList.toggle('on', r.bookmarked); }).catch(function () {});
      }
    });
    document.addEventListener('keydown', function (e) {
      if (finished || e.target.closest('input,textarea,select')) return;
      var k = e.key.toUpperCase();
      if ((k === 'S' || k === 'G') && ASK_SURE) { var c = app.querySelector('[data-sure="' + (k === 'S' ? '1' : '0') + '"]'); if (c) { e.preventDefault(); c.click(); } return; }
      if ('ABCDE'.indexOf(k) >= 0 && k.length === 1) { var b = app.querySelector('[data-opt="' + k + '"]:not(:disabled)'); if (b) { e.preventDefault(); b.click(); } }
      else if (e.key === 'Enter' || e.key === 'ArrowRight') { var n = app.querySelector('[data-next]'); if (n) { e.preventDefault(); n.click(); } }
      else if (e.key === 'ArrowLeft') { var p = app.querySelector('[data-prev]:not(:disabled)'); if (p) { e.preventDefault(); p.click(); } }
    });
    if (MODE === 'drill') {
      var pill = document.getElementById('sxPace');
      if (pill) setInterval(function () {
        if (finished || state[i].done || viewIdx !== i) { pill.classList.remove('warn'); return; }
        var t = secondsOn(i); pill.querySelector('span').textContent = t + 's / ' + PACE + 's';
        pill.classList.toggle('warn', t > PACE);
      }, 500);
    }
    if (MODE === 'quiz') {
      startTimer();
      window.addEventListener('beforeunload', function (e) { if (!finished && answered()) { e.preventDefault(); e.returnValue = ''; } });
    }
    render();
  }

  window.StudySession = {start: start, flush: flush, queued: function () { return readQueue().length; }};
})();
