"""Episode 2 - Myth Court: Are claw machines rigged?  Reuses render2's engine
(background, captions, camera, encoding, audio mixer) and replaces the scenes,
mascots and sound cues."""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
import render2 as R
from render2 import (P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, coin, speedlines,
                     burst, face, panel, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                     MUTED, DARK, PANEL, PANEL2, BG_TOP)

FUR = (150, 156, 170); FUR_D = (92, 96, 110); MASK = (34, 34, 44); HAT = (255, 204, 51)
PLUSH = (255, 120, 170)

# ---------------- mascots ----------------
def raccoon(d, x, y, s=1.0, mood="neutral", t=0., gavel=None, glass=False):
    """Inspector Rocco: original cartoon raccoon, yellow hard hat (visual anchor)."""
    # tail
    for k in range(5):
        a = math.radians(200 + k * 14); r = 120 * s
        circ(d, x + 70 * s + r * .5 * math.cos(a) * -1, y + 60 * s - k * 22 * s, 26 * s, fill=FUR if k % 2 == 0 else MASK)
    # body
    d.ellipse([P(x - 70 * s), P(y - 10 * s), P(x + 70 * s), P(y + 140 * s)], fill=FUR)
    d.ellipse([P(x - 40 * s), P(y + 30 * s), P(x + 40 * s), P(y + 130 * s)], fill=(205, 208, 218))
    # head
    hy = y - 80 * s
    for sd in (-1, 1):
        d.polygon([(P(x + sd * 40 * s), P(hy - 50 * s)), (P(x + sd * 78 * s), P(hy - 95 * s)), (P(x + sd * 86 * s), P(hy - 30 * s))], fill=FUR_D)
    circ(d, x, hy, 82 * s, fill=FUR)
    d.ellipse([P(x - 80 * s), P(hy - 28 * s), P(x + 80 * s), P(hy + 18 * s)], fill=MASK)
    d.ellipse([P(x - 42 * s), P(hy + 4 * s), P(x + 42 * s), P(hy + 62 * s)], fill=(232, 234, 240))
    # eyes
    blink = (t % 2.7) < .09 and mood in ("neutral", "happy", "judge")
    for sd in (-1, 1):
        ex = x + sd * 36 * s
        if blink or mood == "happy":
            arc(d, ex, hy - 2 * s, 12 * s, 200, 340, WHITE, 5 * s)
        else:
            r = (19 if mood == "shock" else 15) * s
            circ(d, ex, hy - 4 * s, r, fill=WHITE); circ(d, ex + 3 * s, hy - 3 * s, r * .5, fill=DARK)
            if mood == "angry": line(d, [(ex - sd * 22 * s, hy - 30 * s), (ex + sd * 14 * s, hy - 18 * s)], DARK, 7 * s)
            if mood == "sad": line(d, [(ex - sd * 18 * s, hy - 18 * s), (ex + sd * 14 * s, hy - 28 * s)], DARK, 6 * s)
    circ(d, x, hy + 18 * s, 11 * s, fill=DARK)  # nose
    my = hy + 42 * s
    if mood in ("shock",): circ(d, x, my, 13 * s, fill=DARK)
    elif mood in ("happy", "judge"): arc(d, x, my - 10 * s, 18 * s, 20, 160, DARK, 6 * s)
    elif mood in ("sad", "angry"): arc(d, x, my + 12 * s, 16 * s, 200, 340, DARK, 6 * s)
    else: line(d, [(x - 12 * s, my), (x + 12 * s, my)], DARK, 5 * s)
    # hard hat
    d.chord([P(x - 76 * s), P(hy - 126 * s), P(x + 76 * s), P(hy - 10 * s)], 180, 360, fill=HAT)
    rrect(d, x - 92 * s, hy - 72 * s, x + 92 * s, hy - 58 * s, 7 * s, fill=(230, 176, 30))
    rrect(d, x - 10 * s, hy - 120 * s, x + 10 * s, hy - 72 * s, 5 * s, fill=(230, 176, 30))
    # arms / props
    if gavel is not None:  # gavel angle 0=down(slam) 1=raised
        a = math.radians(-20 - 80 * gavel)
        hx, hy2 = x + 70 * s, y + 20 * s
        ex2, ey2 = hx + 120 * s * math.cos(a), hy2 + 120 * s * math.sin(a)
        line(d, [(hx, hy2), (ex2, ey2)], (140, 90, 50), 12 * s)
        pa = a + math.pi / 2
        line(d, [(ex2 - 40 * s * math.cos(pa), ey2 - 40 * s * math.sin(pa)), (ex2 + 40 * s * math.cos(pa), ey2 + 40 * s * math.sin(pa))], (110, 66, 34), 34 * s)
    if glass:
        gx, gy = x - 95 * s, y + 10 * s
        line(d, [(gx + 20 * s, gy + 20 * s), (gx + 60 * s, gy + 60 * s)], (140, 90, 50), 12 * s)
        circ(d, gx, gy, 34 * s, fill=(200, 235, 255), outline=(60, 60, 70), w=8 * s)

