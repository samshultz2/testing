import React, { useEffect, useState } from 'react';
import { KeyboardAvoidingView, Modal, Platform, Pressable, ScrollView, TextInput, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import WebDoc from './WebDoc';
import { reportLocal } from '../offline/study';
import { Button, C, s, Text } from '../ui';
import { tbg, tfg } from '../theme';

type Props = {
  visible: boolean; onClose: () => void; qid: number; note: string;
  reasons: [string, string][]; onNote: (text: string) => void;
  /** No connection: reports wait on the phone; notes need the school. */
  local?: boolean;
  /** The question has a picture: "Fix the picture" can be offered. */
  picture?: boolean;
  /** a fix was accepted: show it on the open question straight away */
  onFixed?: (f: { html?: string; options?: { letter: string; html: string }[]; image?: string }) => void;
};

/** "My note" and "Something's wrong with this question" for one question. */
export default function QuestionTools({ visible, onClose, qid, note, reasons, onNote, local, picture, onFixed }: Props) {
  const [text, setText] = useState(note);
  const [reason, setReason] = useState('');
  const [detail, setDetail] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const [fix, setFix] = useState<any>(null);       // the formatting fix being shown: before and after
  const [pic, setPic] = useState<any>(null);       // the picture fix: the picture now and the new version(s)
  const [pick, setPick] = useState('');
  const { baseUrl } = useAuth();
  useEffect(() => { if (visible) { setText(note); setReason(''); setDetail(''); setMsg(''); setFix(null); setPic(null); setPick(''); } }, [visible, note, qid]);

  // "Fix the formatting": the AI tidies the maths, the school checks only the
  // formatting changed, and the student says whether it now looks right.
  // reasons the student can fix themselves (shown with a ✨)
  const canFix = (k: string) => !local && (k === 'broken_text' || k === 'broken_options' || (k === 'unclear_picture' && !!picture));

  const formatFix = async (action: 'propose' | 'accept' | 'reject') => {
    setBusy(true); setMsg('');
    try {
      const r = await api.post('/study/format-fix', { action, qid, fix_id: fix?.fix_id, note: detail, reason: reason || 'broken_text' });
      if (action === 'accept' && r.status === 'applied' && fix?.after) onFixed?.({ html: fix.after.text, options: fix.after.options });
      if (action === 'propose' && r.status === 'preview') setFix(r);
      else { setFix(action === 'propose' && r.status === 'already' ? { now: r.now } : null); setMsg(r.message || ''); }
      if (action !== 'propose') { setReason(''); setDetail(''); }
    } catch (e: any) { setMsg(e.message); } finally { setBusy(false); }
  };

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

  // "Fix the picture": a cleaned-up copy and (simple diagrams) a checked redraw;
  // the student picks the clearer one, and only that one replaces the picture.
  const pictureFix = async (action: 'propose' | 'accept' | 'reject') => {
    if (action === 'accept' && !pick) { setMsg('Tap the clearer picture first.'); return; }
    setBusy(true); setMsg('');
    try {
      const r = await api.post('/study/picture-fix', { action, qid, fix_id: pic?.fix_id, choice: pick, note: detail });
      if (action === 'accept' && r.status === 'applied') {
        const ch = (pic?.choices || []).find((c: any) => c.key === pick);
        if (ch) onFixed?.({ image: ch.url });
      }
      if (action === 'propose' && r.status === 'preview') { setPic(r); setPick(r.choices.length === 1 ? r.choices[0].key : ''); }
      else { setPic(null); setPick(''); setMsg(r.message || ''); }
      if (action !== 'propose') { setReason(''); setDetail(''); }
    } catch (e: any) { setMsg(e.message); } finally { setBusy(false); }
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
                  <Text style={{ color: tfg(reason === k ? '#fff' : C.brandDark), fontWeight: '600' }}>{label}{canFix(k) ? '  ✨' : ''}</Text>
                </Pressable>
              ))}
            </View>
            {!reason && !local && (reasons.some(([k]) => canFix(k))) ? (
              <Text style={{ color: C.faint, marginTop: 8, fontSize: 13 }}>✨ You can fix these yourself: tap one to see how.</Text>
            ) : null}
            {reason ? (
              <TextInput value={detail} onChangeText={setDetail} maxLength={500} placeholder="Anything to add (optional)"
                placeholderTextColor={C.faint} style={[s.inputWrap, s.input, { flex: 0, marginTop: 10 }]} />
            ) : null}
            {(reason === 'broken_text' || reason === 'broken_options') && !local && !fix ? (
              <Button title="Fix the formatting" busy={busy} onPress={() => formatFix('propose')} style={{ marginTop: 8 }} />
            ) : null}
            {fix?.fix_id ? <Text style={{ color: C.faint, fontSize: 12.5, marginTop: 8 }}>Scroll inside the box to see all of it.</Text> : null}
            {fix ? (
              <View style={{ height: 420, marginTop: 10, borderRadius: 12, overflow: 'hidden', borderWidth: 1, borderColor: C.line }}>
                <WebDoc base={baseUrl} body={fixHtml(fix)} />
              </View>
            ) : null}
            {reason === 'unclear_picture' && picture && !local && !pic ? (
              <Button title="Fix the picture" busy={busy} onPress={() => pictureFix('propose')} style={{ marginTop: 8 }} />
            ) : null}
            {pic ? (
              <View style={{ height: pic.choices.length > 1 ? 480 : 270, marginTop: 10, borderRadius: 12, overflow: 'hidden', borderWidth: 1, borderColor: C.line }}>
                <WebDoc base={baseUrl} body={picHtml(pic, pick)} onMessage={(m) => { if (m && m.type === 'pick' && typeof m.key === 'string') setPick(m.key); }} />
              </View>
            ) : null}
            {pic ? (
              <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                <Button title={pick ? 'Use this picture' : 'Tap the clearer one'} busy={busy} onPress={() => pictureFix('accept')} style={{ flex: 1 }} />
                <Button title="Still unclear" kind="ghost" busy={busy} onPress={() => pictureFix('reject')} style={{ flex: 1 }} />
              </View>
            ) : fix?.fix_id ? (
              <View style={{ flexDirection: 'row', gap: 8, marginTop: 8 }}>
                <Button title="Yes, that's right" busy={busy} onPress={() => formatFix('accept')} style={{ flex: 1 }} />
                <Button title="Still wrong" kind="ghost" busy={busy} onPress={() => formatFix('reject')} style={{ flex: 1 }} />
              </View>
            ) : (
              <Button title="Send report" kind="ghost" busy={busy} onPress={report} style={{ marginTop: 8 }} />
            )}
            {msg ? <Text style={{ color: C.brandDark, marginTop: 10 }}>{msg}</Text> : null}
            <Button title="Close" onPress={onClose} style={{ marginTop: 14 }} />
          </ScrollView>
        </View>
      </KeyboardAvoidingView>
    </Modal>
  );
}

