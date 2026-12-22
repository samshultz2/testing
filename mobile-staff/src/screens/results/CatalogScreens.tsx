// The subjects catalogue and who takes / teaches what: subjects list, add/edit,
// bulk add, class subjects (teachers, copy from a term), assign, edit one.
import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, TextInput, View } from 'react-native';
import { act, canWrite, useSite } from '../../site';
import { api } from '../../api';
import { confirm } from '../../confirm';
import { ActionMenu, Badge, Blank, Check, Head, PageView, SaveBar, Search, Select, Seg, Sheet, Tiles, useNotice, GroupHead, LIST_CARD, LetterTile } from '../../kit';
import { Button, C, Card, Choices, F, Field, Icon, s, Text } from '../../ui';
import { tbg, tfg, tbd } from '../../theme';

const LEVELS = [{ value: 'all', label: 'All' }, { value: 'junior', label: 'JSS' }, { value: 'senior', label: 'SSS' }];

/** After a save, go back to the list (it refreshes when focused again). */
function after(navigation: any, _r: any) { navigation.goBack(); }

function useRefreshOnFocus(navigation: any, refresh: () => any) {
  useEffect(() => {
    let first = true;
    return navigation.addListener('focus', () => { if (first) { first = false; return; } refresh(); });
  }, [navigation]); // eslint-disable-line
}

function SubNav({ navigation, d, active }: any) {
  const items = [
    { value: 'list', label: 'Subjects', url: d?.nav?.subjects || '/subjects/' },
    { value: 'class', label: 'Class subjects', url: d?.nav?.class_subjects || '/subjects/class-subjects' },
  ];
  return <Seg value={active} options={items} onChange={(v) => { if (v !== active) navigation.replace(v === 'list' ? 'Subjects' : 'ClassSubjects', { url: items.find((i) => i.value === v)!.url }); }} />;
}

