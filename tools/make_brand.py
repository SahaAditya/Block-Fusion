"""Generate the Block Fusion logo, app icons and store graphics.

Run from the repo root:  python tools/make_brand.py
Needs Pillow:            pip install pillow

Everything is drawn from the same geometry into SVG (vector) and PNG, so the
logo stays identical at every size. No fonts are used: the wordmark is built
from rounded blocks, like the game itself.
"""
import random
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
ICONS, BRAND = ROOT / "icons", ROOT / "branding"

BOARD = "#26243c"
HOLE = "#34324f"
INK = "#1f1b2e"
CORAL, AMBER, TEAL, BLUE, PINK, VIOLET = "#ff6b5b", "#ffb627", "#2ec4b6", "#3a86ff", "#ff5d8f", "#8a5cf6"
SPARK = "#ffe98a"

# ---------- colour helpers ----------
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def hexc(t):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in t)

def mix(a, b, f):
    a, b = rgb(a), rgb(b)
    return hexc(tuple(a[i] + (b[i] - a[i]) * f for i in range(3)))

def dark(c, f):
    return mix(c, "#000000", f)

# ---------- two drawing backends with one interface ----------
class Svg:
    def __init__(self, w, h, bg=None):
        self.w, self.h, self.el = w, h, []
        if bg:
            self.el.append(f'<rect width="{w}" height="{h}" fill="{bg}"/>')

    def rrect(self, x, y, w, h, r, fill):
        r = min(r, w / 2, h / 2)
        self.el.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r:.2f}" fill="{fill}"/>')

    def poly(self, pts, fill):
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.el.append(f'<polygon points="{p}" fill="{fill}"/>')

    def save(self, path, title="Block Fusion"):
        body = "\n  ".join(self.el)
        path.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w:.0f} {self.h:.0f}" '
                        f'width="{self.w:.0f}" height="{self.h:.0f}" role="img" aria-label="{title}">\n'
                        f'  <title>{title}</title>\n  {body}\n</svg>\n', encoding="utf-8")


class Png:
    SS = 4  # supersampling for smooth edges

    def __init__(self, w, h, bg=None):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (round(w * self.SS), round(h * self.SS)), rgb(bg) + (255,) if bg else (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def rrect(self, x, y, w, h, r, fill):
        s = self.SS
        r = min(r, w / 2, h / 2)
        self.d.rounded_rectangle([x * s, y * s, (x + w) * s - 1, (y + h) * s - 1], radius=r * s, fill=fill)

    def poly(self, pts, fill):
        self.d.polygon([(x * self.SS, y * self.SS) for x, y in pts], fill=fill)

    def save(self, path, rgb_only=False):
        out = self.img.resize((round(self.w), round(self.h)), Image.LANCZOS)
        if rgb_only:
            out = out.convert("RGB")
        out.save(path, optimize=True)


def both(w, h, bg, draw, name, png_sizes=(), folder=BRAND, rgb_only=False):
    """Draw once into SVG (at w x h) and into PNGs at each requested pixel width."""
    if name:
        sv = Svg(w, h, bg); draw(sv, 1.0); sv.save(folder / f"{name}.svg")
    for pw, fname in png_sizes:
        k = pw / w
        pg = Png(w * k, h * k, bg); draw(pg, k); pg.save(folder / fname, rgb_only)


# ---------- the pieces ----------
def block(cv, x, y, c, col):
    """One glossy game block: shadow base, body, light edge, highlight."""
    r = c * 0.24
    cv.rrect(x, y, c, c, r, dark(col, 0.28))
    cv.rrect(x, y, c, c * 0.88, r, col)
    cv.rrect(x + c * 0.08, y + c * 0.06, c * 0.84, c * 0.14, c * 0.07, mix(col, "#ffffff", 0.32))
    cv.rrect(x + c * 0.17, y + c * 0.25, c * 0.27, c * 0.13, c * 0.065, mix(col, "#ffffff", 0.62))


def spark(cv, cx, cy, R, ground):
    """Fusion energy: soft glow rings and a four-point star."""
    for f, k in ((1.0, 0.18), (0.72, 0.36)):
        cv.rrect(cx - R * f, cy - R * f, 2 * R * f, 2 * R * f, R * f, mix(ground, PINK, k))
    pts = []
    for i in range(8):
        import math
        a = math.pi / 4 * i - math.pi / 2
        rr = R * 0.95 if i % 2 == 0 else R * 0.26
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    cv.poly(pts, SPARK)
    cv.rrect(cx - R * 0.16, cy - R * 0.16, R * 0.32, R * 0.32, R * 0.16, "#ffffff")


# The mark: an "F" assembled from three game pieces on a 3x3 board,
# with a spark in the open corner where the next piece will fuse.
MARK = [  # (row, col, colour)
    (0, 0, AMBER), (0, 1, AMBER), (0, 2, AMBER),
    (1, 0, CORAL), (1, 1, CORAL),
    (2, 0, TEAL),
]
HOLES = [(1, 2), (2, 1)]
SPARK_AT = (2, 2)


def mark(cv, x, y, s, full_bleed=False, shape=None, area_frac=None, mono=None):
    """shape: 'tile' (rounded square), 'square' (full bleed), 'circle', or 'none' (transparent).
    mono: draw flat in this one colour (Android themed icon)."""
    shape = shape or ("square" if full_bleed else "tile")
    if shape == "square":
        cv.rrect(x, y, s, s, 0, BOARD)
    elif shape == "tile":
        cv.rrect(x, y, s, s, s * 0.225, BOARD)
    elif shape == "circle":
        cv.rrect(x, y, s, s, s / 2, BOARD)
    area = s * (area_frac or (0.56 if shape in ("square", "circle") else 0.66))  # 0.56: maskable safe zone
    gap = area * 0.06
    c = (area - 2 * gap) / 3
    ox = x + (s - area) / 2
    oy = y + (s - area) / 2 - c * 0.02
    pos = lambda r, k: (ox + k * (c + gap), oy + r * (c + gap))
    if mono:
        for r, k, _ in MARK:
            px, py = pos(r, k); cv.rrect(px, py, c, c, c * 0.24, mono)
        px, py = pos(*SPARK_AT)
        import math
        R, cx, cy = c * 0.46, px + c / 2, py + c / 2
        cv.poly([(cx + (R * 0.95 if i % 2 == 0 else R * 0.26) * math.cos(math.pi / 4 * i - math.pi / 2),
                  cy + (R * 0.95 if i % 2 == 0 else R * 0.26) * math.sin(math.pi / 4 * i - math.pi / 2))
                 for i in range(8)], mono)
        return
    for r, k in HOLES:
        px, py = pos(r, k); cv.rrect(px, py, c, c, c * 0.24, HOLE)
    px, py = pos(*SPARK_AT); cv.rrect(px, py, c, c, c * 0.24, HOLE)
    spark(cv, px + c / 2, py + c / 2, c * 0.46, HOLE)
    for r, k, col in MARK:
        px, py = pos(r, k); block(cv, px, py, c, col)


ANDROID_RES = ROOT / "app" / "src" / "main" / "res"
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}


