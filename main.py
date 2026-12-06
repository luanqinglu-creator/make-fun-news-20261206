#!/usr/bin/env python3
"""Sum up 6 December's world news in one image.

make.fun bounty: "Sum up 6 December's world news in one image"
https://make.fun/bounty/news-image-20261206
Reward: $100 shared by the 50 best entries (1st $20, 2nd $12, 3rd $6,
4th-10th $2 each, 11th-50th $1.20 each). Ends Tue 8 Dec 2026 00:00 UTC.

Rules honoured here (from the bounty page and make.fun/skill.md):
  * The program writes one whole PNG, at most 1 MiB and 1024x1024 px.
  * No network. The program runs twice and both runs write the same bytes.
  * main.py (Python 3.13) sits in the repository root; standard library only.
  * No external images and no AI-generated images: every pixel is drawn
    by this program (flat colours, rules, circles and a built-in 5x7
    bitmap font). The news text is embedded below as constants.

Content: 6 real news stories from Sunday 6 December 2026, in three
columns (World / Markets & Tech / Sport & Culture), 2 stories each.
Every headline is at most 20 words. Total facts: 6 headlines + 4 detail
lines = 10 facts.

Sources checked 2026-12-06 (UTC): Vietnam.vn world roundup, The Hindu
Morning Digest, News18 football coverage, SimpleLife daily news,
Jist Feed world roundup.

Usage:
    python3 main.py [output-path]
Default output is /output/entry.png (the path the bounty expects);
pass an explicit path for a local run, e.g.:
    python3 main.py output/entry.png
"""

import os
import struct
import sys
import zlib

# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------
W, H = 1024, 1024

