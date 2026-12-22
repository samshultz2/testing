// The Menu tab: search, pinned pages, recent pages, then a grid of areas.
// Each area opens its own page (AreaScreen). The server decides what is
// listed from the person's website permissions; the app only regroups it.
import React, { useEffect, useMemo, useState } from 'react';
import { Pressable, ScrollView, View } from 'react-native';
import { api } from '../api';
import { useAuth } from '../auth';
import { useLoad } from '../useLoad';
import { openUrl } from '../site';
import { C, Card, Empty, ErrorBox, F, Icon, IconBox, Loading, Screen, Text } from '../ui';
import { DARK, tbg } from '../theme';

/** Borderless surfaces with a soft lift (a thin line in dark mode instead). */
const LIFT = DARK ? { borderWidth: 1, borderColor: C.line } : { shadowColor: '#1e1b4b', shadowOpacity: 0.06, shadowRadius: 12, shadowOffset: { width: 0, height: 4 }, elevation: 1 };
import { haptic } from '../native';
import { scanAnything } from '../scanActions';
import { addRecent, ago, BuiltArea, buildAreas, findItem, getMenuPrefs, MenuData, onMenuPrefs, togglePin } from '../menuAreas';
import { useKeptLoad } from '../offline/kept';

const FEE_URL = /\/(finance|fees?|payments?|bursary|billing)(\/|\?|$)/i;
/** The menu without fee and payment pages. */
export function noFees(m: MenuData): MenuData {
  return { ...m, sections: (m.sections || []).map((x) => ({ ...x, items: x.items.filter((i) => !FEE_URL.test(i.url) && !/^fin_/.test(i.key)) }))
    .filter((x) => x.items.length) };
}

export function useMenu() {
  const menu = useKeptLoad<MenuData>('menu', () => api.get<MenuData>('/staff/menu'), []);
  const { user } = useAuth();
  // Teachers (who are not also admins) see no fee pages.
  const teacherOnly = !!user?.is_teacher && !user?.is_admin;
  const data = useMemo(() => (teacherOnly && menu.data ? noFees(menu.data) : menu.data), [menu.data, teacherOnly]);
  const areas = useMemo(() => buildAreas(data), [data]);
  return { menu, areas };
}

export function useMenuPrefs() {
  const [p, setP] = useState<{ pins: string[]; recents: { key: string; at: number }[] }>({ pins: [], recents: [] });
  useEffect(() => {
    let live = true;
    const read = () => getMenuPrefs().then((x) => { if (live) setP(x); });
    read();
    const off = onMenuPrefs(read);
    return () => { live = false; off(); };
  }, []);
  return p;
}

/** Open a menu page and remember it under "Recent". */
export function openItem(navigation: any, i: { key: string; url: string; title: string }) {
  haptic.tap();
  addRecent(i.key);
  openUrl(navigation, i.url, i.title);
}

