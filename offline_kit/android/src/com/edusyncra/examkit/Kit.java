package com.edusyncra.examkit;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/**
 * The exam loaded on the teacher's phone: the package from the website
 * (manifest, papers, figures, web app), the start code, and every student's
 * latest answers. Everything is saved to files so nothing is lost if the
 * phone or the app restarts.
 */
final class Kit {
    static final String FORMAT = "examkit-1";
    private static final SecureRandom RNG = new SecureRandom();

    final File base;
    private JSONObject manifest;
    private JSONObject state;              // {code, lock, tokens:{}, students:{idx: rec}}
    private byte[] lockKey;
    private final Map<String, Integer> bySid = new HashMap<>();
    private final Map<String, long[]> fails = new HashMap<>();

    Kit(File base) {
        this.base = base;
        reload();
    }

    File pkgDir() { return new File(base, "pkg"); }

    // ---- kit settings (kept across exams) ----------------------------------------
    private volatile Boolean hotspotOnly;

    boolean hotspotOnly() {
        if (hotspotOnly == null) {
            try {
                hotspotOnly = new JSONObject(read(new File(base, "settings.json"))).optBoolean("hotspot_only");
            } catch (IOException | JSONException e) {
                hotspotOnly = false;
            }
        }
        return hotspotOnly;
    }

    synchronized void setHotspotOnly(boolean on) {
        hotspotOnly = on;
        try (OutputStream o = new FileOutputStream(new File(base, "settings.json"))) {
            o.write(new JSONObject().put("hotspot_only", on).toString().getBytes(StandardCharsets.UTF_8));
        } catch (IOException | JSONException ignored) {
        }
    }
    File builtinDir() { return new File(base, "builtin"); }

    synchronized boolean loaded() { return manifest != null; }
    synchronized JSONObject manifest() { return manifest; }

    // ---- loading ------------------------------------------------------------
    private synchronized void reload() {
        manifest = null;
        bySid.clear();
        try {
            JSONObject m = new JSONObject(read(new File(pkgDir(), "manifest.json")));
            if (!FORMAT.equals(m.optString("format"))) return;
            manifest = m;
            JSONArray st = m.getJSONArray("students");
            for (int i = 0; i < st.length(); i++) {
                bySid.put(st.getJSONObject(i).getString("sid").trim().toUpperCase(Locale.ROOT), i);
            }
            File sf = stateFile();
            state = sf.exists() ? new JSONObject(read(sf)) : null;
            if (state == null || !m.getString("nonce").equals(state.optString("nonce"))) {
                state = new JSONObject();
                state.put("nonce", m.getString("nonce"));
                state.put("code", String.format(Locale.ROOT, "%06d", RNG.nextInt(1000000)));
                state.put("lock", randomHex(12));
                state.put("tokens", new JSONObject());
                state.put("students", new JSONObject());
                persist();
            }
            lockKey = Lock.key(state.getString("code"), state.getString("lock"));
        } catch (IOException | JSONException e) {
            manifest = null;
        }
    }

    private File stateFile() {
        try {
            return new File(base, "results-" + manifest.getString("nonce") + ".json");
        } catch (JSONException e) {
            return new File(base, "results.json");
        }
    }

    /** Unpack a package (zip) streamed from the teacher's page. Returns an error message or null. */
    synchronized String importZip(InputStream in, long length) {
        File tmp = new File(base, "pkg.new");
        deleteTree(tmp);
        if (!tmp.mkdirs()) return "Could not write to the phone's storage.";
        long total = 0;
        try (ZipInputStream z = new ZipInputStream(new LimitedStream(in, length))) {
            ZipEntry e;
            byte[] buf = new byte[64 * 1024];
            String root = tmp.getCanonicalPath() + File.separator;
            while ((e = z.getNextEntry()) != null) {
                File out = new File(tmp, e.getName());
                if (!out.getCanonicalPath().startsWith(root)) return "That file is not an exam package.";
                if (e.isDirectory()) { out.mkdirs(); continue; }
                out.getParentFile().mkdirs();
                try (OutputStream o = new FileOutputStream(out)) {
                    int r;
                    while ((r = z.read(buf)) > 0) {
                        total += r;
                        if (total > 400L * 1024 * 1024) return "The package is too large.";
                        o.write(buf, 0, r);
                    }
                }
            }
        } catch (IOException ex) {
            deleteTree(tmp);
            return "That file is not an exam package (it could not be opened).";
        }
        try {
            JSONObject m = new JSONObject(read(new File(tmp, "manifest.json")));
            if (!FORMAT.equals(m.optString("format"))) throw new JSONException("format");
        } catch (IOException | JSONException ex) {
            deleteTree(tmp);
            return "That file is not an exam package from the website.";
        }
        File old = pkgDir();
        deleteTree(old);
        if (!tmp.renameTo(old)) return "Could not save the package.";
        reload();
        return manifest == null ? "The package could not be read." : null;
    }

