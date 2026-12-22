// The students this person can see, kept on the phone so the list, search and
// profiles work with no connection.
//
// One compact download (scoped by the school exactly like the website list),
// refreshed in the background; when nothing changed the school answers in a
// few bytes. Profiles opened online are also kept (the most recent 80), so a
// profile looked at before shows in full offline; any other student shows
// the basics from the list. All of it sits in the encrypted vault and is
// wiped on sign-out.
import { AppState } from 'react-native';
import * as Network from 'expo-network';
import { api, ApiError } from '../api';
import { vault } from './vault';

export type DirStudent = {
  id: number; student_id: string; name: string; first_name: string; middle_name: string; surname: string;
  gender: string; dob: string; age: number | null; religion: string; stream: string; house: string; boarding: string;
  address: string; graduated: boolean; class: string; class_id: number | null; arm_id: number | null;
  class_only: string; arm: string; term: string; photo: string;
  contacts: { name: string; phone_number: string; relationship: string; is_primary: boolean }[];
  medical?: { blood_group: string; genotype: string; allergies: string; conditions: string };
};
type Dir = { v: string; students: DirStudent[]; capped: boolean; at: number; user_id: number };

const K = { dir: 'stu_dir', filters: 'stu_filters', profs: 'stu_profs', prof: (id: number | string) => `stu_prof_${id}` };
const KEEP_PROFILES = 80;
const EVERY = 3 * 60 * 60 * 1000;           // refresh the list every 3 hours at most
let userId = 0;
let running: Promise<boolean> | null = null;
let mem: Dir | null = null;

async function dir(): Promise<Dir | null> {
  if (mem && mem.user_id !== userId) mem = null;     // signed out, or someone else
  if (mem) return mem;
  const d = await vault.get<Dir>(K.dir);
  mem = d && d.user_id === userId ? d : null;
  return mem;
}
export async function studentDir() { return dir(); }
export const isOfflineErr = (e: any) => (e instanceof ApiError ? e.code === 'offline' || e.status === 0 : true);

export function syncStudents(force = false): Promise<boolean> {
  if (!userId) return Promise.resolve(false);
  if (running) return running;
  running = (async () => {
    try {
      const have = await dir();
      if (!force && have && Date.now() - have.at < EVERY) return true;
      const r: any = await api.get('/staff/offline/students' + (have?.v ? `?v=${have.v}` : ''));
      const next: Dir = r.same && have ? { ...have, at: Date.now() }
        : { v: r.v, students: r.students || [], capped: !!r.capped, at: Date.now(), user_id: userId };
      mem = next;
      await vault.set(K.dir, next);
      return true;
    } catch (e: any) {
      if (e instanceof ApiError && e.status === 403) await wipeStudents();     // no longer allowed
      return false;
    } finally {
      running = null;
    }
  })();
  return running;
}

export function startStudentSync(uid: number) {
  userId = uid;
  vault.get<Dir>(K.dir).then(async (d) => {
    if (d && d.user_id !== uid) await wipeStudents();       // someone else's list
    syncStudents();
  });
  const a = AppState.addEventListener('change', (st) => { if (st === 'active') syncStudents(); });
  let n: { remove: () => void } | null = null;
  try { n = Network.addNetworkStateListener((st) => { if (st.isConnected && st.isInternetReachable !== false) syncStudents(); }); } catch { n = null; }
  return () => { a.remove(); n?.remove(); userId = 0; };
}

export async function wipeStudents() {
  const ids = (await vault.get<number[]>(K.profs)) || [];
  for (const id of ids) await vault.del(K.prof(id));
  await Promise.all([vault.del(K.dir), vault.del(K.filters), vault.del(K.profs)]);
  mem = null;
}

/** The website list's filter lists, remembered from the last online load. */
export async function saveFilters(f: any) { if (f) await vault.set(K.filters, f); }

