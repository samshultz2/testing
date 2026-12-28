import React, { useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { Avatar, C, F, Icon, IconName, Text } from '../../ui';
import { DARK, tbg, tfg, tbd } from '../../theme';
import MathList, { canDrawMaths } from '../../components/MathList';
import { act, download } from '../../site';

const escH = (t: any) => String(t == null ? '' : t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c] as string));

/** A notice's title, text and pictures drawn as on the website (maths,
 *  bold, lists, tables). Tap a picture to see it full size. */
export function NoticeBody({ a, preview }: { a: any; preview?: boolean }) {
  const pics = (a.pictures || []).map((p: any) => `<img class="fit" src="${escH(p.url)}" alt="${escH(p.name || 'Picture')}">`).join('');
  const css = '<style>.ann-body p{margin:5px 0}.ann-body ul,.ann-body ol{margin:5px 0;padding-left:20px}.ann-body h3,.ann-body h4,.ann-body h5{margin:8px 0 3px}.ann-body table{border-collapse:collapse}.ann-body td,.ann-body th{border:1px solid #cbd5e1;padding:3px 7px}</style>';
  const html = `${css}<div style="font-weight:700;font-size:17px;line-height:1.35;margin:${preview ? 0 : 6}px 0 4px">${a.title_html || escH(a.title)}</div>${a.html || ''}${pics}`;
  return <View style={{ marginTop: 4 }}><MathList flat={C.card} items={[{ id: a.id || 0, num: '', html, options: [] }]} /></View>;
}

/** The files of a notice: tap to open. */
export function NoticeFiles({ files }: { files?: any[] }) {
  if (!files || !files.length) return null;
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 4 }}>
      {files.map((f: any) => (
        <Pressable key={f.id} onPress={() => download(f.url, f.name)} accessibilityRole="button" accessibilityLabel={'Open ' + f.name}
          style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#eef2ff'), borderRadius: 10, paddingHorizontal: 10, paddingVertical: 6, marginTop: 6, marginRight: 6 }}>
          <Icon name="attach" size={16} color={C.brand} />
          <Text style={{ color: C.brand, fontFamily: F.semi, marginLeft: 4, maxWidth: 200 }} numberOfLines={1}>{f.name}</Text>
          {f.size ? <Text style={{ color: C.muted, fontSize: 12, marginLeft: 6 }}>{f.size}</Text> : null}
        </Pressable>
      ))}
    </View>
  );
}

