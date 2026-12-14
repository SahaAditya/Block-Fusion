<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="branding/logo-horizontal-dark.png">
    <img src="branding/logo-horizontal.png" alt="Block Fusion" width="460">
  </picture>
</p>

# Block Fusion

A relaxing but addictive block puzzle: drag shapes onto an 8×8 board, fill rows and columns to clear them, and chain clears into combos.

This is the **Version 1 prototype** from the game design document — the core place-and-clear loop, focused and complete. Merging, obstacles, the shop and real monetization are separate later phases.

## Play

Open `index.html` in any modern browser (desktop or mobile). No build step, no server, no internet needed (fonts fall back gracefully offline). Offline caching and installing need it served over http(s), for example GitHub Pages (below) or `npx serve` locally.

## Android app (Android Studio)

This repo is also an Android Studio project. The app is a small native Android shell (Java, `app/`) that runs the same `index.html` full screen, offline, with real vibration and the Back button wired in. There is one copy of the game: edit `index.html` at the repo root and both the web version and the app update.

### Run it
1. **File → Open** the repo folder in Android Studio and let Gradle sync. If it asks to install SDK parts, accept.
2. Pick an emulator or a phone (with USB debugging on) and press **▶ Run**.
3. After changing `index.html`, press **▶ Run** again. The build copies the game into the app automatically (`copyWebAssets` task in `app/build.gradle.kts`).

Debug builds can be inspected from desktop Chrome at `chrome://inspect`.

### How it fits together

| Piece | What it does |
| --- | --- |
| `app/src/main/java/.../MainActivity.java` | Full-screen WebView, serves the game from `https://appassets.androidplatform.net` so saves persist; hides system bars; avoids camera cutouts; pauses when the app goes to the background |
| `window.BFNative` (Java ↔ JS bridge) | `vibrate()` for haptics; the game calls it when present |
| `window.bfBack()` (JS) | Back button: closes menus / pauses; on the main menu it exits |
| `app/src/main/res/mipmap-*` | Launcher icons (adaptive, round, themed) from `tools/make_brand.py` |

Package: `com.sahaaditya.blockfusion`. Min Android 7.0 (API 24), target API 37. Works on Android System WebView / Chrome 80 and newer.

Permissions: **vibration only**. There is no internet permission: the game, its fonts and the privacy policy are all bundled in the app.

### Release to Google Play
1. Bump `versionCode` (and `versionName`) in `app/build.gradle.kts`.
2. **Build → Generate Signed App Bundle or APK → Android App Bundle**, create a keystore the first time, and finish. The `.aab` lands in `app/release/`.
3. Upload it in the Google Play Console. **Back up the keystore and passwords**: every update must be signed with it. Keystores are git-ignored on purpose.

Store listing assets are in `branding/` (512 px icon, 1024×500 feature graphic, phone screenshots in `branding/screenshots/`).

To test a release build on an emulator or phone before uploading: `./gradlew installRelease -PtestRelease` (signs with the debug key, local use only).

### Release checklist
Step-by-step Play Console guide with ready-to-paste listing text and form answers: [`store/PLAY_STORE.md`](store/PLAY_STORE.md).

- [x] AdMob ads wired (rewarded + interstitial), verified on-device with Google test units
- [ ] **Swap test ad IDs for real AdMob IDs before production** (see Ads section)
- [x] Fonts bundled; `INTERNET` permission for ads only
- [x] Privacy policy (discloses AdMob): `privacy.html`, linked from Settings. Public URL once GitHub Pages is on: `https://sahaaditya.github.io/Block-Fusion/privacy.html`
- [x] Release build (R8-shrunk) tested on an emulator
- [x] Phone screenshots (1080×1920) in `branding/screenshots/`
- [ ] Test on Android 7 and 11 emulators, and on a real phone
- [ ] Play Console: developer account, store listing, content rating, target audience, **Ads → Yes**, Data safety (AdMob: advertising ID, approx. location, app activity)
- [ ] Closed test with at least 12 testers for 14 days (required for new personal developer accounts)
- [ ] Signed App Bundle uploaded; keystore backed up

