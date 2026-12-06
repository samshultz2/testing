package com.edusyncra.examkit;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.NetworkInterface;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * The kit's web server (plain Java, no libraries beyond org.json, which
 * Android ships). Students reach it over the hotspot; the teacher's pages
 * under /t answer only to the phone itself.
 *
 * Students:  GET /  · GET /api/info · GET /api/students · POST /api/login · GET /api/paper · POST /api/sync
 *            GET /app/... (web app, MathJax) · GET /a/... (figures)
 * Teacher:   GET /t · GET /t/api/state · POST /t/api/import · POST /t/api/qr · GET /t/api/export
 */
public final class KitServer {
    public static final int PORT = 8080;
    private static final int MAX_JSON = 256 * 1024;
    private static final long MAX_IMPORT = 400L * 1024 * 1024;

    private static KitServer instance;

    final Kit kit;
    private ServerSocket socket;
    private ExecutorService pool;
    private volatile boolean running;
    private final Set<String> clients = Collections.synchronizedSet(new HashSet<String>());
    private volatile long bytesOut;

    private KitServer(File dataDir) {
        this.kit = new Kit(dataDir);
    }

    public static synchronized KitServer get(File dataDir) {
        if (instance == null) instance = new KitServer(dataDir);
        return instance;
    }

    public static synchronized KitServer peek() { return instance; }

    public boolean isRunning() { return running; }

    // ---- "Only my hotspot" ---------------------------------------------------------
    // The IPv4 networks of the Wi-Fi the phone itself is connected to (a router),
    // as {network, mask}, reported by the Android service from ConnectivityManager.
    // With the switch on, devices on those networks are refused; the phone's own
    // hotspot is never one of them.
    private volatile List<int[]> routerNets = new ArrayList<>();

    public void setRouterNets(List<int[]> nets) { routerNets = nets == null ? new ArrayList<int[]>() : nets; }

    public List<String> routerNetNames() {
        List<String> out = new ArrayList<>();
        for (int[] n : routerNets) out.add(ipString(n[0]) + "/" + Integer.bitCount(n[1]));
        return out;
    }

    /** "a.b.c.d/len" → {network, mask}, or null. */
    public static int[] parseNet(String cidr) {
        try {
            String[] p = cidr.trim().split("/");
            int len = Integer.parseInt(p[1]);
            int mask = len == 0 ? 0 : -1 << (32 - len);
            return new int[]{ipInt(InetAddress.getByName(p[0])) & mask, mask};
        } catch (Exception e) {
            return null;
        }
    }

    static int ipInt(InetAddress a) {
        byte[] b = a.getAddress();
        if (b.length != 4) return 0;
        return (b[0] & 0xff) << 24 | (b[1] & 0xff) << 16 | (b[2] & 0xff) << 8 | (b[3] & 0xff);
    }

    static String ipString(int v) {
        return ((v >>> 24) & 0xff) + "." + ((v >>> 16) & 0xff) + "." + ((v >>> 8) & 0xff) + "." + (v & 0xff);
    }

    private boolean onRouter(InetAddress a) {
        if (!(a instanceof Inet4Address)) return false;
        int ip = ipInt(a);
        for (int[] n : routerNets) if ((ip & n[1]) == n[0]) return true;
        return false;
    }

    private void notOnHotspot(OutputStream out) throws IOException {
        String html = "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
                + "<title>Exam Kit</title><body style='font-family:system-ui,sans-serif;background:#eef2ff;margin:0'>"
                + "<div style='max-width:28rem;margin:3rem auto;background:#fff;border-radius:18px;padding:1.4rem;text-align:center'>"
                + "<h2 style='margin:.2rem 0 .5rem'>Join the teacher's hotspot</h2>"
                + "<p style='color:#475569;line-height:1.5'>This exam only opens on the teacher's own Wi-Fi hotspot, not on this network. "
                + "Connect to the teacher's hotspot and open the address again.</p></div></body>";
        send(out, 403, "text/html; charset=utf-8", html.getBytes(StandardCharsets.UTF_8), "no-store");
    }
    public int clientCount() { return clients.size(); }
    public long bytesServed() { return bytesOut; }

