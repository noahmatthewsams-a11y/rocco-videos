"""Episode 13 - Satisfying Mode: How do receipts print with no ink?  Built from ep08_photo_unlock.py.
Reuses rocco_engine (background, captions, camera, encoding, audio mixer) and replaces the scenes,
props and sound cues.  Satisfying Mode: few words, the printer's sounds carry the gaps.
Run: python3 episodes/ep13_receipt_no_ink.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE, MUTED, DARK, PANEL, PANEL2, BG_TOP)

def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, w=0):
    """Engine rrect, but tolerant of tiny negative sizes from overshoot easing."""
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    R.rrect(d, x0, y0, x1, y1, max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2)), fill, outline, w)

HEAT = (255, 140, 40)       # glowing heater orange
PAPER = (250, 248, 240)
INKLESS = (16, 16, 22)      # the "black" the coating turns
BODY = (196, 204, 222)      # printer shell

# ---------------- props ----------------
def pface(d, cx, cy, s, mood="neutral", t=0., look=(0, 0)):
    """Scaled version of the channel's machine face (same style as R.face)."""
    ex = 95 * s; ey = cy - 10 * s; er = 36 * s
    blink = (t % 3.1) < .1 and mood in ("neutral", "happy")
    if mood == "closed" or blink:
        for sd in (-1, 1): line(d, [(cx + sd * ex - 34 * s, ey + 6 * s), (cx + sd * ex + 34 * s, ey + 6 * s)], CYAN, 10 * s)
    elif mood == "happy":
        for sd in (-1, 1): arc(d, cx + sd * ex, ey + 18 * s, 32 * s, 200, 340, GREEN, 11 * s)
    else:
        for sd in (-1, 1):
            r = er * (1.25 if mood == "shock" else 1)
            circ(d, cx + sd * ex, ey, r, fill=WHITE)
            circ(d, cx + sd * ex + look[0] * 12 * s, ey + look[1] * 10 * s, r * .45, fill=DARK)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

# receipt rows (paper position along the strip, bar width, x offset) - fixed so every frame agrees
random.seed(1313)
ROWS = []
_p = 22
while _p < 900:
    ROWS.append((_p, random.choice([.35, .5, .62, .78, .9]), random.uniform(-.05, .05), random.random() < .2))
    _p += random.choice([26, 30, 34, 44])
PX, PY, PW, PH = 520, 1010, 520, 340     # hero printer (centre, size)
SLOT = PY - PH / 2 + 26                   # paper slot y
F0 = 172                                  # paper fed out at frame 0 (a row is just emerging)

def receipt_strip(d, x, slot, feed, w, t=0., maxlen=470, tilt=0.):
    """White receipt rising out of the slot; printed bars ride up with it; a rolled lip at the top."""
    ln = min(feed, maxlen); top = slot - ln
    if ln <= 2: return
    rrect(d, x - w / 2 + 8, top + 10, x + w / 2 + 8, slot, 6, fill=(6, 8, 18))
    d.polygon([(P(x - w / 2), P(slot)), (P(x + w / 2), P(slot)), (P(x + w / 2 + tilt), P(top)), (P(x - w / 2 + tilt), P(top))], fill=PAPER)
    for p, bw, off, thick in ROWS:
        dy = feed - p
        if dy < 0 or dy > ln - 10: continue
        y = slot - dy; k = dy / max(1, ln)
        xo = x + tilt * k + off * w
        h = 14 if thick else 9
        lw = w * bw * .8
        # a just-emerging row darkens as it leaves the head
        col = mix((200, 196, 186), INKLESS, min(1, dy / 14))
        rrect(d, xo - w * .4, y - h, xo - w * .4 + lw, y, 3, fill=col)
    # rolled lip
    d.ellipse([P(x - w / 2 + tilt - 4), P(top - 22), P(x + w / 2 + tilt + 4), P(top + 14)], fill=(226, 222, 210))

