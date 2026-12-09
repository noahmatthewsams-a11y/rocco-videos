"""Episode 7 - Can It Pass? Goal-line test (soccer). Built from episode_example_claw.py.
Reuses rocco_engine (background, captions, camera, encoding, audio mixer); new scenes, ball character and sound cues.
Run: python3 episodes/ep07_goal_line.py <dir> [stills]   (<dir> holds narration.wav + narration.timings.json)"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, FUR, FUR_D, MASK, HAT, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc,
                          speedlines, burst, face, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

# ---------------- layout ----------------
BX = 470                    # ball x in the top-down pitch scenes
LINE_G, LINE_F = 740, 768   # goal-side / field-side edges of the goal line
BR = 105                    # ball radius (top-down)
Y_START = 760               # frame-0 ball position (rolling in)
Y_ALMOST = LINE_G - BR + 18  # almost in: a sliver still on the line
Y_ON = (LINE_G + LINE_F) / 2  # centred on the line
Y_OVER = LINE_G - BR - 22   # whole ball over, visible gap
RX, RY = 830, 1080          # Rocco's spot
BALL_W = (246, 247, 251); SEAM = (214, 218, 228)

# ---------------- characters & props ----------------
def ball(d, x, y, r, mood="neutral", t=0., look=(0, 0)):
    """The ball character: plain white ball, original seams, simple face."""
    circ(d, x + r * .08, y + r * .1, r, fill=(10, 30, 18))           # shadow
    circ(d, x, y, r + max(3, r * .05), fill=DARK)
    circ(d, x, y, r, fill=BALL_W)
    for a0 in (200, 20):                                             # two curved seams
        arc(d, x + r * .95 * math.cos(math.radians(a0)), y + r * .95 * math.sin(math.radians(a0)), r * .8, a0 + 110, a0 + 250, SEAM, max(2, r * .05))
    arc(d, x, y, r * .82, 225, 315, (255, 255, 255), max(2, r * .06))  # shine
    ey = y - r * .12; er = r * .17
    blink = (t % 2.9) < .09 and mood in ("neutral", "happy", "suspicious")
    for sd in (-1, 1):
        ex = x + sd * r * .32
        if mood == "happy" or blink:
            arc(d, ex, ey + er * .4, er * .9, 200, 340, DARK, max(2, r * .06))
        else:
            rr = er * (1.3 if mood == "shock" else 1)
            circ(d, ex, ey, rr, fill=WHITE, outline=DARK, w=max(2, r * .04))
            circ(d, ex + look[0] * rr * .3, ey + look[1] * rr * .3 + rr * .1, rr * .5, fill=DARK)
            if mood == "suspicious": rrect(d, ex - rr - 3, ey - rr - 4, ex + rr + 3, ey - rr * .1, 3, fill=BALL_W)
            if mood == "angry": line(d, [(ex - sd * rr * 1.2, ey - rr * 1.5), (ex + sd * rr * .7, ey - rr * .9)], DARK, max(2, r * .06))
            if mood == "sad": line(d, [(ex - sd * rr * 1.1, ey - rr * .9), (ex + sd * rr * .8, ey - rr * 1.5)], DARK, max(2, r * .05))
    my = y + r * .38
    if mood == "shock": circ(d, x, my, r * .12, fill=DARK)
    elif mood == "happy": d.chord([P(x - r * .3), P(my - r * .22), P(x + r * .3), P(my + r * .22)], 0, 180, fill=DARK)
    elif mood in ("sad", "angry"): arc(d, x, my + r * .14, r * .2, 200, 340, DARK, max(2, r * .06))
    elif mood == "suspicious": line(d, [(x - r * .2, my + r * .02), (x + r * .2, my - r * .05)], DARK, max(2, r * .05))
    else: line(d, [(x - r * .18, my), (x + r * .18, my)], DARK, max(2, r * .05))

def mic(d, x, y, s=1.0):
    """Host microphone held at Rocco's left side."""
    line(d, [(x - 60 * s, y + 70 * s), (x - 100 * s, y - 5 * s)], (40, 40, 52), 14 * s)
    circ(d, x - 106 * s, y - 20 * s, 26 * s, fill=(70, 74, 90), outline=(20, 20, 28), w=4 * s)
    for k in (-1, 0, 1): line(d, [(x - 120 * s, y - 20 * s + k * 9 * s), (x - 92 * s, y - 20 * s + k * 9 * s)], (30, 30, 40), 3 * s)

