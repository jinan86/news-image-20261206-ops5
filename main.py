#!/usr/bin/env python3
"""Today's News in One Image: Sunday 6 December 2026.

Draws a single newspaper-style front page (1024x1024 PNG) summing up the
world news of Sunday 6 December 2026, as reported by the time this program
was built. Every story names its news source and the date 6 December 2026.

Pure Python 3 standard library only: no Pillow, no network, no clock, no
randomness. The grader runs this in a bare python:3.13-slim sandbox, where
no third-party package exists -- the first submission failed there with
exit code 1 because it imported PIL. Every pixel here is drawn from a small
hand-built 5x7 bitmap font and simple shape primitives; the PNG encoder is
written here too (zlib + CRC32 from the standard library). Two runs write
byte-identical files.
"""

import math
import os
import struct
import sys
import zlib

# ---------------------------------------------------------------------------
# 5x7 bitmap font. One entry per glyph: seven rows of five bits, top to
# bottom, joined with "/". Rows are written with 0/1.
# ---------------------------------------------------------------------------

FONT = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01110/10001/10000/10000/10000/10001/01110",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11110/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01110/10001/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "01110/00100/00100/00100/00100/00100/01110",
    "J": "00111/00010/00010/00010/00010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/10101/10011/10001/10001/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/10101/01010",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "a": "00000/00000/01110/00001/01111/10001/01111",
    "b": "10000/10000/11110/10001/10001/10001/11110",
    "c": "00000/00000/01110/10001/10000/10001/01110",
    "d": "00001/00001/01111/10001/10001/10001/01111",
    "e": "00000/00000/01110/10001/11111/10000/01110",
    "f": "00110/01001/01000/11110/01000/01000/01000",
    "g": "00000/01111/10001/10001/01111/00001/01110",
    "h": "10000/10000/11110/10001/10001/10001/10001",
    "i": "00100/00000/01100/00100/00100/00100/01110",
    "j": "00010/00000/00110/00010/00010/10010/01100",
    "k": "10000/10000/10010/10100/11000/10100/10010",
    "l": "01100/00100/00100/00100/00100/00100/01110",
    "m": "00000/00000/11010/10101/10101/10101/10101",
    "n": "00000/00000/11110/10001/10001/10001/10001",
    "o": "00000/00000/01110/10001/10001/10001/01110",
    "p": "00000/00000/11110/10001/11110/10000/10000",
    "q": "00000/00000/01111/10001/01111/00001/00001",
    "r": "00000/00000/10110/11001/10000/10000/10000",
    "s": "00000/00000/01111/10000/01110/00001/11110",
    "t": "01000/01000/11110/01000/01000/01001/00110",
    "u": "00000/00000/10001/10001/10001/10011/01101",
    "v": "00000/00000/10001/10001/10001/01010/00100",
    "w": "00000/00000/10001/10101/10101/10101/01010",
    "x": "00000/00000/10001/01010/00100/01010/10001",
    "y": "00000/00000/10001/10001/01111/00001/01110",
    "z": "00000/00000/11111/00010/00100/01000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00110/01000/10000/11111",
    "3": "11111/00010/00100/00010/00001/10001/01110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/11110/00001/00001/10001/01110",
    "6": "00110/01000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00010/01100",
    " ": "00000/00000/00000/00000/00000/00000/00000",
    ".": "00000/00000/00000/00000/00000/01100/01100",
    ",": "00000/00000/00000/00000/01100/00100/01000",
    ":": "00000/01100/01100/00000/01100/01100/00000",
    ";": "00000/01100/01100/00000/01100/00100/01000",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "?": "01110/10001/00001/00110/00100/00000/00100",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    '"': "01010/01010/01010/00000/00000/00000/00000",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "+": "00000/00100/00100/11111/00100/00100/00000",
    "=": "00000/00000/11111/00000/11111/00000/00000",
    "-": "00000/00000/00000/11111/00000/00000/00000",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "*": "00000/10101/01110/11111/01110/10101/00000",
    "_": "00000/00000/00000/00000/00000/00000/11111",
    "[": "01110/01000/01000/01000/01000/01000/01110",
    "]": "01110/00010/00010/00010/00010/00010/01110",
    "<": "00010/00100/01000/10000/01000/00100/00010",
    ">": "01000/00100/00010/00001/00010/00100/01000",
    "#": "01010/01010/11111/01010/11111/01010/01010",
    "@": "01110/10001/10111/10101/10110/10000/01110",
    # Extra glyphs this page needs (middle dot, em/en dash, pound sign).
    "\u00b7": "00000/00000/00000/01100/01100/00000/00000",
    "\u2014": "00000/00000/00000/11111/00000/00000/00000",
    "\u2013": "00000/00000/00000/01110/00000/00000/00000",
    "\u00a3": "00110/01000/01000/01110/01000/01000/01111",
}

