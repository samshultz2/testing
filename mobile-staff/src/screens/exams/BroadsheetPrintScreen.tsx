import React, { useEffect, useState } from 'react';
import { Pressable, View } from 'react-native';
import { download, useSite, withQuery } from '../../site';
import { Check, Head, PageView, SaveBar, Seg, Select } from '../../kit';
import { Button, C, Field, s, Text } from '../../ui';
import { Chip, PdfPreview } from '../PdfOptionsScreen';

/* Print a WAEC or NECO broadsheet, as on the website: the standard print
   (orientation, paper, layout) or a custom download (heading, streams, names,
   subjects, in PDF / Excel / CSV / image), with a live preview of the PDF. */

const STREAMS = ['Science', 'Arts', 'Commercial'];
const NAMES = [{ value: 'surname', label: 'Surname' }, { value: 'first', label: 'First name' }, { value: 'middle', label: 'Middle name' }];
const SIZES = [{ value: 'A4', label: 'A4' }, { value: 'A3', label: 'A3', sub: 'More columns per sheet' }, { value: 'A2', label: 'A2', sub: 'The most columns per sheet' }];

function Section({ title, right, children }: { title: string; right?: React.ReactNode; children: React.ReactNode }) {
  return (
    <View style={s.card}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
        <Text style={[s.section, { flex: 1, marginBottom: 0 }]}>{title}</Text>
        {right}
      </View>
      {children}
    </View>
  );
}

