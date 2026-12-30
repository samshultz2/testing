import React, { useState } from 'react';
import { Pressable, View } from 'react-native';
import { C, Text } from '../ui';
import { tbg, tfg } from '../theme';

// A basic calculator like the one JAMB's CBT provides (+ − × ÷, %, √).
// Small recursive-descent parser (no eval): + - * / and brackets.
function parse(src: string): number {
  let i = 0;
  const peek = () => src[i];
  const num = (): number => {
    if (peek() === '(') { i++; const v = expr(); if (src[i] !== ')') throw new Error('bracket'); i++; return v; }
    if (peek() === '-') { i++; return -num(); }
    const m = /^\d*\.?\d+(e[+-]?\d+)?/i.exec(src.slice(i)) || /^\d+\.?/.exec(src.slice(i));
    if (!m) throw new Error('number');
    i += m[0].length;
    return parseFloat(m[0]);
  };
  const term = (): number => {
    let v = num();
    while (peek() === '*' || peek() === '/') { const op = src[i++]; const r = num(); v = op === '*' ? v * r : v / r; }
    return v;
  };
  function expr(): number {
    let v = term();
    while (peek() === '+' || peek() === '-') { const op = src[i++]; const r = term(); v = op === '+' ? v + r : v - r; }
    return v;
  }
  const v = expr();
  if (i !== src.length) throw new Error('trailing');
  return v;
}

export function evaluate(text: string): string {
  const s = text.replace(/×/g, '*').replace(/÷/g, '/').replace(/−/g, '-').replace(/\s+/g, '');
  if (!s) return '';
  try {
    const v = parse(s);
    if (!isFinite(v)) return 'Error';
    return String(Math.round(v * 1e10) / 1e10);
  } catch { return 'Error'; }
}

/** The keys and display. ``small`` for the floating panel over a question. */
export function CalcPad({ small }: { small?: boolean }) {
  const [expr, setExpr] = useState('');
  const [out, setOut] = useState('');
  const press = (k: string) => {
    if (k === 'C') { setExpr(''); setOut(''); return; }
    if (k === '⌫') { setExpr(expr.slice(0, -1)); return; }
    if (k === '=') { const v = evaluate(expr); setOut(v); if (v && v !== 'Error') setExpr(v); return; }
    if (k === '√') { const v = evaluate(expr); const n = parseFloat(v); setOut(isNaN(n) || n < 0 ? 'Error' : String(Math.round(Math.sqrt(n) * 1e10) / 1e10)); return; }
    if (k === '%') { const v = parseFloat(evaluate(expr)); if (!isNaN(v)) { const r = String(v / 100); setExpr(r); setOut(r); } return; }
    setExpr(expr + k);
  };
  const keys = [['C', '⌫', '%', '÷'], ['7', '8', '9', '×'], ['4', '5', '6', '−'], ['1', '2', '3', '+'], ['√', '0', '.', '=']];
  const gap = small ? 6 : 10;
  return (
    <View style={small ? { padding: 8 } : { flex: 1 }}>
      <View style={small ? { paddingVertical: 6, paddingHorizontal: 4 } : { flex: 1, justifyContent: 'flex-end', paddingBottom: 16 }}>
        <Text style={{ color: tfg('#94a3b8'), fontSize: small ? 14 : 24, textAlign: 'right' }} numberOfLines={small ? 1 : 2}>{expr || '0'}</Text>
        <Text style={{ color: tfg('#fff'), fontSize: small ? 24 : 44, minHeight: small ? 30 : undefined, textAlign: 'right', fontWeight: '300' }} numberOfLines={1} adjustsFontSizeToFit>{out}</Text>
      </View>
      {keys.map((row, i) => (
        <View key={i} style={{ flexDirection: 'row', gap, marginBottom: gap }}>
          {row.map((k) => (
            <Pressable key={k} onPress={() => press(k)} style={({ pressed }) => ({
              flex: 1, height: small ? 40 : 64, borderRadius: small ? 10 : 16, alignItems: 'center', justifyContent: 'center',
              backgroundColor: tbg(k === '=' ? C.brand : /[÷×−+%]/.test(k) ? '#312e81' : pressed ? '#334155' : '#1e293b'),
            })}>
              <Text style={{ color: tfg('#fff'), fontSize: small ? 17 : 24, fontWeight: '600' }}>{k}</Text>
            </Pressable>
          ))}
        </View>
      ))}
    </View>
  );
}

export default function CalculatorScreen() {
  return (
    <View style={{ flex: 1, backgroundColor: tbg('#0f172a'), padding: 14 }}>
      <CalcPad />
    </View>
  );
}