def plush(d, x, y, s=1.0, col=PLUSH, sad=False):
    circ(d, x, y, 46 * s, fill=col)
    circ(d, x - 32 * s, y - 38 * s, 18 * s, fill=col); circ(d, x + 32 * s, y - 38 * s, 18 * s, fill=col)
    circ(d, x - 15 * s, y - 6 * s, 6 * s, fill=DARK); circ(d, x + 15 * s, y - 6 * s, 6 * s, fill=DARK)
    if sad: arc(d, x, y + 22 * s, 12 * s, 200, 340, DARK, 4 * s)
    else: arc(d, x, y + 4 * s, 12 * s, 20, 160, DARK, 4 * s)

def claw(d, cx, top, cy, openness, col=(200, 206, 218)):
    """Cable from rail at y=top down to claw hub at cy. openness 0 closed, 1 open."""
    line(d, [(cx, top), (cx, cy - 30)], (120, 126, 140), 6)
    rrect(d, cx - 34, cy - 40, cx + 34, cy - 6, 10, fill=col)
    for sd in (-1, 0, 1):
        a = math.radians(90 + sd * (18 + 32 * openness))
        x1, y1 = cx + sd * 18, cy - 6
        x2, y2 = x1 + 70 * math.cos(a) * (1 if sd else 0) + sd * 20 * openness, y1 + 70
        x3, y3 = x2 - sd * (26 - 20 * openness), y2 + 26
        line(d, [(x1, y1), (x2, y2), (x3, y3)], col, 11)

MX, MY, MW, MH = 120, 420, 600, 800
GL = (MX + 30, MY + 200, MX + MW - 30, MY + 590)  # glass box
def claw_machine(d, mood="neutral", t=0., cl=(None, None, 1.0), held=False, prize_y=None, prize_x=None, tint=None, look=(0, 0)):
    x0, y0, w, h = MX, MY, MW, MH
    body = mix((150, 40, 120), tint, .45) if tint else (150, 40, 120)
    rrect(d, x0 + 14, y0 + 18, x0 + w + 14, y0 + h + 18, 40, fill=(6, 8, 18))
    rrect(d, x0, y0, x0 + w, y0 + h, 40, fill=body, outline=(220, 90, 170), w=7)
    rrect(d, x0 + 28, y0 + 22, x0 + w - 28, y0 + 182, 26, fill=DARK, outline=PANEL2, w=4)
    face(d, x0 + w / 2, y0 + 100, mood, look, t)
    gx0, gy0, gx1, gy1 = GL
    rrect(d, gx0, gy0, gx1, gy1, 14, fill=(30, 42, 72))
    line(d, [(gx0 + 10, gy0 + 22), (gx1 - 10, gy0 + 22)], (90, 96, 120), 8)  # rail
    # prize pile
    cols = [(255, 120, 170), (64, 214, 255), (255, 204, 51), (52, 230, 140), (180, 130, 255)]
    for k in range(7):
        px = gx0 + 190 + k * 52; py = gy1 - 50 - (k % 2) * 30
        plush(d, px, py, .62, cols[k % 5])
    # chute
    rrect(d, gx0 + 12, gy1 - 120, gx0 + 150, gy1 - 6, 10, fill=(14, 18, 32), outline=ACC, w=5)
    label(d, "PRIZE", gx0 + 81, gy1 - 60, 28, ACC)
    # glass shine
    line(d, [(gx1 - 60, gy0 + 40), (gx1 - 120, gy0 + 200)], (70, 90, 130), 10)
    # claw + held prize
    cx, cy, op = cl
    if cx is not None:
        if held: plush(d, cx, cy + 76, .8)
        claw(d, cx, gy0 + 22, cy, op)
    if prize_y is not None: plush(d, prize_x, prize_y, .8, sad=True)
    # base
    rrect(d, x0 + 40, y0 + 620, x0 + w - 40, y0 + h - 30, 18, fill=(90, 24, 76))
    circ(d, x0 + 160, y0 + 700, 30, fill=RED); line(d, [(x0 + 160, y0 + 700), (x0 + 175, y0 + 650)], (40, 40, 50), 12)
    circ(d, x0 + 175, y0 + 645, 16, fill=RED)
    circ(d, x0 + 300, y0 + 700, 34, fill=GREEN, outline=(20, 90, 50), w=6)
    rrect(d, x0 + 420, y0 + 660, x0 + 520, y0 + 740, 12, fill=(20, 30, 54), outline=ACC, w=4)
    rrect(d, x0 + 465, y0 + 675, x0 + 475, y0 + 725, 4, fill=(2, 4, 10))

