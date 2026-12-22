// The Menu tab's "areas": the server's permission-filtered menu (/staff/menu)
// regrouped into a few big areas, each with its own page. Kept here, in the
// app, so the grouping can change with an over-the-air update. Anything the
// server adds that no area claims lands in "More", so nothing is ever lost.
import { prefs } from './api';
import type { IconName, Tint } from './ui';

export type MenuItem = { key: string; title: string; sub: string; icon: any; url: string };
export type MenuData = { sections: { title: string; items: MenuItem[] }[] };

/** One group on an area page: [title, item keys or whole server section titles]. */
type GroupDef = [string, string[]];
export type AreaDef = { id: string; title: string; icon: IconName; tint: Tint; blurb: string; groups: GroupDef[] };

export const AREAS: AreaDef[] = [
  { id: 'results', title: 'Results', icon: 'ribbon', tint: 'indigo', blurb: 'Scores, report cards, broadsheets and analysis',
    groups: [['Term results', ['Term results']], ['Subjects', ['Subjects']], ['Analysis', ['Results analysis']],
      ['Result checker', ['Result checker']], ['Reports', ['Reports']]] },
  { id: 'exams', title: 'Exams', icon: 'school', tint: 'violet', blurb: 'WAEC, NECO, JAMB, mocks and CBT',
    groups: [
      ['External exams', ['waec', 'neco', 'jamb', 'jss3_exams', 'basic6_exams', 'exam_levels', 'waec_cert', 'waec_verify',
        'exam_numbers', 'exam_subjects', 'exam_entry', 'exam_scan_batch']],
      ['Exam days', ['exam_halls', 'exam_tt']],
      ['Mocks', ['mock_jamb', 'mock_waec', 'mj_bank', 'mj_novels', 'mj_study']],
      ['CBT', ['cbt', 'cbt_passwords', 'cbt_activity', 'cbt_bank', 'cbt_syllabus', 'cbt_mastery', 'cbt_lab']],
      ['Exams', ['Exams']]] },
  { id: 'students', title: 'Students', icon: 'people', tint: 'sky', blurb: 'Records, admissions, promotion and alumni',
    groups: [['Students', ['Students']], ['Admissions', ['Admissions']], ['Promotion & graduates', ['Promotion & graduates']]] },
  { id: 'attendance', title: 'Attendance', icon: 'checkmark-done', tint: 'green', blurb: 'Mark registers and follow up absence',
    groups: [['Daily', ['att_mark', 'att_week']], ['Reports', ['att_daily', 'att_weekly', 'att_termly', 'att_alerts', 'att_followup']],
      ['Insights', ['Attendance']]] },
  { id: 'finance', title: 'Fees & Finance', icon: 'wallet', tint: 'amber', blurb: 'Payments, who owes, fee set-up and reports',
    groups: [['Daily', ['fin_record', 'fin_payments', 'fin_owing']], ['Set-up', ['fin_structure', 'fin_expenses']],
      ['Reports', ['Finance']]] },
  { id: 'hr', title: 'Staff & HR', icon: 'briefcase', tint: 'cyan', blurb: 'Check-in, staff records, leave and payroll',
    groups: [['Staff & HR', ['Staff & HR']]] },
  { id: 'library', title: 'Library', icon: 'library', tint: 'orange', blurb: 'Books, loans and returns',
    groups: [['Library', ['Library']]] },
  { id: 'shop', title: 'Shop & Assets', icon: 'storefront', tint: 'rose', blurb: 'Sales, stock and school assets',
    groups: [['Shop & assets', ['Shop & assets']]] },
  { id: 'timetable', title: 'Timetable', icon: 'calendar', tint: 'indigo', blurb: 'Class timetables and the school calendar',
    groups: [['Timetable', ['Timetable']], ['Calendar', ['Calendar']]] },
  { id: 'messages', title: 'Messages', icon: 'chatbubbles', tint: 'sky', blurb: 'Inbox, announcements, SMS and email',
    groups: [['Messages', ['Communication']]] },
  { id: 'settings', title: 'Settings', icon: 'settings', tint: 'slate', blurb: 'School set-up, users and access',
    groups: [['School set-up', ['School setup']], ['Users & access', ['Users & access']], ['Settings', ['Settings']]] },
];

