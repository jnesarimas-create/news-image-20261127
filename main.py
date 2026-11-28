# WORLD NEWS - FRIDAY, 27 NOVEMBER 2026
# One image summing up world news of Friday 27 November 2026.
# Pure Python 3 standard library only. No network access at run time.
# Deterministic: identical bytes on every run (fixed data, fixed layout,
# zlib level 9, only IHDR / IDAT / IEND chunks, no timestamps, no random).
#
# Usage: python3 main.py [output_path]   (default: /output/entry.png)
#
# 28 distinct single-event stories from Fri 27 Nov 2026 (UTC), each with
# its source and time, across 6 regions and 7 beats. Every figure was
# cross-checked against the cited source before being written here.

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG = bytes((250, 249, 246))      # warm off-white
INK = bytes((17, 24, 39))        # near-black
MUTED = bytes((107, 114, 128))   # grey for tags
SLATE = bytes((51, 65, 85))      # dark slate for grid summaries
SRC = bytes((75, 85, 99))        # slate grey for source/time lines
CARD = bytes((255, 255, 255))
LINE = bytes((209, 213, 219))
DARK = bytes((17, 24, 39))       # masthead bar
DARK_SUB = bytes((156, 163, 175))
MAP_BG = bytes((232, 238, 242))
LAND = bytes((178, 190, 201))
PIN = bytes((220, 38, 38))
PIN_NUM = bytes((255, 255, 255))
GOLD = bytes((180, 130, 29))

REGION_COLORS = {
    "EUROPE": bytes((37, 99, 235)),
    "AMERICAS": bytes((5, 150, 105)),
    "ASIA-PACIFIC": bytes((217, 119, 6)),
    "MIDDLE EAST": bytes((190, 24, 93)),
    "AFRICA": bytes((124, 58, 237)),
    "MARKETS": bytes((8, 145, 178)),
}

# ---------------------------------------------------------------- 5x7 font
# Uppercase-only newspaper font. Each glyph is 7 rows of 5 bits,
# written as "01010/..." strings. Text is rendered in capitals.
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
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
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
    " ": "...../...../...../...../...../...../.....",
    ".": "...../...../...../...../...../...../00100",
    ",": "...../...../...../...../...../00100/01000",
    ":": "...../00100/...../...../...../00100/.....",
    ";": "...../00100/...../...../...../00100/01000",
    "!": "00100/00100/00100/00100/00100/...../00100",
    "?": "01110/10001/00001/00110/00100/...../00100",
    "'": "00100/00100/01000/...../...../...../.....",
    '"': "01010/01010/...../...../...../...../.....",
    "-": "...../...../...../11111/...../...../.....",
    "(": "00010/00100/01000/01000/01000/00100/00010",
    ")": "01000/00100/00010/00010/00010/00100/01000",
    "/": "00001/00010/00010/00100/01000/01000/10000",
    "&": "01100/10010/10100/01000/10101/10010/01101",
    "%": "11001/11010/00010/00100/01000/01011/10011",
    "+": "...../00100/00100/11111/00100/00100/.....",
    "·": "...../...../...../00100/...../...../.....",
    "°": "01110/10001/10001/01110/...../...../.....",
    "$": "00100/01111/10100/01110/00101/11110/00100",
    "=": "...../...../11111/...../11111/...../.....",
    "•": "...../...../01100/01100/01100/...../.....",
    "£": "00110/01000/01000/01110/01000/01000/01110",
    "×": "10001/01010/00100/01010/10001/...../.....",
    ">": "10000/01000/00100/00010/00100/01000/10000",
    "<": "00001/00010/00100/01000/00100/00010/00001",
    "[": "01110/01000/01000/01000/01000/01000/01110",
    "]": "01110/00010/00010/00010/00010/00010/01110",
    "_": "...../...../...../...../...../...../11111",
    "#": "01010/01010/11111/01010/11111/01010/01010",
}
# En/em dashes render as a hyphen; curly quotes as straight ones.
FONT["–"] = FONT["-"]
FONT["—"] = FONT["-"]
FONT["’"] = FONT["'"]
FONT["‘"] = FONT["'"]
FONT["“"] = FONT['"']
FONT["”"] = FONT['"']

