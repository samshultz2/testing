// One student's profile, laid out like the website: header with quick
// actions, quick facts, then Overview / Exams / Records / Contacts tabs with
// the discipline and sick-bay forms, sibling contact copying and history.
import { LinearGradient } from 'expo-linear-gradient';
import React, { useEffect, useState } from 'react';
import { Linking, Pressable, TextInput, View } from 'react-native';
import { api } from '../../api';
import { confirm } from '../../confirm';
import { act, canWrite, download, openUrl } from '../../site';
import { ActionMenu, Banner, Search, Seg, Select, Sheet } from '../../kit';
import { Button, C, ErrorBox, F, Field, Hero, Icon, IconName, Loading, s, Screen, Text } from '../../ui';
import { DateParts, Block, Chip, InfoLine, StudentPhoto } from './common';
import { tbg, tfg, tbd } from '../../theme';
import { AdmissionAggregates } from '../exams/ExamReportScreen';
import { isOfflineErr, keepProfile, offlineProfile } from '../../offline/students';
import { Job, onOutbox, sendOrQueue } from '../../outbox';
import { callsFor, CallLog, dismissFailed, localStamp, logCall, OUTCOMES, outcomeLabel, REASONS, reasonLabel } from '../../offline/calls';

const ELIG: Record<string, [string, string]> = {
  ON_TRACK: ['#059669', 'checkmark-circle'], CLOSE: ['#d97706', 'contrast'], OFF_TRACK: ['#dc2626', 'warning'],
  NO_DATA: ['#94a3b8', 'hourglass-outline'], NO_TARGET: ['#94a3b8', 'help-circle-outline'],
};
const ACTION_LABELS: Record<string, string> = {
  'student.create': 'Created', 'student.update': 'Edited', 'student.import': 'Imported', delete_student: 'Deleted',
  bulk_set_stream: 'Stream (bulk)', bulk_set_gender: 'Gender (bulk)', bulk_set_house: 'House (bulk)', bulk_set_boarding: 'Boarding (bulk)',
  bulk_message_students: 'Messaged parents', bulk_add_subject: 'WAEC subject (bulk)', 'welfare.discipline_add': 'Discipline added',
  'welfare.discipline_delete': 'Discipline removed', 'welfare.clinic_add': 'Sick bay visit', 'welfare.clinic_delete': 'Sick bay visit removed',
};

