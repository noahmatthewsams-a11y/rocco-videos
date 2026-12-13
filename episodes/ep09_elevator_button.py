"""Episode 9 - Myth Court: Does the elevator "door close" button do anything?  Built from ep08_photo_unlock.py.
Answers the Ep. 8 viewer vote. Reuses rocco_engine (background, captions, camera, encoding, audio mixer) and
replaces the scenes, props and sound cues.  Run: python3 episodes/ep09_elevator_button.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

STEEL = (176, 186, 204); STEEL_D = (118, 128, 150); STEEL_L = (214, 222, 236)
CAR = (70, 44, 34); CAR_L = (120, 80, 56)
FUR = R.FUR; MASK = R.MASK
FIRE = (236, 60, 48); COAT = (232, 176, 46)

# ---------------- props ----------------
def eface(d, cx, cy, s, mood="neutral", t=0., look=(0, 0)):
    """The channel's machine face, scaled (same style as R.face), plus a 'smug' mood."""
    ex = 95 * s; ey = cy - 10 * s; er = 36 * s
    blink = (t % 3.1) < .1 and mood in ("neutral", "happy", "smug")
    if mood == "closed" or blink:
        for sd in (-1, 1): line(d, [(cx + sd * ex - 34 * s, ey + 6 * s), (cx + sd * ex + 34 * s, ey + 6 * s)], CYAN, 10 * s)
    elif mood == "happy":
        for sd in (-1, 1): arc(d, cx + sd * ex, ey + 18 * s, 32 * s, 200, 340, GREEN, 11 * s)
    else:
        for sd in (-1, 1):
            r = er * (1.25 if mood == "shock" else 1)
            circ(d, cx + sd * ex, ey, r, fill=WHITE)
            circ(d, cx + sd * ex + look[0] * 12 * s, ey + look[1] * 10 * s + (8 * s if mood == "smug" else 0), r * .45, fill=DARK)
            if mood in ("suspicious", "smug"):
                lid = .15 if mood == "suspicious" else -.05
                rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * lid, 6 * s, fill=(22, 30, 52))
            if mood == "angry": line(d, [(cx + sd * ex - sd * 46 * s, ey - 54 * s), (cx + sd * ex + sd * 34 * s, ey - 30 * s)], RED, 12 * s)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "smug": arc(d, cx + 14 * s, my - 30 * s, 40 * s, 25, 120, CYAN, 9 * s)
    elif mood == "angry": arc(d, cx, my + 28 * s, 46 * s, 200, 340, RED, 10 * s)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], CYAN, 9 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

def arrows_btn(d, x, y, r, kind, col=DARK):
    """kind 'close' = >|<, 'open' = <|>"""
    a = r * .42; g = r * .1
    for sd in (-1, 1):
        if kind == "close":   # arrows point inward toward the bar
            tx = x - sd * g; bx = x - sd * (g + a)
        else:                 # arrows point outward away from the bar
            tx = x + sd * (g + a); bx = x + sd * g
        d.polygon([(P(tx), P(y)), (P(bx), P(y - a * .8)), (P(bx), P(y + a * .8))], fill=col)
    line(d, [(x, y - a * .85), (x, y + a * .85)], col, max(3, r * .07))

def button(d, x, y, r, kind, lit=0., press=0., grey=False):
    """Round elevator button; press 0..1 sinks it."""
    sk = 1 - .08 * press
    circ(d, x + 4, y + 8, r, fill=(40, 44, 60))
    rim = (90, 96, 116)
    circ(d, x, y + 6 * press, r * sk, fill=rim)
    face_col = (150, 150, 160) if grey else mix((228, 230, 238), ACC, lit)
    circ(d, x, y + 6 * press, r * .84 * sk, fill=face_col)
    if lit > .05: circ(d, x, y + 6 * press, r * .84 * sk, outline=mix(face_col, WHITE, .5), w=max(2, r * .05))
    arrows_btn(d, x, y + 6 * press, r * sk, kind, (90, 90, 100) if grey else DARK)

def paw(d, x0, y0, x1, y1, w=34):
    """Rocco's arm reaching to (x1, y1)."""
    line(d, [(x0, y0), (x1, y1)], FUR, w)
    circ(d, x1, y1, w * .78, fill=MASK)
    for k in (-1, 0, 1):
        a = math.atan2(y1 - y0, x1 - x0) + k * .55
        circ(d, x1 + w * .7 * math.cos(a), y1 + w * .7 * math.sin(a), w * .26, fill=(70, 70, 82))

def timer_ring(d, x, y, r, frac, num, col=ACC, w=14):
    circ(d, x, y, r + w * .7, fill=DARK)
    arc(d, x, y, r, 0, 360, (50, 56, 84), w)
    if frac > 0: arc(d, x, y, r, -90, -90 + 360 * frac, col, w)
    label(d, num, x, y + 2, r * 1.05, WHITE)

