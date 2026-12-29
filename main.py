#!/usr/bin/env python3
"""Render entry.png: an orange cat sitting primly beside a wrecked sofa,
halo on, one paw raised in solemn innocence -- while stuffing bursts from
the torn armrest, claw scratches rake the cushions, a cat-shaped dent and
orange fur cover the seat, and a cushion lies toppled on the rug.
Pure standard library (zlib/struct PNG writer), deterministic output."""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def px(x, y, c, a=255):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            buf[i] = (c[0] * a + buf[i] * (255 - a)) // 255
            buf[i + 1] = (c[1] * a + buf[i + 1] * (255 - a)) // 255
            buf[i + 2] = (c[2] * a + buf[i + 2] * (255 - a)) // 255


def rect(x0, y0, x1, y1, c, a=255):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, c, a)


def ell(cx, cy, rx, ry, c, a=255):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            px(x, y, c, a)


def circ(cx, cy, r, c, a=255):
    ell(cx, cy, r, r, c, a)


def rrect(x0, y0, x1, y1, r, c, a=255):
    rect(x0 + r, y0, x1 - r, y1, c, a)
    rect(x0, y0 + r, x1, y1 - r, c, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                   (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
        circ(cx, cy, r, c, a)


def line(x0, y0, x1, y1, w, c, a=255):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0)) * 2)
    for i in range(n + 1):
        t = i / n
        circ(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
             max(1, w // 2), c, a)


def curve(p0, p1, p2, w, c, a=255):
    for i in range(61):
        t = i / 60
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        circ(int(x), int(y), max(1, w // 2), c, a)


def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[j])), min(W, int(xs[j + 1]) + 1)):
                px(x, y, c, a)


def ring(cx, cy, rx, ry, w, c, a=255):
    for i in range(180):
        t = i * math.pi / 90
        circ(int(cx + rx * math.cos(t)), int(cy + ry * math.sin(t)),
             max(1, w // 2), c, a)


def tuft(cx, cy, s, c):
    """A little zig-zag puff of fur / stuffing."""
    for dx, dy, r in ((0, 0, s), (-s, s // 3, s * 2 // 3),
                      (s, s // 3, s * 2 // 3), (-s // 2, -s // 2, s // 2),
                      (s // 2, -s // 2, s // 2)):
        circ(cx + dx, cy + dy, max(2, r), c)


# ---- palette -------------------------------------------------------------
WALL = (250, 233, 201)
WALL_SH = (240, 216, 176)
FLOOR = (176, 118, 72)
FLOOR_D = (150, 96, 56)
INK = (58, 40, 32)
TEAL = (28, 138, 128)
TEAL_D = (18, 104, 98)
TEAL_L = (62, 172, 158)
TEAL_XD = (12, 78, 74)
ORANGE = (245, 140, 40)
ORANGE_D = (214, 104, 22)
CREAM = (255, 243, 214)
WHITE = (255, 252, 244)
STUFF = (255, 238, 190)
PINK = (248, 150, 160)
GOLD = (252, 196, 48)
RED = (196, 62, 58)
SKY = (150, 210, 240)
GREEN = (70, 160, 80)
GREEN_D = (44, 122, 58)
WOOD = (122, 78, 46)

# ---- room ----------------------------------------------------------------
rect(0, 0, W, 752, WALL)
rect(0, 752, W, H, FLOOR)
for i in range(6):
    rect(0, 752 + i * 46, W, 756 + i * 46, FLOOR_D)
for x in range(90, W, 210):
    rect(x, 752, x + 4, H, FLOOR_D)
rect(0, 736, W, 754, WALL_SH)

# window, top left, with curtains and sun
rrect(56, 58, 318, 352, 10, WHITE)
rect(74, 76, 300, 334, SKY)
circ(248, 128, 34, GOLD)
ell(140, 150, 52, 22, WHITE)
ell(180, 138, 40, 18, WHITE)
poly([(74, 334), (150, 250), (220, 334)], GREEN)
poly([(180, 334), (256, 268), (300, 334)], GREEN_D)
rect(180, 76, 192, 334, WHITE)
rect(74, 198, 300, 210, WHITE)
poly([(56, 58), (116, 58), (96, 352), (56, 352)], RED)
poly([(318, 58), (262, 58), (282, 352), (318, 352)], RED)
rect(44, 44, 330, 62, WOOD)

# crooked picture frame, top right (knocked askew, naturally)
poly([(700, 96), (918, 130), (896, 282), (678, 248)], WOOD)
poly([(718, 118), (898, 146), (880, 262), (698, 234)], (190, 224, 238))
circ(848, 168, 20, GOLD)
poly([(714, 228), (780, 168), (828, 232)], GREEN)
poly([(788, 234), (842, 186), (876, 238)], GREEN_D)
line(798, 74, 806, 104, 5, INK)

# floor lamp, far left
line(84, 430, 84, 812, 10, WOOD)
ell(84, 822, 44, 12, WOOD)
poly([(38, 430), (130, 430), (108, 338), (60, 338)], GOLD)
poly([(60, 338), (108, 338), (116, 376), (52, 376)], (255, 216, 110))
circ(84, 452, 26, (255, 240, 170), 90)

# side table + plant, right behind the cat
rect(884, 618, 1006, 640, WOOD)
rect(898, 640, 912, 806, WOOD)
rect(976, 640, 990, 806, WOOD)
poly([(914, 618), (976, 618), (964, 556), (926, 556)], RED)
for ang, ln in ((-70, 96), (-38, 122), (-8, 132), (26, 118), (58, 92)):
    t = math.radians(ang - 90)
    ex, ey = 945 + int(ln * math.cos(t)), 556 + int(ln * math.sin(t))
    line(945, 556, ex, ey, 9, GREEN_D)
    ell(ex, ey, 26, 15, GREEN)

# rug
ell(470, 902, 430, 104, RED)
ell(470, 902, 386, 88, (214, 92, 80))
ell(470, 902, 330, 70, (232, 196, 140))
ell(470, 902, 268, 54, (214, 92, 80))

# ---- the sofa (the victim) ----------------------------------------------
ell(452, 838, 360, 42, (90, 52, 34), 110)          # shadow
rrect(150, 392, 764, 700, 46, TEAL_D)               # back
rrect(150, 392, 764, 664, 46, TEAL)
rrect(176, 416, 448, 612, 34, TEAL_L)               # back cushions
rrect(466, 416, 738, 612, 34, TEAL_L)
rrect(176, 416, 448, 470, 34, (86, 190, 174))
rrect(466, 416, 738, 470, 34, (86, 190, 174))
rrect(196, 596, 446, 706, 28, TEAL)                 # seat cushions
rrect(464, 596, 714, 706, 28, TEAL)
rrect(196, 596, 446, 640, 28, TEAL_L)
rrect(464, 596, 714, 640, 28, TEAL_L)
rrect(118, 520, 226, 756, 40, TEAL_D)               # left armrest
rrect(118, 520, 226, 716, 40, TEAL)
ell(172, 548, 52, 30, TEAL_L)
rrect(688, 520, 796, 756, 40, TEAL_D)               # right armrest
rrect(688, 520, 796, 716, 40, TEAL)
ell(742, 548, 52, 30, TEAL_L)
rect(150, 700, 764, 776, TEAL_XD)                   # base
for x in (196, 700):
    rect(x, 776, x + 26, 826, WOOD)

# cat-shaped dent pressed into the left seat cushion
ell(318, 664, 74, 34, TEAL_XD)
circ(382, 646, 30, TEAL_XD)
poly([(360, 626), (368, 600), (382, 622)], TEAL_XD)
poly([(386, 620), (402, 600), (406, 628)], TEAL_XD)
curve((252, 676), (214, 660), (222, 626), 15, TEAL_XD)
ell(318, 664, 74, 34, TEAL_D, 60)

# claw scratches raking the back cushions (four parallel gouges each)
for gx, gy in ((232, 486), (540, 470)):
    for k in range(4):
        curve((gx + k * 26, gy), (gx + 34 + k * 26, gy + 52),
              (gx + 22 + k * 26, gy + 108), 11, TEAL_XD)
        curve((gx + k * 26, gy), (gx + 34 + k * 26, gy + 52),
              (gx + 22 + k * 26, gy + 108), 5, CREAM)
for k in range(4):                                  # and down the left arm
    curve((140 + k * 20, 586), (150 + k * 20, 646),
          (142 + k * 20, 706), 9, TEAL_XD)
    curve((140 + k * 20, 586), (150 + k * 20, 646),
          (142 + k * 20, 706), 4, CREAM)

# torn right armrest: stuffing bursting out
poly([(712, 560), (790, 596), (764, 668), (700, 640)], TEAL_XD)
for cx, cy, s in ((742, 588, 30), (776, 618, 26), (716, 628, 24),
                  (756, 654, 22), (798, 584, 18), (726, 560, 18)):
    tuft(cx, cy, s, STUFF)
    tuft(cx - 6, cy - 8, s // 2, WHITE)
# torn seat cushion, more stuffing
poly([(540, 622), (648, 640), (622, 690), (528, 672)], TEAL_XD)
for cx, cy, s in ((584, 646, 26), (624, 666, 20), (550, 668, 18)):
    tuft(cx, cy, s, STUFF)
    tuft(cx - 5, cy - 7, s // 2, WHITE)
# loose stuffing drifting to the floor
for cx, cy, s in ((820, 760, 16), (788, 812, 13), (660, 838, 12),
                  (560, 806, 10), (858, 700, 11)):
    tuft(cx, cy, s, STUFF)

# orange fur absolutely everywhere on the sofa
for cx, cy in ((250, 560), (400, 520), (620, 540), (700, 470), (300, 640),
               (480, 660), (180, 660), (660, 612), (430, 452), (560, 700)):
    tuft(cx, cy, 13, ORANGE)
    tuft(cx + 16, cy + 8, 8, ORANGE_D)

# toppled cushion on the rug, clawed, fur-covered
poly([(196, 812), (392, 776), (438, 862), (248, 910)], TEAL_D)
poly([(212, 816), (386, 784), (424, 854), (256, 896)], TEAL_L)
for k in range(4):
    line(268 + k * 30, 812, 300 + k * 30, 872, 8, TEAL_XD)
    line(268 + k * 30, 812, 300 + k * 30, 872, 3, CREAM)
tuft(330, 820, 15, ORANGE)
tuft(262, 862, 12, ORANGE)
tuft(404, 884, 13, STUFF)

# fur trail across rug and floor toward the suspect
for cx, cy, s in ((520, 880, 12), (610, 912, 11), (700, 884, 12),
                  (452, 932, 10), (770, 930, 10), (360, 946, 9)):
    tuft(cx, cy, s, ORANGE)

# ---- the cat (completely innocent) --------------------------------------
ell(838, 928, 128, 26, (90, 52, 34), 110)           # shadow
curve((922, 900), (1002, 896), (992, 800), 34, ORANGE)   # tail curling up
for t in (0.55, 0.75, 0.92):                        # tail stripes
    x = int((1 - t) ** 2 * 922 + 2 * (1 - t) * t * 1002 + t * t * 992)
    y = int((1 - t) ** 2 * 900 + 2 * (1 - t) * t * 896 + t * t * 800)
    circ(x, y, 15, ORANGE_D)
circ(990, 792, 20, CREAM)                           # tail tip

ell(838, 800, 112, 138, ORANGE)                     # sitting body
ell(838, 838, 70, 92, CREAM)                        # chest/belly
for k in range(3):                                  # flank stripes
    curve((742, 756 + k * 44), (782, 772 + k * 44),
          (746, 796 + k * 44), 12, ORANGE_D)
    curve((934, 756 + k * 44), (894, 772 + k * 44),
          (930, 796 + k * 44), 12, ORANGE_D)

# front legs straight down, paws neatly together
rrect(786, 800, 830, 916, 20, ORANGE)
rrect(846, 800, 890, 916, 20, ORANGE)
ell(808, 922, 34, 17, ORANGE)
ell(868, 922, 34, 17, ORANGE)
for x in (796, 808, 820, 856, 868, 880):
    line(x, 912, x, 928, 4, ORANGE_D)

# raised paw, swearing solemnly it did nothing
curve((916, 742), (962, 690), (956, 616), 40, ORANGE)
circ(954, 600, 34, ORANGE)
ell(954, 606, 17, 14, PINK)                         # toe beans
for dx in (-20, 0, 20):
    circ(954 + dx, 578, 8, PINK)

# head
poly([(756, 560), (742, 452), (826, 512)], ORANGE)  # ears
poly([(920, 560), (934, 452), (850, 512)], ORANGE)
poly([(768, 540), (762, 482), (808, 516)], PINK)
poly([(908, 540), (914, 482), (868, 516)], PINK)
circ(838, 592, 108, ORANGE)
ell(838, 640, 62, 46, CREAM)                        # muzzle
for dx in (-36, 0, 36):                             # forehead stripes
    line(838 + dx, 492, 838 + dx, 528, 11, ORANGE_D)
ell(756, 632, 24, 15, PINK, 150)                    # blush
ell(920, 632, 24, 15, PINK, 150)

# huge innocent eyes, gazing up and away from the evidence
for cx in (792, 884):
    ell(cx, 580, 34, 42, WHITE)
    circ(cx - 12, 560, 17, INK)                     # pupils up-left
    circ(cx - 18, 552, 6, WHITE)
    curve((cx - 34, 556), (cx, 528), (cx + 34, 556), 7, INK)   # lash line
for dx in (-30, 30):                                # raised innocent brows
    curve((838 + dx - 30, 522), (838 + dx, 506), (838 + dx + 30, 522),
          7, ORANGE_D)
poly([(826, 626), (850, 626), (838, 642)], PINK)    # nose
circ(838, 664, 11, INK)                             # tiny "who, me?" mouth
circ(838, 664, 6, (150, 70, 70))
for sgn in (-1, 1):                                 # whiskers
    for k, dy in enumerate((-12, 2, 16)):
        line(838 + sgn * 52, 638 + dy, 838 + sgn * 128, 624 + dy * 2,
             4, (200, 170, 140))

# the halo of total innocence
ring(838, 438, 86, 24, 13, GOLD)
ring(838, 438, 86, 24, 5, (255, 230, 150))

# betrayal: a puff of sofa stuffing stuck on its head + whisker
tuft(782, 500, 17, STUFF)
tuft(776, 492, 10, WHITE)
tuft(724, 628, 11, STUFF)
tuft(948, 612, 10, ORANGE_D)


# Finisher polish: the gag is the contrast — a haloed, paw-raised cat
# swearing innocence beside a sofa that is plainly guilty evidence.
def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
