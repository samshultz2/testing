package com.edusyncra.examkit;

import java.io.BufferedOutputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.ServerSocket;
import java.net.Socket;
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
 * A tiny HTTP/1.1 server for the hotspot test: students' phones open a test
 * page, download a test "paper" and send a test result back. No libraries.
 *
 * Routes:
 *   GET  /          the student test page
 *   GET  /paper?kb= a test download (default 1024 KB) to time the hotspot
 *   POST /result    a test result (stored in memory and in a file)
 *   GET  /status    JSON counts
 */
public final class KitServer {
    public static final int PORT = 8080;
    private static final int MAX_BODY = 64 * 1024;

    private static KitServer instance;

    private final File dataDir;
    private ServerSocket socket;
    private ExecutorService pool;
    private volatile boolean running;

    private final Set<String> clients = Collections.synchronizedSet(new HashSet<String>());
    private final List<String> results = Collections.synchronizedList(new ArrayList<String>());
    private volatile long requests;
    private volatile long bytesOut;

    private KitServer(File dataDir) {
        this.dataDir = dataDir;
    }

    public static synchronized KitServer get(File dataDir) {
        if (instance == null) instance = new KitServer(dataDir);
        return instance;
    }

    public static synchronized KitServer peek() {
        return instance;
    }

    public boolean isRunning() { return running; }
    public int clientCount() { return clients.size(); }
    public long requestCount() { return requests; }
    public long bytesServed() { return bytesOut; }

    public List<String> lastResults(int n) {
        synchronized (results) {
            int from = Math.max(0, results.size() - n);
            List<String> out = new ArrayList<>(results.subList(from, results.size()));
            Collections.reverse(out);
            return out;
        }
    }

    public int resultCount() { return results.size(); }

    public synchronized void start() throws IOException {
        if (running) return;
        socket = new ServerSocket();
        socket.setReuseAddress(true);
        socket.bind(new java.net.InetSocketAddress((InetAddress) null, PORT), 128);
        pool = Executors.newFixedThreadPool(24);
        running = true;
        Thread acceptor = new Thread(() -> {
            while (running) {
                try {
                    final Socket s = socket.accept();
                    s.setSoTimeout(30000);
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

    // ------------------------------------------------------------------
    private void handle(Socket s) {
        try (Socket sock = s) {
            InputStream in = sock.getInputStream();
            OutputStream out = new BufferedOutputStream(sock.getOutputStream(), 32 * 1024);
            String ip = sock.getInetAddress().getHostAddress();
            // one request per connection keeps this simple and robust
            String head = readHead(in);
            if (head == null) return;
            requests++;
            clients.add(ip);
            String[] lines = head.split("\r\n");
            String[] first = lines[0].split(" ");
            if (first.length < 2) { send(out, 400, "text/plain", bytes("Bad request")); return; }
            String method = first[0];
            String target = first[1];
            String path = target.contains("?") ? target.substring(0, target.indexOf('?')) : target;
            String query = target.contains("?") ? target.substring(target.indexOf('?') + 1) : "";
            int length = 0;
            for (String l : lines) {
                int c = l.indexOf(':');
                if (c > 0 && l.substring(0, c).trim().equalsIgnoreCase("content-length")) {
                    try { length = Integer.parseInt(l.substring(c + 1).trim()); } catch (NumberFormatException ignored) { }
                }
            }
            if ("GET".equals(method) && "/".equals(path)) {
                send(out, 200, "text/html; charset=utf-8", bytes(Page.student()));
            } else if ("GET".equals(method) && "/paper".equals(path)) {
                int kb = 1024;
                for (String kv : query.split("&")) {
                    if (kv.startsWith("kb=")) {
                        try { kb = Math.max(1, Math.min(20480, Integer.parseInt(kv.substring(3)))); } catch (NumberFormatException ignored) { }
                    }
                }
                sendBlob(out, kb * 1024);
            } else if ("POST".equals(method) && "/result".equals(path)) {
                if (length <= 0 || length > MAX_BODY) { send(out, 413, "application/json", bytes("{\"ok\":false}")); return; }
                byte[] body = readBody(in, length);
                String text = new String(body, StandardCharsets.UTF_8);
                String stamp = new java.text.SimpleDateFormat("HH:mm:ss", Locale.US).format(new java.util.Date());
                String line = stamp + "  " + ip + "  " + (text.length() > 200 ? text.substring(0, 200) + "…" : text);
                results.add(line);
                appendToFile(stamp + "\t" + ip + "\t" + text.replace('\n', ' ') + "\n");
                send(out, 200, "application/json", bytes("{\"ok\":true,\"n\":" + results.size() + "}"));
            } else if ("GET".equals(method) && "/status".equals(path)) {
                String json = "{\"clients\":" + clients.size() + ",\"results\":" + results.size()
                        + ",\"requests\":" + requests + "}";
                send(out, 200, "application/json", bytes(json));
            } else {
                send(out, 404, "text/plain", bytes("Not found"));
            }
            out.flush();
        } catch (IOException ignored) {
        }
    }

    private static String readHead(InputStream in) throws IOException {
        ByteArrayOutputStream buf = new ByteArrayOutputStream();
        int prev3 = -1, prev2 = -1, prev1 = -1, b;
        while ((b = in.read()) != -1) {
            buf.write(b);
            if (prev3 == '\r' && prev2 == '\n' && prev1 == '\r' && b == '\n') break;
            prev3 = prev2; prev2 = prev1; prev1 = b;
            if (buf.size() > 16 * 1024) return null;
        }
        if (buf.size() == 0) return null;
        return buf.toString("ISO-8859-1");
    }

    private static byte[] readBody(InputStream in, int length) throws IOException {
        byte[] body = new byte[length];
        int off = 0;
        while (off < length) {
            int r = in.read(body, off, length - off);
            if (r < 0) break;
            off += r;
        }
        return body;
    }

    private void send(OutputStream out, int code, String type, byte[] body) throws IOException {
        String reason = code == 200 ? "OK" : code == 404 ? "Not Found" : code == 413 ? "Too Large" : "Bad Request";
        String head = "HTTP/1.1 " + code + " " + reason + "\r\n"
                + "Content-Type: " + type + "\r\n"
                + "Content-Length: " + body.length + "\r\n"
                + "Cache-Control: no-store\r\n"
                + "Connection: close\r\n\r\n";
        out.write(head.getBytes(StandardCharsets.ISO_8859_1));
        out.write(body);
        bytesOut += body.length;
    }

    private void sendBlob(OutputStream out, int size) throws IOException {
        String head = "HTTP/1.1 200 OK\r\nContent-Type: application/octet-stream\r\nContent-Length: " + size
                + "\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n";
        out.write(head.getBytes(StandardCharsets.ISO_8859_1));
        byte[] chunk = new byte[16 * 1024];
        for (int i = 0; i < chunk.length; i++) chunk[i] = (byte) ('a' + (i % 26));
        int left = size;
        while (left > 0) {
            int n = Math.min(left, chunk.length);
            out.write(chunk, 0, n);
            left -= n;
        }
        bytesOut += size;
    }

    private synchronized void appendToFile(String line) {
        try (FileOutputStream f = new FileOutputStream(new File(dataDir, "test-results.txt"), true)) {
            f.write(line.getBytes(StandardCharsets.UTF_8));
        } catch (IOException ignored) {
        }
    }

    private static byte[] bytes(String s) {
        return s.getBytes(StandardCharsets.UTF_8);
    }
}
