/* Exam Kit — the teacher's dashboard, opened on the teacher's own phone at
 * http://127.0.0.1:8080/t (the kit only answers /t from the phone itself). */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var LABEL = {none: 'Not logged in', paper: 'Has paper', writing: 'Writing', done: 'Submitted'};
  var stateTimer = null, last = null;

  function show(id) { ['tImport', 'tDash', 'tScan'].forEach(function (s) { $(s).hidden = s !== id; }); }

  function refresh() {
    return fetch('/t/api/state', {cache: 'no-store'}).then(function (r) { return r.json(); }).then(function (s) {
      last = s;
      if (!s.loaded) { if ($('tScan').hidden) show('tImport'); return; }
      if ($('tScan').hidden && $('tDash').hidden && !importing) show('tDash');
      $('dExam').textContent = s.exam.name;
      $('dCode').textContent = s.code;
      $('dHot').checked = !!s.hotspot_only;
      var nets = (s.router_nets || []).join(', ');
      $('dHotInfo').textContent = s.hotspot_only
        ? (nets ? 'On: devices on the Wi-Fi router this phone is connected to (' + nets + ') are refused. Phones on your hotspot can still come in.'
                : 'On: this phone is not connected to any Wi-Fi router now, so only your hotspot can be used anyway.')
        : 'Off: any device on a network this phone is on can reach the login page' + (nets ? ' (including the Wi-Fi router ' + nets + ')' : '') + '. Turn on to allow only your hotspot.';
      var canUp = !!(s.origin && s.exam && s.exam.id);
      if (canUp) $('dUpload').href = s.origin + '/mock-jamb/exam/' + s.exam.id + '/offline#from-kit';
      $('dUpload').hidden = !canUp;
      $('dUploadOld').hidden = canUp;
      var hot = s.addresses || [], rtr = s.router_addresses || [];
      $('dAddr').textContent = hot[0] ? 'http://' + hot[0] + ':' + s.port
        : (rtr[0] ? 'http://' + rtr[0] + ':' + s.port : 'turn the hotspot on');
      $('dAddrWhere').textContent = hot[0] ? 'On your hotspot' : (rtr[0] ? 'On your Wi-Fi router' : '');
      $('dAddrRouter').hidden = !(hot[0] && rtr[0]);
      if (hot[0] && rtr[0]) $('dAddrRouterIp').textContent = 'http://' + rtr[0] + ':' + s.port;
      var c = {paper: 0, writing: 0, done: 0};
      s.students.forEach(function (st) { if (c[st.state] !== undefined) c[st.state]++; });
      $('nAll').textContent = s.students.length;
      $('nPaper').textContent = c.paper + c.writing + c.done;
      $('nWriting').textContent = c.writing;
      $('nDone').textContent = c.done;
      rows();
    }).catch(function () { });
  }

  function rows() {
    if (!last || !last.students) return;
    var f = $('dFind').value.trim().toLowerCase(), body = $('dRows');
    var order = {done: 0, writing: 1, paper: 2, none: 3};
    var list = last.students.filter(function (st) {
      return !f || st.name.toLowerCase().indexOf(f) >= 0 || st.sid.toLowerCase().indexOf(f) >= 0;
    }).sort(function (a, b) { return order[a.state] - order[b.state] || a.name.localeCompare(b.name); });
    body.innerHTML = '';
    list.forEach(function (st) {
      var tr = document.createElement('tr');
      tr.innerHTML = '<td></td><td class="hide-sm"></td><td><span class="st-s"></span></td><td class="hide-sm"></td>';
      tr.children[0].textContent = st.name;
      tr.children[1].textContent = st.sid;
      var s = tr.querySelector('.st-s'); s.className = 'st-s ' + st.state;
      s.textContent = LABEL[st.state] + (st.state === 'done' ? (st.via === 'qr' ? ' (QR)' : ' (Wi-Fi)') : '');
      tr.children[3].textContent = st.state === 'none' || st.state === 'paper' ? '' : st.answered + ' / ' + st.n;
      if (st.locked) {      // too many wrong passwords/PINs: let them try again
        var u = document.createElement('button');
        u.className = 'unl'; u.type = 'button'; u.textContent = 'Locked · Unlock';
        u.onclick = function () {
          u.disabled = true;
          fetch('/t/api/unlock', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({sid: st.sid})})
            .then(function () { refresh(); });
        };
        s.parentNode.appendChild(u);
      }
      body.appendChild(tr);
    });
  }

  // ---- import ----------------------------------------------------------------
  $('tLoad').onclick = function () {
    var f = $('tFile').files[0];
    if (!f) { $('tMsg').textContent = 'Choose the package file first.'; return; }
    if (last && last.loaded && last.results > 0 &&
        !confirm('Loading a new exam keeps the old results file, but students will log in to the new exam. Continue?')) return;
    $('tMsg').textContent = ''; $('tLoad').disabled = true; $('tBarW').hidden = false;
    var x = new XMLHttpRequest();
    x.open('POST', '/t/api/import');
    x.upload.onprogress = function (e) { if (e.lengthComputable) $('tBar').style.width = Math.round(100 * e.loaded / e.total) + '%'; };
    x.onload = function () {
      $('tLoad').disabled = false; $('tBarW').hidden = true;
      var j = {}; try { j = JSON.parse(x.responseText); } catch (e) { }
      if (x.status === 200 && j.ok) { importing = false; refresh(); show('tDash'); }
      else $('tMsg').textContent = j.error || 'That file could not be loaded.';
    };
    x.onerror = function () { $('tLoad').disabled = false; $('tMsg').textContent = 'Loading failed.'; };
    x.send(f);
  };
  var importing = false;
  $('dNew').onclick = function () { importing = true; show('tImport'); };
  $('dFind').oninput = rows;
  $('dHot').onchange = function () {
    var on = $('dHot').checked;
    fetch('/t/api/settings', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({hotspot_only: on})})
      .then(function () { refresh(); });
  };

  // ---- QR scanning ------------------------------------------------------------
  var stream = null, scanning = false, seen = {}, detector = null;
  $('dScan').onclick = startScan;
  $('sBack').onclick = stopScan;

  function startScan() {
    show('tScan');
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      $('sLast').textContent = 'This browser cannot use the camera. Open this page in Chrome.'; return;
    }
    if ('BarcodeDetector' in window) { try { detector = new BarcodeDetector({formats: ['qr_code']}); } catch (e) { detector = null; } }
    navigator.mediaDevices.getUserMedia({video: {facingMode: 'environment'}}).then(function (s) {
      stream = s; var v = $('sVideo'); v.srcObject = s; v.play(); scanning = true; loop();
    }).catch(function () { $('sLast').textContent = 'Allow the camera to scan codes.'; });
  }
  function stopScan() {
    scanning = false;
    if (stream) stream.getTracks().forEach(function (t) { t.stop(); });
    stream = null; show('tDash'); refresh();
  }
  var canvas = document.createElement('canvas'), ctx = canvas.getContext('2d', {willReadFrequently: true});
  function loop() {
    if (!scanning) return;
    var v = $('sVideo');
    if (v.readyState >= 2) {
      if (detector) {
        detector.detect(v).then(function (codes) { if (codes[0]) got(codes[0].rawValue); }).catch(function () { })
          .then(function () { setTimeout(loop, 250); });
        return;
      }
      var w = Math.min(640, v.videoWidth), h = Math.round(v.videoHeight * w / v.videoWidth);
      canvas.width = w; canvas.height = h; ctx.drawImage(v, 0, 0, w, h);
      var code = window.jsQR && jsQR(ctx.getImageData(0, 0, w, h).data, w, h, {inversionAttempts: 'dontInvert'});
      if (code) got(code.data);
    }
    setTimeout(loop, 250);
  }
  function got(text) {
    if (!text || seen[text]) return;
    seen[text] = true;
    fetch('/t/api/qr', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({text: text})})
      .then(function (r) { return r.json(); }).then(function (j) {
        var p = $('sLast');
        if (j.ok) {
          p.className = 'pill good'; p.textContent = '✓ ' + j.name + ' saved';
          var li = document.createElement('li'); li.textContent = '✓ ' + j.name; $('sList').insertBefore(li, $('sList').firstChild);
          if (navigator.vibrate) navigator.vibrate(120);
        } else { p.className = 'pill warn'; p.textContent = j.error || 'Not a result code'; delete seen[text]; }
      }).catch(function () { delete seen[text]; });
  }

  refresh().then(function () { if (!last || !last.loaded) show('tImport'); });
  stateTimer = setInterval(function () { if ($('tScan').hidden) refresh(); }, 3000);
})();
