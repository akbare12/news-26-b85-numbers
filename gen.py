#!/usr/bin/env python3
"""Render the news-image-20261126 entry: one 1024x1024 PNG summing up
Thursday 26 November 2026. Layout V83: masthead, DATE CHECK, tall Macy's
band, middle split (Hormuz + tariff bands left, 2x5 cards right), world
map strip, ALSO in 3 columns, timeline strip, footer."""
import hashlib
import math
import os
import re
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- palette
INK = (16, 24, 40)
PAPER = (250, 247, 238)
NAVY = (13, 33, 63)
NAVY2 = (24, 52, 92)
RED = (178, 34, 34)
BLUE = (18, 78, 140)
TEAL = (14, 110, 105)
GOLD = (176, 124, 20)
MUTED = (88, 94, 106)
CARD = (255, 255, 255)
LINE = (200, 196, 186)
OCEAN = (211, 230, 240)
LAND = (228, 221, 199)
LANDLINE = (190, 182, 158)
WHITE = (255, 255, 255)
CREAM = (255, 248, 220)

# ---------------------------------------------------------------- content
MASTHEAD_TITLE = "THE WORLD IN ONE PAGE"
MASTHEAD_SUB = "THURSDAY 26 NOVEMBER 2026  ·  50 STORIES FROM AROUND THE GLOBE"
MASTHEAD_BADGE = "NEWS-26"

DATECHECK_1 = ("DATE CHECK \u2014 THURSDAY 26 NOV 2026  |  [CL] ITEMS HAPPENED "
               "25 NOV \u2014 ALL OTHERS 26 NOV")
DATECHECK_2 = ("LEFT OUT (NOT 26 NOV): COP31 22 NOV \u00b7 SHENZHOU-24 "
               "25 NOV \u00b7 CAIRO TANKER 25 NOV \u00b7 CARTAGENA HOSTAGES "
               "25 NOV \u00b7 UK ENERGY +26% 25 NOV \u00b7 HUAWEI 24 NOV")

HEROES = [
    {
        "tag": "C",
        "label": "100TH",
        "title": "MACY'S 100TH PARADE POSTPONED \u2014 FIRST WEATHER DELAY EVER",
        "deck": ("Thanksgiving parade in NYC delayed by a major East Coast storm; "
                 "gusts to 60 mph. Rescheduled Sat 28 Nov, 08:30 ET."),
        "why": ("WHY IT MATTERS: It is the parade's centenary, and the first "
                "time weather \u2014 not war \u2014 has stopped it."),
    },
    {
        "tag": "CL",
        "label": "2M",
        "title": "IRGC CLAIMS 2 TANKERS HIT BY MINES IN HORMUZ",
        "deck": ("A supertanker carrying 2M barrels was among the vessels claimed "
                 "hit near Khasab; the claim is unverified. Brent rose 0.9% to "
                 "$93.8 on Thursday."),
        "why": ("WHY IT MATTERS: The claim could widen the Iran war at the "
                "world's busiest oil chokepoint."),
    },
    {
        "tag": "C",
        "label": "+1.6%",
        "title": "MARKETS REBOUND AS TARIFF SALVO LOOKS MILDER",
        "deck": ("STOXX 600 rose 1.6% as investors judged the new duties would "
                 "not stack on July tariffs. The salvo covers 14 partners, "
                 "with China at 20%."),
        "why": ("WHY IT MATTERS: The rebound shows traders see the tariff "
                "threat as modest, not a new trade war."),
    },
]

CARDS = [
    ("C", "ISRAEL KILLS SENIOR HAMAS EDUCATION OFFICIAL",
     "Khaled Abu Nada and his wife died in Deir al-Balah; 9 killed overnight."),
    ("C", "RUSSIAN MISSILES HIT KYIV MALL \u2014 7 WOUNDED",
     "Ballistic missiles and 113 drones struck overnight; Russia says drone sites were hit."),
    ("C", "BOGOR GOLD MINE FLOODS \u2014 13 DEAD, 13 MISSING",
     "Miners were trapped about 100 metres underground after heavy rain."),
    ("C", "JUDGE URGES DROP OF NETANYAHU BRIBERY CHARGE",
     "The judge recommended dropping Case 4000, the only bribery count."),
    ("C", "KIM TOURS NUCLEAR PLANT, PUSHES TACTICAL ARMS",
     "North Korea's leader called for wider use of tactical nuclear weapons."),
    ("CL", "FCC CLEARS SPACEX 'STARMIND' \u2014 1M SATELLITES",
     "Approved 25 Nov, the first US authorisation for space-based data centres."),
    ("C", "UK NET MIGRATION FALLS TO 77,000",
     "Lowest since 1997 outside the pandemic; the year to June 2026."),
    ("C", "RUSSIA APPROVES RECORD MILITARY BUDGET",
     "The spending plan is the largest since the Soviet era."),
    ("C", "BANGKOK OIL DEPOT BLAST INJURES 7",
     "An explosion triggered evacuations; the fire was out in about 30 minutes."),
    ("C", "GERMANY ARRESTS 2 OVER SYNAGOGUE PLOT",
     "Two Iraqi suspects were held in Cologne and Heidelberg over a planned March attack."),
]

