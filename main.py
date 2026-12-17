#!/usr/bin/env python3
"""NIGHTWATCH patch: retro-futuristic mission patch for an autonomous
night-shift AI operator. Pure procedural PIL drawing, deterministic,
no external assets or fonts (lettering is a hand-built 5x7 stencil grid,
so it renders identically in any sandbox). Writes /output/entry.png
when /output exists, else ./entry.png (or argv[1])."""
import math
import os
import sys

from PIL import Image, ImageDraw

S = 2                      # supersample factor
W = H = 1024
NAVY = (10, 26, 48)
DEEP = (6, 17, 34)
SKY = (16, 42, 74)
CREAM = (244, 231, 199)
ORANGE = (238, 108, 44)
AMBER = (247, 178, 62)
TEAL = (64, 196, 190)
RED = (205, 52, 44)

# 5x7 stencil letterforms, rows top->bottom, '#' = filled cell.
GLYPH = {
    "A": ".###./#...#/#...#/#####/#...#/#...#/#...#",
    "B": "####./#...#/#...#/####./#...#/#...#/####.",
    "C": ".####/#..../#..../#..../#..../#..../.####",
    "D": "####./#...#/#...#/#...#/#...#/#...#/####.",
    "E": "#####/#..../#..../####./#..../#..../#####",
    "F": "#####/#..../#..../####./#..../#..../#....",
    "G": ".####/#..../#..../#.###/#...#/#...#/.###.",
    "H": "#...#/#...#/#...#/#####/#...#/#...#/#...#",
    "I": "#####/..#../..#../..#../..#../..#../#####",
    "J": "..###/...#./...#./...#./...#./#..#./.##..",
    "K": "#...#/#..#./#.#../##.../#.#../#..#./#...#",
    "L": "#..../#..../#..../#..../#..../#..../#####",
    "M": "#...#/##.##/#.#.#/#.#.#/#...#/#...#/#...#",
    "N": "#...#/##..#/#.#.#/#..##/#...#/#...#/#...#",
    "O": ".###./#...#/#...#/#...#/#...#/#...#/.###.",
    "P": "####./#...#/#...#/####./#..../#..../#....",
    "Q": ".###./#...#/#...#/#...#/#.#.#/#..#./.##.#",
    "R": "####./#...#/#...#/####./#.#../#..#./#...#",
    "S": ".####/#..../#..../.###./....#/....#/####.",
    "T": "#####/..#../..#../..#../..#../..#../..#..",
    "U": "#...#/#...#/#...#/#...#/#...#/#...#/.###.",
    "V": "#...#/#...#/#...#/#...#/#...#/.#.#./..#..",
    "W": "#...#/#...#/#...#/#.#.#/#.#.#/##.##/#...#",
    "X": "#...#/.#.#./..#../..#../..#../.#.#./#...#",
    "Y": "#...#/#...#/.#.#./..#../..#../..#../..#..",
    "Z": "#####/....#/...#./..#../.#.../#..../#####",
    "0": ".###./#..##/#.#.#/##..#/#...#/#...#/.###.",
    "1": "..#../.##../..#../..#../..#../..#../#####",
    "2": ".###./#...#/....#/...#./..#../.#.../#####",
    "3": "#####/...#./..#../...#./....#/#...#/.###.",
    "4": "...#./..##./.#.#./#..#/#####/...#./...#.",
    "5": "#####/#..../####./....#/....#/#...#/.###.",
    "6": "..#../.#.../#..../####./#...#/#...#/.###.",
    "7": "#####/....#/...#./..#../..#../..#../..#..",
    "8": ".###./#...#/#...#/.###./#...#/#...#/.###.",
    "9": ".###./#...#/#...#/.####/....#/...#./..#..",
    ":": "...../..#../..#../...../..#../..#../.....",
    "-": "...../...../...../#####/...../...../.....",
    ".": "...../...../...../...../...../.##../.##..",
    " ": "...../...../...../...../...../...../.....",
}


def text_size(text, cell, tracking=None):
    tracking = cell if tracking is None else tracking
    return len(text) * (5 * cell + tracking) - tracking, 7 * cell


def draw_text(d, cx, cy, text, cell, fill, tracking=None):
    tracking = cell if tracking is None else tracking
    w, h = text_size(text, cell, tracking)
    x = cx - w / 2
    y = cy - h / 2
    for ch in text:
        rows = GLYPH[ch].split("/")
        for r, row in enumerate(rows):
            for c, px in enumerate(row):
                if px == "#":
                    d.rectangle([x + c * cell, y + r * cell,
                                 x + (c + 1) * cell - 1, y + (r + 1) * cell - 1],
                                fill=fill)
        x += 5 * cell + tracking
    return w, h


