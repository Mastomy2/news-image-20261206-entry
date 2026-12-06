#!/usr/bin/env python3
"""Draw the Sunday 6 December 2026 world-news poster.

Renders one 1024x1024 PNG broadsheet front page (image.png) from the
13 verified stories in NEWS.md: two featured stories with illustrations,
a "tonight" strip of four events still to come, and a briefs band.
Pure Pillow drawing (flat shapes + text) so the output is deterministic:
running it twice writes identical bytes.

Run:  python3 draw_poster.py   # writes image.png next to this file
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "image.png")

W, H = 1024, 1024
PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
NAVY_LT = (38, 58, 96)
RED = (185, 28, 28)
GOLD = (201, 162, 39)
SKY = (127, 179, 213)
SEA = (46, 111, 142)
SEA_DK = (28, 80, 110)
SAND = (222, 196, 150)
SAND_DK = (196, 164, 110)
GREY = (110, 110, 105)
RULE = (180, 172, 150)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, width):
    """Greedy word wrap; returns a list of lines fitting `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, text, fnt, color, width, leading=None):
    """Draw wrapped paragraph; returns y just below the last line."""
    leading = leading or int(fnt.size * 1.28)
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def headline(draw, x, y, text, fnt, color, width, leading=None):
    return para(draw, x, y, text, fnt, color, width, leading)


def rule(draw, x, y, w, color=RULE, width=2):
    draw.line([(x, y), (x + w, y)], fill=color, width=width)


def tag(draw, x, y, text, bg=RED, fg=(255, 255, 255), size=15):
    fnt = F_SANS_B(size)
    tw = draw.textlength(text, font=fnt)
    pad = 8
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 12],
                           radius=4, fill=bg)
    draw.text((x + pad, y + 5), text, font=fnt, fill=fg)
    return x + tw + pad * 2


def draw_jet_scene(draw, x, y, w, h):
    """F-16 silhouette over a strait, drone boat below. Flat shapes."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    # sun
    draw.ellipse([x + w - 78, y + 14, x + w - 26, y + 66], fill=(250, 214, 120))
    # distant coast
    draw.polygon([(x, y + h * 0.52), (x + w * 0.30, y + h * 0.38),
                  (x + w * 0.55, y + h * 0.52), (x + w, y + h * 0.44),
                  (x + w, y + h * 0.52)], fill=(122, 148, 122))
    # sea
    draw.rectangle([x, y + h * 0.52, x + w, y + h], fill=SEA)
    draw.rectangle([x, y + h * 0.52, x + w, y + h * 0.56], fill=SEA_DK)
    # wave lines
    for i, wy in enumerate((0.62, 0.72, 0.84)):
        yy = y + h * wy
        draw.arc([x + 18 + i * 40, yy - 6, x + 90 + i * 40, yy + 6],
                 start=180, end=360, fill=(210, 230, 240), width=2)
    # drone boat
    bx, by = x + w * 0.58, y + h * 0.70
    draw.polygon([(bx, by), (bx + 74, by), (bx + 62, by + 16),
                  (bx + 12, by + 16)], fill=(40, 44, 52))
    draw.rectangle([bx + 26, by - 12, bx + 48, by], fill=(40, 44, 52))
    draw.line([(bx + 37, by - 12), (bx + 37, by - 24)], fill=(40, 44, 52), width=3)
    # jet silhouette (side view, nose right)
    jx, jy = x + w * 0.10, y + h * 0.30
    jet = [(jx, jy + 10), (jx + 26, jy + 2), (jx + 96, jy + 6),
           (jx + 150, jy + 10), (jx + 158, jy + 14), (jx + 96, jy + 18),
           (jx + 60, jy + 26), (jx + 30, jy + 34), (jx + 12, jy + 30),
           (jx + 22, jy + 18)]
    draw.polygon(jet, fill=(35, 38, 46))
    draw.polygon([(jx + 66, jy + 8), (jx + 92, jy - 12), (jx + 100, jy + 8)],
                 fill=(35, 38, 46))
    draw.polygon([(jx + 40, jy + 26), (jx + 58, jy + 44), (jx + 70, jy + 26)],
                 fill=(35, 38, 46))
    # motion dashes
    for i in range(3):
        dx = jx - 18 - i * 26
        draw.line([(dx, jy + 12), (dx + 14, jy + 12)], fill=(255, 255, 255), width=3)


def draw_sanaa_scene(draw, x, y, w, h):
    """Desert city at dusk, rocket rising, burst above the rooftops."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 190, 130))
    draw.ellipse([x + 18, y + 12, x + 66, y + 60], fill=(250, 220, 150))
    # skyline: flat roofs, one dome, one minaret
    base = y + h * 0.66
    draw.rectangle([x, base, x + w, y + h], fill=(120, 92, 66))
    for bx, bw, bh in ((0.02, 0.20, 0.42), (0.24, 0.16, 0.55), (0.42, 0.22, 0.36),
                       (0.66, 0.14, 0.50), (0.82, 0.16, 0.44)):
        draw.rectangle([x + w * bx, base - h * bh, x + w * (bx + bw), base],
                       fill=(94, 70, 48))
    # dome
    draw.pieslice([x + w * 0.44, base - h * 0.62, x + w * 0.60, base - h * 0.30],
                  start=180, end=360, fill=(94, 70, 48))
    # minaret
    draw.rectangle([x + w * 0.70, base - h * 0.78, x + w * 0.735, base],
                   fill=(94, 70, 48))
    draw.polygon([(x + w * 0.69, base - h * 0.78), (x + w * 0.745, base - h * 0.78),
                  (x + w * 0.7175, base - h * 0.92)], fill=(94, 70, 48))
    # rocket trail + burst
    rx, ry = x + w * 0.52, y + h * 0.42
    draw.line([(x + w * 0.30, y + h * 0.60), (rx, ry)], fill=(255, 255, 255), width=3)
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        x2 = rx + 26 * math.cos(a)
        y2 = ry + 26 * math.sin(a)
        draw.line([(rx, ry), (x2, y2)], fill=(255, 196, 60), width=4)
    draw.ellipse([rx - 12, ry - 12, rx + 12, ry + 12], fill=(255, 220, 110))
    # rocket body
    draw.polygon([(rx - 34, ry + 52), (rx - 22, ry + 34), (rx - 16, ry + 52)],
                 fill=(60, 60, 60))


def masthead(draw):
    draw.rectangle([0, 0, W, 118], fill=NAVY)
    draw.rectangle([0, 118, W, 124], fill=GOLD)
    draw.text((24, 12), "THE WORLD IN ONE DAY", font=F_SANS_B(21), fill=GOLD)
    draw.text((24, 38), "SUNDAY 6 DECEMBER 2026",
              font=F_SERIF_B(46), fill=(255, 255, 255))
    right = "ONE IMAGE  •  ONE DAY  •  THE WHOLE WORLD"
    tw = draw.textlength(right, font=F_SANS_B(15))
    draw.text((W - 24 - tw, 18), right, font=F_SANS_B(15), fill=(200, 210, 230))
    sub = "The day's world news, drawn in one picture — 6 December 2026"
    tw = draw.textlength(sub, font=F_SANS(15))
    draw.text((W - 24 - tw, 88), sub, font=F_SANS(15), fill=(200, 210, 230))


def lead_story(draw):
    x, y, w = 24, 136, 616
    draw_jet_scene(draw, x, y, w, 130)
    ty = y + 142
    tag(draw, x, ty, "LEAD  •  WASHINGTON")
    ty += 38
    ty = headline(draw, x, ty, "WAS IT FRIENDLY FIRE?",
                  F_SERIF_B(36), INK, w, leading=40)
    ty = para(draw, x, ty + 6,
              "The U.S. is investigating whether another American jet shot "
              "down its own F-16 near the Strait of Hormuz on Friday. The "
              "pilot is safe — pulled from the sea by a drone boat — and "
              "Iran claims it recovered that boat.",
              F_SANS(17), INK, w, leading=22)
    draw.text((x, ty + 8), "Wall Street Journal  •  6 December",
              font=F_SANS(13), fill=GREY)


def second_story(draw):
    x, y, w = 656, 136, 320
    draw_sanaa_scene(draw, x, y, w, 130)
    ty = y + 142
    tag(draw, x, ty, "MIDDLE EAST")
    ty += 38
    ty = headline(draw, x, ty, "COALITION HITS HOUTHI LAUNCH SITE",
                  F_SERIF_B(27), INK, w, leading=31)
    ty = para(draw, x, ty + 6,
              "After Saturday's strike on a pier at Saudi Arabia's Farasan "
              "port, the coalition says it destroyed a Houthi missile launch "
              "platform in Sanaa. Strikes continue.",
              F_SANS(16), INK, w, leading=21)
    draw.text((x, ty + 8), "Arab News, Sunday  •  6 December",
              font=F_SANS(13), fill=GREY)


def tonight_strip(draw):
    x, y, w = 24, 572, 976
    draw.rectangle([x, y, x + w, y + 144], fill=NAVY)
    draw.text((x + 16, y + 10), "TONIGHT — STILL TO COME",
              font=F_SANS_B(17), fill=GOLD)
    items = [
        ("WALL STREET", "US stocks start trading 23 hours a day, five days a week.",
         "DUE 21:00 ET"),
        ("GAMBIA", "Marble-vote count ends: official result of Barrow's bid for a third term.",
         "DUE TONIGHT"),
        ("FORMULA 1", "Season finale in Abu Dhabi — Hadjar on pole for his first win.",
         "DUE 17:00 LOCAL"),
        ("FOOTBALL", "North London derby: Tottenham host Arsenal; Newcastle v Sunderland.",
         "DUE TODAY"),
    ]
    col_w = (w - 32) / 4
    for i, (kicker, body, due) in enumerate(items):
        cx = x + 16 + i * col_w
        if i:
            draw.line([(cx - 8, y + 40), (cx - 8, y + 132)], fill=NAVY_LT, width=2)
        draw.text((cx, y + 38), kicker, font=F_SANS_B(15), fill=GOLD)
        by = para(draw, cx, y + 60, body, F_SANS(14.5), (235, 238, 245),
                  col_w - 18, leading=19)
        draw.text((cx, y + 118), due, font=F_SANS_B(13), fill=(255, 255, 255))


def briefs_band(draw):
    x, y = 24, 730
    draw.text((x, y), "THE REST OF THE DAY",
              font=F_SANS_B(18), fill=NAVY)
    rule(draw, x, y + 30, 976, color=NAVY, width=3)
    briefs = [
        ("EU & NATO urge Russia to open Ukraine peace talks now.",
         "Allies press Moscow as winter sets in."),
        ("Rights groups call the firing-squad execution “barbaric”.",
         "First US military execution in 65 years was on Saturday."),
        ("Heatwave puts south-east Australia on bushfire alert.",
         "Fire crews on standby as temperatures climb."),
        ("NYT: China-linked hackers used AI to breach US agencies.",
         "Beijing-linked intrusions reported by the Times."),
        ("Dutch court jails Syrian man 12 years for ISIS leadership.",
         "The Hague hands down the sentence today."),
        ("Belarus plans amnesty for women prisoners — not political cases.",
         "Families to be reunited; dissenters excluded."),
    ]
    col_w = 478
    for i, (head, body) in enumerate(briefs):
        cx = x + (i % 2) * (col_w + 20)
        cy = y + 46 + (i // 2) * 56
        draw.rectangle([cx, cy + 4, cx + 10, cy + 14], fill=RED)
        para(draw, cx + 18, cy, head, F_SANS_B(15), INK, col_w - 18, leading=19)
        draw.text((cx + 18, cy + 38), body, font=F_SANS(13.5), fill=(70, 70, 66))


def footer(draw):
    rule(draw, 24, 946, 976, color=RULE, width=2)
    draw.text((24, 958),
              "Sources: Wall Street Journal, Arab News, Xinhua, AP, Reuters, Formula 1, "
              "Premier League, New York Times.  •  Compiled 6 Dec 2026, 10:45 WITA (02:45 UTC).",
              font=F_SANS(12.5), fill=GREY)
    draw.text((24, 980),
              "Every story happened, was first reported, or is confirmed scheduled for "
              "Sunday 6 December 2026. See NEWS.md for sources and dates.",
              font=F_SANS(12.5), fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    lead_story(draw)
    second_story(draw)
    tonight_strip(draw)
    briefs_band(draw)
    footer(draw)
    img.save(OUT, format="PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
