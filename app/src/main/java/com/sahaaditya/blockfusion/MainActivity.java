package com.sahaaditya.blockfusion;

import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.os.VibratorManager;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import androidx.webkit.WebViewAssetLoader;

import com.google.android.gms.ads.AdError;
import com.google.android.gms.ads.AdRequest;
import com.google.android.gms.ads.FullScreenContentCallback;
import com.google.android.gms.ads.LoadAdError;
import com.google.android.gms.ads.MobileAds;
import com.google.android.gms.ads.interstitial.InterstitialAd;
import com.google.android.gms.ads.interstitial.InterstitialAdLoadCallback;
import com.google.android.gms.ads.rewarded.RewardedAd;
import com.google.android.gms.ads.rewarded.RewardedAdLoadCallback;

/**
 * Hosts the Block Fusion game (assets/index.html) full screen in a WebView.
 * The page is served from https://appassets.androidplatform.net so that
 * localStorage (high scores, coins, settings, the saved run) persists.
 */
public class MainActivity extends ComponentActivity {

    private static final String HOST = "appassets.androidplatform.net";
    private static final String START_URL = "https://" + HOST + "/assets/index.html";
    private static final int BOARD_COLOR = 0xFF26243C;

    // === AdMob ad units ===
    // These are Google's official TEST ad units. They are safe to ship while testing.
    // Before launch, create your own units at admob.google.com and replace BOTH of these,
    // and the APPLICATION_ID in AndroidManifest.xml, with your real AdMob ids.
    private static final String INTERSTITIAL_UNIT = "ca-app-pub-3940256099942544/1033173712";
    private static final String REWARDED_UNIT = "ca-app-pub-3940256099942544/5224354917";

