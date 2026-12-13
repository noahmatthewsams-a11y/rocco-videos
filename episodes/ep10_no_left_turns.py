"""Episode 10 - POV: You're a package. Why do UPS trucks almost never turn left?  Built from ep08_photo_unlock.py.
Reuses rocco_engine (background, captions, camera, encoding, audio mixer) and replaces the scenes,
props and sound cues.  The van is an original generic delivery van in channel colors (no company
logo, livery or trade dress).  Run: python3 episodes/ep10_no_left_turns.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE, MUTED, DARK, PANEL, PANEL2, BG_TOP, GOLD)

VAN = (122, 84, 214); VAN_D = (84, 54, 160); ROAD = (18, 24, 48); BLOCK = (48, 34, 92); BLOCK2 = (62, 46, 112)
CARD = (196, 146, 92); CARD_D = (150, 104, 60)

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
            if mood == "suspicious": rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * .15, 6 * s, fill=(22, 30, 52))
            if mood == "angry": line(d, [(cx + sd * ex - sd * 46 * s, ey - 54 * s), (cx + sd * ex + sd * 34 * s, ey - 30 * s)], RED, 12 * s)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "angry": arc(d, cx, my + 28 * s, 46 * s, 200, 340, RED, 10 * s)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], CYAN, 9 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

def rot(pts, cx, cy, a):
    c, s_ = math.cos(a), math.sin(a)
    return [(P(cx + x * c - y * s_), P(cy + x * s_ + y * c)) for x, y in pts]

def poly(d, pts, cx, cy, a, fill):
    d.polygon(rot(pts, cx, cy, a), fill=fill)

def van_top(d, cx, cy, a, s=1., mood="neutral", t=0., blink=False):
    """Top-down van, nose pointing along angle a (radians; 0 = right, -pi/2 = up)."""
    L, Wd = 92 * s, 52 * s
    poly(d, [(-L + 10, -Wd + 12), (L + 10, -Wd + 12), (L + 10, Wd + 12), (-L + 10, Wd + 12)], cx, cy, a, (6, 8, 18))
    poly(d, [(-L, -Wd), (L - 14 * s, -Wd), (L, -Wd + 14 * s), (L, Wd - 14 * s), (L - 14 * s, Wd), (-L, Wd)], cx, cy, a, VAN)
    poly(d, [(-L + 10 * s, -Wd + 10 * s), (L * .35, -Wd + 10 * s), (L * .35, Wd - 10 * s), (-L + 10 * s, Wd - 10 * s)], cx, cy, a, VAN_D)
    poly(d, [(-L + 10 * s, -6 * s), (L * .35, -6 * s), (L * .35, 6 * s), (-L + 10 * s, 6 * s)], cx, cy, a, CYAN)  # roof stripe
    poly(d, [(L * .48, -Wd + 8 * s), (L * .78, -Wd + 8 * s), (L * .78, Wd - 8 * s), (L * .48, Wd - 8 * s)], cx, cy, a, (120, 220, 255))
    # face on the windshield/hood (eyes look forward)
    fx, fy = cx + L * .63 * math.cos(a), cy + L * .63 * math.sin(a)
    for sd in (-1, 1):
        ex = fx + sd * 20 * s * -math.sin(a); ey = fy + sd * 20 * s * math.cos(a)
        if mood == "happy":
            circ(d, ex, ey, 10 * s, fill=GREEN)
        else:
            r = (13 if mood == "shock" else 11) * s
            circ(d, ex, ey, r, fill=WHITE)
            circ(d, ex + 4 * s * math.cos(a), ey + 4 * s * math.sin(a), r * .5, fill=DARK)
    if blink:  # left turn signal (front-left and rear-left corners)
        for lx in (L - 6 * s, -L + 6 * s):
            ly = -Wd + 4 * s
            pts = rot([(lx, ly)], cx, cy, a)[0]
            circ(d, pts[0] / S, pts[1] / S, 11 * s, fill=(255, 170, 40))

def van_side(d, cx, cy, s=1., mood="neutral", t=0., look=(1, 0), shake=0.):
    """Side view facing right: boxy delivery van with the channel's machine face on the cab."""
    jx = shake * math.sin(t * 70) * 4; jy = shake * math.cos(t * 83) * 3
    x, y = cx + jx, cy + jy
    rrect(d, x - 300 * s + 14, y - 190 * s + 18, x + 300 * s + 14, y + 120 * s + 18, 30 * s, fill=(6, 8, 18))
    rrect(d, x - 300 * s, y - 190 * s, x + 130 * s, y + 120 * s, 26 * s, fill=VAN)              # cargo box
    rrect(d, x - 270 * s, y - 40 * s, x + 100 * s, y - 16 * s, 8 * s, fill=CYAN)                # stripe
    rrect(d, x + 110 * s, y - 120 * s, x + 300 * s, y + 120 * s, 40 * s, fill=VAN_D)            # cab
    rrect(d, x + 150 * s, y - 95 * s, x + 285 * s, y + 25 * s, 26 * s, fill=DARK, outline=(120, 220, 255), w=5 * s)
    pface(d, x + 218 * s, y - 32 * s, .55 * s, mood, t, look)
    for wx in (-190, 190):
        circ(d, x + wx * s, y + 120 * s, 58 * s, fill=(14, 16, 26))
        circ(d, x + wx * s, y + 120 * s, 26 * s, fill=MUTED)
        a = t * (0 if shake else 9)
        line(d, [(x + wx * s - 20 * s * math.cos(a), y + 120 * s - 20 * s * math.sin(a)), (x + wx * s + 20 * s * math.cos(a), y + 120 * s + 20 * s * math.sin(a))], DARK, 6 * s)
    rrect(d, x - 316 * s, y + 70 * s, x - 296 * s, y + 92 * s, 4 * s, fill=(90, 90, 100))         # exhaust pipe