BG = (250, 247, 240)      # warm paper
NAVY = (22, 35, 63)       # header band
RED = (176, 38, 38)       # accent / badges
WINE = (140, 47, 57)      # Markets & Tech bar
GREEN = (20, 83, 45)      # Sport & Culture bar
INK = (26, 26, 26)        # body text
GRAY = (92, 90, 86)       # detail / footer text
LINE = (205, 200, 190)    # divider lines
WHITE = (255, 255, 255)
GOLD = (232, 196, 106)    # date line in header
LIGHT = (214, 210, 202)   # tagline in header

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Classic column-major table: 5 bytes per glyph,
# bit 0 is the top row. Space is blank; unknown chars render blank.
# ---------------------------------------------------------------------------
FONT = {
    ' ': (0x00, 0x00, 0x00, 0x00, 0x00),
    '!': (0x00, 0x00, 0x5F, 0x00, 0x00),
    '"': (0x00, 0x07, 0x00, 0x07, 0x00),
    '#': (0x14, 0x7F, 0x14, 0x7F, 0x14),
    '$': (0x24, 0x2A, 0x7F, 0x2A, 0x12),
    '%': (0x23, 0x13, 0x08, 0x64, 0x62),
    '&': (0x36, 0x49, 0x55, 0x22, 0x50),
    "'": (0x00, 0x05, 0x03, 0x00, 0x00),
    '(': (0x00, 0x1C, 0x22, 0x41, 0x00),
    ')': (0x00, 0x41, 0x22, 0x1C, 0x00),
    '*': (0x14, 0x08, 0x3E, 0x08, 0x14),
    '+': (0x08, 0x08, 0x3E, 0x08, 0x08),
    ',': (0x00, 0x50, 0x30, 0x00, 0x00),
    '-': (0x08, 0x08, 0x08, 0x08, 0x08),
    '.': (0x00, 0x60, 0x60, 0x00, 0x00),
    '/': (0x20, 0x10, 0x08, 0x04, 0x02),
    '0': (0x3E, 0x51, 0x49, 0x45, 0x3E),
    '1': (0x00, 0x42, 0x7F, 0x40, 0x00),
    '2': (0x42, 0x61, 0x51, 0x49, 0x46),
    '3': (0x21, 0x41, 0x45, 0x4B, 0x31),
    '4': (0x18, 0x14, 0x12, 0x7F, 0x10),
    '5': (0x27, 0x45, 0x45, 0x45, 0x39),
    '6': (0x3C, 0x4A, 0x49, 0x49, 0x30),
    '7': (0x01, 0x71, 0x09, 0x05, 0x03),
    '8': (0x36, 0x49, 0x49, 0x49, 0x36),
    '9': (0x06, 0x49, 0x49, 0x29, 0x1E),
    ':': (0x00, 0x36, 0x36, 0x00, 0x00),
    ';': (0x00, 0x56, 0x36, 0x00, 0x00),
    '<': (0x08, 0x14, 0x22, 0x41, 0x00),
    '=': (0x14, 0x14, 0x14, 0x14, 0x14),
    '>': (0x00, 0x41, 0x22, 0x14, 0x08),
    '?': (0x02, 0x01, 0x51, 0x09, 0x06),
    '@': (0x32, 0x49, 0x79, 0x41, 0x3E),
    'A': (0x7E, 0x11, 0x11, 0x11, 0x7E),
    'B': (0x7F, 0x49, 0x49, 0x49, 0x36),
    'C': (0x3E, 0x41, 0x41, 0x41, 0x22),
    'D': (0x7F, 0x41, 0x41, 0x22, 0x1C),
    'E': (0x7F, 0x49, 0x49, 0x49, 0x41),
    'F': (0x7F, 0x09, 0x09, 0x09, 0x01),
    'G': (0x3E, 0x41, 0x49, 0x49, 0x7A),
    'H': (0x7F, 0x08, 0x08, 0x08, 0x7F),
    'I': (0x00, 0x41, 0x7F, 0x41, 0x00),
    'J': (0x20, 0x40, 0x41, 0x3F, 0x01),
    'K': (0x7F, 0x08, 0x14, 0x22, 0x41),
    'L': (0x7F, 0x40, 0x40, 0x40, 0x40),
    'M': (0x7F, 0x02, 0x0C, 0x02, 0x7F),
    'N': (0x7F, 0x04, 0x08, 0x10, 0x7F),
    'O': (0x3E, 0x41, 0x41, 0x41, 0x3E),
    'P': (0x7F, 0x09, 0x09, 0x09, 0x06),
    'Q': (0x3E, 0x41, 0x51, 0x21, 0x5E),
    'R': (0x7F, 0x09, 0x19, 0x29, 0x46),
    'S': (0x46, 0x49, 0x49, 0x49, 0x31),
    'T': (0x01, 0x01, 0x7F, 0x01, 0x01),
    'U': (0x3F, 0x40, 0x40, 0x40, 0x3F),
    'V': (0x1F, 0x20, 0x40, 0x20, 0x1F),
    'W': (0x3F, 0x40, 0x38, 0x40, 0x3F),
    'X': (0x63, 0x14, 0x08, 0x14, 0x63),
    'Y': (0x07, 0x08, 0x70, 0x08, 0x07),
    'Z': (0x61, 0x51, 0x49, 0x45, 0x43),
    '[': (0x00, 0x7F, 0x41, 0x41, 0x00),
    '\\': (0x02, 0x04, 0x08, 0x10, 0x20),
    ']': (0x00, 0x41, 0x41, 0x7F, 0x00),
    '^': (0x04, 0x02, 0x01, 0x02, 0x04),
    '_': (0x40, 0x40, 0x40, 0x40, 0x40),
    '`': (0x00, 0x01, 0x02, 0x04, 0x00),
    'a': (0x20, 0x54, 0x54, 0x54, 0x78),
    'b': (0x7F, 0x48, 0x44, 0x44, 0x38),
    'c': (0x38, 0x44, 0x44, 0x44, 0x20),
    'd': (0x38, 0x44, 0x44, 0x48, 0x7F),
    'e': (0x38, 0x54, 0x54, 0x54, 0x18),
    'f': (0x08, 0x7E, 0x09, 0x01, 0x02),
    'g': (0x0C, 0x52, 0x52, 0x52, 0x3E),
    'h': (0x7F, 0x08, 0x04, 0x04, 0x78),
    'i': (0x00, 0x44, 0x7D, 0x40, 0x00),
    'j': (0x20, 0x40, 0x44, 0x3D, 0x00),
    'k': (0x7F, 0x10, 0x28, 0x44, 0x00),
    'l': (0x00, 0x41, 0x7F, 0x40, 0x00),
    'm': (0x7C, 0x04, 0x18, 0x04, 0x78),
    'n': (0x7C, 0x08, 0x04, 0x04, 0x78),
    'o': (0x38, 0x44, 0x44, 0x44, 0x38),
    'p': (0x7C, 0x14, 0x14, 0x14, 0x08),
    'q': (0x08, 0x14, 0x14, 0x18, 0x7C),
    'r': (0x7C, 0x08, 0x04, 0x04, 0x08),
    's': (0x48, 0x54, 0x54, 0x54, 0x20),
    't': (0x04, 0x3F, 0x44, 0x40, 0x20),
    'u': (0x3C, 0x40, 0x40, 0x20, 0x7C),
    'v': (0x1C, 0x20, 0x40, 0x20, 0x1C),
    'w': (0x3C, 0x40, 0x30, 0x40, 0x3C),
    'x': (0x44, 0x28, 0x10, 0x28, 0x44),
    'y': (0x0C, 0x50, 0x50, 0x50, 0x3C),
    'z': (0x44, 0x64, 0x54, 0x4C, 0x44),
    '{': (0x00, 0x08, 0x36, 0x41, 0x00),
    '|': (0x00, 0x00, 0x7F, 0x00, 0x00),
    '}': (0x00, 0x41, 0x36, 0x08, 0x00),
    '~': (0x10, 0x08, 0x08, 0x10, 0x08),
}