export default function StudentProfileScreen({ route, navigation }: any) {
  const id = route.params?.id || Number((String(route.params?.url || '').match(/\/students\/(\d+)/) || [])[1]);
  const [d, setD] = useState<any>(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [tab, setTab] = useState(route.params?.tab || 'overview');
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const [sheet, setSheet] = useState<'' | 'discipline' | 'clinic' | 'call'>('');
  const [callWho, setCallWho] = useState<any>(null);
  const [calls, setCalls] = useState<{ calls: CallLog[]; offline: boolean } | null>(null);
  const loadCalls = () => callsFor(Number(id)).then(setCalls).catch(() => {});
  const [jobs, setJobs] = useState<Job[]>([]);
  useEffect(() => onOutbox(setJobs), []);
  // Discipline and sick bay records go through the outbox: saved on the phone
  // with no connection and sent when it is back.
  const saveRecord = async (url: string, f: any, what: string, ok: string) => {
    if (!url) { setMsg({ tone: 'error', text: 'Only the basics of this student are on this phone. Connect to the internet to add records.' }); return true; }
    setBusy(true);
    const r = await sendOrQueue({ kind: 'form', url, body: f,
      label: `${what} · ${d?.student?.full_name || 'student'} · ${new Date().toLocaleString()}` });
    setBusy(false);
    if (!r.ok) { setMsg({ tone: 'error', text: r.error || 'That did not work.' }); return false; }
    setMsg({ tone: r.queued ? 'info' : 'success', text: r.queued ? `${what} saved on this phone. It is sent when the internet is back.` : ok });
    if (!r.queued) load();
    return true;
  };
  useEffect(() => { loadCalls(); }, [id]); // eslint-disable-line react-hooks/exhaustive-deps
  // Ring a parent, then note how it went (the form is waiting when they come back).
  const ring = (c: any) => { setCallWho(c); Linking.openURL('tel:' + String(c.phone_number).replace(/\s+/g, '')); setTimeout(() => setSheet('call'), 600); };
  useEffect(() => { if (route.params?.logCall && d) { const cs: any[] = d.contacts || []; setCallWho(cs.find((x) => x.is_primary) || cs[0] || null); setTab('contacts'); setSheet('call'); navigation.setParams({ logCall: undefined }); } }, [route.params?.logCall, !!d]); // eslint-disable-line react-hooks/exhaustive-deps
  const [busy, setBusy] = useState(false);
  const load = async () => {
    setLoading(true); setError('');
    // The copy on the phone shows at once (no wait on a slow or missing
    // connection); the school's answer replaces it when it arrives.
    let live = false;
    if (!d) offlineProfile(Number(id)).then((local) => {
      if (local && !live) { setD((cur: any) => cur || { ...local, _early: true }); navigation.setOptions({ title: local.student?.full_name || 'Student' }); }
    }).catch(() => {});
    try {
      const r = await api.site(`/api/students/${id}`);
      live = true;
      setD(r); navigation.setOptions({ title: r.student?.full_name || 'Student' });
      keepProfile(Number(id), r);
    } catch (e: any) {
      // No connection: the copy kept on the phone (or the basics from the list).
      const local = isOfflineErr(e) ? await offlineProfile(Number(id)) : null;
      live = true;
      if (local) { setD(local); navigation.setOptions({ title: local.student?.full_name || 'Student' }); }
      else { live = true; setD((cur: any) => (cur?._early ? null : cur)); setError(e?.message || 'Could not load this student.'); }
    }
    finally { setLoading(false); }
  };
  useEffect(() => { load(); }, [id]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => navigation.addListener('focus', () => { if (d) load(); }), [navigation, d]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!d) return loading ? <Loading page /> : <Screen><ErrorBox message={error} onRetry={load} /></Screen>;
  const st = d.student || {};
  const urls = d.urls || {};
  const canEdit = canWrite(d, 'edit');
  const cur = (d.enrollments || [])[0];
  const curClass = cur ? [cur.class, cur.arm].filter(Boolean).join(' ') : '';
  const contacts: any[] = d.contacts || [];
  const primary = contacts.find((c) => c.is_primary) || contacts[0];
  const att = d.attendance;
  const asp = d.aspiration;
  const discipline: any[] = d.discipline || [];
  const clinic: any[] = d.clinic || [];
  const waitDisc = jobs.filter((j) => urls.discipline_add && j.url === urls.discipline_add);
  const waitClinic = jobs.filter((j) => urls.clinic_add && j.url === urls.clinic_add);
  const jamb = (d.jamb || {}).latest;
  const run = async (url: string, fields: Record<string, any>, ok: string) => {
    setBusy(true);
    const r = await act(url, fields);
    setBusy(false);
    if (!r.ok || r.error) { setMsg({ tone: 'error', text: r.error || 'That did not work.' }); return false; }
    setMsg({ tone: 'success', text: ok }); load(); return true;
  };
  const graduate = async () => {
    if (await confirm(st.is_graduated ? 'Undo graduation' : 'Mark as graduate', `${st.is_graduated ? 'Undo graduation for' : 'Graduate'} ${st.full_name}?`)) run(urls.graduate, {}, 'Updated graduation status.');
  };
  const stats = [
    att && { label: 'Attendance', value: `${Math.round(att.percentage)}%`, sub: att.term_name || 'This term', tone: att.warning ? C.bad : C.good, go: () => openUrl(navigation, att.url, 'Attendance') },
    { label: 'JAMB', value: jamb ? jamb.score : '—', sub: jamb ? `${jamb.year} · of 400` : 'No result', go: () => setTab('exams') },
    { label: 'WAEC', value: (d.waec || {}).count || 0, sub: 'subjects', go: () => setTab('exams') },
    d.neco && { label: 'NECO', value: d.neco.count || 0, sub: 'subjects', go: () => setTab('exams') },
    { label: 'Discipline', value: discipline.length, sub: discipline.length ? `last ${discipline[0].date}` : 'Clean record',
      tone: discipline.some((r) => r.severity === 'Major') ? C.bad : undefined, go: () => setTab('records') },
  ].filter(Boolean) as any[];

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }}>
      <Screen refreshing={loading} onRefresh={load}>
        {/* Header: the dark Midnight card with photo, name, tags and actions */}
        <Hero>
          <View style={{ alignItems: 'center' }}>
          <View style={{ padding: 3, borderRadius: 60, backgroundColor: 'rgba(255,255,255,0.18)' }}>
            <StudentPhoto id={st.id} photo={st.photo_url} name={st.full_name} gender={st.gender} size={92} />
          </View>
          <Text style={{ fontFamily: F.head, fontSize: 23, color: '#fff', marginTop: 12, textAlign: 'center', letterSpacing: -0.3 }} selectable>{st.full_name}</Text>
          <Text style={{ color: 'rgba(255,255,255,0.72)', marginTop: 3, fontSize: 14 }} selectable>{[curClass || 'No class', st.student_id].filter(Boolean).join('  ·  ')}</Text>
          <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'center', marginTop: 12 }}>
            {st.is_graduated ? <Glass text={`Graduate${st.graduated_on ? ' · ' + st.graduated_on : ''}`} icon="school" /> : null}
            {st.gender ? <Glass text={st.gender} icon={st.gender === 'Male' ? 'male' : 'female'} /> : null}
            {st.age != null ? <Glass text={`${st.age} yrs`} icon="gift-outline" /> : null}
            {st.stream ? <Glass text={st.stream} icon="cube-outline" /> : null}
            {st.house ? <Glass text={st.house} icon="flag-outline" /> : null}
            {st.boarding_status ? <Glass text={st.boarding_status} icon="bed-outline" /> : null}
          </View>
          <View style={{ flexDirection: 'row', justifyContent: 'center', gap: 8, marginTop: 14 }}>
            {primary?.phone_number
              ? <Quick icon="call" label="Call" onPress={() => ring(primary)} tone="green" />
              : <Quick icon="people-outline" label="Contacts" onPress={() => setTab('contacts')} />}
            <Quick icon="document-text-outline" label="Report" onPress={() => openUrl(navigation, urls.report_card, 'Report card')} />
            <Quick icon="bar-chart-outline" label="Exams" onPress={() => setTab('exams')} />
            {canEdit ? <Quick icon="create-outline" label="Edit" onPress={() => navigation.push('StudentForm', { url: urls.edit })} /> : null}
            <View style={{ alignItems: 'center', width: 62 }}>
              <ActionMenu title="More" buttonStyle={{ width: 50, height: 50, borderRadius: 17, backgroundColor: 'rgba(255,255,255,0.12)', borderWidth: 1, borderColor: 'rgba(255,255,255,0.16)' }} iconColor="#fff" items={[
                  urls.id_card && { icon: 'card-outline', label: 'ID card (PDF)', onPress: () => download(urls.id_card, 'ID card') },
                  urls.exam_report && { icon: 'document-outline', label: 'Exam report', onPress: () => openUrl(navigation, urls.exam_report, 'Exam report') },
                  urls.predictions && { icon: 'trending-up-outline', label: 'Predictions', onPress: () => openUrl(navigation, urls.predictions, 'Predictions') },
                  att?.url && { icon: 'calendar-outline', label: 'Attendance record', onPress: () => openUrl(navigation, att.url, 'Attendance') },
                  canEdit && urls.graduate && { icon: st.is_graduated ? 'arrow-undo-outline' : 'school-outline', label: st.is_graduated ? 'Undo graduation' : 'Mark as graduate', onPress: graduate },
                ]} />
              <Text style={{ fontSize: 12, color: 'rgba(255,255,255,0.75)', marginTop: 6, fontFamily: F.medium }}>More</Text>
            </View>
          </View>
          </View>
        </Hero>
        {msg ? <Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /> : null}
        {d.offline && !(d._early && loading) ? <Banner tone="info" text={d.basic ? 'No connection: showing the basics saved on this phone. Open this profile once online to keep all of it.'
          : `No connection: showing the copy saved on this phone ${new Date(d.offline_at).toLocaleDateString()}. Changes need the internet.`} /> : null}

        {/* Quick facts: one strip, tap a number to jump to it */}
        <View style={[{ backgroundColor: C.card, borderRadius: 22, flexDirection: 'row', paddingVertical: 16, marginBottom: 14 }, LIFT]}>
          {stats.slice(0, 4).map((t, i) => (
            <Pressable key={i} onPress={t.go} accessibilityLabel={`${t.label}: ${t.value}, ${t.sub}`}
              style={{ flex: 1, alignItems: 'center', paddingHorizontal: 4, borderLeftWidth: i ? 1 : 0, borderLeftColor: C.line }}>
              <Text style={{ fontFamily: F.head, fontSize: 20, color: tfg(t.tone || C.ink) }} numberOfLines={1}>{t.value}</Text>
              <Text style={{ fontSize: 12, color: C.muted, marginTop: 2, fontFamily: F.medium }} numberOfLines={1}>{t.label}</Text>
            </Pressable>
          ))}
        </View>
        {stats.length > 4 ? (
          <Text style={{ color: C.muted, fontSize: 12.5, textAlign: 'center', marginTop: -6, marginBottom: 12 }}>
            {stats.slice(4).map((t) => `${t.label}: ${t.value}${t.sub ? ' ' + t.sub : ''}`).join('  ·  ')}</Text>
        ) : null}

        <Seg value={tab} onChange={setTab} options={[
          { value: 'overview', label: 'Overview' }, { value: 'exams', label: 'Exams' },
          { value: 'records', label: 'Records', count: discipline.length + clinic.length || undefined },
          { value: 'contacts', label: 'Contacts', count: contacts.length || undefined }]} />

        {tab === 'overview' ? (
          <>
            {att ? (
              <Block icon="calendar-outline" title="Attendance" action="Full record" onAction={() => openUrl(navigation, att.url, 'Attendance')}>
                <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 6 }}>
                  <View style={{ width: 74, height: 74, borderRadius: 37, borderWidth: 7, borderColor: tbd(att.warning ? '#fecaca' : '#bbf7d0'), alignItems: 'center', justifyContent: 'center', marginRight: 14 }}>
                    <Text style={{ fontFamily: F.head, fontSize: 18, color: tfg(att.warning ? C.bad : C.good) }}>{Math.round(att.percentage)}%</Text>
                  </View>
                  <View style={{ flex: 1 }}>
                    <Legend color={tfg('#10b981')} label="Present" n={att.present_days} />
                    <Legend color={tfg('#f59e0b')} label="Late" n={att.late_days} />
                    <Legend color={tfg('#ef4444')} label="Absent" n={att.absent_days} />
                    {att.terms > 1 ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>All {att.terms} terms: {att.overall_percentage}%</Text> : null}
                  </View>
                </View>
                {att.warning && att.threshold != null ? <Text style={{ color: C.bad, fontSize: 12.5, marginTop: 8 }}>Below the {att.threshold}% warning line.</Text> : null}
              </Block>
            ) : null}
            <Block icon="person-outline" title="Personal" action={canEdit ? 'Edit' : undefined} onAction={() => navigation.push('StudentForm', { url: urls.edit })}>
              <InfoLine label="Full name" value={st.full_name} />
              <InfoLine label="Gender" value={st.gender} />
              <InfoLine label="Date of birth" value={st.date_of_birth} />
              <InfoLine label="Age" value={st.age != null ? `${st.age} years` : ''} />
              <InfoLine label="Religion" value={st.religion} />
              <InfoLine label="Home address" value={st.home_address} />
              <InfoLine label="Hobbies" value={st.hobbies} />
              <InfoLine label="Stream" value={st.stream} />
            </Block>
            <Aspiration st={st} asp={asp} scholarships={d.scholarships || []} agg={d.admission_target} />
            {(d.identity?.nin || st.house || st.boarding_status) ? (
              <Block icon="id-card-outline" title="Identity and pastoral">
                {d.identity?.nin ? <InfoLine label="NIN" value={d.identity.nin} /> : null}
                {st.house ? <InfoLine label="House" value={st.house} /> : null}
                {st.boarding_status ? <InfoLine label="Boarding" value={st.boarding_status} /> : null}
              </Block>
            ) : null}
            {d.admission ? (
              <Block icon="document-attach-outline" title="From the application" action={d.admission.url ? (d.admission.application_no || 'Open') : undefined}
                onAction={() => openUrl(navigation, d.admission.url, 'Application')}>
                {(d.admission.rows || []).map(([k, v]: any) => <InfoLine key={k} label={k} value={v} />)}
              </Block>
            ) : null}
            {d.medical ? (
              <Block icon="medkit-outline" title="Medical">
                {d.medical.blood_group ? <InfoLine label="Blood group" value={d.medical.blood_group} /> : null}
                {d.medical.genotype ? <InfoLine label="Genotype" value={d.medical.genotype} /> : null}
                {d.medical.allergies ? <InfoLine label="Allergies" value={d.medical.allergies} /> : null}
                {d.medical.medical_conditions ? (
                  <InfoLine label="Conditions" value={d.medical.medical_conditions}>
                    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 4 }}>
                      {String(d.medical.medical_conditions).split(/[,;\n]/).map((x: string) => x.trim()).filter(Boolean).map((c: string) => <Chip key={c} text={c} tint="rose" />)}
                    </View>
                  </InfoLine>
                ) : null}
                {d.medical.disabilities ? <InfoLine label="Disabilities" value={d.medical.disabilities} /> : null}
                {d.medical.medications ? <InfoLine label="Medications" value={d.medical.medications} /> : null}
                {d.medical.medical_notes ? <InfoLine label="Notes" value={d.medical.medical_notes} /> : null}
                {d.medical.emergency_medical ? <InfoLine label="In an emergency" value={d.medical.emergency_medical} /> : null}
              </Block>
            ) : null}
            <Text style={{ color: C.faint, fontSize: 12, textAlign: 'center', marginTop: 4 }}>Press and hold a detail to copy it.</Text>
          </>
        ) : null}

        {tab === 'exams' ? (
          <>
            <ExamCard name="WAEC" icon="document-text-outline" color={tfg('#059669')} value={(d.waec || {}).count} unit="subjects"
              onView={(d.waec || {}).view_url ? () => openUrl(navigation, d.waec.view_url, 'WAEC') : undefined}
              onAdd={(d.waec || {}).add_url ? () => openUrl(navigation, d.waec.add_url, 'WAEC') : undefined} />
            {d.neco ? <ExamCard name="NECO" icon="document-outline" color={tfg('#0e7490')} value={d.neco.count} unit="subjects"
              onView={d.neco.view_url ? () => openUrl(navigation, d.neco.view_url, 'NECO') : undefined}
              onAdd={d.neco.add_url ? () => openUrl(navigation, d.neco.add_url, 'NECO') : undefined} /> : null}
            <ExamCard name="JAMB" icon="ribbon-outline" color={tfg('#7c3aed')} value={jamb ? jamb.score : 0} unit={jamb ? `of 400 · ${jamb.year}` : ''}
              target={(asp && asp.target) || st.jamb_target} score={jamb ? jamb.score : null}
              onAdd={(d.jamb || {}).add_url ? () => openUrl(navigation, d.jamb.add_url, 'JAMB') : undefined} />
            <Block icon="keypad-outline" title="Exam numbers and PINs">
              {(() => {
                const idn = d.identity || {};
                const rows = [['WAEC reg. number', idn.waec_reg_number], ['Serial number', idn.serial_number], ['WAEC e-PIN', idn.waec_epin],
                  ['NECO reg. number', idn.neco_reg_number], ['NECO token / e-PIN', idn.neco_epin], ['JAMB reg. number', idn.jamb_reg_number],
                  ['JAMB profile code', idn.jamb_profile_code]].filter((r) => r[1]);
                return rows.length ? rows.map(([l, v]) => <InfoLine key={l} label={l} value={v} />)
                  : <Text style={{ color: C.muted, marginTop: 6 }}>No exam numbers recorded yet.{canEdit ? ' Add them from Edit.' : ''}</Text>;
              })()}
            </Block>
            <Block icon="stats-chart-outline" title="Reports and forecasts">
              <LinkRow icon="document-outline" title="Exam report" sub="All board and mock results" onPress={() => openUrl(navigation, urls.exam_report, 'Exam report')} />
              <LinkRow icon="trending-up-outline" title="Predictions" sub="Projected WAEC grades and JAMB score" onPress={() => openUrl(navigation, urls.predictions, 'Predictions')} />
              <LinkRow icon="reader-outline" title="Report card" sub="Termly class scores" onPress={() => openUrl(navigation, urls.report_card, 'Report card')} />
            </Block>
          </>
        ) : null}

        {tab === 'records' ? (
          <>
            <Block icon="hammer-outline" title="Discipline" count={discipline.length + waitDisc.length} action="+ Add" onAction={() => setSheet('discipline')}>
              {waitDisc.map((j) => (
                <LogItem key={j.id} title={j.body.category || 'Incident'} date={j.body.date} pill={j.error ? 'Not sent' : 'Waiting to send'} pillTone={j.error ? 'rose' : 'amber'}
                  body={j.body.description} foot={j.error || (j.body.action_taken ? `Action: ${j.body.action_taken}` : 'Saved on this phone')} />
              ))}
              {discipline.length ? discipline.map((r) => (
                <LogItem key={r.id} title={r.category || 'Incident'} date={r.date} pill={r.severity} pillTone={r.severity === 'Major' ? 'rose' : 'amber'}
                  body={r.description} foot={r.action_taken ? `Action: ${r.action_taken}` : 'No action recorded'} by={r.reported_by}
                  onDelete={async () => { if (await confirm('Remove record', 'Remove this discipline record?', 'Remove')) run(r.delete_url, {}, 'Record removed.'); }} />
              )) : waitDisc.length ? null : <Clean text="No discipline records." />}
            </Block>
            <Block icon="bandage-outline" title="Sick bay" count={clinic.length + waitClinic.length} action="+ Add" onAction={() => setSheet('clinic')}>
              {waitClinic.map((j) => (
                <LogItem key={j.id} title={j.body.complaint || 'Visit'} date={j.body.date} pill={j.error ? 'Not sent' : 'Waiting to send'} pillTone={j.error ? 'rose' : 'amber'}
                  foot={j.error || (j.body.treatment ? `Treatment: ${j.body.treatment}` : 'Saved on this phone')} />
              ))}
              {clinic.length ? clinic.map((v) => (
                <LogItem key={v.id} title={v.complaint} date={v.date} pill={v.parent_notified ? 'Parent told' : 'Parent not told'} pillTone={v.parent_notified ? 'green' : 'amber'}
                  foot={v.treatment ? `Treatment: ${v.treatment}` : 'No treatment recorded'} by={v.attended_by}
                  onDelete={async () => { if (await confirm('Remove visit', 'Remove this sick bay visit?', 'Remove')) run(v.delete_url, {}, 'Visit removed.'); }} />
              )) : waitClinic.length ? null : <Clean text="No sick bay visits." />}
            </Block>
            <Block icon="school-outline" title="Class history" count={(d.enrollments || []).length}>
              {(d.enrollments || []).length ? (d.enrollments || []).map((e: any, i: number) => (
                <View key={i} style={{ flexDirection: 'row', paddingVertical: 8 }}>
                  <View style={{ alignItems: 'center', marginRight: 12 }}>
                    <View style={{ width: 12, height: 12, borderRadius: 6, backgroundColor: tbg(i === 0 ? C.brand : '#cbd5e1'), marginTop: 4 }} />
                    {i < d.enrollments.length - 1 ? <View style={{ width: 2, flex: 1, backgroundColor: tbg('#e2e8f0'), marginTop: 2 }} /> : null}
                  </View>
                  <View style={{ flex: 1 }}>
                    <Text style={{ fontFamily: F.bold, color: C.ink }}>{[e.class, e.arm].filter(Boolean).join(' ')}</Text>
                    <Text style={{ color: C.muted, fontSize: 13 }}>{[e.term, e.session].filter(Boolean).join(' · ')}{e.active === false ? ' · moved out' : ''}</Text>
                  </View>
                </View>
              )) : <Text style={{ color: C.muted, marginTop: 6 }}>Not in a class yet.</Text>}
            </Block>
            {d.communications?.count ? (
              <Block icon="chatbubbles-outline" title="Messages to parents" count={d.communications.count}>
                {d.communications.items.map((m: any, i: number) => (
                  <LogItem key={i} title={m.title} date={m.date} pill={m.status + (m.read ? ' · read' : '')}
                    pillTone={m.status === 'Sent' ? 'green' : m.status === 'Failed' ? 'rose' : 'amber'} body={m.snippet} foot={m.channel} />
                ))}
              </Block>
            ) : null}
            {d.history?.length ? <History rows={d.history} /> : null}
          </>
        ) : null}

        {tab === 'contacts' ? (
          <Block icon="people-outline" title="Parents and guardians" count={contacts.length} action={canEdit ? 'Manage' : undefined}
            onAction={() => navigation.push('StudentForm', { url: urls.edit, section: 'contacts' })}>
            {contacts.length ? contacts.map((c, i) => (
              <View key={i} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderBottomWidth: i < contacts.length - 1 ? 1 : 0, borderBottomColor: tbd('#f1f5f9') }}>
                <View style={{ width: 40, height: 40, borderRadius: 20, backgroundColor: tbg('#eef2ff'), alignItems: 'center', justifyContent: 'center', marginRight: 12 }}>
                  <Text style={{ color: C.brand, fontFamily: F.bold }}>{(c.name || c.relationship || '?').trim()[0]?.toUpperCase()}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.bold, color: C.ink }}>{c.name || 'Contact'}{c.is_primary ? <Text style={{ color: C.brand, fontSize: 12 }}>  · Primary</Text> : null}</Text>
                  <Text style={{ color: C.muted, fontSize: 13 }} selectable>{[c.relationship, c.phone_number, c.email].filter(Boolean).join(' · ')}</Text>
                </View>
                {c.phone_number ? (
                  <>
                    <Round icon="chatbubble-outline" label={`Text ${c.name || 'contact'}`} onPress={() => Linking.openURL('sms:' + c.phone_number)} />
                    <Round icon="logo-whatsapp" label={`WhatsApp ${c.name || 'contact'}`} onPress={() => Linking.openURL('https://wa.me/' + waNumber(c.phone_number))} />
                    <Round icon="call" label={`Call ${c.name || 'contact'}`} green onPress={() => ring(c)} />
                  </>
                ) : null}
              </View>
            )) : <Text style={{ color: C.muted, marginTop: 6 }}>No contacts yet{canEdit ? ' — add a parent or guardian with Manage.' : '.'}</Text>}
            {!contacts.length && canEdit && (d.sibling_contacts || []).length ? (
              <View style={{ marginTop: 14, backgroundColor: tbg('#f8fafc'), borderRadius: 14, padding: 12 }}>
                <Text style={{ fontFamily: F.bold, color: C.ink }}>Possible {(d.sibling_contacts.length === 1) ? 'sibling' : 'siblings'}</Text>
                <Text style={{ color: C.muted, fontSize: 13, marginBottom: 8 }}>Same surname. Use their parents' contacts?</Text>
                {d.sibling_contacts.map((sb: any) => (
                  <View key={sb.id} style={{ backgroundColor: tbg('#fff'), borderRadius: 12, padding: 12, marginBottom: 8 }}>
                    <Pressable onPress={() => navigation.push('Student', { id: sb.id, name: sb.name })}>
                      <Text style={{ fontFamily: F.bold, color: C.brand }}>{sb.name} <Text style={{ color: C.muted, fontSize: 12.5 }}>{sb.student_id}{sb.same_address ? ' · same address' : ''}</Text></Text>
                    </Pressable>
                    {(sb.contacts || []).map((c: any, i: number) => <Text key={i} style={{ color: C.slate, fontSize: 13, marginTop: 3 }}>{c.name || 'Contact'}{c.relationship ? ` · ${c.relationship}` : ''} — {c.phone_number}</Text>)}
                    <View style={{ flexDirection: 'row', gap: 8, marginTop: 10 }}>
                      <Button title={(sb.contacts || []).length === 1 ? 'Copy contact' : 'Copy contacts'} icon="copy-outline" busy={busy} style={{ flex: 1, paddingVertical: 10 }}
                        onPress={() => run(sb.copy_url, {}, `Copied from ${sb.name}.`)} />
                      <Button kind="ghost" title="Not siblings" disabled={busy} style={{ flex: 1, paddingVertical: 10 }}
                        onPress={() => run(sb.not_url, {}, `${sb.name} won't be suggested again.`)} />
                    </View>
                  </View>
                ))}
              </View>
            ) : null}
          </Block>
        ) : null}

        {tab === 'contacts' ? (
          <Block icon="call-outline" title="Calls to parents" count={calls?.calls.length || undefined} action="Log a call"
            onAction={() => { setCallWho(primary || null); setSheet('call'); }}>
            {calls?.calls.length ? calls.calls.slice(0, 15).map((c) => (
              <LogItem key={c.key} title={c.contact_name || c.relationship || 'Parent'}
                date={c.called_at.replace('T', ' ')}
                pill={c.problem ? 'Not saved' : c.waiting ? 'Waiting to send' : outcomeLabel(c.outcome)}
                pillTone={c.problem ? 'rose' : c.waiting ? 'amber' : c.outcome === 'spoke' ? 'green' : 'slate'}
                body={[reasonLabel(c.reason), c.note].filter(Boolean).join(' — ')}
                foot={c.problem || c.contact_phone} by={c.waiting || c.problem ? 'you' : c.mine ? 'you' : c.by}
                onDelete={c.problem ? () => dismissFailed(c.key).then(loadCalls) : undefined} />
            )) : <Text style={{ color: C.muted, marginTop: 6 }}>No calls logged yet. Calls made from here can be noted, even with no connection.</Text>}
          </Block>
        ) : null}
      </Screen>

      <Sheet open={sheet === 'call'} title="Log a call" onClose={() => setSheet('')}>
        <CallForm contacts={contacts} who={callWho}
          onSave={async (f) => {
            await logCall({ ...f, student_id: Number(id) });
            setSheet(''); setTab('contacts');
            setMsg({ tone: 'success', text: calls?.offline ? 'Call saved on this phone. It is sent when the internet is back.' : 'Call logged.' });
            setTimeout(loadCalls, 1200); loadCalls();
          }} />
      </Sheet>

      <Sheet open={sheet === 'discipline'} title="Add a discipline record" onClose={() => setSheet('')}>
        <DisciplineForm categories={d.discipline_categories || []} today={d.today} busy={busy}
          onSave={async (f) => { if (await saveRecord(urls.discipline_add, f, 'Discipline record', 'Discipline record added.')) setSheet(''); }} />
      </Sheet>
      <Sheet open={sheet === 'clinic'} title="Add a sick bay visit" onClose={() => setSheet('')}>
        <ClinicForm today={d.today} busy={busy}
          onSave={async (f) => { if (await saveRecord(urls.clinic_add, f, 'Sick bay visit', 'Sick bay visit added.')) setSheet(''); }} />
      </Sheet>
    </View>
  );
}

