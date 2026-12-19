import React, { useEffect, useMemo, useState } from 'react';
import { ActivityIndicator, Image, Modal, Pressable, ScrollView, View, useWindowDimensions } from 'react-native';
import { api } from '../api';
import { useAuthSource } from '../authImage';
import { download, useSite, withQuery } from '../site';
import { Check, Head, PageView, SaveBar, Seg, Select } from '../kit';
import { Button, C, Icon, s, Text } from '../ui';
import { tbg, tfg, tbd } from '../theme';

/* The website's PDF print page (paper, layout, subjects, names, theme,
   signature and every "include in the PDF" switch) for any page that uses it:
   the Mock WAEC broadsheet, blank recording sheet and result slips. The
   options come from the server, so the app always offers what the website
   does. Only choices that differ from the default go in the link, the same
   as on the website. */

const SIZES = [
  { value: 'A4', label: 'A4' },
  { value: 'A3', label: 'A3', sub: 'Fits more columns per sheet' },
  { value: 'A2', label: 'A2', sub: 'Fits more columns per sheet' },
  { value: 'A1', label: 'A1', sub: 'Large format' },
  { value: 'A0', label: 'A0', sub: 'Largest format' },
];
const SIGNERS = [
  { value: 'both', label: 'Class teacher & Principal' }, { value: 'principal', label: 'Principal only' },
  { value: 'teacher', label: 'Class teacher only' }, { value: 'none', label: 'None' },
];
const THEMES = ['classic', 'modern', 'profile', 'transcript'];
const NAMES = [{ value: 'surname', label: 'Surname' }, { value: 'first', label: 'First name' }, { value: 'middle', label: 'Middle name' }];

export function Chip({ on, label, onPress }: { on: boolean; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="checkbox" accessibilityState={{ checked: on }}
      style={{ paddingHorizontal: 13, paddingVertical: 8, borderRadius: 999, borderWidth: 1.5, borderColor: tbd(on ? C.brand : C.line), backgroundColor: tbg(on ? '#eef2ff' : '#fff') }}>
      <Text style={{ fontSize: 13.5, color: tfg(on ? C.brand : C.slate), fontWeight: on ? '700' : '500' }}>{on ? '✓ ' : ''}{label}</Text>
    </Pressable>
  );
}

function Section({ title, right, children }: { title: string; right?: string; children: React.ReactNode }) {
  return (
    <View style={s.card}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
        <Text style={[s.section, { flex: 1, marginBottom: 0 }]}>{title}</Text>
        {right ? <Text style={{ color: C.muted, fontSize: 12.5, fontWeight: '700' }}>{right}</Text> : null}
      </View>
      {children}
    </View>
  );
}

/** Live preview of the PDF with the current choices, drawn by the server one
 *  page at a time. It waits a moment after the last change before redrawing,
 *  and opens full screen (with zoom) on tap. */
