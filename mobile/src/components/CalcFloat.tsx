import React, { useMemo, useRef } from 'react';
import { Animated, PanResponder, Pressable, View } from 'react-native';
import { CalcPad } from '../screens/CalculatorScreen';
import { Icon, Text } from '../ui';
import { tbg, tfg } from '../theme';

const W = 236, RIGHT = 12, BOTTOM = 84;

/** A small calculator floating over the question, as in the JAMB CBT: drag it
 *  by its bar, close it with ×. It stays mounted while hidden, so the sum
 *  you were working on is still there when you open it again, and it is
 *  always kept inside the screen so its bar can be reached. */
export default function CalcFloat({ open, onClose }: { open: boolean; onClose: () => void }) {
  const pos = useRef(new Animated.ValueXY({ x: 0, y: 0 })).current;
  const at = useRef({ x: 0, y: 0 });
  const box = useRef({ w: 0, h: 0, ph: 330 });
  const keepIn = () => {
    const { w, h, ph } = box.current;
    if (!w || !h) return;
    const minX = -(w - W - 2 * RIGHT), minY = -(h - BOTTOM - ph - 4);
    const x = Math.min(RIGHT - 2, Math.max(minX, at.current.x)), y = Math.min(BOTTOM - 40, Math.max(minY, at.current.y));
    if (x !== at.current.x || y !== at.current.y) {
      at.current = { x, y };
      Animated.spring(pos, { toValue: { x, y }, useNativeDriver: false, friction: 8 }).start();
    }
  };
  const start = useRef({ x: 0, y: 0 });
  const pan = useMemo(() => PanResponder.create({
    onStartShouldSetPanResponder: () => true,
    onMoveShouldSetPanResponder: () => true,
    onPanResponderTerminationRequest: () => false,   // keep the drag, don't hand it to the page's scroll
    onShouldBlockNativeResponder: () => true,
    onPanResponderGrant: () => { pos.stopAnimation(); start.current = { ...at.current }; },
    onPanResponderMove: (_e, g) => {
      at.current = { x: start.current.x + g.dx, y: start.current.y + g.dy };
      pos.setValue(at.current);
    },
    onPanResponderRelease: keepIn,
    onPanResponderTerminate: keepIn,
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }), [pos]);
  return (
    <View pointerEvents="box-none" style={{ position: 'absolute', left: 0, top: 0, right: 0, bottom: 0, zIndex: 50 }}
      onLayout={(e) => { box.current.w = e.nativeEvent.layout.width; box.current.h = e.nativeEvent.layout.height; keepIn(); }}>
      <Animated.View pointerEvents={open ? 'auto' : 'none'}
        onLayout={(e) => { box.current.ph = e.nativeEvent.layout.height; }}
        style={{ position: 'absolute', right: RIGHT, bottom: BOTTOM, width: W, elevation: 14, opacity: open ? 1 : 0,
          backgroundColor: tbg('#0f172a'), borderRadius: 16, borderWidth: 1, borderColor: tbg('#334155'),
          shadowColor: '#000', shadowOpacity: 0.3, shadowRadius: 16, shadowOffset: { width: 0, height: 8 },
          transform: pos.getTranslateTransform() }}>
        <View {...pan.panHandlers} style={{ flexDirection: 'row', alignItems: 'center', paddingHorizontal: 10, paddingVertical: 9,
          backgroundColor: tbg('#1e1b4b'), borderTopLeftRadius: 16, borderTopRightRadius: 16 }}>
          <Icon name="move-outline" size={15} color={tfg('#c7d2fe')} style={{ marginRight: 6 }} />
          <Text style={{ flex: 1, color: tfg('#fff'), fontWeight: '700', fontSize: 13 }}>Calculator</Text>
          <Pressable accessibilityRole="button" accessibilityLabel="Close calculator" onPress={onClose} hitSlop={10}>
            <Icon name="close" size={20} color={tfg('#fff')} />
          </Pressable>
        </View>
        <CalcPad small />
      </Animated.View>
    </View>
  );
}