    // ---- students -------------------------------------------------------------
    synchronized JSONObject student(int idx) {
        try {
            return manifest.getJSONArray("students").getJSONObject(idx);
        } catch (JSONException e) {
            return null;
        }
    }

    synchronized int studentCount() {
        return manifest == null ? 0 : manifest.optJSONArray("students").length();
    }

    synchronized int indexOfSid(String sid) {
        Integer i = bySid.get(sid == null ? "" : sid.trim().toUpperCase(Locale.ROOT));
        return i == null ? -1 : i;
    }

    synchronized int indexOfId(long id) {
        if (manifest == null) return -1;
        JSONArray st = manifest.optJSONArray("students");
        for (int i = 0; i < st.length(); i++) if (st.optJSONObject(i).optLong("id") == id) return i;
        return -1;
    }

    /** At most 8 wrong passwords per Student ID in 10 minutes. */
    /** Wrong tries allowed per Student ID in 10 minutes (passwords and 4-digit PINs alike). */
    static final int MAX_TRIES = 6;

    synchronized boolean locked(String sid) {
        long[] f = fails.get(sid);
        return f != null && f[0] >= MAX_TRIES && System.currentTimeMillis() - f[1] < 10 * 60 * 1000;
    }

    /** The teacher lets a locked-out student try again. */
    synchronized void unlock(String sid) {
        fails.remove(sid);
    }

    /** The students' name list for the login page: Student ID, name, class. */
    synchronized JSONArray studentList() throws JSONException {
        JSONArray out = new JSONArray();
        if (manifest == null) return out;
        JSONArray st = manifest.getJSONArray("students");
        for (int i = 0; i < st.length(); i++) {
            JSONObject s = st.getJSONObject(i);
            out.put(new JSONObject().put("sid", s.optString("sid")).put("name", s.optString("name"))
                    .put("cls", s.optString("cls")));
        }
        return out;
    }

    synchronized void failed(String sid) {
        long[] f = fails.get(sid);
        long now = System.currentTimeMillis();
        if (f == null || now - f[1] > 10 * 60 * 1000) f = new long[]{0, now};
        f[0]++;
        fails.put(sid, f);
    }

    synchronized String newToken(int idx) {
        String t = randomHex(16);
        try {
            state.getJSONObject("tokens").put(t, idx);
            rec(idx);
            persist();
        } catch (JSONException ignored) { }
        return t;
    }

    synchronized int tokenIndex(String t) {
        if (state == null || t == null) return -1;
        return state.optJSONObject("tokens").optInt(t, -1);
    }

    synchronized JSONObject rec(int idx) throws JSONException {
        JSONObject all = state.getJSONObject("students");
        JSONObject r = all.optJSONObject(String.valueOf(idx));
        if (r == null) {
            r = new JSONObject().put("state", "none");
            all.put(String.valueOf(idx), r);
        }
        return r;
    }

    synchronized void markPaper(int idx) {
        try {
            JSONObject r = rec(idx);
            if ("none".equals(r.optString("state"))) r.put("state", "paper");
            r.put("seen", System.currentTimeMillis() / 1000);
            persist();
        } catch (JSONException ignored) { }
    }

    /**
     * A result from the student's phone (Wi-Fi) or a QR code. Checked against
     * the student's key; a submitted result is never replaced by an earlier,
     * unsubmitted one. Returns an error message or null.
     */
    synchronized String result(int idx, long started, long submitted, String answers, String mac, boolean fin, String via) {
        JSONObject st = student(idx);
        if (st == null) return "Not a student in this exam.";
        String want = Lock.hmac16(st.optString("key"),
                Lock.message(manifest.optString("nonce"), st.optLong("id"), started, submitted, answers));
        if (want.isEmpty() || !want.equals(mac)) return "This result was changed or is incomplete.";
        if (answers.length() != st.optInt("n")) return "This result does not match the paper.";
        try {
            JSONObject r = rec(idx);
            if (r.optBoolean("final") && !fin) return null;           // keep the submitted one
            int answered = 0;
            for (int i = 0; i < answers.length(); i++) if (answers.charAt(i) != '-') answered++;
            r.put("state", fin ? "done" : "writing").put("final", fin).put("answers", answers).put("mac", mac)
             .put("started", started).put("submitted", submitted).put("answered", answered)
             .put("seen", System.currentTimeMillis() / 1000);
            if (fin && !r.has("via")) r.put("via", via);
            persist();
        } catch (JSONException e) {
            return "Could not save.";
        }
        return null;
    }

