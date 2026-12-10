"""Generate Block Fusion app icons.

Run from the repo root:  python tools/make_icons.py
Needs Pillow:            pip install pillow
"""
from pathlib import Path
from PIL import Image, ImageDraw

BOARD = "#26243c"
HOLE = "#34324f"
COLORS = ["#ff6b5b", "#ffb627", "#2ec4b6", "#3a86ff", "#ff5d8f", "#8a5cf6"]
# 4x4 grid: colour index per cell, None = empty hole
LAYOUT = [
    [None, 1, 1, None],
    [0, 0, 1, 3],
    [0, 2, 2, 3],
    [4, 4, 2, 5],
]
SS = 4  # supersampling factor for smooth edges
OUT = Path(__file__).resolve().parent.parent / "icons"


def shade(hex_color, f):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    else:
        r, g, b = (int(c * (1 + f)) for c in (r, g, b))
    return (r, g, b, 255)


def draw_icon(size, maskable):
    S = size * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable:
        # full-bleed background; artwork kept inside the central 80% safe zone
        d.rectangle([0, 0, S, S], fill=BOARD)
        area = S * 0.62
    else:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=S * 0.22, fill=BOARD)
        area = S * 0.74
    n = len(LAYOUT)
    gap = area * 0.05
    cell = (area - gap * (n - 1)) / n
    x0 = y0 = (S - area) / 2
    r = cell * 0.22
    for row, cols in enumerate(LAYOUT):
        for col, k in enumerate(cols):
            x = x0 + col * (cell + gap)
            y = y0 + row * (cell + gap)
            box = [x, y, x + cell, y + cell]
            if k is None:
                d.rounded_rectangle(box, radius=r, fill=HOLE)
                continue
            c = COLORS[k]
            # base shadow, body, top light edge, gloss highlight
            d.rounded_rectangle(box, radius=r, fill=shade(c, -0.25))
            d.rounded_rectangle([x, y, x + cell, y + cell * 0.9], radius=r, fill=c)
            d.rounded_rectangle([x + cell * 0.08, y + cell * 0.06, x + cell * 0.92, y + cell * 0.2],
                                radius=r * 0.6, fill=shade(c, 0.35))
            d.rounded_rectangle([x + cell * 0.18, y + cell * 0.26, x + cell * 0.44, y + cell * 0.4],
                                radius=cell * 0.06, fill=(255, 255, 255, 140))
    return img.resize((size, size), Image.LANCZOS)


def main():
    OUT.mkdir(exist_ok=True)
    for size in (192, 512):
        draw_icon(size, False).save(OUT / f"icon-{size}.png")
    draw_icon(512, True).save(OUT / "icon-maskable-512.png")
    draw_icon(180, True).convert("RGB").save(OUT / "apple-touch-icon.png")
    print("Icons written to", OUT)


if __name__ == "__main__":
    main()
