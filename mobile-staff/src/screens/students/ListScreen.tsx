// Students list: search, every website filter and sort, saved filter sets,
// select mode with bulk actions, row actions, and the add / import / export
// tools — gated by the same permissions as the website.
import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ActivityIndicator, Animated, FlatList, Pressable, RefreshControl, ScrollView, TextInput, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { api, prefs } from '../../api';
import { confirm } from '../../confirm';
import { act, canWrite, downloadPost, openUrl, queryOf } from '../../site';
import { ActionMenu, Banner, Search, Seg, Select, Sheet } from '../../kit';
import { Button, C, ErrorBox, F, Field, Icon, IconName, Loading, s, Text, TINT } from '../../ui';
import { bulkText, Chip, ChoiceChips, opts, StudentPhoto } from './common';
import { tbg, tfg, tbd } from '../../theme';
import { haptic } from '../../native';
import { afterTouch, touching, untilUntouched } from '../../touch';
import { isOfflineErr, localStudents, saveFilters } from '../../offline/students';

export const SORTS = [
  ['surname|asc', 'Name A–Z'], ['surname|desc', 'Name Z–A'], ['first_name|asc', 'First name'],
  ['student_id|asc', 'Student ID'], ['created_at|desc', 'Recently added'],
  ['age|desc', 'Oldest first'], ['age|asc', 'Youngest first'],
];
const BLANK = { search: '', class_id: '', arm_id: '', gender: '', religion: '', stream: '', house: '', boarding: '',
  profile: '', subject: '', sort: 'surname', order: 'asc' };
type Q = typeof BLANK;
const FILTER_KEYS = ['class_id', 'arm_id', 'gender', 'religion', 'stream', 'house', 'boarding', 'profile', 'subject'] as const;
const PER_PAGE = 30;
/** A barely-there lift for borderless surfaces. */
const SOFT = { shadowColor: '#0f172a', shadowOpacity: 0.05, shadowRadius: 10, shadowOffset: { width: 0, height: 2 }, elevation: 1 };
const savedAgo = (at: number) => { const m = Math.round((Date.now() - at) / 60000); return m < 2 ? 'just now' : m < 60 ? `${m} min ago` : m < 48 * 60 ? `${Math.round(m / 60)} h ago` : `${Math.round(m / 1440)} days ago`; };

function profileLabel(filters: any, key: string) {
  for (const g of filters?.profile || []) {
    const o = (g.options || []).find((x: any) => x.value === key);
    if (o) return o.label;
  }
  return key === 'incomplete' ? 'Incomplete profile' : key;
}

const ROW2_H = 66, ROW3_H = 80, HEAD_H = 44, HEAD0_H = 30;

