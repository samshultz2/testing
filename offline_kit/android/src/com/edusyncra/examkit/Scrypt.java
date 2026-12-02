package com.edusyncra.examkit;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/**
 * scrypt (RFC 7914) and a checker for Werkzeug password hashes
 * ("scrypt:N:r:p$salt$hexhash" and "pbkdf2:sha256:N$salt$hexhash"), so
 * students log in to the kit with their usual portal password.
 */
final class Scrypt {
    private Scrypt() { }

    /** True if {@code password} matches a Werkzeug hash. */
    static boolean check(String stored, String password) {
        if (stored == null || password == null || password.length() > 256) return false;
        String[] parts = stored.split("\\$", 3);
        if (parts.length != 3) return false;
        String[] m = parts[0].split(":");
        byte[] salt = parts[1].getBytes(StandardCharsets.UTF_8);
        byte[] pw = password.getBytes(StandardCharsets.UTF_8);
        byte[] want = unhex(parts[2]);
        if (want == null) return false;
        try {
            byte[] got;
            if ("scrypt".equals(m[0]) && m.length == 4) {
                int n = Integer.parseInt(m[1]), r = Integer.parseInt(m[2]), p = Integer.parseInt(m[3]);
                if (n > (1 << 17) || r > 16 || p > 4) return false;      // refuse absurd cost
                got = scrypt(pw, salt, n, r, p, want.length);
            } else if ("pbkdf2".equals(m[0]) && m.length == 3 && "sha256".equals(m[1])) {
                got = pbkdf2(pw, salt, Integer.parseInt(m[2]), want.length);
            } else {
                return false;
            }
            return MessageDigest.isEqual(got, want);
        } catch (NumberFormatException | GeneralSecurityException e) {
            return false;
        }
    }

    static byte[] scrypt(byte[] pw, byte[] salt, int n, int r, int p, int dkLen) throws GeneralSecurityException {
        int blockLen = 128 * r;
        byte[] b = pbkdf2(pw, salt, 1, p * blockLen);
        int[] xy = new int[64 * r];
        int[] v = new int[32 * r * n];
        for (int i = 0; i < p; i++) roMix(b, i * blockLen, r, n, v, xy);
        return pbkdf2(pw, b, 1, dkLen);
    }

    private static void roMix(byte[] b, int off, int r, int n, int[] v, int[] xy) {
        int words = 32 * r;
        int[] x = new int[words];
        for (int k = 0; k < words; k++) {
            int j = off + k * 4;
            x[k] = (b[j] & 0xff) | (b[j + 1] & 0xff) << 8 | (b[j + 2] & 0xff) << 16 | (b[j + 3] & 0xff) << 24;
        }
        for (int i = 0; i < n; i++) {
            System.arraycopy(x, 0, v, i * words, words);
            blockMix(x, r, xy);
        }
        for (int i = 0; i < n; i++) {
            int j = x[(2 * r - 1) * 16] & (n - 1);
            for (int k = 0; k < words; k++) x[k] ^= v[j * words + k];
            blockMix(x, r, xy);
        }
        for (int k = 0; k < words; k++) {
            int j = off + k * 4;
            b[j] = (byte) x[k]; b[j + 1] = (byte) (x[k] >>> 8); b[j + 2] = (byte) (x[k] >>> 16); b[j + 3] = (byte) (x[k] >>> 24);
        }
    }

    private static void blockMix(int[] b, int r, int[] y) {
        int[] x = new int[16];
        System.arraycopy(b, (2 * r - 1) * 16, x, 0, 16);
        for (int i = 0; i < 2 * r; i++) {
            for (int k = 0; k < 16; k++) x[k] ^= b[i * 16 + k];
            salsa8(x);
            System.arraycopy(x, 0, y, i * 16, 16);
        }
        for (int i = 0; i < r; i++) System.arraycopy(y, (2 * i) * 16, b, i * 16, 16);
        for (int i = 0; i < r; i++) System.arraycopy(y, (2 * i + 1) * 16, b, (r + i) * 16, 16);
    }

