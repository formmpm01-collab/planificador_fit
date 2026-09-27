package com.fitlife.privateapp;

import android.app.Activity;
import android.content.SharedPreferences;
import android.graphics.Color;
import android.os.Bundle;
import android.view.Gravity;
import android.view.Menu;
import android.view.MenuItem;
import android.view.View;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import java.net.URI;

public final class MainActivity extends Activity {
    private static final String SERVER_URL = "server-url";
    private WebView webView;

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        String url = getPreferences(MODE_PRIVATE).getString(SERVER_URL, "");
        if (isPrivateServerUrl(url)) showFitLife(url); else showConnectionSetup();
    }

    private boolean isPrivateServerUrl(String candidate) {
        try {
            URI uri = new URI(candidate);
            return ("http".equals(uri.getScheme()) || "https".equals(uri.getScheme()))
                && uri.getHost() != null && uri.getPort() > 0 && uri.getPath().isEmpty();
        } catch (Exception ignored) {
            return false;
        }
    }

    private void showConnectionSetup() {
        LinearLayout layout = new LinearLayout(this);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER);
        layout.setPadding(48, 48, 48, 48);
        layout.setBackgroundColor(Color.rgb(247, 250, 248));

        TextView title = new TextView(this);
        title.setText("FitLife privada");
        title.setTextSize(28);
        title.setTextColor(Color.rgb(24, 63, 54));
        layout.addView(title);
        TextView hint = new TextView(this);
        hint.setText("Introduce la dirección mostrada por el lanzador privado de FitLife. El móvil y el ordenador deben estar en la misma Wi‑Fi.");
        hint.setTextSize(16);
        hint.setPadding(0, 24, 0, 24);
        layout.addView(hint);
        EditText address = new EditText(this);
        address.setHint("http://192.168.1.20:8000");
        address.setInputType(android.text.InputType.TYPE_TEXT_VARIATION_URI);
        layout.addView(address, new LinearLayout.LayoutParams(-1, -2));
        Button connect = new Button(this);
        connect.setText("Abrir FitLife");
        layout.addView(connect, new LinearLayout.LayoutParams(-1, -2));
        connect.setOnClickListener(view -> {
            String url = address.getText().toString().trim().replaceAll("/$", "");
            if (!isPrivateServerUrl(url)) {
                Toast.makeText(this, "Usa una URL local completa, por ejemplo http://192.168.1.20:8000", Toast.LENGTH_LONG).show();
                return;
            }
            getPreferences(MODE_PRIVATE).edit().putString(SERVER_URL, url).apply();
            showFitLife(url);
        });
        setContentView(layout);
    }

    private void showFitLife(String url) {
        webView = new WebView(this);
        WebSettings settings = webView.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        webView.setWebViewClient(new WebViewClient());
        webView.loadUrl(url + "/");
        setContentView(webView);
    }

    @Override
    public boolean onCreateOptionsMenu(Menu menu) {
        menu.add("Cambiar servidor privado");
        return true;
    }

    @Override
    public boolean onOptionsItemSelected(MenuItem item) {
        getPreferences(MODE_PRIVATE).edit().remove(SERVER_URL).apply();
        showConnectionSetup();
        return true;
    }

    @Override
    public void onBackPressed() {
        if (webView != null && webView.canGoBack()) webView.goBack(); else super.onBackPressed();
    }
}
