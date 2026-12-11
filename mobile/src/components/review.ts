// HTML for a list of marked questions (CBT result / Mock JAMB review).
function esc(t: any) {
  return String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' } as any)[c]);
}

export type ReviewRow = {
  n: number; html: string; image?: string | null; state: 'correct' | 'wrong' | 'skipped';
  passage?: { title?: string; html: string } | null;
  options: { label: string; html: string; pick: boolean; right: boolean }[];
  explanation?: string;
};

export function reviewHtml(rows: ReviewRow[]) {
  let lastPassage = '';
  return rows.map((r) => {
    let h = '<div class="review-item">';
    if (r.passage && r.passage.html !== lastPassage) {
      lastPassage = r.passage.html;
      h += `<div class="passage">${r.passage.title ? '<h4>' + esc(r.passage.title) + '</h4>' : ''}${r.passage.html}</div>`;
    }
    const tag = r.state === 'correct' ? 'Correct' : r.state === 'wrong' ? 'Wrong' : 'Not answered';
    h += `<div class="qnum">Question ${r.n}<span class="tag ${r.state}">${tag}</span></div>${r.html}`;
    if (r.image) h += `<p><img src="${esc(r.image)}"></p>`;
    h += '<div class="locked">' + r.options.map((o) => {
      const c = o.right ? 'right' : o.pick ? 'wrong' : '';
      return `<div class="opt ${c}"><div class="l">${esc(o.label)}</div><div class="t">${o.html}</div></div>`;
    }).join('') + '</div>';
    if (r.explanation) h += `<div class="extra"><b>Why:</b> ${r.explanation}</div>`;
    return h + '</div>';
  }).join('');
}