    public synchronized void start() throws IOException {
        if (running) return;
        socket = new ServerSocket();
        socket.setReuseAddress(true);
        socket.bind(new InetSocketAddress((InetAddress) null, PORT), 256);
        pool = Executors.newFixedThreadPool(32);
        running = true;
        Thread acceptor = new Thread(() -> {
            while (running) {
                try {
                    final Socket s = socket.accept();
                    s.setSoTimeout(60000);
                    pool.execute(() -> handle(s));
                } catch (IOException e) {
                    if (!running) break;
                }
            }
        }, "kit-accept");
        acceptor.start();
    }

    public synchronized void stop() {
        running = false;
        try { if (socket != null) socket.close(); } catch (IOException ignored) { }
        if (pool != null) pool.shutdownNow();
    }

    // ---- request handling ---------------------------------------------------------
    private static final class Req {
        String method, path, query = "", origin = "";
        long length;
        InputStream body;
        boolean local;
        String ip;

        String param(String name) {
            for (String kv : query.split("&")) {
                int i = kv.indexOf('=');
                if (i > 0 && kv.substring(0, i).equals(name)) {
                    try { return URLDecoder.decode(kv.substring(i + 1), "UTF-8"); } catch (Exception e) { return ""; }
                }
            }
            return null;
        }
    }

    private void handle(Socket s) {
        try (Socket sock = s) {
            InputStream in = new BufferedInputStream(sock.getInputStream(), 16 * 1024);
            OutputStream out = new BufferedOutputStream(sock.getOutputStream(), 64 * 1024);
            String head = readHead(in);
            if (head == null) return;
            String[] lines = head.split("\r\n");
            String[] first = lines[0].split(" ");
            if (first.length < 2) { text(out, 400, "Bad request"); out.flush(); return; }
            Req r = new Req();
            r.method = first[0];
            String target = first[1];
            int q = target.indexOf('?');
            r.path = q >= 0 ? target.substring(0, q) : target;
            if (q >= 0) r.query = target.substring(q + 1);
            for (String l : lines) {
                int c = l.indexOf(':');
                if (c > 0 && l.substring(0, c).trim().equalsIgnoreCase("content-length")) {
                    try { r.length = Long.parseLong(l.substring(c + 1).trim()); } catch (NumberFormatException ignored) { }
                }
                if (c > 0 && l.substring(0, c).trim().equalsIgnoreCase("origin")) r.origin = l.substring(c + 1).trim();
            }
            r.body = in;
            r.local = sock.getInetAddress().isLoopbackAddress();
            r.ip = sock.getInetAddress().getHostAddress();
            if (!r.local && kit.hotspotOnly() && onRouter(sock.getInetAddress())) {
                notOnHotspot(out);
                out.flush();
                return;
            }
            if (!r.local) clients.add(r.ip);
            try {
                route(r, out);
            } catch (JSONException e) {
                json(out, 400, new JSONObject().put("ok", false).put("error", "Bad request"));
            }
            out.flush();
        } catch (IOException | JSONException ignored) {
        }
    }

    private void route(Req r, OutputStream out) throws IOException, JSONException {
        String p = r.path;
        if (p.equals("/t") || p.startsWith("/t/")) {
            if (!r.local) { text(out, 403, "This page only opens on the teacher's phone."); return; }
            teacher(r, out);
            return;
        }
        if ("GET".equals(r.method)) {
            if (p.equals("/") || p.equals("/index.html")) {
                if (!staticFile(out, "app/student.html", false)) text(out, 503, "The teacher has not loaded the exam yet.");
                return;
            }
            if (p.equals("/api/info")) { info(out); return; }
            if (p.equals("/api/students")) {
                json(out, 200, new JSONObject().put("ok", kit.loaded()).put("students", kit.studentList()));
                return;
            }
            if (p.equals("/api/paper")) { paper(r, out); return; }
            if (p.startsWith("/app/") || p.startsWith("/a/")) {
                if (!staticFile(out, p.substring(1), true)) text(out, 404, "Not found");
                return;
            }
        } else if ("POST".equals(r.method)) {
            if (p.equals("/api/login")) { login(r, out); return; }
            if (p.equals("/api/sync")) { sync(r, out); return; }
        }
        text(out, 404, "Not found");
    }

    // ---- students -------------------------------------------------------------
    private void info(OutputStream out) throws IOException, JSONException {
        JSONObject o = new JSONObject().put("ready", kit.loaded());
        if (kit.loaded()) o.put("exam", kit.manifest().getJSONObject("exam"));
        json(out, 200, o);
    }