# elevator geometry (hero layout)
EX0, EX1, EY0, EY1 = 90, 620, 560, 1230       # door opening
PNX0, PNX1, PNY0, PNY1 = 670, 820, 640, 1010   # button panel
BTN_O = (745, 770); BTN_C = (745, 900); BR = 46

def elevator(d, t, opn=1.0, mood="smug", look=(0, 0), lit=0., press=0., face_override=None, fire=0., grey=False, key=0.):
    # wall
    rrect(d, 40, 400, 1040, 1270, 30, fill=(46, 40, 78))
    # face screen (floor indicator) above the doors
    rrect(d, 170, 418, 540, 540, 24, fill=DARK, outline=mix(PANEL2, RED, fire), w=6)
    if fire > 0 and int(t * 4) % 2 == 0:
        rrect(d, 170, 418, 540, 540, 24, outline=RED, w=10)
    eface(d, 355, 470, .5, face_override or mood, t, look)
    # floor number chip
    rrect(d, 560, 440, 640, 520, 14, fill=DARK, outline=PANEL2, w=4)
    label(d, "1", 600, 481, 52, RED if fire > .5 else ACC)
    # door frame
    rrect(d, EX0 - 22, EY0 - 22, EX1 + 22, EY1 + 6, 16, fill=STEEL_D)
    # car interior
    rrect(d, EX0, EY0, EX1, EY1, 6, fill=CAR)
    rrect(d, EX0 + 30, EY0 + 30, EX1 - 30, EY1 - 120, 10, fill=CAR_L)
    line(d, [(EX0 + 50, EY0 + 380), (EX1 - 50, EY0 + 380)], STEEL_L, 12)
    rrect(d, EX0, EY1 - 100, EX1, EY1, 4, fill=(54, 40, 36))
    # doors
    hw = (EX1 - EX0) / 2; cw = hw * (1 - .86 * max(0., min(1., opn)))
    if cw > 1:
        for x0, x1 in ((EX0, EX0 + cw), (EX1 - cw, EX1)):
            rrect(d, x0, EY0, x1, EY1, 4, fill=STEEL, outline=STEEL_D, w=3)
            for k in range(5):
                xx = x0 + (x1 - x0) * (k + .5) / 5
                line(d, [(xx, EY0 + 10), (xx, EY1 - 10)], STEEL_L, 2)
    # panel
    rrect(d, PNX0, PNY0, PNX1, PNY1, 18, fill=STEEL, outline=STEEL_D, w=4)
    button(d, *BTN_O, BR, "open")
    button(d, *BTN_C, BR, "close", lit=lit, press=press, grey=grey)
    # keyswitch
    circ(d, 745, 975, 20, fill=DARK, outline=(90, 96, 116), w=4)
    if key > 0:
        a = -math.pi / 2 + key * math.pi / 2
        line(d, [(745, 975), (745 + 34 * math.cos(a), 975 + 34 * math.sin(a))], ACC, 10)
        circ(d, 745 + 46 * math.cos(a), 975 + 46 * math.sin(a), 16, fill=ACC)

ROC = (915, 1120, .74)

def hook_pose(d, t, u, mood="smug", rmood="angry", num="3", frac=1.0):
    """u = 1 is the frame-0 pose (paw on CLOSE, pressed)."""
    elevator(d, t, 1.0, mood, (1, 0), lit=u, press=u)
    timer_ring(d, 355, 700, 70, frac, num)
    rx, ry, rs = ROC
    raccoon(d, rx, ry, rs, rmood, t)
    tx, ty = BTN_C[0] + 10 + 150 * (1 - u), BTN_C[1] + 22 + 90 * (1 - u)
    paw(d, rx - 30, ry + 40, tx, ty)
    if u > .9:
        for k in range(2):
            a = (t * 3 + k * .5) % 1
            arc(d, BTN_C[0], BTN_C[1], BR + 10 + 50 * a, 0, 360, mix(BG_TOP, ACC, 1 - a), 5)

def bench(d):
    rrect(d, 90, 900, 990, 1180, 20, fill=(110, 66, 34))
    for k in range(6): line(d, [(120 + k * 150, 920), (120 + k * 150, 1160)], (90, 52, 26), 8)

def card(d, txt, s, x0=560, x1=950, y=358):
    rrect(d, x0, y - 43, x0 + (x1 - x0) * s, y + 42, 16, fill=WHITE)
    if s > .6: label(d, txt, (x0 + x1) / 2, y, 50, DARK)

def silhouette(d, x, y, s, col=(24, 16, 44), q=True, t=0.):
    circ(d, x, y - 210 * s, 70 * s, fill=col)
    rrect(d, x - 110 * s, y - 130 * s, x + 110 * s, y + 170 * s, 60 * s, fill=col)
    if q: label(d, "?", x, y + 10 * s, 170 * s * (1 + .05 * math.sin(t * 8)), ACC, 6)