/** 0803… → 234803… for WhatsApp links. */
export const waNumber = (p: string) => { const n = String(p).replace(/\D/g, ''); return n.startsWith('0') ? '234' + n.slice(1) : n; };

const LIFT = { shadowColor: '#1e1b4b', shadowOpacity: 0.08, shadowRadius: 14, shadowOffset: { width: 0, height: 4 }, elevation: 2 };
function Quick({ icon, label, onPress, tone }: { icon: IconName; label: string; onPress: () => void; tone?: 'green' }) {
  const green = tone === 'green';
  return (
    <Pressable onPress={onPress} accessibilityLabel={label} style={({ pressed }) => [{ alignItems: 'center', width: 62 }, pressed && { opacity: 0.7 }]}>
      <View style={{ width: 50, height: 50, borderRadius: 17, alignItems: 'center', justifyContent: 'center',
        backgroundColor: green ? '#22c55e' : 'rgba(255,255,255,0.12)', borderWidth: green ? 0 : 1, borderColor: 'rgba(255,255,255,0.16)' }}>
        <Icon name={icon} size={21} color="#fff" />
      </View>
      <Text style={{ fontSize: 12, color: 'rgba(255,255,255,0.75)', marginTop: 6, fontFamily: F.medium }}>{label}</Text>
    </Pressable>
  );
}
/** A see-through tag on the dark header. */
function Glass({ text, icon }: { text: string; icon?: IconName }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: 'rgba(255,255,255,0.12)', borderRadius: 99, paddingHorizontal: 10, paddingVertical: 5, marginHorizontal: 3, marginBottom: 6 }}>
      {icon ? <Icon name={icon} size={13} color="rgba(255,255,255,0.85)" style={{ marginRight: 4 }} /> : null}
      <Text style={{ color: '#fff', fontSize: 12.5, fontFamily: F.semi }} numberOfLines={1}>{text}</Text>
    </View>
  );
}
function Round({ icon, label, onPress, green }: { icon: IconName; label: string; onPress: () => void; green?: boolean }) {
  return (
    <Pressable onPress={onPress} accessibilityLabel={label} hitSlop={4}
      style={{ width: 36, height: 36, borderRadius: 18, marginLeft: 6, backgroundColor: tbg(green ? '#dcfce7' : '#f1f5f9'), alignItems: 'center', justifyContent: 'center' }}>
      <Icon name={icon} size={17} color={tfg(green ? '#15803d' : C.slate)} />
    </Pressable>
  );
}
function Legend({ color, label, n }: { color: string; label: string; n: number }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 2 }}>
      <View style={{ width: 9, height: 9, borderRadius: 5, backgroundColor: tbg(color), marginRight: 8 }} />
      <Text style={{ flex: 1, color: C.slate }}>{label}</Text>
      <Text style={{ fontFamily: F.bold, color: C.ink }}>{n ?? 0}</Text>
    </View>
  );
}
function Clean({ text }: { text: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 8 }}>
      <Icon name="checkmark-circle" size={18} color={C.good} style={{ marginRight: 6 }} />
      <Text style={{ color: C.muted }}>{text}</Text>
    </View>
  );
}
function LinkRow({ icon, title, sub, onPress }: { icon: IconName; title: string; sub: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }, pressed && { opacity: 0.6 }]}>
      <Icon name={icon} size={20} color={C.brand} style={{ marginRight: 12 }} />
      <View style={{ flex: 1 }}>
        <Text style={{ fontFamily: F.bold, color: C.ink }}>{title}</Text>
        <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text>
      </View>
      <Icon name="chevron-forward" size={16} color={C.faint} />
    </Pressable>
  );
}
function LogItem({ title, date, pill, pillTone = 'slate', body, foot, by, onDelete }:
  { title: string; date?: string; pill?: string; pillTone?: any; body?: string; foot?: string; by?: string; onDelete?: () => void }) {
  return (
    <View style={{ paddingVertical: 10, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
      <View style={{ flexDirection: 'row', alignItems: 'center', flexWrap: 'wrap' }}>
        <Text style={{ fontFamily: F.bold, color: C.ink, marginRight: 8 }}>{title}</Text>
        {pill ? <Chip text={pill} tint={pillTone} /> : null}
        <Text style={{ marginLeft: 'auto', color: C.muted, fontSize: 12.5 }}>{date}</Text>
      </View>
      {body ? <Text style={{ color: C.slate, marginTop: 2 }}>{body}</Text> : null}
      <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4 }}>
        <Text style={{ flex: 1, color: C.muted, fontSize: 13 }}>{foot}{by ? ` · ${by}` : ''}</Text>
        {onDelete ? <Pressable onPress={onDelete} hitSlop={10} accessibilityLabel="Remove"><Icon name="trash-outline" size={17} color={C.faint} /></Pressable> : null}
      </View>
    </View>
  );
}
function ExamCard({ name, icon, color, value, unit, onView, onAdd, target, score }:
  { name: string; icon: IconName; color: string; value: any; unit: string; onView?: () => void; onAdd?: () => void; target?: number; score?: number | null }) {
  const has = !!value;
  return (
    <View style={[s.card, { marginBottom: 12, borderLeftWidth: 4, borderLeftColor: tbd(color) }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Icon name={icon} size={20} color={tfg(color)} style={{ marginRight: 8 }} />
        <Text style={{ flex: 1, fontFamily: F.head, fontSize: 16, color: C.ink }}>{name}</Text>
        {onView && has ? <Pressable onPress={onView} hitSlop={8} style={{ marginLeft: 14 }}><Text style={{ color: C.brand, fontWeight: '700' }}>View</Text></Pressable> : null}
        {onAdd ? <Pressable onPress={onAdd} hitSlop={8} style={{ marginLeft: 14 }}><Text style={{ color: C.brand, fontWeight: '700' }}>+ Add</Text></Pressable> : null}
      </View>
      {has ? <Text style={{ fontFamily: F.head, fontSize: 26, color: C.ink, marginTop: 6 }}>{value} <Text style={{ fontSize: 14, color: C.muted }}>{unit}</Text></Text>
        : <Text style={{ color: C.muted, marginTop: 6 }}>No {name} results yet.</Text>}
      {target && score != null ? (
        <View style={{ marginTop: 8 }}>
          <View style={{ height: 8, backgroundColor: tbg('#eef2f7'), borderRadius: 99, overflow: 'hidden' }}>
            <View style={{ width: `${Math.min(100, (score / 400) * 100)}%`, height: '100%', backgroundColor: tbg(score >= target ? C.good : '#f59e0b') }} />
            <View style={{ position: 'absolute', left: `${Math.min(100, (target / 400) * 100)}%`, top: 0, bottom: 0, width: 2, backgroundColor: C.ink }} />
          </View>
          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 4 }}>{score >= target ? 'Target met' : `${target - score} below the target of ${target}`}</Text>
        </View>
      ) : null}
    </View>
  );
}
function Aspiration({ st, asp, scholarships, agg }: { st: any; asp: any; scholarships: any[]; agg?: any }) {
  const has = st.target_university || st.target_course || st.jamb_target || st.career_goal || st.admission_status || scholarships.length
    || (st.waec_subjects || []).length || (st.jamb_subjects || []).length;
  if (!has) return null;
  const [col, icon] = ELIG[asp?.status] || ELIG.NO_TARGET;
  const target = asp?.target || st.jamb_target;
  const proj = asp?.projected;
  const pct = target && proj != null ? Math.max(0, Math.min(100, Math.round((proj / target) * 100))) : null;
  return (
    <Block icon="school-outline" title="University aspiration">
      {asp?.status ? (
        <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 4, marginBottom: 4 }}>
          <Icon name={icon as IconName} size={18} color={tfg(col)} style={{ marginRight: 6 }} />
          <Text style={{ color: tfg(col), fontFamily: F.bold }}>{asp.status_label}</Text>
        </View>
      ) : null}
      {pct != null ? (
        <View style={{ marginVertical: 6 }}>
          <View style={{ flexDirection: 'row' }}>
            <Text style={{ flex: 1, color: C.muted, fontSize: 13 }}>Projected JAMB {proj} of {target}</Text>
            <Text style={{ fontFamily: F.bold, color: C.ink, fontSize: 13 }}>{asp.gap > 0 ? `${asp.gap} to go` : 'Target met'}</Text>
          </View>
          {asp.projected_detail ? <Text style={{ color: C.muted, fontSize: 12, marginTop: 2 }}>{asp.projected_detail}</Text> : null}
          <View style={{ height: 9, backgroundColor: tbg('#eef2f7'), borderRadius: 99, overflow: 'hidden', marginTop: 4 }}>
            <View style={{ width: `${pct}%`, height: '100%', backgroundColor: tbg(col) }} />
          </View>
        </View>
      ) : null}
      <InfoLine label="Target university" value={st.target_university} />
      <InfoLine label="Target course" value={st.target_course} />
      {st.target_department ? <InfoLine label="Department / faculty" value={st.target_department} /> : null}
      <InfoLine label="JAMB target score" value={target ? `${target} / 400` : ''} />
      {st.target2_university || st.target2_course ? <InfoLine label="Second choice" value={[st.target2_university, st.target2_course].filter(Boolean).join(' · ')} /> : null}
      {st.career_goal ? <InfoLine label="Career goal" value={st.career_goal} /> : null}
      {st.admission_status ? <InfoLine label="Admission status" value={st.admission_status} /> : null}
      {st.admitted_university || st.admitted_course ? <InfoLine label="Admitted to" value={[st.admitted_university, st.admitted_course].filter(Boolean).join(' · ')} /> : null}
      <InfoLine label="WAEC subjects" value={(st.waec_subjects || []).join(', ')} />
      <InfoLine label="JAMB subjects" value={(st.jamb_subjects || []).join(', ')} />
      {(asp?.missing_jamb || []).length ? <Text style={{ color: C.bad, fontSize: 13, marginTop: 8 }}>Missing required JAMB subject(s): {asp.missing_jamb.join(', ')}</Text> : null}
      {(asp?.missing_waec || []).length ? <Text style={{ color: C.warn, fontSize: 13, marginTop: 4 }}>Not yet projected to credit: {asp.missing_waec.join(', ')}</Text> : null}
      {agg?.choices?.length ? (
        <View style={{ marginTop: 12 }}>
          <Text style={{ fontFamily: F.bold, color: C.ink, marginBottom: 4 }}>Admission aggregate</Text>
          <AdmissionAggregates at={agg} />
        </View>
      ) : null}
      {scholarships.length ? (
        <View style={{ marginTop: 10 }}>
          <Text style={{ fontFamily: F.bold, color: C.ink, marginBottom: 4 }}>Scholarships</Text>
          {scholarships.map((sc, i) => (
            <View key={i} style={{ backgroundColor: tbg('#f8fafc'), borderRadius: 12, padding: 10, marginBottom: 6 }}>
              <Text style={{ fontFamily: F.bold, color: C.ink }}>{sc.name}{sc.status ? <Text style={{ color: C.brand, fontSize: 12.5 }}>  · {sc.status}</Text> : null}</Text>
              <Text style={{ color: C.muted, fontSize: 13 }}>{[sc.provider, sc.amount != null ? `₦${Number(sc.amount).toLocaleString()}` : ''].filter(Boolean).join(' · ')}</Text>
            </View>
          ))}
        </View>
      ) : null}
    </Block>
  );
}
function History({ rows }: { rows: any[] }) {
  const [q, setQ] = useState('');
  const [all, setAll] = useState(false);
  const t = q.trim().toLowerCase();
  const shown = t ? rows.filter((r) => `${ACTION_LABELS[r.action] || r.action} ${r.user} ${r.detail} ${r.when}`.toLowerCase().includes(t)) : rows;
  const list = all || t ? shown : shown.slice(0, 6);
  return (
    <Block icon="time-outline" title="Change history" count={rows.length}>
      {rows.length > 6 ? <View style={{ marginTop: 6 }}><Search value={q} onChange={setQ} placeholder="Search history" /></View> : null}
      {list.map((r, i) => (
        <View key={i} style={{ paddingVertical: 9, borderBottomWidth: 1, borderBottomColor: tbd('#f1f5f9') }}>
          <View style={{ flexDirection: 'row' }}>
            <Text style={{ flex: 1, fontFamily: F.bold, color: C.ink }}>{ACTION_LABELS[r.action] || r.action}</Text>
            <Text style={{ color: C.muted, fontSize: 12.5 }}>{r.when}</Text>
          </View>
          <Text style={{ color: C.muted, fontSize: 13 }}>{r.user}{r.role ? ` · ${r.role}` : ''}</Text>
          {r.detail ? <Text style={{ color: C.slate, fontSize: 13, marginTop: 2 }}>{r.detail}</Text> : null}
        </View>
      ))}
      {!shown.length ? <Text style={{ color: C.muted, marginTop: 6 }}>Nothing matches.</Text> : null}
      {!t && !all && rows.length > 6 ? <Pressable onPress={() => setAll(true)} style={{ paddingTop: 10 }}><Text style={{ color: C.brand, fontWeight: '700' }}>Show all {rows.length}</Text></Pressable> : null}
    </Block>
  );
}
function DisciplineForm({ categories, today, busy, onSave }: { categories: string[]; today: string; busy: boolean; onSave: (f: any) => void }) {
  const [f, setF] = useState({ date: today || '', category: categories[0] || '', severity: 'Minor', description: '', action_taken: '' });
  return (
    <>
      <DateParts label="Date" value={f.date} onChange={(v) => setF({ ...f, date: v })} fromYear={new Date().getFullYear() - 2} />
      <Select label="Category" value={f.category} options={categories.map((c) => ({ value: c, label: c }))} onChange={(v) => setF({ ...f, category: v })} />
      <Text style={s.label}>Severity</Text>
      <Seg value={f.severity} onChange={(v) => setF({ ...f, severity: v })} options={[{ value: 'Minor', label: 'Minor' }, { value: 'Major', label: 'Major' }]} />
      <Field label="What happened" value={f.description} onChangeText={(v) => setF({ ...f, description: v })} placeholder="Describe the incident" />
      <Field label="Action taken" value={f.action_taken} onChangeText={(v) => setF({ ...f, action_taken: v })} placeholder="e.g. Warning, parent called" />
      <Button title="Save record" icon="checkmark" busy={busy} disabled={!f.description.trim()} onPress={() => onSave(f)} />
    </>
  );
}
function CallForm({ contacts, who, onSave }: { contacts: any[]; who: any; onSave: (f: Omit<CallLog, 'key' | 'student_id'>) => void }) {
  const [c, setC] = useState<any>(who || contacts[0] || null);
  const [outcome, setOutcome] = useState<CallLog['outcome']>('spoke');
  const [reason, setReason] = useState('');
  const [note, setNote] = useState('');
  useEffect(() => { setC(who || contacts[0] || null); }, [who]); // eslint-disable-line react-hooks/exhaustive-deps
  const chips = (opts: [string, string][], v: string, set: (x: any) => void) => (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginBottom: 12 }}>
      {opts.map(([k, l]) => (
        <Pressable key={k} onPress={() => set(v === k ? '' : k)} accessibilityRole="button" accessibilityState={{ selected: v === k }}
          style={{ paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999, borderWidth: 1, borderColor: v === k ? C.brand : tbd('#e2e8f0'), backgroundColor: v === k ? tbg('#eef2ff') : 'transparent' }}>
          <Text style={{ color: v === k ? C.brand : C.slate, fontFamily: v === k ? F.bold : F.regular, fontSize: 13.5 }}>{l}</Text>
        </Pressable>
      ))}
    </View>
  );
  return (
    <>
      {contacts.length > 1 ? (
        <>
          <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>Who did you call?</Text>
          {chips(contacts.map((x, i) => [String(i), `${x.name || x.relationship || 'Contact'}`]), String(contacts.indexOf(c)), (k) => setC(contacts[Number(k)] || c))}
        </>
      ) : c ? <Text style={{ color: C.ink, fontFamily: F.bold, marginBottom: 10 }}>{c.name || c.relationship || 'Parent'} · {c.phone_number}</Text> : null}
      <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>How did it go?</Text>
      {chips(OUTCOMES, outcome, (k) => setOutcome(k || 'spoke'))}
      <Text style={{ color: C.muted, fontSize: 13, marginBottom: 6 }}>About</Text>
      {chips(REASONS, reason, setReason)}
      <Field label="Note (optional)" value={note} onChangeText={setNote} placeholder="e.g. Unwell, back on Monday" multiline />
      <Button title="Save call" icon="checkmark" onPress={() => onSave({
        contact_name: c?.name || '', contact_phone: c?.phone_number || '', relationship: c?.relationship || '',
        outcome, reason, note: note.trim(), called_at: localStamp() })} />
    </>
  );
}