def puff(d, x, y, k, lt):
    for j in range(4):
        a = (lt * 1.6 + j * .25 + k) % 1
        circ(d, x - 30 - a * 160, y - a * 120, 16 + 46 * a, fill=mix((120, 124, 140), BG_TOP, a))

def map_bg(d, t, glow=0.):
    """Top-down city grid: verticals at x 330/790, horizontals at y 600/1060."""
    rrect(d, 30, 400, 1050, 1250, 40, fill=BLOCK)
    for bx0, by0, bx1, by1 in [(30, 400, 265, 535), (395, 400, 725, 535), (855, 400, 1050, 535), (30, 665, 265, 995), (395, 665, 725, 995),
                               (855, 665, 1050, 995), (30, 1125, 265, 1250), (395, 1125, 725, 1250), (855, 1125, 1050, 1250)]:
        rrect(d, bx0 + 14, by0 + 14, bx1 - 14, by1 - 14, 16, fill=BLOCK2)
        random.seed(bx0 * 7 + by0)
        for k in range(5):
            wx = random.uniform(bx0 + 30, max(bx0 + 31, bx1 - 30)); wy = random.uniform(by0 + 30, max(by0 + 31, by1 - 30))
            on = .5 + .5 * math.sin(t * 2 + k + bx0)
            circ(d, wx, wy, 7, fill=mix(BLOCK2, CYAN, .3 + .4 * on))
    for x in (330, 790): d.rectangle([P(x - 65), P(400), P(x + 65), P(1250)], fill=ROAD)
    for y in (600, 1060): d.rectangle([P(30), P(y - 65), P(1050), P(y + 65)], fill=ROAD)
    for x in (330, 790):
        for y in range(410, 1250, 60):
            if not any(abs(y + 15 - yy) < 80 for yy in (600, 1060)): line(d, [(x, y), (x, y + 30)], ACC, 5)
    for y in (600, 1060):
        for x in range(40, 1050, 60):
            if not any(abs(x + 15 - xx) < 80 for xx in (330, 790)): line(d, [(x, y), (x + 30, y)], ACC, 5)

# van path for "the long way round": north on x=360 (right lane), 3 rights around the middle block, then west
LANE = 32
PATH = [(330 + LANE, 1240), (330 + LANE, 600 - LANE), (790 + LANE, 600 - LANE), (790 + LANE, 1060 + LANE), (40, 1060 + LANE)]
# tweak: proper right-hand traffic lanes around the block
PATH = [(362, 1240), (362, 568), (822, 568), (822, 1092), (60, 1092)]
def path_pt(u):
    segs = list(zip(PATH[:-1], PATH[1:])); lens = [math.dist(a, b) for a, b in segs]; tot = sum(lens); dist = u * tot
    for (a, b), ln in zip(segs, lens):
        if dist <= ln:
            k = dist / ln; return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, math.atan2(b[1] - a[1], b[0] - a[0])
        dist -= ln
    a, b = segs[-1]; return b[0], b[1], math.atan2(b[1] - a[1], b[0] - a[0])

def trail(d, u, col=CYAN, w=10):
    pts = [path_pt(k / 120 * u)[:2] for k in range(121)]
    line(d, pts, col, w)