export function BroadsheetPrintScreen({ route }: any) {
  const p = useSite(route.params?.url || '/results/waec/broadsheet');
  const d = p.data;
  const bd = /\/results\/neco\//.test(p.url) ? 'neco' : 'waec';
  // JSS3 / Basic 6 broadsheets (/jss3-exams/<body>/broadsheet) print the same way, by arm.
  const school = /-exams\/(state|federal)\/broadsheet/.test(p.url);
  const base = school ? p.url.split('?')[0] : `/results/${bd}/broadsheet`;
  const BN = school ? (d?.bs?.scheme?.exam_name || 'Exam') : bd === 'neco' ? 'NECO' : 'WAEC';
  const [order, setOrder] = useState('name');
  const [kind, setKind] = useState<'standard' | 'custom'>('standard');
  const [orient, setOrient] = useState('landscape');
  const [size, setSize] = useState('A4');
  const [cols, setCols] = useState('');
  const [title, setTitle] = useState('');
  const [streams, setStreams] = useState<string[]>([]);
  const [names, setNames] = useState<string[]>(['surname', 'first', 'middle']);
  const [midInit, setMidInit] = useState(false);
  const [subjects, setSubjects] = useState<string[]>([]);
  const [busy, setBusy] = useState('');
  const all: string[] = d?.bs?.subjects || [];
  useEffect(() => { if (d) setSubjects(d.bs?.subjects || []); }, [d]);
  const year = d?.selected_year ?? d?.year;
  const groups: string[] = school ? (d?.bs?.arms || []).filter((a: string) => a && a !== 'Unassigned') : STREAMS;

  // Picking streams ticks exactly the subjects students in those streams offered.
  const pickStreams = (next: string[]) => {
    setStreams(next);
    if (!next.length || school) return;
    const want = new Set<string>();
    next.forEach((st) => (d.stream_subjects?.[st] || []).forEach((x: string) => want.add(x)));
    if (want.size) setSubjects(all.filter((x) => want.has(x)));
  };

  const standardUrl = (extra: Record<string, any> = {}) => withQuery(`${base}.pdf`, {
    year, orient, size: size === 'A4' ? undefined : size, cols: cols || undefined, ...extra });
  const customUrl = (format: string, extra: Record<string, any> = {}) => withQuery(`${base}/download`, {
    year, format, title: title.trim() || undefined, [school ? 'arms' : 'streams']: streams.length ? streams.join(',') : undefined,
    order: school && order === 'position' ? 'position' : undefined,
    subjects: subjects.length && subjects.length < all.length ? subjects.join(',') : undefined,
    names: names.length ? names.join(',') : undefined, mid_init: midInit ? '1' : undefined, ...extra });
  const previewUrl = kind === 'standard' ? standardUrl() : customUrl('pdf');

  const get = async (format: string) => {
    setBusy(format);
    if (kind === 'standard') await download(format === 'excel' ? (school ? customUrl('excel') : withQuery(`/results/${bd}/broadsheet/export`, { year })) : standardUrl(), `${BN} broadsheet`);
    else {
      const r = await download(customUrl(format), `${BN} broadsheet`);
      // A long sheet comes as several pictures: fetch the rest one by one.
      if (format === 'image' && r.ok && (r.pages || 1) > 1) {
        for (let n = 2; n <= (r.pages || 1); n++) await download(customUrl('image', { page: n }), `${BN} broadsheet page ${n}`);
      }
    }
    setBusy('');
  };

  return (
    <PageView p={p}>{() => (
      <>
        <Head title={`Print ${BN} broadsheet`} sub={`${year || ''} · ${d.bs?.rows?.length || 0} candidates`} />
        <Seg value={kind} onChange={setKind} options={[{ value: 'standard', label: 'Standard print' }, { value: 'custom', label: 'Custom download' }]} />
        {d.bs?.rows?.length ? <PdfPreview url={previewUrl} /> : <Text style={{ color: C.muted }}>No {BN} results for this year yet.</Text>}

        {kind === 'standard' ? (
          <Section title="PAPER">
            <Text style={lab}>Orientation</Text>
            <Seg value={orient} onChange={setOrient} options={[{ value: 'landscape', label: 'Landscape' }, { value: 'portrait', label: 'Portrait' }]} />
            <Select label="Paper size" value={size} options={SIZES} onChange={setSize} />
            <Text style={lab}>Layout</Text>
            <Seg value={cols} onChange={setCols} options={[{ value: '', label: 'One wide page' }, { value: '8', label: 'Split across sheets' }]} />
          </Section>
        ) : (
          <>
            <Section title="HEADING">
              <Field label="Heading (optional)" value={title} onChangeText={setTitle} placeholder="e.g. SSS3 SCIENCE CLASS MERIT LIST" maxLength={120} />
            </Section>
            {school ? (
              <Section title="ORDER">
                <Seg value={order} onChange={setOrder} options={[{ value: 'name', label: 'Surname A–Z' }, { value: 'position', label: 'Position' }]} />
              </Section>
            ) : null}
            {groups.length ? <Section title={school ? 'ARMS' : 'STREAMS'} right={<Text style={hint}>none ticked = all students</Text>}>
              <View style={wrap}>
                {groups.map((st) => {
                  const v = streams.includes(st);
                  return <Chip key={st} on={v} label={st} onPress={() => pickStreams(v ? streams.filter((x) => x !== st) : [...streams, st])} />;
                })}
              </View>
            </Section> : null}
            <Section title="NAMES TO SHOW">
              <View style={wrap}>
                {NAMES.map((n) => {
                  const v = names.includes(n.value);
                  return <Chip key={n.value} on={v} label={n.label} onPress={() => setNames(v ? names.filter((x) => x !== n.value) : [...names, n.value])} />;
                })}
              </View>
              <Check label="Middle name as initial" sub="e.g. Okafor C. John" value={midInit} onChange={setMidInit} />
            </Section>
            <Section title="SUBJECTS" right={<Text style={hint}>{subjects.length} of {all.length}</Text>}>
              <View style={{ flexDirection: 'row', gap: 16, marginBottom: 6 }}>
                <Pressable onPress={() => setSubjects(all)}><Text style={link}>All</Text></Pressable>
                <Pressable onPress={() => setSubjects([])}><Text style={link}>None</Text></Pressable>
              </View>
              <View style={wrap}>
                {all.map((x) => {
                  const v = subjects.includes(x);
                  return <Chip key={x} on={v} label={x} onPress={() => setSubjects(v ? subjects.filter((y) => y !== x) : all.filter((y) => y === x || subjects.includes(y)))} />;
                })}
              </View>
            </Section>
            <Section title="OTHER FORMATS">
              <View style={{ flexDirection: 'row', gap: 8 }}>
                <Button title="CSV" kind="ghost" icon="document" busy={busy === 'csv'} onPress={() => get('csv')} style={{ flex: 1 }} />
                <Button title="Image (PNG)" kind="ghost" icon="image" busy={busy === 'image'} onPress={() => get('image')} style={{ flex: 1 }} />
              </View>
            </Section>
          </>
        )}

        <SaveBar text={kind === 'standard' ? 'Standard broadsheet' : 'Custom broadsheet'} sub={kind === 'standard' ? 'With these paper settings' : 'With these students and subjects'}>
          <View style={{ flexDirection: 'row', gap: 8 }}>
            <Button title="Excel" kind="ghost" busy={busy === 'excel'} onPress={() => get('excel')} style={{ minHeight: 44 }} />
            <Button title="PDF" icon="document-text" busy={busy === 'pdf'} onPress={() => get('pdf')} style={{ minHeight: 44 }} />
          </View>
        </SaveBar>
      </>
    )}</PageView>
  );
}

const lab = { color: C.slate, fontWeight: '700' as const, fontSize: 13.5, marginBottom: 6, marginTop: 4 };
const link = { color: C.brand, fontWeight: '700' as const };
const wrap = { flexDirection: 'row' as const, flexWrap: 'wrap' as const, gap: 8, marginBottom: 6 };
const hint = { color: C.muted, fontSize: 12.5, fontWeight: '700' as const };
