"""Deny Everything: The Cat on the Keyboard.

One caption-free picture drawn from scratch with a tiny stdlib
rasteriser: a cat caught sitting on a keyboard, paw still on the
keys, wearing its most innocent denying face while the monitor
glows with the gibberish it just typed. Shapes are painted at 2x
and box-downsampled, then encoded as a 1024x1024 PNG (zlib).
"""
import math
import os
import random
import struct
import zlib
from pathlib import Path

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)


def blend(x, y, colour, alpha=1.0):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        for k in range(3):
            canvas[i + k] = int(canvas[i + k] * (1 - alpha) + colour[k] * alpha)


def rect(x0, y0, x1, y1, colour, alpha=1.0):
    for y in range(int(y0 * SS), int(y1 * SS)):
        for x in range(int(x0 * SS), int(x1 * SS)):
            blend(x, y, colour, alpha)


def ellipse(cx, cy, rx, ry, colour, alpha=1.0):
    for y in range(int((cy - ry) * SS), int((cy + ry) * SS)):
        for x in range(int((cx - rx) * SS), int((cx + rx) * SS)):
            if ((x / SS - cx) / rx) ** 2 + ((y / SS - cy) / ry) ** 2 <= 1:
                blend(x, y, colour, alpha)


def ring(cx, cy, r, width, colour, a0=0.0, a1=6.2832, alpha=1.0):
    steps = max(24, int(r * 2))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        ellipse(cx + r * math.cos(a), cy + r * math.sin(a),
                width, width, colour, alpha)


def line(x0, y0, x1, y1, width, colour, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width, width, colour, alpha)


def triangle(p1, p2, p3, colour, alpha=1.0):
    xs = [p[0] for p in (p1, p2, p3)]
    ys = [p[1] for p in (p1, p2, p3)]

    def sign(a, b, c):
        return (a[0] - c[0]) * (b[1] - c[1]) - (b[0] - c[0]) * (a[1] - c[1])

    for y in range(int(min(ys) * SS), int(max(ys) * SS)):
        for x in range(int(min(xs) * SS), int(max(xs) * SS)):
            p = (x / SS, y / SS)
            d1, d2, d3 = sign(p, p1, p2), sign(p, p2, p3), sign(p, p3, p1)
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                blend(x, y, colour, alpha)


def draw():
    rng = random.Random(20261218)
    # cosy room wall and desk
    rect(0, 0, 1024, 720, (74, 92, 120))
    rect(0, 720, 1024, 1024, (146, 102, 66))
    rect(0, 720, 1024, 742, (120, 82, 52))
    ellipse(512, 500, 436, 334, (255, 228, 176), 0.17)   # monitor glow
    # monitor with gibberish on screen
    rect(212, 92, 812, 560, (34, 38, 52))
    rect(238, 118, 786, 534, (24, 52, 66))
    rect(238, 118, 786, 158, (36, 78, 96))
    for dot, col in [(268, (240, 100, 100)), (302, (245, 200, 90)),
                     (336, (120, 220, 140))]:
        ellipse(dot, 138, 10, 10, col)
    y = 196
    while y < 510:                                        # typed gibberish
        x = 268
        while x < 740:
            w = rng.choice([26, 38, 52, 70, 18])
            col = rng.choice([(150, 240, 200), (170, 220, 255),
                              (255, 230, 160), (240, 180, 220)])
            rect(x, y, min(x + w, 756), y + 15, col, 0.92)
            x += w + 16
        y += 42
    rect(472, 560, 552, 640, (34, 38, 52))                # stand
    rect(392, 640, 632, 664, (34, 38, 52))
    # keyboard the cat is sitting on
    rect(120, 800, 904, 962, (52, 56, 72))
    rect(120, 800, 904, 822, (76, 82, 104))
    for row in range(3):
        for col in range(13):
            kx = 148 + col * 58 + row * 14
            ky = 838 + row * 40
            rect(kx, ky, kx + 46, ky + 30, (196, 202, 218))
    rect(330, 946, 694, 962, (196, 202, 218))             # space bar hint
    # grey tabby cat planted on the keyboard, facing the viewer
    grey, dark, cream = (150, 156, 170), (104, 110, 128), (238, 238, 242)
    ring(846, 780, 92, 30, grey, 2.9, 6.0)                # tail curling up
    ring(846, 780, 92, 12, dark, 3.8, 4.5)
    ring(846, 780, 92, 12, dark, 5.0, 5.6)
    ellipse(512, 770, 205, 150, grey)                     # body
    ellipse(512, 812, 120, 96, cream)                     # chest
    for sx in (392, 452, 572, 632):                       # body stripes
        line(sx, 660, sx + 10, 740, 10, dark, 0.7)
    ellipse(512, 512, 168, 148, grey)                     # head
    triangle((386, 452), (398, 306), (486, 402), grey)    # ears
    triangle((538, 402), (628, 306), (640, 452), grey)
    triangle((410, 428), (416, 348), (462, 404), (250, 178, 188))
    triangle((562, 404), (610, 348), (616, 428), (250, 178, 188))
    for sx in (462, 512, 562):                            # forehead stripes
        line(sx, 386, sx, 438, 9, dark, 0.8)
    # huge innocent eyes, glancing sideways at the screen
    for ex in (448, 576):
        ellipse(ex, 512, 44, 52, (255, 255, 255))
        ellipse(ex + 16, 512, 26, 34, (96, 190, 120))
        ellipse(ex + 18, 512, 12, 24, (26, 30, 36))
        ellipse(ex + 8, 492, 9, 11, (255, 255, 255))
    line(404, 442, 478, 428, 8, dark)                     # raised brows
    line(546, 428, 620, 442, 8, dark)
    ellipse(512, 592, 66, 44, cream)                      # muzzle
    triangle((496, 574), (528, 574), (512, 590), (232, 110, 130))
    ring(494, 592, 18, 5, (70, 64, 74), 0.2, 2.7)         # tiny o mouth
    ellipse(512, 622, 13, 16, (70, 64, 74))
    for wy in (584, 606):                                 # whiskers
        line(448, wy, 336, wy - 16, 4, (250, 250, 252), 0.95)
        line(576, wy, 688, wy - 16, 4, (250, 250, 252), 0.95)
    ellipse(414, 574, 30, 18, (248, 170, 180), 0.65)      # blush
    ellipse(610, 574, 30, 18, (248, 170, 180), 0.65)
    # front legs: one paw still planted on the keys
    line(420, 760, 392, 876, 34, grey)
    line(604, 760, 648, 876, 34, grey)
    ellipse(390, 892, 52, 30, grey)
    ellipse(652, 892, 52, 30, grey)
    for tx in (362, 390, 418, 624, 652, 680):
        line(tx, 874, tx, 902, 5, dark)
    ellipse(300, 930, 66, 34, grey)                       # hind paws
    ellipse(724, 930, 66, 34, grey)
    # guilty sparkle of denial
    for sx, sy in [(250, 300), (782, 262), (830, 430)]:
        line(sx - 22, sy, sx + 22, sy, 6, (255, 236, 160))
        line(sx, sy - 22, sx, sy + 22, 6, (255, 236, 160))


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += canvas[i]
                    acc[1] += canvas[i + 1]
                    acc[2] += canvas[i + 2]
            raw += bytes(v // (SS * SS) for v in acc)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    draw()
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(encode_png())
    print("wrote entry.png")


if __name__ == "__main__":
    main()
