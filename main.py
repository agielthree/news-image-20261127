#!/usr/bin/env python3
"""news-image-20261127: draw a one-page newspaper poster summing up the
world news of Friday 27 November 2026 as a single 1024x1024 PNG.

Stdlib + Pillow only. No network. Fully deterministic: fixed strings, fixed
layout, no timestamps, no randomness.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (251, 247, 238)
INK = (17, 17, 17)
RED = (176, 30, 30)
GREY = (90, 86, 78)
RULE = (17, 17, 17)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_lines(draw, text, path, start_size, max_w, max_lines, min_size=12):
    """Largest font size (<= start_size) whose wrap fits in max_lines."""
    size = start_size
    while size > min_size:
        fnt = font(path, size)
        lines = wrap(draw, text, fnt, max_w)
        if len(lines) <= max_lines:
            return fnt, lines
        size -= 1
    fnt = font(path, min_size)
    return fnt, wrap(draw, text, fnt, max_w)


def draw_lines(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def rule(draw, x, y, w, thickness, fill=RULE):
    draw.rectangle([x, y, x + w, y + thickness], fill=fill)
    return y + thickness


def story(draw, x, y, w, kicker, headline, body, head_size, body_size,
          max_head_lines=3):
    fnt_kick = font(SANS_BOLD, 17 if w < 400 else 18)
    draw.text((x, y), kicker, font=fnt_kick, fill=RED)
    y += 26 if w < 400 else 28
    fnt_head, head_lines = fit_lines(draw, headline, SERIF_BOLD, head_size,
                                     w, max_head_lines)
    y = draw_lines(draw, x, y, head_lines, fnt_head, INK,
                   int(fnt_head.size * 1.08) + 2)
    y += 6
    fnt_body = font(SANS, body_size)
    body_lines = wrap(draw, body, fnt_body, w)
    y = draw_lines(draw, x, y, body_lines, fnt_body, INK,
                   int(body_size * 1.32))
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 40
    cw = W - 2 * mx  # 944

    # ---- Masthead ----
    fnt_mast = font(SERIF_BOLD, 62)
    title = "THE WORLD IN ONE DAY"
    tw = d.textlength(title, font=fnt_mast)
    d.text(((W - tw) / 2, 30), title, font=fnt_mast, fill=INK)

    fnt_date = font(SANS_BOLD, 19)
    d.text((mx, 112), "FRIDAY, 27 NOVEMBER 2026", font=fnt_date, fill=INK)
    right = "SIX STORIES \u2014 ONE PAGE"
    d.text((W - mx - d.textlength(right, font=fnt_date), 112), right,
           font=fnt_date, fill=INK)
    rule(d, mx, 142, cw, 5)
    rule(d, mx, 151, cw, 1)

    # ---- Lead story ----
    y = 170
    fnt_kick = font(SANS_BOLD, 20)
    d.text((mx, y), "THE LEAD \u2014 MIDDLE EAST", font=fnt_kick, fill=RED)
    y += 32
    fnt_lead, lead_lines = fit_lines(
        d, "DRONE STRIKE KILLS TWO ITALIANS IN KUWAIT",
        SERIF_BOLD, 56, cw, 2)
    y = draw_lines(d, mx, y, lead_lines, fnt_lead, INK,
                   int(fnt_lead.size * 1.06) + 2)
    y += 10
    fnt_deck = font(SANS, 22)
    deck = ("Iranian drones hit a Kuwaiti air-defence station, killing two "
            "Rheinmetall technicians and wounding two others. Tehran denies "
            "any role as Gulf states condemn the attack.")
    deck_lines = wrap(d, deck, fnt_deck, cw)
    y = draw_lines(d, mx, y, deck_lines, fnt_deck, INK, 30)
    y += 10
    fnt_fact = font(SANS_BOLD, 20)
    d.text((mx, y), "2 KILLED  \u00b7  2 WOUNDED  \u00b7  AIR-DEFENCE STATION HIT",
           font=fnt_fact, fill=RED)
    y += 26
    rule(d, mx, y, cw, 2)
    y += 14

    # ---- Second row: two stories ----
    col_w = (cw - 24) // 2
    y2 = y
    end1 = story(
        d, mx, y2, col_w,
        "UNITED STATES",
        "THANKSGIVING STORMS CUT POWER TO NEARLY A MILLION",
        "Fierce winds and heavy rain left almost a million homes and "
        "businesses dark and forced the rare postponement of New York\u2019s "
        "Macy\u2019s Thanksgiving Day Parade.",
        29, 19)
    end2 = story(
        d, mx + col_w + 24, y2, col_w,
        "UKRAINE \u2014 EUROPE",
        "ZELENSKYY WARNS OF NEW MASS STRIKE AS TRUMP PRESSES PUTIN",
        "Kyiv says Russia is readying another mass attack on its energy "
        "grid, as Trump says he urged Putin to pull back from aggression "
        "across Europe.",
        29, 19)
    y = max(end1, end2) + 10
    rule(d, mx, y, cw, 2)
    y += 14

    # ---- Third row: three stories ----
    col3 = (cw - 44) // 3
    y3 = y
    end_a = story(
        d, mx, y3, col3,
        "AFRICA \u2014 NIGER",
        "13 NIGER SOLDIERS KILLED IN BORDER ATTACK",
        "Gunmen stormed a National Guard compound in Sanam, near the Mali "
        "border. Twenty more soldiers were wounded.",
        25, 17)
    end_b = story(
        d, mx + col3 + 22, y3, col3,
        "ASIA-PACIFIC",
        "NEW ZEALAND VOTE ENDS IN DEADLOCK",
        "Final results leave Luxon\u2019s coalition one seat short, handing "
        "the centrist Opportunity Party the balance of power.",
        25, 17)
    end_c = story(
        d, mx + 2 * (col3 + 22), y3, col3,
        "AFRICA \u2014 HEALTH",
        "CONGO EBOLA CASES PASS 12,000",
        "Confirmed infections reach 12,021, with 5,904 deaths, as fighting "
        "disrupts the response to the fastest-growing Ebola outbreak on "
        "record.",
        25, 17)
    y = max(end_a, end_b, end_c) + 12

    # ---- Footer ----
    rule(d, mx, y, cw, 1)
    y += 10
    fnt_src = font(SANS, 15)
    src = ("Sources: Reuters \u00b7 CNN \u00b7 AP \u00b7 The Wall Street Journal "
           "\u2014 Friday 27 November 2026")
    d.text(((W - d.textlength(src, font=fnt_src)) / 2, y), src,
           font=fnt_src, fill=GREY)
    if y + 20 > H - 8:
        raise SystemExit("layout overflow: footer at y=%d" % y)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