    private static int rot(int a, int b) { return (a << b) | (a >>> (32 - b)); }

    private static void salsa8(int[] B) {
        int x0 = B[0], x1 = B[1], x2 = B[2], x3 = B[3], x4 = B[4], x5 = B[5], x6 = B[6], x7 = B[7],
            x8 = B[8], x9 = B[9], x10 = B[10], x11 = B[11], x12 = B[12], x13 = B[13], x14 = B[14], x15 = B[15];
        for (int i = 0; i < 8; i += 2) {
            x4 ^= rot(x0 + x12, 7); x8 ^= rot(x4 + x0, 9); x12 ^= rot(x8 + x4, 13); x0 ^= rot(x12 + x8, 18);
            x9 ^= rot(x5 + x1, 7); x13 ^= rot(x9 + x5, 9); x1 ^= rot(x13 + x9, 13); x5 ^= rot(x1 + x13, 18);
            x14 ^= rot(x10 + x6, 7); x2 ^= rot(x14 + x10, 9); x6 ^= rot(x2 + x14, 13); x10 ^= rot(x6 + x2, 18);
            x3 ^= rot(x15 + x11, 7); x7 ^= rot(x3 + x15, 9); x11 ^= rot(x7 + x3, 13); x15 ^= rot(x11 + x7, 18);
            x1 ^= rot(x0 + x3, 7); x2 ^= rot(x1 + x0, 9); x3 ^= rot(x2 + x1, 13); x0 ^= rot(x3 + x2, 18);
            x6 ^= rot(x5 + x4, 7); x7 ^= rot(x6 + x5, 9); x4 ^= rot(x7 + x6, 13); x5 ^= rot(x4 + x7, 18);
            x11 ^= rot(x10 + x9, 7); x8 ^= rot(x11 + x10, 9); x9 ^= rot(x8 + x11, 13); x10 ^= rot(x9 + x8, 18);
            x12 ^= rot(x15 + x14, 7); x13 ^= rot(x12 + x15, 9); x14 ^= rot(x13 + x12, 13); x15 ^= rot(x14 + x13, 18);
        }
        B[0] += x0; B[1] += x1; B[2] += x2; B[3] += x3; B[4] += x4; B[5] += x5; B[6] += x6; B[7] += x7;
        B[8] += x8; B[9] += x9; B[10] += x10; B[11] += x11; B[12] += x12; B[13] += x13; B[14] += x14; B[15] += x15;
    }

    static byte[] pbkdf2(byte[] pw, byte[] salt, int iterations, int dkLen) throws GeneralSecurityException {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(pw.length == 0 ? new byte[1] : pw, "HmacSHA256"));
        if (pw.length == 0) {                       // HMAC with an empty key = key of zeros
            mac.init(new SecretKeySpec(new byte[64], "HmacSHA256"));
        }
        byte[] out = new byte[dkLen];
        byte[] u, t;
        int blocks = (dkLen + 31) / 32;
        for (int i = 1; i <= blocks; i++) {
            mac.update(salt);
            mac.update(new byte[]{(byte) (i >>> 24), (byte) (i >>> 16), (byte) (i >>> 8), (byte) i});
            u = mac.doFinal();
            t = u.clone();
            for (int c = 1; c < iterations; c++) {
                u = mac.doFinal(u);
                for (int k = 0; k < t.length; k++) t[k] ^= u[k];
            }
            System.arraycopy(t, 0, out, (i - 1) * 32, Math.min(32, dkLen - (i - 1) * 32));
        }
        return out;
    }

    static byte[] unhex(String s) {
        if (s == null || (s.length() & 1) != 0) return null;
        byte[] b = new byte[s.length() / 2];
        for (int i = 0; i < b.length; i++) {
            int hi = Character.digit(s.charAt(i * 2), 16), lo = Character.digit(s.charAt(i * 2 + 1), 16);
            if (hi < 0 || lo < 0) return null;
            b[i] = (byte) (hi << 4 | lo);
        }
        return b;
    }
}