def printer(d, cx, cy, w, h, mood="happy", t=0., feed=0., buzz=0., rlen=470):
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    j = 3 * buzz * math.sin(t * 95)   # whirr jiggle
    receipt_strip(d, cx + j * .5, y0 + 26, feed, w * .6, t, rlen)
    rrect(d, x0 + 14, y0 + 18, x1 + 14, y1 + 18, 48, fill=(6, 8, 18))
    rrect(d, x0 + j, y0, x1 + j, y1, 48, fill=BODY, outline=(150, 160, 186), w=7)
    rrect(d, x0 + 40 + j, y0 + 14, x1 - 40 + j, y0 + 40, 12, fill=(70, 78, 104))     # slot lid
    rrect(d, cx - w * .32 + j, y0 + 22, cx + w * .32 + j, y0 + 30, 4, fill=(10, 12, 20))  # slot
    rrect(d, x0 + 46 + j, y0 + 64, x1 - 46 + j, y1 - 40, 30, fill=DARK, outline=PANEL2, w=4)
    pface(d, cx + j, (y0 + 64 + y1 - 40) / 2 - 8, (h - 104) / 340, mood, t)
    circ(d, x1 - 30 + j, y1 - 22, 8, fill=GREEN if int(t * 4) % 2 else mix(GREEN, DARK, .5))

def gift(d, x, y, s=1.0, t=0.):
    rrect(d, x - 52 * s, y - 40 * s, x + 52 * s, y + 46 * s, 8 * s, fill=(232, 72, 96))
    rrect(d, x - 60 * s, y - 56 * s, x + 60 * s, y - 30 * s, 6 * s, fill=(250, 96, 118))
    rrect(d, x - 9 * s, y - 56 * s, x + 9 * s, y + 46 * s, 2, fill=ACC)
    arc(d, x - 22 * s, y - 66 * s, 20 * s, 150, 390, ACC, 7 * s)
    arc(d, x + 22 * s, y - 66 * s, 20 * s, 150, 390, ACC, 7 * s)

def paw(d, x, y, s=1.0, ang=0.):
    """Rocco's paw prop (gray, three white nails pointing along ang)."""
    bx, by = x - 70 * s * math.cos(ang), y - 70 * s * math.sin(ang)
    line(d, [(bx - 80 * s * math.cos(ang), by - 80 * s * math.sin(ang)), (bx, by)], R.FUR, 46 * s)
    circ(d, bx, by, 38 * s, fill=R.FUR)
    for k in (-1, 0, 1):
        pa = ang + math.pi / 2
        nx, ny = bx + 22 * s * k * math.cos(pa), by + 22 * s * k * math.sin(pa)
        line(d, [(nx, ny), (nx + 44 * s * math.cos(ang), ny + 44 * s * math.sin(ang))], WHITE, 9 * s)

def headphones(d, x, y, s, col=WHITE):
    arc(d, x, y + 4 * s, 22 * s, 190, 350, col, 6 * s)
    rrect(d, x - 28 * s, y, x - 16 * s, y + 22 * s, 4 * s, fill=col)
    rrect(d, x + 16 * s, y, x + 28 * s, y + 22 * s, 4 * s, fill=col)

# 5x7 pixel font for the print-head close-up
GLYPH = {"N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
         "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
         "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
         "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
         " ": ["000"] * 7, "|": ["0"] * 7}
def bitmap(txt):
    rows = [""] * 7
    for ch in txt:
        g = GLYPH[ch]
        for r in range(7): rows[r] += g[r] + ("0" if ch not in " |" else "")
    return rows
BMP = bitmap("NO INK")       # 7 rows x 26 cols
NCOL = len(BMP[0])
HX0, HX1, HEADY = 150, 930, 1040
PITCH = (HX1 - HX0) / NCOL