export function PdfPreview({ url }: { url: string }) {
  const [key, setKey] = useState(url);
  const [info, setInfo] = useState<{ pages: number; ratio: number } | null>(null);
  const [err, setErr] = useState('');
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [big, setBig] = useState(false);
  const [zoom, setZoom] = useState(1);
  const { width } = useWindowDimensions();
  useEffect(() => { const t = setTimeout(() => setKey(url), 900); return () => clearTimeout(t); }, [url]);
  useEffect(() => {
    let off = false;
    setErr(''); setLoading(true);
    api.get<any>('/staff/site-preview' + withQuery(key, { _pv_info: '1' }))
      .then((r) => { if (off) return; setInfo({ pages: r.pages || 1, ratio: r.width && r.height ? r.width / r.height : 1.414 }); setPage((n) => Math.min(n, r.pages || 1)); })
      .catch((e) => { if (!off) { setErr(e?.message || 'Could not draw the preview.'); setLoading(false); } });
    return () => { off = true; };
  }, [key]);
  const img = info && !err ? '/staff/site-preview' + withQuery(key, { _pv_page: String(page), _pv_w: '1000' }) : null;
  const src = useAuthSource(img);
  useEffect(() => { if (img) setLoading(true); }, [img]);
  const stale = key !== url;
  const ratio = info?.ratio || 1.414;
  return (
    <View style={[s.card, { padding: 8 }]}>
      <Pressable onPress={() => { if (src) { setZoom(1); setBig(true); } }} accessibilityLabel="Open the preview full screen">
        <View style={{ width: '100%', aspectRatio: ratio, backgroundColor: tbg('#f8fafc'), borderRadius: 8, overflow: 'hidden', borderWidth: 1, borderColor: C.line }}>
          {src ? <Image source={src} resizeMode="contain" style={{ width: '100%', height: '100%', backgroundColor: tbg('#fff') }}
            onLoad={() => setLoading(false)} onError={() => { setLoading(false); setErr('Could not draw the preview.'); }} /> : null}
          {loading || stale || err ? (
            <View style={{ position: 'absolute', top: 0, left: 0, right: 0, bottom: 0, alignItems: 'center', justifyContent: 'center', backgroundColor: 'rgba(248,250,252,0.75)', padding: 16 }}>
              {err ? <Text style={{ color: C.bad, textAlign: 'center' }}>{err}</Text>
                : <><ActivityIndicator color={C.brand} /><Text style={{ color: C.muted, marginTop: 6 }}>{stale ? 'Updating…' : 'Drawing…'}</Text></>}
            </View>
          ) : null}
        </View>
      </Pressable>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 8 }}>
        <Pressable disabled={page <= 1} onPress={() => setPage(page - 1)} accessibilityLabel="Previous page" hitSlop={8} style={{ padding: 6, opacity: page <= 1 ? 0.3 : 1 }}>
          <Icon name="chevron-back" size={20} color={C.slate} />
        </Pressable>
        <Text style={{ flex: 1, textAlign: 'center', color: C.muted, fontSize: 12.5 }}>
          {info ? `Page ${page} of ${info.pages} · tap to view full screen` : 'Preview'}
        </Text>
        <Pressable disabled={!info || page >= info.pages} onPress={() => setPage(page + 1)} accessibilityLabel="Next page" hitSlop={8}
          style={{ padding: 6, opacity: !info || page >= info.pages ? 0.3 : 1 }}>
          <Icon name="chevron-forward" size={20} color={C.slate} />
        </Pressable>
      </View>
      <Modal visible={big} animationType="fade" onRequestClose={() => setBig(false)}>
        <View style={{ flex: 1, backgroundColor: tbg('#0f172a') }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', padding: 12, paddingTop: 40 }}>
            <Pressable onPress={() => setBig(false)} accessibilityLabel="Close" style={{ padding: 8 }}><Icon name="close" size={24} color={tfg('#fff')} /></Pressable>
            <Text style={{ color: tfg('#cbd5e1'), marginLeft: 6 }}>{info ? `Page ${page} of ${info.pages}` : ''}</Text>
            <View style={{ flex: 1 }} />
            <Pressable onPress={() => setZoom((z) => Math.max(1, z - 0.5))} accessibilityLabel="Zoom out" style={{ padding: 8 }}><Icon name="remove-circle-outline" size={26} color={tfg('#fff')} /></Pressable>
            <Text style={{ color: '#fff', width: 52, textAlign: 'center' }}>{Math.round(zoom * 100)}%</Text>
            <Pressable onPress={() => setZoom((z) => Math.min(4, z + 0.5))} accessibilityLabel="Zoom in" style={{ padding: 8 }}><Icon name="add-circle-outline" size={26} color={tfg('#fff')} /></Pressable>
          </View>
          <ScrollView maximumZoomScale={4} minimumZoomScale={1} contentContainerStyle={{ padding: 12 }}>
            <ScrollView horizontal contentContainerStyle={{ width: (width - 24) * zoom }}>
              {src ? <Image source={src} resizeMode="contain" style={{ width: (width - 24) * zoom, aspectRatio: ratio, backgroundColor: tbg('#fff') }} /> : null}
            </ScrollView>
          </ScrollView>
          {info && info.pages > 1 ? (
            <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 30, padding: 14 }}>
              <Pressable disabled={page <= 1} onPress={() => setPage(page - 1)} accessibilityLabel="Previous page" style={{ opacity: page <= 1 ? 0.3 : 1 }}><Icon name="chevron-back-circle" size={36} color={tfg('#fff')} /></Pressable>
              <Pressable disabled={page >= info.pages} onPress={() => setPage(page + 1)} accessibilityLabel="Next page" style={{ opacity: page >= info.pages ? 0.3 : 1 }}><Icon name="chevron-forward-circle" size={36} color={tfg('#fff')} /></Pressable>
            </View>
          ) : null}
        </View>
      </Modal>
    </View>
  );
}

