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
    '.qpic-zoom{position:fixed;inset:0;z-index:4000;background:rgba(15,23,42,.94);overflow:auto;display:flex;flex-direction:column;cursor:zoom-out}' +
    '.qpic-zoom img{display:block;margin:auto;width:min(100%,1100px);background:#fff;cursor:zoom-in}.qpic-zoom.big img{width:250%;max-width:none;cursor:zoom-out}' +
    '.qpic-zoom .x{position:fixed;top:12px;right:14px;color:#fff;background:#0f172a;border:1px solid #475569;border-radius:999px;padding:7px 14px;font:700 14px system-ui,sans-serif}' +
    '.qpic-zoom .hint{position:fixed;bottom:14px;left:0;right:0;text-align:center;color:#cbd5e1;font:13px system-ui,sans-serif}';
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
    var z = document.createElement('div');
    z.className = 'qpic-zoom';
    z.innerHTML = '<span class="x">Close \u2715</span><img alt="Picture, enlarged"><div class="hint">Tap the picture to zoom in or out</div>';
    z.querySelector('img').src = im.currentSrc || im.src;
    z.addEventListener('click', function (ev) { if (ev.target.tagName === 'IMG') z.classList.toggle('big'); else z.remove(); });
    document.addEventListener('keydown', function esc(k) { if (k.key === 'Escape') { z.remove(); document.removeEventListener('keydown', esc); } });
    document.body.appendChild(z);
  }, true);
})();