def head_closeup(d, lt, t, tr0=.05, rint=.13, show_rocco=True):
    """Print head close-up: paper slides up, heater dots fire row by row, pixels appear (prints NO INK)."""
    rrect(d, HX0 - 30, 400, HX1 + 30, HEADY + 10, 14, fill=PAPER)
    nrow = len(BMP)
    for r in range(nrow):
        tr = tr0 + r * rint
        if lt < tr: continue
        # paper has moved (lt - tr)/rint rows since this one was printed
        y = HEADY - 18 - (lt - tr) / rint * PITCH - (nrow - 1 - r) * 0
        for c, b in enumerate(BMP[r]):
            if b == "1":
                x = HX0 + c * PITCH
                fresh = seg(lt, tr, tr + .06)
                rrect(d, x + 2, y - PITCH + 4, x + PITCH - 2, y, 4, fill=mix(HEAT, INKLESS, fresh))
    # head bar + heater dots
    rrect(d, HX0 - 50, HEADY, HX1 + 50, HEADY + 90, 18, fill=(58, 64, 86), outline=(120, 132, 168), w=5)
    cur = int((lt - tr0) / rint) if lt >= tr0 else -1
    hot = 0 <= cur < nrow and (lt - tr0 - cur * rint) < .08
    for c in range(NCOL):
        x = HX0 + c * PITCH + PITCH / 2
        on = hot and BMP[cur][c] == "1"
        if on: circ(d, x, HEADY + 18, PITCH * .62, fill=mix(BG_TOP, HEAT, .45))
        circ(d, x, HEADY + 18, PITCH * .3, fill=HEAT if on else (110, 70, 60))
    label(d, "HEATERS", 540, HEADY + 62, 34, (200, 208, 230))
    if show_rocco: raccoon(d, 905, 1210, .55, "happy", t, glass=True)

# x-ray cutaway of the coating
random.seed(77)
PART = [(random.uniform(200, 880), random.uniform(640, 800), k % 2) for k in range(26)]  # kind 0 = dye circle, 1 = acid diamond
HEATERS = [300, 540, 780]
WX0, WY0, WX1, WY1 = 120, 470, 960, 1120

def cutaway(d, lt, t, heat=0., melt=0., black=0.):
    rrect(d, WX0 - 10, WY0 - 10, WX1 + 10, WY1 + 10, 40, fill=(10, 30, 52), outline=CYAN, w=8)
    rrect(d, WX0 + 10, WY0 + 10, WX1 - 10, WY1 - 10, 32, fill=(232, 226, 210))
    # paper fibres (base)
    for k in range(9):
        yy = 860 + k * 26
        pts = [(WX0 + 30 + j * 40, yy + 8 * math.sin(j * .9 + k)) for j in range(21)]
        line(d, pts, (196, 182, 150), 7)
    # coating band
    rrect(d, WX0 + 20, 610, WX1 - 20, 830, 10, fill=(244, 244, 250))
    label(d, "COATING", WX1 - 120, 594, 28, (90, 110, 140)) if heat < .2 else None
    label(d, "PAPER", WX1 - 100, 1080, 28, (130, 110, 80))
    # heaters coming down
    if heat > 0:
        for hx in HEATERS:
            yb = 470 + 140 * ease(heat)
            glow = mix((90, 60, 50), HEAT, heat)
            if heat > .6:
                for k in range(3):  # heat shimmer
                    a = (lt * 3 + k * .33) % 1
                    pts = [(hx - 60 + j * 12, yb + 12 + 70 * a + 5 * math.sin(j + lt * 20)) for j in range(11)]
                    line(d, pts, mix((244, 244, 250), HEAT, 1 - a), 4)
            rrect(d, hx - 70, yb - 120, hx + 70, yb, 14, fill=glow, outline=(255, 200, 120) if heat > .6 else (120, 90, 80), w=5)
    for k, (x, y, kind) in enumerate(PART):
        jx = 5 * math.sin(lt * 9 + k); jy = 5 * math.cos(lt * 8 + k * 1.7)
        near = min(HEATERS, key=lambda h: abs(h - x))
        m = melt if abs(near - x) < 120 else 0.
        tx, ty = near + (x - near) * .25, 720
        px, py = x + (tx - x) * ease(m) + jx * (1 - m), y + (ty - y) * ease(m) + jy * (1 - m)
        sz = 1 - .45 * m
        if kind == 0:
            col = mix((230, 232, 244), INKLESS, black * (1 if m > .5 else 0))
            circ(d, px, py, 24 * sz, fill=col, outline=(150, 156, 176), w=3)
        else:
            col = mix(CYAN, INKLESS, black * (1 if m > .5 else 0)); r_ = 17 * sz
            d.polygon([(P(px), P(py - r_)), (P(px + r_), P(py)), (P(px), P(py + r_)), (P(px - r_), P(py))], fill=col)
    if melt > .5:
        for hx in HEATERS:
            r_ = 60 * ease(seg(melt, .5, 1))
            circ(d, hx, 720, r_, fill=mix((120, 110, 120), INKLESS, black))