def android_icons():
    """Launcher icons for the Android app: legacy PNGs (API 24-25) and adaptive-icon layers."""
    for name, k in DENSITIES.items():
        d = ANDROID_RES / f"mipmap-{name}"
        d.mkdir(parents=True, exist_ok=True)
        for fname, shape in (("ic_launcher.png", "tile"), ("ic_launcher_round.png", "circle")):
            px = round(48 * k)
            cv = Png(px, px); mark(cv, 0, 0, px, shape=shape); cv.save(d / fname)
        fg = round(108 * k)  # adaptive layers are 108dp; the launcher shows the central ~72dp
        cv = Png(fg, fg); mark(cv, 0, 0, fg, shape="none", area_frac=0.44); cv.save(d / "ic_launcher_foreground.png")
        cv = Png(fg, fg); mark(cv, 0, 0, fg, shape="none", area_frac=0.44, mono="#ffffff"); cv.save(d / "ic_launcher_monochrome.png")


# Block lettering, 5 rows tall.
GLYPHS = {
    "B": ["xxx.", "x..x", "xxx.", "x..x", "xxx."],
    "L": ["x..", "x..", "x..", "x..", "xxx"],
    "O": [".xx.", "x..x", "x..x", "x..x", ".xx."],
    "C": [".xxx", "x...", "x...", "x...", ".xxx"],
    "K": ["x..x", "x.x.", "xx..", "x.x.", "x..x"],
    "F": ["xxx", "x..", "xx.", "x..", "x.."],
    "U": ["x..x", "x..x", "x..x", "x..x", ".xx."],
    "S": [".xxx", "x...", ".xx.", "...x", "xxx."],
    "I": ["x", "x", "x", "x", "x"],
    "N": ["x..x", "xx.x", "x.xx", "x..x", "x..x"],
}
GAP = 0.07      # gap between cells, in cells
KERN = 0.9      # space between letters, in cells


def word_width(text, u):
    p = u * (1 + GAP)
    cols = sum(len(GLYPHS[ch][0]) for ch in text) + KERN * (len(text) - 1)
    return cols * p - u * GAP