const fold = (s: string) => (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');

/** The students list answered from the phone, in the website list's shape. */
export async function localStudents(q: Record<string, any>, page: number, perPage: number) {
  const d = await dir();
  if (!d) return null;
  let rows = d.students;
  const words = fold(String(q.search || '')).split(/\s+/).filter(Boolean);
  if (words.length) rows = rows.filter((s) => { const hay = fold(`${s.name} ${s.student_id}`); return words.every((w) => hay.includes(w)); });
  if (q.class_id) rows = rows.filter((s) => String(s.class_id) === String(q.class_id));
  if (q.arm_id) rows = rows.filter((s) => String(s.arm_id) === String(q.arm_id));
  if (q.gender) rows = rows.filter((s) => s.gender === q.gender);
  if (q.religion) rows = rows.filter((s) => s.religion === q.religion);
  if (q.stream) rows = rows.filter((s) => s.stream === q.stream);
  if (q.house) rows = rows.filter((s) => s.house === q.house);
  if (q.boarding) rows = rows.filter((s) => s.boarding === q.boarding);
  const sort = q.sort || 'surname', desc = q.order === 'desc';
  const key = (s: DirStudent): string | number => sort === 'first_name' ? fold(s.first_name)
    : sort === 'student_id' ? s.student_id : sort === 'age' ? (s.age ?? -1) : fold(s.surname + ' ' + s.first_name);
  rows = [...rows].sort((a, b) => { const x = key(a), y = key(b); return (x < y ? -1 : x > y ? 1 : 0) * (desc ? -1 : 1); });
  const total = rows.length, pages = Math.max(1, Math.ceil(total / perPage));
  const letters: Record<string, number> = {};
  if (sort === 'surname' || sort === 'first_name') {
    rows.forEach((s) => { const c = ((sort === 'surname' ? s.surname : s.first_name) || '#').trim().charAt(0).toUpperCase() || '#'; letters[c] = (letters[c] || 0) + 1; });
  }
  const slice = rows.slice((page - 1) * perPage, page * perPage);
  return {
    offline: true, at: d.at, capped: d.capped,
    students: slice.map((s) => ({
      id: s.id, student_id: s.student_id, name: s.name, first_name: s.first_name, surname: s.surname,
      gender: s.gender, religion: s.religion, stream: s.stream, age: s.age, is_graduated: s.graduated,
      current_class: s.class, photo_url: s.photo, url: `/students/${s.id}`,
    })),
    summary: { total, male: rows.filter((s) => s.gender === 'Male').length, female: rows.filter((s) => s.gender === 'Female').length, streams: 0 },
    letters: page === 1 ? letters : null,
    page, pages, total, per_page: perPage, has_next: page < pages, has_prev: page > 1,
    filters: (await vault.get<any>(K.filters)) || {},
    perms: {}, can_add: false, can_bulk: false,
  };
}

/** Keep a profile opened online (the most recent few) for offline use. */
export async function keepProfile(id: number, data: any) {
  if (!id || !data) return;
  await vault.set(K.prof(id), { ...data, _kept_at: Date.now() });
  const ids = ((await vault.get<number[]>(K.profs)) || []).filter((x) => x !== id);
  ids.unshift(id);
  for (const old of ids.slice(KEEP_PROFILES)) await vault.del(K.prof(old));
  await vault.set(K.profs, ids.slice(0, KEEP_PROFILES));
}

/** A profile with no connection: the full one if it was opened before, else
 *  the basics from the list, in the same shape the profile screen reads. */
export async function offlineProfile(id: number): Promise<any | null> {
  const kept = await vault.get<any>(K.prof(id));
  if (kept) return { ...kept, offline: true, offline_at: kept._kept_at };
  const d = await dir();
  const s = d?.students.find((x) => x.id === id);
  if (!s) return null;
  return {
    offline: true, offline_at: d!.at, basic: true,
    student: {
      id: s.id, student_id: s.student_id, full_name: s.name, first_name: s.first_name, gender: s.gender,
      photo_url: s.photo, date_of_birth: s.dob, age: s.age, religion: s.religion, home_address: s.address,
      stream: s.stream, house: s.house, boarding_status: s.boarding, is_graduated: s.graduated,
      waec_subjects: [], jamb_subjects: [],
    },
    medical: s.medical ? { blood_group: s.medical.blood_group, genotype: s.medical.genotype,
      allergies: s.medical.allergies, medical_conditions: s.medical.conditions } : null,
    contacts: s.contacts,
    enrollments: s.class ? [{ term: s.term, class: s.class_only || s.class, arm: s.arm }] : [],
    discipline: [], clinic: [], waec: {}, jamb: {}, urls: {}, perms: {},
  };
}
