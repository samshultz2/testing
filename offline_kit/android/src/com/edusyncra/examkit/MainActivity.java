package com.edusyncra.examkit;

import android.app.Activity;
import android.content.ComponentName;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.provider.Settings;
import android.util.TypedValue;
import android.view.Gravity;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** The teacher's screen for the hotspot test. Built in code: no layout files. */
public class MainActivity extends Activity {
    private static final int INDIGO = Color.parseColor("#4F46E5");
    private static final int INK = Color.parseColor("#0F172A");
    private static final int MUTED = Color.parseColor("#64748B");

    private final Handler ui = new Handler(Looper.getMainLooper());
    private TextView status, addresses, stats, recent;
    private Button toggle;

    private final Runnable tick = this::tickOnce;

    private void tickOnce() {
        refresh();
        ui.postDelayed(tick, 1000);
    }

    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (Build.VERSION.SDK_INT >= 33) {
            requestPermissions(new String[]{"android.permission.POST_NOTIFICATIONS"}, 1);
        }
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(Color.parseColor("#EEF2FF"));
        LinearLayout col = new LinearLayout(this);
        col.setOrientation(LinearLayout.VERTICAL);
        int pad = dp(18);
        col.setPadding(pad, dp(28), pad, dp(28));
        scroll.addView(col);

        col.addView(text("Exam Kit", 26, INK, true));
        col.addView(text("Run a Mock JAMB with no internet: students' phones join this phone's hotspot.", 14, MUTED, false));

        LinearLayout server = card(col);
        status = text("", 16, INK, true);
        server.addView(status);
        toggle = button("Start", true);
        toggle.setOnClickListener(v -> toggleServer());
        server.addView(toggle);
        Button dash = button("Open teacher dashboard", false);
        dash.setOnClickListener(v -> openDashboard());
        server.addView(dash);
        server.addView(text("The dashboard is where you load the exam, see the start code, scan QR codes and save the results file.", 13, MUTED, false));

        LinearLayout live = card(col);
        live.addView(text("Students open", 16, INK, true));
        addresses = text("", 22, INDIGO, true);
        addresses.setTextIsSelectable(true);
        live.addView(addresses);
        stats = text("", 15, INK, false);
        live.addView(stats);
        recent = text("", 13, MUTED, false);
        live.addView(recent);

        LinearLayout steps = card(col);
        steps.addView(text("On the day", 16, INK, true));
        steps.addView(text("1. Turn mobile data OFF and the hotspot ON.\n2. Press Start, then open the teacher dashboard.\n"
                + "3. Let students in about 10 at a time: they join the hotspot, open the address above and log in. "
                + "Once a student has their paper they can leave the Wi-Fi.\n"
                + "4. Write the start code on the board.\n5. Scan QR codes from anyone whose result did not arrive, then save the results file.", 14, INK, false));
        Button hotspot = button("Open hotspot settings", false);
        hotspot.setOnClickListener(v -> openHotspotSettings());
        steps.addView(hotspot);

        LinearLayout xiaomi = card(col);
        xiaomi.addView(text("Xiaomi / Redmi phones", 16, INK, true));
        xiaomi.addView(text("So the kit keeps working with the screen off: open the app settings, then "
                + "Battery saver → No restrictions, and turn Autostart on.", 14, INK, false));
        Button appSettings = button("Open app settings", false);
        appSettings.setOnClickListener(v -> {
            Intent i = new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:" + getPackageName()));
            startActivity(i);
        });
        xiaomi.addView(appSettings);