// ---- Subjects list ----------------------------------------------------------
export function SubjectsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/');
  useRefreshOnFocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const [level, setLevel] = useState('all');
  const [cat, setCat] = useState('');
  const [q, setQ] = useState('');
  const d = p.data;
  const del = async (sub: any) => {
    if (!(await confirm('Delete subject?', `Delete ${sub.name}? It is removed from every class that takes it.`, 'Delete'))) return;
    const r = await act(sub.delete_url, {});
    if (r.ok) { notify('success', r.message || 'Subject deleted.'); p.refresh(); } else notify('error', r.error);
  };
  return (
    <PageView p={p}>{() => {
      const canAdd = canWrite(d, 'subjects_create');
      const canEdit = canWrite(d, 'subjects_edit');
      const canDel = canWrite(d, 'subjects_delete');
      const all: any[] = d.subjects || [];
      const cats = [...new Set(all.map((x) => x.category || 'General'))].sort();
      const term = q.trim().toLowerCase();
      const list = all.filter((x) => (level === 'all' || (level === 'junior' && x.for_junior) || (level === 'senior' && x.for_senior)
        || (level === 'unused' && !x.classes)) && (!cat || (x.category || 'General') === cat)
        && (!term || x.name.toLowerCase().includes(term) || (x.short_name || '').toLowerCase().includes(term)));
      const groups: Record<string, any[]> = {};
      list.forEach((x) => { (groups[x.category || 'General'] = groups[x.category || 'General'] || []).push(x); });
      const unused = all.filter((x) => !x.classes).length;
      return (
        <>
          <Head title="Subjects" sub={d.term_name ? `${all.length} subjects · ${d.term_name}` : `${all.length} subjects`} right={
            <ActionMenu items={[
              canAdd && { icon: 'add-circle', label: 'Add a subject', onPress: () => navigation.push('SubjectForm', { url: d.urls.add }) },
              canAdd && { icon: 'albums', label: 'Add many at once', onPress: () => navigation.push('SubjectsBulkAdd', { url: d.urls.bulk_add }) },
              { icon: 'git-network', label: 'Class subjects', onPress: () => navigation.push('ClassSubjects', { url: d.urls.class_subjects }) },
            ]} />} />
          {banner}
          <SubNav navigation={navigation} d={d} active="list" />
          <Tiles hero items={[
            { label: 'Subjects', value: all.length, sub: `${all.filter((x) => x.for_junior).length} JSS · ${all.filter((x) => x.for_senior).length} SSS` },
            { label: 'Not taught', value: unused, tone: unused ? 'mid' : 'good', sub: unused ? 'no class this term' : 'all in use' },
          ]} />
          <Search value={q} onChange={setQ} placeholder="Find a subject" />
          <Seg value={level} onChange={setLevel} options={[...LEVELS, { value: 'unused', label: 'Unused' }]} />
          {cats.length > 1 ? <Choices items={[{ value: '', label: 'All categories' }, ...cats.map((c) => ({ value: c, label: c }))]} value={cat} onChange={setCat} /> : null}
          {Object.keys(groups).length ? Object.entries(groups).map(([g, rows]) => (
            <View key={g}>
              <GroupHead title={g} right={String(rows.length)} />
              <View style={LIST_CARD}>
              {rows.map((x, i) => (
                <View key={x.id} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 12, borderTopWidth: i ? 1 : 0, borderTopColor: tbd('#f1f5f9') }}>
                  <View style={{ marginRight: 12 }}><LetterTile text={x.name} size={42} /></View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontFamily: F.semi, fontSize: 15, color: C.ink }}>{x.name}{x.short_name ? <Text style={{ color: C.muted, fontFamily: F.medium }}>  {x.short_name}</Text> : null}</Text>
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6, gap: 6 }}>
                      {x.for_junior ? <Badge text="JSS" tint="sky" /> : null}
                      {x.for_senior ? <Badge text="SSS" tint="violet" /> : null}
                      {x.has_practical ? <Badge text="Practical" tint="amber" /> : null}
                      <Badge text={x.classes ? `${x.classes} class${x.classes === 1 ? '' : 'es'}` : 'Not taught'} tint={x.classes ? 'green' : 'rose'} />
                    </View>
                  </View>
                  {canEdit || canDel ? <ActionMenu flat title={x.name} items={[
                    canEdit && { icon: 'create-outline', label: 'Edit', onPress: () => navigation.push('SubjectForm', { url: x.edit_url }) },
                    canDel && { icon: 'trash-outline', label: 'Delete', danger: true, onPress: () => del(x) },
                  ]} /> : null}
                </View>
              ))}
              </View>
            </View>
          )) : <Blank icon="book-outline" title={all.length ? 'Nothing matches' : 'No subjects yet'} text={all.length ? 'Try another search or filter.' : 'Add the subjects your school offers.'}>
            {!all.length && canAdd ? <Button title="Add many at once" icon="albums" onPress={() => navigation.push('SubjectsBulkAdd', { url: d.urls.bulk_add })} /> : null}
          </Blank>}
        </>
      );
    }}</PageView>
  );
}

// ---- Add / edit a subject ---------------------------------------------------
export function SubjectFormScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/add');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [f, setF] = useState<any>({ name: '', short_name: '', category: '', has_practical: false, for_junior: true, for_senior: true });
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d?.subject) setF({ ...d.subject, category: d.subject.category || '' }); }, [d]);
  const set = (k: string, v: any) => setF((x: any) => ({ ...x, [k]: v }));
  const save = async () => {
    if (!f.name.trim()) { notify('error', 'Give the subject a name.'); return; }
    if (!f.for_junior && !f.for_senior) { notify('error', 'Tick JSS, SSS or both.'); return; }
    setBusy(true);
    const r = await act(d.submit_url, { name: f.name.trim(), short_name: f.short_name || '', category: f.category || '',
      has_practical: f.has_practical, for_junior: f.for_junior, for_senior: f.for_senior });
    setBusy(false);
    if (r.ok) after(navigation, r); else notify('error', r.error || 'Could not save.');
  };
  const editing = d?.page === 'edit';
  return (
    <PageView p={p} footer={() => (
      <SaveBar text={editing ? 'Save changes' : 'Add subject'} sub={f.name || 'New subject'}>
        <Button title={editing ? 'Save' : 'Add'} icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    )}>{() => (
      <>
        <Head title={editing ? `Edit ${d.subject.name}` : 'Add a subject'} sub="Name, category and which levels take it" />
        {banner}
        <Card>
          <Field label="Subject name" value={f.name} onChangeText={(v) => set('name', v)} placeholder="e.g. Further Mathematics" />
          <Field label="Short name (optional)" value={f.short_name} onChangeText={(v) => set('short_name', v)} placeholder="e.g. F/MTH" autoCapitalize="characters" />
          <Text style={s.label}>Category</Text>
          <TextInput value={f.category} onChangeText={(v) => set('category', v)} placeholder="e.g. Science" placeholderTextColor={C.faint}
            style={[s.inputWrap, s.input, { marginBottom: 8 }]} />
          <Choices items={(d.categories || []).map((c: string) => ({ value: c, label: c }))} value={f.category} onChange={(v) => set('category', v)} />
          <Check label="Junior secondary (JSS)" value={!!f.for_junior} onChange={(v) => set('for_junior', v)} />
          <Check label="Senior secondary (SSS)" value={!!f.for_senior} onChange={(v) => set('for_senior', v)} />
          <Check label="Has a practical" sub="Shows a practical column where the score sheet uses one" value={!!f.has_practical} onChange={(v) => set('has_practical', v)} />
        </Card>
      </>
    )}</PageView>
  );
}

