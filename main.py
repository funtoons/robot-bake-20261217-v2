#!/usr/bin/env python3
"""One clear comic idea: a tiny flour-dusted kitchen robot, leaning back
under the weight, proudly hoisting a hilariously lopsided sourdough loaf
almost as big as itself. Pure stdlib: shapes rasterised at 2x, box
downsampled, PNG written with struct+zlib. Deterministic and offline.
"""
import binascii
import math
import os
import random
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)
_cache = {}


def cbytes(c):
    b = _cache.get(c)
    if b is None:
        b = bytes(c)
        _cache[c] = b
    return b


def span(y, x0, x1, c):
    if y < 0 or y >= S:
        return
    x0 = max(0, int(x0))
    x1 = min(S, int(x1))
    if x1 <= x0:
        return
    i = (y * S + x0) * 3
    buf[i:i + (x1 - x0) * 3] = cbytes(c) * (x1 - x0)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0 * SS), int(y1 * SS)):
        span(y, x0 * SS, x1 * SS, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        dy = (y + 0.5 - cy) / ry
        if -1.0 <= dy <= 1.0:
            dx = rx * math.sqrt(1.0 - dy * dy)
            span(y, cx - dx, cx + dx, c)


def rellipse(cx, cy, rx, ry, deg, c):
    """Rotated ellipse, solved as a quadratic per scanline."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    a = math.radians(deg)
    co, si = math.cos(a), math.sin(a)
    reach = math.hypot(rx, ry)
    A = (co / rx) ** 2 + (si / ry) ** 2
    for y in range(int(cy - reach), int(cy + reach) + 1):
        dy = y + 0.5 - cy
        B = 2.0 * dy * co * si * (1.0 / rx ** 2 - 1.0 / ry ** 2)
        C = dy * dy * ((si / rx) ** 2 + (co / ry) ** 2) - 1.0
        disc = B * B - 4.0 * A * C
        if disc >= 0.0:
            root = math.sqrt(disc)
            span(y, cx + (-B - root) / (2.0 * A), cx + (-B + root) / (2.0 * A), c)


def polygon(pts, c):
    pts = [(x * SS, y * SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        yc = y + 0.5
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def rrect(cx, cy, hw, hh, r, c):
    cx, cy, hw, hh, r = cx * SS, cy * SS, hw * SS, hh * SS, r * SS
    for y in range(int(cy - hh), int(cy + hh) + 1):
        ady = abs(y + 0.5 - cy)
        if ady <= hh - r:
            dx = hw
        else:
            ex = ady - (hh - r)
            dx = hw - r + math.sqrt(max(0.0, r * r - ex * ex))
        span(y, cx - dx, cx + dx, c)


def capsule(p1, p2, r, c):
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    ln = math.hypot(dx, dy) or 1.0
    px, py = -dy / ln * r, dx / ln * r
    polygon([(p1[0] + px, p1[1] + py), (p2[0] + px, p2[1] + py),
             (p2[0] - px, p2[1] - py), (p1[0] - px, p1[1] - py)], c)
    ellipse(p1[0], p1[1], r, r, c)
    ellipse(p2[0], p2[1], r, r, c)


def curve(p0, p1, p2, r, c, steps=42):
    """Quadratic bezier as a chain of discs (round caps, even weight)."""
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        ellipse(x, y, r, r, c)


def star(cx, cy, r, c):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.26
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    polygon(pts, c)


# palette
INK = (58, 36, 24)
CREAM = (255, 244, 222)
TEAL = (23, 132, 133)
TEAL_D = (14, 92, 99)
TEAL_L = (94, 196, 190)
NAVY = (22, 47, 74)
RED = (214, 64, 64)
PINK = (255, 143, 163)
GOLD = (245, 178, 66)
WHITE = (255, 252, 245)


def outlined_ellipse(cx, cy, rx, ry, c, o=7):
    ellipse(cx, cy, rx + o, ry + o, INK)
    ellipse(cx, cy, rx, ry, c)


def scene():
    rng = random.Random(20261217)
    # warm wall, vertical gradient
    top, bot = (255, 240, 210), (255, 205, 155)
    for y in range(S):
        t = y / S
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        span(y, 0, S, c)
    # big kitchen arch framing the pair
    ellipse(512, 440, 392, 392, (242, 164, 116))
    rect(120, 440, 904, 880, (242, 164, 116))
    ellipse(512, 440, 356, 356, (252, 196, 145))
    rect(156, 440, 868, 880, (252, 196, 145))
    ellipse(512, 440, 318, 318, (255, 222, 178))
    rect(194, 440, 830, 880, (255, 222, 178))
    # one quiet hanging pan, kitchen cue at the corner
    rect(97, 92, 111, 152, TEAL_D)
    outlined_ellipse(104, 202, 54, 54, TEAL_D, 6)
    ellipse(104, 202, 38, 38, (38, 116, 122))
    ellipse(87, 184, 12, 7, TEAL_L)
    # counter the tiny robot stands on, with cabinet doors and a towel
    rect(0, 880, 1024, 1024, (17, 84, 90))
    for cx in (150, 512, 874):
        rrect(cx, 954, 128, 54, 14, (13, 66, 72))
        rrect(cx, 954, 114, 42, 10, (19, 92, 98))
        ellipse(cx + 88, 954, 9, 9, GOLD)
    polygon([(724, 880), (848, 880), (838, 996), (734, 996)], INK)
    polygon([(732, 880), (840, 880), (831, 988), (741, 988)], CREAM)
    rect(738, 932, 834, 944, RED)
    rect(740, 958, 832, 966, RED)
    capsule((786, 884), (784, 984), 3, (232, 214, 184))
    rect(0, 852, 1024, 884, (176, 102, 56))
    rect(0, 852, 1024, 864, (216, 142, 84))
    rect(0, 876, 1024, 884, INK)
    # flour sack, low left
    polygon([(96, 866), (112, 732), (224, 732), (240, 866)], INK)
    polygon([(106, 860), (120, 740), (216, 740), (230, 860)], (243, 226, 190))
    rrect(168, 732, 58, 20, 12, INK)
    rrect(168, 730, 52, 15, 10, (255, 246, 226))
    ellipse(168, 804, 34, 34, RED)
    capsule((168, 826), (168, 784), 4, CREAM)
    for sgn in (-1, 1):
        for k in range(3):
            capsule((168, 816 - k * 12), (168 + sgn * 16, 804 - k * 12), 4, CREAM)
    # rolling pin, low right
    capsule((796, 838), (936, 802), 20, INK)
    capsule((796, 838), (936, 802), 14, (222, 160, 102))
    capsule((768, 845), (798, 837), 9, (150, 88, 48))
    capsule((932, 803), (964, 796), 9, (150, 88, 48))
    # soft shadow under the robot
    ellipse(438, 874, 238, 24, (146, 78, 42))

    # ---- arms first (behind body and loaf), raised like a trophy lift
    for shoulder, elbow, hand in (((312, 716), (228, 566), (352, 452)),
                                  ((556, 716), (664, 592), (700, 462))):
        capsule(shoulder, elbow, 35, INK)
        capsule(elbow, hand, 35, INK)
        capsule(shoulder, elbow, 25, TEAL)
        capsule(elbow, hand, 25, TEAL)
        ellipse(elbow[0], elbow[1], 13, 13, TEAL_D)
    # legs: one braced, one on tiptoe under the load
    capsule((384, 828), (358, 862), 21, INK)
    capsule((384, 828), (358, 862), 14, TEAL_D)
    capsule((494, 828), (530, 858), 21, INK)
    capsule((494, 828), (530, 858), 14, TEAL_D)
    outlined_ellipse(342, 866, 46, 17, RED, 6)
    rellipse(546, 862, 44, 16, -18, INK)
    rellipse(546, 860, 38, 12, -18, RED)

    # ---- body and apron
    outlined_ellipse(436, 750, 152, 106, TEAL, 8)
    ellipse(404, 720, 118, 82, (32, 156, 154))
    outlined_ellipse(436, 776, 104, 80, CREAM, 6)
    polygon([(356, 716), (516, 716), (500, 662), (372, 662)], CREAM)
    capsule((372, 670), (356, 722), 7, RED)
    capsule((500, 670), (516, 722), 7, RED)
    # apron pocket with a heart
    rrect(436, 808, 52, 32, 12, (250, 226, 188))
    ellipse(420, 799, 15, 15, RED)
    ellipse(452, 799, 15, 15, RED)
    polygon([(406, 805), (466, 805), (436, 836)], RED)
    # flour handprint slapped on the apron
    ellipse(356, 766, 17, 20, WHITE)
    for dx, dy in ((-18, -22), (-6, -28), (7, -28), (18, -20)):
        capsule((356 + dx * 0.4, 754), (356 + dx, 766 + dy), 6, WHITE)

    # ---- head: cream enamel, dark visor face, ear dials
    outlined_ellipse(240, 572, 42, 50, TEAL, 7)
    outlined_ellipse(632, 572, 42, 50, TEAL, 7)
    ellipse(240, 572, 19, 25, GOLD)
    ellipse(632, 572, 19, 25, GOLD)
    capsule((240, 572), (252, 556), 5, INK)
    outlined_ellipse(436, 566, 188, 162, (255, 238, 210), 9)
    ellipse(398, 522, 150, 124, (255, 248, 230))
    # rivets along the lower rim: plainly a robot, not a plush
    for ang in (35, 62, 90, 118, 145):
        a = math.radians(ang)
        ellipse(436 + 168 * math.cos(a), 566 + 144 * math.sin(a), 6, 6, TEAL_D)
    # visor
    ellipse(436, 576, 152, 124, INK)
    ellipse(436, 576, 144, 116, NAVY)
    ellipse(392, 526, 104, 76, (31, 68, 102))
    # raised proud brows, tucked under the loaf's shadow line
    curve((344, 512), (378, 490), (412, 510), 6, CREAM)
    curve((460, 510), (492, 490), (526, 512), 6, CREAM)
    # huge eyes looking up at the loaf
    for cx in (378, 492):
        ellipse(cx, 564, 37, 46, WHITE)
        ellipse(cx + 14, 544, 19, 25, (16, 28, 44))
        ellipse(cx + 20, 534, 7, 9, WHITE)
        ellipse(cx + 5, 557, 4, 5, (150, 220, 230))
    # cheeks, flour blob on the nose, wide proud grin
    ellipse(322, 634, 30, 19, PINK)
    ellipse(550, 634, 30, 19, PINK)
    ellipse(436, 610, 15, 11, WHITE)
    ellipse(424, 602, 8, 7, WHITE)
    ellipse(436, 650, 52, 34, INK)
    ellipse(436, 650, 45, 28, (122, 38, 44))
    ellipse(436, 636, 34, 15, WHITE)
    ellipse(436, 654, 41, 23, (122, 38, 44))
    ellipse(436, 666, 27, 12, (255, 122, 140))
    # neckerchief bow under the chin
    polygon([(436, 722), (380, 694), (386, 748)], INK)
    polygon([(436, 722), (492, 694), (486, 748)], INK)
    polygon([(436, 722), (390, 702), (394, 740)], RED)
    polygon([(436, 722), (482, 702), (478, 740)], RED)
    outlined_ellipse(436, 722, 17, 17, (238, 96, 88), 5)
    # flour dust on the head
    for _ in range(18):
        x = rng.uniform(260, 612)
        y = rng.uniform(420, 520)
        if ((x - 436) / 188) ** 2 + ((y - 566) / 162) ** 2 < 1.1:
            ellipse(x, y, rng.uniform(3, 8), rng.uniform(2, 5), WHITE)

    # ---- the loaf: one merged, hilariously lopsided silhouette,
    #      heavy bulging end right, pinched tail left, drooping drip
    parts = [(605, 285, 330, 176, -16), (775, 226, 166, 128, -24),
             (332, 356, 132, 82, -8), (836, 386, 70, 90, 14),
             (478, 226, 172, 112, -18)]
    for cx, cy, rx, ry, deg in parts:
        rellipse(cx, cy, rx + 11, ry + 11, deg, INK)
    layers = [((0, 0), 1.00, (170, 96, 40)),
              ((8, 18), 0.97, (198, 120, 52)),
              ((-16, -24), 0.93, (224, 148, 68)),
              ((-44, -52), 0.79, (238, 176, 96))]
    for (ox, oy), k, c in layers:
        for cx, cy, rx, ry, deg in parts:
            rellipse(cx + ox, cy + oy, rx * k, ry * k, deg, c)
    # sourdough scoring slashes, shadow then cream
    for p0, p1, p2 in (((412, 222), (480, 252), (522, 332)),
                       ((560, 162), (632, 198), (670, 284)),
                       ((708, 140), (776, 176), (806, 250))):
        curve((p0[0], p0[1] + 9), (p1[0], p1[1] + 9), (p2[0], p2[1] + 9),
              13, (146, 80, 34))
        curve(p0, p1, p2, 12, (255, 240, 208))
    # light flour dusting: broken specks only, never fried eggs
    for _ in range(64):
        x = rng.uniform(280, 920)
        y = rng.uniform(110, 450)
        if ((x - 605) / 355) ** 2 + ((y - 278) / 205) ** 2 < 1.0:
            ellipse(x, y, rng.uniform(3, 9), rng.uniform(2, 5), WHITE)
    # a drip of dough escaping at the heavy end
    ellipse(868, 476, 20, 30, INK)
    ellipse(868, 474, 14, 25, (232, 160, 78))
    ellipse(868, 506, 11, 13, (232, 160, 78))

    # chef hat knocked sideways off the head by the loaf's weight
    for cx, cy, r in ((188, 452, 48), (240, 420, 60), (294, 446, 48)):
        ellipse(cx, cy, r + 7, r + 7, INK)
    for cx, cy, r in ((188, 452, 48), (240, 420, 60), (294, 446, 48)):
        ellipse(cx, cy, r, r, WHITE)
    ellipse(224, 406, 34, 22, (255, 255, 255))
    polygon([(166, 492), (318, 464), (326, 502), (176, 530)], INK)
    polygon([(176, 490), (310, 464), (317, 496), (184, 520)], (255, 246, 226))
    capsule((182, 514), (314, 490), 6, RED)
    for _ in range(12):
        ellipse(rng.uniform(170, 320), rng.uniform(380, 480),
                rng.uniform(3, 7), rng.uniform(2, 5), (255, 240, 212))

    # ---- hands gripping the underside, floury fingers over the crust
    for hx, hy in ((352, 452), (700, 462)):
        outlined_ellipse(hx, hy, 44, 40, (255, 238, 210), 7)
        for dx in (-26, 0, 26):
            outlined_ellipse(hx + dx, hy - 34, 15, 20, (255, 238, 210), 5)
        for _ in range(10):
            ellipse(hx + rng.uniform(-34, 34), hy + rng.uniform(-30, 30),
                    rng.uniform(3, 8), rng.uniform(2, 5), WHITE)
    # steam curls and sparkle stars: the ta-da
    for x, y in ((486, 112), (632, 90), (778, 104)):
        curve((x, y), (x - 30, y - 36), (x + 8, y - 70), 8, (255, 250, 238))
    for cx, cy, r, c in ((238, 196, 32, GOLD), (896, 330, 28, GOLD),
                         (862, 92, 22, WHITE), (150, 640, 20, WHITE)):
        star(cx, cy, r, c)
    # flour puffs at the feet and dust on the counter
    for cx, cy, r in ((268, 862, 30), (316, 872, 22), (596, 864, 28),
                      (640, 874, 20)):
        ellipse(cx, cy, r, r * 0.55, WHITE)
    for _ in range(60):
        ellipse(rng.uniform(30, 994), rng.uniform(832, 876),
                rng.uniform(3, 11), rng.uniform(2, 5), (255, 248, 232))
    for _ in range(16):
        ellipse(rng.uniform(180, 900), rng.uniform(470, 800),
                rng.uniform(2, 6), rng.uniform(2, 5), (255, 252, 244))


def downsample():
    out = bytearray(W * W * 3)
    for y in range(W):
        r0 = (2 * y) * S * 3
        r1 = r0 + S * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5]) >> 2
            o += 3
    return out


def write_png(path, px):
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    px = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        write_png("/output/entry.png", px)
    except OSError:
        write_png("entry.png", px)


if __name__ == "__main__":
    main()
