"""Episode 19 - POV: You're a bubble in the referee's vanishing spray.
First episode with an AI background plate (open-generative-ai skill, free local SD 1.5 via sd.cpp):
the night-stadium plate sits behind the code-drawn pitch in the hook, free-kick and loop scenes.
No real people, kits, badges or logos. Copy episodes/assets/ep19_plate_stadium.png to <dir>/plate_stadium.png first
(without it the scenes fall back to the plain background). Run: python3 episodes/ep19_vanishing_spray.py <dir> [stills]"""
import os
import rocco_kit as K
from rocco_kit import *

GR1, GR2 = (56, 150, 80), (46, 132, 68); FOAM = (250, 252, 255); FOAM_D = (200, 214, 232)
CAN = (236, 240, 248); CAN_D = (170, 180, 204); BUTANE = (255, 204, 51); WATER = (64, 160, 255)
YEL = (250, 214, 60); REDT = (226, 70, 80); WOOD = (120, 76, 44)

# ---------------- AI background plate (made with open-generative-ai / sd_plate.py) ----------------
PLATE = os.path.join(R.BASE, "plate_stadium.png")
_plate = None
def plate_bg(i, t):
    global _plate
    if i not in PLATE_SCENES or not os.path.exists(PLATE): return None
    if _plate is None: _plate = Image.open(PLATE).convert("RGB").resize((int(W * S * 1.08), int(H * S * 1.08)), Image.LANCZOS)
    dx = int((W * S * .08) * (.5 + .45 * math.sin(2 * math.pi * t / R.TOTAL)))   # returns to its start for the loop; dy = int(H * S * .04)   # slow drift
    return _plate.crop((dx, dy, dx + W * S, dy + H * S))
PLATE_SCENES = {0, 1, 2, 3, 8, 9, 23, 24}

# ---------------- props ----------------
def can(d, x, y, s=1., mood="neutral", t=0., spray=0., a=0., look=(0, 0), xray=0., press=0.):
    """Spray-can character, (x, y) = centre of the body. spray 0..1 = nozzle puff."""
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [(px + 10, py + 14) for px, py in [q(-95, -190), q(95, -190), q(95, 210), q(-95, 210)]], SHADOW)
    poly(d, [q(-95, -190), q(95, -190), q(95, 210), q(-95, 210)], CAN)
    for X0, X1, col in ((-95, -60, CAN_D), (60, 95, (210, 216, 232))): poly(d, [q(X0, -190), q(X1, -190), q(X1, 210), q(X0, 210)], col)
    poly(d, [q(-80, -230), q(80, -230), q(95, -190), q(-95, -190)], CAN_D)
    off = 14 * press
    poly(d, [q(-34, -280 + off), q(34, -280 + off), q(34, -230), q(-34, -230)], CYAN); poly(d, [q(34, -268 + off), q(64, -268 + off), q(64, -252 + off), q(34, -252 + off)], CYAN)
    if xray > 0:   # cutaway: water below, butane on top
        poly(d, [q(-70, -150), q(70, -150), q(70, 190), q(-70, 190)], mix(CAN, DARK, .85 * xray))
        poly(d, [q(-66, -20), q(66, -20), q(66, 186), q(-66, 186)], mix(CAN, WATER, xray))
        poly(d, [q(-66, -146), q(66, -146), q(66, -24), q(-66, -24)], mix(CAN, BUTANE, xray * .85))
        for k in range(7):
            u = (t * .8 + k / 7) % 1; bx, by = q(-40 + (k * 23) % 80, 180 - 190 * u); circ(d, bx, by, 6 * s, fill=mix(WATER, WHITE, .5))
    else:
        poly(d, [q(-70, -110), q(70, -110), q(70, 40), q(-70, 40)], DARK)
        cx, cy = q(0, -35); pface(d, cx, cy, .55 * s, mood, t, look, lid=DARK)
        cx, cy = q(0, 120); label(d, "9.15", cx, cy, 52 * s, mix(CAN_D, DARK, .4))
    if spray > 0:
        nx, ny = q(70, -260 + off)
        for k in range(14):
            u = (t * 2.2 + k / 14) % 1; ang = a + (k % 5 - 2) * .12
            circ(d, nx + 230 * u * s * math.cos(ang), ny + 230 * u * s * math.sin(ang) + 40 * u * u, (10 + 26 * u) * s * spray, fill=mix(FOAM, FOAM_D, u))

