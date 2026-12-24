/* Question pictures everywhere on the site (question banks, reported
   questions, study, CBT and mock papers, reviews, results): scanned
   diagrams are often small files, so any real picture fills the width
   (up to 640px), and tapping it opens it large; tap again to zoom in.
   Tiny inline symbols, and pictures inside forms (edit previews), are left alone. */
(function () {
  if (window.__qpic) return; window.__qpic = 1;
  var SEL = 'img[data-qfig],img[data-qpic],img.sx-img,img.qr-img,img.cb-img,img.qb-img,img.fc-img,.q-figure img';
  var css = document.createElement('style');
  css.textContent =
    '.qpic-fit{display:block!important;width:100%!important;max-width:640px!important;height:auto!important;max-height:none!important;cursor:zoom-in}' +
    '.qpic-zoom{position:fixed;inset:0;z-index:4000;background:rgba(15,23,42,.94);overflow:hidden;touch-action:none;user-select:none;-webkit-user-select:none}' +
    '.qpic-zoom img{position:absolute;left:0;top:0;transform-origin:0 0;background:#fff;max-width:none;max-height:none;will-change:transform;cursor:zoom-in}' +
    '.qpic-zoom.zoomed img{cursor:grab}' +
    '.qpic-zoom .x{position:fixed;top:12px;right:14px;z-index:2;color:#fff;background:#0f172a;border:1px solid #475569;border-radius:999px;padding:7px 14px;font:700 14px system-ui,sans-serif;cursor:pointer}' +
    '.qpic-zoom .hint{position:fixed;bottom:14px;left:0;right:0;text-align:center;color:#cbd5e1;font:13px system-ui,sans-serif;pointer-events:none}';
  document.head.appendChild(css);
  function fit(im) {
    if (im.__qpic || im.closest('form,.qpic-zoom')) return;
    var go = function () { if (im.naturalWidth >= 80 && im.naturalHeight >= 40) { im.__qpic = 1; im.classList.add('qpic-fit'); } };
    if (im.complete && im.naturalWidth) go(); else im.addEventListener('load', go, { once: true });
  }
  function scan(root) { (root || document).querySelectorAll(SEL).forEach(fit); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function () { scan(); }); else scan();
  new MutationObserver(function (ms) {
    ms.forEach(function (m) { m.addedNodes.forEach(function (n) {
      if (n.nodeType !== 1) return;
      if (n.matches && n.matches(SEL)) fit(n); else if (n.querySelectorAll) scan(n);
    }); });
  }).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener('click', function (e) {
    var im = e.target;
    if (!im || im.tagName !== 'IMG' || !im.classList.contains('qpic-fit')) return;
    if (im.classList.contains('fc-img') || im.closest('a,button,label,.opt,.option,[data-pick]')) return;   // flash cards flip on tap
      // a picture that is itself an answer choice
    e.preventDefault(); e.stopPropagation();
    open(im.currentSrc || im.src);
  }, true);

  /* Full-screen viewer: pinch (two fingers) or the mouse wheel to zoom,
     drag to move around, tap or click to zoom in and out, Close / Esc /
     a tap outside the picture to leave. */
  function open(src) {
    var z = document.createElement('div');
    z.className = 'qpic-zoom';
    z.setAttribute('role', 'dialog'); z.setAttribute('aria-label', 'Picture, enlarged');
    z.innerHTML = '<button type="button" class="x">Close \u2715</button><img alt="Picture, enlarged" draggable="false">' +
      '<div class="hint">' + (('ontouchstart' in window) ? 'Pinch to zoom, drag to move, tap to zoom in or out' : 'Scroll to zoom, drag to move, click to zoom in or out') + '</div>';
    var img = z.querySelector('img');
    var base = 1, s = 1, x = 0, y = 0, MAX = 8;
    var W = function () { return z.clientWidth; }, H = function () { return z.clientHeight; };
    function clamp() {
      var w = img.naturalWidth * base * s, h = img.naturalHeight * base * s;
      x = w <= W() ? (W() - w) / 2 : Math.min(0, Math.max(W() - w, x));
      y = h <= H() ? (H() - h) / 2 : Math.min(0, Math.max(H() - h, y));
    }
    function draw() { clamp(); img.style.transform = 'translate(' + x + 'px,' + y + 'px) scale(' + base * s + ')'; z.classList.toggle('zoomed', s > 1.01); }
    function zoomAt(ns, cx, cy) {         // keep the point under the fingers / pointer still
      ns = Math.max(1, Math.min(MAX, ns));
      x = cx - (cx - x) * ns / s; y = cy - (cy - y) * ns / s; s = ns; draw();
    }
    function fit() {
      base = Math.min(W() / img.naturalWidth, (H() - 40) / img.naturalHeight);
      if (img.naturalWidth * base < W() * .9 && img.naturalHeight * base < H() * .9) base = Math.min(W() * .95 / img.naturalWidth, (H() - 40) / img.naturalHeight);
      s = 1; draw();
    }
    img.addEventListener('load', fit);
    img.src = src;
    // touch: pinch with two fingers, drag with one, tap to toggle
    var pts = {}, start = null, moved = false;
    function list() { return Object.keys(pts).map(function (k) { return pts[k]; }); }
    z.addEventListener('pointerdown', function (ev) {
      if (ev.target.classList.contains('x')) return;
      pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY }; moved = false;
      z.setPointerCapture && z.setPointerCapture(ev.pointerId);
      var p = list();
      start = p.length === 2
        ? { d: Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y), s: s, cx: (p[0].x + p[1].x) / 2, cy: (p[0].y + p[1].y) / 2, x: x, y: y }
        : { px: ev.clientX, py: ev.clientY, x: x, y: y, onImg: ev.target === img };
    });
    z.addEventListener('pointermove', function (ev) {
      if (!pts[ev.pointerId] || !start) return;
      pts[ev.pointerId] = { x: ev.clientX, y: ev.clientY };
      var p = list();
      if (p.length === 2 && start.d) {
        moved = true;
        var d = Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
        var cx = (p[0].x + p[1].x) / 2, cy = (p[0].y + p[1].y) / 2;
        var ns = Math.max(1, Math.min(MAX, start.s * d / start.d));
        x = cx - (start.cx - start.x) * ns / start.s; y = cy - (start.cy - start.y) * ns / start.s; s = ns; draw();
      } else if (p.length === 1 && start.px != null) {
        var dx = ev.clientX - start.px, dy = ev.clientY - start.py;
        if (Math.abs(dx) + Math.abs(dy) > 6) moved = true;
        if (moved && s > 1.01) { x = start.x + dx; y = start.y + dy; draw(); }
      }
    });
    function up(ev) {
      var was = start; delete pts[ev.pointerId];
      var left = list();
      if (left.length === 1) { start = { px: left[0].x, py: left[0].y, x: x, y: y }; moved = true; return; }
      start = null;
      if (left.length || moved || !was || was.d) return;
      if (ev.type === 'pointercancel') return;
      if (was.onImg) zoomAt(s > 1.01 ? 1 : 2.5, ev.clientX, ev.clientY);   // tap the picture: zoom in / out
      else close();                                                        // tap outside it: leave
    }
    z.addEventListener('pointerup', up);
    z.addEventListener('pointercancel', up);
    z.addEventListener('wheel', function (ev) { ev.preventDefault(); zoomAt(s * Math.exp(-ev.deltaY * .0025), ev.clientX, ev.clientY); }, { passive: false });
    function close() { z.remove(); document.removeEventListener('keydown', key); window.removeEventListener('resize', fit); }
    function key(k) { if (k.key === 'Escape') close(); }
    z.querySelector('.x').addEventListener('click', close);
    document.addEventListener('keydown', key);
    window.addEventListener('resize', fit);
    document.body.appendChild(z);
  }
})();
