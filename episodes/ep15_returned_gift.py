"""Episode 15 - POV: You're a returned sweater. Where do returned gifts really go?
Run: python3 episodes/ep15_returned_gift.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

KNIT = (224, 74, 92); KNIT_D = (178, 48, 70); CREAM = (248, 238, 220); BOX = (196, 148, 96); BOX_D = (160, 116, 70); WOOD = (170, 122, 74)

def knitband(d, x0, x1, y, h, p):
    n = 9; w = (x1 - x0) / n
    pts = [(x0 + k * w / 2, y + (h if k % 2 else 0)) for k in range(2 * n + 1)]; line(d, pts, CREAM, p)

def sweater(d, x, y, s=1., mood="sad", t=0., a=0., look=(0, 0), tag=None, wave=0., rip=0., stain=0.):
    """The episode's hero: a red holiday sweater with a face. (x, y) = chest centre."""
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    for sd in (-1, 1):
        up = wave * 70 * (1 + .25 * math.sin(t * 14 + sd))
        poly(d, [q(sd * 130, -150), q(sd * 262, 20 - up * 2), q(sd * 196, 74 - up * 2), q(sd * 118, -20)], KNIT_D)
        poly(d, [q(sd * 262, 20 - up * 2), q(sd * 196, 74 - up * 2), q(sd * 212, 98 - up * 2.2), q(sd * 282, 42 - up * 2.2)], CREAM)
    poly(d, [q(-140, -160), q(-60, -190), q(60, -190), q(140, -160), q(150, 170), q(-150, 170)], KNIT)
    poly(d, [q(-150, 150), q(150, 150), q(150, 190), q(-150, 190)], CREAM)
    poly(d, [q(-62, -192), q(62, -192), q(44, -150), q(-44, -150)], CREAM); poly(d, [q(-44, -192), q(44, -192), q(30, -166), q(-30, -166)], KNIT_D)
    for yy in (-118, 92):
        pts = [q(-128 + k * 16, yy + (16 if k % 2 else 0)) for k in range(17)]; line(d, pts, CREAM, 8 * s)
    if rip > 0:
        pts = [q(60, 10), q(96, 40), q(74, 62), q(112, 96), q(84, 120)]; line(d, pts, DARK, 26 * s * rip); line(d, pts, mix(BG_TOP, DARK, .4), 12 * s * rip)
    if stain > 0:
        for X, Y, r in ((-70, 70, 50), (-104, 98, 30), (-36, 106, 26), (-92, 30, 18)): cx, cy = q(X, Y); circ(d, cx, cy, r * s * stain, fill=(122, 74, 40))
    cx, cy = q(0, -20); oface(d, cx, cy, 130 * s, mood, t, look, skin=KNIT)
    if tag:
        hx, hy = q(120, -130); sw = .25 * math.sin(t * 4)
        pricetag(d, hx + 90 * s, hy + 60 * s, .62 * s, tag, sw, (hx, hy))

def pricetag(d, x, y, s, txt, a=0., hang=None, col=ACC, edge=(190, 140, 20)):
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    if hang: line(d, [hang, q(-118, 0)], WHITE, 5 * s)
    poly(d, [q(-150, 0), q(-92, -66), q(150, -66), q(150, 66), q(-92, 66)], edge); poly(d, [q(-138, 0), q(-86, -56), q(140, -56), q(140, 56), q(-86, 56)], col)
    cx, cy = q(-100, 0); circ(d, cx, cy, 13 * s, fill=BG_TOP)
    cx, cy = q(34, 0); label(d, txt, cx, cy, 78 * s, DARK)

def box(d, x, y, w, h, txt="", open_=False, col=BOX):
    """(x, y) = centre-bottom."""
    rrect(d, x - w / 2 + 10, y - h + 12, x + w / 2 + 10, y + 12, 8, fill=SHADOW)
    rrect(d, x - w / 2, y - h, x + w / 2, y, 8, fill=col, outline=mix(col, DARK, .35), w=5)
    if not open_: rrect(d, x - w * .08, y - h, x + w * .08, y, 0, fill=mix(col, CREAM, .4))
    if txt: label(d, txt, x, y - h / 2, min(54, w * .19), DARK)