def firefighter(d, x, y, s, t=0., key=True, happy=True):
    """Generic cartoon firefighter (no real person): red helmet, yellow coat, holding a key."""
    # body/coat
    rrect(d, x - 120 * s, y - 120 * s, x + 120 * s, y + 190 * s, 60 * s, fill=COAT)
    for yy in (y + 40 * s, y + 120 * s):
        rrect(d, x - 120 * s, yy, x + 120 * s, yy + 22 * s, 6 * s, fill=(220, 224, 230))
    line(d, [(x, y - 110 * s), (x, y + 185 * s)], (190, 140, 30), 8 * s)
    # head
    circ(d, x, y - 205 * s, 78 * s, fill=(232, 190, 150))
    for sd in (-1, 1):
        if happy: arc(d, x + sd * 28 * s, y - 205 * s, 12 * s, 200, 340, DARK, 6 * s)
        else: circ(d, x + sd * 28 * s, y - 210 * s, 9 * s, fill=DARK)
    arc(d, x, y - 188 * s, 26 * s, 20, 160, DARK, 6 * s)
    # helmet: dome + long back brim + front shield
    d.chord([P(x - 92 * s), P(y - 330 * s), P(x + 92 * s), P(y - 170 * s)], 180, 360, fill=FIRE)
    d.ellipse([P(x - 120 * s), P(y - 268 * s), P(x + 130 * s), P(y - 232 * s)], fill=(200, 40, 34))
    d.polygon([(P(x - 30 * s), P(y - 330 * s)), (P(x + 30 * s), P(y - 330 * s)), (P(x + 24 * s), P(y - 270 * s)), (P(x - 24 * s), P(y - 270 * s))], fill=ACC)
    # arm + key
    if key:
        hx, hy = x + 170 * s, y - 20 * s + 6 * math.sin(t * 6) * s
        line(d, [(x + 90 * s, y - 60 * s), (hx, hy)], COAT, 44 * s)
        circ(d, hx, hy, 30 * s, fill=(70, 70, 76))
        line(d, [(hx + 20 * s, hy - 10 * s), (hx + 90 * s, hy - 40 * s)], ACC, 12 * s)
        circ(d, hx + 108 * s, hy - 48 * s, 24 * s, fill=ACC)
        circ(d, hx + 108 * s, hy - 48 * s, 9 * s, fill=DARK)

def truck(d, x, y, s, t=0.):
    rrect(d, x - 150 * s, y - 120 * s, x + 60 * s, y + 40 * s, 14 * s, fill=(140, 90, 220))
    rrect(d, x + 60 * s, y - 70 * s, x + 150 * s, y + 40 * s, 14 * s, fill=(110, 70, 190))
    rrect(d, x + 80 * s, y - 55 * s, x + 135 * s, y - 15 * s, 8 * s, fill=CYAN)
    for wx in (x - 95 * s, x + 95 * s):
        circ(d, wx, y + 45 * s, 34 * s, fill=DARK); circ(d, wx, y + 45 * s, 14 * s, fill=MUTED)
    rrect(d, x - 120 * s, y - 85 * s, x + 30 * s, y - 20 * s, 10 * s, fill=(240, 200, 130))  # parcel on the side

def dial(d, x, y, r, pos, t=0.):
    """Owner settings dial. pos 0 = NORMAL, 1 = DELAY, 2 = OFF (float for animation)."""
    circ(d, x, y, r + 26, fill=DARK, outline=PANEL2, w=6)
    labs = [("NORMAL", GREEN), ("DELAY", ACC), ("OFF", RED)]
    angs = [-150, -90, -30]
    for k, (nm, col) in enumerate(labs):
        a = math.radians(angs[k])
        label(d, nm, x + (r + 95) * math.cos(a), y + (r + 70) * math.sin(a), 40, col if abs(pos - k) < .5 else MUTED, 4)
        line(d, [(x + (r - 10) * math.cos(a), y + (r - 10) * math.sin(a)), (x + (r + 18) * math.cos(a), y + (r + 18) * math.sin(a))], col, 8)
    a = math.radians(-150 + 60 * pos)
    circ(d, x, y, r * .7, fill=PANEL2)
    line(d, [(x, y), (x + r * .95 * math.cos(a), y + r * .95 * math.sin(a))], WHITE, 16)
    circ(d, x, y, 20, fill=WHITE)

# ---------------- scenes ----------------
HEAD = ["DOES IT DO ANYTHING?", "TRY #1", "TRY #2", "TRY #3", "DOORS: STILL OPEN", "ONE PERSON CAN", "YOUR VOTE WON", "MYTH COURT",
        "A LAW FROM 1990", "3 SECONDS MINIMUM", "CAN'T CUT IT SHORT", "WHO DECIDES?", "DELAYED... OR OFF", "THE VERDICT",
        "MOSTLY FAKE", "THAT ONE PERSON?", "A FIREFIGHTER", "FIRE MODE", "TOMORROW'S CASE", "CASE CRACKED", "PRESS IT AGAIN"]