# ---------------- scenes ----------------
HEAD = ["HOW DO RECEIPTS PRINT", "JUST HEAT", "INSIDE THE PAPER", "HUNDREDS OF TINY HEATERS", "BLACK.",
        "TRY IT", "FRICTION HEAT", "BLACK LINE.", "NEXT MONDAY'S CASE", "VOTE BELOW", "CASE CRACKED", "KEEP THAT RECEIPT"]

RX, RY = 880, 1120
def hero(d, t, feed, mood="happy", buzz=1., rocco="happy", rlen=470):
    printer(d, PX, PY, PW, PH, mood, t, feed, buzz, rlen)
    gift(d, 170, 1130, .95, t)
    raccoon(d, RX, RY, .72, rocco, t)

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'HOW DO RECEIPTS PRINT', 'WITH NO INK?'
def house_box(d, t, p):
    """Topic question in a big yellow box with orbiting question marks; drawn on the final-size frame."""
    a = 1.0 if p >= 1 else R.back(max(0., p))
    if a <= .03: return
    fq = R.font(84)
    for k in range(4):
        ang = t * 1.6 + k * math.pi / 2
        x = 540 + 480 * math.cos(ang); y = 240 + 95 * math.sin(ang)
        d.text((x, y), "?", font=fq, fill=(R.PINK, R.CYAN, R.GREEN, R.WHITE)[k], anchor="mm", stroke_width=6, stroke_fill=(14, 14, 24))
    f = R.font(58)
    while max(d.textlength(QL1, font=f), d.textlength(QL2, font=f)) > 820 and f.size > 40: f = R.font(f.size - 4)
    hw, hh = 450 * a, 82 * a
    d.rounded_rectangle([540 - hw, 240 - hh, 540 + hw, 240 + hh], 30, fill=R.ACC, outline=(14, 14, 24), width=5)
    if a > .6:
        d.text((540, 205), QL1, font=f, fill=(14, 14, 24), anchor="mm")
        d.text((540, 277), QL2, font=f, fill=(14, 14, 24), anchor="mm")

SW0, SW1 = (300, 640), (640, 930)   # fingernail swipe path on the big receipt
def big_receipt(d, t, scratch=0., dark=0., smile=0.):
    x0, x1 = 250, 760
    rrect(d, x0 + 12, 450, x1 + 12, 1230, 10, fill=(6, 8, 18))
    rrect(d, x0, 440, x1, 1220, 10, fill=PAPER)
    for k in range(4):
        rrect(d, x0 + 50, 490 + k * 34, x0 + 50 + (360 if k % 2 else 250), 504 + k * 34, 3, fill=INKLESS)
    for k in range(14):  # zigzag tear edge
        xa = x0 + k * (x1 - x0) / 14
        d.polygon([(P(xa), P(1220)), (P(xa + (x1 - x0) / 28), P(1236)), (P(xa + (x1 - x0) / 14), P(1220))], fill=PAPER)
    if scratch > 0:
        ex = SW0[0] + (SW1[0] - SW0[0]) * scratch; ey = SW0[1] + (SW1[1] - SW0[1]) * scratch
        line(d, [SW0, (ex, ey)], mix((214, 206, 190), INKLESS, dark), 14)
    if smile > 0:  # second scratch: a smile
        pts = [(380 + 260 * u, 1040 + 70 * math.sin(math.pi * u)) for u in [k / 20 * smile for k in range(21)]]
        line(d, pts, INKLESS, 14)
        if smile > .99:
            circ(d, 440, 990, 14, fill=INKLESS); circ(d, 580, 990, 14, fill=INKLESS)