    private WebView web;
    private InterstitialAd interstitialAd;
    private RewardedAd rewardedAd;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        // Draw edge to edge, keep content clear of camera cutouts, hide system bars.
        WindowCompat.setDecorFitsSystemWindows(getWindow(), false);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            getWindow().getAttributes().layoutInDisplayCutoutMode =
                    WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
        }

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(BOARD_COLOR);
        web = new WebView(this);
        web.setBackgroundColor(BOARD_COLOR);
        root.addView(web, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(root);

        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets cut = insets.getInsets(WindowInsetsCompat.Type.displayCutout());
            v.setPadding(cut.left, cut.top, cut.right, cut.bottom);
            return WindowInsetsCompat.CONSUMED;
        });
        hideSystemBars();

        boolean debuggable = (getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0;
        WebView.setWebContentsDebuggingEnabled(debuggable); // chrome://inspect in debug builds

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100);

        WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
                .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this))
                .build();

        web.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return loader.shouldInterceptRequest(request.getUrl());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri url = request.getUrl();
                if (HOST.equals(url.getHost())) return false;
                // External links open in the browser, never inside the game; only web links are allowed.
                String scheme = url.getScheme();
                if (!"https".equals(scheme) && !"http".equals(scheme)) return true;
                try {
                    startActivity(new Intent(Intent.ACTION_VIEW, url));
                } catch (ActivityNotFoundException ignored) { }
                return true;
            }
        });

        web.addJavascriptInterface(new Bridge(), "BFNative");

        // Initialise the ads SDK and preload the first interstitial and rewarded ad.
        MobileAds.initialize(this, status -> {
            loadInterstitial();
            loadRewarded();
        });

        if (savedInstanceState == null || web.restoreState(savedInstanceState) == null) {
            web.loadUrl(START_URL);
        }

        // Back: let the game handle it (pause, close a menu); otherwise leave the app.
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                String url = web.getUrl();
                if (web.canGoBack() && url != null && !url.equals(START_URL)) {
                    web.goBack(); // e.g. privacy policy page -> back to the game
                    return;
                }
                web.evaluateJavascript("(window.bfBack && window.bfBack()) ? 1 : 0", handled -> {
                    if (!"1".equals(handled)) {
                        setEnabled(false);
                        getOnBackPressedDispatcher().onBackPressed();
                        setEnabled(true);
                    }
                });
            }
        });
    }

    // === Ads ===
    private void loadInterstitial() {
        InterstitialAd.load(this, INTERSTITIAL_UNIT, new AdRequest.Builder().build(),
                new InterstitialAdLoadCallback() {
                    @Override public void onAdLoaded(InterstitialAd ad) { interstitialAd = ad; }
                    @Override public void onAdFailedToLoad(LoadAdError error) { interstitialAd = null; }
                });
    }

    private void loadRewarded() {
        RewardedAd.load(this, REWARDED_UNIT, new AdRequest.Builder().build(),
                new RewardedAdLoadCallback() {
                    @Override public void onAdLoaded(RewardedAd ad) { rewardedAd = ad; }
                    @Override public void onAdFailedToLoad(LoadAdError error) { rewardedAd = null; }
                });
    }

    // Report a rewarded-ad outcome back to the game (window.bfAdResult(id, earned)).
    private void adResult(String id, boolean earned) {
        if (web != null) {
            web.evaluateJavascript("window.bfAdResult && window.bfAdResult('" + id + "'," + earned + ")", null);
        }
    }

    private void hideSystemBars() {
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsetsCompat.Type.systemBars());
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideSystemBars();
    }

    @Override
    protected void onPause() {
        // Pause the run and the music before the app goes to the background.
        web.evaluateJavascript("window.bfAppPause && window.bfAppPause()", null);
        web.onPause();
        web.pauseTimers();
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        web.onResume();
        web.resumeTimers();
        hideSystemBars();
    }

    @Override
    protected void onSaveInstanceState(Bundle outState) {
        super.onSaveInstanceState(outState);
        web.saveState(outState);
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }

    /** Methods the game can call as window.BFNative.* */
    public class Bridge {
        @JavascriptInterface
        public String platform() {
            return "android";
        }

        /** Show a full-screen interstitial if one is ready, then preload the next. */
        @JavascriptInterface
        public void showInterstitial() {
            runOnUiThread(() -> {
                if (interstitialAd == null) { loadInterstitial(); return; }
                interstitialAd.setFullScreenContentCallback(new FullScreenContentCallback() {
                    @Override public void onAdDismissedFullScreenContent() { interstitialAd = null; loadInterstitial(); }
                    @Override public void onAdFailedToShowFullScreenContent(AdError e) { interstitialAd = null; loadInterstitial(); }
                });
                interstitialAd.show(MainActivity.this);
            });
        }

        /**
         * Show a rewarded ad for the given placement. When it finishes, the game is told
         * whether the reward was earned via window.bfAdResult(id, true|false).
         */
        @JavascriptInterface
        public void showRewarded(String placement, String id) {
            runOnUiThread(() -> {
                if (rewardedAd == null) { adResult(id, false); loadRewarded(); return; }
                final boolean[] earned = {false};
                rewardedAd.setFullScreenContentCallback(new FullScreenContentCallback() {
                    @Override public void onAdDismissedFullScreenContent() { rewardedAd = null; loadRewarded(); adResult(id, earned[0]); }
                    @Override public void onAdFailedToShowFullScreenContent(AdError e) { rewardedAd = null; loadRewarded(); adResult(id, false); }
                });
                rewardedAd.show(MainActivity.this, rewardItem -> earned[0] = true);
            });
        }

        /** ms is a JSON number (e.g. "25") or array pattern (e.g. "[20,30,20]"). */
        @JavascriptInterface
        public void vibrate(String ms) {
            Vibrator v = vibrator();
            if (v == null || !v.hasVibrator() || ms == null) return;
            try {
                String t = ms.trim();
                if (t.startsWith("[")) {
                    String[] parts = t.substring(1, t.length() - 1).split(",");
                    long[] pattern = new long[parts.length + 1]; // first entry is the initial delay
                    for (int i = 0; i < parts.length; i++) pattern[i + 1] = Long.parseLong(parts[i].trim());
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                        v.vibrate(VibrationEffect.createWaveform(pattern, -1));
                    } else {
                        v.vibrate(pattern, -1);
                    }
                } else {
                    long d = Math.max(1, Math.min(1000, Long.parseLong(t)));
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                        v.vibrate(VibrationEffect.createOneShot(d, VibrationEffect.DEFAULT_AMPLITUDE));
                    } else {
                        v.vibrate(d);
                    }
                }
            } catch (RuntimeException ignored) { }
        }

        private Vibrator vibrator() {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                VibratorManager vm = (VibratorManager) getSystemService(Context.VIBRATOR_MANAGER_SERVICE);
                return vm == null ? null : vm.getDefaultVibrator();
            }
            return (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
        }
    }
}
