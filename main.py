#!/usr/bin/env python3
"""Draw the front page of Thursday 3 December 2026's world news as one image.

The seven stories below were all first reported on Thursday 3 December
2026 (sources: Reuters, BBC, AP, France 24, BNO News). The program draws
them with Pillow only, no network, and always writes the same bytes, so
two runs produce an identical file.
"""

import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (244, 238, 226)      # warm newsprint
INK = (22, 26, 34)           # near-black
NAVY = (13, 32, 54)          # masthead
GOLD = (198, 158, 40)        # masthead rule / date
CARD = (255, 255, 255)
MUTED = (88, 94, 106)
RULE = (198, 190, 170)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured in pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- stories
# (tag, colour, headline, summary) -- every fact first reported 3 Dec 2026.
STORIES = [
    ("WAR IN UKRAINE", (158, 34, 38),
     "Russian strikes kill 25 in Ukraine",
     "Nine die in Kyiv and six at a Kharkiv bus terminal; shrapnel "
     "damages Germany's embassy in Kyiv."),
    ("CHINA", (31, 78, 121),
     "Xi welcomes Kim on state visit",
     "China's leader vows 'firm support' as Kim Jong Un makes his "
     "first state visit to Beijing."),
    ("MIGRATION", (14, 124, 123),
     "Migrant boat toll climbs off Mauritania",
     "More than 100 confirmed dead from a boat carrying about 300 "
     "people that left Senegal."),
    ("TECH", (74, 60, 140),
     "Nvidia chief grilled in Congress",
     "Jensen Huang faces lawmakers over AI chips reaching Chinese firms."),
    ("DEFENCE", (96, 96, 96),
     "Pentagon: China tested a space weapon",
     "US defence officials confirm an October test amid a growing "
     "arms race in orbit."),
    ("INDIA", (217, 108, 31),
     "Modi's parliament bills clear first hurdle",
     "Bills to expand India's parliament pass their first vote in "
     "the Lok Sabha."),
    ("MIDDLE EAST", (46, 125, 50),
     "UN flags possible war crimes in Lebanon",
     "Investigators find reasonable grounds to believe both sides "
     "committed war crimes."),
]


