import React, { useState } from 'react';
import { View } from 'react-native';
import { api, Form } from '../api';
import { useAuth } from '../auth';
import { APP_VERSION } from '../config';
import UpdateCheck, { updateLabel } from '../components/UpdateCheck';
import { confirm } from '../confirm';
import { attStatus } from '../offline/attendance';
import { scoreStatus } from '../offline/scores';
import { clockStatus } from '../offline/clock';
import { libStatus } from '../offline/library';
import { useLoad } from '../useLoad';
import { download } from '../site';
import PhoneSettings from '../components/PhoneSettings';
import { Avatar, Button, C, Card, ErrorBox, Group, Hero, HeroText, HeroTitle, naira, Pill, Row, Screen, Section, Text } from '../ui';
import { kept, useKeptLoad } from '../offline/kept';

const STATUS_TINT: Record<string, any> = { Present: 'green', Late: 'amber', Absent: 'rose', Leave: 'sky' };

export default function MeScreen({ navigation }: any) {
  const { user, school, signOut, changeSchool, features } = useAuth();
  const hr = useKeptLoad<any>('me_hr', () => api.get('/staff/me/hr'), []);
  const [busy, setBusy] = useState(false);
  const [note, setNote] = useState('');
  const [err, setErr] = useState('');
  const h = hr.data?.hr;
  const clock = async () => {
    setBusy(true); setErr(''); setNote('');
    try { const r = await api.webPost('me/clock', new Form({})); setNote(r.message || 'Done.'); hr.reload(); }
    catch (e: any) { setErr(e.message); } finally { setBusy(false); }
  };
  return (
    <Screen top refreshing={hr.loading && !!hr.data} onRefresh={hr.reload}>
      <Hero compact>
        <View style={{ flexDirection: 'row', alignItems: 'center', gap: 12 }}>
          <Avatar name={user?.name} size={52} light />
          <View style={{ flex: 1 }}>
            <HeroTitle>{user?.name}</HeroTitle>
            <HeroText>{[user?.role_label, school?.name].filter(Boolean).join(' · ')}</HeroText>
          </View>
        </View>
      </Hero>

      {hr.error ? <ErrorBox message={hr.error} onRetry={hr.reload} /> : null}
      {h && h.can_clock && h.clock_action ? (
        <Card>
          <Text style={{ fontWeight: '700', color: C.ink, fontSize: 16 }}>Today</Text>
          <Text style={{ color: C.muted, marginTop: 4, marginBottom: 12 }}>
            {h.today?.clock_in ? `In ${h.today.clock_in}${h.today.clock_out ? ` · Out ${h.today.clock_out}` : ''}` : 'You haven’t clocked in yet.'}
          </Text>
          {note ? <Text style={{ color: C.good, fontWeight: '600', marginBottom: 10 }}>{note}</Text> : null}
          {err ? <ErrorBox message={err} /> : null}
          {h.clock_action !== 'done' ? (
            <Button title={h.clock_action === 'in' ? 'Clock in' : 'Clock out'} icon="time-outline" busy={busy} onPress={clock}
              kind={h.clock_action === 'in' ? 'primary' : 'soft'} />
          ) : <Pill text="Done for today" tint="green" />}
        </Card>
      ) : null}

      {h?.attendance?.length ? (
        <>
          <Section title="My attendance this month" />
          <Group>
            {h.attendance.slice(0, 10).map((a: any, i: number) => (
              <Row key={i} title={a.date} sub={`In ${a.clock_in} · Out ${a.clock_out}${a.minutes_late ? ` · ${a.minutes_late} min late` : ''}`}
                right={<Pill text={a.status} tint={STATUS_TINT[a.status] || 'slate'} />} />
            ))}
          </Group>
        </>
      ) : null}

      {h?.payslips?.length ? (
        <>
          <Section title="Payslips" />
          <Group>
            {h.payslips.map((p: any, i: number) => (
              <Row key={i} title={p.period} icon="wallet" tint="green"
                sub={`Basic ${naira(p.basic)} · Allowances ${naira(p.allowances)} · Deductions ${naira(p.deductions)}`}
                right={<Text style={{ fontWeight: '700', color: C.ink }}>{naira(p.net)}</Text>} />
            ))}
          </Group>
        </>
      ) : null}

      {h?.loans?.length ? (
        <>
          <Section title="Loans" />
          <Group>
            {h.loans.map((l: any, i: number) => (
              <Row key={i} title={`${naira(l.principal)} taken ${l.taken}`} icon="cash" tint="amber"
                sub={`Repaid ${naira(l.repaid)} of ${naira(l.repayable)} · ${naira(l.monthly)} a month`}
                right={<Pill text={l.status} tint="slate" />} />
            ))}
          </Group>
        </>
      ) : null}

      {h?.leave_balances?.length ? (
        <>
          <Section title="Leave left this year" />
          <Group>
            {h.leave_balances.map((b: any, i: number) => (
              <Row key={i} title={b.type} icon="airplane" tint="sky" sub={`${b.taken} of ${b.allowance} days taken`}
                right={<Pill text={`${b.remaining} left`} tint={b.remaining > 0 ? 'green' : 'rose'} />} />
            ))}
          </Group>
        </>
      ) : null}

      {h?.documents?.length ? (
        <>
          <Section title="My documents" />
          <Group>
            {h.documents.map((d: any) => (
              <Row key={d.id} title={d.title} icon="document-text" tint={d.expired ? 'rose' : 'indigo'}
                sub={[d.type, d.version > 1 ? `version ${d.version}` : '', d.expires ? `${d.expired ? 'expired' : 'expires'} ${d.expires}` : ''].filter(Boolean).join(' · ')}
                onPress={d.has_file ? () => download(d.url, d.title) : undefined}
                right={d.has_file ? undefined : <Pill text="No file" tint="slate" />} />
            ))}
          </Group>
        </>
      ) : null}

      <PhoneSettings navigation={navigation} />

      <Section title="Account" />
      <Group>
        {features.attendance || features.scores || features.library_desk ? <Row title="Working offline" sub={[features.attendance && 'Registers', features.scores && 'scores', features.library_desk && 'library desk'].filter(Boolean).join(', ').replace(/^./, (c) => c.toUpperCase()) + ' with no internet'} icon="cloud-offline" tint="green" onPress={() => navigation.navigate('Offline')} /> : null}
        <UpdateCheck />
        <Row title="Change password" icon="key" tint="indigo" onPress={() => navigation.navigate('Password')} />
        <Row title="Change school" sub={school?.name} icon="business" tint="sky"
          onPress={async () => { if (await confirm('Change school?', 'You’ll be signed out of this school.', 'Change')) changeSchool(); }} />
        <Row title="Sign out" icon="log-out" tint="rose"
          onPress={async () => {
            const waiting = attStatus().pending + scoreStatus().pending + clockStatus().pending + libStatus().pending;
            const msg = waiting ? `${waiting} change${waiting === 1 ? ' hasn’t' : 's haven’t'} been sent to the school yet and will be lost. Connect to the internet first to send them.`
              : 'You’ll need your password to sign in again. Offline work kept on this phone is removed.';
            if (await confirm(waiting ? 'Marks not sent yet' : 'Sign out?', msg, waiting ? 'Sign out anyway' : 'Sign out')) signOut();
          }} />
      </Group>
      <Text style={{ textAlign: 'center', marginTop: 8, fontSize: 12.5, color: C.faint }}>EduSyncra Staff {APP_VERSION} · {updateLabel()}</Text>
    </Screen>
  );
}
