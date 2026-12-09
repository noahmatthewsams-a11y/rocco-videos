"""Episode 3 - POV: You're an answer. How Krillion scores your answer.
Built on rocco_engine (shared look, Rocco, captions, camera, sound)."""
import math, os, random, subprocess, sys
sys.path.insert(0, "/home/claude/plugin/viral-video-maker/skills/explainer-video-production/scripts")
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, plush, meter, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead,
                          arc, burst, speedlines, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE, MUTED, DARK, PANEL,
                          PANEL2, BG_TOP)

OCEAN = (20, 60, 110); SAND = (214, 180, 120)

# ---------------- props ----------------
def phone(d, x0, y0, x1, y1, typed, cursor=True, result=None, enter=0., t=0.):
    rrect(d, x0 + 12, y0 + 16, x1 + 12, y1 + 16, 50, fill=(6, 8, 18))
    rrect(d, x0, y0, x1, y1, 50, fill=(16, 22, 40), outline=PANEL2, w=8)
    cx = (x0 + x1) / 2
    label(d, "TODAY'S PROMPT", cx, y0 + 80, 30, MUTED)
    label(d, "NAME A FISH", cx, y0 + 150, 64, WHITE)
    rrect(d, x0 + 40, y0 + 230, x1 - 40, y0 + 330, 22, fill=(8, 12, 24), outline=CYAN, w=5)
    txt = typed + ("|" if cursor and (t * 2) % 1 < .6 else "")
    label(d, txt, x0 + 70, y0 + 280, 52, WHITE, anchor="lm")
    bx = mix((40, 120, 200), ACC, enter)
    rrect(d, cx - 120, y0 + 360, cx + 120, y0 + 440, 22, fill=bx)
    label(d, "ENTER", cx, y0 + 400, 40, DARK)
    if result:
        rrect(d, x0 + 30, y0 + 480, x1 - 30, y0 + 620, 22, fill=(20, 70, 40), outline=GREEN, w=5)
        label(d, result[0], cx, y0 + 525, 34, GREEN)
        label(d, result[1], cx, y0 + 580, 40, WHITE)

def fish(d, x, y, s=1.0, t=0., face=1):
    wob = math.sin(t * 9) * 8 * s
    tail = [(x - face * 120 * s, y), (x - face * 190 * s, y - 60 * s + wob), (x - face * 190 * s, y + 60 * s + wob)]
    d.polygon([(P(a), P(b)) for a, b in tail], fill=(150, 160, 175))
    d.ellipse([P(x - 135 * s), P(y - 75 * s), P(x + 135 * s), P(y + 75 * s)], fill=(205, 212, 222))
    for k in (-1, 0, 1):  # three dark bands
        bx = x + k * 62 * s
        d.chord([P(bx - 18 * s), P(y - 74 * s), P(bx + 18 * s), P(y + 74 * s)], 0, 360, fill=(40, 44, 56))
    circ(d, x + face * 95 * s, y - 20 * s, 14 * s, fill=WHITE); circ(d, x + face * 99 * s, y - 20 * s, 7 * s, fill=DARK)
    arc(d, x + face * 112 * s, y + 18 * s, 14 * s, 200 if face > 0 else -20, 340 if face > 0 else 120, DARK, 5 * s)

def card(d, x, y, txt, s=1.0, col=CYAN):
    w = max(220, 34 * len(txt)) * s
    rrect(d, x - w / 2, y - 48 * s, x + w / 2, y + 48 * s, 24 * s, fill=(10, 16, 32), outline=col, w=6 * s)
    label(d, txt, x, y, 44 * s, WHITE)

def book(d, x, y, title, col, s=1.0):
    rrect(d, x - 120 * s, y - 150 * s, x + 120 * s, y + 150 * s, 16, fill=col)
    rrect(d, x - 104 * s, y - 134 * s, x + 104 * s, y + 134 * s, 10, outline=mix(col, WHITE, .5), w=4)
    label(d, title, x, y, 30 * s, WHITE, 3, (0, 0, 0))

