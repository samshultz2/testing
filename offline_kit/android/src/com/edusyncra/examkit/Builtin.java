package com.edusyncra.examkit;

import android.content.Context;
import android.content.res.AssetManager;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

/** Copies the kit's own web pages (APK assets/web) to files/builtin, once per app version. */
final class Builtin {
    private Builtin() { }

    static void copy(Context ctx) {
        File dir = new File(ctx.getFilesDir(), "builtin");
        String version;
        try {
            version = String.valueOf(ctx.getPackageManager().getPackageInfo(ctx.getPackageName(), 0).lastUpdateTime);
        } catch (Exception e) {
            version = "0";
        }
        File stamp = new File(dir, ".version");
        try {
            if (stamp.exists() && version.equals(Kit.read(stamp).trim())) return;
        } catch (IOException ignored) { }
        Kit.deleteTree(dir);
        dir.mkdirs();
        try {
            copyDir(ctx.getAssets(), "web", dir);
            try (OutputStream o = new FileOutputStream(stamp)) { o.write(version.getBytes("UTF-8")); }
        } catch (IOException ignored) { }
    }

    private static void copyDir(AssetManager am, String path, File to) throws IOException {
        String[] kids = am.list(path);
        if (kids == null || kids.length == 0) {
            try (InputStream in = am.open(path); OutputStream o = new FileOutputStream(to)) {
                byte[] b = new byte[32 * 1024];
                int r;
                while ((r = in.read(b)) > 0) o.write(b, 0, r);
            }
            return;
        }
        to.mkdirs();
        for (String k : kids) copyDir(am, path + "/" + k, new File(to, k));
    }
}