def host(d, t, mood="happy", x=RX, y=RY, s=.9):
    raccoon(d, x, y, s, mood, t); mic(d, x, y + 20 * s, s)

def pitch(d, top=330, bottom=1250):
    rrect(d, 30, top, 1050, bottom, 34, fill=(56, 146, 78))
    for k in range(int((bottom - LINE_F) / 90) + 1):
        y0 = LINE_F + k * 90
        if k % 2 == 0: d.rectangle([P(30), P(y0), P(1050), P(min(bottom - 20, y0 + 90))], fill=(48, 134, 70))
    d.rectangle([P(30), P(top + 30), P(1050), P(LINE_G)], fill=(40, 112, 60))  # behind the line
    # goal frame + net (seen from above)
    rrect(d, 220, 500, 860, LINE_G, 10, fill=(30, 90, 50))
    for k in range(1, 16): line(d, [(220 + k * 40, 500), (220 + k * 40, LINE_G)], (90, 150, 110), 3)
    for k in range(1, 6): line(d, [(220, 500 + k * 40), (860, 500 + k * 40)], (90, 150, 110), 3)
    line(d, [(220, 500), (860, 500)], (210, 220, 230), 8)
    line(d, [(220, 500), (220, LINE_G)], (210, 220, 230), 8); line(d, [(860, 500), (860, LINE_G)], (210, 220, 230), 8)
    d.rectangle([P(30), P(LINE_G), P(1050), P(LINE_F)], fill=(244, 246, 250))
    circ(d, 220, (LINE_G + LINE_F) / 2, 18, fill=WHITE, outline=DARK, w=4); circ(d, 860, (LINE_G + LINE_F) / 2, 18, fill=WHITE, outline=DARK, w=4)
    label(d, "GOAL", 540, 560, 44, (120, 180, 140))

def lock(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 175 * sc, cy - 44 * sc, cx + 175 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 123 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "THE WATCH", cx + 28 * sc, cy, 36 * sc, WHITE)

def board(d, lamps, t):
    """Game-show PASS/FAIL light board (top-right, clear of the badge)."""
    rrect(d, 540, 326, 985, 420, 22, fill=DARK, outline=PANEL2, w=5)
    label(d, "TEST", 615, 373, 40, MUTED)
    for k, st in enumerate(lamps):
        x = 730 + k * 115
        col = {"r": RED, "g": GREEN, "y": ACC if (t * 4) % 1 < .6 else (90, 80, 30)}.get(st, (40, 46, 70))
        circ(d, x, 373, 34, fill=col, outline=(20, 24, 40), w=4)
        label(d, str(k + 1), x, 373, 36, DARK if st else MUTED)

def inset(d, cx, cy, Rr, ball_y, ok=False):
    """Magnifier on the ball's edge vs the line (x2.4)."""
    z = 2.4; size = P(2 * Rr)
    sub = Image.new("RGB", (size, size), (48, 134, 70)); dd = ImageDraw.Draw(sub)
    loc = lambda wy: Rr + (wy - LINE_G) * z
    dd.rectangle([0, 0, size, P(loc(LINE_G))], fill=(40, 112, 60))
    dd.rectangle([0, P(loc(LINE_G)), size, P(loc(LINE_F))], fill=(244, 246, 250))
    bcy = loc(ball_y); br = BR * z
    circ(dd, Rr, bcy, br + 6, fill=DARK); circ(dd, Rr, bcy, br, fill=BALL_W)
    arc(dd, Rr, bcy, br * .9, 60, 120, SEAM, 6)
    gap = LINE_G - (ball_y + BR)
    if ok and gap > 0:
        y0, y1 = loc(ball_y + BR), loc(LINE_G)
        line(dd, [(Rr + 60, y0 + 4), (Rr + 60, y1 - 4)], GREEN, 8)
        arrowhead(dd, Rr + 60, y0 + 2, -math.pi / 2, 16, GREEN); arrowhead(dd, Rr + 60, y1 - 2, math.pi / 2, 16, GREEN)
    elif gap < 0:
        y0, y1 = loc(LINE_G), loc(min(LINE_F, ball_y + BR))
        d2 = ImageDraw.Draw(sub)
        d2.rectangle([P(Rr - 110), P(y0), P(Rr + 110), P(y1)], outline=RED, width=P(6))
    mask = Image.new("L", (size, size), 0); ImageDraw.Draw(mask).ellipse([0, 0, size - 1, size - 1], fill=255)
    d._image.paste(sub, (P(cx - Rr), P(cy - Rr)), mask)
    circ(d, cx, cy, Rr, outline=CYAN, w=9)
    line(d, [(cx + Rr * .72, cy + Rr * .72), (cx + Rr * 1.05, cy + Rr * 1.05)], (140, 90, 50), 16)
    label(d, "ZOOM", cx, cy - Rr - 26, 30, CYAN)

