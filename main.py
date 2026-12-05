#!/usr/bin/env python3
"""News-image entry for make.fun: "Sum up 5 December's world news in one image".

Builds a one-page newspaper front page for SATURDAY, 5 DECEMBER 2026 and
writes it to /output/entry.png (PNG, 1024x1024, under 1 MiB).

Pure Python 3 standard library, no network, no clock, no randomness: two runs
write byte-identical files. Every pixel is drawn by this program from a small
hand-built 5x7 bitmap font and simple shape primitives; the PNG encoder is
written here too (zlib + CRC32 from the standard library).

Stories (all reported for Saturday 5 December 2026; see README for sources):
  1. USA - Nidal Hasan's firing-squad execution at Fort Hood, set for 1 p.m. CT
     today; the Supreme Court refused on Friday to halt it.
  2. SPACE - SpaceX Falcon 9 launches NRO reconnaissance satellites from
     Vandenberg today, 11:48 a.m.-2:48 p.m. PT.
  3. WEATHER - Sydney's 41°C heatwave breaks today as a cool change arrives.
  4. BUSINESS - SpiceJet flies no scheduled flights from today until Dec. 10.
"""

import os
import struct
import sys
import zlib

# --------------------------------------------------------------------------
# 5x7 bitmap font. One entry per glyph: seven rows of five bits, top to bottom,
# joined with "/". "#" would be a set pixel; rows are written with 0/1.
# --------------------------------------------------------------------------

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
    "°": "01100/10010/10010/01100/00000/00000/00000",
    "•": "00000/00000/01100/01100/01100/00000/00000",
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


# --------------------------------------------------------------------------
# Canvas: an RGB pixel buffer with simple shape primitives.
# --------------------------------------------------------------------------

PAPER = (245, 239, 224)   # warm newsprint
INK = (20, 20, 20)
RED = (163, 30, 34)
NAVY = (27, 47, 94)
BLUE = (46, 90, 136)
SKY = (214, 228, 240)
SUN = (242, 183, 5)
GREY = (110, 108, 100)
WHITE = (255, 255, 255)
CREAM = (250, 246, 236)


class Canvas:
    def __init__(self, width, height, background):
        self.width = width
        self.height = height
        # Flat interleaved RGB buffer, prefilled with the background colour.
        buf = bytearray(width * height * 3)
        for i in range(width * height):
            buf[i * 3] = background[0]
            buf[i * 3 + 1] = background[1]
            buf[i * 3 + 2] = background[2]
        self.pixels = buf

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
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pixels[i] = color[0]
                self.pixels[i + 1] = color[1]
                self.pixels[i + 2] = color[2]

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
                self.fill_rect(int(xs[j]), y, int(xs[j + 1]) - int(xs[j]) + 1,
                               1, color)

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


# --------------------------------------------------------------------------
# PNG encoder: 8-bit RGB, no ancillary chunks, fully deterministic.
# --------------------------------------------------------------------------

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


# --------------------------------------------------------------------------
# Layout: one newspaper front page, 1024 x 1024.
# --------------------------------------------------------------------------

W = 1024
H = 1024
M = 30            # side margin
CW = W - 2 * M    # content width