def vote(d, lt, i):
    s = back(seg(lt, 0, .3)) if i == 8 else 1
    for k, (x, txt, col) in enumerate([(295, "SELF-CHECKOUT\nSCALE", CYAN), (785, "HOTEL\nKEY CARD", PINK)]):
        yy = 690 + 18 * math.sin(lt * 8 + k * 3)
        hot = (int((lt + (1.5 if i == 9 else 0)) / .5) % 2) == k
        sc_ = s * (1.08 if hot else .96)
        rrect(d, x - 175 * sc_, yy - 230 * sc_, x + 175 * sc_, yy + 230 * sc_, 26, fill=mix(PANEL, col, .25 if hot else 0), outline=col if hot else PANEL2, w=9 if hot else 5)
        if s > .7:
            if k == 0:  # bagging-area scale with a bag
                rrect(d, x - 110, yy - 20, x + 110, yy + 5, 8, fill=(180, 186, 200))
                rrect(d, x - 20, yy + 5, x + 20, yy + 30, 4, fill=(120, 126, 140))
                rrect(d, x - 60, yy - 140, x + 60, yy - 22, 10, fill=(240, 236, 226))
                arc(d, x, yy - 140, 30, 180, 360, (200, 196, 186), 8)
                rrect(d, x + 50, yy - 205, x + 120, yy - 160, 8, fill=DARK, outline=CYAN, w=3)
                label(d, "?.??", x + 85, yy - 182, 22, CYAN)
            else:  # door reader + key card tapping it
                rrect(d, x - 55, yy - 190, x + 55, yy - 10, 16, fill=(40, 44, 60), outline=(120, 130, 160), w=4)
                led = GREEN if int(lt * 2.5) % 2 else RED
                circ(d, x, yy - 160, 12, fill=led)
                tap = 20 * max(0, math.sin(lt * 7))
                rrect(d, x - 70 + tap, yy - 120, x + 40 + tap, yy - 50, 10, fill=WHITE, outline=(180, 186, 200), w=3)
                rrect(d, x - 70 + tap, yy - 106, x + 40 + tap, yy - 92, 2, fill=PINK)
            for j, part in enumerate(txt.split("\n")):
                label(d, part, x, yy + 75 + j * 54, 36 if len(part) > 9 else 44, col)
    label(d, "VS", 540, 690, 90 * s, WHITE, 7)
    if i == 9:
        for k in range(3):
            yy = 1000 + ((lt * 260 + k * 60) % 180)
            arrowhead(d, 540, yy, math.pi / 2, 40, mix(BG_TOP, ACC, 1 - (yy - 1000) / 180))