# ---------------------------------------------------------------- icons
def icon_burst(d, x, y, s, c):
    cx, cy = x + s / 2, y + s / 2
    for k in range(8):
        ang = k * 3.14159 / 4
        r1, r2 = s * 0.16, s * 0.48
        d.line([(cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
                (cx + r2 * math.cos(ang), cy + r2 * math.sin(ang))],
               fill=c, width=9)
    d.ellipse([cx - s * 0.16, cy - s * 0.16, cx + s * 0.16, cy + s * 0.16], fill=c)


def icon_flags(d, x, y, s, c):
    d.line([(x + s * 0.2, y + s * 0.1), (x + s * 0.2, y + s * 0.95)], fill=c, width=7)
    d.line([(x + s * 0.8, y + s * 0.1), (x + s * 0.8, y + s * 0.95)], fill=c, width=7)
    d.polygon([(x + s * 0.2, y + s * 0.1), (x + s * 0.55, y + s * 0.25),
               (x + s * 0.2, y + s * 0.4)], fill=c)
    d.polygon([(x + s * 0.8, y + s * 0.1), (x + s * 0.45, y + s * 0.25),
               (x + s * 0.8, y + s * 0.4)], fill=c)


def icon_wave(d, x, y, s, c):
    for k, yy in enumerate((0.35, 0.55, 0.75)):
        d.arc([x, y + s * yy - s * 0.12, x + s, y + s * yy + s * 0.12],
              200, 340, fill=c, width=8)
    d.polygon([(x + s * 0.42, y + s * 0.05), (x + s * 0.5, y + s * 0.3),
               (x + s * 0.58, y + s * 0.05)], fill=c)


def icon_chip(d, x, y, s, c):
    d.rounded_rectangle([x + s * 0.2, y + s * 0.2, x + s * 0.8, y + s * 0.8],
                        8, fill=c)
    d.rectangle([x + s * 0.38, y + s * 0.38, x + s * 0.62, y + s * 0.62],
                fill=PAPER)
    for k in range(3):
        off = s * (0.32 + k * 0.18)
        d.line([(x + off, y + s * 0.08), (x + off, y + s * 0.2)], fill=c, width=6)
        d.line([(x + off, y + s * 0.8), (x + off, y + s * 0.92)], fill=c, width=6)
        d.line([(x + s * 0.08, y + off), (x + s * 0.2, y + off)], fill=c, width=6)
        d.line([(x + s * 0.8, y + off), (x + s * 0.92, y + off)], fill=c, width=6)


def icon_satellite(d, x, y, s, c):
    d.rectangle([x + s * 0.1, y + s * 0.42, x + s * 0.34, y + s * 0.58], fill=c)
    d.rectangle([x + s * 0.66, y + s * 0.42, x + s * 0.9, y + s * 0.58], fill=c)
    d.ellipse([x + s * 0.36, y + s * 0.3, x + s * 0.64, y + s * 0.7], fill=c)
    d.line([(x + s * 0.5, y + s * 0.1), (x + s * 0.5, y + s * 0.3)], fill=c, width=6)
    d.ellipse([x + s * 0.44, y + s * 0.02, x + s * 0.56, y + s * 0.14], fill=c)


def icon_parliament(d, x, y, s, c):
    d.polygon([(x, y + s * 0.3), (x + s / 2, y + s * 0.05),
               (x + s, y + s * 0.3)], fill=c)
    for k in range(4):
        cx = x + s * (0.15 + k * 0.23)
        d.rectangle([cx - s * 0.05, y + s * 0.38, cx + s * 0.05, y + s * 0.82],
                    fill=c)
    d.rectangle([x + s * 0.05, y + s * 0.85, x + s * 0.95, y + s * 0.95], fill=c)


def icon_scales(d, x, y, s, c):
    d.line([(x + s * 0.5, y + s * 0.08), (x + s * 0.5, y + s * 0.88)], fill=c, width=7)
    d.line([(x + s * 0.12, y + s * 0.22), (x + s * 0.88, y + s * 0.22)], fill=c, width=7)
    for cx in (x + s * 0.18, x + s * 0.82):
        d.line([(cx, y + s * 0.22), (cx, y + s * 0.5)], fill=c, width=5)
        d.polygon([(cx - s * 0.16, y + s * 0.5), (cx + s * 0.16, y + s * 0.5),
                   (cx, y + s * 0.72)], outline=c, width=5)
    d.line([(x + s * 0.3, y + s * 0.92), (x + s * 0.7, y + s * 0.92)], fill=c, width=7)


ICONS = [icon_burst, icon_flags, icon_wave, icon_chip,
         icon_satellite, icon_parliament, icon_scales]


# ---------------------------------------------------------------- page
def draw_page():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 148], fill=NAVY)
    d.rectangle([0, 148, W, 152], fill=GOLD)
    d.text((W // 2, 60), "THE WORLD IN ONE DAY", font=font(SERIF_B, 62),
           fill=(250, 246, 236), anchor="mm")
    d.text((W // 2, 118), "THURSDAY  •  3 DECEMBER 2026", font=font(SANS_B, 30),
           fill=GOLD, anchor="mm")

    # --- hero story: Russian strikes on Ukraine -----------------------
    tag, colour, head, body = STORIES[0]
    hx, hy, hw, hh = 28, 168, W - 56, 236
    d.rounded_rectangle([hx, hy, hx + hw, hy + hh], 10, fill=CARD,
                        outline=RULE, width=2)
    d.rounded_rectangle([hx, hy, hx + hw, hy + 34], 10, fill=colour)
    d.rectangle([hx, hy + 20, hx + hw, hy + 34], fill=colour)
    d.text((hx + 18, hy + 17), f"{tag}  •  TOP STORY", font=font(SANS_B, 20),
           fill=(255, 255, 255), anchor="lm")
    ICONS[0](d, hx + 26, hy + 62, 150, colour)
    tx = hx + 210
    d.text((tx, hy + 66), head, font=font(SERIF_B, 40), fill=INK)
    bf = font(SANS, 25)
    y = hy + 122
    for line in wrap(d, body, bf, hw - 240):
        d.text((tx, y), line, font=bf, fill=MUTED)
        y += 33

    # --- grid: the other six stories -----------------------------------
    gx, gy = 28, 420
    cw, ch, gap = (W - 56 - 16) // 2, 172, 16
    grid = STORIES[1:]
    for i, (tag, colour, head, body) in enumerate(grid):
        x = gx + (i % 2) * (cw + gap)
        y = gy + (i // 2) * (ch + gap)
        d.rounded_rectangle([x, y, x + cw, y + ch], 10, fill=CARD,
                            outline=RULE, width=2)
        d.rounded_rectangle([x, y, x + cw, y + 30], 10, fill=colour)
        d.rectangle([x, y + 18, x + cw, y + 30], fill=colour)
        d.text((x + 14, y + 15), tag, font=font(SANS_B, 18),
               fill=(255, 255, 255), anchor="lm")
        ICONS[i + 1](d, x + 16, y + 44, 72, colour)
        tx = x + 128
        hf = font(SERIF_B, 27)
        yy = y + 44
        for line in wrap(d, head, hf, cw - 142)[:2]:
            d.text((tx, yy), line, font=hf, fill=INK)
            yy += 32
        bf = font(SANS, 19)
        yy = y + 122
        for line in wrap(d, body, bf, cw - 28)[:2]:
            d.text((x + 14, yy), line, font=bf, fill=MUTED)
            yy += 25

    # --- footer ----------------------------------------------------------
    d.line([28, 968, W - 28, 968], fill=RULE, width=2)
    d.text((W // 2, 990),
           "7 stories from 3 December 2026  •  Sources: Reuters, BBC, AP, France 24",
           font=font(SANS, 20), fill=MUTED, anchor="mm")
    return img


def main():
    img = draw_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        img.save(os.path.join(out_dir, "entry.png"), format="JPEG", quality=88)
    except OSError:
        pass
    try:
        img.save("entry.png", format="JPEG", quality=88)
    except OSError:
        pass


if __name__ == "__main__":
    main()
