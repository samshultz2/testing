// The app's look, matched to the school web portal: slate background, white
// rounded cards with soft shadows, an indigo accent, DM Sans for text and
// Space Grotesk for headings, and icon tiles in soft tints.
import React, { useEffect, useRef, useState } from 'react';
import {
  AccessibilityInfo, ActivityIndicator, Animated, Easing, Platform, Pressable, RefreshControl, ScrollView, StyleSheet, Text as RNText, TextInput, TextInputProps, TextProps, View, ViewStyle,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { NavigationContext } from '@react-navigation/native';
import Ionicons from '@expo/vector-icons/Ionicons';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { BRAND } from './config';
import { DARK, tbg, tfg, tbd } from './theme';
export { DARK, tbg, tfg, tbd } from './theme';

export const C = DARK ? {
  brand: BRAND, brandDark: '#a5b4fc', violet: '#a78bfa', bg: '#0b1220', card: '#151e2e', ink: '#e2e8f0',
  muted: '#9aa8bc', faint: '#64748b', line: '#26324a', bad: '#f87171', warn: '#fbbf24', good: '#34d399',
  soft: '#1e2447', slate: '#cbd5e1',
} : {
  brand: BRAND, brandDark: '#3730a3', violet: '#7c3aed', bg: '#eef2f7', card: '#ffffff', ink: '#1e293b',
  muted: '#64748b', faint: '#94a3b8', line: '#e2e8f0', bad: '#dc2626', warn: '#b45309', good: '#059669',
  soft: '#eef2ff', slate: '#334155',
};

/** Font families (each weight is its own file; Android ignores fontWeight on custom fonts). */
export const F = {
  regular: 'DMSans_400Regular', medium: 'DMSans_500Medium', semi: 'DMSans_600SemiBold', bold: 'DMSans_700Bold',
  head: 'SpaceGrotesk_700Bold', headSemi: 'SpaceGrotesk_600SemiBold',
};

function family(w: any) {
  const n = w === 'bold' ? 700 : Number(w || 400);
  return n >= 700 ? F.bold : n >= 600 ? F.semi : n >= 500 ? F.medium : F.regular;
}

/** Text in DM Sans: picks the font file that matches the style's fontWeight. */
/** Biggest text size the app follows from the phone's font setting. Phones set
 *  to huge text still get bigger letters, but layouts don't break. */
export const FS = 1.3;

/** Android's own touch ripple (drawn natively; older phones too). */
const ANDROID = Platform.OS === 'android';
const RIPPLE = { color: 'rgba(79,70,229,0.12)', foreground: true };
const RIPPLE_LIGHT = { color: 'rgba(255,255,255,0.25)', foreground: true };

// Is "Remove animations" on? Then the loading placeholders stay still.
let reduceMotion = false;
AccessibilityInfo.isReduceMotionEnabled?.().then((v) => { reduceMotion = !!v; }).catch(() => {});
AccessibilityInfo.addEventListener?.('reduceMotionChanged', (v: boolean) => { reduceMotion = !!v; });

/** Grey shapes where the content will appear, gently pulsing (cheap: one
 *  opacity animation on the native side, fine on old phones). */
function Skeleton({ text }: { text?: string }) {
  const pulse = useRef(new Animated.Value(1)).current;
  useEffect(() => {
    if (reduceMotion) return;
    const a = Animated.loop(Animated.sequence([
      Animated.timing(pulse, { toValue: 0.5, duration: 750, easing: Easing.inOut(Easing.ease), useNativeDriver: Platform.OS !== 'web' }),
      Animated.timing(pulse, { toValue: 1, duration: 750, easing: Easing.inOut(Easing.ease), useNativeDriver: Platform.OS !== 'web' }),
    ]));
    a.start();
    return () => a.stop();
  }, [pulse]);
  const bar = (w: any, h = 12, mt = 10) => <View style={{ width: w, height: h, borderRadius: h / 2, backgroundColor: tbg('#e2e8f0'), marginTop: mt }} />;
  return (
    <View style={{ flex: 1, backgroundColor: C.bg, padding: 16 }} accessibilityRole="progressbar" accessibilityLabel={text || 'Loading'}>
      <Animated.View style={{ opacity: pulse }}>
        <View style={{ height: 132, borderRadius: 24, backgroundColor: tbg('#dfe4f3'), marginBottom: 16 }} />
        {[0, 1, 2].map((i) => (
          <View key={i} style={[s.card, { flexDirection: 'row', alignItems: 'center' }]}>
            <View style={{ width: 42, height: 42, borderRadius: 13, backgroundColor: tbg('#e2e8f0'), marginRight: 14 }} />
            <View style={{ flex: 1 }}>{bar(i === 1 ? '50%' : '68%', 13, 0)}{bar(i === 2 ? '80%' : '92%', 10)}</View>
          </View>
        ))}
      </Animated.View>
      {text ? <Text style={{ marginTop: 6, color: C.muted, textAlign: 'center' }}>{text}</Text> : null}
    </View>
  );
}

/** Text in DM Sans (capped font scaling, see FS). */
export function Text(props: TextProps) {
  const st: any = StyleSheet.flatten(props.style) || {};
  if (st.fontFamily) return <RNText maxFontSizeMultiplier={FS} {...props} />;
  return <RNText maxFontSizeMultiplier={FS} {...props} style={[props.style, { fontFamily: family(st.fontWeight), fontWeight: 'normal' }]} />;
}

export type IconName = React.ComponentProps<typeof Ionicons>['name'];
export function Icon({ name, size = 20, color = C.ink, style }: { name: IconName; size?: number; color?: string; style?: any }) {
  return <Ionicons name={name} size={size} color={tfg(color)} style={style} />;
}

const TINT_LIGHT = {
  indigo: ['#eef2ff', '#4f46e5'], violet: ['#f3e8ff', '#7c3aed'], orange: ['#ffedd5', '#ea580c'],
  cyan: ['#cffafe', '#0e7490'], green: ['#dcfce7', '#15803d'], amber: ['#fef3c7', '#b45309'],
  rose: ['#ffe4e6', '#e11d48'], slate: ['#f1f5f9', '#334155'], sky: ['#e0f2fe', '#0369a1'],
} as const;
/** Soft tile colours [background, icon/text]; in dark mode already turned into their dark pair. */
export const TINT: Record<keyof typeof TINT_LIGHT, readonly [string, string]> = DARK
  ? Object.fromEntries(Object.entries(TINT_LIGHT).map(([k, [bg, fg]]) => [k, [tbg(bg), tfg(fg)] as const])) as any
  : TINT_LIGHT;
export type Tint = keyof typeof TINT_LIGHT;

// In dark mode a hairline edge replaces the shadow (shadows vanish on a dark page).
const shadow = DARK ? { borderWidth: 1, borderColor: C.line } : {
  shadowColor: '#0f172a', shadowOpacity: 0.07, shadowRadius: 14, shadowOffset: { width: 0, height: 6 }, elevation: 2,
};

export function Screen({ children, refreshing, onRefresh, pad = true, top = false }:
  { children: React.ReactNode; refreshing?: boolean; onRefresh?: () => void; pad?: boolean; top?: boolean }) {
  const insets = useSafeAreaInsets();
  return (
    <ScrollView style={{ flex: 1, backgroundColor: C.bg }}
      contentContainerStyle={[pad ? { padding: 16, paddingBottom: 36 } : null, top ? { paddingTop: insets.top + 12 } : null]}
      keyboardShouldPersistTaps="handled"
      refreshControl={onRefresh ? <RefreshControl refreshing={!!refreshing} onRefresh={onRefresh} colors={[C.brand]} tintColor={C.brand} /> : undefined}>
      {children}
    </ScrollView>
  );
}

export function Card({ children, style }: { children: React.ReactNode; style?: ViewStyle | ViewStyle[] }) {
  return <View style={[s.card, style as any]}>{children}</View>;
}

/** A white card holding a list of Rows separated by thin lines. */
export function Group({ children, style }: { children: React.ReactNode; style?: ViewStyle }) {
  return <View style={[s.card, { paddingVertical: 0, paddingHorizontal: 16, overflow: 'hidden' }, style]}>
    <View style={{ marginBottom: -1 }}>{children}</View>
  </View>;
}

export function H1({ children, style }: { children: React.ReactNode; style?: any }) { return <RNText maxFontSizeMultiplier={FS} style={[s.h1, style]}>{children}</RNText>; }
export function H2({ children, style }: { children: React.ReactNode; style?: any }) { return <RNText maxFontSizeMultiplier={FS} style={[s.h2, style]}>{children}</RNText>; }
export function P({ children, muted, style }: { children: React.ReactNode; muted?: boolean; style?: any }) {
  return <Text style={[s.p, muted && { color: C.muted }, style]}>{children}</Text>;
}

/** Small upper-case heading above a group, with an optional link on the right. */
export function Section({ title, action, onAction, style }: { title: string; action?: string; onAction?: () => void; style?: any }) {
  return (
    <View style={[{ flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', marginTop: 8, marginBottom: 10, paddingHorizontal: 2 }, style]}>
      <Text style={s.section}>{title.toUpperCase()}</Text>
      {action ? <Text onPress={onAction} style={{ color: C.brand, fontWeight: '700', fontSize: 14 }}>{action}</Text> : null}
    </View>
  );
}

/** Big page title for the tab screens (they have no header bar). */
export function PageHead({ title, sub, right }: { title: string; sub?: string; right?: React.ReactNode }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', marginBottom: 16 }}>
      <View style={{ flex: 1 }}>
        <RNText maxFontSizeMultiplier={FS} style={{ fontFamily: F.head, fontSize: 28, color: C.ink, letterSpacing: -0.3 }}>{title}</RNText>
        {sub ? <Text style={{ color: C.muted, fontSize: 14, marginTop: 2 }}>{sub}</Text> : null}
      </View>
      {right}
    </View>
  );
}

/** Round white icon button, like the portal's top-bar buttons. */
export function IconButton({ name, onPress, label }: { name: IconName; onPress: () => void; label: string }) {
  return (
    <Pressable accessibilityLabel={label} accessibilityRole="button" onPress={onPress}
      style={({ pressed }) => [{ width: 44, height: 44, borderRadius: 14, backgroundColor: tbg(pressed ? C.soft : '#fff'),
        alignItems: 'center', justifyContent: 'center', marginLeft: 8, borderWidth: 1, borderColor: C.line }]}>
      <Icon name={name} size={20} color={C.slate} />
    </Pressable>
  );
}

export function IconBox({ name, tint = 'indigo', size = 44 }: { name: IconName; tint?: Tint; size?: number }) {
  const [bg, fg] = TINT[tint];
  return (
    <View style={{ width: size, height: size, borderRadius: size * 0.3, backgroundColor: tbg(bg), alignItems: 'center', justifyContent: 'center' }}>
      <Icon name={name} size={size * 0.48} color={tfg(fg)} />
    </View>
  );
}

export function Avatar({ name, size = 40, light }: { name?: string; size?: number; light?: boolean }) {
  const ini = (name || '?').split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join('').toUpperCase();
  return (
    <View style={{ width: size, height: size, borderRadius: size / 2, alignItems: 'center', justifyContent: 'center',
      backgroundColor: tbg(light ? 'rgba(255,255,255,0.2)' : '#e2e8f0'), borderWidth: light ? 1 : 0, borderColor: 'rgba(255,255,255,0.3)' }}>
      <Text style={{ fontWeight: '700', fontSize: size * 0.36, color: tfg(light ? '#fff' : C.slate) }}>{ini}</Text>
    </View>
  );
}

/** The indigo gradient card at the top of a page, with soft rings for decoration. */
export function Hero({ children, style, compact }: { children: React.ReactNode; style?: ViewStyle; compact?: boolean }) {
  return (
    <View style={[{ borderRadius: 24, marginBottom: 18, shadowColor: '#4f46e5', shadowOpacity: 0.3, shadowRadius: 18,
      shadowOffset: { width: 0, height: 10 }, elevation: 6 }, style]}>
      <LinearGradient colors={['#5b50ea', '#4338ca', '#3730a3']} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }}
        style={{ borderRadius: 24, padding: compact ? 18 : 22, overflow: 'hidden' }}>
        <View pointerEvents="none" style={{ position: 'absolute', right: -60, top: -70, width: 220, height: 220, borderRadius: 110, backgroundColor: tbg('#7c3aed'), opacity: 0.55 }} />
        <View pointerEvents="none" style={{ position: 'absolute', right: -30, top: 20, width: 150, height: 150, borderRadius: 75, borderWidth: 1.5, borderColor: 'rgba(255,255,255,0.16)' }} />
        <View pointerEvents="none" style={{ position: 'absolute', right: 30, top: 70, width: 70, height: 70, borderRadius: 35, borderWidth: 1.5, borderColor: 'rgba(255,255,255,0.12)' }} />
        {children}
      </LinearGradient>
    </View>
  );
}
export function HeroTitle({ children }: { children: React.ReactNode }) {
  return <RNText maxFontSizeMultiplier={FS} style={{ fontFamily: F.head, color: tfg('#fff'), fontSize: 25, lineHeight: 31 }}>{children}</RNText>;
}
export function HeroText({ children, style }: { children: React.ReactNode; style?: any }) {
  return <Text style={[{ color: tfg('#e0e7ff'), fontSize: 14.5, lineHeight: 20, marginTop: 4 }, style]}>{children}</Text>;
}
/** Glassy number chips in the hero ("1 test today"). */
export function HeroChips({ items }: { items: [string | number, string][] }) {
  return (
    <View style={{ flexDirection: 'row', flexWrap: 'wrap', gap: 8, marginTop: 16 }}>
      {items.map(([n, l], i) => (
        <View key={i} style={{ flexDirection: 'row', alignItems: 'baseline', backgroundColor: 'rgba(255,255,255,0.14)',
          borderWidth: 1, borderColor: 'rgba(255,255,255,0.2)', borderRadius: 12, paddingHorizontal: 11, paddingVertical: 7 }}>
          {n !== '' ? <RNText maxFontSizeMultiplier={FS} style={{ fontFamily: F.head, color: tfg('#fff'), fontSize: 17, marginRight: 5 }}>{n}</RNText> : null}
          <Text style={{ color: tfg('#e0e7ff'), fontSize: 12.5 }}>{l}</Text>
        </View>
      ))}
    </View>
  );
}

export function Button({ title, onPress, kind = 'primary', disabled, busy, style, icon, iconRight, label }:
  { title: string; onPress: () => void; kind?: 'primary' | 'ghost' | 'soft' | 'danger' | 'light'; disabled?: boolean; busy?: boolean; style?: ViewStyle; icon?: IconName; iconRight?: IconName; label?: string }) {
  const bg = { primary: C.brand, danger: C.bad, ghost: '#fff', soft: C.soft, light: '#fff' }[kind];
  const fg = { primary: '#fff', danger: '#fff', ghost: C.slate, soft: C.brand, light: C.brandDark }[kind];
  return (
    <Pressable accessibilityRole="button" accessibilityLabel={label || title} onPress={onPress} disabled={disabled || busy}
      android_ripple={kind === 'primary' || kind === 'danger' ? RIPPLE_LIGHT : RIPPLE}
      style={({ pressed }) => [s.btn, { backgroundColor: tbg(bg), opacity: disabled ? 0.45 : 1, transform: [{ scale: pressed ? 0.985 : 1 }] },
        kind === 'primary' && !disabled ? { shadowColor: C.brand, shadowOpacity: 0.28, shadowRadius: 10, shadowOffset: { width: 0, height: 5 }, elevation: 3 } : null,
        kind === 'ghost' && { borderWidth: 1.5, borderColor: C.line }, !title && { paddingHorizontal: 0 }, pressed && !ANDROID && { opacity: 0.88 }, style]}>
      {busy ? <ActivityIndicator color={tfg(fg)} /> : (
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          {icon ? <Icon name={icon} size={title ? 18 : 21} color={tfg(fg)} style={title ? { marginRight: 8 } : undefined} /> : null}
          {title ? <Text style={[s.btnText, { color: tfg(fg) }]}>{title}</Text> : null}
          {iconRight ? <Icon name={iconRight} size={18} color={tfg(fg)} style={{ marginLeft: 6 }} /> : null}
        </View>
      )}
    </Pressable>
  );
}

export function Field({ label, icon, secureTextEntry, ...props }: TextInputProps & { label: string; icon?: IconName }) {
  const [focus, setFocus] = useState(false);
  const [hide, setHide] = useState(true);
  return (
    <View style={{ marginBottom: 14 }}>
      <Text style={s.label}>{label}</Text>
      <View style={[s.inputWrap, focus && { borderColor: C.brand, backgroundColor: tbg('#fff') }]}>
        {icon ? <Icon name={icon} size={18} color={focus ? C.brand : C.faint} style={{ marginRight: 10 }} /> : null}
        <TextInput maxFontSizeMultiplier={FS} placeholderTextColor={C.faint} style={s.input} secureTextEntry={secureTextEntry && hide}
          onFocus={(e) => { setFocus(true); props.onFocus?.(e); }} onBlur={(e) => { setFocus(false); props.onBlur?.(e); }} {...props} />
        {secureTextEntry ? (
          <Pressable accessibilityLabel={hide ? 'Show password' : 'Hide password'} onPress={() => setHide(!hide)} hitSlop={10}>
            <Icon name={hide ? 'eye-outline' : 'eye-off-outline'} size={20} color={C.muted} />
          </Pressable>
        ) : null}
      </View>
    </View>
  );
}

/** Loading. ``page``: the whole screen is waiting, so show placeholder cards;
 *  otherwise a spinner where the content will go (inside a card or list). */
export function Loading({ text, page }: { text?: string; page?: boolean }) {
  if (page) return <Skeleton text={text} />;
  return (
    <View style={{ padding: 28, alignItems: 'center', justifyContent: 'center' }}>
      <ActivityIndicator size="large" color={C.brand} />
      {text ? <Text style={{ marginTop: 12, color: C.muted }}>{text}</Text> : null}
    </View>
  );
}

export type ProblemAction = { title: string; onPress: () => void; icon?: IconName };

/** What kind of problem a message is: nothing to show, no connection, or a real error. */
export function problemKind(message: string, code?: string): 'empty' | 'offline' | 'error' {
  if (code === 'empty' || code === 'none' || /^no (questions|mistakes|topics|novel)|nothing to /i.test(message)) return 'empty';
  if (code === 'offline' || /offline|internet|network|connect|timed? ?out/i.test(message)) return 'offline';
  return 'error';
}

const PROBLEM = {
  empty: { icon: 'search' as IconName, tint: 'indigo' as Tint, title: 'Nothing to show here yet' },
  offline: { icon: 'cloud-offline' as IconName, tint: 'amber' as Tint, title: "You're offline" },
  error: { icon: 'alert-circle' as IconName, tint: 'rose' as Tint, title: 'Something went wrong' },
};

/** A friendly problem card: an icon, a short title, what happened and what to
 *  do next. "Try again" only where trying again can help (not when there is
 *  simply nothing to show), and "Go back" whenever there's a screen to go back to. */
export function ErrorBox({ message, onRetry, code, title, actions }:
  { message: string; onRetry?: () => void; code?: string; title?: string; actions?: ProblemAction[] }) {
  const nav = React.useContext(NavigationContext);
  const kind = problemKind(message, code);
  const p = PROBLEM[kind];
  const canBack = !!nav && nav.canGoBack();
  return (
    <Card style={{ alignItems: 'center', paddingVertical: 26, paddingHorizontal: 20 }}>
      <IconBox name={p.icon} tint={p.tint} size={64} />
      <Text style={{ color: C.ink, fontSize: 18, fontWeight: '800', marginTop: 14, textAlign: 'center' }}>{title || p.title}</Text>
      <Text style={{ color: C.muted, fontSize: 15, lineHeight: 21, marginTop: 6, textAlign: 'center' }}>{message}</Text>
      {kind === 'offline' ? <Text style={{ color: C.faint, fontSize: 13, marginTop: 6, textAlign: 'center' }}>Check your data or Wi-Fi, then try again.</Text> : null}
      <View style={{ alignSelf: 'stretch', marginTop: 16 }}>
        {(actions || []).map((a, i) => (
          <Button key={a.title} title={a.title} icon={a.icon} kind={i === 0 ? 'primary' : 'soft'} onPress={a.onPress} style={{ marginBottom: 8 }} />
        ))}
        {onRetry && kind !== 'empty' ? <Button title="Try again" kind={actions?.length ? 'soft' : 'primary'} icon="refresh" onPress={onRetry} style={{ marginBottom: 8 }} /> : null}
        {canBack ? <Button title="Go back" kind="ghost" icon="arrow-back" onPress={() => nav!.goBack()} style={{ marginBottom: 0 }} /> : null}
      </View>
    </Card>
  );
}

/** Empty-state message with an icon. */
export function Empty({ icon = 'sparkles-outline', text }: { icon?: IconName; text: string }) {
  return (
    <View style={{ alignItems: 'center', paddingVertical: 22, paddingHorizontal: 12 }}>
      <IconBox name={icon} tint="slate" size={48} />
      <Text style={{ color: C.muted, textAlign: 'center', marginTop: 10, lineHeight: 20 }}>{text}</Text>
    </View>
  );
}

export function Row({ title, sub, right, onPress, icon, tint, lead }:
  { title: string; sub?: string; right?: React.ReactNode; onPress?: () => void; icon?: IconName; tint?: Tint; lead?: React.ReactNode }) {
  return (
    <Pressable onPress={onPress} disabled={!onPress} android_ripple={onPress ? RIPPLE : undefined}
      style={({ pressed }) => [s.row, pressed && onPress && !ANDROID ? { opacity: 0.6 } : null]}>
      {lead ? <View style={{ marginRight: 14 }}>{lead}</View> : icon ? <View style={{ marginRight: 14 }}><IconBox name={icon} tint={tint} size={42} /></View> : null}
      <View style={{ flex: 1 }}>
        <Text style={s.rowTitle}>{title}</Text>
        {sub ? <Text style={s.rowSub}>{sub}</Text> : null}
      </View>
      {right ? <View style={{ marginLeft: 8 }}>{right}</View> : null}
      {onPress ? <Icon name="chevron-forward" size={18} color={C.faint} style={{ marginLeft: 6 }} /> : null}
    </Pressable>
  );
}

/** Square card for the two-column grids ("Practice paper", "Flashcards"…). */
export function Tile({ icon, tint = 'indigo', title, sub, onPress }:
  { icon: IconName; tint?: Tint; title: string; sub?: string; onPress: () => void }) {
  return (
    <Pressable onPress={onPress} android_ripple={RIPPLE} style={({ pressed }) => [s.card, s.tile, pressed && !ANDROID && { opacity: 0.7 }]}>
      <IconBox name={icon} tint={tint} size={42} />
      <Text style={{ fontSize: 16, fontWeight: '700', color: C.ink, marginTop: 14 }}>{title}</Text>
      {sub ? <Text style={{ fontSize: 13, color: C.muted, marginTop: 3, lineHeight: 18 }}>{sub}</Text> : null}
    </Pressable>
  );
}
export function Grid({ children }: { children: React.ReactNode }) {
  return <View style={{ flexDirection: 'row', flexWrap: 'wrap', justifyContent: 'space-between' }}>{children}</View>;
}

/** Soft filled label ("OPEN NOW", "2 days"). Pass a colour or a tint. */
export function Pill({ text, color = C.brand, tint }: { text: string; color?: string; tint?: Tint }) {
  const [bg, fg] = tint ? TINT[tint] : [color + '1a', color];
  return (
    <View style={{ backgroundColor: tbg(bg), borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4, alignSelf: 'flex-start' }}>
      <Text style={{ color: tfg(fg), fontSize: 12, fontWeight: '700' }}>{text}</Text>
    </View>
  );
}

/** The "Calculator" chip shown above questions in Maths, Physics, Chemistry … */
export function CalcButton({ onPress }: { onPress: () => void }) {
  return (
    <Pressable accessibilityRole="button" accessibilityLabel="Calculator" onPress={onPress} hitSlop={6}
      style={({ pressed }) => ({ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg(pressed ? '#e0e7ff' : C.soft),
        borderRadius: 999, paddingHorizontal: 11, paddingVertical: 6, marginRight: 10 })}>
      <Icon name="calculator" size={15} color={C.brand} style={{ marginRight: 5 }} />
      <Text style={{ color: C.brand, fontWeight: '700', fontSize: 13.5 }}>Calculator</Text>
    </Pressable>
  );
}

/** Small grey chip with an icon ("15 min", "3 questions"). */
export function Meta({ icon, text }: { icon: IconName; text: string }) {
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', backgroundColor: tbg('#f8fafc'), borderWidth: 1, borderColor: C.line,
      borderRadius: 10, paddingHorizontal: 9, paddingVertical: 5, marginRight: 6, marginTop: 6 }}>
      <Icon name={icon} size={13} color={C.faint} style={{ marginRight: 5 }} />
      <Text style={{ color: C.slate, fontSize: 12.5 }}>{text}</Text>
    </View>
  );
}

