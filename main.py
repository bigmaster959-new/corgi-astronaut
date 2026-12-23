#!/usr/bin/env python3
"""A cheerful corgi astronaut slurping ramen beside a window over Earth.

Pure standard library: pixels are painted into a bytearray and encoded
as a PNG with zlib + struct, so it runs anywhere Python 3 does.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, rgb, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = rgb
        else:
            px[i] = int(px[i] * (1 - a) + rgb[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + rgb[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + rgb[2] * a)


def ellipse(cx, cy, rx, ry, rgb, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = u * u + v * v
            if d <= 1.0:
                edge = 1.0 if d < 0.92 else (1.0 - d) / 0.08
                put(x, y, rgb, a * max(0.0, min(1.0, edge)))


def ring(cx, cy, rx, ry, thick, rgb, a=1.0, rot=0.0, a0=0.0, a1=6.2832):
    steps = int(max(rx, ry) * 8) + 64
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        x = cx + rx * math.cos(t) * math.cos(rot) - ry * math.sin(t) * math.sin(rot)
        y = cy + rx * math.cos(t) * math.sin(rot) + ry * math.sin(t) * math.cos(rot)
        ellipse(x, y, thick / 2, thick / 2, rgb, a)


def line(x0, y0, x1, y1, thick, rgb, a=1.0):
    n = int(math.hypot(x1 - x0, y1 - y0)) * 2 + 1
    for s in range(n + 1):
        t = s / n
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                thick / 2, thick / 2, rgb, a)


def curve(pts, thick, rgb, a=1.0):
    # Catmull-Rom through the control points, for noodles and smiles.
    p = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(len(p) - 3):
        for s in range(41):
            t = s / 40
            t2, t3 = t * t, t * t * t
            xy = []
            for k in (0, 1):
                xy.append(0.5 * ((2 * p[i + 1][k])
                                 + (-p[i][k] + p[i + 2][k]) * t
                                 + (2 * p[i][k] - 5 * p[i + 1][k]
                                    + 4 * p[i + 2][k] - p[i + 3][k]) * t2
                                 + (-p[i][k] + 3 * p[i + 1][k]
                                    - 3 * p[i + 2][k] + p[i + 3][k]) * t3))
            ellipse(xy[0], xy[1], thick / 2, thick / 2, rgb, a)


def poly(pts, rgb, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                put(x, y, rgb, a)


def rrect(x0, y0, x1, y1, r, rgb, a=1.0):
    poly([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
          (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], rgb, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        ellipse(cx, cy, r, r, rgb, a)


# palette
INK = (43, 36, 64)
CREAM = (255, 246, 226)
ORANGE = (232, 145, 62)
ORANGE_D = (198, 106, 38)
WHITE = (250, 251, 255)
SUIT_SH = (196, 208, 232)
RED = (226, 72, 76)
TEAL = (64, 190, 200)
GOLD = (250, 196, 84)
NOODLE = (250, 214, 120)
BROTH = (244, 164, 76)


def background():
    for y in range(H):
        t = y / H
        rgb = (int(24 + 30 * t), int(28 + 22 * t), int(66 + 40 * t))
        for x in range(W):
            put(x, y, rgb)
    rng = random.Random(7)
    for _ in range(260):
        x, y = rng.randrange(W), rng.randrange(H)
        r = rng.choice((1, 1, 2, 2, 3))
        ellipse(x, y, r, r, (255, 255, 240), rng.uniform(0.35, 0.95))
    # cabin wall panels at the edges
    rrect(-40, 830, 1064, 1064, 30, (52, 58, 104))
    rrect(-40, 830, 1064, 858, 12, (84, 94, 150))
    for x in range(60, 1024, 120):
        ellipse(x, 884, 7, 7, (140, 154, 205))
    rrect(28, 700, 150, 812, 18, (66, 74, 126))
    ellipse(66, 742, 13, 13, RED)
    ellipse(108, 742, 13, 13, TEAL)
    rrect(48, 772, 130, 786, 7, (150, 164, 214))


def window_earth():
    cx, cy, R = 742, 300, 262
    ellipse(cx, cy, R + 34, R + 34, (96, 108, 160))
    ellipse(cx, cy, R + 22, R + 22, (170, 184, 220))
    ellipse(cx, cy, R, R, (10, 16, 48))
    rng = random.Random(11)
    for _ in range(120):
        ang, rr = rng.uniform(0, 6.283), R * math.sqrt(rng.uniform(0, 0.98))
        ellipse(cx + rr * math.cos(ang), cy + rr * math.sin(ang),
                rng.choice((1, 2)), rng.choice((1, 2)), WHITE, 0.9)
    # Earth: big blue limb sweeping across the lower window
    ex, ey, er = cx + 40, cy + 330, 330
    for y in range(cy - R, cy + R + 1):
        for x in range(cx - R, cx + R + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 > R * R:
                continue
            d = math.hypot(x - ex, y - ey)
            if d < er:
                t = d / er
                put(x, y, (int(38 + 70 * t), int(118 + 60 * t),
                           int(205 + 40 * t)))
            elif d < er + 16:
                put(x, y, (140, 220, 255), 0.55 * (1 - (d - er) / 16))
    # continents and cloud swirls, clipped to the Earth disc by hand
    blobs = [(640, 470, 95, 44, (84, 196, 120)), (790, 520, 120, 52, (70, 184, 110)),
             (905, 455, 70, 36, (96, 205, 128)), (700, 430, 60, 26, WHITE),
             (850, 485, 88, 30, WHITE), (610, 525, 70, 24, WHITE),
             (940, 540, 76, 28, WHITE)]
    for bx, by, brx, bry, col in blobs:
        for y in range(by - bry, by + bry + 1):
            for x in range(bx - brx, bx + brx + 1):
                if ((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2 <= 1 \
                        and (x - cx) ** 2 + (y - cy) ** 2 <= R * R \
                        and math.hypot(x - ex, y - ey) < er - 4:
                    put(x, y, col, 0.72 if col == WHITE else 1.0)
    ring(cx, cy, R + 22, R + 22, 10, (210, 220, 245))
    for k in range(12):
        ang = k * math.pi / 6
        ellipse(cx + (R + 28) * math.cos(ang), cy + (R + 28) * math.sin(ang),
                8, 8, (120, 134, 186))
    # glass shine
    curve([(cx - 190, cy - 60), (cx - 150, cy - 150), (cx - 60, cy - 205)],
          26, WHITE, 0.16)
    curve([(cx - 215, cy + 30), (cx - 200, cy - 40)], 14, WHITE, 0.12)


def corgi():
    # tail puff and floating legs behind the suit body
    ellipse(238, 640, 52, 44, CREAM, rot=-0.5)
    ellipse(252, 622, 34, 28, ORANGE, rot=-0.5)
    line(330, 742, 262, 828, 58, WHITE)          # left leg kicked out
    ellipse(252, 840, 44, 30, RED, rot=0.5)      # boot
    ellipse(238, 826, 30, 18, (255, 150, 140), rot=0.5)
    line(520, 756, 600, 838, 58, WHITE)          # right leg
    ellipse(614, 850, 46, 30, RED, rot=-0.4)
    ellipse(628, 836, 30, 18, (255, 150, 140), rot=-0.4)
    # backpack
    rrect(196, 470, 292, 690, 34, (120, 140, 196))
    rrect(216, 496, 272, 560, 16, TEAL)
    ellipse(244, 606, 20, 20, GOLD)
    ellipse(244, 652, 14, 14, RED)
    # chubby suit body, tilted as if drifting
    ellipse(428, 618, 196, 168, WHITE, rot=-0.18)
    ellipse(452, 664, 150, 118, SUIT_SH, a=0.55, rot=-0.18)
    ellipse(428, 600, 168, 140, WHITE, rot=-0.18)
    ellipse(470, 640, 104, 92, (255, 238, 214), rot=-0.18)   # belly panel
    # chest control box with candy buttons, low enough to clear the collar
    rrect(348, 616, 474, 706, 20, (84, 96, 150))
    rrect(360, 628, 462, 656, 10, (28, 40, 80))
    for i, col in enumerate((RED, GOLD, TEAL, (140, 230, 140))):
        ellipse(382 + i * 26, 682, 10, 10, col)
    curve([(370, 642), (396, 634), (422, 644), (450, 636)], 5, TEAL)
    # mission patch: a tiny planet
    ellipse(548, 552, 34, 34, (52, 110, 210))
    ring(548, 552, 48, 15, 8, GOLD, rot=-0.35)
    ellipse(536, 540, 12, 9, (120, 220, 150))
    # suit stripes
    curve([(300, 520), (360, 486), (440, 478)], 16, RED)
    curve([(306, 700), (380, 742), (470, 744)], 14, TEAL)


def head_and_helmet():
    # ears first, poking up inside the bubble
    for ex, rot in ((330, -0.32), (512, 0.30)):
        ellipse(ex, 238, 46, 92, ORANGE, rot=rot)
        ellipse(ex + (8 if ex < 420 else -8), 248, 26, 62, (255, 190, 170), rot=rot)
    # face
    ellipse(422, 386, 168, 148, ORANGE)
    ellipse(422, 452, 118, 92, CREAM)            # muzzle blaze
    ellipse(338, 420, 58, 66, (246, 178, 104))   # cheek warmth
    ellipse(506, 420, 58, 66, (246, 178, 104))
    ellipse(422, 330, 62, 66, CREAM)             # forehead blaze
    # blissful closed eyes, arched high
    curve([(316, 384), (346, 356), (380, 382)], 13, INK)
    curve([(464, 382), (498, 356), (528, 384)], 13, INK)
    ellipse(318, 452, 30, 18, (255, 150, 140), 0.75)   # blush
    ellipse(526, 452, 30, 18, (255, 150, 140), 0.75)
    # nose and open slurping mouth
    ellipse(422, 446, 34, 24, INK)
    ellipse(410, 438, 11, 7, WHITE, 0.85)
    ellipse(440, 512, 44, 36, (120, 44, 52))     # open mouth
    ellipse(440, 532, 30, 18, (240, 120, 130))   # tongue
    curve([(396, 492), (422, 506), (448, 492)], 9, INK)
    # helmet bubble over everything
    ring(422, 372, 238, 238, 16, (190, 226, 250), 0.85)
    ring(422, 372, 224, 224, 5, WHITE, 0.5)
    curve([(262, 250), (310, 176), (404, 140)], 30, WHITE, 0.20)
    curve([(238, 360), (252, 282)], 16, WHITE, 0.14)
    ellipse(596, 512, 20, 20, GOLD)              # helmet lamp / knob
    ellipse(596, 512, 10, 10, (255, 240, 180))
    # collar ring where bubble meets suit: a slim band, not a hula hoop
    ring(422, 578, 138, 34, 18, (150, 168, 214))
    ring(422, 578, 138, 34, 6, RED)


def ramen():
    # cup held low right of the muzzle, tilted toward the dog
    cx, cy = 660, 640
    poly([(cx - 118, cy - 40), (cx + 118, cy - 64), (cx + 84, cy + 128),
          (cx - 84, cy + 128)], (255, 250, 238))
    poly([(cx - 104, cy + 22), (cx + 106, cy + 2), (cx + 96, cy + 62),
          (cx - 96, cy + 80)], RED)
    ellipse(cx, cy + 96, 40, 30, GOLD)
    ellipse(cx, cy + 96, 26, 19, (255, 250, 238))
    ellipse(cx - 9, cy + 90, 5, 6, INK)
    ellipse(cx + 9, cy + 90, 5, 6, INK)
    curve([(cx - 10, cy + 104), (cx, cy + 110), (cx + 10, cy + 104)], 4, INK)
    # broth surface
    ellipse(cx, cy - 52, 118, 34, BROTH)
    ellipse(cx, cy - 56, 104, 27, (250, 190, 96))
    for dx, dy in ((-60, -58), (-18, -66), (30, -60), (66, -66), (4, -48)):
        curve([(cx + dx - 22, cy + dy), (cx + dx, cy + dy - 10),
               (cx + dx + 22, cy + dy)], 7, NOODLE)
    ellipse(cx + 52, cy - 62, 26, 17, WHITE)     # egg half
    ellipse(cx + 52, cy - 62, 13, 10, GOLD)
    for dx, dy in ((-78, -50), (-38, -44), (86, -52)):
        ellipse(cx + dx, cy + dy, 9, 6, (90, 190, 110))  # scallions
    # the great slurp: noodle strands flying up to the mouth
    for off, sway in ((-26, -30), (-6, 18), (16, -14), (36, 26)):
        curve([(cx - 30 + off, cy - 70), (560 + sway, 520),
               (505 - sway, 478), (452 + off // 3, 500)],
              9, NOODLE)
        curve([(cx - 30 + off, cy - 70), (560 + sway, 520),
               (505 - sway, 478), (452 + off // 3, 500)],
              3, (255, 238, 180))
    # a runaway noodle escaping upward, with a droplet
    curve([(700, 560), (760, 470), (724, 392), (786, 330)], 8, NOODLE)
    ellipse(800, 318, 12, 16, (150, 220, 255))
    ellipse(796, 312, 4, 6, WHITE)
    for dx, dy, r in ((560, 430, 9), (612, 486, 7), (520, 560, 8),
                      (716, 520, 6), (646, 420, 6)):
        ellipse(dx, dy, r, int(r * 1.3), (150, 220, 255), 0.9)
        ellipse(dx - 2, dy - 3, 2, 3, WHITE)
    # chopsticks from paw to cup
    line(826, 452, 646, 598, 13, (150, 96, 52))
    line(852, 496, 674, 614, 13, (172, 112, 62))
    line(812, 470, 648, 596, 4, (210, 160, 100))
    # steam curls (in space! the comedy) — faint, so they never
    # get mistaken for extra noodles
    for sx in (612, 716):
        curve([(sx, 532), (sx - 18, 484), (sx + 16, 440), (sx - 6, 398)],
              7, WHITE, 0.22)


def arms():
    # right arm reaching over the cup to the chopsticks, paw gripping
    curve([(548, 606), (676, 526), (792, 486)], 52, WHITE)
    curve([(640, 500), (664, 548)], 14, RED)     # cuff stripe across the arm
    ellipse(800, 480, 40, 36, ORANGE, rot=-0.5)
    for dx, dy in ((-16, -18), (4, -26), (22, -14)):
        ellipse(800 + dx, 480 + dy, 13, 17, CREAM, rot=-0.5)
    # left arm waving / steadying, paw up
    curve([(300, 600), (196, 540), (150, 442)], 60, WHITE)
    ellipse(146, 428, 40, 42, ORANGE, rot=0.3)
    for dx, dy in ((-24, -22), (0, -32), (24, -20)):
        ellipse(146 + dx, 428 + dy, 13, 18, CREAM, rot=0.3)
    ellipse(146, 436, 17, 14, (255, 170, 160))   # paw pad
    curve([(96, 356), (128, 330), (168, 332)], 8, GOLD, 0.9)  # wave motion
    curve([(78, 398), (104, 366), (140, 356)], 8, GOLD, 0.6)


def extras():
    # floating snacks and a tiny flag of victory
    ellipse(884, 700, 30, 22, WHITE)
    ellipse(884, 700, 15, 11, GOLD)
    curve([(150, 640), (196, 606), (238, 632)], 8, NOODLE)
    ellipse(120, 210, 16, 12, (255, 170, 200))
    curve([(104, 210), (84, 196)], 6, (255, 170, 200))
    # speech bubble with a heart: pure joy, no words needed
    ellipse(150, 118, 86, 58, WHITE)
    poly([(196, 158), (238, 196), (168, 168)], WHITE)
    ellipse(126, 106, 24, 24, RED)
    ellipse(166, 106, 24, 24, RED)
    poly([(104, 116), (188, 116), (146, 162)], RED)
    ellipse(118, 98, 8, 6, WHITE, 0.8)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    background()
    window_earth()
    corgi()
    head_and_helmet()
    ramen()
    arms()
    extras()
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    try:
        size = save_png(out)
    except OSError:
        size = save_png("entry.png")
        out = "entry.png"
    print(f"wrote {out} ({size} bytes)")


if __name__ == "__main__":
    main()