def left_arrow(d, cx, cy, s, col=RED, prog=1.):
    """Curved 'turn left' arrow: up then bending left."""
    pts = []
    for k in range(int(30 * prog) + 1):
        a = math.radians(0 + 90 * k / 30)
        pts.append((cx + 120 * s - 120 * s * math.cos(a) + 0, cy - 120 * s * math.sin(a)))
    pts = [(cx, cy + 120 * s)] + [(x - 0, y) for x, y in pts]
    # build: vertical stem up from (cx, cy+120s) to (cx, cy), then arc to (cx-120s, cy-120s)
    stem = [(cx, cy + 120 * s), (cx, cy)]
    arcp = [(cx - 120 * s + 120 * s * math.cos(math.radians(90 * k / 30)), cy - 120 * s * math.sin(math.radians(90 * k / 30))) for k in range(31)]
    arcp = [(cx - 120 * s + 120 * s * math.cos(math.radians(90 * k / 30) * 1.0), cy - 120 * s * math.sin(math.radians(90 * k / 30))) for k in range(31)]
    full = stem + arcp
    n = max(2, int(len(full) * prog))
    line(d, full[:n], (10, 10, 20), 44 * s)
    line(d, full[:n], col, 30 * s)
    if prog > .95: arrowhead(d, cx - 132 * s, cy - 120 * s, math.pi, 60 * s, col)

def right_arrow(d, cx, cy, s, col=GREEN, prog=1.):
    full = [(cx, cy + 120 * s), (cx, cy)] + [(cx + 120 * s - 120 * s * math.cos(math.radians(90 * k / 30)), cy - 120 * s * math.sin(math.radians(90 * k / 30))) for k in range(31)]
    n = max(2, int(len(full) * prog))
    line(d, full[:n], (10, 10, 20), 44 * s)
    line(d, full[:n], col, 30 * s)
    if prog > .95: arrowhead(d, cx + 132 * s, cy - 120 * s, 0, 60 * s, col)

def xcross(d, cx, cy, r, sc, col=RED):
    if sc <= .02: return
    r *= sc
    for sd in (-1, 1): line(d, [(cx - r, cy - sd * r), (cx + r, cy + sd * r)], (10, 10, 20), 40)
    for sd in (-1, 1): line(d, [(cx - r, cy - sd * r), (cx + r, cy + sd * r)], col, 26)

def package(d, cx, cy, s, mood="neutral", t=0., look=(0, 0)):
    rrect(d, cx - 150 * s + 12, cy - 120 * s + 16, cx + 150 * s + 12, cy + 120 * s + 16, 14 * s, fill=(6, 8, 18))
    rrect(d, cx - 150 * s, cy - 120 * s, cx + 150 * s, cy + 120 * s, 14 * s, fill=CARD)
    rrect(d, cx - 22 * s, cy - 120 * s, cx + 22 * s, cy + 120 * s, 4 * s, fill=(222, 196, 140))   # tape
    rrect(d, cx + 40 * s, cy + 50 * s, cx + 130 * s, cy + 100 * s, 6 * s, fill=WHITE)            # label
    for k in range(3): line(d, [(cx + 50 * s, cy + 62 * s + k * 13 * s), (cx + 120 * s - k * 18 * s, cy + 62 * s + k * 13 * s)], MUTED, 3 * s)
    pface(d, cx - 10 * s, cy - 10 * s, .62 * s, mood, t, look)

def flaps(d, lt):
    """First-person frame: you're looking out of an open cardboard box."""
    wob = 6 * math.sin(lt * 5)
    d.polygon([(0, 0), (P(W), 0), (P(W - 90), P(150 + wob)), (P(90), P(150 - wob))], fill=CARD_D)
    d.polygon([(0, P(H)), (P(W), P(H)), (P(W - 90), P(H - 300)), (P(90), P(H - 300))], fill=CARD_D)
    d.polygon([(0, 0), (P(90), P(150 - wob)), (P(90), P(H - 300)), (0, P(H))], fill=CARD)
    d.polygon([(P(W), 0), (P(W - 90), P(150 + wob)), (P(W - 90), P(H - 300)), (P(W), P(H))], fill=CARD)

def windshield(d, lt, speed=1.):
    """View out the van windshield: road rushing toward you."""
    rrect(d, 120, 420, 960, 1000, 60, fill=(40, 60, 120))
    d.polygon([(P(470), P(560)), (P(610), P(560)), (P(940), P(1000)), (P(140), P(1000))], fill=ROAD)
    for k in range(6):
        u = ((lt * speed * 1.2 + k / 6) % 1) ** 2
        y0 = 560 + 440 * u; y1 = y0 + 10 + 50 * u; w_ = 3 + 12 * u
        line(d, [(540, y0), (540, min(1000, y1))], ACC, w_)
    for k in range(5):  # buildings whizzing by
        u = ((lt * speed * .9 + k / 5) % 1)
        xl = 470 - 360 * u ** 1.6; xr = 610 + 360 * u ** 1.6; hh = 40 + 220 * u
        rrect(d, xl - 40 - 60 * u, 560 - hh, xl, 560 + 20 * u, 6, fill=mix((40, 60, 120), BLOCK2, .4 + .6 * u))
        rrect(d, xr, 560 - hh, xr + 40 + 60 * u, 560 + 20 * u, 6, fill=mix((40, 60, 120), BLOCK2, .4 + .6 * u))
    rrect(d, 100, 980, 980, 1080, 30, fill=(28, 30, 48))     # dashboard
    circ(d, 300, 1060, 120, outline=(70, 74, 96), w=22)       # steering wheel
    line(d, [(190, 1060), (410, 1060)], (70, 74, 96), 18)

