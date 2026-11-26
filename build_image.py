#!/usr/bin/env python3
"""Paint the Wednesday 25 November 2026 front page as a 1024x1024 PNG.

The page is assembled from Pillow primitives and the DejaVu faces that ship
with the system, so the picture is reproducible: the same script run twice
writes the same bytes twice. No network, no randomness, no timestamps.

Usage: python3 build_image.py [output.png]
"""

import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 28
COLUMN_GAP = 16

PALETTE = {
    "paper": (247, 243, 234),
    "ink": (16, 28, 46),
    "navy": (16, 35, 63),
    "red": (178, 34, 34),
    "gold": (197, 146, 44),
    "card": (255, 255, 255),
    "rule": (203, 196, 182),
    "muted": (84, 92, 104),
    "teal": (15, 110, 110),
    "green": (34, 120, 60),
    "orange": (196, 90, 20),
    "purple": (96, 62, 140),
    "brown": (120, 60, 20),
    "flame": (230, 126, 34),
    "sand": (212, 175, 105),
    "steel": (196, 208, 224),
    "body": (58, 64, 76),
    "pale": (220, 226, 234),
    "white": (255, 255, 255),
}

FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/dejavu",
    "/usr/local/share/fonts",
    "/opt/homebrew/share/fonts",
    "/System/Library/Fonts/Supplemental",
    "C:/Windows/Fonts",
)


def locate_dejavu(bold):
    """Find a DejaVu face, searching the usual system font directories."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for base in FONT_DIRS:
        candidate = f"{base}/{name}"
        if Path(candidate).is_file():
            return candidate
    raise RuntimeError(f"cannot locate DejaVu face: {name}")


BOLD_PATH = locate_dejavu(True)
REGULAR_PATH = locate_dejavu(False)


@lru_cache(maxsize=None)
def load_font(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(canvas, text, typeface, width):
    """Split text into the fewest lines that each fit inside width."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        attempt = (current + " " + word).strip()
        if canvas.textlength(attempt, font=typeface) <= width:
            current = attempt
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_lines(canvas, x, y, lines, typeface, fill, leading):
    """Draw stacked lines starting at (x, y); return the y after the last."""
    for line in lines:
        canvas.text((x, y), line, font=typeface, fill=fill)
        y += leading
    return y


def draw_pill(canvas, x, y, label, colour):
    """A small rounded tag, white bold text on a coloured pill."""
    face = load_font(BOLD_PATH, 17)
    width = int(canvas.textlength(label, font=face)) + 18
    canvas.rounded_rectangle([x, y, x + width, y + 26], radius=4, fill=colour)
    canvas.text((x + 9, y + 4), label, font=face, fill=PALETTE["white"])
    return width


# ---- geometry helpers: fractions of the glyph box become pixels -----------

def _xy(origin_x, origin_y, size, fx, fy):
    return (origin_x + size * fx, origin_y + size * fy)


def _shape(canvas, origin_x, origin_y, size, fractions, fill):
    canvas.polygon(
        [_xy(origin_x, origin_y, size, fx, fy) for fx, fy in fractions],
        fill=fill)


def _box(canvas, origin_x, origin_y, size, fractions, fill):
    x0, y0, x1, y1 = fractions
    canvas.rectangle(
        [origin_x + size * x0, origin_y + size * y0,
         origin_x + size * x1, origin_y + size * y1],
        fill=fill)


def _oval(canvas, origin_x, origin_y, size, fractions,
          fill=None, outline=None, width=1):
    x0, y0, x1, y1 = fractions
    canvas.ellipse(
        [origin_x + size * x0, origin_y + size * y0,
         origin_x + size * x1, origin_y + size * y1],
        fill=fill, outline=outline, width=width)


# ---- little flat glyphs, drawn with plain shapes --------------------------

def draw_tanker_glyph(canvas, ox, oy, size, colour):
    """Oil tanker with two flames above the bow."""
    flame = PALETTE["flame"]
    _shape(canvas, ox, oy, size,
           [(0, 0.55), (1, 0.55), (0.88, 0.88), (0.12, 0.88)], colour)
    _box(canvas, ox, oy, size, (0.58, 0.34, 0.82, 0.55), colour)
    _shape(canvas, ox, oy, size,
           [(0.30, 0.42), (0.40, 0.16), (0.48, 0.42)], flame)
    _shape(canvas, ox, oy, size,
           [(0.14, 0.48), (0.22, 0.30), (0.30, 0.48)], flame)


