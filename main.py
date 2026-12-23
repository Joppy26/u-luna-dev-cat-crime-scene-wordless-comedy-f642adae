#!/usr/bin/env python3
"""Cat Crime Scene: Wordless Comedy.

Renders one wordless comic illustration (1024x1024 PNG): a proud orange
tabby sitting beside an overturned flowerpot, halo tilted, eyes looking
away, one soil-smudged paw raised, paw prints leading straight to it.
No caption, no lettering, no speech bubbles, no text anywhere.

Pure Python standard library. Shapes are rasterised at 2x and box
downsampled for clean anti-aliased edges; the PNG is written by hand
with zlib/struct. Fully deterministic.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor
SW, SH = W * SS, H * SS

# Palette
WALL = (247, 232, 201)
SPOT = (255, 244, 214)
FLOOR = (196, 130, 84)
FLOOR_DARK = (172, 108, 66)
BASEBOARD = (255, 250, 238)
ORANGE = (245, 154, 60)
ORANGE_DARK = (214, 116, 36)
ORANGE_DEEP = (176, 88, 26)
CREAM = (255, 240, 219)
PINK = (244, 140, 150)
INK = (43, 32, 28)
WHITE = (255, 255, 255)
TERRA = (200, 90, 50)
TERRA_DARK = (164, 66, 36)
TERRA_LIGHT = (224, 122, 74)
SOIL = (84, 54, 36)
SOIL_LIGHT = (122, 84, 52)
LEAF = (74, 160, 84)
LEAF_DARK = (48, 122, 62)
GOLD = (246, 196, 64)
SHADOW = (150, 96, 58)

buf = bytearray(SW * SH * 3)


def _set(x, y, color):
    if 0 <= x < SW and 0 <= y < SH:
        i = (y * SW + x) * 3
        buf[i:i + 3] = bytes(color)


def fill_rect(x0, y0, x1, y1, color):
    x0, y0 = max(0, int(x0 * SS)), max(0, int(y0 * SS))
    x1, y1 = min(SW, int(x1 * SS)), min(SH, int(y1 * SS))
    row = bytes(color) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * SW + x0) * 3
        buf[i:i + len(row)] = row


def fill_poly(points, color):
    """Scanline polygon fill. Points are in 1024-space."""
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    y_start = max(0, int(math.floor(min(ys))))
    y_end = min(SH - 1, int(math.ceil(max(ys))))
    n = len(pts)
    row_bytes_cache = {}
    for y in range(y_start, y_end + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= yc < y2) or (y2 <= yc < y1):
                xs.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for k in range(0, len(xs) - 1, 2):
            xa = max(0, int(math.ceil(xs[k] - 0.5)))
            xb = min(SW - 1, int(math.floor(xs[k + 1] - 0.5)))
            if xb < xa:
                continue
            length = xb - xa + 1
            seg = row_bytes_cache.get(length)
            if seg is None:
                seg = bytes(color) * length
                row_bytes_cache[length] = seg
            i = (y * SW + xa) * 3
            buf[i:i + len(seg)] = seg


def ellipse_points(cx, cy, rx, ry, rot=0.0, steps=72):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(steps):
        t = 2 * math.pi * i / steps
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    return pts


def ellipse(cx, cy, rx, ry, color, rot=0.0):
    fill_poly(ellipse_points(cx, cy, rx, ry, rot), color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def capsule(x1, y1, x2, y2, width, color):
    """Thick line with round caps."""
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    fill_poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
               (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], color)
    circle(x1, y1, width / 2, color)
    circle(x2, y2, width / 2, color)


def polyline(points, width, color):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        capsule(x1, y1, x2, y2, width, color)


def arc(cx, cy, rx, ry, start_deg, end_deg, width, color, rot=0.0):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    steps = max(8, int(abs(end_deg - start_deg) / 6))
    for i in range(steps + 1):
        t = math.radians(start_deg + (end_deg - start_deg) * i / steps)
        ex, ey = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + ex * ca - ey * sa, cy + ex * sa + ey * ca))
    polyline(pts, width, color)


def paw_print(cx, cy, scale, rot, color=SOIL):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy):
        return (cx + (dx * ca - dy * sa) * scale,
                cy + (dx * sa + dy * ca) * scale)

    px, py = place(0, 6)
    ellipse(px, py, 15 * scale, 12 * scale, color, rot=rot)
    for dx, dy in ((-16, -8), (0, -14), (16, -8)):
        px, py = place(dx, dy)
        ellipse(px, py, 7 * scale, 9 * scale, color, rot=rot)


def leaf(cx, cy, length, width, rot, color=LEAF):
    ellipse(cx, cy, length / 2, width / 2, color, rot=rot)
    a = math.radians(rot)
    dx, dy = math.cos(a), math.sin(a)
    capsule(cx - dx * length * 0.42, cy - dy * length * 0.42,
            cx + dx * length * 0.42, cy + dy * length * 0.42,
            5, LEAF_DARK)


def draw():
    # --- room -------------------------------------------------------------
    fill_rect(0, 0, W, H, WALL)
    ellipse(450, 460, 450, 420, SPOT)                 # soft spotlight
    fill_rect(0, 724, W, H, FLOOR)
    for y in (792, 862, 936):                         # floor boards
        fill_rect(0, y, W, y + 6, FLOOR_DARK)
    fill_rect(0, 696, W, 724, BASEBOARD)
    fill_rect(0, 724, W, 732, FLOOR_DARK)

    # ground shadows
    ellipse(365, 895, 255, 40, SHADOW)
    ellipse(800, 895, 235, 38, SHADOW)

    # --- overturned flowerpot (right, big and clear of the cat) ------------
    # soil mound spilling out toward the cat
    ellipse(665, 868, 175, 52, SOIL)
    ellipse(600, 852, 100, 40, SOIL)
    ellipse(725, 845, 115, 44, SOIL)
    for x, y, r in ((560, 878, 13), (635, 898, 16), (700, 890, 12),
                    (762, 872, 14), (612, 842, 10), (682, 852, 11),
                    (525, 900, 9), (795, 898, 10)):
        circle(x, y, r, SOIL_LIGHT)
    # pot body lying on its side, mouth facing the cat
    fill_poly([(732, 638), (938, 674), (938, 838), (732, 876)], TERRA)
    fill_poly([(732, 638), (938, 674), (938, 712), (732, 684)], TERRA_LIGHT)
    fill_poly([(732, 830), (938, 802), (938, 838), (732, 876)], TERRA_DARK)
    ellipse(938, 756, 32, 82, TERRA_DARK)             # base
    ellipse(938, 756, 18, 58, TERRA)
    ellipse(732, 757, 54, 120, TERRA_DARK)            # rim
    ellipse(732, 757, 38, 100, SOIL)                  # dark mouth + soil
    ellipse(718, 805, 32, 58, SOIL_LIGHT)
    # broken shard on the floor
    fill_poly([(628, 922), (676, 906), (690, 934), (646, 946)], TERRA)
    fill_poly([(628, 922), (676, 906), (682, 922), (640, 934)], TERRA_LIGHT)

    # plant sprawled out of the mouth, leaves drooping over the soil
    polyline([(728, 730), (662, 692), (600, 700), (562, 736)], 11, LEAF_DARK)
    polyline([(722, 792), (656, 818), (600, 812)], 10, LEAF_DARK)
    leaf(562, 722, 126, 52, -38)
    leaf(618, 678, 118, 48, -12)
    leaf(682, 682, 104, 44, 24)
    leaf(596, 824, 116, 46, 18)
    leaf(668, 844, 100, 42, -20)
    leaf(548, 788, 92, 40, 48)

    # --- paw-print trail in the foreground: soil straight to the suspect ---
    paw_print(712, 958, 1.05, -70)
    paw_print(638, 982, 1.0, -95)
    paw_print(562, 954, 0.95, -65)
    paw_print(492, 982, 0.9, -90)

    # --- tail curling around the front -------------------------------------
    polyline([(548, 802), (578, 872), (495, 918), (378, 932),
              (272, 918), (208, 868)], 58, ORANGE)
    for x1, y1, x2, y2 in ((556, 836, 588, 822), (534, 896, 560, 874),
                           (438, 926, 448, 898), (330, 924, 336, 896),
                           (238, 894, 258, 870)):
        capsule(x1, y1, x2, y2, 19, ORANGE_DARK)

    # --- body ---------------------------------------------------------------
    ellipse(218, 788, 88, 110, ORANGE, rot=18)        # haunches
    ellipse(518, 788, 88, 110, ORANGE, rot=-18)
    ellipse(365, 632, 192, 224, ORANGE)               # torso
    ellipse(365, 678, 116, 162, CREAM)                # chest / belly
    for x, y, rot in ((200, 588, 30), (196, 656, 18), (530, 588, -30),
                       (534, 656, -18)):
        ellipse(x, y, 40, 15, ORANGE_DARK, rot=rot)   # flank stripes

    # planted front leg (viewer left)
    capsule(302, 700, 296, 842, 72, ORANGE)
    ellipse(296, 864, 54, 33, ORANGE)
    for dx in (-20, 0, 20):
        capsule(296 + dx, 852, 296 + dx, 878, 6, ORANGE_DEEP)

    # raised front paw (viewer right): the evidence, still dirty
    capsule(440, 690, 542, 772, 70, ORANGE)
    ellipse(568, 792, 56, 45, ORANGE, rot=32)
    ellipse(576, 800, 29, 21, PINK, rot=32)           # paw pad
    for dx, dy in ((-30, -22), (-8, -34), (16, -30)):
        circle(568 + dx, 792 + dy, 11, PINK)          # toe beans
    for x, y, r in ((550, 816, 15), (590, 774, 12), (562, 762, 9),
                    (602, 808, 10)):
        circle(x, y, r, SOIL)                         # soil smudges on paw

    # --- ears ---------------------------------------------------------------
    fill_poly([(230, 256), (254, 100), (362, 186)], ORANGE)
    fill_poly([(500, 256), (476, 100), (368, 186)], ORANGE)
    fill_poly([(258, 228), (272, 140), (332, 192)], PINK)
    fill_poly([(472, 228), (458, 140), (398, 192)], PINK)

    # --- head ---------------------------------------------------------------
    circle(365, 356, 174, ORANGE)
    ellipse(365, 440, 110, 80, CREAM)                 # muzzle
    for x in (325, 365, 405):                         # forehead stripes
        capsule(x, 188, x, 234, 16, ORANGE_DARK)
    for x, y, rot in ((202, 382, 14), (528, 382, -14)):
        ellipse(x, y, 38, 14, ORANGE_DARK, rot=rot)   # cheek stripes

    # soil smudge on the cheek facing the pot
    for x, y, r in ((488, 440, 16), (512, 420, 11), (472, 464, 10)):
        circle(x, y, r, SOIL)

    # wide innocent eyes, pupils looking up and away from the mess
    for cx in (294, 436):
        ellipse(cx, 346, 47, 57, WHITE)
        circle(cx - 19, 324, 23, INK)
        circle(cx - 27, 314, 8, WHITE)
    # raised brows sell the innocence
    arc(294, 280, 44, 25, 200, 340, 9, ORANGE_DEEP)
    arc(436, 280, 44, 25, 200, 340, 9, ORANGE_DEEP)

    # nose + tiny "who, me?" mouth
    fill_poly([(344, 416), (386, 416), (365, 440)], PINK)
    arc(350, 440, 16, 13, 15, 165, 7, INK)
    arc(380, 440, 16, 13, 15, 165, 7, INK)

    # whiskers
    for x1, y1, x2, y2 in ((268, 428, 168, 404), (266, 452, 162, 452),
                           (272, 476, 176, 502), (462, 428, 562, 404),
                           (464, 452, 568, 452), (458, 476, 554, 502)):
        capsule(x1, y1, x2, y2, 6, INK)

    # one guilty leaf stuck on the head
    leaf(460, 188, 94, 40, -34)

    # tilted halo: clearly an angel, obviously
    arc(365, 62, 100, 26, 0, 360, 15, GOLD, rot=-7)


def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        row0 = (2 * y) * SW * 3
        row1 = (2 * y + 1) * SW * 3
        base = y * W * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = base + 3 * x
            out[o] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[o + 1] = (buf[i0 + 1] + buf[i0 + 4] +
                          buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[o + 2] = (buf[i0 + 2] + buf[i0 + 5] +
                          buf[i1 + 2] + buf[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, pixels):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    draw()
    write_png(os.path.join(out_dir, "entry.png"), downsample())


if __name__ == "__main__":
    main()
