"""Wordless picture: a dramatically guilty cat by a knocked-over coffee mug.

Pure Python stdlib rasterizer (2x supersampled shapes, zlib PNG encoder).
Writes /output/entry.png, 1024x1024. No words anywhere in the picture.
"""
import math, os, struct, zlib

S = 2                      # supersample factor
W = 1024
N = W * S
buf = bytearray(N * N * 3)


def C(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


def span(y, x0, x1, col, a=1.0):
    if y < 0 or y >= N:
        return
    x0 = max(0, int(x0)); x1 = min(N - 1, int(x1))
    if x1 < x0:
        return
    i = (y * N + x0) * 3
    if a >= 1.0:
        buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)
    else:
        for x in range(x0, x1 + 1):
            j = (y * N + x) * 3
            buf[j] = int(buf[j] * (1 - a) + col[0] * a)
            buf[j + 1] = int(buf[j + 1] * (1 - a) + col[1] * a)
            buf[j + 2] = int(buf[j + 2] * (1 - a) + col[2] * a)


def poly(pts, col, a=1.0):
    p = [(x * S, y * S) for x, y in pts]
    ys = [q[1] for q in p]
    for y in range(max(0, int(min(ys))), min(N - 1, int(max(ys))) + 1):
        xs = []
        for i in range(len(p)):
            x1, y1 = p[i]; x2, y2 = p[(i + 1) % len(p)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col, a)


def ell(cx, cy, rx, ry, col, rot=0.0, a=1.0):
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * math.cos(rot) - y * math.sin(rot),
                    cy + x * math.sin(rot) + y * math.cos(rot)))
    poly(pts, col, a)


def circ(cx, cy, r, col, a=1.0):
    ell(cx, cy, r, r, col, a=a)


def line(p, q, w, col, a=1.0):
    d = max(1, int(math.hypot(q[0] - p[0], q[1] - p[1]) * S / 3))
    for i in range(d + 1):
        circ(p[0] + (q[0] - p[0]) * i / d, p[1] + (q[1] - p[1]) * i / d,
             w / 2, col, a=a)


def lines(pts, w, col, close=False, a=1.0):
    seq = list(pts) + ([pts[0]] if close else [])
    for i in range(len(seq) - 1):
        line(seq[i], seq[i + 1], w, col, a=a)


