"""Episode 16 - Myth Court: Why does the World Cup ball need charging?
Generic ball design, no logos, kits or real players. Run: python3 episodes/ep16_charged_ball.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

GR1, GR2 = (56, 150, 80), (46, 132, 68); YEL = (250, 214, 60); REDT = (226, 70, 80); BALL = (246, 248, 252)

def ball(d, x, y, r, mood="neutral", t=0., look=(0, 0), shades=False, spin=0.):
    circ(d, x + r * .06, y + r * .09, r, fill=SHADOW); circ(d, x, y, r + max(3, r * .04), fill=DARK); circ(d, x, y, r, fill=BALL)
    for k in range(4):
        a = spin + k * math.pi / 2 + .5
        arc(d, x + 1.03 * r * math.cos(a), y + 1.03 * r * math.sin(a), r * .56, math.degrees(a) + 121, math.degrees(a) + 239, (CYAN, RED, GREEN, ACC)[k], max(3, r * .08))
    oface(d, x, y, r * .95, mood, t, look, skin=BALL)
    if shades:
        ey = y - r * .12
        for sd in (-1, 1): rrect(d, x + sd * r * .34 - r * .27, ey - r * .17, x + sd * r * .34 + r * .27, ey + r * .19, r * .1, fill=INK); line(d, [(x + sd * r * .34 - r * .14, ey - r * .06), (x + sd * r * .34 - r * .02, ey - r * .1)], MUTED, r * .04)
        line(d, [(x - r * .95, ey - r * .12), (x + r * .95, ey - r * .12)], INK, r * .07)

def battery(d, x, y, s, lvl, txt=None, t=0.):
    col = RED if lvl < .25 else (ACC if lvl < .6 else GREEN)
    rrect(d, x - 110 * s, y - 52 * s, x + 110 * s, y + 52 * s, 18 * s, fill=DARK, outline=WHITE, w=8 * s); rrect(d, x + 112 * s, y - 20 * s, x + 130 * s, y + 20 * s, 6 * s, fill=WHITE)
    rrect(d, x - 96 * s, y - 38 * s, x - 96 * s + 192 * s * max(.06, lvl), y + 38 * s, 10 * s, fill=col)
    label(d, txt or f"{int(lvl * 100)}%", x, y, 46 * s, WHITE, 5 * s)

def bolt(d, x, y, s, col=ACC): poly(d, [(x + 20 * s, y - 100 * s), (x - 50 * s, y + 14 * s), (x - 4 * s, y + 14 * s), (x - 24 * s, y + 100 * s), (x + 52 * s, y - 24 * s), (x + 6 * s, y - 24 * s)], col)

def dock(d, x, y, w=330, on=1., t=0.):
    rrect(d, x - w / 2 + 10, y + 14, x + w / 2 + 10, y + 84, 30, fill=SHADOW); rrect(d, x - w / 2, y, x + w / 2, y + 70, 30, fill=PANEL, outline=mix(PANEL2, CYAN, on), w=8)
    oval(d, x - w * .36, y - 14, x + w * .36, y + 22, fill=mix(DARK, CYAN, .35 * on)); circ(d, x + w / 2 - 34, y + 42, 9, fill=GREEN if on and int(t * 3) % 2 else (50, 80, 70))

BX, BY0, BY1 = 470, 640, 800
def hook_pose(d, t, u, mood="sad", lvl=.03, rmood="neutral", on=0.):
    y = BY0 + (BY1 - BY0) * u
    if on:
        for k in range(3): q = (t * 1.1 + k / 3) % 1; arc(d, BX, 1040, 80 + 220 * q, 205, 335, mix(CYAN, BG_TOP, q), 11)
    ball(d, BX, y, 195, mood, t, (.6, .4), spin=.08 * math.sin(t * 2)); dock(d, BX, 1030, 360, on, t)
    battery(d, 850, 500, 1.1, lvl); raccoon(d, 870, 1130, .82, rmood, t, glass=True)

def pitch(d, x0=60, y0=430, x1=1020, y1=1240):
    for k in range(6): rrect(d, x0, y0 + (y1 - y0) * k / 6, x1, y0 + (y1 - y0) * (k + 1) / 6, 0, fill=GR1 if k % 2 else GR2)
    line(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], WHITE, 6)
    rrect(d, 270, y0, 810, y0 + 210, 0, outline=WHITE, w=6); rrect(d, 400, y0, 680, y0 + 90, 0, outline=WHITE, w=6)
    rrect(d, 440, y0 - 62, 640, y0, 4, outline=WHITE, w=9)
    for k in range(1, 6): line(d, [(440 + k * 33, y0 - 58), (440 + k * 33, y0)], (170, 190, 205), 2)
    for k in range(1, 3): line(d, [(442, y0 - 58 + k * 20), (638, y0 - 58 + k * 20)], (170, 190, 205), 2)

def player(d, x, y, col, s=1., t=0., joy=False):
    """Top-down-ish pawn player: no kit details, no real person."""
    b = 10 * abs(math.sin(t * 12)) if joy else 0
    oval(d, x - 36 * s, y + 34 * s, x + 36 * s, y + 56 * s, fill=(30, 100, 54))
    rrect(d, x - 34 * s, y - 22 * s - b, x + 34 * s, y + 44 * s - b, 18 * s, fill=col, outline=DARK, w=4); circ(d, x, y - 44 * s - b, 26 * s, fill=(236, 200, 168), outline=DARK, w=4)
    if joy:
        for sd in (-1, 1): line(d, [(x + sd * 32 * s, y - 8 * s - b), (x + sd * 60 * s, y - 60 * s - b)], col, 14 * s)

def mini(d, x, y, r=20): circ(d, x, y, r + 4, fill=DARK); circ(d, x, y, r, fill=WHITE); circ(d, x, y, r * .35, fill=DARK)

def boot(d, x, y, s=1., a=0., col=YEL):
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [q(-250, -330), q(-130, -330), q(-100, -90), q(-230, -90)], WHITE); poly(d, [q(-240, -240), q(-118, -240), q(-114, -205), q(-236, -205)], col)
    poly(d, [q(-240, -110), q(-96, -110), q(-40, -50), q(0, -30), q(6, 12), q(-240, 12)], col); poly(d, [q(-240, 2), q(6, 2), q(-4, 26), q(-236, 26)], DARK)
    for k in range(4): cx, cy = q(-212 + k * 62, 34); circ(d, cx, cy, 13 * s, fill=DARK)
    for k in range(3): line(d, [q(-120 + k * 24, -88 + k * 12), q(-90 + k * 24, -108 + k * 14)], WHITE, 7 * s)

def scope(d, y, lt, t, hit=None, x0=100, x1=980, h=110, col=CYAN):
    """Ball-sensor trace: flat, then a spike at the touch."""
    rrect(d, x0, y - h, x1, y + h, 24, fill=DARK, outline=PANEL2, w=6)
    for k in range(1, 9): line(d, [(x0 + (x1 - x0) * k / 9, y - h + 12), (x0 + (x1 - x0) * k / 9, y + h - 12)], (24, 34, 58), 3)
    n = 150; pts = []
    for k in range(n + 1):
        q = k / n; v = 4 * math.sin(k * 1.9 + t * 20) + 3 * math.sin(k * .7)
        if hit is not None: e = q - hit; v += -h * .8 * math.exp(-(e / .012) ** 2) + h * .55 * math.exp(-((e - .03) / .012) ** 2) - h * .3 * math.exp(-((e - .058) / .012) ** 2)
        pts.append((x0 + 14 + (x1 - x0 - 28) * q, y + v))
    return pts

HEAD = ["", "YEP.", "CHARGING.", "LIKE YOUR PHONE", "MYTH COURT", "THE CHARGE?", "SPYING ON PLAYERS", "EXHIBIT A", "SENSOR IN THE SIDE", "500 TIMES A SECOND", "EXHIBIT B",
        "SWEDEN SCORES", "OFFSIDE?", "NO GOAL", "THE BALL FELT IT", "ONE TOUCH, NEW PLAY", "GOAL!", "THE VERDICT", "GUILTY.", "BEST SPY ON THE PITCH", "TOMORROW: A HEART", "CASE CRACKED", "BACK ON THE CHARGER"]

def card(d, big, small, s, col=ACC):
    if s <= .05: return
    rrect(d, 540 - 400 * s, 560 - 120 * s, 540 + 400 * s, 560 + 120 * s, 26, fill=(250, 244, 226), outline=col, w=10); label(d, small, 540, 505, 44 * s, (120, 90, 50)); label(d, big, 540, 595, (92 if len(big) < 10 else 78) * s, DARK)

def goalscene(d, lt, t, phase):
    """Phases: 0 pass+shot, 1 flag, 2 no goal."""
    pitch(d); line_y = 760
    for x, y in ((250, 800), (700, 770)): player(d, x, y, REDT, .9, t)
    player(d, 540, 520, REDT, .8, t)
    player(d, 820, 1120, YEL, .95, t); player(d, 560, 960, YEL, .95, t); player(d, 420, 690, YEL, .95, t, joy=phase == 0 and lt > .75)
    if phase == 0:
        if lt < .45: u = lt / .45; mini(d, 790 + (440 - 790) * u, 1090 + (700 - 1090) * u)
        else: u = min(1, (lt - .45) / .25); mini(d, 440 + (590 - 440) * u, 700 + (405 - 700) * u)
        if lt > .7: burst(d, 590, 405, 120 * pop(lt, .7, .2), ACC, 12, lt)
    else:
        mini(d, 590, 405); p = ease(seg(lt, 0, .25)) if phase == 1 else 1
        line(d, [(60, line_y), (60 + 960 * p, line_y)], RED, 12); rrect(d, 60, 430, 60 + 960 * p, line_y, 0, outline=None, fill=None) if False else None
        arc(d, 420, 690, 78, 0, 360 * p, RED, 10)
        if phase == 1:   # flag
            a = -1.5 + 1.1 * (1 - back(seg(lt, .05, .3))); x, y = 985, 1010; e = (x + 170 * math.cos(a - .6), y + 170 * math.sin(a - .6)); line(d, [(x, y), e], WHITE, 12)
            w = 12 * math.sin(lt * 22); poly(d, [e, (e[0] - 130, e[1] + 20 + w), (e[0] - 120, e[1] + 100 + w), (e[0] + 18, e[1] + 88)], ACC)

def scene(i, d, lt, dur, t):
    if i == 0:
        u = ease(seg(lt, .05, .55)); on = 1. if lt > .6 else 0.
        hook_pose(d, t, u - .04 * math.sin(min(1, seg(lt, .55, .9)) * 3.14), "sad" if lt < 1.0 else "happy", .03 + .0 * lt if lt < .7 else .03 + .17 * seg(lt, .7, 2.8), "neutral" if lt < .9 else "shock", on)
        if .6 < lt: bolt(d, 250, 560, 1.0 * pop(lt, .6) * (1 + .06 * math.sin(lt * 14)))
    elif i == 1: burst(d, 540, 800, 470, mix(BG_TOP, CYAN, .5), 14, lt); ball(d, 540, 800, 300 * pop(lt, 0, .2), "smug", t, (1, 0))
    elif i == 2:
        lv = .2 + .8 * ease(seg(lt, 0, .6)); battery(d, 540, 800, 3.2 * pop(lt, 0, .18), lv); bolt(d, 540, 560, 1.1 * pop(lt, .1)); raccoon(d, 890, 1170, .6, "shock", t)
    elif i == 3:
        s = pop(lt, 0); dock(d, 300, 1030, 340, 1, t); dock(d, 780, 1030, 340, 1, t)
        rrect(d, 780 - 130 * s, 1025 - 440 * s, 780 + 130 * s, 1025, 34, fill=(40, 46, 70), outline=(120, 130, 160), w=8); rrect(d, 780 - 108 * s, 1025 - 410 * s, 780 + 108 * s, 1000, 20, fill=DARK); pface(d, 780, 760, .62 * s, "happy", t)
        ball(d, 300, 870 + 6 * math.sin(lt * 8), 158 * s, "happy", t)
        for x in (300, 780): battery(d, x, 530, .85, .3 + .6 * seg(lt, 0, 1.2))
    elif i in (4, 5):
        g = 1 - ease(seg(lt, .55, .68)) if i == 4 else .9; court(d, lt, t, "judge" if i == 4 else "angry", g)
        if i == 4: stamp(d, "MYTH COURT", 540, 560, 120, ACC, pop(lt, 0))
        else: ball(d, 250, 830, 110, "shock", t, (1, 0)); label(d, "?!", 800, 620, 170 * pop(lt, .1), RED, 8)
    elif i == 6:
        for k in range(5): player(d, 130 + k * 205, 640 + 60 * math.sin(k * 2 + lt * 4), YEL if k % 2 else REDT, .85, t)
        rrect(d, 0, 900, 1080, 1260, 0, fill=(38, 112, 62))
        for k in range(24): x = k * 48; poly(d, [(x - 10, 910), (x + 22, 840 - (k % 3) * 22), (x + 54, 910)], (38, 112, 62))
        y = 1010 - 120 * ease(seg(lt, 0, .35)); ball(d, 540, y, 170, "suspicious", t, (math.sin(lt * 6), -.6))
        for k in range(24): x = k * 48 + 24; poly(d, [(x - 34, 1262), (x, 1000 - (k % 4) * 18), (x + 34, 1262)], (50, 140, 78))
        for k in range(3): q = (lt * 1.3 + k / 3) % 1; arc(d, 540, y - 190, 40 + 130 * q, 215, 325, mix(CYAN, BG_TOP, q), 10)
    elif i in (7, 10):
        court(d, lt, t, "neutral", .9)
        if i == 7: card(d, "THE CHIP", "EXHIBIT A", pop(lt, 0))
        else: card(d, "ONE TINY TOUCH", "EXHIBIT B", pop(lt, 0))
        if i == 7 and lt > .6:
            s = pop(lt, .6); rrect(d, 280 - 70 * s, 800 - 70 * s, 280 + 70 * s, 800 + 70 * s, 14, fill=(30, 80, 70), outline=GREEN, w=7); rrect(d, 280 - 32 * s, 800 - 32 * s, 280 + 32 * s, 800 + 32 * s, 6, fill=DARK)
            for k in range(4):
                for sd in (-1, 1): line(d, [(235 + k * 30, 800 + sd * 70 * s), (235 + k * 30, 800 + sd * 96 * s)], ACC, 8)
        if i == 10 and lt > .6: s = pop(lt, .6); ball(d, 270, 810, 92 * s, "shock", t, (-1, 0)); [line(d, [(130 - 20 * k, 770 + k * 34), (165, 785 + k * 24)], ACC, 8) for k in range(3)]
    elif i == 8:
        u = ease(seg(lt, .1, .55)); cx, cy, r = 500, 800, 350
        circ(d, cx + 12, cy + 18, r, fill=SHADOW); circ(d, cx, cy, r + 8, fill=DARK); circ(d, cx, cy, r, fill=BALL)
        circ(d, cx, cy, r * (.86 * u), fill=(16, 30, 58), outline=CYAN, w=8)   # x-ray opening
        if u > .5:
            for k in range(1, 5): circ(d, cx, cy, r * .86 * k / 5, outline=(26, 52, 90), w=4)
            a = -.35; sx0, sy0 = cx + r * .76 * math.cos(a), cy + r * .76 * math.sin(a); s = pop(lt, .6)
            for k in range(3): q = (lt * 1.1 + k / 3) % 1; circ(d, sx0, sy0, 40 + 130 * q, outline=mix(GREEN, (16, 30, 58), q), w=7)
            rrect(d, sx0 - 52 * s, sy0 - 40 * s, sx0 + 52 * s, sy0 + 40 * s, 14, fill=(30, 90, 74), outline=GREEN, w=7); circ(d, sx0, sy0, 15 * s, fill=ACC)
            pill(d, "MOTION SENSOR", 420, 860, 50, pop(lt, 1.0), GREEN, edge=GREEN); line(d, [(520, 815), (sx0 - 50, sy0 + 34)], GREEN, 6) if lt > 1.1 else None
        pill(d, "X-RAY", 200, 480, 40, pop(lt, .2), CYAN); raccoon(d, 920, 1160, .55, "shock" if lt > .6 else "neutral", t, glass=True)
    elif i == 9:
        n = int(500 * ease(seg(lt, .1, 1.45))); label(d, f"{n}", 540, 590, 260 * (1 + .03 * math.sin(lt * 40) * (n < 500)), ACC if n < 500 else GREEN, 10); label(d, "READINGS / SECOND", 540, 750, 54, WHITE, 5)
        rrect(d, 90, 850, 990, 1180, 26, fill=DARK, outline=PANEL2, w=6); p = seg(lt, .1, 1.45)
        pts = [(110 + k * 8.6, 1015 - 95 * math.sin(k * .16) * math.cos(k * .05 + 1)) for k in range(101)]; m = int(100 * p)
        if m > 1: line(d, pts[:m + 1], (40, 80, 120), 6)
        for k in range(0, m + 1, 2): circ(d, pts[k][0], pts[k][1], 9, fill=CYAN)
        label(d, "1 SECOND", 540, 1150, 30, MUTED)
    elif i in (11, 12, 13):
        goalscene(d, lt, t, i - 11)
        if i == 11 and lt > .7: label(d, "GOAL?", 540, 1130, 130 * pop(lt, .7, .2), ACC, 9)
        if i == 13: stamp(d, "NO GOAL", 540, 900, 130, RED, pop(lt, 0, .2)); raccoon(d, 900, 1190, .55, "sad", t)
    elif i == 14:
        hit = .62; u = seg(lt, 0, 1.0); y = 640; x = 1080 - 520 * ease(u) if lt < 1.0 else 560 - 420 * ease(seg(lt, 1.0, 1.7)) * .5
        boot(d, 330 + 30 * ease(seg(lt, .5, 1.0)), 690, 1.0, -.05, YEL); ball(d, x, y, 150, "neutral" if lt < 1.0 else "shock", t, (-1, 0), spin=-lt * 2)
        if 1.0 <= lt < 1.5: burst(d, 400, 660, 130 * pop(lt, 1.0, .2), ACC, 10, lt)
        pts = scope(d, 1050, lt, t, hit if lt > 1.0 else None, h=130); m = int(150 * min(1, seg(lt, 0, 1.0) * hit + (1 - hit) * seg(lt, 1.0, 1.5))); 
        if m > 1: line(d, pts[:m + 1], GREEN if lt > 1.0 else CYAN, 8)
        if lt > 1.15: pill(d, "TOUCH", 110 + 870 * hit + 150, 965, 42, pop(lt, 1.15), GREEN, edge=GREEN)
        label(d, "BALL SENSOR", 130, 945, 32, MUTED, anchor="lm")
    elif i == 15:   # the touch starts a new phase: scorer now onside
        pitch(d); k = ease(seg(lt, .2, .7))   # rewind to the moment of the touch: defenders were deeper, so the scorer is onside
        player(d, 250, 800 - 185 * k, REDT, .9, t); player(d, 700, 770 - 130 * k, REDT, .9, t); player(d, 540, 520, REDT, .8, t)
        player(d, 820, 1120, YEL, .95, t); player(d, 560, 960, YEL, .95, t); player(d, 420, 690 + 30 * k, YEL, .95, t)
        ly = 760 - 150 * k; line(d, [(60, ly), (1020, ly)], mix(RED, GREEN, k), 12)
        arc(d, 560, 960, 60 + 60 * ((lt * 1.6) % 1), 0, 360, mix(GREEN, GR1, (lt * 1.6) % 1), 10); mini(d, 600, 925)
        col = mix(RED, GREEN, k); arc(d, 420, 690 + 30 * k, 78, 0, 360, col, 12)
        u = ease(seg(lt, .3, .7)); line(d, [(570, 920), (570 + (455 - 570) * u, 920 + (790 - 920) * u)], GREEN, 12)
        if u > .9: arrowhead(d, 450, 784, math.atan2(-130, -115), 34, GREEN)
        if k > .5: pill(d, "ONSIDE", 200, 760, 56, pop(lt, .7), GREEN, edge=GREEN)
        pill(d, "NEW PHASE", 770, 985, 42, pop(lt, .15), ACC, edge=ACC)
    elif i == 16:
        pitch(d)
        for k in range(44):
            random.seed(k + 50); x = random.uniform(60, 1020); y0 = random.uniform(300, 700); y = y0 + 900 * lt * random.uniform(.6, 1.2); rrect(d, x, y, x + 20, y + 30, 4, fill=(ACC, PINK, CYAN, GREEN)[k % 4])
        for k in range(3): player(d, 300 + k * 240, 1060, YEL, 1.2, t + k, True)
        label(d, "GOAL!", 540, 800, 230 * pop(lt, 0, .2), GREEN, 12)
    elif i == 17:
        court(d, lt, t, "judge", .75 + .25 * math.sin(lt * 30)); ball(d, 190, 830, 100, "shock", t, (1, 0))
        for k in range(3): circ(d, 440 + k * 100, 540, 20 * pop(lt, .2 + k * .3, .2), fill=ACC)
    elif i == 18: court(d, lt, t, "judge", 0); ball(d, 190, 830, 100, "sad", t, (1, 0)); stamp(d, "GUILTY", 540, 560, 150, RED, pop(lt, 0, .18))
    elif i == 19:
        pitch(d); burst(d, 540, 800, 440, (120, 210, 140), 16, lt); ball(d, 540, 800 + 10 * math.sin(lt * 8), 260, "smug", t, shades=lt > .25)
        if lt < .25: pass
        arc(d, 800, 820, 40, 270, 430, INK, 12); pill(d, "AGENT BALL", 540, 1150, 60, pop(lt, .35), ACC, edge=ACC); raccoon(d, 920, 1190, .5, "happy", t)
    elif i == 20:
        rrect(d, 0, 1130, 1080, 1262, 0, fill=(14, 16, 36))
        for k in range(9): hh = 60 + (k * 53) % 120; rrect(d, k * 125, 1130 - hh, k * 125 + 104, 1140, 0, fill=(14, 16, 36)); [circ(d, k * 125 + 25 + 28 * j, 1130 - hh + 30, 5, fill=ACC) for j in range(3)]
        if lt < .6: y = 1080 - 400 * ease(lt / .6); line(d, [(540, y + 90), (540, y)], mix(BG_TOP, ACC, .6), 9); circ(d, 540, y, 13, fill=WHITE)
        else:
            q = ease(seg(lt, .6, 1.3)); fade = seg(lt, 1.7, 2.6)
            for k, (x, y) in enumerate(heart_pts(540, 700, 15.5 * q, 46)): circ(d, x, y + 40 * fade, 13 + 3 * math.sin(t * 20 + k), fill=mix(RED if k % 2 else PINK, BG_TOP, fade * .6))
        label(d, "HOW?", 540, 700, 90 * pop(lt, 1.2), WHITE, 6); raccoon(d, 880, 1180, .55, "shock" if lt > .6 else "neutral", t)
    elif i == 21: cracked(d, lt, t)
    elif i == 22:
        q = ease(seg(lt, .05, dur - .35)); y = BY1 + (BY0 - BY1); x = -250 + (BX + 250) * q; hop = 130 * abs(math.sin(q * math.pi * 1.5)) * (1 - q)
        ball(d, x, BY0 - hop, 195, "sad", .5, (.6, .4), spin=-3 * (1 - q)); dock(d, BX, 1030, 360, 0, 0); battery(d, 850, 500, 1.1, .03); raccoon(d, 870, 1130, .82, "neutral", .5, glass=True)

def cheer():
    n = int(1.2 * SR); tt = np.arange(n) / SR; x = np.random.default_rng(11).uniform(-1, 1, n); x = R.onepole(x, .25) - R.onepole(x, .05); return x * 1.6 * np.minimum(1, tt / .12) * np.exp(-tt * 2)
def whistle():
    n = int(.4 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * 2300 * tt + 6 * np.sin(2 * np.pi * 32 * tt)) * np.minimum(1, tt / .02) * np.minimum(1, (.4 - tt) / .05) * .4
def kick(): return R.sweep(170, 55, .22, .08) + np.pad(R.noise(.03, .008) * .4, (0, int(.22 * SR) - int(.03 * SR)))
def charge(): return np.concatenate([R.tone(f, .09, .08) for f in (523, 659, 880)]) * .5
EV = {0: [(.55, "clunk"), (.65, "charge")], 1: [(0, "pop")], 2: [(.05, "charge")], 3: [(0, "pop")], 4: [(1.28, "gavel")], 5: [(.1, "pop")], 6: [(0, "whoosh")], 7: [(.02, "whoosh")],
      8: [(.1, "whoosh"), (.6, "pop")], 9: [(.1 + .11 * k, "tick") for k in range(12)], 10: [(0, "whoosh")], 11: [(.0, "kick"), (.45, "kick")], 12: [(.3, "whistle")], 13: [(.68, "buzz")],
      14: [(1.0, "tick"), (1.7, "ding")], 15: [(.15, "pop"), (.75, "ding")], 16: [(.1, "cheer")], 17: [(.55, "drum")], 18: [(0, "gavel")], 19: [(.25, "boink")], 20: [(.6, "boom")],
      21: [(.1, "jingle")], 22: [(0, "whoosh"), (1.35, "pop")]}
K.setup(HEAD, scene, ("WHY DOES THE WORLD CUP", "BALL NEED CHARGING?"), EV, flash={16, 18}, punch={1: .12, 2: .1, 3: .06, 7: .08, 10: .08, 13: .1, 16: .14, 18: .14, 21: .1},
        shake=[(0, .55, .25), (4, .66, .3), (13, 0, .3), (16, 0, .4), (18, 0, .35)], extra={0: [1.7], 6: [.7], 8: [.6, 1.1, 1.7], 9: [1.45], 14: [1.0], 19: [.7], 20: [.6, 1.3]},
        badge=("GUILTY?", 6, 17, 1180, 640), sfx={"cheer": cheer, "whistle": whistle, "kick": kick, "charge": charge}, gain={"cheer": .45, "whistle": .25, "kick": .55, "charge": .32})
if __name__ == "__main__": K.main()