export function PdfOptionsScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [orient, setOrient] = useState('landscape');
  const [size, setSize] = useState('A4');
  const [cols, setCols] = useState('');
  const [mode, setMode] = useState('combined');
  const [order, setOrder] = useState('name');
  const [theme, setTheme] = useState('classic');
  const [signers, setSigners] = useState('both');
  const [bw, setBw] = useState(false);
  const [names, setNames] = useState<string[]>(['surname', 'first']);
  const [midInit, setMidInit] = useState(false);
  const [subjects, setSubjects] = useState<string[]>([]);
  const [on, setOn] = useState<Record<string, boolean>>({});
  const [busy, setBusy] = useState('');
  const [ready, setReady] = useState(false);   // the defaults are in place

  // [param, label, on by default, theme]
  const options: [string, string, boolean, string][] = useMemo(() => (d?.options || [['title', '“COMPETENCE RESULT” heading']])
    .map((o: any[]) => [o[0], o[1], o.length > 2 ? !!o[2] : true, o.length > 3 ? o[3] || '' : '']), [d]);
  useEffect(() => {
    if (!d) return;
    setOn(Object.fromEntries(options.map(([k, , def]) => [k, def])));
    setReady(true);
    setSubjects((d.subject_choices || []).filter((c: any) => c.checked).map((c: any) => c.name));
  }, [d]); // eslint-disable-line
  const active = options.filter(([, , , th]) => !th || !d?.show_theme || th === theme);

  const query = (extra: Record<string, string> = {}) => {
    const q: Record<string, any> = {};
    if (d.show_theme && theme !== 'classic') q.theme = theme;
    active.forEach(([k, , def]) => { if (!!on[k] !== def) q[k] = on[k] ? '1' : '0'; });
    if ((d.subject_choices || []).length) q.subjects = subjects.join(',');
    if (d.show_orient) q.orient = orient;
    if (d.show_size) q.size = size;
    if (d.show_layout_mode) q.mode = mode;
    if (d.show_signers) q.signers = signers;
    if (d.show_order && order !== 'name') q.order = order;
    if (d.show_cols && cols !== '') q.cols = cols;
    if (bw && d.show_signers) q.bw = '1';
    if (d.show_names) {
      if (names.length) q.names = names.join(',');
      if (midInit) q.mid_init = '1';
    }
    return { ...q, ...extra };
  };
  const get = async (kind: 'pdf' | 'xlsx') => {
    setBusy(kind);
    await download(withQuery(kind === 'pdf' ? d.pdf_url : d.xlsx_url, query()), d.title || 'PDF');
    setBusy('');
  };

  return (
    <PageView p={p}>{() => (
      <>
        <Head title={d.title || 'Print'} sub={d.exam?.display_name} />
        {ready ? <PdfPreview url={withQuery(d.pdf_url, query())} /> : null}
        {d.show_orient || d.show_size || d.show_cols || d.show_layout_mode ? (
          <Section title="PAPER">
            {d.show_orient ? (<>
              <Text style={lab}>Orientation</Text>
              <Seg value={orient} onChange={setOrient} options={[{ value: 'landscape', label: 'Landscape' }, { value: 'portrait', label: 'Portrait' }]} />
            </>) : null}
            {d.show_size ? <Select label="Paper size" value={size} options={SIZES} onChange={setSize} /> : null}
            {d.show_cols ? (<>
              <Text style={lab}>Layout</Text>
              <Seg value={cols} onChange={setCols} options={[{ value: '', label: 'Split across sheets' }, { value: '0', label: 'One wide page' }]} />
            </>) : null}
            {d.show_layout_mode ? (
              <Select label="Score & grade" value={mode} onChange={setMode}
                options={[{ value: 'combined', label: 'One column per subject' }, { value: 'separate', label: 'Separate Score & Grade columns' }]} />
            ) : null}
          </Section>
        ) : null}

        {(d.subject_choices || []).length ? (
          <Section title="SUBJECTS" right={`${subjects.length} of ${d.subject_choices.length}`}>
            <View style={{ flexDirection: 'row', gap: 16, marginBottom: 6 }}>
              <Pressable onPress={() => setSubjects(d.subject_choices.map((c: any) => c.name))}><Text style={link}>Select all</Text></Pressable>
              <Pressable onPress={() => setSubjects([])}><Text style={link}>Clear all</Text></Pressable>
            </View>
            <View style={wrap}>
              {d.subject_choices.map((c: any) => {
                const v = subjects.includes(c.name);
                return <Chip key={c.name} on={v} label={c.name} onPress={() => setSubjects(v ? subjects.filter((x) => x !== c.name) : [...subjects, c.name])} />;
              })}
            </View>
            <Text style={hint}>Only ticked subjects become columns. Ticked to start with: the subjects your SSS3 students registered for WAEC.</Text>
          </Section>
        ) : null}

        {d.show_names ? (
          <Section title="NAMES TO SHOW">
            <View style={wrap}>
              {NAMES.map((n) => {
                const v = names.includes(n.value);
                return <Chip key={n.value} on={v} label={n.label} onPress={() => setNames(v ? names.filter((x) => x !== n.value) : [...names, n.value])} />;
              })}
            </View>
            <Check label="Middle name as initial" sub="Okafor C. John" value={midInit} onChange={setMidInit} />
          </Section>
        ) : null}

        {d.show_order ? (
          <Section title="ORDER OF PAGES">
            <Seg value={order} onChange={setOrder} options={[{ value: 'name', label: 'Surname A–Z' }, { value: 'rank', label: 'Position (highest first)' }]} />
          </Section>
        ) : null}

        {'jamb_logo_url' in (d || {}) && !d.jamb_logo_url ? (
          <View style={[s.card, { flexDirection: 'row', alignItems: 'center', gap: 10 }]}>
            <Icon name="image-outline" size={20} color={C.muted} />
            <Text style={{ flex: 1, color: C.muted, fontSize: 13 }}>No JAMB logo uploaded yet, so a plain “Mock UTME” seal is printed. Upload the logo once on the website’s print page.</Text>
          </View>
        ) : null}

        {d.show_theme ? (
          <Section title="THEME">
            <Seg value={theme} onChange={setTheme} options={THEMES.map((t) => ({ value: t, label: t[0].toUpperCase() + t.slice(1) }))} />
          </Section>
        ) : null}

        {d.show_signers ? (
          <Section title="SIGNATURE & COLOUR">
            <Select label="Signature" value={signers} options={SIGNERS} onChange={setSigners} />
            <Check label="Black & white (print-friendly)" value={bw} onChange={setBw} />
          </Section>
        ) : null}

        <Section title="INCLUDE IN THE PDF" right={`${active.filter(([k]) => on[k]).length} of ${active.length} on`}>
          {active.map(([k, l]) => <Check key={k} label={l} value={!!on[k]} onChange={(v) => setOn({ ...on, [k]: v })} />)}
        </Section>

        <SaveBar text={d.title || 'PDF'} sub="Opens the file with these choices">
          <View style={{ flexDirection: 'row', gap: 8 }}>
            {d.xlsx_url ? <Button title="Excel" kind="ghost" icon="grid" busy={busy === 'xlsx'} onPress={() => get('xlsx')} style={{ minHeight: 46 }} /> : null}
            <Button title="PDF" icon="document-text" busy={busy === 'pdf'} onPress={() => get('pdf')} style={{ minHeight: 46 }} />
          </View>
        </SaveBar>
      </>
    )}</PageView>
  );
}

const lab = { color: C.slate, fontWeight: '700' as const, fontSize: 13.5, marginBottom: 6, marginTop: 4 };
const link = { color: C.brand, fontWeight: '700' as const };
const wrap = { flexDirection: 'row' as const, flexWrap: 'wrap' as const, gap: 8, marginBottom: 6 };
const hint = { color: C.muted, fontSize: 12, marginTop: 4 };
