import React, { useEffect, useMemo, useState } from 'react';
import { ActivityIndicator, Image, Modal, Pressable, ScrollView, TextInput, View, useWindowDimensions } from 'react-native';
import { afterTouch } from '../../touch';
import { useAuthSource } from '../../authImage';
import { confirm } from '../../confirm';
import { act, canWrite, downloadPost, useSite, withQuery } from '../../site';
import { ActionMenu, Blank, Check, Head, PageView, SaveBar, Search, Select, Seg, Sheet, useNotice } from '../../kit';
import { Button, C, F, Field, Icon, s, Text } from '../../ui';
import { Chip } from '../students/common';
import { tbg, tfg, tbd } from '../../theme';

const B = '/results/waec/certificate';
type Comp = { key: string; label: string; available: boolean; default: boolean; config: any };
type Tpl = { key: string; name: string; desc: string; landscape: boolean };

/** Template designs as swipeable cards. */
function TemplatePicker({ list, value, onChange }: { list: Tpl[]; value: string; onChange: (k: string) => void }) {
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -16, marginBottom: 12 }} contentContainerStyle={{ paddingHorizontal: 16, gap: 10 }}>
      {list.map((t) => {
        const on = t.key === value;
        return (
          <Pressable key={t.key} onPress={() => onChange(t.key)} accessibilityRole="radio" accessibilityState={{ checked: on }}
            style={{ width: 190, padding: 12, borderRadius: 14, backgroundColor: tbg(on ? C.soft : '#fff'), borderWidth: 1.5, borderColor: tbd(on ? C.brand : '#e2e8f0') }}>
            <View style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Icon name={on ? 'radio-button-on' : 'radio-button-off'} size={18} color={tfg(on ? C.brand : C.faint)} />
              <Text style={{ flex: 1, marginLeft: 6, color: C.ink, fontWeight: '700' }} numberOfLines={1}>{t.name}</Text>
            </View>
            {t.landscape ? <Text style={{ color: tfg('#b45309'), fontSize: 11.5, fontWeight: '700', marginTop: 4 }}>LANDSCAPE</Text> : null}
            <Text style={{ color: C.muted, fontSize: 12, marginTop: 4 }} numberOfLines={3}>{t.desc}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

/** The live preview, with a full-screen zoomable view on tap. */
function Preview({ url, landscape }: { url: string; landscape: boolean }) {
  const [busy, setBusy] = useState(true);
  const [bad, setBad] = useState(false);
  const [big, setBig] = useState(false);
  const [zoom, setZoom] = useState(1);
  const { width } = useWindowDimensions();
  useEffect(() => { setBusy(true); setBad(false); }, [url]);
  const ratio = landscape ? 1.414 : 1 / 1.414;
  const src = useAuthSource('/staff/site' + url);
  return (
    <>
      <Pressable onPress={() => { setZoom(1); setBig(true); }} accessibilityLabel="Open the preview full screen"
        style={[s.card, { padding: 8, marginBottom: 12 }]}>
        <View style={{ width: '100%', aspectRatio: ratio, backgroundColor: tbg('#f8fafc'), borderRadius: 8, overflow: 'hidden' }}>
          {src ? <Image source={src} resizeMode="contain" style={{ width: '100%', height: '100%' }}
            onLoad={() => setBusy(false)} onError={() => { setBusy(false); setBad(true); }} /> : null}
          {busy || bad ? (
            <View style={{ position: 'absolute', inset: 0, top: 0, left: 0, right: 0, bottom: 0, alignItems: 'center', justifyContent: 'center', backgroundColor: 'rgba(248,250,252,0.7)' }}>
              {bad ? <Text style={{ color: C.bad }}>Could not draw the preview.</Text> : <><ActivityIndicator color={C.brand} /><Text style={{ color: C.muted, marginTop: 6 }}>Drawing…</Text></>}
            </View>
          ) : null}
        </View>
        <View style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'center', marginTop: 8 }}>
          <Icon name="expand-outline" size={15} color={C.muted} />
          <Text style={{ color: C.muted, fontSize: 12.5, marginLeft: 5 }}>Live preview · tap to view full screen</Text>
        </View>
      </Pressable>
      <Modal visible={big} animationType="fade" onRequestClose={() => setBig(false)}>
        <View style={{ flex: 1, backgroundColor: tbg('#0f172a') }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', padding: 12, paddingTop: 40 }}>
            <Pressable onPress={() => setBig(false)} accessibilityLabel="Close" style={{ padding: 8 }}><Icon name="close" size={24} color={tfg('#fff')} /></Pressable>
            <View style={{ flex: 1 }} />
            <Pressable onPress={() => setZoom((z) => Math.max(1, z - 0.5))} accessibilityLabel="Zoom out" style={{ padding: 8 }}><Icon name="remove-circle-outline" size={26} color={tfg('#fff')} /></Pressable>
            <Text style={{ color: '#fff', width: 52, textAlign: 'center' }}>{Math.round(zoom * 100)}%</Text>
            <Pressable onPress={() => setZoom((z) => Math.min(3, z + 0.5))} accessibilityLabel="Zoom in" style={{ padding: 8 }}><Icon name="add-circle-outline" size={26} color={tfg('#fff')} /></Pressable>
          </View>
          <ScrollView maximumZoomScale={4} minimumZoomScale={1} contentContainerStyle={{ padding: 12 }}>
            <ScrollView horizontal maximumZoomScale={4} contentContainerStyle={{ width: (width - 24) * zoom }}>
              {src ? <Image source={src} resizeMode="contain" style={{ width: (width - 24) * zoom, aspectRatio: ratio, backgroundColor: tbg('#fff') }} /> : null}
            </ScrollView>
          </ScrollView>
        </View>
      </Modal>
    </>
  );
}

/** WAEC result slip / certificate: pick a student, then design and download. */
export function WaecCertScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || B);
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const [tpl, setTpl] = useState('');
  const [on, setOn] = useState<Set<string>>(new Set());
  const [cfg, setCfg] = useState<{ size: string; footer: string }>({ size: 'medium', footer: '' });
  const [pv, setPv] = useState('');
  const [busy, setBusy] = useState('');
  const [sheet, setSheet] = useState(false);
  const [pname, setPname] = useState('');
  const comps: Comp[] = useMemo(() => (d?.groups || []).flatMap((g: any) => g[1]), [d]);
  useEffect(() => {
    if (!d?.student) return;
    setTpl(d.default_template || 'prestige');
    setOn(new Set(Object.keys(d.show || {}).filter((k) => d.show[k])));
  }, [d]);
  // Live search of students with WAEC results (picker stage).
  useEffect(() => {
    if (!d || d.student) return;
    const t = setTimeout(() => afterTouch(() => p.go({ q })), 400);
    return () => clearTimeout(t);
  }, [q]); // eslint-disable-line
  const keys = comps.filter((c) => c.available && on.has(c.key)).map((c) => c.key);
  const cfgJson = JSON.stringify({
    ...(on.has('student_photo') ? { student_photo: { size: cfg.size } } : {}),
    ...(cfg.footer.trim() ? { footer_custom: { text: cfg.footer.trim() } } : {}),
  });
  // Redraw the preview a moment after the last change.
  useEffect(() => {
    if (!d?.preview_url || !tpl) return;
    const t = setTimeout(() => setPv(withQuery(d.preview_url, { template: tpl, c: keys.join(','), cfg: cfgJson, scale: '1.6' })), 350);
    return () => clearTimeout(t);
  }, [d, tpl, keys.join(','), cfgJson]); // eslint-disable-line
  const gen = async (fmt: string) => {
    if (!keys.length) return notify('error', 'Tick at least one thing to show.');
    setBusy(fmt);
    const r = await downloadPost(d.generate_url, { student_id: d.student.id, year: d.year, template: tpl, c: keys.join(','), cfg: cfgJson, format: fmt }, `WAEC result (${fmt.toUpperCase()})`);
    setBusy('');
    if (!r.ok) notify('error', r.error || 'Could not make the file.');
  };
  const savePreset = async () => {
    if (!pname.trim()) return notify('error', 'Give the preset a name.');
    setBusy('preset');
    const r = await act(d.save_preset_url, { name: pname.trim(), c: keys.join(',') });
    setBusy('');
    if (!r.ok) return notify('error', r.error);
    setSheet(false); setPname(''); notify('success', r.message); p.refresh();
  };

  return (
    <PageView p={p} footer={() => d?.student && d.year && d.groups?.length ? (
      <SaveBar text="Download" sub={(d.templates || []).find((t: Tpl) => t.key === tpl)?.name}>
        <View style={{ flexDirection: 'row', gap: 6 }}>
          <Button title="PNG" kind="ghost" busy={busy === 'png'} onPress={() => gen('png')} style={{ minHeight: 44, paddingHorizontal: 12 }} />
          <Button title="JPEG" kind="ghost" busy={busy === 'jpg'} onPress={() => gen('jpg')} style={{ minHeight: 44, paddingHorizontal: 12 }} />
          <Button title="PDF" icon="document-outline" busy={busy === 'pdf'} onPress={() => gen('pdf')} style={{ minHeight: 44 }} />
        </View>
      </SaveBar>
    ) : null}>{() => {
      if (!d.student) {
        const list = d.students || [];
        return (
          <>
            <Head title="WAEC result slips" sub="Design and download a branded result slip or certificate"
              right={<ActionMenu items={[
                { icon: 'albums-outline', label: 'Many students at once (ZIP)', onPress: () => navigation.navigate('WaecCertBulk', { url: B + '/bulk' }) },
                { icon: 'color-palette-outline', label: 'Templates and presets', onPress: () => navigation.navigate('WaecCertTemplates', { url: B + '/templates' }) },
              ]} />} />
            <Search value={q} onChange={setQ} placeholder="Find a student by name or ID" />
            {!list.length ? <Blank icon="ribbon-outline" title={q ? 'No match' : 'No WAEC results yet'} text={q ? `No student with WAEC results matches “${q}”.` : 'Enter WAEC results first; students with results show here.'} /> : (
              <View style={[s.card, { paddingVertical: 4 }]}>
                <Text style={{ color: C.muted, fontSize: 12.5, paddingTop: 8 }}>Students with WAEC results{list.length >= 50 ? ' · first 50, search to narrow' : ''}</Text>
                {list.map((x: any, i: number) => (
                  <Pressable key={x.id} onPress={() => navigation.push('WaecCert', { url: x.url })}
                    style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <Icon name="id-card-outline" size={20} color={C.brand} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{x.full_name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{x.student_id}</Text>
                    </View>
                    <Icon name="chevron-forward" size={18} color={C.faint} />
                  </Pressable>
                ))}
              </View>
            )}
          </>
        );
      }
      const cur = (d.templates || []).find((t: Tpl) => t.key === tpl);
      return (
        <>
          <Head title={d.student.name} sub={`${d.student.student_id} · WAEC result slip${d.year ? ` · ${d.year}` : ''}`}
            right={<ActionMenu items={[
              { icon: 'ribbon-outline', label: 'WAEC results', onPress: () => navigation.navigate('ExamStudent', { url: `/results/waec/student/${d.student.id}` }) },
              { icon: 'albums-outline', label: 'Many students at once (ZIP)', onPress: () => navigation.navigate('WaecCertBulk', { url: withQuery(B + '/bulk', { year: d.year || '' }) }) },
              { icon: 'color-palette-outline', label: 'Templates and presets', onPress: () => navigation.navigate('WaecCertTemplates', { url: B + '/templates' }) },
              canWrite(d, 'cert_presets') && keys.length > 0 && { icon: 'bookmark-outline', label: 'Save these choices as a preset', onPress: () => setSheet(true) },
            ].filter(Boolean) as any} />} />
          {banner}
          {!d.year ? <Blank icon="ribbon-outline" title="No WAEC results" text="This student has no WAEC results recorded." /> : (
            <>
              {d.years?.length > 1 ? <Select label="Sitting" value={d.year} options={d.years.map((y: number) => ({ value: y, label: String(y) }))} onChange={(v) => p.go({ year: v })} /> : null}
              {d.recommended ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>Using the school's template “{d.recommended}” for this year.</Text> : null}
              {(d.warnings || []).length ? (
                <View style={[s.card, { backgroundColor: tbg('#fffbeb'), borderWidth: 1, borderColor: tbd('#fde68a'), marginBottom: 12 }]}>
                  <Text style={{ color: tfg('#92400e'), fontWeight: '700', marginBottom: 4 }}>Please note</Text>
                  {d.warnings.map((w: string, i: number) => <Text key={i} style={{ color: tfg('#92400e'), fontSize: 13 }}>• {w}</Text>)}
                </View>
              ) : null}
              {pv ? <Preview url={pv} landscape={!!cur?.landscape} /> : null}
              <Text style={s.label}>Design</Text>
              <TemplatePicker list={d.templates || []} value={tpl} onChange={setTpl} />
              <Text style={s.label}>Quick presets</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6, marginBottom: 14 }}>
                {(d.presets || []).map((pr: any) => (
                  <Chip key={pr.key} text={pr.label} icon="flash-outline" tint="indigo" onPress={() => setOn(new Set(pr.keys))} />
                ))}
                <Chip text="Everything available" icon="checkmark-done-outline" tint="green" onPress={() => setOn(new Set(comps.filter((c) => c.available).map((c) => c.key)))} />
              </View>
              <Text style={s.label}>What to show</Text>
              {(d.groups || []).map(([g, items]: [string, Comp[]]) => (
                <View key={g} style={[s.card, { paddingVertical: 6, marginBottom: 10 }]}>
                  <Text style={{ color: C.muted, fontSize: 12, fontWeight: '700', textTransform: 'uppercase', letterSpacing: 0.5, paddingTop: 6 }}>{g}</Text>
                  {items.map((c) => c.available ? (
                    <View key={c.key}>
                      <Check label={c.label} value={on.has(c.key)} onChange={(v) => { const n = new Set(on); if (v) n.add(c.key); else n.delete(c.key); setOn(n); }} />
                      {c.key === 'student_photo' && on.has(c.key) ? (
                        <View style={{ marginLeft: 32, marginBottom: 6 }}>
                          <Seg value={cfg.size} onChange={(v) => setCfg({ ...cfg, size: v })} options={[{ value: 'small', label: 'Small' }, { value: 'medium', label: 'Medium' }, { value: 'large', label: 'Large' }]} />
                        </View>
                      ) : null}
                      {c.key === 'footer_custom' && on.has(c.key) ? (
                        <TextInput value={cfg.footer} onChangeText={(v) => setCfg({ ...cfg, footer: v })} placeholder="Footer text" placeholderTextColor={C.faint}
                          style={{ marginLeft: 32, marginBottom: 8, borderWidth: 1, borderColor: tbd('#e2e8f0'), borderRadius: 10, paddingHorizontal: 10, paddingVertical: 8, color: C.ink, fontFamily: F.regular }} />
                      ) : null}
                    </View>
                  ) : (
                    <View key={c.key} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, opacity: 0.5 }}>
                      <Icon name="remove-circle-outline" size={22} color={C.faint} />
                      <Text style={{ marginLeft: 10, flex: 1, color: C.ink }}>{c.label}</Text>
                      <Text style={{ color: C.muted, fontSize: 12 }}>No data</Text>
                    </View>
                  ))}
                </View>
              ))}
            </>
          )}
          <Sheet open={sheet} title="Save as a preset" onClose={() => setSheet(false)}>
            <Text style={{ color: C.muted, marginBottom: 8 }}>{keys.length} item{keys.length === 1 ? '' : 's'} ticked. The preset shows up under Quick presets for everyone.</Text>
            <Field label="Preset name" value={pname} onChangeText={setPname} placeholder="e.g. Parents' copy" />
            <Button title="Save preset" icon="bookmark" busy={busy === 'preset'} onPress={savePreset} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Result slips for many students in one ZIP. */
export function WaecCertBulkScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/bulk');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [q, setQ] = useState('');
  const [pick, setPick] = useState<Set<number>>(new Set());
  const [tpl, setTpl] = useState('');
  const [fmt, setFmt] = useState('pdf');
  const [preset, setPreset] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!d) return;
    setPick(new Set((d.students || []).map((x: any) => x.id)));
    setTpl((t) => t || d.default_template || 'prestige');
  }, [d]);
  useEffect(() => {
    if (!d) return;
    const t = setTimeout(() => { if ((d.q || '') !== q) p.go({ q }); }, 450);
    return () => clearTimeout(t);
  }, [q]); // eslint-disable-line
  const presets = d?.presets || [];
  const go = async () => {
    if (!pick.size) return notify('error', 'Tick at least one student.');
    setBusy(true);
    const pr = presets.find((x: any) => x.key === preset);
    const r = await downloadPost(B + '/bulk', {
      year: d.year, template: tpl, format: fmt, student_ids: [...pick].map(String),
      ...(pr ? { c: pr.keys.join(',') } : {}),
    }, 'WAEC result slips (ZIP)');
    setBusy(false);
    if (!r.ok) notify('error', r.error || 'Could not make the ZIP file.');
  };
  return (
    <PageView p={p} footer={() => d?.students?.length ? (
      <SaveBar text={`${pick.size} of ${d.students.length} ticked`} sub={`${fmt.toUpperCase()} files in one ZIP`}>
        <Button title="Download ZIP" icon="download" busy={busy} onPress={go} style={{ minHeight: 46 }} />
      </SaveBar>
    ) : null}>{() => (
      <>
        <Head title="Result slips in bulk" sub="One file per student, all in one ZIP (up to 400)" />
        {banner}
        {!canWrite(d, 'cert_bulk') ? <Text style={{ color: C.muted, marginBottom: 8 }}>You can look, but making bulk files needs permission.</Text> : null}
        <Select label="Sitting" value={d.year ?? ''} options={(d.years || []).map((y: number) => ({ value: y, label: String(y) }))} onChange={(v) => p.go({ year: v })} />
        <Text style={s.label}>Design</Text>
        <TemplatePicker list={d.templates || []} value={tpl} onChange={setTpl} />
        <Text style={s.label}>File type</Text>
        <Seg value={fmt} onChange={setFmt} options={[{ value: 'pdf', label: 'PDF' }, { value: 'png', label: 'PNG' }, { value: 'jpg', label: 'JPEG' }]} />
        <Select label="What to show" value={preset} blank="Each student's usual items" options={presets.map((x: any) => ({ value: x.key, label: x.label }))} onChange={setPreset} />
        <Search value={q} onChange={setQ} placeholder="Find students" />
        {!d.students?.length ? <Blank icon="people-outline" title="No students" text={d.year ? 'No one with WAEC results for this sitting matches.' : 'No WAEC results have been entered yet.'} /> : (
          <View style={[s.card, { paddingVertical: 4 }]}>
            <Check label={pick.size === d.students.length ? 'Untick everyone' : 'Tick everyone'} value={pick.size === d.students.length}
              onChange={(v) => setPick(new Set(v ? d.students.map((x: any) => x.id) : []))} />
            {d.students.map((x: any) => (
              <Check key={x.id} label={x.name || x.full_name} sub={x.student_id} value={pick.has(x.id)}
                onChange={(v) => { const n = new Set(pick); if (v) n.add(x.id); else n.delete(x.id); setPick(n); }} />
            ))}
          </View>
        )}
      </>
    )}</PageView>
  );
}

