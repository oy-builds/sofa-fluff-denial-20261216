#!/usr/bin/env python3
"""Sofa Fluff Denial - deterministic editorial cartoon, pure stdlib.

A golden retriever sits proudly in the wreckage of an exploded sofa
cushion, halo tilted, one paw raised, insisting it has never seen
this sofa in its life. Drawn programmatically at 2x and box-downsampled
to a 1024x1024 PNG written to /output/entry.png.
"""
import math
import os
import random
import struct
import zlib

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)

# palette
INK = (74, 44, 32)
WALL = (250, 231, 199)
WALL2 = (244, 214, 172)
FLOOR = (176, 116, 72)
FLOOR2 = (158, 100, 60)
RUG = (196, 74, 74)
RUG2 = (224, 122, 96)
TEAL = (38, 128, 134)
TEALD = (26, 96, 104)
TEALL = (86, 168, 170)
FLUFF = (255, 253, 248)
FLUFFS = (226, 222, 214)
GOLD = (232, 164, 76)
GOLDD = (199, 122, 44)
GOLDL = (250, 205, 130)
CREAM = (255, 240, 214)
PINK = (244, 150, 150)
RED = (205, 62, 62)


def S(v):
    return int(round(v * SS))


def span(y, x0, x1, col):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0)); x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(S(y), S(y + h)):
        span(yy, S(x), S(x + w) - 1, col)


def ellipse(cx, cy, rx, ry, col, outline=None, ow=5):
    if outline:
        ellipse(cx, cy, rx + ow, ry + ow, outline)
    for yy in range(S(cy - ry), S(cy + ry) + 1):
        t = (yy / SS - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, S(cx - dx), S(cx + dx), col)


def circle(cx, cy, r, col, outline=None, ow=5):
    ellipse(cx, cy, r, r, col, outline, ow)


def poly(pts, col, outline=None, ow=5):
    ys = [p[1] for p in pts]
    for yy in range(S(min(ys)), S(max(ys)) + 1):
        y = yy / SS
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, S(xs[i]), S(xs[i + 1]), col)
    if outline:
        for i in range(len(pts)):
            line(pts[i], pts[(i + 1) % len(pts)], ow, outline)


def line(a, b, w, col):
    dist = math.hypot(b[0] - a[0], b[1] - a[1])
    steps = max(1, int(dist * 2))
    for i in range(steps + 1):
        t = i / steps
        circle(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, w / 2, col)


def arc(cx, cy, rx, ry, a0, a1, w, col):
    steps = max(8, int(abs(a1 - a0) * 40))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev, p, w, col)
        prev = p


def rrect(x, y, w, h, r, col, outline=None, ow=5):
    if outline:
        rrect(x - ow, y - ow, w + 2 * ow, h + 2 * ow, r + ow, outline)
    rect(x + r, y, w - 2 * r, h, col)
    rect(x, y + r, w, h - 2 * r, col)
    for cx, cy in [(x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)]:
        circle(cx, cy, r, col)


def puff(cx, cy, r, rng, shade=True):
    """A cloud of cushion stuffing: overlapping white lobes."""
    lobes = [(0, 0, 1.0), (-0.62, 0.18, 0.68), (0.62, 0.18, 0.7),
             (-0.32, -0.38, 0.66), (0.34, -0.36, 0.62), (0, 0.34, 0.72)]
    for dx, dy, s in lobes:
        circle(cx + dx * r, cy + dy * r, r * s, FLUFFS)
    for dx, dy, s in lobes:
        circle(cx + dx * r, cy + dy * r - r * 0.10, r * s * 0.92, FLUFF)
    if shade:
        arc(cx, cy + r * 0.1, r * 0.55, r * 0.42, 0.25, 1.5, 3.5, FLUFFS)


