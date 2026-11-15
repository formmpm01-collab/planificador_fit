package com.fitlife.offline;

import android.content.Context;
import android.security.keystore.KeyGenParameterSpec;
import android.security.keystore.KeyProperties;
import android.util.AtomicFile;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.charset.StandardCharsets;
import java.security.KeyStore;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

/** Host-only bridge. No JavascriptInterface exposes credentials to the WebView. */
public final class NativeSecrets {
    private static Context context;
    public static void initialize(Context value) { context = value.getApplicationContext(); }
    private static File file(String identity) {
        if (context == null || !identity.matches("[a-f0-9]{64}")) throw new IllegalStateException("Private store unavailable");
        return new File(context.getNoBackupFilesDir(), "keys-" + identity);
    }
    private static SecretKey key() throws Exception {
        KeyStore store = KeyStore.getInstance("AndroidKeyStore"); store.load(null);
        if (!store.containsAlias("fitlife.local.v1")) {
            KeyGenerator generator = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore");
            generator.init(new KeyGenParameterSpec.Builder("fitlife.local.v1", KeyProperties.PURPOSE_ENCRYPT | KeyProperties.PURPOSE_DECRYPT)
                .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
                .setRandomizedEncryptionRequired(true).build());
            generator.generateKey();
        }
        return (SecretKey) store.getKey("fitlife.local.v1", null);
    }
    public static synchronized String load(String identity) throws Exception {
        File source = file(identity);
        if (!source.exists()) return null;
        byte[] blob = new AtomicFile(source).readFully();
        if (blob.length < 28) throw new IllegalStateException("Invalid private store");
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, key(), new GCMParameterSpec(128, java.util.Arrays.copyOfRange(blob, 0, 12)));
        return new String(cipher.doFinal(blob, 12, blob.length - 12), StandardCharsets.UTF_8);
    }
    public static synchronized void save(String identity, String value) throws Exception {
        write(identity, value, false);
    }
    public static synchronized void saveSchedule(String value) throws Exception {
        write("ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff", value, true);
    }
    public static synchronized String loadSchedule() throws Exception {
        return load("ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff");
    }
    private static void write(String identity, String value, boolean replace) throws Exception {
        AtomicFile target = new AtomicFile(file(identity));
        if (!replace && target.getBaseFile().exists()) throw new IllegalStateException("Existing private keys must not be replaced");
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding"); cipher.init(Cipher.ENCRYPT_MODE, key());
        byte[] encrypted = cipher.doFinal(value.getBytes(StandardCharsets.UTF_8));
        FileOutputStream output = null;
        try {
            output = target.startWrite(); output.write(cipher.getIV()); output.write(encrypted); target.finishWrite(output);
        } catch (Exception error) { if (output != null) target.failWrite(output); throw error; }
    }
}