ALSO = [
    "[R] UK on drone alert at air bases",
    "[R] Nvidia halts AI server shipments to 4 countries",
    "[CL] S&P \u22120.25%, Nasdaq \u22120.62% at Wed close \u00b7 25 Nov",
    "[CL] Brent closed Wed at $94.61, up 3.5% \u00b7 25 Nov",
    "[CL] Dow closed Wed at 50,182.95, up 0.33% \u00b7 25 Nov",
    "[CL] Saudi downed 2 missiles headed for Riyadh \u00b7 25 Nov",
    "[CL] Minor damage at Jazan port after drone attack \u00b7 25 Nov",
    "[CL] Myanmar rejects ICJ ruling \u00b7 25 Nov",
    "[C] UKMTO 222-26: blast near tanker 50 nm west of Dubai",
    "[CL] UKMTO 223-26: tanker struck 18 miles east of Khasab \u00b7 25 Nov",
    "[R] Cargo ship near Odesa claimed hit in strike",
    "[C] Philadelphia Thanksgiving parade cancelled",
    "[C] Eisenkot clinches first Israel coalition deal",
    "[C] Merz warns Russia's ambitions go beyond Ukraine",
    "[C] Norse Atlantic halts all flights, warns of bankruptcy",
    "[C] Poundland in administration; 11,000 jobs at risk",
    "[C] Malaysia sues Google for $146m over harmful content",
    "[C] Kenya court halts US-backed Ebola facility",
    "[C] Belarus offers to fly Zelensky to Moscow for talks",
    "[C] Kushner calls Putin a 'historic figure'",
    "[C] Estonia decides to close its border",
    "[C] Copernicus confirms longest stretch above 2\u00b0C warming",
    "[C] US Bitcoin funds hit record $4.94bn",
    "[C] Ukrainian drones damage 5 aircraft at Savasleyka",
    "[C] Couple aged 37 and 38 killed in Kharkiv strike",
    "[C] 18 wounded in Kryvyi Rih strike",
    "[CL] UN rights chief warns of atrocity risk in Gaza · 25 Nov",
    "[C] Gold at $3,572/oz, down 0.2% on Thursday",
    "[CL] Nvidia fell 3.91% to $149.30 on Wed \u00b7 25 Nov",
    "[C] MSCI global index up 0.4%",
    "[C] S&P and Nasdaq futures up 0.5% on the holiday",
    "[C] OPEC+ to meet 29 Nov on 2027 output",
    "[C] NYC Mayor Mamdani to skip Saturday parade for surgery",
    "[C] WTI up 0.2% to $83.32",
    "[C] Dollar flat at 103.71",
    "[CL] Houthis claim strike on Ras Tanura refinery \u00b7 25 Nov",
    "[C] Subkhankulovo pump station burns after drone hit",
]

TIMELINE = ("TIMELINE \u00b7 10:00 NYC WIND WARNING \u00b7 WED EVE "
            "POSTPONEMENT ANNOUNCED \u00b7 THU WALL ST SHUT \u00b7 SAT NEW "
            "PARADE DATE \u00b7 FEB/MAR TARIFFS MAY TAKE EFFECT")

FOOTER_LEGEND = ("[C] CONFIRMED \u00b7 [R] REPORTED \u00b7 [CL] CLAIM / 25 NOV EVENT "
                 "\u2014 50 STORIES \u00b7 THURSDAY 26 NOVEMBER 2026")
FOOTER_SRC = ("SOURCES: REUTERS / AP / BBC / CNN / NPR / UKMTO \u00b7 MAP OUTLINES "
              "SCHEMATIC \u00b7 PINS AT TRUE STORY LOCATIONS \u00b7 ALL [CL] ITEMS HAPPENED 25 NOV")

