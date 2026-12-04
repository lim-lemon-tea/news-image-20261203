#!/usr/bin/env python3
"""Render entry.png: a one-page newspaper summary of world news,
Thursday 3 December 2026. Facts verified against Reuters/AP via
Just Security Early Edition, Business Standard, and Spotify/press
reports of 3 Dec 2026 (see SOURCES.md). No invented details.
Output: 1024x1024 PNG, deterministic (fixed fonts, no timestamps).
Fails loudly if the output ever breaks the competition's gate limits
(1 MiB, 1024x1024) so a bad image can never be submitted silently."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (247, 243, 236)      # warm paper
NAVY = (20, 33, 61)
INK = (26, 26, 26)
MUTED = (90, 90, 90)
CARD = (255, 255, 255)
LINE = (210, 204, 192)
RED = (178, 34, 34)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, width):
    """Greedy word wrap returning list of lines fitting `width` px."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def draw_icon(draw, kind, cx, cy, color, s=1.0):
    """Small pictogram centred at (cx, cy). All simple geometry."""
    if kind == "burst":  # explosion over a building (Kyiv strike)
        pts = []
        import math
        for i in range(16):
            r = 34 * s if i % 2 == 0 else 15 * s
            a = math.pi * i / 8 - math.pi / 2
            pts.append((cx + r * math.cos(a), cy - 6 + r * math.sin(a)))
        draw.polygon(pts, fill=(232, 120, 30))
        draw.rectangle([cx - 34 * s, cy + 22, cx - 8 * s, cy + 44], fill=color)
        draw.rectangle([cx + 2 * s, cy + 14, cx + 34 * s, cy + 44], fill=color)
        for x0 in (cx - 28 * s, cx - 16 * s, cx + 10 * s, cx + 22 * s):
            draw.rectangle([x0, cy + 28, x0 + 6, cy + 34], fill=BG)
    elif kind == "ship":  # tanker + mine (Hormuz)
        draw.polygon([(cx - 40 * s, cy + 6), (cx + 40 * s, cy + 6),
                      (cx + 28 * s, cy + 26), (cx - 28 * s, cy + 26)], fill=color)
        draw.rectangle([cx - 18 * s, cy - 10, cx + 6 * s, cy + 6], fill=color)
        draw.rectangle([cx + 14 * s, cy - 2, cx + 20 * s, cy + 6], fill=color)
        for j, wx in enumerate((-34, -12, 10, 32)):
            draw.arc([cx + wx * s - 12, cy + 30, cx + wx * s + 12, cy + 44],
                     180, 360, fill=(70, 130, 180), width=3)
        import math
        mx, my = cx + 34 * s, cy - 26
        draw.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=(60, 60, 60))
        for k in range(8):
            a = math.pi * k / 4
            draw.line([mx + 9 * math.cos(a), my + 9 * math.sin(a),
                       mx + 14 * math.cos(a), my + 14 * math.sin(a)],
                      fill=(60, 60, 60), width=2)
    elif kind == "ballot":  # ballot box + tick (Israel)
        draw.rectangle([cx - 34 * s, cy - 6, cx + 34 * s, cy + 40], outline=color, width=5)
        draw.rectangle([cx - 20 * s, cy - 20, cx + 20 * s, cy - 6], fill=color)
        draw.line([cx - 22 * s, cy + 16, cx - 6 * s, cy + 32, cx + 26 * s, cy - 12],
                  fill=(34, 139, 34), width=7)
    elif kind == "shield":  # two shields (Denmark-France pact)
        for dx, c in ((-18, color), (18, (70, 130, 180))):
            x = cx + dx * s
            draw.polygon([(x - 20 * s, cy - 26), (x + 20 * s, cy - 26),
                          (x + 20 * s, cy + 8), (x, cy + 34), (x - 20 * s, cy + 8)],
                         outline=c, width=4)
            draw.line([x - 10 * s, cy - 2, x - 2 * s, cy + 8, x + 12 * s, cy - 14],
                      fill=c, width=4)
    elif kind == "chip":  # AI chip (Nvidia)
        draw.rectangle([cx - 26 * s, cy - 26, cx + 26 * s, cy + 26], fill=color)
        draw.rectangle([cx - 13 * s, cy - 13, cx + 13 * s, cy + 13], fill=BG)
        for i in (-18, 0, 18):
            draw.line([cx + i * s, cy - 38 * s, cx + i * s, cy - 26 * s], fill=color, width=4)
            draw.line([cx + i * s, cy + 26 * s, cx + i * s, cy + 38 * s], fill=color, width=4)
            draw.line([cx - 38 * s, cy + i * s, cx - 26 * s, cy + i * s], fill=color, width=4)
            draw.line([cx + 26 * s, cy + i * s, cx + 38 * s, cy + i * s], fill=color, width=4)
    elif kind == "sunsea":  # sun over waves (El Nino)
        import math
        draw.ellipse([cx - 20 * s, cy - 34, cx + 20 * s, cy + 6], fill=(232, 160, 30))
        for k in range(8):
            a = math.pi * k / 4
            draw.line([cx + 26 * math.cos(a), cy - 14 + 26 * math.sin(a),
                       cx + 34 * math.cos(a), cy - 14 + 34 * math.sin(a)],
                      fill=(232, 160, 30), width=4)
        for j, wy in enumerate((16, 28, 40)):
            draw.arc([cx - 34 * s, cy + wy - 8, cx - 10 * s, cy + wy + 8], 180, 360,
                     fill=(70, 130, 180), width=3)
            draw.arc([cx - 6 * s, cy + wy - 8, cx + 18 * s, cy + wy + 8], 180, 360,
                     fill=(70, 130, 180), width=3)
            draw.arc([cx + 22 * s, cy + wy - 8, cx + 40 * s, cy + wy + 8], 180, 360,
                     fill=(70, 130, 180), width=3)