    synchronized byte[] lockedPaper(int idx) throws IOException {
        File f = new File(pkgDir(), "papers/" + idx + ".json");
        return Lock.apply(lockKey, readBytes(f));
    }

    synchronized String code() { return state == null ? "" : state.optString("code"); }
    synchronized String lockNonce() { return state == null ? "" : state.optString("lock"); }

    // ---- views ------------------------------------------------------------------
    synchronized JSONObject teacherState() throws JSONException {
        JSONObject out = new JSONObject();
        out.put("loaded", manifest != null);
        if (manifest == null) return out;
        out.put("exam", manifest.getJSONObject("exam"));
        out.put("code", code());
        JSONArray rows = new JSONArray();
        JSONArray st = manifest.getJSONArray("students");
        int results = 0;
        for (int i = 0; i < st.length(); i++) {
            JSONObject s = st.getJSONObject(i);
            JSONObject r = rec(i);
            if (r.has("answers")) results++;
            rows.put(new JSONObject().put("name", s.optString("name")).put("sid", s.optString("sid"))
                    .put("n", s.optInt("n")).put("state", r.optString("state", "none"))
                    .put("answered", r.optInt("answered")).put("via", r.optString("via", ""))
                    .put("locked", locked(s.optString("sid").trim().toUpperCase(Locale.ROOT))));
        }
        out.put("students", rows);
        out.put("results", results);
        return out;
    }

    /** The results file the teacher uploads on the website. */
    synchronized JSONObject export() throws JSONException {
        JSONObject out = new JSONObject();
        out.put("format", "examkit-results-1");
        out.put("nonce", manifest.getString("nonce"));
        out.put("exam_id", manifest.getJSONObject("exam").optLong("id"));
        out.put("exported", System.currentTimeMillis() / 1000);
        JSONArray res = new JSONArray();
        JSONArray st = manifest.getJSONArray("students");
        for (int i = 0; i < st.length(); i++) {
            JSONObject r = rec(i);
            if (!r.has("answers")) continue;
            res.put(new JSONObject().put("s", st.getJSONObject(i).optLong("id"))
                    .put("started", r.optLong("started")).put("submitted", r.optLong("submitted"))
                    .put("answers", r.optString("answers")).put("mac", r.optString("mac"))
                    .put("final", r.optBoolean("final")).put("via", r.optString("via", "wifi")));
        }
        out.put("results", res);
        return out;
    }

    private void persist() {
        if (manifest == null || state == null) return;
        File f = stateFile(), tmp = new File(f.getPath() + ".tmp");
        try (OutputStream o = new FileOutputStream(tmp)) {
            o.write(state.toString().getBytes(StandardCharsets.UTF_8));
        } catch (IOException e) {
            return;
        }
        if (!tmp.renameTo(f)) {
            f.delete();
            tmp.renameTo(f);
        }
    }

    // ---- helpers ----------------------------------------------------------------
    static String randomHex(int bytes) {
        byte[] b = new byte[bytes];
        RNG.nextBytes(b);
        return Lock.hex(b);
    }

    static byte[] readBytes(File f) throws IOException {
        try (InputStream in = new FileInputStream(f)) {
            byte[] buf = new byte[(int) f.length()];
            int off = 0, r;
            while (off < buf.length && (r = in.read(buf, off, buf.length - off)) > 0) off += r;
            return buf;
        }
    }

    static String read(File f) throws IOException {
        return new String(readBytes(f), StandardCharsets.UTF_8);
    }

    static void deleteTree(File f) {
        if (f == null || !f.exists()) return;
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) deleteTree(k);
        f.delete();
    }

    /** Reads at most {@code left} bytes from the request body. */
    static final class LimitedStream extends InputStream {
        private final InputStream in;
        private long left;

        LimitedStream(InputStream in, long left) { this.in = in; this.left = left; }

        @Override public int read() throws IOException {
            if (left <= 0) return -1;
            int b = in.read();
            if (b >= 0) left--;
            return b;
        }

        @Override public int read(byte[] b, int off, int len) throws IOException {
            if (left <= 0) return -1;
            int r = in.read(b, off, (int) Math.min(len, left));
            if (r > 0) left -= r;
            return r;
        }
    }
}