def bin_back(d): poly(d, [(150, 900), (620, 900), (590, 960), (180, 960)], BOX_D)
def bin_front(d):
    poly(d, [(150, 905), (620, 905), (585, 1230), (185, 1230)], BOX); poly(d, [(150, 905), (80, 960), (110, 985), (172, 925)], BOX_D); poly(d, [(620, 905), (690, 960), (660, 985), (600, 925)], BOX_D)
    label(d, "RETURNS", 385, 1080, 74, DARK)
    arc(d, 385, 1170, 26, 200, 470, DARK, 8); arrowhead(d, 361, 1160, math.radians(100), 18, DARK)

def flight(u): return 780 - 395 * u, 820 - 300 * math.sin(math.pi * min(1, u) * .62) + 420 * max(0, u - .35) ** 1.5
U0 = .22
def hook_pose(d, t, u, rmood="happy", mood="shock"):
    bin_back(d); x, y = flight(u)
    if u < 1.15: sweater(d, x, y, .78, mood, t, -.5 + 1.1 * u, tag="$40")
    bin_front(d)
    raccoon(d, 890, 1130, .8, rmood, t)
    if u < .6: speedlines(d, x + 90, y + 20, 110, math.pi + .5, WHITE, 3, 90)

def sleeves(d, t, up=0.):
    """First-person cue: your own knit sleeves at the bottom of the frame."""
    for sd in (-1, 1):
        b = 12 * math.sin(t * 5 + sd)
        x = 540 + sd * 430; y = 1270 - up + b
        poly(d, [(x - 120, 1330), (x + 120, 1330), (x + 70 - sd * 60, y - 90), (x - 70 - sd * 60, y - 90)], KNIT)
        poly(d, [(x + 78 - sd * 60, y - 80), (x - 78 - sd * 60, y - 80), (x - 70 - sd * 66, y - 130), (x + 70 - sd * 66, y - 130)], CREAM)
    if True: pill(d, "POV", 930, 372, 44, 1, WHITE, RED, WHITE)

def belt(d, t, y=1060, v=1.):
    rrect(d, 30, y, 1050, y + 54, 22, fill=(60, 66, 90), outline=(90, 98, 126), w=4)
    for k in range(10): x = 80 + k * 103; circ(d, x, y + 27, 19, fill=(120, 128, 150)); line(d, [(x, y + 27), (x + 17 * math.cos(t * 6 * v), y + 27 + 17 * math.sin(t * 6 * v))], DARK, 5)

def glass(d, x, y, r, t=0.):
    line(d, [(x + r * .7, y + r * .7), (x + r * 1.7, y + r * 1.7)], (140, 90, 50), r * .28)
    circ(d, x, y, r * 1.12, outline=(70, 74, 92), w=r * .16); arc(d, x, y, r * .8, 200, 250, WHITE, r * .07)

def coinpile(d, x, y, n, s=1.):
    for k in range(n): oval(d, x - 62 * s, y - 24 * s - k * 22 * s, x + 62 * s, y + 10 * s - k * 22 * s, fill=ACC, outline=(176, 126, 20), w=4 * s)

def truck(d, x, y, t, s=1.):
    rrect(d, x - 330 * s, y - 330 * s, x + 130 * s, y, 18 * s, fill=(92, 110, 190), outline=(60, 72, 130), w=7)
    rrect(d, x + 130 * s, y - 220 * s, x + 310 * s, y, 26 * s, fill=ACC); rrect(d, x + 190 * s, y - 190 * s, x + 296 * s, y - 100 * s, 14 * s, fill=(190, 230, 250))
    for k in range(3): box(d, x - 250 * s + k * 145 * s, y - 24 * s, 125 * s, 120 * s); 
    for k in range(2): box(d, x - 180 * s + k * 145 * s, y - 150 * s, 125 * s, 110 * s)
    for wx in (-220, -100, 220):
        circ(d, x + wx * s, y + 10, 52 * s, fill=(24, 26, 38)); circ(d, x + wx * s, y + 10, 24 * s, fill=(150, 158, 180))
        a = t * 14; line(d, [(x + wx * s - 22 * s * math.cos(a), y + 10 - 22 * s * math.sin(a)), (x + wx * s + 22 * s * math.cos(a), y + 10 + 22 * s * math.sin(a))], DARK, 6)

HEAD = ["", "BACK ON THE SHELF?", "POV: YOU'RE THE SWEATER", "YOUR PRICE TAG...", "STOP 1: INSPECTION", "RIPPED?", "STAINED?", "OUT OF SEASON?",
        "CHECKING COSTS MONEY", "MORE THAN YOU", "STOP 2: THE PALLET", "STOP 3: AUCTION", "THAT PRICE TAG", "ABOUT 1/5", "OUCH.",
        "1 IN 3 RETURNS", "TOMORROW: LOW BATTERY?", "CASE CRACKED", "SO...", "WHO WANTS A SWEATER?"]

