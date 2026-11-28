#!/usr/bin/env python3
"""Draws the one-page world-news summary for Friday 27 November 2026.

Original vector-style scenes drawn with Pillow at build time; the finished
page is committed as entry.png and shipped by main.py. No photos, no logos,
no external assets: system fonts only.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
MX = 18                      # page margin
CW = W - 2 * MX              # content width

NAVY = (13, 34, 64)
NAVY2 = (21, 52, 96)
PAPER = (250, 247, 240)
INK = (24, 26, 30)
GREY = (96, 100, 108)
RED = (178, 34, 40)
GOLD = (198, 148, 32)
TEAL = (14, 116, 118)
SKY = (168, 205, 232)
SEA = (38, 92, 140)

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    return ImageFont.truetype(FD + name, size)
SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SERIF_I = lambda s: F("DejaVuSerif.ttf", s)  # no italic file on this box
SANS = lambda s: F("DejaVuSans.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS_O = lambda s: F("DejaVuSans.ttf", s)  # no oblique file on this box

REGIONS = [
    ("EUROPE", 8, (31, 90, 160)), ("E. EUROPE", 4, (90, 60, 140)),
    ("MIDDLE EAST", 6, (178, 90, 30)), ("AFRICA", 3, (30, 130, 76)),
    ("SOUTH ASIA", 3, (200, 120, 20)), ("EAST ASIA", 4, (190, 40, 60)),
    ("SE ASIA", 2, (20, 140, 140)), ("OCEANIA", 3, (70, 130, 200)),
    ("N. AMERICA", 4, (40, 110, 70)), ("LATIN AMERICA", 3, (150, 60, 120)),
]
REGCOL = {n: c for n, _, c in REGIONS}

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def text_block(d, x, y, text, font, fill, maxw, lh, maxlines=None):
    lines = wrap(d, text, font, maxw)
    if maxlines and len(lines) > maxlines:
        lines = lines[:maxlines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y

def chip(d, x, y, label, fill):
    f = SANS_B(10)
    w = d.textlength(label, font=f) + 10
    d.rounded_rectangle([x, y, x + w, y + 15], 3, fill=fill)
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return w

SURE_FILL = {"OFFICIAL": (20, 110, 60), "CONFIRMED": (31, 90, 160),
             "REPORTED": (200, 120, 20), "ON RECORD": (90, 60, 140),
             "CLAIM": (178, 34, 40)}

def badge_num(d, x, y, n, col):
    d.ellipse([x, y, x + 26, y + 26], fill=col)
    s = str(n)
    f = SANS_B(14 if n < 10 else 12)
    w = d.textlength(s, font=f)
    d.text((x + 13 - w / 2, y + 4), s, font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- scenes
# Every scene is drawn into its own tile-sized image and pasted, so shapes
# can never bleed outside the tile (Pillow does not clip to rectangles).

def scene_base(w, h, top, bottom):
    im = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(im)
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(0, i), (w, i)], fill=tuple(
            int(top[c] + (bottom[c] - top[c]) * t) for c in range(3)))
    return im, d

def banner(d, w, h, label, y=None, fill=RED):
    f = SANS_B(13)
    tw = d.textlength(label, font=f)
    yy = h - 24 if y is None else y
    d.rectangle([0, yy, w, yy + 24], fill=fill)
    d.text(((w - tw) / 2, yy + 4), label, font=f, fill=(255, 255, 255))

def sc_ship(w, h):
    im, d = scene_base(w, h, (240, 190, 130), SEA)
    d.rectangle([0, h * 0.52, w, h], fill=SEA)
    for i in range(5):  # waves
        d.arc([10 + i * 46, h * 0.66, 46 + i * 46, h * 0.66 + 12], 0, 180, fill=(210, 230, 245), width=2)
    hull = [(18, h * 0.60), (w - 40, h * 0.60), (w - 58, h * 0.76), (34, h * 0.76)]
    d.polygon(hull, fill=(30, 34, 44))
    cols = [(200, 60, 50), (40, 110, 160), (220, 150, 40), (60, 140, 90), (150, 70, 120)]
    for i, c in enumerate(cols):
        x = 44 + i * 32
        d.rectangle([x, h * 0.44, x + 28, h * 0.60], fill=c)
    d.rectangle([w - 66, h * 0.36, w - 46, h * 0.60], fill=(60, 64, 74))  # bridge
    d.polygon([(w * 0.62, 10), (w * 0.72, 20), (w * 0.63, 22), (w * 0.58, 30), (w * 0.60, 16)],
              fill=(40, 44, 54))  # plane
    banner(d, w, h, "SHIP DISABLED")
    return im

def sc_chart(w, h):
    im, d = scene_base(w, h, (16, 28, 54), (16, 28, 54))
    base = h * 0.80
    pts = []
    x, y = 14, base
    for i in range(9):
        y -= (4 + i * 2.2)
        pts.append((x, y)); x += (w - 60) / 9
    d.line(pts, fill=GOLD, width=3)
    for px, py in pts[::2]:  # candles
        d.rectangle([px - 3, py - 7, px + 3, py + 9], fill=(60, 200, 120))
    ax, ay = pts[-1]
    d.polygon([(ax, ay - 4), (ax - 16, ay + 2), (ax - 4, ay + 10)], fill=GOLD)
    d.text((38, 8), "CSI 300 +4.2%", font=SANS_B(17), fill=(120, 230, 150))
    return im

def sc_dots(w, h, total, left_n, left_c, mid_n, mid_c, right_c, label):
    im, d = scene_base(w, h, (250, 248, 242), (250, 248, 242))
    rows = 5
    per = math.ceil(total / rows)
    r = 6
    x0, y0 = 14, 10
    idx = 0
    for row in range(rows):
        for k in range(per):
            if idx >= total:
                break
            cx = x0 + k * (2 * r + 5) + r
            cy = y0 + row * (2 * r + 4) + r
            if idx < left_n:
                c = left_c
            elif idx < left_n + mid_n:
                c = mid_c
            else:
                c = right_c
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
            idx += 1
    banner(d, w, h, label, fill=NAVY)
    return im

def sc_drones(w, h):
    im, d = scene_base(w, h, (14, 20, 44), (30, 40, 74))
    for sx, sy in [(20, 12), (70, 22), (150, 8), (200, 26), (110, 16)]:
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(230, 235, 245))
    for bx, bw, bh in [(6, 34, 26), (44, 26, 36), (74, 40, 22), (118, 30, 32), (152, 44, 26), (200, 30, 34)]:
        d.rectangle([bx, h - 24 - bh, bx + bw, h - 24], fill=(10, 14, 26))
        for wy in range(int(h - 24 - bh) + 5, h - 30, 8):
            d.point((bx + 6, wy), fill=(250, 210, 90)); d.point((bx + 16, wy), fill=(250, 210, 90))
    for dx, dy in [(40, 26), (96, 16), (150, 30), (196, 14)]:
        d.polygon([(dx, dy), (dx + 14, dy + 3), (dx + 6, dy + 7)], fill=(200, 210, 225))
        d.arc([dx - 6, dy + 4, dx + 16, dy + 26], 200, 320, fill=(250, 120, 90), width=2)
    d.ellipse([w * 0.52, 12, w * 0.52 + 14, 26], fill=(250, 170, 60))
    banner(d, w, h, "155 DRONES")
    return im

def sc_sub(w, h):
    im, d = scene_base(w, h, (24, 62, 104), (14, 40, 74))
    cy = h * 0.52
    d.polygon([(16, cy), (w - 52, cy - 10), (w - 18, cy + 2), (w - 52, cy + 12), (16, cy + 8)], fill=(16, 20, 28))
    d.rectangle([w * 0.42, cy - 22, w * 0.52, cy - 8], fill=(16, 20, 28))
    d.rectangle([w * 0.455, cy - 30, w * 0.475, cy - 22], fill=(16, 20, 28))
    d.text((w - 92, cy - 6), "PERM", font=SANS_B(12), fill=(200, 210, 220))
    for i in range(4):
        d.arc([20 + i * 52, h * 0.78, 52 + i * 52, h * 0.78 + 10], 0, 180, fill=(120, 170, 210), width=2)
    return im

def sc_building(w, h, dome_c, label, flag_c=None):
    im, d = scene_base(w, h, (214, 228, 240), (240, 244, 248))
    bw = w * 0.72; bx = (w - bw) / 2; by = h - 26
    d.polygon([(bx + bw * 0.5, 8), (bx + bw * 0.28, by - 34), (bx + bw * 0.72, by - 34)], fill=dome_c)
    d.rectangle([bx, by - 30, bx + bw, by], fill=(226, 220, 206))
    for i in range(5):
        x = bx + 8 + i * (bw - 16) / 4
        d.rectangle([x, by - 24, x + 5, by - 6], fill=(90, 100, 115))
    if flag_c:
        d.rectangle([w * 0.5 - 1, 2, w * 0.5 + 1, 14], fill=(60, 60, 60))
        d.rectangle([w * 0.5, 2, w * 0.5 + 16, 9], fill=flag_c)
    if label:
        banner(d, w, h, label, fill=NAVY)
    return im

def sc_court(w, h, label):
    im, d = scene_base(w, h, (232, 222, 200), (244, 238, 226))
    bw = w * 0.8; bx = (w - bw) / 2; by = h - 26
    d.polygon([(bx - 6, by - 44), (bx + bw + 6, by - 44), (bx + bw * 0.5, by - 60)], fill=(120, 96, 60))
    for i in range(4):
        x = bx + 6 + i * (bw - 12) / 3
        d.rectangle([x, by - 40, x + 7, by - 4], fill=(250, 246, 236))
    d.rectangle([bx - 6, by - 4, bx + bw + 6, by], fill=(120, 96, 60))
    banner(d, w, h, label)
    return im

def sc_bowl(w, h):
    im, d = scene_base(w, h, (240, 232, 208), (246, 240, 222))
    cx, cy = w * 0.60, h * 0.42
    d.pieslice([cx - 52, cy - 16, cx + 52, cy + 34], 0, 180, fill=(150, 84, 44))
    d.rectangle([cx - 52, cy - 18, cx + 52, cy - 12], fill=(120, 64, 34))
    for i in range(4):  # wheat
        x = 22 + i * 14
        d.line([(x, h - 26), (x + 3, 22)], fill=(190, 150, 50), width=2)
        for k in range(3):
            d.ellipse([x - 3, 26 + k * 10, x + 3, 34 + k * 10], fill=(214, 172, 70))
    banner(d, w, h, "16 HOTSPOTS", fill=(150, 84, 44))
    return im

def sc_clinic(w, h):
    im, d = scene_base(w, h, (226, 220, 208), (238, 234, 224))
    bx, by = w * 0.16, h - 26
    d.rectangle([bx, 16, bx + w * 0.52, by], fill=(238, 236, 230), outline=(120, 116, 106))
    d.rectangle([bx + w * 0.20, 26, bx + w * 0.32, 44], fill=RED)
    d.rectangle([bx + w * 0.235, 21, bx + w * 0.285, 49], fill=RED)
    for i in range(3):
        d.rectangle([bx + 8 + i * 26, by - 22, bx + 20 + i * 26, by - 8], fill=(110, 120, 130))
    banner(d, w, h, "MSF CLINIC HIT")
    return im

def sc_skater(w, h):
    im, d = scene_base(w, h, (206, 230, 244), (236, 246, 252))
    d.rectangle([0, h - 26, w, h - 24], fill=(150, 190, 220))
    cx, cy = w * 0.44, h * 0.40
    d.ellipse([cx - 6, cy - 22, cx + 6, cy - 10], fill=(30, 34, 44))       # head
    d.line([(cx, cy - 10), (cx + 10, cy + 12)], fill=(30, 34, 44), width=4)  # torso
    d.line([(cx + 10, cy + 12), (cx + 26, cy + 26)], fill=(30, 34, 44), width=4)
    d.line([(cx + 10, cy + 12), (cx - 12, cy + 30)], fill=(30, 34, 44), width=4)
    d.line([(cx, cy - 8), (cx - 20, cy + 2)], fill=(30, 34, 44), width=4)
    d.line([(cx, cy - 8), (cx + 22, cy - 14)], fill=(30, 34, 44), width=4)
    d.arc([cx - 30, cy + 20, cx + 34, cy + 44], 0, 180, fill=(120, 170, 210), width=2)
    banner(d, w, h, "114.81", fill=TEAL)
    return im

def sc_flags(w, h, c1, c2, label):
    im, d = scene_base(w, h, (228, 234, 240), (240, 244, 248))
    for i, c in enumerate([c1, c2]):
        x = w * (0.16 + i * 0.38)
        d.rectangle([x, 10, x + 3, h - 30], fill=(70, 70, 70))
        d.rectangle([x + 3, 12, x + 3 + w * 0.26, 12 + h * 0.34], fill=c)
    d.rectangle([w * 0.16 + 3, 12 + h * 0.11, w * 0.16 + 3 + w * 0.26, 12 + h * 0.225], fill=(255, 255, 255))
    banner(d, w, h, label, fill=NAVY)
    return im

# ---------------------------------------------------------------- tiles

def tile(page, x, y, w, h, n, reg, kicker, sure, headline, body, scene,
         why=None, source=None, big=False):
    d = ImageDraw.Draw(page)
    sh = 88 if big else 58
    page.paste(scene(w, sh), (x, y))
    d = ImageDraw.Draw(page)
    badge_num(d, x + 6, y + 6, n, REGCOL[reg])
    ky = y + sh + (5 if big else 4)
    d.text((x + 2, ky), kicker, font=SANS_B(11 if big else 10), fill=REGCOL[reg])
    sw = d.textlength(sure, font=SANS_B(10)) + 10
    chip(d, x + w - sw, ky - 1, sure, SURE_FILL[sure])
    hy = ky + (17 if big else 13)
    hy = text_block(d, x + 2, hy, headline, SERIF_B(22 if big else 17.5), INK,
                    w - 4, 24 if big else 19, 3 if big else 2)
    by = text_block(d, x + 2, hy + 2, body, SANS(14 if big else 12.5), (52, 54, 60),
                    w - 4, 17 if big else 15.5, 3 if big else 2)
    if why:
        wy = by + 4
        d.text((x + 2, wy), "WHY IT MATTERS ", font=SANS_B(11), fill=RED)
        wx = x + 2 + d.textlength("WHY IT MATTERS ", font=SANS_B(11))
        d.text((wx, wy + 0.5), why, font=SANS_O(11.5), fill=(52, 54, 60))
    if source and big:
        d.text((x + 2, y + h - 13), source, font=SANS(9), fill=GREY)

LAND = [
    "                                                          ",
    "        1111                                              ",
    "     1111111111  1111      1111111111111111111            ",
    "    1111111111111111111  111111111111111111111111111      ",
    "     11111111111 11111    11111111111111111111111111     ",
    "      111111111  111       1111111111111111 1111111      ",
    "       1111111   11         111111111111111111111       ",
    "        11111                1111111111111111111        ",
    "         1111                 11111111111111111         ",
    "         111                   111111111111111          ",
    "          11                    1111111111111           ",
    "          11                     11111111111            ",
    "          11                      111111111             ",
    "          11                       11111111             ",
    "          11                        11111               ",
    "          1                          111                ",
    "          1                          11       11        ",
    "                                      1       1111      ",
    "                                                          ",
]
PINS = {  # story number -> (fx, fy, region) over the map box
    1: (0.56, 0.34, "MIDDLE EAST"), 2: (0.80, 0.36, "EAST ASIA"),
    3: (0.94, 0.86, "OCEANIA"), 4: (0.50, 0.16, "E. EUROPE"),
    5: (0.425, 0.13, "EUROPE"), 6: (0.45, 0.23, "EUROPE"),
    7: (0.52, 0.58, "AFRICA"), 8: (0.79, 0.62, "SE ASIA"),
    9: (0.455, 0.32, "EUROPE"), 10: (0.545, 0.33, "MIDDLE EAST"),
    11: (0.66, 0.40, "SOUTH ASIA"), 12: (0.85, 0.32, "EAST ASIA"),
    13: (0.535, 0.26, "E. EUROPE"),
}

def sc_cyber(w, h):
    img = Image.new("RGB", (w, h), (22, 30, 52)); d = ImageDraw.Draw(img)
    d.rectangle([10, 6, 70, h - 16], fill=(38, 48, 74))
    for r in range(3):
        for c in range(4):
            col = (250, 200, 90) if (r * 4 + c) % 3 else (70, 80, 105)
            d.rectangle([16 + c * 13, 10 + r * 9, 24 + c * 13, 16 + r * 9], fill=col)
    d.rectangle([92, 8, 168, h - 22], fill=(10, 14, 24), outline=(90, 200, 220), width=1)
    midy = (h - 14) // 2
    d.line([98, midy, 118, midy, 126, midy - 8, 134, midy, 162, midy],
           fill=(255, 90, 80), width=2)
    banner(d, w, h, "OFFLINE", fill=RED)
    return img

def sc_bogor(w, h):
    img = Image.new("RGB", (w, h), (146, 116, 74)); d = ImageDraw.Draw(img)
    d.polygon([(0, h - 16), (0, 14), (70, 26), (130, 10), (w, 22), (w, h - 16)],
              fill=(122, 94, 56))
    d.polygon([(0, h - 16), (60, h - 30), (130, h - 18), (w, h - 28), (w, h - 16)],
              fill=(96, 72, 42))
    d.rectangle([84, h - 34, 112, h - 16], fill=(30, 24, 18))
    for i, cx in enumerate((30, 52, 140, 162)):
        yy = h - 30 + (i % 2) * 4
        d.ellipse([cx, yy, cx + 5, yy + 5], fill=(240, 160, 40))
    banner(d, w, h, "SEARCH ENDED", fill=(120, 40, 30))
    return img

def sc_truce(w, h):
    img = Image.new("RGB", (w, h), (168, 205, 224)); d = ImageDraw.Draw(img)
    d.rectangle([0, h - 26, w, h - 16], fill=(38, 96, 128))
    for i in range(5):
        x0 = 12 + i * 38
        d.arc([x0, h - 24, x0 + 22, h - 14], 0, 180, fill=(120, 190, 220), width=2)
    d.line([52, 8, 52, h - 24], fill=(70, 60, 50), width=2)
    d.rectangle([52, 8, 76, 15], fill=(60, 110, 190))
    d.rectangle([52, 15, 76, 22], fill=(245, 205, 60))
    d.line([128, 8, 128, h - 24], fill=(70, 60, 50), width=2)
    d.polygon([(128, 8), (152, 12), (128, 17)], fill=(245, 245, 245))
    banner(d, w, h, "CEASEFIRE OFFER", fill=NAVY2)
    return img

def world_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(233, 238, 242), outline=(190, 196, 204))
    rows, cols = len(LAND), len(LAND[0])
    cw, ch = w / cols, (h - 14) / rows
    for r, row in enumerate(LAND):
        for c, cell in enumerate(row):
            if cell == "1":
                d.ellipse([x + c * cw + 1, y + 4 + r * ch + 1,
                           x + (c + 1) * cw - 1, y + 4 + (r + 1) * ch - 1],
                          fill=(178, 188, 198))
    for n, (fx, fy, reg) in PINS.items():
        px, py = x + fx * w, y + fy * h
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=REGCOL[reg])
        s = str(n)
        f = SANS_B(10)
        d.text((px - d.textlength(s, font=f) / 2, py - 6), s, font=f, fill=(255, 255, 255))

LIST = [
    (14, "LATIN AMERICA", "Mexico City", "Protests US cartel tip line"),
    (15, "EUROPE", "Paris", "Q3 output revised down to -0.2%"),
    (16, "EUROPE", "Madrid", "Last rallies before Sun. vote"),
    (17, "EUROPE", "El Hierro", "8 dead on a migrant boat"),
    (18, "EUROPE", "Belgrade", "Student List runs a chemist"),
    (19, "EUROPE", "Oslo", "Norse Atlantic files bankruptcy"),
    (20, "E. EUROPE", "Petersburg", "45 Ukrainian drones downed"),
    (21, "MIDDLE EAST", "Beirut", "Plan to keep UNIFIL at work"),
    (22, "MIDDLE EAST", "Taiz", "Houthis: Saudi strike kills 11"),
    (23, "MIDDLE EAST", "Jerusalem", "Eisenkot: Likud stalls talks"),
    (24, "MIDDLE EAST", "Baghdad", "Trump backs smuggling curbs"),
    (25, "AFRICA", "Lubero", "Uganda to pull its troops out"),
    (26, "AFRICA", "Nairobi", "Obado: 25 years for murder"),
    (27, "SOUTH ASIA", "Islamabad", "Mecca pact rebukes Houthis"),
    (28, "EAST ASIA", "Taipei", "Poll eve; 30 China jets near"),
    (29, "EAST ASIA", "Beijing", "Industrial profits up 20.1%"),
    (30, "SE ASIA", "Hanoi", "Indonesia gets CPTPP entry path"),
    (31, "OCEANIA", "Canberra", "Sanctions, Iran-backed arson"),
    (32, "OCEANIA", "Brisbane", "Overton 5-12 routs Australia"),
    (33, "N. AMERICA", "New York", "Dow's best week since 2022"),
    (34, "N. AMERICA", "Washington", "Air Force cloud breach"),
    (35, "N. AMERICA", "California", "OpenAI countersues Apple"),
    (36, "LATIN AMERICA", "San Juan", "Protests over power bills"),
    (37, "E. EUROPE", "Severodvinsk", "Perm sub joins, Zircons fitted"),
    (38, "SOUTH ASIA", "Dhaka", "Hasina sets 16 December return"),
    (39, "LATIN AMERICA", "Buenos Aires", "Bars central bank printing"),
    (40, "N. AMERICA", "Ottawa", "Top court upholds Bill 21 in part"),
]

def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    # masthead strip
    d.rectangle([0, 0, W, 30], fill=NAVY)
    d.text((MX, 8), "THE DAY'S NEWS, WORLDWIDE", font=SANS_B(12), fill=(255, 255, 255))
    r = "40 STORIES · 10 REGIONS · EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    d.text((W - MX - d.textlength(r, font=SANS_B(11)), 8), r, font=SANS_B(11), fill=(240, 205, 120))
    # date + sub-lead
    dt = "Friday 27 November 2026"
    f = SERIF_B(63)
    d.text(((W - d.textlength(dt, font=f)) / 2, 36), dt, font=f, fill=INK)
    sub = "Russia fires 155 drones · Chinese shares soar · 16 hunger hotspots · US disables a blockade runner"
    f2 = SERIF_I(19)
    d.text(((W - d.textlength(sub, font=f2)) / 2, 112), sub, font=f2, fill=RED)
    # region tabs
    tx, ty = MX, 142
    for name, cnt, col in REGIONS:
        label = f"{name} {cnt}"
        wpx = d.textlength(label, font=SANS_B(10.5)) + 14
        if tx + wpx > W - MX:
            break
        d.rounded_rectangle([tx, ty, tx + wpx, ty + 19], 9, fill=col)
        d.text((tx + 7, ty + 3.5), label, font=SANS_B(10.5), fill=(255, 255, 255))
        tx += wpx + 5
    # timeline
    d.rectangle([MX, 170, W - MX, 196], fill=NAVY)
    d.text((MX + 8, 177), "FRIDAY IN UTC", font=SANS_B(11), fill=(240, 205, 120))
    moments = ["01:00 NZ count", "06:00 Ukraine tally", "07:00 Shanghai close",
               "08:34 UK outage", "13:00 Norse halt",
               "17:22 US ship strike", "18:00 Wall St close"]
    mx_ = MX + 108
    for m in moments:
        t, rest = m.split(" ", 1)
        d.text((mx_, 177), t, font=SANS_B(11), fill=(255, 255, 255))
        mx_ += d.textlength(t, font=SANS_B(11)) + 3
        d.text((mx_, 177), rest, font=SANS(11), fill=(205, 218, 235))
        mx_ += d.textlength(rest, font=SANS(11)) + 9
    # big row: 3 tiles + KPI box
    by0, bh, bw, gap = 204, 268, 243, 6
    tile(page, MX, by0, bw, bh, 1, "MIDDLE EAST", "GULF OF OMAN · IRAN WAR", "OFFICIAL",
         "US says it disabled a blockade runner",
         "A strike hit the stern of the Pacific Archer, out of Bandar Abbas; crew unharmed.",
         sc_ship, why="6th ship hit since July.", source="US Central Command · AP · DW", big=True)
    tile(page, MX + (bw + gap), by0, bw, bh, 2, "EAST ASIA", "SHANGHAI · MARKETS", "OFFICIAL",
         "Beijing's pledge sends Chinese shares soaring",
         "A State Council pledge lifts the CSI 300 4.2%, its best day since October 2024.",
         sc_chart, why="Beijing backs its market.", source="State Council via Xinhua · Reuters", big=True)
    tile(page, MX + 2 * (bw + gap), by0, bw, bh, 3, "OCEANIA", "WELLINGTON · ELECTION", "OFFICIAL",
         "Final count leaves Luxon one seat short",
         "National, ACT and NZ First hold 65 of 130 seats; Opportunity's 7 MPs decide.",
         lambda w, h: sc_dots(w, h, 130, 65, (31, 90, 160), 7, GOLD, (178, 90, 90), "65 OF 130"),
         why="New election possible.", source="Electoral Commission · RNZ · BBC", big=True)
    kx = MX + 3 * (bw + gap)
    d.rectangle([kx, by0, kx + bw, by0 + bh], fill=NAVY)
    d.text((kx + 14, by0 + 12), "THE DAY IN NUMBERS", font=SANS_B(13), fill=(240, 205, 120))
    kpis = [("65 of 130", "coalition seats; 66 needed"), ("+4.2%", "CSI 300 in one day"),
            ("155", "drones fired; 110 downed"), ("€556bn", "Germany's 2027 budget"),
            ("16", "hunger hotspots, up from 13")]
    ky = by0 + 40
    for big_n, small in kpis:
        d.text((kx + 14, ky), big_n, font=SERIF_B(24), fill=(255, 255, 255))
        d.text((kx + 14, ky + 29), small, font=SANS(11.5), fill=(190, 205, 228))
        ky += 42
    # small rows
    small = [
        (4, "E. EUROPE", "UKRAINE · WAR", "OFFICIAL", "Russian drones hit rail and power",
         "110 of 155 downed; 9 regions hit; 4 killed, 3 in Nizhyn.", sc_drones, "Ukrainian Air Force · Ukrinform"),
        (5, "EUROPE", "LONDON · CYBER", "OFFICIAL", "Cyber incident hits UK benefits",
         "DWP pulls its sites; payments go out by hand.", sc_cyber, "GOV.UK · ITV"),
        (6, "EUROPE", "BERLIN · BUDGET", "OFFICIAL", "Germany backs €556bn budget",
         "€210.4bn new borrowing: 2nd only to 2021.",
         lambda w, h: sc_building(w, h, GOLD, "317-260"), "Bundestag · Reuters · DW"),
        (7, "AFRICA", "MOMBASA · JUSTICE", "OFFICIAL", "Cult pastor convicted in Kenya",
         "Paul Mackenzie is guilty of manslaughter in 123 deaths.",
         lambda w, h: sc_court(w, h, "GUILTY"), "Mombasa court · BBC · Al Jazeera"),
        (8, "SE ASIA", "BOGOR · DISASTER", "OFFICIAL", "Indonesia ends search for miners",
         "13 dead confirmed; 13 still missing at the mine.", sc_bogor, "AFP · Antara"),
        (9, "EUROPE", "ROME · HUNGER", "OFFICIAL", "UN warns of 16 hunger hotspots",
         "Gravest in Sudan, South Sudan, Nigeria, Yemen.", sc_bowl, "FAO · WFP · CBC"),
        (10, "MIDDLE EAST", "GAZA CITY · WAR", "REPORTED", "Gaza clinic strike kills 2 staff",
         "MSF: a direct hit. Israel: the two were Hamas fighters.", sc_clinic, "MSF · Israeli military · BBC"),
        (11, "SOUTH ASIA", "NEW DELHI", "REPORTED", "India backs a bigger parliament",
         "Lok Sabha seats rise by half; a 33% quota for women.",
         lambda w, h: sc_building(w, h, (200, 120, 20), "+50% SEATS"), "The Hindu · Reuters"),
        (12, "EAST ASIA", "TOKYO · SPORT", "OFFICIAL", "World-record 114.81 for Malinin",
         "Beats Nathan Chen's 113.97 from 2022.", sc_skater, "ISU · Japan Times"),
        (13, "E. EUROPE", "KYIV · DIPLOMACY", "REPORTED", "Kyiv offers a Black Sea ceasefire",
         "Ukraine proposes safe shipping and farm exports.", sc_truce, "Ukrainian presidency · Reuters"),
    ]
    sw, sh2, sgap = 193, 150, 6
    for i, s in enumerate(small):
        row, col = divmod(i, 5)
        tile(page, MX + col * (sw + sgap), 480 + row * (sh2 + 8), sw, sh2,
             s[0], s[1], s[2], s[3], s[4], s[5], s[6], source=s[7])
    # list zone
    ly = 800
    d.text((MX, ly), "ALSO ON FRIDAY 27 NOVEMBER: 27 MORE STORIES, BY REGION",
           font=SANS_B(12.5), fill=INK)
    cols_x = [MX, MX + 232, MX + 464]
    for i, (n, reg, place, text) in enumerate(LIST):
        col, row = divmod(i, 9)
        x, y = cols_x[col], ly + 24 + row * 14
        d.rectangle([x, y + 1, x + 15, y + 13], fill=REGCOL[reg])
        d.text((x + 7.5 - d.textlength(str(n), font=SANS_B(9)) / 2, y + 2), str(n),
               font=SANS_B(9), fill=(255, 255, 255))
        d.text((x + 19, y + 1), place + " ", font=SANS_B(9.5), fill=INK)
        px = x + 19 + d.textlength(place + " ", font=SANS_B(9.5))
        d.text((px, y + 1), text, font=SANS(9.5), fill=(52, 54, 60))
    world_map(d, MX + 706, ly + 22, 282, 112)
    d.text((MX + 706, ly + 140), "WHERE IT HAPPENED  pins = pictured stories",
           font=SANS_B(10), fill=GREY)
    # date check
    dy = 952
    d.rounded_rectangle([MX, dy, W - MX, dy + 44], 4, outline=RED, width=2)
    d.text((MX + 8, dy + 5), "DATE CHECK", font=SANS_B(11), fill=RED)
    dc = ("Left out, from an earlier day: Kuwait drone deaths Thu 26 · EU budget summit Thu 26 · US storm outages Thu 26 · "
          "Niger Sanam attack Thu 26 · Ibiza tanker Thu 26 · Venezuela repeal Thu 26 · Macy's parade delay Wed 25 · "
          "US tariff plan Wed 25 · Cairo tanker fire Wed 25")
    text_block(d, MX + 86, dy + 5, dc, SANS(10.5), (52, 54, 60), W - MX - (MX + 86) - 8, 13.5, 2)
    d.text((MX + 86, dy + 30), "Left out, not yet happened: Taiwan local elections Sat 28 · Victoria state election Sat 28 · Spain's general election Sun 29",
           font=SANS(10.5), fill=(52, 54, 60))
    # footer
    fy = 1004
    d.text((MX, fy), "HOW SURE:", font=SANS_B(10.5), fill=INK)
    fx = MX + 62
    for lab in ["OFFICIAL", "CONFIRMED", "REPORTED", "ON RECORD", "CLAIM"]:
        fx += chip(d, fx, fy - 2, lab, SURE_FILL[lab]) + 5
    d.text((fx + 4, fy), "Sources: Reuters · AP · BBC · DW",
           font=SANS(9.5), fill=GREY)
    r2 = "All stories: Fri 27 Nov 2026, UTC. Drawn scenes, not photos."
    d.text((W - MX - d.textlength(r2, font=SANS(10)), fy), r2, font=SANS(10), fill=GREY)
    page.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    print("entry.png written")

if __name__ == "__main__":
    main()