def draw_chart_glyph(canvas, ox, oy, size, colour):
    """A steep fall followed by a sharp recovery — the day's wild swing."""
    swing = [_xy(ox, oy, size, fx, fy) for fx, fy in
             [(0, 0.14), (0.36, 0.80), (0.60, 0.64), (0.84, 0.36)]]
    canvas.line(swing, fill=colour, width=6, joint="curve")
    tip_x, tip_y = ox + size * 0.84, oy + size * 0.36
    canvas.polygon([(tip_x, tip_y + size * 0.13),
                    (tip_x - size * 0.14, tip_y - size * 0.02),
                    (tip_x + size * 0.02, tip_y - size * 0.12)],
                   fill=colour)


def draw_jet_glyph(canvas, ox, oy, size, colour):
    """Fighter jet seen from above: nose up, swept wings, tail fins."""
    _shape(canvas, ox, oy, size,
           [(0.50, 0.04), (0.58, 0.34), (0.56, 0.80), (0.44, 0.80),
            (0.42, 0.34)], colour)
    _shape(canvas, ox, oy, size,
           [(0.44, 0.44), (0.06, 0.78), (0.10, 0.88), (0.44, 0.62)], colour)
    _shape(canvas, ox, oy, size,
           [(0.56, 0.44), (0.94, 0.78), (0.90, 0.88), (0.56, 0.62)], colour)
    _shape(canvas, ox, oy, size,
           [(0.44, 0.80), (0.30, 0.94), (0.44, 0.92)], colour)
    _shape(canvas, ox, oy, size,
           [(0.56, 0.80), (0.70, 0.94), (0.56, 0.92)], colour)


def draw_refinery_glyph(canvas, ox, oy, size, colour):
    """Two distillation towers, a storage tank, flame on the tall tower."""
    flame = PALETTE["flame"]
    _box(canvas, ox, oy, size, (0.14, 0.42, 0.34, 0.92), colour)
    _box(canvas, ox, oy, size, (0.42, 0.28, 0.62, 0.92), colour)
    _oval(canvas, ox, oy, size, (0.68, 0.62, 0.94, 0.92), fill=colour)
    _shape(canvas, ox, oy, size,
           [(0.47, 0.28), (0.52, 0.08), (0.57, 0.28)], flame)
    _shape(canvas, ox, oy, size,
           [(0.20, 0.42), (0.24, 0.30), (0.28, 0.42)], flame)


def draw_tariff_glyph(canvas, ox, oy, size, colour):
    """A price tag carrying a percent sign."""
    _shape(canvas, ox, oy, size,
           [(0.08, 0.30), (0.42, 0.08), (0.92, 0.44), (0.60, 0.92),
            (0.08, 0.62)], colour)
    _oval(canvas, ox, oy, size, (0.16, 0.34, 0.28, 0.46),
          fill=PALETTE["white"])
    canvas.text((ox + size * 0.38, oy + size * 0.38), "%",
                font=load_font(BOLD_PATH, int(size * 0.42)),
                fill=PALETTE["white"])


def draw_rocket_glyph(canvas, ox, oy, size, colour):
    """Rocket rising, flame below, round window."""
    _shape(canvas, ox, oy, size,
           [(0.50, 0.04), (0.68, 0.42), (0.32, 0.42)], colour)
    _box(canvas, ox, oy, size, (0.32, 0.40, 0.68, 0.68), colour)
    _shape(canvas, ox, oy, size,
           [(0.32, 0.66), (0.14, 0.82), (0.32, 0.78)], colour)
    _shape(canvas, ox, oy, size,
           [(0.68, 0.66), (0.86, 0.82), (0.68, 0.78)], colour)
    _oval(canvas, ox, oy, size, (0.43, 0.24, 0.57, 0.38),
          fill=PALETTE["white"])
    _shape(canvas, ox, oy, size,
           [(0.44, 0.70), (0.50, 0.94), (0.56, 0.70)], PALETTE["flame"])