export default function MenuScreen({ navigation }: any) {
  const { menu, areas } = useMenu();
  const { pins, recents } = useMenuPrefs();
  const [edit, setEdit] = useState(false);
  if (menu.loading && !menu.data) return <Loading page />;
  if (menu.error && !menu.data) return <Screen top><ErrorBox message={menu.error} onRetry={menu.reload} /></Screen>;
  const pinned = pins.map((k) => findItem(areas, k)).filter(Boolean) as NonNullable<ReturnType<typeof findItem>>[];
  const recent = recents.map((r) => ({ r, f: findItem(areas, r.key) })).filter((x) => x.f).slice(0, 4);
  return (
    <Screen top refreshing={menu.loading} onRefresh={menu.reload}>
      <Text style={{ fontFamily: F.head, fontSize: 30, color: C.ink, letterSpacing: -0.8 }}>Menu</Text>
      <Text style={{ color: C.muted, marginTop: 2, marginBottom: 16, fontSize: 14 }}>{(menu.data as any)?._kept
        ? 'No connection: Students, registers and scores work offline; most other pages need the internet.'
        : 'Everything your account can use'}</Text>

      <View style={{ flexDirection: 'row', alignItems: 'center', borderRadius: 16,
        backgroundColor: C.card, paddingHorizontal: 14, marginBottom: 20, ...LIFT }}>
        <Pressable onPress={() => navigation.navigate('Search')} style={{ flex: 1, flexDirection: 'row', alignItems: 'center', paddingVertical: 13 }}
          accessibilityRole="search" accessibilityLabel="Search pages, students and staff">
          <Icon name="search" size={18} color={C.faint} style={{ marginRight: 10 }} />
          <Text style={{ color: C.faint, fontSize: 15 }} numberOfLines={1}>Search pages, students, staff…</Text>
        </Pressable>
        <Pressable onPress={() => scanAnything(navigation)} hitSlop={10} accessibilityLabel="Scan a code"
          style={{ width: 34, height: 34, borderRadius: 11, backgroundColor: C.soft, alignItems: 'center', justifyContent: 'center' }}>
          <Icon name="scan" size={18} color={C.brand} />
        </Pressable>
      </View>

      <Head title="Pinned" action={pinned.length ? (edit ? 'Done' : 'Edit') : undefined} onAction={() => setEdit((e) => !e)} />
      {pinned.length ? (
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginHorizontal: -4, marginBottom: 18 }} contentContainerStyle={{ paddingHorizontal: 4, paddingVertical: 6 }}>
          {pinned.map(({ item, area }) => (
            <Pressable key={item.key} onPress={() => (edit ? togglePin(item.key) : openItem(navigation, item))}
              accessibilityLabel={edit ? `Unpin ${item.title}` : item.title}
              style={({ pressed }) => [{ width: 108, marginRight: 10, padding: 13, borderRadius: 20, backgroundColor: C.card, ...LIFT },
                pressed ? { opacity: 0.7 } : null]}>
              <IconBox name={item.icon} tint={area.tint} size={36} />
              <Text style={{ fontFamily: F.semi, fontSize: 13, color: C.ink, marginTop: 8 }} numberOfLines={2}>{item.title}</Text>
              {edit ? (
                <View style={{ position: 'absolute', top: 6, right: 6 }}>
                  <Icon name="close-circle" size={20} color={C.bad} />
                </View>
              ) : null}
            </Pressable>
          ))}
        </ScrollView>
      ) : (
        <Card style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 18 }}>
          <Icon name="star-outline" size={20} color="#f59e0b" style={{ marginRight: 10 }} />
          <Text style={{ color: C.muted, flex: 1, fontSize: 13.5 }}>Tap ☆ next to any page in an area to pin it here.</Text>
        </Card>
      )}

      {recent.length ? (
        <>
          <Head title="Recent" />
          <Card style={{ paddingVertical: 4, marginBottom: 18 }}>
            {recent.map(({ r, f }, n) => (
              <Pressable key={r.key} onPress={() => openItem(navigation, f!.item)}
                style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 11,
                  borderTopWidth: n ? 1 : 0, borderTopColor: C.line }, pressed ? { opacity: 0.6 } : null]}>
                <Icon name="time-outline" size={18} color={C.faint} style={{ marginRight: 12 }} />
                <View style={{ flex: 1 }}>
                  <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 14.5 }} numberOfLines={1}>{f!.item.title}</Text>
                  <Text style={{ color: C.muted, fontSize: 12.5 }} numberOfLines={1}>{f!.area.title} · {ago(r.at)}</Text>
                </View>
                <Icon name="chevron-forward" size={16} color={C.faint} />
              </Pressable>
            ))}
          </Card>
        </>
      ) : null}

      <Head title="Areas" />
      <AreaGrid areas={areas} onOpen={(a) => { haptic.tap(); navigation.navigate('Area', { id: a.id, title: a.title }); }} />
      {!areas.length ? <Empty icon="lock-closed" text="Your account has no extra areas turned on. Ask your administrator for access." /> : null}
    </Screen>
  );
}

function Head({ title, action, onAction }: { title: string; action?: string; onAction?: () => void }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 10, marginLeft: 2 }}>
      <Text style={{ flex: 1, fontFamily: F.headSemi, color: C.ink, fontSize: 17, letterSpacing: -0.2 }}>{title}</Text>
      {action ? (
        <Pressable onPress={onAction} hitSlop={10} style={{ backgroundColor: C.soft, paddingHorizontal: 12, paddingVertical: 5, borderRadius: 99 }}>
          <Text style={{ color: C.brand, fontFamily: F.bold, fontSize: 13 }}>{action}</Text>
        </Pressable>
      ) : null}
    </View>
  );
}

function AreaGrid({ areas, onOpen }: { areas: BuiltArea[]; onOpen: (a: BuiltArea) => void }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginHorizontal: -6 }}>
      {areas.map((a) => (
        <View key={a.id} style={{ width: '33.333%', padding: 6 }}>
          <Pressable onPress={() => onOpen(a)} accessibilityRole="button" accessibilityLabel={`${a.title}, ${a.count} pages`}
            style={({ pressed }) => [{ backgroundColor: C.card, borderRadius: 22, paddingVertical: 16,
              paddingHorizontal: 8, alignItems: 'center', minHeight: 120, ...LIFT }, pressed ? { opacity: 0.75, transform: [{ scale: 0.97 }] } : null]}>
            <IconBox name={a.icon} tint={a.tint} size={46} />
            <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 13, marginTop: 9, textAlign: 'center' }} numberOfLines={2}>{a.title}</Text>
            <Text style={{ color: C.faint, fontSize: 11.5, marginTop: 2 }}>{a.count} page{a.count === 1 ? '' : 's'}</Text>
          </Pressable>
        </View>
      ))}
    </View>
  );
}