def stadium(d):
    rrect(d, 30, 330, 1050, 1250, 34, fill=(18, 24, 48))
    arc(d, 540, 1160, 540, 205, 335, (60, 72, 110), 46)       # roof ring
    arc(d, 540, 1160, 470, 205, 335, (36, 44, 74), 26)        # upper stand
    d.rectangle([P(30), P(1120), P(1050), P(1250)], fill=(56, 146, 78))
    line(d, [(30, 1120), (1050, 1120)], (90, 170, 110), 6)
    line(d, [(400, 1120), (400, 1010)], WHITE, 10); line(d, [(400, 1010), (300, 1030)], WHITE, 8)  # goal post side view
CAMS = [(540 + 540 * math.cos(math.radians(a)), 1160 + 540 * math.sin(math.radians(a))) for a in np.linspace(218, 322, 7)]
SB = (470, 1080)  # ball in the stadium view
def camera(d, x, y, sc, glow=0.):
    if sc <= .02: return
    line(d, [(x, y - 26 * sc), (x, y - 50 * sc)], (90, 96, 120), 8 * sc)
    rrect(d, x - 36 * sc, y - 24 * sc, x + 36 * sc, y + 24 * sc, 10 * sc, fill=(66, 72, 92), outline=(120, 130, 160), w=4 * sc)
    circ(d, x, y + 2 * sc, 15 * sc, fill=mix((10, 20, 40), CYAN, .4 + .6 * glow))
    circ(d, x - 5 * sc, y - 3 * sc, 4 * sc, fill=WHITE)

def watch(d, cx, cy, s, txt, lit, t, vib=0.):
    jx = 10 * vib * math.sin(t * 95); jy = 6 * vib * math.cos(t * 83)
    # arm (Rocco's) from the left, fur wrist, paw
    rrect(d, -40, cy - 95 * s, cx - 90 * s, cy + 95 * s, 40 * s, fill=(24, 24, 30))
    rrect(d, cx - 110 * s, cy - 80 * s, cx + 210 * s, cy + 80 * s, 60 * s, fill=FUR)
    circ(d, cx + 250 * s, cy, 92 * s, fill=FUR)
    for k in (-1, 0, 1): circ(d, cx + 330 * s, cy + k * 52 * s, 30 * s, fill=FUR_D)
    cx += jx; cy += jy
    rrect(d, cx - 70 * s, cy - 215 * s, cx + 70 * s, cy + 215 * s, 30 * s, fill=(34, 34, 44))
    rrect(d, cx - 130 * s, cy - 130 * s, cx + 130 * s, cy + 130 * s, 46 * s, fill=(70, 76, 92), outline=(160, 166, 182), w=8 * s)
    rrect(d, cx - 104 * s, cy - 104 * s, cx + 104 * s, cy + 104 * s, 34 * s, fill=mix(DARK, GREEN, .3 * lit))
    rrect(d, cx + 128 * s, cy - 24 * s, cx + 150 * s, cy + 24 * s, 6 * s, fill=(160, 166, 182))
    if txt: label(d, txt, cx, cy, 62 * s, GREEN if lit else MUTED)
    else:
        a = t * 4; line(d, [(cx, cy), (cx + 70 * s * math.cos(a), cy + 70 * s * math.sin(a))], MUTED, 7 * s)
        line(d, [(cx, cy), (cx + 45 * s * math.cos(a / 12), cy + 45 * s * math.sin(a / 12))], MUTED, 9 * s); circ(d, cx, cy, 9 * s, fill=MUTED)
    if vib > 0:
        for k in range(2):
            rr = (180 + k * 36 + 10 * math.sin(t * 30)) * s
            arc(d, cx, cy, rr, -30, 30, ACC, 8 * s); arc(d, cx, cy, rr, 150, 210, ACC, 8 * s)

