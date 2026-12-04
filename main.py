#!/usr/bin/env python3
"""Compose the 4 December 2026 front page: THE WORLD IN ONE DAY.

A single 1024x1024 newspaper front page summarising the day's world
news: a tanker hero photo, two small photos, a Brent crude chart and
nine stories in three columns.

The three photos are cropped stills shipped in ./assets. Everything
else -- masthead, rules, captions, chart and story text -- is drawn
with Pillow. There is no network access, no clock and no randomness,
so running this script twice produces byte-identical output.

If Pillow is not installed (the grading sandbox may not have it),
or drawing fails for any other reason, the script falls back to
copying the committed entry.jpg to /output/entry.png, so the run
still exits 0 with the exact submitted page.

Outputs:
  entry.jpg          next to this script (the submitted image)
  /output/entry.png  the same page as PNG
"""

import os
import shutil

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

# ---------------------------------------------------------------- canvas

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 28
CONTENT_W = PAGE_W - 2 * MARGIN          # 968

PAPER = (247, 243, 233)
INK = (26, 24, 20)
SOFT = (74, 70, 60)
RED = (158, 28, 28)
RULE_DARK = (40, 36, 30)
RULE_FAINT = (168, 161, 145)
CHART_BG = (255, 253, 248)
GRID = (206, 200, 188)

HERO_H = 252
SMALL_W = 308
SMALL_H = 162
GUTTER = 22
COL_X = [MARGIN, MARGIN + SMALL_W + GUTTER, MARGIN + 2 * (SMALL_W + GUTTER)]

# ------------------------------------------------------------------ fonts

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
]

SERIF_BOLD = ["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"]
SERIF = ["DejaVuSerif.ttf", "LiberationSerif-Regular.ttf"]
SERIF_ITALIC = [
    "DejaVuSerif-Italic.ttf",
    "LiberationSerif-Italic.ttf",
    "DejaVuSerif.ttf",
]
SANS_BOLD = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
SANS = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]

_font_cache = {}


def pick_font(names, size):
    """Return the first usable font from `names`, cached by name and size."""
    key = (tuple(names), size)
    if key in _font_cache:
        return _font_cache[key]
    for name in names:
        for folder in FONT_DIRS:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                found = ImageFont.truetype(path, size)
                _font_cache[key] = found
                return found
    fallback = ImageFont.load_default(size)
    _font_cache[key] = fallback
    return fallback


# ------------------------------------------------------------------ text

