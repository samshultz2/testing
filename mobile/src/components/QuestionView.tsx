import React, { useEffect, useRef } from 'react';
import WebDoc, { WebDocHandle } from './WebDoc';

export type QOption = { key: string; label: string; html: string; state?: 'right' | 'wrong' | null };
export type QData = {
  num?: string; html: string; image?: string | null;
  passage?: { title?: string; html: string; image?: string | null } | null;
  options: QOption[]; selected?: string | null; locked?: boolean; extra?: string;
};

/** One question at a time in a long-lived page: switching questions swaps the
 *  content in place, so MathJax loads once per sitting. */
export default function QuestionView({ base, q, dollars, local, onPick }:
  { base: string; q: QData | null; dollars?: boolean; local?: boolean; onPick?: (key: string) => void }) {
  const ref = useRef<WebDocHandle>(null);
  const ready = useRef(false);
  const latest = useRef(q);
  latest.current = q;
  const pick = useRef(onPick);
  pick.current = onPick;

  // Only redraw when something changed (a timer ticking re-renders the screen
  // every second), and keep the scroll position when it's the same question:
  // renderQ scrolls to the top, which is right only for a new question.
  const sent = useRef('');
  const which = useRef('');
  const push = (force?: boolean) => {
    if (!ready.current || !latest.current) return;
    const json = JSON.stringify(latest.current);
    if (!force && json === sent.current) return;
    const id = `${latest.current.num || ''}|${latest.current.html}`;
    const same = !force && id === which.current;
    sent.current = json; which.current = id;
    ref.current?.run(same
      ? `(function(){var y=window.scrollY;window.renderQ(${json});window.scrollTo(0,y);})()`
      : `window.renderQ(${json})`);
  };
  const json = q ? JSON.stringify(q) : '';
  useEffect(() => push(), [json]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <WebDoc ref={ref} base={base} dollars={dollars} local={local}
      onMessage={(m) => {
        if (m.type === 'ready') { ready.current = true; push(true); }
        else if (m.type === 'pick' && pick.current) pick.current(m.key);
      }} />
  );
}