def defect(d, t, lt, kind):
    belt(d, t); rrect(d, 120, 440, 960, 1010, 40, fill=(26, 34, 64), outline=PANEL2, w=6)
    sweater(d, 470, 740, 1.15, "shock" if lt > .2 else "sad", t, 0, (1, 0), rip=seg(lt, .05, .3) if kind == 0 else 0, stain=back(seg(lt, .05, .3)) if kind == 1 else 0)
    if kind == 2:   # beach season
        circ(d, 800, 560, 74 * pop(lt, 0), fill=ACC)
        for k in range(10): a = k * .628 + t; line(d, [(800 + 92 * math.cos(a), 560 + 92 * math.sin(a)), (800 + 122 * math.cos(a), 560 + 122 * math.sin(a))], ACC, 10)
        rrect(d, 720, 760, 900, 940, 16, fill=WHITE); rrect(d, 720, 760, 900, 810, 16, fill=RED); label(d, "JULY", 810, 880, 56, DARK)
    else:
        gx, gy = (560, 800) if kind == 0 else (390, 820); u = ease(seg(lt, 0, .25)); glass(d, gx + 300 * (1 - u), gy + 200 * (1 - u), 120, t)
    s = pop(lt, .15); circ(d, 890, 480, 62 * s, fill=RED)
    if s > .5: xmark(d, 890, 480, 56, WHITE)
    sleeves(d, t)

