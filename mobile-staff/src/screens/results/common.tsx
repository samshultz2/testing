import React from 'react';
import { Pressable, ScrollView } from 'react-native';
import { C, F, Icon, IconName, Text } from '../../ui';

const FLOW: { key: string; label: string; icon: IconName; screen: string }[] = [
  { key: 'workflow', label: 'Overview', icon: 'list', screen: 'ResultsWorkflow' },
  { key: 'scores', label: 'Scores', icon: 'create', screen: 'Scores' },
  { key: 'broadsheet', label: 'Broadsheet', icon: 'grid', screen: 'Broadsheet' },
  { key: 'comments', label: 'Comments', icon: 'chatbox-ellipses', screen: 'ReportComments' },
  { key: 'affective', label: 'Behaviour', icon: 'star-half', screen: 'Behaviour' },
];

/** The results steps bar shared by every results screen. */
export function Flow({ d, current, navigation }: { d: any; current: string; navigation: any }) {
  const f = (d.nav && d.nav.flow) || {};
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginBottom: 14 }} contentContainerStyle={{ gap: 8 }}>
      {FLOW.map((s) => {
        const on = s.key === current;
        return (
          <Pressable key={s.key} accessibilityRole="tab" accessibilityState={{ selected: on }}
            onPress={() => { if (!on) navigation.replace(s.screen, { url: f[s.key] }); }}
            style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 14, paddingVertical: 9, borderRadius: 999,
              backgroundColor: on ? C.ink : C.card }}>
            <Icon name={s.icon} size={15} color={on ? C.bg : C.muted} style={{ marginRight: 6 }} />
            <Text style={{ fontFamily: on ? F.bold : F.medium, color: on ? C.bg : C.slate, fontSize: 14 }}>{s.label}</Text>
          </Pressable>
        );
      })}
    </ScrollView>
  );
}

/** "SSS3 Rose · First Term" */
export function subLine(d: any) {
  const term = ((d.terms || []).find((t: any) => String(t.id) === String(d.term_id)) || {}).full_name || d.term_label || '';
  const cls = d.selected_label || d.selected_assignment || ((d.assignments || []).find((a: any) => String(a.id) === String(d.assignment_id)) || {}).display_name;
  return cls ? `${cls} · ${term}` : term;
}

export const ordinal = (n: number) => {
  const s = ['th', 'st', 'nd', 'rd'], v = n % 100;
  return n + (s[(v - 20) % 10] || s[v] || s[0]);
};
