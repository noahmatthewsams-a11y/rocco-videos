"""Episode 14 - Inside Cam: How does self-checkout know what you bagged?
Run: python3 episodes/ep14_self_checkout.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

STEEL = (170, 178, 198); STEEL_D = (110, 118, 142); BAG = (238, 226, 200); BAG_D = (204, 188, 154)
BODY = (46, 58, 96)

# ---------------- groceries ----------------
def milk(d, x, y, s=1., a=0.):
    p = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [p(-38, -30), p(38, -30), p(38, 70), p(-38, 70)], WHITE)
    poly(d, [p(-38, -30), p(38, -30), p(20, -66), p(-20, -66)], (200, 214, 236))
    poly(d, [p(-20, -66), p(20, -66), p(20, -82), p(-20, -82)], WHITE)
    poly(d, [p(-38, 0), p(38, 0), p(38, 40), p(-38, 40)], CYAN)
def soup(d, x, y, s=1.):
    rrect(d, x - 34 * s, y - 44 * s, x + 34 * s, y + 44 * s, 10 * s, fill=RED)
    rrect(d, x - 34 * s, y - 10 * s, x + 34 * s, y + 22 * s, 0, fill=WHITE); label(d, "SOUP", x, y + 6 * s, 20 * s, RED)
    oval(d, x - 34 * s, y - 54 * s, x + 34 * s, y - 34 * s, fill=STEEL)
def cereal(d, x, y, s=1.):
    rrect(d, x - 40 * s, y - 60 * s, x + 40 * s, y + 60 * s, 5 * s, fill=ACC)
    circ(d, x, y + 14 * s, 24 * s, fill=WHITE)
    for k in range(5): circ(d, x + 12 * s * math.cos(k * 1.26), y + 14 * s + 12 * s * math.sin(k * 1.26), 5 * s, fill=(210, 130, 50))
    rrect(d, x - 30 * s, y - 48 * s, x + 30 * s, y - 28 * s, 4 * s, fill=PINK)
def gum(d, x, y, s=1.):
    rrect(d, x - 64 * s, y - 20 * s, x + 64 * s, y + 20 * s, 7 * s, fill=PINK)
    rrect(d, x - 64 * s, y - 20 * s, x - 40 * s, y + 20 * s, 7 * s, fill=(220, 226, 240)); label(d, "GUM", x + 12 * s, y, 27 * s, WHITE)
def steak(d, x, y, s=1., tray=True):
    if tray: rrect(d, x - 92 * s, y - 60 * s, x + 92 * s, y + 60 * s, 16 * s, fill=(244, 246, 250), outline=(196, 204, 220), w=5 * s)
    oval(d, x - 74 * s, y - 46 * s, x + 60 * s, y + 46 * s, fill=(255, 220, 214)); oval(d, x - 64 * s, y - 36 * s, x + 50 * s, y + 36 * s, fill=(206, 60, 70))
    line(d, [(x - 10 * s, y - 22 * s), (x - 4 * s, y + 4 * s), (x - 20 * s, y + 20 * s)], (255, 220, 214), 9 * s); line(d, [(x - 4 * s, y + 2 * s), (x + 18 * s, y + 8 * s)], (255, 220, 214), 8 * s)

def bag(d, x, y, s=1., full=0., t=0., jig=0.):
    """Paper bag standing on (x, y); full 0..1 shows items poking out."""
    j = jig * 6 * math.sin(t * 40)
    if full > 0:
        cereal(d, x - 40 * s, y - 210 * s * full - 30 * s + j, .8 * s)
        if full > .6: soup(d, x + 45 * s, y - 215 * s + j, .8 * s)
    poly(d, [(x - 105 * s + j, y - 200 * s), (x + 105 * s + j, y - 200 * s), (x + 95 * s, y), (x - 95 * s, y)], BAG)
    poly(d, [(x + 60 * s + j, y - 200 * s), (x + 105 * s + j, y - 200 * s), (x + 95 * s, y), (x + 66 * s, y)], BAG_D)
    for k in range(7): poly(d, [(x + (-105 + k * 30) * s + j, y - 200 * s), (x + (-90 + k * 30) * s + j, y - 214 * s), (x + (-75 + k * 30) * s + j, y - 200 * s)], BAG)

SX, SY = 300, 905     # scanner centre
BGX, BGY = 760, 985   # bag base
def kiosk(d, t, mood="neutral", look=(1, .5), lit=None, msg="", msgcol=CYAN, laser=0., full=1., jig=0., bagon=True, scale=None):
    # light pole
    line(d, [(470, 560), (470, 400)], STEEL_D, 12)
    circ(d, 470, 392, 34, fill=lit or (70, 80, 110), outline=(24, 30, 50), w=5)
    if lit:
        for k in range(8):
            a = k * math.pi / 4 + t * 2; line(d, [(470 + 46 * math.cos(a), 392 + 46 * math.sin(a)), (470 + 70 * math.cos(a), 392 + 70 * math.sin(a))], lit, 7)
    rrect(d, 92, 848, 562, 1228, 26, fill=SHADOW); rrect(d, 80, 830, 550, 1215, 26, fill=BODY, outline=PANEL2, w=6)
    rrect(d, 260, 760, 340, 850, 8, fill=STEEL_D)
    rrect(d, 100, 440, 500, 780, 34, fill=BODY, outline=PANEL2, w=8); rrect(d, 124, 464, 476, 756, 22, fill=DARK)
    pface(d, 300, 575, .95, mood, t, look, lid=DARK)
    if msg: label(d, msg, 300, 712, 40 if len(msg) < 11 else 32, msgcol)
    rrect(d, 130, 860, 470, 960, 14, fill=(20, 26, 44), outline=STEEL_D, w=5)
    if laser:
        for k in range(3): line(d, [(150, 880 + k * 30), (450, 890 + k * 30)], mix((20, 26, 44), RED, laser * (.6 + .4 * math.sin(t * 30 + k))), 6)
    rrect(d, 170, 1010, 460, 1180, 14, fill=(34, 44, 76)); rrect(d, 210, 1060, 420, 1080, 6, fill=DARK)
    # bagging shelf
    sh = 985
    rrect(d, 590, sh, 980, sh + 34, 10, fill=STEEL, outline=STEEL_D, w=4)
    rrect(d, 640, sh + 34, 930, 1215, 12, fill=BODY, outline=PANEL2, w=6)
    if scale: label(d, scale, 785, sh + 130, 60, CYAN)
    if bagon: bag(d, BGX, sh, 1., full, t, jig)

def arcpt(u, x0=SX, y0=SY - 90, x1=BGX, y1=760, h=300):
    return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - h * 4 * u * (1 - u) * .5

def item_flight(d, u, kind=milk, s=1.1):
    if 0 <= u <= 1:
        x, y = arcpt(u); kind(d, x, y, s * (1 - .25 * seg(u, .8, 1)))

U0 = .45
def hook_pose(d, t, u, mood="suspicious", rmood="neutral", kind=milk, laser=0.):
    if u > .5: item_flight(d, u, kind)
    kiosk(d, t, mood, (1, .3), msg="SCANNING...", laser=laser)
    if u <= .5: item_flight(d, u, kind)
    raccoon(d, 905, 1160, .62, rmood, t)

def unit(d, lt, t, lb, plate=0., face="suspicious"):
    """Cutaway of the bagging shelf: plate, load cell, readout."""
    y = 780 + 14 * plate
    rrect(d, 150, y, 930, y + 46, 14, fill=STEEL, outline=STEEL_D, w=5)
    for k in (-1, 1):   # flex supports
        x = 540 + k * 270; n = 7; h = 1010 - (y + 46)
        pts = [(x + (26 if j % 2 else -26), y + 46 + h * j / n) for j in range(n + 1)]; line(d, pts, ACC, 13)
    rrect(d, 360, y + 46, 720, 1010, 18, fill=DARK, outline=CYAN, w=6)
    pface(d, 540, 890, .62, face, t, (0, -1), lid=DARK)
    rrect(d, 120, 1010, 960, 1060, 14, fill=STEEL_D)
    pill(d, lb, 540, 1130, 70, 1, CYAN)

PROD = [("GUM", "1 oz", gum, .62), ("SOUP", "12 oz", soup, .8), ("CEREAL", "14 oz", cereal, .65), ("MILK", "34 oz", milk, .6)]

def compare(d, a, b, sym, col, lt):
    for k, (x, hd, tx) in enumerate([(285, "ON THE SCALE", a), (795, "ON FILE", b)]):
        s = pop(lt, k * .08)
        rrect(d, x - 195 * s, 560 - 130 * s, x + 195 * s, 560 + 130 * s, 26, fill=DARK, outline=col if k == 0 else CYAN, w=8)
        label(d, hd, x, 490, 36 * s, MUTED); label(d, tx, x, 585, 88 * s, col if k == 0 else CYAN)
    label(d, sym, 540, 565, 120 * pop(lt, .15), col, 8)

HEAD = ["", "SCAN THE GUM", "BAG THE STEAK", "BUSTED.", "FIND THE SNITCH", "IT LEARNS?", "THE SHELF", "A HIDDEN SCALE", "EXPECTED WEIGHT",
        "MATCH?", "KEEP GOING", "TOO HEAVY?", "TOO LIGHT?", "NEVER SCANNED?", "UNEXPECTED ITEM", "HOW IT LEARNS", "SHOPPERS UPDATE IT",
        "YOU'RE THE TEACHER", "TOMORROW: RETURNS", "CASE CRACKED", "NOW...", "WHAT'S IN THE BAG?"]

def scene(i, d, lt, dur, t):
    if i == 0:
        kinds = [milk, soup, cereal, milk]; k = 0; u = U0 + lt / .72
        while u > 1.12 and k < 3: u -= 1.12; k += 1
        hook_pose(d, t, u, "suspicious", "neutral" if lt < 1.6 else "suspicious", kinds[k], 1 if u < .12 else 0)
        if lt > .9: label(d, "?", BGX, 610, 130 * pop(lt, .9) * (1 + .05 * math.sin(lt * 10)), ACC, 8)
    elif i == 1:
        kiosk(d, t, "neutral", (0, 1), lit=GREEN if lt > .35 else None, msg="GUM  $1" if lt > .35 else "", msgcol=GREEN, laser=1 if .2 < lt < .5 else .2)
        u = ease(seg(lt, 0, .6)); x = 60 + 480 * u
        paw(d, x + 260, 1010, x + 60, 925, 44); gum(d, x, 905, 1.3)
        raccoon(d, 905, 1160, .62, "happy", t)
    elif i == 2:
        y = 420 + 330 * ease(seg(lt, .1, .6)) ** 2
        if lt < .62: steak(d, BGX, y, 1.15)
        kiosk(d, t, "suspicious", (1, .4), msg="HMM...", jig=1 if lt > .6 else 0)
        raccoon(d, 905, 1160, .62, "happy", t)
        if lt < .3: speedlines(d, BGX, y, 100, math.pi / 2, WHITE, 3, 90)
    elif i == 3:
        kiosk(d, t, "angry", (1, 0), lit=RED if int(t * 8) % 2 else (120, 30, 40), msg="EXCUSE ME?", msgcol=RED, jig=0, bagon=False)
        steak(d, BGX, 740, .95); bag(d, BGX, 985, 1.)
        raccoon(d, 905, 1160, .62, "shock", t); stamp(d, "BUSTED", 430, 1110, 120, RED, pop(lt, 0, .2))
    elif i == 4:
        kiosk(d, t, "neutral", (math.sin(lt * 5), 0))
        sus = [(470, 392, "LIGHT"), (300, 910, "SCANNER"), (785, 1002, "SHELF")]; k = min(2, int(lt / .5))
        for j, (x, y, nm) in enumerate(sus):
            on = j == k; r = 95 * (pop(lt, j * .5, .2) if j <= k else 0)
            if r > 5: circ(d, x, y, r, outline=ACC if on else STEEL_D, w=12 if on else 6)
            if on: pill(d, nm + "?", x, y - 125 if j else y + 130, 40, pop(lt, j * .5, .2), ACC, edge=ACC)
        raccoon(d, 905, 1170, .62, "suspicious", t, glass=True)
    elif i == 5:
        kiosk(d, t, "smug", (1, .3))
        for k in range(4):
            q = (lt * .9 + k * .25) % 1; x = BGX + (470 - BGX) * q; y = 930 - 420 * q - 60 * math.sin(q * 3.14)
            label(d, ("12", "oz", "34", "14")[k], x, y, 44, mix(BG_TOP, CYAN, 1 - q), 4)
        raccoon(d, 905, 1170, .62, "shock", t)
    elif i == 6:
        kiosk(d, t, "shock", (1, 1))
        s = pop(lt, 0, .25); rrect(d, 575, 965, 995, 1040, 18, outline=ACC, w=12)
        pface(d, 785, 1120, .5, "suspicious", t, (0, -1), lid=BODY)
        y = 690 + 25 * math.sin(lt * 14); line(d, [(785, y - 230), (785, y)], ACC, 26); arrowhead(d, 785, y + 30, math.pi / 2, 60 * s, ACC)
    elif i in (7, 14):
        pass
    if i == 7:
        w = ease(seg(lt, .5, .95)); y = 360 + 300 * 0
        by = 560 + 220 * ease(seg(lt, .1, .5)) ** 2 + 14 * w
        unit(d, lt, t, f"{int(round(27 * w)) if lt > .5 else 0} oz", w)
        bag(d, 540, by, 1.15, 1., t, jig=1 - w if lt > .5 else 0)
        for k in range(3):
            if w > .2: yy = 700 + ((lt * 300 + k * 40) % 120); 
        if w > .3:
            for sd in (-1, 1): line(d, [(540 + sd * 260, 560), (540 + sd * 260, 700)], PINK, 18); arrowhead(d, 540 + sd * 260, 730, math.pi / 2, 44, PINK)
        raccoon(d, 945, 1200, .45, "shock", t, glass=True)
    elif i == 8:
        rrect(d, 120, 430, 960, 1180, 34, fill=SHADOW); rrect(d, 110, 415, 950, 1165, 34, fill=(22, 30, 56), outline=CYAN, w=7)
        rrect(d, 110, 415, 950, 505, 34, fill=CYAN); label(d, "ITEM", 330, 460, 44, DARK); label(d, "WEIGHT ON FILE", 720, 460, 40, DARK)
        for k, (nm, wt, fn, sc) in enumerate(PROD):
            s = pop(lt, .15 + k * .42); y = 595 + k * 152
            if s <= .05: continue
            rrect(d, 135, y - 66, 925, y + 66, 18, fill=mix(PANEL, CYAN, .25 * math.exp(-(lt - .15 - k * .42) * 4)))
            fn(d, 225, y, sc * s); label(d, nm, 320, y, 46 * s, WHITE, anchor="lm"); label(d, wt, 790, y, 60 * s, ACC)
        raccoon(d, 960, 1200, .42, "neutral", t)
    elif i in (9, 10):
        compare(d, "12 oz", "12 oz", "=" if i == 10 or lt > .25 else "?", GREEN, lt + (2 if i == 10 else 0))
        rrect(d, 330, 1080, 750, 1120, 12, fill=STEEL); soup(d, 540, 985, 2.0)
        if i == 10:
            for k in range(3):
                q = (lt * 1.6 + k / 3) % 1; arrowhead(d, 700 + 260 * q, 1000, 0, 46, mix(BG_TOP, GREEN, 1 - q))
            circ(d, 540, 800, 95 * pop(lt, 0, .22), fill=GREEN); check(d, 540, 800, 100, WHITE, seg(lt, .1, .35))
        raccoon(d, 900, 1170, .55, "happy", t)
    elif i in (11, 12):
        hv = i == 11
        compare(d, "19 oz" if hv else "3 oz", "12 oz", ">" if hv else "<", RED if hv else ACC, lt)
        tilt = (.17 if hv else -.17) * ease(seg(lt, .05, .35))  # balance beam
        x0, x1 = 250, 830; cy = 900
        a = (540 - 290 * math.cos(tilt), cy + 290 * math.sin(tilt)); b = (540 + 290 * math.cos(tilt), cy - 290 * math.sin(tilt))
        poly(d, [(540, cy), (470, 1200), (610, 1200)], STEEL_D); line(d, [a, b], STEEL, 22); circ(d, 540, cy, 24, fill=ACC)
        rrect(d, a[0] - 130, a[1] + 60, a[0] + 130, a[1] + 84, 10, fill=STEEL); line(d, [a, (a[0] - 110, a[1] + 60)], STEEL, 6); line(d, [a, (a[0] + 110, a[1] + 60)], STEEL, 6)
        rrect(d, b[0] - 130, b[1] + 60, b[0] + 130, b[1] + 84, 10, fill=STEEL); line(d, [b, (b[0] - 110, b[1] + 60)], STEEL, 6); line(d, [b, (b[0] + 110, b[1] + 60)], STEEL, 6)
        (steak(d, a[0], a[1] + 20, .8) if hv else gum(d, a[0], a[1] + 38, .9)); soup(d, b[0], b[1] + 12, 1.)
    elif i == 13:
        unit(d, lt, t, "??? oz", 1, "suspicious")
        y = 380 + 320 * ease(seg(lt, 0, .35)) ** 2; steak(d, 540, y, 1.5)
        pill(d, "NO BARCODE SEEN", 540, 520, 52, pop(lt, .4), RED, edge=RED)
        raccoon(d, 925, 1180, .5, "shock", t)
    elif i == 14:
        on = int(t * 7) % 2
        for k in range(10):
            a = k * math.pi / 5 + lt * 2.2
            poly(d, [(540, 780), (540 + 900 * math.cos(a), 780 + 900 * math.sin(a)), (540 + 900 * math.cos(a + .3), 780 + 900 * math.sin(a + .3))], mix(BG_TOP, RED, .28 + .1 * on))
        rrect(d, 170, 480, 910, 1080, 50, fill=BODY, outline=RED if on else PANEL2, w=14); rrect(d, 210, 520, 870, 1040, 30, fill=DARK)
        pface(d, 540, 700, 1.5, "angry", t, lid=DARK); s = pop(lt, .05, .22) * (1 + .03 * math.sin(lt * 25))
        label(d, "UNEXPECTED", 540, 890, 88 * s, RED); label(d, "ITEM", 540, 978, 88 * s, RED)
        raccoon(d, 900, 1190, .6, "shock", t)
    elif i == 15:
        burst(d, 540, 760, 430 * ease(seg(lt, .3, .8)), mix((0, 0, 0), PINK, .6), 16, lt)
        raccoon(d, 860, 1130, .75, "suspicious", t, glass=True)
    elif i == 16:
        panel = (110, 420, 970, 900)
        rrect(d, *panel, 30, fill=DARK, outline=PANEL2, w=6)
        soup(d, 190, 500, 1.); label(d, "SOUP: WEIGHT ON FILE", 260, 480, 36, MUTED, anchor="lm")
        n = 18; k_in = min(n, int(lt / .13)); v = 12.0 + .4 * ease(seg(lt, .5, 2.4))
        label(d, f"{v:.1f} oz", 260, 545, 72, ACC, anchor="lm")
        cols = {}
        random.seed(3); hs = [int(round(random.gauss(0, 1.6))) for _ in range(n)]
        for j in range(n):
            h = max(-5, min(5, hs[j])); c = cols.get(h, 0); cols[h] = c + 1
            tx, ty = 540 + h * 70 + 14, 850 - c * 46
            p = ease(seg(lt, j * .13, j * .13 + .35))
            if p <= 0: continue
            sx0 = 170 + (j % 5) * 185; circ(d, sx0 + (tx - sx0) * p, 1060 + (ty - 1060) * p, 19, fill=mix(ACC, CYAN, p))
        pts = [(130 + q * 8.2, 855 - 190 * math.exp(-((130 + q * 8.2 - 554) / 170) ** 2)) for q in range(101)]
        cut = int(100 * ease(seg(lt, 1.2, 2.6)))
        if cut > 2: line(d, pts[:cut], PINK, 9)
        for j in range(5):   # shoppers (simple pawn figures)
            x = 170 + j * 185; y = 1130 + 10 * math.sin(lt * 9 + j * 1.3); col = (PINK, CYAN, GREEN, ACC, (170, 130, 255))[j]
            circ(d, x, y - 62, 36, fill=(240, 206, 176)); d.chord([P(x - 58), P(y - 30), P(x + 58), P(y + 140)], 180, 360, fill=col)
            circ(d, x - 12, y - 66, 5, fill=DARK); circ(d, x + 12, y - 66, 5, fill=DARK); arc(d, x, y - 58, 14, 20, 160, DARK, 4)
    elif i == 17:
        burst(d, 540, 820, 430, mix(BG_TOP, CYAN, .35), 16, lt)
        rrect(d, 240, 650, 840, 1000, 50, fill=BODY, outline=CYAN, w=8); rrect(d, 280, 690, 800, 960, 30, fill=DARK); pface(d, 540, 815, 1.15, "happy", t, lid=DARK)
        rrect(d, 200, 600, 880, 652, 14, fill=STEEL)
        y = 560 - 190 * (1 - ease(seg(lt, 0, .3)))   # graduation cap drops on
        rrect(d, 450, y - 8, 630, y + 40, 8, fill=(30, 30, 44)); poly(d, [(540, y - 90), (760, y - 30), (540, y + 30), (320, y - 30)], (46, 46, 64))
        line(d, [(540, y - 30), (720, y - 20), (722, y + 70)], ACC, 8); circ(d, 722, y + 78, 14, fill=ACC)
        raccoon(d, 890, 1150, .65, "shock", t); pill(d, "THANKS, TEACHER", 430, 1110, 48, pop(lt, .4), GREEN, edge=GREEN)
    elif i == 18:
        u = ease(seg(lt, 0, dur)); x = 250 + 560 * u
        rrect(d, 60, 1000, 1020, 1050, 20, fill=(60, 66, 90))
        for k in range(9): circ(d, 110 + k * 108, 1025, 18, fill=STEEL_D); line(d, [(110 + k * 108, 1025), (110 + k * 108 + 16 * math.cos(lt * 6), 1025 + 16 * math.sin(lt * 6))], DARK, 5)
        rrect(d, x - 130, 780, x + 130, 1000, 12, fill=RED); rrect(d, x - 145, 740, x + 145, 800, 10, fill=(255, 110, 124)); rrect(d, x - 20, 740, x + 20, 1000, 4, fill=ACC)
        arc(d, x - 45, 715, 42, 150, 390, ACC, 14); arc(d, x + 45, 715, 42, 150, 390, ACC, 14); pface(d, x, 890, .5, "sad", t, (1, 0))
        arc(d, 540, 590, 120, 200, 480, CYAN, 26); arrowhead(d, 540 + 120 * math.cos(math.radians(200)), 590 + 120 * math.sin(math.radians(200)), math.radians(110 - 180), 60, CYAN)
        label(d, "RETURN", 540, 590, 48 * pop(lt, .2), WHITE, 4); raccoon(d, 905, 1200, .45, "suspicious", t)
    elif i == 19: cracked(d, lt, t)
    elif i == 20:
        bag(d, 540, 1120, 2.3, 0, t, 1); oface(d, 540, 910, 150, "suspicious", t, (math.sin(lt * 12), 0), skin=BAG)
        label(d, "?", 540, 520, 150 * pop(lt, .05, .2), ACC, 8)
    elif i == 21:
        u = U0 * ease(seg(lt, dur - .75, dur - .04)); kd = milk
        hook_pose(d, t if lt < dur - .1 else 0.5, u if lt > dur - .75 else -1, "suspicious", "neutral", kd, 1 if lt < .6 else 0)
        if lt < .62: gum(d, 60 + 480 * ease(seg(lt, 0, .55)), 905, 1.2)

_ov = None
def overlay(img, t, lt, i):
    """Security-cam parody look (scanlines, grain, REC) while the Inside Cam is on."""
    global _ov
    if not 4 <= i <= 17: return img
    if _ov is None:
        m = np.ones((H, 1, 1), np.float32); m[(np.arange(H) % 6) < 2] = .88
        _ov = (m, np.random.default_rng(4).normal(0, 4, (H, W, 1)).astype(np.float32))
    a = np.asarray(img).astype(np.float32) * _ov[0] + _ov[1]
    if i == 4 and lt < .15: a = a * .4 + np.random.default_rng(int(lt * 100)).uniform(0, 160, (H, W, 1)).astype(np.float32)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
    for x, y, sx, sy in ((50, 330, 1, 1), (1030, 330, -1, 1), (50, 1262, 1, -1), (1030, 1262, -1, -1)): d.line([(x, y + sy * 60), (x, y), (x + sx * 60, y)], fill=WHITE, width=6)
    if (t % 1) < .6: d.ellipse([716, 349, 746, 379], fill=RED)
    d.text((760, 364), "REC INSIDE CAM", font=R.font(30), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((72, 1238), f"CAM-07  11:59:{int(t):02d} PM", font=R.font(28), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return img

EV = {0: [(.75, "beep"), (1.55, "beep"), (2.35, "beep")], 1: [(.36, "beep")], 2: [(.6, "thud")], 3: [(.6, "buzz")], 4: [(0, "static"), (.5, "pop"), (1., "pop")],
      5: [(.3, "pop")], 6: [(0, "pop")], 7: [(.5, "clunk")], 8: [(.15 + k * .42, "pop") for k in range(4)], 9: [(.25, "tick")], 10: [(.55, "ding")],
      11: [(.1, "clunk")], 12: [(.1, "clunk")], 13: [(.35, "thud")], 14: [(1.13, "buzz")], 15: [(0, "riser")], 16: [(k * .26, "tick") for k in range(10)],
      17: [(.3, "boink")], 18: [(0, "whoosh")], 19: [(.1, "jingle")], 20: [(0, "pop")], 21: [(.35, "beep"), (.9, "whoosh")]}
K.setup(HEAD, scene, ("HOW DOES SELF-CHECKOUT", "KNOW WHAT YOU BAGGED?"), EV, flash={3, 14}, punch={1: .08, 2: .08, 3: .14, 6: .12, 7: .08, 9: .08, 14: .14, 19: .1},
        shake=[(2, .6, .25), (3, 0, .4), (7, .5, .25), (13, .35, .25), (14, 0, .5)], extra={0: [1.55], 4: [.5, 1.0], 8: [.6, 1.4], 16: [1.2, 2.3], 18: [1.2]},
        badge=("IT LEARNS?", 5, 15, 560, 760), overlay=overlay)
if __name__ == "__main__": K.main()