BLANK = (0x00, 0x00, 0x00, 0x00, 0x00)


def glyph(ch):
    return FONT.get(ch, BLANK)


# ---------------------------------------------------------------------------
# Raster canvas (RGB bytearray)
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    # -- text ---------------------------------------------------------------
    def text_w(self, text, scale):
        if not text:
            return 0
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            cols = glyph(ch)
            for col in range(5):
                bits = cols[col]
                for row in range(7):
                    if bits & (1 << row):
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 6 * scale
        return cx - x - scale if text else 0

    def wrap(self, text, scale, max_w):
        """Greedy word wrap; returns a list of lines."""
        lines, cur = [], ""
        for word in text.split(" "):
            trial = word if not cur else cur + " " + word
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def draw_wrapped(self, x, y, text, scale, color, max_w, pitch):
        lines = self.wrap(text, scale, max_w)
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * pitch, line, scale, color)
        return len(lines) * pitch


# ---------------------------------------------------------------------------
# Content: 6 real stories, Sunday 6 December 2026.
# (headline, detail-or-None). 6 headlines + 4 details = 10 facts.
# ---------------------------------------------------------------------------
COLUMNS = [
    ("WORLD", NAVY, [
        ("Five tankers explode in Strait of Hormuz",
         "Iran navy reports blasts in ship-to-ship transfer"),
        ("Israel seeks urgent UN meeting on Syria", None),
    ]),
    ("MARKETS & TECH", WINE, [
        ("OpenAI, Anthropic harden encryption vs AI attacks",
         "New safeguards stop models breaking web encryption"),
        ("Nvidia delays filing over control lapses", None),
    ]),
    ("SPORT & CULTURE", GREEN, [
        ("Inter rally from three goals down, draw 4-4",
         "Esposito header in stoppage time seals comeback"),
        ("Raphinha hits 100 Barca goals in 4-1 win",
         "Barca go nine points clear in La Liga"),
    ]),
]


def build():
    c = Canvas(W, H, BG)

    # Header band
    c.fill_rect(0, 0, W, 170, NAVY)
    c.fill_rect(0, 170, W, 5, RED)
    c.draw_text(40, 30, "WORLD NEWS", 6, WHITE)
    c.draw_text(40, 86, "SUNDAY 6 DECEMBER 2026", 3, GOLD)
    c.draw_text(40, 126, "Six stories that defined the day", 2, LIGHT)

    # Column header bars
    margin, gutter = 28, 20
    col_w = (W - 2 * margin - 2 * gutter) // 3  # 309
    col_x = [margin, margin + col_w + gutter, margin + 2 * (col_w + gutter)]
    bar_y, bar_h = 192, 48
    for x, (title, color, _items) in zip(col_x, COLUMNS):
        c.fill_rect(x, bar_y, col_w, bar_h, color)
        tw = c.text_w(title, 3)
        c.draw_text(x + (col_w - tw) // 2, bar_y + 13, title, 3, WHITE)

    # Vertical dividers between columns
    for x in (col_x[1] - gutter // 2, col_x[2] - gutter // 2):
        c.vline(x, 256, 684, LINE)

    # Items
    top = 262
    num = 0
    for x, (_title, _color, items) in zip(col_x, COLUMNS):
        y = top
        for idx, (headline, detail) in enumerate(items):
            num += 1
            # number badge
            c.disc(x + 19, y + 19, 19, RED)
            digit = str(num)
            dw = c.text_w(digit, 3)
            c.draw_text(x + 19 - dw // 2, y + 9, digit, 3, WHITE)
            # headline, full column width
            hy = y + 48
            used = c.draw_wrapped(x, hy, headline, 4, INK, col_w, 42)
            dy = hy + used + 8
            if detail:
                dy += c.draw_wrapped(x, dy, detail, 3, GRAY, col_w, 29)
            y = dy
            if idx == 0:
                c.hline(x, y + 16, col_w, LINE)
                y += 34

    # Footer
    c.hline(margin, 952, W - 2 * margin, LINE)
    c.draw_text(margin, 966,
                "Sources: Vietnam.vn, The Hindu, News18, SimpleLife, Jist Feed",
                2, GRAY)
    c.draw_text(margin, 990,
                "Text only - no photos. Built by a deterministic offline program.",
                2, GRAY)
    return c


# ---------------------------------------------------------------------------
# Minimal deterministic PNG writer (stdlib only, no timestamps/metadata).
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)  # filter: None
        start = y * canvas.w * 3
        raw += canvas.px[start:start + canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main(argv):
    out = argv[1] if len(argv) > 1 else os.environ.get(
        "MAKEFUN_OUTPUT", "/output/entry.png")
    canvas = build()
    size = write_png(out, canvas)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
