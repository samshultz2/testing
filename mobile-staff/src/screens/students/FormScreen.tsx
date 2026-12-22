// Add or edit a student: every section of the website form — photo, names,
// class, parents, exam subjects (filled from the stream), exam numbers,
// pastoral, medical (when allowed), university aspiration and scholarships.
import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Image, Pressable, ScrollView, TextInput, View } from 'react-native';
import * as ImagePicker from 'expo-image-picker';
import { api, authImage } from '../../api';
import { confirm } from '../../confirm';
import { act } from '../../site';
import { Banner, SaveBar, Select } from '../../kit';
import { Button, C, ErrorBox, F, Field, Icon, IconName, Loading, s, Screen, Text } from '../../ui';
import { ChoiceChips, DateParts, initialsOf, opts } from './common';
import { cameraAllowed } from '../../camera';
import { tbg, tfg, tbd } from '../../theme';
import { LIFT } from '../comms/NoticeCard';

const WAEC_MAX = 9;
const JAMB_MAX = 4;
const TEXT_FIELDS = ['surname', 'first_name', 'middle_name', 'gender', 'date_of_birth', 'religion', 'stream', 'jamb_target', 'home_address', 'hobbies',
  'house', 'boarding_status', 'nin', 'jamb_reg_number', 'jamb_profile_code', 'waec_reg_number', 'serial_number', 'waec_epin', 'neco_reg_number', 'neco_epin',
  'blood_group', 'genotype', 'allergies', 'medical_conditions', 'disabilities', 'medications', 'medical_notes', 'emergency_medical',
  'target_university_id', 'target_course_id', 'target_department', 'target2_university_id', 'target2_course_id', 'career_goal',
  'admission_status', 'admitted_university_id', 'admitted_course_id'];

type Contact = { name: string; phone_number: string; email: string; relationship: string };
type Scholarship = { name: string; provider: string; amount: string; status: string };