def scene(i, d, lt, dur, t):
    if i == 0:
        hero(d, t, F0 + 115 * lt)
    elif i == 1:
        head_closeup(d, lt, t, tr0=.03, rint=.1)
        if lt > .7:  # the sound-only beat: zoom label
            label(d, "ZERO INK", 540, 560, 96 * back(seg(lt, .8, 1.0)), RED, 4, (255, 255, 255))
    elif i == 2:
        cutaway(d, lt, t)
        s1 = back(seg(lt, .35, .6)); s2 = back(seg(lt, 1.1, 1.35))
        if s1 > .05:
            rrect(d, 150, 530 - 34 * s1, 150 + 220 * s1, 530 + 34 * s1, 20, fill=WHITE, outline=(150, 156, 176), w=4)
            circ(d, 185, 530, 16 * s1, fill=(230, 232, 244), outline=(150, 156, 176), w=3)
            label(d, "DYE", 280, 530, 40 * s1, DARK)
        if s2 > .05:
            rrect(d, 710 - 220 * s2, 530 - 34 * s2, 930, 530 + 34 * s2, 20, fill=DARK, outline=CYAN, w=4)
            r_ = 13 * s2; px, py = 735, 530
            d.polygon([(P(px), P(py - r_)), (P(px + r_), P(py)), (P(px), P(py + r_)), (P(px - r_), P(py))], fill=CYAN)
            label(d, "ACID", 830, 530, 40 * s2, CYAN)
        if lt > 1.7: label(d, "COLORLESS", 540, 1060, 54 * back(seg(lt, 1.7, 1.95)), (120, 126, 150))
        raccoon(d, 930, 1190, .5, "neutral", t, glass=True)
    elif i == 3:
        heat = ease(seg(lt, .05, .6)); melt = seg(lt, .7, 1.9); black = seg(lt, 1.6, 2.2)
        cutaway(d, lt, t, heat, melt, black)
        if lt > .8: label(d, "MELT", 540, 1050, 70 * back(seg(lt, .8, 1.05)), HEAT, 6)
        raccoon(d, 930, 1190, .5, "shock" if lt > 1.6 else "neutral", t, glass=True)
    elif i == 4:
        if lt < .55:
            cutaway(d, lt + 2.4, t, 1, 1, 1)
            stamp(d, "BLACK.", 540, 720, 140, WHITE, back(seg(lt, 0, .22)))
        else:  # sound-only beat: the printer speeds up and spits out a long receipt
            u = lt - .55
            hero(d, t, F0 + 260 + 700 * u, "happy", 1.6, "shock", rlen=520)
            label(d, "BRRRR", 250, 640, 70 * back(seg(u, 0, .2)) * (1 + .05 * math.sin(lt * 40)), ACC, 6)
    elif i in (5, 6, 7):
        big_receipt(d, t, scratch=0 if i == 5 else (ease(seg(lt, 0, .45)) if i == 6 else 1),
                    dark=(.25 * seg(lt, .3, .9) if i == 6 else (.25 + .75 * ease(seg(lt, 0, .3)) if i == 7 else 0)),
                    smile=ease(seg(lt, .8, 1.4)) if i == 7 else 0)
        if i == 5:
            raccoon(d, 900, 1120, .7, "happy", t)
            u = ease(seg(lt, .3, 1.2))
            paw(d, 980 + (SW0[0] - 980) * u, 1000 + (SW0[1] - 1000) * u, .9, math.atan2(SW0[1] - 1000, SW0[0] - 980))
            if lt > 1.2: label(d, "?", 860, 820, 110 * back(seg(lt, 1.2, 1.45)), ACC, 6)
        elif i == 6:
            u = ease(seg(lt, 0, .45))
            ex = SW0[0] + (SW1[0] - SW0[0]) * u; ey = SW0[1] + (SW1[1] - SW0[1]) * u
            random.seed(int(t * 30))
            for k in range(12):  # sparks + shimmer
                a = random.uniform(0, 2 * math.pi); r_ = random.uniform(30, 120)
                line(d, [(ex, ey), (ex + r_ * math.cos(a), ey + r_ * math.sin(a))], mix(HEAT, ACC, random.random()), 5)
            for k in range(3):
                a = (lt * 2.5 + k * .33) % 1
                pts = [(ex - 90 + j * 18, ey - 60 - 120 * a + 6 * math.sin(j + lt * 25)) for j in range(11)]
                line(d, pts, mix(PAPER, HEAT, 1 - a), 5)
            paw(d, ex + 60, ey + 40, .9, math.atan2(SW1[1] - SW0[1], SW1[0] - SW0[0]) + .9)
            raccoon(d, 900, 1120, .7, "shock", t)
            label(d, "HOT!", 860, 560, 110 * back(seg(lt, .1, .35)), HEAT, 7)
        else:
            label(d, "NO INK!", 830, 560, 64 * back(seg(lt, 0, .25)), ACC, 7)
            raccoon(d, 900, 1120, .7, "happy", t)
            sm = seg(lt, .8, 1.4)
            if 0 < sm < 1:
                pu = ease(sm); px, py = 380 + 260 * pu, 1040 + 70 * math.sin(math.pi * pu)
                paw(d, px + 50, py + 50, .8, -2.3)
    elif i in (8, 9):
        vote(d, lt, i)
    elif i == 10:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 11:
        # loop: old receipt torn off and flung away, then a fresh one feeds to the frame-0 pose
        if lt < .4:
            u = ease(seg(lt, 0, .4))
            receipt_strip(d, PX + 600 * u, SLOT - 500 * u, 420, PW * .6, t, 470, tilt=-120 * u)
        feed = F0 * ease(seg(lt, .25, dur - .02))
        hero(d, t, feed, "happy", 1.)

