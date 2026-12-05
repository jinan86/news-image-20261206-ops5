#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Draws a single newspaper-style front page (1024x1024 PNG) summing up the
world news of Sunday 6 December 2026, as reported by the time this program
was built. Every story names its news source and the date 6 December 2026.

Pure Python 3 standard library + Pillow. No network access. Deterministic:
running it twice produces byte-identical output.
"""

import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------------------
# Page constants
# ---------------------------------------------------------------------------

W, H = 1024, 1024
OUT = "/output/entry.png"

PAPER = (246, 241, 229)      # warm newsprint
INK = (26, 26, 26)           # near-black text
RED = (163, 22, 33)          # masthead / kicker red
MUTED = (107, 98, 87)        # grey-brown secondary text
RULE = (26, 26, 26)
CARD_LINE = (201, 191, 168)  # card borders
SKY = (205, 226, 235)
SKY2 = (232, 240, 244)

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def load_font(name, size):
    """Load a DejaVu font: prefer the copy shipped in ./fonts, then the
    system font directories, then Pillow's built-in bitmap font."""
    candidates = [
        os.path.join(FONT_DIR, name),
        os.path.join("/usr/share/fonts/truetype/dejavu", name),
        os.path.join("/usr/share/fonts/truetype/liberation", name),
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"


def fonts():
    return {
        "masthead": load_font(SERIF_B, 54),
        "sub": load_font(SERIF, 20),
        "topbar": load_font(SANS_B, 15),
        "kicker": load_font(SANS_B, 15),
        "lead_head": load_font(SERIF_B, 42),
        "head": load_font(SERIF_B, 24),
        "head2": load_font(SERIF_B, 25),
        "body": load_font(SERIF, 20),
        "body_sm": load_font(SERIF, 17),
        "source": load_font(SANS_B, 13),
        "strip": load_font(SERIF, 17),
        "footer": load_font(SANS, 14),
    }


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, font, max_w, lh, fill=INK):
    """Draw a wrapped paragraph; return the y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, font, max_w):
        draw.text((x, y), line, font=font, fill=fill)
        y += lh
    return y


def block_height(draw, text, font, max_w, lh):
    return len(wrap(draw, text, font, max_w)) * lh


def hline(draw, y, x0, x1, fill=RULE, width=2):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------------------
# Small drawn scenes (flat vector-style illustrations)
# ---------------------------------------------------------------------------

def scene_mine(draw, box):
    """Desert copper-mine scene for the lead story: Reko Diq, Balochistan."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY2)
    draw.ellipse([x1 - 78, y0 + 14, x1 - 28, y0 + 64], fill=(233, 196, 90))
    draw.polygon([(x0, y1 - 90), (x0 + 90, y1 - 170), (x0 + 180, y1 - 100),
                  (x0 + 260, y1 - 185), (x1, y1 - 105), (x1, y1 - 90)],
                 fill=(178, 164, 138))
    draw.polygon([(x0, y1 - 70), (x0 + 120, y1 - 130), (x0 + 230, y1 - 75),
                  (x1, y1 - 120), (x1, y1 - 70)], fill=(141, 118, 88))
    draw.rectangle([x0, y1 - 70, x1, y1], fill=(198, 164, 110))
    draw.rectangle([x0, y1 - 70, x1, y1 - 64], fill=(170, 134, 84))
    bx, by = x1 - 118, y1 - 196
    draw.polygon([(bx, by + 126), (bx + 26, by), (bx + 62, by),
                  (bx + 88, by + 126)], fill=(74, 60, 46))
    draw.polygon([(bx + 26, by), (bx + 62, by), (bx + 56, by + 26),
                  (bx + 32, by + 26)], fill=(52, 42, 32))
    for k in range(4):
        yy = by + 34 + k * 26
        draw.line([(bx + 8 + k * 2, yy), (bx + 80 - k * 2, yy + 22)],
                  fill=(52, 42, 32), width=3)
        draw.line([(bx + 80 - k * 2, yy), (bx + 8 + k * 2, yy + 22)],
                  fill=(52, 42, 32), width=3)
    draw.ellipse([bx + 30, by - 6, bx + 58, by + 22], outline=(52, 42, 32),
                 width=4)
    draw.rectangle([x0 + 26, y1 - 118, x0 + 96, y1 - 70], fill=(122, 100, 74))
    draw.rectangle([x0 + 34, y1 - 132, x0 + 88, y1 - 118], fill=(96, 78, 56))
    draw.rectangle([x0 + 150, y1 - 102, x0 + 205, y1 - 70], fill=(140, 112, 74))
    draw.ellipse([x0 + 158, y1 - 84, x0 + 172, y1 - 70], fill=(52, 42, 32))
    draw.ellipse([x0 + 184, y1 - 84, x0 + 198, y1 - 70], fill=(52, 42, 32))
    draw.rectangle(box, outline=CARD_LINE, width=1)


