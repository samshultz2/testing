/* Exam Kit — the Mock JAMB on a student's phone, served by the teacher's
 * phone over its hotspot. After log-in the whole paper (locked) and its
 * figures are saved on this phone, so the exam runs with no network at all.
 * Answers are kept on the phone after every tap, sent to the teacher's phone
 * whenever it can be reached, and shown as a QR code at the end. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var ST_KEY = 'ek_state';
  var state = null;          // {t,i,id,name,key,nonce,lock,minutes,exam,n,code,started,submitted,answers,flags,synced}
  var paper = null;          // the unlocked paper
  var images = {};           // asset name -> data URL
  var current = {s: 0, q: 0};
  var syncTimer = null, tickTimer = null;

  // ---- storage --------------------------------------------------------------
  function save() { try { localStorage.setItem(ST_KEY, JSON.stringify(state)); } catch (e) { } }
  function load() { try { return JSON.parse(localStorage.getItem(ST_KEY) || 'null'); } catch (e) { return null; } }

  var dbp = null;
  function db() {
    if (dbp) return dbp;
    dbp = new Promise(function (ok, bad) {
      var r = indexedDB.open('examkit', 1);
      r.onupgradeneeded = function () { r.result.createObjectStore('kv'); };
      r.onsuccess = function () { ok(r.result); };
      r.onerror = function () { bad(r.error); };
    });
    return dbp;
  }
  function idbSet(k, v) {
    return db().then(function (d) {
      return new Promise(function (ok, bad) {
        var tx = d.transaction('kv', 'readwrite'); tx.objectStore('kv').put(v, k);
        tx.oncomplete = function () { ok(); }; tx.onerror = function () { bad(tx.error); };
      });
    });
  }
  function idbGet(k) {
    return db().then(function (d) {
      return new Promise(function (ok, bad) {
        var r = d.transaction('kv').objectStore('kv').get(k);
        r.onsuccess = function () { ok(r.result); }; r.onerror = function () { bad(r.error); };
      });
    });
  }

  // ---- network --------------------------------------------------------------
  function api(path, body, ms) {
    var ctl = window.AbortController ? new AbortController() : null;
    var to = setTimeout(function () { if (ctl) ctl.abort(); }, ms || 15000);
    var opt = {cache: 'no-store', signal: ctl ? ctl.signal : undefined};
    if (body !== undefined) { opt.method = 'POST'; opt.headers = {'Content-Type': 'application/json'}; opt.body = JSON.stringify(body); }
    return fetch(path, opt).then(function (r) { clearTimeout(to); return r; },
      function (e) { clearTimeout(to); throw e; });
  }

  function show(id) {
    ['scLogin', 'scLoad', 'scReady', 'scExam', 'scDone'].forEach(function (s) { $(s).hidden = s !== id; });
    window.scrollTo(0, 0);
  }

  // ---- 1. log in ------------------------------------------------------------
  var roster = null, picked = null;

  function startLogin() {
    show('scLogin');
    api('/api/info', undefined, 8000).then(function (r) { return r.json(); }).then(function (j) {
      if (j.exam) { $('lgExam').textContent = j.exam.name; $('lgSchool').textContent = j.exam.school || ''; }
      if (!j.ready) { $('lgMsg').textContent = 'The teacher has not loaded the exam yet. Wait a moment and try again.'; }
    }).catch(function () { });
    // The name list (an older Exam Kit app has none: then students type their ID).
    api('/api/students', undefined, 8000).then(function (r) { if (!r.ok) throw r; return r.json(); }).then(function (j) {
      roster = (j.students || []).slice().sort(function (a, b) {
        return (a.cls || '').localeCompare(b.cls || '') || a.name.localeCompare(b.name);
      });
      if (roster.length) pickMode(); else manualMode();
    }).catch(function () { manualMode(); });
    $('lgFind').oninput = names;
    $('lgManual').onclick = manualMode;
    $('lgChange').onclick = function () { picked = null; $('lgPw').value = ''; $('lgMsg').textContent = ''; pickMode(); };
    $('lgForm').onsubmit = function (ev) {
      ev.preventDefault();
      var btn = $('lgBtn'); btn.disabled = true; $('lgMsg').textContent = '';
      var sid = picked ? picked.sid : $('lgSid').value.trim(), pw = $('lgPw').value;
      if (!sid) { btn.disabled = false; $('lgMsg').textContent = 'Type your Student ID.'; return; }
      if (!pw) { btn.disabled = false; $('lgMsg').textContent = 'Type your password or exam PIN.'; return; }
      api('/api/login', {sid: sid, pw: pw}, 20000)
        .then(function (r) { return r.json(); })
        .then(function (j) {
          btn.disabled = false;
          if (!j.ok) { $('lgMsg').textContent = j.error || 'Could not log in.'; return; }
          var old = load();
          if (old && old.lock === j.lock && old.id === j.id) {
            old.t = j.t; state = old;               // same exam, same student: keep answers
          } else {
            state = {t: j.t, i: j.i, id: j.id, name: j.name, key: j.key, nonce: j.nonce, lock: j.lock,
                     minutes: j.minutes, exam: j.exam, n: j.n, assets: j.assets || [], prefetch: j.prefetch || [],
                     answers: {}, flags: {}, started: 0, submitted: 0, synced: false};
          }
          save();
          download();
        })
        .catch(function () { btn.disabled = false; $('lgMsg').textContent = 'Could not reach the teacher’s phone. Check you are on its Wi-Fi.'; });
    };
  }

  function pickMode() {
    $('lgPick').hidden = false; $('lgWho').hidden = true; $('lgSidWrap').hidden = true; $('lgPwWrap').hidden = true;
    $('lgFind').value = ''; names();
  }
  function manualMode() {
    picked = null;
    $('lgPick').hidden = true; $('lgWho').hidden = true; $('lgSidWrap').hidden = false; $('lgPwWrap').hidden = false;
  }
  function names() {
    var words = $('lgFind').value.toLowerCase().split(/\s+/).filter(Boolean), ul = $('lgNames');
    var list = (roster || []).filter(function (st) {
      var hay = (st.name + ' ' + st.sid).toLowerCase();
      return words.every(function (w) { return hay.indexOf(w) >= 0; });
    });
    ul.innerHTML = '';
    list.slice(0, 60).forEach(function (st) {
      var li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button'; b.innerHTML = '<b></b><small></small>';
      b.children[0].textContent = st.name;
      b.children[1].textContent = st.sid + (st.cls ? ' · ' + st.cls : '');
      b.onclick = function () { choose(st); };
      li.appendChild(b); ul.appendChild(li);
    });
    if (!list.length) {
      var li = document.createElement('li'); li.className = 'none';
      li.textContent = 'No name matches. Check the spelling, or type your Student ID instead.'; ul.appendChild(li);
    } else if (list.length > 60) {
      var more = document.createElement('li'); more.className = 'none';
      more.textContent = (list.length - 60) + ' more: type more of your name.'; ul.appendChild(more);
    }
  }
  function choose(st) {
    picked = st; $('lgMsg').textContent = '';
    $('lgWhoName').textContent = st.name;
    $('lgWhoSub').textContent = st.sid + (st.cls ? ' · ' + st.cls : '');
    $('lgPick').hidden = true; $('lgWho').hidden = false; $('lgPwWrap').hidden = false;
    $('lgPw').value = ''; $('lgPw').focus();
  }

  // ---- 2. download ------------------------------------------------------------
  function download() {
    show('scLoad'); $('ldMsg').textContent = ''; $('ldRetry').hidden = true;
    var bar = $('ldBar'), steps = 2 + state.assets.length + state.prefetch.length, done = 0;
    function step(label) { done++; bar.style.width = Math.min(100, Math.round(100 * done / steps)) + '%'; if (label) $('ldStep').textContent = label; }
    $('ldStep').textContent = 'Downloading questions';
    api('/api/paper?t=' + encodeURIComponent(state.t), undefined, 60000)
      .then(function (r) { if (!r.ok) throw new Error('paper ' + r.status); return r.arrayBuffer(); })
      .then(function (buf) { step('Saving your paper'); return idbSet('paper', new Uint8Array(buf)); })
      .then(function () {
        step('Downloading figures');
        return state.assets.reduce(function (p, name) {
          return p.then(function () {
            return idbGet('img:' + name).then(function (have) {
              if (have) { step(); return; }
              return api('/' + name, undefined, 30000).then(function (r) { return r.blob(); }).then(function (b) {
                return new Promise(function (ok) { var fr = new FileReader(); fr.onload = function () { ok(fr.result); }; fr.readAsDataURL(b); });
              }).then(function (url) { step(); return idbSet('img:' + name, url); });
            });
          });
        }, Promise.resolve());
      })
      .then(function () {
        $('ldStep').textContent = 'Getting the maths symbols';
        return Promise.all(state.prefetch.map(function (u) {
          return fetch(u).then(function (r) { return r.arrayBuffer(); }).then(function () { step(); }, function () { step(); });
        }));
      })
      .then(function () { state.saved = true; save(); ready(); })
      .catch(function () {
        $('ldMsg').textContent = 'The download stopped. Stay on the teacher’s Wi-Fi and try again.';
        $('ldRetry').hidden = false; $('ldRetry').onclick = download;
      });
  }

  // ---- 3. wait for the code -------------------------------------------------------
  function ready() {
    if (state.submitted) { return done(); }
    if (state.code) { return unlockWith(state.code, true); }
    show('scReady');
    $('rdName').textContent = (state.name || '').split(' ')[0] || 'Done';
    $('rdCount').textContent = state.n; $('rdTime').textContent = state.minutes;
    $('rdGo').onclick = function () {
      var code = $('rdCode').value.replace(/\D/g, '');
      if (code.length !== 6) { $('rdMsg').textContent = 'The start code has 6 digits.'; return; }
      $('rdGo').disabled = true; $('rdMsg').textContent = 'Opening…';
      setTimeout(function () { unlockWith(code, false); }, 30);
    };
  }

  function unlockWith(code, quiet) {
    idbGet('paper').then(function (bytes) {
      if (!bytes) { state.saved = false; save(); return startLogin(); }
      var text = KitCrypto.unlock(code, state.lock, bytes);
      if (!text) {
        if (quiet) { state.code = null; save(); return ready(); }
        $('rdGo').disabled = false; $('rdMsg').textContent = 'That code is not right. Check it with your teacher.';
        return;
      }
      paper = JSON.parse(text);
      state.code = code;
      if (!state.started) state.started = Math.floor(Date.now() / 1000);
      save();
      return loadImages().then(begin);
    });
  }

  function loadImages() {
    return Promise.all(state.assets.map(function (name) {
      return idbGet('img:' + name).then(function (u) { if (u) images[name] = u; });
    }));
  }

  // ---- 4. the exam ------------------------------------------------------------
  function seeded(a, b) {                       // option order differs per student, stable on reload
    var x = (a * 2654435761 + b * 40503) >>> 0;
    return function () { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; };
  }
  function shuffled(opts, qid) {
    var r = seeded(state.id, qid), a = opts.slice();
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(r() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }

  var flat = [];          // [{s, q, passage}] per subject index
  function begin() {
    show('scExam');
    $('xTitle').textContent = state.exam || 'Mock JAMB';
    var tabs = $('xTabs'); tabs.innerHTML = '';
    flat = paper.subjects.map(function (s, si) {
      var list = [];
      s.items.forEach(function (it) {
        if (it.p) it.q.forEach(function (q) { list.push({q: q, p: it.p}); });
        else list.push({q: it.q, p: null});
      });
      var b = document.createElement('button');
      b.type = 'button'; b.setAttribute('role', 'tab');
      b.innerHTML = '<b></b><span class="cnt"></span>';
      b.querySelector('b').textContent = shortName(s.name);
      b.onclick = function () { go(si, 0); };
      tabs.appendChild(b);
      return list;
    });
    $('xTotal').textContent = paper.order.length;
    $('xPrev').onclick = function () { step(-1); };
    $('xNext').onclick = function () { step(1); };
    $('xGrid').onclick = openGrid;
    $('xClose').onclick = function () { $('xSheet').hidden = true; };
    $('xSubmit').onclick = confirmSubmit;
    // Always on screen next to the timer: opens the review panel, where the
    // student sees what is left unanswered and confirms.
    $('xSubmitTop').onclick = openGrid;
    $('xSubmitSide').onclick = confirmSubmit;
    $('xConfirmYes').onclick = function () { $('xConfirm').hidden = true; finish(); };
    $('xConfirmNo').onclick = function () { $('xConfirm').hidden = true; };
    loadMath();
    if (paper.subjects.some(function (s) { return KitCalc.isCalcSubject(s.name); })) calc = KitCalc.attach($('calcToggle'));
    go(current.s, current.q);
    tick(); tickTimer = setInterval(tick, 1000);
    syncSoon(5000);
    // Closing or reloading the tab mid-exam asks first: the page can only be
    // opened again from the teacher's phone (answers and time are kept).
    window.addEventListener('beforeunload', guard);
  }

  function shortName(n) {
    var m = {'English Language': 'English', 'Use of English': 'English', 'Mathematics': 'Maths',
             'Literature in English': 'Literature', 'Christian Religious Studies': 'CRS', 'Islamic Religious Studies': 'IRS',
             'Agricultural Science': 'Agric'};
    return m[n] || n;
  }

  function step(d) {
    var s = current.s, q = current.q + d;
    if (q < 0) { if (s > 0) { s--; q = flat[s].length - 1; } else q = 0; }
    else if (q >= flat[s].length) { if (s < flat.length - 1) { s++; q = 0; } else { q = flat[s].length - 1; openGrid(); } }
    go(s, q);
  }

  var calc = null;
  function go(s, q) {
    current = {s: s, q: q};
    // the calculator is there for calculation subjects only (as in the UTME)
    var needCalc = !!calc && KitCalc.isCalcSubject(paper.subjects[s].name);
    $('calcToggle').hidden = !needCalc;
    if (!needCalc && calc) calc.hide();
    var item = flat[s][q], main = $('xMain');
    main.innerHTML = '';
    var tabs = $('xTabs').children;
    for (var i = 0; i < tabs.length; i++) tabs[i].setAttribute('aria-selected', i === s ? 'true' : 'false');
    if (item.p) {
      var pd = document.createElement('details');
      pd.className = 'passage'; pd.open = true;
      pd.innerHTML = '<summary></summary><div class="ph"></div>';
      pd.querySelector('summary').textContent = item.p.title ? item.p.title + (item.p.kind ? ' (' + item.p.kind + ')' : '') : 'Read the passage';
      var ph = pd.querySelector('.ph');
      if (item.p.img) ph.appendChild(img(item.p.img));
      var body = document.createElement('div'); body.innerHTML = item.p.h; fixImages(body); ph.appendChild(body);
      main.appendChild(pd);
    }
    var card = document.createElement('article');
    card.className = 'q';
    var qid = item.q.id;
    card.innerHTML = '<div class="qhead"><span>Question ' + (q + 1) + ' <small>of ' + flat[s].length + ' · ' +
      escapeHtml(paper.subjects[s].name) + '</small></span><button type="button" class="flag" aria-pressed="false">Flag</button></div><div class="qh"></div><div class="opts" role="radiogroup"></div>';
    var qh = card.querySelector('.qh');
    qh.innerHTML = item.q.h; fixImages(qh);
    if (item.q.img) qh.appendChild(img(item.q.img));
    var flag = card.querySelector('.flag');
    flag.setAttribute('aria-pressed', state.flags[qid] ? 'true' : 'false');
    flag.onclick = function () { state.flags[qid] = !state.flags[qid]; if (!state.flags[qid]) delete state.flags[qid]; save(); flag.setAttribute('aria-pressed', state.flags[qid] ? 'true' : 'false'); };
    var opts = card.querySelector('.opts');
    shuffled(item.q.o, qid).forEach(function (o, k) {
      var lab = document.createElement('label');
      lab.className = 'opt' + (state.answers[qid] === o[0] ? ' on' : '');
      lab.innerHTML = '<input type="radio" name="o"><span class="mk">' + 'ABCDE'.charAt(k) + '</span><span class="ot"></span>';
      lab.querySelector('.ot').innerHTML = o[1]; fixImages(lab);
      var input = lab.querySelector('input');
      input.checked = state.answers[qid] === o[0];
      input.onchange = function () {
        state.answers[qid] = o[0]; save();
        var all = opts.querySelectorAll('.opt'); for (var i = 0; i < all.length; i++) all[i].classList.remove('on');
        lab.classList.add('on'); counts(); syncSoon(20000);
      };
      opts.appendChild(lab);
    });
    main.appendChild(card);
    $('xPrev').disabled = s === 0 && q === 0;
    counts();
    typeset(main);
  }

  function img(name) { var i = document.createElement('img'); i.alt = 'figure'; i.src = images[name] || ('/' + name); return i; }
  function fixImages(el) {
    var ims = el.querySelectorAll('img');
    for (var i = 0; i < ims.length; i++) { var n = ims[i].getAttribute('src'); if (images[n]) ims[i].src = images[n]; }
  }
  function escapeHtml(s) { return String(s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }

  function counts() {
    var n = 0;
    paper.order.forEach(function (id) { if (state.answers[id]) n++; });
    $('xDone').textContent = n;
    $('xProg').style.width = (100 * n / Math.max(1, paper.order.length)) + '%';
    var tabs = $('xTabs').children;
    flat.forEach(function (list, si) {
      var a = 0; list.forEach(function (it) { if (state.answers[it.q.id]) a++; });
      tabs[si].querySelector('.cnt').textContent = a + '/' + list.length;
    });
  }

  function openGrid() {
    var body = $('xGridBody'); body.innerHTML = '';
    flat.forEach(function (list, si) {
      var h = document.createElement('h4'); h.textContent = paper.subjects[si].name; body.appendChild(h);
      var g = document.createElement('div'); g.className = 'grid';
      list.forEach(function (it, qi) {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = qi + 1;
        if (state.answers[it.q.id]) b.className = 'a';
        if (state.flags[it.q.id]) b.className += ' f';
        b.onclick = function () { $('xSheet').hidden = true; go(si, qi); };
        g.appendChild(b);
      });
      body.appendChild(g);
    });
    var left = paper.order.filter(function (id) { return !state.answers[id]; }).length;
    $('xSubmit').textContent = left ? 'Submit my paper (' + left + ' not answered)' : 'Submit my paper';
    $('xSheet').hidden = false;
    body.scrollTop = 0;
  }

  function remaining() { return state.minutes * 60 - (Math.floor(Date.now() / 1000) - state.started); }
  function tick() {
    var r = remaining();
    if (r <= 0) { finish(); return; }
    var h = Math.floor(r / 3600), m = Math.floor(r % 3600 / 60), s = r % 60;
    $('xTimer').textContent = (h ? h + ':' + (m < 10 ? '0' : '') : '') + m + ':' + (s < 10 ? '0' : '') + s;
    $('xTimer').className = 'timer' + (r <= 300 ? ' low' : '');
  }

  function confirmSubmit() {
    var left = paper.order.filter(function (id) { return !state.answers[id]; }).length;
    $('xConfirmMsg').textContent = left
      ? 'You have ' + left + ' question' + (left === 1 ? '' : 's') + ' not answered. Submit anyway?'
      : 'Submit your paper now? You cannot change it after.';
    $('xConfirm').hidden = false;
    $('xConfirmNo').focus();
  }

  function guard(e) {
    if (state.submitted) return;
    e.preventDefault(); e.returnValue = '';
    return '';
  }

  function finish() {
    if (state.submitted) return;
    window.removeEventListener('beforeunload', guard);
    clearInterval(tickTimer);
    state.submitted = Math.floor(Date.now() / 1000);
    save();
    $('xSheet').hidden = true;
    $('xConfirm').hidden = true;
    done();
  }

  // ---- 5. results ---------------------------------------------------------------
  function answerString() {
    var order = paper ? paper.order : (state.order || []);
    return order.map(function (id) { return state.answers[id] || '-'; }).join('');
  }
  function signed() {
    var ans = answerString();
    var mac = KitCrypto.hmac16(state.key, state.nonce + '|' + state.id + '|' + state.started + '|' + (state.submitted || 0) + '|' + ans);
    return {answers: ans, mac: mac};
  }
  function qrText() {
    var s = signed();
    return ['EK1', state.nonce, state.id, state.started.toString(36), state.submitted.toString(36), s.answers, s.mac].join('.');
  }

  function sync(final) {
    if (!paper || !state.started) return Promise.resolve(false);
    var s = signed();
    return api('/api/sync', {t: state.t, i: state.i, answers: s.answers, mac: s.mac, started: state.started,
                             submitted: state.submitted || 0, final: !!final}, 10000)
      .then(function (r) { return r.json(); })
      .then(function (j) { if (j.ok && final) { state.synced = true; save(); } return !!j.ok; })
      .catch(function () { return false; });
  }
  function syncSoon(ms) {
    if (state.submitted) return;
    clearTimeout(syncTimer);
    syncTimer = setTimeout(function () { sync(false).then(function () { syncSoon(60000); }); }, ms);
  }

  function done() {
    show('scDone');
    var go = function () {
      if (!paper) {
        return idbGet('paper').then(function (bytes) {
          var text = bytes && state.code && KitCrypto.unlock(state.code, state.lock, bytes);
          if (text) paper = JSON.parse(text);
        });
      }
      return Promise.resolve();
    };
    go().then(function () {
      if (!paper) { $('dnHelp').textContent = 'Your paper could not be opened on this phone. Tell your teacher.'; return; }
      var n = 0; paper.order.forEach(function (id) { if (state.answers[id]) n++; });
      $('dnSummary').textContent = 'You answered ' + n + ' of ' + paper.order.length + ' questions.';
      drawQr();
      sentLabel();
      if (!state.synced) sync(true).then(sentLabel);
      // keep trying quietly, so walking back into the teacher's Wi-Fi is enough
      var retry = setInterval(function () {
        if (state.synced) { clearInterval(retry); return; }
        sync(true).then(sentLabel);
      }, 20000);
      $('dnShowQr').onclick = function () { qrAsked = true; sentLabel(); };
      $('dnRetry').onclick = function () { $('dnRetry').disabled = true; sync(true).then(function () { $('dnRetry').disabled = false; sentLabel(); }); };
    });
  }
  var qrAsked = false;
  function sentLabel() {
    var p = $('dnSent'), ok = !!state.synced;
    p.textContent = ok ? 'Received by the teacher’s phone' : 'Not sent yet';
    p.className = 'pill ' + (ok ? 'good' : 'warn');
    // Received: nothing more to do, so the QR code stays out of the way (a
    // teacher can still ask for it). Not received: the QR code is the way in.
    $('dnHelp').textContent = ok ? 'Your answers reached your teacher. You are done — you can close this page.'
                                 : 'Show this QR code to your teacher so they can scan it.';
    $('dnQr').hidden = ok && !qrAsked;
    $('dnShowQr').hidden = !ok || qrAsked;
    $('dnRetry').hidden = ok;
  }
  function drawQr() {
    var qr = qrcode(0, 'L');
    qr.addData(qrText(), 'Byte');
    qr.make();
    $('dnQr').innerHTML = qr.createSvgTag({cellSize: 6, margin: 3, scalable: true});
  }

  // ---- maths ----------------------------------------------------------------------
  var mathReady = false, pending = [];
  function loadMath() {
    if (window.MathJax && window.MathJax.typesetPromise) { mathReady = true; return; }
    window.MathJax = {
      tex: {inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']]},
      options: {skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']},
      chtml: {fontURL: '/app/mathjax/output/chtml/fonts/woff-v2'},
      startup: {typeset: false, ready: function () {
        MathJax.startup.defaultReady(); mathReady = true;
        pending.splice(0).forEach(function (el) { MathJax.typesetPromise([el]).catch(function () { }); });
      }}
    };
    var s = document.createElement('script'); s.src = '/app/mathjax/tex-mml-chtml.js'; s.async = true;
    document.head.appendChild(s);
  }
  function typeset(el) {
    if (!/\\\(|\\\[/.test(el.innerHTML)) return;
    if (mathReady) MathJax.typesetPromise([el]).catch(function () { }); else pending.push(el);
  }

  // ---- no copying during the exam ------------------------------------------------
  // Best effort, as on the website: blocks copy, cut, paste, right-click, text
  // selection and dragging on the exam screen (a screenshot can't be stopped).
  // The login and start-code boxes are on other screens, so they still paste.
  function inExam(e) { var t = e.target; return !$('scExam').hidden && t && t.closest && t.closest('#scExam'); }
  ['copy', 'cut', 'paste', 'contextmenu', 'selectstart', 'dragstart'].forEach(function (ev) {
    document.addEventListener(ev, function (e) { if (inExam(e)) e.preventDefault(); });
  });
  document.addEventListener('keydown', function (e) {
    var k = (e.key || '').toLowerCase();
    if ((e.ctrlKey || e.metaKey) && ['c', 'x', 'v', 'a', 's', 'p', 'u'].indexOf(k) !== -1 && !$('scExam').hidden) e.preventDefault();
  });

  // ---- start ----------------------------------------------------------------------
  state = load();
  if (state && state.saved) ready(); else startLogin();
  window.addEventListener('online', function () { if (state && state.submitted && !state.synced) sync(true).then(sentLabel); });
})();