// ---- Add many subjects ------------------------------------------------------
export function SubjectsBulkAddScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/bulk-add');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [text, setText] = useState('');
  const [cat, setCat] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d && !text) setText(d.default_subjects || ''); }, [d]); // eslint-disable-line
  const names = text.split('\n').map((x) => x.trim()).filter(Boolean);
  const save = async () => {
    if (!names.length) { notify('error', 'Type at least one subject, one per line.'); return; }
    setBusy(true);
    const r = await act(d.submit_url, { subjects: text, category: cat });
    setBusy(false);
    if (r.ok) after(navigation, r); else notify('error', r.error || 'Could not add.');
  };
  return (
    <PageView p={p} footer={() => (
      <SaveBar text={`${names.length} subject${names.length === 1 ? '' : 's'}`} sub="Existing names are skipped">
        <Button title="Add all" icon="checkmark" busy={busy} onPress={save} style={{ minHeight: 46 }} />
      </SaveBar>
    )}>{() => (
      <>
        <Head title="Add many subjects" sub="One subject per line" />
        {banner}
        <Card>
          <Text style={s.label}>Category for all of them (optional)</Text>
          <Choices items={[{ value: '', label: 'None' }, ...(d.categories || []).map((c: string) => ({ value: c, label: c }))]} value={cat} onChange={setCat} />
          <Text style={s.label}>Subjects</Text>
          <TextInput multiline value={text} onChangeText={setText} textAlignVertical="top"
            style={[s.inputWrap, s.input, { minHeight: 260, paddingTop: 12 }]} placeholder={'Mathematics\nEnglish Language'} placeholderTextColor={C.faint} />
        </Card>
      </>
    )}</PageView>
  );
}