FLASH = {4, 10}
PUNCH = {0: .06, 1: .06, 2: .05, 3: .05, 4: .12, 5: .05, 6: .1, 7: .1, 8: .06, 9: .05, 10: .1, 11: .03}
SHAKE = [(4, 0, .35), (6, .05, .4)]

def badge(d, cx, cy, sc):
    if sc <= .02: return
    rrect(d, cx - 200 * sc, cy - 44 * sc, cx + 200 * sc, cy + 44 * sc, 44 * sc, fill=(26, 60, 70), outline=CYAN, w=5 * sc)
    headphones(d, cx - 150 * sc, cy - 14 * sc, 1.05 * sc, CYAN)
    label(d, "SATISFYING MODE", cx + 26 * sc, cy, 32 * sc, WHITE)

BX, BY = 270, 365

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 2 <= i <= 9 and i not in (6, 7): badge(d, BX, BY, .85 + .04 * math.sin(t * 6))
    if i == 1:
        s = back(seg(lt, 0, .25)); u = ease(seg(lt, dur - .4, dur))
        badge(d, 540 + (BX - 540) * u, 380 + (BY - 380) * u, (1.35 * s) * (1 - u) + .85 * u)
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 1: z += .06 * ease(seg(lt, .7, dur))                 # slow push-in on the heaters during the beat
    if i == 4 and lt >= .55: z += .08 * math.exp(-(lt - .55) * 9)
    if i == 7 and lt > .8: z += .05 * math.exp(-(lt - .8) * 9)
    if i == 2 and lt > 1.1: z += .03 * math.exp(-(lt - 1.1) * 9)
    if i == 3 and lt > 1.6: z += .05 * math.exp(-(lt - 1.6) * 9)
    if i == 8 and lt > 1.6: z += .04 * math.exp(-(lt - 1.6) * 9)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and lt < .1:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .45 * (1 - lt / .1))
    d = ImageDraw.Draw(img)
    if i == 0: house_box(d, t, 1.0)
    else:
        R.draw_header(d, HEAD[i], lt)
        if i == R.N - 1: house_box(d, t, R.seg(lt, dur - .55, dur - .25))
    R.draw_caption(d, t)
    return img

# ---------------- sound ----------------
SR = R.SR
def whirr_n(dur, speed=1.0):
    """Stepper-motor whirr: a soft pulse train + a gentle hum, faded in/out."""
    n = int(dur * SR); tt = np.arange(n) / SR
    rate = 150 * speed
    pulses = (np.sin(2 * np.pi * rate * tt) > .96).astype(float)
    click = R.onepole(pulses * np.random.default_rng(5).uniform(.6, 1, n), .35)
    hum = np.sin(2 * np.pi * 2 * rate * tt) * .22 * (1 + .35 * np.sin(2 * np.pi * 11 * tt))
    hiss = R.onepole(np.random.default_rng(6).uniform(-1, 1, n), .08) * .25
    fade = np.minimum(1, tt / .04) * np.minimum(1, (dur - tt) / .06)
    return (click * 1.6 + hum + hiss) * fade
