import React, { useEffect, useState } from 'react';
import { KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView, TextInput, View } from 'react-native';
import { api } from '../api';
import { reportLocal } from '../offline/study';
import { Button, C, s, Text } from '../ui';
import { tbg, tfg } from '../theme';

type Props = {
  visible: boolean; onClose: () => void; qid: number; note: string;
  reasons: [string, string][]; onNote: (text: string) => void;
  /** No connection: reports wait on the phone; notes need the school. */
  local?: boolean;
};

/** "My note" and "Something's wrong with this question" for one question. */
export default function QuestionTools({ visible, onClose, qid, note, reasons, onNote, local }: Props) {
  const [text, setText] = useState(note);
  const [reason, setReason] = useState('');
  const [detail, setDetail] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  useEffect(() => { if (visible) { setText(note); setReason(''); setDetail(''); setMsg(''); } }, [visible, note, qid]);

  const saveNote = async () => {
    setBusy(true); setMsg('');
    try {
      const r = await api.post('/study/note', { qid, text });
      onNote(r.note); setMsg(r.note ? 'Note saved. You will see it when this question comes back.' : 'Note removed.');
    } catch (e: any) { setMsg(e.message); } finally { setBusy(false); }
  };
  const report = async () => {
    if (!reason) { setMsg('Choose what is wrong first.'); return; }
    setBusy(true); setMsg('');
    const later = async () => {
      await reportLocal(qid, reason, detail);
      setMsg('Saved — it goes to your teachers when you are online. The question is taken out of your sets.');
      setReason(''); setDetail('');
    };
    try {
      if (local) await later();
      else {
        await api.post('/study/report', { qid, reason, note: detail });
        setMsg('Thanks — your teachers will check this question.'); setReason(''); setDetail('');
      }
    } catch (e: any) {
      if (e?.code === 'offline') { try { await later(); } catch (e2: any) { setMsg(e2.message); } } else setMsg(e.message);
    } finally { setBusy(false); }
  };

  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <KeyboardAvoidingView behavior={Platform.OS === 'ios' ? 'padding' : undefined}
        style={{ flex: 1, backgroundColor: 'rgba(0,0,0,.35)', justifyContent: 'flex-end' }}>
        <View style={{ backgroundColor: tbg('#fff'), borderTopLeftRadius: 18, borderTopRightRadius: 18, padding: 16, maxHeight: '85%' }}>
          <ScrollView keyboardShouldPersistTaps="handled">
            {local ? null : <>
            <Text style={s.h2}>My note on this question</Text>
            <TextInput value={text} onChangeText={setText} multiline maxLength={500}
              placeholder="A tip for yourself — e.g. the formula you forgot"
              placeholderTextColor={C.faint} style={[s.inputWrap, s.input, { flex: 0, minHeight: 90, paddingTop: 12, textAlignVertical: "top" }]} />
            <Button title="Save note" kind="ghost" busy={busy} onPress={saveNote} style={{ marginTop: 8 }} />
            </>}

            <Text style={[s.h2, { marginTop: local ? 0 : 18 }]}>Something wrong with it?</Text>
            <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 6 }}>
              {reasons.map(([k, label]) => (
                <Pressable key={k} onPress={() => setReason(k)} style={{
                  paddingHorizontal: 12, paddingVertical: 8, borderRadius: 999,
                  backgroundColor: reason === k ? C.brand : C.soft }}>
                  <Text style={{ color: tfg(reason === k ? '#fff' : C.brandDark), fontWeight: '600' }}>{label}</Text>
                </Pressable>
              ))}
            </View>
            {reason ? (
              <TextInput value={detail} onChangeText={setDetail} maxLength={500} placeholder="Anything to add (optional)"
                placeholderTextColor={C.faint} style={[s.inputWrap, s.input, { flex: 0, marginTop: 10 }]} />
            ) : null}
            <Button title="Send report" kind="ghost" busy={busy} onPress={report} style={{ marginTop: 8 }} />
            {msg ? <Text style={{ color: C.brandDark, marginTop: 10 }}>{msg}</Text> : null}
            <Button title="Close" onPress={onClose} style={{ marginTop: 14 }} />
          </ScrollView>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}