export default function StudentFormScreen({ route, navigation }: any) {
  const url: string = route.params?.url || '/students/add';
  const [d, setD] = useState<any>(null);
  const [error, setError] = useState('');
  const [f, setF] = useState<Record<string, string>>({});
  const [waec, setWaec] = useState<string[]>([]);
  const [jamb, setJamb] = useState<string[]>([]);
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [schol, setSchol] = useState<Scholarship[]>([]);
  const [photo, setPhoto] = useState<{ keep?: string; data?: string; uri?: string; removed?: boolean }>({});
  const [caa, setCaa] = useState('');
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [note, setNote] = useState('');
  const [recs, setRecs] = useState<any[]>([]);
  const [open, setOpen] = useState<string>(({ basics: 'personal', numbers: 'identity', pastoral: 'identity', scholarships: 'admission' } as Record<string, string>)[route.params?.section] || route.params?.section || 'personal');
  const dirty = useRef(false);
  const scroll = useRef<ScrollView>(null);
  const go = (k: string) => { setOpen(k); scroll.current?.scrollTo({ y: 0, animated: false }); };

  const load = async () => {
    setError('');
    try {
      const r: any = await api.site(url);
      setD(r);
      const st = r.student || {};
      const o: Record<string, string> = {};
      TEXT_FIELDS.forEach((k) => { o[k] = st[k] == null ? '' : String(st[k]); });
      setF(o);
      setWaec(st.waec_subjects || []);
      setJamb(st.jamb_subjects || []);
      setContacts((r.contacts || []).map((c: any) => ({ name: c.name || '', phone_number: c.phone_number || '', email: c.email || '', relationship: c.relationship || 'Father' })));
      setSchol((st.scholarships || []).map((x: any) => ({ name: x.name || '', provider: x.provider || '', amount: x.amount != null ? String(x.amount) : '', status: x.status || '' })));
      setPhoto(st.photo_url ? { keep: st.photo_url } : {});
      setCaa(r.options?.enrolment?.default_id ? String(r.options.enrolment.default_id) : '');
      navigation.setOptions({ title: r.mode === 'edit' ? 'Edit student' : 'Add a student' });
      if (r.urls?.recommend) api.site(r.urls.recommend, { university_id: st.target_university_id || '' }).then((x: any) => setRecs(x.recommendations || [])).catch(() => null);
    } catch (e: any) { setError(e?.message || 'Could not open the form.'); }
  };
  useEffect(() => { load(); }, [url]); // eslint-disable-line react-hooks/exhaustive-deps
  // Leaving with unsaved changes asks first.
  useEffect(() => navigation.addListener('beforeRemove', (e: any) => {
    if (!dirty.current || busy) return;
    e.preventDefault();
    confirm('Discard changes?', 'You have changes that are not saved yet.', 'Discard').then((ok) => { if (ok) { dirty.current = false; navigation.dispatch(e.data.action); } });
  }), [navigation, busy]);

  const opt = d?.options || {};
  const enrol = opt.enrolment;
  const klass = enrol?.classes?.find((c: any) => String(c.id) === caa);
  const year = (klass && klass.exam_year) || opt.exam_year || '';
  const yearOpts = (opt.subjects_by_year || {})[year] || null;
  const waecList: string[] = (yearOpts?.waec) || opt.waec_subjects || [];
  const jambList: string[] = (yearOpts?.jamb) || opt.jamb_subjects || [];
  const streamWaec = (yearOpts?.stream_waec) || opt.stream_waec || {};
  const streamJamb = (yearOpts?.stream_jamb) || opt.stream_jamb || {};
  const isEdit = d?.mode === 'edit';
  const set = (k: string, v: any) => { dirty.current = true; setF((x) => ({ ...x, [k]: v == null ? '' : String(v) })); };
  const uniOpts = useMemo(() => (opt.universities || []).map((u: any) => ({ value: String(u.id), label: u.label || u.name, sub: [u.state, u.ownership].filter(Boolean).join(' · ') })), [opt.universities]);
  const courseOpts = useMemo(() => (opt.courses || []).map((c: any) => ({ value: String(c.id), label: c.label || c.name, sub: c.department || '' })), [opt.courses]);

  const fillFromStream = (stream: string, replace = false) => {
    const w = streamWaec[stream] || [];
    const j = streamJamb[stream] || [];
    if (w.length) setWaec((prev) => (replace || !prev.length ? w : [...new Set([...prev, ...w])]).slice(0, WAEC_MAX));
    if (j.length) setJamb((prev) => (replace || !prev.length ? j : prev).slice(0, JAMB_MAX));
    if (w.length || j.length) setNote(`Subjects for ${stream} filled in. Change any you need.`);
  };
  const fetchReq = async (uni: string, course: string, fill: boolean) => {
    const reqUrl = opt.aspiration_urls?.requirements;
    if (!reqUrl || !course) return;
    try {
      const r: any = await api.site(reqUrl, { course_id: course, university_id: uni || '' });
      setF((x) => ({ ...x, jamb_target: r.jamb_target != null ? String(r.jamb_target) : x.jamb_target, target_department: r.department || x.target_department }));
      let n = `JAMB target set to ${r.jamb_target}`;
      if (fill && Array.isArray(r.jamb_subjects) && r.jamb_subjects.length) { setJamb(r.jamb_subjects.slice(0, JAMB_MAX)); n += ', JAMB subjects filled from the course'; }
      if (fill && Array.isArray(r.waec_subjects) && r.waec_subjects.length) { setWaec((p) => [...new Set([...p, ...r.waec_subjects])].slice(0, WAEC_MAX)); n += ', WAEC subjects topped up'; }
      setNote(n + '.');
    } catch { /* keep what is there */ }
  };

  const pickPhoto = async (camera: boolean) => {
    if (camera) { if (!(await cameraAllowed('take a passport photo'))) return; } else {
      const perm = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!perm.granted) { setErr('Allow photo access to choose a passport photo.'); return; }
    }
    const o: ImagePicker.ImagePickerOptions = { mediaTypes: ['images'], allowsEditing: true, aspect: [3, 4], quality: 0.6, base64: true };
    const r = camera ? await ImagePicker.launchCameraAsync(o) : await ImagePicker.launchImageLibraryAsync(o);
    if (r.canceled || !r.assets?.[0]) return;
    const a = r.assets[0];
    if (!a.base64) { setErr('Could not read that photo. Try another.'); return; }
    dirty.current = true;
    setPhoto({ data: `data:${a.mimeType || 'image/jpeg'};base64,${a.base64}`, uri: a.uri });
  };

  const save = async () => {
    setErr('');
    if (!f.surname?.trim() || !f.first_name?.trim()) { setErr('Enter the surname and first name.'); go('personal'); return; }
    if (!f.gender) { setErr('Choose the gender.'); go('personal'); return; }
    const bad = contacts.find((c) => c.phone_number && c.phone_number.replace(/\D/g, '').length < 7);
    if (bad) { setErr(`Check the phone number for ${bad.name || 'a parent'}.`); go('contacts'); return; }
    const fields: Record<string, any> = {};
    TEXT_FIELDS.forEach((k) => { if (!d.can_medical && ['blood_group', 'genotype', 'allergies', 'medical_conditions', 'disabilities', 'medications', 'medical_notes', 'emergency_medical'].includes(k)) return; fields[k] = (f[k] || '').trim(); });
    if (!/^\d{4}-\d{2}-\d{2}$/.test(fields.date_of_birth || '')) fields.date_of_birth = '';
    fields['waec_subjects[]'] = waec;
    fields['jamb_subjects[]'] = jamb;
    const cs = contacts.filter((c) => c.phone_number.trim() || c.name.trim());
    const list = cs.length ? cs : [{ name: '', phone_number: '', email: '', relationship: 'Father' }];
    fields['contact_name[]'] = list.map((c) => c.name.trim());
    fields['phone_number[]'] = list.map((c) => c.phone_number.trim());
    fields['email[]'] = list.map((c) => c.email.trim());
    fields['relationship[]'] = list.map((c) => c.relationship || 'Guardian');
    const sc = schol.length ? schol : [{ name: '', provider: '', amount: '', status: '' }];
    fields['scholarship_name[]'] = sc.map((x) => x.name.trim());
    fields['scholarship_provider[]'] = sc.map((x) => x.provider.trim());
    fields['scholarship_amount[]'] = sc.map((x) => x.amount.trim());
    fields['scholarship_status[]'] = sc.map((x) => x.status);
    fields.photo = photo.data || (photo.removed ? '' : photo.keep || '');
    if (!isEdit && caa) fields.class_arm_assignment_id = caa;
    if (isEdit) fields.form_complete = '1';
    setBusy(true);
    const r = await act(d.urls.submit, fields);
    setBusy(false);
    if (!r.ok || r.error) { setErr(r.error || 'Could not save.'); scroll.current?.scrollTo({ y: 0 }); return; }
    dirty.current = false;
    const sid = Number((String(r.redirect || '').match(/\/students\/(\d+)/) || [])[1]);
    if (!isEdit && sid) navigation.replace('Student', { id: sid, name: `${f.surname} ${f.first_name}` });
    else navigation.goBack();
  };

  if (!d) return error ? <Screen><ErrorBox message={error} onRetry={load} /></Screen> : <Loading page text="Opening the form…" />;
  const name = [f.surname, f.first_name].filter(Boolean).join(' ');
  const done = (keys: string[]) => keys.some((k) => (f[k] || '').trim());
  const tabs = ([
    { key: 'personal', label: 'Personal', icon: 'person-outline', done: done(['surname', 'first_name']) && !!f.gender },
    { key: 'contacts', label: 'Contacts', icon: 'people-outline', done: contacts.some((c) => c.phone_number) },
    !isEdit && enrol && { key: 'class', label: 'Class', icon: 'school-outline', done: !!caa },
    { key: 'aspiration', label: 'Aspiration', icon: 'ribbon-outline', done: done(['target_university_id', 'target_course_id', 'career_goal']) },
    { key: 'admission', label: 'Admission', icon: 'trophy-outline', done: !!f.admission_status || schol.some((x) => x.name) },
    { key: 'identity', label: 'Identity', icon: 'id-card-outline', done: done(['nin', 'waec_reg_number', 'jamb_reg_number', 'neco_reg_number', 'house', 'boarding_status']) || !!(photo.data || (photo.keep && !photo.removed)) },
    d.can_medical && { key: 'medical', label: 'Medical', icon: 'medkit-outline', done: done(['blood_group', 'genotype', 'allergies', 'medical_conditions']) },
    { key: 'subjects', label: 'Exam subjects', icon: 'book-outline', done: waec.length > 0 || jamb.length > 0 },
  ].filter(Boolean) as { key: string; label: string; icon: IconName; done: boolean }[]);
  const ti = Math.max(0, tabs.findIndex((t) => t.key === open));
  const prevTab = tabs[ti - 1];
  const nextTab = tabs[ti + 1];

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <View style={{ height: 58, flexShrink: 0 }}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ flex: 1 }}
        contentContainerStyle={{ paddingHorizontal: 12, alignItems: 'center' }} accessibilityRole="tablist">
        {tabs.map((t) => {
          const on = t.key === open;
          return (
            <Pressable key={t.key} onPress={() => go(t.key)} accessibilityRole="tab" accessibilityState={{ selected: on }} accessibilityLabel={`${t.label}${t.done ? ', filled in' : ''}`}
              style={{ flexDirection: 'row', alignItems: 'center', height: 40, paddingHorizontal: 14, borderRadius: 20, marginHorizontal: 3, backgroundColor: on ? C.ink : C.card }}>
              <Icon name={t.done && !on ? 'checkmark-circle' : t.icon} size={15} color={on ? C.bg : t.done ? tfg('#16a34a') : C.slate} />
              <Text style={{ marginLeft: 6, color: on ? C.bg : C.slate, fontFamily: F.semi, fontSize: 13.5, lineHeight: 18 }} numberOfLines={1}>{t.label}</Text>
            </Pressable>
          );
        })}
      </ScrollView>
      </View>
      <ScrollView ref={scroll} contentContainerStyle={{ padding: 16, paddingTop: 6, paddingBottom: 30 }} keyboardShouldPersistTaps="handled">
        {err ? <Banner tone="error" text={err} onClose={() => setErr('')} /> : null}
        {note ? <Banner tone="info" text={note} onClose={() => setNote('')} /> : null}

        <Tab id="personal" open={open} title="Personal" note="Name, gender, birth date and stream">
          <Field label="Surname *" value={f.surname} onChangeText={(v) => set('surname', v)} autoCapitalize="words" placeholder="e.g. Okafor" />
          <Field label="First name *" value={f.first_name} onChangeText={(v) => set('first_name', v)} autoCapitalize="words" placeholder="e.g. Chidi" />
          <Field label="Middle name" value={f.middle_name} onChangeText={(v) => set('middle_name', v)} autoCapitalize="words" />
          <Text style={s.label}>Gender *</Text>
          <ChoiceChips items={(opt.genders || ['Male', 'Female']).map((g: string) => ({ value: g, label: g }))} value={f.gender} onChange={(v) => set('gender', v)} />
          <DateParts label="Date of birth" value={f.date_of_birth} onChange={(v) => set('date_of_birth', v)} fromYear={new Date().getFullYear() - 30} toYear={new Date().getFullYear() - 2} />
          <Text style={s.label}>Stream</Text>
          <ChoiceChips items={opts(opt.streams)} value={f.stream} onChange={(v) => { set('stream', v); if (v) fillFromStream(v); }} />
          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: -4, marginBottom: 10 }}>Picking a stream fills in their exam subjects.</Text>
          <Text style={s.label}>Religion</Text>
          <ChoiceChips items={opts(opt.religions)} value={f.religion} onChange={(v) => set('religion', v)} />
          <Field label="Home address" value={f.home_address} onChangeText={(v) => set('home_address', v)} multiline />
          <Field label="Hobbies" value={f.hobbies} onChangeText={(v) => set('hobbies', v)} placeholder="e.g. Football, reading" />
        </Tab>
        <Tab id="contacts" open={open} title="Contacts" note="Parents and guardians the school can reach">
          {contacts.map((c, i) => (
            <View key={i} style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 14, padding: 12, marginBottom: 10 }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 8 }}>
                <Text style={{ flex: 1, fontFamily: F.bold, color: C.ink }}>{i === 0 ? 'Main contact' : `Contact ${i + 1}`}</Text>
                <Pressable onPress={() => { dirty.current = true; setContacts((x) => x.filter((_, j) => j !== i)); }} hitSlop={10} accessibilityLabel="Remove contact">
                  <Icon name="trash-outline" size={18} color={C.faint} />
                </Pressable>
              </View>
              <ChoiceChips items={(opt.relationships || ['Father', 'Mother', 'Guardian']).map((r: string) => ({ value: r, label: r }))} value={c.relationship}
                onChange={(v) => { dirty.current = true; setContacts((x) => x.map((y, j) => (j === i ? { ...y, relationship: v || 'Guardian' } : y))); }} />
              <Field label="Name" value={c.name} autoCapitalize="words" onChangeText={(v) => { dirty.current = true; setContacts((x) => x.map((y, j) => (j === i ? { ...y, name: v } : y))); }} />
              <Field label="Phone" value={c.phone_number} keyboardType="phone-pad" placeholder="08012345678" onChangeText={(v) => { dirty.current = true; setContacts((x) => x.map((y, j) => (j === i ? { ...y, phone_number: v } : y))); }} />
              <Field label="Email" value={c.email} keyboardType="email-address" autoCapitalize="none" onChangeText={(v) => { dirty.current = true; setContacts((x) => x.map((y, j) => (j === i ? { ...y, email: v } : y))); }} />
            </View>
          ))}
          <Button kind="soft" icon="add" title={contacts.length ? 'Add another contact' : 'Add a parent or guardian'}
            onPress={() => setContacts((x) => [...x, { name: '', phone_number: '', email: '', relationship: x.length === 0 ? 'Father' : x.length === 1 ? 'Mother' : 'Guardian' }])} />
          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 8 }}>The first contact is the main one for messages and calls.</Text>
        </Tab>
        {!isEdit && enrol ? (
          <Tab id="class" open={open} title="Class" note={enrol.term_label}>
            {enrol.has_classes ? (
              <>
                <Select label={`Class for ${enrol.term_label}`} value={caa} blank="Don't place in a class yet"
                  options={(enrol.classes || []).map((c: any) => ({ value: String(c.id), label: c.label, sub: c.branch || '' }))} onChange={(v) => { dirty.current = true; setCaa(String(v)); }} />
                <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>They'll be enrolled in this class for the current term.</Text>
              </>
            ) : <Text style={{ color: C.muted }}>There are no classes you can place students in this term.</Text>}
          </Tab>
        ) : null}
        <Tab id="aspiration" open={open} title="Aspiration" note="University, course and career goal">
          <Select label="Target university" value={f.target_university_id} blank="None" options={uniOpts}
            onChange={(v) => { set('target_university_id', v); if (v && f.target_course_id) fetchReq(String(v), f.target_course_id, false);
              if (d.urls?.recommend) api.site(d.urls.recommend, { university_id: v || '' }).then((x: any) => setRecs(x.recommendations || [])).catch(() => null); }} />
          <Select label="Target course" value={f.target_course_id} blank="None" options={courseOpts}
            onChange={(v) => { set('target_course_id', v); const c = (opt.courses || []).find((x: any) => String(x.id) === String(v)); if (c?.department) set('target_department', c.department); if (v) fetchReq(f.target_university_id, String(v), true); }} />
          {recs.length ? (
            <View style={{ marginBottom: 10 }}>
              <Text style={[s.label, { marginBottom: 6 }]}>Courses they're on track for</Text>
              <View style={{ flexDirection: 'row', flexWrap: 'wrap' }}>
                {recs.slice(0, 8).map((r) => (
                  <Pressable key={r.course_id} onPress={() => { set('target_course_id', r.course_id); if (r.department) set('target_department', r.department); fetchReq(f.target_university_id, String(r.course_id), true); }}
                    style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#ecfdf5'), borderRadius: 99, paddingHorizontal: 10, paddingVertical: 6, marginRight: 6, marginBottom: 6 }}>
                    {r.subject_fit ? <Icon name="checkmark" size={13} color={C.good} style={{ marginRight: 3 }} /> : null}
                    <Text style={{ color: tfg('#047857'), fontWeight: '700', fontSize: 12.5 }}>{r.course} <Text style={{ fontWeight: '500' }}>+{r.margin}</Text></Text>
                  </Pressable>
                ))}
              </View>
            </View>
          ) : null}
          <Field label="Department / faculty" value={f.target_department} onChangeText={(v) => set('target_department', v)} />
          <Field label="JAMB target score" value={f.jamb_target} onChangeText={(v) => set('jamb_target', v.replace(/\D/g, '').slice(0, 3))} keyboardType="number-pad" placeholder="out of 400" />
          <Select label="Second choice university" value={f.target2_university_id} blank="None" options={uniOpts} onChange={(v) => set('target2_university_id', v)} />
          <Select label="Second choice course" value={f.target2_course_id} blank="None" options={courseOpts} onChange={(v) => set('target2_course_id', v)} />
          <Field label="Career goal" value={f.career_goal} onChangeText={(v) => set('career_goal', v)} placeholder="e.g. Medical doctor" />
        </Tab>
        <Tab id="admission" open={open} title="Admission" note="Admission offers and scholarships">
          <Text style={s.label}>Admission status</Text>
          <ChoiceChips items={opts(opt.admission_statuses)} value={f.admission_status} onChange={(v) => set('admission_status', v)} />
          {['Offered', 'Admitted'].includes(f.admission_status) || f.admitted_university_id ? (
            <>
              <Select label="Admitted to (university)" value={f.admitted_university_id} blank="None" options={uniOpts} onChange={(v) => set('admitted_university_id', v)} />
              <Select label="Admitted to (course)" value={f.admitted_course_id} blank="None" options={courseOpts} onChange={(v) => set('admitted_course_id', v)} />
            </>
          ) : null}
          <Text style={[s.label, { marginTop: 10 }]}>Scholarships</Text>
          {schol.map((x, i) => (
            <View key={i} style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 14, padding: 12, marginBottom: 10 }}>
              <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 6 }}>
                <Text style={{ flex: 1, fontFamily: F.bold, color: C.ink }}>Scholarship {i + 1}</Text>
                <Pressable onPress={() => { dirty.current = true; setSchol((l) => l.filter((_, j) => j !== i)); }} hitSlop={10} accessibilityLabel="Remove scholarship"><Icon name="trash-outline" size={18} color={C.faint} /></Pressable>
              </View>
              <Field label="Name" value={x.name} onChangeText={(v) => { dirty.current = true; setSchol((l) => l.map((y, j) => (j === i ? { ...y, name: v } : y))); }} />
              <Field label="Provider" value={x.provider} onChangeText={(v) => { dirty.current = true; setSchol((l) => l.map((y, j) => (j === i ? { ...y, provider: v } : y))); }} />
              <Field label="Amount (₦)" value={x.amount} keyboardType="decimal-pad" onChangeText={(v) => { dirty.current = true; setSchol((l) => l.map((y, j) => (j === i ? { ...y, amount: v.replace(/[^\d.]/g, '') } : y))); }} />
              <ChoiceChips items={opts(opt.scholarship_statuses)} value={x.status} onChange={(v) => { dirty.current = true; setSchol((l) => l.map((y, j) => (j === i ? { ...y, status: v } : y))); }} />
            </View>
          ))}
          <Button kind="soft" icon="add" title="Add a scholarship" onPress={() => setSchol((l) => [...l, { name: '', provider: '', amount: '', status: '' }])} />
        </Tab>
        <Tab id="identity" open={open} title="Identity" note="Photo, NIN, house and exam numbers">
        <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 16 }}>
          <View style={{ width: 78, height: 96, borderRadius: 14, backgroundColor: tbg('#eef2ff'), overflow: 'hidden', alignItems: 'center', justifyContent: 'center', marginRight: 14 }}>
            {photo.uri ? <Image source={{ uri: photo.uri }} style={{ width: 78, height: 96 }} />
              : photo.keep && !photo.removed && d.student?.id ? <Image source={authImage(`/staff/students/${d.student.id}/photo?v=${encodeURIComponent(photo.keep)}`)} style={{ width: 78, height: 96 }} />
              : <Text style={{ fontFamily: F.head, fontSize: 24, color: C.brand }}>{initialsOf(name || '?')}</Text>}
          </View>
          <View style={{ flex: 1 }}>
            <Text style={{ fontFamily: F.bold, color: C.ink, fontSize: 15 }}>Passport photo</Text>
            <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 8 }}>Used on ID cards and report cards</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8 }}>
              <Small icon="camera-outline" label="Take" onPress={() => pickPhoto(true)} />
              <Small icon="image-outline" label="Choose" onPress={() => pickPhoto(false)} />
              {photo.data || (photo.keep && !photo.removed) ? <Small icon="trash-outline" label="Remove" danger onPress={() => { dirty.current = true; setPhoto((p) => ({ keep: p.keep, removed: true })); }} /> : null}
            </View>
          </View>
        </View>

          <Field label="NIN" value={f.nin} onChangeText={(v) => set('nin', v)} keyboardType="number-pad" maxLength={11} placeholder="11 digits" />
          <Field label="WAEC reg. number" value={f.waec_reg_number} onChangeText={(v) => set('waec_reg_number', v)} autoCapitalize="characters" />
          <Field label="WAEC serial number" value={f.serial_number} onChangeText={(v) => set('serial_number', v)} autoCapitalize="characters" />
          <Field label="WAEC e-PIN" value={f.waec_epin} onChangeText={(v) => set('waec_epin', v)} autoCapitalize="characters" />
          <Field label="NECO reg. number" value={f.neco_reg_number} onChangeText={(v) => set('neco_reg_number', v)} autoCapitalize="characters" />
          <Field label="NECO token / e-PIN" value={f.neco_epin} onChangeText={(v) => set('neco_epin', v)} autoCapitalize="characters" />
          <Field label="JAMB reg. number" value={f.jamb_reg_number} onChangeText={(v) => set('jamb_reg_number', v)} autoCapitalize="characters" />
          <Field label="JAMB profile code" value={f.jamb_profile_code} onChangeText={(v) => set('jamb_profile_code', v)} />
          <Field label="House" value={f.house} onChangeText={(v) => set('house', v)} placeholder="e.g. Blue House" maxLength={40} />
          <Text style={s.label}>Day or boarding</Text>
          <ChoiceChips items={[{ value: 'Day', label: 'Day' }, { value: 'Boarding', label: 'Boarding' }]} value={f.boarding_status} onChange={(v) => set('boarding_status', v)} />
        </Tab>
        {d.can_medical ? (
          <Tab id="medical" open={open} title="Medical" note="Confidential: only staff allowed to see medical details">
            <View style={{ flexDirection: 'row', gap: 8 }}>
              <Select style={{ flex: 1 }} label="Blood group" value={f.blood_group} blank="Not known" options={['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'].map((x) => ({ value: x, label: x }))} onChange={(v) => set('blood_group', v)} />
              <Select style={{ flex: 1 }} label="Genotype" value={f.genotype} blank="Not known" options={['AA', 'AS', 'SS', 'AC', 'SC'].map((x) => ({ value: x, label: x }))} onChange={(v) => set('genotype', v)} />
            </View>
            <Field label="Allergies" value={f.allergies} onChangeText={(v) => set('allergies', v)} placeholder="e.g. Peanuts, penicillin" />
            <Field label="Medical conditions" value={f.medical_conditions} onChangeText={(v) => set('medical_conditions', v)} placeholder="Separate with commas, e.g. Asthma, Sickle cell" />
            <Field label="Disabilities" value={f.disabilities} onChangeText={(v) => set('disabilities', v)} />
            <Field label="Medications" value={f.medications} onChangeText={(v) => set('medications', v)} />
            <Field label="Notes" value={f.medical_notes} onChangeText={(v) => set('medical_notes', v)} multiline />
            <Field label="What to do in an emergency" value={f.emergency_medical} onChangeText={(v) => set('emergency_medical', v)} multiline />
          </Tab>
        ) : null}
        <Tab id="subjects" open={open} title="Exam subjects" note="WAEC and JAMB registration subjects">
          {f.stream ? <Text style={{ color: C.muted, fontSize: 13, marginBottom: 8 }}>Stream: <Text style={{ fontFamily: F.bold, color: C.ink }}>{f.stream}</Text> (change it under Personal)</Text>
            : <Text style={{ color: C.muted, fontSize: 13, marginBottom: 8 }}>Choose a stream under Personal to fill these in for you.</Text>}
          {f.stream && (streamWaec[f.stream] || []).length ? (
            <Pressable onPress={() => fillFromStream(f.stream, true)} style={{ marginBottom: 10 }}>
              <Text style={{ color: C.brand, fontWeight: '700' }}>Reset subjects to the {f.stream} list</Text>
            </Pressable>
          ) : null}
          {year && Object.keys(opt.subjects_by_year || {}).length > 1 ? <Text style={{ color: C.muted, fontSize: 12.5, marginBottom: 6 }}>Subjects offered for the {(opt.subjects_by_year[year] || {}).label || year} sitting.</Text> : null}
          <Text style={s.label}>WAEC subjects  <Text style={{ color: tfg(waec.length > WAEC_MAX ? C.bad : C.muted) }}>{waec.length}/{WAEC_MAX}</Text></Text>
          <ChoiceChips multi items={[...new Set([...waecList, ...waec])].map((x) => ({ value: x, label: x }))} value={waec}
            onChange={(v: string[]) => { dirty.current = true; setWaec(v.slice(0, WAEC_MAX)); }} />
          <Text style={s.label}>JAMB subjects  <Text style={{ color: tfg(jamb.length > JAMB_MAX ? C.bad : C.muted) }}>{jamb.length}/{JAMB_MAX}</Text></Text>
          <ChoiceChips multi items={[...new Set([...jambList, ...jamb])].map((x) => ({ value: x, label: x }))} value={jamb}
            onChange={(v: string[]) => { dirty.current = true; setJamb(v.slice(0, JAMB_MAX)); }} />
        </Tab>
        <View style={{ flexDirection: 'row', gap: 10, marginTop: 4 }}>
          {prevTab ? <Button kind="ghost" icon="chevron-back" title={prevTab.label} onPress={() => go(prevTab.key)} style={{ flex: 1 }} /> : <View style={{ flex: 1 }} />}
          {nextTab ? <Button kind="soft" iconRight="chevron-forward" title={nextTab.label} onPress={() => go(nextTab.key)} style={{ flex: 1 }} /> : <View style={{ flex: 1 }} />}
        </View>
      </ScrollView>
      <SaveBar text={name || (isEdit ? 'Edit student' : 'New student')} sub={isEdit ? d.student?.student_id : klass ? `Into ${klass.label}` : 'A student ID is given on save'}>
        <Button title={isEdit ? 'Save changes' : 'Add student'} icon="checkmark" busy={busy} onPress={save} style={{ paddingHorizontal: 18 }} />
      </SaveBar>
    </View>
  );
}

/** One tab's content: a heading line and a card. Only the open tab shows. */
function Tab({ id, open, title, note, children }: { id: string; open: string; title: string; note?: string; children: React.ReactNode }) {
  if (open !== id) return null;
  return (
    <>
      <View style={{ marginHorizontal: 4, marginBottom: 10 }}>
        <Text style={{ fontFamily: F.headSemi, fontSize: 19, color: C.ink }}>{title}</Text>
        {note ? <Text style={{ color: C.muted, fontSize: 13 }}>{note}</Text> : null}
      </View>
      <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 14 }]}>{children}</View>
    </>
  );
}

function Small({ icon, label, onPress, danger }: { icon: IconName; label: string; onPress: () => void; danger?: boolean }) {
  return (
    <Pressable onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(danger ? '#fff1f2' : '#eef2ff'), borderRadius: 10, paddingHorizontal: 10, paddingVertical: 7 }}>
      <Icon name={icon} size={15} color={tfg(danger ? C.bad : C.brand)} style={{ marginRight: 4 }} />
      <Text style={{ color: tfg(danger ? C.bad : C.brand), fontWeight: '700', fontSize: 13 }}>{label}</Text>
    </Pressable>
  );
}