CARDS = [
    dict(tag="UKRAINE  •  WAR", color=(178, 34, 34), icon="burst",
         head="Russian strike hits Kyiv mall",
         body="A morning strike on a Kyiv shopping centre kills at least four, the mayor says — a third straight day of attacks."),
    dict(tag="HORMUZ  •  MIDDLE EAST", color=(120, 72, 20), icon="ship",
         head="Tanker explodes on a sea mine",
         body="Iran's Guard says a tanker hit a mine and caught fire leaving the strait by an unauthorised route, under US air cover."),
    dict(tag="ISRAEL  •  POLITICS", color=(20, 60, 120), icon="ballot",
         head="Eisenkot bid to oust Netanyahu",
         body="PM-elect Gadi Eisenkot's coalition bid revives as allies break ranks to back a government relying on Arab parties."),
    dict(tag="EUROPE  •  SECURITY", color=(20, 90, 90), icon="shield",
         head="Denmark, France sign nuclear pact",
         body="Mette Frederiksen meets Macron in Paris to deepen nuclear-deterrence ties, citing Russian sabotage."),
    dict(tag="TECHNOLOGY  •  AI CHIPS", color=(60, 90, 160), icon="chip",
         head="Nvidia chief quizzed on chips",
         body="Jensen Huang tells US senators he believes Nvidia chips are being smuggled, as lawmakers press him on his ties."),
    dict(tag="CLIMATE  •  EL NIÑO", color=(180, 110, 0), icon="sunsea",
         head="El Niño set to persist into 2027",
         body="The WMO says the powerful El Niño has a near-100% chance of lasting through March 2027, with heat and flood risks."),
]

ALSO = ("Also:  Nobel Peace Prize chair removed in Norway  •  Gaza storms flood 20,000+ tents  •  "
        "Nepal declares nearly 3,900 flood missing dead  •  Bad Bunny tops Spotify Wrapped a 5th time.")

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ---- masthead ----
d.rectangle([0, 0, W, 144], fill=NAVY)
d.text((40, 16), "THE WORLD IN ONE DAY", font=font(FB, 52), fill=(255, 255, 255))
d.text((40, 82), "WORLD NEWS  —  THURSDAY, 3 DECEMBER 2026", font=font(FB, 31), fill=(255, 205, 80))
d.rectangle([0, 144, W, 150], fill=RED)
d.text((40, 162), "Six stories that defined the day — from Kyiv to the Strait of Hormuz",
       font=font(FR, 23), fill=MUTED)

# ---- cards: 2 cols x 3 rows ----
mx, my = 40, 198
cw, ch, gap = 460, 222, 16
# ---- fit check: no headline may exceed 2 lines, no body 3 lines ----
_probe = ImageDraw.Draw(Image.new("RGB", (W, H), BG))
for _c in CARDS:
    _hl = wrap(_probe, _c["head"], font(FB, 30), cw - 148)
    _bl = wrap(_probe, _c["body"], font(FR, 20), cw - 32)
    assert len(_hl) <= 2, ("HEADLINE OVERFLOW", _c["head"], _hl)
    assert len(_bl) <= 3, ("BODY OVERFLOW", _c["body"], _bl)
    print("OK", len(_hl), "headline lines /", len(_bl), "body lines:", _c["head"])
_al = wrap(_probe, ALSO, font(FR, 20), W - 80)
assert len(_al) <= 2, ("ALSO OVERFLOW", _al)
print("OK also-strip lines:", len(_al))

for i, c in enumerate(CARDS):
    x = mx + (i % 2) * (cw + gap)
    y = my + (i // 2) * (ch + gap)
    d.rounded_rectangle([x, y, x + cw, y + ch], radius=10, fill=CARD, outline=LINE, width=2)
    d.rounded_rectangle([x + 16, y + 14, x + 16 + d.textlength(c["tag"], font=font(FB, 19)) + 18, y + 42],
                        radius=14, fill=c["color"])
    d.text((x + 25, y + 19), c["tag"], font=font(FB, 19), fill=(255, 255, 255))
    draw_icon(d, c["icon"], x + cw - 58, y + 86, c["color"], s=0.85)
    hl = wrap(d, c["head"], font(FB, 30), cw - 148)
    ty = y + 56
    for line in hl[:2]:
        d.text((x + 16, ty), line, font=font(FB, 30), fill=INK)
        ty += 36
    bl = wrap(d, c["body"], font(FR, 20), cw - 32)
    by = y + 56 + 36 * len(hl[:2]) + 6
    for line in bl[:3]:
        d.text((x + 16, by), line, font=font(FR, 20), fill=(60, 60, 60))
        by += 26

# ---- also strip + sources ----
ay = my + 3 * ch + 2 * gap + 10
d.rectangle([40, ay, W - 40, ay + 2], fill=LINE)
al = wrap(d, ALSO, font(FR, 20), W - 80)
ty = ay + 14
for line in al:
    d.text((40, ty), line, font=font(FR, 20), fill=(70, 70, 70))
    ty += 26
d.text((40, H - 28), "Sources: Reuters, AP, Just Security, Business Standard, WMO, Spotify  •  Events of 3 December 2026",
       font=font(FR, 18), fill=MUTED)

# Write beside this script (the repository root), wherever it is run from.
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "entry.png")
img.save(OUT, "PNG", optimize=True)
print("wrote entry.png", img.size)

# ---- gate limits: the competition refuses a PNG past 1 MiB or 1024x1024 ----
_n = os.path.getsize(OUT)
assert img.size == (1024, 1024) and _n <= 1048576, ("GATE LIMIT", img.size, _n)
print("gate OK:", img.size, _n, "bytes")
