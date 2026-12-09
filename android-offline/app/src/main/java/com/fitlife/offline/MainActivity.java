package com.fitlife.offline;

import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.net.Uri;
import android.webkit.WebChromeClient;
import android.webkit.GeolocationPermissions;
import android.webkit.ValueCallback;
import android.webkit.JavascriptInterface;
import android.util.Base64;
import android.widget.Toast;
import java.io.OutputStream;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.widget.TextView;
import com.chaquo.python.Python;
import java.io.File;
import java.io.InputStream;
import java.io.FileOutputStream;

public final class MainActivity extends Activity {
    private WebView web;
    private String origin;
    private GeolocationPermissions.Callback locationCallback;
    private String locationOrigin;
    private boolean trustedLocationOrigin(String value) {
        return origin != null && value != null && (value.equals(origin) || value.equals(origin + "/"))
            && web != null && web.getUrl() != null && web.getUrl().startsWith(origin + "/");
    }
    private void finishLocationPermission(boolean allowed) {
        if (locationCallback != null) locationCallback.invoke(locationOrigin, allowed && trustedLocationOrigin(locationOrigin), false);
        locationCallback = null;
        locationOrigin = null;
    }
    @Override public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] results) {
        super.onRequestPermissionsResult(requestCode, permissions, results);
        if (requestCode == 1004) finishLocationPermission(results.length > 0 && results[0] == android.content.pm.PackageManager.PERMISSION_GRANTED);
    }
    private ValueCallback<Uri[]> selectedFile;
    private byte[] pendingDownload;
    private String downloadHook;
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        NativeSecrets.initialize(this);
        TextView status = new TextView(this);
        status.setText("Preparando tu espacio privado…");
        status.setPadding(32, 80, 32, 32);
        setContentView(status);
        new Thread(() -> {
            try {
                File bundle = new File(getFilesDir(), "backend.zip");
                try (InputStream in = getAssets().open("backend.zip");
                     FileOutputStream out = new FileOutputStream(bundle)) {
                    byte[] buffer = new byte[32768]; int count;
                    while ((count = in.read(buffer)) != -1) out.write(buffer, 0, count);
                }
                String url = Python.getInstance().getModule("mobile_runtime")
                    .callAttr("start", getFilesDir().getAbsolutePath(), bundle.getAbsolutePath()).toString();
                runOnUiThread(() -> showApp(url));
            } catch (Exception error) {
                if (BuildConfig.DEBUG) android.util.Log.e("FitLifeBoot", error.getMessage());
                // Do not include secrets or Python exception bodies in the UI or logs.
                runOnUiThread(() -> status.setText("No se pudo abrir FitLife. Cierra la aplicación y vuelve a intentarlo."));
            }
        }, "fitlife-start").start();
    }
    private void showApp(String url) {
        if (isFinishing() || isDestroyed()) return;
        origin = url;
        try (InputStream in = getAssets().open("mobile-downloads.js")) {
            java.io.ByteArrayOutputStream buffer = new java.io.ByteArrayOutputStream();
            byte[] block = new byte[8192]; int count;
            while ((count = in.read(block)) != -1) buffer.write(block, 0, count);
            downloadHook = new String(buffer.toByteArray(), java.nio.charset.StandardCharsets.UTF_8);
        } catch (Exception error) { downloadHook = ""; }
        WebView.setWebContentsDebuggingEnabled(BuildConfig.DEBUG);
        web = new WebView(this);
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.getSettings().setAllowFileAccess(false);
        web.getSettings().setAllowContentAccess(false);
        web.addJavascriptInterface(new Documents(), "FitLifeDocuments");
        if (androidx.webkit.WebViewFeature.isFeatureSupported(androidx.webkit.WebViewFeature.DOCUMENT_START_SCRIPT)) {
            androidx.webkit.WebViewCompat.addDocumentStartJavaScript(web, downloadHook, java.util.Collections.singleton(url));
        }
        web.getSettings().setGeolocationEnabled(true);
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onGeolocationPermissionsShowPrompt(String requestedOrigin, GeolocationPermissions.Callback callback) {
                if (!trustedLocationOrigin(requestedOrigin)) { callback.invoke(requestedOrigin, false, false); return; }
                finishLocationPermission(false);
                locationOrigin = requestedOrigin;
                locationCallback = callback;
                if (checkSelfPermission("android.permission.ACCESS_COARSE_LOCATION") == android.content.pm.PackageManager.PERMISSION_GRANTED) finishLocationPermission(true);
                else requestPermissions(new String[] {"android.permission.ACCESS_COARSE_LOCATION"}, 1004);
            }
            @Override public void onGeolocationPermissionsHidePrompt() { finishLocationPermission(false); }
            @Override public boolean onShowFileChooser(WebView view, ValueCallback<Uri[]> callback, FileChooserParams params) {
                if (selectedFile != null) selectedFile.onReceiveValue(null);
                selectedFile = callback;
                Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType("*/*");
                try { startActivityForResult(intent, 1001); }
                catch (Exception error) { selectedFile.onReceiveValue(null); selectedFile = null; }
                return true;
            }
        });
        web.setWebViewClient(new WebViewClient() {
            @Override public void onPageCommitVisible(WebView view, String pageUrl) {
                if (pageUrl.startsWith(origin + "/")) view.evaluateJavascript(downloadHook, null);
            }
            @Override public void onPageFinished(WebView view, String pageUrl) {
                if (pageUrl.startsWith(origin + "/")) view.evaluateJavascript(downloadHook, null);
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return !request.getUrl().toString().startsWith(origin + "/");
            }
        });
        android.widget.FrameLayout container = new android.widget.FrameLayout(this);
        container.addView(web, new android.widget.FrameLayout.LayoutParams(-1, -1));
        container.setOnApplyWindowInsetsListener((view, insets) -> {
            if (android.os.Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets visible = insets.getInsets(android.view.WindowInsets.Type.systemBars() | android.view.WindowInsets.Type.ime());
                view.setPadding(visible.left, visible.top, visible.right, visible.bottom);
            } else {
                view.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            }
            return insets;
        });
        setContentView(container);
        container.requestApplyInsets();
        web.loadUrl(url + "/");
    }
    public final class Documents {
        @JavascriptInterface public void updateReminder(String raw, String removedId) {
            if (raw == null || removedId == null || raw.length() > 32768 || removedId.length() > 100) return;
            runOnUiThread(() -> {
                if (web == null || web.getUrl() == null || !web.getUrl().startsWith(origin + "/")) return;
                ReminderReceiver.update(MainActivity.this,raw,removedId);
                if (!raw.isEmpty()) {
                    try { if (new org.json.JSONObject(raw).optBoolean("enabled",false)) requestNotificationsIfNeeded(); }
                    catch (Exception ignored) {}
                }
            });
        }
        private void requestNotificationsIfNeeded() {
            if (android.os.Build.VERSION.SDK_INT >= 33
                && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED
                && !getPreferences(MODE_PRIVATE).getBoolean("notifications-asked",false)) {
                getPreferences(MODE_PRIVATE).edit().putBoolean("notifications-asked",true).apply();
                requestPermissions(new String[] {"android.permission.POST_NOTIFICATIONS"},1003);
            }
        }
        @JavascriptInterface public void requestNotifications() {
            runOnUiThread(() -> {
                if (android.os.Build.VERSION.SDK_INT >= 33
                    && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED
                    && (!getPreferences(MODE_PRIVATE).getBoolean("notifications-asked",false) || shouldShowRequestPermissionRationale("android.permission.POST_NOTIFICATIONS"))) {
                    getPreferences(MODE_PRIVATE).edit().putBoolean("notifications-asked",true).apply();
                    requestPermissions(new String[] {"android.permission.POST_NOTIFICATIONS"},1003);
                } else {
                    startActivity(new Intent(android.provider.Settings.ACTION_APP_NOTIFICATION_SETTINGS)
                        .putExtra(android.provider.Settings.EXTRA_APP_PACKAGE,getPackageName()));
                }
            });
        }
        @JavascriptInterface public void syncReminders(String raw) {
            if (raw == null || raw.length() > 1024 * 1024) return;
            runOnUiThread(() -> {
                if (web == null || web.getUrl() == null || !web.getUrl().startsWith(origin + "/")) { if (BuildConfig.DEBUG) android.util.Log.w("FitLifeNative", "WebView state not ready for reminders"); return; }
                ReminderReceiver.sync(MainActivity.this, raw);
                if (!raw.equals("[]") && android.os.Build.VERSION.SDK_INT >= 33
                    && checkSelfPermission("android.permission.POST_NOTIFICATIONS") != android.content.pm.PackageManager.PERMISSION_GRANTED
                    && !getPreferences(MODE_PRIVATE).getBoolean("notifications-asked", false)) {
                    getPreferences(MODE_PRIVATE).edit().putBoolean("notifications-asked", true).apply();
                    requestPermissions(new String[] {"android.permission.POST_NOTIFICATIONS"}, 1003);
                }
            });
        }
        @JavascriptInterface public void saveDownload(String name, String type, String encoded) {
            if (encoded == null || encoded.length() > 7 * 1024 * 1024) return;
            final byte[] bytes;
            try { bytes = Base64.decode(encoded, Base64.DEFAULT); }
            catch (Exception error) { return; }
            runOnUiThread(() -> {
                if (web == null || web.getUrl() == null || !web.getUrl().startsWith(origin + "/") || pendingDownload != null) return;
                pendingDownload = bytes;
                Intent intent = new Intent(Intent.ACTION_CREATE_DOCUMENT);
                intent.addCategory(Intent.CATEGORY_OPENABLE);
                intent.setType(type == null || type.isEmpty() ? "application/octet-stream" : type.split(";")[0]);
                intent.putExtra(Intent.EXTRA_TITLE, name.replaceAll("[\\\\/:]", "_"));
                try { startActivityForResult(intent, 1002); }
                catch (Exception error) { pendingDownload = null; }
            });
        }
    }
    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        Uri uri = result == RESULT_OK && data != null ? data.getData() : null;
        if (request == 1001 && selectedFile != null) {
            selectedFile.onReceiveValue(uri == null ? null : new Uri[] {uri}); selectedFile = null;
        }
        if (request == 1002) {
            byte[] bytes = pendingDownload; pendingDownload = null;
            if (uri != null && bytes != null) {
                try (OutputStream out = getContentResolver().openOutputStream(uri)) {
                    if (out == null) throw new java.io.IOException();
                    out.write(bytes);
                    Toast.makeText(this, "Archivo guardado", Toast.LENGTH_SHORT).show();
                } catch (Exception error) { Toast.makeText(this, "No se pudo guardar el archivo", Toast.LENGTH_LONG).show(); }
            }
        }
    }
    @Override public void onBackPressed() {
        if (web != null && web.canGoBack()) web.goBack(); else super.onBackPressed();
    }
    @Override protected void onPause() {
        android.webkit.CookieManager.getInstance().flush();
        super.onPause();
    }
    @Override protected void onDestroy() {
        if (selectedFile != null) selectedFile.onReceiveValue(null);
        pendingDownload = null;
        if (web != null) web.destroy();
        super.onDestroy();
    }
}
