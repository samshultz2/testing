// The maths renderer kept on the phone, so formulas still draw with no data.
// Questions normally load MathJax from the school's website; offline sets use
// this copy (the self-contained SVG build: no font files to fetch). It is a
// public library file, not personal data, so it is kept as a plain file.
import { Platform } from 'react-native';
import * as FileSystem from 'expo-file-system';

// v2: MathJax with its TeX extensions inside (\\ce chemistry, \\cancel, \\boldsymbol,
// \\color …), so those draw offline too; the old copy (without them) is removed.
const FILE = (FileSystem.documentDirectory || '') + 'mathjax-svg2.js';
const OLD = (FileSystem.documentDirectory || '') + 'mathjax-svg.js';
let text: string | null = null;
let tried = false;

/** The saved script, once loaded (null until then or if not saved). */
export function localMath() { return text; }

export async function loadLocalMath() {
  if (text || tried || Platform.OS === 'web') return text;
  tried = true;
  try {
    if ((await FileSystem.getInfoAsync(FILE)).exists) text = await FileSystem.readAsStringAsync(FILE);
    else if ((await FileSystem.getInfoAsync(OLD)).exists) text = await FileSystem.readAsStringAsync(OLD);   // until the new copy is saved
  } catch { text = null; }
  return text;
}

export async function hasLocalMath() {
  if (Platform.OS === 'web') return true;
  try { return (await FileSystem.getInfoAsync(FILE)).exists; } catch { return false; }
}

/** Save the school's copy once (about 2 MB). Quietly gives up offline. */
export async function saveLocalMath(base: string) {
  if (Platform.OS === 'web' || await hasLocalMath()) return;
  try {
    const tmp = FILE + '.part';
    const r = await FileSystem.downloadAsync(base + '/static/vendor/mathjax/tex-mml-svg-ext.js', tmp);
    if (r.status !== 200) { await FileSystem.deleteAsync(tmp, { idempotent: true }); return; }
    await FileSystem.moveAsync({ from: tmp, to: FILE });
    await FileSystem.deleteAsync(OLD, { idempotent: true }).catch(() => {});
    tried = false; await loadLocalMath();
  } catch { /* next time */ }
}