## Install as an app

Block Fusion is a PWA (Progressive Web App): it installs to the home screen, opens full screen, and plays offline.

### 1. Put it online with GitHub Pages
Repo **Settings → Pages → Source: Deploy from a branch → `main` / `(root)` → Save**. After a minute it is live at
`https://sahaaditya.github.io/Block-Fusion/`

### 2. Install it
- **Android (Chrome):** open the link → **⋮ → Install app**.
- **iPhone (Safari):** open the link → **Share → Add to Home Screen**.
- **Desktop (Chrome/Edge):** click the install icon in the address bar.

### 3. Publish to Google Play without Android Studio (alternative)
1. Go to [pwabuilder.com](https://www.pwabuilder.com), paste the GitHub Pages link, and click **Start**.
2. Choose **Package for stores → Android → Generate package**. Use package ID `com.sahaaditya.blockfusion`.
3. Download the zip. It contains the `.aab` to upload, a **signing key** and `assetlinks.json`.
   **Back up the signing key and its passwords.** Every future update must be signed with the same key.
4. In the [Google Play Console](https://play.google.com/console) (one-time US$25 developer fee), create the app and upload the `.aab`.

**Removing the browser bar in the Play Store app:** Android only opens the app without an address bar if the site proves you own it. Create a second repo named exactly `SahaAditya.github.io`, add PWABuilder's `assetlinks.json` at `.well-known/assetlinks.json` and an empty `.nojekyll` file, and enable Pages on it. The file must load at `https://sahaaditya.github.io/.well-known/assetlinks.json`. If you use Play App Signing, add the SHA-256 fingerprint shown in Play Console → *App integrity* to that file too.

### Updating the app
Edit `index.html`, then bump `VERSION` in `sw.js` (for example `bf-v2`) and push. Installed apps, including the Play Store one, pick up the new version the next time they open online. You only need a new `.aab` to change the app's name, icon or package version.

## Branding

The logo is an **F** assembled from three game pieces on a 3×3 board, with a spark in the open corner where the next piece will fuse. The wordmark is built from rounded game blocks (no font), with FUSION in the six block colours.

| File | Use |
| --- | --- |
| `branding/logo-mark.svg`, `logo-mark-1024.png` | App mark on its own |
| `branding/logo-horizontal.svg/.png` | Logo for light backgrounds |
| `branding/logo-horizontal-dark.svg/.png` | Logo for dark backgrounds |
| `branding/play-store-icon-512.png` | Google Play app icon (512×512) |
| `branding/play-feature-graphic-1024x500.png` | Google Play feature graphic |
| `branding/screenshots/` | Google Play phone screenshots (1080×1920) |
| `icons/` | PWA icons, maskable icon, Apple touch icon, favicons |

Colours: board `#26243c`, coral `#ff6b5b`, amber `#ffb627`, teal `#2ec4b6`, blue `#3a86ff`, pink `#ff5d8f`, violet `#8a5cf6`, spark `#ffe98a`.

All of it is generated by `python tools/make_brand.py` (needs `pip install pillow`); edit the script and re-run to change the logo everywhere.

## What's in V1

| GDD must-have | Status |
| --- | --- |
| Responsive, mobile-friendly UI | ✅ One-screen layout, touch + mouse, safe-area aware |
| 8×8 grid | ✅ |
| Random block generation | ✅ 37 shapes, weighted; bigger shapes grow more common as score rises; each set guarantees at least one fit when possible |
| Drag-and-drop | ✅ Pointer events; on touch the piece lifts above the finger; live landing preview and highlight of lines about to clear |
| Line clearing | ✅ Rows and columns, cleared together |
| Score + high score | ✅ |
| Combo / multiplier | ✅ Clear again within 3 placements to raise the combo multiplier; +300 board-clear bonus |
| Game-over detection | ✅ When no tray piece fits anywhere |
| Restart | ✅ Pause menu and game-over screen |
| Local save | ✅ `localStorage` key `blockfusion.v1`: best, XP, coins, settings, tutorial progress, and the in-progress run (Continue) |
| Main menu + settings | ✅ Music, SFX, vibration, theme (auto/light/dark), language |
| Ads | ✅ AdMob rewarded (`revive`, `double`) + frequency-capped interstitial via the `BFNative` bridge; ships with Google test units until real ad IDs are added |

Also included: a skippable 3-step tutorial, Undo (3 per run), XP levels, Fusion Coins, procedurally generated sound effects and ambient music (Web Audio, no asset files).

### Scoring

- Placing a piece: 1 point per block.
- Clearing L lines at once: `(80·L + 20·L·(L−1)) × combo`.
- Combo increases with each placement that clears; it resets after 3 placements without a clear.

### Progression

- XP = score ÷ 10 per run; level thresholds start at 150 XP and grow 15% per level.
- Coins = score ÷ 50 per run, +50 for a new high score; a rewarded ad can double them.
- One revive per run (rewarded ad): clears the two fullest rows and columns and deals a new tray.

## Ads (AdMob)

The Android app shows AdMob ads: **rewarded** (opt-in: Revive and Double-coins) and a frequency-capped **interstitial** between games. The web/PWA build shows no ads (there is no native bridge, so `Ads.enabled` stays `false`).

How it is wired:

- `app/build.gradle.kts` — `play-services-ads` dependency.
- `AndroidManifest.xml` — `INTERNET` permission and the AdMob `APPLICATION_ID` meta-data.
- `MainActivity.java` — load/show logic and the `BFNative.showInterstitial()` / `BFNative.showRewarded(placement, id)` bridge methods; rewarded results come back via `window.bfAdResult(id, earned)`.
- `index.html` — sets `Ads.provider`, `Ads.enabled = true`, `Ads.interstitials = true` when the native bridge is present.

### ⚠️ Before launch: swap the test ad IDs for your real ones

The app currently ships **Google's test ad units**, so ads always fill while testing. Clicking your own live ads is against AdMob policy, so do this only once, right before the production release:

1. Create an AdMob account at [admob.google.com](https://admob.google.com), register the app (package `com.sahaaditya.blockfusion`), and create one **Interstitial** and one **Rewarded** ad unit.
2. Replace the three test IDs with your real ones:
   - `APPLICATION_ID` in `AndroidManifest.xml` (the `ca-app-pub-…~…` app id)
   - `INTERSTITIAL_UNIT` and `REWARDED_UNIT` in `MainActivity.java` (the `ca-app-pub-…/…` unit ids)
3. Link AdMob to Play Console, and in Play set **Ads → Yes** and update the **Data safety** form (AdMob collects the advertising ID, approximate location from IP, and app activity).

### Protecting ad revenue

The game logic is plain HTML/JS, so a client-side "did you watch the ad?" check can be stripped by someone repackaging the APK. Don't rely on the game code to enforce rewards:

- **Play App Signing** (on by default): a modded APK has a different signature and cannot update through Play or masquerade as the real app.
- **Play Integrity API**: at runtime, ask Google whether this is the genuine, Play-installed build on an untampered device; withhold rewards if not. Google's official, free anti-tamper tool.
- **Server-side reward verification (AdMob SSV)**: verify ad completion on a server before granting coins/revive. A local-only "ad watched → reward" is always forgeable.
- **R8/ProGuard** (already enabled for release): obfuscates the Java wrapper, raising the effort to tamper.

## Roadmap (from the GDD)

Daily challenges, leaderboard, shop and boosters (Hammer, Shuffle, Clear Line, Bomb), merging mechanics, obstacles, achievements, cloud save, more board sizes, seasonal events, analytics. Menu entries for these are present and marked "Soon".

## Credits

Game concept, design and development: Aditya K. All graphics, sound and music are generated in code; fonts are Fredoka and Nunito, bundled in `fonts/` under the SIL Open Font License (license texts included there).