function block(title: string, v: any) {
  const opts = (v.options || []).map((o: any) => `<li><b>${o.letter}.</b> ${o.html}</li>`).join('');
  return `<h4 style="margin:10px 0 4px">${title}</h4><div>${v.text}</div><ul style="list-style:none;padding:0;margin:6px 0">${opts}</ul>`;
}

/** Before and after, or (already fixed) the question as it is now. */
function fixHtml(fix: any) {
  if (fix.now) return block('How it looks now', fix.now);
  return block('Now', fix.before) + '<hr>' + block('Fixed', fix.after);
}

function esc(t: string) { return String(t).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' } as any)[c]); }

/** The picture now and the new version(s); a tap on one picks it. */
function picHtml(pic: any, pick: string) {
  // Side by side, sized to fit the box: a WebView inside the sheet can't be scrolled on Android.
  const img = (u: string) => `<img src="${esc(u)}" style="width:100%;height:150px;object-fit:contain;display:block;background:#fff;border-radius:8px">`;
  const tile = (label: string, u: string, key?: string) => {
    const on = !!key && pick === key;
    const tap = key ? ` onclick="window.ReactNativeWebView&&ReactNativeWebView.postMessage(JSON.stringify({type:'pick',key:'${esc(key)}'}))"` : '';
    return `<div${tap} style="flex:1 1 45%;min-width:45%;box-sizing:border-box;border:3px solid ${on ? '#2563eb' : (key ? '#94a3b8' : 'transparent')};border-radius:12px;padding:5px;cursor:${key ? 'pointer' : 'default'}">`
      + `<div style="font-weight:700;font-size:14px;margin:0 0 4px">${esc(label)}${on ? ' ✓' : ''}</div>${img(u)}</div>`;
  };
  return `<div style="display:flex;flex-wrap:wrap;gap:8px">${tile('Now', pic.before)}`
    + pic.choices.map((c: any) => tile(c.label, c.url, c.key)).join('') + `</div>`
    + `<p style="margin:8px 0 0;font-size:13px;opacity:.75">Tap the clearer new version.</p>`;
}
