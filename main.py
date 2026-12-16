#!/usr/bin/env python3
"""Sofa Fluff Denial — security-camera fisheye cartoon.

A golden retriever sits proudly in the middle of an exploded sofa cushion,
staring innocently into CAM 03 as if nothing happened. Deterministic PIL
drawing; writes a 1024x1024 PNG to /output/entry.png (or ./entry.png when
/output is unavailable, e.g. local testing).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
OUT = "/output/entry.png"

# warm living-room palette
WALL = (246, 225, 196)
WALL_D = (232, 203, 168)
FLOOR = (178, 118, 74)
FLOOR_D = (150, 94, 56)
RUG = (196, 84, 72)
RUG_D = (168, 64, 58)
SOFA = (47, 128, 124)
SOFA_D = (34, 100, 97)
SOFA_L = (74, 158, 150)
GOLD = (232, 168, 76)
GOLD_D = (198, 128, 48)
GOLD_L = (248, 205, 130)
CREAM = (255, 240, 214)
FLUFF = (255, 252, 246)
FLUFF_SH = (232, 222, 205)
INK = (58, 40, 30)
PINK = (244, 130, 145)


def font(size, bold=True):
    name = "DejaVuSansMono-Bold.ttf" if bold else "DejaVuSansMono.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        p = base + name
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def ell(d, box, fill, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def fluff(d, cx, cy, r, rng, outline=(214, 200, 178)):
    """A puffy cloud of sofa stuffing: overlapping white lobes."""
    lobes = 7
    for i in range(lobes):
        a = 2 * math.pi * i / lobes
        lx = cx + math.cos(a) * r * 0.55
        ly = cy + math.sin(a) * r * 0.42
        lr = r * (0.52 + 0.14 * rng.random())
        ell(d, [lx - lr, ly - lr * 0.82, lx + lr, ly + lr * 0.82],
            FLUFF, outline, 3)
    ell(d, [cx - r * 0.72, cy - r * 0.58, cx + r * 0.72, cy + r * 0.58],
        FLUFF)
    # soft inner shading strokes
    for _ in range(3):
        sx = cx + rng.uniform(-0.4, 0.4) * r
        sy = cy + rng.uniform(-0.2, 0.35) * r
        d.arc([sx - r * 0.28, sy - r * 0.2, sx + r * 0.28, sy + r * 0.2],
              15, 165, fill=FLUFF_SH, width=4)


def draw():
    rng = random.Random(20261216)
    img = Image.new("RGB", (W, H), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- room: wall, wainscot line, floorboards (fisheye-ish bow) ----
    d.rectangle([0, 640, W, H], fill=FLOOR)
    for i in range(7):
        y = 660 + i * 56
        d.line([(0, y + 26), (512, y - 8), (W, y + 26)], fill=FLOOR_D, width=5)
    d.rectangle([0, 628, W, 646], fill=WALL_D)
    # picture frame, knocked crooked by the blast
    d.polygon([(96, 120), (300, 92), (318, 268), (112, 296)], fill=(120, 82, 52))
    d.polygon([(116, 136), (286, 112), (300, 254), (130, 278)], fill=(196, 222, 226))
    ell(d, [176, 150, 232, 206], (250, 205, 92))          # sun in painting
    d.polygon([(130, 278), (196, 208), (244, 252), (278, 222), (300, 254)],
              fill=(110, 168, 110))
    # wall clock, also crooked
    ell(d, [742, 96, 862, 216], CREAM, INK, 7)
    d.line([(802, 156), (802, 116)], fill=INK, width=8)
    d.line([(802, 156), (836, 176)], fill=INK, width=8)
    ell(d, [794, 148, 810, 164], (210, 60, 50))

    # ---- rug ----
    ell(d, [70, 700, 954, 1010], RUG)
    ell(d, [130, 730, 894, 980], RUG_D)
    ell(d, [196, 762, 828, 950], RUG)

    # ---- exploded sofa behind the dog ----
    # backrest
    d.rounded_rectangle([118, 330, 906, 640], 70, fill=SOFA, outline=SOFA_D, width=8)
    # two back cushions; right one burst open
    d.rounded_rectangle([150, 362, 492, 600], 46, fill=SOFA_L, outline=SOFA_D, width=6)
    d.rounded_rectangle([532, 362, 874, 600], 46, fill=SOFA_L, outline=SOFA_D, width=6)
    # torn hole in right cushion: jagged dark mouth with stuffing erupting
    hole = [(648, 402), (712, 372), (752, 420), (820, 392), (838, 472),
            (780, 500), (796, 556), (716, 538), (668, 568), (648, 492),
            (606, 456)]
    d.polygon(hole, fill=(28, 62, 60), outline=SOFA_D)
    for (fx, fy, fr) in [(706, 470, 66), (640, 430, 44), (786, 452, 48),
                         (716, 540, 52), (812, 540, 40)]:
        fluff(d, fx, fy, fr, rng)
    # second tear ripped across the left cushion, stuffing spilling out
    tear = [(196, 452), (258, 428), (292, 470), (356, 446), (372, 512),
            (312, 534), (330, 580), (262, 560), (216, 584), (204, 518),
            (172, 492)]
    d.polygon(tear, fill=(28, 62, 60), outline=SOFA_D)
    for (fx, fy, fr) in [(272, 500, 54), (206, 462, 36), (348, 486, 38)]:
        fluff(d, fx, fy, fr, rng)
    # seat cushions + base
    d.rounded_rectangle([150, 586, 500, 690], 34, fill=SOFA, outline=SOFA_D, width=6)
    d.rounded_rectangle([524, 586, 874, 690], 34, fill=SOFA, outline=SOFA_D, width=6)
    d.rounded_rectangle([118, 672, 906, 742], 30, fill=SOFA_D)
    # armrests
    d.rounded_rectangle([78, 470, 196, 730], 52, fill=SOFA, outline=SOFA_D, width=8)
    d.rounded_rectangle([828, 470, 946, 730], 52, fill=SOFA, outline=SOFA_D, width=8)
    ell(d, [92, 478, 182, 548], SOFA_L, SOFA_D, 5)
    ell(d, [842, 478, 932, 548], SOFA_L, SOFA_D, 5)
    # a spring poking out of the seat, cartoon classic
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((300 + math.sin(t * math.pi * 7) * 20, 640 - t * 118))
    d.line(pts, fill=(120, 124, 132), width=7)

    # ---- airborne fluff everywhere (the crime scene) ----
    air = [(180, 300, 40), (330, 210, 34), (520, 160, 30), (700, 240, 38),
           (880, 320, 42), (120, 470, 36), (920, 520, 34), (430, 300, 26),
           (610, 320, 28), (250, 560, 30), (150, 660, 44), (890, 680, 46)]
    for (fx, fy, fr) in air:
        fluff(d, fx, fy, fr, rng)
    # tiny drifting bits
    for _ in range(46):
        x, y = rng.uniform(60, 964), rng.uniform(120, 760)
        r = rng.uniform(5, 13)
        ell(d, [x - r, y - r * 0.75, x + r, y + r * 0.75], FLUFF, (214, 200, 178), 2)

    # ================= THE DOG =================
    # tail wagging behind, motion arcs
    tail = [(636, 812), (700, 742), (766, 694), (820, 676), (846, 700),
            (826, 744), (776, 792), (724, 850), (676, 884), (640, 866)]
    d.polygon(tail, fill=GOLD_D, outline=(160, 100, 36))
    d.polygon([(766, 694), (820, 676), (846, 700), (826, 744), (788, 756),
               (752, 728)], fill=GOLD_L)
    # haunches (sitting)
    ell(d, [286, 724, 470, 936], GOLD, GOLD_D, 6)
    ell(d, [554, 724, 738, 936], GOLD, GOLD_D, 6)
    # body / chest
    ell(d, [356, 540, 668, 922], GOLD, GOLD_D, 6)
    ell(d, [424, 612, 600, 900], GOLD_L)                    # chest blaze
    for i in range(5):                                       # chest fur zigzag
        x = 452 + i * 30
        d.polygon([(x, 640), (x + 16, 686), (x + 32, 640)], fill=GOLD_L)
    # front legs straight down, proud sit
    d.rounded_rectangle([404, 730, 478, 918], 34, fill=GOLD, outline=GOLD_D, width=6)
    d.rounded_rectangle([546, 730, 620, 918], 34, fill=GOLD, outline=GOLD_D, width=6)
    # paws
    ell(d, [386, 884, 496, 946], GOLD_L, GOLD_D, 6)
    ell(d, [528, 884, 638, 946], GOLD_L, GOLD_D, 6)
    for px in (424, 452, 566, 594):
        d.line([(px, 902), (px, 930)], fill=GOLD_D, width=5)
    # side paws peeking by haunches
    ell(d, [262, 886, 366, 944], GOLD_L, GOLD_D, 6)
    ell(d, [658, 886, 762, 944], GOLD_L, GOLD_D, 6)

    # floppy ears (behind head)
    d.polygon([(392, 300), (300, 330), (286, 540), (352, 596), (420, 520),
               (428, 380)], fill=GOLD_D, outline=(160, 100, 36))
    d.polygon([(632, 300), (724, 330), (738, 540), (672, 596), (604, 520),
               (596, 380)], fill=GOLD_D, outline=(160, 100, 36))
    d.polygon([(368, 356), (326, 520), (366, 548), (400, 420)], fill=(176, 112, 42))
    d.polygon([(656, 356), (698, 520), (658, 548), (624, 420)], fill=(176, 112, 42))

    # head — big, round, unmistakably golden
    ell(d, [348, 236, 676, 600], GOLD, GOLD_D, 7)
    ell(d, [396, 262, 628, 430], GOLD_L)                     # forehead light
    # cheek fluff
    fluff(d, 392, 520, 40, rng)
    fluff(d, 632, 520, 40, rng)
    # muzzle
    ell(d, [424, 440, 600, 606], CREAM, GOLD_D, 5)
    # nose
    d.rounded_rectangle([466, 452, 558, 522], 30, fill=(52, 38, 34))
    ell(d, [482, 462, 516, 486], (120, 100, 96))             # nose shine
    # mouth: innocent little smile, tongue lolling to one side
    d.line([(512, 522), (512, 552)], fill=INK, width=6)
    d.arc([448, 510, 512, 584], 20, 120, fill=INK, width=7)
    d.arc([512, 510, 576, 584], 60, 160, fill=INK, width=7)
    d.polygon([(528, 556), (592, 548), (600, 622), (566, 650), (532, 624)],
              fill=PINK, outline=(206, 96, 112))
    d.line([(564, 566), (566, 630)], fill=(206, 96, 112), width=5)
    # eyes: wide, innocent, staring straight into the camera
    for cx in (446, 578):
        ell(d, [cx - 34, cy := 392, cx + 34, cy + 68], (255, 255, 255), INK, 5)
        ell(d, [cx - 17, 404, cx + 17, 452], (74, 46, 28))
        ell(d, [cx - 8, 414, cx + 8, 440], (24, 16, 12))
        ell(d, [cx + 2, 406, cx + 14, 420], (255, 255, 255))
    # raised guilty brows
    d.arc([404, 330, 492, 396], 195, 330, fill=GOLD_D, width=11)
    d.arc([532, 330, 620, 396], 210, 345, fill=GOLD_D, width=11)

    # evidence ON the dog: fluff on head + nose + ear
    fluff(d, 512, 238, 52, rng)
    fluff(d, 612, 286, 34, rng)
    fluff(d, 548, 452, 22, rng)
    fluff(d, 330, 470, 30, rng)

    # ---- fluff piles he sits in ----
    for (fx, fy, fr) in [(222, 930, 68), (802, 930, 70), (512, 982, 66),
                         (140, 830, 56), (884, 836, 58), (322, 978, 54),
                         (706, 978, 54)]:
        fluff(d, fx, fy, fr, rng)
    # torn strip of sofa fabric draped in the fluff beside him
    d.polygon([(168, 756), (292, 800), (268, 852), (196, 828), (150, 806)],
              fill=SOFA_L, outline=SOFA_D)
    d.line([(186, 780), (262, 816)], fill=SOFA_D, width=5)
    fluff(d, 238, 830, 36, rng)

    # ---- fisheye vignette: dark curved corners ----
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for i in range(90):
        inset = -260 + i * 3.4
        alpha = int(150 * (1 - i / 90))
        vd.ellipse([inset, inset * 0.92, W - inset, H - inset * 0.92],
                   outline=(10, 8, 14, alpha), width=4)
    img = Image.alpha_composite(img.convert("RGBA"), vig)
    d = ImageDraw.Draw(img, "RGBA")

    # curved black frame
    d.rounded_rectangle([6, 6, W - 6, H - 6], 120, outline=(16, 14, 20, 255), width=22)

    # ---- CCTV overlay ----
    f_big = font(36)
    f_small = font(30)
    # top-left label with backing sized to the text
    label = "REC  CAM 03 - LIVING ROOM"
    lw = d.textlength(label, font=f_big)
    d.rounded_rectangle([38, 34, 118 + lw, 94], 14, fill=(10, 10, 16, 175))
    ell(d, [58, 51, 84, 77], (235, 52, 48))                  # REC dot
    d.text((98, 46), label, font=f_big, fill=(255, 255, 255))
    # timestamp bottom-right
    ts = "2026-12-16  07:03:14"
    tw = d.textlength(ts, font=f_small)
    d.rounded_rectangle([W - tw - 76, H - 92, W - 38, H - 34], 12,
                        fill=(10, 10, 16, 165))
    d.text((W - tw - 56, H - 80), ts, font=f_small, fill=(255, 255, 255))
    # bottom-left: the denial, captioned like evidence
    cap = "SUSPECT: UNAWARE"
    cw = d.textlength(cap, font=f_small)
    d.rounded_rectangle([38, H - 92, 76 + cw, H - 34], 12, fill=(10, 10, 16, 165))
    d.text((58, H - 80), cap, font=f_small, fill=(255, 226, 150))
    # corner brackets
    for (x, y, sx, sy) in [(44, 120, 1, 1), (W - 44, 120, -1, 1),
                           (44, H - 120, 1, -1), (W - 44, H - 120, -1, -1)]:
        d.line([(x, y), (x + 54 * sx, y)], fill=(255, 255, 255, 210), width=7)
        d.line([(x, y), (x, y + 54 * sy)], fill=(255, 255, 255, 210), width=7)

    return img.convert("RGB")


def main():
    img = draw()
    out = OUT
    try:
        os.makedirs(os.path.dirname(out), exist_ok=True)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