def bigpanel(d, t, k, lt, mood="smug"):
    """Close-up of the button panel for the Press. x3 beats. k = press number 1..3."""
    rrect(d, 250, 470, 830, 1200, 40, fill=STEEL, outline=STEEL_D, w=8)
    for j in range(6):
        yy = 500 + j * 115
        line(d, [(270, yy), (810, yy)], STEEL_L, 2)
    # face on the panel top
    rrect(d, 330, 510, 750, 650, 26, fill=DARK, outline=PANEL2, w=5)
    eface(d, 540, 575, .58, mood, t, (math.sin(lt * 9) * .6, 0))
    pr = 1 - ease(seg(lt, .12, .45))       # pressed at scene start, releases
    button(d, 400, 800, 70, "open")
    button(d, 540, 960, 130, "close", lit=pr, press=pr)
    # paw slams from bottom right
    u = ease(seg(lt, 0, .08)) if lt < .3 else 1 - ease(seg(lt, .3, .62))
    px, py = 540 + 40 + 260 * (1 - u), 990 + 230 * (1 - u)
    paw(d, 900, 1300, px, py, 56)
    if pr > .3:
        for j in range(3):
            a = math.radians(-60 + j * 60)
            line(d, [(540 + 160 * math.cos(a) * (-1), 960 + 160 * math.sin(a)), (540 + 210 * math.cos(a) * (-1), 960 + 210 * math.sin(a))], ACC, 10)
    # counter + "doors still open" chip
    rrect(d, 300, 1085, 520, 1160, 20, fill=DARK, outline=ACC, w=5)
    label(d, f"x{k}", 410, 1122, 58 * (1 + .25 * math.exp(-lt * 10)), ACC)
    rrect(d, 560, 1085, 800, 1160, 20, fill=DARK, outline=GREEN, w=5)
    arrows_btn(d, 610, 1122, 60, "open", GREEN)
    label(d, "OPEN", 720, 1122, 40, GREEN)