def scene(i, d, lt, dur, t):
    if i == 0:
        u = U0 + lt / 1.25
        if u < 1.15: hook_pose(d, t, u)
        else:   # it peeks back out
            v = lt - (1.15 - U0) * 1.25; bin_back(d); y = 1010 - 210 * back(seg(v, .1, .5)); sweater(d, 385, y, .78, "sad", t, .06 * math.sin(t * 8), (1, 0), tag="$40"); bin_front(d)
            raccoon(d, 890, 1130, .8, "suspicious", t); label(d, "?", 690, 620, 140 * pop(v, .4), ACC, 8)
    elif i == 1:
        for k in range(2): rrect(d, 70, 760 + k * 330, 1010, 792 + k * 330, 8, fill=WOOD)
        rrect(d, 70, 420, 100, 1230, 6, fill=WOOD); rrect(d, 980, 420, 1010, 1230, 6, fill=WOOD)
        for k, c in enumerate(((90, 170, 220), (110, 200, 140), (240, 180, 70), (170, 130, 240))):   # folded neighbours
            x = 200 + k * 225 + (110 if k > 1 else 0) - (40 if k > 1 else 0)
            for j in range(3): rrect(d, x - 82, 700 - j * 52, x + 82, 752 - j * 52, 14, fill=mix(c, DARK, .12 * j))
        u = ease(seg(lt, .1, .6)); v = ease(seg(lt, .8, 1.25)); x = 540; y = 1250 - 250 * u + 260 * v
        sweater(d, x, 1000 + 40 * math.sin(v * 6) + 190 * v, .8, "happy" if lt < .8 else "shock", t, .9 * v, tag="$40")
        stamp(d, "MAYBE NOT", 540, 880, 92, RED, pop(lt, .8, .22))
        raccoon(d, 920, 1170, .5, "sad" if lt > .8 else "neutral", t)
    elif i == 2:    # looking up out of the gift box
        o = ease(seg(lt, .15, .55)); c = ease(seg(lt, 2.3, 2.75)); k = o * (1 - c)
        rrect(d, 120, 400, 960, 1230, 20, fill=(60, 36, 26)); rrect(d, 190, 470, 890, 1120, 12, fill=mix((30, 20, 24), (120, 190, 235), k))
        if k > .05:
            m = "happy" if lt < 1.15 else ("shock" if lt < 1.5 else "sad"); raccoon(d, 540, 940 + 40 * (1 - k), 1.7, m, t)
        for sd in (-1, 1):   # flaps
            xo = 540 + sd * 350; xi = 540 + sd * 350 * k + (0 if k < 1 else 0)
            poly(d, [(xo, 470), (xi, 440 + 30 * (1 - k)), (xi, 1150 - 30 * (1 - k)), (xo, 1120)], BOX if sd < 0 else BOX_D)
        rrect(d, 130, 1110, 950, 1225, 0, fill=BOX_D); rrect(d, 120, 400, 960, 1230, 20, outline=BOX, w=70)
        if lt > 1.5 and k > .5: label(d, "EW.", 800, 560, 120 * pop(lt, 1.5), RED, 8)
        sleeves(d, t, 40 * o)
    elif i == 3:
        s = 1 - .12 * ease(seg(lt, 1.0, dur)); pricetag(d, 540, 800, 2.5 * s * pop(lt, 0), "$40", .12 * math.sin(lt * 5), (540 - 60, 360))
        sleeves(d, t)
    elif i == 4:    # inspector leans in with a magnifier
        z = ease(seg(lt, 0, .7)); raccoon(d, 560, 900 + 60 * (1 - z), 1.2 + .7 * z, "suspicious", t)
        circ(d, 360, 900, (90 + 110 * z), fill=(200, 235, 255)); e = (90 + 110 * z) * .55
        circ(d, 360, 900, e, fill=WHITE); circ(d, 360 + 20 * math.sin(lt * 9), 900, e * .5, fill=DARK); glass(d, 360, 900, 90 + 110 * z, t); belt(d, t, 1160); sleeves(d, t)
    elif i in (5, 6, 7): defect(d, t, lt, i - 5)
    elif i in (8, 9):
        k = lt if i == 8 else lt + 2
        tilt = .0 if i == 8 else .2 * ease(seg(lt, .1, .5)); cy = 680
        a = (540 - 300 * math.cos(tilt), cy + 300 * math.sin(tilt)); b = (540 + 300 * math.cos(tilt), cy - 300 * math.sin(tilt))
        poly(d, [(540, cy), (470, 1160), (610, 1160)], (110, 118, 142)); line(d, [a, b], (170, 178, 198), 24); circ(d, 540, cy, 26, fill=ACC)
        for (x, y) in (a, b):
            rrect(d, x - 165, y + 270, x + 165, y + 296, 10, fill=(170, 178, 198)); line(d, [(x, y), (x - 145, y + 270)], (130, 138, 160), 6); line(d, [(x, y), (x + 145, y + 270)], (130, 138, 160), 6)
        n = min(9, int(k / .12)) if i == 8 else 9; coinpile(d, a[0], a[1] + 262, n); label(d, "CHECKING", a[0], a[1] + 350, 44, ACC)
        sweater(d, b[0], b[1] + 160, .55, "neutral" if i == 8 else "shock", t, 0, (-1, 0)); label(d, "YOU", b[0], b[1] + 350, 44, RED)
        if i == 8:
            for q in range(3):   # workers' clock
                pass
            circ(d, 540, 470, 64 * pop(lt, .1), fill=WHITE, outline=DARK, w=7); aa = lt * 9; line(d, [(540, 470), (540 + 44 * math.sin(aa), 470 - 44 * math.cos(aa))], DARK, 8); line(d, [(540, 470), (540 + 28 * math.sin(aa / 6), 470 - 28 * math.cos(aa / 6))], RED, 8)
        else:
            stamp(d, "NOT WORTH IT", 540, 490, 74, RED, pop(lt, .55, .22))
        raccoon(d, 560, 1200, .48, "shock" if i == 9 else "neutral", t)
    elif i == 10:
        rrect(d, 170, 1130, 910, 1160, 4, fill=WOOD); [rrect(d, 190 + k * 320, 1160, 270 + k * 320, 1215, 4, fill=WOOD) for k in range(3)]
        items = [(290, 1130, 220, 210, "TOASTER"), (540, 1130, 240, 190, "BOOTS"), (790, 1130, 220, 220, "LAMP"), (330, 918, 240, 180, "PUZZLE"), (760, 905, 220, 190, "BLENDER")]
        for k, (x, y, w, h, nm) in enumerate(items):
            u = ease(seg(lt, k * .13, k * .13 + .22)); yy = y - 620 * (1 - u)
            if u > 0: box(d, x, yy, w, h); rrect(d, x - w / 2 + 20, yy - h + 24, x + w / 2 - 20, yy - 24, 12, fill=mix(BOX, CREAM, .5)); oface(d, x, yy - h / 2 - 4, 66, ("suspicious", "sad", "neutral", "angry", "smug")[k], t + k, skin=mix(BOX, CREAM, .5)); label(d, nm, x, yy - 40, 24, DARK)
        u = ease(seg(lt, .7, .95)); sweater(d, 545, 745 - 500 * (1 - u), .72, "shock", t, 0, (math.sin(lt * 10), 0))
        w = seg(lt, 1.1, 1.7)
        for k in range(int(w * 9)): line(d, [(165, 1100 - k * 74), (915, 1070 - k * 74)], (190, 225, 250), 5)
    elif i == 11:
        rrect(d, 0, 1130, 1080, 1260, 0, fill=(40, 46, 70))
        for k in range(6): xx = (k * 220 - lt * 620) % 1320 - 120; rrect(d, xx, 1185, xx + 110, 1199, 4, fill=WHITE)
        truck(d, 470 + 26 * math.sin(lt * 3), 1110 + 4 * math.sin(lt * 26), t, 1.05)
        for k in range(3):   # bidders' paddles
            s = pop(lt, .35 + k * .22); x = 250 + k * 290
            if s > .05: line(d, [(x, 640), (x, 560)], WOOD, 16); circ(d, x, 490, 78 * s, fill=(CYAN, PINK, GREEN)[k], outline=WHITE, w=6); label(d, ("$5", "$7", "$8")[k], x, 490, 60 * s, DARK)
    elif i == 12:
        burst(d, 540, 760, 430 * ease(seg(lt, .3, .8)), mix((0, 0, 0), PINK, .6), 16, lt); sweater(d, 540, 1070, .62, "shock", t, 0, (0, -1))
    elif i == 13:
        u = ease(seg(lt, .25, 1.6)); v = 40 - 32 * u; col = mix(ACC, RED, u)
        pricetag(d, 540, 640, 2.3 - .9 * u, f"${v:.0f}", .1 * math.sin(lt * 9), (540 - 40, 350), col)
        x0, x1 = 140, 940; rrect(d, x0 - 8, 960, x1 + 8, 1050, 26, fill=DARK, outline=PANEL2, w=5); g = x0 + (x1 - x0) * (1 - .8 * u); rrect(d, x0, 968, max(g, x0 + 40), 1042, 20, fill=col)
        for k in range(1, 5): line(d, [(x0 + 160 * k, 970), (x0 + 160 * k, 1040)], DARK, 5)
        label(d, "STICKER PRICE", 940, 1095, 38, MUTED, anchor="rm"); label(d, "AUCTION", x0, 1095, 46 * pop(lt, 1.5), RED, anchor="lm")
        raccoon(d, 900, 1215, .42, "shock", t)
    elif i == 14:
        burst(d, 540, 800, 460, mix(BG_TOP, RED, .6), 14, lt); sweater(d, 540, 780, 1.5, "sad", t, .04 * math.sin(lt * 30)); label(d, "OUCH.", 540, 1150, 170 * pop(lt, 0, .2), RED, 10)
    elif i == 15:
        cols = (GREEN, GREEN, RED); xs = (250, 540, 830)
        for k, x in enumerate(xs):
            s = pop(lt, .1 + k * .18)
            if s <= .05: continue
            fall = ease(seg(lt, 1.5, 2.1)) if k == 2 else 0; ride = ease(seg(lt, 1.6, 2.4)) if k < 2 else 0
            y = 700 + 330 * fall - 40 * ride
            rrect(d, x - 125, 430, x + 125, 960, 22, fill=mix(PANEL, cols[k], .16 if lt > 1.5 else 0), outline=cols[k] if lt > 1.5 else PANEL2, w=7)
            if k < 2: sweater(d, x, y, .38 * s, "happy" if ride else "neutral", t + k, .05 * math.sin(t * 6 + k))
            else:
                if fall < .95: sweater(d, x, y, .38 * s * (1 - .4 * fall), "shock" if fall else "sad", t, 1.5 * fall)
            if k < 2 and ride > .2:
                label(d, "NEW HOME", x, 900, 38 * pop(lt, 1.9), GREEN); check(d, x, 520, 80, GREEN, ride)
        if lt > 1.3:
            s = pop(lt, 1.3); rrect(d, 700, 990, 960, 1200, 18, fill=(70, 78, 104), outline=RED, w=6); rrect(d, 680, 965, 980, 1000, 10, fill=(110, 118, 142)); label(d, "RECYCLER?", 830, 1060, 36 * s, WHITE); label(d, "LANDFILL?", 830, 1125, 36 * s, WHITE)
        if lt > 2.3: label(d, "1 IN 3", 830, 800, 74 * pop(lt, 2.3), RED, 7)
        raccoon(d, 300, 1170, .6, "sad" if lt > 1.5 else "neutral", t)
    elif i == 16:
        y = 720 + 14 * math.sin(lt * 5); circ(d, 540, y, 210, fill=WHITE, outline=DARK, w=9)
        for k in range(3): a = -1.57 + k * 2.094; arc(d, 540 + 215 * math.cos(a), y + 215 * math.sin(a), 130, math.degrees(a) + 120, math.degrees(a) + 240, (CYAN, RED, GREEN)[k], 18)
        oface(d, 540, y, 190, "sad", t, (0, 1))
        rrect(d, 380, 1040, 700, 1090, 24, fill=PANEL2, outline=CYAN, w=6)   # wireless charging dock
        for k in range(3): q = (lt * 1.2 + k / 3) % 1; arc(d, 540, 1090, 60 + 90 * q, 215, 325, mix(CYAN, BG_TOP, q), 10)
        rrect(d, 800, 470, 960, 550, 14, outline=WHITE, w=8); rrect(d, 962, 494, 978, 526, 4, fill=WHITE); w = .12 + .5 * ease(seg(lt, 1.0, 2.2)); rrect(d, 812, 482, 812 + 136 * w, 538, 8, fill=RED if w < .3 else GREEN)
        raccoon(d, 900, 1180, .6, "shock", t, glass=True)
    elif i == 17: cracked(d, lt, t)
    elif i == 18: bin_back(d); sweater(d, 385, 1010 - 230 * pop(lt, 0, .35), .78, "happy", t, .05 * math.sin(t * 9), tag="$8", wave=1); bin_front(d); raccoon(d, 890, 1130, .8, "neutral", t)
    elif i == 19:
        if lt < .62:
            q = ease(seg(lt, 0, .55)); bin_back(d); x1, y1 = flight(U0); sweater(d, 385 + (1050 - 385) * q, 780 - 160 * math.sin(q * 3.14), .78, "happy", t, 2.2 * q, tag="$40"); bin_front(d); raccoon(d, 890, 1130, .8, "shock", t)
        else:
            q = ease(seg(lt, .62, dur - .04)); hook_pose(d, 0.5 if lt > dur - .3 else t, -.35 + (U0 + .35) * q)