export default function StudentsListScreen({ navigation, route }: any) {
  const insets = useSafeAreaInsets();
  const start = useMemo(() => {
    const q = route?.params?.url ? queryOf(String(route.params.url)) : {};
    const out: any = { ...BLANK };
    Object.keys(BLANK).forEach((k) => { if (q[k]) out[k] = q[k]; });
    return out as Q;
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const [query, setQuery] = useState<Q>(start);
  const [text, setText] = useState(start.search);
  const [d, setD] = useState<any>(null);
  const [rows, setRows] = useState<any[]>([]);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [more, setMore] = useState(false);
  const [error, setError] = useState('');
  const [msg, setMsg] = useState<{ tone: any; text: string } | null>(null);
  const [selecting, setSelecting] = useState(false);
  const [sel, setSel] = useState<Set<number>>(new Set());
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [bulkOpen, setBulkOpen] = useState(false);
  const [rowFor, setRowFor] = useState<any>(null);
  const [saved, setSaved] = useState<{ name: string; query: Q }[]>([]);
  const seq = useRef(0);
  const [letters, setLetters] = useState<Record<string, number> | null>(null);
  const listRef = useRef<FlatList>(null);

  useEffect(() => { prefs.get('stu_saved').then((v) => { try { setSaved(JSON.parse(v || '[]') || []); } catch { /* bad pref */ } }); }, []);
  const storeSaved = (list: { name: string; query: Q }[]) => { setSaved(list); prefs.set('stu_saved', JSON.stringify(list)); };

  const params = (q: Q, p: number) => {
    const [sort, order] = [q.sort || 'surname', q.order || 'asc'];
    const out: Record<string, any> = { page: p, per_page: PER_PAGE, sort, order };
    Object.entries(q).forEach(([k, v]) => { if (v && k !== 'sort' && k !== 'order') out[k] = v; });
    if (p === 1) out.letters = '1';
    return out;
  };
  const load = useCallback(async (q: Q, p = 1) => {
    const n = ++seq.current;
    if (p === 1) setLoading(true); else setMore(true);
    setError('');
    try {
      let r: any;
      try {
        r = await api.site('/api/students', params(q, p));
        if (p === 1) saveFilters(r.filters);
      } catch (e: any) {
        // No connection: answer from the list kept on the phone.
        const local = isOfflineErr(e) ? await localStudents(q, p, PER_PAGE) : null;
        if (!local) throw e;
        r = local;
      }
      if (n !== seq.current) return;
      if (touching()) await untilUntouched();      // never swap the rows under a tapping finger
      if (n !== seq.current) return;
      setD(r);
      if (p === 1) setLetters(r.letters || null);
      setRows((old) => (p === 1 ? r.students || [] : [...old, ...(r.students || []).filter((x: any) => !old.some((o) => o.id === x.id))]));
      setPage(p);
    } catch (e: any) {
      if (n === seq.current) setError(e?.message || 'Could not load students.');
    } finally {
      if (n === seq.current) { setLoading(false); setMore(false); }
    }
  }, []);
  useEffect(() => { load(query, 1); }, [query, load]);
  // Rows [from, to) in a few big requests (100 at a time, 4 at once) rather than
  // one 30-row page each: the A-Z jump and the quiet refresh can need hundreds.
  const fetchRange = async (q: Q, from: number, to: number, local = false) => {
    // No connection (or the list on screen is the phone's copy): take them from the copy kept on the phone.
    const fromPhone = async () => {
      const r: any = await localStudents(q, 1, Math.max(to, 1));
      if (!r) throw new Error('Not saved on this phone.');
      return { students: (r.students || []).slice(from, to), hasNext: to < (r.total || 0) };
    };
    if (local) return fromPhone();
    try { return await fromServer(q, from, to); } catch (e: any) { if (isOfflineErr(e)) return fromPhone(); throw e; }
  };
  const fromServer = async (q: Q, from: number, to: number) => {
    const starts: number[] = [];
    for (let o = from; o < to; o += 100) starts.push(o);
    const out: any[] = new Array(starts.length);
    for (let k = 0; k < starts.length; k += 4) {
      const part = await Promise.all(starts.slice(k, k + 4).map((o) =>
        api.site('/api/students', { ...params(q, 1), page: undefined, offset: o, per_page: Math.min(100, to - o) })));
      part.forEach((r, j) => { out[k + j] = r; });
    }
    return { students: out.flatMap((r) => r.students || []), hasNext: out.length ? !!out[out.length - 1].has_next : undefined };
  };
  // Typing settles for half a second before the list reloads.
  useEffect(() => {
    const t = setTimeout(() => afterTouch(() => setQuery((q) => (q.search === text.trim() ? q : { ...q, search: text.trim() }))), 450);
    return () => clearTimeout(t);
  }, [text]);
  // Coming back from a profile or form: refresh the pages already loaded,
  // quietly and in place, so edits show and the list stays where it was.
  const pageRef = useRef(1); pageRef.current = page;
  const refresh = useCallback(async (q: Q) => {
    const n = ++seq.current;
    const pages = Math.max(1, pageRef.current);
    try {
      const first: any = await api.site('/api/students', params(q, 1));
      const rest = pages > 1 ? await fetchRange(q, PER_PAGE, pages * PER_PAGE) : null;
      const rs: any[] = [first, ...(rest ? [{ students: rest.students, has_next: rest.hasNext }] : [])];
      if (n !== seq.current) return;
      if (touching()) await untilUntouched();
      if (n !== seq.current) return;
      const seen = new Set<number>(); const all: any[] = [];
      if (touching()) await untilUntouched();
      if (n !== seq.current) return;
      rs.forEach((r) => (r.students || []).forEach((x: any) => { if (!seen.has(x.id)) { seen.add(x.id); all.push(x); } }));
      setD({ ...rs[0], has_next: rs[rs.length - 1].has_next });
      setLetters(rs[0].letters || null);
      setRows(all);
      setError('');
    } catch { /* keep what is on screen; pull down to retry */ }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const hasD = useRef(false); hasD.current = !!d;
  const qRef = useRef(query); qRef.current = query;
  useEffect(() => navigation.addListener('focus', () => { if (hasD.current) refresh(qRef.current); }), [navigation, refresh]);

  const filters = d?.filters || {};
  const canAdd = !!d && (d.can_add || canWrite(d, 'create'));
  const canEdit = !!d && canWrite(d, 'edit');
  const canDelete = !!d && canWrite(d, 'delete');
  const canBulk = !!d?.can_bulk;
  const canSss3 = !!d?.can_sss3;
  const set = (patch: Partial<Q>) => setQuery((q) => ({ ...q, ...patch }));
  const find = (list: any[], id: any) => (list || []).find((x) => String(x.id) === String(id));
  const chips = [
    query.class_id && { k: 'class_id', label: find(filters.classes, query.class_id)?.name || 'Class' },
    query.arm_id && { k: 'arm_id', label: 'Arm ' + (find(filters.arms, query.arm_id)?.name || '') },
    query.gender && { k: 'gender', label: query.gender },
    query.religion && { k: 'religion', label: query.religion },
    query.stream && { k: 'stream', label: query.stream },
    query.house && { k: 'house', label: query.house },
    query.boarding && { k: 'boarding', label: query.boarding },
    query.profile && { k: 'profile', label: profileLabel(filters, query.profile) },
    query.subject && { k: 'subject', label: 'WAEC: ' + query.subject },
  ].filter(Boolean) as { k: keyof Q; label: string }[];
  const sorted = query.sort !== 'surname' || query.order !== 'asc';
  const sortLabel = (SORTS.find(([v]) => v === `${query.sort}|${query.order}`) || [, 'Sorted'])[1] as string;
  const hasFilters = chips.length > 0 || !!query.search;
  const ids = [...sel];
  const summary = d?.summary || {};

  const toggle = (id: number) => setSel((x) => { const n = new Set(x); if (n.has(id)) n.delete(id); else n.add(id); return n; });
  const endSelect = () => { setSelecting(false); setSel(new Set()); };
  const run = async (url: string, fields: Record<string, any>, ok: string) => {
    const r = await act(url, fields);
    if (!r.ok || r.error) { setMsg({ tone: 'error', text: r.error || 'That did not work.' }); return false; }
    setMsg({ tone: 'success', text: bulkText(r, ok) });
    refresh(query);
    return true;
  };
  const saveSet = (name: string) => {
    const n = name.trim(); if (!n) return;
    storeSaved([{ name: n, query: { ...query } }, ...saved.filter((x) => x.name !== n)].slice(0, 12));
    setMsg({ tone: 'success', text: `Saved “${n}”. It's under the search box.` });
  };
  const [naming, setNaming] = useState<string | null>(null);

  const tone = (on: boolean) => ({ backgroundColor: on ? C.brand : C.card });
  const classList: any[] = filters.classes || [];
  const header = (
    <View style={{ paddingHorizontal: 16, paddingTop: 12 }} onLayout={(e) => { headH.current = e.nativeEvent.layout.height; setHeadPx(Math.round(e.nativeEvent.layout.height)); }}>
      <View style={{ flexDirection: 'row', alignItems: 'center' }}>
        <View style={{ flex: 1, flexDirection: 'row', alignItems: 'center', height: 48, borderRadius: 14, paddingHorizontal: 14,
          backgroundColor: C.card, ...SOFT }}>
          <Icon name="search" size={18} color={C.faint} style={{ marginRight: 10 }} />
          <TextInput value={text} onChangeText={setText} placeholder="Name, ID, parent phone or NIN" placeholderTextColor={C.faint}
            style={{ flex: 1, fontSize: 15.5, color: C.ink, fontFamily: F.regular, paddingVertical: 0 }} autoCorrect={false} returnKeyType="search" accessibilityLabel="Search students" />
          {text ? <Pressable onPress={() => setText('')} hitSlop={10} accessibilityLabel="Clear search"><Icon name="close-circle" size={18} color={C.faint} /></Pressable> : null}
        </View>
        <Pressable onPress={() => setFiltersOpen(true)} accessibilityLabel="Filters and sort"
          style={[{ width: 48, height: 48, borderRadius: 14, marginLeft: 8, alignItems: 'center', justifyContent: 'center', ...SOFT }, tone(!!(chips.length || sorted))]}>
          <Icon name="options-outline" size={22} color={chips.length || sorted ? '#fff' : C.ink} />
          {chips.length ? (
            <View style={{ position: 'absolute', top: -5, right: -5, minWidth: 20, height: 20, borderRadius: 10, backgroundColor: '#f59e0b',
              alignItems: 'center', justifyContent: 'center', paddingHorizontal: 4, borderWidth: 2, borderColor: C.bg }}>
              <Text style={{ color: '#fff', fontSize: 10.5, fontFamily: F.bold }}>{chips.length}</Text>
            </View>
          ) : null}
        </Pressable>
      </View>

      {classList.length ? (
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -16, marginTop: 12 }}
          contentContainerStyle={{ paddingHorizontal: 16, gap: 8 }} keyboardShouldPersistTaps="handled">
          {[{ id: '', name: 'All classes' }, ...classList].map((c: any) => {
            const on = String(query.class_id || '') === String(c.id);
            return (
              <Pressable key={String(c.id)} onPress={() => set({ class_id: on && c.id ? '' : String(c.id), arm_id: '' })} accessibilityRole="button"
                accessibilityState={{ selected: on }} style={{ height: 34, paddingHorizontal: 14, borderRadius: 999, justifyContent: 'center',
                  backgroundColor: on ? C.ink : C.card }}>
                <Text style={{ color: on ? C.bg : C.slate, fontFamily: on ? F.bold : F.medium, fontSize: 13 }}>{c.name}</Text>
              </Pressable>
            );
          })}
        </ScrollView>
      ) : null}

      {d ? (
        <View style={{ flexDirection: 'row', marginTop: 14, padding: 4, borderRadius: 14, backgroundColor: tbg('#e4e8f0') }} accessibilityRole="tablist">
          {([['', d.total, 'All'], ['Male', summary.male ?? '–', 'Boys'], ['Female', summary.female ?? '–', 'Girls']] as [string, any, string][]).map(([g, n, l]) => {
            const on = (query.gender || '') === g;
            return (
              <Pressable key={l} onPress={() => set({ gender: g })} accessibilityRole="tab" accessibilityState={{ selected: on }}
                accessibilityLabel={`${l}: ${n}`}
                style={{ flex: 1, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', height: 36, borderRadius: 10,
                  backgroundColor: on ? C.card : 'transparent', ...(on ? SOFT : null) }}>
                <Text style={{ color: on ? C.ink : C.muted, fontFamily: on ? F.bold : F.medium, fontSize: 13.5 }}>{l}</Text>
                <Text style={{ color: on ? C.brand : C.faint, fontFamily: F.bold, fontSize: 13.5, marginLeft: 6 }}>{n}</Text>
              </Pressable>
            );
          })}
        </View>
      ) : null}

      {chips.length || sorted ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: 10 }}>
          {chips.map((c) => <Chip key={c.k} text={c.label} tint="indigo" onClose={() => set({ [c.k]: '' } as any)} />)}
          {sorted ? <Chip text={sortLabel} icon="swap-vertical" tint="slate" onClose={() => set({ sort: 'surname', order: 'asc' })} /> : null}
          {chips.length > 1 ? <Chip text="Clear all" tint="rose" onPress={() => { setText(''); setQuery({ ...BLANK }); }} /> : null}
        </View>
      ) : null}
      {saved.length ? (
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginTop: chips.length ? 0 : 10 }}>
          {saved.map((f) => <Chip key={f.name} text={f.name} icon="bookmark" tint="violet"
            onPress={() => { setText(f.query.search || ''); setQuery({ ...BLANK, ...f.query }); }} />)}
        </View>
      ) : null}
      {msg ? <View style={{ marginTop: 10 }}><Banner tone={msg.tone} text={msg.text} onClose={() => setMsg(null)} /></View> : null}
      {error && d ? <View style={{ marginTop: 10 }}><Banner tone="error" text={error} /></View> : null}
      {d?.offline ? <View style={{ marginTop: 10 }}><Banner tone="info" text={`No connection: showing the list saved on this phone${d.at ? ' ' + savedAgo(d.at) : ''}. Changes need the internet.`} /></View> : null}
      {d ? (
        <View style={{ flexDirection: 'row', alignItems: 'center', marginTop: 18, marginBottom: 6, paddingHorizontal: 4 }}>
          <Text style={{ flex: 1, color: C.muted, fontFamily: F.medium, fontSize: 13 }} numberOfLines={1}>
            {(hasFilters ? `${d.total} matching · ` : '') + sortLabel}
          </Text>
          {selecting ? (
            <Pressable onPress={() => setSel((x) => {
              const n = new Set(x); const all = rows.every((r) => n.has(r.id));
              rows.forEach((r) => (all ? n.delete(r.id) : n.add(r.id))); return n;
            })} hitSlop={8}>
              <Text style={{ color: C.brand, fontFamily: F.bold }}>{rows.length && rows.every((r) => sel.has(r.id)) ? 'Unselect all' : `Select all ${rows.length}`}</Text>
            </Pressable>
          ) : canAdd ? (
            <Pressable onPress={() => navigation.push('StudentForm', { url: d.add_url })} hitSlop={8} accessibilityLabel="Add a student"
              style={{ flexDirection: 'row', alignItems: 'center' }}>
              <Icon name="person-add-outline" size={16} color={C.brand} />
              <Text style={{ color: C.brand, fontFamily: F.bold, marginLeft: 5 }}>Add</Text>
            </Pressable>
          ) : null}
        </View>
      ) : null}
    </View>
  );

  // A-Z: a letter header where the first letter changes, and a rail to jump.
  const nameCol = query.sort === 'first_name' ? 'first_name' : query.sort === 'surname' || !query.sort ? 'surname' : '';
  const letterOf = (st: any) => { const c = String(st?.[nameCol] || '').trim().charAt(0).toUpperCase(); return /[A-Z]/.test(c) ? c : '#'; };
  const rail = nameCol && letters ? Object.keys(letters).filter((k) => letters[k] > 0)
    .sort((a, b) => (a === '#' ? 1 : b === '#' ? -1 : a.localeCompare(b)) * (query.order === 'desc' ? -1 : 1)) : [];
  const showRail = rail.length >= 4 && (d?.total || 0) > 20 && !selecting;
  const [jumping, setJumping] = useState('');
  // the rail appears once the filters and tiles have scrolled away
  const headH = useRef(400);
  const [pastHead, setPastHead] = useState(false);
  // the rail shows from the start, just below the filters and tiles, and slides
  // up as they scroll away (no re-render per scroll: an Animated value)
  const scrollY = useRef(new Animated.Value(0)).current;
  const [headPx, setHeadPx] = useState(400);
  const [viewH, setViewH] = useState(0);
  // jump straight there (no animation): animating made the list crawl through every letter on the way
  const retries = useRef(0);
  const scrollTo = (i: number) => listRef.current?.scrollToIndex({ index: i, animated: false, viewPosition: 0 });
  // Scroll only once the list has the rows (scrolling past its end throws and blanks the screen).
  const pending = useRef<number | null>(null);
  useEffect(() => {
    const i = pending.current;
    if (i == null || i >= rows.length) return;
    pending.current = null; retries.current = 0;
    requestAnimationFrame(() => { try { scrollTo(i); } catch { /* list not ready */ } });
  }, [rows]); // eslint-disable-line react-hooks/exhaustive-deps
  const jump = async (L: string) => {
    if (jumping) return;                       // one jump at a time
    haptic.tap();
    let i = rows.findIndex((x) => letterOf(x) === L);
    if (i < 0 && d?.has_next && letters) {
      // fetch the rows up to where that letter starts (from the counts), plus a screenful
      let before = 0;
      for (const k of rail) { if (k === L) break; before += letters[k] || 0; }
      const need = Math.floor(before / PER_PAGE) + 1;      // whole pages, so "load more" carries on from there
      if (need > page) {
        setJumping(L);
        const q = query, from = rows.length;
        try {
          const r = await fetchRange(q, from, need * PER_PAGE, !!d?.offline);
          if (q !== qRef.current) return;                     // filters changed meanwhile
          let list: any[] = [];
          setRows((old) => {
            const seen = new Set(old.map((x) => x.id));
            list = [...old, ...r.students.filter((x: any) => !seen.has(x.id))];
            i = list.findIndex((x) => letterOf(x) === L);
            pending.current = i >= 0 ? i : null;
            return list;
          });
          setPage(need); setD((o: any) => ({ ...o, has_next: r.hasNext ?? o?.has_next }));
        } catch { /* stay put */ } finally { setJumping(''); }
        return;
      }
    }
    if (i >= 0) { retries.current = 0; try { scrollTo(i); } catch { /* list not ready */ } }
  };

  // Every row has a fixed height (from its data), so the list knows exactly where
  // each letter starts, even for rows it hasn't drawn yet: the A-Z jump lands right.
  const extraOf = (st: any) => [st.age != null ? `${st.age} yrs` : '', st.stream, st.religion].filter(Boolean).join('  ·  ');
  const layout = useMemo(() => {
    const len: number[] = [], off: number[] = [];
    let y = 0;
    rows.forEach((st: any, index: number) => {
      const first = index === 0 || letterOf(rows[index - 1]) !== letterOf(st);
      const last = index === rows.length - 1 || letterOf(rows[index + 1]) !== letterOf(st);
      const h = (nameCol && first ? (index === 0 ? HEAD0_H : HEAD_H) : 0) + (first && !nameCol && index === 0 ? 4 : 0)
        + (extraOf(st) ? ROW3_H : ROW2_H) + (last ? 0 : 1);
      off.push(y); len.push(h); y += h;
    });
    return { len, off };
  }, [rows, nameCol]); // eslint-disable-line react-hooks/exhaustive-deps

  // Rows sit in one rounded card per letter, divided by hairlines.
  const renderRow = ({ item: st, index }: any) => {
    const on = sel.has(st.id);
    const first = index === 0 || letterOf(rows[index - 1]) !== letterOf(st);
    const last = index === rows.length - 1 || letterOf(rows[index + 1]) !== letterOf(st);
    const head = nameCol && first ? letterOf(st) : '';
    const sub = [st.current_class || 'No class', st.student_id].filter(Boolean).join('  ·  ');
    const extra = extraOf(st);
    const R = 18;
    return (
      <View style={{ marginLeft: 16, marginRight: showRail ? 34 : 16 }}>
      {head ? (
        <View style={{ height: index === 0 ? HEAD0_H : HEAD_H, justifyContent: 'flex-end', paddingBottom: 6 }}>
          <Text style={{ marginLeft: 6, color: C.muted, fontFamily: F.bold, fontSize: 12.5, letterSpacing: 1 }} maxFontSizeMultiplier={1.2}
            accessibilityRole="header">{head}</Text>
        </View>
      ) : null}
      <View style={[{ backgroundColor: on ? C.soft : C.card, overflow: 'hidden' },
        first && { borderTopLeftRadius: R, borderTopRightRadius: R }, last && { borderBottomLeftRadius: R, borderBottomRightRadius: R },
        first && !nameCol && index === 0 && { marginTop: 4 }]}>
      <Pressable onPress={() => (selecting ? toggle(st.id) : navigation.push('Student', { id: st.id, name: st.name }))}
        onLongPress={() => { haptic.press(); setSelecting(true); toggle(st.id); }} delayLongPress={500}
        android_ripple={{ color: 'rgba(79,70,229,0.10)' }}
        accessibilityRole="button" accessibilityLabel={`${st.name}, ${st.current_class || 'not in a class'}`}
        style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingLeft: 14, paddingRight: 8, height: extra ? ROW3_H : ROW2_H },
          pressed && { backgroundColor: tbg('#f5f6fb') }]}>
        {selecting ? <Icon name={on ? 'checkmark-circle' : 'ellipse-outline'} size={24} color={on ? C.brand : C.faint} style={{ marginRight: 10 }} /> : null}
        <StudentPhoto id={st.id} photo={st.photo_url} name={st.name} gender={st.gender} size={44} />
        <View style={{ flex: 1, marginLeft: 12, minWidth: 0 }}>
          <View style={{ flexDirection: 'row', alignItems: 'center' }}>
            <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15.5, flexShrink: 1 }} numberOfLines={1} maxFontSizeMultiplier={1.2}>{st.name}</Text>
            {st.medical ? <Icon name="medkit" size={13} color={tfg('#e11d48')} style={{ marginLeft: 6 }} /> : null}
            {st.is_graduated ? <Icon name="school" size={13} color={C.violet} style={{ marginLeft: 6 }} /> : null}
          </View>
          <Text style={{ color: st.current_class ? C.muted : C.faint, fontSize: 13, marginTop: 2 }} numberOfLines={1} maxFontSizeMultiplier={1.2}>{sub}</Text>
          {extra ? <Text style={{ color: C.faint, fontSize: 12, marginTop: 1 }} numberOfLines={1} maxFontSizeMultiplier={1.2}>{extra}</Text> : null}
        </View>
        {!selecting && (canEdit || canDelete) ? (
          <Pressable onPress={() => setRowFor(st)} hitSlop={10} accessibilityLabel={`More for ${st.name}`}
            style={{ width: 36, height: 36, borderRadius: 18, alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="ellipsis-vertical" size={17} color={C.faint} />
          </Pressable>
        ) : !selecting ? <Icon name="chevron-forward" size={16} color={C.faint} style={{ marginRight: 6 }} /> : null}
      </Pressable>
      {!last ? <View style={{ height: 1, backgroundColor: C.line, marginLeft: selecting ? 104 : 70, opacity: 0.7 }} /> : null}
      </View>
      </View>
    );
  };

  useEffect(() => {
    navigation.setOptions({
      headerRight: () => d ? (
        <View style={{ marginRight: 12 }}>
          <ActionMenu title="Students" items={[
            canAdd && { icon: 'person-add-outline', label: 'Add a student', onPress: () => navigation.push('StudentForm', { url: d.add_url }) },
            { icon: 'checkbox-outline', label: 'Select students', onPress: () => setSelecting(true) },
            { heading: 'Import' },
            canAdd && d.import_url && { icon: 'clipboard-outline', label: 'Add students from a pasted list', onPress: () => navigation.push('StudentsPaste', { url: d.import_url, enrolment: d.enrolment }) },
            d.update_import_url && { icon: 'create-outline', label: 'Update students from a pasted list', onPress: () => navigation.push('StudentsUpdatePaste', { url: d.update_import_url, filters: d.filters }) },
            d.import_photos_url && { icon: 'images-outline', label: 'Import passport photos (.zip)', onPress: () => navigation.push('StudentsPhotos', { url: d.import_photos_url }) },
            { heading: 'Export' },
            d.export_url && { icon: 'download-outline', label: 'Export or print the list', onPress: () => navigation.push('StudentsExport', { url: d.export_url, applied: params(query, 1), total: d.total, ids: [], medical: d.can_medical }) },
            { heading: 'More' },
            canSss3 && d.waec_by_stream_url && { icon: 'flask-outline', label: 'Fill WAEC subjects from each stream', onPress: async () => {
              if (await confirm('Fill WAEC subjects', 'Give every SSS3 student without WAEC subjects the subjects of their stream?', 'Fill')) run(d.waec_by_stream_url, {}, 'WAEC subjects filled from stream.');
            } },
            hasFilters && { icon: 'bookmark-outline', label: 'Save these filters', onPress: () => setNaming('') },
            saved.length > 0 && { icon: 'trash-bin-outline', label: 'Forget saved filters', onPress: async () => { if (await confirm('Forget saved filters', 'Remove all your saved filter sets from this phone?', 'Remove')) storeSaved([]); } },
            d.trash_url && { icon: 'archive-outline', label: 'Deleted students (trash)', onPress: () => navigation.push('StudentsTrash', { url: d.trash_url }) },
          ]} />
        </View>
      ) : null,
    });
  }, [navigation, d, query, saved, hasFilters]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!d && loading) return <Loading page text="Loading students…" />;
  if (!d && error) return <View style={{ flex: 1, backgroundColor: C.bg, padding: 16 }}><ErrorBox message={error} onRetry={() => load(query, 1)} /></View>;

  return (
    <View style={{ flex: 1, backgroundColor: C.bg }} onLayout={(e) => setViewH(e.nativeEvent.layout.height)}>
      <FlatList ref={listRef} data={rows} keyExtractor={(x) => String(x.id)} renderItem={renderRow} ListHeaderComponent={header}
        getItemLayout={(_, i) => ({ length: layout.len[i] || ROW2_H, offset: headPx + (layout.off[i] || 0), index: i })}
        scrollEventThrottle={100}
        onScroll={(e) => { const y = e.nativeEvent.contentOffset.y; scrollY.setValue(y); const past = y > headH.current - 60; if (past !== pastHead) setPastHead(past); }}
        onScrollToIndexFailed={(info) => {
          // not laid out yet: land near it by the average row height, then settle exactly
          listRef.current?.scrollToOffset({ offset: headH.current + info.averageItemLength * info.index, animated: false });
          if (retries.current++ < 4) setTimeout(() => { try { if (info.index < rows.length) scrollTo(info.index); } catch { /* gave up */ } }, 50);
        }}
        keyboardShouldPersistTaps="handled" keyboardDismissMode="on-drag" contentContainerStyle={{ paddingBottom: selecting ? 120 : 100 }}
        refreshControl={<RefreshControl refreshing={loading && !!d} onRefresh={() => load(query, 1)} colors={[C.brand]} tintColor={C.brand} />}
        onEndReachedThreshold={0.4} onEndReached={() => { if (d?.has_next && !more && !loading && !jumping) load(query, page + 1); }}
        ListEmptyComponent={!loading ? (
          <View style={[s.card, { marginHorizontal: 16, alignItems: 'center', paddingVertical: 30 }]}>
            <Icon name={hasFilters ? 'search-outline' : 'people-outline'} size={34} color={C.faint} />
            <Text style={{ fontFamily: F.head, fontSize: 16, color: C.ink, marginTop: 10 }}>{hasFilters ? 'No student matches' : 'No students yet'}</Text>
            <Text style={{ color: C.muted, textAlign: 'center', marginTop: 4 }}>
              {hasFilters ? 'Try fewer filters or another spelling.' : canAdd ? 'Add your first student with the + button.' : 'Students you can see will show here.'}</Text>
            {hasFilters ? <Button kind="soft" title="Clear filters" style={{ marginTop: 14 }} onPress={() => { setText(''); setQuery({ ...BLANK }); }} /> : null}
          </View>
        ) : null}
        ListFooterComponent={more ? <ActivityIndicator color={C.brand} style={{ marginVertical: 16 }} />
          : d?.has_next ? <Text style={{ textAlign: 'center', color: C.muted, marginVertical: 12 }}>Scroll for more</Text>
          : rows.length > 8 ? <Text style={{ textAlign: 'center', color: C.faint, marginVertical: 12 }}>That's everyone · {d?.total}</Text> : null} />

      {selecting ? (
        <View style={{ position: 'absolute', left: 0, right: 0, bottom: 0, backgroundColor: tbg('#fff'), borderTopWidth: 1, borderTopColor: C.line,
          paddingHorizontal: 16, paddingTop: 10, paddingBottom: insets.bottom + 10, flexDirection: 'row', alignItems: 'center' }}>
          <Pressable onPress={endSelect} hitSlop={10} accessibilityLabel="Stop selecting" style={{ marginRight: 12 }}>
            <Icon name="close" size={24} color={C.slate} />
          </Pressable>
          <View style={{ flex: 1 }}>
            <Text style={{ fontFamily: F.bold, color: C.ink }}>{ids.length} selected</Text>
            <Text style={{ color: C.muted, fontSize: 12 }}>{ids.length ? 'Tap Actions to work on them' : 'Tap students to select them'}</Text>
          </View>
          <Button title="Actions" icon="flash-outline" disabled={!ids.length} onPress={() => setBulkOpen(true)} style={{ paddingHorizontal: 18 }} />
        </View>
      ) : null}

      {showRail && viewH ? (() => {
        const bottomPad = selecting ? 120 : 90;
        // Never over the filters: below them at first (sliding up as they scroll away).
        // Letters shrink to fit; if they still can't, every 2nd/3rd letter shows until scrolled.
        const start = pastHead ? 8 : headPx + 6;
        const room = viewH - bottomPad - start;
        const full = rail.length > 20 ? 17 : 21;
        let letters = rail;
        let itemH = Math.min(full, Math.floor((room - 14) / rail.length));
        if (itemH < 13) {
          const fit = Math.max(2, Math.floor((room - 14) / 13));
          const step = Math.ceil(rail.length / fit);
          letters = rail.filter((_, k) => k % step === 0);
          itemH = 13;
        }
        if (room < 60) return null;
        const railH = letters.length * itemH + 14;
        const top = pastHead ? 8 : scrollY.interpolate({ inputRange: [0, Math.max(1, start - 8)], outputRange: [start, 8], extrapolate: 'clamp' });
        return (
          <Animated.View pointerEvents="box-none" style={{ position: 'absolute', right: 2, top, height: railH }}>
            <View style={{ backgroundColor: C.card, borderRadius: 14, paddingVertical: 6, paddingHorizontal: 2, borderWidth: 1, borderColor: C.line, opacity: 0.94 }}>
              {letters.map((L) => (
                <Pressable key={L} onPress={() => jump(L)} hitSlop={{ left: 14, right: 6 }} accessibilityLabel={`Jump to ${L}`}
                  style={{ width: 22, height: itemH, alignItems: 'center', justifyContent: 'center' }}>
                  {jumping === L ? <ActivityIndicator size="small" color={C.brand} style={{ transform: [{ scale: 0.6 }] }} />
                    : <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: itemH < 15 ? 10 : 11 }} maxFontSizeMultiplier={1}>{L}</Text>}
                </Pressable>
              ))}
            </View>
          </Animated.View>
        );
      })() : null}

      <FilterSheet open={filtersOpen} onClose={() => setFiltersOpen(false)} filters={filters} query={query} canSss3={canSss3}
        onApply={(q) => { setQuery((old) => ({ ...old, ...q })); setFiltersOpen(false); }} />
      <BulkSheet open={bulkOpen} onClose={() => setBulkOpen(false)} d={d} ids={ids} canBulk={canBulk} canSss3={canSss3}
        canDelete={canDelete && !!d.can_admin} navigation={navigation} query={params(query, 1)}
        run={async (url, fields, ok) => { const done = await run(url, fields, ok); if (done) endSelect(); return done; }}
        notify={(tone, t) => setMsg({ tone, text: t })} />
      <Sheet open={!!rowFor} title={rowFor?.name || ''} onClose={() => setRowFor(null)}>
        {rowFor ? (
          <>
            <MenuRow icon="person-outline" label="Open profile" onPress={() => { setRowFor(null); navigation.push('Student', { id: rowFor.id, name: rowFor.name }); }} />
            {canEdit && rowFor.edit_url ? <MenuRow icon="create-outline" label="Edit details" onPress={() => { setRowFor(null); navigation.push('StudentForm', { url: rowFor.edit_url }); }} /> : null}
            <MenuRow icon="checkbox-outline" label="Select" onPress={() => { setSelecting(true); toggle(rowFor.id); setRowFor(null); }} />
            {canEdit && rowFor.graduate_url ? <MenuRow icon={rowFor.is_graduated ? 'arrow-undo-outline' : 'school-outline'}
              label={rowFor.is_graduated ? 'Undo graduation' : 'Mark as graduate'} onPress={async () => {
                const st = rowFor; setRowFor(null);
                if (await confirm(st.is_graduated ? 'Undo graduation' : 'Mark as graduate', `${st.is_graduated ? 'Undo graduation for' : 'Graduate'} ${st.name}?`)) run(st.graduate_url, {}, 'Updated graduation status.');
              }} /> : null}
            {canDelete && rowFor.delete_url ? <MenuRow icon="trash-outline" label="Delete" danger onPress={async () => {
              const st = rowFor; setRowFor(null);
              if (await confirm('Delete student', `Move ${st.name} to the trash? You can restore them later.`, 'Delete')) run(st.delete_url, {}, `${st.name} moved to the trash.`);
            }} /> : null}
          </>
        ) : null}
      </Sheet>
      <Sheet open={naming !== null} title="Save these filters" onClose={() => setNaming(null)}>
        <Field label="Name" value={naming || ''} onChangeText={setNaming} placeholder="e.g. SSS3 Science boarders" autoFocus />
        <Button title="Save" icon="bookmark" disabled={!(naming || '').trim()} onPress={() => { saveSet(naming || ''); setNaming(null); }} />
      </Sheet>
    </View>
  );
}