export const MORE: AreaDef = { id: 'more', title: 'More', icon: 'apps', tint: 'slate', blurb: 'Everything else', groups: [] };

export type BuiltArea = AreaDef & { sections: { title: string; items: (MenuItem & { area: string })[] }[]; count: number };

/** Regroup the server menu into areas. Item keys win over section titles; first match wins. */
export function buildAreas(data: MenuData | null | undefined): BuiltArea[] {
  const items: (MenuItem & { section: string })[] = [];
  for (const s of data?.sections || []) for (const i of s.items) items.push({ ...i, section: s.title });
  const used = new Set<string>();
  const out: BuiltArea[] = [];
  // Claim explicit keys first so a later section-wide group never steals them.
  const claimed = new Map<string, string>();
  for (const a of AREAS) for (const [, refs] of a.groups) for (const r of refs) if (/^[a-z0-9_]+$/.test(r)) claimed.set(r, a.id);
  for (const a of AREAS) {
    const sections = a.groups.map(([title, refs]) => {
      const list = items.filter((i) => !used.has(i.key) && refs.some((r) => r === i.key || (r === i.section && !claimed.has(i.key))));
      list.forEach((i) => used.add(i.key));
      return { title, items: list.map((i) => ({ ...i, area: a.id })) };
    }).filter((s) => s.items.length);
    const count = sections.reduce((n, s) => n + s.items.length, 0);
    if (count) out.push({ ...a, sections, count });
  }
  const rest = items.filter((i) => !used.has(i.key));
  if (rest.length) {
    const bySection: Record<string, MenuItem[]> = {};
    rest.forEach((i) => { (bySection[i.section] = bySection[i.section] || []).push(i); });
    const sections = Object.entries(bySection).map(([title, list]) => ({ title, items: list.map((i) => ({ ...i, area: 'more' })) }));
    out.push({ ...MORE, sections, count: rest.length });
  }
  return out;
}

export function findItem(areas: BuiltArea[], key: string) {
  for (const a of areas) for (const s of a.sections) for (const i of s.items) if (i.key === key) return { item: i, area: a };
  return null;
}

// ---- pins and recents (kept on this phone) ----------------------------------
type Recent = { key: string; at: number };
let pins: string[] | null = null;
let recents: Recent[] | null = null;
const listeners = new Set<() => void>();
const emit = () => listeners.forEach((f) => f());

export function onMenuPrefs(f: () => void) { listeners.add(f); return () => { listeners.delete(f); }; }

async function load() {
  if (pins && recents) return;
  const [p, r] = await Promise.all([prefs.get('menu_pins'), prefs.get('menu_recent')]);
  try { pins = pins || (p ? JSON.parse(p) : []); } catch { pins = []; }
  try { recents = recents || (r ? JSON.parse(r) : []); } catch { recents = []; }
  if (!Array.isArray(pins)) pins = [];
  if (!Array.isArray(recents)) recents = [];
}

export async function getMenuPrefs() { await load(); return { pins: [...pins!], recents: [...recents!] }; }

export async function togglePin(key: string) {
  await load();
  pins = pins!.includes(key) ? pins!.filter((k) => k !== key) : [...pins!, key].slice(-24);
  await prefs.set('menu_pins', JSON.stringify(pins));
  emit();
  return pins.includes(key);
}

export async function addRecent(key: string) {
  await load();
  recents = [{ key, at: Date.now() }, ...recents!.filter((r) => r.key !== key)].slice(0, 8);
  await prefs.set('menu_recent', JSON.stringify(recents));
  emit();
}

/** Forget pins and recents (sign-out or school change: keys differ per school). */
export async function clearMenuPrefs() {
  pins = []; recents = [];
  await Promise.all([prefs.set('menu_pins', '[]'), prefs.set('menu_recent', '[]')]);
  emit();
}

export function ago(at: number) {
  const m = Math.round((Date.now() - at) / 60000);
  if (m < 1) return 'just now';
  if (m < 60) return `${m} min ago`;
  const h = Math.round(m / 60);
  if (h < 24) return `${h} h ago`;
  const d = Math.round(h / 24);
  return d === 1 ? 'yesterday' : `${d} days ago`;
}