def meter(d, x, y, val, lab):
    col = GREEN if val > .7 else (ACC if val > .45 else RED)
    rrect(d, x, y, x + 300, y + 54, 27, fill=DARK, outline=PANEL2, w=4)
    rrect(d, x + 6, y + 6, x + 6 + 288 * max(.04, val), y + 48, 22, fill=col)
    label(d, f"{lab} {int(round(val * 100))}%", x + 150, y + 27, 30, WHITE, 4, (0, 0, 0))

def stamp(d, txt, cx, cy, sz, col, sc):
    if sc <= .02: return
    tw = sz * .72 * len(txt) * sc
    rrect(d, cx - tw / 2 - 30, cy - sz * .75 * sc, cx + tw / 2 + 30, cy + sz * .75 * sc, 20, fill=(20, 8, 16), outline=col, w=12)
    label(d, txt, cx, cy, sz * sc, col)

def screen(d, x0, y0, x1, y1, rows, hi=None, t=0.):
    rrect(d, x0, y0, x1, y1, 24, fill=(6, 20, 12), outline=GREEN, w=6)
    for k in range(int((y1 - y0) / 8)):
        line(d, [(x0 + 10, y0 + 8 * k), (x1 - 10, y0 + 8 * k)], (10, 28, 18), 2)
    for k, txt in enumerate(rows):
        yy = y0 + 60 + k * 78
        if hi == k: rrect(d, x0 + 20, yy - 32, x1 - 20, yy + 32, 10, fill=(20, 70, 40))
        label(d, txt, x0 + 40, yy, 40, (120, 255, 160), anchor="lm")

RX, RY = 790, 1060  # raccoon home spot (bottom-right, inside safe zone)

# ---------------- scenes ----------------
HEAD = ["THE CLAW DIDN'T SLIP", "TOLD TO LOOSEN UP", "IT ALREADY DECIDED", "MYTH COURT", "EXHIBIT A: THE GRIP",
        "THE GRAB", "THE TRIP TO THE CHUTE", "WOBBLE...", "DROP.", "EXHIBIT B: THE SETTINGS", "THE DEFAULT?",
        "FULL GRIP: 1 IN 10 PLAYS", "ANOTHER MACHINE?", "1 PLAYER IN 18", "THE VERDICT", "NOT LUCK.", "SETTINGS.",
        "NEXT CASE", "VOTE BELOW", "CASE CRACKED", "SO NEXT TIME..."]
CHUTE_X = GL[0] + 81

def hook_pose(d, u, t, mood="suspicious"):
    """Claw carrying the plush toward the chute. u=0 frame-0 pose."""
    cx = 520 - 200 * u; cy = 380 + MY - 420 + 0
    claw_machine(d, mood, t, (cx, cy + 0, .05), held=True)

