/*
 * MathJax loader for Mock JAMB question text, options and passages — SPA-safe.
 *
 * The admin runs a soft-navigation SPA (static/js/spa-nav.js) that swaps
 * `.page-content` via innerHTML. Two consequences this file handles:
 *   1. An inline <script nonce> re-added after a swap loses its nonce and is
 *      CSP-blocked — so the config/loader must live in THIS external 'self'
 *      script (allowed by script-src without a nonce), which spa-nav re-runs
 *      cleanly on each navigation.
 *   2. MathJax auto-typesets only once at startup, so freshly-swapped content
 *      would stay as raw LaTeX. We re-typeset after every `spa:loaded`, and once
 *      immediately whenever the library is already loaded.
 *
 * Delimiters are \( … \) and \[ … \] only (never $ … $), so a currency amount in
 * a stem is not mistaken for maths. Loaded from jsdelivr (allowed by CSP).
 */
(function () {
  'use strict';

  if (!window.MathJax) {
    window.MathJax = {
      tex: { inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']],
             // links / page styles from question text are never made: these just show their content
             macros: { href: ['{#2}', 2], url: ['{\\texttt{#1}}', 1], style: ['{#2}', 2], class: ['{#2}', 2], cssId: ['{#2}', 2], data: ['{#2}', 2], tooltip: ['{#1}', 2], toggle: ['{#1}', 1], mathtip: ['{#1}', 2] } },
      options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] },
      // Self-hosted fonts (see /static/vendor/mathjax) so the exam never depends
      // on a CDN — works offline and on networks that block jsdelivr.
      chtml: { fontURL: '/static/vendor/mathjax/output/chtml/fonts/woff-v2' }
    };
  }

  // A formula that can't break (a long fraction, a matrix) and is wider than its
  // line: shrink it a little (not below 72%), then let it scroll inside its own box
  // rather than push the page sideways.
  function fitMath(root) {
    var list = (root || document).querySelectorAll('mjx-container');
    for (var i = 0; i < list.length; i++) {
      var c = list[i], box = c.parentElement;
      while (box && getComputedStyle(box).display.indexOf('inline') === 0) box = box.parentElement;
      if (!box) continue;
      var room = box.clientWidth, w = c.getBoundingClientRect().width;
      if (!room || w <= room + 1) continue;
      c.style.fontSize = Math.max(72, Math.floor(100 * room / w)) + '%';
      if (c.getBoundingClientRect().width > room + 1) {
        c.style.display = c.getAttribute('display') === 'true' ? 'block' : 'inline-block';
        c.style.maxWidth = '100%'; c.style.overflowX = 'auto'; c.style.overflowY = 'hidden'; c.style.verticalAlign = 'middle';
      }
    }
  }
  window.fitMath = fitMath;

  // Re-typeset a node (or the whole page) after client-side DOM changes.
  // The library (~260KB) is only fetched when the page actually has maths:
  // a \( or \[ delimiter in the content, or a caller asking for it
  // (window.loadMathJax(), e.g. the formula toolbar when it opens).
  var MATH = /\\\(|\\\[/;
  function hasMath(el) {
    var root = el || document.querySelector('.page-content') || document.body;
    if (!root) return false;
    // Text nodes only, skipping <script>/<style> (inline code mentions "\(").
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: function (n) {
        var p = n.parentNode, t = p && p.nodeName;
        // ...and the formula toolbar's symbol buttons (it asks for MathJax
        // itself, once it is opened or scrolled into view).
        if (t === 'SCRIPT' || t === 'STYLE' || (p.closest && p.closest('.mx'))) return NodeFilter.FILTER_REJECT;
        return NodeFilter.FILTER_ACCEPT;
      }
    });
    for (var n = w.nextNode(); n; n = w.nextNode()) if (MATH.test(n.nodeValue)) return true;
    return false;
  }
  function loadLib() {
    if ((window.MathJax && window.MathJax.startup) || window.__mjLoading) return;
    // Into <head> so it survives .page-content swaps. It auto-typesets on startup.
    window.__mjLoading = true;
    var s = document.createElement('script');
    s.id = 'MathJax-script';
    s.async = true;
    s.src = '/static/vendor/mathjax/tex-mml-chtml.js';
    // after its first drawing of the page, fit formulas that are too wide
    s.onload = function () { try { MathJax.startup.promise.then(function () { fitMath(); }); } catch (e) {} };
    document.head.appendChild(s);
  }
  window.loadMathJax = loadLib;

  window.renderMath = function (el) {
    if (window.MathJax && window.MathJax.typesetPromise) {
      try { window.MathJax.typesetPromise(el ? [el] : undefined).then(function () { fitMath(el); }).catch(function () {}); }
      catch (e) { /* ignore */ }
    } else if (hasMath(el)) {
      loadLib();
    }
  };

  // (Question-table styling lives in static/css/style.css so it applies even if
  // this script hasn't run.)

  // Load the library at most once per page. Guard on the actual MathJax runtime
  // (window.MathJax.startup) and a persistent "loading" flag — NOT just the DOM
  // <script> node. A soft-navigation can remove a #MathJax-script that lived in
  // .page-content (e.g. a CBT page's) while the library stays loaded in memory;
  // re-adding it then re-runs MathJax's startup against an already-initialised
  // instance and throws "Cannot set property Package … has only a getter".
  if (window.MathJax && window.MathJax.startup) {
    // Fully loaded already → just typeset the freshly-swapped content.
    window.renderMath();
  } else if (!window.__mjLoading) {
    // First time: load it once, and only if this page has maths to show.
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', function () { if (hasMath()) loadLib(); });
    } else if (hasMath()) {
      loadLib();
    }
  }
  // else: a load kicked off by an earlier navigation is still in flight; it will
  // auto-typeset when it finishes — do nothing (adding it again would double-load).

  // After any soft navigation, re-typeset (installed once).
  if (!window.__mjSpaHook) {
    window.__mjSpaHook = true;
    window.addEventListener('spa:loaded', function () { window.renderMath(); });
  }
})();