def scene(i, d, lt, dur, t):
    cx = 540
    if i == 0:
        frac = 1 - min(1, t / 3.0)
        hook_pose(d, t, 1.0, "smug" if lt < 1.8 else "happy", "angry", str(max(1, 3 - int(t))), frac)
    elif i in (1, 2, 3):
        bigpanel(d, t, i, lt, "smug" if i < 3 else "happy")
    elif i == 4:
        elevator(d, t, 1.0, "happy", (0, 0))
        rx, ry, rs = ROC
        raccoon(d, rx, ry, rs, "shock" if lt > .4 else "angry", t)
        s = back(seg(lt, 0, .25))
        label(d, "NOTHING.", 380, 840, 120 * s, WHITE, 9)
        if lt > .5:  # sound-only beat: a lonely tumbleweed rolls through the open doors
            u = seg(lt, .5, dur)
            x = 120 + 460 * u; y = 1150 - 20 * abs(math.sin(u * 12))
            for k in range(4):
                arc(d, x, y, 34 - k * 6, (u * 900 + k * 60) % 360, (u * 900 + k * 60 + 250) % 360, (170, 140, 80), 5)
    elif i == 5:
        rr = 330 * ease(seg(lt, 0, .4))
        circ(d, 540, 830, rr + 30, fill=mix(BG_TOP, ACC, .12))
        circ(d, 540, 830, rr, fill=mix(BG_TOP, ACC, .22))
        silhouette(d, 540, 900, 1.15 * back(seg(lt, .05, .35)), t=t)
        if lt > 1.0:  # elevator icon obeying the silhouette
            s = back(seg(lt, 1.0, 1.25))
            rrect(d, 790 - 70 * s, 960 - 100 * s, 790 + 70 * s, 960 + 100 * s, 10, fill=STEEL)
            g = 66 * s * (1 - ease(seg(lt, 1.3, 1.8)))
            rrect(d, 790 - 66 * s, 960 - 96 * s, 790 - g, 960 + 96 * s, 4, fill=STEEL_D)
            rrect(d, 790 + g, 960 - 96 * s, 790 + 66 * s, 960 + 96 * s, 4, fill=STEEL_D)
            line(d, [(790, 960 - 96 * s), (790, 960 + 96 * s)], DARK, 3)
            if lt > 1.8: check(d, 790, 1130, 110, GREEN, seg(lt, 1.8, 2.0))
    elif i == 6:
        for k, (x, txt, col, win) in enumerate([(290, "ELEVATOR\nBUTTON", ACC, True), (790, "SELF-CHECKOUT\nSCALE", CYAN, False)]):
            s = back(seg(lt, k * .08, k * .08 + .25))
            yy = 760
            dim = 0 if win else .6
            rrect(d, x - 180 * s, yy - 230 * s, x + 180 * s, yy + 230 * s, 26, fill=mix(mix(PANEL, col, .25 if win else 0), BG_TOP, dim),
                  outline=col if win else PANEL2, w=10 if win else 5)
            if s > .7:
                for j, part in enumerate(txt.split("\n")):
                    label(d, part, x, yy - 40 + j * 60, 38 if len(part) > 9 else 52, mix(col, BG_TOP, dim))
                if win:
                    button(d, x, yy + 120, 50, "close", lit=.6)
        label(d, "VS", 540, 760, 80, WHITE, 6)
        if lt > .3:
            stamp(d, "YOU PICKED IT", 540, 1090, 50, GREEN, back(seg(lt, .3, .5)))
    elif i == 7:
        bench(d)
        stamp(d, "MYTH COURT", 540, 560, 120, ACC, back(seg(lt, 0, .3)))
        g = 1.0 if lt < 1.3 else 1 - ease(seg(lt, 1.3, 1.4))
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=g)
        if lt > .5:  # the accused: a tiny close button on the stand, sweating
            s = back(seg(lt, .5, .8))
            rrect(d, 150, 760, 330, 900, 16, fill=(110, 66, 34))
            button(d, 240, 700, 56 * s, "close", lit=.3)
            if lt > 1.0:
                yy = 650 + 60 * ((lt - 1.0) * 2 % 1)
                circ(d, 305, yy, 10, fill=CYAN)
    elif i == 8:
        card(d, "EXHIBIT A", back(seg(lt, 0, .3)))
        u = ease(seg(lt, .25, .9))
        # scroll unrolls
        rrect(d, 170, 520, 690, 520 + 620 * u + 20, 20, fill=(244, 232, 200), outline=(200, 170, 110), w=6)
        rrect(d, 150, 500, 710, 545, 22, fill=(210, 176, 110))
        rrect(d, 150, 520 + 620 * u, 710, 565 + 620 * u, 22, fill=(210, 176, 110))
        if u > .5:
            label(d, "1990", 430, 680, 150 * back(seg(lt, .85, 1.15)), DARK)
            label(d, "ACCESS LAW", 430, 800, 56 * back(seg(lt, 1.0, 1.25)), (120, 80, 40))
            for k in range(4):
                if u > .7 + k * .07: line(d, [(230, 880 + k * 60), (630 - 60 * (k % 2), 880 + k * 60)], (180, 160, 120), 10)
        if lt > 1.5:  # wheelchair-friendly door rule hint: arrows holding doors open
            s = back(seg(lt, 1.5, 1.8))
            rrect(d, 230, 1000, 630, 1110, 20, fill=DARK, outline=GREEN, w=5)
            arrows_btn(d, 300, 1055, 60 * s, "open", GREEN)
            label(d, "DOORS STAY OPEN", 470, 1055, 30 * s, GREEN)
        raccoon(d, 870, 1090, .8, "neutral" if lt < 1.0 else "shock", t, glass=True)
    elif i == 9:
        elevator(d, t, 1.0, "smug", (0, 0))
        fr = seg(lt, .1, dur - .05); num = str(max(1, 3 - int(fr * 3)))
        sc = 1 + .12 * math.exp(-((fr * 3) % 1) * 6)
        timer_ring(d, 355, 820, 140 * sc, 1 - fr, num, GREEN, 20)
        s = back(seg(lt, .2, .5))
        rrect(d, 355 - 190 * s, 1030 - 45 * s, 355 + 190 * s, 1030 + 45 * s, 20, fill=DARK, outline=GREEN, w=5)
        label(d, "AT LEAST 3 SEC", 355, 1030, 40 * s, GREEN)
        raccoon(d, *ROC[:2], ROC[2], "neutral", t)
    elif i == 10:
        elevator(d, t, 1.0, "smug", (1, 0))
        timer_ring(d, 355, 820, 120, .55 - .2 * seg(lt, 0, dur), "2", GREEN, 18)
        # shield over the CLOSE button; paw bounces off
        sh = back(seg(lt, 0, .25))
        circ(d, BTN_C[0], BTN_C[1], 95 * sh, outline=CYAN, w=8)
        circ(d, BTN_C[0], BTN_C[1], 80 * sh, outline=mix(BG_TOP, CYAN, .5), w=4)
        bump = [(.15, .35), (.75, .95)]
        u = 0
        for a, b in bump:
            if a <= lt < b: u = math.sin(math.pi * seg(lt, a, b))
        rx, ry, rs = ROC
        tx, ty = BTN_C[0] + 110 - 30 * u, BTN_C[1] + 70
        raccoon(d, rx, ry, rs, "angry", t)
        paw(d, rx - 30, ry + 40, tx + 120 * (1 - u) * .3, ty)
        if u > .7:
            for k in range(3):
                a = math.radians(-40 + k * 40)
                line(d, [(BTN_C[0] + 100 * math.cos(a), BTN_C[1] + 100 * math.sin(a)), (BTN_C[0] + 140 * math.cos(a), BTN_C[1] + 140 * math.sin(a))], CYAN, 8)
        label(d, "BLOCKED", 355, 1030, 64 * back(seg(lt, .3, .55)), CYAN, 6)
    elif i == 11:
        card(d, "EXHIBIT B", back(seg(lt, 0, .3)))
        # control cabinet whose door swings open
        rrect(d, 200, 520, 880, 1180, 26, fill=(60, 66, 92), outline=STEEL_D, w=8)
        label(d, "ELEVATOR CONTROLS", 540, 575, 40, MUTED)
        dial(d, 540, 900, 150, 0., t)
        u = ease(seg(lt, .2, .8))
        if u < 1:
            dw = 680 * (1 - u)
            rrect(d, 200, 520, 200 + dw, 1180, 26, fill=STEEL, outline=STEEL_D, w=6)
            if dw > 120: rrect(d, 200 + dw - 70, 820, 200 + dw - 40, 900, 10, fill=STEEL_D)
        label(d, "OWNER'S SETTINGS", 540, 1120, 48 * back(seg(lt, .8, 1.1)), ACC, 5)
        raccoon(d, 900, 1150, .6, "shock" if lt > .8 else "neutral", t, glass=True)
    elif i == 12:
        rrect(d, 200, 520, 880, 1180, 26, fill=(60, 66, 92), outline=STEEL_D, w=8)
        pos = 1.0 * ease(seg(lt, 1.2, 1.4)) + 1.0 * ease(seg(lt, 1.72, 1.92))
        if lt < 1.2: pos = .2 * math.sin(lt * 6) ** 2
        dial(d, 540, 885, 135, pos, t)
        # the CLOSE button reacts: lit -> slow -> grey + sleeping
        grey = pos > 1.5
        button(d, 540, 1095, 60, "close", lit=0 if grey else .5, grey=grey)
        if 1.0 < pos <= 1.5:
            arc(d, 540, 1095, 80, -90, -90 + 360 * ((lt * .6) % 1), ACC, 8)
        if grey and lt > 2.05:
            for k in range(3):
                a = (lt * 1.3 + k * .33) % 1
                label(d, "z", 640 + 50 * a + k * 10, 1010 - 120 * a, 40 + 30 * a, mix(BG_TOP, WHITE, 1 - a))
        rrect(d, 420, 535, 660, 622, 18, fill=DARK, outline=PANEL2, w=4); eface(d, 540, 578, .4, "smug", t)
    elif i == 13:
        z = 1 + .15 * ease(seg(lt, 0, dur))
        bench(d)
        g = ease(seg(lt, 0, .5)) if lt < 1.1 else 1 - ease(seg(lt, 1.1, 1.2))
        raccoon(d, 540, 930, 1.05 * z, "judge", t, gavel=g)
        for k in range(3): circ(d, 380 + k * 160, 520, 14 + 6 * math.sin(lt * 20 + k), fill=ACC)
    elif i == 14:
        bench(d)
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=0)
        stamp(d, "MOSTLY FAKE", 540, 560, 112, RED, back(seg(lt, 0, .22)))
        if lt > .3:
            s = back(seg(lt, .3, .55))
            button(d, 200, 760, 60 * s, "close", grey=True)
            xmark(d, 200, 760, 120 * s)
    elif i == 15:
        rr = 330
        circ(d, 540, 900, rr, fill=mix(BG_TOP, ACC, .16))
        silhouette(d, 540, 980, 1.1, t=t)
        if lt > .2:
            for k in range(6):
                a = lt * 2 + k * math.pi / 3
                circ(d, 540 + 400 * math.cos(a), 900 + 400 * math.sin(a), 10, fill=ACC)
    elif i == 16:
        burst(d, 540, 860, 460 * ease(seg(lt, 0, .3)), mix((0, 0, 0), FIRE, .55), 16, lt)
        firefighter(d, 500, 980, 1.25 * back(seg(lt, 0, .3)), t)
        raccoon(d, 905, 1150, .6, "shock", t)
        if lt > .3:
            s = back(seg(lt, .3, .55))
            rrect(d, 660, 560 - 40 * s, 960, 560 + 40 * s, 20, fill=(60, 10, 10), outline=FIRE, w=5)
            label(d, "+ SPECIAL KEY", 810, 560, 38 * s, WHITE)
    elif i == 17:
        key = ease(seg(lt, 0, .5))
        fire = seg(lt, .4, .6)
        # hold: 1.0-2.0 holding, 2.0-2.35 released (doors stop & bounce back), 2.35+ holding again
        holding = (1.0 <= lt < 2.0) or lt >= 2.35
        prog = .55 * ease(seg(lt, 1.0, 2.0)) - .08 * ease(seg(lt, 2.0, 2.3)) + .53 * ease(seg(lt, 2.35, 3.1))
        elevator(d, t, 1 - prog, "shock" if lt < 1.0 else "suspicious", (1, 0), lit=1. if holding else 0., press=1. if holding else 0., fire=fire, key=key)
        # firefighter glove on the button
        gx, gy = BTN_C[0] + 40, BTN_C[1] + 40
        off = 0 if holding else 60
        if lt > .8:
            line(d, [(1040, 1180), (gx + off, gy + off * .5)], COAT, 48)
            circ(d, gx + off, gy + off * .5, 36, fill=(70, 70, 76))
        # FIRE MODE light + HOLD bar
        if fire > 0:
            rrect(d, 650, 1080, 1010, 1150, 20, fill=(60, 10, 10) if int(t * 4) % 2 else FIRE, outline=FIRE, w=5)
            label(d, "FIRE MODE", 830, 1115, 42, WHITE)
        rrect(d, 120, 1170, 600, 1215, 22, fill=DARK, outline=PANEL2, w=4)
        rrect(d, 126, 1176, 126 + 468 * max(.02, prog / 1.0), 1209, 18, fill=GREEN if holding else RED)
        label(d, "HOLD" if holding else "LET GO = STOP", 360, 1192, 30, WHITE, 4)
        label(d, "×", 0, 0, 0)
    elif i == 18:
        s = back(seg(lt, .1, .4))
        u = ease(seg(lt, .5, 2.4))
        truck(d, 470 + 140 * u, 860, 1.25 * s, t)
        # left arrow crossed out, right arrow green
        if lt > .6:
            s2 = back(seg(lt, .6, .9))
            line(d, [(330, 1060), (180, 1060)], RED, 26 * s2); arrowhead(d, 170, 1060, math.pi, 50 * s2, RED)
            xmark(d, 255, 1060, 100 * s2)
        if lt > 1.4:
            s3 = back(seg(lt, 1.4, 1.7))
            line(d, [(750, 1060), (900, 1060)], GREEN, 26 * s3); arrowhead(d, 910, 1060, 0, 50 * s3, GREEN)
        label(d, "NO LEFT TURNS?", 540, 560, 70 * back(seg(lt, .7, 1.0)), ACC, 6)
    elif i == 19:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 20:
        # loop: paw travels back to the frame-0 pose (pressed CLOSE, doors open, timer 3)
        u = ease(seg(lt, .2, dur - .12))
        hook_pose(d, t, u, "smug", "angry", "3", 1.0)