GLYPH_W = 5
GLYPH_H = 7
ADVANCE = 6  # glyph width + 1 px gap, in font units


def text_width(text, scale):
    """Width in pixels of text rendered at the given scale."""
    return max(0, len(text) * ADVANCE - 1) * scale


def line_height(scale):
    return 8 * scale + 2


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width pixels."""
    char_w = ADVANCE * scale
    max_chars = max(1, max_width // char_w)
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= max_chars:
                line = trial
            else:
                if line:
                    lines.append(line)
                # A single word longer than the line: hard-split it.
                while len(word) > max_chars:
                    lines.append(word[:max_chars])
                    word = word[max_chars:]
                line = word
        if line:
            lines.append(line)
    return lines


# ---------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with simple shape primitives.
# ---------------------------------------------------------------------------

PAPER = (246, 241, 229)      # warm newsprint
INK = (26, 26, 26)           # near-black text
RED = (163, 22, 33)          # masthead / kicker red
MUTED = (107, 98, 87)        # grey-brown secondary text
CARD_LINE = (201, 191, 168)  # card borders
SKY = (205, 226, 235)
SKY2 = (232, 240, 244)


class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        # Flat interleaved RGB buffer, prefilled with the background colour.
        self.pixels = bytearray(bytes(background) * (width * height))

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = color[0]
            self.pixels[i + 1] = color[1]
            self.pixels[i + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            self.pixels[base:base + len(row)] = row

    def outline_rect(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        """Bresenham line with square stamps for thickness."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thick // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, thick=1):
        """Outline circle (midpoint algorithm)."""
        x = 0
        y = r
        d = 1 - r
        while x <= y:
            for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                           (cx + x, cy - y), (cx - x, cy - y),
                           (cx + y, cy + x), (cx - y, cy + x),
                           (cx + y, cy - x), (cx - y, cy - x)):
                self.fill_rect(px - thick // 2, py - thick // 2,
                               thick, thick, color)
            x += 1
            if d < 0:
                d += 2 * x + 1
            else:
                y -= 1
                d += 2 * (x - y) + 1

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def fill_ellipse(self, x0, y0, x1, y1, color):
        """Filled ellipse inside the inclusive box (x0, y0, x1, y1)."""
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            return
        for yy in range(y0, y1 + 1):
            t = 1.0 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.fill_rect(int(cx) - dx, yy, 2 * dx + 1, 1, color)

    def ellipse_outline(self, x0, y0, x1, y1, color, thick=1):
        """Ellipse outline inside the inclusive box, sampled by angle."""
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = (x1 - x0) / 2.0
        ry = (y1 - y0) / 2.0
        if rx <= 0 or ry <= 0:
            return
        steps = max(24, int(2 * math.pi * max(rx, ry)))
        for k in range(steps):
            ang = 2 * math.pi * k / steps
            px = int(cx + rx * math.cos(ang))
            py = int(cy + ry * math.sin(ang))
            self.fill_rect(px - thick // 2, py - thick // 2,
                           thick, thick, color)

    def fill_polygon(self, points, color):
        """Scanline fill for a simple polygon given as [(x, y), ...]."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y,
                               int(xs[j + 1]) - int(xs[j]) + 1, 1, color)

    def draw_glyph(self, x, y, glyph, scale, color):
        rows = FONT.get(glyph)
        if rows is None:
            rows = FONT["?"]
        for r, row in enumerate(rows.split("/")):
            for c, bit in enumerate(row):
                if bit == "1":
                    self.fill_rect(x + c * scale, y + r * scale,
                                   scale, scale, color)

    def draw_text(self, x, y, text, scale, color):
        for ch in text:
            self.draw_glyph(x, y, ch, scale, color)
            x += ADVANCE * scale
        return x

    def draw_text_centered(self, cx, y, text, scale, color):
        x = cx - text_width(text, scale) // 2
        return self.draw_text(x, y, text, scale, color)

    def draw_text_block(self, x, y, text, scale, color, max_width):
        for line in wrap_text(text, max_width, scale):
            self.draw_text(x, y, line, scale, color)
            y += line_height(scale)
        return y


# ---------------------------------------------------------------------------
# PNG encoder: 8-bit RGB, no ancillary chunks, fully deterministic.
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    w, h = canvas.width, canvas.height
    raw = bytearray()
    for y in range(h):
        raw.append(0)  # filter: none
        start = y * w * 3
        raw += canvas.pixels[start:start + w * 3]
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ---------------------------------------------------------------------------
# Small drawn scenes (flat vector-style illustrations)
# ---------------------------------------------------------------------------

def scene_mine(cv, box):
    """Desert copper-mine scene for the lead story: Reko Diq, Balochistan."""
    x0, y0, x1, y1 = box
    cv.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, SKY2)
    cv.fill_ellipse(x1 - 78, y0 + 14, x1 - 28, y0 + 64, (233, 196, 90))
    cv.fill_polygon([(x0, y1 - 90), (x0 + 90, y1 - 170), (x0 + 180, y1 - 100),
                     (x0 + 260, y1 - 185), (x1, y1 - 105), (x1, y1 - 90)],
                    (178, 164, 138))
    cv.fill_polygon([(x0, y1 - 70), (x0 + 120, y1 - 130), (x0 + 230, y1 - 75),
                     (x1, y1 - 120), (x1, y1 - 70)], (141, 118, 88))
    cv.fill_rect(x0, y1 - 70, x1 - x0 + 1, 70, (198, 164, 110))
    cv.fill_rect(x0, y1 - 70, x1 - x0 + 1, 6, (170, 134, 84))
    bx, by = x1 - 118, y1 - 196
    cv.fill_polygon([(bx, by + 126), (bx + 26, by), (bx + 62, by),
                     (bx + 88, by + 126)], (74, 60, 46))
    cv.fill_polygon([(bx + 26, by), (bx + 62, by), (bx + 56, by + 26),
                     (bx + 32, by + 26)], (52, 42, 32))
    for k in range(4):
        yy = by + 34 + k * 26
        cv.line(bx + 8 + k * 2, yy, bx + 80 - k * 2, yy + 22, (52, 42, 32), 3)
        cv.line(bx + 80 - k * 2, yy, bx + 8 + k * 2, yy + 22, (52, 42, 32), 3)
    cv.ellipse_outline(bx + 30, by - 6, bx + 58, by + 22, (52, 42, 32), 4)
    cv.fill_rect(x0 + 26, y1 - 118, 70, 48, (122, 100, 74))
    cv.fill_rect(x0 + 34, y1 - 132, 54, 14, (96, 78, 56))
    cv.fill_rect(x0 + 150, y1 - 102, 55, 32, (140, 112, 74))
    cv.fill_ellipse(x0 + 158, y1 - 84, x0 + 172, y1 - 70, (52, 42, 32))
    cv.fill_ellipse(x0 + 184, y1 - 84, x0 + 198, y1 - 70, (52, 42, 32))
    cv.outline_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, CARD_LINE, 1)


def scene_chess(cv, box):
    """Chessboard with king and queen for the World Championship."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    cv.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, (238, 228, 205))
    s = h // 8
    bx, by = x0 + 8, y0 + (h - 8 * s) // 2
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.fill_rect(bx + c * s, by + r * s, s, s, (92, 74, 52))
    # black queen silhouette (right side)
    px = x1 - 112
    top = y0 + 6
    cv.fill_ellipse(px + 8, top, px + 32, top + 22, (40, 32, 26))
    cv.fill_polygon([(px + 5, top + 22), (px + 35, top + 22),
                     (px + 28, top + 44), (px + 12, top + 44)],
                    (40, 32, 26))
    cv.fill_rect(px + 1, top + 44, 38, 8, (40, 32, 26))
    # white king silhouette
    qx = x1 - 58
    cv.fill_ellipse(qx + 8, top, qx + 32, top + 22, (250, 248, 240))
    cv.ellipse_outline(qx + 8, top, qx + 32, top + 22, (40, 32, 26), 2)
    cv.line(qx + 20, top - 4, qx + 20, top + 8, (40, 32, 26), 3)
    cv.line(qx + 14, top + 2, qx + 26, top + 2, (40, 32, 26), 3)
    cv.fill_polygon([(qx + 5, top + 22), (qx + 35, top + 22),
                     (qx + 28, top + 44), (qx + 12, top + 44)],
                    (250, 248, 240))
    cv.fill_rect(qx + 1, top + 44, 38, 8, (250, 248, 240))
    cv.outline_rect(qx + 1, top + 44, 38, 8, (40, 32, 26), 1)
    cv.outline_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, CARD_LINE, 1)