def draw_drone_glyph(canvas, ox, oy, size, colour):
    """Quadcopter: four rotors, crossed arms, central body."""
    for cx, cy in ((0.16, 0.16), (0.84, 0.16), (0.16, 0.84), (0.84, 0.84)):
        _oval(canvas, ox, oy, size,
              (cx - 0.11, cy - 0.11, cx + 0.11, cy + 0.11),
              outline=colour, width=4)
    canvas.line([(ox + size * 0.16, oy + size * 0.16),
                 (ox + size * 0.84, oy + size * 0.84)],
                fill=colour, width=5)
    canvas.line([(ox + size * 0.84, oy + size * 0.16),
                 (ox + size * 0.16, oy + size * 0.84)],
                fill=colour, width=5)
    _oval(canvas, ox, oy, size, (0.40, 0.40, 0.60, 0.60), fill=colour)


# ---- the day's stories ----------------------------------------------------
# Each entry: (section tag, palette accent, glyph painter, headline, body).

STORIES = [
    ("HORMUZ  ·  MIDDLE EAST", "red", draw_tanker_glyph,
     "Iran says two tankers hit mines and catch fire in the Strait "
     "of Hormuz",
     "Iran's Revolutionary Guard says the tankers struck naval mines "
     "off the strait's coasts and caught fire. Brent crude rose 3.5% "
     "on supply fears."),
    ("MARKETS  ·  ECONOMY", "navy", draw_chart_glyph,
     "Wall Street's wild swing: Dow erases a 1,100-point loss",
     "Nasdaq fell 4.6% intraday, then bargain-hunting. "
     "Dow +0.3%; S&P 500 -0.3%; Nasdaq -0.6%."),
    ("UKRAINE  ·  WAR", "teal", draw_jet_glyph,
     "Ukraine hits Russian air base, five jets knocked out",
     "Kyiv says 3 MiG-31s and 2 Su-34s were hit at Savasleyka. "
     "Trump and NATO warn Russia."),
    ("SAUDI ARABIA  ·  ENERGY", "orange", draw_refinery_glyph,
     "Houthis say they hit Saudi Arabia's biggest refinery",
     "Houthis say they set fires at the Ras Tanura refinery; "
     "satellite images show black smoke."),
    ("USA  ·  TRADE", "purple", draw_tariff_glyph,
     "US proposes new tariffs on 14 partners, up to 40%",
     "Rates of 20–40% on China, Japan, the EU and others. China: "
     "20% in deal, 40% if it fails."),
    ("SPACE  ·  SCIENCE", "green", draw_rocket_glyph,
     "China docks first foreign astronaut at its space station",
     "Shenzhou-24 carries Pakistan's Muhammad Zeeshan Ali to "
     "Tiangong — first foreign astronaut."),
    ("SUDAN  ·  CONFLICT", "brown", draw_drone_glyph,
     "RSF drone strikes kill 19 civilians in Sudan",
     "Rights group says drones hit Damazin, Blue Nile state; 20 "
     "wounded. A dam in Roseires was also hit."),
]

ALSO_TODAY = [
    ("SOLOMON ISLANDS",
     "Treaty with Australia rules out any foreign military base"),
    ("BANGLADESH",
     "Garment wage raised 36% to $139 after weeks of protests"),
    ("POPE LEO XIV",
     "Pope Leo calls COP31 failure 'troubling', urges action"),
]