function Mini({ text, tone }: { text: string; tone?: 'f' | 'm' }) {
  const [bg, fg] = tone === 'f' ? ['#fce7f3', '#be185d'] : tone === 'm' ? ['#dbeafe', '#1d4ed8'] : ['#f1f5f9', '#475569'];
  return (
    <View style={{ backgroundColor: tbg(bg), borderRadius: 6, paddingHorizontal: 6, paddingVertical: 1.5, marginRight: 5, marginTop: 2 }}>
      <Text style={{ color: tfg(fg), fontSize: 11.5, fontWeight: '700' }}>{text}</Text>
    </View>
  );
}

export function MenuRow({ icon, label, sub, onPress, danger, right }:
  { icon: IconName; label: string; sub?: string; onPress: () => void; danger?: boolean; right?: React.ReactNode }) {
  return (
    <Pressable onPress={onPress} style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 13 }, pressed && { opacity: 0.6 }]}>
      <Icon name={icon} size={20} color={tfg(danger ? C.bad : C.brand)} style={{ marginRight: 14 }} />
      <View style={{ flex: 1 }}>
        <Text style={{ fontSize: 16, color: tfg(danger ? C.bad : C.ink) }}>{label}</Text>
        {sub ? <Text style={{ fontSize: 12.5, color: C.muted, marginTop: 1 }}>{sub}</Text> : null}
      </View>
      {right}
    </Pressable>
  );
}

