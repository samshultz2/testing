import React from 'react';
import { Modal, Pressable, ScrollView, View } from 'react-native';
import { Button, C, Text } from '../ui';
import { tbg, tfg } from '../theme';

/** Grid of question numbers: answered ones filled, the current one outlined. */
export default function Palette({ visible, count, current, answered, onPick, onClose, title, flagged }:
  { visible: boolean; count: number; current: number; answered: (i: number) => boolean; flagged?: (i: number) => boolean;
    onPick: (i: number) => void; onClose: () => void; title?: string }) {
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <View style={{ flex: 1, backgroundColor: 'rgba(0,0,0,.35)', justifyContent: 'flex-end' }}>
        <View style={{ backgroundColor: tbg('#fff'), borderTopLeftRadius: 18, borderTopRightRadius: 18, padding: 16, maxHeight: '75%' }}>
          <Text style={{ fontSize: 16, fontWeight: '700', marginBottom: 10 }}>{title || 'Questions'}</Text>
          <ScrollView contentContainerStyle={{ flexDirection: 'row', flexWrap: 'wrap' }}>
            {Array.from({ length: count }, (_, i) => {
              const done = answered(i);
              return (
                <Pressable key={i} onPress={() => { onPick(i); onClose(); }} style={{
                  width: 46, height: 46, margin: 4, borderRadius: 10, alignItems: 'center', justifyContent: 'center',
                  backgroundColor: tbg(done ? C.brand : '#fff'), borderWidth: i === current ? 3 : 1,
                  borderColor: i === current ? C.warn : done ? C.brand : C.line,
                }}>
                  <Text style={{ color: tfg(done ? '#fff' : C.ink), fontWeight: '700' }}>{i + 1}</Text>
                  {flagged && flagged(i) ? <View style={{ position: 'absolute', top: 3, right: 3, width: 9, height: 9, borderRadius: 5, backgroundColor: tbg('#f59e0b') }} /> : null}
                </Pressable>
              );
            })}
          </ScrollView>
          <Button title="Close" kind="ghost" onPress={onClose} style={{ marginTop: 12 }} />
        </View>
      </View>
    </Modal>
  );
}
