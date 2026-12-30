// Explanations written as "Step 1: … Step 2: … Common mistake: … So the answer is …"
// are laid out one step per line, each with a numbered circle; the common
// mistake goes in an amber box and the final answer on its own green line.
// Anything without steps (or a common mistake) is left exactly as it was.
// Styles: .xs-* in components/shell.ts.

const STEP = /(?:<(?:b|strong)>\s*)?\bStep\s*(\d{1,2})\s*[:.)]\s*(?:<\/(?:b|strong)>\s*)?(?:<\/(?:b|strong)>)?/gi;
const MISTAKE = /(?:<(?:b|strong)>\s*)?\b(?:Common mistakes?|Common error|Watch out)\s*:\s*(?:<\/(?:b|strong)>\s*)?/gi;
const FINAL = /(?:<(?:b|strong)>\s*)?\b(So the (?:correct )?answer is|Therefore,? the answer is|Hence,? the answer is)/gi;

// trim line breaks and empty paragraphs at either end of a piece
const tidy = (s: string) => s.replace(/^(?:\s|<br\s*\/?>|&nbsp;)+/gi, '').replace(/(?:\s|<br\s*\/?>|&nbsp;)+$/gi, '');

export function formatSteps(html: string | null | undefined): string {
  if (!html) return html || '';
  const s = String(html);
  STEP.lastIndex = 0; MISTAKE.lastIndex = 0;
  const steps = (s.match(STEP) || []).length;
  const hasMistake = MISTAKE.test(s); MISTAKE.lastIndex = 0;
  if (steps < 2 && !hasMistake) return s;
  // paragraphs become line breaks, so a step that starts inside one isn't cut in half
  let t = s.replace(/<p[^>]*>/gi, '').replace(/<\/p>/gi, '<br>');
  t = t.replace(STEP, (_m, n) => `\u0001S${n}\u0002`)
       .replace(MISTAKE, '\u0001M\u0002');
  // the final answer line: only its last mention, and only after the steps
  let last = -1; FINAL.lastIndex = 0; let m: RegExpExecArray | null;
  while ((m = FINAL.exec(t))) last = m.index;
  if (last > t.lastIndexOf('\u0001S')) t = t.slice(0, last) + '\u0001F\u0002' + t.slice(last).replace(/^(?:<(?:b|strong)>\s*)/i, '');
  const parts = t.split('\u0001');
  let out = tidy(parts[0]) ? `<div class="xs-intro">${tidy(parts[0])}</div>` : '';
  for (const p of parts.slice(1)) {
    const end = p.indexOf('\u0002');
    const tag = p.slice(0, end); const body = tidy(p.slice(end + 1));
    if (!body) continue;
    if (tag[0] === 'S') out += `<div class="xs-step"><span class="xs-n">${tag.slice(1)}</span><div class="xs-t">${body}</div></div>`;
    else if (tag === 'M') out += `<div class="xs-mis"><b>Common mistake:</b> ${body}</div>`;
    else out += `<div class="xs-fin">${body}</div>`;
  }
  return out;
}
