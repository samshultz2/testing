package com.edusyncra.examkit;

import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/**
 * The paper lock and result signatures. Must match offline_kit/web/kitcrypto.js
 * (the student's phone) and utils/mock_jamb_offline.py (the website).
 */
final class Lock {
    static final int ROUNDS = 20000;

    private Lock() { }

    static byte[] sha256(byte[] in) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(in);
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }

    /** SHA-256("examkit-lock|code|nonce"), hashed again ROUNDS times. */
    static byte[] key(String code, String nonce) {
        byte[] k = sha256(("examkit-lock|" + code + "|" + nonce).getBytes(StandardCharsets.UTF_8));
        for (int i = 0; i < ROUNDS; i++) k = sha256(k);
        return k;
    }

    /** XOR with the key stream SHA-256(key || block number, 4 bytes big-endian). */
    static byte[] apply(byte[] key, byte[] data) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] out = new byte[data.length];
            byte[] blk = new byte[36];
            System.arraycopy(key, 0, blk, 0, 32);
            for (int off = 0, n = 0; off < data.length; off += 32, n++) {
                blk[32] = (byte) (n >>> 24); blk[33] = (byte) (n >>> 16); blk[34] = (byte) (n >>> 8); blk[35] = (byte) n;
                byte[] ks = md.digest(blk);
                for (int i = 0; i < 32 && off + i < data.length; i++) out[off + i] = (byte) (data[off + i] ^ ks[i]);
            }
            return out;
        } catch (GeneralSecurityException e) {
            throw new IllegalStateException(e);
        }
    }

    /** First 16 hex characters of HMAC-SHA256(key, message). */
    static String hmac16(String keyHex, String message) {
        try {
            byte[] k = Scrypt.unhex(keyHex);
            if (k == null || k.length == 0) return "";
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(k, "HmacSHA256"));
            return hex(mac.doFinal(message.getBytes(StandardCharsets.UTF_8))).substring(0, 16);
        } catch (GeneralSecurityException e) {
            return "";
        }
    }

    static String hex(byte[] b) {
        StringBuilder s = new StringBuilder(b.length * 2);
        for (byte x : b) s.append(Character.forDigit((x >> 4) & 15, 16)).append(Character.forDigit(x & 15, 16));
        return s.toString();
    }

    /** "nonce|student|started|submitted|answers" — what a result signature covers. */
    static String message(String nonce, long student, long started, long submitted, String answers) {
        return nonce + "|" + student + "|" + started + "|" + submitted + "|" + answers;
    }
}