def curve(p, c, q, w, col, a=1.0):
    pts = []
    for i in range(41):
        t = i / 40
        pts.append(((1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c[0] + t * t * q[0],
                    (1 - t) ** 2 * p[1] + 2 * (1 - t) * t * c[1] + t * t * q[1]))
    lines(pts, w, col, a=a)


def rect(x, y, w, h, col, rot=0.0, a=1.0):
    pts = []
    for dx, dy in [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]:
        pts.append((x + dx * math.cos(rot) - dy * math.sin(rot),
                    y + dx * math.sin(rot) + dy * math.cos(rot)))
    poly(pts, col, a)


def grad(top, bot, y0=0, y1=W):
    t, b = C(top), C(bot)
    for y in range(int(y0 * S), int(y1 * S)):
        f = (y / S - y0) / max(1, y1 - y0)
        span(y, 0, N - 1, tuple(int(t[i] + (b[i] - t[i]) * f) for i in range(3)))


INK = C("#2b1d33")

# ---------- warm kitchen ----------
grad("#f7e3c2", "#f2c894", 0, 720)
for x in range(0, 1025, 128):                    # faint wall tiles
    line((x, 0), (x, 720), 3, C("#e8c491"), a=0.5)
for y in range(0, 721, 128):
    line((0, y), (1024, y), 3, C("#e8c491"), a=0.5)
# window with morning light (left)
rect(150, 190, 216, 260, C("#8a5a34"))
rect(150, 190, 188, 232, C("#bfe3f2"))
circ(104, 128, 34, C("#ffd34d"))
ell(196, 150, 52, 24, C("#ffffff"), a=0.9)
ell(120, 238, 62, 26, C("#ffffff"), a=0.8)
line((150, 74), (150, 306), 10, C("#8a5a34"))
line((56, 190), (244, 190), 10, C("#8a5a34"))
# shelf with plant + jars (right)
rect(856, 300, 268, 20, C("#8a5a34"))
rect(776, 252, 54, 78, C("#2e8b6e")); rect(776, 226, 58, 18, C("#37a37e"))
rect(852, 262, 44, 58, C("#e8a0a8")); rect(852, 230, 46, 14, C("#c1272d"))
poly([(916, 300), (972, 300), (960, 244), (928, 244)], C("#c96f3b"))   # plant pot
for dx, dy in [(-34, -52), (0, -72), (34, -52), (-16, -34), (18, -36)]:
    ell(944 + dx, 244 + dy, 16, 30, C("#2e8b6e"), rot=dx / 60)
# hanging lamp
line((512, 0), (512, 66), 6, C("#5a3a22"))
poly([(452, 128), (572, 128), (536, 62), (488, 62)], C("#c1272d"))
circ(512, 140, 20, C("#ffe9a8"))
circ(512, 150, 120, C("#ffd34d"), a=0.13)
# table
poly([(0, 720), (1024, 720), (1024, 1024), (0, 1024)], C("#a9713f"))
poly([(0, 720), (1024, 720), (1024, 762), (0, 762)], C("#c08a4e"))
for y in (820, 896, 966):
    line((0, y), (1024, y), 4, C("#8a5a34"), a=0.55)
ell(492, 946, 330, 52, C("#8a5a34"), a=0.32)     # cat shadow on table

# ---------- the guilty cat, paws up ----------
# tail curling round, tip pointing at the evidence
curve((268, 880), (110, 920), (128, 790), 52, C("#e8862e"))
curve((128, 790), (140, 716), (214, 700), 46, C("#e8862e"))
for x, y in [(176, 902), (128, 848), (142, 762)]:
    circ(x, y, 15, C("#c96a1e"))
ell(228, 698, 30, 22, C("#f7e3c2"), rot=0.4)     # tail tip
# body
ell(492, 700, 252, 262, INK)
ell(492, 694, 244, 254, C("#f09a3e"))
ell(492, 770, 150, 168, C("#fdeeda"))            # belly
for x, y, r in [(330, 620, 30), (322, 706, 34), (654, 620, 30), (662, 706, 34)]:
    ell(x, y, r, 15, C("#d97c26"), rot=0.5 if x < 492 else -0.5)   # stripes
# coffee splash on the chest (the smoking gun)
ell(560, 640, 40, 52, C("#6e3f1d"), rot=0.4)
ell(524, 596, 20, 28, C("#6e3f1d"), rot=-0.3)
circ(596, 700, 13, C("#6e3f1d")); circ(516, 682, 10, C("#6e3f1d"))
curve((560, 688), (556, 736), (562, 772), 11, C("#6e3f1d"))        # drip
# raised forelegs, surrender pose
line((330, 600), (238, 452), 74, C("#f09a3e"))
line((654, 600), (752, 446), 74, C("#f09a3e"))
ell(228, 424, 56, 66, INK, rot=-0.25)
ell(228, 420, 50, 60, C("#f7e3c2"), rot=-0.25)   # clean paw
ell(762, 418, 56, 66, INK, rot=0.25)
ell(762, 414, 50, 60, C("#f7e3c2"), rot=0.25)
ell(762, 430, 38, 40, C("#6e3f1d"), rot=0.25)    # coffee-stained paw!
for cx, cy, rot in [(228, 420, -0.25), (762, 414, 0.25)]:          # toe beans
    for dx, dy in [(-26, -34), (0, -44), (26, -34)]:
        circ(cx + dx, cy + dy, 11, C("#ff9db3"))
    ell(cx, cy + 16, 20, 15, C("#ff9db3"), rot=rot)
circ(786, 470, 9, C("#6e3f1d"))                  # drip falling off stained paw
circ(792, 512, 7, C("#6e3f1d"))
# head
poly([(330, 268), (356, 118), (462, 196)], INK)  # ears, flattened guilty
poly([(654, 268), (628, 118), (522, 196)], INK)
poly([(344, 252), (362, 148), (440, 202)], C("#f09a3e"))
poly([(640, 252), (622, 148), (544, 202)], C("#f09a3e"))
poly([(362, 232), (374, 172), (420, 204)], C("#ff9db3"))
poly([(622, 232), (610, 172), (564, 204)], C("#ff9db3"))
ell(492, 382, 222, 196, INK)
ell(492, 376, 214, 188, C("#f7a94b"))
for dx in (-64, 0, 64):                          # forehead stripes
    line((492 + dx, 206), (492 + dx, 248), 15, C("#d97c26"))
ell(492, 478, 118, 78, C("#fdeeda"))             # muzzle
circ(360, 452, 30, C("#ff9d9d"), a=0.55)         # blush
circ(624, 452, 30, C("#ff9d9d"), a=0.55)
# huge eyes looking hard away from the mug (to the left)
ell(404, 368, 58, 68, C("#ffffff"))
ell(580, 368, 58, 68, C("#ffffff"))
circ(368, 356, 26, C("#2e8b6e")); circ(544, 356, 26, C("#2e8b6e"))
circ(362, 356, 13, INK); circ(538, 356, 13, INK)
circ(356, 346, 6, C("#ffffff")); circ(532, 346, 6, C("#ffffff"))
curve((346, 282), (404, 258), (462, 284), 13, C("#b85e14"))   # raised guilty brows
curve((522, 284), (580, 258), (638, 282), 13, C("#b85e14"))
poly([(468, 452), (516, 452), (492, 482)], C("#ff7d9c"))      # nose
curve((492, 482), (468, 508), (438, 500), 8, INK)             # wobbly innocent mouth
curve((492, 482), (516, 508), (546, 500), 8, INK)
circ(548, 516, 8, C("#6e3f1d"))                  # coffee drop on chin
for sgn in (-1, 1):                              # whiskers, one bent
    for dy, bend in [(-16, 0), (4, 6), (24, 26)]:
        curve((492 + sgn * 92, 462 + dy), (492 + sgn * 180, 452 + dy + bend),
              (492 + sgn * 252, 446 + dy + bend * 2), 5, C("#8a5a34"), a=0.8)
# slipping halo, tilted — the choirboy act is failing
for wdt, col in [(17, C("#c98f1e")), (11, C("#ffd34d"))]:
    pts = []
    for i in range(73):
        t = 2 * math.pi * i / 72
        x, y = 104 * math.cos(t), 30 * math.sin(t)
        pts.append((492 + x * math.cos(0.38) - y * math.sin(0.38),
                    128 + x * math.sin(0.38) + y * math.cos(0.38)))
    lines(pts, wdt, col, close=True)
circ(600, 92, 10, C("#fff3c4"))

# ---------- knocked-over mug + coffee evidence ----------
ell(700, 918, 300, 62, C("#5f3517"))             # puddle
ell(648, 902, 210, 46, C("#6e3f1d"))
ell(560, 884, 110, 30, C("#7d4a22"))
for x, y, r in [(428, 872, 16), (884, 862, 20), (946, 916, 14), (640, 962, 18), (500, 936, 12)]:
    circ(x, y, r, C("#6e3f1d"))                  # splashes
# pawprint trail in the coffee, leading straight to the cat
for x, y, rot in [(700, 886, 0.4), (622, 862, -0.3), (548, 888, 0.3), (478, 864, -0.2)]:
    ell(x, y, 21, 16, C("#4a2a12"), rot=rot)
    for dx, dy in [(-20, -16), (0, -22), (20, -16)]:
        circ(x + dx, y + dy, 7.5, C("#4a2a12"))
# mug on its side, mouth toward the puddle
poly([(796, 790), (934, 762), (962, 884), (824, 918)], INK)
poly([(802, 798), (928, 772), (952, 876), (830, 908)], C("#2e8b9e"))
ell(814, 852, 26, 58, C("#1f6472"), rot=0.24)    # mug mouth
ell(814, 852, 17, 46, C("#4a2a12"), rot=0.24)    # last of the coffee inside
curve((934, 786), (1010, 800), (1002, 884), 20, C("#2e8b9e"))   # handle
curve((934, 786), (1010, 800), (1002, 884), 20, INK, a=0.0)
circ(884, 838, 26, C("#fdeeda"))                 # plain spot design on mug
circ(884, 838, 15, C("#ffd34d"))
# steam curls still rising from the spill
for x in (688,):
    curve((x, 850), (x - 26, 800), (x + 8, 748), 8, C("#ffffff"), a=0.5)
    curve((x + 8, 748), (x + 34, 706), (x + 6, 664), 8, C("#ffffff"), a=0.32)

# ---------- downsample + PNG ----------
out = bytearray(W * W * 3)
for y in range(W):
    for x in range(W):
        r = g = b = 0
        for dy in (0, 1):
            i = ((2 * y + dy) * N + 2 * x) * 3
            r += buf[i] + buf[i + 3]; g += buf[i + 1] + buf[i + 4]; b += buf[i + 2] + buf[i + 5]
        j = (y * W + x) * 3
        out[j], out[j + 1], out[j + 2] = r // 4, g // 4, b // 4
raw = b"".join(b"\x00" + bytes(out[y * W * 3:(y + 1) * W * 3]) for y in range(W))


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
dest = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(dest, exist_ok=True)
with open(os.path.join(dest, "entry.png"), "wb") as f:
    f.write(png)
print("entry.png", len(png), "bytes")