def bubble(d, x, y, r, mood="happy", t=0., look=(0, 0), wob=1.):
    """The hero: one foam bubble with the channel's ink face."""
    w = 1 + .03 * math.sin(t * 7) * wob
    circ(d, x + r * .08, y + r * .1, r, fill=SHADOW)
    oval(d, x - r * w, y - r / w, x + r * w, y + r / w, fill=mix(FOAM, CYAN, .12), outline=WHITE, w=max(3, r * .05))
    arc(d, x, y, r * .78, 200, 255, WHITE, max(3, r * .09)); circ(d, x + r * .5, y - r * .52, r * .1, fill=WHITE)
    arc(d, x, y, r * .9, 20, 70, mix(CYAN, PINK, .5), max(2, r * .04))
    oface(d, x, y + r * .1, r * .8, mood, t, look, skin=mix(FOAM, CYAN, .12))

def timer(d, x, y, r, secs, col=ACC, frac=None):
    frac = secs / 60 if frac is None else frac
    circ(d, x, y, r + 10, fill=DARK); arc(d, x, y, r, -90, -90 + 360 * max(.002, frac), col, r * .2)
    label(d, f"{int(math.ceil(secs))}", x, y + 2, r * .82, WHITE)

def foamline(d, pts, life=1., t=0., r=15, seed=3):
    """A line of foam along pts (list of (x, y)); life 1 = fresh, 0 = gone. Bubbles pop at random times."""
    rnd = random.Random(seed)
    for k, (x, y) in enumerate(pts):
        die = rnd.uniform(0, .9)
        if life <= die: continue
        rr = r * (.55 + .45 * min(1, (life - die) / .25)) * rnd.uniform(.8, 1.2)
        circ(d, x + rnd.uniform(-5, 5), y + rnd.uniform(-5, 5), rr, fill=FOAM if k % 3 else FOAM_D)
        if life - die < .05: burst(d, x, y, rr * 2.2, WHITE, 6, t)

# perspective pitch (lower part of the frame, the AI plate shows the stands above it)
H0, Y1 = 820, 1262
def xl(y): return 360 - 520 * (y - H0) / (Y1 - H0)
def xr(y): return 720 + 520 * (y - H0) / (Y1 - H0)
def pitch_persp(d):
    for k in range(9):
        ya = H0 + (Y1 - H0) * (k / 9) ** 1.35; yb = H0 + (Y1 - H0) * ((k + 1) / 9) ** 1.35
        poly(d, [(xl(ya), ya), (xr(ya), ya), (xr(yb), yb), (xl(yb), yb)], GR1 if k % 2 else GR2)
    poly(d, [(xl(H0) - 400, H0 - 8), (xr(H0) + 400, H0 - 8), (xr(H0) + 400, H0), (xl(H0) - 400, H0)], (30, 90, 50))
    line(d, [(xl(H0), H0), (xl(Y1), Y1)], (236, 240, 246), 6); line(d, [(xr(H0), H0), (xr(Y1), Y1)], (236, 240, 246), 6)
    line(d, [(xl(H0), H0), (xr(H0), H0)], (236, 240, 246), 5)
LINE = [(300 + k * 24, 1060 + 6 * math.sin(k * .7)) for k in range(21)]   # the foam line in perspective

RX, RY = 900, 1150
def hook_pose(d, t, life=1., spray=0., cmood="smug", rmood="neutral", secs=None):
    pitch_persp(d)
    circ(d, 220, 1110, 26, fill=WHITE); circ(d, 220, 1110, 10, fill=DARK)   # the ball on the spot
    foamline(d, LINE, life, t)
    can(d, 700, 760, .78, cmood, t, spray, a=-.35)
    raccoon(d, RX, RY, .62, rmood, t)
    timer(d, 160, 500, 70, 60 * life if secs is None else secs)

# top-down free kick
def pitch_top(d, x0=60, y0=430, x1=1020, y1=1240):
    for k in range(6): rrect(d, x0, y0 + (y1 - y0) * k / 6, x1, y0 + (y1 - y0) * (k + 1) / 6, 0, fill=GR1 if k % 2 else GR2)
    line(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], WHITE, 6)
    rrect(d, 270, y0, 810, y0 + 210, 0, outline=WHITE, w=6); rrect(d, 440, y0 - 62, 640, y0, 4, outline=WHITE, w=9)

def player(d, x, y, col, s=1., t=0., push=0.):
    oval(d, x - 36 * s, y + 34 * s, x + 36 * s, y + 56 * s, fill=(30, 100, 54))
    rrect(d, x - 34 * s, y - 22 * s, x + 34 * s, y + 44 * s, 18 * s, fill=col, outline=DARK, w=4); circ(d, x, y - 44 * s, 26 * s, fill=(236, 200, 168), outline=DARK, w=4)