/** Yes / No (or I'll attend…) for staff, when the notice asks for a reply. */
export function NoticeReply({ a }: { a: any }) {
  const [mine, setMine] = useState<string>(a.my_reply || '');
  const [busy, setBusy] = useState(false);
  if (!a.reply_options?.length || !a.reply_url) return null;
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', alignItems: 'center', marginTop: 10 }}>
      <Text style={{ color: C.muted, fontSize: 12.5, marginRight: 6 }}>{mine ? 'Your answer:' : 'Please answer:'}</Text>
      {a.reply_options.map((o: any) => {
        const on = mine === o.value;
        return (
          <Pressable key={o.value} disabled={busy} accessibilityRole="button" accessibilityState={{ selected: on }}
            onPress={async () => { setBusy(true); const r = await act(a.reply_url, { answer: o.value }); setBusy(false); if (r.ok) setMine(o.value); }}
            style={{ paddingHorizontal: 13, paddingVertical: 7, borderRadius: 99, marginRight: 6, marginTop: 4, borderWidth: 1.5,
              borderColor: on ? C.brand : C.line, backgroundColor: on ? C.brand : 'transparent' }}>
            <Text style={{ color: on ? '#fff' : C.ink, fontFamily: F.semi, fontSize: 13.5 }}>{o.label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

/** Who a notice is for: label, icon and colour. */
export const AUD: Record<string, { label: string; icon: IconName; fg: string; bg: string }> = {
  All: { label: 'Everyone', icon: 'globe-outline', fg: '#4338ca', bg: '#e0e7ff' },
  Staff: { label: 'Staff', icon: 'briefcase-outline', fg: '#0e7490', bg: '#cffafe' },
  Students: { label: 'Students', icon: 'school-outline', fg: '#7c3aed', bg: '#ede9fe' },
  Parents: { label: 'Parents', icon: 'people-outline', fg: '#b45309', bg: '#fef3c7' },
};
const CAT: Record<string, string> = { Urgent: '#e11d48', Event: '#0891b2', Academic: '#7c3aed', Holiday: '#16a34a', Info: '#6366f1' };

export const LIFT = DARK ? { borderWidth: 1, borderColor: C.line }
  : { shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 14, shadowOffset: { width: 0, height: 4 }, elevation: 1 };

function Tag({ text, icon, fg, bg }: { text: string; icon?: IconName; fg: string; bg: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(bg), paddingHorizontal: 9, paddingVertical: 4, borderRadius: 99, marginRight: 6, marginTop: 6 }}>
      {icon ? <Icon name={icon} size={12} color={tfg(fg)} style={{ marginRight: 4 }} /> : null}
      <Text style={{ color: tfg(fg), fontFamily: F.bold, fontSize: 11.5 }}>{text}</Text>
    </View>
  );
}

/** One notice: author, when, who it's for, title, a folded message. */
export function NoticeCard({ a, right, children }: { a: any; right?: React.ReactNode; children?: React.ReactNode }) {
  const [open, setOpen] = useState(false);
  const aud = AUD[a.audience] || { label: a.audience || 'Everyone', icon: 'globe-outline' as IconName, fg: '#475569', bg: '#f1f5f9' };
  const cat = a.category || 'Info';
  const long = (a.body || '').length > 220 || (a.body || '').split('\n').length > 4;
  return (
    <View style={[LIFT, { backgroundColor: C.card, borderRadius: 22, padding: 16, marginBottom: 14 },
      a.is_pinned && { borderWidth: 1.5, borderColor: tbd('#c7d2fe') }]}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <Avatar name={a.created_by || 'School'} size={36} />
        <View style={{ flex: 1, marginLeft: 10 }}>
          <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 14 }} numberOfLines={1}>{a.created_by || 'School'}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{a.created_at}</Text>
        </View>
        {a.is_pinned ? <Icon name="pin" size={17} color={C.brand} style={{ marginRight: right ? 4 : 0 }} /> : null}
        {right}
      </View>
      <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 6 }}>
        <Tag text={aud.label} icon={aud.icon} fg={aud.fg} bg={aud.bg} />
        {cat !== 'Info' ? <Tag text={cat} fg={CAT[cat] || '#475569'} bg={cat === 'Urgent' ? '#ffe4e6' : '#f1f5f9'} icon={cat === 'Urgent' ? 'alert-circle' : undefined} /> : null}
        {a.target_label ? <Tag text={a.target_label} icon="people-circle-outline" fg="#475569" bg="#f1f5f9" /> : null}
        {a.is_posted === false ? <Tag text={'Posts ' + a.post_at} icon="time-outline" fg="#b45309" bg="#fef3c7" /> : null}
        {a.is_active === false && a.is_posted !== false ? <Tag text="Hidden" icon="eye-off-outline" fg="#64748b" bg="#f1f5f9" /> : null}
      </View>
      {a.html !== undefined && canDrawMaths() ? <NoticeBody a={a} /> : <>
      <Text style={{ fontFamily: F.headSemi, fontSize: 17.5, lineHeight: 23, color: C.ink, marginTop: 10 }}>{a.plain !== undefined ? (a.title_plain || a.title) : a.title}</Text>
      {a.body ? (
        <Pressable onPress={() => long && setOpen(!open)} disabled={!long} accessibilityRole={long ? 'button' : undefined}
          accessibilityLabel={long ? (open ? 'Show less' : 'Read more') : undefined}>
          <Text style={{ color: C.slate, marginTop: 6, lineHeight: 21.5, fontSize: 14.5 }} numberOfLines={open || !long ? undefined : 4}>{a.plain !== undefined ? a.plain : a.body}</Text>
          {long ? <Text style={{ color: C.brand, fontFamily: F.bold, marginTop: 6, fontSize: 13.5 }}>{open ? 'Show less' : 'Read more'}</Text> : null}
        </Pressable>
      ) : null}</>}
      <NoticeFiles files={a.files} />
      <NoticeReply a={a} />
      {children}
    </View>
  );
}

/** Filter chips: All / Everyone / Staff / Students / Parents, with counts. */
export function AudienceChips({ items, value, onChange }: { items: any[]; value: string; onChange: (v: string) => void }) {
  const opts = [['', 'All', items.length] as const, ...Object.keys(AUD).map((k) => [k, AUD[k].label, items.filter((x) => x.audience === k).length] as const)]
    .filter(([k, , n]) => !k || n > 0);
  if (opts.length <= 2) return null;
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 12, marginHorizontal: -2 }}>
      {opts.map(([k, label, n]) => {
        const on = value === k;
        return (
          <Pressable key={k || 'any'} onPress={() => onChange(k)} accessibilityRole="button" accessibilityState={{ selected: on }}
            style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 8, borderRadius: 99, marginHorizontal: 3,
              backgroundColor: on ? C.ink : C.card }}>
            <Text style={{ color: on ? C.bg : C.slate, fontFamily: F.semi, fontSize: 13.5 }}>{label}</Text>
            <Text style={{ color: on ? C.bg : C.faint, fontFamily: F.bold, fontSize: 12, marginLeft: 6, opacity: 0.8 }}>{n}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}