# --- tiny stroke font (unit box 0..1 wide, 0..1 tall, y down) ---
GLYPH = {
    'A': [[(0, 1), (.5, 0), (1, 1)], [(.22, .62), (.78, .62)]],
    'B': [[(0, 0), (0, 1)], [(0, 0), (.62, 0), (.85, .22), (.62, .48), (0, .48)],
          [(0, .48), (.7, .48), (.92, .72), (.7, 1), (0, 1)]],
    'C': [[(.9, .18), (.55, 0), (.18, .2), (0, .5), (.18, .82), (.55, 1), (.9, .84)]],
    'D': [[(0, 0), (0, 1)], [(0, 0), (.55, 0), (.95, .3), (.95, .7), (.55, 1), (0, 1)]],
    'E': [[(.9, 0), (0, 0), (0, 1), (.9, 1)], [(0, .5), (.7, .5)]],
    'F': [[(.9, 0), (0, 0), (0, 1)], [(0, .5), (.68, .5)]],
    'G': [[(.9, .2), (.55, 0), (.16, .22), (0, .55), (.2, .85), (.58, 1), (.92, .85), (.92, .58), (.55, .58)]],
    'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]],
    'I': [[(.5, 0), (.5, 1)], [(.15, 0), (.85, 0)], [(.15, 1), (.85, 1)]],
    'J': [[(.85, 0), (.85, .78), (.6, 1), (.2, .95), (0, .75)]],
    'K': [[(0, 0), (0, 1)], [(.9, 0), (0, .55)], [(.35, .38), (.95, 1)]],
    'L': [[(0, 0), (0, 1), (.9, 1)]],
    'M': [[(0, 1), (0, 0), (.5, .55), (1, 0), (1, 1)]],
    'N': [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    'O': [[(.5, 0), (.88, .14), (1, .5), (.88, .86), (.5, 1), (.12, .86), (0, .5), (.12, .14), (.5, 0)]],
    'P': [[(0, 1), (0, 0), (.65, 0), (.92, .24), (.65, .5), (0, .5)]],
    'Q': [[(.5, 0), (.88, .14), (1, .5), (.88, .86), (.5, 1), (.12, .86), (0, .5), (.12, .14), (.5, 0)],
          [(.62, .72), (1, 1.05)]],
    'R': [[(0, 1), (0, 0), (.65, 0), (.92, .24), (.65, .5), (0, .5)], [(.45, .5), (.95, 1)]],
    'S': [[(.88, .16), (.55, 0), (.16, .14), (.08, .38), (.4, .52), (.82, .62), (.9, .84), (.55, 1), (.12, .86)]],
    'T': [[(0, 0), (1, 0)], [(.5, 0), (.5, 1)]],
    'U': [[(0, 0), (0, .72), (.25, 1), (.75, 1), (1, .72), (1, 0)]],
    'V': [[(0, 0), (.5, 1), (1, 0)]],
    'W': [[(0, 0), (.22, 1), (.5, .35), (.78, 1), (1, 0)]],
    'X': [[(0, 0), (1, 1)], [(1, 0), (0, 1)]],
    'Y': [[(0, 0), (.5, .45), (1, 0)], [(.5, .45), (.5, 1)]],
    'Z': [[(0, 0), (1, 0), (0, 1), (1, 1)]],
    "'": [[(.5, 0), (.42, .28)]],
    '.': [[(.5, .94), (.5, 1.0)]],
    '!': [[(.5, 0), (.5, .72)], [(.5, .94), (.5, 1.0)]],
    '?': [[(.12, .2), (.45, 0), (.82, .14), (.85, .4), (.5, .58), (.5, .74)], [(.5, .94), (.5, 1.0)]],
    '-': [[(.1, .5), (.9, .5)]],
}


def text(cx, cy, s, size, col, w=6):
    cw = size * 0.72
    total = cw * len(s) - size * 0.22
    x = cx - total / 2
    for ch in s:
        if ch != ' ':
            for stroke in GLYPH[ch]:
                pts = [(x + px * size * 0.5, cy + py * size) for px, py in stroke]
                for i in range(len(pts) - 1):
                    line(pts[i], pts[i + 1], w, col)
        x += cw


def scene():
    rng = random.Random(48346)
    # wall + floor
    rect(0, 0, W, 740, WALL)
    for i in range(9):
        rect(0, i * 84, W, 3, WALL2)
    rect(0, 740, W, 284, FLOOR)
    for i in range(6):
        rect(0, 740 + i * 48, W, 4, FLOOR2)
    for x in range(60, W, 170):
        line((x, 742), (x - 70, 1024), 4, FLOOR2)
    rect(0, 726, W, 16, (255, 248, 235))
    # rug
    ellipse(512, 905, 470, 105, RUG, INK, 5)
    ellipse(512, 905, 400, 82, RUG2)
    ellipse(512, 905, 320, 60, RUG)

    # crooked picture frame (left) - the crime scene photo, tilted
    poly([(58, 96), (238, 66), (262, 252), (82, 282)], (146, 96, 58), INK, 6)
    poly([(82, 118), (222, 94), (240, 232), (100, 256)], (196, 228, 238))
    circle(150, 150, 24, (255, 205, 84))          # sun in the painting
    poly([(96, 250), (160, 178), (206, 224), (236, 196), (238, 230)], (110, 176, 110))
    # (speech bubble occupies the top-right wall)

    # ---- sofa ----
    # back
    rrect(96, 392, 832, 270, 46, TEALD, INK, 6)
    rrect(120, 412, 788, 150, 36, TEAL)
    # back cushions: left intact, right exploded
    rrect(140, 428, 330, 150, 30, TEALL, INK, 5)
    line((172, 452), (438, 452), 5, TEALD)
    line((172, 552), (438, 552), 5, TEALD)
    rrect(520, 428, 330, 150, 30, TEALL, INK, 5)
    # torn hole in right cushion, shifted clear of the dog so it reads
    poly([(676, 446), (788, 436), (850, 484), (852, 556), (756, 588),
          (682, 566), (648, 504)], (20, 66, 72), INK, 6)
    # seat cushions
    rrect(128, 578, 368, 108, 28, TEAL, INK, 5)
    rrect(512, 578, 368, 108, 28, TEAL, INK, 5)
    # arms
    rrect(70, 512, 108, 238, 42, TEALD, INK, 6)
    rrect(846, 512, 108, 238, 42, TEALD, INK, 6)
    ellipse(124, 530, 52, 30, TEAL)
    ellipse(900, 530, 52, 30, TEAL)
    # base + feet
    rrect(104, 676, 816, 84, 24, TEALD, INK, 6)
    rect(150, 756, 34, 40, INK)
    rect(840, 756, 34, 40, INK)
    # stuffing bursting from the hole
    for cx, cy, r in [(716, 528, 42), (800, 516, 46), (838, 562, 40),
                      (748, 566, 44), (684, 556, 32)]:
        puff(cx, cy, r, rng)
    # a sprung spring + torn fabric flap
    pts = [(786 + (24 if i % 2 else -24), 448 + i * 13) for i in range(7)]
    for i in range(len(pts) - 1):
        line(pts[i], pts[i + 1], 7, (120, 124, 132))
    poly([(838, 484), (902, 522), (862, 588), (824, 548)], TEALL, INK, 5)
    # fluff draped on arms / seat / floor
    for cx, cy, r in [(130, 512, 42), (896, 500, 46), (250, 600, 44),
                      (820, 618, 48), (170, 700, 40), (872, 716, 44),
                      (120, 836, 56), (905, 852, 62), (240, 928, 52),
                      (790, 940, 56), (96, 948, 44), (940, 952, 46)]:
        puff(cx, cy, r, rng)
    # floating fluff in the air
    for cx, cy, r in [(330, 330, 30), (700, 300, 34), (828, 372, 28),
                      (196, 392, 26), (600, 210, 24), (420, 238, 22),
                      (920, 300, 24), (110, 300, 22)]:
        puff(cx, cy, r, rng)

    # ---- the dog, sitting proudly centre stage ----
    # tail plume curling out to the left, wagging
    poly([(392, 862), (262, 896), (196, 830), (216, 736), (282, 742),
          (302, 830), (372, 806)], GOLD, INK, 6)
    poly([(216, 736), (282, 742), (272, 800), (228, 792)], CREAM)
    # haunches
    ellipse(372, 822, 108, 96, GOLD, INK, 6)
    ellipse(652, 822, 108, 96, GOLD, INK, 6)
    # body, chest out
    poly([(408, 560), (616, 560), (672, 884), (352, 884)], GOLD, INK, 6)
    ellipse(512, 730, 104, 158, CREAM)
    # hind paws splayed
    ellipse(330, 916, 78, 36, GOLDL, INK, 6)
    ellipse(694, 916, 78, 36, GOLDL, INK, 6)
    for px in (300, 336, 664, 700):
        line((px, 898), (px, 926), 6, GOLDD)
    # front leg down (left of viewer), straight and formal
    rrect(428, 700, 56, 196, 26, GOLD, INK, 6)
    ellipse(456, 908, 48, 30, GOLDL, INK, 6)
    for px in (438, 462):
        line((px, 892), (px, 916), 6, GOLDD)
    # raised paw: "stop. wasn't me."
    line((606, 640), (700, 540), 62, GOLD)
    line((606, 640), (700, 540), 62, GOLD)
    arc(650, 590, 62, 62, -0.4, 2.2, 6, INK)
    ellipse(716, 516, 52, 58, GOLDL, INK, 6)      # paw pad facing viewer
    ellipse(716, 532, 24, 28, PINK)
    for dx, dy in [(-34, -38), (-12, -50), (12, -50), (34, -38)]:
        circle(716 + dx, 516 + dy, 13, PINK, INK, 4)
    # collar + tag
    arc(512, 548, 118, 62, 0.15, math.pi - 0.15, 26, RED)
    circle(512, 618, 24, (255, 205, 84), INK, 5)
    text(512, 606, "?", 26, INK, 5)

    # head, chin up
    ellipse(512, 408, 168, 150, GOLD, INK, 7)
    # floppy ears
    ellipse(362, 420, 58, 118, GOLDD, INK, 6)
    ellipse(662, 420, 58, 118, GOLDD, INK, 6)
    ellipse(368, 436, 32, 84, (176, 102, 38))
    ellipse(656, 436, 32, 84, (176, 102, 38))
    # forehead tuft
    puff(512, 268, 34, rng, shade=False)
    # muzzle
    ellipse(512, 486, 96, 66, CREAM, INK, 5)
    ellipse(512, 448, 40, 28, (52, 38, 34), INK, 4)   # nose
    ellipse(498, 438, 13, 8, (255, 255, 255))
    line((512, 474), (512, 500), 6, INK)
    arc(478, 496, 36, 26, 0.2, 1.9, 7, INK)           # smug half-smile
    arc(548, 496, 36, 26, 1.25, 2.95, 7, INK)
    circle(588, 520, 10, PINK)                        # tongue tip peeking
    ellipse(596, 532, 16, 22, PINK, INK, 4)
    # eyes: wide, innocent, looking pointedly away (up-left)
    for ex in (440, 584):
        ellipse(ex, 392, 34, 40, (255, 255, 255), INK, 5)
        circle(ex - 13, 378, 15, (52, 38, 34))
        circle(ex - 18, 372, 5, (255, 255, 255))
    # raised brows
    arc(440, 338, 40, 22, 3.35, 5.9, 9, GOLDD)
    arc(584, 338, 40, 22, 3.5, 6.05, 9, GOLDD)
    # cheeks
    ellipse(398, 478, 30, 18, PINK)
    ellipse(626, 478, 30, 18, PINK)
    # fluff wig on head + fluff moustache: the evidence he ignores
    puff(430, 282, 40, rng)
    puff(596, 276, 36, rng)
    puff(452, 528, 26, rng)
    # halo, tilted - innocence, allegedly
    arc(512, 196, 104, 30, 0, 2 * math.pi, 13, (255, 196, 64))
    arc(512, 196, 104, 30, 0, 2 * math.pi, 4, (214, 148, 32))

    # speech bubble
    rrect(548, 30, 452, 176, 44, (255, 255, 255), INK, 6)
    poly([(640, 200), (592, 268), (712, 204)], (255, 255, 255))
    line((640, 200), (592, 268), 6, INK)
    line((592, 268), (712, 204), 6, INK)
    text(774, 56, "I HAVE NEVER", 36, INK, 6)
    text(774, 106, "SEEN THIS SOFA", 36, INK, 6)
    text(774, 156, "IN MY LIFE.", 36, RED, 6)

    # little evidence tag on the floor
    poly([(128, 942), (316, 924), (328, 990), (140, 1006)], (255, 246, 220), INK, 5)
    text(228, 948, "EXHIBIT A", 30, INK, 5)


def write_png(path):
    # box downsample 2x
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * CW * 3
        r1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                raw.append((buf[i0 + c] + buf[i0 + 3 + c] +
                            buf[i1 + c] + buf[i1 + 3 + c]) // 4)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    scene()
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    n = write_png(out)
    print(f"wrote {out} {W}x{H} {n} bytes")


if __name__ == "__main__":
    main()
