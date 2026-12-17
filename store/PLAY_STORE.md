# Publishing Block Fusion on Google Play

Everything to copy, paste and upload, in the order Play Console asks for it.
Steps marked **(you)** need your account, ID, payment or passwords.

---

## Step 1 — Turn on the privacy policy URL (2 minutes)

**(you)** GitHub repo → **Settings → Pages** → Source: *Deploy from a branch* → `main` / `(root)` → **Save**.
After a minute this must open: <https://sahaaditya.github.io/Block-Fusion/privacy.html>

## Step 2 — Create the developer account (1–3 days)

**(you)** <https://play.google.com/console/signup>

- Choose **Personal** (for yourself, not a company).
- Pay the one-time **US$25** fee.
- Verify your identity with a government ID; Google reviews it.
- Verify your phone number and email.
- Install the **Google Play Console** app on an Android phone and sign in. New accounts must prove they have a real Android device.

## Step 3 — Make the signed app bundle (10 minutes)

**(you)** In Android Studio: **Build → Generate Signed App Bundle or APK → Android App Bundle → Next**.

1. **Key store path → Create new…** Save it **outside** the repo, for example `Documents\keys\block-fusion-upload.jks`.
2. Choose strong passwords, alias `upload`, validity 25 years, and fill in your name.
3. Pick the **release** build variant → **Create**.
4. The bundle is written to `app/release/app-release.aab`.

> **Back up the `.jks` file and both passwords** (password manager plus a second copy).
> Play App Signing protects the key users' devices see, but you need this *upload key* for every update.
> If it's lost, Google support can reset it, which takes days.

Each new upload needs a higher `versionCode` in `app/build.gradle.kts` (1, 2, 3 …).

## Step 4 — Create the app in Play Console

**All apps → Create app**

| Field | Answer |
| --- | --- |
| App name | `Block Fusion` (search Play first; if the name is taken, use `Block Fusion: Block Puzzle`) |
| Default language | English (United Kingdom) — or English (United States) |
| App or game | **Game** |
| Free or paid | **Free** (this cannot be changed to paid later) |
| Declarations | Tick Developer Program Policies and US export laws |

## Step 5 — Store listing (Grow → Store presence → Main store listing)

**App name:** `Block Fusion`

**Short description** (70/80 characters):

```
Drag blocks, clear lines and chain combos in a calm, colourful puzzle.
```

**Full description:**

```
Block Fusion is a relaxing block puzzle that's easy to pick up and hard to put down.

HOW TO PLAY
• Drag the three shapes from your tray onto the 8×8 board.
• Fill a whole row or column to clear it.
• Clear again within three moves to build a combo and multiply your points.
• The game ends when none of your shapes fit. Then beat your best score.

WHY YOU'LL LIKE IT
• Simple drag-and-drop controls with a preview of where each shape lands.
• Combos, multi-line clears and a board-clear bonus for big scores.
• One undo per move, up to three per game, for when a block slips.
• Level up with XP as you play.
• Light and dark themes, gentle music and satisfying sound effects.
• Quick games of two to five minutes.

PLAY ANYWHERE
• No account needed — your scores stay on your phone.
• Play offline; a connection is only used to load ads.
```

**Graphics** (all in `branding/`):

| Slot | File |
| --- | --- |
| App icon (512×512, 32-bit PNG) | `branding/play-store-icon-512.png` |
| Feature graphic (1024×500) | `branding/play-feature-graphic-1024x500.png` |
| Phone screenshots (2–8, 1080×1920) | `branding/screenshots/` — suggested order: `02-candy-neon.png`, `03-forest-wooden.png`, `04-midnight-flat.png`, `06-shop-top.png`, `01-menu.png` |

**Category:** Game → **Puzzle**. **Tags:** Puzzle, Block puzzle, Casual, Offline (choose what Play offers).
**Contact email (you):** required; shown publicly. Use an address you're happy to publish.
**Website (optional):** `https://github.com/SahaAditya/Block-Fusion`

