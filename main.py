#!/usr/bin/env python3
"""The Penguin on the Night Shift at the Tiny Lighthouse.

Stdlib-only storybook illustration rendered at 2x and downsampled to a
1024x1024 PNG. The gag: the lighthouse is barely taller than its keeper,
so the penguin -- nightcap on, scarf flying, mug in one flipper -- turns
the lamp crank with the other while two droopy-sailed boats sleep in the
beam. No caption; the picture carries the whole story.
"""
import math
import os
import random
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
OUT = 1024
px = bytearray(W * H * 3)


def blend_span(y, x0, x1, color, alpha):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0); x1 = min(W - 1, x1)
    if x1 < x0:
        return
    base = (y * W + x0) * 3
    if alpha >= 255:
        px[base:base + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)
        return
    r, g, b = color
    ia = 255 - alpha
    for i in range(base, base + (x1 - x0 + 1) * 3, 3):
        px[i] = (r * alpha + px[i] * ia) // 255
        px[i + 1] = (g * alpha + px[i + 1] * ia) // 255
        px[i + 2] = (b * alpha + px[i + 2] * ia) // 255


def ellipse(cx, cy, rx, ry, color, alpha=255):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        blend_span(y, int(cx - dx), int(cx + dx), color, alpha)


def circle(cx, cy, r, color, alpha=255):
    ellipse(cx, cy, r, r, color, alpha)


def rect(x0, y0, x1, y1, color, alpha=255):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        blend_span(y, int(x0 * S), int(x1 * S), color, alpha)


def polygon(points, color, alpha=255):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            blend_span(y, int(nodes[i]), int(nodes[i + 1]), color, alpha)


def thick_line(x0, y0, x1, y1, width, color, alpha=255):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=255):
    steps = 90
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            thick_line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


def gradient(y0, y1, top, bottom):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        t = (y / S - y0) / max(1, (y1 - y0))
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        blend_span(y, 0, W - 1, c, 255)