def phone(d, x0, y0, x1, y1, mood, t):
    rrect(d, x0 + 12, y0 + 16, x1 + 12, y1 + 16, 44, fill=(6, 8, 18))
    rrect(d, x0, y0, x1, y1, 44, fill=(40, 46, 70), outline=(120, 130, 160), w=7)
    rrect(d, x0 + 20, y0 + 40, x1 - 20, y1 - 40, 30, fill=DARK)
    face(d, (x0 + x1) / 2, y0 + 210, mood, (1, 0), t)
    cx = (x0 + x1) / 2; ly = y1 - 130
    arc(d, cx, ly - 22, 26, 180, 360, ACC, 8); rrect(d, cx - 34, ly - 22, cx + 34, ly + 30, 8, fill=ACC)

def photo(d, x0, y0, x1, y1):
    rrect(d, x0 + 10, y0 + 12, x1 + 10, y1 + 12, 6, fill=(6, 8, 18))
    rrect(d, x0, y0, x1, y1, 6, fill=WHITE)
    rrect(d, x0 + 18, y0 + 18, x1 - 18, y1 - 60, 4, fill=(150, 200, 235))
    cx, cy = (x0 + x1) / 2, (y0 + y1 - 42) / 2
    circ(d, cx, cy + 40, 70, fill=(236, 190, 150)); d.chord([P(cx - 74), P(cy - 40), P(cx + 74), P(cy + 60)], 180, 360, fill=(90, 60, 40))
    circ(d, cx - 24, cy + 36, 8, fill=DARK); circ(d, cx + 24, cy + 36, 8, fill=DARK); arc(d, cx, cy + 56, 22, 20, 160, DARK, 5)
    label(d, "PHOTO", cx, y1 - 30, 30, DARK)

# ---------------- scenes ----------------
HEAD = ["ALMOST IN = NO GOAL?", "ALMOST IN = NO GOAL", "THE WATCH KNEW", "CAN IT PASS?", "GOAL LINE TEST", "THE RULE",
        "TEST 1: ON THE LINE", "FAIL.", "TEST 2: MOSTLY OVER", "FAIL.", "TEST 3: ALL THE WAY", "PASS!",
        "THE JUDGES?", "7 CAMERAS PER GOAL", "FROM EVERY SIDE", "NOW, THAT WATCH", "UNDER 1 SECOND", "OFFICIALS ONLY",
        "TOMORROW...", "CASE CRACKED", "SO...", "IS THIS BALL IN?"]