FLASH = {7, 14, 16, 19}
PUNCH = {0: .08, 1: .12, 2: .14, 3: .16, 4: .1, 5: .06, 6: .06, 8: .05, 9: .05, 10: .08, 11: .05, 12: .05, 14: .12, 15: .06, 16: .12, 17: .06, 18: .06, 19: .1}
SHAKE = [(1, 0, .25), (2, 0, .25), (3, 0, .3), (7, 1.36, .35), (13, 1.12, .35), (14, 0, .35), (16, 0, .4)]

def badge(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 150 * sc, cy - 44 * sc, cx + 150 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 98 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "WHO?", cx + 28 * sc, cy, 40 * sc, WHITE)

BX, BY = 230, 365

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 6 <= i <= 14 and i != 8 and i != 11: badge(d, BX, BY, .85 + .04 * math.sin(t * 6))
    if i in (8, 11): badge(d, BX, BY, .85)
    if i == 5 and lt > .45:
        s = back(seg(lt, .45, .7)); u = ease(seg(lt, dur - .45, dur))
        badge(d, 540 + (BX - 540) * u, 560 + (BY - 560) * u, (1.7 * s) * (1 - u) + .85 * u)
    if i == 15:
        u = ease(seg(lt, 0, .45))
        badge(d, BX + (540 - BX) * u, BY + (560 - BY) * u, .85 + 1.0 * u, unlock=ease(seg(lt, .8, 1.05)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 20: z = 1 + .03 * math.exp(-lt * 9)
    if i == 0: z = 1 + .03 * math.exp(-lt * 9) + .02 * math.exp(-((lt - 1.6) % 10) * 9) * (lt > 1.6)
    if i == 12:
        for tt in (1.2, 1.72):
            if lt > tt: z += .05 * math.exp(-(lt - tt) * 9)
    if i == 17:
        for tt in (.4, 1.0, 2.35):
            if lt > tt: z += .04 * math.exp(-(lt - tt) * 9)
    if i == 9:
        k = int(seg(lt, .1, dur - .05) * 3)
        tt = .1 + k * (dur - .15) / 3
        if lt > tt: z += .03 * math.exp(-(lt - tt) * 9)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and lt < .1 and i != 7:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .5 * (1 - lt / .1))
    if i == 7 and 1.36 <= lt < 1.46:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .45 * (1 - (lt - 1.36) / .1))
    d = ImageDraw.Draw(img)
    _b = R.BOUNDS[i]; _lt = (f - _b[0]) / FPS; _dur = (_b[1] - _b[0]) / FPS
    if i == 0: house_box(d, f / FPS, 1.0)
    else:
        R.draw_header(d, HEAD[i], lt if i else 1.0)
        if i == R.N - 1: house_box(d, f / FPS, R.seg(_lt, _dur - .55, _dur - .25))
    R.draw_caption(d, t)
    return img

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'DOES "DOOR CLOSE"', 'DO ANYTHING?'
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

