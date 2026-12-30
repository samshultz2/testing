import React, { useCallback, useEffect, useMemo, useRef } from 'react';
import { Linking, View } from 'react-native';
import { useFocusEffect } from '@react-navigation/native';
import { api, getBaseUrl } from '../api';
import { useAuth } from '../auth';
import WebDoc from '../components/WebDoc';
import { loadNotices } from '../offline/notices';
import { isOnline } from '../offline/net';
import { useSavedFn } from '../useSaved';
import { DARK } from '../theme';
import { C, Card, Empty, ErrorBox, Loading, P, Screen } from '../ui';

const esc = (t: any) => String(t == null ? '' : t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c] as string));

// The notices as one page (maths, formatting and pictures need the web view).
function page(list: any[]) {
  const card = DARK ? '#151e2e' : '#fff', line = DARK ? '#26324a' : '#e2e8f0', soft = DARK ? '#1e293b' : '#f1f5f9';
  const css = `<style>
.nt{background:${card};border:1px solid ${line};border-radius:18px;padding:14px 15px;margin:0 0 14px}
.nt.Important{border-left:5px solid #ef4444}.nt.Event{border-left:5px solid #f59e0b}
.nt-h{display:flex;gap:8px;align-items:flex-start}.nt-t{flex:1;font-size:17px;font-weight:700;line-height:1.35}
.nt-m{color:var(--muted);font-size:13px;margin:3px 0 6px}
.pill{font-size:11px;font-weight:800;text-transform:uppercase;border-radius:999px;padding:2px 8px;background:${soft};color:var(--muted);white-space:nowrap}
.pill.new{background:#fee2e2;color:#b91c1c}
.ann-body{font-size:16px;overflow-wrap:anywhere}.ann-body p{margin:6px 0}.ann-body h3,.ann-body h4,.ann-body h5{margin:10px 0 4px}
.ann-body ul,.ann-body ol{margin:6px 0;padding-left:22px}.ann-body a{color:var(--brand)}
.ann-body table{border-collapse:collapse}.ann-body td,.ann-body th{border:1px solid ${line};padding:4px 8px}
.nt img{display:block;width:100%;margin:8px 0}
.nt-f{display:flex;align-items:center;gap:6px;width:100%;text-align:left;border:1px solid ${line};background:${soft};color:var(--ink);border-radius:12px;padding:10px 12px;margin:6px 0;font:inherit;font-size:14.5px}
</style>`;
  const body = list.map((n) => {
    const pics = (n.pictures || []).map((p: any) => `<img src="${esc(p.url)}" alt="${esc(p.name || 'Picture')}">`).join('');
    const files = (n.files || []).map((f: any) => `<button class="nt-f" data-u="${esc(f.url)}">📎 <span>${esc(f.name)}${f.size ? ' · ' + esc(f.size) : ''}</span></button>`).join('');
    return `<div class="nt ${esc(n.category)}" id="n${n.id}"><div class="nt-h"><span class="nt-t">${n.title_html || esc(n.title)}</span>`
      + `${n.pinned ? '<span class="pill">📌 Pinned</span>' : ''}${n.seen === false ? '<span class="pill new">New</span>' : ''}</div>`
      + `<div class="nt-m">${esc(n.when || n.date)}${n.category && n.category !== 'Info' ? ' · ' + esc(n.category) : ''}</div>`
      + `${n.html || (n.body ? '<p style="white-space:pre-wrap">' + esc(n.body) + '</p>' : '')}${pics}${files}</div>`;
  }).join('');
  const js = `<script>document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('[data-u]');
if(b)post({type:'file',url:b.getAttribute('data-u')})});</script>`;
  return css + body + js;
}

export default function NoticesScreen() {
  const { baseUrl } = useAuth();
  const { data, error, loading, reload } = useSavedFn<any>('/notices', () => loadNotices());
  const first = useRef(true);
  useFocusEffect(useCallback(() => { if (first.current) { first.current = false; return; } reload(); }, [reload]));
  // Opening the list counts as seeing these notices.
  useEffect(() => {
    const ids = (data?.notices || []).filter((n: any) => n.seen === false).map((n: any) => n.id);
    if (ids.length && !data?._kept_at && isOnline()) api.post('/notices/seen', { ids }).catch(() => {});
  }, [data]);
  const html = useMemo(() => page(data?.notices || []), [data]);
  const onMessage = (m: any) => {
    if (m?.type === 'file' && typeof m.url === 'string') {
      const u = /^https?:/.test(m.url) ? m.url : getBaseUrl() + m.url;
      if (u.startsWith(getBaseUrl())) Linking.openURL(u).catch(() => {});
    }
  };
  if (loading && !data) return <Loading page />;
  if (error && !data) return <Screen><ErrorBox message={error} onRetry={reload} /></Screen>;
  if (data && !data.notices.length) {
    return <Screen refreshing={loading} onRefresh={reload}><Card><Empty icon="megaphone-outline" text="No notices right now." /></Card></Screen>;
  }
  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      {data?._kept_at ? <P muted style={{ textAlign: 'center', paddingTop: 8 }}>No connection — showing the notices kept on this phone.</P> : null}
      <WebDoc base={baseUrl} body={html} onMessage={onMessage} />
    </View>
  );
}