/** A row of numbers with labels under them. */
export function Stats({ items }: { items: [string | number, string][] }) {
  return (
    <View style={{ flexDirection: 'row' }}>
      {items.map(([v, l], i) => (
        <View key={i} style={{ flex: 1, alignItems: 'center' }}>
          <RNText maxFontSizeMultiplier={FS} style={{ fontFamily: F.head, fontSize: 22, color: C.ink }} numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6}>{v}</RNText>
          <Text style={{ fontSize: 12, color: C.muted, marginTop: 2 }}>{l}</Text>
        </View>
      ))}
    </View>
  );
}

export function fmtClock(sec: number) {
  const t = Math.max(0, Math.floor(sec));
  const h = Math.floor(t / 3600), m = Math.floor((t % 3600) / 60), x = t % 60;
  const mm = String(m).padStart(2, '0'), ss = String(x).padStart(2, '0');
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

export const s = StyleSheet.create({
  card: { backgroundColor: C.card, borderRadius: 20, padding: 18, marginBottom: 14, ...shadow },
  tile: { overflow: ANDROID ? 'hidden' : 'visible', width: '48%', padding: 16, minHeight: 138 },
  h1: { fontSize: 24, fontFamily: F.head, color: C.ink, marginBottom: 6, letterSpacing: -0.2 },
  h2: { fontSize: 18, fontFamily: F.head, color: C.ink, marginBottom: 8 },
  p: { fontSize: 15, color: C.ink, lineHeight: 22 },
  section: { fontSize: 12.5, fontFamily: F.bold, color: C.muted, letterSpacing: 1 },
  btn: { minHeight: 52, borderRadius: 16, overflow: ANDROID ? 'hidden' : 'visible', alignItems: 'center', justifyContent: 'center', paddingHorizontal: 18 },
  btnText: { fontSize: 16, fontWeight: '700' },
  label: { fontSize: 14, fontWeight: '600', color: C.ink, marginBottom: 7 },
  inputWrap: { flexDirection: 'row', alignItems: 'center', borderWidth: 1.5, borderColor: C.line, borderRadius: 14,
    paddingHorizontal: 14, minHeight: 52, backgroundColor: tbg('#f8fafc') },
  input: { flex: 1, fontSize: 16, color: C.ink, fontFamily: F.regular, paddingVertical: 12, outlineStyle: 'none' } as any,
  row: { flexDirection: 'row', alignItems: 'center', paddingVertical: 15, borderBottomWidth: StyleSheet.hairlineWidth, borderBottomColor: C.line },
  rowTitle: { fontSize: 16, fontWeight: '700', color: C.ink },
  rowSub: { fontSize: 13.5, color: C.muted, marginTop: 3, lineHeight: 19 },
});

/** Segmented control (two to four options). */
export function Seg({ options, value, onChange }: { options: { value: any; label: string }[]; value: any; onChange: (v: any) => void }) {
  return (
    <View style={{ flexDirection: 'row', backgroundColor: tbg('#e4e8f0'), borderRadius: 14, padding: 4, marginBottom: 12 }}>
      {options.map((o) => {
        const on = o.value === value;
        return (
          <Pressable key={String(o.value)} onPress={() => onChange(o.value)} accessibilityRole="button" accessibilityState={{ selected: on }}
            style={[{ flex: 1, alignItems: 'center', paddingVertical: 9, borderRadius: 11, backgroundColor: on ? C.card : 'transparent' },
              on && !DARK && { shadowColor: '#0f172a', shadowOpacity: 0.06, shadowRadius: 8, shadowOffset: { width: 0, height: 2 }, elevation: 1 }]}>
            <Text style={{ fontFamily: on ? F.bold : F.medium, fontSize: 13.5, color: on ? C.ink : C.muted }} numberOfLines={1}>{o.label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}