# ---------------------------------------------------------------- scene
def draw():
    # night sky and sea
    gradient(0, 790, (8, 22, 52), (24, 74, 96))
    gradient(790, 1024, (16, 58, 86), (7, 30, 58))

    rng = random.Random(20261227)
    for _ in range(210):
        x, y = rng.uniform(0, 1024), rng.uniform(0, 700)
        r = rng.choice([1.4, 1.8, 2.4, 3.0])
        circle(x, y, r, (255, 246, 205), rng.randint(90, 230))
    # crescent moon, top left, away from the beam
    circle(118, 112, 46, (250, 238, 190))
    circle(146, 96, 42, (10, 28, 60))

    # lamp beam sweeping right toward the boats (drawn behind actors)
    polygon([(330, 238), (1024, 560), (1024, 900), (330, 292)],
            (255, 204, 92), 62)
    polygon([(330, 250), (1024, 640), (1024, 840), (330, 282)],
            (255, 222, 128), 56)

    # rocky islet
    ellipse(330, 905, 360, 118, (38, 52, 72))
    ellipse(215, 872, 190, 82, (48, 66, 88))
    ellipse(470, 884, 215, 86, (44, 60, 82))
    ellipse(330, 852, 300, 70, (58, 78, 100))

    # --- tiny lighthouse: barely taller than its keeper -------------
    # tapered tower, cream with two red bands
    polygon([(252, 852), (408, 852), (376, 330), (284, 330)], (246, 238, 220))
    polygon([(268, 690), (392, 690), (384, 560), (276, 560)], (204, 62, 58))
    polygon([(280, 452), (380, 452), (376, 372), (284, 372)], (204, 62, 58))
    # shading down the right side
    polygon([(356, 852), (408, 852), (376, 330), (352, 330)], (0, 0, 0), 34)
    # little door and window
    polygon([(306, 852), (354, 852), (354, 772), (330, 748), (306, 772)],
            (74, 48, 40))
    circle(330, 742, 7, (255, 205, 90))
    ellipse(330, 512, 17, 24, (255, 205, 105))
    ellipse(330, 512, 17, 24, (0, 0, 0), 0)
    thick_line(330, 488, 330, 536, 5, (90, 60, 44))
    thick_line(313, 512, 347, 512, 5, (90, 60, 44))
    # gallery + lamp room
    rect(262, 318, 398, 336, (52, 62, 84))
    for x in range(272, 396, 18):
        rect(x, 292, x + 5, 320, (52, 62, 84))
    rect(262, 288, 398, 296, (52, 62, 84))
    rect(288, 206, 372, 292, (255, 205, 96))
    rect(288, 206, 372, 292, (255, 240, 180), 70)
    circle(330, 249, 30, (255, 244, 190))
    circle(330, 249, 17, (255, 252, 225))
    for x in (288, 316, 344, 368):
        rect(x, 206, x + 6, 292, (52, 62, 84))
    rect(284, 198, 376, 208, (52, 62, 84))
    polygon([(272, 200), (388, 200), (330, 128)], (44, 56, 80))
    circle(330, 124, 11, (204, 62, 58))
    # warm halo around the lamp, feathered in small steps
    for r in range(176, 40, -6):
        circle(330, 249, r, (255, 214, 110), 7)

    # --- the keeper ---------------------------------------------------
    # feet first, planted wide on the rock
    ellipse(522, 902, 54, 17, (244, 150, 52))
    ellipse(654, 902, 54, 17, (244, 150, 52))
    # body: round and stout, head merged into it, nearly lighthouse tall
    ellipse(588, 652, 152, 246, (30, 40, 62))
    ellipse(588, 692, 110, 196, (250, 248, 240))          # belly
    ellipse(588, 442, 104, 108, (30, 40, 62))             # head
    ellipse(588, 462, 80, 84, (250, 248, 240))            # face patch
    # (left flipper + crank are drawn after the scarf, in front of the
    # belly edge, so the keeper's duty is impossible to miss)
    # right flipper holding a steaming mug
    polygon([(690, 580), (752, 646), (724, 696), (668, 646)], (30, 40, 62))
    rect(700, 618, 762, 682, (204, 62, 58))
    ellipse(731, 618, 31, 9, (240, 200, 150))
    arc(768, 650, 20, 24, -80, 80, 10, (204, 62, 58))
    arc(718, 594, 10, 20, 200, 340, 6, (255, 255, 255), 170)
    arc(742, 590, 10, 22, 200, 340, 6, (255, 255, 255), 140)
    # sleepy-but-determined face: heavy lids, eyes on the lamp
    circle(556, 442, 13, (18, 22, 34))
    circle(620, 442, 13, (18, 22, 34))
    circle(551, 437, 4.5, (255, 255, 255))
    circle(615, 437, 4.5, (255, 255, 255))
    arc(556, 436, 20, 15, 180, 360, 9, (30, 40, 62))      # droopy lids
    arc(620, 436, 20, 15, 180, 360, 9, (30, 40, 62))
    ellipse(520, 486, 19, 12, (246, 170, 150), 190)       # cheeks
    ellipse(656, 486, 19, 12, (246, 170, 150), 190)
    polygon([(560, 472), (616, 472), (588, 504)], (244, 150, 52))  # beak
    arc(588, 512, 26, 16, 15, 165, 6, (120, 80, 60))      # small brave smile
    # nightcap: one soft cone flopping sideways, pompom on the tip
    polygon([(498, 398), (678, 398), (626, 272), (728, 208), (772, 248),
             (662, 338)], (70, 110, 170))
    polygon([(626, 272), (728, 208), (750, 230), (650, 320)], (88, 128, 188))
    rect(494, 382, 682, 412, (246, 238, 220))
    circle(776, 252, 25, (250, 248, 240))
    for sx, sy in ((612, 330), (660, 292), (700, 258), (588, 362)):
        circle(sx, sy, 5, (255, 240, 190))                # stars on the cap
    # scarf: a slim wrap below the smile, tail flying in the sea wind
    polygon([(664, 540), (812, 500), (826, 542), (692, 588)], (204, 62, 58))
    polygon([(742, 522), (758, 564), (728, 556)], (246, 238, 220))
    ellipse(588, 550, 96, 19, (204, 62, 58))
    ellipse(588, 544, 96, 14, (222, 84, 76))
    circle(672, 552, 17, (190, 54, 52))                   # scarf knot

    # crank wheel + gripping flipper, in front of the belly edge
    circle(440, 624, 47, (70, 52, 44))
    circle(440, 624, 36, (246, 238, 220))
    for ang in (20, 110, 200, 290):
        a = math.radians(ang)
        thick_line(440, 624, 440 + 39 * math.cos(a), 624 + 39 * math.sin(a),
                   9, (70, 52, 44))
    circle(440, 624, 11, (52, 40, 34))
    thick_line(468, 592, 498, 570, 13, (120, 80, 52))
    polygon([(486, 630), (452, 596), (492, 548), (544, 592)], (30, 40, 62))
    ellipse(498, 568, 28, 17, (30, 40, 62))
    circle(500, 569, 12, (150, 100, 62))                  # handle knob in grip

    # oil can at the keeper's feet, ready for the next top-up
    polygon([(420, 902), (478, 902), (470, 842), (428, 842)], (120, 140, 150))
    polygon([(452, 842), (492, 806), (502, 818), (466, 852)], (120, 140, 150))
    rect(424, 832, 474, 846, (90, 108, 118))

    # --- sleepy boats in the beam ------------------------------------
    def boat(cx, cy, scale, hull):
        polygon([(cx - 78 * scale, cy), (cx + 78 * scale, cy),
                 (cx + 52 * scale, cy + 42 * scale),
                 (cx - 52 * scale, cy + 42 * scale)], hull)
        thick_line(cx, cy, cx, cy - 118 * scale, 8 * scale, (90, 64, 46))
        # drooping sail, sagging like a tired eyelid
        polygon([(cx + 6 * scale, cy - 112 * scale),
                 (cx + 66 * scale, cy - 18 * scale),
                 (cx + 30 * scale, cy - 6 * scale),
                 (cx + 6 * scale, cy - 30 * scale)], (250, 246, 232))
        polygon([(cx - 6 * scale, cy - 96 * scale),
                 (cx - 48 * scale, cy - 16 * scale),
                 (cx - 6 * scale, cy - 22 * scale)], (238, 228, 205))
        # closed eye on the hull: this boat is asleep
        arc(cx + 18 * scale, cy + 14 * scale, 17 * scale, 11 * scale,
            15, 165, 6 * scale, (30, 40, 62))
        circle(cx - 34 * scale, cy + 16 * scale, 6 * scale, (255, 214, 110))
    boat(862, 812, 1.12, (150, 84, 62))
    boat(716, 918, 0.78, (70, 104, 130))

    # waves: only on open water, never across the rock or the keeper
    rng2 = random.Random(7)
    for _ in range(20):
        x = rng2.uniform(660, 1000)
        y = rng2.uniform(884, 1006)
        w = rng2.uniform(22, 52)
        arc(x, y, w, 9, 200, 340, 5, (170, 215, 230), 140)
    for _ in range(10):
        x = rng2.uniform(30, 210)
        y = rng2.uniform(940, 1006)
        arc(x, y, rng2.uniform(22, 46), 9, 200, 340, 5, (170, 215, 230), 90)


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        row0 = (2 * y) * W * 3
        row1 = (2 * y + 1) * W * 3
        orow = y * OUT * 3
        for x in range(OUT):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            o = orow + 3 * x
            out[o] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) // 4
            out[o + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) // 4
            out[o + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) // 4
    return out


def write_png(path, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * OUT * 3:(y + 1) * OUT * 3])
                   for y in range(OUT))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"), downsample())
    print(f"entry.png {OUT}x{OUT} {size} bytes")


if __name__ == "__main__":
    main()
