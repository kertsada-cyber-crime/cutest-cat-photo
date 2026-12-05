#!/usr/bin/env python3
"""Cutest Cat Photo Contest — an original kitten portrait, drawn from scratch.

main.py draws a warm, eye-level portrait of a cream-and-ginger kitten
peeking out of a woven basket: big round amber eyes, a tilted head, one
paw raised to its cheek, soft golden-hour light. Everything is vector
geometry drawn with Pillow at 2x scale and downsampled to 1024x1024 for
smooth edges. Deterministic: no randomness, no network, no external files.

Usage: python3 main.py   (writes $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png)
"""
import os
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor
W = H = 1024 * S           # working canvas
OUT = 1024
CX = W // 2


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(draw, top, bottom):
    for y in range(H):
        draw.line([(0, y), (W, y)], fill=lerp(top, bottom, y / H))


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], **kw)


def soft_disc(base, cx, cy, r, color, alpha):
    """A soft-edged disc composited onto base (RGBA)."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(r * 0.45))
    base.alpha_composite(layer)


def main():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # ---- warm golden-hour background -------------------------------------
    vgrad(d, (250, 205, 150), (255, 240, 214))
    soft_disc(img, 480, 330, 620, (255, 226, 160), 120)   # sun glow, upper left
    soft_disc(img, 1700, 1500, 500, (244, 190, 130), 70)  # warm corner glow
    # soft bokeh
    for (bx, by, br, al) in [(300, 700, 90, 26), (1780, 480, 120, 22),
                             (1650, 1050, 70, 20), (420, 1450, 80, 18),
                             (1900, 1250, 95, 18), (900, 220, 60, 20)]:
        soft_disc(img, bx, by, br, (255, 255, 255), al)

    # ---- basket (woven, warm brown) --------------------------------------
    basket = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(basket)
    bd.rounded_rectangle([CX - 700, 1560, CX + 700, 2080], radius=90,
                         fill=(176, 118, 66, 255))
    # weave: horizontal bands + vertical strands
    for y in (1660, 1770, 1880, 1990):
        bd.line([(CX - 690, y), (CX + 690, y)], fill=(140, 88, 44, 255), width=14)
    for x in range(CX - 640, CX + 641, 110):
        bd.line([(x, 1570), (x, 2060)], fill=(196, 138, 82, 255), width=10)
    # rim
    bd.rounded_rectangle([CX - 730, 1520, CX + 730, 1640], radius=60,
                         fill=(203, 143, 84, 255))
    bd.rounded_rectangle([CX - 730, 1520, CX + 730, 1585], radius=30,
                         fill=(222, 164, 102, 255))
    img.alpha_composite(basket)

    # ---- tail resting on the basket rim, right side ----------------------
    # One smooth thick curve (no separate discs, so no bead effect),
    # hugging the body's right edge down onto the basket, tip curling in.
    tail = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(tail)
    pts = [(1460, 1560), (1580, 1620), (1670, 1720), (1680, 1830),
           (1610, 1900)]
    td.line(pts, fill=(232, 148, 74, 255), width=140, joint="curve")
    td.line(pts, fill=(240, 170, 100, 255), width=100, joint="curve")
    for (tx, ty, dx, dy) in [(1620, 1670, -40, 45), (1670, 1780, -45, 30)]:
        td.line([(tx - dx, ty - dy), (tx + dx, ty + dy)],
                fill=(214, 128, 58, 255), width=14)
    td.ellipse([1540, 1830, 1680, 1970], fill=(240, 170, 100, 255))
    img.alpha_composite(tail)

    # ---- kitten body / fluffy chest --------------------------------------
    body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bdd = ImageDraw.Draw(body)
    ellipse(bdd, CX, 1560, 560, 420, fill=(250, 226, 188, 255))
    ellipse(bdd, CX, 1520, 470, 330, fill=(255, 240, 210, 255))
    # scalloped fur edge on the chest
    for i, fx in enumerate(range(CX - 380, CX + 381, 95)):
        ellipse(bdd, fx, 1330 + (0 if i % 2 == 0 else 26), 62, 58,
                fill=(255, 240, 210, 255))
    img.alpha_composite(body)

    # ---- head -------------------------------------------------------------
    head = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head)
    # ears (slightly tilted with the head)
    hd.polygon([(660, 760), (600, 420), (940, 560)], fill=(240, 168, 96, 255))
    hd.polygon([(1388, 760), (1448, 420), (1108, 560)], fill=(240, 168, 96, 255))
    hd.polygon([(700, 700), (668, 500), (872, 580)], fill=(244, 150, 150, 255))
    hd.polygon([(1348, 700), (1380, 500), (1176, 580)], fill=(244, 150, 150, 255))
    # head: big round kitten face
    ellipse(hd, CX, 950, 470, 430, fill=(250, 214, 160, 255))
    # soft shading at the edges
    ellipse(hd, CX, 950, 470, 430, outline=(232, 168, 96, 255), width=10)
    # forehead tabby stripes
    for (sx, sy, ex, ey) in [(940, 620, 900, 700), (1024, 600, 1024, 690),
                             (1108, 620, 1148, 700)]:
        hd.line([(sx, sy), (ex, ey)], fill=(226, 148, 80, 255), width=22)
    # cheek fur tufts
    for (tx, ty) in [(600, 1080), (1448, 1080), (640, 1180), (1408, 1180)]:
        hd.line([(tx, ty), (tx + (26 if tx < CX else -26), ty + 40)],
                fill=(240, 180, 110, 255), width=12)
    img.alpha_composite(head)

    # ---- face: eyes, nose, mouth, blush, whiskers ------------------------
    face = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(face)
    # eyes: huge, amber, looking straight at the viewer
    for ex in (800, 1248):
        ellipse(fd, ex, 900, 118, 142, fill=(255, 255, 255, 255))
        ellipse(fd, ex, 900, 118, 142, outline=(120, 70, 30, 255), width=8)
        ellipse(fd, ex, 905, 100, 122, fill=(214, 132, 32, 255))
        ellipse(fd, ex, 905, 78, 98, fill=(232, 160, 52, 255))
        ellipse(fd, ex, 905, 52, 72, fill=(30, 20, 12, 255))          # pupil
        ellipse(fd, ex - 34, 852, 26, 30, fill=(255, 255, 255, 255))   # sparkle
        ellipse(fd, ex + 38, 950, 12, 14, fill=(255, 255, 255, 220))   # sparkle 2
    # upper lash line
    for ex in (800, 1248):
        fd.arc([ex - 118, 900 - 142, ex + 118, 900 + 142], start=200,
               end=340, fill=(120, 70, 30, 255), width=12)
    # tiny pink nose
    fd.polygon([(CX - 52, 1060), (CX + 52, 1060), (CX, 1130)],
               fill=(244, 140, 140, 255))
    fd.polygon([(CX - 52, 1060), (CX + 52, 1060), (CX, 1130)],
               outline=(214, 110, 110, 255), width=6)
    # mouth: small "w"
    fd.arc([CX - 62, 1120, CX, 1190], start=10, end=170,
           fill=(150, 90, 50, 255), width=10)
    fd.arc([CX, 1120, CX + 62, 1190], start=10, end=170,
           fill=(150, 90, 50, 255), width=10)
    # blush
    for bx in (700, 1348):
        ellipse(fd, bx, 1100, 62, 34, fill=(244, 150, 130, 110))
    # whiskers
    for side in (-1, 1):
        for wy, bend in ((1000, -30), (1060, 0), (1120, 30)):
            x0 = CX + side * 120
            fd.line([(x0, wy), (x0 + side * 300, wy + bend)],
                    fill=(255, 250, 240, 220), width=7)
    img.alpha_composite(face)

    # ---- raised paw against the cheek -------------------------------------
    paw = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(paw)
    ellipse(pd, 660, 1300, 118, 150, fill=(250, 226, 188, 255))
    ellipse(pd, 660, 1300, 118, 150, outline=(232, 168, 96, 255), width=8)
    # toe beans
    for (px, py) in [(620, 1215), (660, 1195), (700, 1215)]:
        ellipse(pd, px, py, 20, 26, fill=(244, 150, 150, 255))
    ellipse(pd, 660, 1280, 34, 26, fill=(244, 150, 150, 255))
    img.alpha_composite(paw)

    # ---- yarn ball at the basket's foot -----------------------------------
    yarn = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    yd = ImageDraw.Draw(yarn)
    ellipse(yd, 420, 1900, 120, 115, fill=(214, 90, 90, 255))
    for ang in range(0, 180, 30):
        yd.arc([300, 1785, 540, 2015], start=ang, end=ang + 120,
               fill=(176, 60, 60, 255), width=10)
    yd.line([(530, 1900), (700, 1960), (860, 1900)],
            fill=(214, 90, 90, 255), width=10)
    img.alpha_composite(yarn)

    # ---- gentle vignette ---------------------------------------------------
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-220, -220, W + 220, H + 220], outline=(150, 90, 40, 60),
               width=260)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    img.alpha_composite(vig)

    # ---- finish: flatten on warm white, downscale, save -------------------
    flat = Image.new("RGB", (W, H), (255, 240, 214))
    flat.paste(img, mask=img.split()[3])
    flat = flat.resize((OUT, OUT), Image.LANCZOS)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    flat.save(path, format="PNG", optimize=True)
    print("wrote", path, flat.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