# ---------------- sound ----------------
SR = R.SR
def gavel():
    wood = R.tone(820, .12, .03) + R.onepole(R.noise(.12, .02), .5) * .6
    return np.pad(wood, (0, int(.5 * SR) - len(wood))) + R.sweep(110, 40, .5, .18) * .8
def drum2():
    n = int(.5 * SR); out = np.zeros(n); k = 0
    while k * SR / 28 < n:
        at = int(k * SR / 28); x = R.onepole(R.noise(.04, .012), .7); e = min(n, at + len(x))
        out[at:e] += x[:e - at] * (.3 + .7 * k / 14); k += 1
    return out
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def click():
    a = R.tone(3200, .03, .008) + R.onepole(R.noise(.03, .006), .6) * .6
    return np.concatenate([a, np.zeros(int(.02 * SR)), R.tone(1800, .04, .01) * .5])
def cricket():
    out = np.zeros(int(.45 * SR))
    for k in range(3):
        c = R.tone(4200, .05, .02) * (np.sin(2 * np.pi * 60 * np.arange(int(.05 * SR)) / SR) > 0)
        at = int(k * .09 * SR); out[at:at + len(c)] += c
    return out
def boink(): return R.sweep(300, 900, .18, .1) * .7
def chime(): return (R.tone(1319, .5, .25) + R.tone(1047, .5, .3) * .7) * .5
def clunk(): return R.sweep(200, 80, .12, .05) + np.pad(R.onepole(R.noise(.05, .01), .5) * .4, (0, int(.12 * SR) - int(.05 * SR)))
def powerdown(): return R.sweep(700, 90, .35, .3) * .6
def honk(): return R.onepole(R.tone(392, .22, .2, "sq") * .5 + R.tone(494, .22, .2, "sq") * .5, .3)
def unlock():
    c1 = R.tone(2600, .04, .01) + R.onepole(R.noise(.04, .006), .6) * .5
    out = np.zeros(int(.25 * SR)); out[:len(c1)] += c1; at = int(.11 * SR); out[at:at + len(c1)] += c1 * 1.2
    return out
