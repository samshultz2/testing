#!/usr/bin/env bash
# Builds the website's explanation layout (static/js/explain_format.js and
# static/css/explain.css) from the student app's mobile/src/components/steps.ts,
# so the app and the website lay explanations out the same way.
# Run after changing steps.ts:  bash scripts/build_explain_js.sh
set -euo pipefail
cd "$(dirname "$0")/.."
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
(cd mobile && npx tsc src/components/steps.ts --outDir "$T" --module es2015 --target es2017 --skipLibCheck)
node - "$T/steps.js" <<'JS'
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const hash = require('crypto').createHash('sha1').update(fs.readFileSync('mobile/src/components/steps.ts')).digest('hex').slice(0, 12);
const body = src.replace(/^export /gm, '');
const css = new Function(body + '; return [STEPS_CSS, DARK_STEPS_CSS];')();
const dark = css[1].replace(/\n/g, '').split('}').filter((r) => r.trim()).map((r) => {
  const [sel, decl] = r.split('{');
  return sel.split(',').map((x) => '[data-theme="dark"] ' + x.trim()).join(',') + '{' + decl + '}';
}).join('\n');
const head = `/* Built from mobile/src/components/steps.ts (${hash}) by scripts/build_explain_js.sh — do not edit. */\n`;
fs.writeFileSync('static/css/explain.css', head + css[0] + '\n' + dark + '\n');
const auto = `
// Explanations on the website: laid out when the page loads and whenever a
// study page draws one, before MathJax draws the maths.
var SEL = '.sx-why,.rv-why,.rp-why,.fc-why,.qr-why,div.why,.qb-ans';
function run(root) {
  var r = root && root.querySelectorAll ? root : document;
  var els = [];
  if (r.matches && r.matches(SEL)) els.push(r);
  r.querySelectorAll(SEL).forEach(function (e) { els.push(e); });
  els.forEach(function (el) {
    if (el.getAttribute('data-xs') === el.innerHTML.length + '') return;
    var h = el.innerHTML, n = formatSteps(h);
    if (n !== h) el.innerHTML = n;
    el.setAttribute('data-xs', el.innerHTML.length + '');
  });
}
window.formatExplain = formatSteps;
window.layoutExplanations = run;
function start() {
  run(document);
  var rm = window.renderMath;
  if (rm && !rm.__xs) { window.renderMath = function (el) { run(el || document); return rm.apply(this, arguments); }; window.renderMath.__xs = true; }
  new MutationObserver(function (list) {
    list.forEach(function (m) { m.addedNodes.forEach(function (x) { if (x.nodeType === 1) run(x.closest && x.closest(SEL) || x); }); });
  }).observe(document.body, { childList: true, subtree: true });
}
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
`;
fs.writeFileSync('static/js/explain_format.js', head + '(function () {\n' + body + auto + '})();\n');
JS
echo "Built static/js/explain_format.js and static/css/explain.css"