def frame0(d, lt, t):
    """Cold open: ball rolls in and stops almost over the line."""
    pitch(d)
    u = ease(seg(lt, 0, .55)); y = Y_START - (Y_START - Y_ALMOST) * u
    if u < 1: speedlines(d, BX, y, BR, -math.pi / 2, WHITE, 3, 110 * (1 - u) + 20)
    ball(d, BX, y, BR, "happy" if lt < .6 else "suspicious", t, (0, 1))
    raccoon(d, RX, RY, .9, "happy" if lt < .6 else "shock", t)

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'HOW DO REFS KNOW', 'THE BALL CROSSED?'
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
        frame0(d, lt, t)
        if lt > 1.0:  # mid-hook beats for the longer question opener: pulsing ring, then IN?/OUT? flip
            r = BR * (1.28 + .07 * math.sin(lt * 9)) * back(seg(lt, 1.0, 1.25))
            circ(d, BX, Y_ALMOST, r, outline=ACC, w=8)
        if lt > 1.8:
            label(d, "IN?" if int((lt - 1.8) * 2.5) % 2 == 0 else "OUT?", BX + 300, Y_ALMOST - 150,
                  86 * back(seg(lt, 1.8, 2.05)), ACC if int((lt - 1.8) * 2.5) % 2 == 0 else PINK, 7)
    elif i == 1:
        pitch(d); ball(d, BX, Y_ALMOST, BR, "sad", t, (0, 1))
        raccoon(d, RX, RY, .9, "angry", t)
        stamp(d, "NO GOAL", 430, 1020, 110, RED, back(seg(lt, 0, .22)))
    elif i == 2:
        watch(d, 470, 760, .85, None, 0, t)
        s = back(seg(lt, .25, .5))
        if lt < dur - .5: lock(d, 540, 1080, 1.5 * s)
        else:
            u = ease(seg(lt, dur - .5, dur)); lock(d, 540 + (290 - 540) * u, 1080 + (365 - 1080) * u, 1.5 - .65 * u)
        if lt > .3:
            for k in range(3): label(d, ".", 400 + k * 70, 560 - 20 * abs(math.sin(t * 6 + k)), 120, ACC)
    elif i in (3, 4):
        s = back(seg(lt, 0, .3)) if i == 3 else 1
        rrect(d, 540 - 430 * s, 520 - 0, 540 + 430 * s, 520 + 380 * s, 40, fill=(60, 20, 80), outline=ACC, w=10)
        if s > .6:
            n = 0
            for k in range(14):
                for (x, y) in ((140 + k * 61, 540), (140 + k * 61, 880)):
                    on = (k + int(t * 10)) % 2 == 0
                    circ(d, x, y, 11, fill=ACC if on else (110, 80, 30)); n += 1
            label(d, "CAN IT", 540, 650, 120 * (back(seg(lt, .1, .35)) if i == 3 else 1), ACC, 8)
            label(d, "PASS?", 540, 780, 130 * (back(seg(lt, .2, .45)) if i == 3 else 1), WHITE, 8)
        if i == 4:
            p = back(seg(lt, 0, .25))
            rrect(d, 540 - 230 * p, 950, 540 + 230 * p, 1030, 40, fill=GREEN)
            if p > .6: label(d, "GOAL LINE TEST", 540, 990, 46, DARK)
        bob = 18 * abs(math.sin(t * 5))
        ball(d, 260, 1110 - bob, 70, "happy", t)
        host(d, t, "happy", RX, RY + 30)
    elif i == 5:
        rrect(d, 30, 330, 1050, 1250, 34, fill=(40, 112, 60))
        d.rectangle([P(30), P(940), P(1050), P(1250)], fill=(56, 146, 78))
        d.rectangle([P(30), P(880), P(1050), P(940)], fill=(244, 246, 250))
        label(d, "GOAL SIDE", 880, 450, 34, (150, 200, 165)); label(d, "FIELD", 150, 1200, 34, (160, 215, 175))
        u = ease(seg(lt, .5, dur * .7)); r = 160
        cy = 910 - (910 - (880 - r - 26)) * u
        ball(d, 470, cy, r, "suspicious" if u < 1 else "happy", t, (0, 1))
        p1 = back(seg(lt, .1, .35)); p2 = back(seg(lt, .3, .55))
        if p1 > 0:
            rrect(d, 700, cy - 40 * p1, 700 + 300 * p1, cy + 40 * p1, 40, fill=ACC)
            if p1 > .6: label(d, "WHOLE BALL", 850, cy, 38, DARK)
        if p2 > 0:
            rrect(d, 650, 990 - 40 * p2, 650 + 340 * p2, 990 + 40 * p2, 40, fill=WHITE)
            if p2 > .6: label(d, "WHOLE LINE", 820, 990, 38, DARK)
        for k in range(0, 1020, 40): line(d, [(30 + k, 880), (30 + k + 22, 880)], ACC if u >= 1 else RED, 6)
        if u >= 1:
            check(d, 470, 610 - r - 20 + 40, 90, GREEN, seg(lt, dur * .7, dur * .7 + .3))
    elif 6 <= i <= 11:
        pitch(d)
        lamps = {6: ["y", None, None], 7: ["r", None, None], 8: ["r", "y", None], 9: ["r", "r", None],
                 10: ["r", "r", "y"], 11: ["r", "r", "g"]}[i]
        board(d, lamps, t)
        if i == 6: y = 1010 - (1010 - Y_ON) * ease(seg(lt, 0, .55)); mood = "neutral"
        elif i == 7: y = Y_ON; mood = "sad"
        elif i == 8: y = Y_ON - (Y_ON - Y_ALMOST) * ease(seg(lt, 0, .5)); mood = "suspicious"
        elif i == 9: y = Y_ALMOST; mood = "angry"
        elif i == 10: y = Y_ALMOST - (Y_ALMOST - Y_OVER) * ease(seg(lt, 0, .5)); mood = "suspicious"
        else: y = Y_OVER; mood = "happy"
        if i in (6, 8, 10) and lt < .5: speedlines(d, BX, y, BR, -math.pi / 2, WHITE, 3, 70)
        ball(d, BX, y, BR, mood, t, (0, 1))
        host(d, t, {7: "shock", 9: "angry", 11: "happy"}.get(i, "neutral"))
        if i in (8, 9, 10, 11) and not (i == 8 and lt < .45):
            sc = back(seg(lt, .45, .7)) if i == 8 else 1
            inset(d, 250, 1030, 150 * max(.05, sc), y, ok=i in (10, 11))
        if i in (7, 9):
            label(d, "FAIL.", 560, 1060 if i == 7 else 960, 150 * back(seg(lt, 0, .22)), RED, 8)
            if i == 7: xmark(d, BX, Y_ON, 120 * back(seg(lt, 0, .2)))
        if i == 11:
            label(d, "PASS!", 600, 1000, 160 * back(seg(lt, 0, .22)), GREEN, 8)
            for k in range(26):
                random.seed(600 + k)
                x = random.uniform(60, 1020); y0 = random.uniform(-200, 300); sp = random.uniform(500, 900)
                yy = 330 + y0 + sp * lt
                if 330 < yy < 1240:
                    col = [ACC, PINK, CYAN, GREEN, WHITE][k % 5]
                    rrect(d, x - 9, yy - 14, x + 9, yy + 14, 3, fill=col)
    elif i in (12, 13, 14):
        stadium(d)
        n = 0
        for k, (x, y) in enumerate(CAMS):
            if i == 12:
                if lt > k * .08: label(d, "?", x, y, 60 * back(seg(lt, k * .08, k * .08 + .2)), MUTED, 4)
            else:
                p = seg(lt, .05 + k * .16, .25 + k * .16) if i == 13 else 1
                if p > 0: n += 1
                camera(d, x, y, back(p), glow=1 if i == 14 else p)
        if i == 13:
            if n: label(d, str(n), 540, 760, 200 * (1 + .25 * math.exp(-(lt - .05 - (n - 1) * .16) * 12)), ACC, 9)
        if i == 14:
            for k, (x, y) in enumerate(CAMS):
                p = ease(seg(lt, k * .13, k * .13 + .3))
                if p > 0:
                    ex, ey = x + (SB[0] - x) * p, y + 30 + (SB[1] - y - 30) * p
                    for j in range(0, 20):
                        a0, a1 = j / 20, (j + .55) / 20
                        if a1 <= p: line(d, [(x + (SB[0] - x) * a0, y + 30 + (SB[1] - y - 30) * a0), (x + (SB[0] - x) * a1, y + 30 + (SB[1] - y - 30) * a1)], CYAN, 5)
            if lt > 1.15:
                q = back(seg(lt, 1.15, 1.4))
                circ(d, SB[0], SB[1], 95 * q + 8 * math.sin(t * 12), outline=GREEN, w=7)
                line(d, [(SB[0] - 130 * q, SB[1]), (SB[0] + 130 * q, SB[1])], GREEN, 5); line(d, [(SB[0], SB[1] - 130 * q), (SB[0], SB[1] + 130 * q)], GREEN, 5)
                label(d, "LOCKED", SB[0], 900, 60 * q, GREEN, 6)
        ball(d, SB[0], SB[1], 58, {12: "suspicious", 13: "shock", 14: "shock" if lt < 1.15 else "happy"}[i], t, (0, -1))
        raccoon(d, 860, 1110, .62, "neutral" if i != 12 else "neutral", t, glass=i == 12)
    elif i == 15:
        watch(d, 470, 820, .85, None, 0, t)
        u = ease(seg(lt, 0, .45))
        burst(d, 540, 560, 360 * seg(lt, .35, .9), mix((0, 0, 0), PINK, .6), 16, lt)
        lock(d, 290 + (540 - 290) * u, 365 + (560 - 365) * u, .85 + .75 * u, unlock=seg(lt, .4, .7))
    elif i == 16:
        lit = lt > .35
        on = lit and ((lt * 5) % 1 < .7)
        watch(d, 470, 760, 1.1, "GOAL" if on else ("" if lit else None), 1 if on else 0, t, vib=1 if lit else 0)
        p = back(seg(lt, .5, .8))
        rrect(d, 540 - 250 * p, 1080, 540 + 250 * p, 1170, 45, fill=ACC)
        if p > .6: label(d, "< 1 SECOND", 540, 1125, 56, DARK)
        fill = ease(seg(lt, .1, .35))
        rrect(d, 290, 1200, 790, 1226, 13, fill=(40, 46, 70)); rrect(d, 290, 1200, 290 + 500 * max(.04, fill), 1226, 13, fill=GREEN)
    elif i == 17:
        rrect(d, 30, 330, 1050, 1250, 34, fill=(30, 26, 60))
        cols = [(255, 120, 170), (64, 214, 255), (255, 204, 51), (52, 230, 140), (180, 130, 255), (255, 150, 90)]
        for r_ in range(3):
            for c_ in range(6):
                k = r_ * 6 + c_; x = 120 + c_ * 150 + (r_ % 2) * 40; y = 520 + r_ * 150
                if x > 900 and r_ == 2: continue
                circ(d, x, y + 50, 52, fill=mix(cols[k % 6], (30, 26, 60), .45))
                circ(d, x, y, 34, fill=(236, 200, 170) if k % 3 else (170, 120, 90))
                p = seg(lt, .1 + k * .07, .25 + k * .07)
                if p > 0: label(d, "?", x + 28, y - 50, 54 * back(p), WHITE, 5)
        raccoon(d, 820, 1090, .78, "happy", t)
        g = .5 + .5 * math.sin(t * 14)
        circ(d, 700, 1120, 54 + 10 * g, fill=mix((30, 26, 60), GREEN, .35 * g))
        rrect(d, 660, 1080, 740, 1160, 20, fill=(70, 76, 92), outline=(160, 166, 182), w=5)
        label(d, "GOAL", 700, 1120, 22, GREEN)
        label(d, "ONLY THE REF'S WATCH", 420, 1215, 36, GREEN, 5)
    elif i == 18:
        u = ease(seg(lt, .2, 1.2))
        phone(d, 120, 470, 500, 1150, "suspicious" if lt < 1.3 else "shock", t)
        x0 = 640 - 60 * u + 12 * math.sin(t * 3)
        photo(d, x0, 560 - 20 * u, x0 + 300, 950 - 20 * u)
        if lt > .4:
            for k in range(3):
                xx = 560 - 30 * k + 20 * math.sin(lt * 6 + k)
                arrowhead(d, xx, 760, math.pi, 30, mix(BG_TOP, ACC, 1 - k * .3))
        q = back(seg(lt, 1.2, 1.5))
        label(d, "?", 800, 1060, 140 * q, ACC, 8)
    elif i == 19:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 20:
        pitch(d); ball(d, BX, Y_ALMOST, BR, "suspicious", t, (0, 1))
        raccoon(d, RX, RY, .9, "neutral", t, glass=True)
        for k in range(3): label(d, ".", 400 + k * 60, 1060, 110 * back(seg(lt, k * .12, k * .12 + .2)), ACC)
    elif i == 21:
        pitch(d)
        u = ease(seg(lt, dur - .4, dur - .05))
        y = Y_ALMOST + (Y_START - Y_ALMOST) * u
        ball(d, BX, y, BR, "shock" if lt < dur - .4 else "happy", t, (0, 1))
        if u < .1: label(d, "?", BX, 470, 150 * back(seg(lt, 0, .25)), ACC, 8)
        raccoon(d, RX, RY, .9, "shock" if lt < dur - .4 else "happy", t)

