// A school notice as the server draws it (utils/announcements.py): the title
// and body HTML (safe, made on the server) with maths drawn by MathJax, a
// picture gallery (tap for full size), attached files and the reply buttons.
// Shared by the staff Notices page, the staff dashboard and the parent portal.
import React, { useEffect, useRef, useState } from 'react';
import { submitJson } from '../lib/forms';

const CSS = `
.ann-body{line-height:1.6;overflow-wrap:anywhere}
.ann-body p{margin:.35rem 0}.ann-body h3,.ann-body h4,.ann-body h5{margin:.7rem 0 .3rem;line-height:1.3}
.ann-body h3{font-size:1.1rem}.ann-body h4{font-size:1rem}.ann-body h5{font-size:.95rem}
.ann-body ul,.ann-body ol{margin:.35rem 0;padding-left:1.4rem}.ann-body li{margin:.15rem 0}
.ann-body a{color:var(--primary,#4f46e5);text-decoration:underline}
.ann-body table{border-collapse:collapse;margin:.4rem 0}.ann-body td,.ann-body th{border:1px solid rgba(127,127,127,.35);padding:.3rem .55rem}
.ann-body mjx-container{max-width:100%;overflow-x:auto;overflow-y:hidden}
.ann-gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:.45rem;margin:.6rem 0}
.ann-gal.one{grid-template-columns:1fr}.ann-gal.one img{max-height:340px;object-fit:contain;background:rgba(127,127,127,.08)}
.ann-gal button{padding:0;border:0;background:none;cursor:zoom-in;border-radius:10px;overflow:hidden}
.ann-gal img{display:block;width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:10px}
.ann-files{display:flex;flex-wrap:wrap;gap:.4rem;margin:.5rem 0}
.ann-files a{display:inline-flex;align-items:center;gap:.4rem;padding:.3rem .7rem;border-radius:999px;border:1px solid rgba(127,127,127,.3);font-size:.85rem;text-decoration:none;color:inherit}
.ann-reply{display:flex;flex-wrap:wrap;align-items:center;gap:.4rem;margin-top:.6rem}
.ann-reply button{border:1.5px solid rgba(127,127,127,.35);background:transparent;color:inherit;border-radius:999px;padding:.35rem .85rem;font:inherit;font-size:.88rem;cursor:pointer}
.ann-reply button.on{background:var(--primary,#4f46e5);border-color:var(--primary,#4f46e5);color:#fff}
.ann-zoom{position:fixed;inset:0;z-index:2000;background:rgba(15,23,42,.92);display:flex;align-items:center;justify-content:center;padding:1rem}
.ann-zoom img{max-width:100%;max-height:100%;border-radius:8px}
.ann-zoom .x{position:fixed;top:12px;right:14px;border:0;border-radius:999px;padding:.45rem .9rem;font-weight:700;cursor:pointer}
`;

let cssDone = false;
function useCss() {
  useEffect(() => {
    if (cssDone || typeof document === 'undefined') return;
    cssDone = true;
    const s = document.createElement('style');
    s.textContent = CSS;
    document.head.appendChild(s);
  }, []);
}

// Draws the \( \) / \[ \] maths inside `ref` (loads MathJax the first time).
export function useMath(ref, deps) {
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof window === 'undefined') return undefined;
    const draw = () => { try { window.renderMath && window.renderMath(el); } catch (e) { /* ignore */ } };
    if (!window.renderMath && !document.querySelector('script[data-ann-math]')) {
      const s = document.createElement('script');
      s.src = '/static/js/mathjax-setup.js';
      s.setAttribute('data-ann-math', '1');
      document.head.appendChild(s);
    }
    draw();
    // MathJax loads in the background: draw again once it is ready.
    let n = 0;
    const t = setInterval(() => {
      n += 1;
      if (window.MathJax && window.MathJax.typesetPromise) { clearInterval(t); draw(); } else if (n > 40) clearInterval(t);
    }, 250);
    return () => clearInterval(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
}

export function MathHtml({ html, tag = 'span', className, style }) {
  const ref = useRef(null);
  useMath(ref, [html]);
  return React.createElement(tag, { ref, className, style, dangerouslySetInnerHTML: { __html: html || '' } });
}

export function NoticeTitle({ n }) {
  return <MathHtml html={n.title_html || escapeHtml(n.title)} />;
}

function escapeHtml(t) {
  return String(t == null ? '' : t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
}

export function Gallery({ pictures }) {
  const [zoom, setZoom] = useState(null);
  useCss();
  if (!pictures || !pictures.length) return null;
  return (
    <>
      <div className={'ann-gal' + (pictures.length === 1 ? ' one' : '')}>
        {pictures.map((p) => (
          <button type="button" key={p.id} onClick={() => setZoom(p.url)} aria-label={'Open picture ' + (p.name || '')}>
            <img src={p.url} alt={p.name || 'Picture'} loading="lazy" />
          </button>
        ))}
      </div>
      {zoom && (
        <div className="ann-zoom" role="dialog" aria-label="Picture" onClick={() => setZoom(null)}>
          <button type="button" className="x" onClick={() => setZoom(null)}>Close</button>
          <img src={zoom} alt="" />
        </div>
      )}
    </>
  );
}

export function Files({ files }) {
  useCss();
  if (!files || !files.length) return null;
  return (
    <div className="ann-files">
      {files.map((f) => (
        <a key={f.id} href={f.url} rel="noopener"><i aria-hidden="true" className="fas fa-paperclip" /> {f.name}{f.size ? <small style={{ opacity: 0.7 }}> · {f.size}</small> : null}</a>
      ))}
    </div>
  );
}

export function ReplyButtons({ n, url, onDone, notify }) {
  const [mine, setMine] = useState(n.my_reply || '');
  const [busy, setBusy] = useState(false);
  useCss();
  useEffect(() => { setMine(n.my_reply || ''); }, [n.my_reply]);
  if (!n.reply_options || !n.reply_options.length || !url) return null;
  const pick = async (v) => {
    if (busy) return;
    setBusy(true);
    const r = await submitJson(url, { answer: v });
    setBusy(false);
    if (r.ok) { setMine(v); onDone && onDone(v); notify && notify('success', 'Answer saved.'); } else if (notify) notify('error', r.error || 'Could not save.');
  };
  return (
    <div className="ann-reply" role="group" aria-label="Your answer">
      <small style={{ opacity: 0.75, marginRight: '.2rem' }}>{mine ? 'Your answer:' : 'Please answer:'}</small>
      {n.reply_options.map((o) => (
        <button type="button" key={o.value} className={mine === o.value ? 'on' : ''} aria-pressed={mine === o.value}
          disabled={busy} onClick={() => pick(o.value)}>{o.label}</button>
      ))}
    </div>
  );
}

// Body + pictures + files + reply buttons.
export default function NoticeContent({ n, replyUrl, notify, onReplied }) {
  useCss();
  return (
    <>
      {n.html ? <MathHtml tag="div" html={n.html} /> : (n.body ? <p className="ann-body" style={{ whiteSpace: 'pre-wrap' }}>{n.body}</p> : null)}
      <Gallery pictures={n.pictures} />
      <Files files={n.files} />
      <ReplyButtons n={n} url={replyUrl || n.reply_url} notify={notify} onDone={onReplied} />
    </>
  );
}