def ball(d, x, y, r=22): circ(d, x, y, r + 4, fill=DARK); circ(d, x, y, r, fill=WHITE); circ(d, x, y, r * .38, fill=DARK)

HEAD = ["", "WATCH", "POOF", "GONE.", "POV: YOU'RE A BUBBLE", "...SUED FIFA?", "PRESS", "BUTANE PUFFS YOU UP", "MARK THE LINE", "STAY BACK",
        "TIME'S UP", "POP!", "POP!", "POP!", "THAT COURT CASE", "HE HELD THE PATENT", "FIFA KEPT USING IT", "2024: FIFA MUST PAY", "HOW MUCH?",
        "STILL BEING DECIDED", "MONDAY'S CASE", "VOTE BELOW", "CASE CRACKED", "NOW...", "10 PACES BACK"]

def court(d, t, lt):
    """Generic courthouse with columns (no real building)."""
    poly(d, [(170, 640), (540, 450), (910, 640)], (214, 206, 190)); rrect(d, 160, 640, 920, 690, 6, fill=(196, 186, 168))
    for k in range(5): rrect(d, 220 + k * 150, 700, 270 + k * 150, 1020, 6, fill=(230, 224, 210))
    rrect(d, 140, 1020, 940, 1070, 6, fill=(196, 186, 168)); rrect(d, 110, 1070, 970, 1110, 6, fill=(170, 160, 142))
    label(d, "COURT", 540, 600, 48, (110, 96, 80))

def gavel_icon(d, x, y, s, a):
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    line(d, [q(0, 0), q(150, 0)], (140, 90, 50), 18 * s); poly(d, [q(150, -48), q(210, -48), q(210, 48), q(150, 48)], WOOD)

