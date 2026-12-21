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

  const push = () => {
    if (ready.current && latest.current) {
      ref.current?.run(`window.renderQ(${JSON.stringify(latest.current)})`);
    }
  };
  useEffect(push, [q]);

  return (
    <WebDoc ref={ref} base={base} dollars={dollars} local={local}
      onMessage={(m) => {
        if (m.type === 'ready') { ready.current = true; push(); }
        else if (m.type === 'pick' && pick.current) pick.current(m.key);
      }} />
  );
}