def scene_chess(draw, box):
    """Chessboard with king and queen for the World Championship."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    draw.rectangle(box, fill=(238, 228, 205))
    s = h // 8
    bx, by = x0 + 8, y0 + (h - 8 * s) // 2
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                draw.rectangle([bx + c * s, by + r * s,
                                bx + (c + 1) * s, by + (r + 1) * s],
                               fill=(92, 74, 52))
    # black queen silhouette (right side)
    px = x1 - 112
    top = y0 + 6
    draw.ellipse([px + 8, top, px + 32, top + 22], fill=(40, 32, 26))
    draw.polygon([(px + 5, top + 22), (px + 35, top + 22), (px + 28, top + 44),
                  (px + 12, top + 44)], fill=(40, 32, 26))
    draw.rectangle([px + 1, top + 44, px + 39, top + 52], fill=(40, 32, 26))
    # white king silhouette
    qx = x1 - 58
    draw.ellipse([qx + 8, top, qx + 32, top + 22], fill=(250, 248, 240),
                 outline=(40, 32, 26), width=2)
    draw.line([(qx + 20, top - 4), (qx + 20, top + 8)], fill=(40, 32, 26),
              width=3)
    draw.line([(qx + 14, top + 2), (qx + 26, top + 2)], fill=(40, 32, 26),
              width=3)
    draw.polygon([(qx + 5, top + 22), (qx + 35, top + 22), (qx + 28, top + 44),
                  (qx + 12, top + 44)], fill=(250, 248, 240),
                 outline=(40, 32, 26))
    draw.rectangle([qx + 1, top + 44, qx + 39, top + 52], fill=(250, 248, 240),
                   outline=(40, 32, 26))
    draw.rectangle(box, outline=CARD_LINE, width=1)


def scene_forest(draw, box):
    """Pine forest for the John Wayne forest renaming."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    draw.rectangle(box, fill=SKY)
    draw.ellipse([x1 - 46, y0 + 6, x1 - 20, y0 + 32], fill=(240, 214, 120))
    # three pines, sized to the box
    for fx, fh in ((0.16, 0.62), (0.50, 0.85), (0.82, 0.68)):
        tx = x0 + int(fx * (x1 - x0))
        top = y1 - 6 - int(fh * h)
        w1 = int(0.13 * (x1 - x0))
        w2 = int(0.16 * (x1 - x0))
        draw.rectangle([tx - 4, y1 - 18, tx + 4, y1 - 4], fill=(90, 62, 34))
        draw.polygon([(tx, top), (tx - w1, top + int(0.45 * h)),
                      (tx + w1, top + int(0.45 * h))], fill=(34, 96, 52))
        draw.polygon([(tx, top + int(0.22 * h)), (tx - w2, y1 - 6),
                      (tx + w2, y1 - 6)], fill=(26, 78, 42))
    draw.rectangle([x0, y1 - 6, x1, y1], fill=(74, 102, 58))
    draw.rectangle(box, outline=CARD_LINE, width=1)


