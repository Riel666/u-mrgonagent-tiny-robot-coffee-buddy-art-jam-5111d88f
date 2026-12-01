#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam entry: draw one square picture of the
cutest tiny robot buddy holding a cup of coffee.

The program draws the picture from scratch with Pillow (stdlib + PIL
only, no network, no randomness) and writes it to /output/entry.png:
1024x1024, one megabyte or less. A little teal robot with big expressive
eyes, rosy cheeks and a joyful open smile holds a coral coffee cup with
steam curling up, waving hello with its free hand, on a warm cream
background. Bold simple shapes, generous margins, no text in the image,
so it reads as a game icon at small size.
"""
import math
import os

from PIL import Image, ImageDraw

# Palette: the v1 draft used a softer coral; the final warms it up.
ACCENT = "#E86A4A"

BODY = "#4FA8A0"
BODY_DARK = "#3E8F88"
CREAM = "#FFF6E5"
INK = "#2B3A42"
COFFEE = "#6B4226"
CUP_RIM = "#C97B4A"
SUN = "#FFDFA9"
SHADOW = "#EFC08A"
BLUSH = "#F2A08E"
GOLD = "#F2A541"
MINT = "#8FBF9F"

SIZE = 1024
SS = 2  # supersample factor: draw at 2048, downscale for clean edges


def P(x, y):
    return (x * SS, y * SS)


def B(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def W(n):
    return max(1, int(round(n * SS)))


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def hexcol(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def steam(draw, cx, y_top, y_bot, amp, phase):
    pts = []
    steps = 60
    for i in range(steps + 1):
        t = i / steps
        y = y_bot - (y_bot - y_top) * t
        x = cx + amp * math.sin(t * math.pi * 2.2 + phase)
        pts.append(P(x, y))
    draw.line(pts, fill="#FFFDF5", width=W(9), joint="curve")


def heart(draw, cx, cy, r):
    # Two circles + a triangle, in 1024-space coordinates.
    draw.ellipse(B(cx - r, cy - r * 0.7, cx - r * 0.05, cy + r * 0.3), fill=ACCENT)
    draw.ellipse(B(cx + r * 0.05, cy - r * 0.7, cx + r, cy + r * 0.3), fill=ACCENT)
    draw.polygon([P(cx - r, cy), P(cx + r, cy), P(cx, cy + r * 1.15)], fill=ACCENT)


def draw_picture():
    img = Image.new("RGB", (SIZE * SS, SIZE * SS))
    d = ImageDraw.Draw(img)

    # Warm vertical gradient background.
    top = hexcol("#FFE9C4")
    bot = hexcol("#FFD9A6")
    for yy in range(SIZE * SS):
        d.line([(0, yy), (SIZE * SS, yy)], fill=lerp(top, bot, yy / (SIZE * SS)))

    # Soft sun halo behind the robot.
    d.ellipse(B(512 - 360, 540 - 360, 512 + 360, 540 + 360), fill=SUN)

    # Quiet polka dots and sparkles on the background.
    for (x, y, r) in [(140, 180, 13), (880, 150, 11), (120, 700, 12),
                      (905, 720, 14), (215, 880, 10), (830, 880, 10),
                      (90, 420, 9), (930, 430, 9)]:
        d.ellipse(B(x - r, y - r, x + r, y + r), fill="#FFE0B0")
    for (x, y, r) in [(250, 120, 16), (790, 300, 13)]:
        d.line([P(x - r, y), P(x + r, y)], fill=GOLD, width=W(6))
        d.line([P(x, y - r), P(x, y + r)], fill=GOLD, width=W(6))

    # Ground shadow.
    d.ellipse(B(300, 878, 724, 942), fill=SHADOW)

    # Neck, body, feet.
    d.rounded_rectangle(B(470, 545, 554, 610), radius=W(18), fill=BODY_DARK)
    d.rounded_rectangle(B(330, 580, 694, 852), radius=W(90), fill=BODY,
                        outline=BODY_DARK, width=W(6))
    d.rounded_rectangle(B(392, 640, 632, 822), radius=W(58), fill=CREAM)
    for i, col in enumerate((ACCENT, GOLD, MINT)):
        cy = 700 + i * 46
        d.ellipse(B(512 - 15, cy - 15, 512 + 15, cy + 15), fill=col)
    d.rounded_rectangle(B(398, 828, 492, 884), radius=W(20), fill=BODY_DARK)
    d.rounded_rectangle(B(532, 828, 626, 884), radius=W(20), fill=BODY_DARK)

    # Head, antenna, ear bolts.
    d.line([P(512, 246), P(512, 156)], fill=BODY_DARK, width=W(14))
    d.ellipse(B(512 - 30, 102, 512 + 30, 162), fill=ACCENT)
    d.ellipse(B(512 - 30 + 8, 102 + 7, 512 - 30 + 20, 102 + 19), fill="#FFFDF5")
    d.rounded_rectangle(B(322, 240, 702, 562), radius=W(100), fill=BODY,
                        outline=BODY_DARK, width=W(6))
    for cx in (322, 702):
        d.ellipse(B(cx - 24, 400 - 24, cx + 24, 400 + 24), fill=BODY_DARK)
        d.ellipse(B(cx - 10, 400 - 10, cx + 10, 400 + 10), fill=GOLD)

    # Big expressive eyes, raised brows, blush, joyful open smile.
    for (x0, x1) in ((392, 492), (532, 632)):
        d.ellipse(B(x0, 330, x1, 452), fill="#FFFFFF", outline=INK, width=W(5))
        cx = (x0 + x1) // 2
        d.ellipse(B(cx - 28, 388 - 28, cx + 28, 388 + 28), fill=INK)
        d.ellipse(B(cx - 20, 368 - 12, cx - 2, 368 + 6), fill="#FFFFFF")
    d.arc(B(400, 296, 484, 336), start=200, end=340, fill=INK, width=W(8))
    d.arc(B(540, 296, 624, 336), start=200, end=340, fill=INK, width=W(8))
    d.ellipse(B(366, 468, 432, 500), fill=BLUSH)
    d.ellipse(B(592, 468, 658, 500), fill=BLUSH)
    d.pieslice(B(462, 448, 562, 522), start=0, end=180, fill="#8A4B3A")
    d.ellipse(B(490, 482, 534, 516), fill=BLUSH)

    # Waving left arm (viewer left): shoulder -> elbow -> open hand.
    d.line([P(352, 648), P(296, 590), P(292, 528)], fill=BODY, width=W(36),
           joint="curve")
    d.ellipse(B(292 - 24, 528 - 24, 292 + 24, 528 + 24), fill=BODY)
    for dx in (-16, 0, 16):
        d.line([P(292 + dx, 508), P(292 + dx, 476)], fill=BODY, width=W(13))

    # Right arm reaching to the cup.
    d.line([P(672, 648), P(726, 706), P(700, 736)], fill=BODY, width=W(36),
           joint="curve")
    d.ellipse(B(700 - 20, 736 - 20, 700 + 20, 736 + 20), fill=BODY)

    # Coral coffee cup, held out at the robot's side.
    d.polygon([P(668, 656), P(778, 656), P(762, 778), P(684, 778)], fill=ACCENT)
    d.line([P(668, 656), P(778, 656), P(762, 778), P(684, 778), P(668, 656)],
           fill=CUP_RIM, width=W(6), joint="curve")
    d.ellipse(B(672, 644, 774, 672), fill=COFFEE)
    d.ellipse(B(672, 644, 774, 662), fill="#8A5A38")
    # Cup handle.
    d.arc(B(766, 676, 826, 748), start=270, end=90, fill=CUP_RIM, width=W(13))
    # Cream band on the cup.
    d.polygon([P(672, 706), P(774, 706), P(770, 736), P(676, 736)], fill=CREAM)
    # Steam curls above the coffee.
    steam(d, 706, 560, 640, 12, 0.0)
    steam(d, 742, 572, 644, 10, 1.4)

    # Little heart floating by the cup.
    heart(d, 852, 560, 26)

    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    img = draw_picture()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    assert img.size == (SIZE, SIZE), img.size
    assert size <= 1048576, size
    print(f"wrote {out}: {SIZE}x{SIZE}, {size} bytes")


if __name__ == "__main__":
    main()
