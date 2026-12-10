# Block Fusion

A relaxing but addictive block puzzle: drag shapes onto an 8×8 board, fill rows and columns to clear them, and chain clears into combos.

This is the **Version 1 prototype** from the game design document — the core place-and-clear loop, focused and complete. Merging, obstacles, the shop and real monetization are separate later phases.

## Play

Open `index.html` in any modern browser (desktop or mobile). No build step, no server, no internet needed (fonts fall back gracefully offline). To host it, enable **GitHub Pages** on the `main` branch.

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
| Rewarded-ad architecture | ✅ `Ads` module with placements `revive` and `double`, interstitial frequency cap (off by default); a mock provider stands in until a real SDK is wired |

Also included: a skippable 3-step tutorial, Undo (3 per run), XP levels, Fusion Coins, procedurally generated sound effects and ambient music (Web Audio, no asset files).

### Scoring

- Placing a piece: 1 point per block.
- Clearing L lines at once: `(80·L + 20·L·(L−1)) × combo`.
- Combo increases with each placement that clears; it resets after 3 placements without a clear.

### Progression

- XP = score ÷ 10 per run; level thresholds start at 150 XP and grow 15% per level.
- Coins = score ÷ 50 per run, +50 for a new high score; a rewarded ad can double them.
- One revive per run (rewarded ad): clears the two fullest rows and columns and deals a new tray.

## Wiring a real ad SDK

Replace the mock by setting a provider in `index.html`:

```js
Ads.provider = {
  showRewarded: placement => /* resolve true when reward is earned */ Promise.resolve(true),
  showInterstitial: () => Promise.resolve()
};
Ads.interstitials = true; // optional; capped to every 3rd game and 3 minutes apart
```

## Roadmap (from the GDD)

Daily challenges, leaderboard, shop and boosters (Hammer, Shuffle, Clear Line, Bomb), merging mechanics, obstacles, achievements, cloud save, more board sizes, seasonal events, analytics. Menu entries for these are present and marked "Soon".

## Credits

Game concept, design and development: Aditya K. All graphics, sound and music are generated in code; fonts are Fredoka and Nunito (SIL Open Font License) via Google Fonts.
