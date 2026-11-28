#!/usr/bin/env python3
"""news-image-20261127 v4 — "ATLAS" framework.

New layout (hero + left rail + mosaic), drawn at 2048x2048 and downscaled
to 1024x1024 with LANCZOS so the small text stays crisp (supersampling).
Story data and scene art are carried over from draw.py (proven on v3);
scenes are rendered at their native size and upscaled into their boxes.
The finished page is committed as entry.png; main.py only delivers it.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import draw as v3

FD = "/usr/share/fonts/truetype/dejavu/"
S = 2  # supersample factor

def SERIF_B(px): return ImageFont.truetype(FD + "DejaVuSerif-Bold.ttf", int(px * S))
def SERIF(px): return ImageFont.truetype(FD + "DejaVuSerif.ttf", int(px * S))
def SANS(px): return ImageFont.truetype(FD + "DejaVuSans.ttf", int(px * S))
def SANS_B(px): return ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", int(px * S))
def SANS_O(px): return ImageFont.truetype(FD + "DejaVuSans.ttf", int(px * S))

INK = (20, 26, 34)
PAPER = (250, 247, 240)
NAVY = (16, 42, 74)
NAVY2 = (23, 58, 99)
RED = (178, 32, 26)
GOLD = (196, 146, 32)
GREY = (110, 112, 118)
TEAL = (14, 122, 109)

REGCOL = v3.REGCOL
SURE_FILL = v3.SURE_FILL

def U(v):
    return int(v * S)

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w_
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

def chip(d, x, y, label, fill, size=10):
    f = SANS_B(size)
    w_ = d.textlength(label, font=f) + U(10)
    d.rounded_rectangle([x, y, x + w_, y + U(15)], 3, fill=fill)
    d.text((x + U(5), y + U(2)), label, font=f, fill=(255, 255, 255))
    return w_

def badge_num(d, x, y, n, color):
    r = U(11)
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=color)
    s = str(n)
    f = SANS_B(12.5)
    d.text((x + r - d.textlength(s, font=f) / 2, y + r - U(8)), s, font=f,
           fill=(255, 255, 255))

def R(fn, rw, rh):
    """Tag a scene with the reference size it was designed for."""
    def g(w, h):
        return fn(w, h)
    g._ref = (rw, rh)
    return g

def scene_box(scene_fn, w, h):
    """Render a scene at its reference size (or native half size), fit to box."""
    ref = getattr(scene_fn, "_ref", None)
    if ref:
        img = scene_fn(*ref)
    else:
        img = scene_fn(max(8, w // S), max(8, h // S))
    if img.size != (w, h):
        img = img.resize((w, h), Image.LANCZOS)
    return img

# ---------- story data (texts verified for v3; list gains source tags) ----------
HERO = (4, "E. EUROPE", "UKRAINE · WAR", "OFFICIAL",
        "Russia fires 155 drones at Ukraine",
        "110 downed or suppressed by 08:00; nine regions hit; 4 killed — 3 in Nizhyn, 1 in Malyn.",
        "Rail, power and heating hit across the country.",
        "Ukrainian Air Force · Ukrinform", R(v3.sc_drones, 386, 92))
SIDES = [
    (1, "MIDDLE EAST", "GULF OF OMAN · IRAN WAR", "OFFICIAL",
     "US says it disabled a blockade runner",
     "A strike hit the stern of the Pacific Archer, out of Bandar Abbas; crew unharmed.",
     "6th ship disabled since July.", "US Central Command · AP · DW", R(v3.sc_ship, 386, 92)),
    (2, "EAST ASIA", "SHANGHAI · MARKETS", "OFFICIAL",
     "Beijing's pledge sends shares soaring",
     "CSI 300 +4.2%, its best day since October 2024, on a State Council pledge.",
     "Beijing backs its market.", "State Council via Xinhua · Reuters", R(v3.sc_chart, 386, 92)),
]
MOSAIC = [
    (3, "OCEANIA", "WELLINGTON · ELECTION", "OFFICIAL",
     "Final count: Luxon one seat short",
     "Coalition holds 65 of 130; Opportunity's 7 MPs decide.",
     R(lambda w, h: v3.sc_dots(w, h, 130, 65, (31, 90, 160), 7, v3.GOLD, (178, 90, 90), "65 OF 130"), 386, 116),
     "Electoral Commission · RNZ · BBC"),
    (5, "EUROPE", "LONDON · CYBER", "OFFICIAL", "Cyber incident hits UK benefits",
     "DWP pulls its sites; payments go out by hand.", v3.sc_cyber, "GOV.UK · ITV"),
    (6, "EUROPE", "BERLIN · BUDGET", "OFFICIAL", "Germany backs €556bn budget",
     "€210.4bn new borrowing: 2nd only to 2021.",
     lambda w, h: v3.sc_building(w, h, GOLD, "317-260"), "Bundestag · Reuters · DW"),
    (7, "AFRICA", "MOMBASA · JUSTICE", "OFFICIAL", "Cult pastor convicted in Kenya",
     "Paul Mackenzie is guilty of manslaughter in 123 deaths.",
     lambda w, h: v3.sc_court(w, h, "GUILTY"), "Mombasa court · BBC · Al Jazeera"),
    (8, "SE ASIA", "BOGOR · DISASTER", "OFFICIAL", "Indonesia ends search for miners",
     "13 dead confirmed; 13 still missing at the mine.", v3.sc_bogor, "AFP · Antara"),
    (9, "EUROPE", "ROME · HUNGER", "OFFICIAL", "UN warns of 16 hunger hotspots",
     "Gravest in Sudan, South Sudan, Nigeria, Yemen.", v3.sc_bowl, "FAO · WFP · CBC"),
    (10, "MIDDLE EAST", "GAZA CITY · WAR", "REPORTED", "Gaza clinic strike kills 2 staff",
     "MSF: a direct hit. Israel: the two were Hamas fighters.", v3.sc_clinic,
     "MSF · Israeli military · BBC"),
    (11, "SOUTH ASIA", "NEW DELHI", "REPORTED", "India backs a bigger parliament",
     "Lok Sabha seats rise by half; a 33% quota for women.",
     lambda w, h: v3.sc_building(w, h, (200, 120, 20), "+50% SEATS"), "The Hindu · Reuters"),
    (12, "EAST ASIA", "TOKYO · SPORT", "OFFICIAL", "World-record 114.81 for Malinin",
     "Beats Nathan Chen's 113.97 from 2022.", v3.sc_skater, "ISU · Japan Times"),
    (13, "E. EUROPE", "KYIV · DIPLOMACY", "REPORTED", "Kyiv offers a Black Sea ceasefire",
     "Ukraine proposes safe shipping and farm exports.", v3.sc_truce,
     "Ukrainian presidency · Reuters"),
]
LIST4 = [
    (14, "LATIN AMERICA", "Mexico City", "Protests US cartel tip line", "Reuters"),
    (15, "EUROPE", "Paris", "Q3 output revised down to -0.2%", "INSEE"),
    (16, "EUROPE", "Madrid", "Last rallies before Sun. vote", "Reuters"),
    (17, "EUROPE", "El Hierro", "8 dead on a migrant boat", "EFE"),
    (18, "EUROPE", "Belgrade", "Student List runs a chemist", "Al Jazeera"),
    (19, "EUROPE", "Oslo", "Norse Atlantic files bankruptcy", "Reuters"),
    (20, "E. EUROPE", "Petersburg", "45 Ukrainian drones downed", "TASS"),
    (21, "MIDDLE EAST", "Lusail", "Antonelli fastest in Qatar practice", "Sky Sports"),
    (22, "MIDDLE EAST", "Taiz", "Houthis: Saudi strike kills 11", "Al Jazeera"),
    (23, "MIDDLE EAST", "Jerusalem", "Eisenkot: Likud stalls talks", "ToI"),
    (24, "MIDDLE EAST", "Baghdad", "Trump backs smuggling curbs", "Reuters"),
    (25, "AFRICA", "Lubero", "Uganda to pull its troops out", "Reuters"),
    (26, "AFRICA", "Nairobi", "Obado: 25 years for murder", "Nation"),
    (27, "SOUTH ASIA", "Islamabad", "Mecca pact rebukes Houthis", "Dawn"),
    (28, "EAST ASIA", "Taipei", "Poll eve; 30 China jets near", "CNA"),
    (29, "EAST ASIA", "Beijing", "Industrial profits up 20.1%", "NBS"),
    (30, "SE ASIA", "Hanoi", "Indonesia gets CPTPP entry path", "Antara"),
    (31, "OCEANIA", "Canberra", "Sanctions, Iran-backed arson", "ABC"),
    (32, "OCEANIA", "Brisbane", "Overton 5-12 routs Australia", "ABC"),
    (33, "N. AMERICA", "New York", "Dow's best week since 2022", "CNBC"),
    (34, "N. AMERICA", "Washington", "Air Force cloud breach", "Reuters"),
    (35, "N. AMERICA", "California", "OpenAI countersues Apple", "Bloomberg"),
    (36, "LATIN AMERICA", "San Juan", "Protests over power bills", "AP"),
    (37, "E. EUROPE", "Severodvinsk", "Perm sub joins, Zircons fitted", "TASS"),
    (38, "SOUTH ASIA", "Dhaka", "Hasina sets 16 December return", "TBS"),
    (39, "LATIN AMERICA", "Buenos Aires", "Bars central bank printing", "Reuters"),
    (40, "N. AMERICA", "Ottawa", "Top court upholds Bill 21 in part", "CBC"),
]

def _kicker_row(page, x, y, w, n, reg, kicker, sure):
    d = ImageDraw.Draw(page)
    d.text((x + U(2), y), kicker, font=SANS_B(9.5), fill=REGCOL[reg])
    f = SANS_B(9.5)
    cw = d.textlength(sure, font=f) + U(10)
    chip(d, x + w - cw, y - U(1), sure, SURE_FILL[sure], size=9.5)

def hero_tile(page, x, y, w, h, t):
    n, reg, kicker, sure, headline, body, why, source, scene = t
    page.paste(scene_box(scene, w, U(118)), (x, y))
    d = ImageDraw.Draw(page)
    badge_num(d, x + U(6), y + U(6), n, REGCOL[reg])
    ky = y + U(123)
    _kicker_row(page, x, ky, w, n, reg, kicker, sure)
    hy = text_block(d, x + U(2), ky + U(16), headline, SERIF_B(28), INK, w - U(4), U(31), 2)
    by = text_block(d, x + U(2), hy + U(2), body, SANS(14.5), (52, 54, 60), w - U(4), U(18), 2)
    wy = by + U(5)
    d.text((x + U(2), wy), "WHY IT MATTERS ", font=SANS_B(11), fill=RED)
    wx = x + U(2) + d.textlength("WHY IT MATTERS ", font=SANS_B(11))
    d.text((wx, wy + U(0.5)), why, font=SANS_O(11.5), fill=(52, 54, 60))
    d.text((x + U(2), y + h - U(13)), source, font=SANS(9), fill=GREY)

def side_tile(page, x, y, w, h, t):
    n, reg, kicker, sure, headline, body, why, source, scene = t
    page.paste(scene_box(scene, w, U(46)), (x, y))
    d = ImageDraw.Draw(page)
    badge_num(d, x + U(5), y + U(5), n, REGCOL[reg])
    ky = y + U(50)
    _kicker_row(page, x, ky, w, n, reg, kicker, sure)
    hy = text_block(d, x + U(2), ky + U(14), headline, SERIF_B(18), INK, w - U(4), U(20), 2)
    text_block(d, x + U(2), hy + U(1), body, SANS(12), (52, 54, 60), w - U(4), U(15), 2)

def mosaic_tile(page, x, y, w, h, t):
    n, reg, kicker, sure, headline, body, scene, source = t
    page.paste(scene_box(scene, w, U(58)), (x, y))
    d = ImageDraw.Draw(page)
    badge_num(d, x + U(6), y + U(6), n, REGCOL[reg])
    ky = y + U(62)
    _kicker_row(page, x, ky, w, n, reg, kicker, sure)
    hy = text_block(d, x + U(2), ky + U(13), headline, SERIF_B(17.5), INK, w - U(4), U(19), 2)
    text_block(d, x + U(2), hy + U(2), body, SANS(12.5), (52, 54, 60), w - U(4), U(15.5), 2)

def main():
    W = U(1024)
    page = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(page)
    MX = U(18)
    # masthead
    d.rectangle([0, 0, W, U(24)], fill=NAVY)
    d.text((MX, U(6)), "THE DAY'S NEWS, WORLDWIDE", font=SANS_B(11), fill=GOLD)
    r = "40 STORIES · 10 REGIONS · EVERY ONE FROM FRIDAY 27 NOVEMBER 2026"
    d.text((W - MX - d.textlength(r, font=SANS_B(11)), U(6)), r, font=SANS_B(11), fill=(255, 255, 255))
    t = "Friday 27 November 2026"
    size = 76
    while size > 40 and d.textlength(t, font=SERIF_B(size)) > W - 2 * MX:
        size -= 2
    f = SERIF_B(size)
    d.text(((W - d.textlength(t, font=f)) / 2, U(27)), t, font=f, fill=INK)
    sub = "Russia fires 155 drones · Chinese shares soar · 16 hunger hotspots · US disables a blockade runner"
    f = SERIF(19)
    d.text(((W - d.textlength(sub, font=f)) / 2, U(106)), sub, font=f, fill=RED)
    # region tabs
    tabs = [("EUROPE 8", "EUROPE"), ("E. EUROPE 4", "E. EUROPE"), ("MIDDLE EAST 6", "MIDDLE EAST"),
            ("AFRICA 3", "AFRICA"), ("SOUTH ASIA 3", "SOUTH ASIA"), ("EAST ASIA 4", "EAST ASIA"),
            ("SE ASIA 2", "SE ASIA"), ("OCEANIA 3", "OCEANIA"), ("N. AMERICA 4", "N. AMERICA"),
            ("LATIN AMERICA 3", "LATIN AMERICA")]
    tx = MX
    for label, reg in tabs:
        f = SANS_B(10.5)
        w_ = d.textlength(label, font=f) + U(13)
        d.rounded_rectangle([tx, U(124), tx + w_, U(142)], 4, fill=REGCOL[reg])
        d.text((tx + U(6.5), U(128)), label, font=f, fill=(255, 255, 255))
        tx += w_ + U(5)
    # UTC timeline
    d.rectangle([MX, U(148), W - MX, U(170)], fill=NAVY)
    d.text((MX + U(8), U(154)), "FRIDAY IN UTC", font=SANS_B(10.5), fill=GOLD)
    moments = [("01:00", "NZ count"), ("06:00", "Ukraine tally"), ("07:00", "Shanghai close"),
               ("08:34", "UK outage"), ("13:00", "Norse halt"), ("17:22", "US ship strike"),
               ("18:00", "Wall St close")]
    tx = MX + U(118)
    for tm, what in moments:
        d.text((tx, U(154)), tm, font=SANS_B(10.5), fill=(255, 255, 255))
        tx += d.textlength(tm, font=SANS_B(10.5)) + U(4)
        d.text((tx, U(154)), what, font=SANS(10.5), fill=(190, 205, 228))
        tx += d.textlength(what, font=SANS(10.5)) + U(14)
    # top row: hero + side stack + KPI box
    hero_tile(page, MX, U(176), U(492), U(276), HERO)
    side_tile(page, MX + U(500), U(176), U(256), U(134), SIDES[0])
    side_tile(page, MX + U(500), U(318), U(256), U(134), SIDES[1])
    kx, ky0 = MX + U(764), U(176)
    d.rectangle([kx, ky0, kx + U(224), ky0 + U(276)], fill=NAVY)
    d.text((kx + U(12), ky0 + U(10)), "THE DAY IN NUMBERS", font=SANS_B(12.5), fill=GOLD)
    kpis = [("65 of 130", "coalition seats; 66 needed"), ("+4.2%", "CSI 300 in one day"),
            ("155", "drones fired; 110 downed"), ("€556bn", "Germany's 2027 budget"),
            ("16", "hunger hotspots, up from 13"), ("−0.2%", "France Q3 GDP, revised")]
    ky = ky0 + U(34)
    for big_n, small in kpis:
        d.text((kx + U(12), ky), big_n, font=SERIF_B(23), fill=(255, 255, 255))
        d.text((kx + U(12), ky + U(27)), small, font=SANS(11), fill=(190, 205, 228))
        ky += U(40.5)
    # mosaic grid
    for i, t_ in enumerate(MOSAIC):
        row, col = divmod(i, 5)
        mosaic_tile(page, MX + col * U(199), U(460) + row * U(158), U(193), U(150), t_)
    # list zone
    ly = U(778)
    d.text((MX, ly), "ALSO ON FRIDAY 27 NOVEMBER: 27 MORE STORIES, BY REGION",
           font=SANS_B(12.5), fill=INK)
    cols_x = [MX, MX + U(232), MX + U(464)]
    for i, (n, reg, place, text, src) in enumerate(LIST4):
        col, row = divmod(i, 9)
        x, y = cols_x[col], ly + U(24) + row * U(14)
        d.rectangle([x, y + U(1), x + U(15), y + U(13)], fill=REGCOL[reg])
        ns = str(n)
        d.text((x + U(7.5) - d.textlength(ns, font=SANS_B(9)) / 2, y + U(2)), ns,
               font=SANS_B(9), fill=(255, 255, 255))
        d.text((x + U(19), y + U(1)), place + " ", font=SANS_B(9.5), fill=INK)
        px = x + U(19) + d.textlength(place + " ", font=SANS_B(9.5))
        d.text((px, y + U(1)), text, font=SANS(9.5), fill=(52, 54, 60))
        ex = px + d.textlength(text, font=SANS(9.5)) + U(4)
        if ex + d.textlength(src.upper(), font=SANS_B(8)) <= x + U(224):
            d.text((ex, y + U(2)), src.upper(), font=SANS_B(8), fill=GREY)
    # map (v3 art + pins, rendered native then upscaled)
    tmp = Image.new("RGB", (282, 112), PAPER)
    td = ImageDraw.Draw(tmp)
    v3.world_map(td, 0, 0, 282, 112)
    page.paste(tmp.resize((U(282), U(112)), Image.LANCZOS), (MX + U(706), ly + U(22)))
    d.text((MX + U(706), ly + U(140)), "WHERE IT HAPPENED  pins = pictured stories",
           font=SANS_B(10), fill=GREY)
    # date check
    dy = U(932)
    d.rounded_rectangle([MX, dy, W - MX, dy + U(48)], 4, outline=RED, width=U(2))
    d.text((MX + U(8), dy + U(5)), "DATE CHECK", font=SANS_B(11), fill=RED)
    dc = ("Left out, from an earlier day: Kuwait drone deaths Thu 26 · EU budget summit Thu 26 · US storm outages Thu 26 · "
          "Niger Sanam attack Thu 26 · Ibiza tanker Thu 26 · Venezuela repeal Thu 26 · Macy's parade delay Wed 25 · "
          "US tariff plan Wed 25 · Cairo tanker fire Wed 25")
    text_block(d, MX + U(86), dy + U(5), dc, SANS(10.5), (52, 54, 60), W - MX - (MX + U(86)) - U(8), U(13.5), 2)
    d.text((MX + U(86), dy + U(34)), "Left out, not yet happened: Taiwan local elections Sat 28 · Victoria state election Sat 28 · Spain's general election Sun 29",
           font=SANS(10.5), fill=(52, 54, 60))
    # footer
    fy = U(990)
    d.text((MX, fy), "HOW SURE:", font=SANS_B(10.5), fill=INK)
    fx = MX + U(62)
    for lab in ["OFFICIAL", "CONFIRMED", "REPORTED", "ON RECORD", "CLAIM"]:
        fx += chip(d, fx, fy - U(2), lab, SURE_FILL[lab]) + U(5)
    d.text((fx + U(4), fy), "Sources: Reuters · AP · BBC · DW",
           font=SANS(9.5), fill=GREY)
    r2 = "All stories: Fri 27 Nov 2026, UTC. Drawn scenes, not photos."
    d.text((W - MX - d.textlength(r2, font=SANS(10)), fy), r2, font=SANS(10), fill=GREY)
    out = page.resize((1024, 1024), Image.LANCZOS)
    out.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    print("entry.png written (v4, supersampled)")

if __name__ == "__main__":
    main()