def vote(d, lt, off=0.):
    for k, (x, l1, l2, col) in enumerate([(285, "HOTEL", "KEY CARD", PINK), (795, "NOISE-CANCEL", "HEADPHONES", CYAN)]):
        s = pop(lt + off, .1 + k * .35)
        if s <= .05: continue
        hot = int((lt + off) / .45) % 2 == k and lt + off > 1.0; z = s * (1.05 if hot else .97)
        rrect(d, x - 215 * z, 700 - 240 * z, x + 215 * z, 700 + 240 * z, 28, fill=mix(PANEL, col, .28 if hot else .05), outline=col, w=10 if hot else 5)
        if k == 0:
            rrect(d, x - 110, 560, x + 110, 700, 14, fill=WHITE, outline=(180, 186, 200), w=5); rrect(d, x - 110, 586, x + 110, 616, 0, fill=PINK)
        else:
            arc(d, x, 640, 95, 180, 360, WHITE, 20)
            for sd in (-1, 1): rrect(d, x + sd * 95 - 30, 630, x + sd * 95 + 30, 726, 20, fill=col)
        label(d, l1, x, 800, 46 * z, WHITE); label(d, l2, x, 862, 46 * z, col)
    label(d, "VS", 540, 700, 96 * pop(lt + off, .4), ACC, 8); raccoon(d, 540, 1150, .62, "neutral", lt, glass=True)

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 0: can spraying a fresh line, the clock already running
        hook_pose(d, t, 1 - .1 * seg(lt, 0, dur), spray=1 if lt < 1.5 else 0, cmood="smug", rmood="neutral")
    elif i == 1:  # fast-forward the minute
        life = 1 - .7 * ease(seg(lt, 0, dur)); hook_pose(d, t, life, 0, "smug", "suspicious")
        for k in range(2): arrowhead(d, 300 + k * 60, 620, 0, 46, WHITE)
        label(d, "x60", 470, 620, 60, WHITE, 5)
    elif i == 2:
        hook_pose(d, t, .3 * (1 - ease(seg(lt, 0, .45))), 0, "shock", "shock", secs=1)
        for k in range(6): q = seg(lt, 0, .5); burst(d, 300 + k * 90, 1060, 30 + 50 * q, mix(WHITE, BG_TOP, q), 6, lt)
    elif i == 3:
        hook_pose(d, t, 0, 0, "happy", "shock", secs=0); stamp(d, "GONE", 540, 1090, 120, WHITE, pop(lt, 0, .2))
    elif i == 4:
        for k in range(22):   # foam neighbours
            random.seed(k); x = random.uniform(60, 1020); y = random.uniform(980, 1250) - 40 * abs(math.sin(t * 3 + k)); circ(d, x, y, random.uniform(40, 90), fill=mix(FOAM, BG_TOP, .25 + .4 * random.random()))
        by = 800 - 60 * abs(math.sin(lt * 4.2)) * (lt < 1.5)
        bubble(d, 540, by, 230 * pop(lt, 0, .3), "happy" if lt < 1.6 else "shock", t, (math.sin(lt * 3), 0))
        if lt > 1.6: pill(d, "60 SECONDS", 540, 1110, 56, pop(lt, 1.6), ACC, edge=ACC)
        timer(d, 860, 500, 80, 60 - 3 * seg(lt, .4, dur)); pill(d, "POV", 160, 480, 46, 1, WHITE, RED, WHITE)
    elif i == 5:
        bubble(d, 300, 900, 150, "suspicious", t, (1, 0))
        s = pop(lt, .1); rrect(d, 540, 560, 990, 900, 26, fill=DARK, outline=PINK, w=6)
        if s > .5: gavel_icon(d, 590, 640, .75 * s, -.5 + .4 * math.sin(lt * 9)); label(d, "VS", 870, 640, 64, PINK); label(d, "FIFA", 765, 800, 90, WHITE, 5)
    elif i == 6:
        can(d, 520, 860, 1.25, "neutral", t, spray=0, press=ease(seg(lt, .1, .3)))
        paw(d, 1080, 330, 590, 490 + 18 * ease(seg(lt, .1, .3)), 70)
    elif i == 7:
        can(d, 330, 880, 1.15, None, t, spray=.0, xray=ease(seg(lt, 0, .3)), press=1)
        pill(d, "BUTANE GAS", 330, 1140, 40, pop(lt, .25), DARK, BUTANE, WHITE); pill(d, "WATER + FOAMER", 330, 1220, 34, pop(lt, .45), WHITE, WATER, WHITE)
        u = seg(lt, .3, dur)
        for k in range(5):   # droplets leave the nozzle and puff up into bubbles
            q = min(1, max(0, u * 1.4 - k * .12)); x = 420 + 520 * q; y = 610 - 90 * math.sin(q * 3) + k * 40
            if q > 0: circ(d, x, y, 8 + 60 * ease(q), fill=mix(FOAM, CYAN, .12), outline=WHITE, w=4)
        bubble(d, 830, 760, 110 * ease(seg(lt, .6, 1.2)), "shock", t)
    elif i == 8:  # top-down free kick, the line is sprayed 9.15 m from the ball
        pitch_top(d); ball(d, 540, 1100)
        p = ease(seg(lt, .1, .8)); pts = [(300 + 480 * k / 20, 820) for k in range(int(21 * p))]
        foamline(d, pts, 1, t, 14)
        line(d, [(540, 1072), (540, 840)], ACC, 6); arrowhead(d, 540, 836, -math.pi / 2, 24, ACC); arrowhead(d, 540, 1074, math.pi / 2, 24, ACC)
        pill(d, "9.15 M", 640, 960, 46, pop(lt, .3), DARK, ACC, WHITE)
        x = 300 + 480 * p; circ(d, x, 800, 30, fill=(20, 20, 30)); circ(d, x, 790, 20, fill=CAN)   # the spray, top view
    elif i == 9:
        pitch_top(d); ball(d, 540, 1100); foamline(d, [(300 + 24 * k, 820) for k in range(21)], 1, t, 14)
        creep = 70 * math.sin(min(1, lt / .6) * math.pi)
        for k in range(4): player(d, 400 + k * 90, 760 + (creep if k == 2 else 0), REDT, .85, t)
        if lt > .5: pill(d, "BACK!", 760, 940, 50, pop(lt, .5), WHITE, RED, WHITE)
        raccoon(d, 180, 1160, .5, "angry" if .3 < lt < .9 else "judge", t)
    elif i == 10:
        bubble(d, 540, 800, 200, "shock", t, (math.sin(lt * 14) * .6, 0), wob=3)
        timer(d, 860, 500, 80, max(0, 3 - 3 * seg(lt, 0, dur)), RED)
        for k in range(3): circ(d, 260 + k * 280, 1130, 40 + 10 * math.sin(t * 8 + k), fill=mix(FOAM, BG_TOP, .4))
    elif i in (11, 12, 13):
        k0 = i - 11; xs = [(300, 800), (780, 640), (540, 980)]
        for k, (x, y) in enumerate(xs):
            if k < k0: continue
            if k == k0:
                q = seg(lt, 0, .18)
                if q < 1: bubble(d, x, y, 150 * (1 + .25 * q), "shock", t)
                burst(d, x, y, 150 + 140 * q, mix(WHITE, BG_TOP, q * .6), 12, lt * 2)
                for j in range(10): a = j * .628; rr = 160 + 220 * q; circ(d, x + rr * math.cos(a), y + rr * math.sin(a), 12 * (1 - q) + 2, fill=CYAN)
            else: bubble(d, x, y, 120, "shock" if k == k0 + 1 else "sad", t)
        label(d, "POP!", 540, 1180, 130 * pop(lt, 0, .15), WHITE, 8)
    elif i == 14:
        burst(d, 540, 760, 430 * ease(seg(lt, .3, .8)), mix((0, 0, 0), PINK, .6), 16, lt); raccoon(d, 860, 1130, .7, "suspicious", t, glass=True)
    elif i == 15:
        s = pop(lt, 0); rrect(d, 300, 470, 780, 1080, 14, fill=(250, 244, 226), outline=(180, 150, 100), w=6)
        label(d, "PATENT", 540, 540, 66 * s, DARK)
        for k in range(6): rrect(d, 350, 620 + k * 50, 730 - (k % 3) * 60, 640 + k * 50, 6, fill=(200, 186, 160))
        can(d, 540, 960, .38, "happy", t)
        circ(d, 700, 1000, 70 * pop(lt, .4), fill=RED); label(d, "BRAZIL", 700, 1000, 26 * pop(lt, .4), WHITE)
        raccoon(d, 930, 1190, .45, "neutral", t)
    elif i == 16:
        for k in range(8):
            s = pop(lt, k * .12, .2); x = 170 + (k % 4) * 245; y = 640 + (k // 4) * 380
            if s > .05: rrect(d, x - 105 * s, y - 150 * s, x + 105 * s, y + 150 * s, 18, fill=(40, 110, 64), outline=WHITE, w=4); can(d, x, y + 10, .42 * s, "smug", t)
        pill(d, "NO PAYMENT", 540, 1220, 50, pop(lt, 1.0), WHITE, RED, WHITE)
    elif i == 17:
        court(d, t, lt); g = 1 - ease(seg(lt, .6, .75)); gavel_icon(d, 760, 960 - 120 * g, 1.0, -1.1 * g + .05)
        if lt > .75: burst(d, 920, 990, 120 * pop(lt, .75, .15), ACC, 10, lt)
        if lt > 1.8:   # coins rain on the court steps (amount still undecided, so no figure)
            for k in range(16):
                random.seed(k + 90); x = random.uniform(140, 940); y = 380 + ((lt - 1.8) * random.uniform(260, 480) + random.uniform(0, 300)) % 700
                oval(d, x - 26, y - 26 * abs(math.cos(t * 6 + k)), x + 26, y + 26 * abs(math.cos(t * 6 + k)), fill=ACC, outline=(176, 126, 20), w=4)
        stamp(d, "FIFA MUST PAY", 540, 1180, 80, GREEN, pop(lt, .9, .2) * (1 + .04 * math.sin(lt * 10) * (lt > 1.8))); pill(d, "BRAZIL · 2024", 540, 400, 40, pop(lt, .2), DARK, ACC, WHITE)
        raccoon(d, 975, 830, .5, "shock" if lt > .8 else "neutral", t)
    elif i == 18:
        label(d, "$ ? ? ?", 540, 760, 170 * pop(lt, 0, .2) * (1 + .03 * math.sin(lt * 20)), ACC, 9); raccoon(d, 880, 1160, .62, "suspicious", t, glass=True)
    elif i == 19:
        poly(d, [(420, 520), (660, 520), (560, 760), (520, 760)], (190, 225, 250)); poly(d, [(520, 760), (560, 760), (660, 1000), (420, 1000)], (190, 225, 250))
        q = seg(lt, 0, dur); poly(d, [(450 + 70 * q, 560 + 160 * q), (630 - 70 * q, 560 + 160 * q), (545, 740), (535, 740)], ACC)
        poly(d, [(540, 760), (540, 760), (640 - 30 * (1 - q), 990), (440 + 30 * (1 - q), 990)], ACC) if q > .05 else None
        rrect(d, 390, 490, 690, 520, 8, fill=WOOD); rrect(d, 390, 1000, 690, 1030, 8, fill=WOOD); line(d, [(540, 760), (540, 990)], ACC, 4)
        raccoon(d, 860, 1170, .6, "neutral", t)
    elif i in (20, 21):
        vote(d, lt, 0 if i == 20 else 2.0)
        if i == 21: [arrowhead(d, 220 + k * 640, 1060 + 24 * math.sin(lt * 12 + k), math.pi / 2, 60 * pop(lt, 0), ACC) for k in range(2)]
    elif i == 22: cracked(d, lt, t)
    elif i == 23: hook_pose(d, t, 0, 0, "neutral", "happy", secs=60)
    elif i == 24:  # loop: the can swings in and starts the line again -> frame 0
        e = lt > dur - .25; u = ease(seg(lt, 0, dur - .3))
        pitch_persp(d); circ(d, 220, 1110, 26, fill=WHITE); circ(d, 220, 1110, 10, fill=DARK)
        foamline(d, LINE[:int(2 + 19 * seg(lt, dur - .5, dur))] if lt > dur - .5 else [], 1, t)
        can(d, 700 + 400 * (1 - u), 760 - 200 * (1 - u), .78, "smug", 0 if e else t, spray=1 if lt > dur - .5 else 0, a=-.35)
        raccoon(d, RX, RY, .62, "neutral", 0 if e else t); timer(d, 160, 500, 70, 60)

def hiss():
    n = int(1.4 * SR); tt = np.arange(n) / SR; x = np.random.default_rng(21).uniform(-1, 1, n); x = x - R.onepole(x, .5)
    return x * .5 * np.minimum(1, tt / .03) * np.minimum(1, (1.4 - tt) / .2)
def bpop(): a = R.sweep(1200, 300, .06, .03) * .9; b = R.tone(2200, .03, .01) * .3; a[:len(b)] += b; return a
def fizz():
    n = int(.9 * SR); out = np.zeros(n); rng = np.random.default_rng(8)
    for _ in range(40):
        at = int(rng.uniform(0, .85) * n); x = bpop() * rng.uniform(.1, .4); e = min(n, at + len(x)); out[at:e] += x[:e - at]
    return out
def tickfast(): return np.concatenate([np.pad(R.tone(2400, .02, .008) * .5, (0, int(.06 * SR) - int(.02 * SR))) for _ in range(10)])
EV = {0: [(0, "hiss")], 1: [(0, "tickfast")], 2: [(.05, "fizz")], 3: [(0, "thud")], 4: [(0, "boink")], 5: [(.1, "gavel")], 6: [(.12, "click"), (.25, "hiss")],
      7: [(0, "whoosh"), (.6, "pop")], 8: [(.1, "hiss")], 9: [(.5, "whistle")], 10: [(0, "tick"), (.33, "tick"), (.66, "tick")], 11: [(0, "bpop")], 12: [(0, "bpop")], 13: [(0, "bpop")],
      14: [(0, "riser")], 15: [(0, "pop"), (.4, "pop")], 16: [(k * .12, "pop") for k in range(8)], 17: [(.72, "gavel")], 18: [(0, "pop")], 19: [(0, "whoosh")],
      20: [(.1, "pop"), (.45, "pop")], 21: [(0, "pop")], 22: [(.1, "jingle")], 23: [(0, "whoosh")], 24: [(1.0, "hiss")]}
def whistle():
    n = int(.4 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * 2300 * tt + 6 * np.sin(2 * np.pi * 32 * tt)) * np.minimum(1, tt / .02) * np.minimum(1, (.4 - tt) / .05) * .4
K.setup(HEAD, scene, ("HOW DOES THE REFEREE'S", "SPRAY VANISH?"), EV, flash={3, 17}, punch={2: .1, 3: .12, 4: .08, 6: .08, 11: .14, 12: .14, 13: .14, 17: .1, 22: .1},
        shake=[(3, 0, .3), (11, 0, .2), (12, 0, .2), (13, 0, .25), (17, .72, .3)], extra={0: [1.2], 4: [.85, 1.6, 2.3], 17: [.2, .9, 1.8, 2.7, 3.5], 7: [.25, .45, .6], 8: [.3], 15: [.4], 16: [1.0], 20: [.45]},
        badge=("COURT CASE?", 5, 14, 1180, 640), bg=plate_bg,
        sfx={"hiss": hiss, "bpop": bpop, "fizz": fizz, "tickfast": tickfast, "whistle": whistle}, gain={"hiss": .22, "bpop": .5, "fizz": .4, "tickfast": .25, "whistle": .25})
if __name__ == "__main__": K.main()
