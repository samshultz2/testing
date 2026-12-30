// One area of the Menu (e.g. Fees & Finance): its pages in groups, each with a
// ☆ to pin it to the top of the Menu. Finance also shows this term's totals.
import React from 'react';
import { Pressable, View } from 'react-native';
import { api } from '../api';
import { useLoad } from '../useLoad';
import { useKeptLoad } from '../offline/kept';
import { C, Card, Empty, ErrorBox, F, Icon, IconBox, Loading, naira, nairaShort, Screen, Text } from '../ui';
import { haptic } from '../native';
import { togglePin } from '../menuAreas';
import { openItem, useMenu, useMenuPrefs } from './MenuScreen';

export default function AreaScreen({ navigation, route }: any) {
  const { menu, areas } = useMenu();
  const { pins } = useMenuPrefs();
  const area = areas.find((a) => a.id === route.params?.id);
  if (menu.loading && !menu.data) return <Loading page />;
  if (menu.error && !menu.data) return <Screen><ErrorBox message={menu.error} onRetry={menu.reload} /></Screen>;
  if (!area) return <Screen><Empty icon="lock-closed" text="This area isn't available on your account." /></Screen>;
  return (
    <Screen refreshing={menu.loading} onRefresh={menu.reload}>
      <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 16 }}>
        <IconBox name={area.icon} tint={area.tint} size={52} />
        <View style={{ flex: 1, marginLeft: 14 }}>
          <Text style={{ color: C.ink, fontSize: 14.5 }}>{area.blurb}</Text>
          <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 2 }}>{area.count} page{area.count === 1 ? '' : 's'} · tap ☆ to pin</Text>
        </View>
      </View>
      {area.id === 'finance' && area.sections.some((s) => s.items.some((i) => i.key === 'fin_home')) ? <FinanceTotals /> : null}
      {area.sections.map((s) => (
        <View key={s.title} style={{ marginBottom: 8 }}>
          {area.sections.length > 1 ? (
            <Text style={{ fontFamily: F.headSemi, color: C.ink, fontSize: 16, marginBottom: 8, marginLeft: 2 }}>{s.title}</Text>
          ) : null}
          <Card style={{ paddingVertical: 2 }}>
            {s.items.map((i, n) => {
              const on = pins.includes(i.key);
              return (
                <View key={i.key} style={{ flexDirection: 'row', alignItems: 'center', borderTopWidth: n ? 1 : 0, borderTopColor: C.line }}>
                  <Pressable onPress={() => openItem(navigation, i)} accessibilityRole="button" accessibilityLabel={i.title}
                    style={({ pressed }) => [{ flex: 1, flexDirection: 'row', alignItems: 'center', paddingVertical: 12 }, pressed ? { opacity: 0.6 } : null]}>
                    <IconBox name={i.icon} tint={area.tint} size={40} />
                    <View style={{ flex: 1, marginLeft: 12 }}>
                      <Text style={{ fontFamily: F.semi, color: C.ink, fontSize: 15 }} numberOfLines={1}>{i.title}</Text>
                      {i.sub ? <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={2}>{i.sub}</Text> : null}
                    </View>
                  </Pressable>
                  <Pressable onPress={() => { haptic.tap(); togglePin(i.key); }} hitSlop={8} style={{ padding: 8 }}
                    accessibilityRole="button" accessibilityState={{ selected: on }} accessibilityLabel={on ? `Unpin ${i.title}` : `Pin ${i.title}`}>
                    <Icon name={on ? 'star' : 'star-outline'} size={22} color={on ? '#f59e0b' : C.faint} />
                  </Pressable>
                </View>
              );
            })}
          </Card>
        </View>
      ))}
    </Screen>
  );
}

/** This term's money in three short figures; tap one for the exact amount. */
function FinanceTotals() {
  const d = useKeptLoad<any>('finance_area', () => api.web('finance').catch(() => null), []);
  const [exact, setExact] = React.useState(false);
  const f: any = d.data;
  if (!f) return null;
  const money = exact ? naira : nairaShort;
  const items: [string, string, string][] = [
    ['Collected', money(Number(f.collected || 0)), C.good],
    ['Outstanding', money(Number(f.outstanding || 0)), C.warn],
    ['Owing', String(f.defaulter_count ?? 0), C.brand],
  ];
  return (
    <Pressable onPress={() => { haptic.tap(); setExact((x) => !x); }} accessibilityLabel="Tap for exact amounts">
      <Card style={{ flexDirection: 'row', marginBottom: 16 }}>
        {items.map(([label, v, color], n) => (
          <View key={label} style={{ flex: 1, paddingHorizontal: 6, borderLeftWidth: n ? 1 : 0, borderLeftColor: C.line }}>
            <Text style={{ color: C.muted, fontSize: 12 }}>{label}</Text>
            <Text style={{ fontFamily: F.head, fontSize: 18, color, marginTop: 2 }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.5}>{v}</Text>
          </View>
        ))}
      </Card>
    </Pressable>
  );
}