def chest(d, x, y, s=1.0, open_=0., t=0.):
    rrect(d, x - 190 * s, y - 40 * s, x + 190 * s, y + 130 * s, 18, fill=(130, 80, 40), outline=(80, 46, 20), w=8)
    if open_ > 0:
        for k, col in enumerate([(120, 200, 255), (255, 120, 170), (120, 255, 180), (255, 220, 90)]):
            gx = x - 120 * s + k * 80 * s; gy = y - 40 * s - 40 * open_ * s - 10 * math.sin(t * 5 + k)
            d.polygon([(P(gx), P(gy - 34 * s)), (P(gx + 28 * s), P(gy)), (P(gx), P(gy + 34 * s)), (P(gx - 28 * s), P(gy))], fill=col)
    ly = y - 40 * s - 120 * open_ * s
    d.chord([P(x - 190 * s), P(ly - 110 * s), P(x + 190 * s), P(ly + 60 * s)], 180, 360, fill=(150, 95, 50))
    rrect(d, x - 26 * s, y - 50 * s, x + 26 * s, y + 10 * s, 8, fill=ACC)

def gauge(d, cx, cy, r, val, labels=("EVERYWHERE", "ALMOST NEVER")):
    for k in range(20):
        a0 = 180 + k * 9; col = mix(GREEN, RED, k / 19)
        arc(d, cx, cy, r, a0, a0 + 8, col, 34)
    ang = math.radians(180 + 180 * max(0, min(1, val)))
    line(d, [(cx, cy), (cx + (r - 40) * math.cos(ang), cy + (r - 40) * math.sin(ang))], WHITE, 14)
    circ(d, cx, cy, 26, fill=WHITE)
    label(d, labels[0], cx - r, cy + 50, 28, GREEN); label(d, labels[1], cx + r, cy + 50, 28, RED)

TIERS = [("PLANKTON", 10, (120, 200, 255)), ("TOO CLEVER", 15, (255, 150, 90)), ("SCHOOLER", 30, (90, 170, 255)),
         ("RARE", 60, (150, 120, 255)), ("DEEP CUT", 85, (60, 90, 220)), ("ONE IN A KRILLION", 100, ACC)]
def ladder(d, hi=None, t=0., top=420):
    for k, (nm, pts, col) in enumerate(TIERS):
        y = top + k * 112
        on = hi == k
        rrect(d, 130, y, 950, y + 92, 18, fill=mix((14, 24, 50), col, .55 if on else .16), outline=col if on else PANEL2, w=7 if on else 3)
        label(d, nm, 170, y + 46, 40 if on else 34, WHITE, anchor="lm")
        label(d, f"{pts} PTS · {pts * 10} M", 920, y + 46, 30 if on else 26, col, anchor="rm")

# ---------------- scenes ----------------
HEAD = ["NEW CASE: KRILLION", "WATCH THIS", "SEA MONKEY = A FISH?", "THE TOP PRIZE", "ISN'T THE RAREST", "CHECKPOINT 1: ANSWER KEY", "CHECKPOINT 2: AUTOCORRECT",
        "MEET THE SEA DONKEY", "ONE LETTER OFF", "CHECKPOINT 3: RARITY METER", "EVERYDAY WORD?", "PLANKTON",
        "+10 POINTS", "THE \"OBSCURE\" PICK", "TOO CLEVER", "+15 POINTS", "THE TOP PRIZE", "ONE IN A KRILLION",
        "HAND-PICKED", "YOUR TURN", "CASE CRACKED", "NOW GO TRY IT"]
PX0, PY0, PX1, PY1 = 110, 420, 700, 1140
RX, RY = 820, 1070