# ---------------------------------------------------------------- checks
STOPWORDS = set("""the a an and of to in on for at by with from as is was were are
be its it after over up down out into near per or de la he his her they
this that these those not no nor but so than then when while why matters""".split())
DATE_TOKENS = set("""25 26 2026 nov november wed thu sat sun mon tue fri
thursday wednesday saturday 28 29 30 24 22 18 10 00 08 30 08:30""".split())
TAG_TOKENS = {"c", "r", "cl"}


def tokens(text):
    text = text.replace("S&P", "SP500").replace("s&p", "sp500")
    out = []
    for tok in re.findall(r"[A-Za-z0-9]+(?:[.,][0-9]+)?", text.lower()):
        tok = tok.rstrip(".,")
        if len(tok) < 2 or tok in STOPWORDS or tok in DATE_TOKENS or tok in TAG_TOKENS:
            continue
        out.append(tok)
    return set(out)


def check_content():
    """Story-count, banned-phrase and duplicate-story checks over every
    rendered string (heroes + cards + ALSO + DATE CHECK + timeline)."""
    assert len(HEROES) == 3, len(HEROES)
    assert len(CARDS) == 10, len(CARDS)
    assert len(ALSO) == 37, len(ALSO)
    assert 3 + 10 + 37 == 50
    for item in ALSO:
        m = re.match(r"^\[(C|R|CL)\] ", item)
        assert m, "ALSO item missing tag: %r" % item
        if m.group(1) == "CL":
            assert "25 Nov" in item, "CL ALSO item lacks 25 Nov: %r" % item
    all_text = []
    for h in HEROES:
        all_text.append(h["title"] + " " + h["deck"] + " " + h["why"])
    for tag, title, deck in CARDS:
        assert tag in ("C", "R", "CL"), tag
        all_text.append(title + " " + deck)
        if tag == "CL":
            assert "25 Nov" in deck, deck
    all_text.extend(ALSO)
    all_text.append(DATECHECK_1)
    all_text.append(DATECHECK_2)
    all_text.append(TIMELINE)
    blob = "\n".join(all_text).lower()
    banned = ["signifi" + "cant figure", "third senior offi" + "cial",
              "bang" + "chak", "bangla" + "desh", "23 mph", "$93.80", "93.80"]
    for bad in banned:
        assert bad not in blob, "BANNED PHRASE PRESENT: %s" % bad
    assert blob.count("historic figure") == 1, "Kushner quote count"
    assert blob.count("savasleyka") == 1, "Savasleyka must appear once"
    assert blob.count("ras tanura") == 1, "Ras Tanura must appear once"
    assert blob.count("stoxx") == 1, "STOXX must appear once"
    assert blob.count("$93.8 ") == 1 or blob.count("$93.8 on") == 1
    assert blob.count("$94.61") == 1
    # duplicate-story scan: >=3 shared distinctive words between any pair
    sets = [tokens(t) for t in all_text]
    worst = []
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            shared = sets[i] & sets[j]
            if len(shared) >= 3:
                worst.append((len(shared), sorted(shared), i, j))
    assert not worst, "DUP-SCAN FLAGS: %r" % (worst[:5],)
    print("content checks OK: 50 stories, dup-scan clean, banned phrases absent")


# ---------------------------------------------------------------- draw helpers
TEXT_BOXES = []   # (x0, y0, x1, y1, what) for divider-collision asserts
DIVIDERS = []     # (x0, y0, x1, y1)


def record_text(drw, xy, text, fnt, what):
    bb = drw.textbbox(xy, text, font=fnt)
    TEXT_BOXES.append((bb[0], bb[1], bb[2], bb[3], what))
    return bb


