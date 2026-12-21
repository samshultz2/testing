// The branch the app is showing, under the Home header. Central staff tap it to
// switch branch (or all branches), as with the website's branch menu; branch
// staff just see their branch's name. Hidden when the school has one branch.
import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { getViewBranch, setViewBranch } from '../api';
import { useAuth } from '../auth';
import { Sheet } from '../kit';
import { C, F, Icon, Text } from '../ui';
import { tbg } from '../theme';
import { haptic } from '../native';

export default function BranchSwitcher({ navigation, compact }: { navigation: any; compact?: boolean }) {
  const { user, refresh } = useAuth();
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const b = user?.branches;
  if (!b) return null;
  if (!b.central) {
    if (!b.own) return null;
    if (compact) return <Text style={{ color: C.muted, fontSize: 12.5, marginTop: 1 }} numberOfLines={1}>{b.own}</Text>;
    return (
      <View style={chip(false)}>
        <Icon name="git-branch-outline" size={15} color={C.brand} style={{ marginRight: 6 }} />
        <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 13 }} numberOfLines={1}>{b.own}</Text>
      </View>
    );
  }
  if (!b.list.length) return null;
  const cur = b.list.find((x) => String(x.id) === getViewBranch());
  const pick = async (id: number | null) => {
    setOpen(false);
    if (String(id ?? '') === getViewBranch()) return;
    haptic.success();
    setBusy(true);
    await setViewBranch(id);
    try { await refresh(); } catch { /* the next screen load retries */ }
    setBusy(false);
    // Every screen reloads for the new branch.
    navigation.reset({ index: 0, routes: [{ name: 'Main' }] });
  };
  const Option = ({ id, name, sub }: { id: number | null; name: string; sub?: string }) => {
    const on = (id === null && !cur) || (cur && cur.id === id);
    return (
      <Pressable onPress={() => pick(id)} accessibilityRole="button" accessibilityState={{ selected: !!on }}
        style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', paddingVertical: 14, borderTopWidth: 1, borderTopColor: C.line },
          pressed ? { opacity: 0.6 } : null]}>
        <Icon name={id === null ? 'apps-outline' : 'git-branch-outline'} size={20} color={on ? C.brand : C.faint} style={{ marginRight: 12 }} />
        <View style={{ flex: 1 }}>
          <Text style={{ color: on ? C.brand : C.ink, fontFamily: F.semi, fontSize: 15.5 }}>{name}</Text>
          {sub ? <Text style={{ color: C.muted, fontSize: 12.5 }}>{sub}</Text> : null}
        </View>
        {on ? <Icon name="checkmark-circle" size={22} color={C.brand} /> : null}
      </Pressable>
    );
  };
  return (
    <>
      {compact ? (
        <Pressable onPress={() => { haptic.tap(); setOpen(true); }} disabled={busy} hitSlop={8}
          style={({ pressed }) => [{ flexDirection: 'row', alignItems: 'center', alignSelf: 'flex-start', marginTop: 1 }, pressed ? { opacity: 0.6 } : null]}
          accessibilityRole="button" accessibilityLabel={`Showing ${cur ? cur.name : 'all branches'}. Switch branch`}>
          <Text style={{ color: C.muted, fontSize: 12.5, flexShrink: 1 }} numberOfLines={1}>{busy ? 'Switching…' : cur ? cur.name : 'All branches'}</Text>
          <Icon name="chevron-down" size={13} color={C.muted} style={{ marginLeft: 3 }} />
        </Pressable>
      ) : (
      <Pressable onPress={() => { haptic.tap(); setOpen(true); }} disabled={busy} style={({ pressed }) => [chip(true), pressed ? { opacity: 0.7 } : null]}
        accessibilityRole="button" accessibilityLabel={`Showing ${cur ? cur.name : 'all branches'}. Switch branch`}>
        <Icon name="git-branch-outline" size={15} color={C.brand} style={{ marginRight: 6 }} />
        <Text style={{ color: C.muted, fontSize: 13 }}>Showing </Text>
        <Text style={{ color: C.ink, fontFamily: F.semi, fontSize: 13, flexShrink: 1 }} numberOfLines={1}>{busy ? 'Switching…' : cur ? cur.name : 'All branches'}</Text>
        <Icon name="chevron-down" size={15} color={C.muted} style={{ marginLeft: 4 }} />
      </Pressable>
      )}
      <Sheet open={open} title="Switch branch" onClose={() => setOpen(false)}>
        <Text style={{ color: C.muted, fontSize: 13, marginBottom: 8 }}>Everything in the app (students, fees, results, staff…) follows the branch you pick.</Text>
        <Option id={null} name="All branches" sub="Every branch together" />
        {b.list.map((x) => <Option key={x.id} id={x.id} name={x.name} sub={x.code || undefined} />)}
      </Sheet>
    </>
  );
}

const chip = (tap: boolean) => ({
  flexDirection: 'row' as const, alignItems: 'center' as const, alignSelf: 'flex-start' as const, maxWidth: '100%' as const,
  backgroundColor: tbg('#fff'), borderWidth: 1, borderColor: C.line, borderRadius: 999,
  paddingHorizontal: 12, paddingVertical: 7, marginTop: -8, marginBottom: 14, opacity: tap ? 1 : 0.95,
});