def scene(i, d, lt, dur, t):
    cx, cy = 540, 800
    gy0 = GL[1]
    if i == 0:
        if lt < .45:
            claw_machine(d, "suspicious", t, (520 - 260 * ease(lt / .45), gy0 + 150, .05), held=True)
            raccoon(d, RX, RY, .95, "happy", t)
        else:
            v = seg(lt, .45, 1.05); clx = 260
            claw_machine(d, "suspicious", t, (clx, gy0 + 150, .4), held=False,
                         prize_x=clx, prize_y=gy0 + 226 + (GL[3] - 80 - gy0 - 226) * v ** 2)
            raccoon(d, RX, RY, .95, "shock", t)
    elif i == 1:
        claw_machine(d, "suspicious", t, (260, gy0 + 150, .4))
        circ(d, 260, gy0 + 170, 140, outline=CYAN, w=8)  # x-ray lens
        meter(d, 560, 335, 1 - .7 * ease(seg(lt, 0, dur * .8)), "GRIP")
        raccoon(d, RX, RY, .95, "angry", t)
    elif i == 2:
        claw_machine(d, "happy", t, (440, gy0 + 120, .6))
        rrect(d, 560, 315, 950, 395, 20, fill=DARK, outline=PINK, w=5)
        if lt < dur - .5:
            random.seed(int(lt * 9))
            label(d, f"YOU WIN: 1 IN {random.randint(3, 60)}", 755, 355, 40, PINK)
        else:
            label(d, "YOU WIN: ???", 755, 355, 44 * back(seg(lt, dur - .5, dur - .3)), ACC)
        raccoon(d, RX, RY, .95, "angry", t)
    elif i == 3:
        # courtroom
        rrect(d, 90, 900, 990, 1180, 20, fill=(110, 66, 34))
        for k in range(6): line(d, [(120 + k * 150, 920), (120 + k * 150, 1160)], (90, 52, 26), 8)
        s = back(seg(lt, 0, .3))
        stamp(d, "MYTH COURT", 540, 560, 120, ACC, s)
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=1 - min(1, lt / .25) if lt < .25 else 0)
    elif i == 4:
        claw_machine(d, "suspicious", t, (440, gy0 + 120, .8))
        s = back(seg(lt, 0, .3))
        rrect(d, 560, 315, 560 + 390 * s, 400, 16, fill=WHITE)
        if s > .6: label(d, "EXHIBIT A", 755, 358, 54, DARK)
        raccoon(d, RX, RY, .95, "neutral", t, glass=True)
    elif i == 5:
        u = ease(seg(lt, 0, .4)); op = .8 - .75 * ease(seg(lt, .35, .6))
        hy = gy0 + 120 + 140 * u - 120 * ease(seg(lt, .75, dur))
        claw_machine(d, "suspicious", t, (440, hy, op), held=lt > .6)
        meter(d, 560, 335, 1.0 if lt > .6 else 0, "GRIP")
        raccoon(d, RX, RY, .95, "happy" if lt > .6 else "neutral", t)
    elif i == 6:
        u = ease(seg(lt, 0, dur * .5)); x = 440 - (440 - 260) * u
        claw_machine(d, "suspicious", t, (x, gy0 + 150, .05 + .15 * u), held=True)
        g = 1 - .65 * ease(seg(lt, dur * .3, dur * .55))
        meter(d, 560, 335, g, "GRIP")
        if lt > dur * .4:
            s2 = back(seg(lt, dur * .4, dur * .55))
            rrect(d, 600 - 10, 410, 600 + 230 * s2, 470, 14, fill=RED)
            if s2 > .6: label(d, "GRIP DROPS", 705, 440, 34, WHITE)
        if lt > dur * .55:
            v = seg(lt, dur * .55, dur); s3 = back(seg(lt, dur * .55, dur * .7))
            ix, iy, ir = 560, 760, 250 * s3
            circ(d, ix, iy, ir + 10, fill=CYAN); circ(d, ix, iy, ir, fill=(10, 18, 34))
            if s3 > .8:
                op = .05 + .55 * ease(v)
                plush(d, ix, iy + 40 + 70 * ease(seg(v, .5, 1)), 1.5)
                claw(d, ix, iy - 240, iy - 40, op, col=(225, 230, 240))
                label(d, "X-RAY", ix, iy - 205, 30, CYAN)
        raccoon(d, RX + 40, RY + 60, .8, "shock" if lt > dur * .4 else "neutral", t)
    elif i == 7:
        wob = 14 * math.sin(lt * 30)
        claw_machine(d, "suspicious", t, (260 + wob, gy0 + 150, .25), held=True)
        meter(d, 560, 335, .35, "GRIP")
        raccoon(d, RX, RY, .95, "shock", t)
    elif i == 8:
        v = seg(lt, 0, .45)
        claw_machine(d, "happy", t, (260, gy0 + 150, .45), prize_x=300, prize_y=gy0 + 226 + (GL[3] - 80 - gy0 - 226) * v ** 2)
        raccoon(d, RX, RY, .95, "sad", t)
        label(d, "NOOO", RX, 820, 90 * back(seg(lt, .4, .65)), RED, 7)
    elif i in (9, 10, 11, 12):
        s = back(seg(lt, 0, .35)) if i == 9 else 1
        x0, y0 = 540 - 420 * s, 460; x1 = 540 + 420 * s
        hi = None if i == 9 else 2
        val = "??" if i in (9, 10) else ("10" if i == 11 else "18")
        rows = ["STRONG GRIP ...... HIGH", "WEAK GRIP ........ LOW", f"FULL GRIP EVERY: {val}", "PRICE PER PLAY ... $$"]
        if s > .5: screen(d, x0, y0, x1, y0 + 360, rows, hi, t)
        if i == 9: label(d, "INSIDE THE MACHINE", 540, 880, 44, MUTED)
        if i == 11:
            step = dur * .85 / 10
            n = min(10, int(lt / step) + 1)
            for k in range(n):
                p = seg(lt, k * step, k * step + .12); x = 150 + k * 87
                win = k == 9
                circ(d, x, 920, (44 if win else 34) * back(p), fill=GREEN if win else (150, 40, 60))
                if not win and p > .8: xmark(d, x, 920, 26, (255, 200, 200))
                if win and p > .8: check(d, x, 920, 50, DARK)
            label(d, f"PLAY {n} OF 10", 540, 1010, 54 * (1 + .25 * math.exp(-(lt - (n - 1) * step) * 12)), GREEN if n == 10 else WHITE, 5)
        if i == 10: raccoon(d, RX, RY + 20, .8, "neutral", t, glass=True)
        if i == 12: raccoon(d, RX, RY + 20, .8, "shock", t)
    elif i == 13:
        for k in range(18):
            r_, c_ = divmod(k, 6); x = 200 + c_ * 136; y = 520 + r_ * 200
            p = seg(lt, k * .04, k * .04 + .2)
            col = GREEN if k == 11 else RED
            if p > 0:
                circ(d, x, y, 58 * back(p), fill=mix((40, 30, 60), col, .35))
                raccoon(d, x, y + 6, .3 * back(p), "happy" if k == 11 else "sad", t)
        label(d, "1 IN 18 PLAYERS", 540, 1150, 60, ACC, 6)
    elif i == 14:
        z = 1 + .15 * ease(seg(lt, 0, dur))
        rrect(d, 90, 900, 990, 1180, 20, fill=(110, 66, 34))
        raccoon(d, 540, 930, 1.05 * z, "judge", t, gavel=ease(seg(lt, 0, .4)))
        for k in range(3): circ(d, 380 + k * 160, 520, 14 + 6 * math.sin(lt * 20 + k), fill=ACC)
    elif i in (15, 16):
        rrect(d, 90, 900, 990, 1180, 20, fill=(110, 66, 34))
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=0)
        if i == 15: stamp(d, "NOT LUCK.", 540, 560, 120, RED, back(seg(lt, 0, .22)))
        else:
            stamp(d, "SETTINGS.", 540, 560, 120, GREEN, back(seg(lt, 0, .22)))
            for k in range(8):
                a = k * math.pi / 4 + lt * 3
                circ(d, 540 + 230 * math.cos(a), 560 + 0 * math.sin(a), 0)
    elif i in (17, 18):
        s = back(seg(lt, 0, .3)) if i == 17 else 1
        for k, (x, txt, col) in enumerate([(300, "CROSSWALK\nBUTTON", ACC), (780, "ELEVATOR\nBUTTON", CYAN)]):
            yy = 640 + 18 * math.sin(lt * 8 + k * 3)
            hot = (int(lt / .45) % 2) == k
            sc_ = s * (1.08 if hot else .96)
            rrect(d, x - 165 * sc_, yy - 220 * sc_, x + 165 * sc_, yy + 220 * sc_, 26, fill=mix(PANEL, col, .25 if hot else 0), outline=col if hot else PANEL2, w=9 if hot else 5)
            if s > .7:
                if k == 0:
                    rrect(d, x - 70, yy - 150, x + 70, yy - 10, 20, fill=(60, 60, 70)); circ(d, x, yy - 80, 46, fill=ACC)
                    arrowhead(d, x, yy - 80, -math.pi / 2, 26, DARK)
                else:
                    rrect(d, x - 70, yy - 160, x + 70, yy, 20, fill=(60, 60, 70))
                    for sgn in (-1, 1):
                        circ(d, x, yy - 80 + sgn * 36, 28, fill=CYAN)
                        line(d, [(x - 10 * sgn, yy - 80 + sgn * 36), (x + 8 * sgn, yy - 80 + sgn * 36)], DARK, 6) if False else None
                    line(d, [(x - 10, yy - 116), (x, yy - 126), (x + 10, yy - 116)], DARK, 6)
                    line(d, [(x - 10, yy - 52), (x, yy - 42), (x + 10, yy - 52)], DARK, 6)
                for j, part in enumerate(txt.split("\n")):
                    label(d, part, x, yy + 70 + j * 56, 44, col)
        label(d, "VS", 540, 640, 90 * s, WHITE, 7)
        if i == 18:
            for k in range(3):
                yy = 1000 + ((lt * 260 + k * 60) % 180)
                arrowhead(d, 540, yy, math.pi / 2, 40, mix(BG_TOP, ACC, 1 - (yy - 1000) / 180))
    elif i == 19:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 20:
        # loop: rebuild frame-0 composition (claw carrying plush, raccoon happy)
        u = ease(seg(lt, 0, .55)); cxs = 160 + (520 - 160) * u
        wig = 10 * math.sin(lt * 26) * seg(lt, .55, 1.0) * (1 - seg(lt, dur - .2, dur))
        claw_machine(d, "suspicious", t, (cxs + wig, gy0 + 150, .05), held=True)
        if u < 1: speedlines(d, cxs, gy0 + 226, 60, 0, WHITE, 3, 120)
        raccoon(d, RX, RY, .95, "shock" if 1.0 <= lt < dur - .35 else "happy", t)

