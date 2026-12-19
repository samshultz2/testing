import React, { useState } from 'react';
import { Image, Pressable, View } from 'react-native';
import { getBaseUrl, getToken, authHeaders } from '../../api';
import { download } from '../../site';
import { Check, Seg, Sheet } from '../../kit';
import { Button, C, s, Text } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

const FORMATS = [['pdf', 'PDF'], ['image', 'Image'], ['word', 'Word'], ['excel', 'Excel']] as const;
const NOTE: Record<string, string> = {
  pdf: 'Ready to print. Long classes run onto more pages with the headings repeated.',
  image: 'A sharp PNG (several pages come as a zip) — good for WhatsApp.',
  word: 'An editable Word document with the same table.',
  excel: 'A spreadsheet with the same columns, highlights and statistics rows.',
};

/** The broadsheet export: format, design, paper, order, columns and blocks,
 *  with a live preview of the page — the same options as the website. */
export function ExportSheet({ open, onClose, url, options, filter, rowsShown }:
  { open: boolean; onClose: () => void; url: string; options: any[]; filter?: { min: number; field: string; label: string } | null; rowsShown: number }) {
  const [o, setO] = useState<Record<string, any>>(() => {
    const b: Record<string, any> = { format: 'pdf', theme: 'aurora', style: 'colour', paper: 'A4', orient: 'landscape', size: 'm', sort: 'position' };
    options.forEach((op) => { b[op.key] = op.on; });
    return b;
  });
  const [page, setPage] = useState(1);
  const set = (k: string, v: any) => { setO((x) => ({ ...x, [k]: v })); setPage(1); };
  const query = (format: string, extra: Record<string, string> = {}) => {
    const q: string[] = [`format=${format}`];
    ['theme', 'style', 'paper', 'orient', 'size', 'sort'].forEach((k) => q.push(`${k}=${encodeURIComponent(o[k])}`));
    options.forEach((op) => q.push(`${op.key}=${o[op.key] ? 1 : 0}`));
    if (filter) { q.push(`min_score=${filter.min}`, `filter_field=${encodeURIComponent(filter.field)}`); }
    Object.entries(extra).forEach(([k, v]) => q.push(`${k}=${encodeURIComponent(v)}`));
    return url + (url.includes('?') ? '&' : '?') + q.join('&');
  };
  const group = (g: string) => options.filter((op) => op.group === g);
  const preview = { uri: `${getBaseUrl()}/api/v1/staff/site${query('image', { preview: '1', page: String(page) })}`,
    headers: authHeaders() };
  const L = ({ t }: { t: string }) => <Text style={[s.label, { marginTop: 10 }]}>{t}</Text>;
  return (
    <Sheet open={open} title="Export broadsheet" onClose={onClose}>
      {filter ? <Text style={{ color: C.brand, marginBottom: 8 }}>Only the {rowsShown} students matching your filter ({filter.label}) are exported.</Text> : null}
      <L t="Format" />
      <Seg options={FORMATS.map(([v, l]) => ({ value: v, label: l }))} value={o.format} onChange={(v) => set('format', v)} />
      <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>{NOTE[o.format]}</Text>
      <View style={{ backgroundColor: tbg('#f1f5f9'), borderRadius: 14, overflow: 'hidden', marginTop: 6 }}>
        <Image source={preview} style={{ width: '100%', height: 220 }} resizeMode="contain" accessibilityLabel={`Preview of page ${page}`} />
        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', padding: 8 }}>
          <Pressable disabled={page <= 1} onPress={() => setPage(page - 1)} hitSlop={8}><Text style={{ color: tfg(page <= 1 ? C.faint : C.brand), fontWeight: '700' }}>‹ Previous</Text></Pressable>
          <Text style={{ color: C.muted, fontSize: 13 }}>Preview · page {page}</Text>
          <Pressable onPress={() => setPage(page + 1)} hitSlop={8}><Text style={{ color: C.brand, fontWeight: '700' }}>Next ›</Text></Pressable>
        </View>
      </View>
      {o.style !== 'bw' ? (<><L t="Design" />
        <Seg options={[{ value: 'aurora', label: 'Aurora' }, { value: 'minimal', label: 'Minimal' }]} value={o.theme} onChange={(v) => set('theme', v)} /></>) : null}
      <L t="Style" />
      <Seg options={[{ value: 'colour', label: 'Colour' }, { value: 'bw', label: 'Black & white' }]} value={o.style} onChange={(v) => set('style', v)} />
      <L t="Text size" />
      <Seg options={[{ value: 's', label: 'S' }, { value: 'm', label: 'M' }, { value: 'l', label: 'L' }]} value={o.size} onChange={(v) => set('size', v)} />
      {o.format !== 'excel' ? (<>
        <L t="Paper" />
        <Seg options={[{ value: 'A4', label: 'A4' }, { value: 'A3', label: 'A3' }]} value={o.paper} onChange={(v) => set('paper', v)} />
        <L t="Orientation" />
        <Seg options={[{ value: 'landscape', label: 'Landscape' }, { value: 'portrait', label: 'Portrait' }]} value={o.orient} onChange={(v) => set('orient', v)} />
      </>) : null}
      <L t="Order students" />
      <Seg options={[{ value: 'position', label: 'Position' }, { value: 'name', label: 'A–Z' }, { value: 'gender', label: 'Boys first' }]} value={o.sort} onChange={(v) => set('sort', v)} />
      <L t="Columns (every subject is always included)" />
      {group('columns').map((op) => <Check key={op.key} label={op.label} value={!!o[op.key]} onChange={(v) => set(op.key, v)} />)}
      <L t="On the page" />
      {group('blocks').map((op) => <Check key={op.key} label={op.label} value={!!o[op.key]} onChange={(v) => set(op.key, v)} />)}
      <Button title={`Download ${FORMATS.find((f) => f[0] === o.format)![1]}`} icon="download" style={{ marginTop: 14 }}
        onPress={() => { onClose(); download(query(o.format), 'Broadsheet'); }} />
    </Sheet>
  );
}