    private void login(Req r, OutputStream out) throws IOException, JSONException {
        JSONObject b = body(r);
        if (b == null) { json(out, 400, err("Bad request")); return; }
        if (!kit.loaded()) { json(out, 200, err("The teacher has not loaded the exam yet.")); return; }
        String sid = b.optString("sid").trim().toUpperCase(Locale.ROOT);
        if (kit.locked(sid)) { json(out, 200, err("Too many wrong tries. Wait 10 minutes or ask your teacher to unlock you.")); return; }
        int idx = kit.indexOfSid(sid);
        JSONObject st = idx < 0 ? null : kit.student(idx);
        // The same answer, after the same amount of work, whether the Student ID
        // is in the exam or not — so guessing IDs tells nobody which exist.
        String pw = b.optString("pw");
        // The 4-digit exam PIN from the student's slip, or the portal password.
        boolean ok = (st != null && checkPin(st, pw))
                || (checkPassword(st != null ? st.optString("pw") : DUMMY_HASH, pw) && st != null);
        if (!ok) {
            kit.failed(sid);
            json(out, 200, err(kit.locked(sid) ? "Too many wrong tries. Wait 10 minutes or ask your teacher to unlock you."
                    : "Wrong Student ID, password or PIN."));
            return;
        }
        JSONObject m = kit.manifest();
        JSONObject o = new JSONObject().put("ok", true).put("t", kit.newToken(idx)).put("i", idx)
                .put("id", st.getLong("id")).put("name", st.optString("name")).put("key", st.optString("key"))
                .put("nonce", m.getString("nonce")).put("lock", kit.lockNonce())
                .put("minutes", m.getJSONObject("exam").optInt("minutes", 120))
                .put("exam", m.getJSONObject("exam").optString("name")).put("n", st.optInt("n"))
                .put("assets", st.optJSONArray("assets") == null ? new JSONArray() : st.getJSONArray("assets"))
                .put("prefetch", prefetch());
        json(out, 200, o);
    }

    /** The PIN printed on the student's slip: the package holds
     *  sha256("examkit-pin|nonce|id|PIN") (utils/mock_jamb_offline.pin_hash). */
    private boolean checkPin(JSONObject st, String pin) {
        String want = st.optString("pin");
        if (want.isEmpty() || pin == null || !pin.matches("\\d{4}")) return false;
        try {
            String msg = "examkit-pin|" + kit.manifest().getString("nonce") + "|" + st.getLong("id") + "|" + pin;
            byte[] d = java.security.MessageDigest.getInstance("SHA-256").digest(msg.getBytes(StandardCharsets.UTF_8));
            StringBuilder h = new StringBuilder();
            for (byte x : d) h.append(String.format("%02x", x & 0xff));
            return java.security.MessageDigest.isEqual(h.toString().getBytes(StandardCharsets.US_ASCII),
                    want.toLowerCase(Locale.ROOT).getBytes(StandardCharsets.US_ASCII));
        } catch (Exception e) {
            return false;
        }
    }

    // A real scrypt hash (of a random password) checked when the Student ID is unknown.
    private static final String DUMMY_HASH =
            "scrypt:8192:8:1$57h5ASPY2Z9GOHyc$86d637229d25814e41ad96ebb047f281293d28bead666ed686227009111e286139686e23587e6df37e74a65ee12ace55c100dd246a3dceac825921c427685746";

    // Each scrypt check briefly needs ~8 MB; a class logging in together on a
    // phone must not run dozens at once (Android gives an app a few hundred MB).
    private final java.util.concurrent.Semaphore pwSlots = new java.util.concurrent.Semaphore(3, true);

    private boolean checkPassword(String hash, String password) {
        try {
            pwSlots.acquire();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return false;
        }
        try {
            return Scrypt.check(hash, password);
        } finally {
            pwSlots.release();
        }
    }

    /** MathJax and its fonts, so a phone has them before it leaves the Wi-Fi. */
    private JSONArray prefetch() {
        JSONArray a = new JSONArray();
        a.put("/app/mathjax/tex-mml-chtml.js");
        File fonts = new File(kit.pkgDir(), "app/mathjax/output/chtml/fonts/woff-v2");
        String[] names = fonts.list();
        if (names != null) {
            java.util.Arrays.sort(names);
            for (String n : names) a.put("/app/mathjax/output/chtml/fonts/woff-v2/" + n);
        }
        return a;
    }