        setContentView(scroll);
    }

    @Override protected void onResume() { super.onResume(); ui.post(tick); }
    @Override protected void onPause() { super.onPause(); ui.removeCallbacks(tick); }

    private void toggleServer() {
        KitServer s = KitServer.peek();
        Intent i = new Intent(this, ServerService.class);
        if (s != null && s.isRunning()) {
            i.setAction(ServerService.ACTION_STOP);
            startService(i);
        } else {
            startForegroundService(i);
        }
        ui.postDelayed(this::refresh, 400);
    }

    private void refresh() {
        KitServer s = KitServer.peek();
        boolean on = s != null && s.isRunning();
        String err = ServerService.lastError();
        status.setText(on ? "● Running — students can connect" : (err.isEmpty() ? "○ Stopped" : "Could not start: " + err));
        status.setTextColor(on ? Color.parseColor("#15803D") : (err.isEmpty() ? MUTED : Color.parseColor("#DC2626")));
        toggle.setText(on ? "Stop" : "Start");
        List<String> ips = localAddresses();
        StringBuilder a = new StringBuilder();
        if (ips.isEmpty()) {
            a.append("Turn the hotspot on to get an address");
        } else {
            for (String ip : ips) a.append(a.length() > 0 ? "\n" : "").append("http://").append(ip).append(":").append(KitServer.PORT);
        }
        addresses.setText(a);
        addresses.setAlpha(on ? 1f : 0.45f);
        if (s == null) {
            stats.setText("Press Start.");
            recent.setText("");
            return;
        }
        String exam = "No exam loaded yet — open the teacher dashboard to load one.";
        try {
            if (s.kit.loaded()) {
                org.json.JSONObject t = s.kit.teacherState();
                int paper = 0, done = 0;
                org.json.JSONArray rows = t.getJSONArray("students");
                for (int i = 0; i < rows.length(); i++) {
                    String st = rows.getJSONObject(i).optString("state");
                    if (!"none".equals(st)) paper++;
                    if ("done".equals(st)) done++;
                }
                exam = t.getJSONObject("exam").optString("name") + "\nStart code: " + t.optString("code")
                        + "\n" + paper + " of " + rows.length() + " have their paper · " + done + " submitted";
            }
        } catch (Exception ignored) { }
        stats.setText(exam);
        recent.setText("Phones that have connected: " + s.clientCount()
                + " · sent " + String.format(java.util.Locale.US, "%.1f MB", s.bytesServed() / 1048576.0));
    }

    private void openDashboard() {
        KitServer s = KitServer.peek();
        if (s == null || !s.isRunning()) toggleServer();
        ui.postDelayed(() -> {
            Intent i = new Intent(Intent.ACTION_VIEW, Uri.parse("http://127.0.0.1:" + KitServer.PORT + "/t"));
            try { startActivity(i); } catch (Exception ignored) { }
        }, 600);
    }

    /** IPv4 addresses of this phone, hotspot-looking interfaces first. */
    private static List<String> localAddresses() {
        List<String> first = new ArrayList<>(), rest = new ArrayList<>();
        try {
            for (NetworkInterface ni : Collections.list(NetworkInterface.getNetworkInterfaces())) {
                if (!ni.isUp() || ni.isLoopback()) continue;
                String name = ni.getName().toLowerCase(java.util.Locale.US);
                if (name.startsWith("rmnet") || name.startsWith("ccmni") || name.startsWith("dummy") || name.startsWith("tun")) continue;
                for (InetAddress addr : Collections.list(ni.getInetAddresses())) {
                    if (!(addr instanceof Inet4Address) || addr.isLoopbackAddress()) continue;
                    String ip = addr.getHostAddress();
                    boolean ap = name.startsWith("ap") || name.startsWith("swlan") || name.startsWith("wlan1") || name.contains("softap");
                    (ap ? first : rest).add(ip);
                }
            }
        } catch (Exception ignored) {
        }
        first.addAll(rest);
        return first;
    }

    private void openHotspotSettings() {
        Intent t = new Intent();
        t.setComponent(new ComponentName("com.android.settings", "com.android.settings.TetherSettings"));
        try {
            startActivity(t);
        } catch (Exception e) {
            startActivity(new Intent(Settings.ACTION_WIRELESS_SETTINGS));
        }
    }

    // ---- tiny view helpers ---------------------------------------------
    private int dp(int v) {
        return (int) TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, getResources().getDisplayMetrics());
    }

    private TextView text(String s, int sp, int color, boolean bold) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(TypedValue.COMPLEX_UNIT_SP, sp);
        t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setPadding(0, dp(4), 0, dp(4));
        t.setLineSpacing(0, 1.15f);
        return t;
    }

    private Button button(String label, boolean primary) {
        Button b = new Button(this);
        b.setText(label);
        b.setAllCaps(false);
        b.setTextSize(TypedValue.COMPLEX_UNIT_SP, 16);
        b.setTypeface(Typeface.DEFAULT_BOLD);
        b.setTextColor(primary ? Color.WHITE : INDIGO);
        GradientDrawable bg = new GradientDrawable();
        bg.setCornerRadius(dp(14));
        bg.setColor(primary ? INDIGO : Color.parseColor("#EEF2FF"));
        b.setBackground(bg);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, dp(52));
        lp.topMargin = dp(10);
        b.setLayoutParams(lp);
        return b;
    }

    private LinearLayout card(LinearLayout parent) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setPadding(dp(16), dp(14), dp(16), dp(16));
        GradientDrawable bg = new GradientDrawable();
        bg.setCornerRadius(dp(18));
        bg.setColor(Color.WHITE);
        c.setBackground(bg);
        c.setGravity(Gravity.START);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT);
        lp.topMargin = dp(14);
        c.setLayoutParams(lp);
        parent.addView(c);
        return c;
    }
}