def bulbs(d, cx, cy, t, n=9, dead=-1, sc=1.):
    pts = [(cx - 380 * sc + k * 95 * sc, cy + 40 * sc * math.sin(k * .9)) for k in range(n)]
    line(d, pts, (40, 120, 60), 8 * sc)
    cols = [RED, GREEN, ACC, CYAN, PINK]
    for k, (x, y) in enumerate(pts):
        col = cols[k % 5]
        on = k != dead
        tw = .75 + .25 * math.sin(t * 6 + k * 1.7)
        if on: circ(d, x, y + 40 * sc, 34 * sc * tw, fill=mix(BG_TOP, col, .35))
        rrect(d, x - 9 * sc, y + 4 * sc, x + 9 * sc, y + 22 * sc, 3 * sc, fill=(60, 120, 70))
        d.ellipse([P(x - 16 * sc), P(y + 18 * sc), P(x + 16 * sc), P(y + 66 * sc)], fill=col if on else (70, 70, 80))

def gauge(d, cx, cy, r, val, lab, col):
    arc(d, cx, cy, r, 180, 360, PANEL2, 22)
    arc(d, cx, cy, r, 180, 180 + 180 * max(.01, val), col, 22)
    a = math.radians(180 + 180 * val)
    line(d, [(cx, cy), (cx + (r - 30) * math.cos(a), cy + (r - 30) * math.sin(a))], WHITE, 10)
    circ(d, cx, cy, 16, fill=WHITE)
    label(d, "E", cx - r + 6, cy + 40, 40, RED); label(d, "F", cx + r - 6, cy + 40, 40, GREEN)
    label(d, lab, cx, cy + 70, 40, MUTED)

def clock(d, cx, cy, r, lt):
    circ(d, cx, cy, r, fill=WHITE, outline=DARK, w=8)
    for k in range(12):
        a = k * math.pi / 6; line(d, [(cx + (r - 18) * math.cos(a), cy + (r - 18) * math.sin(a)), (cx + (r - 6) * math.cos(a), cy + (r - 6) * math.sin(a))], DARK, 5)
    a = -math.pi / 2 + int(lt * 4) * math.pi / 15
    line(d, [(cx, cy), (cx + (r - 24) * math.cos(a), cy + (r - 24) * math.sin(a))], RED, 8)
    line(d, [(cx, cy), (cx, cy - r * .45)], DARK, 10)

def bar(d, x, y, w, val, lab, col, arrow):
    label(d, lab, x, y - 50, 46, WHITE, 5, anchor="lm")
    rrect(d, x, y, x + w, y + 60, 30, fill=DARK, outline=PANEL2, w=4)
    rrect(d, x + 6, y + 6, x + 6 + (w - 12) * max(.05, val), y + 54, 24, fill=col)
    arrowhead(d, x + w + 60, y + 30, -math.pi / 2 if arrow > 0 else math.pi / 2, 34, col)

def car(d, x, y, col, a=math.pi / 2, s=1.):
    L, Wd = 52 * s, 30 * s
    poly(d, [(-L, -Wd), (L, -Wd), (L, Wd), (-L, Wd)], x, y, a, col)
    poly(d, [(L * .2, -Wd + 6), (L * .6, -Wd + 6), (L * .6, Wd - 6), (L * .2, Wd - 6)], x, y, a, (150, 220, 255))

def coins_burst(d, cx, cy, lt):
    random.seed(4)
    for k in range(14):
        a = random.uniform(-math.pi, 0); sp = random.uniform(300, 620)
        u = lt
        x = cx + math.cos(a) * sp * u; y = cy + math.sin(a) * sp * u + 900 * u * u
        R.coin(d, x, y, 34, GOLD, None, sx=abs(math.cos(lt * 9 + k)))

# ---------------- scenes ----------------
HEAD = ["WHY NO LEFT TURNS?", "THE LONG WAY ROUND", "POV: YOU'RE A PACKAGE", "LEFT TURNS?", "MOSTLY AVOIDED",
        "THE ROUTE SOFTWARE", "WHY?", "WAITING FOR A GAP", "ENGINE RUNNING", "GOING NOWHERE", "CUTTING ACROSS",
        "FEWER THAN 1 IN 10", "THE PAYOFF", "TURN RIGHT", "CHA-CHING!", "TOMORROW", "CASE CRACKED", "SO...", "WHICH WAY NOW?"]

V0X, V0Y = 362, 1150     # frame-0 van position (heading north, starting to turn left)
RX, RY = 900, 1110

