// "Listen" for English oral-forms questions (vowels, consonants, rhymes, word
// and emphatic stress): the key word or sentence and each option, read in the
// phone's own voice. No data is used and nothing leaves the phone. Hidden on
// installs without the voice module (speech() returns null).
import React, { useEffect, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { speech } from '../offline/speech';
import { C, F, Icon, Text } from '../ui';
import { tbg, tfg } from '../theme';

type Part = { text: string; strong?: boolean };

const plain = (html: string) => String(html || '')
  .replace(/<br\s*\/?>/gi, ' ').replace(/<[^>]+>/g, '')
  .replace(/&nbsp;/g, ' ').replace(/&#39;|&rsquo;|&lsquo;/g, "'").replace(/&quot;|&#34;|&ldquo;|&rdquo;/g, '"')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  .replace(/\s+/g, ' ').trim();

/** The bit of the question worth hearing: the underlined word(s), else a quoted
 *  sentence, else what follows the last colon, else the whole question. */
export function keyText(html: string): string {
  const src = String(html || '');
  const u = [...src.matchAll(/<u>(.*?)<\/u>/gi)];
  if (u.length) {
    // the whole word around each underlined letter(s): b<u>oo</u>k -> book
    const words = new Set<string>();
    const flat = src.replace(/<\/?u>/gi, '\u0001');
    const txt = plain(flat);
    for (const m of txt.matchAll(/[A-Za-z'\u0001-]*\u0001[A-Za-z'\u0001-]*/g)) {
      const w = m[0].replace(/\u0001/g, '');
      if (w) words.add(w);
    }
    if (words.size) return [...words].join(', ');
  }
  const t = plain(src);
  const q = t.match(/["“‘']([^"”’']{2,})["”’']/);
  if (q) return q[1].trim();
  const i = t.lastIndexOf(':');
  if (i >= 0 && t.length - i > 2) return t.slice(i + 1).trim();
  // only an instruction ("Choose the word that…"): nothing to hear but the options
  return t.length > 40 ? '' : t;
}

/** Split for speaking. Emphatic stress: a word in CAPITALS is said louder and
 *  slower. Word stress: words are said normally (lower case), so the student
 *  hears where the stress really falls. */
export function partsFor(text: string, kind: string): Part[] {
  if (kind === 'word_stress') return [{ text: text.toLowerCase() }];
  if (kind !== 'emphatic_stress' && kind !== 'oral') return [{ text }];
  const out: Part[] = [];
  const re = /\b[A-Z][A-Z']+\b/g;
  let last = 0, m: RegExpExecArray | null;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push({ text: text.slice(last, m.index) });
    out.push({ text: m[0].toLowerCase(), strong: true });
    last = m.index + m[0].length;
  }
  if (last < text.length) out.push({ text: text.slice(last) });
  return out.filter((p) => p.text.trim());
}

function say(parts: Part[], onEnd: () => void) {
  const v = speech();
  if (!v) return onEnd();
  v.stop().catch(() => {});
  let i = 0;
  const next = () => {
    if (i >= parts.length) return onEnd();
    const p = parts[i++];
    v.speak(p.text, {
      language: 'en-GB', rate: p.strong ? 0.7 : 0.85, pitch: p.strong ? 1.25 : 1,
      volume: 1, onDone: next, onError: onEnd, onStopped: onEnd,
    });
  };
  next();
}

export default function OralListen({ kind, html, options }:
  { kind: string; html: string; options: { label: string; html: string }[] }) {
  const v = speech();
  const [on, setOn] = useState<string | null>(null);
  useEffect(() => () => { speech()?.stop().catch(() => {}); }, [html]);
  if (!v || !kind) return null;
  const key = keyText(html);
  const opts = options.map((o) => ({ label: o.label, text: plain(o.html) })).filter((o) => o.text);
  // options that are the same word in different capitals (stress) sound the same: say it once
  const sameWord = kind === 'word_stress' && opts.length > 1 && new Set(opts.map((o) => o.text.toLowerCase())).size === 1;
  const play = (id: string, parts: Part[]) => {
    if (on === id) { v.stop().catch(() => {}); setOn(null); return; }
    setOn(id);
    say(parts, () => setOn((x) => (x === id ? null : x)));
  };
  const all = (): Part[] => {
    const ps: Part[] = key ? [...partsFor(key, kind)] : [];
    if (!sameWord) for (const o of opts) ps.push({ text: `${o.label}.` }, ...partsFor(o.text, kind));
    return ps;
  };
  const chip = (id: string, label: string, parts: () => Part[], main = false) => (
    <Pressable key={id} onPress={() => play(id, parts())} accessibilityRole="button"
      accessibilityLabel={on === id ? 'Stop' : `Listen: ${label}`}
      style={({ pressed }) => [{
        flexDirection: 'row', alignItems: 'center', borderRadius: 999, paddingHorizontal: 12, height: 34, marginRight: 8,
        backgroundColor: tbg(on === id ? C.brand : main ? C.soft : '#f1f5f9'),
      }, pressed && { opacity: 0.7 }]}>
      <Icon name={on === id ? 'stop' : 'volume-high'} size={15} color={tfg(on === id ? '#fff' : C.brandDark)} />
      <Text style={{ marginLeft: 6, color: tfg(on === id ? '#fff' : C.brandDark), fontFamily: F.semi, fontSize: 13 }} numberOfLines={1}>{label}</Text>
    </Pressable>
  );
  return (
    <View style={{ paddingTop: 8, paddingBottom: 2, borderTopWidth: 1, borderTopColor: C.line }}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: 10 }}>
        {chip('all', sameWord ? `Hear "${key.toLowerCase()}"` : 'Hear all', all, true)}
        {!sameWord && key ? chip('key', key.length > 24 ? key.slice(0, 22) + '…' : key, () => partsFor(key, kind)) : null}
        {!sameWord ? opts.map((o) => chip('o' + o.label, `${o.label}  ${o.text.length > 16 ? o.text.slice(0, 14) + '…' : o.text}`, () => partsFor(o.text, kind))) : null}
      </ScrollView>
      {kind === 'emphatic_stress' ? <Text style={{ color: C.muted, fontSize: 11.5, paddingHorizontal: 12, paddingTop: 4 }}>The word in capitals is said louder and slower.</Text> : null}
    </View>
  );
}