FLASH = {3, 8, 15, 19}
PUNCH = {0: .08, 1: .05, 3: .1, 4: .05, 5: .06, 8: .1, 9: .08, 11: .06, 13: .06, 15: .12, 16: .1, 17: .06, 19: .1}
SHAKE = [(0, .5, .45), (8, .3, .45), (15, 0, .4)]

def lock(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 210 * sc, cy - 44 * sc, cx + 210 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 158 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "SECRET SETTING", cx + 28 * sc, cy, 34 * sc, WHITE)

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 3 <= i <= 8: lock(d, 290, 365, .85 + .04 * math.sin(t * 6))
    if i == 2 and lt > dur - .5:
        u = ease(seg(lt, dur - .5, dur)); lock(d, 540 + (290 - 540) * u, 700 + (365 - 700) * u, 1.8 - .95 * u)
    if i == 9 and lt < .5: lock(d, 290 + 250 * ease(lt / .5), 365, .85, unlock=ease(lt / .4))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 20: z = 1 + .08 * ease(seg(lt, dur - .6, dur))
    if i == 11:
        step = dur * .85 / 10; k = int(lt / step)
        z += (.035 if k >= 9 else .018) * math.exp(-(lt - k * step) * 14)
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
    notes = [(233, .32), (220, .32), (208, .32), (196, 1.0)]
    out = np.concatenate([R.onepole(saw(f, d_, .02 if d_ > .5 else 0), .12) for f, d_ in notes])
    return out * .5
