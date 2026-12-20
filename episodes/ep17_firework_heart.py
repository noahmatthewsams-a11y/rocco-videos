"""Episode 17 - Satisfying Mode: How do fireworks draw a heart?
Run: python3 episodes/ep17_firework_heart.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

NIGHT = (16, 14, 40); CARD = (206, 166, 112); CARD_D = (160, 120, 74); PAPER = (214, 180, 130); POWDER = (40, 42, 54)
REDS = (255, 70, 90); BLUES = (90, 170, 255); SPARK = (255, 214, 120)
SKYY = 1130

def skyline(d, t):
    for k in range(10):
        hh = 70 + (k * 53) % 130; rrect(d, k * 112 - 10, SKYY - hh, k * 112 + 88, SKYY + 10, 0, fill=NIGHT)
        for j in range(6):
            if (k * 7 + j * 3) % 4: rrect(d, k * 112 + 8 + (j % 3) * 26, SKYY - hh + 18 + (j // 3) * 34, k * 112 + 20 + (j % 3) * 26, SKYY - hh + 34 + (j // 3) * 34, 2, fill=mix(NIGHT, ACC, .75))
    rrect(d, 0, SKYY, 1080, 1262, 0, fill=NIGHT)

def glow(d, x, y, r, col, k=1.):
    circ(d, x, y, r * 2.1, fill=mix(BG_TOP, col, .3 * k)); circ(d, x, y, r * 1.45, fill=mix(BG_TOP, col, .85 * k)); circ(d, x, y, r * .85, fill=mix(BG_TOP, mix(col, WHITE, .7), k))

def heartburst(d, cx, cy, s, q, t, fade=0., sx=1., a=0., n=44, cols=(REDS, PINK), tails=True, r=11):
    """Heart of burning stars at growth q (0..1). sx squeezes it to show the side view."""
    if q <= 0: return
    k_ = 1 - fade; pts = heart_pts(cx, cy + 60 * fade ** 2, s * q / 17, n, sx, a)
    if tails:
        for k, (x, y) in enumerate(pts):
            u = .72 + .18 * q; line(d, [(cx + (x - cx) * u, cy + (y - cy) * u + 6), (x, y)], mix(BG_TOP, cols[k % len(cols)], .45 * k_), max(3, r * .6))
    for k, (x, y) in enumerate(pts): glow(d, x, y, r * (1 + .25 * math.sin(t * 22 + k * 2.1)), cols[k % len(cols)], k_)

def ringburst(d, cx, cy, s, q, t, col, fade=0., n=26):
    for k in range(n):
        a = k * 2 * math.pi / n; rr = s * q * (1 if k % 2 else .62); x, y = cx + rr * math.cos(a), cy + rr * math.sin(a) + 50 * fade ** 2
        line(d, [(cx + rr * .7 * math.cos(a), cy + rr * .7 * math.sin(a)), (x, y)], mix(BG_TOP, col, .45 * (1 - fade)), 5); circ(d, x, y, 9, fill=mix(BG_TOP, mix(col, WHITE, .3), 1 - fade))

def star(d, x, y, r, col, lit=0., face=None, t=0.):
    """A 'star' pellet."""
    if lit: circ(d, x, y, r * (1.7 + .12 * math.sin(t * 25)), fill=mix(BG_TOP, col, .35 * lit)); circ(d, x, y, r * 1.3, fill=mix(BG_TOP, col, .6 * lit))
    circ(d, x + r * .1, y + r * .14, r, fill=SHADOW) if r > 40 else None
    circ(d, x, y, r, fill=mix(mix(col, POWDER, .55), col, lit), outline=mix(col, DARK, .5), w=max(2, r * .08))
    if r > 40:
        random.seed(5)
        for _ in range(16): a = random.uniform(0, 6.28); q = r * random.uniform(.1, .85); circ(d, x + q * math.cos(a), y + q * math.sin(a), r * .05, fill=mix(col, DARK, .45 if not lit else .2))
    else: arc(d, x, y, r * .6, 200, 270, mix(col, WHITE, .6), max(2, r * .16))
    if face: oface(d, x, y, r * .95, face, t, skin=col)

def shell(d, cx, cy, r, t, n_in=40, total=40, open_=1., heart_on=True, fuse=1., spark=False, jig=0., lit=0.):
    """Cutaway aerial shell: paper ball, powder, cardboard with the heart of stars, fuse."""
    cx += jig * 7 * math.sin(t * 60)
    if fuse > 0:
        pts = [(cx + 40 * math.sin(k * .5), cy - r - k * 14 * r / 300) for k in range(int(12 * fuse) + 2)]; line(d, pts, (226, 218, 196), 14)
        if spark:
            x, y = pts[-1]; burst(d, x, y, 46 + 12 * math.sin(t * 60), SPARK, 9, t * 9); circ(d, x, y, 17, fill=WHITE)
    circ(d, cx + 12, cy + 18, r, fill=SHADOW); circ(d, cx, cy, r, fill=PAPER, outline=CARD_D, w=8)
    for k in range(-2, 3): arc(d, cx, cy, r * (1 - abs(k) * .12), 20 + k * 60, 60 + k * 60, CARD_D, 4)
    if open_ > 0:
        R_ = r * .87 * open_; circ(d, cx, cy, R_, fill=POWDER, outline=CARD_D, w=6); random.seed(8)
        for _ in range(80):
            a = random.uniform(0, 6.28); q = R_ * .95 * math.sqrt(random.random()); circ(d, cx + q * math.cos(a), cy + q * math.sin(a), 5, fill=(66, 68, 84))
        s = r * .62
        if heart_on:
            poly(d, heart_pts(cx, cy, s * 1.26 / 17 * open_), CARD_D); poly(d, heart_pts(cx, cy, s * 1.2 / 17 * open_), CARD)
        pts = heart_pts(cx, cy, s / 17 * open_, total)
        for k in range(min(total, int(n_in))): star(d, pts[k][0], pts[k][1], r * .062, REDS if k % 2 else PINK, lit, t=t)
        if n_in < total and n_in > 0:
            k = int(n_in); u = n_in - k; x, y = pts[min(k, total - 1)]; star(d, x, y - 130 * (1 - ease(u)), r * .07, REDS, 0, t=t)

def tile(d, x, y, s, sym, name, num, col):
    if s <= .05: return
    rrect(d, x - 120 * s, y - 130 * s, x + 120 * s, y + 130 * s, 18, fill=DARK, outline=col, w=9); label(d, num, x - 78 * s, y - 92 * s, 34 * s, MUTED); label(d, sym, x, y - 8 * s, 130 * s, col); label(d, name, x, y + 92 * s, 32 * s, WHITE)

HX, HY = 520, 730; Q0 = .74
def hook_pose(d, t, q, fade=0., rmood="happy"):
    if q < .5 and q > 0: circ(d, HX, HY, 130 * (1 - q * 1.6), fill=mix(BG_TOP, SPARK, .5 * (1 - q)))
    heartburst(d, HX, HY, 345, q, t, fade, r=13); skyline(d, 0); raccoon(d, 880, 1140, .72, rmood, t)

def mortar(d, x, y):
    rrect(d, x - 78, y - 250, x + 78, y, 10, fill=(70, 78, 104), outline=(34, 40, 60), w=7); oval(d, x - 78, y - 272, x + 78, y - 228, fill=(26, 30, 46), outline=(110, 118, 142), w=6)
    rrect(d, x - 130, y - 20, x + 130, y + 24, 8, fill=(120, 88, 56))

HEAD = ["", "ALREADY INSIDE", "STARS ON CARDBOARD", "RED?", "STRONTIUM", "BLUE?", "COPPER", "LIGHT IT", "THE BLAST", "SAME SHAPE", "JUST GIANT", "FROM THE SIDE?", "JUST A LINE",
        "SO FIRE SEVERAL", "TOMORROW: A PULSE?", "CASE CRACKED", "HAPPY NEW YEAR", "LOOK UP..."]

def scene(i, d, lt, dur, t):
    if i == 0:
        q = Q0 + (1 - Q0) * (1 - math.exp(-lt * 3.4)); hook_pose(d, t, q * (1 + .02 * lt), .55 * seg(lt, 1.5, 2.15), "happy" if lt < 1.2 else "shock")
        for k in range(16):   # falling glitter
            random.seed(k); x = HX + random.uniform(-300, 300); y = HY + random.uniform(-150, 160) + lt * random.uniform(60, 190); circ(d, x, y, 4 + 3 * math.sin(t * 20 + k), fill=SPARK) if lt > .25 else None
    elif i == 1:   # rewind: the burst shrinks back into the shell
        u = ease(seg(lt, 0, .55)); r = 310 * back(seg(lt, .3, .7))
        if u < 1: heartburst(d, 540, 800, 330, 1 - .75 * u, t)
        if r > 4: shell(d, 540, 820, r, t, 40, 40, ease(seg(lt, .65, 1.0)))
        if lt < .6: label(d, "<<", 180, 480, 130, CYAN, 6)
        if lt > 1.2: raccoon(d, 920, 1180, .55 * pop(lt, 1.2), "shock", t, glass=True)
    elif i == 2:
        n = min(40, 40 * seg(lt, .05, 2.3)); shell(d, 540, 820, 350, t, n, 40, 1.)
        if lt > 2.35:
            for k, (x, y) in enumerate(heart_pts(540, 820, 350 * .62 / 17, 40)):
                g = math.exp(-((lt - 2.35) * 7 - k / 40 * 3) ** 2 * 3)
                if g > .15: circ(d, x, y, 34 * g, fill=WHITE)
        pill(d, "STAR", 180, 560, 46, pop(lt, .5), ACC, edge=ACC); line(d, [(230, 590), (340, 690)], ACC, 6) if lt > .7 else None
        raccoon(d, 930, 1190, .5, "happy", t)
    elif i in (3, 4, 5, 6):
        red = i < 5; col = REDS if red else BLUES; on = i in (4, 6); s = pop(lt, 0) if not on else 1
        for k in range(26):   # sparks
            if on: random.seed(k + int(t * 12) * 31); a = random.uniform(0, 6.28); q = random.uniform(190, 400); circ(d, 430 + q * math.cos(a), 810 + q * math.sin(a), random.uniform(4, 10), fill=mix(col, WHITE, .4))
        star(d, 430, 810, 190 * s * (1 + (.03 * math.sin(t * 30) if on else 0)), col, ease(seg(lt, 0, .12)) if on else 0, "happy" if on else "neutral", t)
        tile(d, 850, 640, pop(lt, .02) if on else 0, "Sr" if red else "Cu", "STRONTIUM" if red else "COPPER", "38" if red else "29", col)
        if not on: label(d, "?", 850, 640, 190 * pop(lt, .05), col, 8)
        raccoon(d, 900, 1180, .55, "happy" if on else "suspicious", t)
    elif i == 7:
        if lt < 1.05:   # fuse burns down to the shell
            f = 1 - ease(seg(lt, .1, 1.0)) * .95; shell(d, 540, 860, 270, t, 40, 40, .0, fuse=f * 1.5, spark=True, jig=.5 * seg(lt, .6, 1)); oface(d, 540, 860, 230, "shock" if lt > .5 else "neutral", t, (0, -1), skin=PAPER)
        else:           # launch
            v = lt - 1.05; skyline(d, t); mortar(d, 430, 1180); u = ease(seg(v, 0, 1.25)); y = 930 - 560 * u; x = 430 + 70 * u
            if v < .4: burst(d, 430, 920, 240 * pop(v, 0, .2), SPARK, 12, v); [circ(d, 430 + 60 * math.cos(k) * (1 + 3 * v), 930 - 30 * k * v, 46 * (1 - v), fill=(150, 150, 170)) for k in range(7)]
            for k in range(16): q = k / 16; circ(d, x - 70 * q * u + 7 * math.sin(k * 3 + t * 30), y + 40 + 420 * q * u, 15 * (1 - q) + 3, fill=mix(SPARK, BG_TOP, q))
            circ(d, x, y, 36, fill=PAPER, outline=CARD_D, w=5)
        if lt > 1.05: pill(d, "PROS ONLY", 800, 480, 44, pop(lt, 1.2), WHITE, edge=RED)
        raccoon(d, 890, 1160, .62, "shock", t)
    elif i == 8:   # slow motion: charge pushes every star straight out
        u = ease(seg(lt, .1, 1.9)); s = 190 + 150 * u; cx, cy = 540, 800
        for k in range(3): q = (u * 1.4 + k * .18); circ(d, cx, cy, 60 + 330 * q, outline=mix(SPARK, BG_TOP, min(1, q)), w=14 * max(.1, 1 - q)) if q < 1 else None
        burst(d, cx, cy, 120 + 60 * math.sin(lt * 8), SPARK, 14, lt); circ(d, cx, cy, 64 * (1 - .4 * u), fill=WHITE)
        for k in range(10):   # shell fragments
            a = k * .628 + .2; rr = 300 + 260 * u; x, y = cx + rr * math.cos(a), cy + rr * math.sin(a); poly(d, [rot(x + X, y + Y, x, y, a + lt * 2) for X, Y in ((-26, -14), (26, -10), (18, 16), (-22, 12))], PAPER)
        pts = heart_pts(cx, cy, s / 17, 28)
        for k, (x, y) in enumerate(pts):
            a = math.atan2(y - cy, x - cx); star(d, x, y, 17, REDS if k % 2 else PINK, 1, t=t)
            if k % 4 == 0: line(d, [(x + 26 * math.cos(a), y + 26 * math.sin(a)), (x + 66 * math.cos(a), y + 66 * math.sin(a))], CYAN, 8); arrowhead(d, x + 76 * math.cos(a), y + 76 * math.sin(a), a, 22, CYAN)
        pill(d, "SLOW MOTION", 200, 480, 36, pop(lt, .1), CYAN)
    elif i == 9:
        skyline(d, t); shell(d, 260, 800, 150 * pop(lt, 0, .2), t, 30, 30, 1, fuse=.3); label(d, "=", 520, 800, 130 * pop(lt, .15), ACC, 7); heartburst(d, 800, 790, 190, .4 + .6 * ease(seg(lt, .1, .5)), t)
    elif i == 10:
        q = ease(seg(lt, 0, .5)); heartburst(d, 540, 800, 420, .45 + .55 * q, t, .6 * seg(lt, 1.0, 1.6), n=60, r=15); skyline(d, t)
        raccoon(d, 540, 1180, .4, "shock", t)
        if lt > .35: pill(d, "SHELL: THIS BIG", 250, 1075, 30, pop(lt, .5), WHITE, edge=PINK); circ(d, 440, 1120, 9, fill=PAPER)
    elif i in (11, 12):
        tt = lt if i == 11 else lt + 1.0; a = ease(seg(tt, .1, 1.1)) * math.pi / 2; sx = max(.03, abs(math.cos(a)))
        heartburst(d, 540, 760, 330, 1, t, .25 * seg(tt, 1.6, 2.3), sx=sx, tails=False, r=12); skyline(d, t)
        for sd in (-1, 1):   # rotation cue
            if i == 11: aa = lt * 3; arc(d, 540 + sd * 400, 760, 60, 200 if sd < 0 else -20, 340 if sd < 0 else 160, CYAN, 12)
        if i == 12: stamp(d, "A LINE?!", 540, 1030, 96, RED, pop(lt, .05, .22))
        raccoon(d, 880, 1150, .68, "suspicious" if i == 11 else "sad", t)
    elif i == 13:
        shots = [(.1, 170, 600, 130, .12, .5), (.6, 915, 560, 130, .45, -.5), (1.1, 540, 730, 235, 1., 0), (1.9, 150, 900, 100, .7, .8), (2.1, 940, 860, 100, .3, .2)]
        for at, x, y, s, sx, a in shots:
            v = lt - at
            if v < 0: 
                w = seg(lt, at - .35, at); 
                if 0 < w < 1: line(d, [(x, 1130 + (y - 1130) * w + 80), (x, 1130 + (y - 1130) * w)], mix(BG_TOP, SPARK, .7), 8)
                continue
            heartburst(d, x, y, s, 1 - math.exp(-v * 5), t, .5 * seg(v, 1.3, 2.4), sx=sx, a=a, n=34, r=9, cols=(REDS, PINK) if sx == 1 else ((BLUES, CYAN) if x < 500 else (ACC, SPARK)))
        skyline(d, t)
        if lt > 1.5: arc(d, 540, 730, 290, -90, -90 + 360 * ease(seg(lt, 1.5, 1.9)), GREEN, 13); check(d, 770, 470, 90, GREEN, seg(lt, 1.85, 2.1))
        raccoon(d, 890, 1150, .65, "happy" if lt > 1.1 else "neutral", t)
    elif i == 14:
        b = 1 + .03 * math.sin(lt * 14); c0 = [(540 + 330 * math.cos(math.radians(a)) * b, 560 + 330 * math.sin(math.radians(a)) * b) for a in range(20, 161, 7)]; c1 = [(540 + 270 * math.cos(math.radians(a)) * b, 500 + 215 * math.sin(math.radians(a)) * b) for a in range(160, 19, -7)]
        poly(d, [(x, y + 12) for x, y in c0 + c1], SHADOW); poly(d, c0 + c1, ACC); circ(d, c0[0][0] - 8, c0[0][1] - 16, 22, fill=(110, 80, 30)); circ(d, c0[-1][0] + 8, c0[-1][1] - 16, 22, fill=(110, 80, 30))
        oface(d, 540, 800, 105, "happy", t, skin=ACC); pts = []
        for k in range(101): q = k / 100; e = (q * 3 - lt * 1.5) % 1; pts.append((140 + 800 * q, 1070 - 90 * math.exp(-((e - .5) / .05) ** 2) + 50 * math.exp(-((e - .6) / .05) ** 2)))
        line(d, pts, GREEN, 10); heart(d, 540, 560, 90 * (1 + .12 * max(0, math.sin(lt * 9))) * pop(lt, .3), RED); label(d, "?", 540, 560, 90 * pop(lt, .6), WHITE)
        raccoon(d, 920, 1200, .48, "shock", t, glass=True)
    elif i == 15: cracked(d, lt, t)
    elif i == 16:
        for k, (x, y, c) in enumerate(((220, 560, CYAN), (850, 620, ACC), (540, 760, GREEN))): v = lt - k * .16; ringburst(d, x, y, 190, 1 - math.exp(-max(0, v) * 6), t, c) if v > 0 else None
        skyline(d, t); label(d, "HAPPY", 540, 900, 120 * pop(lt, .05), WHITE, 9); label(d, "NEW YEAR!", 540, 1020, 130 * pop(lt, .15), ACC, 9); raccoon(d, 880, 1190, .5, "happy", t)
    elif i == 17:
        w = ease(seg(lt, 0, dur - .5)); q = seg(lt, dur - .5, dur - .03)
        if q <= 0:
            y = 1130 + (HY - 1130) * w
            for k in range(14): u = k / 14; circ(d, HX + 6 * math.sin(k * 3 + t * 30), y + 30 + 300 * u * w, 13 * (1 - u) + 3, fill=mix(SPARK, BG_TOP, u))
            circ(d, HX, y, 24, fill=PAPER); hook_pose(d, 0 if q else t, 0)
        else: hook_pose(d, t * (1 - q), Q0 * q)

def crackle():
    n = int(1.1 * SR); out = np.zeros(n); rng = np.random.default_rng(6)
    for _ in range(70):
        at = int(rng.uniform(0, .95) ** 1.3 * n); x = R.noise(.02, .004) * rng.uniform(.2, .7); e = min(n, at + len(x)); out[at:e] += x[:e - at]
    return out * np.linspace(1, .3, n)
def bang():
    n = int(1.1 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * (42 + 60 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 4.5) * 1.1 + R.onepole(np.random.default_rng(12).uniform(-1, 1, n), .08) * np.exp(-tt * 7) * 1.4
def fuse():
    n = int(.95 * SR); x = np.random.default_rng(13).uniform(-1, 1, n); return (x - R.onepole(x, .35)) * .4 * np.minimum(1, np.arange(n) / SR / .05)
def rise():
    n = int(1.1 * SR); tt = np.arange(n) / SR; f = 500 + 1500 * tt; return np.sin(2 * np.pi * np.cumsum(f) / SR + 2 * np.sin(2 * np.pi * 9 * tt)) * .35 * np.minimum(1, tt / .1) * np.exp(-tt * 1.2)
def set_(): return R.tone(1900, .05, .014) * .6 + R.sweep(500, 220, .05, .02) * .5
EV = {0: [(0, "bang"), (1.0, "crackle")], 1: [(0, "whoosh"), (1.3, "click")], 2: [(.05 + k * .1, "set") for k in range(22)] + [(2.35, "ding")], 3: [(0, "pop")], 4: [(.0, "zap")], 5: [(0, "pop")], 6: [(0, "zap")],
      7: [(.12, "fuse"), (1.05, "bang"), (1.2, "rise")], 8: [(0, "bang")], 9: [(.1, "pop")], 10: [(.82, "crackle")], 11: [(.1, "whoosh")], 12: [(.8, "down")],
      13: [(.1, "pop"), (2.1, "bang"), (2.2, "crackle")], 14: [(0, "whoosh"), (.6, "pop")], 15: [(.1, "jingle")], 16: [(.0, "pop"), (.3, "pop")], 17: [(0, "rise"), (.9, "bang")]}
K.setup(HEAD, scene, ("HOW DO FIREWORKS", "DRAW A HEART?"), EV, flash={8, 10}, punch={1: .06, 4: .12, 6: .12, 8: .12, 9: .06, 10: .1, 12: .1, 15: .1},
        shake=[(7, 1.05, .3), (8, 0, .5), (12, .05, .25)], extra={1: [.65], 2: [1.2, 2.35], 7: [.6], 13: [.6, 1.1, 1.9], 14: [.6, 1.3]},
        sfx={"crackle": crackle, "bang": bang, "fuse": fuse, "rise": rise, "set": set_}, gain={"crackle": .3, "bang": .5, "fuse": .25, "rise": .14, "set": .16, "zap": .1})
if __name__ == "__main__": K.main()
