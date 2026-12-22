/**
 * Problem reports: when the app hits an error, a short note goes to the
 * school (screen, phone model, app version and the error) so it can be
 * fixed. Nothing that says who was using the app is sent: no name, ID or
 * sign-in token, and the server strips anything that looks like an email or
 * phone number. Kept in a small file until the phone is online.
 */
import { Platform } from 'react-native';
import * as Device from 'expo-device';
import * as FileSystem from 'expo-file-system';
import * as Updates from 'expo-updates';
import { APP_VERSION } from './config';
import { getBaseUrl } from './api';

const FILE = (FileSystem.documentDirectory || '') + 'problem-reports.json';
const MAX_KEPT = 20;
let screen = '';
let queue: any[] | null = null;
let sending = false;
const seen = new Map<string, number>();

/** The screen on show (from navigation), so a report says where it happened. */
export function setScreen(name?: string) { if (name) screen = name.slice(0, 60); }

async function load() {
  if (queue) return queue;
  try { queue = JSON.parse(await FileSystem.readAsStringAsync(FILE)) || []; } catch { queue = []; }
  return queue!;
}
async function save() {
  try { await FileSystem.writeAsStringAsync(FILE, JSON.stringify((queue || []).slice(-MAX_KEPT))); } catch { /* best effort */ }
}

/** Note a problem. Never throws. */
export async function report(err: any, fatal = false) {
  try {
    const message = String(err?.message || err || 'Unknown error').slice(0, 500);
    const key = message + '|' + screen;
    const now = Date.now();
    if ((seen.get(key) || 0) > now - 60_000) return;          // the same error in a loop counts once a minute
    seen.set(key, now);
    const q = await load();
    q.push({
      app: 'student', fatal, message, stack: String(err?.stack || '').slice(0, 4000), screen,
      app_version: APP_VERSION, update_id: (Updates.updateId || '').slice(0, 8),
      platform: Platform.OS, os_version: String(Platform.Version || ''),
      device: [Device.manufacturer, Device.modelName].filter(Boolean).join(' ').slice(0, 80),
    });
    await save();
    flush();
  } catch { /* reporting must never cause problems itself */ }
}

/** Send what is waiting (once a school is set). */
export async function flush() {
  const base = getBaseUrl();
  if (sending || !base) return;
  const q = await load();
  if (!q.length) return;
  sending = true;
  try {
    const batch = q.slice(0, 10);
    const r = await fetch(base + '/api/v1/app-errors', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },   // no sign-in token on purpose
      body: JSON.stringify({ reports: batch }),
    });
    if (r.ok || r.status === 413 || r.status === 400) {
      queue = q.slice(batch.length);
      await save();
    }
  } catch { /* offline: try later */ } finally { sending = false; }
}

/** Catch errors the screens don't (call once at start-up). */
export function startProblemReports() {
  const g: any = global as any;
  const EU = g.ErrorUtils;
  if (EU?.getGlobalHandler && !g.__esReports) {
    g.__esReports = true;
    const prev = EU.getGlobalHandler();
    EU.setGlobalHandler((e: any, isFatal?: boolean) => {
      report(e, !!isFatal);
      prev?.(e, isFatal);
    });
  }
  setTimeout(flush, 8000);
}
