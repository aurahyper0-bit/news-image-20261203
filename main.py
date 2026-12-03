#!/usr/bin/env python3
"""news-image-20261203: draw "The World - 3 December 2026" front page.

Writes a 1024x1024 PNG newspaper front page summing up the world news of
Thursday 3 December 2026. Pure PIL drawing, no network, no randomness, no
timestamps: two runs produce identical bytes.

Layout: masthead + date, lead story (Russian strikes on Kyiv) with a drawn
dusk-skyline illustration, then three secondary stories (Hormuz tanker mine,
Bitcoin plunge, Nepal flood toll) in three columns, and a footer.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 48

PAPER = (246, 241, 229)      # warm newsprint
INK = (26, 26, 26)           # near-black
RED = (163, 22, 33)          # kicker red
NAVY = (31, 58, 95)          # skyline navy
GREY = (90, 90, 88)          # secondary text
SMOKE = (120, 118, 112)
GLOW = (232, 122, 42)        # strike glow
DUSK_TOP = (58, 68, 92)
DUSK_MID = (196, 118, 74)
DUSK_LOW = (238, 196, 138)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_BOLD = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(draw, cx, y, text, fnt, fill=INK):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def rule(draw, y, thickness=2, x0=MARGIN, x1=W - MARGIN, fill=INK):
    draw.rectangle([x0, y, x1, y + thickness - 1], fill=fill)


def draw_skyline(draw, x0, y0, x1, y1):
    """Dusk sky gradient, building silhouettes, smoke plume, strike glow.

    Drawn on a separate panel image so nothing can spill past the panel
    edge into the text above; the caller pastes the panel into place.
    """
    pw, ph = x1 - x0, y1 - y0
    panel = Image.new("RGB", (pw, ph), PAPER)
    p = ImageDraw.Draw(panel, "RGBA")
    # Sky: horizontal bands from dusk blue to warm horizon.
    bands = 48
    for i in range(bands):
        t = i / (bands - 1)
        r = int(DUSK_TOP[0] + (DUSK_MID[0] - DUSK_TOP[0]) * t)
        g = int(DUSK_TOP[1] + (DUSK_MID[1] - DUSK_TOP[1]) * t)
        b = int(DUSK_TOP[2] + (DUSK_MID[2] - DUSK_TOP[2]) * t)
        yy0 = ph * i // bands
        yy1 = ph * (i + 1) // bands
        p.rectangle([0, yy0, pw, yy1], fill=(r, g, b))
    # Low warm haze near the horizon.
    p.rectangle([0, ph - 26, pw, ph], fill=DUSK_LOW)
    # Buildings: fixed silhouettes, heights vary left to right.
    heights = [0.34, 0.50, 0.40, 0.58, 0.46, 0.62, 0.52, 0.38, 0.56, 0.44]
    bw = pw // len(heights)
    for i, hfrac in enumerate(heights):
        bx0 = i * bw
        bx1 = bx0 + bw - 3
        by0 = ph - int(ph * hfrac)
        p.rectangle([bx0, by0, bx1, ph], fill=NAVY)
        # A few lit windows.
        for wy in range(by0 + 14, ph - 10, 26):
            for wx in range(bx0 + 8, bx1 - 8, 18):
                if (wx + wy) % 52 < 18:
                    p.rectangle([wx, wy, wx + 5, wy + 7],
                                fill=(240, 205, 120))
    # Strike glow on the tallest building (index 5).
    gx = 5 * bw + bw // 2
    gy = ph - int(ph * 0.62)
    for rad, col in ((36, (232, 122, 42, 90)), (24, GLOW), (13, (255, 190, 90))):
        p.ellipse([gx - rad, gy - rad, gx + rad, gy + rad], fill=col)
    # Smoke plume rising from the strike point, kept inside the panel.
    plume = [(gx - 4, gy - 18, 15), (gx + 7, gy - 34, 20),
             (gx - 2, gy - 50, 24)]
    for px, py, pr in plume:
        p.ellipse([px - pr, py - pr, px + pr, py + pr], fill=SMOKE)
    # Caption inside the panel, bottom-left.
    p.text((12, ph - 30), "KYIV, UKRAINE",
           font=SANS_BOLD(20), fill=(255, 255, 255))
    return panel


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img, "RGBA")

    # ---- Masthead -------------------------------------------------------
    rule(draw, 34, 4)
    rule(draw, 42, 1)
    draw_centered(draw, W // 2, 52, "THE WORLD", SERIF_BOLD(96))
    draw_centered(draw, W // 2, 168, "THURSDAY, 3 DECEMBER 2026",
                  SANS_BOLD(30))
    rule(draw, 212, 2)

    # ---- Lead story -----------------------------------------------------
    y = 232
    draw.text((MARGIN, y), "UKRAINE  ·  WAR IN EUROPE",
              font=SANS_BOLD(24), fill=RED)
    y += 34
    headline = "KYIV MALL HIT AS RUSSIAN STRIKES KILL DOZENS"
    hlines = wrap(draw, headline, SERIF_BOLD(54), W - 2 * MARGIN)
    for line in hlines:
        draw.text((MARGIN, y), line, font=SERIF_BOLD(54), fill=INK)
        y += 58
    y += 4
    dek = ("Four dead as a missile strikes a shopping centre in Obolon. "
           "At least 25 more were killed across Ukraine in two days of "
           "attacks that also damaged the German embassy and Kyiv's "
           "opera house.")
    for line in wrap(draw, dek, SANS(25), W - 2 * MARGIN):
        draw.text((MARGIN, y), line, font=SANS(25), fill=INK)
        y += 30
    y += 8
    panel_y0, panel_y1 = y, y + 200
    panel = draw_skyline(draw, MARGIN, panel_y0, W - MARGIN, panel_y1)
    img.paste(panel, (MARGIN, panel_y0))
    y = panel_y1 + 12
    rule(draw, y, 2)
    y += 12

    # ---- Secondary stories, three columns -------------------------------
    cols = [
        ("HORMUZ  ·  MIDDLE EAST", RED,
         "Tanker hits mine in Strait of Hormuz",
         "An oil tanker exploded and caught fire on a sea mine in "
         "the Strait of Hormuz, Iran\u2019s Guards said."),
        ("MARKETS  ·  CRYPTO", (22, 110, 70),
         "Bitcoin plunges 10% on encryption fears",
         "Bitcoin fell to about $52,900 after tech firms warned about "
         "encryption risks. Gold jumped as investors sought safety."),
        ("NEPAL  ·  DISASTER", (120, 72, 20),
         "Nepal flood toll nearly doubles to 5,366",
         "Nepal declared thousands of missing flood victims dead, "
         "letting families obtain death certificates."),
    ]
    col_w = (W - 2 * MARGIN - 2 * 28) // 3
    for i, (kicker, kcolor, head, body) in enumerate(cols):
        cx = MARGIN + i * (col_w + 28)
        cy = y
        draw.text((cx, cy), kicker, font=SANS_BOLD(19), fill=kcolor)
        cy += 28
        for line in wrap(draw, head, SERIF_BOLD(29), col_w):
            draw.text((cx, cy), line, font=SERIF_BOLD(29), fill=INK)
            cy += 36
        cy += 4
        for line in wrap(draw, body, SANS(20), col_w):
            draw.text((cx, cy), line, font=SANS(20), fill=GREY)
            cy += 25
        if i < 2:
            draw.line([cx + col_w + 14, y, cx + col_w + 14, y + 232],
                      fill=(180, 175, 160), width=1)

    # ---- Footer ---------------------------------------------------------
    rule(draw, H - 56, 2)
    draw_centered(draw, W // 2, H - 44,
                  "THE WORLD  ·  3 DECEMBER 2026  ·  FOUR STORIES FROM ONE DAY",
                  SANS_BOLD(19), fill=GREY)

    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    img.save(out, "PNG")
    print("wrote", out, img.size)


if __name__ == "__main__":
    main()
