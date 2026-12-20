"""Episode 18 - Can It Pass? The banana test: how does a watch see your heartbeat?
Generic watch, no brand marks. Run: python3 episodes/ep18_banana_pulse.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

SKIN = (240, 190, 156); SKIN_D = (214, 150, 120); FLESH = (226, 120, 112); VESS = (176, 32, 52); CELL = (232, 58, 74); LED = (70, 255, 130)
NAN = (255, 214, 64); NAN_D = (224, 172, 36); TIP = (110, 80, 30); TP = (248, 248, 252); CASE = (70, 76, 92)

def watch(d, x, y, s, t=0., mood=None, bpm=None, beat=0., strap=(34, 34, 44), straps=True, a_w=0., txt=None, col=GREEN):
    """Square smartwatch seen from the front. bpm/txt on screen or the channel face."""
    if straps: rrect(d, x - 78 * s, y - 250 * s, x + 78 * s, y + 250 * s, 30 * s, fill=strap)
    rrect(d, x - 142 * s, y - 142 * s, x + 142 * s, y + 142 * s, 52 * s, fill=CASE, outline=(160, 166, 182), w=9 * s); rrect(d, x + 140 * s, y - 28 * s, x + 162 * s, y + 28 * s, 8 * s, fill=(160, 166, 182))
    rrect(d, x - 116 * s, y - 116 * s, x + 116 * s, y + 116 * s, 38 * s, fill=DARK)
    if bpm is not None or txt:
        heart(d, x, y - 46 * s, 34 * s * (1 + .22 * beat), RED); label(d, txt or f"{bpm}", x, y + 34 * s, (78 if not txt else 50) * s, col)
        if not txt: label(d, "BPM", x, y + 86 * s, 26 * s, MUTED)
    else: pface(d, x, y - 8 * s, .82 * s, mood or "neutral", t, lid=DARK)
def beat(t, f=1.25): return max(0., math.sin(t * 2 * math.pi * f)) ** 3

def banana(d, x, y, s, t=0., mood="happy", a=0.):
    """Banana character lying like a smile; (x, y) = middle of its belly."""
    th = [math.radians(v) for v in range(16, 165, 4)]
    out = [(430 * math.cos(v), -300 + 400 * math.sin(v)) for v in th]; inn = [(345 * math.cos(v) , -330 + 235 * math.sin(v)) for v in reversed(th)]
    q = lambda p: rot(x + p[0] * s, y + p[1] * s, x, y, a)
    poly(d, [(q(p)[0] + 10 * s, q(p)[1] + 16 * s) for p in out + inn], SHADOW); poly(d, [q(p) for p in out + inn], NAN)
    mid = [(395 * math.cos(v), -306 + 352 * math.sin(v)) for v in th]; line(d, [q(p) for p in mid], NAN_D, 9 * s)
    for p, r in (((425, -205), 30), ((-425, -205), 24)): c = q(p); circ(d, c[0], c[1], r * s, fill=TIP)
    c = q((440, -250)); e = q((425, -205)); line(d, [c, e], TIP, 34 * s)
    if mood: c = q((-215, -60)); oface(d, c[0], c[1], 82 * s, mood, t, skin=NAN)

def nanawatch(d, cx, cy, z, t, mood="happy", txt=None, bpm=None, b=0., col=GREEN):
    """Banana wearing the watch; watch centre at (cx, cy), zoom z."""
    k = lambda X, Y: (cx + X * z, cy + Y * z)
    bx, by = k(0, 20); banana(d, bx, by, 1.0 * z, t, mood)
    rrect(d, *k(-62, -130), *k(62, 130), 22 * z, fill=(34, 34, 44)); watch(d, *k(0, 0), .66 * z, t, None, bpm, b, straps=False, txt=txt, col=col)

def rollwatch(d, cx, cy, s, t, bpm, b=0., mood="shock", col=GREEN):
    oval(d, cx - 190 * s, cy + 190 * s, cx + 190 * s, cy + 290 * s, fill=SHADOW); rrect(d, cx - 190 * s, cy - 230 * s, cx + 190 * s, cy + 240 * s, 20 * s, fill=TP); oval(d, cx - 190 * s, cy + 190 * s, cx + 190 * s, cy + 290 * s, fill=TP)
    oval(d, cx - 190 * s, cy - 280 * s, cx + 190 * s, cy - 180 * s, fill=(232, 234, 242)); oval(d, cx - 62 * s, cy - 248 * s, cx + 62 * s, cy - 212 * s, fill=(176, 140, 100))
    for k in range(3): line(d, [(cx - 188 * s, cy - 120 * s + k * 130 * s), (cx + 188 * s, cy - 120 * s + k * 130 * s)], (222, 226, 238), 4 * s)
    oface(d, cx, cy + 190 * s, 105 * s, mood, t, skin=TP); rrect(d, cx - 190 * s, cy - 78 * s, cx + 190 * s, cy + 52 * s, 8 * s, fill=(34, 34, 44)); watch(d, cx, cy - 12 * s, .72 * s, t, None, bpm, b, straps=False, col=col)

def hook_pose(d, t, z, rmood="suspicious", txt=None, b=None, mood="happy"):
    """z = 1 -> close-up (you only see yellow skin); z = 0 -> the whole banana."""
    zoom = .95 + 1.75 * z; nanawatch(d, 540 - 60 * (1 - z) * 0 - 40 * z, 770 + 40 * (1 - z), zoom, t, mood, txt, 76 if txt is None else None, beat(t) if b is None else b)
    raccoon(d, 890, 1165, .7, rmood, t, glass=True)

def board(d, lamps, t):
    rrect(d, 600, 326, 985, 412, 22, fill=DARK, outline=PANEL2, w=5); label(d, "TESTS", 685, 369, 38, MUTED)
    for k, st in enumerate(lamps):
        col = {"r": RED, "g": GREEN, "y": ACC if (t * 4) % 1 < .6 else (90, 80, 30)}.get(st, (40, 46, 70)); x = 815 + k * 105; circ(d, x, 369, 32, fill=col, outline=(20, 24, 40), w=4); label(d, str(k + 1), x, 369, 34, DARK if st else MUTED)

YS = 690   # skin surface
def skin(d, t, lt, beam=1., cells=0., swell=0., ret=0., nret=6):
    """Cutaway: watch on top, green LED light going down through the skin to a blood vessel."""
    rrect(d, 60, YS, 1020, 1230, 26, fill=SKIN); rrect(d, 60, YS + 60, 1020, 1230, 0, fill=SKIN_D); rrect(d, 60, YS + 130, 1020, 1230, 26, fill=FLESH)
    vy = 1030; vh = 78 + 46 * swell; rrect(d, 60, vy - vh - 12, 1020, vy + vh + 12, 0, fill=(140, 22, 40)); rrect(d, 60, vy - vh, 1020, vy + vh, 0, fill=VESS)
    n = int(11 + 9 * swell); random.seed(4)
    for k in range(n):
        v = random.uniform(150, 230); x = 60 + (random.uniform(0, 960) + t * v) % 960; y = vy + random.uniform(-.66, .66) * vh
        if not 94 < x < 986: continue
        oval(d, x - 32, y - 22, x + 32, y + 22, fill=mix(CELL, LED, .0)); oval(d, x - 15, y - 9, x + 15, y + 9, fill=VESS)
    # watch from the side
    rrect(d, 60, YS - 70, 250, YS - 20, 18, fill=(34, 34, 44)); rrect(d, 830, YS - 70, 1020, YS - 20, 18, fill=(34, 34, 44))
    rrect(d, 230, YS - 190, 850, YS - 4, 46, fill=CASE, outline=(160, 166, 182), w=8); rrect(d, 270, YS - 214, 810, YS - 176, 18, fill=DARK)
    for x in (430, 650): rrect(d, x - 52, YS - 36, x + 52, YS - 4, 8, fill=mix(DARK, LED, beam))
    rrect(d, 500, YS - 36, 580, YS - 4, 6, fill=DARK, outline=CYAN, w=5)
    if beam > .05:
        for x in (430, 650):
            for k in range(6):   # photons down
                q = (lt * 1.5 + k / 6 + (x > 500) * .08) % 1; L = vy - vh - YS + 20; yy = YS + L * q; xx = x + (k % 3 - 1) * 26; hit = q > .9
                circ(d, xx, yy, 13, fill=LED) if not hit else (burst(d, xx, yy, 34, LED, 7, lt) if cells else circ(d, xx, yy, 13, fill=LED))
                line(d, [(xx, yy - 46 * min(1, q * 4)), (xx, yy)], LED, 7)
    if ret > 0:
        for k in range(nret):   # photons back up to the detector
            q = (lt * 1.5 + k / max(1, nret)) % 1; x0 = 380 + (k * 97) % 320; xx = x0 + (540 - x0) * q; yy = vy - vh - 10 + (YS - vy + vh) * q; circ(d, xx, yy, 11, fill=mix(LED, WHITE, .45))

def podium(d, x, y, w, n, col): rrect(d, x - w / 2, y, x + w / 2, 1240, 14, fill=mix(PANEL, col, .25), outline=col, w=6); label(d, n, x, y + 60, 40, WHITE)

HEAD = ["", "PULSE FOUND", "ON A BANANA?!", "CAN IT PASS?", "THE BANANA TEST", "TEST 1: YOUR WRIST", "GREEN LIGHT IN", "BLOOD SOAKS IT UP", "BEAT = MORE BLOOD", "LESS LIGHT BACK", "PASS!",
        "TEST 2: NO BLOOD", "BANANA?", "PULSE?!", "TOILET PAPER?", "59 TO 88 BPM", "FAIL.", "WHY?", "FAKE BEATS", "WEAR IT SNUG", "NEXT MONDAY'S CASE", "VOTE BELOW", "CASE CRACKED", "NOW...", "CHECK YOUR BANANA"]

# long words: regroup the vote caption so "noise-cancelling headphones" stays readable
for _s in R.SENTS:
    ws = _s["words"]
    if any("noise-cancelling" in w["word"] for w in ws):
        n, m, h, k_, c, o, nc, hp = ws; mid = (nc["start"] + nc["end"]) / 2
        _s["words"] = [n, m, dict(word="hotel key", start=h["start"], end=k_["end"]), c, o, dict(word="noise-", start=nc["start"], end=mid), dict(word="cancelling", start=mid, end=nc["end"]), hp]

def title(d, lt, t, full):
    s = pop(lt, 0) if not full else 1; rrect(d, 540 - 430 * s, 470, 540 + 430 * s, 470 + 400 * s, 40, fill=(20, 60, 54), outline=GREEN, w=10)
    if s > .6:
        for k in range(15):
            for y in (492, 848): circ(d, 135 + k * 58, y, 11, fill=WHITE if (k + int(t * 10)) % 2 == 0 else (50, 110, 96))
        label(d, "CAN IT", 540, 605, 120 * (pop(lt, .08) if not full else 1), ACC, 8); label(d, "PASS?", 540, 740, 130 * (pop(lt, .18) if not full else 1), WHITE, 8)

def cardkey(d, x, y, s, lt): rrect(d, x - 110 * s, y - 70 * s, x + 110 * s, y + 70 * s, 14, fill=WHITE, outline=(180, 186, 200), w=5); rrect(d, x - 110 * s, y - 44 * s, x + 110 * s, y - 14 * s, 0, fill=PINK); label(d, "ROOM 204", x, y + 30 * s, 32 * s, DARK)
def phones(d, x, y, s, lt):
    arc(d, x, y, 95 * s, 180, 360, WHITE, 20 * s)
    for sd in (-1, 1): rrect(d, x + sd * 95 * s - 30 * s, y - 10 * s, x + sd * 95 * s + 30 * s, y + 86 * s, 20 * s, fill=CYAN)
    pts = [(x - 62 * s + k * 6.2 * s, y + 40 * s + 22 * s * math.sin(k * .9 + lt * 12)) for k in range(21)]; line(d, pts, ACC, 7 * s)

def vote(d, lt, off=0.):
    for k, (x, l1, l2, col, fn) in enumerate([(285, "HOTEL", "KEY CARD", PINK, cardkey), (795, "NOISE-CANCEL", "HEADPHONES", CYAN, phones)]):
        s = pop(lt + off, .1 + k * .9) ; hot = int((lt + off) / .45) % 2 == k and lt + off > 1.9
        if s <= .05: continue
        z = s * (1.05 if hot else .97); rrect(d, x - 215 * z, 700 - 240 * z, x + 215 * z, 700 + 240 * z, 28, fill=mix(PANEL, col, .28 if hot else .05), outline=col, w=10 if hot else 5)
        fn(d, x, 620, 1.15 * z, lt + off); label(d, l1, x, 800, 46 * z, WHITE); label(d, l2, x, 862, 46 * z, col)
    label(d, "VS", 540, 700, 96 * pop(lt + off, 1.2), ACC, 8); raccoon(d, 540, 1150, .62, "neutral", lt, glass=True)

def jag(lt, x0, x1, y, h, seed=2, n=70):
    r = random.Random(seed); v = [r.uniform(-1, 1) for _ in range(n)]; sh = int(lt * 14); return [(x0 + (x1 - x0) * k / (n - 1), y + h * v[(k + sh) % n]) for k in range(n)]

def scene(i, d, lt, dur, t):
    if i == 0:
        hook_pose(d, t, 1 - .06 * ease(seg(lt, 0, 2.3)), "suspicious", "SCAN..." if lt < 1.5 else "PULSE!", mood=None)
        if lt < 1.5: sy = 600 + 340 * (.5 - .5 * math.cos(lt * 5)); line(d, [(290, sy), (710, sy)], LED, 9)
        else: burst(d, 500, 770, 470 * pop(lt, 1.5), mix(BG_TOP, GREEN, .7), 16, lt)
    elif i == 1:
        hook_pose(d, t, .94, "shock", "PULSE!", beat(t, 1.6), mood=None)
        for k in range(2): q = (lt * 1.4 + k / 2) % 1; circ(d, 500, 770, 270 + 260 * q, outline=mix(GREEN, BG_TOP, q), w=12)
    elif i == 2: hook_pose(d, t, .94 * (1 - back(seg(lt, 0, .3))), "shock", "PULSE!", beat(t, 1.6), "happy"); label(d, "?!", 880, 520, 170 * pop(lt, .2), RED, 9)
    elif i in (3, 4):
        title(d, lt, t, i == 4)
        if i == 4: pill(d, "THE BANANA TEST", 540, 935, 60, pop(lt, 0), DARK, NAN, WHITE); banana(d, 330, 1180, .42, t, "happy", .06 * math.sin(t * 9))
        raccoon(d, 850, 1150, .68, "happy", t); mic(d, 850, 1164, .68)
    elif i == 5:
        x = -420 + 470 * ease(seg(lt, 0, .4)); rrect(d, -60, 700, 700 + x - 50, 900, 60, fill=SKIN); rrect(d, 560 + x - 50, 690, 800 + x - 50, 910, 80, fill=SKIN)
        for k in range(4): rrect(d, 740 + x - 50, 695 + k * 55, 930 + x - 50, 742 + k * 55, 24, fill=SKIN, outline=SKIN_D, w=4)
        rrect(d, -60, 690, 230 + x - 50, 912, 20, fill=(90, 120, 210)); rrect(d, 372 + x - 50, 694, 470 + x - 50, 906, 14, fill=(34, 34, 44)); watch(d, 420 + x - 50, 800, .92, t, "happy", straps=False); board(d, ["y", None], t); raccoon(d, 890, 1170, .62, "happy", t)
    elif 6 <= i <= 9:
        sw = {6: 0., 7: 0., 8: .5 + .5 * math.sin(lt * 9.7 - 1.57), 9: 1.}[i]
        skin(d, t, lt + i, beam=ease(seg(lt, 0, .3)) if i == 6 else 1, cells=1 if i >= 7 else 0, swell=sw, ret=1 if i in (6, 9) and lt > .2 else 0, nret=6 if i == 6 else 2); board(d, ["y", None], t)
        if i == 6: pill(d, "SKIN", 160, 735, 38, pop(lt, .4), DARK, SKIN, SKIN_D); pill(d, "BLOOD", 170, 1030, 42, pop(lt, 1.1), WHITE, VESS, WHITE)
        if i == 7: pill(d, "ABSORBED", 540, 1175, 56, pop(lt, .35), LED, edge=LED)
        if i == 8: heart(d, 540, 1030, 95 * (1 + .25 * sw), RED); label(d, "THUMP", 540, 1180, 70 * (.9 + .2 * sw), WHITE, 7)
        if i == 9:
            pill(d, "SENSOR: DIMMER", 300, 440, 44, pop(lt, .15), CYAN, edge=CYAN)
            pts = [(120 + k * 8.4, 1175 - 34 * math.sin(k * .25 - lt * 9)) for k in range(101)]; line(d, pts, WHITE, 8)
    elif i == 10:
        watch(d, 540, 800, 1.35, t, "happy"); board(d, ["g", None], t); s = pop(lt, 0, .2); rrect(d, 540 - 270 * s, 1080 - 100 * s, 540 + 270 * s, 1080 + 100 * s, 40, fill=(10, 40, 20), outline=GREEN, w=12); label(d, "PASS!", 540, 1080, 140 * s, GREEN); raccoon(d, 915, 1190, .5, "happy", t)
    elif i == 11:
        board(d, ["g", "y"], t); s1, s2 = pop(lt, .1), pop(lt, .45); podium(d, 300, 1080, 360, "BANANA", NAN); podium(d, 770, 1080, 330, "PAPER", TP)
        banana(d, 300, 1080 - 130 * s1 + 60, .42 * s1, t, "neutral"); 
        if s2 > .1: rrect(d, 680, 1080 - 230 * s2, 860, 1080, 10, fill=TP); oval(d, 680, 1055 - 230 * s2, 860, 1105 - 230 * s2, fill=(226, 228, 238)); oval(d, 745, 1070 - 230 * s2, 795, 1090 - 230 * s2, fill=(176, 140, 100)); oface(d, 770, 1000, 70 * s2, "neutral", t, skin=TP)
        s = pop(lt, .9); circ(d, 540, 600, 120 * s, fill=DARK, outline=RED, w=10); 
        if s > .5:
            poly(d, [(540, 600 - 78 * s), (540 + 46 * s, 600 + 14 * s), (540 - 46 * s, 600 + 14 * s)], RED); circ(d, 540, 600 + 26 * s, 48 * s, fill=RED); line(d, [(540 - 84 * s, 600 - 84 * s), (540 + 84 * s, 600 + 84 * s)], WHITE, 16)
    elif i in (12, 13):
        nanawatch(d, 540, 820, 1.12, t, "neutral" if i == 12 else "shock", "..." if i == 12 else "PULSE!", None, beat(t, 1.6) if i == 13 else 0, MUTED if i == 12 else GREEN); board(d, ["g", "y"], t)
        if i == 13:
            for k in range(2): q = (lt * 1.5 + k / 2) % 1; circ(d, 540, 820, 170 + 230 * q, outline=mix(GREEN, BG_TOP, q), w=10)
            label(d, "HUH?", 270, 1140, 110 * pop(lt, .15), ACC, 8)
        raccoon(d, 900, 1180, .6, "suspicious" if i == 12 else "shock", t)
    elif i in (14, 15):
        x = 540 + (900 * (1 - back(seg(lt, 0, .45))) if i == 14 else 0); n = 59 if i == 14 else int(59 + 29 * ease(seg(lt, .1, .95)))
        rollwatch(d, x, 800, 1.25, t, "--" if i == 14 else n, beat(t, 1.7) if i == 15 else 0, "neutral" if i == 14 else "shock", MUTED if i == 14 else (GREEN if n < 88 else ACC)); board(d, ["g", "y"], t); raccoon(d, 920, 1190, .55, "shock" if i == 15 else "suspicious", t)
        if i == 15 and n >= 88: burst(d, 540, 785, 360, ACC, 14, lt)
    elif i == 16:
        nanawatch(d, 290, 760, .5, t, "sad", "PULSE!"); rollwatch(d, 790, 740, .68, t, 88, beat(t, 1.7), "sad"); board(d, ["g", "r"], t); stamp(d, "FAIL", 540, 1080, 170, RED, pop(lt, 0, .18)); raccoon(d, 930, 1200, .45, "sad", t)
    elif i == 17: burst(d, 540, 800, 400, mix(BG_TOP, PINK, .5), 14, lt); label(d, "WHY?", 540, 800, 260 * pop(lt, 0, .2), PINK, 12)
    elif i == 18:
        on = random.Random(int(t * 11)).random() > .4; c = ACC if on else (120, 100, 50)   # flickering lamp -> sensor noise -> "beat"
        line(d, [(230, 330), (230, 470)], MUTED, 8); poly(d, [(150, 540), (310, 540), (268, 460), (192, 460)], (90, 100, 140)); circ(d, 230, 556, 44, fill=c)
        if on: poly(d, [(170, 590), (290, 590), (430, 760), (40, 760)], mix(BG_TOP, ACC, .22))
        nanawatch(d, 640, 600, .6, t, "neutral", "HMM..." if lt < 1.9 else "PULSE!", None, beat(t, 1.6) if lt > 1.9 else 0, CYAN if lt < 1.9 else GREEN)
        rrect(d, 90, 850, 990, 1140, 26, fill=DARK, outline=PANEL2, w=6); label(d, "SENSOR", 120, 885, 32, MUTED, anchor="lm"); line(d, jag(lt, 110, 970, 1000, 62), CYAN, 7)
        if lt > 1.1:   # the algorithm picks random bumps that look regular
            for k in range(4): s = pop(lt, 1.1 + k * .2, .2); circ(d, 230 + k * 205, 1000, 62 * s, outline=RED, w=10); heart(d, 230 + k * 205, 1092, 24 * s, RED)
        if lt > 2.2: pill(d, "LOOKS LIKE A BEAT?", 540, 1200, 50, pop(lt, 2.2), ACC, edge=ACC)
    elif i == 19:
        u = ease(seg(lt, .3, .6)); gap = 70 * (1 - u); rrect(d, 60, 800, 1020, 1010, 70, fill=SKIN); rrect(d, 400, 800 - gap, 680, 1010 + gap, 30, outline=(34, 34, 44), w=34); watch(d, 540, 800 - gap - 10 + 60 * u, 1.0, t, "happy" if u > .5 else "sad", straps=False)
        if gap > 8:
            for k in range(3): yy = 800 - gap / 2; line(d, [(300 - k * 34, yy + 20 - k * 12), (360 - k * 10, yy + 20)], ACC, 9)
        pill(d, "SNUG" if u > .5 else "LOOSE", 540, 1110, 70, 1, GREEN if u > .5 else RED, edge=GREEN if u > .5 else RED); raccoon(d, 915, 1190, .5, "happy", t)
    elif i in (20, 21):
        vote(d, lt, 0 if i == 20 else 3.5)
        if i == 21: [arrowhead(d, 220 + k * 640, 1060 + 24 * math.sin(lt * 12 + k), math.pi / 2, 60 * pop(lt, 0), ACC) for k in range(2)]
    elif i == 22: cracked(d, lt, t)
    elif i == 23: hook_pose(d, t, 0, "suspicious", "ZZZ", 0, "neutral"); label(d, "?", 880, 560, 150 * pop(lt, .05), ACC, 8)
    elif i == 24:
        z = ease(seg(lt, .25, dur - .4)); e = lt > dur - .3; hook_pose(d, 0 if e else t, z, "suspicious", "SCAN...", 0 if e else None, "shock" if z < .5 else None)
        if z > .9: sy = 600 + 340 * (.5 - .5 * math.cos(max(0, dur - lt) * 5)); line(d, [(290, sy), (710, sy)], LED, 9)

def thump(): return R.sweep(90, 42, .22, .09) * 1.1
def thump2(): x = np.zeros(int(.5 * SR)); a = thump(); x[:len(a)] += a; k = int(.2 * SR); x[k:k + len(a)] += a * .7; return x
def monitor(): return R.tone(1046, .14, .12) * .55
EV = {0: [(.0, "whoosh"), (1.5, "monitor"), (1.95, "monitor")], 1: [(.95, "monitor")], 2: [(0, "whoosh")], 3: [(0, "fanfare")], 4: [(.97, "boink")], 5: [(0, "whoosh")], 6: [(0, "pop")], 7: [(.35, "pop")], 8: [(.15, "thump2"), (.8, "thump2")],
      9: [(.15, "pop")], 10: [(.52, "ding")], 11: [(.1, "pop"), (.45, "pop"), (.9, "pop")], 12: [(0, "whoosh")], 13: [(.57, "monitor")], 14: [(0, "whoosh")], 15: [(.15 + k * .12, "tick") for k in range(7)], 16: [(.5, "buzz")],
      17: [(0, "pop")], 18: [(1.1 + k * .2, "tick") for k in range(4)] + [(2.2, "pop")], 19: [(.45, "click")], 20: [(.1, "pop"), (1.0, "pop")], 21: [(0, "pop")], 22: [(.1, "jingle")], 23: [(0, "pop")], 24: [(.25, "whoosh")]}
K.setup(HEAD, scene, ("HOW DOES YOUR WATCH", "SEE YOUR HEARTBEAT?"), EV, flash={2, 10}, punch={1: .07, 2: .06, 3: .08, 5: .06, 7: .07, 10: .12, 13: .1, 15: .06, 16: .14, 17: .12, 22: .1},
        shake=[(2, 0, .3), (16, 0, .35)], extra={0: [1.5], 6: [.4, 1.1], 11: [.45, .9], 15: [1.0], 18: [.7, 1.5, 2.2, 2.9], 19: [.6], 20: [1.0, 2.2, 2.9]},
        sfx={"thump2": thump2, "monitor": monitor}, gain={"thump2": .6, "monitor": .3})
if __name__ == "__main__": K.main()