/** Every filter the website has, plus the sort order. Changes apply together. */
function FilterSheet({ open, onClose, filters, query, canSss3, onApply }:
  { open: boolean; onClose: () => void; filters: any; query: Q; canSss3: boolean; onApply: (q: Partial<Q>) => void }) {
  const [f, setF] = useState<Partial<Q>>({});
  useEffect(() => { if (open) { const o: any = {}; FILTER_KEYS.forEach((k) => { o[k] = query[k]; }); o.sort = query.sort; o.order = query.order; setF(o); } }, [open]); // eslint-disable-line react-hooks/exhaustive-deps
  const put = (k: keyof Q, v: any) => setF((x) => ({ ...x, [k]: v == null ? '' : String(v) }));
  const profileOpts = (filters.profile || []).flatMap((g: any) => (g.options || []).map((o: any) => ({ value: o.value, label: o.label, sub: g.group })));
  const count = FILTER_KEYS.filter((k) => f[k]).length;
  return (
    <Sheet open={open} title="Filter and sort" onClose={onClose}>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Select style={{ flex: 1 }} label="Class" value={f.class_id || ''} blank="All classes" options={opts(filters.classes)} onChange={(v) => put('class_id', v)} />
        <Select style={{ flex: 1 }} label="Arm" value={f.arm_id || ''} blank="All arms" options={opts(filters.arms)} onChange={(v) => put('arm_id', v)} />
      </View>
      <Text style={s.label}>Gender</Text>
      <Seg value={f.gender || ''} onChange={(v) => put('gender', v)}
        options={[{ value: '', label: 'All' }, { value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} />
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Select style={{ flex: 1 }} label="Religion" value={f.religion || ''} blank="Any" options={opts(filters.religions)} onChange={(v) => put('religion', v)} />
        <Select style={{ flex: 1 }} label="Stream" value={f.stream || ''} blank="Any" options={opts(filters.streams)} onChange={(v) => put('stream', v)} />
      </View>
      <View style={{ flexDirection: 'row', gap: 8 }}>
        <Select style={{ flex: 1 }} label="House" value={f.house || ''} blank="Any" options={opts(filters.houses)} onChange={(v) => put('house', v)} />
        <Select style={{ flex: 1 }} label="Day / boarding" value={f.boarding || ''} blank="Any"
          options={[{ value: 'Day', label: 'Day' }, { value: 'Boarding', label: 'Boarding' }]} onChange={(v) => put('boarding', v)} />
      </View>
      <Select label="Profile" value={f.profile || ''} blank="Any profile" options={profileOpts} onChange={(v) => put('profile', v)} />
      {canSss3 ? <Select label="Offers WAEC subject (SSS3)" value={f.subject || ''} blank="Any subject" options={opts(filters.subjects)} onChange={(v) => put('subject', v)} /> : null}
      <Select label="Sort by" value={`${f.sort || 'surname'}|${f.order || 'asc'}`} options={SORTS.map(([v, l]) => ({ value: v, label: l }))}
        onChange={(v) => { const [so, or] = String(v).split('|'); setF((x) => ({ ...x, sort: so, order: or })); }} />
      <View style={{ flexDirection: 'row', gap: 10, marginTop: 6 }}>
        <Button kind="ghost" title="Reset" style={{ flex: 1 }} onPress={() => { const o: any = { sort: 'surname', order: 'asc' }; FILTER_KEYS.forEach((k) => { o[k] = ''; }); setF(o); }} />
        <Button title={count ? `Show results (${count})` : 'Show results'} style={{ flex: 2 }} onPress={() => onApply(f)} />
      </View>
    </Sheet>
  );
}

type BulkKind = '' | 'message' | 'gender' | 'religion' | 'stream' | 'house' | 'boarding' | 'aspiration' | 'subject';

/** What to do with the selected students. */
function BulkSheet({ open, onClose, d, ids, canBulk, canSss3, canDelete, navigation, query, run, notify }:
  { open: boolean; onClose: () => void; d: any; ids: number[]; canBulk: boolean; canSss3: boolean; canDelete: boolean; navigation: any;
    query: Record<string, any>; run: (url: string, f: Record<string, any>, ok: string) => Promise<boolean>; notify: (tone: any, t: string) => void }) {
  const [kind, setKind] = useState<BulkKind>('');
  const [v, setV] = useState<any>({});
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState('');
  const [lists, setLists] = useState<any>(null);
  useEffect(() => { if (!open) { setKind(''); setV({}); setErr(''); } }, [open]);
  useEffect(() => {
    if (kind === 'aspiration' && !lists && d?.aspiration_lists_url) api.site(d.aspiration_lists_url).then(setLists).catch(() => setLists({ universities: [], courses: [] }));
  }, [kind]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!d) return null;
  const n = ids.length;
  const who = `${n} student${n === 1 ? '' : 's'}`;
  const go = async (url: string, fields: Record<string, any>, ok: string) => {
    setBusy(true); setErr('');
    const done = await run(url, { ...fields, student_ids: ids }, ok);
    setBusy(false);
    if (done) onClose();
  };
  const filters = d.filters || {};
  const title = { '': `${who} selected`, message: `Message parents of ${who}`, gender: 'Set gender', religion: 'Set religion', stream: 'Set stream',
    house: 'Set house', boarding: 'Day or boarding', aspiration: 'Target university and course', subject: 'Add a WAEC subject' }[kind];
  const back = <Button kind="ghost" title="Back" style={{ flex: 1 }} onPress={() => { setKind(''); setV({}); setErr(''); }} />;
  return (
    <Sheet open={open} title={title} onClose={onClose}>
      {err ? <Banner tone="error" text={err} /> : null}
      {kind === '' ? (
        <>
          <Text style={[s.section, { marginBottom: 2 }]}>Share and print</Text>
          {d.bulk_message_url ? <MenuRow icon="chatbubbles-outline" label="Message their parents" sub="Drafts an SMS, WhatsApp or email to review" onPress={() => setKind('message')} /> : null}
          {d.bulk_id_cards_url ? <MenuRow icon="card-outline" label="ID cards (PDF)" sub="Six cards to a page, fronts then backs" onPress={async () => {
            setBusy(true); const r = await downloadPost(d.bulk_id_cards_url, { student_ids: ids }, 'ID cards'); setBusy(false);
            if (!r.ok) setErr(r.error || 'Could not build the ID cards.'); else onClose();
          }} right={busy ? <ActivityIndicator color={C.brand} /> : null} /> : null}
          {d.export_url ? <MenuRow icon="download-outline" label="Export or print these" onPress={() => { onClose(); navigation.push('StudentsExport', { url: d.export_url, applied: query, total: d.total, ids, medical: d.can_medical }); }} /> : null}
          {canBulk || canSss3 ? <Text style={[s.section, { marginTop: 14, marginBottom: 2 }]}>Change for all selected</Text> : null}
          {canBulk ? (
            <>
              <MenuRow icon="male-female-outline" label="Gender" onPress={() => setKind('gender')} />
              {d.bulk_religion_url ? <MenuRow icon="heart-outline" label="Religion" onPress={() => setKind('religion')} /> : null}
              <MenuRow icon="git-branch-outline" label="Stream" sub="Also fills WAEC subjects where empty" onPress={() => setKind('stream')} />
              <MenuRow icon="flag-outline" label="House" onPress={() => setKind('house')} />
              <MenuRow icon="bed-outline" label="Day or boarding" onPress={() => setKind('boarding')} />
              {d.bulk_aspiration_url ? <MenuRow icon="school-outline" label="Target university and course" onPress={() => setKind('aspiration')} /> : null}
            </>
          ) : null}
          {canSss3 ? <MenuRow icon="book-outline" label="Add a WAEC subject (SSS3)" onPress={() => setKind('subject')} /> : null}
          {canDelete ? (
            <>
              <Text style={[s.section, { marginTop: 14, marginBottom: 2 }]}>Remove</Text>
              <MenuRow icon="trash-outline" danger label={`Delete ${who}`} sub="They go to the trash and can be restored" onPress={async () => {
                if (await confirm('Delete students', `Move ${who} to the trash?`, 'Delete')) go(d.bulk_delete_url, {}, 'Deleted the selected students.');
              }} />
            </>
          ) : null}
        </>
      ) : kind === 'message' ? (
        <>
          <Text style={{ color: C.muted, marginBottom: 12, lineHeight: 20 }}>
            This drafts a message in Communication. You'll check who gets it, then send. Use {'{parent}'}, {'{student}'} and {'{school}'} to personalise it.</Text>
          <Field label="Title (optional)" value={v.title || ''} onChangeText={(t) => setV({ ...v, title: t })} placeholder="e.g. PTA meeting" maxLength={120} />
          <Text style={s.label}>Send by</Text>
          <Seg value={v.channel || 'SMS'} onChange={(c) => setV({ ...v, channel: c })}
            options={[{ value: 'SMS', label: 'SMS' }, { value: 'WhatsApp', label: 'WhatsApp' }, { value: 'Email', label: 'Email' }]} />
          <Text style={s.label}>Message</Text>
          <TextInput multiline value={v.body || ''} onChangeText={(t) => setV({ ...v, body: t })} placeholder="Dear {parent}, …" placeholderTextColor={C.faint}
            style={[s.inputWrap, { minHeight: 120, textAlignVertical: 'top', paddingTop: 12, fontSize: 15.5, color: C.ink, marginBottom: 6 }]} />
          <Text style={{ color: C.faint, fontSize: 12, marginBottom: 12 }}>{(v.body || '').length} characters{(v.channel || 'SMS') === 'SMS' ? ` · about ${Math.max(1, Math.ceil((v.body || '').length / 160))} SMS page(s)` : ''}</Text>
          <View style={{ flexDirection: 'row', gap: 10 }}>
            {back}
            <Button title="Draft message" icon="paper-plane" busy={busy} disabled={!(v.body || '').trim()} style={{ flex: 2 }} onPress={async () => {
              setBusy(true); setErr('');
              const r = await act(d.bulk_message_url, { title: v.title || '', channel: v.channel || 'SMS', body: v.body, student_ids: ids });
              setBusy(false);
              if (!r.ok || r.error) { setErr(r.error || 'Could not draft the message.'); return; }
              onClose(); notify('success', r.info || 'Message drafted.');
              if (r.review_url) openUrl(navigation, r.review_url, 'Message to parents');
            }} />
          </View>
        </>
      ) : kind === 'aspiration' ? (
        <>
          {!lists ? <Loading text="Loading universities…" /> : (
            <>
              <Select label="Target university" value={v.uni || ''} blank="Leave as it is" options={opts(lists.universities)} onChange={(x) => setV({ ...v, uni: x })} />
              <Select label="Target course" value={v.course || ''} blank="Leave as it is" options={opts(lists.courses)} onChange={(x) => setV({ ...v, course: x })} />
              <Text style={{ color: C.muted, fontSize: 13, marginBottom: 12 }}>A course also fills their JAMB target and subject requirements.</Text>
            </>
          )}
          <View style={{ flexDirection: 'row', gap: 10 }}>
            {back}
            <Button title={`Assign to ${n}`} busy={busy} disabled={!v.uni && !v.course} style={{ flex: 2 }}
              onPress={() => go(d.bulk_aspiration_url, { target_university_id: v.uni || '', target_course_id: v.course || '' }, 'Aspiration assigned.')} />
          </View>
        </>
      ) : (
        <>
          {kind === 'gender' ? <ChoiceChips items={[{ value: 'Male', label: 'Male' }, { value: 'Female', label: 'Female' }]} value={v.x || ''} onChange={(x) => setV({ x })} /> : null}
          {kind === 'religion' ? <ChoiceChips items={[...opts(filters.religions), { value: '__clear__', label: 'Clear religion' }]} value={v.x || ''} onChange={(x) => setV({ x })} /> : null}
          {kind === 'stream' ? <ChoiceChips items={opts(filters.streams)} value={v.x || ''} onChange={(x) => setV({ x })} /> : null}
          {kind === 'boarding' ? <ChoiceChips items={[{ value: 'Day', label: 'Day' }, { value: 'Boarding', label: 'Boarding' }]} value={v.x || ''} onChange={(x) => setV({ x })} /> : null}
          {kind === 'subject' ? <Select label="WAEC subject" value={v.x || ''} options={opts(filters.subjects)} onChange={(x) => setV({ x })} /> : null}
          {kind === 'house' ? (
            <>
              {(filters.houses || []).length ? <ChoiceChips items={opts(filters.houses)} value={v.x || ''} onChange={(x) => setV({ x })} /> : null}
              <Field label={(filters.houses || []).length ? 'Or type a house' : 'House'} value={v.x || ''} onChangeText={(x) => setV({ x })} maxLength={40} placeholder="e.g. Blue House" />
            </>
          ) : null}
          {kind === 'subject' ? <Text style={{ color: C.muted, fontSize: 13, marginBottom: 12 }}>Only SSS3 students in the selection get it.</Text> : null}
          <View style={{ flexDirection: 'row', gap: 10, marginTop: 4 }}>
            {back}
            <Button title={`Apply to ${n}`} busy={busy} disabled={!String(v.x || '').trim()} style={{ flex: 2 }} onPress={() => {
              const x = String(v.x).trim();
              if (kind === 'gender') go(d.bulk_gender_url, { gender: x }, 'Gender updated.');
              if (kind === 'religion') go(d.bulk_religion_url, { religion: x }, x === '__clear__' ? 'Religion cleared.' : 'Religion updated.');
              if (kind === 'stream') go(d.bulk_stream_url, { stream: x }, 'Stream updated.');
              if (kind === 'house') go(d.bulk_house_url, { house: x }, 'House updated.');
              if (kind === 'boarding') go(d.bulk_boarding_url, { boarding: x }, 'Boarding status updated.');
              if (kind === 'subject') go(d.bulk_subject_url, { subject: x }, 'Subject added.');
            }} />
          </View>
        </>
      )}
    </Sheet>
  );
}