def hook_pose(d, t, xs=0., vy=V0Y, mood="suspicious", rmood="neutral", vang=None):
    map_bg(d, t)
    a = -math.pi / 2 - (.18 if vang is None else vang)
    left_arrow(d, 362, 840, 1.15, RED, 1.)
    label(d, "LEFT?", 140, 760, 60, RED, 6)
    van_top(d, V0X, vy, a, 1.25, mood, t, blink=True)
    xcross(d, 270, 760, 120, xs)
    raccoon(d, RX, RY, .62, rmood, t, glass=True)

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'WHY DO UPS TRUCKS', 'NEVER TURN LEFT?'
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

def scene(i, d, lt, dur, t):
    if i == 0:
        xs = back(seg(lt, .5, .8))
        hook_pose(d, t, xs, vy=V0Y - 8 * lt, mood="suspicious" if lt < .5 else "shock",
                  rmood="neutral" if lt < .5 else "shock", vang=.18 + .1 * math.sin(lt * 3))
        if lt > 1.6:  # second beat: Rocco's magnifier tag
            s = back(seg(lt, 1.6, 1.9))
            rrect(d, 600 - 170 * s, 470 - 46 * s, 600 + 170 * s, 470 + 46 * s, 23, fill=(30, 6, 14), outline=RED, w=8)
            label(d, "NOPE.", 600, 470, 64 * s, RED)
    elif i == 1:
        map_bg(d, t)
        u = ease(seg(lt, 0, dur - .1))
        trail(d, u, CYAN, 12)
        x, y, a = path_pt(u)
        for k, (cx, cy) in enumerate([(362, 568), (822, 568), (822, 1092)]):
            if u > (k + 1) * .25 - .02:
                s = back(seg(u, (k + 1) * .25 - .02, (k + 1) * .25 + .1))
                circ(d, cx, cy, 44 * s, fill=GREEN, outline=DARK, w=5)
                label(d, f"R{k + 1}", cx, cy, 40 * s, DARK)
        van_top(d, x, y, a, 1.0, "happy", t)
        speedlines(d, x - 60 * math.cos(a), y - 60 * math.sin(a), 70, a + math.pi, WHITE, 3, 90)
    elif i == 2:
        windshield(d, lt)
        raccoon(d, 790, 960, .62, "neutral" if lt < 2.3 else "happy", t, glass=lt >= 2.3)
        flaps(d, lt)
        s = back(seg(lt, .1, .45))
        package(d, 470, 1150 + 8 * math.sin(lt * 11), 1.0 * s, "suspicious" if lt < 2.3 else "shock", t, (math.sin(lt * 3), -1))
        label(d, "YOU", 540, 1300, 44 * s, ACC, 5) if False else None
        if lt > 2.3:  # whisper bubble
            s2 = back(seg(lt, 2.3, 2.55))
            rrect(d, 600 - 140 * s2, 760 - 50 * s2, 600 + 140 * s2, 760 + 50 * s2, 30, fill=WHITE)
            label(d, "SHHH...", 600, 760, 52 * s2, DARK)
    elif i in (3, 4):
        burst(d, 540, 780, 420, mix((0, 0, 0), RED, .45), 14, lt + (1 if i == 4 else 0))
        s = back(seg(lt, 0, .3)) if i == 3 else 1
        left_arrow(d, 600, 830, 1.9 * s, RED if i == 4 else WHITE, ease(seg(lt, 0, .35)) if i == 3 else 1)
        if i == 3:
            for k in range(3):
                label(d, "?", 200 + k * 340, 520 + 30 * math.sin(lt * 9 + k), 100 * back(seg(lt, .1 + k * .12, .4 + k * .12)), ACC, 6)
        else:
            xcross(d, 480, 740, 200, back(seg(lt, .0, .2)))
            stamp(d, "AVOIDED", 540, 1100, 96, RED, back(seg(lt, .95, 1.15)))
            raccoon(d, 900, 1120, .5, "happy" if lt > .95 else "neutral", t)
    elif i == 5:
        rrect(d, 120, 440, 960, 1180, 50, fill=(20, 22, 36), outline=PANEL2, w=10)
        rrect(d, 160, 480, 920, 1140, 30, fill=ROAD)
        for x in (330, 690):
            d.rectangle([P(x - 8), P(480), P(x + 8), P(1140)], fill=PANEL)
        for y in (700, 960):
            d.rectangle([P(160), P(y - 8), P(920), P(y + 8)], fill=PANEL)
        # route: tries a left at (330, 960), gets X'ed, re-routes around (330,700)->(690,700)->(690,960)->west
        p1 = ease(seg(lt, 0, .45))
        line(d, [(330, 1140), (330, 1140 - 180 * p1)], CYAN, 14)
        if lt > .45:
            p2 = ease(seg(lt, .45, .7))
            line(d, [(330, 960), (330 - 170 * p2, 960)], RED, 14)
            xcross(d, 250, 960, 50, back(seg(lt, .62, .8)))
        if lt > .8:
            pts = [(330, 960), (330, 700), (690, 700), (690, 960), (160, 960)]
            segs = list(zip(pts[:-1], pts[1:])); lens = [math.dist(a, b) for a, b in segs]; tot = sum(lens)
            dist = ease(seg(lt, .8, 1.6)) * tot; drawn = [pts[0]]
            for (a, b), ln in zip(segs, lens):
                if dist >= ln: drawn.append(b); dist -= ln
                else: drawn.append((a[0] + (b[0] - a[0]) * dist / ln, a[1] + (b[1] - a[1]) * dist / ln)); break
            line(d, drawn, GREEN, 14)
            circ(d, drawn[-1][0], drawn[-1][1], 18, fill=WHITE)
        raccoon(d, 880, 1180, .55, "shock" if .62 < lt < 1.0 else "neutral", t, glass=True)
    elif i == 6:
        burst(d, 540, 820, 380 * back(seg(lt, 0, .3)), mix((0, 0, 0), ACC, .45), 14, lt)
        raccoon(d, 540, 900, 1.25, "shock", t)
        label(d, "?", 540 + 300, 560, 160 * back(seg(lt, .05, .3)), ACC, 8)
    elif i == 7:
        map_bg(d, t)
        # oncoming cars streaming south in the left half of the vertical street at x=330
        cols = [RED, GREEN, ACC, PINK, CYAN]
        for k in range(6):
            yy = 380 + ((lt * 640 + k * 190) % 1100)
            if not 440 < yy < 1230: continue
            car(d, 288, yy, cols[k % 5], math.pi / 2, .85)
        van_top(d, 368, 1140, -math.pi / 2, 1.0, "suspicious", t, blink=(lt * 3) % 1 < .5)
        label(d, "GAP?", 160, 880, 70 * back(seg(lt, .4, .7)) * (1 + .05 * math.sin(lt * 10)), ACC, 6)
        raccoon(d, RX, RY, .6, "neutral", t, glass=True)
    elif i in (8, 9):
        van_side(d, 500, 830, .95, "angry" if i == 9 else "suspicious", t, shake=1.)
        puff(d, 500 - 300 * .95, 830 + 80 * .95, 0, lt)
        if i == 8:
            s = back(seg(lt, .1, .4))
            gauge(d, 820, 560, 140 * s if s > .1 else 1, .55, "FUEL", ACC) if s > .1 else None
        else:
            gauge(d, 820, 560, 140, .55 - .4 * ease(seg(lt, 0, 1.1)), "FUEL", RED)
            clock(d, 240, 520, 110, lt)
            label(d, "0 MPH", 540, 1150, 90 * back(seg(lt, .75, 1.0)), RED, 7)
    elif i == 10:
        map_bg(d, t)
        for k in range(4):
            yy = 380 + ((lt * 520 + k * 270) % 1100)
            if not 440 < yy < 1230: continue
            car(d, 288, yy, (RED, GREEN, PINK, CYAN)[k], math.pi / 2, .85)
        p = ease(seg(lt, .1, .9))
        # the dashed left path cutting across oncoming lane
        pts = [(362 - 220 * (1 - math.cos(a)) + 0, 1060 - 220 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 20)]
        pts = [(362 - (362 - 60) * (1 - math.cos(a)), 1100 - 40 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 20)]
        n = max(2, int(len(pts) * p))
        for k in range(0, n - 1, 2): line(d, [pts[k], pts[k + 1]], RED, 12)
        van_top(d, 368, 1160, -math.pi / 2, 1.0, "shock", t, blink=True)
        s = back(seg(lt, .7, 1.0)) * (1 + .06 * math.sin(lt * 14))
        if s > .02:
            d.polygon([(P(560), P(760 - 150 * s)), (P(560 - 160 * s), P(760 + 120 * s)), (P(560 + 160 * s), P(760 + 120 * s))], fill=ACC, outline=DARK)
            label(d, "!", 560, 790, 150 * s, DARK)
        label(d, "RISKIER", 560, 980, 80 * back(seg(lt, 1.0, 1.3)), RED, 7)
        raccoon(d, RX, RY, .6, "shock", t)
    elif i == 11:
        step = 1.3 / 10
        for k in range(10):
            r_, c_ = divmod(k, 5); x = 170 + c_ * 185; y = 600 + r_ * 330
            p = seg(lt, k * step, k * step + .18)
            if p <= 0: continue
            if k == 7: left_arrow(d, x + 30, y + 20, .55 * back(p), RED)
            else: right_arrow(d, x - 30, y + 20, .55 * back(p), GREEN)
        if lt > 1.45:
            s = back(seg(lt, 1.45, 1.75))
            rrect(d, 540 - 300 * s, 1170 - 60 * s, 540 + 300 * s, 1170 + 60 * s, 30, fill=(30, 6, 14), outline=RED, w=8)
            label(d, "ONLY 1 IS LEFT", 540, 1170, 64 * s, WHITE)
    elif i == 12:
        u = ease(seg(lt, .1, 1.9))
        for k, (lab, v0, v1, col, ar) in enumerate([("WAITING", .8, .25, GREEN, -1), ("FUEL", .8, .45, GREEN, -1), ("DELIVERIES", .4, .9, ACC, 1)]):
            s = back(seg(lt, k * .2, k * .2 + .3))
            if s > .05: bar(d, 140, 560 + k * 220, 720 * min(1, s), v0 + (v1 - v0) * u, lab, col, ar)
        raccoon(d, 880, 1180, .5, "happy", t, glass=True)
    elif i == 13:
        map_bg(d, t)
        u = ease(seg(lt, 0, dur))
        a = -math.pi / 2 + (math.pi / 2) * u
        x = 362 + 260 * (1 - math.cos(u * math.pi / 2)) * 0 + 200 * math.sin(u * math.pi / 2) * .0
        x, y = 362 + 230 * (1 - math.cos(u * math.pi / 2)), 1092 - 230 * math.sin(u * math.pi / 2) + 230 * 0
        right_arrow(d, 362, 960, 1.0, GREEN, 1.)
        if u < .3: vx, vy, a = 362, 1080 - 120 * u / .3, -math.pi / 2
        else:
            q = (u - .3) / .7 * math.pi / 2
            vx, vy, a = 482 - 120 * math.cos(q), 960 - 120 * math.sin(q), -math.pi / 2 + q
        van_top(d, vx, vy, a, .95, "happy", t)
        raccoon(d, RX, RY, .62, "happy", t)
    elif i == 14:
        burst(d, 540, 800, 430, mix((0, 0, 0), ACC, .5), 16, lt)
        van_side(d, 540, 900, .8, "happy", t)
        coins_burst(d, 540, 760, min(1., lt / .9))
        label(d, "CHA-CHING!", 540, 520, 120 * back(seg(lt, .05, .3)) * (1 + .05 * math.sin(lt * 18)), ACC, 9)
    elif i == 15:
        bulbs(d, 540, 640, t, 9, dead=-1 if lt < 1.3 else 4, sc=1.0)
        s = back(seg(lt, .1, .4))
        rrect(d, 540 - 320 * s, 900 - 60 * s, 540 + 320 * s, 900 + 60 * s, 30, fill=(20, 40, 30), outline=GREEN, w=6)
        label(d, "CHRISTMAS LIGHTS", 540, 900, 60 * s, WHITE)
        if lt > 1.3: label(d, "?", 540 - 380 + 4 * 95, 560, 110 * back(seg(lt, 1.3, 1.6)), WHITE, 6)
        raccoon(d, 830, 1130, .62, "shock" if lt > 1.3 else "happy", t, glass=True)
    elif i == 16:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i in (17, 18):
        # loop: van drives back up into its frame-0 pose
        tot = R.BOUNDS[18][1] - R.BOUNDS[17][0]
        g = (R.BOUNDS[i][0] - R.BOUNDS[17][0]) / FPS + lt
        u = ease(min(1., g / (tot / FPS - .2)))
        vy = 1215 + (V0Y - 1215) * u
        map_bg(d, t)
        left_arrow(d, 362, 840, 1.15, RED, 1.)
        label(d, "LEFT?", 140, 760, 60, RED, 6)
        van_top(d, V0X, vy, -math.pi / 2 - .18 * u, 1.25, "suspicious", t, blink=True)
        raccoon(d, RX, RY, .62, "neutral", t, glass=True)

