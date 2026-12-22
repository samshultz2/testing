// Attendance figures worked out on the phone, with the website's rules
// (utils/attendance_analytics.py and utils/attendance_profile.py):
//  - school days are Mon–Fri inside the term's weeks, minus holidays, up to today;
//  - each school day opens two sessions (morning and afternoon);
//  - a student's % = sessions present on those days / sessions opened;
//  - a class whose register was never taken has no figures (not 0%);
//  - bands: 90+ excellent, 75+ good, 50+ fair, else poor; below 50 is critical.
// Kept free of React Native so it can be checked against the server in node.

export type Week = { id: number; number: number; start: string; end: string };
export type Holiday = { date: string; reason: string; type: string };
export type Meta = {
  term: { id: number; name: string } | null; weeks: Week[]; holidays: Holiday[];
  classes: { id: number; name: string; mine?: boolean }[]; threshold: number; critical: number; today: string;
};
export type Student = { enrollment_id: number; student_id: string; name: string; gender: string };
/** marks[enrollment_id][date] = [am 0/1, pm 0/1, edited ms] */
export type Marks = Record<string, Record<string, [number, number, number]>>;
export type ClassDoc = { id: number; name: string; term_id: number; students: Student[]; marks: Marks };

const pad = (n: number) => String(n).padStart(2, '0');
export const iso = (d: Date) => `${d.getUTCFullYear()}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}`;
const day = (s: string) => new Date(s + 'T00:00:00Z');
const addDays = (s: string, n: number) => { const d = day(s); d.setUTCDate(d.getUTCDate() + n); return iso(d); };
export const weekday = (s: string) => (day(s).getUTCDay() + 6) % 7;     // Mon 0 … Sun 6

/** Every school day of the term, in order; up to `upTo` (inclusive) unless null. */
export function schoolDays(meta: Pick<Meta, 'weeks' | 'holidays'>, upTo: string | null): string[] {
  const hol = new Set(meta.holidays.map((h) => h.date));
  const out: string[] = [];
  const seen = new Set<string>();
  for (const w of [...meta.weeks].sort((a, b) => a.number - b.number)) {
    for (let d = w.start; d <= w.end; d = addDays(d, 1)) {
      if (weekday(d) < 5 && !hol.has(d) && !seen.has(d) && (upTo === null || d <= upTo)) { out.push(d); seen.add(d); }
    }
  }
  return out;
}

/** What the register shows for a date: is it a school day, which week, why not. */
export function dayInfo(meta: Meta, date: string) {
  const week = meta.weeks.find((w) => w.start <= date && date <= w.end) || null;
  const hol = meta.holidays.find((h) => h.date === date) || null;
  const weekend = weekday(date) >= 5;
  return { week_id: week ? week.id : null, weekend, holiday: hol ? { reason: hol.reason, type: hol.type } : null,
    school_day: !weekend && !hol };
}

export const pct = (present: number, opened: number) => (opened ? Math.round((present / opened) * 10000) / 100 : 0);

/** The class's figures for the term so far. */
export function classStats(cls: ClassDoc, meta: Meta, today: string) {
  const days = schoolDays(meta, today);
  const daySet = new Set(days);
  const opened = days.length * 2;
  const marked = cls.students.some((s) => Object.keys(cls.marks[String(s.enrollment_id)] || {}).some((d) => daySet.has(d)))
    || Object.values(cls.marks).some((m) => Object.keys(m).length > 0);
  const rows = cls.students.map((s) => {
    const m = cls.marks[String(s.enrollment_id)] || {};
    let present = 0, absentDays = 0;
    for (const d of days) {
      const r = m[d];
      if (r) { present += (r[0] ? 1 : 0) + (r[1] ? 1 : 0); if (!r[0] && !r[1]) absentDays++; }
    }
    return { ...s, present, opened, pct: pct(present, opened), absent_days: absentDays };
  });
  const total = rows.reduce((n, r) => n + r.present, 0);
  const dist = { excellent: 0, good: 0, fair: 0, poor: 0 };
  rows.forEach((r) => { if (r.pct >= 90) dist.excellent++; else if (r.pct >= 75) dist.good++; else if (r.pct >= 50) dist.fair++; else dist.poor++; });
  // each day's class figure, for the days the register was taken
  const byDay = days.map((d) => {
    let p = 0, n = 0;
    cls.students.forEach((s) => { const r = cls.marks[String(s.enrollment_id)]?.[d]; if (r) { n++; p += (r[0] ? 1 : 0) + (r[1] ? 1 : 0); } });
    return { date: d, taken: n > 0, pct: n ? pct(p, n * 2) : null };
  });
  return {
    marked, days: days.length, opened,
    overall: marked ? pct(total, rows.length * opened) : null,
    students: [...rows].sort((a, b) => a.pct - b.pct || a.name.localeCompare(b.name)),
    below: marked ? rows.filter((r) => r.pct < meta.threshold).sort((a, b) => a.pct - b.pct) : [],
    critical: marked ? rows.filter((r) => r.pct < meta.critical) : [],
    dist: marked ? dist : null,
    byDay, untaken: byDay.filter((x) => !x.taken).map((x) => x.date),
  };
}

/** The register for one date: everyone present unless marked otherwise. */
export function rosterFor(cls: ClassDoc, date: string) {
  return cls.students.map((s) => {
    const r = cls.marks[String(s.enrollment_id)]?.[date];
    return { ...s, morning_present: r ? !!r[0] : true, afternoon_present: r ? !!r[1] : true, taken: !!r };
  });
}

/** The school day before `date` that has marks (for "copy the previous day"). */
export function previousTaken(cls: ClassDoc, meta: Meta, date: string): string | null {
  const days = schoolDays(meta, null).filter((d) => d < date).reverse();
  return days.find((d) => cls.students.some((s) => cls.marks[String(s.enrollment_id)]?.[d])) || null;
}