def wrap(drw, text, fnt, max_w, max_lines=None):
    """Greedy word wrap by measured width. Raises instead of truncating."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if drw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % word
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if max_lines is not None:
        assert len(lines) <= max_lines, \
            "wrap overflow (%d>%d): %r -> %r" % (len(lines), max_lines, text, lines)
    return lines


def wrap_prefixed(drw, prefix, text, fnt, widths):
    """Wrap text where the first line shares its width with a prefix
    (e.g. a tag chip). widths = [first_line_w, rest_w]."""
    words = text.split()
    lines, cur, wi = [], "", 0
    for word in words:
        trial = (cur + " " + word).strip()
        if drw.textlength(trial, font=fnt) <= widths[min(wi, len(widths) - 1)]:
            cur = trial
        else:
            assert cur, "single word too wide: %r" % word
            lines.append(cur)
            cur, wi = word, wi + 1
    if cur:
        lines.append(cur)
    return lines


def check_dividers():
    for (x0, y0, x1, y1) in DIVIDERS:
        for (tx0, ty0, tx1, ty1, what) in TEXT_BOXES:
            if y0 < ty1 and y1 > ty0 and x0 < tx1 and x1 > tx0:
                raise AssertionError(
                    "divider cuts text %r at (%d,%d)-(%d,%d)" % (what, tx0, ty0, tx1, ty1))
    print("divider check OK: %d dividers vs %d text boxes"
          % (len(DIVIDERS), len(TEXT_BOXES)))

# ---------------------------------------------------------------- world map
MAP_X0, MAP_Y0, MAP_W, MAP_H = 12, 656, 1000, 120
LAT_TOP, LAT_BOT = 82.0, -58.0


def project(lon, lat):
    x = MAP_X0 + (lon + 180.0) / 360.0 * MAP_W
    y = MAP_Y0 + (LAT_TOP - lat) / (LAT_TOP - LAT_BOT) * MAP_H
    return x, y


# Coarse schematic continent outlines (lon, lat). Stylised, not survey data.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 62),
     (-65, 60), (-60, 47), (-70, 42), (-75, 35), (-80, 26), (-85, 30),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-45, 60), (-30, 68), (-20, 70), (-25, 76), (-55, 76), (-58, 70),
     (-52, 64)],
    [(-80, 9), (-75, 11), (-62, 9), (-52, 5), (-50, 0), (-40, -5),
     (-35, -9), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -54),
     (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -4)],
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 11), (48, 2), (41, -5), (40, -15),
     (35, -25), (32, -29), (20, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 4), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (32, 70),
     (40, 68), (55, 68), (68, 73), (75, 73), (90, 75), (105, 77),
     (120, 73), (135, 72), (150, 70), (162, 66), (170, 66), (178, 65),
     (170, 60), (162, 60), (158, 53), (150, 59), (142, 55), (140, 50),
     (135, 43), (130, 42), (127, 40), (122, 38), (120, 32), (122, 28),
     (115, 22), (108, 18), (105, 9), (100, 8), (98, 12), (95, 16),
     (92, 21), (88, 22), (86, 20), (80, 15), (77, 8), (75, 12),
     (72, 20), (68, 23), (62, 25), (58, 26), (56, 27), (52, 28),
     (50, 29), (48, 30), (44, 29), (40, 31), (36, 36), (30, 36),
     (26, 38), (23, 36), (22, 40), (19, 42), (15, 44), (12, 44),
     (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36), (-9, 37)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (-1, 51)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32), (132, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20)],
    [(95, 5), (98, 3), (100, -2), (104, -3), (106, -6), (110, -7),
     (114, -8), (118, -9), (120, -10), (119, -5), (116, 0), (114, 3),
     (110, 1), (106, 0), (102, 0), (98, 3)],
    [(109, 1), (113, 4), (117, 6), (119, 2), (117, -2), (114, -3),
     (110, -2)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9),
     (142, -8), (137, -6), (132, -3)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 39),
     (141, 41), (142, 44), (144, 44), (142, 42), (140, 38), (138, 36),
     (135, 33), (132, 31)],
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
     (43, -21)],
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (175, -40), (173, -42), (170, -44)],
]

# name, lon, lat, nudge_x, nudge_y, label_top_left_dx, label_top_left_dy
PINS = [
    ("NEW YORK", -74.00, 40.70, 0, 0, -70, -24),
    ("LONDON", -0.13, 51.50, -6, 0, -40, -24),
    ("OSLO", 10.75, 59.90, 0, -10, -8, -26),
    ("COLOGNE", 7.00, 50.94, 8, 4, -25, 12),
    ("KYIV", 30.50, 50.45, -6, 0, -16, -26),
    ("MOSCOW", 37.60, 55.75, 6, 0, 10, -18),
    ("GAZA", 34.45, 31.40, 0, 0, -40, 36),
    ("RIYADH", 46.70, 24.70, 0, 0, -50, 12),
    ("KHASAB", 56.20, 26.20, 0, 0, 4, 12),
    ("BANGKOK", 100.50, 13.75, 0, 0, -25, -24),
    ("PYONGYANG", 125.75, 39.00, 0, 0, -32, -24),
    ("BOGOR", 106.80, -6.60, 0, 0, -19, 12),
]


def map_geometry(drw):
    """Final dot coords, pairwise dot distance, label boxes pairwise
    disjoint, every dot >=9px from every label box. Returns label boxes."""
    fnt = font(FDB, 10)
    dots, boxes = {}, {}
    for name, lon, lat, nx, ny, lx, ly in PINS:
        px, py = project(lon, lat)
        dx, dy = px + nx, py + ny
        dots[name] = (dx, dy)
        tw = drw.textlength(name, font=fnt)
        boxes[name] = (dx + lx, dy + ly, dx + lx + tw + 8, dy + ly + 14)
    names = list(dots)
    min_dd = 1e9
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            ax, ay = dots[names[i]]
            bx, by = dots[names[j]]
            d = math.hypot(ax - bx, ay - by)
            min_dd = min(min_dd, d)
            assert d >= 18.0, "dot-dot %s-%s = %.1f < 18" % (names[i], names[j], d)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = boxes[names[i]], boxes[names[j]]
            overlap = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
            assert not overlap, "label overlap %s vs %s" % (names[i], names[j])
    for dn, (dx, dy) in dots.items():
        for ln, (x0, y0, x1, y1) in boxes.items():
            cx = min(max(dx, x0), x1)
            cy = min(max(dy, y0), y1)
            d = math.hypot(dx - cx, dy - cy)
            assert d >= 9.0, "dot %s %.1fpx from label %s" % (dn, d, ln)
    print("map geometry OK: min dot-dot %.1fpx, %d labels disjoint, "
          "all dots >=9px from all labels" % (min_dd, len(names)))
    return dots, boxes

# ---------------------------------------------------------------- drawing
def draw_masthead(drw):
    drw.rectangle([0, 0, W, 58], fill=NAVY)
    drw.rectangle([0, 56, W, 58], fill=GOLD)
    f1, f2 = font(FDB, 30), font(FDB, 12)
    record_text(drw, (20, 7), MASTHEAD_TITLE, f1, "masthead title")
    drw.text((20, 7), MASTHEAD_TITLE, font=f1, fill=WHITE)
    record_text(drw, (20, 41), MASTHEAD_SUB, f2, "masthead sub")
    drw.text((20, 41), MASTHEAD_SUB, font=f2, fill=(232, 196, 106))
    f3 = font(FDB, 15)
    bw = drw.textlength(MASTHEAD_BADGE, font=f3) + 24
    drw.rectangle([W - 20 - bw, 12, W - 20, 46], fill=GOLD)
    record_text(drw, (W - 20 - bw + 12, 20), MASTHEAD_BADGE, f3, "masthead badge")
    drw.text((W - 20 - bw + 12, 20), MASTHEAD_BADGE, font=f3, fill=NAVY)


def draw_datecheck(drw):
    drw.rectangle([0, 58, W, 98], fill=(255, 243, 205))
    DIVIDERS.append((0, 58, W, 58))
    DIVIDERS.append((0, 98, W, 98))
    f1 = font(FDB, 12)
    assert drw.textlength(DATECHECK_1, font=f1) <= 984, "datecheck line1 too wide"
    record_text(drw, (20, 62), DATECHECK_1, f1, "datecheck 1")
    drw.text((20, 62), DATECHECK_1, font=f1, fill=INK)
    f2 = None
    for size in (11, 10.5, 10):
        f2 = font(FDB, size)
        if drw.textlength(DATECHECK_2, font=f2) <= 984:
            break
    assert drw.textlength(DATECHECK_2, font=f2) <= 984, "datecheck line2 too wide"
    record_text(drw, (20, 80), DATECHECK_2, f2, "datecheck 2")
    drw.text((20, 80), DATECHECK_2, font=f2, fill=(90, 40, 40))


def draw_macy_art(drw):
    x0, y0, x1, y1 = 12, 98, 1012, 238
    for i in range(y1 - y0):
        t = i / (y1 - y0)
        r = int(150 + (250 - 150) * t)
        g = int(205 + (247 - 205) * t)
        b = int(232 + (238 - 232) * t)
        drw.line([(x0, y0 + i), (x1, y0 + i)], fill=(r, g, b))
    # buildings along the bottom
    for bx, bw, bh in [(250, 70, 34), (340, 46, 26), (410, 80, 38),
                       (700, 60, 30), (780, 90, 40), (890, 70, 28)]:
        drw.rectangle([bx, y1 - bh, bx + bw, y1], fill=(52, 68, 96))
    drw.rectangle([x0, y1 - 8, x1, y1], fill=(120, 122, 128))
    # balloons, kept well right of the label box and fully inside the
    # art box (y 98-238) so none overlaps the DATE CHECK strip above
    balloons = [(470, 144, 74, 88, (196, 64, 64)),
                (620, 140, 66, 80, (64, 110, 180)),
                (760, 146, 80, 92, (220, 160, 40)),
                (900, 138, 62, 76, (40, 150, 110))]
    for cx, cy, w, h, col in balloons:
        drw.ellipse([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], fill=col)
        drw.line([(cx, cy + h // 2), (cx, y1 - 8)], fill=(70, 70, 70), width=2)
    # label box, top-left; nothing else may touch its glyphs
    drw.rectangle([24, 108, 196, 164], fill=NAVY)
    fbig = font(FDB, 38)
    record_text(drw, (32, 112), "100TH", fbig, "macy art label")
    drw.text((32, 112), "100TH", font=fbig, fill=WHITE)
    fsmall = font(FDB, 10)
    record_text(drw, (32, 150), "FIRST WEATHER DELAY", fsmall, "macy art sublabel")
    drw.text((32, 150), "FIRST WEATHER DELAY", font=fsmall, fill=(232, 196, 106))
    lb = drw.textbbox((32, 112), "100TH", font=fbig)
    for cx, cy, w, h, _c in balloons:
        bb = (cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)
        assert bb[0] - lb[2] >= 8, "balloon too close to 100TH glyph"
        assert bb[0] >= 12 and bb[1] >= 98 and bb[2] <= 1012 and bb[3] <= 238, \
            "balloon outside art box (12,98,1012,238): %r" % (bb,)
        assert not (bb[0] < 1024 and 0 < bb[2] and bb[1] < 98 and 58 < bb[3]), \
            "balloon overlaps DATE CHECK strip (0,58,1024,98): %r" % (bb,)
    print("macy art OK: 100TH label clear of balloons/buildings")


def draw_macy_text(drw):
    y = 242
    f1 = font(FDB, 17)
    hero = HEROES[0]
    title = "[%s] %s" % (hero["tag"], hero["title"])
    assert drw.textlength(title, font=f1) <= 1000, "macy title too wide"
    record_text(drw, (12, y), title, f1, "macy title")
    drw.text((12, y), title, font=f1, fill=INK)
    f2, f3 = font(FD, 12), font(FD, 11)
    assert drw.textlength(hero["deck"], font=f2) <= 1000, "macy deck too wide"
    record_text(drw, (12, y + 22), hero["deck"], f2, "macy deck")
    drw.text((12, y + 22), hero["deck"], font=f2, fill=(40, 46, 58))
    assert drw.textlength(hero["why"], font=f3) <= 1000, "macy why too wide"
    record_text(drw, (12, y + 39), hero["why"], f3, "macy why")
    drw.text((12, y + 39), hero["why"], font=f3, fill=MUTED)
    DIVIDERS.append((0, 296, W, 296))


def draw_band(drw, hero, bx, by):
    bw, bh = 490, 170
    drw.rectangle([bx, by, bx + bw, by + bh], fill=CARD, outline=LINE, width=1)
    ax, ay = bx, by
    # ---- art square (150x170)
    if hero["label"] == "2M":
        for i in range(170):
            t = i / 170
            drw.line([(ax, ay + i), (ax + 150, ay + i)],
                     fill=(int(20 + 60 * t), int(90 + 60 * t), int(140 + 40 * t)))
        drw.polygon([(ax + 18, ay + 118), (ax + 132, ay + 118),
                     (ax + 122, ay + 140), (ax + 28, ay + 140)], fill=(24, 28, 36))
        drw.rectangle([ax + 92, ay + 96, ax + 118, ay + 118], fill=(24, 28, 36))
        drw.ellipse([ax + 96, ay + 62, ax + 128, ay + 96], fill=(232, 110, 20))
        drw.ellipse([ax + 106, ay + 72, ax + 120, ay + 88], fill=(250, 200, 60))
        drw.ellipse([ax + 30, ay + 146, ax + 46, ay + 162], fill=(40, 44, 52))
    else:  # tariff rebound chart
        drw.rectangle([ax, ay, ax + 150, ay + 170], fill=(238, 244, 248))
        drw.line([(ax + 16, ay + 150), (ax + 16, ay + 24)], fill=MUTED, width=2)
        drw.line([(ax + 16, ay + 150), (ax + 140, ay + 150)], fill=MUTED, width=2)
        pts = [(ax + 22, ay + 60), (ax + 48, ay + 96), (ax + 74, ay + 118),
               (ax + 100, ay + 92), (ax + 128, ay + 58)]
        drw.line(pts, fill=TEAL, width=4, joint="curve")
        drw.polygon([(ax + 128, ay + 58), (ax + 116, ay + 56), (ax + 126, ay + 70)],
                    fill=TEAL)
        lab = (ax + 8, ay + 8, ax + 104, ay + 42)
        for px, py in pts:
            cx = min(max(px, lab[0]), lab[2])
            cy = min(max(py, lab[1]), lab[3])
            assert math.hypot(px - cx, py - cy) >= 8, \
                "trend line too close to +1.6%% glyph"
    # ---- label chip inside the art box
    f_lab = font(FDB, 24 if hero["label"] != "+1.6%" else 21)
    lw = drw.textlength(hero["label"], font=f_lab)
    drw.rectangle([ax + 8, ay + 8, ax + 16 + lw, ay + 42], fill=NAVY)
    record_text(drw, (ax + 12, ay + 13), hero["label"], f_lab, "band art label")
    drw.text((ax + 12, ay + 13), hero["label"], font=f_lab, fill=WHITE)
    # ---- text column
    tx, tw = bx + 162, bw - 162 - 10
    f_tag = font(FDB, 14)
    tag = "[%s]" % hero["tag"]
    tag_w = drw.textlength(tag, font=f_tag)
    f_t = font(FDB, 14)
    lines = wrap_prefixed(drw, tag, hero["title"], f_t,
                          [tw - tag_w - 6, tw])
    assert len(lines) <= 2, "band title >2 lines: %r" % hero["title"]
    drw.text((tx, by + 12), tag, font=f_tag, fill=RED)
    record_text(drw, (tx, by + 12), tag, f_tag, "band tag")
    for i, ln in enumerate(lines):
        record_text(drw, (tx + tag_w + 6 if i == 0 else tx, by + 12 + i * 17),
                    ln, f_t, "band title")
        drw.text((tx + tag_w + 6 if i == 0 else tx, by + 12 + i * 17),
                 ln, font=f_t, fill=INK)
    f_d = font(FD, 11)
    dlines = wrap(drw, hero["deck"], f_d, tw, max_lines=3)
    for i, ln in enumerate(dlines):
        record_text(drw, (tx, by + 52 + i * 13), ln, f_d, "band deck")
        drw.text((tx, by + 52 + i * 13), ln, font=f_d, fill=(40, 46, 58))
    f_w = font(FD, 10)
    wlines = wrap(drw, hero["why"], f_w, tw, max_lines=2)
    for i, ln in enumerate(wlines):
        record_text(drw, (tx, by + 100 + i * 12), ln, f_w, "band why")
        drw.text((tx, by + 100 + i * 12), ln, font=f_w, fill=MUTED)


def draw_cards(drw):
    x0, y0 = 514, 296
    cw, chh, gap = 244, 64, 5
    f_tag = font(FDB, 11)
    f_t = font(FDB, 11)
    f_d = font(FD, 10)
    for idx, (tag, title, deck) in enumerate(CARDS):
        col, row = idx % 2, idx // 2
        cx = x0 + col * (cw + 10)
        cy = y0 + row * (chh + gap)
        drw.rectangle([cx, cy, cx + cw, cy + chh], fill=CARD, outline=LINE, width=1)
        tag_s = "[%s]" % tag
        tag_w = drw.textlength(tag_s, font=f_tag)
        lines = wrap_prefixed(drw, tag_s, title, f_t,
                              [cw - 16 - tag_w - 6, cw - 16])
        assert len(lines) <= 2, "card title >2 lines: %r" % title
        drw.text((cx + 8, cy + 6), tag_s, font=f_tag, fill=RED)
        record_text(drw, (cx + 8, cy + 6), tag_s, f_tag, "card tag")
        for i, ln in enumerate(lines):
            lx = cx + 8 + tag_w + 6 if i == 0 else cx + 8
            record_text(drw, (lx, cy + 6 + i * 13), ln, f_t, "card title")
            drw.text((lx, cy + 6 + i * 13), ln, font=f_t, fill=INK)
        dlines = wrap(drw, deck, f_d, cw - 16, max_lines=2)
        for i, ln in enumerate(dlines):
            record_text(drw, (cx + 8, cy + 34 + i * 12), ln, f_d, "card deck")
            drw.text((cx + 8, cy + 34 + i * 12), ln, font=f_d, fill=(40, 46, 58))
    DIVIDERS.append((0, 636, W, 636))

def draw_map(drw):
    drw.rectangle([MAP_X0, MAP_Y0, MAP_X0 + MAP_W, MAP_Y0 + MAP_H],
                  fill=OCEAN)
    # faint graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0)
        drw.line([(gx, MAP_Y0), (gx, MAP_Y0 + MAP_H)], fill=(190, 210, 222))
    for lat in (-30, 0, 30, 60):
        _, gy = project(0, lat)
        drw.line([(MAP_X0, gy), (MAP_X0 + MAP_W, gy)], fill=(190, 210, 222))
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        drw.polygon(pts, fill=LAND, outline=LANDLINE)
    # header drawn AFTER the land polygons
    f_h = font(FDB, 11)
    record_text(drw, (12, 640), "WORLD MAP \u2014 WHERE TODAY'S NEWS HAPPENED",
                f_h, "map header")
    drw.text((12, 640), "WORLD MAP \u2014 WHERE TODAY'S NEWS HAPPENED",
             font=f_h, fill=INK)
    dots, boxes = map_geometry(drw)
    f_l = font(FDB, 10)
    for name, _lon, _lat, _nx, _ny, _lx, _ly in PINS:
        dx, dy = dots[name]
        x0, y0, x1, y1 = boxes[name]
        # leader line when the label sits away from its dot
        cx = min(max(dx, x0), x1)
        cy = min(max(dy, y0), y1)
        if math.hypot(dx - cx, dy - cy) > 14:
            drw.line([(dx, dy), (cx, cy)], fill=MUTED, width=1)
        drw.rectangle([x0, y0, x1, y1], fill=WHITE, outline=NAVY, width=1)
        record_text(drw, (x0 + 4, y0 + 1), name, f_l, "map label " + name)
        drw.text((x0 + 4, y0 + 1), name, font=f_l, fill=NAVY)
        drw.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=RED, outline=WHITE, width=2)
    DIVIDERS.append((0, 776, W, 776))


def draw_also(drw):
    f_h = font(FDB, 11)
    record_text(drw, (12, 780), "ALSO TODAY", f_h, "also header")
    drw.text((12, 780), "ALSO TODAY", font=f_h, fill=RED)
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    xs = [12, 349, 686]
    f_tag = font(FDB, 9)
    f_t = font(FD, 9)
    for ci, items in enumerate(cols):
        for ri, item in enumerate(items):
            y = 798 + ri * 11.8
            tag = item[:4] if item.startswith("[CL]") else item[:3]
            rest = item[len(tag):].strip()
            tag_w = drw.textlength(tag, font=f_tag)
            total = tag_w + 3 + drw.textlength(rest, font=f_t)
            assert total <= 326, "ALSO too wide (%d): %r" % (total, item)
            record_text(drw, (xs[ci], y), item, f_t, "also item")
            drw.text((xs[ci], y), tag, font=f_tag, fill=RED)
            drw.text((xs[ci] + tag_w + 3, y), rest, font=f_t, fill=INK)
    DIVIDERS.append((0, 950, W, 950))


def draw_timeline_footer(drw):
    f_t = font(FDB, 10)
    assert drw.textlength(TIMELINE, font=f_t) <= 1000, "timeline too wide"
    record_text(drw, (12, 958), TIMELINE, f_t, "timeline")
    drw.text((12, 958), TIMELINE, font=f_t, fill=INK)
    DIVIDERS.append((0, 980, W, 980))
    f_l = font(FDB, 12)
    lw = drw.textlength(FOOTER_LEGEND, font=f_l)
    record_text(drw, ((W - lw) / 2, 986), FOOTER_LEGEND, f_l, "footer legend")
    drw.text(((W - lw) / 2, 986), FOOTER_LEGEND, font=f_l, fill=INK)
    f_s = font(FD, 10)
    sw = drw.textlength(FOOTER_SRC, font=f_s)
    record_text(drw, ((W - sw) / 2, 1006), FOOTER_SRC, f_s, "footer sources")
    drw.text(((W - sw) / 2, 1006), FOOTER_SRC, font=f_s, fill=MUTED)


def main():
    check_content()
    img = Image.new("RGB", (W, H), PAPER)
    drw = ImageDraw.Draw(img)
    draw_masthead(drw)
    draw_datecheck(drw)
    draw_macy_art(drw)
    draw_macy_text(drw)
    draw_band(drw, HEROES[1], 12, 296)
    draw_band(drw, HEROES[2], 12, 466)
    draw_cards(drw)
    draw_map(drw)
    draw_also(drw)
    draw_timeline_footer(drw)
    check_dividers()
    img.save(OUT, format="PNG", optimize=True)
    data = open(OUT, "rb").read()
    print("saved %s %d bytes %s sha256=%s"
          % (OUT, len(data), img.size,
             hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1048576, "entry.png over 1 MiB"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
