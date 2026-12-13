"""Episode 12 - Can It Pass? How do pro soccer pitches survive the snow?  Built from ep08_photo_unlock.py.
Reuses rocco_engine (background, captions, camera, encoding, audio mixer) and replaces the scenes,
props and sound cues.  Run: python3 episodes/ep12_snowy_pitch.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE, MUTED, DARK, PANEL, PANEL2, BG_TOP)

GR1, GR2 = (56, 150, 80), (46, 132, 68)      # pitch stripes
SAND = (200, 164, 108); GRAVEL = (120, 124, 136); HEAT = (255, 140, 50)
LED = (214, 80, 255)                           # red + blue grow light = purple-pink
SNOW = (236, 244, 255); ICE = (190, 225, 255)

def poly(d, pts, fill): d.polygon([(P(x), P(y)) for x, y in pts], fill=fill)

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
            if mood in ("suspicious", "smug"): rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * .15, 6 * s, fill=(22, 30, 52))
            if mood == "sad": line(d, [(cx + sd * ex - sd * 40 * s, ey - 40 * s), (cx + sd * ex + sd * 30 * s, ey - 56 * s)], CYAN, 9 * s)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "smug": arc(d, cx + 10 * s, my - 22 * s, 42 * s, 30, 150, CYAN, 9 * s)
    elif mood == "sad": arc(d, cx, my + 28 * s, 46 * s, 200, 340, CYAN, 10 * s)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], CYAN, 9 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

def blade(d, x, y, s, mood="happy", t=0., col=(70, 190, 96), sway=0., frost=0.):
    """Grass-blade mascot: a tall leaf with the channel face. (x, y) = base."""
    top = (x + sway * 40 * s, y - 520 * s)
    pts = [(x - 95 * s, y)]
    for k in range(1, 9):
        q = k / 9; w = 95 * s * (1 - q) ** .7
        pts.append((x - w + sway * 40 * s * q * q, y - 520 * s * q))
    pts.append(top)
    for k in range(8, 0, -1):
        q = k / 9; w = 95 * s * (1 - q) ** .7
        pts.append((x + w + sway * 40 * s * q * q, y - 520 * s * q))
    pts.append((x + 95 * s, y))
    poly(d, [(a + 10, b + 12) for a, b in pts], (6, 10, 20))
    poly(d, pts, mix(col, ICE, frost * .7))
    line(d, [(x, y - 10 * s), (x + sway * 30 * s, y - 470 * s)], mix(col, (30, 110, 50), .7), 6 * s)
    rrect(d, x - 100 * s, y - 330 * s, x + 100 * s, y - 160 * s, 40 * s, fill=DARK)
    pface(d, x, y - 245 * s, .55 * s, mood, t)
    if frost > .05:
        random.seed(5)
        for k in range(9):
            q = random.uniform(.05, .9); xx = x + random.uniform(-.6, .6) * 95 * s * (1 - q); yy = y - 520 * s * q
            crystal(d, xx, yy, 16 * s * frost)

def crystal(d, x, y, r, col=SNOW):
    if r < 1: return
    for a in range(3):
        ang = a * math.pi / 3
        line(d, [(x - r * math.cos(ang), y - r * math.sin(ang)), (x + r * math.cos(ang), y + r * math.sin(ang))], col, max(2, r * .22))

def mic(d, x, y, s=1.0):
    line(d, [(x - 60 * s, y + 70 * s), (x - 100 * s, y - 5 * s)], (40, 40, 52), 14 * s)
    circ(d, x - 106 * s, y - 20 * s, 26 * s, fill=(70, 74, 90), outline=(20, 20, 28), w=4 * s)
    for k in (-1, 0, 1): line(d, [(x - 120 * s, y - 20 * s + k * 9 * s), (x - 92 * s, y - 20 * s + k * 9 * s)], (30, 30, 40), 3 * s)

def scarf(d, x, y, s):
    """Add-on over raccoon(): a striped winter scarf at the neck (hat stays)."""
    rrect(d, x - 62 * s, y - 14 * s, x + 62 * s, y + 16 * s, 14 * s, fill=RED)
    for k in range(-2, 3): rrect(d, x + k * 24 * s - 5 * s, y - 14 * s, x + k * 24 * s + 5 * s, y + 16 * s, 2 * s, fill=WHITE)
    rrect(d, x + 22 * s, y, x + 52 * s, y + 80 * s, 10 * s, fill=RED)
    rrect(d, x + 22 * s, y + 40 * s, x + 52 * s, y + 50 * s, 2 * s, fill=WHITE)

def host(d, t, mood="happy", x=830, y=1090, s=.8, glass=False, holdmic=True):
    raccoon(d, x, y, s, mood, t, glass=glass); scarf(d, x, y - 2 * s, s)
    if holdmic and not glass: mic(d, x, y + 20 * s, s)

H0, Y1 = 640, 1250
def xl(y): return 330 - 470 * (y - H0) / (Y1 - H0)
def xr(y): return 750 + 470 * (y - H0) / (Y1 - H0)

def stands(d, t, h0=H0):
    poly(d, [(0, h0 - 200), (1080, h0 - 200), (1080, h0), (0, h0)], (22, 26, 50))
    for k in range(6):
        yy = h0 - 180 + k * 30
        line(d, [(0, yy), (1080, yy)], (34, 40, 72), 4)
        for j in range(30):
            if (j * 7 + k * 3) % 5 == 0: circ(d, 18 + j * 36 + (k % 2) * 18, yy + 12, 5, fill=(70, 76, 110))
    poly(d, [(0, h0 - 230), (1080, h0 - 230), (1080, h0 - 200), (0, h0 - 200)], (40, 46, 80))
    for x in (90, 990):  # floodlight towers
        line(d, [(x, h0 - 230), (x, h0 - 330)], (70, 76, 100), 8)
        rrect(d, x - 50, h0 - 370, x + 50, h0 - 330, 8, fill=(250, 246, 210))

def pitch(d, t, frost=0., shade=0., glow=0.):
    stands(d, t)
    n = 10
    for k in range(n):
        ya = H0 + (Y1 - H0) * (k / n) ** 1.4; yb = H0 + (Y1 - H0) * ((k + 1) / n) ** 1.4
        c = GR1 if k % 2 == 0 else GR2
        c = mix(c, SNOW, frost * .75); c = mix(c, (14, 30, 24), shade * .7); c = mix(c, (190, 120, 230), glow * .25)
        poly(d, [(xl(ya), ya), (xr(ya), ya), (xr(yb), yb), (xl(yb), yb)], c)
    lc = mix((236, 240, 246), (120, 130, 150), shade * .6)
    line(d, [(xl(H0), H0), (xr(H0), H0)], lc, 5)
    line(d, [(xl(H0), H0), (xl(Y1), Y1)], lc, 6); line(d, [(xr(H0), H0), (xr(Y1), Y1)], lc, 6)
    yb = H0 + 70
    line(d, [(445, H0), (420, yb), (660, yb), (635, H0)], lc, 5)
    ym = H0 + (Y1 - H0) * .62
    line(d, [(xl(ym), ym), (xr(ym), ym)], lc, 5)
    d.ellipse([P(400), P(ym - 50), P(680), P(ym + 50)], outline=lc, width=P(5))
    # small generic goal at the far end
    rrect(d, 486, H0 - 46, 594, H0, 2, outline=(250, 250, 255), w=5)
    for k in range(1, 6): line(d, [(486 + k * 18, H0 - 44), (486 + k * 18, H0)], (150, 170, 190), 2)

def snow(d, t, n=70, v=1.0, wind=0., top=330, bot=1260, sz=1.0):
    for k in range(n):
        random.seed(1000 + k)
        x0 = random.uniform(0, W); y0 = random.uniform(0, bot - top); sp = random.uniform(120, 260) * v
        r = random.uniform(4, 9) * sz
        y = top + (y0 + t * sp) % (bot - top); x = (x0 + t * (wind * 300 + 25 * math.sin(t * 2 + k))) % W
        circ(d, x, y, r, fill=SNOW)

def thermo(d, x, y, s, level, txt):
    rrect(d, x - 22 * s, y - 170 * s, x + 22 * s, y + 40 * s, 22 * s, fill=WHITE, outline=DARK, w=5 * s)
    circ(d, x, y + 60 * s, 40 * s, fill=CYAN, outline=DARK, w=5 * s)
    rrect(d, x - 10 * s, y + 30 * s - 190 * s * level, x + 10 * s, y + 60 * s, 8 * s, fill=CYAN)
    for k in range(5): line(d, [(x + 22 * s, y - 140 * s + k * 34 * s), (x + 36 * s, y - 140 * s + k * 34 * s)], DARK, 4 * s)
    rrect(d, x - 70 * s, y + 112 * s, x + 70 * s, y + 168 * s, 18 * s, fill=DARK, outline=CYAN, w=4 * s)
    label(d, txt, x, y + 140 * s, 40 * s, CYAN)

def board(d, lamps, t):
    """Game-show PASS light board (top-right, clear of the badge)."""
    rrect(d, 560, 326, 985, 420, 22, fill=DARK, outline=PANEL2, w=5)
    label(d, "TESTS", 650, 373, 40, MUTED)
    for k, st in enumerate(lamps):
        x = 790 + k * 120
        col = {"r": RED, "g": GREEN, "y": ACC if (t * 4) % 1 < .6 else (90, 80, 30)}.get(st, (40, 46, 70))
        circ(d, x, 373, 34, fill=col, outline=(20, 24, 40), w=4)
        label(d, str(k + 1), x, 373, 36, DARK if st else MUTED)

def snowball(d, x, y, r, t):
    circ(d, x + 8, y + 10, r, fill=(6, 10, 20))
    circ(d, x, y, r, fill=SNOW, outline=(160, 190, 230), w=5)
    arc(d, x - r * .2, y - r * .2, r * .6, 200, 280, WHITE, 6)
    for k in range(4):
        a = t * 2 + k * 1.7
        circ(d, x + r * .5 * math.cos(a), y + r * .45 * math.sin(a), r * .1, fill=(200, 220, 245))

SBX, SB0, SB1 = 450, 760, 1010     # snowball: frame-0 y -> landing y
def hook_pose(d, t, u, rmood="suspicious", land=0.):
    pitch(d, t)
    snow(d, t, 60, 1.2, .15)
    y = SB0 + (SB1 - SB0) * u
    if land <= 0:
        snowball(d, SBX, y, 62, t)
        if u < .98: speedlines(d, SBX, y + 20, 90, math.pi / 2, WHITE, 3, 120)
    else:  # it hits the warm grass and melts away in a puff of steam
        rr = 62 * (1 - ease(land))
        if rr > 2: snowball(d, SBX, SB1 + 30 * land, rr, t)
        for k in range(6):
            a = -math.pi / 2 + (k - 2.5) * .35; dist = 40 + 160 * land
            circ(d, SBX + dist * math.cos(a), SB1 - 20 + dist * math.sin(a), 30 * (1 - land) + 8, fill=mix((200, 210, 230), BG_TOP, land * .6))
        d.ellipse([P(SBX - 120), P(SB1 + 30), P(SBX + 120), P(SB1 + 70)], fill=(76, 196, 100))
    thermo(d, 130, 860, 1.0, .25, "-3°C")
    host(d, t, rmood, 840, 1100, .78)

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'HOW DO PRO PITCHES', 'SURVIVE THE SNOW?'
def house_box(d, t, p):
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

HEAD = ["HOW DO PRO PITCHES SURVIVE?", "STILL GREEN", "CAN IT PASS?", "THE BLIZZARD TEST", "IT'S NOT EVEN GRASS?",
        "TEST 1: FROZEN GROUND", "HEATING PIPES", "FROST?", "MELTED.", "PASS!", "TEST 2: NO SUNSHINE",
        "FAKE SUNSHINE", "PASS!", "THE SECRET", "AT WEMBLEY", "3% PLASTIC", "TOMORROW: NO INK?", "CASE CRACKED", "ABOUT THAT SNOW..."]

# ---- under-the-turf cutaway ----
def cutaway(d, t, lt, rev=1., heat=0., frost=0., melt=0.):
    x0, x1 = 90, 990
    layers = [(520, 600, (60, 170, 88), "GRASS"), (600, 820, SAND, "SAND"), (820, 960, (150, 110, 70), "HEAT PIPES"), (960, 1150, GRAVEL, "GRAVEL")]
    for k, (a, b, col, nm) in enumerate(layers):
        p = ease(seg(rev, k * .2, k * .2 + .35))
        if p <= 0: continue
        off = (1 - p) * 300
        rrect(d, x0, a + off, x1, b + off, 10, fill=col)
        if nm == "SAND":
            random.seed(9)
            for j in range(70): circ(d, random.uniform(x0 + 10, x1 - 10), random.uniform(a + 10, b - 10) + off, 4, fill=(176, 140, 88))
        if nm == "GRAVEL":
            random.seed(11)
            for j in range(40): circ(d, random.uniform(x0 + 20, x1 - 20), random.uniform(a + 18, b - 18) + off, random.uniform(10, 18), fill=(96, 100, 112))
            circ(d, 540, (a + b) / 2 + off, 34, fill=(60, 66, 84), outline=(30, 34, 46), w=6)
        if nm == "HEAT PIPES":
            for j in range(7):
                px = x0 + 70 + j * 127; py = (a + b) / 2 + off
                glow = heat * (.6 + .4 * math.sin(t * 6 - j * .9))
                circ(d, px, py, 40, fill=mix((70, 50, 40), HEAT, glow), outline=(40, 30, 26), w=6)
                circ(d, px, py, 16, fill=mix((40, 30, 26), (255, 220, 120), glow))
        if nm == "GRASS":
            for j in range(26):
                bx = x0 + 18 + j * 34.5; sw = 6 * math.sin(t * 3 + j)
                poly(d, [(bx - 9, a + off), (bx + sw, a - 70 - (j % 3) * 14 + off), (bx + 9, a + off)], mix((80, 200, 104), ICE, frost * (1 - melt) * .8))
                if j % 3 == 0:
                    for r_ in range(3): line(d, [(bx, a + off + 10), (bx + 14 * math.sin(r_ + j), a + off + 40 + r_ * 18)], (230, 220, 190), 3)
        tagw = 22 * len(nm) + 40
        if p > .7: rrect(d, x1 - tagw - 16, a + 12 + off, x1 - 16, a + 60 + off, 14, fill=DARK); label(d, nm, x1 - 16 - tagw / 2, a + 36 + off, 30, WHITE)
    if heat > 0:  # warmth rising through the sand
        for j in range(7):
            px = x0 + 70 + j * 127
            for m in range(2):
                q = (lt * .9 + j * .17 + m * .5) % 1
                yy = 800 - 260 * q
                pts = [(px + 14 * math.sin((yy + s_) * .05), yy + s_) for s_ in range(0, 60, 6)]
                line(d, pts, mix(SAND, HEAT, heat * (1 - q)), 7)
    if frost * (1 - melt) > .02:
        random.seed(21)
        for j in range(22):
            crystal(d, random.uniform(110, 970), random.uniform(440, 520), 20 * frost * (1 - melt))
    if melt > 0:
        for j in range(10):
            q = (melt * 1.4 + j * .13) % 1
            circ(d, 130 + j * 88, 470 + 140 * q, 10 * (1 - q * .5), fill=CYAN)

# ---- sun / stand / grow lights (side view) ----
def side_scene(d, t, lt, sun_y=560, rig_x=None, glow=0., mood="sad"):
    circ(d, 300, sun_y, 90, fill=(255, 210, 90)); circ(d, 300, sun_y, 120, outline=mix(BG_TOP, (255, 210, 90), .4), w=10)
    poly(d, [(40, 1040), (40, 520), (140, 520), (140, 600), (250, 600), (250, 690), (370, 690), (370, 1040)], (22, 26, 50))
    for k in range(6): line(d, [(50, 560 + k * 80), (360, 560 + k * 80)], (40, 46, 80), 4)
    rrect(d, 40, 1040, 1040, 1250, 0, fill=mix((40, 120, 60), (170, 110, 220), glow * .35))
    sh = 1 - glow
    if sh > .02: poly(d, [(370, 1040), (1040, 1040), (1040, 1250), (370, 1250)], mix((40, 120, 60), (10, 26, 22), .65 * sh))
    for k in range(4):
        bx = 470 + k * 150; m = mood if k != 1 else ("happy" if mood == "happy" else "sad")
        blade(d, bx, 1150, .38, m, t + k, col=mix((40, 110, 60), (90, 210, 110), glow), sway=math.sin(t * 2 + k) * .3)
    if rig_x is not None: rig(d, rig_x, t, glow)

def rig(d, x, t, on):
    for sd in (-1, 1):
        line(d, [(x + sd * 230, 660), (x + sd * 230, 1150)], (170, 176, 196), 14)
        circ(d, x + sd * 230, 1170, 30, fill=DARK, outline=(170, 176, 196), w=8)
        circ(d, x + sd * 230, 1170, 8, fill=(170, 176, 196))
    rrect(d, x - 260, 620, x + 260, 680, 10, fill=(150, 156, 176))
    for k in range(9): line(d, [(x - 250 + k * 60, 625), (x - 220 + k * 60, 675)], (110, 116, 136), 5)
    rrect(d, x - 240, 690, x + 240, 730, 12, fill=mix((60, 40, 80), LED, on))
    for k in range(10):
        circ(d, x - 216 + k * 48, 710, 11, fill=mix((80, 60, 100), (255, 90, 120) if k % 2 else (110, 110, 255), on))
    if on > .05:
        for k in range(3):
            a = (t * 1.5 + k / 3) % 1
            poly(d, [(x - 230, 735), (x + 230, 735), (x + 270 + 40 * a, 735 + 300 * a), (x - 270 - 40 * a, 735 + 300 * a)], mix(BG_TOP, LED, on * .25 * (1 - a)))

# ---- x-ray of the hybrid turf ----
def xray(d, t, lt, fibers=1., needle=None, roots=0., bar=0.):
    rrect(d, 100, 420, 980, 1200, 30, fill=(10, 22, 44), outline=CYAN, w=6)
    for k in range(1, 9): line(d, [(100 + k * 98, 430), (100 + k * 98, 1190)], (20, 44, 74), 2)
    rrect(d, 112, 640, 968, 1188, 18, fill=(66, 58, 50))
    random.seed(4)
    for j in range(90): circ(d, random.uniform(120, 960), random.uniform(650, 1180), 4, fill=(96, 84, 66))
    label(d, "X-RAY", 870, 460, 30, CYAN)
    for j in range(16):  # real grass
        bx = 150 + j * 52; sw = 8 * math.sin(t * 3 + j)
        poly(d, [(bx - 12, 640), (bx + sw, 470 + (j % 3) * 28), (bx + 12, 640)], (80, 200, 104))
    xs = [190 + k * 100 for k in range(8)]
    for k, fx in enumerate(xs):
        p = seg(fibers * len(xs), k, k + 1)
        if p <= 0: continue
        depth = 640 + 360 * p
        line(d, [(fx - 14, 600), (fx, 640), (fx, depth)], WHITE, 6); line(d, [(fx + 14, 600), (fx, 640)], WHITE, 6)
        if roots > 0:
            pts = [(fx + 22 * math.sin(yy * .05 + k), yy) for yy in range(640, int(640 + 330 * roots), 8)]
            if len(pts) > 1: line(d, pts, (236, 210, 150), 5)
            pts = [(fx - 22 * math.sin(yy * .05 + k + 1.5), yy) for yy in range(640, int(640 + 280 * roots), 8)]
            if len(pts) > 1: line(d, pts, (220, 190, 130), 4)
    if needle is not None:
        nx = 190 + needle * 700; stab = abs(math.sin(lt * 9))
        ny = 520 + 200 * stab
        rrect(d, nx - 7, ny - 150, nx + 7, ny + 60, 6, fill=(200, 206, 222))
        poly(d, [(nx - 7, ny + 60), (nx + 7, ny + 60), (nx, ny + 92)], (200, 206, 222))
        rrect(d, nx - 30, ny - 190, nx + 30, ny - 140, 10, fill=PANEL2)
    if bar > 0:
        x0, x1, y = 160, 920, 1110
        rrect(d, x0 - 6, y - 36, x1 + 6, y + 36, 20, fill=DARK)
        g = x0 + (x1 - x0) * .97 * ease(bar)
        rrect(d, x0, y - 28, g, y + 28, 16, fill=GREEN)
        if bar > .9: rrect(d, x1 - (x1 - x0) * .03 - 8, y - 28, x1, y + 28, 8, fill=WHITE)

def printer(d, t, lt):
    rrect(d, 330, 820, 750, 1060, 30, fill=(70, 76, 100), outline=(30, 34, 46), w=6)
    rrect(d, 380, 820, 700, 850, 8, fill=DARK)
    pface(d, 540, 960, .45, "suspicious", t)
    p = ease(seg(lt, .1, 1.5))
    top = 830 - 360 * p
    rrect(d, 400, top, 680, 836, 6, fill=(246, 244, 236))
    for k in range(int(p * 9)):
        yy = 815 - k * 38
        if yy > top + 12: rrect(d, 430, yy - 6, 430 + 160 + 60 * ((k * 37) % 3) / 2, yy + 6, 3, fill=(40, 40, 50))
    if p > .9:  # curling top
        arc(d, 540, top, 140, 180, 360, (246, 244, 236), 14)

RX, RY = 830, 1090
BX, BY = 270, 365

def scene(i, d, lt, dur, t):
    if i == 0:
        u = ease(seg(lt, 0, .62)); land = ease(seg(lt, .62, 1.6))
        hook_pose(d, t, u, "suspicious" if lt < .62 else "shock", land)
        if lt > 1.0:
            s = back(seg(lt, 1.0, 1.3))
            rrect(d, SBX - 190 * s, 1160 - 46 * s, SBX + 190 * s, 1160 + 46 * s, 22, fill=(10, 40, 20), outline=GREEN, w=8)
            label(d, "STILL GREEN", SBX, 1160, 52 * s, GREEN)
    elif i == 1:
        snow(d, t, 50, 1.0, .1)
        blade(d, 540, 1180, 1.25, "smug", t, sway=.25 * math.sin(t * 2))
        thermo(d, 140, 700, 1.0, .25, "-3°C")
        for k in range(5):  # flakes that touch the blade melt into drops
            q = (lt * 1.3 + k * .21) % 1
            x = 430 + k * 55
            if q < .6: crystal(d, x, 480 + 300 * q, 18)
            else: circ(d, x, 480 + 300 * q, 9, fill=CYAN)
        raccoon(d, 900, 1110, .55, "shock", t)
    elif i in (2, 3):
        s = back(seg(lt, 0, .3)) if i == 2 else 1
        rrect(d, 540 - 430 * s, 470, 540 + 430 * s, 470 + 420 * s, 40, fill=(20, 40, 90), outline=CYAN, w=10)
        if s > .6:
            for k in range(14):
                for y in (490, 870):
                    on = (k + int(t * 10)) % 2 == 0
                    circ(d, 140 + k * 61, y, 11, fill=WHITE if on else (60, 80, 130))
            for k in range(6):
                crystal(d, 170 + k * 148, 540 + 18 * math.sin(t * 3 + k), 22, ICE)
            label(d, "CAN IT", 540, 630, 120 * (back(seg(lt, .1, .35)) if i == 2 else 1), ACC, 8)
            label(d, "PASS?", 540, 765, 130 * (back(seg(lt, .2, .45)) if i == 2 else 1), WHITE, 8)
        if i == 3:
            p = back(seg(lt, 0, .25))
            rrect(d, 540 - 260 * p, 930, 540 + 260 * p, 1010, 40, fill=CYAN)
            if p > .6: label(d, "THE BLIZZARD TEST", 540, 970, 46, DARK)
            snow(d, t, 80, 1.6, 1.2 * ease(seg(lt, .5, 1.0)), sz=1.2)
            for k in range(3):
                if lt > .9: speedlines(d, 200 + k * 300, 1080 + k * 40, 60, 0, WHITE, 3, 140)
        blade(d, 230, 1230, .42, "shock" if i == 3 and lt > .9 else "neutral", t, sway=(math.sin(t * 20) * .3 if i == 3 and lt > .9 else 0))
        host(d, t, "happy", RX + 70, RY + 60, .72)
    elif i == 4:
        z = 1 + .05 * ease(seg(lt, 0, dur))
        rrect(d, 170, 520, 910, 1120, 40, fill=(56, 150, 80))
        for j in range(18):
            bx = 200 + j * 40; sw = 10 * math.sin(t * 3 + j)
            col = (80, 200, 104) if j != 9 else WHITE
            poly(d, [(bx - 12, 1120), (bx + sw, 760 - (j % 4) * 40), (bx + 12, 1120)], col)
        if lt > .2:
            r_ = 150 * back(seg(lt, .2, .5)) * z
            circ(d, 560, 800, r_, outline=ACC, w=14)
            line(d, [(560 + r_ * .7, 800 + r_ * .7), (560 + r_ * 1.35, 800 + r_ * 1.35)], ACC, 22)
        label(d, "?", 560, 640, 150 * back(seg(lt, .35, .6)) * (1 + .05 * math.sin(lt * 12)), ACC, 8)
        host(d, t, "suspicious", RX + 20, RY + 40, .7, glass=True)
    elif i == 5:
        fr = ease(seg(lt, 0, 1.2))
        pitch(d, t, frost=fr)
        snow(d, t, 40, .9, .2)
        thermo(d, 130, 860, 1.0, .25 - .15 * fr, "-3°C")
        board(d, ["y", None], t)
        host(d, t, "shock" if fr > .6 else "neutral", 840, 1100, .78)
    elif i == 6:
        cutaway(d, t, lt, rev=seg(lt, 0, 1.1), heat=ease(seg(lt, 1.1, 1.8)), frost=1.)
        board(d, ["y", None], t)
        if lt > 1.5:
            s = back(seg(lt, 1.5, 1.8))
            rrect(d, 540 - 230 * s, 1220 - 40 * s, 540 + 230 * s, 1220 + 40 * s, 20, fill=(50, 20, 6), outline=HEAT, w=6)
            label(d, "WARM WATER", 540, 1220, 46 * s, HEAT)
    elif i in (7, 8):
        melt = 0. if i == 7 else ease(seg(lt, 0, .5))
        cutaway(d, t, lt + (2 if i == 8 else 0), rev=1., heat=1., frost=1., melt=melt)
        board(d, ["y", None], t)
        if i == 7: label(d, "ICE CRYSTALS", 540, 1230, 80 * back(seg(lt, .05, .3)), ICE, 7)
        else: label(d, "ICE  >  WATER", 540, 1230, 80 * back(seg(lt, .05, .3)), CYAN, 7)
    elif i == 9:
        pitch(d, t)
        snow(d, t, 30, .9, .1)
        board(d, ["g", None], t)
        s = back(seg(lt, 0, .22))
        rrect(d, 540 - 260 * s, 860 - 110 * s, 540 + 260 * s, 860 + 110 * s, 40, fill=(10, 40, 20), outline=GREEN, w=12)
        label(d, "PASS!", 540, 860, 150 * s, GREEN)
        host(d, t, "happy", 840, 1100, .78)
    elif i == 10:
        side_scene(d, t, lt, sun_y=560 + 140 * ease(seg(lt, 0, dur)))
        board(d, ["g", "y"], t)
        if lt > .4: label(d, "SHADE", 700, 980, 60 * back(seg(lt, .4, .7)), MUTED, 5)
    elif i == 11:
        rx = 1500 - 790 * ease(seg(lt, .7, 1.7))
        on = ease(seg(lt, 1.7, 2.1))
        side_scene(d, t, lt, sun_y=700, rig_x=rx, glow=on, mood="happy" if on > .5 else "sad")
        board(d, ["g", "y"], t)
        if on > .3:
            s = back(seg(lt, 2.1, 2.4))
            rrect(d, 540 - 240 * s, 520 - 40 * s, 540 + 240 * s, 520 + 40 * s, 20, fill=(40, 10, 60), outline=LED, w=6)
            label(d, "GROW LIGHTS", 540, 520, 50 * s, WHITE)
    elif i == 12:
        side_scene(d, t, lt, sun_y=700, rig_x=710, glow=1., mood="happy")
        board(d, ["g", "g"], t)
        s = back(seg(lt, 0, .22))
        rrect(d, 540 - 260 * s, 860 - 110 * s, 540 + 260 * s, 860 + 110 * s, 40, fill=(10, 40, 20), outline=GREEN, w=12)
        label(d, "PASS!", 540, 860, 150 * s, GREEN)
    elif i == 13:
        burst(d, 540, 760, 420 * seg(lt, .3, .8), mix((0, 0, 0), PINK, .6), 16, lt)
        raccoon(d, RX + 20, RY + 40, .8, "shock", t, glass=True)
    elif i == 14:
        xray(d, t, lt, fibers=ease(seg(lt, .2, 2.6)), needle=ease(seg(lt, .2, 2.6)))
        if lt > 2.6:
            s = back(seg(lt, 2.6, 2.9))
            rrect(d, 540 - 250 * s, 1110 - 40 * s, 540 + 250 * s, 1110 + 40 * s, 20, fill=DARK, outline=WHITE, w=5)
            label(d, "PLASTIC FIBERS", 540, 1110, 46 * s, WHITE)
    elif i == 15:
        xray(d, t, lt, fibers=1, roots=ease(seg(lt, 0, 1.4)), bar=seg(lt, 1.2, 2.2))
        if lt > 1.2:
            pct = int(round(97 * ease(seg(lt, 1.2, 2.2))))
            label(d, f"{pct}% GRASS", 340, 1050, 44, GREEN, 5)
            if lt > 2.0: label(d, "3% PLASTIC", 770, 1050, 44 * back(seg(lt, 2.0, 2.3)), WHITE, 5)
    elif i == 16:
        printer(d, t, lt)
        label(d, "NO INK?", 540, 1150, 90 * back(seg(lt, .4, .7)), PINK, 7)
        raccoon(d, 880, 1100, .6, "suspicious", t, glass=True)
    elif i == 17:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True); scarf(d, 540, 798, 1.3)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 18:
        # loop: the snowball drops back in from above to its frame-0 spot
        u = ease(seg(lt, 0, dur - .25))
        pitch(d, t)
        snow(d, t, 60, 1.2, .15)
        y = -150 + (SB0 + 150) * u
        snowball(d, SBX, y, 62, t)
        speedlines(d, SBX, y + 20, 90, math.pi / 2, WHITE, 3, 120)
        thermo(d, 130, 860, 1.0, .25, "-3°C")
        host(d, t, "suspicious" if lt > dur - .9 else "happy", 840, 1100, .78)

FLASH = {2, 9, 12, 17}
PUNCH = {0: 0., 1: .06, 2: .08, 3: .05, 4: .05, 5: .06, 6: .05, 7: .08, 8: .1, 9: .12, 10: .06, 11: .05, 12: .12, 13: .08,
         14: .06, 15: .06, 16: .06, 17: .1}
SHAKE = [(0, .62, .4), (3, .95, .35), (9, 0, .35), (12, 0, .35)]
EXTRA = {0: [1.0], 1: [1.0], 4: [.5, 1.3], 5: [1.0], 6: [1.1, 1.8], 10: [.7], 11: [1.7, 2.4], 14: [1.0, 1.8, 2.6], 15: [1.2, 2.0], 16: [.4, 1.2]}

def badge(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 185 * sc, cy - 44 * sc, cx + 185 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 133 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "NOT GRASS?", cx + 28 * sc, cy, 36 * sc, WHITE)

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 5 <= i <= 12: badge(d, BX, BY, .85 + .04 * math.sin(t * 6))
    if i == 4 and lt > .7:
        s = back(seg(lt, .7, .95)); u = ease(seg(lt, dur - .45, dur))
        badge(d, 540 + (BX - 540) * u, 1210 + (BY - 1210) * u, (1.6 * s) * (1 - u) + .85 * u)
    if i == 13:
        u = ease(seg(lt, 0, .45))
        badge(d, BX + (540 - BX) * u, BY + (720 - BY) * u, .85 + 1.25 * u, unlock=ease(seg(lt, .4, .65)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 18: z = 1 + .03 * math.exp(-lt * 9)
    for e in EXTRA.get(i, []):
        if lt > e: z += .045 * math.exp(-(lt - e) * 9)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and lt < .1:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .5 * (1 - lt / .1))
    d = ImageDraw.Draw(img)
    if i == 0: house_box(d, f / FPS, 1.0)
    else:
        R.draw_header(d, HEAD[i], lt)
        if i == R.N - 1: house_box(d, f / FPS, R.seg(lt, dur - .55, dur - .25))
    R.draw_caption(d, t)
    return img

# ---------------- sound ----------------
SR = R.SR
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def fanfare():
    notes = [392, 523, 659, 784]
    return np.concatenate([R.tone(f, .1, .08, "sq") * .25 + R.tone(f, .1, .1) * .5 for f in notes[:3]] + [R.tone(notes[3], .45, .25, "sq") * .25 + R.tone(notes[3], .45, .3) * .5])
def wind():
    n = int(1.1 * SR); tt = np.arange(n) / SR
    x = R.onepole(np.random.default_rng(7).uniform(-1, 1, n), .04)
    return x * 3.0 * np.sin(np.pi * tt / 1.1) ** 2
def sizzle():
    n = int(.6 * SR); tt = np.arange(n) / SR
    x = np.random.default_rng(8).uniform(-1, 1, n); x = x - R.onepole(x, .3)
    return x * .5 * np.exp(-tt * 3) * np.minimum(1, tt / .03)
def roll():
    n = int(1.0 * SR); tt = np.arange(n) / SR
    return (R.onepole(np.random.default_rng(9).uniform(-1, 1, n), .02) * 3 + np.sin(2 * np.pi * 55 * tt) * .3) * np.minimum(1, tt / .2) * np.minimum(1, (1 - tt) / .2)
def hum():
    n = int(.9 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 120 * tt) * .4 + np.sin(2 * np.pi * 240 * tt) * .2) * np.minimum(1, tt / .05) * np.minimum(1, (.9 - tt) / .3)
def stitch(): return R.tone(1800, .05, .012) * .5 + R.sweep(600, 200, .05, .02) * .4
def printer_s():
    n = int(1.2 * SR); tt = np.arange(n) / SR
    return np.sign(np.sin(2 * np.pi * 70 * tt)) * .12 * (np.sin(2 * np.pi * 6 * tt) > -.3) * np.minimum(1, tt / .05) * np.minimum(1, (1.2 - tt) / .1)
R.SFX.update({"jingle": jingle, "fanfare": fanfare, "wind": wind, "sizzle": sizzle, "roll": roll, "hum": hum, "stitch": stitch, "printer": printer_s})
R.GAIN.update({"jingle": .45, "fanfare": .4, "wind": .35, "sizzle": .3, "roll": .3, "hum": .25, "stitch": .15, "printer": .3, "tick": .2})
R.EVENTS.clear()
R.EVENTS.update({0: [(0, "whoosh"), (.62, "thud"), (.75, "sizzle")], 1: [(0, "pop")], 2: [(0, "fanfare")],
                 3: [(0, "pop"), (.98, "wind")], 4: [(0, "whoosh"), (.7, "pop")], 5: [(0, "whoosh")] + [(.2 + k * .25, "tick") for k in range(4)],
                 6: [(0, "whoosh"), (1.1, "hum")], 7: [(0, "pop")], 8: [(0, "sizzle")], 9: [(.55, "ding")],
                 10: [(0, "whoosh")], 11: [(.7, "roll"), (1.7, "hum")], 12: [(.53, "ding")], 13: [(0, "riser"), (.62, "ding")],
                 14: [(.2 + k * .35, "stitch") for k in range(7)], 15: [(1.2, "pop"), (2.0, "pop")],
                 16: [(0, "whoosh"), (.1, "printer")], 17: [(.1, "jingle")], 18: [(0, "whoosh"), (.9, "thud")]})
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
