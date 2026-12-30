/* Built from mobile/src/components/steps.ts (6edf34cd828a) by scripts/build_explain_js.sh — do not edit. */
(function () {
// Lays out a question's explanation (the HTML the school's server sends) so it
// is easy to follow. Three shapes are recognised:
//  * "Step 1: … Step 2: … Common mistake: … So the answer is …" (plain text):
//    one numbered step per line, the mistake in an amber box, the final
//    answer on its own green line;
//  * "Key idea: … Why the answer is right: … Why the others are wrong: …
//    Answer: … Remember: …" (bold labels): the key idea in a box, ✓ and ✗
//    lists, a "Remember" box, the answer in green;
//  * calculations "Step 1: title / Formula / Where / Given / Find / Solution /
//    Answer / Watch out" (bold labels): numbered parts, the formula in a box,
//    the working as instruction lines with the maths under them.
// Anything else is left exactly as it was. Styles: the .xs-* rules in
// components/shell.ts (app) and static/css/explain.css (website).
// The website uses the same code: static/js/explain_format.js is built from
// this file by scripts/build_explain_js.sh — run it after changing this file.
// Light look; DARK_STEPS_CSS goes after it in the dark look.
const STEPS_CSS = `.xs-intro{margin:6px 0 8px}
.xs-step{display:flex;gap:10px;align-items:flex-start;margin:10px 0}
.xs-n{flex:0 0 24px;height:24px;border-radius:12px;background:#e0e7ff;color:#4338ca;font-weight:700;font-size:13px;line-height:1;display:flex;align-items:center;justify-content:center;padding-top:3px;box-sizing:border-box;margin-top:1px}
.xs-t{flex:1;min-width:0}
.xs-mis,.xs-rem,.xs-quick{margin:12px 0 10px;padding:10px 12px;border-radius:12px}
.xs-mis{background:#fffbeb;color:#92400e}.xs-rem{background:#faf5ff;color:#6b21a8}.xs-quick{background:#ecfeff;color:#155e75}
.xs-mis b,.xs-rem b,.xs-quick b{color:inherit!important}
.xs-fin{margin-top:10px;padding-top:9px;border-top:1px dashed #cbd5e1;font-weight:700;color:#15803d}
.xs-l{font-size:12px;font-weight:800;letter-spacing:.06em;text-transform:uppercase;margin:12px 0 4px;color:#64748b}
.xs-idea{border-left:3px solid #6366f1;background:#eef2ff;border-radius:10px;padding:8px 11px;margin:6px 0 8px}
.xs-idea .xs-l{margin:0 0 2px;color:#4338ca}
.xs-ok .xs-l{color:#047857}.xs-no .xs-l{color:#b91c1c}
.xs-ok ul,.xs-no ul,.xs-gv ul{margin:2px 0 4px!important;padding-left:20px!important}
.xs-ok li::marker{content:'✓  ';color:#059669;font-weight:700}.xs-no li::marker{content:'✗  ';color:#dc2626;font-weight:700}
.xs-fm{background:#eef2ff;border-radius:10px;padding:8px 10px;margin:4px 0;text-align:center}
.xs-fm mjx-container,.xs-eq mjx-container{padding:3px 0 5px!important;margin:0!important}
.xs-sol{border-left:2px solid #cbd5e1;margin:4px 0 4px 11px;padding-left:12px}
.xs-say{color:#64748b;font-size:.92em;margin-top:6px}.xs-eq{margin-top:2px}.xs-last{color:#4338ca;font-weight:700}
.xs-head{display:flex;gap:10px;align-items:center;margin:4px 0 6px;font-weight:700;color:#3730a3}
.xs-head .xs-n{margin-top:0}
.xs-part+.xs-part{border-top:1px solid #e2e8f0;margin-top:12px;padding-top:10px}`;
const DARK_STEPS_CSS = `.xs-n{background:#312e81;color:#c7d2fe}
.xs-mis{background:#332a1c;color:#fde68a}.xs-rem{background:#2c2242;color:#ede9fe}.xs-quick{background:#12303a;color:#a5f3fc}
.xs-fin{border-top-color:#334155;color:#86efac}.xs-l{color:#94a3b8}
.xs-idea{border-left-color:#818cf8;background:#1f2547;color:#e2e8f0}.xs-idea .xs-l{color:#a5b4fc}
.xs-ok .xs-l{color:#6ee7b7}.xs-no .xs-l{color:#fca5a5}.xs-ok li::marker{color:#34d399}.xs-no li::marker{color:#f87171}
.xs-fm{background:#1f2547;color:#e2e8f0}.xs-sol{border-left-color:#334155}.xs-say{color:#9aa8bc}.xs-last{color:#a5b4fc}
.xs-head{color:#c7d2fe}.xs-part+.xs-part{border-top-color:#26324a}`;
const STEP = /(?:<(?:b|strong)>\s*)?\bStep\s*(\d{1,2})\s*[:.)]\s*(?:<\/(?:b|strong)>\s*)?/gi;
const MISTAKE = /(?:<(?:b|strong)>\s*)?\b(?:Common mistakes?|Common error|Watch out)\s*:\s*(?:<\/(?:b|strong)>\s*)?/gi;
const FINAL = /(?:<(?:b|strong)>\s*)?\b(So the (?:correct )?answer is|Therefore,? the answer is|Hence,? the answer is)/gi;
// bold labels: "<b>Key idea:</b>", "<b>Formula (Ohm's law):</b>", and part titles "<b>Step 2: Total resistance</b>"
const MARK = /<(b|strong)>\s*(?:Step\s*(\d{1,2})\s*[:.)]?\s*([^<]{0,120}?)|([A-Za-z][A-Za-z' ]{1,44}?)\s*(\([^<)]{1,70}\))?\s*:)\s*<\/\1>/gi;
const KINDS = [
    [/^(?:key (?:idea|point|fact)|main idea|idea|rule)$/, 'idea'],
    [/^why (?:the answer|this|it) is (?:right|correct)$|^why it'?s right$|^why (?:the )?(?:answer|key) (?:is )?right$/, 'ok'],
    [/^why (?:the )?others? (?:are|is) wrong$|^why not the others$|^why the other options are wrong$|^the others$/, 'no'],
    [/^formula$/, 'fm'],
    [/^(?:where|given|find|data|applying it|example)$/, 'gv'],
    [/^(?:solution|working|workings|calculation|method)$/, 'sol'],
    [/^(?:final )?answer$/, 'fin'],
    [/^(?:remember|memory (?:hook|aid)|tip)$/, 'rem'],
    [/^(?:watch out|common mistakes?|common error|trap|avoid)$/, 'mis'],
    [/^(?:how to do questions like this|quick (?:route|way)|shortcut|faster way)$/, 'quick'],
];
const kindOf = (label) => {
    const l = label.trim().toLowerCase();
    for (const [re, k] of KINDS)
        if (re.test(l))
            return k;
    return '';
};
// trim line breaks and spaces at either end of a piece
const tidy = (s) => s.replace(/^(?:\s|<br\s*\/?>|&nbsp;)+/gi, '').replace(/(?:\s|<br\s*\/?>|&nbsp;)+$/gi, '');
const MATH = /\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|<mjx-container[\s\S]*?<\/mjx-container>/g;
// a line that is only maths (and punctuation): shown as a worked line
const onlyMath = (line) => MATH.test(line) && !line.replace(MATH, '').replace(/<[^>]+>|&nbsp;|[\s.,;:]/g, '');
function working(body) {
    const lines = body.split(/<br\s*\/?>/i).map(tidy).filter(Boolean);
    const kinds = lines.map((l) => { MATH.lastIndex = 0; return /<(?:ul|ol)\b/i.test(l) ? 'say' : onlyMath(l) ? 'eq' : 'say'; });
    const last = kinds.lastIndexOf('eq');
    return '<div class="xs-sol">' + lines.map((l, i) => `<div class="xs-${kinds[i]}${i === last ? ' xs-last' : ''}">${l}</div>`).join('') + '</div>';
}
function labelled(s) {
    const marks = [];
    MARK.lastIndex = 0;
    let m;
    while ((m = MARK.exec(s))) {
        if (m[2])
            marks.push({ at: m.index, end: m.index + m[0].length, n: m[2], title: (m[3] || '').trim(), kind: 'part' });
        else {
            const k = kindOf(m[4]);
            if (k)
                marks.push({ at: m.index, end: m.index + m[0].length, kind: k, label: m[4].trim(), name: (m[5] || '').slice(1, -1).trim() });
        }
    }
    const known = marks.filter((x) => x.kind !== 'part' && x.kind !== 'fin').length;
    if (!known)
        return null;
    let out = tidy(s.slice(0, marks[0].at)) ? `<div class="xs-intro">${tidy(s.slice(0, marks[0].at))}</div>` : '';
    let open = false;
    let fin = ''; // the answer goes last
    marks.forEach((x, i) => {
        const body = tidy(s.slice(x.end, i + 1 < marks.length ? marks[i + 1].at : s.length));
        if (x.kind === 'part') {
            if (open)
                out += '</div>';
            out += `<div class="xs-part"><div class="xs-head"><span class="xs-n">${x.n}</span><span>${x.title || 'Step ' + x.n}</span></div>`;
            open = true;
            if (body)
                out += `<div class="xs-intro">${body}</div>`;
            return;
        }
        if (!body)
            return;
        const lab = (t) => `<div class="xs-l">${t}</div>`;
        switch (x.kind) {
            case 'idea':
                out += `<div class="xs-idea">${lab(x.label)}${body}</div>`;
                break;
            case 'ok':
                out += `<div class="xs-ok">${lab("Why it's right")}${body}</div>`;
                break;
            case 'no':
                out += `<div class="xs-no">${lab('Why the others are wrong')}${body}</div>`;
                break;
            case 'fm': {
                const one = /^\\\(([\s\S]*)\\\)$/.exec(body);
                out += (x.name ? lab('Formula · ' + x.name) : '') + `<div class="xs-fm">${one && !one[1].includes('\\(') ? '\\[' + one[1] + '\\]' : body}</div>`;
                break;
            }
            case 'gv':
                out += `<div class="xs-gv">${lab(x.label)}${body}</div>`;
                break;
            case 'sol':
                out += `<div class="xs-gv">${lab('Working')}</div>` + working(body);
                break;
            case 'rem':
                out += `<div class="xs-rem"><b>🧠 ${x.label}:</b> ${body}</div>`;
                break;
            case 'mis':
                out += `<div class="xs-mis"><b>${x.label}:</b> ${body}</div>`;
                break;
            case 'quick':
                out += `<div class="xs-quick"><b>⚡ ${x.label}:</b> ${body}</div>`;
                break;
            case 'fin':
                fin = `<div class="xs-fin">Answer: ${body}</div>`;
                break;
        }
    });
    return out + (open ? '</div>' : '') + fin;
}
function formatSteps(html) {
    if (!html)
        return html || '';
    const s = String(html);
    if (s.includes('xs-'))
        return s; // already laid out
    if (/<(?:b|strong)>/i.test(s)) {
        const l = labelled(s);
        if (l !== null)
            return l;
    }
    STEP.lastIndex = 0;
    MISTAKE.lastIndex = 0;
    const steps = (s.match(STEP) || []).length;
    const hasMistake = MISTAKE.test(s);
    MISTAKE.lastIndex = 0;
    if (steps < 2 && !hasMistake)
        return s;
    // paragraphs and new lines become line breaks, so a step that starts inside one isn't cut in half
    let t = s.replace(/<p[^>]*>/gi, '').replace(/<\/p>/gi, '<br>').replace(/\n/g, '<br>');
    t = t.replace(STEP, (_m, n) => `\u0001S${n}\u0002`)
        .replace(MISTAKE, '\u0001M\u0002');
    // the final answer line: only its last mention, and only after the steps
    let last = -1;
    FINAL.lastIndex = 0;
    let m;
    while ((m = FINAL.exec(t)))
        last = m.index;
    if (last > t.lastIndexOf('\u0001S'))
        t = t.slice(0, last) + '\u0001F\u0002' + t.slice(last).replace(/^(?:<(?:b|strong)>\s*)/i, '');
    const parts = t.split('\u0001');
    let out = tidy(parts[0]) ? `<div class="xs-intro">${tidy(parts[0])}</div>` : '';
    for (const p of parts.slice(1)) {
        const end = p.indexOf('\u0002');
        const tag = p.slice(0, end);
        const body = tidy(p.slice(end + 1));
        if (!body)
            continue;
        if (tag[0] === 'S')
            out += `<div class="xs-step"><span class="xs-n">${tag.slice(1)}</span><div class="xs-t">${body}</div></div>`;
        else if (tag === 'M')
            out += `<div class="xs-mis"><b>Common mistake:</b> ${body}</div>`;
        else
            out += `<div class="xs-fin">${body}</div>`;
    }
    return out;
}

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
})();