    private void paper(Req r, OutputStream out) throws IOException {
        int idx = kit.tokenIndex(r.param("t"));
        if (idx < 0) { text(out, 401, "Log in again."); return; }
        byte[] b = kit.lockedPaper(idx);
        kit.markPaper(idx);
        send(out, 200, "application/octet-stream", b, "no-store");
    }

    private void sync(Req r, OutputStream out) throws IOException, JSONException {
        JSONObject b = body(r);
        if (b == null) { json(out, 400, err("Bad request")); return; }
        int idx = kit.tokenIndex(b.optString("t"));
        if (idx < 0) { json(out, 200, err("Log in again.")); return; }
        String e = kit.result(idx, b.optLong("started"), b.optLong("submitted"), b.optString("answers"),
                b.optString("mac"), b.optBoolean("final"), "wifi");
        json(out, 200, e == null ? new JSONObject().put("ok", true) : err(e));
    }

    // ---- teacher (only on this phone) --------------------------------------------------
    private void teacher(Req r, OutputStream out) throws IOException, JSONException {
        String p = r.path;
        if ("GET".equals(r.method) && (p.equals("/t") || p.equals("/t/"))) {
            if (!staticFile(out, "app/teacher.html", false)) text(out, 500, "The kit's teacher page is missing.");
            return;
        }
        if ("GET".equals(r.method) && p.equals("/t/api/state")) {
            JSONObject s = kit.teacherState();
            // Hotspot addresses first; the router Wi-Fi's are listed apart (and
            // left out while "Only my hotspot" is on, since they're refused then).
            JSONArray ips = new JSONArray(), routerIps = new JSONArray();
            for (String ip : addresses()) {
                if (onRouter(InetAddress.getByName(ip))) {
                    if (!kit.hotspotOnly()) routerIps.put(ip);
                } else {
                    ips.put(ip);
                }
            }
            s.put("router_addresses", routerIps);
            JSONArray nets = new JSONArray();
            for (String n : routerNetNames()) nets.put(n);
            s.put("hotspot_only", kit.hotspotOnly()).put("router_nets", nets);
            s.put("addresses", ips).put("port", PORT).put("phones", clients.size());
            if (kit.loaded()) s.put("origin", kit.manifest().optString("origin"));
            json(out, 200, s);
            return;
        }
        if ("POST".equals(r.method) && p.equals("/t/api/unlock")) {
            JSONObject b = body(r);
            String sid = b == null ? "" : b.optString("sid").trim().toUpperCase(Locale.ROOT);
            kit.unlock(sid);
            json(out, 200, new JSONObject().put("ok", true));
            return;
        }
        if ("POST".equals(r.method) && p.equals("/t/api/import")) {
            if (r.length <= 0 || r.length > MAX_IMPORT) { json(out, 413, err("The package is too large.")); return; }
            String e = kit.importZip(r.body, r.length);
            json(out, 200, e == null ? new JSONObject().put("ok", true) : err(e));
            return;
        }
        if ("POST".equals(r.method) && p.equals("/t/api/settings")) {
            JSONObject b = body(r);
            if (b == null) { json(out, 400, err("Bad request")); return; }
            if (b.has("hotspot_only")) kit.setHotspotOnly(b.optBoolean("hotspot_only"));
            json(out, 200, new JSONObject().put("ok", true).put("hotspot_only", kit.hotspotOnly()));
            return;
        }
        if ("POST".equals(r.method) && p.equals("/t/api/qr")) {
            JSONObject b = body(r);
            json(out, 200, qr(b == null ? "" : b.optString("text")));
            return;
        }
        if (p.equals("/t/api/export")) {
            // The school's website, open in this phone's browser, may fetch the
            // results file to upload it in one tap: CORS for that one origin only
            // (named in the package), plus Chrome's private-network preflight.
            String cors = "";
            boolean self = r.origin.equals("http://127.0.0.1:" + PORT) || r.origin.equals("http://localhost:" + PORT);
            if (!r.origin.isEmpty() && !self) {
                String allowed = kit.loaded() ? kit.manifest().optString("origin") : "";
                if (allowed.isEmpty() || !allowed.equalsIgnoreCase(r.origin)) {
                    text(out, 403, "Not allowed from that site.");
                    return;
                }
                cors = "Access-Control-Allow-Origin: " + allowed + "\r\nVary: Origin\r\n"
                        + "Access-Control-Allow-Private-Network: true\r\n";
            }
            if ("OPTIONS".equals(r.method)) {
                String h = "HTTP/1.1 204 No Content\r\n" + cors + "Access-Control-Allow-Methods: GET\r\n"
                        + "Access-Control-Max-Age: 600\r\nContent-Length: 0\r\nConnection: close\r\n\r\n";
                out.write(h.getBytes(StandardCharsets.ISO_8859_1));
                return;
            }
            if (!"GET".equals(r.method)) { text(out, 405, "GET only"); return; }
            if (!kit.loaded()) { text(out, 404, "No exam loaded."); return; }
            JSONObject ex = kit.export();
            String name = "mock-results-" + ex.optLong("exam_id") + "-" + new java.text.SimpleDateFormat("yyyyMMdd-HHmm", Locale.ROOT)
                    .format(new java.util.Date()) + ".json";
            byte[] body = ex.toString().getBytes(StandardCharsets.UTF_8);
            String headers = "HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: " + body.length
                    + "\r\nContent-Disposition: attachment; filename=\"" + name + "\"\r\nCache-Control: no-store\r\n"
                    + cors + "Connection: close\r\n\r\n";
            out.write(headers.getBytes(StandardCharsets.ISO_8859_1));
            out.write(body);
            return;
        }
        if ("GET".equals(r.method) && p.startsWith("/t/app/")) {
            if (!staticFile(out, p.substring(3), true)) text(out, 404, "Not found");
            return;
        }
        text(out, 404, "Not found");
    }

