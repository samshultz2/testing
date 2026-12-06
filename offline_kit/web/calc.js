/* Exam Kit — the basic JAMB-style calculator (digits, + − × ÷, =, AC, ⌫, ±;
 * no square root, trig or memory, like the UTME CBT's), for calculation
 * subjects. Mirrors templates/mock_jamb/_jamb_calc.html on the website. */
(function (root) {
  'use strict';
  // same list as utils/mock_jamb_sitting._CALC_SUBJECTS
  var CALC = ['mathematics', 'furthermathematics', 'physics', 'chemistry', 'economics', 'accounting',
              'accounts', 'principlesofaccounts', 'financialaccounting', 'geography'];
  function isCalcSubject(name) { return CALC.indexOf(String(name || '').toLowerCase().replace(/[^a-z0-9]/g, '')) >= 0; }

  function attach(toggle) {
    var el = document.getElementById('jcCalc'), scr = document.getElementById('jcScr');
    if (!el || el.getAttribute('data-ready')) return;
    el.setAttribute('data-ready', '1');
    var cur = '0', prev = null, op = null, fresh = true;
    function show() { scr.textContent = cur; }
    function clearAll() { cur = '0'; prev = null; op = null; fresh = true; show(); }
    function num(d) {
      if (cur === 'Error') { cur = '0'; fresh = true; }
      if (fresh || cur === '0') { cur = (d === '.' ? '0.' : d); fresh = false; }
      else { if (d === '.' && cur.indexOf('.') >= 0) return; if (cur.replace(/[-.]/g, '').length >= 14) return; cur += d; }
      show();
    }
    function compute(a, b, o) {
      a = parseFloat(a); b = parseFloat(b); var r;
      if (o === '+') r = a + b; else if (o === '-') r = a - b; else if (o === '*') r = a * b;
      else if (o === '/') r = (b === 0 ? NaN : a / b); else return String(b);
      if (!isFinite(r)) return 'Error';
      return String(Math.round((r + Number.EPSILON) * 1e10) / 1e10);
    }
    function setOp(o) {
      if (cur === 'Error') return;
      if (op !== null && !fresh) { cur = compute(prev, cur, op); show(); if (cur === 'Error') { op = null; prev = null; return; } }
      prev = cur; op = o; fresh = true;
    }
    function equals() { if (op === null || cur === 'Error') return; cur = compute(prev, cur, op); op = null; prev = null; fresh = true; show(); }
    function back() { if (fresh || cur === 'Error') return; cur = cur.length > 1 ? cur.slice(0, -1) : '0'; if (cur === '-' || cur === '') cur = '0'; show(); }
    function sign() { if (cur === '0' || cur === 'Error') return; cur = cur.charAt(0) === '-' ? cur.slice(1) : '-' + cur; show(); }
    function press(k) {
      if (k === 'ac') clearAll(); else if (k === 'back') back(); else if (k === 'pm') sign(); else if (k === '=') equals();
      else if (k === '+' || k === '-' || k === '*' || k === '/') setOp(k); else num(k);
    }
    el.querySelectorAll('button[data-k]').forEach(function (b) { b.addEventListener('click', function () { press(b.getAttribute('data-k')); }); });
    document.addEventListener('keydown', function (e) {
      if (!el.classList.contains('open') || e.ctrlKey || e.metaKey || e.altKey) return;
      var t = e.target; if (t && /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) return;
      var map = {'Enter': '=', '=': '=', 'Backspace': 'back', 'Escape': 'ac', 'Delete': 'ac'};
      var k = /^[0-9.+\-*\/]$/.test(e.key) ? e.key : map[e.key];
      if (!k) return;
      e.preventDefault(); press(k);
    });
    function sync() { var o = el.classList.contains('open'); toggle.classList.toggle('on', o); toggle.setAttribute('aria-expanded', o ? 'true' : 'false'); }
    function place(L, T) {
      var w = el.offsetWidth || 244, h = el.offsetHeight || 340;
      el.style.right = 'auto'; el.style.bottom = 'auto';
      el.style.left = Math.max(0, Math.min(window.innerWidth - w, L)) + 'px';
      el.style.top = Math.max(0, Math.min(window.innerHeight - h, T)) + 'px';
    }
    toggle.addEventListener('click', function () { el.classList.toggle('open'); sync(); });
    document.getElementById('jcClose').addEventListener('click', function () { el.classList.remove('open'); sync(); });
    var head = document.getElementById('jcHead'), drag = false, dx = 0, dy = 0;
    function begin(x, y) { var r = el.getBoundingClientRect(); drag = true; dx = x - r.left; dy = y - r.top; place(r.left, r.top); }
    function move(x, y) { if (drag) place(x - dx, y - dy); }
    function end() { drag = false; }
    head.addEventListener('mousedown', function (e) { if (e.target.closest('button')) return; begin(e.clientX, e.clientY); e.preventDefault(); });
    document.addEventListener('mousemove', function (e) { move(e.clientX, e.clientY); });
    document.addEventListener('mouseup', end);
    head.addEventListener('touchstart', function (e) { if (e.target.closest('button')) return; var t = e.touches[0]; begin(t.clientX, t.clientY); }, {passive: true});
    document.addEventListener('touchmove', function (e) { if (drag) { var t = e.touches[0]; move(t.clientX, t.clientY); } }, {passive: true});
    document.addEventListener('touchend', end);
    sync();
    return {hide: function () { el.classList.remove('open'); sync(); }};
  }

  root.KitCalc = {isCalcSubject: isCalcSubject, attach: attach};
})(this);
