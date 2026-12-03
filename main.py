#!/usr/bin/env python3
"""Render one newspaper-style picture of Thursday 3 December 2026.

Seven stories, each first reported on 3 December 2026 (Reuters, BBC, AP,
France 24, BNO News). Pillow draws everything; there is no network use
and no randomness, so every run writes identical bytes.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
BG = (245, 239, 228)
FG = (23, 27, 36)
BANNER = (12, 33, 56)
GILT = (197, 157, 38)
SHEET = (255, 255, 255)
GREY = (89, 95, 107)
EDGE = (199, 191, 171)

FONTS = {
    "serif": "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "sans_b": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
}


def load(kind, size):
    return ImageFont.truetype(FONTS[kind], size)


def fit(draw, text, fnt, width):
    """Split text into lines that fit inside width pixels."""
    out, current = [], ""
    for word in text.split(" "):
        candidate = (current + " " + word).strip()
        if draw.textlength(candidate, font=fnt) <= width:
            current = candidate
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


# Each item: kicker, accent colour, headline, one-sentence deck.
NEWS = [
    {
        "kicker": "WAR IN UKRAINE",
        "color": (158, 34, 38),
        "title": "Russian strikes kill 25 in Ukraine",
        "deck": "Nine die in Kyiv and six at a Kharkiv bus terminal; "
                "shrapnel damages Germany's embassy in Kyiv.",
    },
    {
        "kicker": "CHINA",
        "color": (31, 78, 121),
        "title": "Xi welcomes Kim on state visit",
        "deck": "China's leader vows 'firm support' as Kim Jong Un makes "
                "his first state visit to Beijing.",
    },
    {
        "kicker": "MIGRATION",
        "color": (14, 124, 123),
        "title": "Migrant boat toll climbs off Mauritania",
        "deck": "More than 100 confirmed dead from a boat carrying about "
                "300 people that left Senegal.",
    },
    {
        "kicker": "TECH",
        "color": (74, 60, 140),
        "title": "Nvidia chief grilled in Congress",
        "deck": "Jensen Huang faces lawmakers over AI chips reaching "
                "Chinese firms.",
    },
    {
        "kicker": "DEFENCE",
        "color": (96, 96, 96),
        "title": "Pentagon: China tested a space weapon",
        "deck": "US defence officials confirm an October test amid a "
                "growing arms race in orbit.",
    },
    {
        "kicker": "INDIA",
        "color": (217, 108, 31),
        "title": "Modi's parliament bills clear first hurdle",
        "deck": "Bills to expand India's parliament pass their first "
                "vote in the Lok Sabha.",
    },
    {
        "kicker": "MIDDLE EAST",
        "color": (46, 125, 50),
        "title": "UN flags possible war crimes in Lebanon",
        "deck": "Investigators find reasonable grounds to believe both "
                "sides committed war crimes.",
    },
]


def burst_icon(d, x, y, s, c):
    cx, cy = x + s * 0.5, y + s * 0.5
    spikes = []
    for k in range(16):
        ang = k * math.pi / 8
        r = s * (0.48 if k % 2 == 0 else 0.18)
        spikes.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(spikes, fill=c)


def flags_icon(d, x, y, s, c):
    for fx in (x + s * 0.18, x + s * 0.62):
        d.line([(fx, y + s * 0.08), (fx, y + s * 0.94)], fill=c, width=7)
    d.polygon([(x + s * 0.18, y + s * 0.08), (x + s * 0.58, y + s * 0.22),
               (x + s * 0.18, y + s * 0.38)], fill=c)
    d.polygon([(x + s * 0.62, y + s * 0.08), (x + s * 0.98, y + s * 0.22),
               (x + s * 0.62, y + s * 0.38)], fill=c)


def waves_icon(d, x, y, s, c):
    for row, yy in enumerate((0.30, 0.52, 0.74)):
        top = y + s * yy
        d.arc([x, top - s * 0.10, x + s, top + s * 0.10], 180, 360,
              fill=c, width=8)
    d.polygon([(x + s * 0.44, y + s * 0.02), (x + s * 0.56, y + s * 0.02),
               (x + s * 0.50, y + s * 0.20)], fill=c)


def chip_icon(d, x, y, s, c):
    d.rounded_rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                        6, fill=c)
    d.rectangle([x + s * 0.40, y + s * 0.40, x + s * 0.60, y + s * 0.60],
                fill=BG)
    for k in range(3):
        p = s * (0.34 + 0.16 * k)
        d.line([(x + p, y + s * 0.06), (x + p, y + s * 0.22)], fill=c, width=6)
        d.line([(x + p, y + s * 0.78), (x + p, y + s * 0.94)], fill=c, width=6)
        d.line([(x + s * 0.06, y + p), (x + s * 0.22, y + p)], fill=c, width=6)
        d.line([(x + s * 0.78, y + p), (x + s * 0.94, y + p)], fill=c, width=6)


def orb_icon(d, x, y, s, c):
    d.rectangle([x + s * 0.06, y + s * 0.40, x + s * 0.32, y + s * 0.60], fill=c)
    d.rectangle([x + s * 0.68, y + s * 0.40, x + s * 0.94, y + s * 0.60], fill=c)
    d.ellipse([x + s * 0.34, y + s * 0.28, x + s * 0.66, y + s * 0.72], fill=c)
    d.line([(x + s * 0.50, y + s * 0.06), (x + s * 0.50, y + s * 0.28)],
           fill=c, width=6)


def dome_icon(d, x, y, s, c):
    d.polygon([(x + s * 0.02, y + s * 0.32), (x + s * 0.50, y + s * 0.06),
               (x + s * 0.98, y + s * 0.32)], fill=c)
    for k in range(4):
        cx = x + s * (0.16 + 0.22 * k)
        d.rectangle([cx - s * 0.05, y + s * 0.40, cx + s * 0.05, y + s * 0.84],
                    fill=c)
    d.rectangle([x + s * 0.04, y + s * 0.86, x + s * 0.96, y + s * 0.94], fill=c)


def balance_icon(d, x, y, s, c):
    d.line([(x + s * 0.50, y + s * 0.06), (x + s * 0.50, y + s * 0.90)],
           fill=c, width=7)
    d.line([(x + s * 0.10, y + s * 0.20), (x + s * 0.90, y + s * 0.20)],
           fill=c, width=7)
    for cx in (x + s * 0.16, x + s * 0.84):
        d.line([(cx, y + s * 0.20), (cx, y + s * 0.48)], fill=c, width=5)
        d.polygon([(cx - s * 0.15, y + s * 0.48), (cx + s * 0.15, y + s * 0.48),
                   (cx, y + s * 0.70)], outline=c, width=5)
    d.line([(x + s * 0.32, y + s * 0.94), (x + s * 0.68, y + s * 0.94)],
           fill=c, width=7)


ICONS = [burst_icon, flags_icon, waves_icon, chip_icon,
         orb_icon, dome_icon, balance_icon]


def banner(d):
    d.rectangle([0, 0, PAGE_W, 140], fill=BANNER)
    d.rectangle([0, 140, PAGE_W, 144], fill=GILT)
    d.text((PAGE_W // 2, 56), "THE WORLD IN ONE DAY",
           font=load("serif", 60), fill=(250, 246, 236), anchor="mm")
    d.text((PAGE_W // 2, 112), "THURSDAY  \u2022  3 DECEMBER 2026",
           font=load("sans_b", 29), fill=GILT, anchor="mm")


def kicker_bar(d, x, y, w, color, label):
    d.rounded_rectangle([x, y, x + w, y + 32], 9, fill=color)
    d.rectangle([x, y + 18, x + w, y + 32], fill=color)
    d.text((x + 16, y + 16), label, font=load("sans_b", 19),
           fill=(255, 255, 255), anchor="lm")


def hero(d, story):
    x, y, w, h = 28, 160, PAGE_W - 56, 238
    d.rounded_rectangle([x, y, x + w, y + h], 10, fill=SHEET,
                        outline=EDGE, width=2)
    kicker_bar(d, x, y, w, story["color"],
               story["kicker"] + "  \u2022  TOP STORY")
    ICONS[0](d, x + 26, y + 60, 144, story["color"])
    tx = x + 208
    d.text((tx, y + 64), story["title"], font=load("serif", 40), fill=FG)
    body = load("sans", 25)
    yy = y + 122
    for line in fit(d, story["deck"], body, w - 238):
        d.text((tx, yy), line, font=body, fill=GREY)
        yy += 33
    d.rectangle([x + 2, y + h - 6, x + w - 2, y + h - 2], fill=story["color"])


def card(d, i, story):
    gap = 14
    cw = (PAGE_W - 56 - gap) // 2
    ch = 170
    x = 28 + (i % 2) * (cw + gap)
    y = 412 + (i // 2) * (ch + gap)
    d.rounded_rectangle([x, y, x + cw, y + ch], 10, fill=SHEET,
                        outline=EDGE, width=2)
    kicker_bar(d, x, y, cw, story["color"], story["kicker"])
    ICONS[i + 1](d, x + 15, y + 46, 68, story["color"])
    tx = x + 122
    head = load("serif", 27)
    yy = y + 44
    for line in fit(d, story["title"], head, cw - 136)[:2]:
        d.text((tx, yy), line, font=head, fill=FG)
        yy += 32
    body = load("sans", 19)
    yy = y + 120
    for line in fit(d, story["deck"], body, cw - 28)[:2]:
        d.text((x + 14, yy), line, font=body, fill=GREY)
        yy += 25
    d.rectangle([x + 2, y + ch - 5, x + cw - 2, y + ch - 2],
                fill=story["color"])


def footer(d):
    d.line([28, 962, PAGE_W - 28, 962], fill=EDGE, width=2)
    d.text((PAGE_W // 2, 986),
           "7 stories from 3 December 2026  \u2022  Sources: Reuters, BBC, AP, France 24",
           font=load("sans", 20), fill=GREY, anchor="mm")


def render():
    pic = Image.new("RGB", (PAGE_W, PAGE_H), BG)
    d = ImageDraw.Draw(pic)
    banner(d)
    hero(d, NEWS[0])
    for i, story in enumerate(NEWS[1:]):
        card(d, i, story)
    footer(d)
    return pic


def main():
    pic = render()
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(target, exist_ok=True)
        pic.save(os.path.join(target, "entry.png"), format="JPEG", quality=88)
    except OSError:
        pass
    try:
        pic.save("entry.png", format="JPEG", quality=88)
    except OSError:
        pass


if __name__ == "__main__":
    main()
