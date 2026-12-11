# Keep the methods the game's JavaScript calls through window.BFNative.
-keepclassmembers class com.sahaaditya.blockfusion.MainActivity$Bridge {
    @android.webkit.JavascriptInterface <methods>;
}
-keepattributes JavascriptInterface