function ClinicForm({ today, busy, onSave }: { today: string; busy: boolean; onSave: (f: any) => void }) {
  const [f, setF] = useState({ date: today || '', complaint: '', treatment: '', parent_notified: false });
  return (
    <>
      <DateParts label="Date" value={f.date} onChange={(v) => setF({ ...f, date: v })} fromYear={new Date().getFullYear() - 2} />
      <Field label="Complaint or symptom" value={f.complaint} onChangeText={(v) => setF({ ...f, complaint: v })} placeholder="e.g. Headache, fever" />
      <Field label="Treatment given" value={f.treatment} onChangeText={(v) => setF({ ...f, treatment: v })} placeholder="e.g. Paracetamol, rest" />
      <Pressable onPress={() => setF({ ...f, parent_notified: !f.parent_notified })} style={{ flexDirection: 'row', alignItems: 'center', paddingVertical: 8, marginBottom: 8 }}>
        <Icon name={f.parent_notified ? 'checkbox' : 'square-outline'} size={22} color={tfg(f.parent_notified ? C.brand : C.faint)} />
        <Text style={{ marginLeft: 10, color: C.ink }}>Parent was told</Text>
      </Pressable>
      <Button title="Save visit" icon="checkmark" busy={busy} disabled={!f.complaint.trim()} onPress={() => onSave({ ...f, parent_notified: f.parent_notified ? 'on' : '' })} />
    </>
  );
}