def gavel():
    wood = R.tone(820, .12, .03) + R.onepole(R.noise(.12, .02), .5) * .6
    return np.concatenate([wood, np.zeros(1)]) + 0 if False else np.pad(wood, (0, int(.5 * SR) - len(wood))) + R.sweep(110, 40, .5, .18) * .8
def clamp(): return (R.tone(3200, .12, .03) + R.tone(4700, .12, .02) * .6 + R.tone(2100, .12, .04) * .5)
def powerdown(): return R.sweep(700, 90, .7, 1.0) * np.linspace(1, .2, int(.7 * SR)) * .6
def boing():
    n = int(.5 * SR); tt = np.arange(n) / SR; f = 300 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * .7
def drumroll():
    n = int(.85 * SR); out = np.zeros(n); k = 0
    while k * SR / 26 < n:
        at = int(k * SR / 26); x = R.onepole(R.noise(.04, .012), .7); e = min(n, at + len(x))
        out[at:e] += x[:e - at] * (.3 + .7 * k / 22); k += 1
    return out
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def beep(): return R.tone(1000, .09, .04) * .6
R.SFX.update({"sadtrombone": sad_trombone, "gavel": gavel, "clamp": clamp, "powerdown": powerdown, "boing": boing,
              "drumroll": drumroll, "jingle": jingle, "beep": beep})
