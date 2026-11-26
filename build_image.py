#!/usr/bin/env python3
"""Render the 25 November 2026 world-news front page as a 1024x1024 PNG.

Drawn with Pillow primitives and the DejaVu fonts shipped with the system,
so the output is fully deterministic: same input, same bytes, every run.
Run:  python3 build_image.py [out.png]
"""

import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024


def _find_font(bold):
    """Locate a DejaVu font across OS font dirs; fail loudly if absent."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for cand in (
        f"/usr/share/fonts/truetype/dejavu/{name}",
        f"/usr/share/fonts/dejavu/{name}",
        f"/usr/local/share/fonts/{name}",
        f"/opt/homebrew/share/fonts/{name}",
        f"/System/Library/Fonts/Supplemental/{name}",
        f"C:/Windows/Fonts/{name}",
    ):
        if Path(cand).is_file():
            return cand
    raise RuntimeError(f"DejaVu font not found: {name}")


BOLD = _find_font(True)
REG = _find_font(False)

PAPER = (247, 243, 234)      # warm newsprint
INK = (16, 28, 46)           # near-black navy
NAVY = (16, 35, 63)          # masthead band
RED = (178, 34, 34)          # accent / hero bar
GOLD = (197, 146, 44)
CARD = (255, 255, 255)
LINE = (203, 196, 182)
MUTED = (84, 92, 104)
TEAL = (15, 110, 110)
GREEN = (34, 120, 60)
ORANGE = (196, 90, 20)
PURPLE = (96, 62, 140)
BROWN = (120, 60, 20)


@lru_cache(maxsize=None)
def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def tag(draw, x, y, label, color):
    f = font(BOLD, 17)
    w = int(draw.textlength(label, font=f)) + 18
    draw.rounded_rectangle([x, y, x + w, y + 26], radius=4, fill=color)
    draw.text((x + 9, y + 4), label, font=f, fill=(255, 255, 255))
    return w


# ---- little flat icons, drawn with plain shapes ---------------------------

def icon_tanker(d, x, y, s, col):
    # hull, bridge, and a flame above the bow
    d.polygon([(x, y + s * 0.55), (x + s, y + s * 0.55),
               (x + s * 0.88, y + s * 0.88), (x + s * 0.12, y + s * 0.88)],
              fill=col)
    d.rectangle([x + s * 0.58, y + s * 0.34, x + s * 0.82, y + s * 0.55],
                fill=col)
    d.polygon([(x + s * 0.30, y + s * 0.42), (x + s * 0.40, y + s * 0.16),
               (x + s * 0.48, y + s * 0.42)], fill=(230, 126, 34))
    d.polygon([(x + s * 0.14, y + s * 0.48), (x + s * 0.22, y + s * 0.30),
               (x + s * 0.30, y + s * 0.48)], fill=(230, 126, 34))


def icon_chart(d, x, y, s, col):
    # a steep fall, then a sharp recovery — the day's wild swing
    pts = [(x, y + s * 0.14), (x + s * 0.36, y + s * 0.80),
           (x + s * 0.60, y + s * 0.64), (x + s * 0.84, y + s * 0.36)]
    d.line(pts, fill=col, width=6, joint="curve")
    ex, ey = x + s * 0.84, y + s * 0.36
    d.polygon([(ex, ey + s * 0.13), (ex - s * 0.14, ey - s * 0.02),
               (ex + s * 0.02, ey - s * 0.12)], fill=col)


def icon_jet(d, x, y, s, col):
    # top view of a fighter jet: nose up, swept wings, tail fins
    d.polygon([(x + s * 0.50, y + s * 0.04), (x + s * 0.58, y + s * 0.34),
               (x + s * 0.56, y + s * 0.80), (x + s * 0.44, y + s * 0.80),
               (x + s * 0.42, y + s * 0.34)], fill=col)
    d.polygon([(x + s * 0.44, y + s * 0.44), (x + s * 0.06, y + s * 0.78),
               (x + s * 0.10, y + s * 0.88), (x + s * 0.44, y + s * 0.62)],
              fill=col)
    d.polygon([(x + s * 0.56, y + s * 0.44), (x + s * 0.94, y + s * 0.78),
               (x + s * 0.90, y + s * 0.88), (x + s * 0.56, y + s * 0.62)],
              fill=col)
    d.polygon([(x + s * 0.44, y + s * 0.80), (x + s * 0.30, y + s * 0.94),
               (x + s * 0.44, y + s * 0.92)], fill=col)
    d.polygon([(x + s * 0.56, y + s * 0.80), (x + s * 0.70, y + s * 0.94),
               (x + s * 0.56, y + s * 0.92)], fill=col)


def icon_refinery(d, x, y, s, col):
    # two distillation towers, a storage tank, flame on the tall tower
    d.rectangle([x + s * 0.14, y + s * 0.42, x + s * 0.34, y + s * 0.92],
                fill=col)
    d.rectangle([x + s * 0.42, y + s * 0.28, x + s * 0.62, y + s * 0.92],
                fill=col)
    d.ellipse([x + s * 0.68, y + s * 0.62, x + s * 0.94, y + s * 0.92],
              fill=col)
    d.polygon([(x + s * 0.47, y + s * 0.28), (x + s * 0.52, y + s * 0.08),
               (x + s * 0.57, y + s * 0.28)], fill=(230, 126, 34))
    d.polygon([(x + s * 0.20, y + s * 0.42), (x + s * 0.24, y + s * 0.30),
               (x + s * 0.28, y + s * 0.42)], fill=(230, 126, 34))


def icon_tariff(d, x, y, s, col):
    # a price tag carrying a percent sign
    d.polygon([(x + s * 0.08, y + s * 0.30), (x + s * 0.42, y + s * 0.08),
               (x + s * 0.92, y + s * 0.44), (x + s * 0.60, y + s * 0.92),
               (x + s * 0.08, y + s * 0.62)], fill=col)
    d.ellipse([x + s * 0.16, y + s * 0.34, x + s * 0.28, y + s * 0.46],
              fill=(255, 255, 255))
    d.text((x + s * 0.38, y + s * 0.38), "%", font=font(BOLD, int(s * 0.42)),
           fill=(255, 255, 255))


def icon_rocket(d, x, y, s, col):
    # rocket rising, flame below, round window
    d.polygon([(x + s * 0.50, y + s * 0.04), (x + s * 0.68, y + s * 0.42),
               (x + s * 0.32, y + s * 0.42)], fill=col)
    d.rectangle([x + s * 0.32, y + s * 0.40, x + s * 0.68, y + s * 0.68],
                fill=col)
    d.polygon([(x + s * 0.32, y + s * 0.66), (x + s * 0.14, y + s * 0.82),
               (x + s * 0.32, y + s * 0.78)], fill=col)
    d.polygon([(x + s * 0.68, y + s * 0.66), (x + s * 0.86, y + s * 0.82),
               (x + s * 0.68, y + s * 0.78)], fill=col)
    d.ellipse([x + s * 0.43, y + s * 0.24, x + s * 0.57, y + s * 0.38],
              fill=(255, 255, 255))
    d.polygon([(x + s * 0.44, y + s * 0.70), (x + s * 0.50, y + s * 0.94),
               (x + s * 0.56, y + s * 0.70)], fill=(230, 126, 34))


def icon_drone(d, x, y, s, col):
    # quadcopter: four rotors, crossed arms, central body
    for cx, cy in ((0.16, 0.16), (0.84, 0.16), (0.16, 0.84), (0.84, 0.84)):
        d.ellipse([x + s * (cx - 0.11), y + s * (cy - 0.11),
                   x + s * (cx + 0.11), y + s * (cy + 0.11)],
                  outline=col, width=4)
    d.line([(x + s * 0.16, y + s * 0.16), (x + s * 0.84, y + s * 0.84)],
           fill=col, width=5)
    d.line([(x + s * 0.84, y + s * 0.16), (x + s * 0.16, y + s * 0.84)],
           fill=col, width=5)
    d.ellipse([x + s * 0.40, y + s * 0.40, x + s * 0.60, y + s * 0.60],
              fill=col)


CARDS = [
    dict(tag="HORMUZ  ·  MIDDLE EAST", color=RED, icon=icon_tanker,
         head="Iran says two tankers hit mines and catch fire in the Strait of Hormuz",
         body="Iran's Revolutionary Guard says the tankers struck naval mines "
              "off the strait's coasts and caught fire. Brent crude rose "
              "3.5% on supply fears."),
    dict(tag="MARKETS  ·  ECONOMY", color=NAVY, icon=icon_chart,
         head="Wall Street's wild swing: Dow erases a 1,100-point loss",
         body="Nasdaq fell 4.6% intraday, then bargain-hunting. "
              "Dow +0.3%; S&P 500 -0.3%; Nasdaq -0.6%."),
    dict(tag="UKRAINE  ·  WAR", color=TEAL, icon=icon_jet,
         head="Ukraine hits Russian air base, five jets knocked out",
         body="Kyiv says 3 MiG-31s and 2 Su-34s were hit at Savasleyka. "
              "Trump and NATO warn Russia."),
    dict(tag="SAUDI ARABIA  ·  ENERGY", color=ORANGE, icon=icon_refinery,
         head="Houthis say they hit Saudi Arabia's biggest refinery",
         body="Houthis say they set fires at the Ras Tanura refinery; "
              "satellite images show black smoke."),
    dict(tag="USA  ·  TRADE", color=PURPLE, icon=icon_tariff,
         head="US proposes new tariffs on 14 partners, up to 40%",
         body="Rates of 20–40% on China, Japan, the EU and others. China: "
              "20% in deal, 40% if it fails."),
    dict(tag="SPACE  ·  SCIENCE", color=GREEN, icon=icon_rocket,
         head="China docks first foreign astronaut at its space station",
         body="Shenzhou-24 carries Pakistan's Muhammad Zeeshan Ali to "
              "Tiangong — first foreign astronaut."),
    dict(tag="SUDAN  ·  CONFLICT", color=BROWN, icon=icon_drone,
         head="RSF drone strikes kill 19 civilians in Sudan",
         body="Rights group says drones hit Damazin, Blue Nile state; 20 "
              "wounded. A dam in Roseires was also hit."),
]

ALSO = [
    ("SOLOMON ISLANDS", "Treaty with Australia rules out any foreign military base"),
    ("BANGLADESH", "Garment wage raised 36% to $139 after weeks of protests"),
    ("POPE LEO XIV", "Pope Leo calls COP31 failure 'troubling', urges action"),
]


def draw_card(d, x, y, w, h, card, hero=False):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD,
                        outline=LINE, width=1)
    pad = 18
    if hero:
        d.rounded_rectangle([x, y, x + 10, y + h], radius=5, fill=RED)
        tx = x + pad + 8
    else:
        tx = x + pad
    tag(d, tx, y + 14, card["tag"], card["color"])
    icon_size = 84 if hero else 58
    ix = x + w - icon_size - 16
    iy = y + 12
    card["icon"](d, ix, iy, icon_size, card["color"])
    head_f = font(BOLD, 30 if hero else 22)
    body_f = font(REG, 21 if hero else 17)
    max_head = w - (pad + 8 if hero else pad) - icon_size - 28
    head_lines = wrap(d, card["head"], head_f, max_head)
    hy = y + 48 if hero else y + 46
    hy = text_block(d, tx, hy, head_lines, head_f, INK, 36 if hero else 26)
    body_lines = wrap(d, card["body"], body_f, w - 2 * pad - (8 if hero else 0))
    body_end = text_block(d, tx, hy + (6 if hero else 4), body_lines, body_f,
                          (58, 64, 76), 26 if hero else 21)
    assert body_end <= y + h - 8, (
        f"card overflow: {card['tag']} text ends at y={body_end}, "
        f"card bottom is y={y + h}")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 132], fill=NAVY)
    d.rectangle([0, 132, W, 138], fill=GOLD)
    d.text((28, 16), "THE WORLD IN ONE IMAGE", font=font(BOLD, 19),
           fill=(212, 175, 105))
    d.text((28, 42), "WEDNESDAY, 25 NOVEMBER 2026", font=font(BOLD, 46),
           fill=(255, 255, 255))
    d.text((28, 100), "Seven stories that defined the day — from Hormuz to Wall Street",
           font=font(REG, 20), fill=(196, 208, 224))

    # ---- hero card -----------------------------------------------------
    draw_card(d, 28, 152, W - 56, 190, CARDS[0], hero=True)

    # ---- six-card grid -------------------------------------------------
    gx, gy = 28, 354
    cw, ch, gap = (W - 56 - 16) // 2, 164, 16
    for i, card in enumerate(CARDS[1:]):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + 10)
        draw_card(d, cx, cy, cw, ch, card)

    # ---- also today ----------------------------------------------------
    ay = gy + 3 * ch + 2 * 10 + 14
    d.rounded_rectangle([28, ay, W - 28, ay + 104], radius=10, fill=NAVY)
    d.text((46, ay + 10), "ALSO TODAY", font=font(BOLD, 18),
           fill=(212, 175, 105))
    col_w = (W - 56 - 36) // 3
    for i, (label, text) in enumerate(ALSO):
        ax = 46 + i * col_w
        d.text((ax, ay + 36), label, font=font(BOLD, 16),
               fill=(212, 175, 105))
        lines = wrap(d, text, font(REG, 16), col_w - 16)
        assert len(lines) <= 2, (
            f"ALSO overflow: {label} wraps to {len(lines)} lines")
        text_block(d, ax, ay + 58, lines, font(REG, 16),
                   (220, 226, 234), 20)

    # ---- footer --------------------------------------------------------
    d.text((28, H - 26),
           "Sources: Reuters, AP, WSJ, Xinhua, Investopedia  ·  All events of 25 November 2026",
           font=font(REG, 15), fill=MUTED)

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