cam = None
def slam():
    return R.sweep(150, 45, .3, .1) + np.pad(R.noise(.06, .015) * .4, (0, int(.3 * SR) - int(.06 * SR)))
def engine():
    n = int(1.3 * SR); tt = np.arange(n) / SR; return (R.onepole(np.random.default_rng(2).uniform(-1, 1, n), .03) * 2 + np.sin(2 * np.pi * 62 * tt) * .4) * np.minimum(1, tt / .15) * np.minimum(1, (1.3 - tt) / .4)
EV = {0: [(0, "whoosh"), (.95, "thud"), (1.35, "boink")], 1: [(.1, "pop"), (.8, "buzz")], 2: [(.15, "click"), (1.5, "down"), (2.6, "slam")], 3: [(.3, "pop")], 4: [(0, "whoosh")],
      5: [(.05, "zap")], 6: [(.05, "clunk")], 7: [(0, "ding")], 8: [(.12 * k, "tick") for k in range(1, 10)], 9: [(.3, "clunk"), (1.38, "thud")], 10: [(.22 + k * .13, "clunk") for k in range(5)],
      11: [(0, "engine"), (.35, "pop"), (.57, "pop"), (.79, "pop")], 12: [(0, "riser")], 13: [(.2 + k * .17, "tick") for k in range(8)] + [(2.36, "boom")], 14: [(0, "thud")],
      15: [(.1, "pop"), (.28, "pop"), (.46, "pop"), (1.9, "down")], 16: [(0, "whoosh")], 17: [(.1, "jingle")], 18: [(0, "boink")], 19: [(.62, "whoosh")]}
K.setup(HEAD, scene, ("WHERE DO RETURNED GIFTS", "REALLY GO?"), EV, flash={14}, punch={1: .08, 5: .1, 6: .1, 7: .1, 9: .08, 12: .08, 14: .14, 17: .1},
        shake=[(0, .95, .3), (2, 2.6, .25), (9, .55, .25), (14, 0, .4)], extra={1: [.8], 2: [1.15, 1.5], 3: [1.0], 8: [.7], 10: [.75, 1.2], 11: [.8], 13: [.9, 1.6], 15: [1.5, 2.3], 16: [1.2]},
        badge=("PRICE TAG", 3, 12, 1060, 700), sfx={"slam": slam, "engine": engine}, gain={"slam": .5, "engine": .3})
if __name__ == "__main__": K.main()