FLASH = {1, 11, 19}
PUNCH = {0: .08, 1: .1, 3: .1, 5: .05, 6: .05, 7: .1, 8: .05, 9: .1, 10: .05, 11: .12, 12: .05, 13: .05, 15: .1, 16: .08, 17: .05, 18: .06, 19: .1, 20: .05}
SHAKE = [(1, 0, .35), (7, 0, .3), (9, 0, .35), (16, .35, .3)]

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 3 <= i <= 14: lock(d, 290, 365, .85 + .04 * math.sin(t * 6))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 20: z = 1 + .06 * ease(seg(lt, 0, dur))
    if i == 0:
        for tk in (1.0, 1.8):
            if lt > tk: z += .05 * math.exp(-(lt - tk) * 9)
    if i == 13:
        k = int(max(0, lt - .05) / .16)
        if k < 7: z += .02 * math.exp(-(lt - .05 - k * .16) * 14)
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
    _b = R.BOUNDS[i]; _lt = (f - _b[0]) / FPS; _dur = (_b[1] - _b[0]) / FPS
    if i == 0: house_box(d, f / FPS, 1.0)
    else:
        R.draw_header(d, HEAD[i], lt if i else 1.0)
        if i == R.N - 1: house_box(d, f / FPS, R.seg(_lt, _dur - .55, _dur - .25))
    R.draw_caption(d, t)
    return img