const EMPTY_TPL = { id: 0, name: '', description: '', base_layout: '', year: '', branch_id: '', is_default: false, preset: '' };

/** Managed templates (per year / branch, default, archive) and saved presets. */
export function WaecCertTemplatesScreen({ route }: any) {
  const p = useSite(route.params?.url || B + '/templates');
  const d = p.data;
  const { notify, banner } = useNotice();
  const [tab, setTab] = useState('templates');
  const [form, setForm] = useState<any>(null);
  const [busy, setBusy] = useState(false);
  const run = async (url: string, fields: any = {}, ask?: [string, string, string]) => {
    if (ask && !(await confirm(ask[0], ask[1], ask[2]))) return;
    const r = await act(url, fields);
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error);
    return r.ok;
  };
  const save = async () => {
    if (!form.name.trim() || !form.base_layout) return notify('error', 'A name and a design are required.');
    setBusy(true);
    const url = form.id ? `${B}/templates/${form.id}/edit` : `${B}/templates`;
    const r = await act(url, { name: form.name, description: form.description, base_layout: form.base_layout, year: form.year, branch_id: form.branch_id, is_default: form.is_default, preset: form.preset });
    setBusy(false);
    if (!r.ok) return notify('error', r.error);
    setForm(null); notify('success', r.message); p.refresh();
  };
  return (
    <PageView p={p}>{() => {
      const w = canWrite(d, 'cert_templates');
      const del = canWrite(d, 'cert_templates_delete');
      const layout = (k: string) => (d.layouts || []).find((l: Tpl) => l.key === k)?.name || k;
      const branch = (id: number | null) => id ? (d.branches || []).find((b: any) => b.id === id)?.name || 'Branch' : 'All branches';
      const presetOf = (r: any) => { try { const o = JSON.parse(r.options_json || '{}'); return o.preset ? (d.presets || []).find((x: any) => x.key === o.preset)?.label || o.preset : o.components ? `${o.components.length} chosen items` : 'Usual items'; } catch { return 'Usual items'; } };
      return (
        <>
          <Head title="Slip templates" sub="Which design each year and branch uses"
            right={w && tab === 'templates' ? <Button title="New" icon="add" onPress={() => setForm({ ...EMPTY_TPL, base_layout: d.layouts?.[0]?.key || '' })} style={{ minHeight: 40, paddingHorizontal: 14 }} /> : undefined} />
          {banner}
          <Seg value={tab} onChange={setTab} options={[{ value: 'templates', label: 'Templates', count: d.rows?.length }, { value: 'presets', label: 'Saved presets', count: d.db_presets?.length }]} />
          {tab === 'templates' ? (!d.rows?.length ? (
            <Blank icon="color-palette-outline" title="No templates yet" text="Without one, every slip uses the generator's default design. Add a template to set the design per year or branch." />
          ) : d.rows.map((r: any) => (
            <View key={r.id} style={[s.card, { marginBottom: 10, opacity: r.status === 'archived' ? 0.65 : 1 }]}>
              <View style={{ flexDirection: 'row', alignItems: 'flex-start' }}>
                <View style={{ flex: 1 }}>
                  <Text style={{ color: C.ink, fontWeight: '700', fontSize: 16 }}>{r.name}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{layout(r.base_layout)} · {r.year || 'Any year'} · {branch(r.branch_id)} · v{r.version}</Text>
                  {r.description ? <Text style={{ color: C.ink, fontSize: 13, marginTop: 4 }}>{r.description}</Text> : null}
                  <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 4, marginTop: 6 }}>
                    {r.is_default ? <Chip text="Default" icon="star" tint="amber" /> : null}
                    <Chip text={r.status === 'active' ? 'Active' : 'Archived'} tint={r.status === 'active' ? 'green' : 'slate'} />
                    <Chip text={presetOf(r)} tint="indigo" />
                  </View>
                </View>
                {w ? <ActionMenu title={r.name} items={[
                  { icon: 'create-outline', label: 'Edit', onPress: () => setForm({ id: r.id, name: r.name, description: r.description || '', base_layout: r.base_layout, year: r.year ?? '', branch_id: r.branch_id ?? '', is_default: !!r.is_default, preset: '' }) },
                  { icon: 'copy-outline', label: 'Duplicate', onPress: () => run(`${B}/templates/${r.id}/duplicate`) },
                  !r.is_default && { icon: 'star-outline', label: 'Make default', onPress: () => run(`${B}/templates/${r.id}/default`) },
                  { icon: r.status === 'active' ? 'archive-outline' : 'refresh-outline', label: r.status === 'active' ? 'Archive' : 'Make active again', onPress: () => run(`${B}/templates/${r.id}/status`) },
                  del && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => run(`${B}/templates/${r.id}/delete`, {}, ['Delete template?', `“${r.name}” will be removed.`, 'Delete']) },
                ].filter(Boolean) as any} /> : null}
              </View>
            </View>
          ))) : (!d.db_presets?.length ? (
            <Blank icon="bookmark-outline" title="No saved presets" text="Save your choices from a student's result slip page to reuse them." />
          ) : (
            <View style={[s.card, { paddingVertical: 4 }]}>
              {d.db_presets.map((x: any, i: number) => {
                let n = 0; try { n = JSON.parse(x.components_json || '[]').length; } catch { /* bad json */ }
                return (
                  <View key={x.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                    <Icon name="bookmark" size={18} color={C.brand} />
                    <View style={{ flex: 1, marginLeft: 10 }}>
                      <Text style={{ color: C.ink, fontWeight: '700' }}>{x.name}</Text>
                      <Text style={{ color: C.muted, fontSize: 12.5 }}>{n} item{n === 1 ? '' : 's'}{x.created_by ? ` · by ${x.created_by}` : ''}</Text>
                    </View>
                    {canWrite(d, 'cert_presets') ? (
                      <Pressable accessibilityLabel={`Delete ${x.name}`} onPress={() => run(`${B}/presets/${x.id}/delete`, {}, ['Delete preset?', `“${x.name}” will be removed.`, 'Delete'])} style={{ padding: 8 }}>
                        <Icon name="trash-outline" size={19} color={C.bad} />
                      </Pressable>
                    ) : null}
                  </View>
                );
              })}
            </View>
          ))}
          <Sheet open={!!form} title={form?.id ? 'Edit template' : 'New template'} onClose={() => setForm(null)}>
            {form ? (
              <>
                <Field label="Name" value={form.name} onChangeText={(v) => setForm({ ...form, name: v })} placeholder="e.g. Official 2026" />
                <Field label="Description (optional)" value={form.description} onChangeText={(v) => setForm({ ...form, description: v })} />
                <Select label="Design" value={form.base_layout} options={(d.layouts || []).map((l: Tpl) => ({ value: l.key, label: l.name }))} onChange={(v) => setForm({ ...form, base_layout: v })} />
                <Select label="Year" value={form.year} blank="Any year" options={(d.years || []).map((y: number) => ({ value: y, label: String(y) }))} onChange={(v) => setForm({ ...form, year: v })} />
                <Select label="Branch" value={form.branch_id} blank="All branches" options={(d.branches || []).map((b: any) => ({ value: b.id, label: b.name }))} onChange={(v) => setForm({ ...form, branch_id: v })} />
                <Select label="What to show" value={form.preset} blank={form.id ? 'Keep as it is' : "Each student's usual items"} options={(d.presets || []).map((x: any) => ({ value: x.key, label: x.label }))} onChange={(v) => setForm({ ...form, preset: v })} />
                <Check label="Default for this year and branch" value={form.is_default} onChange={(v) => setForm({ ...form, is_default: v })} />
                <Button title={form.id ? 'Save changes' : 'Create template'} icon="checkmark" busy={busy} onPress={save} style={{ marginTop: 8 }} />
              </>
            ) : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}