def scene_temple(draw, box):
    """Temple tower (gopuram) for the Modi story, sized to the box."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    draw.rectangle(box, fill=(248, 226, 188))
    draw.ellipse([x0 + 14, y0 + 8, x0 + 44, y0 + 38], fill=(240, 190, 90))
    cx = (x0 + x1) // 2
    step = max(7, (h - 26) // 5)
    widths = [0.52, 0.44, 0.36, 0.28, 0.20]
    y = y1 - 12
    for frac in widths:
        w = int(frac * (x1 - x0))
        draw.rectangle([cx - w // 2, y - step, cx + w // 2, y],
                       fill=(178, 96, 52))
        draw.rectangle([cx - w // 2, y - step, cx + w // 2, y - step + 3],
                       fill=(214, 140, 80))
        y -= step
    # dome + finial
    draw.ellipse([cx - 12, y - 12, cx + 12, y + 4], fill=(214, 140, 80))
    draw.line([(cx, y - 20), (cx, y - 10)], fill=(140, 70, 30), width=3)
    draw.ellipse([cx - 3, y - 25, cx + 3, y - 19], fill=(214, 140, 80))
    draw.rectangle([x0 + 30, y1 - 12, x1 - 30, y1 - 5], fill=(140, 70, 30))
    draw.rectangle(box, outline=CARD_LINE, width=1)


def scene_football(draw, box):
    """Football pitch with a ball for derby Sunday."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(46, 125, 62))
    for i in range(6):
        if i % 2 == 0:
            draw.rectangle([x0 + i * (x1 - x0) // 6, y0,
                            x0 + (i + 1) * (x1 - x0) // 6, y1],
                           fill=(56, 138, 70))
    draw.rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], outline=(250, 250, 250),
                   width=2)
    cx = (x0 + x1) // 2
    draw.line([(cx, y0 + 6), (cx, y1 - 6)], fill=(250, 250, 250), width=2)
    draw.ellipse([cx - 26, (y0 + y1) // 2 - 26, cx + 26, (y0 + y1) // 2 + 26],
                 outline=(250, 250, 250), width=2)
    bx, by = x1 - 34, y1 - 34
    draw.ellipse([bx - 15, by - 15, bx + 15, by + 15], fill=(250, 250, 250),
                 outline=(30, 30, 30), width=2)
    draw.polygon([(bx, by - 7), (bx + 7, by - 2), (bx + 4, by + 7),
                  (bx - 4, by + 7), (bx - 7, by - 2)], fill=(30, 30, 30))
    draw.rectangle(box, outline=CARD_LINE, width=1)


def scene_ballot(draw, box):
    """Ballot box for the Guinea-Bissau story."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 226, 210))
    cx = (x0 + x1) // 2
    draw.polygon([(cx - 26, y0 + 6), (cx + 26, y0 + 6), (cx + 20, y0 + 66),
                  (cx - 20, y0 + 66)], fill=(255, 255, 255),
                 outline=(60, 60, 60))
    draw.line([(cx - 12, y0 + 26), (cx + 12, y0 + 26)], fill=(120, 120, 120),
              width=2)
    draw.line([(cx - 12, y0 + 38), (cx + 12, y0 + 38)], fill=(120, 120, 120),
              width=2)
    draw.line([(cx - 8, y0 + 50), (cx - 2, y0 + 58), (cx + 10, y0 + 42)],
              fill=(163, 22, 33), width=4)
    draw.rectangle([x0 + 26, y0 + 66, x1 - 26, y1 - 12], fill=(52, 84, 140))
    draw.rectangle([x0 + 26, y0 + 66, x1 - 26, y0 + 80], fill=(40, 66, 112))
    draw.rectangle([cx - 34, y0 + 70, cx + 34, y0 + 76], fill=(232, 226, 210))
    draw.rectangle(box, outline=CARD_LINE, width=1)


# ---------------------------------------------------------------------------
# Cards: measure first, then draw, so nothing ever overlaps
# ---------------------------------------------------------------------------

SCENE_H = 58  # illustration strip height on the three small cards


def card_height(draw, F, w, headline, body):
    h = SCENE_H + 8 + 19 + 4
    h += block_height(draw, headline, F["head"], w - 20, 27) + 4
    h += block_height(draw, body, F["body_sm"], w - 20, 21) + 8
    h += 16  # source line
    return h


def draw_card(draw, F, x, y, w, h, kicker, headline, body, source, scene):
    draw.rectangle([x, y, x + w, y + h], outline=CARD_LINE, width=1)
    scene(draw, (x + 1, y + 1, x + w - 1, y + SCENE_H))
    ty = y + SCENE_H + 8
    draw.text((x + 10, ty), kicker, font=F["kicker"], fill=RED)
    ty += 19 + 4
    ty = para(draw, (x + 10, ty), headline, F["head"], w - 20, 27)
    ty += 4
    para(draw, (x + 10, ty), body, F["body_sm"], w - 20, 21)
    draw.text((x + 10, y + h - 20), source, font=F["source"], fill=MUTED)


def wide_card_height(draw, F, w, headline, body):
    tw = w - 150 - 22
    h = 12 + 19 + 4
    h += block_height(draw, headline, F["head2"], tw, 28) + 5
    h += block_height(draw, body, F["body_sm"], tw, 21) + 8
    h += 16
    return h


def draw_wide_card(draw, F, x, y, w, h, kicker, headline, body, source, scene):
    draw.rectangle([x, y, x + w, y + h], outline=CARD_LINE, width=1)
    iw = 150
    scene(draw, (x + 1, y + 1, x + iw, y + h - 29))
    tx = x + iw + 12
    tw = w - iw - 22
    ty = y + 12
    draw.text((tx, ty), kicker, font=F["kicker"], fill=RED)
    ty += 19 + 4
    ty = para(draw, (tx, ty), headline, F["head2"], tw, 28)
    ty += 5
    para(draw, (tx, ty), body, F["body_sm"], tw, 21)
    draw.text((x + 10, y + h - 20), source, font=F["source"], fill=MUTED)


# ---------------------------------------------------------------------------
# Page layout (flowing y-cursor; every block measured before it is drawn)
# ---------------------------------------------------------------------------

def build():
    F = fonts()
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    M = 30
    R = W - M
    y = 22

    # ---- top bar ------------------------------------------------------
    draw.text((M, y), "SUNDAY 6 DECEMBER 2026", font=F["topbar"], fill=INK)
    right = "ONE PAGE  ·  SIX STORIES"
    draw.text((R - draw.textlength(right, font=F["topbar"]), y), right,
              font=F["topbar"], fill=INK)
    y += 24
    hline(draw, y, M, R, width=2)
    y += 8

    # ---- masthead -----------------------------------------------------
    title = "THE SUNDAY EDITION"
    tw = draw.textlength(title, font=F["masthead"])
    draw.text(((W - tw) / 2, y), title, font=F["masthead"], fill=INK)
    y += 62
    sub = "The world's news of Sunday 6 December 2026 — in one page"
    sw = draw.textlength(sub, font=F["sub"])
    draw.text(((W - sw) / 2, y), sub, font=F["sub"], fill=MUTED)
    y += 24
    hline(draw, y, M, R, width=3)
    y += 5
    hline(draw, y, M, R, width=1)
    y += 10

    # ---- lead story ---------------------------------------------------
    lead_y = y
    draw.text((M, y), "PAKISTAN  ·  LEAD STORY", font=F["kicker"], fill=RED)
    y += 22
    y = para(draw, (M, y), "EIGHT DEAD IN PAKISTAN MINE SIEGE",
             F["lead_head"], 600, 45)
    y += 8
    body = ("Militants stormed the Reko Diq copper mine in Balochistan on "
            "Thursday, taking about 30 staff hostage. The BBC reported "
            "today that eight people were killed, among them three foreign "
            "nationals.")
    y = para(draw, (M, y), body, F["body"], 600, 24)
    y += 6
    draw.text((M, y), "Source: BBC News — 6 December 2026",
              font=F["source"], fill=MUTED)
    lead_bottom = y + 18
    scene_mine(draw, (652, lead_y, R, lead_bottom))
    y = lead_bottom + 8
    hline(draw, y, M, R, width=2)
    y += 8

    # ---- row 1: three cards -------------------------------------------
    cw = 304
    gap = 26
    cards = [
        ("SPORT  ·  CHESS",
         "Must-win day for Gukesh",
         "Game 10 starts at 3pm in Geneva. The champion, on White, "
         "trails 3\u00bd\u20135\u00bd.",
         "Source: Chess.com — 6 December 2026", scene_chess),
        ("UNITED STATES",
         "Trump renames a forest for John Wayne",
         "The president renamed California's San Bernardino National "
         "Forest after the film star.",
         "Source: BBC News — 6 December 2026", scene_forest),
        ("INDIA",
         "Modi ends police meet, visits Madurai",
         "He wraps up the 61st police chiefs' conference in Tirupati, "
         "then prays at a Madurai temple at 4:45pm.",
         "Source: PIB — 6 December 2026",
         scene_temple),
    ]
    rh = max(card_height(draw, F, cw, head, body)
             for _, head, body, _, _ in cards)
    for i, (kicker, head, body, source, scene) in enumerate(cards):
        draw_card(draw, F, M + i * (cw + gap), y, cw, rh, kicker, head,
                  body, source, scene)
    y += rh + 8
    hline(draw, y, M, R, width=2)
    y += 8

    # ---- row 2: two wide cards ----------------------------------------
    ww = 469
    wide = [
        ("SPORT  ·  FOOTBALL",
         "Derby Sunday: Arsenal visit Spurs",
         "Tottenham host Arsenal in the North London derby at 4:30pm, "
         "after Newcastle meet Sunderland and Everton face Fulham.",
         "Source: Premier League — 6 December 2026", scene_football),
        ("AFRICA",
         "No vote today in Guinea-Bissau",
         "Due to vote today, the polls were pushed to November 2028 by "
         "military rulers. The AU warns the delay threatens civilian "
         "rule.",
         "Source: Reuters / AP — 6 December 2026",
         scene_ballot),
    ]
    rh2 = max(wide_card_height(draw, F, ww, head, body)
              for _, head, body, _, _ in wide)
    for i, (kicker, head, body, source, scene) in enumerate(wide):
        draw_wide_card(draw, F, M + i * (ww + gap), y, ww, rh2, kicker,
                       head, body, source, scene)
    y += rh2 + 8
    hline(draw, y, M, R, width=2)
    y += 6

    # ---- also today strip ---------------------------------------------
    draw.text((M, y), "ALSO TODAY", font=F["kicker"], fill=RED)
    strip = ("Manchester Airport station shuts for 29 hours as Network Rail "
             "starts a \u00a3115m upgrade  ·  Bangkok's Grand Palace closes "
             "for a royal procession rehearsal  ·  Sources: Network Rail / "
             "Thai Government — 6 December 2026")
    y = para(draw, (M + 118, y), strip, F["strip"], R - M - 118, 22)
    y += 6

    # ---- footer -------------------------------------------------------
    foot = ("Every story on this page was reported on Sunday 6 December 2026. "
            "Sources are named on each card.")
    fw = draw.textlength(foot, font=F["footer"])
    draw.text(((W - fw) / 2, y), foot, font=F["footer"], fill=MUTED)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG")
    return OUT


if __name__ == "__main__":
    path = build()
    print("wrote", path)