def star(d, cx, cy, r, fill, points=4):
    pts = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts, fill=fill)


def build():
    img = Image.new("RGB", (W * S, H * S), DEEP)
    d = ImageDraw.Draw(img, "RGBA")

    def sc(v):
        return v * S

    def box(x0, y0, x1, y1):
        return [sc(x0), sc(y0), sc(x1), sc(y1)]

    # --- card ground: halftone dot field fading to the corners ---
    for gy in range(28, H, 46):
        for gx in range(28, W, 46):
            dist = math.hypot(gx - 512, gy - 512)
            if dist > 455:
                r = 3.2 if dist < 620 else 2.2
                d.ellipse(box(gx - r, gy - r, gx + r, gy + r), fill=(38, 74, 110))

    cx = cy = 512
    # --- patch rings ---
    d.ellipse(box(cx - 452, cy - 452, cx + 452, cy + 452), fill=CREAM)
    d.ellipse(box(cx - 430, cy - 430, cx + 430, cy + 430), fill=ORANGE)
    d.ellipse(box(cx - 404, cy - 404, cx + 404, cy + 404), fill=SKY)
    # stitch dashes on the cream ring
    for i in range(72):
        a = i * math.tau / 72
        x, y = cx + 441 * math.cos(a), cy + 441 * math.sin(a)
        d.ellipse(box(x - 4, y - 4, x + 4, y + 4), fill=NAVY)

    # clip helper: draw sky detail, then mask to inner circle
    sky = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky)
    # retro horizon bands low in the sky
    for i, col in enumerate([(24, 62, 102), (20, 54, 92), (17, 46, 82)]):
        y0 = 690 + i * 52
        sd.rectangle(box(90, y0, 934, y0 + 26), fill=col + (255,))
    # stars
    stars = [(210, 250, 15), (300, 175, 11), (700, 165, 13), (815, 300, 16),
             (175, 420, 11), (855, 470, 12), (255, 585, 10), (770, 600, 10),
             (620, 235, 9), (405, 205, 9), (150, 320, 8), (880, 385, 8)]
    for x, y, r in stars:
        star(sd, sc(x), sc(y), sc(r), CREAM + (255,))
    for x, y in [(350, 300), (660, 330), (230, 505), (800, 540), (470, 160),
                 (585, 150), (320, 660), (705, 665)]:
        sd.ellipse(box(x - 4, y - 4, x + 4, y + 4), fill=AMBER + (255,))
    # crescent moon, upper right
    sd.ellipse(box(696, 214, 846, 364), fill=AMBER + (255,))
    sd.ellipse(box(750, 192, 886, 328), fill=SKY + (255,))
    # small ringed planet, upper left
    sd.ellipse(box(196, 300, 272, 376), fill=TEAL + (255,))
    sd.arc(box(160, 322, 308, 356), 15, 165, fill=CREAM + (255,), width=sc(9))
    sd.arc(box(160, 322, 308, 356), 195, 345, fill=CREAM + (255,), width=sc(9))
    mask = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(mask).ellipse(box(cx - 404, cy - 404, cx + 404, cy + 404), fill=255)
    img.paste(Image.alpha_composite(img.convert("RGBA"), sky).convert("RGB"),
              (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")

    # --- orbit swoosh behind the operator ---
    d.arc(box(222, 300, 802, 620), 18, 168, fill=AMBER, width=sc(13))
    d.arc(box(222, 300, 802, 620), 198, 348, fill=AMBER, width=sc(13))
    star(d, sc(800), sc(452), sc(24), ORANGE)

    # --- operator: helmet dome ---
    d.ellipse(box(372, 268, 652, 548), fill=CREAM)          # dome shell
    d.ellipse(box(398, 294, 626, 522), fill=NAVY)           # visor glass
    # face: two amber eyes + small grille mouth on the visor
    d.rounded_rectangle(box(448, 392, 496, 428), radius=sc(16), fill=AMBER)
    d.rounded_rectangle(box(528, 392, 576, 428), radius=sc(16), fill=AMBER)
    for i in range(4):
        x = 478 + i * 24
        d.rounded_rectangle(box(x, 462, x + 12, 486), radius=sc(5), fill=TEAL)
    # visor sheen
    d.polygon([(sc(430), sc(330)), (sc(505), sc(312)), (sc(448), sc(430)),
               (sc(408), sc(430))], fill=(120, 190, 220, 90))
    # ear caps + antenna with beacon
    d.rounded_rectangle(box(348, 400, 392, 478), radius=sc(18), fill=ORANGE)
    d.rounded_rectangle(box(632, 400, 676, 478), radius=sc(18), fill=ORANGE)
    d.line([sc(512), sc(272), sc(512), sc(246)], fill=CREAM, width=sc(12))
    d.ellipse(box(490, 206, 534, 250), fill=RED)
    d.ellipse(box(501, 215, 517, 231), fill=CREAM)

    # --- suit torso ---
    d.polygon([(sc(392), sc(540)), (sc(632), sc(540)), (sc(688), sc(762)),
               (sc(336), sc(762))], fill=ORANGE)
    d.polygon([(sc(392), sc(540)), (sc(632), sc(540)), (sc(652), sc(620)),
               (sc(372), sc(620))], fill=(214, 88, 34))
    # collar ring
    d.rounded_rectangle(box(442, 522, 582, 566), radius=sc(20), fill=CREAM)
    # chest console panel: dial, buttons, gauge bars
    d.rounded_rectangle(box(432, 592, 592, 726), radius=sc(24), fill=NAVY)
    d.ellipse(box(456, 616, 524, 684), fill=CREAM)
    d.ellipse(box(468, 628, 512, 672), fill=SKY)
    d.line([sc(490), sc(650), sc(490), sc(634)], fill=AMBER, width=sc(7))
    d.line([sc(490), sc(650), sc(504), sc(658)], fill=AMBER, width=sc(7))
    for i, col in enumerate([RED, AMBER, TEAL]):
        x = 536 + (i % 2) * 32
        y = 616 + (i // 2) * 40
        d.ellipse(box(x, y, x + 26, y + 26), fill=col)
    for i, wd in enumerate([34, 22, 44]):
        x = 456 + i * 44
        d.rounded_rectangle(box(x, 694, x + wd, 708), radius=sc(6), fill=TEAL)
    # arms down to the desk
    d.line([sc(380), sc(580), sc(300), sc(724)], fill=CREAM, width=sc(52))
    d.line([sc(644), sc(580), sc(724), sc(724)], fill=CREAM, width=sc(52))
    d.ellipse(box(268, 700, 332, 764), fill=NAVY)
    d.ellipse(box(692, 700, 756, 764), fill=NAVY)

    # --- control desk across the lower patch ---
    d.rounded_rectangle(box(212, 742, 812, 836), radius=sc(28), fill=NAVY)
    d.rounded_rectangle(box(212, 742, 812, 776), radius=sc(16), fill=TEAL)
    # desk screens
    d.rounded_rectangle(box(248, 786, 372, 822), radius=sc(10), fill=SKY)
    for i, hgt in enumerate([14, 24, 10, 28, 18]):
        x = 262 + i * 22
        d.rectangle(box(x, 818 - hgt, x + 13, 818), fill=TEAL)
    d.rounded_rectangle(box(652, 786, 776, 822), radius=sc(10), fill=SKY)
    star(d, sc(714), sc(804), sc(15), AMBER)
    # centre clock readout on the desk
    draw_text(d, sc(512), sc(804), "03:00", sc(4.6), AMBER, tracking=sc(5))

    # --- ribbons: title top, role bottom ---
    # top ribbon
    d.polygon([(sc(196), sc(96)), (sc(828), sc(96)), (sc(864), sc(150)),
               (sc(828), sc(204)), (sc(196), sc(204)), (sc(160), sc(150))],
              fill=ORANGE)
    d.polygon([(sc(196), sc(96)), (sc(828), sc(96)), (sc(864), sc(150)),
               (sc(828), sc(204)), (sc(196), sc(204)), (sc(160), sc(150))],
              outline=CREAM, width=sc(7))
    draw_text(d, sc(512), sc(150), "NIGHT SHIFT", sc(9), NAVY, tracking=sc(9))
    # bottom ribbon
    d.polygon([(sc(256), sc(836)), (sc(768), sc(836)), (sc(802), sc(888)),
               (sc(768), sc(940)), (sc(256), sc(940)), (sc(222), sc(888))],
              fill=CREAM)
    d.polygon([(sc(256), sc(836)), (sc(768), sc(836)), (sc(802), sc(888)),
               (sc(768), sc(940)), (sc(256), sc(940)), (sc(222), sc(888))],
              outline=ORANGE, width=sc(7))
    draw_text(d, sc(512), sc(888), "OPERATOR", sc(9.5), NAVY, tracking=sc(10))
    # flanking stars on the bottom ribbon
    star(d, sc(243), sc(888), sc(13), ORANGE)
    star(d, sc(781), sc(888), sc(13), ORANGE)

    return img.resize((W, H), Image.LANCZOS)


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output"):
        out = "/output/entry.png"
    else:
        out = "entry.png"
    build().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