def ticks(n_, gap=.05, f=3200):
    out = np.zeros(int((n_ * gap + .05) * SR))
    for k in range(n_):
        x = R.tone(f + 200 * (k % 3), .03, .006) * (.5 + .5 * (k % 2))
        at = int(k * gap * SR); out[at:at + len(x)] += x
    return out
def tear():
    n = int(.3 * SR); tt = np.arange(n) / SR
    x = np.random.default_rng(9).uniform(-1, 1, n)
    crackle = (np.random.default_rng(10).uniform(0, 1, n) > .97) * np.random.default_rng(11).uniform(-1, 1, n) * 2.5
    return (R.onepole(x, .5) * .6 + crackle) * np.minimum(1, tt / .01) * np.exp(-tt / .12)
def scratch():
    n = int(.55 * SR); tt = np.arange(n) / SR
    x = R.onepole(np.random.default_rng(12).uniform(-1, 1, n), .45) - R.onepole(np.random.default_rng(12).uniform(-1, 1, n), .05)
    am = .5 + .5 * np.sin(2 * np.pi * 9 * tt) ** 2
    return x * am * np.minimum(1, tt / .02) * np.minimum(1, (.55 - tt) / .08) * 1.4
def sizzle():
    n = int(.4 * SR); tt = np.arange(n) / SR
    x = np.random.default_rng(13).uniform(-1, 1, n); x = x - R.onepole(x, .3)
    return x * np.exp(-tt / .15) * .7
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
R.SFX.update({"whirr_a": lambda: whirr_n(.62), "whirr_b": lambda: whirr_n(.8, 1.6), "whirr_c": lambda: whirr_n(.5),
              "ticks7": lambda: ticks(7, .085), "tear": tear, "scratch": scratch, "sizzle": sizzle, "jingle": jingle,
              "ticks3": lambda: ticks(3, .07, 2600)})
R.GAIN.update({"whirr_a": .5, "whirr_b": .55, "whirr_c": .45, "ticks7": .35, "tear": .6, "scratch": .55, "sizzle": .3,
               "jingle": .4, "ticks3": .25, "pop": .3, "whoosh": .3, "ding": .3, "tick": .2})
R.EVENTS.clear()
# narration gaps (s, absolute): 2.95-3.63 | 9.03-9.91 | 13.66-14.54 | 20.79-end; cues sit in those gaps or on scene cuts
R.EVENTS.update({0: [],
                 1: [(.75, "whirr_a"), (.77, "ticks7")],
                 2: [(0, "pop")],
                 3: [(0, "whoosh")],
                 4: [(.55, "whirr_b"), (1.18, "tear")],
                 5: [(0, "pop")],
                 6: [],
                 7: [(.8, "scratch"), (.82, "sizzle")],
                 8: [(0, "whoosh")],
                 9: [(0, "pop")],
                 10: [(.1, "jingle")],
                 11: [(0, "tear"), (1.22, "whirr_c")]})
R.HEAD = HEAD
R.frame = frame

if __name__ == "__main__":
    BASE = R.BASE; N = R.N
    assert len(HEAD) == N, (len(HEAD), N)
    os.makedirs(f"{BASE}/scenes", exist_ok=True); os.makedirs(f"{BASE}/stills", exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        ids = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(N)
        for i in ids:
            f0, f1 = R.BOUNDS[i]; f = f0 if i == 0 else min(f1 - 1, f0 + int((f1 - f0) * .6))
            frame(f, i).save(f"{BASE}/stills/s{i:02d}.jpg", quality=85)
        sys.exit()
    R.build_audio_v2(music_db=-24)   # Satisfying Mode: keep the bed low so the mechanism carries the gaps
    if len(sys.argv) > 2 and sys.argv[2] == "audio":
        R.mux_final_v2(); sys.exit()
    from multiprocessing import Pool
    with Pool(1) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    R.mux_final_v2()
    print("done")