## Step 6 — App content (Policy → App content)

| Section | Answer |
| --- | --- |
| Privacy policy | `https://sahaaditya.github.io/Block-Fusion/privacy.html` |
| App access | **All functionality is available without special access** |
| Ads | **Yes, my app contains ads** (AdMob rewarded + interstitial) |
| Content rating | Start questionnaire → category **Game** → answer **No** to violence, fear, sexuality, language, drugs, gambling, user interaction/chat, sharing location, digital purchases; answer **Yes** if asked whether the app contains ads. Expected result: **Everyone / PEGI 3**. |
| Target audience | Recommended for launch: **13–15, 16–17, 18+**. Do **not** pick under-13: the app shows ads and uses the advertising ID, so Families-policy review would be stricter (ads must be Families-certified). Keeping 13+ avoids that. If asked whether the app *unintentionally appeals to children*, answer honestly. |
| News app | No |
| COVID-19 / health apps | No / not applicable |
| Data safety | See below |
| Government app | No |
| Financial features | None |
| Health | None |

**Data safety form:** The game itself collects nothing, but the **AdMob SDK does**, and Google requires you to declare it. Declare on AdMob's behalf:

| Question | Answer |
| --- | --- |
| Does your app collect or share any of the required user data types? | **Yes** |
| Which data types? | **Device or other IDs** (advertising ID); **Location → Approximate location** (from IP, for ads); under **App activity**, app interactions if prompted for ads measurement |
| For each: collected or shared? | **Collected and shared** (AdMob/Google is a third party) |
| Purpose | **Advertising or marketing** (and Analytics for measurement) |
| Is this data required or optional? | Required |
| Is all user data encrypted in transit? | **Yes** (AdMob uses HTTPS) |
| Do you provide a way for users to request that their data be deleted? | Point to device *Settings → Google → Ads* (reset/limit advertising ID); local game data is removed by uninstalling or *Settings → Reset progress* |

Tip: in the Data safety form, AdMob publishes an official **"Data safety" guidance** list of exactly which types it collects — follow Google's AdMob data-safety help page to match it precisely. The store page will then show these under "Data shared" / "Data collected".

## Step 7 — Closed test (required for new personal accounts)

New personal developer accounts must run a **closed test with at least 12 testers who stay opted in for 14 days in a row** before production access.

1. **Test and release → Testing → Closed testing → Create track** (or use *Alpha*).
2. **Testers:** create an email list with at least 12 Google accounts (friends and family; add 15–20 in case some drop out).
3. **Create release** → upload `app-release.aab` → release name `1.0.0 (1)` → release notes:
   ```
   First release of Block Fusion: drag shapes, clear lines, chain combos.
   ```
4. **Review and roll out**. Google reviews it (hours to a few days).
5. Share the **opt-in link** with testers. Each must open it, tap *Become a tester*, then install from Play.
6. Ask testers to play a few times over the 14 days, and to send you feedback.
7. Fix anything they find, raise `versionCode`, upload again to the same closed track.

## Step 8 — Apply for production

After 14 days with 12+ testers: **Dashboard → Apply for production**. Google asks about your test (how you recruited testers, what feedback you got, what you changed). Answer honestly. Approval usually takes up to 7 days.

Then: **Production → Create release** → add the latest `.aab` → release notes → **Review and roll out**. Consider a staged rollout (for example 20 %) for the first release.

## Before each upload: quick checks

- [ ] `versionCode` raised, `versionName` updated in `app/build.gradle.kts`
- [ ] `./gradlew installRelease -PtestRelease` and play one full game on an emulator or phone
- [ ] If anything in `index.html` changed: bump `VERSION` in `sw.js` too (for the web version)
- [ ] New `.aab` from **Build → Generate Signed App Bundle**, signed with the same upload key