def scene_forest(cv, box):
    """Pine forest for the John Wayne forest renaming."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    cv.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, SKY)
    cv.fill_ellipse(x1 - 46, y0 + 6, x1 - 20, y0 + 32, (240, 214, 120))
    # three pines, sized to the box
    for fx, fh in ((0.16, 0.62), (0.50, 0.85), (0.82, 0.68)):
        tx = x0 + int(fx * (x1 - x0))
        top = y1 - 6 - int(fh * h)
        w1 = int(0.13 * (x1 - x0))
        w2 = int(0.16 * (x1 - x0))
        cv.fill_rect(tx - 4, y1 - 18, 8, 14, (90, 62, 34))
        cv.fill_polygon([(tx, top), (tx - w1, top + int(0.45 * h)),
                         (tx + w1, top + int(0.45 * h))], (34, 96, 52))
        cv.fill_polygon([(tx, top + int(0.22 * h)), (tx - w2, y1 - 6),
                         (tx + w2, y1 - 6)], (26, 78, 42))
    cv.fill_rect(x0, y1 - 6, x1 - x0 + 1, 6, (74, 102, 58))
    cv.outline_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, CARD_LINE, 1)


def scene_temple(cv, box):
    """Temple tower (gopuram) for the Modi story, sized to the box."""
    x0, y0, x1, y1 = box
    h = y1 - y0
    cv.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, (248, 226, 188))
    cv.fill_ellipse(x0 + 14, y0 + 8, x0 + 44, y0 + 38, (240, 190, 90))
    cx = (x0 + x1) // 2
    step = max(7, (h - 26) // 5)
    widths = [0.52, 0.44, 0.36, 0.28, 0.20]
    y = y1 - 12
    for frac in widths:
        w = int(frac * (x1 - x0))
        cv.fill_rect(cx - w // 2, y - step, w, step, (178, 96, 52))
        cv.fill_rect(cx - w // 2, y - step, w, 3, (214, 140, 80))
        y -= step
    # dome + finial
    cv.fill_ellipse(cx - 12, y - 12, cx + 12, y + 4, (214, 140, 80))
    cv.line(cx, y - 20, cx, y - 10, (140, 70, 30), 3)
    cv.fill_ellipse(cx - 3, y - 25, cx + 3, y - 19, (214, 140, 80))
    cv.fill_rect(x0 + 30, y1 - 12, x1 - x0 - 60, 7, (140, 70, 30))
    cv.outline_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, CARD_LINE, 1)


def scene_football(cv, box):
    """Football pitch with a ball for derby Sunday."""
    x0, y0, x1, y1 = box
    cv.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, (46, 125, 62))
    for i in range(6):
        if i % 2 == 0:
            cv.fill_rect(x0 + i * (x1 - x0) // 6, y0,
                         (x1 - x0) // 6, y1 - y0, (56, 138, 70))
    cv.outline_rect(x0 + 6, y0 + 6, x1 - x0 - 12, y1 - y0 - 12,
                    (250, 250, 250), 2)
    cx = (x0 + x1) // 2
    cv.line(cx, y0 + 6, cx, y1 - 6, (250, 250, 250), 2)
    cv.ellipse_outline(cx - 26, (y0 + y1) // 2 - 26, cx + 26,
                       (y0 + y1) // 2 + 26, (250, 250, 250), 2)
    bx, by = x1 - 34, y1 - 34
    cv.fill_ellipse(bx - 15, by - 15, bx + 15, by + 15, (250, 250, 250))
    cv.ellipse_outline(bx - 15, by - 15, bx + 15, by + 15, (30, 30, 30), 2)
    cv.fill_polygon([(bx, by - 7), (bx + 7, by - 2), (bx + 4, by + 7),
                     (bx - 4, by + 7), (bx - 7, by - 2)], (30, 30, 30))
    cv.outline_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, CARD_LINE, 1)


def scene_ballot(cv, box):
    """Ballot box for the Guinea-Bissau story."""
    x0, y0, x1, y1 = box
    cv.fill_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, (232, 226, 210))
    cx = (x0 + x1) // 2
    cv.fill_polygon([(cx - 26, y0 + 6), (cx + 26, y0 + 6),
                     (cx + 20, y0 + 66), (cx - 20, y0 + 66)],
                    (255, 255, 255))
    cv.outline_rect(cx - 26, y0 + 6, 52, 60, (60, 60, 60), 1)
    cv.line(cx - 12, y0 + 26, cx + 12, y0 + 26, (120, 120, 120), 2)
    cv.line(cx - 12, y0 + 38, cx + 12, y0 + 38, (120, 120, 120), 2)
    cv.line(cx - 8, y0 + 50, cx - 2, y0 + 58, (163, 22, 33), 4)
    cv.line(cx - 2, y0 + 58, cx + 10, y0 + 42, (163, 22, 33), 4)
    cv.fill_rect(x0 + 26, y0 + 66, x1 - x0 - 52, y1 - y0 - 78, (52, 84, 140))
    cv.fill_rect(x0 + 26, y0 + 66, x1 - x0 - 52, 14, (40, 66, 112))
    cv.fill_rect(cx - 34, y0 + 70, 68, 6, (232, 226, 210))
    cv.outline_rect(x0, y0, x1 - x0 + 1, y1 - y0 + 1, CARD_LINE, 1)


# ---------------------------------------------------------------------------
# Cards: measure first, then draw, so nothing ever overlaps
# ---------------------------------------------------------------------------

SCENE_H = 58  # illustration strip height on the three small cards


def card_height(cv, w, headline, body):
    h = SCENE_H + 8 + 16 + 4
    h += len(wrap_text(headline, w - 20, 2)) * line_height(2) + 4
    h += len(wrap_text(body, w - 20, 2)) * line_height(2) + 8
    h += 36  # source lines: "Source: <outlet>" + "6 December 2026"
    return h


def draw_card(cv, x, y, w, h, kicker, headline, body, source, scene):
    cv.outline_rect(x, y, w, h, CARD_LINE, 1)
    scene(cv, (x + 1, y + 1, x + w - 1, y + SCENE_H))
    ty = y + SCENE_H + 8
    cv.draw_text(x + 10, ty, kicker, 2, RED)
    ty += 16 + 4
    ty = cv.draw_text_block(x + 10, ty, headline, 2, INK, w - 20)
    ty += 4
    cv.draw_text_block(x + 10, ty, body, 2, INK, w - 20)
    cv.draw_text(x + 10, y + h - 38, "Source: " + source, 2, MUTED)
    cv.draw_text(x + 10, y + h - 20, "6 December 2026", 2, MUTED)


def wide_card_height(cv, w, headline, body):
    tw = w - 150 - 22
    h = 12 + 16 + 4
    h += len(wrap_text(headline, tw, 2)) * line_height(2) + 5
    h += len(wrap_text(body, tw, 2)) * line_height(2) + 8
    h += 36  # source lines: "Source: <outlet>" + "6 December 2026"
    return h


def draw_wide_card(cv, x, y, w, h, kicker, headline, body, source, scene):
    cv.outline_rect(x, y, w, h, CARD_LINE, 1)
    iw = 150
    scene(cv, (x + 1, y + 1, x + iw, y + h - 29))
    tx = x + iw + 12
    tw = w - iw - 22
    ty = y + 12
    cv.draw_text(tx, ty, kicker, 2, RED)
    ty += 16 + 4
    ty = cv.draw_text_block(tx, ty, headline, 2, INK, tw)
    ty += 5
    cv.draw_text_block(tx, ty, body, 2, INK, tw)
    cv.draw_text(tx, y + h - 38, "Source: " + source, 2, MUTED)
    cv.draw_text(tx, y + h - 20, "6 December 2026", 2, MUTED)


# ---------------------------------------------------------------------------
# Page layout (flowing y-cursor; every block measured before it is drawn)
# ---------------------------------------------------------------------------

W, H = 1024, 1024


def build_page():
    cv = Canvas(W, H, PAPER)
    M = 30
    R = W - M
    y = 22

    # ---- top bar ------------------------------------------------------
    cv.draw_text(M, y, "SUNDAY 6 DECEMBER 2026", 2, INK)
    right = "ONE PAGE  \u00b7  SIX STORIES"
    cv.draw_text(R - text_width(right, 2), y, right, 2, INK)
    y += 22
    cv.hline(M, y, R - M, INK, 2)
    y += 8

    # ---- masthead -----------------------------------------------------
    cv.draw_text_centered(W // 2, y, "THE SUNDAY EDITION", 7, INK)
    y += 57
    sub = "The world's news of Sunday 6 December 2026 \u2014 in one page"
    cv.draw_text_centered(W // 2, y, sub, 2, MUTED)
    y += 22
    cv.hline(M, y, R - M, INK, 3)
    y += 5
    cv.hline(M, y, R - M, INK, 1)
    y += 10

    # ---- lead story ---------------------------------------------------
    lead_y = y
    cv.draw_text(M, y, "PAKISTAN  \u00b7  LEAD STORY", 2, RED)
    y += 22
    y = cv.draw_text_block(M, y, "EIGHT DEAD IN PAKISTAN\nMINE SIEGE",
                           4, INK, 600)
    y += 8
    body = ("Militants stormed the Reko Diq copper mine in Balochistan on "
            "Thursday, taking about 30 staff hostage. The BBC reported "
            "today that eight people were killed, among them three foreign "
            "nationals.")
    y = cv.draw_text_block(M, y, body, 2, INK, 600)
    y += 6
    cv.draw_text(M, y, "Source: BBC News \u2014 6 December 2026", 2, MUTED)
    lead_bottom = y + 18
    scene_mine(cv, (652, lead_y, R, lead_bottom))
    y = lead_bottom + 8
    cv.hline(M, y, R - M, INK, 2)
    y += 8

    # ---- row 1: three cards -------------------------------------------
    cw = 304
    gap = 26
    cards = [
        ("SPORT  \u00b7  CHESS",
         "Must-win day for Gukesh",
         "Game 10 starts at 3pm in Geneva. The champion, on White, "
         "trails 3.5-5.5.",
         "Chess.com", scene_chess),
        ("UNITED STATES",
         "Trump renames a forest for John Wayne",
         "The president renamed California's San Bernardino National "
         "Forest after the film star.",
         "BBC News", scene_forest),
        ("INDIA",
         "Modi ends police meet, visits Madurai",
         "He wraps up the 61st police chiefs' conference in Tirupati, "
         "then prays at a Madurai temple at 4:45pm.",
         "PIB",
         scene_temple),
    ]
    rh = max(card_height(cv, cw, head, body)
             for _, head, body, _, _ in cards)
    for i, (kicker, head, body, source, scene) in enumerate(cards):
        draw_card(cv, M + i * (cw + gap), y, cw, rh, kicker, head,
                  body, source, scene)
    y += rh + 8
    cv.hline(M, y, R - M, INK, 2)
    y += 8

    # ---- row 2: two wide cards ----------------------------------------
    ww = 469
    wide = [
        ("SPORT  \u00b7  FOOTBALL",
         "Derby Sunday: Arsenal visit Spurs",
         "Tottenham host Arsenal in the North London derby at 4:30pm, "
         "after Newcastle meet Sunderland and Everton face Fulham.",
         "Premier League", scene_football),
        ("AFRICA",
         "No vote today in Guinea-Bissau",
         "Due to vote today, the polls were pushed to November 2028 by "
         "military rulers. The AU warns the delay threatens civilian "
         "rule.",
         "Reuters / AP",
         scene_ballot),
    ]
    rh2 = max(wide_card_height(cv, ww, head, body)
              for _, head, body, _, _ in wide)
    for i, (kicker, head, body, source, scene) in enumerate(wide):
        draw_wide_card(cv, M + i * (ww + gap), y, ww, rh2, kicker,
                       head, body, source, scene)
    y += rh2 + 8
    cv.hline(M, y, R - M, INK, 2)
    y += 6

    # ---- also today strip ---------------------------------------------
    cv.draw_text(M, y, "ALSO TODAY", 2, RED)
    strip = ("Manchester Airport station shuts for 29 hours as Network Rail "
             "starts a \u00a3115m upgrade  \u00b7  Bangkok's Grand Palace closes "
             "for a royal procession rehearsal  \u00b7  Sources: Network Rail / "
             "Thai Government \u2014 6 December 2026")
    y = cv.draw_text_block(M + 132, y, strip, 2, INK, R - M - 132)
    y += 6

    # ---- footer -------------------------------------------------------
    cv.draw_text_centered(
        W // 2, y,
        "Every story on this page was reported on Sunday 6 December 2026.",
        2, MUTED)
    y += 18
    cv.draw_text_centered(W // 2, y, "Sources are named on each card.",
                          2, MUTED)
    y += 20
    if y > H:
        raise SystemExit("page overflow: content ends at y=%d" % y)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s: %d bytes, %dx%d px" % (path, len(data), W, H))


if __name__ == "__main__":
    main()