def draw_masthead(cv):
    cv.draw_text_centered(W // 2, 26, "THE WORLD TODAY", 6, INK)
    cv.hline(M, 78, CW, INK, 3)
    cv.draw_text_centered(W // 2, 88, "SATURDAY, 5 DECEMBER 2026", 3, RED)
    cv.hline(M, 116, CW, INK, 2)
    cv.hline(M, 121, CW, INK, 5)


def draw_clock_panel(cv, x, y, w, h):
    """Lead illustration: a clock set to 1:00 on a navy panel."""
    import math
    cv.fill_rect(x, y, w, h, NAVY)
    cx, cy, r = x + w // 2, y + 108, 92
    cv.fill_circle(cx, cy, r, CREAM)
    cv.circle(cx, cy, r, CREAM, 4)
    cv.circle(cx, cy, r - 12, NAVY, 2)
    for k in range(12):
        # Hour ticks, 12 around the dial.
        ang = math.pi * 2 * k / 12 - math.pi / 2
        x0 = cx + int(0.80 * r * math.cos(ang))
        y0 = cy + int(0.80 * r * math.sin(ang))
        x1 = cx + int(0.92 * r * math.cos(ang))
        y1 = cy + int(0.92 * r * math.sin(ang))
        cv.line(x0, y0, x1, y1, NAVY, 3)
    # Hands: minute hand straight up, hour hand at 1 o'clock.
    cv.line(cx, cy, cx, cy - 68, INK, 5)
    ang = math.radians(30 - 90)
    cv.line(cx, cy, cx + int(48 * math.cos(ang)),
            cy + int(48 * math.sin(ang)), INK, 6)
    cv.fill_circle(cx, cy, 6, RED)
    cv.draw_text_centered(cx, y + 222, "1:00 PM CT", 3, WHITE)
    cv.draw_text_centered(cx, y + 252, "FORT HOOD, TEXAS", 2, WHITE)
    cv.draw_text_centered(cx, y + 278, "TODAY", 2, (242, 183, 5))


def draw_lead(cv):
    y = 138
    cv.draw_text(M, y, "UNITED STATES  -  LEAD STORY", 2, RED)
    # Headline, left column; clock panel on the right.
    cv.draw_text(M, 162, "FIRING SQUAD", 6, INK)
    cv.draw_text(M, 211, "AT FORT HOOD", 6, INK)
    sub = ("First U.S. military execution since 1961 -\n"
           "set for 1 p.m. CT today")
    cv.draw_text_block(M, 268, sub, 2, INK, 640)
    body = (
        "Nidal Hasan, convicted of killing 13 people at Fort Hood in 2009, "
        "is due to die by firing squad today. The Supreme Court refused on "
        "Friday to halt the execution. It would be the military's first "
        "execution since 1961 - and its first firing squad since World War II."
    )
    cv.draw_text_block(M, 310, body, 2, INK, 640)
    # "The case in brief" box under the body text.
    bx, by, bw, bh = M, 428, 640, 90
    cv.fill_rect(bx, by, bw, bh, CREAM)
    cv.hline(bx, by, bw, INK, 2)
    cv.hline(bx, by + bh - 2, bw, INK, 2)
    cv.draw_text(bx + 12, by + 10, "THE CASE IN BRIEF", 2, RED)
    facts = (
        "2009: 13 killed, 31 wounded at Fort Hood. "
        "2013: convicted on 13 counts of murder. "
        "Today: firing squad, 1 p.m. CT."
    )
    cv.draw_text_block(bx + 12, by + 30, facts, 2, INK, bw - 24)
    draw_clock_panel(cv, 700, 150, 294, 362)
    cv.hline(M, 524, CW, INK, 2)


def draw_rocket_panel(cv, x, y, w, h):
    """Horizontal rocket on a night-sky panel."""
    cv.fill_rect(x, y, w, h, NAVY)
    # Stars: fixed positions, no randomness.
    for sx, sy in ((30, 18), (90, 40), (160, 14), (240, 34), (320, 16),
                   (400, 42), (60, 66), (200, 70), (280, 60), (440, 20)):
        cv.fill_rect(x + sx, y + sy, 3, 3, WHITE)
    # Flame, body, nose, fins (rocket points right).
    cv.fill_polygon([(x + 30, y + h // 2 - 12), (x + 30, y + h // 2 + 12),
                     (x + 66, y + h // 2)], (242, 120, 30))
    cv.fill_polygon([(x + 66, y + h // 2 - 6), (x + 66, y + h // 2 + 6),
                     (x + 96, y + h // 2)], SUN)
    cv.fill_rect(x + 96, y + h // 2 - 16, 220, 32, WHITE)
    cv.fill_polygon([(x + 316, y + h // 2 - 16), (x + 316, y + h // 2 + 16),
                     (x + 372, y + h // 2)], RED)
    cv.fill_polygon([(x + 120, y + h // 2 + 16), (x + 170, y + h // 2 + 16),
                     (x + 120, y + h // 2 + 44)], RED)
    cv.fill_polygon([(x + 120, y + h // 2 - 16), (x + 170, y + h // 2 - 16),
                     (x + 120, y + h // 2 - 44)], RED)
    cv.fill_rect(x + 96, y + h // 2 - 16, 14, 32, BLUE)
    cv.draw_text(x + 14, y + h - 24, "FALCON 9  -  NROL-132", 2, WHITE)


def draw_heat_panel(cv, x, y, w, h):
    """Sun, thermometer and the big temperature on a pale panel."""
    cv.fill_rect(x, y, w, h, SKY)
    import math
    sx, sy, sr = x + 78, y + h // 2, 34
    for k in range(8):
        ang = math.pi * 2 * k / 8
        x0 = sx + int((sr + 6) * math.cos(ang))
        y0 = sy + int((sr + 6) * math.sin(ang))
        x1 = sx + int((sr + 18) * math.cos(ang))
        y1 = sy + int((sr + 18) * math.sin(ang))
        cv.line(x0, y0, x1, y1, SUN, 5)
    cv.fill_circle(sx, sy, sr, SUN)
    cv.fill_circle(sx, sy, sr - 10, (255, 214, 64))
    # Thermometer on the right.
    tx = x + w - 78
    cv.fill_rect(tx - 9, y + 14, 18, h - 52, WHITE)
    cv.vline(tx - 10, y + 14, h - 52, INK, 2)
    cv.vline(tx + 9, y + 14, h - 52, INK, 2)
    cv.fill_rect(tx - 5, y + 22, 10, h - 66, RED)
    cv.fill_circle(tx, y + h - 34, 16, RED)
    cv.fill_circle(tx, y + h - 34, 16, RED)
    cv.circle(tx, y + h - 34, 16, INK, 2)
    cv.draw_text(x + 150, y + h // 2 - 21, "41.1°C", 6, RED)


def draw_middle_row(cv):
    y = 540
    left, right = M, M + CW // 2 + 15
    col_w = CW // 2 - 15
    # --- Space (left) ---
    cv.draw_text(left, y, "SPACE  -  CALIFORNIA", 2, RED)
    cv.draw_text(left, y + 22, "FALCON 9 TO LAUNCH", 3, INK)
    cv.draw_text(left, y + 50, "SPY SATELLITES", 3, INK)
    body = (
        "Falcon 9 lifts off from Vandenberg today, 11:48 a.m. to "
        "2:48 p.m. PT, carrying NRO reconnaissance satellites."
    )
    cv.draw_text_block(left, y + 84, body, 2, INK, col_w)
    draw_rocket_panel(cv, left, y + 158, col_w, 104)
    # --- Weather (right) ---
    cv.draw_text(right, y, "WEATHER  -  AUSTRALIA", 2, RED)
    cv.draw_text(right, y + 22, "SYDNEY'S 41°C HEAT", 3, INK)
    cv.draw_text(right, y + 50, "BREAKS TODAY", 3, INK)
    body = (
        "A cool change arrives Saturday after Friday's 41.1°C peak in "
        "Sydney. An extreme heatwave warning stays in force through today."
    )
    cv.draw_text_block(right, y + 84, body, 2, INK, col_w)
    draw_heat_panel(cv, right, y + 158, col_w, 104)
    cv.hline(M, 806, CW, INK, 2)


def draw_plane(cv, x, y, scale):
    """Simple side-view airliner, nose to the right."""
    s = scale
    # Fuselage.
    cv.fill_rect(x, y + 10 * s, 52 * s, 6 * s, BLUE)
    cv.fill_polygon([(x + 52 * s, y + 10 * s), (x + 52 * s, y + 16 * s),
                     (x + 60 * s, y + 13 * s)], BLUE)
    # Tail fin and tailplane.
    cv.fill_polygon([(x + 2 * s, y + 10 * s), (x + 10 * s, y + 10 * s),
                     (x + 2 * s, y + 2 * s)], RED)
    cv.fill_polygon([(x + 6 * s, y + 16 * s), (x + 14 * s, y + 16 * s),
                     (x + 6 * s, y + 22 * s)], RED)
    # Wings.
    cv.fill_polygon([(x + 22 * s, y + 16 * s), (x + 34 * s, y + 16 * s),
                     (x + 26 * s, y + 26 * s), (x + 20 * s, y + 26 * s)],
                    NAVY)
    # Windows.
    for i in range(6):
        cv.fill_rect(x + (16 + i * 5) * s, y + 12 * s, 2 * s, 2 * s, WHITE)


def draw_business(cv):
    y = 822
    cv.draw_text(M, y, "BUSINESS  -  INDIA", 2, RED)
    cv.draw_text(M, y + 22, "SPICEJET GROUNDS ITS FLEET FOR SIX DAYS", 3, INK)
    body = (
        "No scheduled flights from today until Dec. 10 as the cash-strapped "
        "airline regroups. Charter flights keep flying; services resume Dec. 11."
    )
    cv.draw_text_block(M, y + 56, body, 2, INK, 700)
    draw_plane(cv, 800, y + 30, 2)
    cv.hline(M, 936, CW, INK, 2)


def draw_footer(cv):
    cv.draw_text_centered(
        W // 2, 950, "ALSO TODAY: WORLD SOIL DAY  •  INTERNATIONAL VOLUNTEER DAY",
        2, INK)
    cv.draw_text_centered(
        W // 2, 974,
        "SOURCES: AP, REUTERS, CNN, USA TODAY, VC STAR, THE AUSTRALIAN AGE, IANS",
        2, GREY)


def build_page():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_lead(cv)
    draw_middle_row(cv)
    draw_business(cv)
    draw_footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H} px", file=sys.stderr)


if __name__ == "__main__":
    main()