def render_card(canvas, x, y, width, height, story, hero=False):
    """One story card: pill tag, glyph, headline, body; hero is larger."""
    label, accent, glyph, headline, body = story
    colour = PALETTE[accent]
    canvas.rounded_rectangle([x, y, x + width, y + height], radius=10,
                             fill=PALETTE["card"], outline=PALETTE["rule"],
                             width=1)
    pad = 18
    if hero:
        canvas.rounded_rectangle([x, y, x + 10, y + height], radius=5,
                                 fill=PALETTE["red"])
        text_x = x + pad + 8
    else:
        text_x = x + pad
    draw_pill(canvas, text_x, y + 14, label, colour)
    glyph_size = 84 if hero else 58
    glyph(canvas, x + width - glyph_size - 16, y + 12, glyph_size, colour)
    head_face = load_font(BOLD_PATH, 30 if hero else 22)
    body_face = load_font(REGULAR_PATH, 21 if hero else 17)
    head_room = width - (pad + 8 if hero else pad) - glyph_size - 28
    head_lines = wrap_text(canvas, headline, head_face, head_room)
    cursor = y + 48 if hero else y + 46
    cursor = draw_lines(canvas, text_x, cursor, head_lines, head_face,
                        PALETTE["ink"], 36 if hero else 26)
    body_room = width - 2 * pad - (8 if hero else 0)
    body_lines = wrap_text(canvas, body, body_face, body_room)
    bottom = draw_lines(canvas, text_x, cursor + (6 if hero else 4),
                        body_lines, body_face, PALETTE["body"],
                        26 if hero else 21)
    assert bottom <= y + height - 8, (
        f"text spills past the card edge: {label} ends at y={bottom}, "
        f"card edge is y={y + height}")


def build_page():
    """Compose the whole front page and return the Pillow image."""
    page = Image.new("RGB", (PAGE_W, PAGE_H), PALETTE["paper"])
    canvas = ImageDraw.Draw(page)

    # Masthead band.
    canvas.rectangle([0, 0, PAGE_W, 132], fill=PALETTE["navy"])
    canvas.rectangle([0, 132, PAGE_W, 138], fill=PALETTE["gold"])
    canvas.text((MARGIN, 16), "THE WORLD IN ONE IMAGE",
                font=load_font(BOLD_PATH, 19), fill=PALETTE["sand"])
    canvas.text((MARGIN, 42), "WEDNESDAY, 25 NOVEMBER 2026",
                font=load_font(BOLD_PATH, 46), fill=PALETTE["white"])
    canvas.text((MARGIN, 100),
                "Seven stories that defined the day — from Hormuz to Wall Street",
                font=load_font(REGULAR_PATH, 20), fill=PALETTE["steel"])

    # Hero story, full width.
    render_card(canvas, MARGIN, 152, PAGE_W - 2 * MARGIN, 190, STORIES[0],
                hero=True)

    # Six more stories in a two-column grid.
    grid_x, grid_y = MARGIN, 354
    cell_w = (PAGE_W - 2 * MARGIN - COLUMN_GAP) // 2
    cell_h = 164
    for index, story in enumerate(STORIES[1:]):
        cell_x = grid_x + (index % 2) * (cell_w + COLUMN_GAP)
        cell_y = grid_y + (index // 2) * (cell_h + 10)
        render_card(canvas, cell_x, cell_y, cell_w, cell_h, story)

    # Also-today strip.
    strip_y = grid_y + 3 * cell_h + 2 * 10 + 14
    canvas.rounded_rectangle([MARGIN, strip_y, PAGE_W - MARGIN, strip_y + 104],
                             radius=10, fill=PALETTE["navy"])
    canvas.text((46, strip_y + 10), "ALSO TODAY",
                font=load_font(BOLD_PATH, 18), fill=PALETTE["sand"])
    column_w = (PAGE_W - 2 * MARGIN - 36) // 3
    for index, (label, text) in enumerate(ALSO_TODAY):
        col_x = 46 + index * column_w
        canvas.text((col_x, strip_y + 36), label,
                    font=load_font(BOLD_PATH, 16), fill=PALETTE["sand"])
        lines = wrap_text(canvas, text, load_font(REGULAR_PATH, 16),
                          column_w - 16)
        assert len(lines) <= 2, (
            f"also-today item wraps too far: {label} takes {len(lines)} lines")
        draw_lines(canvas, col_x, strip_y + 58, lines,
                   load_font(REGULAR_PATH, 16), PALETTE["pale"], 20)

    # Source line.
    canvas.text((MARGIN, PAGE_H - 26),
                "Sources: Reuters, AP, WSJ, Xinhua, Investopedia  ·  "
                "All events of 25 November 2026",
                font=load_font(REGULAR_PATH, 15), fill=PALETTE["muted"])
    return page


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    page = build_page()
    Path(target).parent.mkdir(parents=True, exist_ok=True)
    page.save(target, format="PNG", optimize=True)


if __name__ == "__main__":
    main()
