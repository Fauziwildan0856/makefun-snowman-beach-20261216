#!/usr/bin/env python3
"""Service With a Melting Smile.

A snowman on his first beach job, selling ice cream in full sun while
pretending he is not melting. Pure stdlib: a tiny flat-vector rasterizer
draws the scene at 2048x2048, box-downsamples to 1024x1024 for clean
edges, and writes the PNG by hand (zlib + struct). No text anywhere.
"""
import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S
buf = bytearray(W * H * 3)


def C(hexs):
    return (int(hexs[1:3], 16), int(hexs[3:5], 16), int(hexs[5:7], 16))


INK = C("#274156")         # deep blue-grey outline ink
WHITE = C("#ffffff")
SNOW = C("#f4fbff")
SNOW_SH = C("#cfe8f7")
CORAL = C("#ff6b5e")
CREAM = C("#fff3d6")
RED = C("#e63946")
ORANGE = C("#ff8c2e")
PINK = C("#ffb3c1")
BROWN = C("#7a4a2b")
TEAL = C("#17b3b8")
SAND_D = C("#e8b96a")


def put(x, y, col):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(col)


def span(y, x0, x1, col):
    y = int(round(y))
    if y < 0 or y >= H:
        return
    x0 = max(0, int(round(x0)))
    x1 = min(W - 1, int(round(x1)))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * S), int(y1 * S)):
        span(y, x0 * S, x1 * S, col)


def ellipse(cx, cy, rx, ry, col):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) <= 1:
            dx = rx * math.sqrt(1 - t * t)
            span(y, cx - dx, cx + dx, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def ocircle(cx, cy, r, col, ow=5):
    circle(cx, cy, r + ow, INK)
    circle(cx, cy, r, col)


def oellipse(cx, cy, rx, ry, col, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, col)


def poly(pts, col):
    pts = [(x * S, y * S) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], col)


def line(x0, y0, x1, y1, wdt, col):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, wdt / 2, col)


def opoly(pts, col, ow=5):
    poly(pts, col)
    n = len(pts)
    for i in range(n):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % n]
        line(x0, y0, x1, y1, ow * 1.6, INK)


def arc(cx, cy, rx, ry, a0, a1, wdt, col):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) * S / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), wdt / 2, col)


def wedge(cx, cy, r, a0, a1, col):
    pts = [(cx, cy)]
    steps = 24
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    poly(pts, col)


def drop(cx, cy, r, col):
    poly([(cx - r * 0.8, cy + r * 0.4), (cx, cy - r * 1.7),
          (cx + r * 0.8, cy + r * 0.4)], col)
    circle(cx, cy + r * 0.4, r * 0.8, col)


def grad(y0, y1, top, bot):
    for y in range(int(y0), int(y1)):
        t = (y - y0) / max(1, y1 - y0)
        col = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        rect(0, y, 1024, y + 1, col)


def cone(cx, cy, scoop, scale=1.0):
    """Ice-cream cone: tip down at cy+70*scale, scoop centred at cy."""
    w = 34 * scale
    opoly([(cx - w, cy + 8 * scale), (cx + w, cy + 8 * scale),
           (cx, cy + 78 * scale)], C("#e0a458"), 4)
    line(cx - w * 0.55, cy + 30 * scale, cx + w * 0.3, cy + 30 * scale, 4, BROWN)
    line(cx - w * 0.3, cy + 50 * scale, cx + w * 0.18, cy + 50 * scale, 4, BROWN)
    ocircle(cx, cy - 14 * scale, 36 * scale, scoop, 4)
    circle(cx - 14 * scale, cy - 30 * scale, 9 * scale, WHITE)