# ---------------- sound ----------------
SR = R.SR
def drumroll(dur=.5):
    n = int(dur * SR); out = np.zeros(n); k = 0
    while k * SR / 28 < n:
        at = int(k * SR / 28); x = R.onepole(R.noise(.04, .012), .7); e = min(n, at + len(x))
        out[at:e] += x[:e - at] * (.3 + .7 * k / (dur * 28)); k += 1
    return out
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def buzz_s(): return R.onepole(R.tone(98, .32, .25, "sq") * .5 + R.tone(104, .32, .25, "sq") * .5, .2) * .7
def vibe():
    n = int(.3 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * 165 * tt) * (np.sin(2 * np.pi * 28 * tt) > 0) * np.exp(-tt * 4) * .8
def kick(): return R.sweep(150, 50, .25, .1)
def chime():
    return (R.tone(1319, .5, .2) + .6 * R.tone(1976, .5, .15)) * .5
R.SFX.update({"drumroll": drumroll, "jingle": jingle, "buzz_s": buzz_s, "vibe": vibe, "kick": kick, "chime": chime})
R.GAIN.update({"drumroll": .5, "jingle": .45, "buzz_s": .5, "vibe": .5, "kick": .6, "chime": .35})
R.EVENTS.clear()
R.EVENTS.update({0: [(.0, "kick"), (.58, "thud")], 1: [(0, "thud")], 2: [(.3, "tick"), (.75, "tick"), (1.2, "tick")],
                 3: [(.76, "chime")], 4: [(1.08, "drumroll")], 5: [(0, "pop"), (1.9, "pop")],
                 6: [(0, "kick")], 7: [(.48, "buzz_s")], 8: [(0, "kick")], 9: [(.56, "buzz_s")], 10: [(0, "kick")],
                 11: [(.0, "ding")], 12: [(0, "whoosh")], 13: [(.05 + k * .16, "tick") for k in range(7)],
                 14: [(1.15, "pop")], 15: [(0, "riser"), (.9, "boom")], 16: [(.35, "vibe"), (.75, "vibe"), (2.8, "vibe")],
                 17: [(.1 + k * .07, "tick") for k in range(0, 16, 3)], 18: [(0, "whoosh")], 19: [(.1, "jingle")],
                 20: [(0, "pop")], 21: [(dur, "whoosh") for dur in (1.1,)]})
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
    with Pool(2) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    R.mux_final_v2()
    print("done")