R.GAIN.update({"sadtrombone": .5, "gavel": .7, "clamp": .45, "powerdown": .35, "boing": .45, "drumroll": .55, "jingle": .45, "beep": .3})
R.EVENTS.clear()
R.EVENTS.update({0: [(0, "whoosh"), (.45, "clamp"), (.95, "thud")], 1: [(0, "powerdown")], 2: [(0, "tick"), (.3, "tick"), (.6, "tick")],
                 3: [(0, "gavel")], 4: [(0, "whoosh")], 5: [(.5, "clamp"), (.75, "ding")], 6: [(0, "powerdown"), (1.3, "beep"), (1.75, "whoosh")],
                 7: [(0, "boing")], 8: [(.35, "thud"), (.5, "sadtrombone")], 9: [(0, "whoosh"), (.2, "beep"), (.4, "beep")],
                 10: [(0, "tick"), (.2, "tick"), (.4, "tick")], 11: [(k * .185, "tick") for k in range(9)] + [(1.66, "ding")],
                 12: [(0, "pop")], 13: [(k * .04, "tick") for k in range(18)] + [(.5, "ding")], 14: [(0, "drumroll")],
                 15: [(0, "gavel")], 16: [(0, "ding")], 17: [(0, "whoosh")] + [(k * .45, "pop") for k in range(1, 6)], 18: [(0, "pop")],
                 19: [(.1, "jingle")], 20: [(0, "whoosh"), (1.3, "riser")]})
R.HEAD = HEAD
R.frame = frame

if __name__ == "__main__":
    BASE = R.BASE; N = R.N
    os.makedirs(f"{BASE}/scenes", exist_ok=True); os.makedirs(f"{BASE}/stills", exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        for i in range(N):
            f0, f1 = R.BOUNDS[i]; f = f0 if i == 0 else min(f1 - 1, f0 + int((f1 - f0) * .6))
            frame(f, i).save(f"{BASE}/stills/s{i:02d}.jpg", quality=85)
        sys.exit()
    R.build_audio()
    from multiprocessing import Pool
    with Pool(2) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{BASE}/scenes/list.txt",
                    "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{BASE}/mix.f32", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-t", f"{R.TOTAL:.3f}", "-movflags", "+faststart", f"{BASE}/final.mp4"], check=True)
    print("done")
