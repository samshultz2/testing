import { formatSteps } from './steps';
// HTML for a list of marked questions (CBT result / Mock JAMB review).
function esc(t: any) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
}

export type ReviewRow = {
  n: number; html: string; image?: string | null; state: 'correct' | 'wrong' | 'skipped';
  passage?: { title?: string; html: string } | null;
  options: { label: string; html: string; pick: boolean; right: boolean }[];
  explanation?: string;
  /** a question id: show "Why is that the answer?" when there is no explanation (the page posts {type:'why', qid}) */
  why?: number;
  /** a wrong answer whose topic has notes: "Read this in the notes" (the page posts {type:'notes', sid, topic, qid}) */
  notes?: { sid: number; topic: string; qid: number } | null;
};

export function reviewHtml(rows: ReviewRow[]) {
  let lastPassage = '';
  return rows.map((r) => {
    let h = `<div class="review-item"${r.why ? ` id="rv${r.why}"` : ''}>`;
    if (r.passage && r.passage.html !== lastPassage) {
      lastPassage = r.passage.html;
      h += `<div class="passage">${r.passage.title ? '<h4>' + esc(r.passage.title) + '</h4>' : ''}${r.passage.html}</div>`;
    }
    const tag = r.state === 'correct' ? 'Correct' : r.state === 'wrong' ? 'Wrong' : 'Not answered';
    h += `<div class="qnum">Question ${r.n}<span class="tag ${r.state}">${tag}</span>${(r as any).note ? `<span class="tag" style="background:#fef3c7;color:#92400e;margin-left:6px">${esc((r as any).note)}</span>` : ''}</div>${r.html}`;
    if (r.image) h += `<p><img src="${esc(r.image)}"></p>`;
    h += '<div class="locked">' + r.options.map((o) => {
      const c = o.right ? 'right' : o.pick ? 'wrong' : '';
      return `<div class="opt ${c}"><div class="l">${esc(o.label)}</div><div class="t">${o.html}</div></div>`;
    }).join('') + '</div>';
    if (r.explanation) h += `<div class="extra"><b>Why:</b> ${formatSteps(r.explanation)}</div>`;
    else if (r.why) h += whyButton(r.why);
    if (r.notes && r.state !== 'correct') h += notesButton(r.notes);
    return h + '</div>';
  }).join('');
}

/** The "Why is that the answer?" button a review row shows when it has no explanation. */
export function whyButton(qid: number) {
  return `<p class="whyb"><button type="button" style="border:1px solid #e2e8f0;background:#fff;border-radius:999px;padding:8px 14px;font-weight:600;font-size:14px;font-family:inherit;color:#334155" onclick="this.disabled=true;this.textContent='Getting an explanation…';post({type:'why',qid:${Number(qid)}})">💡 Why is that the answer?</button></p>`;
}

/** "Read this in the notes" under a wrong answer: opens the topic's notes at the line that answers it. */
export function notesButton(n: { sid: number; topic: string; qid: number }) {
  const msg = JSON.stringify({ type: 'notes', sid: Number(n.sid), topic: String(n.topic), qid: Number(n.qid) });
  return `<p class="whyb"><button type="button" style="border:1px solid #c7d2fe;background:#eef2ff;border-radius:999px;padding:8px 14px;font-weight:700;font-size:14px;font-family:inherit;color:#3730a3" onclick='post(${esc(msg).replace(/'/g, '&#39;')})'>📖 Read this in the notes</button></p>`;
}
