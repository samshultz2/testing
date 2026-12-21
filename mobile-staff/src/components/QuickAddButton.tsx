// The raised + in the middle of the tab bar: one tap opens the things people
// start most (take a register, enter scores, record a payment, add a student…),
// each shown only when this account may do it.
import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useNavigation } from '@react-navigation/native';
import { useAuth } from '../auth';
import { Sheet } from '../kit';
import { C, F, Icon, IconName, Text, TINT, Tint } from '../ui';
import { tbg, tfg } from '../theme';
import { haptic } from '../native';
import { scanAndCheckIn, scanAnything } from '../scanActions';

export default function QuickAddButton() {
  const nav = useNavigation<any>();
  const { features: f } = useAuth();
  const [open, setOpen] = useState(false);
  const items: [boolean | undefined, string, string, IconName, Tint, () => void][] = [
    [f.attendance, 'Take attendance', 'Mark today’s register', 'checkbox-outline', 'green', () => nav.navigate('AttMark')],
    [f.scores, 'Enter scores', 'CA and exam scores for a class', 'create-outline', 'indigo', () => nav.navigate('Scores')],
    [f.record_payment, 'Record a payment', 'Fees paid by a student', 'wallet-outline', 'amber', () => nav.navigate('FinRecord')],
    [f.add_student, 'Add a student', 'Details, class and parents', 'person-add-outline', 'violet', () => nav.navigate('StudentForm', { url: '/students/add' })],
    [f.post_notice, 'New notice', 'Post an announcement', 'megaphone-outline', 'rose', () => nav.navigate('NewNotice')],
    [f.messages, 'New message', 'SMS, WhatsApp or email to parents', 'chatbubbles-outline', 'sky', () => nav.navigate('Compose')],
    [true, 'Scan a code', 'Student ID card, receipt, book…', 'scan-outline', 'slate', () => scanAnything(nav)],
    [true, 'Check in', 'Scan the school’s check-in code', 'qr-code-outline', 'cyan', () => scanAndCheckIn(nav)],
  ];
  const shown = items.filter((x) => x[0]);
  return (
    <View style={{ flex: 1, alignItems: 'center' }}>
      <Pressable onPress={() => { haptic.tap(); setOpen(true); }} accessibilityRole="button" accessibilityLabel="Quick add"
        style={({ pressed }) => [{ marginTop: -18, borderRadius: 19, shadowColor: '#4f46e5', shadowOpacity: 0.4, shadowRadius: 12,
          shadowOffset: { width: 0, height: 6 }, elevation: 8 }, pressed && { transform: [{ scale: 0.94 }] }]}>
        <LinearGradient colors={['#4f46e5', '#7c3aed']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }}
          style={{ width: 56, height: 56, borderRadius: 19, alignItems: 'center', justifyContent: 'center', borderWidth: 3, borderColor: C.card }}>
          <Icon name="add" size={30} color="#fff" />
        </LinearGradient>
      </Pressable>
      <Sheet open={open} title="Quick add" onClose={() => setOpen(false)}>
        <View style={{ flexDirection: 'row', flexWrap: 'wrap', marginHorizontal: -5 }}>
          {shown.map(([, title, sub, icon, tint, go]) => (
            <Pressable key={title} onPress={() => { haptic.tap(); setOpen(false); setTimeout(go, 250); }} accessibilityRole="button" accessibilityLabel={title}
              style={({ pressed }) => [{ width: '50%', padding: 5 }, pressed && { opacity: 0.6 }]}>
              <View style={{ flex: 1, borderRadius: 18, borderWidth: 1, borderColor: C.line, padding: 14, minHeight: 112, backgroundColor: C.card }}>
                <View style={{ width: 42, height: 42, borderRadius: 14, backgroundColor: tbg(TINT[tint][0]), alignItems: 'center', justifyContent: 'center' }}>
                  <Icon name={icon} size={22} color={tfg(TINT[tint][1])} />
                </View>
                <Text style={{ color: C.ink, fontFamily: F.bold, fontSize: 14.5, marginTop: 10 }} numberOfLines={1}>{title}</Text>
                <Text style={{ color: C.muted, fontSize: 12, marginTop: 2 }} numberOfLines={2}>{sub}</Text>
              </View>
            </Pressable>
          ))}
        </View>
      </Sheet>
    </View>
  );
}