    /** "EK1.nonce.studentid.started36.submitted36.answers.mac" from a student's screen. */
    private JSONObject qr(String text) throws JSONException {
        if (!kit.loaded()) return err("Load the exam first.");
        String[] p = text.trim().split("\\.");
        if (p.length != 7 || !"EK1".equals(p[0])) return err("That is not a result code from this exam.");
        if (!p[1].equals(kit.manifest().optString("nonce"))) return err("That code is for a different exam.");
        try {
            long id = Long.parseLong(p[2]);
            int idx = kit.indexOfId(id);
            if (idx < 0) return err("That student is not in this exam.");
            String e = kit.result(idx, Long.parseLong(p[3], 36), Long.parseLong(p[4], 36), p[5], p[6], true, "qr");
            if (e != null) return err(e);
            return new JSONObject().put("ok", true).put("name", kit.student(idx).optString("name"));
        } catch (NumberFormatException e) {
            return err("That code could not be read. Scan it again.");
        }
    }

    // ---- files --------------------------------------------------------------------
    /** A file from the loaded package, else from the kit's own copy (builtin). */
    private boolean staticFile(OutputStream out, String rel, boolean cache) throws IOException {
        if (rel.contains("..") || rel.contains("\\")) return false;
        // The teacher's pages always come from the app itself (they must match
        // this kit's API, whatever package is loaded); students' pages come
        // from the package, so they update with the website.
        String inApp = rel.startsWith("app/") ? rel.substring(4) : rel;
        boolean teacherFile = inApp.equals("teacher.html") || inApp.equals("teacher.js");
        // /app/builtin/... : the app's own copy of a shared file (the teacher page
        // uses it for kit.css, whatever an older package carries).
        if (inApp.startsWith("builtin/")) { inApp = inApp.substring(8); rel = "app/" + inApp; teacherFile = true; }
        File f = teacherFile ? new File(kit.builtinDir(), inApp) : new File(kit.pkgDir(), rel);
        if (!f.isFile()) f = teacherFile ? new File(kit.pkgDir(), rel) : new File(kit.builtinDir(), inApp);
        if (!f.isFile()) return false;
        long len = f.length();
        // Only MathJax and the figures are kept by the browser (students need them
        // offline, and they never change). The kit's own pages, scripts and styles
        // are checked on every load, so a new app or package version is used at
        // once instead of a stale copy from an earlier visit.
        boolean keep = cache && (rel.startsWith("app/mathjax/") || rel.startsWith("a/"));
        String head = "HTTP/1.1 200 OK\r\nContent-Type: " + type(f.getName()) + "\r\nContent-Length: " + len
                + "\r\nCache-Control: " + (keep ? "public, max-age=86400" : "no-cache") + "\r\nConnection: close\r\n\r\n";
        out.write(head.getBytes(StandardCharsets.ISO_8859_1));
        byte[] buf = new byte[32 * 1024];
        try (InputStream in = new FileInputStream(f)) {
            int r;
            while ((r = in.read(buf)) > 0) out.write(buf, 0, r);
        }
        bytesOut += len;
        return true;
    }