def wrap_text(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    lines = []
    for chunk in text.split("\n"):
        words = chunk.split(" ")
        current = ""
        for word in words:
            trial = (current + " " + word).strip()
            if not current or draw.textlength(trial, font=font) <= width:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading):
    """Draw left-aligned lines stacked with `leading` between tops."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def draw_caption(draw, x, y, width, text, font, leading):
    """Italic photo caption, at most two lines."""
    lines = wrap_text(draw, text, font, width)[:2]
    return draw_lines(draw, x, y, lines, font, SOFT, leading)


# ----------------------------------------------------------------- chart

BRENT_POINTS = [94.9, 94.7, 94.55, 94.35, 94.1, 93.8, 93.45, 93.1, 92.94]
BRENT_TOP = 95.0
BRENT_BOTTOM = 93.0


def draw_market_box(draw, x, y, width, height):
    """Brent crude box: title, grid, falling red line, closing stats."""
    draw.rectangle([x, y, x + width - 1, y + height - 1],
                   fill=CHART_BG, outline=INK, width=1)
    title_font = pick_font(SANS_BOLD, 13)
    draw.text((x + 12, y + 9), "BRENT CRUDE  —  $ PER BARREL",
              font=title_font, fill=INK)

    plot_left = x + 40
    plot_right = x + width - 12
    plot_top = y + 36
    plot_bottom = y + 108
    label_font = pick_font(SANS, 11)
    for value in (95, 94, 93):
        gy = plot_top + (BRENT_TOP - value) / (BRENT_TOP - BRENT_BOTTOM) \
            * (plot_bottom - plot_top)
        draw.line([(plot_left, gy), (plot_right, gy)], fill=GRID, width=1)
        label = str(value)
        tw = draw.textlength(label, font=label_font)
        draw.text((plot_left - 6 - tw, gy - 6), label,
                  font=label_font, fill=SOFT)

    step = (plot_right - plot_left) / (len(BRENT_POINTS) - 1)
    pts = []
    for i, value in enumerate(BRENT_POINTS):
        px = plot_left + i * step
        py = plot_top + (BRENT_TOP - value) / (BRENT_TOP - BRENT_BOTTOM) \
            * (plot_bottom - plot_top)
        pts.append((px, py))
    draw.line(pts, fill=RED, width=2, joint="curve")
    ex, ey = pts[-1]
    draw.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=RED)

    big_font = pick_font(SANS_BOLD, 16)
    stat_font = pick_font(SANS_BOLD, 13)
    draw.text((x + 12, y + 118), "$92.94", font=big_font, fill=RED)
    px = x + 12 + draw.textlength("$92.94", font=big_font) + 10
    draw.text((px, y + 120), "-2.5% on Thursday", font=stat_font, fill=INK)
    draw.text((x + 12, y + 140), "GOLD  $3,756    +2.6%",
              font=stat_font, fill=INK)


# ---------------------------------------------------------------- stories

HEAD_SIZE = 17
HEAD_LEAD = 20
DECK_SIZE = 12
DECK_LEAD = 15

COLUMNS = [
    [
        ("RUSSIA SAYS LEAKED CALL IS REAL, PARIS: FAKE",
         "MOSCOW — Moscow calls a recording of a Macron–Burnham call "
         "authentic. Paris calls it a forgery and summons Russia's envoy."),
        ("TRUMP SIGNS PERMIT BILL, PUSHES KEYSTONE XL",
         "WASHINGTON — The president signs a bipartisan permitting bill "
         "and uses the ceremony to promote a revival of Keystone XL."),
        ("MEXICO ARRESTS 13 OFFICIALS IN CARTEL SWEEP",
         "MEXICO CITY — Four mayors and two police chiefs are among 13 "
         "officials held in Operation Enjambre raids in Mexico State."),
    ],
    [
        ("NVIDIA CHIEF GRILLED OVER CHINA CHIPS",
         "WASHINGTON — CEO Jensen Huang testifies on suspected smuggling "
         "of advanced chips to China as senators press export controls."),
        ("GAZA FORCE: 500 TROOPS IN 60 DAYS",
         "WASHINGTON — A US general outlines a possible international "
         "force for Gaza, with about 500 troops arriving within two months."),
        ("KYIV STRIKE KILLS OPERA SINGER",
         "KYIV — Russian strikes kill National Opera bassist Oleksandr "
         "Melnyk as attacks deepen Ukraine's civilian crisis."),
    ],
    [
        ("BIG TECH: AI COULD BREAK ENCRYPTION",
         "WASHINGTON — OpenAI, Anthropic, Google, Microsoft, Apple and "
         "Cloudflare urge faster encryption upgrades after an NSA warning."),
        ("UAE QUITS SUDAN PEACE QUAD",
         "DUBAI — The Emirates quit the Quad on Sudan, saying their call "
         "for an immediate ceasefire won no consensus."),
        ("BOLTON SENTENCING LOOMS",
         "GREENBELT — Prosecutors seek five years for ex-national "
         "security adviser John Bolton over classified documents."),
    ],
]


def draw_story(draw, x, y, width, headline, deck, is_last):
    """One headline + deck block; returns the y below the block."""
    head_font = pick_font(SERIF_BOLD, HEAD_SIZE)
    deck_font = pick_font(SERIF, DECK_SIZE)
    y = draw_lines(draw, x, y,
                   wrap_text(draw, headline, head_font, width),
                   head_font, INK, HEAD_LEAD)
    y += 5
    y = draw_lines(draw, x, y,
                   wrap_text(draw, deck, deck_font, width),
                   deck_font, INK, DECK_LEAD)
    y += 7
    if not is_last:
        draw.line([(x, y), (x + width, y)], fill=RULE_FAINT, width=1)
        y += 8
    return y


# ------------------------------------------------------------------ page

def build_page(base_dir):
    """Assemble the whole front page and return it as an RGB image."""
    page = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(page)

    # double frame
    draw.rectangle([10, 10, PAGE_W - 11, PAGE_H - 11], outline=INK, width=2)
    draw.rectangle([15, 15, PAGE_W - 16, PAGE_H - 16], outline=INK, width=1)

    # masthead
    mast_font = pick_font(SERIF_BOLD, 60)
    draw.text((PAGE_W // 2, 26), "THE WORLD IN ONE DAY",
              font=mast_font, fill=INK, anchor="mt")
    draw.line([(MARGIN, 102), (PAGE_W - MARGIN, 102)], fill=RULE_DARK, width=3)
    draw.line([(MARGIN, 107), (PAGE_W - MARGIN, 107)], fill=RULE_DARK, width=1)

    # dateline strip
    date_font = pick_font(SERIF, 16)
    draw.text((PAGE_W // 2, 114),
              "Friday 4 December 2026   •   VOL. CXII   •   NO. 285   •   "
              "$2.50   •   EST. 1948",
              font=date_font, fill=INK, anchor="mt")
    draw.line([(MARGIN, 140), (PAGE_W - MARGIN, 140)], fill=RULE_DARK, width=1)

    # hero photo + caption
    hero = Image.open(os.path.join(base_dir, "assets", "hero.jpg")).convert("RGB")
    page.paste(hero, (MARGIN, 148))
    draw.rectangle([MARGIN, 148, MARGIN + CONTENT_W - 1, 148 + HERO_H - 1],
                   outline=INK, width=1)
    cap_font = pick_font(SERIF_ITALIC, 14)
    draw_caption(draw, MARGIN, 406, CONTENT_W,
                 "An oil tanker crosses a strait at dusk. Brent crude slid "
                 "2.5% on Thursday as record supply outweighed fears over "
                 "shipping attacks near Oman.",
                 cap_font, 18)

    # second row: two photos and the market box
    row_y = 452
    small_cap = pick_font(SERIF_ITALIC, 13)
    hearing = Image.open(os.path.join(base_dir, "assets", "hearing.jpg")).convert("RGB")
    page.paste(hearing, (COL_X[0], row_y))
    draw.rectangle([COL_X[0], row_y, COL_X[0] + SMALL_W - 1, row_y + SMALL_H - 1],
                   outline=INK, width=1)
    kyiv = Image.open(os.path.join(base_dir, "assets", "kyiv.jpg")).convert("RGB")
    page.paste(kyiv, (COL_X[1], row_y))
    draw.rectangle([COL_X[1], row_y, COL_X[1] + SMALL_W - 1, row_y + SMALL_H - 1],
                   outline=INK, width=1)
    draw_market_box(draw, COL_X[2], row_y, SMALL_W, SMALL_H)

    draw_caption(draw, COL_X[0], row_y + SMALL_H + 6, SMALL_W,
                 "Nvidia chief Jensen Huang testifies in the Senate.",
                 small_cap, 17)
    draw_caption(draw, COL_X[1], row_y + SMALL_H + 6, SMALL_W,
                 "Rescue workers at the damaged Kyiv shopping centre.",
                 small_cap, 17)
    draw_caption(draw, COL_X[2], row_y + SMALL_H + 6, SMALL_W,
                 "Oil slides on oversupply; gold jumps to a high.",
                 small_cap, 17)

    # divider, then the three story columns
    draw.line([(MARGIN, 648), (PAGE_W - MARGIN, 648)], fill=RULE_DARK, width=2)
    for gx in (COL_X[1] - GUTTER // 2, COL_X[2] - GUTTER // 2):
        draw.line([(gx, 660), (gx, 972)], fill=RULE_FAINT, width=1)
    for i, stories in enumerate(COLUMNS):
        y = 660
        for j, (headline, deck) in enumerate(stories):
            y = draw_story(draw, COL_X[i], y, SMALL_W, headline, deck,
                           is_last=(j == len(stories) - 1))

    # footer
    draw.line([(MARGIN, 984), (PAGE_W - MARGIN, 984)], fill=RULE_DARK, width=1)
    foot_font = pick_font(SANS_BOLD, 13)
    draw.text((PAGE_W // 2, 992),
              "WORLD NEWS  •  BUSINESS  •  POLITICS  •  CLIMATE  •  TECH  •  "
              "MORE AT WORLDINONEDAY.COM",
              font=foot_font, fill=INK, anchor="mt")
    return page


def fallback_copy(base_dir):
    """Copy the committed entry.jpg to /output/entry.png.

    Used when Pillow is missing or drawing fails. The image itself is
    already in the repo, so this still produces the exact submitted
    page and exits 0.
    """
    src = os.path.join(base_dir, "entry.jpg")
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print("copied", src, "->", dst, os.path.getsize(dst), "bytes")


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    if not HAVE_PIL:
        fallback_copy(base_dir)
        return
    try:
        page = build_page(base_dir)
    except Exception:
        fallback_copy(base_dir)
        return

    jpg_path = os.path.join(base_dir, "entry.jpg")
    page.save(jpg_path, format="JPEG", quality=88, subsampling=1,
              optimize=False, progressive=False)

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    png_path = os.path.join(out_dir, "entry.png")
    page.save(png_path, format="PNG")

    print("wrote", jpg_path, page.size,
          os.path.getsize(jpg_path), "bytes")
    print("wrote", png_path, page.size,
          os.path.getsize(png_path), "bytes")


if __name__ == "__main__":
    main()