// ---- Class subjects ---------------------------------------------------------
export function ClassSubjectsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/class-subjects');
  useRefreshOnFocus(navigation, p.refresh);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [level, setLevel] = useState('all');
  const [q, setQ] = useState('');
  const [missingOnly, setMissingOnly] = useState(false);
  const [sel, setSel] = useState<Set<number>>(new Set());
  const [bulkName, setBulkName] = useState('');
  const [busy, setBusy] = useState(false);
  const [copyOpen, setCopyOpen] = useState(false);
  const [copyFrom, setCopyFrom] = useState('');
  const [editing, setEditing] = useState<any>(null);
  const [teacher, setTeacher] = useState('');
  useEffect(() => { setSel(new Set()); }, [d]);
  const toggle = (id: number) => setSel((x) => { const n = new Set(x); n.has(id) ? n.delete(id) : n.add(id); return n; });
  const toggleMany = (ids: number[], on: boolean) => setSel((x) => { const n = new Set(x); ids.forEach((id) => (on ? n.add(id) : n.delete(id))); return n; });
  const del = async (cs: any) => {
    if (!(await confirm('Remove subject?', `Remove ${cs.subject} from ${cs.class_name}${cs.arm ? ' ' + cs.arm : ''}?`, 'Remove'))) return;
    const r = await act(cs.delete_url, {});
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error || 'Could not remove.');
  };
  const applyBulk = async () => {
    const name = bulkName.trim();
    if (!name && !(await confirm('Clear teacher?', `Clear the teacher on ${sel.size} subject(s)?`, 'Clear'))) return;
    setBusy(true);
    const r = await act(d.urls.bulk_teacher, { term_id: d.term_id || '', class_id: d.class_id || '', 'cs_ids[]': [...sel], teacher_name: name });
    setBusy(false);
    if (r.ok) { notify('success', r.message); setBulkName(''); p.refresh(); } else notify('error', r.error || 'Could not apply.');
  };
  const copy = async () => {
    if (!copyFrom) { notify('error', 'Choose the term to copy from.'); return; }
    const r = await act(d.urls.copy, { to_term_id: d.term_id, from_term_id: copyFrom, class_id: d.class_id || '' });
    setCopyOpen(false);
    if (r.ok) { notify('success', r.message); p.refresh(); } else notify('error', r.error || 'Could not copy.');
  };
  const saveTeacher = async () => {
    const r = await act(editing.edit_url, { teacher_name: teacher.trim() });
    setEditing(null);
    if (r.ok) { notify('success', r.message || 'Teacher saved.'); p.refresh(); } else notify('error', r.error || 'Could not save.');
  };
  const canAssign = canWrite(d, 'subjects_assign');
  const canEdit = canWrite(d, 'subjects_edit') || canAssign;
  const canDel = canWrite(d, 'subjects_delete') || canAssign;
  const assignUrl = d ? `${d.urls.assign}?term_id=${d.term_id || ''}${d.class_id ? '&class_id=' + d.class_id : ''}` : '';
  return (
    <PageView p={p} footer={() => sel.size ? (
      <SaveBar text={`${sel.size} selected`} sub="Set one teacher on all of them">
        <TextInput value={bulkName} onChangeText={setBulkName} placeholder="Teacher (blank clears)" placeholderTextColor={C.faint}
          style={[s.inputWrap, s.input, { minHeight: 46, width: 150, marginRight: 8, backgroundColor: tbg('#fff') }]} />
        <Button title="" icon="checkmark" busy={busy} onPress={applyBulk} style={{ minHeight: 46, width: 52 }} label="Apply teacher" />
      </SaveBar>
    ) : null}>{() => {
      const sectionOf: Record<string, string> = {};
      d.classes.forEach((c: any) => { sectionOf[c.id] = c.section; });
      const levelClasses = d.classes.filter((c: any) => level === 'all' || c.section === level);
      const rowsAll: any[] = (d.class_subjects || []).filter((cs: any) => level === 'all' || sectionOf[cs.class_id] === level);
      const term = q.trim().toLowerCase();
      const rows = rowsAll.filter((cs) => (!missingOnly || !cs.teacher_name)
        && (!term || cs.subject.toLowerCase().includes(term) || (cs.teacher_name || '').toLowerCase().includes(term)));
      const byClass: { key: string; class_id: number; list: any[] }[] = [];
      const idx: Record<string, number> = {};
      rows.forEach((cs) => {
        const k = cs.class_name + (cs.arm ? ' ' + cs.arm : '');
        if (!(k in idx)) { idx[k] = byClass.length; byClass.push({ key: k, class_id: cs.class_id, list: [] }); }
        byClass[idx[k]].list.push(cs);
      });
      const counts = d.class_counts || {};
      const missingBy = d.class_missing || {};
      const totalMissing = Object.values(missingBy).reduce((a: number, b: any) => a + Number(b || 0), 0) as number;
      const covered = d.classes.filter((c: any) => counts[c.id]).length;
      const empty = d.classes.filter((c: any) => !counts[c.id]);
      const selClass = d.classes.find((c: any) => String(c.id) === String(d.class_id));
      return (
        <>
          <Head title="Class subjects" sub={d.selected_term ? `${d.selected_term} · who takes and teaches what` : 'Who takes and teaches what'} right={
            <ActionMenu items={[
              canAssign && d.term_id && { icon: 'add-circle', label: 'Assign subjects', onPress: () => navigation.push('AssignSubjects', { url: assignUrl }) },
              canAssign && d.term_id && { icon: 'copy', label: 'Copy from another term', onPress: () => setCopyOpen(true) },
              { icon: 'book', label: 'Subjects catalogue', onPress: () => navigation.push('Subjects', { url: d.nav?.subjects || '/subjects/' }) },
            ]} />} />
          {banner}
          <SubNav navigation={navigation} d={d} active="class" />
          <Card style={{ paddingBottom: 4 }}>
            <Select label="Term" value={d.term_id ?? ''} blank="Select term" options={d.terms.map((t: any) => ({ value: t.id, label: t.full_name }))}
              onChange={(v) => p.go({ term_id: v })} />
            <Seg value={level} options={LEVELS} onChange={(v) => { setLevel(v); if (d.class_id && v !== 'all' && sectionOf[d.class_id] !== v) p.go({ class_id: '' }); }} />
            {d.term_id ? <Choices value={String(d.class_id || '')} onChange={(v) => p.go({ class_id: v })}
              items={[{ value: '', label: 'All classes' }, ...levelClasses.map((c: any) => ({ value: String(c.id), label: `${c.name} · ${counts[c.id] || 0}${missingBy[c.id] ? ' !' : ''}` }))]} /> : null}
          </Card>
          {!d.term_id ? <Blank icon="hand-left-outline" title="Choose a term" text="Pick a term to see and assign class subjects." /> : (
            <>
              <Tiles hero items={[
                { label: 'Assignments', value: (d.class_subjects || []).length, sub: 'subject × class' },
                { label: 'Classes set up', value: covered, unit: `/${d.classes.length}`, tone: covered === d.classes.length ? 'good' : covered ? 'mid' : 'bad', sub: 'have subjects' },
                { label: 'No teacher', value: totalMissing, tone: totalMissing ? 'mid' : 'good', sub: totalMissing ? 'need a teacher' : 'all have one' },
                { label: 'Teachers', value: (d.teachers || []).length, sub: 'names in use' },
              ]} />
              {!d.class_id && empty.length > 0 && canAssign ? (
                <Card style={{ backgroundColor: tbg('#fffbeb'), borderWidth: 1, borderColor: tbd('#fde68a'), shadowOpacity: 0 }}>
                  <Text style={{ fontWeight: '800', color: tfg('#92400e') }}>{empty.length} class{empty.length === 1 ? '' : 'es'} with no subjects this term</Text>
                  <Text style={{ color: tfg('#92400e'), marginTop: 4 }}>{empty.slice(0, 6).map((c: any) => c.name).join(', ')}{empty.length > 6 ? ` +${empty.length - 6} more` : ''}</Text>
                  <Button title="Copy from a term" kind="ghost" icon="copy" onPress={() => setCopyOpen(true)} style={{ marginTop: 10 }} />
                </Card>
              ) : null}
              <Search value={q} onChange={setQ} placeholder="Find a subject or teacher" />
              <Seg value={missingOnly} onChange={setMissingOnly} options={[{ value: false, label: 'All', count: rowsAll.length }, { value: true, label: 'No teacher', count: rowsAll.filter((x) => !x.teacher_name).length }]} />
              {byClass.length ? byClass.map((g) => {
                const ids = g.list.map((x) => x.id);
                const allOn = ids.every((id) => sel.has(id));
                const miss = g.list.filter((x) => !x.teacher_name).length;
                return (
                  <Card key={g.key} style={{ paddingVertical: 8 }}>
                    <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 6 }}>
                      {canEdit ? <Pressable onPress={() => toggleMany(ids, !allOn)} hitSlop={8} style={{ marginRight: 10 }} accessibilityLabel={`Select all in ${g.key}`}>
                        <Icon name={allOn ? 'checkbox' : 'square-outline'} size={22} color={tfg(allOn ? C.brand : C.faint)} /></Pressable> : null}
                      <Text style={{ flex: 1, fontWeight: '800', fontSize: 16.5, color: C.ink }}>{g.key}  <Text style={{ color: C.muted, fontWeight: '500', fontSize: 13.5 }}>{g.list.length} subjects</Text></Text>
                      {miss ? <Badge text={`${miss} no teacher`} tint="amber" /> : null}
                    </View>
                    {g.list.map((cs) => (
                      <View key={cs.id} style={[s.row, { paddingVertical: 11 }]}>
                        {canEdit ? <Pressable onPress={() => toggle(cs.id)} hitSlop={8} style={{ marginRight: 10 }} accessibilityLabel={`Select ${cs.subject}`}>
                          <Icon name={sel.has(cs.id) ? 'checkbox' : 'square-outline'} size={22} color={tfg(sel.has(cs.id) ? C.brand : C.faint)} /></Pressable> : null}
                        <Pressable style={{ flex: 1 }} disabled={!canEdit} onPress={() => { setEditing(cs); setTeacher(cs.teacher_name || ''); }}>
                          <Text style={{ fontWeight: '700', fontSize: 15.5, color: C.ink }}>{cs.subject}</Text>
                          <Text style={{ marginTop: 2, color: tfg(cs.teacher_name ? C.slate : '#b45309'), fontSize: 13.5 }}>
                            {cs.teacher_name || 'No teacher'}{canEdit ? '  ✎' : ''}</Text>
                        </Pressable>
                        {canDel ? <Pressable onPress={() => del(cs)} hitSlop={8} style={{ padding: 6 }} accessibilityLabel={`Remove ${cs.subject}`}>
                          <Icon name="close-circle-outline" size={22} color={C.bad} /></Pressable> : null}
                      </View>
                    ))}
                  </Card>
                );
              }) : (
                <Blank icon="book-outline" title={rowsAll.length ? 'Nothing matches' : selClass ? `No subjects for ${selClass.name} yet` : 'No subjects assigned yet'}
                  text={rowsAll.length ? 'Try another search or filter.' : 'Assign subjects to classes for this term, or copy last term’s set-up.'}>
                  {!rowsAll.length && canAssign ? <View style={{ gap: 10, alignSelf: 'stretch' }}>
                    <Button title="Assign subjects" icon="add" onPress={() => navigation.push('AssignSubjects', { url: assignUrl })} />
                    <Button title="Copy from a term" kind="ghost" icon="copy" onPress={() => setCopyOpen(true)} />
                  </View> : null}
                </Blank>
              )}
            </>
          )}
          <Sheet open={copyOpen} title={`Copy into ${d.selected_term || 'this term'}`} onClose={() => setCopyOpen(false)}>
            <Text style={{ color: C.muted, marginBottom: 12, lineHeight: 20 }}>Copies the subject-to-class assignments and teachers from another term{selClass ? ` for ${selClass.name}` : ' for every class'}. Anything already set up here is kept.</Text>
            <Select label="Copy from" value={copyFrom} placeholder="Choose a term…" onChange={setCopyFrom}
              options={d.terms.filter((t: any) => String(t.id) !== String(d.term_id)).map((t: any) => ({ value: String(t.id), label: t.full_name }))} />
            <Button title="Copy" icon="copy" onPress={copy} />
          </Sheet>
          <Sheet open={!!editing} title={editing ? `${editing.subject} · ${editing.class_name}` : ''} onClose={() => setEditing(null)}>
            <Field label="Teacher" value={teacher} onChangeText={setTeacher} placeholder="Teacher name (blank = none)" autoFocus />
            <TeacherHints list={d.teachers} value={teacher} onPick={setTeacher} />
            <Button title="Save teacher" icon="checkmark" onPress={saveTeacher} />
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

/** Teacher names already in use, filtered by what has been typed. */
function TeacherHints({ list, value, onPick }: { list?: string[]; value: string; onPick: (v: string) => void }) {
  const t = value.trim().toLowerCase();
  const shown = (list || []).filter((n) => n !== value && (!t || n.toLowerCase().includes(t))).slice(0, 12);
  if (!shown.length) return null;
  return <Choices items={shown.map((n) => ({ value: n, label: n }))} value={null} onChange={onPick} />;
}

// ---- Assign subjects to a class ---------------------------------------------
export function AssignSubjectsScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url || '/subjects/class-subjects/assign');
  const { notify, banner } = useNotice();
  const d = p.data;
  const [termId, setTermId] = useState('');
  const [classId, setClassId] = useState('');
  const [armId, setArmId] = useState('');
  const [rows, setRows] = useState<Record<number, { checked: boolean; teacher: string }>>({});
  const [existing, setExisting] = useState<Record<number, string>>({});
  const [q, setQ] = useState('');
  const [busy, setBusy] = useState(false);
  const [pick, setPick] = useState<number | null>(null);
  useEffect(() => {
    if (!d) return;
    const init = d.initial || {};
    setTermId(String(init.term_id || (d.terms.find((t: any) => t.is_active) || {}).id || ''));
    setClassId(String(init.class_id || ''));
    const m: any = {}; d.subjects.forEach((x: any) => { m[x.id] = { checked: false, teacher: '' }; }); setRows(m);
  }, [d]);
  useEffect(() => {
    setExisting({});
    if (!termId || !classId || !d?.existing_url) return;
    api.site<any[]>(`${d.existing_url}${termId}/${classId}`).then((list) => {
      const m: any = {}; (list || []).forEach((x: any) => { m[x.subject_id] = x.teacher_name || ''; }); setExisting(m);
    }).catch(() => {});
  }, [termId, classId, d]);
  const selectedClass = d?.classes.find((c: any) => String(c.id) === classId);
  const visible = useMemo(() => (d?.subjects || []).filter((x: any) => {
    if (selectedClass?.section === 'junior' && !x.for_junior) return false;
    if (selectedClass?.section === 'senior' && !x.for_senior) return false;
    return !q.trim() || x.name.toLowerCase().includes(q.trim().toLowerCase());
  }), [d, selectedClass, q]);
  const pickable = (x: any) => !(x.id in existing);
  const setRow = (id: number, k: 'checked' | 'teacher', v: any) => setRows((m) => ({ ...m, [id]: { ...m[id], [k]: v } }));
  const setMany = (list: any[], v: boolean) => setRows((m) => { const n = { ...m }; list.filter(pickable).forEach((x) => { n[x.id] = { ...n[x.id], checked: v }; }); return n; });
  const chosen = (d?.subjects || []).filter((x: any) => rows[x.id]?.checked && pickable(x));
  const submit = async () => {
    if (!termId || !classId) { notify('error', 'Choose the term and class first.'); return; }
    if (!chosen.length) { notify('error', 'Tick at least one subject.'); return; }
    setBusy(true);
    const r = await act(d.submit_url, { term_id: termId, class_id: classId, arm_id: armId || '',
      'subject_ids[]': chosen.map((x: any) => x.id), 'teacher_names[]': chosen.map((x: any) => rows[x.id].teacher) });
    setBusy(false);
    if (r.ok) after(navigation, r); else notify('error', r.error || 'Could not assign.');
  };
  return (
    <PageView p={p} footer={() => (
      <SaveBar text={chosen.length ? `${chosen.length} subject${chosen.length === 1 ? '' : 's'} to add` : 'Tick subjects to add'}
        sub={selectedClass ? `${selectedClass.name}${armId ? ' ' + (d.arms.find((a: any) => String(a.id) === armId) || {}).name : ''}` : 'No class chosen'}>
        <Button title="Assign" icon="checkmark" busy={busy} disabled={!chosen.length} onPress={submit} style={{ minHeight: 46 }} />
      </SaveBar>
    )}>{() => {
      const groups: Record<string, any[]> = {};
      visible.forEach((x: any) => { (groups[x.category || 'General'] = groups[x.category || 'General'] || []).push(x); });
      const nExisting = Object.keys(existing).length;
      return (
        <>
          <Head title="Assign subjects" sub="Pick a class, tick its subjects and (optionally) each teacher" />
          {banner}
          <Card style={{ paddingBottom: 4 }}>
            <Select label="Term" value={termId} onChange={(v) => setTermId(String(v))} options={d.terms.map((t: any) => ({ value: String(t.id), label: t.full_name }))} />
            <Select label="Arm" value={armId} blank="All arms" onChange={(v) => setArmId(String(v))} options={d.arms.map((a: any) => ({ value: String(a.id), label: a.name }))} />
            <Text style={s.label}>Class</Text>
            <Choices items={d.classes.map((c: any) => ({ value: String(c.id), label: c.name }))} value={classId} onChange={setClassId} />
          </Card>
          {!classId ? <Blank icon="hand-left-outline" title="Choose a class" text="Pick the class to assign subjects to." /> : (
            <>
              <Search value={q} onChange={setQ} placeholder="Find a subject" />
              <View style={{ flexDirection: 'row', gap: 10, marginBottom: 12 }}>
                <Button title="Tick all" kind="soft" icon="checkmark-done" onPress={() => setMany(visible, true)} style={{ flex: 1, minHeight: 42 }} />
                <Button title="None" kind="ghost" onPress={() => setMany(visible, false)} style={{ flex: 1, minHeight: 42 }} />
              </View>
              {selectedClass?.section === 'junior' || selectedClass?.section === 'senior' ? (
                <Text style={{ color: C.muted, marginBottom: 10 }}>Showing {selectedClass.section === 'junior' ? 'JSS' : 'SSS'} subjects for {selectedClass.name}.{nExisting ? ` ${nExisting} already assigned this term.` : ''}</Text>
              ) : null}
              {Object.entries(groups).map(([cat, list]) => (
                <Card key={cat} style={{ paddingVertical: 6 }}>
                  <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 8 }}>
                    <Text style={{ flex: 1,  color: C.ink, fontSize: 15.5, fontFamily: F.headSemi }}>{cat} · {list.length}</Text>
                    <Pressable onPress={() => setMany(list, !list.filter(pickable).every((x) => rows[x.id]?.checked))} hitSlop={8}>
                      <Text style={{ color: C.brand, fontWeight: '700' }}>Toggle</Text></Pressable>
                  </View>
                  {list.map((x) => {
                    const done = x.id in existing;
                    const on = done || !!rows[x.id]?.checked;
                    return (
                      <View key={x.id} style={[s.row, { paddingVertical: 11, opacity: done ? 0.6 : 1 }]}>
                        <Pressable disabled={done} onPress={() => setRow(x.id, 'checked', !rows[x.id]?.checked)} style={{ flexDirection: 'row', alignItems: 'center', flex: 1 }}
                          accessibilityRole="checkbox" accessibilityState={{ checked: on, disabled: done }}>
                          <Icon name={on ? 'checkbox' : 'square-outline'} size={22} color={tfg(on ? C.brand : C.faint)} style={{ marginRight: 10 }} />
                          <View style={{ flex: 1 }}>
                            <Text style={{ fontWeight: '700', fontSize: 15.5, color: C.ink }}>{x.name}</Text>
                            {done ? <Text style={{ color: C.muted, fontSize: 13 }}>Already assigned · {existing[x.id] || 'No teacher'}</Text> : null}
                          </View>
                        </Pressable>
                        {!done && rows[x.id]?.checked ? (
                          <Pressable onPress={() => setPick(x.id)} style={{ maxWidth: 150, paddingHorizontal: 10, paddingVertical: 6, borderRadius: 10, backgroundColor: C.soft }}>
                            <Text numberOfLines={1} style={{ color: C.brand, fontWeight: '600', fontSize: 13.5 }}>{rows[x.id].teacher || '+ Teacher'}</Text>
                          </Pressable>
                        ) : null}
                      </View>
                    );
                  })}
                </Card>
              ))}
            </>
          )}
          <Sheet open={pick !== null} title="Teacher" onClose={() => setPick(null)}>
            {pick !== null ? <>
              <Field label="Teacher name (optional)" value={rows[pick]?.teacher || ''} onChangeText={(v) => setRow(pick, 'teacher', v)} autoFocus />
              <TeacherHints list={d.teachers} value={rows[pick]?.teacher || ''} onPick={(v) => setRow(pick, 'teacher', v)} />
              <Button title="Done" onPress={() => setPick(null)} />
            </> : null}
          </Sheet>
        </>
      );
    }}</PageView>
  );
}

// ---- Edit one class subject (linked from other pages) -----------------------
export function EditClassSubjectScreen({ navigation, route }: any) {
  const p = useSite(route.params?.url);
  const { notify, banner } = useNotice();
  const d = p.data;
  const [teacher, setTeacher] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { if (d?.cs) setTeacher(d.cs.teacher_name || ''); }, [d]);
  const save = async () => {
    setBusy(true);
    const r = await act(d.submit_url, { teacher_name: teacher });
    setBusy(false);
    if (r.ok) after(navigation, r); else notify('error', r.error || 'Could not save.');
  };
  return (
    <PageView p={p}>{() => (
      <>
        <Head title={d.cs.subject} sub={`${d.cs.class_name} · ${d.cs.arm} · ${d.cs.term}`} />
        {banner}
        <Card>
          <Field label="Teacher" value={teacher} onChangeText={setTeacher} placeholder="Teacher name (blank = none)" />
          <Button title="Save" icon="checkmark" busy={busy} onPress={save} disabled={!canWrite(d, 'subjects_edit') && !canWrite(d, 'subjects_assign')} />
        </Card>
      </>
    )}</PageView>
  );
}