FLASH = {1, 4, 6, 14, 16}
PUNCH = {0: .08, 1: .06, 2: .05, 3: .1, 4: .08, 5: .05, 6: .1, 7: .05, 8: .08, 9: .06, 10: .06, 11: .05, 12: .05, 13: .08, 14: .12, 15: .06, 16: .1}
SHAKE = [(0, .5, .35), (4, .95, .35), (8, 0, .3), (14, .05, .4)]

def badge(d, cx, cy, sc, unlock=0., txt="SECRET RULE"):
    if sc <= .02: return
    rrect(d, cx - 185 * sc, cy - 44 * sc, cx + 185 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 133 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, txt, cx + 28 * sc, cy, 36 * sc if len(txt) < 12 else 32 * sc, WHITE)

BX, BY = 270, 365

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 3 <= i <= 12: badge(d, BX, BY, .85 + .04 * math.sin(t * 6))
    if i == 2 and lt > 2.3:
        s = back(seg(lt, 2.3, 2.6)); u = ease(seg(lt, dur - .45, dur))
        badge(d, 540 + (BX - 540) * u, 560 + (BY - 560) * u, (1.7 * s) * (1 - u) + .85 * u)
    if i == 13:
        u = ease(seg(lt, 0, .4))
        badge(d, BX + (540 - BX) * u, BY + (560 - BY) * u, .85 + .9 * u, unlock=ease(seg(lt, .35, .6)),
              txt="SECRET RULE" if lt < .45 else "TURN RIGHT")
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 18: z = 1 + PUNCH[0] * ease(seg(lt, dur - .45, dur - 1 / FPS))  # end on frame 0's framing for the loop
    if i == 4 and lt > .95: z += .08 * math.exp(-(lt - .95) * 9)
    if i == 11:
        step = 1.3 / 10; k = int(lt / step)
        if 0 <= k < 10: z += .02 * math.exp(-(lt - k * step) * 14)
        if lt > 1.45: z += .07 * math.exp(-(lt - 1.45) * 9)
    if i == 0 and lt > 1.6: z += .04 * math.exp(-(lt - 1.6) * 9)
    if i == 9 and lt > .75: z += .06 * math.exp(-(lt - .75) * 9)
    if i == 10 and lt > .7: z += .06 * math.exp(-(lt - .7) * 9)
    if i == 15 and lt > 1.3: z += .06 * math.exp(-(lt - 1.3) * 9)
    if i == 2 and lt > 2.3: z += .05 * math.exp(-(lt - 2.3) * 9)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and lt < .1 and i != 4:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .5 * (1 - lt / .1))
    if i == 4 and .95 <= lt < 1.05:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .45 * (1 - (lt - .95) / .1))
    d = ImageDraw.Draw(img)
    _b = R.BOUNDS[i]; _lt = (f - _b[0]) / FPS; _dur = (_b[1] - _b[0]) / FPS
    if i == 0: house_box(d, f / FPS, 1.0)
    else:
        if i == R.N - 1:
            if _lt < _dur - .55: R.draw_header(d, HEAD[i], lt)
            house_box(d, f / FPS, R.seg(_lt, _dur - .55, _dur - .25))
        else:
            R.draw_header(d, HEAD[i], lt)
    R.draw_caption(d, t)
    return img