def scene():
    # ---- sky, sun, clouds -------------------------------------------
    grad(0, 500, C("#3fa9e0"), C("#bdeaff"))
    for a in range(12):                       # sun rays
        ang = a * math.pi / 6
        line(128 + 92 * math.cos(ang), 128 + 92 * math.sin(ang),
             128 + 128 * math.cos(ang), 128 + 128 * math.sin(ang), 13, C("#ffd23f"))
    ocircle(128, 128, 78, C("#ffe45e"), 5)
    circle(104, 116, 9, INK)
    circle(152, 116, 9, INK)
    arc(128, 132, 30, 22, 0.25, math.pi - 0.25, 7, INK)
    circle(88, 146, 12, C("#ffb35e"))
    circle(168, 146, 12, C("#ffb35e"))
    for cx, cy, r in [(330, 110, 42), (385, 92, 54), (445, 112, 40),
                      (700, 84, 34), (748, 70, 44), (798, 86, 32)]:
        circle(cx, cy, r, WHITE)
    rect(288, 104, 488, 138, WHITE)
    rect(666, 78, 832, 106, WHITE)
    # distant gulls
    for gx, gy in [(560, 150), (620, 118)]:
        arc(gx - 18, gy, 20, 12, math.pi * 1.15, math.pi * 1.85, 5, INK)
        arc(gx + 18, gy, 20, 12, math.pi * 1.15, math.pi * 1.85, 5, INK)

    # ---- sea and sand ------------------------------------------------
    grad(470, 660, C("#0e9db5"), C("#4fd8d2"))
    for wx, wy, wl in [(60, 520, 90), (300, 545, 120), (620, 525, 100),
                       (860, 550, 110), (150, 600, 130), (520, 610, 110),
                       (820, 615, 120)]:
        arc(wx, wy, wl / 2, 13, 0.15, math.pi - 0.15, 6, C("#d8fbff"))
    # little sailboat
    poly([(905, 470), (905, 408), (940, 470)], WHITE)
    poly([(898, 470), (898, 424), (872, 470)], CREAM)
    opoly([(862, 472), (952, 472), (936, 494), (878, 494)], CORAL, 4)
    grad(640, 1024, C("#ffe3a3"), C("#f7c873"))
    arc(512, 648, 720, 42, 0.1, math.pi - 0.1, 10, C("#fff6da"))
    for dx, dy in [(90, 760), (180, 960), (950, 950), (700, 985), (60, 900)]:
        ellipse(dx, dy, 26, 7, SAND_D)

    # ---- umbrella shade: covers the cart, misses the snowman ---------
    poly([(598, 1024), (700, 640), (1024, 640), (1024, 1024)], C("#e2a95e"))
    line(700, 640, 598, 1024, 7, C("#cf9448"))   # crisp diagonal shade edge
    ellipse(800, 905, 235, 46, C("#d69c4e"))

    # ---- cart (in the shade) -----------------------------------------
    line(800, 300, 800, 660, 13, BROWN)                    # umbrella pole
    rect(632, 618, 968, 800, C("#fff8ea"))
    for i in range(6):                                     # cart stripes
        if i % 2 == 0:
            rect(632 + i * 56, 618, 632 + (i + 1) * 56, 800, C("#ffd9d2"))
    rect(632, 618, 968, 646, CORAL)
    line(632, 618, 968, 618, 9, INK)
    line(632, 800, 968, 800, 9, INK)
    line(632, 618, 632, 800, 9, INK)
    line(968, 618, 968, 800, 9, INK)
    # tubs of scoops on top
    for tx, scoop in [(692, PINK), (800, C("#9be15d")), (908, C("#7ec8f7"))]:
        ocircle(tx - 26, 606, 30, scoop, 4)
        ocircle(tx + 26, 606, 30, scoop, 4)
        ocircle(tx, 578, 32, scoop, 4)
        circle(tx - 12, 566, 8, WHITE)
        opoly([(tx - 52, 622), (tx + 52, 622), (tx + 42, 660), (tx - 42, 660)],
              C("#cfd8dc"), 4)
    # big cone picture on the cart front (no text, just a cone)
    cone(800, 700, PINK, 0.85)
    for wx in (688, 912):                                  # wheels
        ocircle(wx, 838, 42, INK, 4)
        circle(wx, 838, 17, C("#cfd8dc"))
    line(632, 700, 596, 742, 11, BROWN)                    # handle

    # ---- umbrella canopy over the cart only --------------------------
    cx, cy, r = 800, 330, 252
    cols = [CORAL, CREAM]
    for i in range(8):
        a0 = math.pi + i * math.pi / 8
        wedge(cx, cy, r, a0, a0 + math.pi / 8, cols[i % 2])
    arc(cx, cy, r, r, math.pi, 2 * math.pi, 9, INK)
    for i in range(9):                                     # scalloped rim
        sx = cx - r + i * (2 * r / 8)
        circle(sx + r / 8, cy + 4, r / 8, cols[i % 2])
        arc(sx + r / 8, cy + 4, r / 8, r / 8, 0, math.pi, 6, INK)
    line(cx, cy - r, cx, cy - r - 34, 10, BROWN)
    ocircle(cx, cy - r - 44, 13, CORAL, 4)

    # ---- melting shadow-blob + puddle under the snowman -------------
    ellipse(478, 928, 238, 52, C("#9db8c9"))
    ellipse(648, 902, 92, 30, C("#9db8c9"))
    ellipse(420, 916, 225, 50, C("#a8e2f5"))
    ellipse(420, 916, 225, 50, C("#a8e2f5"))
    arc(420, 916, 225, 50, 0.15, math.pi - 0.15, 6, C("#6fc3e8"))
    arc(300, 928, 60, 13, 0.2, math.pi - 0.2, 5, WHITE)
    arc(520, 934, 46, 11, 0.2, math.pi - 0.2, 5, WHITE)

    # ---- snowman body (full sun, left of the shade line) -------------
    oellipse(420, 796, 196, 138, SNOW, 6)                  # bottom ball
    ellipse(486, 842, 118, 78, SNOW_SH)                    # soft shading
    oellipse(420, 796, 196, 138, SNOW, 6)
    ellipse(500, 856, 96, 58, SNOW_SH)
    ocircle(420, 596, 152, SNOW, 6)                        # belly
    ellipse(492, 652, 74, 62, SNOW_SH)
    ocircle(420, 596, 152, SNOW, 6)
    ellipse(494, 656, 70, 58, SNOW_SH)
    # apron: blue-white stripes, narrower so its corners stay on the belly
    for i, ax in enumerate(range(338, 502, 27)):
        col = C("#2e7fd9") if i % 2 == 0 else WHITE
        rect(ax, 516, ax + 27, 712, col)
    arc(420, 596, 152, 152, 0.35, math.pi - 0.35, 8, INK)
    line(338, 516, 502, 516, 8, INK)
    line(338, 516, 338, 712, 7, INK)
    line(502, 516, 502, 712, 7, INK)
    rect(338, 688, 502, 712, C("#2e7fd9"))                 # apron hem band
    line(338, 712, 502, 712, 7, INK)
    rect(374, 606, 466, 672, WHITE)                        # pocket
    line(374, 606, 466, 606, 6, INK)
    line(374, 672, 466, 672, 6, INK)
    line(374, 606, 374, 672, 6, INK)
    line(466, 606, 466, 672, 6, INK)
    cone(420, 622, C("#9be15d"), 0.5)                      # pocket cone
    # coal buttons: one on the belly edge, two floating in the puddle
    ocircle(420, 492, 13, INK, 3)
    ellipse(268, 926, 17, 10, INK)
    ellipse(566, 908, 15, 9, INK)
    circle(262, 922, 4, WHITE)
    # drips running off the body
    drop(252, 700, 13, C("#7ec8f7"))
    drop(596, 742, 12, C("#7ec8f7"))
    drop(330, 862, 12, C("#7ec8f7"))

    # twig arms: left waves a spare cone, right reaches up with the cone
    line(292, 566, 196, 470, 15, BROWN)
    line(196, 470, 158, 420, 10, BROWN)
    line(196, 470, 232, 416, 10, BROWN)
    cone(172, 372, C("#7ec8f7"), 0.8)
    line(548, 560, 632, 452, 15, BROWN)
    line(632, 452, 606, 402, 10, BROWN)
    line(632, 452, 662, 408, 10, BROWN)

    # ---- head ---------------------------------------------------------
    ocircle(420, 356, 128, SNOW, 6)
    ellipse(478, 404, 58, 48, SNOW_SH)
    ocircle(420, 356, 128, SNOW, 6)
    ellipse(482, 408, 54, 44, SNOW_SH)
    # limp red scarf, tail drooping and dripping
    arc(420, 452, 118, 46, 0.1, math.pi - 0.1, 34, RED)
    arc(420, 452, 118, 46, 0.1, math.pi - 0.1, 34, RED)
    opoly([(492, 458), (552, 466), (546, 600), (530, 576), (516, 604),
           (502, 578), (490, 596)], RED, 5)               # limp fringed tail
    line(498, 516, 548, 522, 8, C("#ffb3c1"))
    line(496, 550, 546, 556, 8, C("#ffb3c1"))
    drop(522, 632, 11, C("#ff8fa3"))
    # worried brows: inner ends raised high, outer ends drooping
    line(334, 322, 390, 294, 11, INK)
    line(506, 322, 450, 294, 11, INK)
    # big eyes glancing up at the gull
    ocircle(368, 348, 27, WHITE, 4)
    ocircle(472, 348, 27, WHITE, 4)
    circle(380, 338, 13, INK)
    circle(484, 338, 13, INK)
    circle(385, 333, 5, WHITE)
    circle(489, 333, 5, WHITE)
    # drooping carrot nose with an orange drip
    opoly([(408, 364), (408, 408), (530, 442)], ORANGE, 4)
    line(452, 388, 446, 410, 6, C("#d96c14"))
    line(486, 402, 482, 420, 6, C("#d96c14"))
    drop(534, 464, 10, ORANGE)
    # brave, thin, too-wide service smile + cheeks
    arc(412, 402, 74, 46, 0.35, math.pi - 0.35, 8, INK)
    circle(318, 410, 20, PINK)
    circle(512, 398, 17, PINK)
    # one blue sweat drop flying off the forehead
    drop(296, 272, 15, C("#38b6e8"))
    circle(291, 278, 5, WHITE)
    # heat squiggles rising beside the head (clear of the cloud)
    for hx in (272, 574):
        pts = [(hx + 13 * math.sin(t / 9.0), 330 - t) for t in range(0, 76, 4)]
        for i in range(len(pts) - 1):
            line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 7, ORANGE)

    # ---- the stolen cone + seagull ------------------------------------
    cone(640, 372, PINK, 0.95)
    # gull body swooping in from the right, beak on the scoop
    oellipse(772, 316, 86, 44, WHITE, 5)
    poly([(700, 330), (640, 366), (706, 356)], WHITE)      # neck to cone
    ocircle(694, 330, 30, WHITE, 5)                        # head
    opoly([(668, 338), (664, 356), (622, 366)], ORANGE, 4)  # beak gripping
    circle(688, 322, 7, INK)
    circle(691, 319, 3, WHITE)
    # raised wing, swept and feathered
    opoly([(736, 300), (762, 232), (822, 176), (864, 168), (848, 224),
           (876, 214), (836, 282), (858, 282), (800, 322)], C("#dfe9f2"), 5)
    line(786, 272, 838, 206, 6, C("#b9cbdd"))
    line(812, 292, 852, 240, 6, C("#b9cbdd"))
    # fanned tail + dangling feet
    opoly([(846, 296), (918, 256), (912, 288), (938, 282), (916, 312),
           (940, 318), (858, 336)], C("#dfe9f2"), 5)
    line(758, 356, 748, 392, 7, ORANGE)
    line(792, 356, 788, 392, 7, ORANGE)
    line(748, 392, 732, 402, 6, ORANGE)
    line(788, 392, 772, 402, 6, ORANGE)

    # ---- bucket of spare snowballs (front left) -----------------------
    ocircle(168, 842, 34, SNOW, 4)
    ocircle(222, 850, 30, SNOW, 4)
    ocircle(196, 818, 32, SNOW, 4)
    opoly([(128, 862), (264, 862), (246, 968), (146, 968)], CORAL, 5)
    rect(128, 862, 264, 890, C("#e05244"))
    arc(196, 862, 68, 54, math.pi, 2 * math.pi, 8, BROWN)
    ocircle(196, 928, 22, CREAM, 4)                        # starfish-ish dot
    # shells + starfish on the sand
    for sx, sy in [(640, 968), (96, 700), (560, 986)]:
        ellipse(sx, sy, 20, 13, PINK)
        line(sx - 12, sy + 6, sx, sy - 10, 4, C("#e87a90"))
        line(sx + 12, sy + 6, sx, sy - 10, 4, C("#e87a90"))
    star = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = 30 if i % 2 == 0 else 13
        star.append((888 + rr * math.cos(a), 962 + rr * math.sin(a)))
    opoly(star, ORANGE, 4)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3] + 2) // 4
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] + buf[i1 + 1] + buf[i1 + 4] + 2) // 4
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] + buf[i1 + 2] + buf[i1 + 5] + 2) // 4
    return out


def write_png(path, px):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    scene()
    px = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), px)


if __name__ == "__main__":
    main()
