import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, View } from 'react-native';
import { download, useSite, withQuery } from '../site';
import { Check, Head, PageView, SaveBar, Seg, Select } from '../kit';
import { Button, C, s, Text } from '../ui';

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

function Chip({ on, label, onPress }: { on: boolean; label: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} accessibilityRole="checkbox" accessibilityState={{ checked: on }}
      style={{ paddingHorizontal: 13, paddingVertical: 8, borderRadius: 999, borderWidth: 1.5, borderColor: on ? C.brand : C.line, backgroundColor: on ? '#eef2ff' : '#fff' }}>
      <Text style={{ fontSize: 13.5, color: on ? C.brand : C.slate, fontWeight: on ? '700' : '500' }}>{on ? '✓ ' : ''}{label}</Text>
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

export function PdfOptionsScreen({ route }: any) {
  const p = useSite(route.params?.url);
  const d = p.data;
  const [orient, setOrient] = useState('landscape');
  const [size, setSize] = useState('A4');
  const [cols, setCols] = useState('');
  const [mode, setMode] = useState('combined');
  const [theme, setTheme] = useState('classic');
  const [signers, setSigners] = useState('both');
  const [bw, setBw] = useState(false);
  const [names, setNames] = useState<string[]>(['surname', 'first']);
  const [midInit, setMidInit] = useState(false);
  const [subjects, setSubjects] = useState<string[]>([]);
  const [on, setOn] = useState<Record<string, boolean>>({});
  const [busy, setBusy] = useState('');

  // [param, label, on by default, theme]
  const options: [string, string, boolean, string][] = useMemo(() => (d?.options || [['title', '“COMPETENCE RESULT” heading']])
    .map((o: any[]) => [o[0], o[1], o.length > 2 ? !!o[2] : true, o.length > 3 ? o[3] || '' : '']), [d]);
  useEffect(() => {
    if (!d) return;
    setOn(Object.fromEntries(options.map(([k, , def]) => [k, def])));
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