# ---------------- sound ----------------
SR = R.SR
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def blinker():
    c = R.tone(1800, .03, .01) + R.onepole(R.noise(.03, .006), .6) * .4
    out = np.zeros(int(.5 * SR)); out[:len(c)] += c; at = int(.25 * SR); out[at:at + len(c)] += c * .8
    return out
def idle():
    n = int(1.0 * SR); tt = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * 38 * tt)) * .35 + np.sin(2 * np.pi * 76 * tt) * .3) * (.6 + .4 * np.sin(2 * np.pi * 9 * tt)) * np.minimum(1, tt / .05) * np.minimum(1, (1 - tt) / .2)
def tock(): return R.tone(1300, .06, .02) * .6
def horn():
    seg_ = (R.tone(420, .28, .5, "sq") * .4 + R.tone(520, .28, .5, "sq") * .3)
    return R.onepole(seg_, .25)
def stampsfx(): return R.sweep(160, 50, .35, .12) + np.pad(R.noise(.05, .01) * .4, (0, int(.35 * SR) - int(.05 * SR)))
R.SFX.update({"jingle": jingle, "blinker": blinker, "idle": idle, "tock": tock, "horn": horn, "stamp": stampsfx})
R.GAIN.update({"jingle": .45, "blinker": .3, "idle": .35, "tock": .3, "horn": .3, "stamp": .7, "tick": .2})
R.EVENTS.clear()
R.EVENTS.update({0: [(0, "whoosh"), (.5, "pop"), (1.62, "pop")], 1: [(0, "whoosh")] + [(.3 + k * .38, "pop") for k in range(3)],
                 2: [(0, "whoosh"), (2.3, "pop"), (3.0, "whoosh")], 3: [(0, "pop")], 4: [(.97, "stamp")],
                 5: [(0, "pop"), (.62, "buzz"), (.8, "ding")], 6: [(0, "pop")], 7: [(0, "blinker"), (.5, "blinker"), (1.0, "blinker"), (1.5, "blinker")],
                 8: [(0, "idle")], 9: [(0, "idle"), (.82, "tock"), (1.05, "tock")], 10: [(0, "whoosh"), (.72, "horn")],
                 11: [(k * .13, "tick") for k in range(10)] + [(1.45, "thud")], 12: [(0, "pop"), (.2, "pop"), (.4, "pop"), (1.9, "ding")],
                 13: [(0, "whoosh"), (.45, "ding")], 14: [(.7, "kaching")], 15: [(0, "whoosh"), (1.3, "pop")], 16: [(.1, "jingle")],
                 17: [(0, "whoosh")], 18: [(.9, "blinker")]})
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
    R.build_audio_v2()
    if len(sys.argv) > 2 and sys.argv[2] == "audio":
        R.mux_final_v2(); sys.exit()
    from multiprocessing import Pool
    with Pool(1) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    R.mux_final_v2()
    print("done")
