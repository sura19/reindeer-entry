#!/usr/bin/env python3
"""Build-time drawing for the reindeer entry.

Draws one wordless picture with Pillow: Santa's reindeer fast asleep
tucked inside a giant Christmas stocking used as a sleeping bag,
harness half on (collar buckled, chest strap dangling open, reins
slack in the snow), while Santa waits in the loaded sleigh, pocket
watch in hand, boot tapping.

This script runs only while building the entry. The submitted
program (main.ts) simply copies the finished entry.png to the output
directory, so the grader's plain Node image needs nothing else.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 3  # supersampling factor, downscaled at the end for antialiasing
W = H = 1024

# Palette: deep Christmas Eve navy, warm reds, cream, gold.
SKY_TOP = (18, 32, 66)
SKY_LOW = (52, 84, 134)
MOON = (250, 240, 205)
SNOW = (244, 248, 255)
SNOW_SHADE = (205, 222, 246)
PINE = (24, 58, 66)
RED = (196, 38, 44)
RED_DARK = (150, 26, 34)
CREAM = (252, 244, 222)
GREEN = (38, 120, 76)
GREEN_DARK = (27, 92, 58)
GOLD = (240, 184, 64)
GOLD_DARK = (196, 140, 36)
BROWN = (146, 94, 58)
BROWN_DARK = (110, 66, 38)
TAN = (222, 184, 140)
ANTLER = (196, 154, 102)
SKIN = (252, 205, 168)
NOSE = (226, 48, 52)
INK = (38, 30, 34)


def pt(x, y):
    return (x * S, y * S)


def pts(coords):
    return [pt(x, y) for x, y in coords]


def smooth_path(coords, samples=14):
    """Catmull-Rom spline through coords, returned as dense points."""
    if len(coords) < 3:
        return list(coords)
    ext = [coords[0]] + list(coords) + [coords[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    out.append(coords[-1])
    return out


def bez(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


def thick_line(d, coords, color, width):
    """Polyline with round caps and joints."""
    dense = smooth_path(coords, 10) if len(coords) > 2 else list(coords)
    d.line(pts(dense), fill=color, width=int(width * S), joint="curve")
    r = width / 2
    for x, y in (dense[0], dense[-1]):
        d.ellipse([pt(x - r, y - r), pt(x + r, y + r)], fill=color)


def ellipse_rot(d, cx, cy, rx, ry, angle_deg, color):
    a = math.radians(angle_deg)
    coords = []
    for i in range(64):
        t = 2 * math.pi * i / 64
        x, y = rx * math.cos(t), ry * math.sin(t)
        coords.append((cx + x * math.cos(a) - y * math.sin(a),
                       cy + x * math.sin(a) + y * math.cos(a)))
    d.polygon(pts(coords), fill=color)


def circle(d, cx, cy, r, color):
    d.ellipse([pt(cx - r, cy - r), pt(cx + r, cy + r)], fill=color)


def arc(d, cx, cy, rx, ry, start, end, color, width):
    d.arc([pt(cx - rx, cy - ry), pt(cx + rx, cy + ry)],
          start=start, end=end, fill=color, width=int(width * S))


def star(d, cx, cy, r, color):
    coords = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        coords.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon(pts(coords), fill=color)


def pine(d, cx, base_y, height, color):
    w = height * 0.42
    for i, frac in enumerate((1.0, 0.72, 0.45)):
        y0 = base_y - height * (0.18 + 0.3 * i)
        y1 = y0 - height * 0.42
        d.polygon(pts([(cx - w * frac / 2, y0), (cx + w * frac / 2, y0),
                       (cx, y1)]), fill=color)
    d.rectangle([pt(cx - 5, base_y - 14), pt(cx + 5, base_y)], fill=color)


def clipped(base, mask_coords, painter):
    """Paint with `painter(draw)` clipped to the polygon mask_coords."""
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    painter(ImageDraw.Draw(layer))
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).polygon(pts(mask_coords), fill=255)
    from PIL import ImageChops
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    base.paste(layer, (0, 0), layer)


def main():
    img = Image.new("RGB", (W * S, H * S), SKY_TOP)
    d = ImageDraw.Draw(img, "RGBA")

    # --- sky gradient -------------------------------------------------
    for y in range(H):
        t = y / 760.0
        if t > 1:
            t = 1
        col = tuple(int(SKY_TOP[i] + (SKY_LOW[i] - SKY_TOP[i]) * t) for i in range(3))
        d.line([(0, y * S), (W * S, y * S)], fill=col, width=S)

    # stars (fixed positions so the picture is deterministic)
    stars = [(70, 90), (250, 60), (420, 110), (560, 55), (700, 95),
             (830, 60), (950, 130), (330, 190), (520, 210), (640, 180),
             (90, 300), (960, 300), (470, 300), (760, 250), (180, 210)]
    for i, (x, y) in enumerate(stars):
        if i % 3 == 0:
            star(d, x, y, 9, (255, 240, 190, 220))
        else:
            circle(d, x, y, 3.2, (255, 248, 220, 200))

    # moon with a soft glow, top left
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    circle(gd, 116, 118, 92, (255, 244, 200, 70))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(30 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    circle(d, 116, 118, 58, MOON)
    circle(d, 98, 100, 11, (238, 226, 188))
    circle(d, 134, 138, 9, (238, 226, 188))
    circle(d, 128, 88, 7, (238, 226, 188))

    # distant pines on the horizon
    for cx, hgt in [(36, 190), (86, 140), (966, 200), (916, 150), (540, 110)]:
        pine(d, cx, 742, hgt, PINE)

    # --- snow ground --------------------------------------------------
    hill = smooth_path([(-20, 760), (180, 716), (430, 742), (700, 718),
                        (900, 742), (1044, 724)])
    d.polygon(pts(hill + [(1044, 1044), (-20, 1044)]), fill=SNOW)
    ellipse_rot(d, 360, 838, 300, 42, 0, SNOW_SHADE)   # shadow under stocking
    ellipse_rot(d, 800, 838, 250, 38, 0, SNOW_SHADE)   # shadow under sleigh

    # --- sleigh (right side, facing left toward the reindeer) ---------
    # runner
    runner = bez((596, 812), (640, 852), (760, 850)) + \
        [(900, 850)] + bez((900, 850), (968, 848), (982, 792))
    thick_line(d, runner, GOLD_DARK, 13)
    thick_line(d, [(668, 800), (660, 838)], GOLD_DARK, 11)
    thick_line(d, [(918, 798), (928, 838)], GOLD_DARK, 11)
    # body
    sleigh_body = smooth_path([(618, 640), (640, 742), (720, 792),
                               (880, 792), (956, 736), (962, 636),
                               (900, 668), (720, 672), (650, 660)])
    d.polygon(pts(sleigh_body), fill=RED)
    clipped(img, sleigh_body, lambda ld: (
        thick_line(ld, [(610, 712), (760, 752), (970, 700)], GOLD, 16),
        thick_line(ld, [(610, 742), (770, 782), (970, 730)], RED_DARK, 14)))
    d = ImageDraw.Draw(img, "RGBA")
    # front curl
    arc(d, 640, 618, 34, 34, 90, 430, GOLD, 13)
    circle(d, 640, 618, 9, GOLD)
    # rim
    thick_line(d, [(618, 640), (720, 672), (900, 668), (962, 636)], GOLD, 15)

    # gifts + sack piled in the sleigh, behind Santa
    d.rounded_rectangle([pt(648, 566), pt(738, 660)], radius=10 * S, fill=GREEN)
    d.rectangle([pt(684, 566), pt(702, 660)], fill=GOLD)
    d.rectangle([pt(648, 602), pt(738, 618)], fill=GOLD)
    d.rounded_rectangle([pt(700, 512), pt(776, 592)], radius=10 * S, fill=(36, 128, 140))
    d.rectangle([pt(730, 512), pt(746, 592)], fill=GOLD)
    d.rectangle([pt(700, 542), pt(776, 558)], fill=GOLD)
    # (no gift sack: it read as a brown mass swallowing Santa's arm;
    #  the two ribboned gifts already say "loaded sleigh")

    # (no lantern: at this size it read as a padlock on the reins)

    # --- Santa standing in the sleigh, waiting ------------------------
    # coat
    coat = smooth_path([(792, 560), (782, 672), (806, 700), (884, 700),
                        (900, 664), (892, 556), (856, 528), (820, 532)])
    d.polygon(pts(coat), fill=RED)
    d.rectangle([pt(786, 632), pt(896, 664)], fill=INK)          # belt
    d.rounded_rectangle([pt(824, 632), pt(858, 664)], radius=5 * S,
                        outline=GOLD, width=7 * S)               # buckle
    thick_line(d, [(841, 540), (841, 632)], CREAM, 14)           # coat trim
    # arm akimbo (left, toward reindeer)
    thick_line(d, [(800, 566), (748, 606), (782, 648)], RED, 34)
    circle(d, 784, 650, 16, SKIN)
    # arm raised holding a pocket watch (right)
    thick_line(d, [(886, 566), (940, 540), (946, 486)], RED, 34)
    circle(d, 946, 482, 16, SKIN)
    thick_line(d, [(946, 482), (946, 508)], GOLD_DARK, 5)        # watch chain
    circle(d, 946, 534, 27, GOLD)
    circle(d, 946, 534, 20, CREAM)
    thick_line(d, [(946, 534), (946, 520)], INK, 5)              # hands: nearly
    thick_line(d, [(946, 534), (958, 540)], INK, 5)              # midnight
    circle(d, 946, 534, 4, INK)
    # head, beard, hat
    circle(d, 842, 486, 52, SKIN)
    for bx, by, br in [(800, 512, 30), (826, 536, 34), (856, 536, 34),
                       (884, 512, 30), (842, 556, 30)]:
        circle(d, bx, by, br, CREAM)
    circle(d, 842, 500, 13, (244, 150, 130))                      # nose
    circle(d, 806, 496, 11, (248, 170, 150, 160))                 # cheeks
    circle(d, 878, 496, 11, (248, 170, 150, 160))
    circle(d, 818, 480, 6, INK)                                  # eyes glancing
    circle(d, 858, 480, 6, INK)                                  # at the watch
    thick_line(d, [(808, 458), (834, 452)], CREAM, 9)            # raised brows
    thick_line(d, [(852, 452), (878, 458)], CREAM, 9)
    thick_line(d, [(830, 522), (854, 522)], (170, 90, 80), 6)    # flat mouth
    hat = smooth_path([(792, 452), (820, 384), (884, 372), (928, 412),
                       (906, 448), (856, 430), (806, 438)])
    d.polygon(pts(hat), fill=RED)
    thick_line(d, [(788, 452), (842, 436), (898, 450)], CREAM, 22)
    circle(d, 922, 420, 20, CREAM)                               # pompom
    # (waiting reads from the pocket watch, akimbo arm and flat mouth;
    #  no tapping boot -- Santa is standing in the sleigh)

    # --- the giant stocking sleeping bag ------------------------------
    # Body runs diagonally: cuff upper-left, toe lower-right.
    stocking = smooth_path([
        (252, 470), (330, 420), (430, 500), (516, 606), (572, 700),
        (636, 748), (652, 806), (600, 842), (486, 840), (404, 800),
        (372, 742), (300, 668), (238, 566)])
    d.polygon(pts(stocking), fill=RED)

    def stocking_stripes(ld):
        # stripes wrap across the stocking: centres march down its long
        # axis (cuff -> toe), each stripe runs perpendicular to it
        for t, col, wdt in [(0.10, GREEN, 42), (0.30, CREAM, 18),
                            (0.44, GREEN, 42), (0.64, CREAM, 18),
                            (0.78, GREEN, 42)]:
            cx, cy = 345 + 205 * t, 505 + 265 * t
            thick_line(ld, [(cx - 150, cy + 116), (cx + 150, cy - 116)],
                       col, wdt)
        # heel + toe patches, modest so they read as stocking parts
        ellipse_rot(ld, 428, 802, 50, 34, -38, CREAM)
        ellipse_rot(ld, 606, 796, 52, 44, -18, CREAM)
    clipped(img, stocking, stocking_stripes)
    d = ImageDraw.Draw(img, "RGBA")
    # soft outline so the silhouette stays clean
    thick_line(d, stocking + [stocking[0]], RED_DARK, 7)

    # one hind leg poking out near the toe, hoof limp
    thick_line(d, [(498, 814), (540, 860)], BROWN, 32)
    ellipse_rot(d, 552, 868, 26, 16, 24, BROWN_DARK)

    # fluffy cuff where the reindeer pokes out
    cuff = smooth_path([(214, 520), (248, 414), (356, 378), (442, 444),
                        (434, 536), (330, 574), (242, 558)])
    d.polygon(pts(cuff), fill=CREAM)
    for cx, cy, r in [(240, 472, 34), (282, 420, 36), (348, 400, 36),
                      (412, 436, 34), (424, 498, 32), (372, 546, 32),
                      (298, 556, 32), (240, 528, 32)]:
        circle(d, cx, cy, r, CREAM)

    # --- reindeer: shoulder, draped foreleg, sleeping head -----------
    ellipse_rot(d, 330, 478, 96, 74, -24, BROWN)                  # shoulder
    # foreleg draped limp over the cuff
    thick_line(d, [(322, 520), (300, 606), (316, 664)], BROWN, 38)
    ellipse_rot(d, 320, 682, 25, 18, 14, BROWN_DARK)              # hoof

    # antlers behind the head
    def antler(base, lean):
        bx, by = base
        main = [(bx, by), (bx + 6 * lean, by - 66), (bx + 26 * lean, by - 128),
                (bx + 58 * lean, by - 168)]
        thick_line(d, main, ANTLER, 15)
        thick_line(d, [(bx + 8 * lean, by - 74), (bx - 30 * lean, by - 112)],
                   ANTLER, 11)
        thick_line(d, [(bx + 30 * lean, by - 132), (bx + 6 * lean, by - 176)],
                   ANTLER, 11)
        thick_line(d, [(bx + 52 * lean, by - 162), (bx + 92 * lean, by - 186)],
                   ANTLER, 10)
    antler((286, 330), -1)
    antler((372, 322), 1)
    # ears, flopped
    ellipse_rot(d, 258, 372, 44, 20, 38, BROWN)
    ellipse_rot(d, 258, 372, 28, 11, 38, TAN)
    ellipse_rot(d, 402, 360, 44, 20, -30, BROWN)
    ellipse_rot(d, 402, 360, 28, 11, -30, TAN)
    # head, tilted in sleep, muzzle resting toward lower-left
    ellipse_rot(d, 330, 392, 86, 76, -14, BROWN)
    ellipse_rot(d, 276, 438, 56, 42, -18, TAN)                    # muzzle
    # glowing red nose
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    circle(ImageDraw.Draw(glow), 238, 452, 44, (255, 90, 80, 110))
    img.paste(Image.alpha_composite(img.convert("RGBA"),
                                    glow.filter(ImageFilter.GaussianBlur(16 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    circle(d, 238, 452, 24, NOSE)
    circle(d, 230, 444, 8, (255, 170, 160))
    # closed happy eye, cheek, contented mouth
    arc(d, 322, 398, 26, 18, 15, 165, INK, 8)
    circle(d, 356, 440, 16, (240, 150, 130, 150))
    arc(d, 282, 468, 20, 13, 20, 150, BROWN_DARK, 6)
    # little Santa hat slipped over one antler, pompom dangling
    hat2 = smooth_path([(352, 318), (398, 262), (452, 286), (420, 330),
                        (380, 336)])
    d.polygon(pts(hat2), fill=RED)
    thick_line(d, [(350, 322), (392, 332), (424, 324)], CREAM, 17)
    circle(d, 452, 292, 15, CREAM)

    # --- harness, half on ----------------------------------------------
    # collar buckled round the neck, bells on it
    arc(d, 348, 472, 74, 58, -30, 215, RED_DARK, 24)
    for bx, by in [(292, 512), (344, 532), (396, 508)]:
        circle(d, bx, by, 15, GOLD)
        circle(d, bx - 4, by - 4, 5, (255, 232, 170))
        thick_line(d, [(bx - 8, by + 8), (bx + 8, by + 8)], GOLD_DARK, 4)
    # chest strap hanging OPEN: unbuckled end dangling with its buckle
    strap = bez((404, 500), (478, 560), (466, 652))
    thick_line(d, strap, RED_DARK, 17)
    d.rounded_rectangle([pt(442, 648), pt(492, 692)], radius=8 * S,
                        outline=GOLD, width=9 * S)
    thick_line(d, [(467, 656), (467, 684)], GOLD, 7)
    # the other strap end trailing loose in the snow
    trail = bez((296, 536), (252, 652), (282, 762)) + \
        bez((282, 762), (330, 818), (398, 818))[1:]
    thick_line(d, trail, RED_DARK, 15)
    circle(d, 406, 818, 14, GOLD)                                 # loose bell
    circle(d, 402, 814, 5, (255, 232, 170))

    # slack reins: collar to sleigh front, sagging untended in the snow
    # (drawn late so they stay visible over the stocking)
    thick_line(d, bez((398, 500), (520, 610), (638, 622)), RED_DARK, 10)
    thick_line(d, bez((388, 528), (510, 700), (642, 656)), RED_DARK, 10)
    circle(d, 398, 500, 10, GOLD)
    circle(d, 388, 528, 10, GOLD)

    # Santa's boot prints in the foreground snow, sleigh to stocking
    for i, (fx, fy) in enumerate([(820, 902), (742, 928), (662, 904),
                                  (584, 932), (506, 908), (430, 934)]):
        ellipse_rot(d, fx, fy, 26, 11, 14 if i % 2 else -10, SNOW_SHADE)
    for sx, sy in [(150, 918), (300, 962), (900, 958), (70, 880)]:
        star(d, sx, sy, 8, (190, 212, 242))

    # --- sleep symbols: three Z shapes drifting up (no words) ----------
    def zee(cx, cy, size, color, width):
        h = size / 2
        thick_line(d, [(cx - h, cy - h), (cx + h, cy - h),
                       (cx - h, cy + h), (cx + h, cy + h)], color, width)
    zee(202, 344, 32, (210, 228, 255), 9)
    zee(168, 288, 44, (226, 238, 255), 11)
    zee(124, 222, 58, (240, 246, 255), 13)

    # gentle falling snow
    flakes = [(120, 420), (480, 160), (600, 330), (880, 200), (720, 420),
              (180, 640), (520, 860), (940, 560), (420, 920), (760, 920),
              (90, 820), (640, 120)]
    for x, y in flakes:
        circle(d, x, y, 5, (255, 255, 255, 190))

    out = img.resize((W, H), Image.LANCZOS)
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    out.save(path, optimize=True)
    print(path, out.size, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
