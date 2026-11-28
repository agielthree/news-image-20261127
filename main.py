#!/usr/bin/env python3
"""The World in One Day -- 27 November 2026.

Pure standard-library news poster renderer. No Pillow, no system fonts,
no network, no external files. Text is drawn with a hand-built 5x7 stroke
font and the PNG is encoded by hand (struct + zlib).

Run:  python3 -P -s main.py
Output: entry.png (1024x1024 RGB) in MAKEFUN_OUTPUT_DIR if set, else cwd.
"""

import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (244, 239, 230)
INK = (26, 26, 26)
RED = (178, 38, 30)
NAVY = (31, 58, 95)
GREY = (110, 105, 96)
LINE = (200, 192, 178)
LEAD_BG = (255, 255, 255)
BOX_BG = (255, 255, 255)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink, '.' = empty.
_G = {
    'A': (" .###. ", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '&': (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
}
# Normalise: strip the accidental leading/trailing spaces in a few rows.
FONT = {}
for _ch, _rows in _G.items():
    FONT[_ch] = tuple(r.strip()[:5].ljust(5, '.') for r in _rows)


def glyph(ch):
    return FONT.get(ch, FONT[' '])


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap, returns list of lines, each <= max_chars."""
    lines = []
    for para in text.split('\n'):
        words = para.split(' ')
        cur = ''
        for w in words:
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur += ' ' + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def _clip(self, x0, y0, x1, y1):
        return (max(0, x0), max(0, y0), min(self.w, x1), min(self.h, y1))

    def fill_rect(self, x, y, w, h, color, clip=None):
        x0, y0, x1, y1 = self._clip(x, y, x + w, y + h)
        if clip is not None:
            cx0, cy0, cx1, cy1 = clip
            x0, y0 = max(x0, cx0), max(y0, cy0)
            x1, y1 = min(x1, cx1), min(y1, cy1)
        if x1 <= x0 or y1 <= y0:
            return
        r, g, b = color
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.px[off:off + len(row)] = row

    def rect_border(self, x, y, w, h, color, t=2):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def draw_text(self, x, y, text, scale, color, clip=None):
        cx = 0
        for ch in text.upper():
            rows = glyph(ch)
            for ry in range(7):
                row = rows[ry]
                for rx in range(5):
                    if row[rx] == '#':
                        self.fill_rect(
                            x + cx + rx * scale, y + ry * scale,
                            scale, scale, color, clip)
            cx += 6 * scale

    def draw_text_block(self, x, y, lines, scale, color, leading, clip=None):
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * (7 * scale + leading), line,
                           scale, color, clip)


# ---------------------------------------------------------------- content
TITLE = "THE WORLD IN ONE DAY"
DATE = "27 NOVEMBER 2026"

LEAD = {
    'kicker': "LEAD",
    'headline': "DRONE STRIKE HITS KUWAIT",
    'body': ("Drone strike hits Kuwait. Two Italian Rheinmetall technicians "
             "killed, two wounded. Tehran denies involvement."),
}

STORIES = [
    ("THANKSGIVING STORM BLACKOUT",
     "Thanksgiving storm knocks out power for nearly 1 million customers "
     "across the US. Macy's parade delayed."),
    ("ZELENSKYY WARNS OF ENERGY STRIKE",
     "Zelenskyy warns of a massive Russian strike on the energy grid. "
     "Trump urges Putin to pull back."),
    ("13 NIGER SOLDIERS KILLED",
     "Thirteen Niger soldiers killed in an attack at Sanam near the Mali "
     "border. Twenty wounded."),
    ("NEW ZEALAND DEADLOCK",
     "New Zealand election deadlocks at 65 of 130 seats, one short of a "
     "majority. The 7-seat Opportunity Party decides."),
    ("EBOLA PASSES 12,021 CASES",
     "Ebola in Congo passes 12,021 confirmed cases, with 5,904 deaths."),
]


def render():
    c = Canvas(W, H, PAPER)

    # ---- header
    ts = 5
    tw = text_width(TITLE, ts)
    c.draw_text((W - tw) // 2, 40, TITLE, ts, INK)
    ds = 2
    dw = text_width(DATE, ds)
    c.draw_text((W - dw) // 2, 40 + 7 * ts + 16, DATE, ds, RED)
    c.fill_rect(32, 116, W - 64, 4, RED)

    # ---- lead box
    lx, ly, lw, lh = 32, 140, W - 64, 290
    c.fill_rect(lx, ly, lw, lh, LEAD_BG)
    c.rect_border(lx, ly, lw, lh, INK, 3)
    clip = (lx + 4, ly + 4, lx + lw - 4, ly + lh - 4)
    px, py = lx + 28, ly + 22
    c.draw_text(px, py, LEAD['kicker'], 2, RED, clip)
    py += 7 * 2 + 14
    hs = 7
    max_h = (lw - 56) // (6 * hs)
    hlines = wrap(LEAD['headline'], max_h)
    c.draw_text_block(px, py, hlines, hs, INK, 8, clip)
    py += len(hlines) * (7 * hs + 8) + 8
    c.fill_rect(px, py, 140, 4, RED, clip)
    py += 4 + 12
    bs = 3
    max_b = (lw - 56) // (6 * bs)
    blines = wrap(LEAD['body'], max_b)
    c.draw_text_block(px, py, blines, bs, GREY, 6, clip)

    # ---- story grid: row 1 = 2 boxes, row 2 = 3 boxes
    gap = 16
    gy1, gh = 446, 232
    gy2 = gy1 + gh + gap
    boxes = []
    bw1 = (W - 64 - gap) // 2
    boxes.append((32, gy1, bw1, gh))
    boxes.append((32 + bw1 + gap, gy1, bw1, gh))
    bw2 = (W - 64 - 2 * gap) // 3
    for i in range(3):
        boxes.append((32 + i * (bw2 + gap), gy2, bw2, gh))

    for (headline, body), (bx, by, bw, bh) in zip(STORIES, boxes):
        c.fill_rect(bx, by, bw, bh, BOX_BG)
        c.rect_border(bx, by, bw, bh, INK, 2)
        c.fill_rect(bx, by, bw, 6, NAVY)
        clip = (bx + 3, by + 3, bx + bw - 3, by + bh - 3)
        px, py = bx + 18, by + 20
        hs = 3
        max_h = (bw - 36) // (6 * hs)
        hlines = wrap(headline, max_h)
        c.draw_text_block(px, py, hlines, hs, INK, 6, clip)
        py += len(hlines) * (7 * hs + 6) + 10
        bs = 2
        max_b = (bw - 36) // (6 * bs)
        blines = wrap(body, max_b)
        c.draw_text_block(px, py, blines, bs, GREY, 6, clip)

    # ---- footer
    fs = 2
    foot = "THE WORLD IN ONE DAY - 27 NOVEMBER 2026"
    fw = text_width(foot, fs)
    c.draw_text((W - fw) // 2, 962, foot, fs, GREY)
    c.fill_rect(32, 948, W - 64, 2, LINE)

    return c


# ---------------------------------------------------------------- PNG encode
def chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    return png


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or os.getcwd()
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(render())
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
