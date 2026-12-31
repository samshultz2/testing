// Made by scripts/build_note_select.py from static/js/math_wrap.js: do not edit here.
// Long formulas break onto the next line at sensible places (every maths page in the app).
export const MATH_WRAP_JS = `/* Long formulas break onto the next line at sensible places: the browser copy of
   utils/math_wrap.py (same rules; tests/test_math_wrap.py checks they agree).
   A long \\( ... \\) is cut at its top-level =, then +, −, ∪, ∩, commas ... never
   inside a fraction, power, bracket or matrix, and the pieces sit in one
   <span class="mx-g" data-tex="whole formula"> with a break chance between them,
   so "Explain this" still picks the whole formula. Call window.mathWrap(root)
   before MathJax draws root. Source for mobile/src/components/mathWrapJs.ts too:
   after changing this file run  python scripts/build_note_select.py  */
(function () {
  var MIN_LEN = 8, PIECE_MAX = 22, TEXT_RUN = 16;
  var TOKEN = /\\\\[A-Za-z]+\\*?|\\\\[\\s\\S]|&#?\\w+;|\\s+|[\\s\\S]/g;
  function set(a) { var o = {}; for (var i = 0; i < a.length; i++) o[a[i]] = 1; return o; }
  var RELS = set(['=', '&lt;', '&gt;', '<', '>', '\\\\le', '\\\\leq', '\\\\ge', '\\\\geq', '\\\\ne', '\\\\neq', '\\\\approx',
    '\\\\equiv', '\\\\Rightarrow', '\\\\Leftarrow', '\\\\Leftrightarrow', '\\\\rightarrow', '\\\\to', '\\\\implies',
    '\\\\iff', '\\\\propto', '\\\\cong', '\\\\sim', '\\\\simeq', '\\\\therefore', '\\\\because', '\\\\leqslant', '\\\\geqslant',
    '\\\\longrightarrow', '\\\\rightleftharpoons', '\\\\leftrightarrow', '\\\\Longrightarrow', '\\\\longleftarrow']);
  var BINS = set(['+', '-', '\\\\cup', '\\\\cap', '\\\\times', '\\\\div', '\\\\pm', '\\\\mp', '\\\\cdot', '\\\\setminus', '\\\\oplus']);
  var OPEN = set(['{', '(', '[', '\\\\langle']), CLOSE = set(['}', ')', ']', '\\\\rangle']);
  var OPEN_B = set(['{', '\\\\langle']), CLOSE_B = set(['}', '\\\\rangle']);
  var SKIP = set(['{', '}', '^', '_', '\\\\left', '\\\\right', '\\\\frac', '\\\\dfrac', '\\\\tfrac', '\\\\text', '\\\\mathrm', '\\\\,', '\\\\;', '\\\\!', '\\\\quad']);
  function sp(t) { return /^\\s+$/.test(t); }
  function tokens(tex) { return tex.match(TOKEN) || []; }
  function size(toks) { var n = 0; for (var i = 0; i < toks.length; i++) if (!sp(toks[i]) && !SKIP[toks[i]]) n++; return n; }
  function digit(t) { return /^\\d$/.test(t || ''); }

  function cut(toks, brackets, bins) {
    var out = [], cur = [], depth = 0, env = 0, prev = null, opens = brackets ? OPEN : OPEN_B, closes = brackets ? CLOSE : CLOSE_B;
    for (var i = 0; i < toks.length; i++) {
      var t = toks[i];
      cur.push(t);
      if (t === '\\\\begin') env++;
      else if (t === '\\\\end') env--;
      else if (t === '\\\\left' || t === '\\\\right') {
        depth += t === '\\\\left' ? 1 : -1;
        if (i + 1 < toks.length) { i++; cur.push(toks[i]); }
        prev = t;
        if (depth < 0) return null;
        continue;
      } else if (opens[t]) depth++;
      else if (closes[t]) depth--;
      else if (depth === 0 && env === 0 && (RELS[t] || t === ',' || (bins && BINS[t] && prev !== null && !RELS[prev]
                 && !BINS[prev] && !OPEN[prev] && prev !== ',' && prev !== '^' && prev !== '_'))) {
        var nxt = null;
        for (var k = i + 1; k < toks.length; k++) if (!sp(toks[k])) { nxt = toks[k]; break; }
        if (t === ',' && digit(prev) && digit(toks[i + 1])) nxt = null;          // 1,000: not a list
        if (nxt !== null && !RELS[nxt] && !CLOSE[nxt] && nxt !== '^' && nxt !== '_') { out.push(cur.join('')); cur = []; }
      }
      if (depth < 0 || env < 0) return null;
      if (!sp(t)) prev = t;
    }
    if (depth !== 0 || env !== 0) return null;
    if (cur.length) out.push(cur.join(''));
    return out.filter(function (p) { return p.trim(); });
  }

  function pieces(tex) {
    if (tex.replace(/\\\\overline|\\\\overrightarrow|\\\\overleftarrow/g, '').indexOf('\\\\over') >= 0) return [tex];
    var m = /^\\s*\\\\(mathrm|text|textrm)\\{([\\s\\S]*)\\}\\s*$/.exec(tex);       // a chemical equation in \\mathrm{...}
    if (m) {
      var d = 0, ok = true, s = m[2];
      for (var j = 0; j < s.length; j++) { if (s[j] === '{') d++; else if (s[j] === '}') { d--; if (d < 0) { ok = false; break; } } }
      if (ok && d === 0) {
        var inner = pieces(s);
        return inner.length > 1 ? inner.map(function (p) { return '\\\\' + m[1] + '{' + p.trim() + '}'; }) : [tex];
      }
    }
    if (size(tokens(tex)) < MIN_LEN) return [tex];
    var out = [tex], passes = [[true, false], [true, true], [false, true]];
    for (var q = 0; q < passes.length; q++) {
      var nx = [];
      for (var r = 0; r < out.length; r++) {
        var pt = tokens(out[r]);
        var sub = (size(pt) > PIECE_MAX || (!passes[q][1] && out.length === 1)) ? cut(pt, passes[q][0], passes[q][1]) : null;
        if (sub && sub.length > 1) nx.push.apply(nx, sub); else nx.push(out[r]);
      }
      out = nx;
    }
    return out.length > 1 ? out : [tex];
  }

  var MATH = /\\\\\\([\\s\\S]*?\\\\\\)|\\\\\\[[\\s\\S]*?\\\\\\]/g;
  var RUN = new RegExp('[^\\\\s<>]{' + TEXT_RUN + ',}', 'g');
  var AFTER = /[=+−÷×,;→⇒]/;

  // a plain-text run: text nodes with <wbr> after its operators
  function textBits(frag, text) {
    var last = 0, mm;
    RUN.lastIndex = 0;
    while ((mm = RUN.exec(text))) {
      var run = mm[0];
      if (run.indexOf('&') >= 0 || /^(http|www\\.)/.test(run)) continue;
      frag.appendChild(document.createTextNode(text.slice(last, mm.index)));
      var start = 0;
      for (var i = 0; i < run.length - 1; i++) if (AFTER.test(run[i]) && !/\\s/.test(run[i + 1])) {
        frag.appendChild(document.createTextNode(run.slice(start, i + 1)));
        frag.appendChild(document.createElement('wbr'));
        start = i + 1;
      }
      frag.appendChild(document.createTextNode(run.slice(start)));
      last = mm.index + run.length;
    }
    frag.appendChild(document.createTextNode(text.slice(last)));
  }

  function mathBits(frag, src) {
    var display = src.slice(0, 2) === '\\\\[', tex = src.slice(2, -2), parts = pieces(tex);
    if (parts.length === 1) { frag.appendChild(document.createTextNode(src)); return; }
    var g = document.createElement('span');
    g.className = 'mx-g' + (display ? ' mx-d' : '');
    g.setAttribute('data-tex', tex.trim());
    if (display) g.setAttribute('data-display', '1');
    for (var k = 0; k < parts.length; k++) {
      if (k) g.appendChild(document.createElement('wbr'));
      g.appendChild(document.createTextNode('\\\\(' + (display ? '\\\\displaystyle ' : '') + parts[k].trim() + (k < parts.length - 1 ? ' {}' : '') + '\\\\)'));
    }
    frag.appendChild(g);
  }

  function fix(node) {
    var text = node.nodeValue, frag = document.createDocumentFragment(), last = 0, mm, changed = false;
    MATH.lastIndex = 0;
    while ((mm = MATH.exec(text))) {
      textBits(frag, text.slice(last, mm.index));
      mathBits(frag, mm[0]);
      last = mm.index + mm[0].length;
      changed = true;
    }
    textBits(frag, text.slice(last));
    if (changed || frag.childNodes.length > 1) node.parentNode.replaceChild(frag, node);
  }

  window.mathWrapPieces = pieces;
  window.mathWrap = function (root) {
    root = root || document.body;
    if (!root || !document.createTreeWalker) return;
    var w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, { acceptNode: function (n) {
      var p = n.parentNode;
      if (!p || /^(SCRIPT|STYLE|TEXTAREA|PRE|CODE)$/.test(p.nodeName)) return NodeFilter.FILTER_REJECT;
      if (p.closest && p.closest('.mx-g,mjx-container,.mx,[contenteditable]')) return NodeFilter.FILTER_REJECT;
      return (n.nodeValue.indexOf('\\\\(') >= 0 || n.nodeValue.indexOf('\\\\[') >= 0 || n.nodeValue.length >= TEXT_RUN)
        ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
    } });
    var list = [];
    for (var n = w.nextNode(); n; n = w.nextNode()) list.push(n);
    for (var i = 0; i < list.length; i++) { try { fix(list[i]); } catch (e) {} }
  };
})();
`;