def old_scene(i, d, lt, dur, t):
    cx, cy = 540, 780
    if i == 0:
        enter = 1 if .55 < lt < .8 else 0
        res = ("MATCHED:", "THREEBANDED SHEEPHEAD") if lt > .8 else None
        phone(d, PX0, PY0, PX1, PY1, "sea monkey", cursor=lt < .55, result=res, enter=enter, t=t)
        if lt > .9:
            v = ease(seg(lt, .9, 1.4))
            if v < 1:
                fx, fy = 420 + 360 * v, 1000 - 360 * v
                speedlines(d, fx, fy, 90, -math.pi / 4, WHITE, 3, 110)
            else:  # fish loops around the phone, showing off
                a = (lt - 1.4) * 2.6
                fx, fy = 640 + 170 * math.cos(a), 600 + 110 * math.sin(a)
            fish(d, fx, fy, .7 + .1 * math.sin(lt * 6), t, face=1 if (v < 1 or math.sin((lt - 1.4) * 2.6) < 0) else -1)
        if lt > 1.9:
            label(d, "WAIT, WHAT?!", 410, 1240 - 60, 70 * back(seg(lt, 1.9, 2.15)), ACC, 7)
        raccoon(d, RX, RY, .9, "shock" if lt > .9 else "neutral", t)
    elif i in (1, 2, 14, 15, 16):
        # ocean floor + chest
        d.rectangle([P(0), P(1120), P(W), P(1200)], fill=SAND)
        if i == 1:
            chest(d, cx, 980, back(seg(lt, 0, .35)), 0, t)
            for k in range(6): circ(d, cx - 300 + k * 120, 600 + 40 * math.sin(lt * 3 + k), 10, fill=mix(BG_TOP, CYAN, .5))
            label(d, "?", cx, 700, 160 * back(seg(lt, .2, .5)), ACC, 8)
        elif i == 2:
            chest(d, cx, 980, 1, 0, t)
            rx_, ry_ = 300, 640
            d.polygon([(P(rx_ - 60), P(ry_ + 40)), (P(rx_ - 20), P(ry_ - 50)), (P(rx_ + 60), P(ry_ - 10)), (P(rx_ + 40), P(ry_ + 50))], fill=(70, 70, 80))
            label(d, "RAREST", rx_, ry_ + 100, 34, MUTED)
            if lt > .3: from rocco_engine import xmark; xmark(d, rx_, ry_, 150 * back(seg(lt, .3, .55)))
            raccoon(d, RX, RY - 40, .8, "shock", t)
        elif i == 14:
            chest(d, cx, 980, 1, .15 * math.sin(lt * 20) ** 2, t)
            raccoon(d, 250, RY - 40, .8, "neutral", t, glass=True)
        elif i == 15:
            chest(d, cx, 980, 1, ease(seg(lt, 0, .5)), t)
            burst(d, cx, 860, 330 * seg(lt, .2, .8), mix((0, 0, 0), ACC, .5), 16, lt)
            raccoon(d, 220, RY - 40, .8, "shock", t)
        else:
            chest(d, cx, 980, 1, 1, t)
            # Rocco picks the glowing pearl
            u = ease(seg(lt, 0, .8))
            px, py = cx + 40, 860 - 260 * u
            circ(d, px, py, 70 + 10 * math.sin(lt * 8), fill=mix((0, 0, 0), ACC, .35))
            circ(d, px, py, 46, fill=(250, 245, 235)); arc(d, px, py, 30, 200, 260, WHITE, 8)
            if lt > .7: label(d, "MOST SATISFYING", px, py - 110, 54 * back(seg(lt, .7, .95)), ACC, 7)
            for k in range(6):
                a = lt * 3 + k * math.pi / 3; rr = 95 + 10 * math.sin(lt * 9 + k)
                line(d, [(px + rr * math.cos(a), py + rr * math.sin(a)), (px + (rr + 28) * math.cos(a), py + (rr + 28) * math.sin(a))], ACC, 8)
            if lt > 1.3: stamp(d, "HAND-PICKED", cx, 1060, 70, GREEN, back(seg(lt, 1.3, 1.5)))
            raccoon(d, 220, RY - 40, .8, "happy", t, glass=True)
    elif i == 3:
        for k, (nm, col) in enumerate([("DICTIONARY", (180, 60, 60)), ("WIKI", (60, 120, 200)), ("ENCYCLOPEDIA", (60, 150, 90))]):
            appear = seg(lt, .5 + k * .45, .8 + k * .45)
            merge = ease(seg(lt, 2.4, 3.2))
            bx = 230 + k * 310 + (cx - (230 + k * 310)) * merge; by = 560 + 140 * merge
            if appear > 0 and merge < .98: book(d, bx, by, nm, col, back(appear) * (1 - .6 * merge))
        if lt > 2.9:
            s2 = back(seg(lt, 2.9, 3.3))
            rrect(d, cx - 260 * s2, 560, cx + 260 * s2, 980, 20, fill=(240, 232, 210))
            if s2 > .7:
                label(d, "ANSWER KEY", cx, 610, 46, DARK)
                for k in range(6): line(d, [(cx - 200, 680 + k * 48), (cx + 200 - (k % 3) * 60, 680 + k * 48)], (150, 140, 120), 10)
        if lt > dur - .75:  # sound-only beat: a made-up answer sinks
            v = ease(seg(lt, dur - .75, dur))
            card(d, 800, 1030 + 140 * v, "FISHY MCFISH", .7, RED)
            label(d, "NOT ON THE LIST = SUNK", cx, 1110, 40 * back(seg(lt, dur - .75, dur - .5)), RED, 5)
    elif i == 4:
        rrect(d, cx - 280, 560, cx + 280, 960, 30, fill=PANEL, outline=CYAN, w=8)
        label(d, "AUTOCORRECT", cx, 610, 46, CYAN)
        for k in range(3):
            a0 = lt * 160 * (1 if k % 2 else -1)
            gx, gy = cx - 150 + k * 150, 800
            for j in range(8):
                aa = math.radians(a0 + j * 45)
                line(d, [(gx + 40 * math.cos(aa), gy + 40 * math.sin(aa)), (gx + 62 * math.cos(aa), gy + 62 * math.sin(aa))], MUTED, 16)
            circ(d, gx, gy, 44, fill=(90, 100, 120)); circ(d, gx, gy, 16, fill=PANEL)
        u = ease(seg(lt, 0, .8)); card(d, cx - 420 + 420 * u, 460, "sea monkey", .9)
        label(d, "ALSO CHECKS NICKNAMES", cx, 1040, 40, WHITE, 5)
    elif i == 5:
        fish(d, cx, 760, 1.25 * back(seg(lt, 0, .35)), t)
        if lt > .5:
            s2 = back(seg(lt, .5, .8))
            rrect(d, cx - 260 * s2, 940, cx + 260 * s2, 1040, 20, fill=ACC)
            if s2 > .7: label(d, "a.k.a. SEA DONKEY", cx, 990, 44, DARK)
        label(d, "THREEBANDED SHEEPHEAD", cx, 560, 40, WHITE, 5)
    elif i == 6:
        u = seg(lt, .15, .5)
        word = "SEA DONKEY" if u >= 1 else "SEA MONKEY"
        label(d, word, cx, 640, 110, WHITE, 8)
        # highlight the changing letter (4th char)
        rrect(d, cx - 95, 570, cx - 15, 710, 14, outline=RED, w=10)
        if lt > .55:
            label(d, "= FISH", cx, 820, 120 * back(seg(lt, .55, .8)), GREEN, 8)
            fish(d, cx, 1010, .6, t)
    elif i in (7, 8):
        gauge(d, cx, 860, 330, (.25 if i == 8 else .15 + .7 * (.5 + .5 * math.sin(lt * 2.2))))
        if i == 7:
            icons = [("BOOKS", 220), ("NEWS", 540), ("WEB", 860)]
            for k, (nm, x) in enumerate(icons):
                p = seg(lt, .2 + k * .3, .5 + k * .3)
                if p > 0:
                    rrect(d, x - 110 * back(p), 420, x + 110 * back(p), 520, 18, fill=PANEL, outline=PANEL2, w=4)
                    label(d, nm, x, 470, 36 * back(p), WHITE)
            label(d, "HOW OFTEN DO PEOPLE WRITE YOUR WORD?", cx, 1000, 34, MUTED)
        else:
            card(d, cx, 1010, "salmon", back(seg(lt, 0, .3)))
            label(d, "COMMON", 330, 1110, 40, GREEN)
    elif i in (9, 10):
        ladder(d, 0, t)
        card(d, 560, 466, "salmon", .7)
        if i == 10: label(d, "+10", 820, 380, 120 * back(seg(lt, 0, .3)), ACC, 8)
        for k in range(14):
            random.seed(k); circ(d, random.uniform(150, 600), random.uniform(430, 500), 5, fill=(170, 230, 255))
    elif i == 11:
        for k in range(9):
            r_, c_ = divmod(k, 3); x = 240 + c_ * 300; y = 520 + r_ * 210
            p = seg(lt, k * .12, k * .12 + .3)
            if p > 0:
                raccoon(d, x, y + 60, .42 * back(p), "happy", t)
                rrect(d, x + 40, y - 120, x + 150, y - 50, 20, fill=WHITE)
                label(d, "!!", x + 95, y - 85, 40, ACC)
        label(d, "EVERYONE'S 'SECRET' PICK", cx, 1180, 44, WHITE, 5)
    elif i in (12, 13):
        ladder(d, 1, t)
        # trapdoor drop into Too Clever
        v = ease(seg(lt, 0, .45)) if i == 12 else 1
        card(d, 560, 420 + 158 * v, "\"obscure\"", .7, (255, 150, 90))
        if i == 13:
            label(d, "+15", 820, 380, 120 * back(seg(lt, 0, .3)), (255, 150, 90), 8)
            raccoon(d, RX, RY + 30, .7, "sad", t)
    elif i == 17:
        for k in range(4):
            p = seg(lt, k * .2, k * .2 + .3); x = 250 + (k % 2) * 520; y = 560 + (k // 2) * 220
            if p > 0:
                s2 = back(p)
                rrect(d, x - 200 * s2, y - 70 * s2, x + 200 * s2, y + 70 * s2, 30, fill=WHITE)
                d.polygon([(P(x - 60), P(y + 60 * s2)), (P(x - 20), P(y + 60 * s2)), (P(x - 70), P(y + 110 * s2))], fill=WHITE)
                label(d, ["1,000 M?", "DEEP CUT?", "PLANKTON :(", "ONE IN A KRILLION"][k], x, y, 34 * s2, DARK)
        for k in range(3):
            yy = 1010 + ((lt * 260 + k * 60) % 180)
            arrowhead(d, cx, yy, math.pi / 2, 40, mix(BG_TOP, ACC, 1 - (yy - 1010) / 180))
    elif i == 18:
        burst(d, cx, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, cx, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", cx, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 19:
        n = min(10, int(lt / (dur * .7 / 10)) + 1)
        phone(d, PX0, PY0, PX1, PY1, "sea monkey"[:n], cursor=True, t=t)
        raccoon(d, RX, RY, .9, "neutral" if lt > dur - .4 else "happy", t)

def hook_q(d, lt, t, prog=1.0):
    """Opening question frame (also rebuilt at the end so the video loops)."""
    phone(d, PX0, PY0 + 140, PX1, PY1 + 40, "", cursor=True, t=t)
    for k in range(5):  # orbiting question marks
        a = t * 1.6 + k * 2 * math.pi / 5
        label(d, "?", 470 + 400 * math.cos(a), 880 + 330 * math.sin(a), 110 + 20 * math.sin(t * 5 + k), mix(ACC, PINK, k / 4), 8)
    sc = back(prog)
    rrect(d, 540 - 430 * sc, 360, 540 + 430 * sc, 520, 30, fill=ACC)
    if sc > .6:
        label(d, "HOW DOES KRILLION", 540, 405, 60, DARK)
        label(d, "GET ITS ANSWERS?", 540, 475, 60, DARK)
    raccoon(d, RX, RY + 20, .9, "neutral", t, glass=True)

def scene(i, d, lt, dur, t):
    if i == 0:
        hook_q(d, lt, t)
    elif i == 1:  # "Watch." — zoom into the phone, prompt slams in
        s2 = back(seg(lt, 0, .3))
        phone(d, PX0, PY0, PX1, PY1, "", cursor=True, t=t)
        for k in range(3):  # tap ripples on the answer box
            rr = ((lt * 2.4 + k / 3) % 1)
            circ(d, 405, PY0 + 280, 40 + 160 * rr, outline=mix(BG_TOP, CYAN, 1 - rr), w=6)
        raccoon(d, RX, RY, .9, "neutral", t, glass=True)
    elif i == 21 and lt > dur - .5:  # loop back into the opening frame
        hook_q(d, lt, t, ease(seg(lt, dur - .5, dur - .25)))
    else:
        old_scene(i - 2, d, lt, dur, t)

FLASH = {8, 14, 17, 20}
PUNCH = {0: .0, 1: .1, 2: .06, 3: .08, 4: .06, 5: .06, 7: .08, 8: .12, 9: .05, 11: .08, 12: .08, 14: .12, 15: .06, 16: .06, 17: .1, 18: .08, 19: .06, 20: .1}
SHAKE = [(2, .55, .35), (8, .5, .35), (14, .4, .35)]

def lock(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 220 * sc, cy - 44 * sc, cx + 220 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 168 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "SECRET TOP PRIZE", cx + 28 * sc, cy, 32 * sc, WHITE)

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(18):  # rising bubbles
        random.seed(k * 13)
        x = (random.uniform(0, W) + 10 * math.sin(t + k)) % W; y = (random.uniform(0, H) - t * random.uniform(30, 70)) % H
        circ(d, x, y, random.uniform(4, 9), outline=mix(BG_TOP, CYAN, .5), w=3)
    scene(i, d, lt, dur, t)
    if 5 <= i <= 15: lock(d, 300, 365, .85 + .04 * math.sin(t * 6))
    if i == 4 and lt > dur - .45:
        u = ease(seg(lt, dur - .45, dur)); lock(d, 540 + (300 - 540) * u, 700 + (365 - 700) * u, 1.6 - .75 * u)
    if i == 16: lock(d, 300 + 240 * ease(seg(lt, 0, .5)), 365, .85, unlock=ease(seg(lt, .4, .9)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    for bi, times in ((2, (.8, 1.4, 1.9)), (18, (.7, 1.3, 1.9)), (0, (.6, 1.4, 2.2))):
        if i == bi:
            past = [tb for tb in times if lt >= tb]
            if past: z += .05 * math.exp(-(lt - past[-1]) * 12)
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
    R.draw_header(d, HEAD[i], lt if i else 1.0)
    R.draw_caption(d, t)
    return img

# ---------------- sound ----------------
SR = R.SR
def saw(f, dur, vib=0.):
    n = int(dur * SR); tt = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(f * (1 + vib * np.sin(2 * np.pi * 6 * tt))) / SR
    return (2 * ((ph / (2 * np.pi)) % 1) - 1) * np.minimum(1, tt / .02) * np.minimum(1, (dur - tt) / .05)
def sad_trombone():
    return np.concatenate([R.onepole(saw(f, d_, .02 if d_ > .5 else 0), .12) for f, d_ in [(233, .25), (220, .25), (208, .25), (196, .7)]]) * .5
def boing():
    n = int(.5 * SR); tt = np.arange(n) / SR; f = 300 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * .7
def jingle():
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate([523, 659, 784, 1047])]) * .5
def bubble(): return R.sweep(300, 1100, .12, .08) * .6
def sink(): return R.sweep(500, 120, .6, .5) * .5
def typing(): return np.concatenate([R.noise(.02, .006) * .6 if k % 2 == 0 else np.zeros(int(.05 * SR)) for k in range(20)])
R.SFX.update({"sadtrombone": sad_trombone, "boing": boing, "jingle": jingle, "bubble": bubble, "sink": sink, "typing": typing})
R.GAIN.update({"sadtrombone": .45, "boing": .45, "jingle": .45, "bubble": .4, "sink": .5, "typing": .35})
R.EVENTS.clear()
R.EVENTS.update({2: [(0.0, 'typing'), (0.6, 'pop'), (0.85, 'kaching'), (0.95, 'whoosh'), (1.4, 'bubble'), (1.9, 'boing')], 3: [(0, 'whoosh'), (0.3, 'bubble')], 4: [(0.3, 'buzz')], 5: [(0.5, 'pop'), (0.95, 'pop'), (1.4, 'pop'), (2.4, 'whoosh'), (2.9, 'ding'), (3.75, 'sink')], 6: [(0, 'whoosh'), (0.4, 'tick'), (0.6, 'tick'), (0.8, 'tick')], 7: [(0, 'bubble'), (0.5, 'pop')], 8: [(0.3, 'boing'), (0.6, 'kaching')], 9: [(0.2, 'pop'), (0.5, 'pop'), (0.8, 'pop')], 10: [(0, 'tick')], 11: [(0, 'bubble')], 12: [(0, 'ding')], 13: [(0.0, 'pop'), (0.12, 'pop'), (0.24, 'pop'), (0.36, 'pop'), (0.48, 'pop'), (0.6, 'pop'), (0.72, 'pop'), (0.84, 'pop'), (0.96, 'pop')], 14: [(0, 'boing'), (0.3, 'thud')], 15: [(0, 'sadtrombone')], 16: [(0, 'riser')], 17: [(0, 'boom')], 18: [(0.7, 'kaching'), (1.3, 'thud'), (1.9, 'ding')], 19: [(0.0, 'pop'), (0.2, 'pop'), (0.4, 'pop'), (0.6000000000000001, 'pop')], 20: [(0.1, 'jingle')], 21: [(0, 'typing')], 0: [(0, 'whoosh'), (0.6, 'pop'), (1.4, 'pop'), (2.2, 'pop')], 1: [(0, 'thud')]})
R.HEAD = HEAD
R.frame = frame

if __name__ == "__main__":
    BASE = R.BASE; N = R.N
    os.makedirs(f"{BASE}/scenes", exist_ok=True); os.makedirs(f"{BASE}/stills", exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for i in range(N):
            f0, f1 = R.BOUNDS[i]; f = f0 if i == 0 else min(f1 - 1, f0 + int((f1 - f0) * .65))
            frame(f, i).save(f"{BASE}/stills/s{i:02d}.jpg", quality=85)
        sys.exit()
    R.build_audio_v2()
    from multiprocessing import Pool
    with Pool(2) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    R.mux_final_v2()
    print("done")
