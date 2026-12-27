import React from 'react';
import { Modal, Pressable, View } from 'react-native';
import { C, Icon, Text } from '../ui';
import WebDoc from './WebDoc';
import { tbg } from '../theme';

/** The topic's lesson note, opened over the questions so the student keeps their place. */
export default function LessonSheet({ visible, onClose, topic, html, base, local }:
  { visible: boolean; onClose: () => void; topic: string; html: string; base: string; local?: boolean }) {
  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <View style={{ flex: 1, backgroundColor: 'rgba(0,0,0,.35)', justifyContent: 'flex-end' }}>
        <View style={{ backgroundColor: tbg('#fff'), borderTopLeftRadius: 18, borderTopRightRadius: 18, height: '85%', overflow: 'hidden' }}>
          <View style={{ flexDirection: 'row', alignItems: 'center', padding: 14, borderBottomWidth: 1, borderBottomColor: C.line }}>
            <Icon name="book-outline" size={20} color={C.brand} style={{ marginRight: 10 }} />
            <Text style={{ flex: 1, fontSize: 17, fontWeight: '700', color: C.ink }} numberOfLines={1}>{topic}</Text>
            <Pressable accessibilityRole="button" accessibilityLabel="Close notes" onPress={onClose} hitSlop={10}
              style={{ width: 40, height: 40, borderRadius: 12, borderWidth: 1.5, borderColor: C.line, alignItems: 'center', justifyContent: 'center' }}>
              <Icon name="close" size={20} color={C.slate} />
            </Pressable>
          </View>
          <WebDoc base={base} local={local} body={`<div class="passage" style="font-size:16px">${html}</div>`} />
        </View>
      </View>
    </Modal>
  );
}