def slide():
    n = int(.9 * SR); tt = np.arange(n) / SR
    return R.onepole(np.random.default_rng(5).uniform(-1, 1, n), .03) * np.minimum(1, tt / .1) * np.minimum(1, (.9 - tt) / .2) * 1.5
R.SFX.update({"gavel": gavel, "drum2": drum2, "jingle": jingle, "click": click, "cricket": cricket, "boink": boink,
              "chime": chime, "clunk": clunk, "powerdown": powerdown, "honk": honk, "unlock": unlock, "slide": slide})
R.GAIN.update({"gavel": .7, "drum2": .55, "jingle": .38, "click": .45, "cricket": .35, "boink": .35, "chime": .35,
               "clunk": .4, "powerdown": .4, "honk": .4, "unlock": .5, "slide": .25, "tick": .15, "pop": .3})
R.EVENTS.clear()
R.EVENTS.update({0: [(0, "click")], 1: [(.5, "click")], 2: [(.5, "click")], 3: [(.5, "click")],
                 4: [(.58, "cricket")], 5: [(.45, "pop"), (1.9, "whoosh")], 6: [(.02, "pop")], 7: [(0, "pop"), (1.36, "gavel")],
                 8: [(0, "whoosh"), (.6, "pop")], 9: [(.1, "tick"), (.82, "tick"), (1.54, "tick")], 10: [(1.56, "boink")],
                 11: [(0, "whoosh"), (.6, "clunk")], 12: [(1.22, "clunk"), (1.75, "clunk"), (2.2, "powerdown")],
                 13: [(.66, "drum2"), (1.12, "gavel")], 14: [(.9, "chime")], 15: [(0, "riser"), (1.1, "unlock")],
                 16: [(0, "boom"), (.87, "chime")], 17: [(.62, "click"), (1.0, "slide")], 18: [(0, "whoosh"), (.45, "honk")],
                 19: [(.1, "jingle")], 20: [(0, "whoosh"), (1.6, "click")]})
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
            if i == N - 1: f = f1 - 1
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