    private static String type(String name) {
        String n = name.toLowerCase(Locale.ROOT);
        if (n.endsWith(".html")) return "text/html; charset=utf-8";
        if (n.endsWith(".js")) return "text/javascript; charset=utf-8";
        if (n.endsWith(".css")) return "text/css; charset=utf-8";
        if (n.endsWith(".json")) return "application/json";
        if (n.endsWith(".png")) return "image/png";
        if (n.endsWith(".jpg") || n.endsWith(".jpeg")) return "image/jpeg";
        if (n.endsWith(".gif")) return "image/gif";
        if (n.endsWith(".svg")) return "image/svg+xml";
        if (n.endsWith(".webp")) return "image/webp";
        if (n.endsWith(".woff")) return "font/woff";
        if (n.endsWith(".woff2")) return "font/woff2";
        return "application/octet-stream";
    }

    /** IPv4 addresses students can use, the hotspot's first. */
    public static List<String> addresses() {
        List<String> first = new ArrayList<>(), rest = new ArrayList<>();
        try {
            for (NetworkInterface ni : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (!ni.isUp() || ni.isLoopback()) continue;
                String name = ni.getName().toLowerCase(Locale.ROOT);
                if (name.startsWith("rmnet") || name.startsWith("ccmni") || name.startsWith("dummy") || name.startsWith("tun")) continue;
                for (InetAddress a : Collections.list(ni.getInetAddresses())) {
                    if (!(a instanceof Inet4Address) || a.isLoopbackAddress()) continue;
                    boolean ap = name.startsWith("ap") || name.startsWith("swlan") || name.startsWith("wlan1") || name.contains("softap");
                    (ap ? first : rest).add(a.getHostAddress());
                }
            }
        } catch (Exception ignored) {
        }
        first.addAll(rest);
        return first;
    }

    // ---- HTTP helpers -------------------------------------------------------------------
    private static JSONObject err(String m) throws JSONException {
        return new JSONObject().put("ok", false).put("error", m);
    }

    private static JSONObject body(Req r) throws IOException {
        if (r.length <= 0 || r.length > MAX_JSON) return null;
        byte[] b = new byte[(int) r.length];
        int off = 0;
        while (off < b.length) {
            int n = r.body.read(b, off, b.length - off);
            if (n < 0) break;
            off += n;
        }
        try {
            return new JSONObject(new String(b, 0, off, StandardCharsets.UTF_8));
        } catch (JSONException e) {
            return null;
        }
    }

    private static String readHead(InputStream in) throws IOException {
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        int a = -1, b = -1, c = -1, d;
        while ((d = in.read()) != -1) {
            buf.write(d);
            if (a == '\r' && b == '\n' && c == '\r' && d == '\n') break;
            a = b; b = c; c = d;
            if (buf.size() > 16 * 1024) return null;
        }
        return buf.size() == 0 ? null : buf.toString("ISO-8859-1");
    }

    private void json(OutputStream out, int code, JSONObject o) throws IOException {
        send(out, code, "application/json; charset=utf-8", o.toString().getBytes(StandardCharsets.UTF_8), "no-store");
    }

    private void text(OutputStream out, int code, String s) throws IOException {
        send(out, code, "text/plain; charset=utf-8", s.getBytes(StandardCharsets.UTF_8), "no-store");
    }

    private void send(OutputStream out, int code, String type, byte[] body, String cache) throws IOException {
        String reason = code == 200 ? "OK" : code == 401 ? "Unauthorized" : code == 403 ? "Forbidden"
                : code == 404 ? "Not Found" : code == 413 ? "Too Large" : code == 503 ? "Unavailable" : "Error";
        String head = "HTTP/1.1 " + code + " " + reason + "\r\nContent-Type: " + type + "\r\nContent-Length: " + body.length
                + "\r\nCache-Control: " + cache + "\r\nConnection: close\r\n\r\n";
        out.write(head.getBytes(StandardCharsets.ISO_8859_1));
        out.write(body);
        bytesOut += body.length;
    }
}