def word(cv, text, x, y, u, colours, glossy):
    p = u * (1 + GAP)
    for i, ch in enumerate(text):
        g = GLYPHS[ch]
        col = colours[i % len(colours)]
        for r, row in enumerate(g):
            for k, v in enumerate(row):
                if v != "x":
                    continue
                cx, cy = x + k * p, y + r * p
                if glossy:
                    block(cv, cx, cy, u, col)
                else:
                    cv.rrect(cx, cy, u, u, u * 0.26, col)
        x += (len(g[0]) + KERN) * p


FUSION_COLS = [CORAL, AMBER, TEAL, BLUE, PINK, VIOLET]


def lockup(cv, x, y, M, ink):
    """Mark + two-line wordmark. Returns total width."""
    u = M * 0.82 / (2 * (5 + 4 * GAP) + 1.5)
    mark(cv, x, y, M)
    wx = x + M * 1.16
    h5 = 5 * u + 4 * u * GAP
    top = y + (M - (2 * h5 + 1.5 * u)) / 2
    word(cv, "BLOCK", wx, top, u, [ink], glossy=False)
    word(cv, "FUSION", wx, top + h5 + 1.5 * u, u, FUSION_COLS, glossy=True)
    return M * 1.16 + max(word_width("BLOCK", u), word_width("FUSION", u))


def lockup_size(M):
    u = M * 0.82 / (2 * (5 + 4 * GAP) + 1.5)
    return M * 1.16 + max(word_width("BLOCK", u), word_width("FUSION", u)), M


# ---------- outputs ----------
def main():
    ICONS.mkdir(exist_ok=True); BRAND.mkdir(exist_ok=True)

    # Mark alone (transparent corners)
    both(1024, 1024, None, lambda cv, k: mark(cv, 0, 0, 1024 * k), "logo-mark",
         [(1024, "logo-mark-1024.png")])
    # App icons
    both(512, 512, None, lambda cv, k: mark(cv, 0, 0, 512 * k), None,
         [(192, "icon-192.png"), (512, "icon-512.png")], ICONS)
    both(512, 512, None, lambda cv, k: mark(cv, 0, 0, 512 * k, True), None,
         [(512, "icon-maskable-512.png")], ICONS)
    both(512, 512, None, lambda cv, k: mark(cv, 0, 0, 512 * k, True), None,
         [(180, "apple-touch-icon.png")], ICONS, rgb_only=True)
    both(64, 64, None, lambda cv, k: mark(cv, 0, 0, 64 * k), "favicon", [(32, "favicon-32.png")], ICONS)
    sv = Svg(512, 512); mark(sv, 0, 0, 512); sv.save(ICONS / "logo-mark.svg")
    # Google Play: 512x512 full-square icon (Play applies its own rounding)
    both(512, 512, None, lambda cv, k: mark(cv, 0, 0, 512 * k, True), None,
         [(512, "play-store-icon-512.png")], BRAND)  # Play wants a 32-bit (RGBA) PNG

    # Horizontal logo, light and dark backgrounds
    M, pad = 200, 40
    W, H = lockup_size(M)
    W, H = W + 2 * pad, H + 2 * pad
    for name, ink, bg in (("logo-horizontal", INK, None), ("logo-horizontal-dark", "#ffffff", None)):
        both(W, H, bg, lambda cv, k, ink=ink: lockup(cv, pad * k, pad * k, M * k, ink), name,
             [(round(W * 2), f"{name}.png")])

    # Google Play feature graphic, 1024x500
    def feature(cv, k):
        rnd = random.Random(7)
        cols = FUSION_COLS
        for _ in range(38):
            c = rnd.uniform(26, 58)
            x, y = rnd.uniform(-30, 1024), rnd.uniform(-30, 500)
            if 150 < x + c / 2 < 874 and 90 < y + c / 2 < 410:
                continue
            col = mix(BOARD, rnd.choice(cols), rnd.uniform(0.14, 0.28))
            cv.rrect(x * k, y * k, c * k, c * k, c * 0.24 * k, col)
        Mf = 210
        lw, lh = lockup_size(Mf)
        lockup(cv, (1024 - lw) / 2 * k, (500 - lh) / 2 * k, Mf * k, "#ffffff")
    both(1024, 500, BOARD, feature, "play-feature-graphic", [(1024, "play-feature-graphic-1024x500.png")],
         rgb_only=True)

    if (ROOT / "app").exists():
        android_icons()
    print("Wrote", sorted(p.name for p in ICONS.iterdir()), sorted(p.name for p in BRAND.iterdir()))


if __name__ == "__main__":
    main()