GLYPHS = {}
for _ch, _rows in FONT.items():
    GLYPHS[_ch] = tuple(tuple(1 if c == "1" else 0 for c in row)
                        for row in _rows.split("/"))


def text_width(s, scale):
    """Pixel width of s at the given scale (6 px advance per glyph)."""
    return len(s) * 6 * scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set_px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.set_px(cx - dx, cy + dy, c)
            self.set_px(cx + dx, cy + dy, c)

    def polygon(self, pts, c):
        """Scanline fill of a polygon given as [(x, y), ...] in pixels."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, int(min(ys)))
        y1 = min(self.h - 1, int(max(ys)))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    if y2p != y1p:
                        x = x1 + (y - y1p) * (x2 - x1) / (y2p - y1p)
                        xs.append(x)
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(xs[j]))
                xb = min(self.w - 1, int(xs[j + 1]))
                if xb >= xa:
                    self.rect(xa, y, xb - xa + 1, 1, c)

    def draw_glyph(self, x, y, ch, scale, c, bold=False):
        g = GLYPHS.get(ch)
        if g is None:
            return
        for r in range(7):
            for col in range(5):
                if g[r][col]:
                    self.rect(x + col * scale, y + r * scale,
                              scale, scale, c)
                    if bold:
                        self.rect(x + col * scale + 1, y + r * scale,
                                  scale, scale, c)

    def text(self, x, y, s, scale, c, bold=False):
        s = s.upper()
        cx = x
        for ch in s:
            self.draw_glyph(cx, y, ch, scale, c, bold)
            cx += 6 * scale
        return cx

    def text_lines(self, x, y, lines, scale, c, leading=None, bold=False):
        if leading is None:
            leading = 8 * scale
        cy = y
        for line in lines:
            self.text(x, cy, line, scale, c, bold)
            cy += leading
        return cy

# ------------------------------------------------------------------ dataset
# 28 distinct single-event stories from Fri 27 Nov 2026 (UTC).
# Each: (region, lead, detail, source, time).
# Leads are one line; details are one concise line. Every story
# carries a named source and an HH:MM UTC time: the source's
# publication or event time in UTC. No story is dated before
# 27 Nov 2026 and none after the 27 Nov cutoff. No two rows
# share one event.

HERO = [
    # (headline, fact, source, time)
    ("EU SUMMIT: NO DEAL",
     "No deal; 24 back EUR45B loan.",
     "XINHUA", "23:44 UTC"),
    ("NZ ELECTION DEADLOCK",
     "65 of 130, kingmaker decides.",
     "AP", "05:04 UTC"),
    ("HAMAS SON SURVIVES",
     "Dawn strike; son survives.",
     "REUTERS", "14:30 UTC"),
    ("SPAIN ENDS CAMPAIGN",
     "Sanchez defies polls for Sun.",
     "REUTERS", "11:36 UTC"),
]

# (region, lead, detail, source, time) - grid stories, 4 per region block.
STORIES = [
    ("EUROPE", "DUTERTE TRIAL SET FOR MON",
     "ICC trial opens 30 Nov.",
     "REUTERS", "11:00 UTC"),
    ("EUROPE", "NORSE DISPUTES LEASE END",
     "Lessors end 12 jet leases",
     "REUTERS", "13:20 UTC"),
    ("EUROPE", "8 DEAD ON CANARY BOAT",
     "About 100 aboard rescued.",
     "REUTERS", "16:17 UTC"),
    ("EUROPE", "S&P CUTS FRANCE OUTLOOK",
     "Outlook negative, A+ kept",
     "REUTERS", "21:11 UTC"),

    ("MIDDLE EAST", "LEBANON SEEKS UN ROLE",
     "UNIFIL stays past Dec 31.",
     "AP", "16:45 UTC"),
    ("MIDDLE EAST", "MECCA PACT RATIFIED",
     "Erdogan ratifies the pact",
     "REUTERS", "09:48 UTC"),
    ("MIDDLE EAST", "US DISABLES IRAN SHIP",
     "Pacific Archer disabled.",
     "REUTERS", "18:03 UTC"),
    ("MIDDLE EAST", "KUWAIT SUMMONS IRAN ENVOY",
     "Protest over drone deaths",
     "IANS", "18:04 UTC"),

    ("AMERICAS", "MEXICO PROTESTS DEA LINE",
     "Protests DEA tip line.",
     "REUTERS", "15:25 UTC"),
    ("AMERICAS", "US AIR FORCE CLOUD HACKED",
     "Hackers breach Cloud One.",
     "REUTERS", "11:12 UTC"),
    ("AMERICAS", "TRUMP BACKS IRAQ DRIVE",
     "Backs PM on oil smuggling",
     "REUTERS", "11:48 UTC"),
    ("AMERICAS", "BRAZIL MARKETS RALLY",
     "Real +4.7%; Bovespa +3.9%",
     "REUTERS", "17:10 UTC"),

    ("ASIA-PACIFIC", "SEOUL FREES 6 N. KOREANS",
     "Six sent home; one stays.",
     "YONHAP", "03:53 UTC"),
    ("ASIA-PACIFIC", "PATTERSON IN HIGH COURT",
     "Fights murder convictions",
     "AAP", "05:26 UTC"),
    ("ASIA-PACIFIC", "CPTPP OPENS 3-WAY TALKS",
     "Three in accession talks",
     "REUTERS", "09:25 UTC"),
    ("ASIA-PACIFIC", "TAIWAN GROWTH SOARS",
     "Best growth since 1978.",
     "REUTERS", "13:56 UTC"),

    ("AFRICA", "ZAMBIA HOLDS KEY RATE",
     "Rate held at 10.75%.",
     "REUTERS", "09:37 UTC"),
    ("AFRICA", "NIGERIA ATTACK KILLS 17",
     "Attack in Plateau state.",
     "REUTERS", "12:15 UTC"),
    ("AFRICA", "UGANDA TESTS EBOLA SHOT",
     "First mRNA Ebola trial.",
     "REUTERS", "16:09 UTC"),
    ("AFRICA", "MASHABA IS JOBURG MAYOR",
     "ANC deal elects Mashaba",
     "REUTERS", "17:46 UTC"),

    ("MARKETS", "CHINA PROFITS JUMP 20.1%",
     "Fastest in five months.",
     "REUTERS", "01:30 UTC"),
    ("MARKETS", "SHANGHAI STOCKS JUMP 3.7%",
     "Biggest gain in two years",
     "REUTERS", "07:00 UTC"),
    ("MARKETS", "BRENT CRUDE AT $97.30",
     "Oil up on Gulf tensions.",
     "REUTERS", "09:35 UTC"),
    ("MARKETS", "BOXING CUP FINALS OPEN",
     "132 boxers, 30 nations.",
     "WORLD BOXING", "12:00 UTC"),
]

BLOCK_ORDER = ["EUROPE", "AMERICAS", "ASIA-PACIFIC",
               "MIDDLE EAST", "AFRICA", "MARKETS"]
BLOCK_TITLES = {
    "EUROPE": "EUROPE",
    "AMERICAS": "AMERICAS",
    "ASIA-PACIFIC": "ASIA-PACIFIC",
    "MIDDLE EAST": "MIDDLE EAST",
    "AFRICA": "AFRICA",
    "MARKETS": "MARKETS · SCIENCE · SPORT",
}

# Map pins: (lon, lat, number, label, label_dx, label_dy).
# Numbered pins 1-4 match Top Stories 1-4 exactly; the rest are
# unnumbered dots (number None) for secondary locations.
PINS = [
    (4.35, 50.85, "1", "BRUSSELS", 10, -4),
    (174.8, -41.3, "2", "WELLINGTON", -130, -4),
    (34.47, 31.5, "3", "GAZA CITY", 10, 12),
    (-3.7, 40.4, "4", "MADRID", -82, 10),
    (28.3, -15.4, None, "LUSAKA", 10, -4),
    (69.2, 41.3, None, "TASHKENT", 10, -4),
    (-99.1, 19.4, None, "MEXICO CITY", 10, -4),
    (-47.9, -15.8, None, "BRASILIA", 10, -4),
    (121.6, 25.0, None, "TAIPEI", 10, -4),
]

# Simplified continent outlines, (lon, lat) points, equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
     (-80, 62), (-76, 62), (-70, 58), (-65, 60), (-60, 55), (-55, 47),
     (-60, 45), (-65, 44), (-70, 41), (-75, 36), (-80, 32), (-81, 26),
     (-85, 30), (-90, 29), (-97, 26), (-100, 22), (-105, 20), (-110, 23),
     (-114, 28), (-117, 33), (-122, 37), (-124, 42), (-124, 48), (-130, 54),
     (-140, 60), (-152, 58), (-162, 55), (-168, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-40, 64), (-32, 68), (-22, 70), (-25, 74),
     (-40, 76), (-55, 74), (-58, 70)],
    # South America
    [(-79, 9), (-75, 11), (-70, 12), (-64, 10), (-60, 8), (-53, 5),
     (-50, 0), (-44, -3), (-35, -8), (-37, -13), (-39, -20), (-41, -23),
     (-48, -27), (-53, -33), (-58, -38), (-62, -41), (-66, -46), (-68, -50),
     (-69, -54), (-71, -53), (-73, -48), (-73, -40), (-72, -30), (-71, -20),
     (-75, -15), (-78, -8), (-81, -4), (-80, 1), (-79, 7)],
    # Africa
    [(-17, 15), (-16, 20), (-12, 25), (-8, 30), (-5, 35), (0, 36), (10, 37),
     (15, 32), (20, 32), (25, 32), (30, 31), (33, 27), (35, 23), (38, 18),
     (40, 15), (43, 11), (48, 11), (51, 10), (48, 5), (44, 0), (41, -5),
     (40, -10), (38, -15), (35, -20), (33, -26), (30, -30), (27, -33),
     (22, -35), (18, -34), (16, -29), (14, -22), (12, -17), (11, -10),
     (9, -4), (9, 1), (6, 4), (0, 6), (-6, 5), (-12, 8), (-16, 12)],
    # Eurasia
    [(-10, 36), (-9, 38), (-5, 36), (-2, 37), (0, 39), (3, 42), (7, 44),
     (10, 44), (13, 45), (18, 40), (20, 40), (23, 36), (26, 38), (28, 41),
     (30, 36), (33, 36), (36, 36), (39, 38), (42, 41), (44, 39), (47, 40),
     (50, 42), (52, 44), (55, 45), (58, 47), (60, 50), (63, 53), (66, 55),
     (68, 58), (70, 60), (72, 63), (74, 66), (76, 69), (78, 71), (82, 72),
     (86, 73), (90, 75), (95, 76), (100, 77), (105, 77), (110, 76),
     (115, 74), (120, 73), (125, 72), (130, 71), (135, 71), (140, 72),
     (145, 72), (150, 70), (155, 69), (160, 69), (162, 65), (165, 62),
     (168, 66), (170, 66), (178, 65), (178, 62), (170, 60), (162, 56),
     (158, 52), (155, 48), (150, 45), (145, 42), (142, 40), (140, 38),
     (138, 35), (135, 34), (132, 33), (130, 32), (127, 35), (125, 38),
     (122, 38), (120, 34), (118, 30), (115, 25), (112, 21), (110, 20),
     (108, 18), (106, 10), (104, 8), (102, 7), (100, 8), (98, 10), (97, 14),
     (95, 16), (93, 18), (91, 22), (89, 22), (87, 21), (85, 19), (82, 16),
     (80, 13), (78, 8), (76, 10), (74, 14), (72, 20), (70, 21), (68, 23),
     (66, 25), (63, 25), (61, 25), (58, 26), (56, 27), (54, 27), (52, 28),
     (50, 29), (48, 30), (46, 29), (44, 28), (42, 26), (40, 24), (38, 21),
     (36, 19), (35, 17), (33, 15), (31, 18), (30, 21), (28, 24), (26, 27),
     (24, 30), (22, 32), (20, 34), (18, 35), (15, 36), (12, 38), (10, 37),
     (8, 37), (5, 36), (2, 37), (0, 36), (-2, 37), (-5, 36), (-8, 37)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-1, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 36), (139, 38), (141, 40),
     (143, 42), (145, 44), (143, 44), (141, 41), (139, 37), (136, 35),
     (133, 34), (131, 33)],
    # Indonesia
    [(95, 5), (98, 3), (101, 0), (104, -3), (107, -7), (110, -7), (114, -8),
     (118, -9), (120, -10), (119, -9), (115, -8), (110, -7), (106, -6),
     (102, -3), (99, 1), (96, 4)],
    # New Guinea
    [(131, -1), (135, -3), (138, -5), (141, -6), (144, -7), (147, -8),
     (150, -10), (148, -9), (145, -8), (141, -8), (137, -6), (134, -4),
     (131, -2)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (122, -34), (126, -32),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (144, -38),
     (147, -39), (150, -37), (153, -32), (153, -27), (151, -24), (148, -20),
     (146, -19), (143, -15), (142, -12), (140, -17), (137, -16), (135, -14),
     (133, -12), (131, -12), (129, -14), (126, -14), (123, -17), (120, -20),
     (116, -21), (114, -22)],
    # New Zealand
    [(167, -45), (169, -43), (172, -41), (174, -39), (176, -38), (178, -38),
     (176, -40), (174, -42), (172, -43), (169, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (45, -25),
     (44, -20)],
]

# ------------------------------------------------------------------ render
def render_masthead(cv):
    cv.rect(0, 0, W, 88, DARK)
    cv.rect(0, 88, W, 2, GOLD)
    cv.text(24, 16, "WORLD NEWS", 5, bytes((255, 255, 255)), bold=True)
    date = "FRIDAY, 27 NOVEMBER 2026"
    cv.text(W - 24 - text_width(date, 3), 24, date, 3,
            bytes((255, 255, 255)), bold=True)
    cv.text(24, 62, "28 VERIFIED GLOBAL EVENTS  ·  ALL REGIONS  ·  ALL IN UTC",
            2, DARK_SUB)


def render_map(cv, x0, y0, x1, y1):
    cv.rect(x0, y0, x1 - x0, y1 - y0, MAP_BG)
    lon0, lon1 = -168.0, 192.0
    lat0, lat1 = 72.0, -58.0

    def px(lon, lat):
        x = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
        y = y0 + (lat0 - lat) / (lat0 - lat1) * (y1 - y0)
        return (int(x), int(y))

    for cont in CONTINENTS:
        cv.polygon([px(lon, lat) for lon, lat in cont], LAND)
    # graticule
    for lon in range(-150, 181, 30):
        gx = px(lon, 0)[0]
        cv.vline(gx, y0, y1 - y0, bytes((214, 222, 230)))
    for lat in range(60, -59, -30):
        gy = px(0, lat)[1]
        cv.hline(x0, gy, x1 - x0, bytes((214, 222, 230)))
    # re-draw land over graticule lines that crossed it
    for cont in CONTINENTS:
        cv.polygon([px(lon, lat) for lon, lat in cont], LAND)
    cv.text(x0 + 10, y0 + 8, "WHERE IT HAPPENED", 1, MUTED, bold=True)
    for lon, lat, num, label, dx, dy in PINS:
        px_, py_ = px(lon, lat)
        if num is None:
            cv.circle(px_, py_, 5, PIN)
            cv.ring(px_, py_, 5, bytes((255, 255, 255)))
        else:
            cv.circle(px_, py_, 9, PIN)
            cv.ring(px_, py_, 9, bytes((255, 255, 255)))
            cv.text(px_ - 3, py_ - 3, num, 1, PIN_NUM, bold=True)
        cv.text(px_ + dx, py_ + dy, label, 2 if num is not None else 1,
                INK, bold=True)


def render_hero(cv):
    # map panel
    render_map(cv, 16, 96, 600, 368)
    # top-4 column
    x0, x1 = 612, 1008
    cv.text(x0, 100, "TOP 4 STORIES", 2, INK, bold=True)
    cv.hline(x0, 120, x1 - x0, INK)
    cy = 126
    for i, (head, fact, src, when) in enumerate(HERO):
        cv.rect(x0, cy, x1 - x0, 60, CARD)
        cv.rect(x0, cy, 3, 60, PIN)
        cv.circle(x0 + 16, cy + 13, 9, PIN)
        cv.text(x0 + 13, cy + 10, str(i + 1), 1, PIN_NUM, bold=True)
        tx = x0 + 32
        # Scale-3 headline (one bold line), one crisp fact line, then
        # the source + time line with breathing room above the next
        # card; a 1 px divider separates the cards.
        cv.text(tx, cy + 4, head, 3, INK, bold=True)
        flines = wrap_text(fact, 2, x1 - tx - 10)
        cv.text_lines(tx, cy + 28, flines[:1], 2, INK, leading=16)
        cv.text(tx, cy + 48, src + " · " + when, 1, MUTED, bold=True)
        if i < len(HERO) - 1:
            cv.hline(x0, cy + 59, x1 - x0, LINE)
        cy += 60
    # hero is 96..368: header 100..120, cards 126..366 (4 x 60 = 240)


def render_grid(cv):
    cols = [16, 352, 688]
    rows = [374, 690]
    col_w = 320
    row_h = 306
    for bi, region in enumerate(BLOCK_ORDER):
        bx = cols[bi % 3]
        by = rows[bi // 3]
        items = [s for s in STORIES if s[0] == region]
        cv.rect(bx, by, col_w, row_h, CARD)
        cv.rect(bx, by, col_w, 28, REGION_COLORS[region])
        cv.text(bx + 10, by + 7, BLOCK_TITLES[region], 2,
                bytes((255, 255, 255)), bold=True)
        # One item per 68 px slot: 1 bold headline line in the region
        # colour, 1 concise summary line in dark slate, then the
        # source + HH:MM UTC line at scale 2. 12 px of breathing
        # room separates one story from the next.
        sy = by + 34
        for idx, (region_, lead, detail, src, when) in enumerate(items):
            cv.text(bx + 10, sy, lead, 2, REGION_COLORS[region], bold=True)
            cv.text(bx + 10, sy + 19, detail, 2, SLATE)
            cv.text(bx + 10, sy + 42, src + " · " + when, 2, SRC, bold=True)
            sy += 68
            if idx < len(items) - 1:
                cv.hline(bx + 10, sy - 2, col_w - 20, LINE)


def render_footer(cv):
    cv.rect(0, 1000, W, 24, DARK)
    note = ("28 STORIES FROM FRI 27 NOV 2026 - ALL 28 VERIFIED - EVERY "
            "STORY CARRIES ITS SOURCE AND TIME IN UTC.")
    cv.text(16, 1008, note, 1, DARK_SUB, bold=True)


def render():
    cv = Canvas(W, H, BG)
    render_masthead(cv)
    render_hero(cv)
    render_grid(cv)
    render_footer(cv)
    return cv


# ---------------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    data = png_bytes(render())
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    return out


if __name__ == "__main__":
    main(sys.argv)
