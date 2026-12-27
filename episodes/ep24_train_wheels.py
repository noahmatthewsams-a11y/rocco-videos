"""Episode 24 - POV: You're a train wheel (how trains turn with no steering: coned wheels on a solid axle).
Generic train, no railway logos. The wheel taper is drawn exaggerated so it can be seen (labelled on screen).
Asks the vote for Mon Jan 11: noise-cancelling headphones vs the tiny hole in plane windows.
Run: python3 episodes/ep24_train_wheels.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

STEEL = (176, 184, 200); STEEL_D = (110, 118, 136); RAIL = (150, 154, 168); TIE = (110, 76, 50); BALLAST = (70, 66, 72)
TRAIN = (64, 150, 230); TRAIN_D = (30, 90, 160)

# ---------------- front view: wheelset on two rails ----------------
RL, RR, RY, AY = 300, 780, 1010, 760     # rail centres, rail-head top, axle height
def rails_front(d):
    rrect(d, 120, RY + 60, 960, RY + 110, 6, fill=TIE)
    for x in (RL, RR):
        rrect(d, x - 34, RY, x + 34, RY + 26, 6, fill=RAIL); rrect(d, x - 10, RY + 26, x + 10, RY + 54, 0, fill=RAIL); rrect(d, x - 40, RY + 50, x + 40, RY + 62, 4, fill=RAIL)

def wheel_front(d, xc, side, dx=0., hl=False, glow=None):
    """Cross-section of one coned wheel. side -1 = left wheel, +1 = right wheel. Flange is on the inside (toward the middle)."""
    x = xc + dx; inn = -side   # direction toward the middle
    xo, xi = x - inn * 80, x + inn * 60   # outer edge, inner (flange-side) edge of the tread
    yo, yi = RY - 26, RY + 4               # tread: higher (thin) at the outside, lower (fat) at the flange side: exaggerated cone
    pts = [(xo, AY - 40), (xi + inn * 26, AY - 40), (xi + inn * 26, RY + 36), (xi, RY + 36), (xi, yi), (xo, yo)]
    poly(d, pts, STEEL); line(d, [(xo, yo), (xi, yi)], glow or STEEL_D, 8)
    if hl:   # contact point and the rolling radius at that point
        u = (xc - xo) / (xi - xo); u = max(0, min(1, u)); cy = yo + (yi - yo) * u
        circ(d, xc, cy, 16, fill=ACC); line(d, [(xc, AY), (xc, cy)], ACC, 6)
    return xo, xi

def wheelset(d, dx=0., hl=False, t=0., mood=None, glowL=None, glowR=None):
    rrect(d, RL - 120 + dx, AY - 18, RR + 120 + dx, AY + 18, 9, fill=STEEL_D)   # solid axle
    wheel_front(d, RL, -1, dx, hl, glowL); wheel_front(d, RR, 1, dx, hl, glowR)
    if mood: oface(d, 540 + dx, AY - 110, 70, mood, t, skin=STEEL)

# ---------------- wheel characters (side view) ----------------
def wheel_char(d, x, y, r, mood="neutral", t=0., spin=0., col=STEEL, look=(0, 0)):
    circ(d, x + 8, y + 10, r, fill=SHADOW); circ(d, x, y, r, fill=col, outline=STEEL_D, w=8); circ(d, x, y, r * .86, outline=STEEL_D, w=4)
    for k in range(6):
        a = spin + k * math.pi / 3; circ(d, x + r * .7 * math.cos(a), y + r * .7 * math.sin(a), r * .06, fill=STEEL_D)
    oface(d, x, y, r * .62, mood, t, look, skin=col)

# ---------------- top view: curve ----------------
CX, CY = 960, 1240
def curve(d, rin=470, rout=590, prog=1., hl_out=0.):
    for rr in range(rin - 40, rout + 60, 34): pass
    for k in range(18):
        a = math.pi + (math.pi / 2) * k / 17
        line(d, [(CX + (rin - 40) * math.cos(a), CY + (rin - 40) * math.sin(a)), (CX + (rout + 40) * math.cos(a), CY + (rout + 40) * math.sin(a))], TIE, 16)
    for rr, col in ((rin, RAIL), (rout, mix(RAIL, ACC, hl_out))):
        pts = [(CX + rr * math.cos(math.pi + (math.pi / 2) * k / 40 * prog), CY + rr * math.sin(math.pi + (math.pi / 2) * k / 40 * prog)) for k in range(41)]
        line(d, pts, col, 10)
def car_on_curve(d, u, rmid=530, s=1.):
    a = math.pi + (math.pi / 2) * u; x, y = CX + rmid * math.cos(a), CY + rmid * math.sin(a); h = a + math.pi / 2
    pts = [rot(x + dx, y + dy, x, y, h) for dx, dy in ((-120 * s, -60 * s), (120 * s, -60 * s), (120 * s, 60 * s), (-120 * s, 60 * s))]
    poly(d, [(px + 8, py + 10) for px, py in pts], SHADOW); poly(d, pts, TRAIN)
    pts2 = [rot(x + dx, y + dy, x, y, h) for dx, dy in ((-100 * s, -40 * s), (100 * s, -40 * s), (100 * s, 40 * s), (-100 * s, 40 * s))]; poly(d, pts2, TRAIN_D)

def train_side(d, x, y, s=1., t=0.):
    rrect(d, x - 300 * s, y - 220 * s, x + 300 * s, y + 40 * s, 30 * s, fill=TRAIN, outline=TRAIN_D, w=6)
    for k in range(4): rrect(d, x - 260 * s + k * 135 * s, y - 180 * s, x - 160 * s + k * 135 * s, y - 90 * s, 12 * s, fill=(200, 230, 255))
    rrect(d, x - 300 * s, y - 40 * s, x + 300 * s, y - 10 * s, 0, fill=ACC)
    for wx in (-200, -110, 110, 200): circ(d, x + wx * s, y + 70 * s, 42 * s, fill=STEEL, outline=STEEL_D, w=6); circ(d, x + wx * s, y + 70 * s, 10 * s, fill=STEEL_D)

def vote(d, lt, off=0.):
    for k, (x, l1, l2, col) in enumerate([(285, "NOISE-CANCEL", "HEADPHONES", CYAN), (795, "PLANE WINDOW", "TINY HOLE", PINK)]):
        s = pop(lt + off, .1 + k * .35)
        if s <= .05: continue
        hot = int((lt + off) / .45) % 2 == k and lt + off > 1.0; z = s * (1.05 if hot else .97)
        rrect(d, x - 215 * z, 700 - 240 * z, x + 215 * z, 700 + 240 * z, 28, fill=mix(PANEL, col, .28 if hot else .05), outline=col, w=10 if hot else 5)
        if k == 0:
            arc(d, x, 640, 95, 180, 360, WHITE, 20)
            for sd in (-1, 1): rrect(d, x + sd * 95 - 30, 630, x + sd * 95 + 30, 726, 20, fill=col)
        else:
            rrect(d, x - 85, 540, x + 85, 740, 70, fill=(220, 226, 236), outline=(150, 156, 170), w=8); rrect(d, x - 60, 565, x + 60, 715, 55, fill=(130, 190, 240))
            circ(d, x, 690, 7, fill=DARK)
        label(d, l1, x, 800, 42 * z, WHITE); label(d, l2, x, 862, 46 * z, col)
    label(d, "VS", 540, 700, 96 * pop(lt + off, .4), ACC, 8); raccoon(d, 540, 1150, .62, "neutral", lt, glass=True)

# ---------------- hook ----------------
def hook_pose(d, t, u=0., inset=0., rmood="neutral"):
    curve(d); car_on_curve(d, u)
    if inset > .02:   # magnifier on the wheel: it's a cone
        s = inset; cx, cy = 330, 640
        circ(d, cx, cy, 190 * s, fill=DARK, outline=WHITE, w=10)
        if s > .6:
            poly(d, [(cx - 110, cy - 60), (cx + 110, cy - 60), (cx + 110, cy + 30), (cx + 60, cy + 30), (cx + 60, cy + 80), (cx + 30, cy + 80), (cx + 30, cy + 70), (cx - 110, cy + 40)], STEEL)
            line(d, [(cx - 110, cy + 40), (cx + 30, cy + 70)], ACC, 8)
        line(d, [(cx + 135 * s, cy + 135 * s), (cx + 230 * s, cy + 230 * s)], (140, 90, 50), 26 * s)
    raccoon(d, 830, 1150, .55, rmood, t, glass=True)

HEAD = ["", "LOOK CLOSER", "THE WHEELS ARE CONES", "POV: YOU'RE A TRAIN WHEEL", "TURNING? IMPOSSIBLE?", "ONE SOLID AXLE", "SAME SPIN",
        "THE OUTSIDE RAIL IS LONGER", "THE TRAIN SLIDES OUT", "OUTSIDE: FAT PART", "BIGGER CIRCLE", "INSIDE: THIN PART", "SAME SPIN, DIFFERENT DISTANCE",
        "IT STEERS ITSELF", "THE SLOPE?", "ABOUT 1 IN 20", "THAT SQUEAL?", "FLANGES: KEEPING YOU ON", "MONDAY'S CASE", "VOTE BELOW", "CASE CRACKED", "NOW...",
        "LOOK AT THE WHEELS"]

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 0: the car already rounding the bend; at 1.5 s a magnifier shows the coned tread
        hook_pose(d, t, .1 + .25 * seg(lt, 0, dur), ease(seg(lt, 1.5, 1.9)), "neutral" if lt < 1.5 else "shock")
        if lt > 1.9: pill(d, "A CONE?!", 330, 900, 48, pop(lt, 1.9), DARK, ACC, ACC)
    elif i == 1:
        train_side(d, 540, 900, 1.0, t); s = ease(seg(lt, 0, .5)); circ(d, 540 - 110 * s + 110, 970, 120 * s, outline=WHITE, w=10)
    elif i == 2:
        rails_front(d); wheelset(d, 0, False, t, None, ACC, ACC)
        label(d, "CONES", 540, 560, 110 * pop(lt, .3), ACC, 8); label(d, "(SLOPE EXAGGERATED)", 540, 1130, 32, MUTED)
        for x, sd in ((RL, -1), (RR, 1)): arrowhead(d, x - sd * 10, RY - 70, math.pi / 2, 30 * pop(lt, .5), ACC)
    elif i == 3:   # the two wheel characters joined by the axle
        rrect(d, 260, 840, 820, 880, 14, fill=STEEL_D)
        hop = 40 * abs(math.sin(lt * 5)) * (lt > 1.2)
        wheel_char(d, 270, 860 - hop, 170 * pop(lt, 0, .3), "happy" if lt < 1.2 else "shock", t, t * 3); wheel_char(d, 810, 860 - hop, 170 * pop(lt, .15, .3), "happy" if lt < 1.2 else "shock", t, t * 3)
        if lt > 1.3: pill(d, "STUCK TOGETHER", 540, 1120, 48, pop(lt, 1.3), WHITE, RED, WHITE)
        pill(d, "POV", 160, 480, 46, 1, WHITE, RED, WHITE); label(d, "TWINS", 540, 640, 64 * pop(lt, .5), ACC, 6)
    elif i == 4:
        curve(d, prog=ease(seg(lt, 0, .8)))
        wheel_char(d, 300, 640, 110, "shock", t); wheel_char(d, 560, 640, 110, "shock", t); rrect(d, 300, 630, 560, 650, 8, fill=STEEL_D)
        label(d, "?!", 760, 560, 110 * pop(lt, .4), PINK, 8)
    elif i == 5:
        rails_front(d); g = .5 + .5 * math.sin(lt * 10); wheelset(d, 0, False, t)
        rrect(d, RL - 120, AY - 18, RR + 120, AY + 18, 9, fill=mix(STEEL_D, ACC, g)); label(d, "SOLID", 540, AY - 60, 50 * pop(lt, .1), ACC, 6)
    elif i == 6:   # same spin: two wheels, one counter
        for x in (300, 780): wheel_char(d, x, 840, 160, "neutral", t, lt * 6)
        rrect(d, 300, 830, 780, 850, 8, fill=STEEL_D)
        n = int(lt * 4) + 1; label(d, f"{n} TURN{'S' if n > 1 else ''}", 300, 1060, 44, WHITE, 5); label(d, f"{n} TURN{'S' if n > 1 else ''}", 780, 1060, 44, WHITE, 5)
    elif i == 7:   # outside rail is longer
        curve(d, hl_out=ease(seg(lt, .4, .8)))
        pill(d, "INSIDE", 620, 1000, 40, pop(lt, .2), WHITE, PANEL, CYAN); pill(d, "OUTSIDE: LONGER", 360, 560, 46, pop(lt, .6), DARK, ACC, ACC)
        car_on_curve(d, .1 + .4 * seg(lt, 0, dur))
    elif i == 8:   # wheelset slides outward (to the right = outside of this curve)
        rails_front(d); dx = 34 * ease(seg(lt, .2, .8)); wheelset(d, dx, False, t)
        arrowhead(d, 900 + dx, 600, 0, 60 * pop(lt, .1), ACC); line(d, [(620, 600), (880 + dx, 600)], ACC, 14)
        label(d, "OUTSIDE", 840, 520, 40, ACC, 5)
    elif i in (9, 10, 11):   # rolling radius: the outer wheel rides fat, the inner rides thin
        rails_front(d); wheelset(d, 34, True, t)
        if i in (9, 10): circ(d, RR, RY - 40, 36 * pop(lt, 0), outline=ACC, w=8); label(d, "FAT", RR + 120, 900, 54 * pop(lt, .1), ACC, 6)
        if i == 10:
            r = 120 + 50 * ease(seg(lt, 0, .5)); circ(d, 820, 600, r, outline=ACC, w=10); label(d, "BIG", 820, 600, 50, ACC, 6)
        if i == 11: circ(d, RL, RY - 20, 36 * pop(lt, 0), outline=CYAN, w=8); label(d, "THIN", RL - 120, 900, 54 * pop(lt, .1), CYAN, 6); label(d, "FAT", RR + 120, 900, 54, ACC, 6)
    elif i == 12:   # same spin, different distance: two circles roll down two tracks
        u = ease(seg(lt, 0, dur * .9))
        for y, r, col in ((640, 120, ACC), (1000, 90, CYAN)):
            line(d, [(100, y + r), (1000, y + r)], RAIL, 8); x = 140 + r + 2 * math.pi * r * u * .95
            wheel_char(d, x, y, r, "happy", t, u * 2 * math.pi, look=(1, 0)); line(d, [(140 + r, y + r + 20), (x, y + r + 20)], col, 10)
        label(d, "SAME SPIN", 540, 1180, 44, WHITE, 5)
    elif i == 13:
        curve(d); car_on_curve(d, ease(seg(lt, 0, dur)) * .9 + .05); check(d, 300, 620, 90 * pop(lt, .4, .2))
    elif i in (14, 15):   # the slope: about 1 in 20 (drawn steeper so it can be seen)
        poly(d, [(200, 1000), (900, 1000), (900, 860)], STEEL); line(d, [(200, 1000), (900, 860)], ACC, 10)
        if i == 15:
            label(d, "20", 550, 1060, 70 * pop(lt, 0), WHITE, 6); label(d, "1", 960, 930, 70 * pop(lt, .15), WHITE, 6)
            label(d, "1 IN 20", 540, 620, 120 * pop(lt, .3), ACC, 8)
        else: label(d, "?", 540, 640, 160 * pop(lt, .1), ACC, 8)
        raccoon(d, 220, 1160, .42, "suspicious", t, glass=True)
    elif i == 16:   # squeal
        train_side(d, 540, 960, .9, t)
        for k in range(3): u = (lt * 1.5 + k / 3) % 1; arc(d, 540, 1020, 80 + 260 * u, 200, 340, mix(PINK, BG_TOP, u), 10)
        label(d, "SQUEEE", 540, 560, 100 * pop(lt, .2) * (1 + .05 * math.sin(lt * 30)), PINK, 8)
    elif i == 17:   # flange rubbing the side of the rail, with sparks
        rails_front(d); wheelset(d, 52 + 3 * math.sin(lt * 40), False, t)
        fx = RR - 8
        for k in range(8): random.seed(k + int(lt * 12)); a = random.uniform(-.6, .6); r = random.uniform(30, 120); line(d, [(fx, RY + 20), (fx + r * math.cos(a), RY + 20 + r * math.sin(a))], ACC, 5)
        pill(d, "FLANGE", RR + 140, 1100, 44, pop(lt, .2), DARK, ACC, ACC); label(d, "KEEPS YOU ON", 540, 560, 64 * pop(lt, .5), WHITE, 6)
    elif i in (18, 19):
        vote(d, lt, 0 if i == 18 else 3.3)
        if i == 19: [arrowhead(d, 220 + k * 640, 1060 + 24 * math.sin(lt * 12 + k), math.pi / 2, 60 * pop(lt, 0), ACC) for k in range(2)]
    elif i == 20: cracked(d, lt, t)
    elif i == 21: hook_pose(d, t, .1, 0, "happy")
    elif i == 22:
        e = lt > dur - .2; hook_pose(d, 0 if e else t, .1, 0, "neutral")

def clack(): a = R.onepole(R.noise(.05, .015), .6); return np.concatenate([a, np.zeros(int(.12 * SR)), a * .8])
def squeal():
    n = int(.3 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (3100 + 140 * np.sin(2 * np.pi * 9 * tt)) * tt) * .25 * np.minimum(1, tt / .05) * np.minimum(1, (.3 - tt) / .1)
EV = {0: [(0, "clack"), (.8, "clack"), (1.5, "whoosh")], 1: [(0, "whoosh")], 2: [(.3, "ding")], 3: [(0, "pop"), (.15, "pop")], 4: [(.4, "boink")],
      5: [(.1, "zap")], 6: [(k * .25, "tick") for k in range(4)], 7: [(.6, "pop")], 8: [(.2, "whoosh")], 9: [(0, "pop")], 10: [(0, "pop")], 11: [(0, "pop")],
      12: [(0, "whoosh")], 13: [(.4, "ding")], 14: [(0, "pop")], 15: [(.3, "thud")], 16: [(1.1, "squeal")], 17: [], 18: [(.1, "pop"), (.45, "pop")],
      19: [(0, "pop")], 20: [(.1, "jingle")], 21: [(0, "whoosh")], 22: [(.1, "clack")]}
def clank(): return R.tone(900, .12, .05) * .6 + R.tone(1400, .12, .04) * .3
K.setup(HEAD, scene, ("HOW DO TRAINS TURN", "WITH NO STEERING?"), EV, flash={2, 13, 15}, punch={1: .1, 2: .12, 3: .08, 8: .08, 10: .1, 13: .1, 15: .12, 17: .1, 20: .1},
        shake=[(17, 0, .5), (15, .3, .2)], extra={0: [1.5, 1.9], 7: [.6, 1.4], 12: [.5, 1.0], 17: [.5, 1.2], 18: [.45, 1.4, 2.4]},
        badge=("HOW YOU TURN", 4, 12, 1160, 450), overlay=K.zoom_beats({3: [1.3], 18: [2.0, 2.8]}),
        sfx={"clack": clack, "squeal": squeal, "clank": clank}, gain={"clack": .35, "squeal": .2, "clank": .3})
if __name__ == "__main__": K.main()
