#!/usr/bin/env python3
"""Render the Friday 4 December 2026 news edition (build-time only, PIL)."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W, H = 1800, 1500
INK = (24, 30, 42); PAPER = (30, 44, 54); NAVY = (16, 36, 62)
TEAL = (13, 92, 99); RED = (178, 34, 44); GOLD = (212, 160, 32)
MUT = (92, 100, 112); LINE = (205, 198, 182); WHITE = (255, 255, 255)
F = "/usr/share/fonts/truetype/dejavu/"
def font(name, size): return ImageFont.truetype(F + name, size)
SERIF = "DejaVuSerif-Bold.ttf"; SERIFR = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"; SANSB = "DejaVuSans-Bold.ttf"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def wrap(text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text(x, y, s, fnt, fill=INK, width=None, lh=None, max_lines=99):
    lines = wrap(s, fnt, width) if width else [s]
    lh = lh or int(fnt.size * 1.18)
    for i, ln in enumerate(lines[:max_lines]):
        d.text((x, y + i * lh), ln, font=fnt, fill=fill)
    return y + min(len(lines), max_lines) * lh

def pill(x, y, label, fill):
    fnt = font(SANSB, 13); w = d.textlength(label, font=fnt) + 16
    d.rounded_rectangle([x, y, x + w, y + 24], 12, fill=fill)
    d.text((x + 9, y + 4), label, font=fnt, fill=WHITE)
    return x + w

def num_badge(cx, cy, n, r=21):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=3)
    fnt = font(SANSB, 20); s = str(n)
    d.text((cx - d.textlength(s, font=fnt) / 2, cy - 13), s, font=fnt, fill=WHITE)

def scene(box, kind, c1, c2, chip):
    global d
    bx0, by0, bx1, by1 = box; bw, bh = bx1 - bx0, by1 - by0
    w, h = bw, int(bw * 0.45)
    tile = Image.new("RGB", (w, h), c1); main_d = d; d = ImageDraw.Draw(tile)
    x0, y0, x1, y1 = 0, 0, w, h
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([x0, y0 + i, x1, y0 + i],
               fill=tuple(int(c1[j] + (c2[j] - c1[j]) * t) for j in range(3)))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind in ("chart_down", "chart_up"):
        pts = []
        for i in range(9):
            px = x0 + 30 + i * (w - 60) / 8
            base = (0.28 + i * 0.055) if kind == "chart_down" else (0.74 - i * 0.055)
            py = y0 + h * base + math.sin(i * 1.7) * 9
            pts.append((px, py))
        for gx in range(1, 4): d.line([x0 + 24, y0 + h * gx / 4, x1 - 24, y0 + h * gx / 4], fill=(255,255,255), width=1)
        d.line(pts, fill=WHITE, width=7, joint="curve")
        for p in pts: d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=GOLD)
        d.polygon([(pts[-1][0], pts[-1][1]), (pts[-1][0]-26, pts[-1][1]-4),
                   (pts[-1][0]-8, pts[-1][1]+22 if kind == "chart_down" else pts[-1][1]-24)], fill=WHITE)
    elif kind == "ship":
        d.rectangle([x0, y1 - h//3, x1, y1], fill=(20, 70, 110))
        for i in range(6): d.arc([x0+20+i*w//6, y1-h//3+8, x0+90+i*w//6, y1-h//3+34], 180, 360, fill=WHITE, width=3)
        d.polygon([(cx-110, cy+28), (cx+120, cy+28), (cx+84, cy+58), (cx-76, cy+58)], fill=(52,58,66))
        d.rectangle([cx-70, cy-6, cx+40, cy+28], fill=RED); d.rectangle([cx+48, cy-34, cx+86, cy+28], fill=WHITE)
        for dx in (-46, -12, 22): d.rectangle([cx+dx, cy-24, cx+dx+24, cy-6], fill=GOLD)
        d.polygon([(cx-96, cy-52), (cx-58, cy-6), (cx-118, cy-6)], fill=(240,120,40))
    elif kind == "island":
        d.ellipse([cx-150, cy-58, cx+150, cy+66], fill=(46, 128, 84))
        d.ellipse([cx-96, cy-88, cx+70, cy+30], fill=(72, 160, 104))
        d.polygon([(cx-20, cy-96), (cx+34, cy-30), (cx-70, cy-30)], fill=(120, 96, 70))
        for dx, dy in ((-110, 6), (-40, 30), (60, 18), (112, -8)):
            d.line([cx+dx, cy+dy+34, cx+dx, cy+dy], fill=(90,60,36), width=6)
            for a in range(6):
                ang = a * math.pi / 3
                d.line([cx+dx, cy+dy, cx+dx+30*math.cos(ang), cy+dy-16+14*math.sin(ang)], fill=(30,110,66), width=5)
    elif kind == "factory":
        d.rectangle([cx-130, cy-6, cx+130, cy+62], fill=(70,76,88))
        for dx in (-104, -40, 30):
            d.rectangle([cx+dx, cy-84, cx+dx+30, cy-6], fill=(96,102,114))
            d.ellipse([cx+dx-8, cy-112, cx+dx+44, cy-78], fill=(225,228,232))
        for i in range(5): d.rectangle([cx-112+i*48, cy+14, cx-84+i*48, cy+44], fill=GOLD)
        d.polygon([(cx+92, cy-96), (cx+118, cy-58), (cx+66, cy-58)], fill=(240,120,40))
    elif kind == "tent":
        d.rectangle([x0, y1-26, x1, y1], fill=(70, 120, 160))
        for dx, s in ((-120, 74), (-38, 96), (52, 80)):
            d.polygon([(cx+dx, cy+52), (cx+dx+s//2, cy+52-s), (cx+dx+s, cy+52)], fill=WHITE, outline=(150,150,150))
            d.polygon([(cx+dx+s//2-14, cy+52), (cx+dx+s//2, cy+52-34), (cx+dx+s//2+14, cy+52)], fill=(90,90,100))
        for i in range(14):
            rx = x0 + 18 + i * (w - 36) / 13
            d.line([rx, y0+16+(i % 3)*12, rx-8, y0+44+(i % 3)*12], fill=(190,220,245), width=3)
    elif kind == "court":
        for i in range(5):
            px = cx - 120 + i * 60
            d.rectangle([px-13, cy-44, px+13, cy+52], fill=WHITE)
            d.rectangle([px-18, cy-56, px+18, cy-44], fill=GOLD); d.rectangle([px-18, cy+52, px+18, cy+64], fill=GOLD)
        d.polygon([(cx-150, cy-58), (cx, cy-104), (cx+150, cy-58)], fill=WHITE)
        d.ellipse([cx-17, cy-92, cx+17, cy-64], fill=RED)
    elif kind == "sub":
        d.rectangle([x0, y0+h//2, x1, y1], fill=(18, 66, 104))
        d.rounded_rectangle([cx-150, cy+6, cx+150, cy+56], 25, fill=(44,50,60))
        d.rectangle([cx-28, cy-34, cx+42, cy+12], fill=(44,50,60))
        d.polygon([(cx+138, cy+18), (cx+176, cy-8), (cx+176, cy+66), (cx+138, cy+46)], fill=(44,50,60))
        for i in range(6): d.ellipse([cx-112+i*38, cy+22, cx-94+i*38, cy+40], fill=(170,220,245))
        d.line([cx+6, cy-34, cx+6, cy-66], fill=WHITE, width=5); d.line([cx+6, cy-66, cx+34, cy-66], fill=WHITE, width=5)
    elif kind == "missile":
        d.polygon([(cx-130, cy+58), (cx+96, cy-72), (cx+132, cy-40), (cx-84, cy+76)], fill=WHITE)
        d.polygon([(cx+96, cy-72), (cx+142, cy-88), (cx+132, cy-40)], fill=RED)
        d.polygon([(cx-110, cy+44), (cx-152, cy+86), (cx-72, cy+72)], fill=GOLD)
        d.ellipse([cx+118, cy-118, cx+196, cy-44], outline=GOLD, width=6)
        d.line([cx+132, cy-104, cx+182, cy-58], fill=GOLD, width=6)
    elif kind == "city":
        for i, bh in enumerate((92, 138, 76, 122, 88, 148, 98)):
            px = x0 + 26 + i * (w - 52) / 7
            d.rectangle([px, y1-bh-14, px+(w-70)/7, y1-14], fill=(38,48,66))
            for r in range(3):
                for c in range(2):
                    if (i + r + c) % 3: d.rectangle([px+8+c*22, y1-bh+2+r*30, px+22+c*22, y1-bh+18+r*30], fill=GOLD)
        d.ellipse([x1-92, y0+18, x1-34, y0+76], fill=(238,232,200))
    elif kind == "summit":
        d.rounded_rectangle([cx-150, cy+22, cx+150, cy+62], 10, fill=(96,64,40))
        for i, col in enumerate((RED, TEAL, GOLD, NAVY, (70,140,80))):
            px = cx - 116 + i * 58
            d.ellipse([px-17, cy-58, px+17, cy-24], fill=(232,196,160))
            d.rounded_rectangle([px-24, cy-24, px+24, cy+26], 8, fill=col)
            d.rectangle([px-24, cy-96, px+24, cy-66], fill=col)
    elif kind == "chip":
        d.rounded_rectangle([cx-72, cy-72, cx+72, cy+72], 14, fill=(30,38,52), outline=GOLD, width=4)
        d.rounded_rectangle([cx-40, cy-40, cx+40, cy+40], 8, outline=WHITE, width=3)
        for i in range(5):
            p = cx - 56 + i * 28
            d.line([p, cy-72, p, cy-100], fill=GOLD, width=6); d.line([p, cy+72, p, cy+100], fill=GOLD, width=6)
            d.line([cx-72, p, cx-100, p], fill=GOLD, width=6); d.line([cx+72, p, cx+100, p], fill=GOLD, width=6)
    else:
        d.ellipse([cx-70, cy-70, cx+70, cy+70], fill=WHITE)
    img.paste(tile.resize((bw, bh)), (bx0, by0)); d = main_d
    if chip:
        fnt = font(SANSB, 22); tw = d.textlength(chip, font=fnt)
        d.rounded_rectangle([bx1-tw-34, by1-46, bx1-14, by1-12], 8, fill=RED)
        d.text((bx1-tw-24, by1-41), chip, font=fnt, fill=WHITE)

STATUS_FILL = {"OFFICIAL": TEAL, "CONFIRMED": (46,110,66), "REPORTED": (150,104,20),
               "CLAIM": RED, "TODAY": NAVY}

def card(box, n, kicker, head, dek, src, status, kind, c1, c2, chip, hero=False):
    x0, y0, x1, y1 = box
    dark = hero
    d.rounded_rectangle(box, 14, fill=(26, 34, 48) if dark else WHITE, outline=LINE, width=2)
    sh = 136 if hero else 80
    scene((x0+8, y0+8, x1-8, y0+8+sh), kind, c1, c2, chip)
    num_badge(x0+34, y0+34, n, 23 if hero else 19)
    y = y0 + 16 + sh
    y = text(x0+16, y, kicker, font(SANSB, 16 if hero else 14), GOLD if dark else RED, x1-x0-32, 20, 1)
    y = text(x0+16, y+2, head, font(SERIF, 31 if hero else 20), WHITE if dark else INK, x1-x0-32,
             36 if hero else 23, 2 if hero else 3)
    y = text(x0+16, y+4, dek, font(SANS, 18 if hero else 14),
             (205,214,226) if dark else (52,58,68), x1-x0-32, 22 if hero else 17, 3)
    pill(x0+16, y1-38, status, STATUS_FILL[status])
    sf = font(SANSB, 13 if hero else 12)
    d.text((x1-16-d.textlength(src, font=sf), y1-34 if hero else y1-62), src, font=sf,
           fill=(170,182,198) if dark else MUT)

# Masthead + ticker
d.rectangle([0, 0, W, 142], fill=(242, 232, 206))
d.rectangle([0, 142, W, 150], fill=RED)
text(36, 18, "FRIDAY, 4 DECEMBER 2026", font(SERIF, 62), NAVY)
text(38, 94, "The day in verified numbers  ·  32 stories  ·  13 pictured scenes  ·  numbered world map",
     font(SANS, 24), (70, 80, 96))
text(W-430, 30, "WORLD\nEDITION", font(SERIF, 34), RED, 200, 40)
d.rectangle([0, 150, W, 188], fill=GOLD)
text(36, 158, "LEADS:  Papua toll 62   ·   US payrolls −6,000   ·   India repo rate 6.00%   ·   "
              "Hormuz tanker claim (unverified)   ·   Yoon sentence cut to 23 years",
     font(SANSB, 21), INK)

HEROES = [
 (1, "UNITED STATES · JOBS", "US payrolls fall 6,000 in November",
  "Far below the +90,000 forecast; unemployment eased to 4.0% as the labour force shrank. October was revised to +144,000.",
  "Reuters · BLS", "OFFICIAL", "chart_down", (28,52,96), (86,120,170), "−6,000"),
 (2, "INDONESIA · PAPUA", "Papua unrest toll reaches 62 dead",
  "Police added 2 deaths in Kendari (64 in the series), 69 injured and 11,111 displaced; the main unrest was 1–2 Dec, Wamena 39 dead.",
  "Reuters · AP", "OFFICIAL", "island", (24,84,74), (96,168,128), "62 DEAD"),
 (3, "INDIA · RATES", "RBI lifts repo rate to 6.00%",
  "A 50-point rise from 5.50%, voted 5–1, after October retail inflation of 6.09% breached the 6% tolerance ceiling.",
  "RBI · Reuters", "OFFICIAL", "chart_up", (120,64,20), (214,150,60), "6.00%"),
]
for i, hcard in enumerate(HEROES):
    x = 28 + i * 592
    card((x, 202, x+564, 566), *hcard, hero=True)

SMALL = [
 (4, "IRAN · HORMUZ", "IRGC claims 3 tankers hit mines",
  "Two north of Khasab, one near Musandam; unverified.",
  "AP · Arab News", "CLAIM", "ship", (30,60,110), (110,160,200), "3 TANKERS"),
 (5, "RUSSIA · NUCLEAR SITE", "5 staff die at Sarov weapons centre",
  "Thursday blast disclosed Friday; radiation normal.",
  "Reuters · AP", "OFFICIAL", "factory", (70,60,90), (150,130,170), "5 DEAD"),
 (6, "UKRAINE · WAR", "Kyiv says it struck Sverdlov plant",
  "Sverdlov explosives plant hit overnight, Kyiv says.",
  "Reuters · Ukraine GS", "REPORTED", "factory", (40,70,60), (120,170,140), ""),
 (7, "GAZA · AID", "Flooded camps called disaster zones",
  "Committee urges higher ground after camp flooding.",
  "Anadolu · ANTARA", "REPORTED", "tent", (90,110,140), (180,205,230), ""),
 (8, "SOUTH KOREA · COURTS", "Yoon sentence cut 30 to 23 years",
  "Kim Yong-hyun also 23 years; Yeo In-hyung 10.",
  "Reuters · Yonhap", "CONFIRMED", "court", (60,60,110), (140,140,190), "30→23"),
 (9, "NORTH KOREA · SUB", "Nuclear sub hull nearing completion",
  "8,700-ton hull in final stage, Seoul intelligence says.",
  "Reuters · Yonhap", "REPORTED", "sub", (16,50,90), (70,130,180), "8,700 T"),
 (10, "SAUDI ARABIA · HOUTHI", "Cruise missile intercepted near Riyadh",
  "Second straight night; four hurt by debris Thursday.",
  "Al Jazeera · SPA", "REPORTED", "missile", (120,80,30), (220,170,90), ""),
 (11, "UKRAINE · KYIV", "Kyiv marks a day of mourning",
  "Mourning day declared; power 700 MW vs 1,600 MW need.",
  "Reuters · SRN", "REPORTED", "city", (26,34,58), (90,110,150), "700 MW"),
 (12, "SOUTH AMERICA · MERCOSUR", "Mercosur leaders meet in Montevideo",
  "Milei–Lula tension over trade negotiation route.",
  "Reuters · CNA", "REPORTED", "summit", (20,90,80), (110,190,160), ""),
 (13, "TECH · OPENAI", "OpenAI revenue flat near $50bn",
  "Revenue flat two months, ~20% below internal target.",
  "WSJ · Investopedia", "REPORTED", "chip", (34,44,80), (100,130,190), "$50BN"),
]
for i, scard in enumerate(SMALL):
    col, row = i % 5, i // 5
    x = 584 + col * 240; y = 578 + row * 298
    card((x, y, x+230, y+288), *scard)

# Right rail: KPI + map
RX, RW = 24, 544
d.rounded_rectangle([RX, 582, RX+RW, 806], 14, fill=NAVY)
text(RX+22, 596, "FRIDAY IN NUMBERS", font(SANSB, 24), GOLD)
KPIS = [("62", "Papua dead ²"), ("−6,000", "US payrolls ¹"), ("6.00%", "India repo ³"),
        ("3", "tankers claimed ⁴"), ("30→23", "Yoon years ⁸"), ("700 MW", "Kyiv power ¹¹")]
for i, (big, lab) in enumerate(KPIS):
    x = RX + 22 + (i % 3) * 172; y = 640 + (i // 3) * 82
    text(x, y, big, font(SERIF, 34), WHITE)
    text(x, y+44, lab, font(SANS, 16), (196,210,228))

d.rounded_rectangle([RX, 822, RX+RW, 1174], 14, fill=(232, 238, 240), outline=LINE, width=2)
text(RX+22, 834, "WHERE IT HAPPENED — pins = card numbers", font(SANSB, 19), NAVY)
MX, MY, MW, MH = RX+22, 872, RW-44, 262
d.rounded_rectangle([MX, MY, MX+MW, MY+MH], 10, fill=(198, 220, 232))
LAND = [[(0.02,0.30),(0.10,0.16),(0.24,0.14),(0.30,0.26),(0.26,0.40),(0.18,0.48),(0.12,0.42),(0.04,0.42)],
        [(0.20,0.52),(0.30,0.52),(0.34,0.66),(0.28,0.88),(0.22,0.80),(0.18,0.64)],
        [(0.44,0.20),(0.54,0.14),(0.58,0.28),(0.52,0.36),(0.45,0.34)],
        [(0.46,0.40),(0.58,0.38),(0.62,0.54),(0.56,0.76),(0.48,0.70),(0.44,0.52)],
        [(0.58,0.16),(0.80,0.10),(0.92,0.20),(0.88,0.38),(0.76,0.46),(0.66,0.40),(0.58,0.30)],
        [(0.80,0.62),(0.94,0.60),(0.96,0.76),(0.84,0.80),(0.78,0.70)]]
for poly in LAND:
    d.polygon([(MX+px*MW, MY+py*MH) for px, py in poly], fill=(150, 186, 140), outline=(110,150,104))
PINS = {1:(0.16,0.34), 2:(0.86,0.56), 3:(0.68,0.42), 4:(0.605,0.37), 5:(0.615,0.20),
        6:(0.565,0.24), 7:(0.54,0.40), 8:(0.815,0.39), 9:(0.855,0.29), 10:(0.575,0.45),
        11:(0.525,0.28), 12:(0.27,0.72), 13:(0.10,0.38)}
for n, (px, py) in PINS.items():
    num_badge(int(MX+px*MW), int(MY+py*MH), n, 15 if n < 10 else 17)

# ALSO panel, two columns
ALSO = [
 "14 OECD lifts world growth to 3.2% in 2026, 3.3% in 2027–28 — OECD · Reuters",
 "15 EU duties on China tyres 23.89–24.01%, thermal paper 28.8–70.5% — Reuters",
 "16 Abby Choi's ex-husband and two ex-in-laws jailed for life — AP · BBC",
 "17 Ethiopia proclamation brings amended constitution into force 8 Dec — Fana",
 "18 Paris talks: ~40 states on Russia's shadow fleet — Reuters · Le Monde",
 "19 Estonia warns it could close the Baltic to Russia — RND · DW",
 "20 Four Syrian officers' bodies reach Damascus; died Thursday — SANA · MEE",
 "21 Trump does not expect Putin at Florida G20, 14–15 Dec — AP · NY Post",
 "22 Bolton sentencing hearing; prosecutors seek 5 years, $2.25m — Reuters · AP",
 "23 Japan weighs ¥70tn five-year defence budget, undecided — Reuters",
 "24 France to back EU authorisation of Tesla assisted driving — Reuters",
 "25 Six EU public banks plan ≥€500m defence infrastructure funds — Reuters",
 "26 Tesla ships assisted-driving upgrade to some China models — Reuters",
 "27 Kioxia files for US listing, buyback up to 25% for ¥2.2tn — Reuters",
 "28 AirAsia carbon surcharge RM2–RM15 from 15 January — Reuters · AFP",
 "29 Sensex +0.52% to 83,796.94; Nifty +50.40 to 25,698.90 — HBL",
 "30 STOXX 600 −0.25% to 654.91 at 08:00 GMT — Reuters · Sharecast",
 "31 Brent ~$93, gold ~$3,735/oz in Friday snapshot — Moneycontrol",
 "32 Verstappen fastest in Abu Dhabi FP1, 1:26.381 — BBC · F1i",
]
d.rounded_rectangle([28, 1190, W-28, 1412], 14, fill=(30, 38, 54))
text(52, 1202, "ALSO ON FRIDAY — 19 more verified stories", font(SANSB, 23), GOLD)
for i, line in enumerate(ALSO):
    col, row = i // 10, i % 10
    text(52 + col * 872, 1238 + row * 17, line, font(SANS, 16), (232,236,242), 848, 17, 1)

text(28, 1422, "DATE CHECK — not Friday news, excluded: Huang Senate testimony, Kim's train return, González in Caracas, "
               "Nepal 3,915 declared dead and Kyiv strikes were all 2–3 Dec; the 22,500 Gaza tents figure was Thursday.",
     font(SANSB, 17), GOLD, W-56, 21, 2)
text(28, 1470, "Status: OFFICIAL = authority statement · CONFIRMED = established fact · REPORTED = attributed reporting · "
               "CLAIM = unverified assertion.  Drawings are illustrations, not photos.  Times UTC.",
     font(SANS, 16), (200, 212, 222), W-56, 20, 1)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.resize((1024, 853)).save(out, optimize=True)
print("wrote", out, (1024, 853))
