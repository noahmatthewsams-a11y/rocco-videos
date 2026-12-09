"""Episode 4 - Myth Court: Are crosswalk buttons fake?  (week of 2026-12-14)
Built from episode_example_claw.py: reuses rocco_engine (background, captions, camera, encoding,
audio mixer, Inspector Rocco) and replaces HEAD, scenes, camera tables and sound cues.
Run: python3 episodes/ep04_crosswalk_button.py <dir> [stills]   (<dir> holds narration.wav + narration.timings.json)"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, FUR, FUR_D, MASK, HAT, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc,
                          speedlines, burst, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

YEL = (255, 204, 51); YEL_D = (214, 158, 20); POLE = (120, 128, 146); POLE_D = (84, 90, 106)
ORANGE = (255, 140, 40); CHROME = ((226, 232, 242), (130, 140, 158))

# ---------------- characters & props ----------------
def sface(d, cx, cy, s, mood, look=(0, 0), t=0.):
    """Scalable version of the channel's machine face (same style as rocco_engine.face)."""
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
            if mood == "suspicious": rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * .15, 6 * s, fill=DARK)
            if mood == "angry": line(d, [(cx + sd * ex - sd * 46 * s, ey - 54 * s), (cx + sd * ex + sd * 34 * s, ey - 30 * s)], RED, 12 * s)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "angry": arc(d, cx, my + 28 * s, 46 * s, 200, 340, RED, 10 * s)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], CYAN, 9 * s)
    elif mood == "closed": line(d, [(cx - 30 * s, my), (cx + 30 * s, my)], CYAN, 8 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

def xbutton(d, cx, y0, s=1.0, mood="neutral", t=0., pressed=0., wait_on=False, look=(0, 0), pole=True, decor=0., glow=0.):
    """The crosswalk push-button box on its pole (this episode's reacting character)."""
    if pole:
        rrect(d, cx - 26 * s, y0 + 480 * s, cx + 26 * s, y0 + 900 * s, 12 * s, fill=POLE, outline=POLE_D, w=4 * s)
    rrect(d, cx - 180 * s + 12 * s, y0 + 16 * s, cx + 180 * s + 12 * s, y0 + 536 * s, 40 * s, fill=(6, 8, 18))
    rrect(d, cx - 180 * s, y0, cx + 180 * s, y0 + 520 * s, 40 * s, fill=YEL, outline=YEL_D, w=8 * s)
    rrect(d, cx - 150 * s, y0 + 28 * s, cx + 150 * s, y0 + 205 * s, 26 * s, fill=DARK, outline=YEL_D, w=4 * s)
    sface(d, cx, y0 + 118 * s, .8 * s, mood, look, t)
    # arrow plate
    line(d, [(cx - 70 * s, y0 + 245 * s), (cx + 60 * s, y0 + 245 * s)], DARK, 12 * s)
    arrowhead(d, cx + 70 * s, y0 + 245 * s, 0, 24 * s, DARK)
    # the button
    by = y0 + 350 * s
    if glow: circ(d, cx, by, (96 + 20 * glow) * s, fill=mix(YEL, GREEN, .7 * glow))
    circ(d, cx, by, 78 * s, fill=CHROME[1])
    circ(d, cx, by, 66 * s, fill=CHROME[0])
    ir = (54 - 12 * pressed) * s
    circ(d, cx, by + 4 * s * pressed, ir, fill=mix((200, 206, 220), (120, 126, 140), pressed))
    arc(d, cx, by + 4 * s * pressed, ir * .6, 200, 250, WHITE, 5 * s)
    # wait light
    rrect(d, cx - 95 * s, y0 + 445 * s, cx + 95 * s, y0 + 500 * s, 12 * s, fill=(30, 18, 10))
    label(d, "WAIT", cx, y0 + 472 * s, 34 * s, ORANGE if wait_on else (90, 60, 40))
    if decor > 0:  # party bow + sparkles: "decoration"
        u = back(decor)
        bx, byy = cx, y0 - 10 * s
        d.polygon([(P(bx), P(byy)), (P(bx - 90 * s * u), P(byy - 55 * s * u)), (P(bx - 90 * s * u), P(byy + 55 * s * u))], fill=PINK)
        d.polygon([(P(bx), P(byy)), (P(bx + 90 * s * u), P(byy - 55 * s * u)), (P(bx + 90 * s * u), P(byy + 55 * s * u))], fill=PINK)
        circ(d, bx, byy, 24 * s * u, fill=(255, 150, 200))
        for k in range(6):
            a = k * math.pi / 3 + t * 2
            sx, sy = cx + 250 * s * math.cos(a), y0 + 260 * s + 300 * s * math.sin(a)
            r = (14 + 8 * math.sin(t * 9 + k)) * s * u
            line(d, [(sx - r, sy), (sx + r, sy)], ACC, 6 * s); line(d, [(sx, sy - r), (sx, sy + r)], ACC, 6 * s)
    return (cx, by)

def paw(d, x0, y0, x1, y1):
    """Rocco's arm reaching from (x0,y0) to the paw at (x1,y1)."""
    line(d, [(x0, y0), (x1, y1)], FUR_D, 40); line(d, [(x0, y0), (x1, y1)], FUR, 30)
    circ(d, x1, y1, 36, fill=FUR)
    for k in (-1, 0, 1):
        circ(d, x1 - 22, y1 + k * 18, 10, fill=MASK)

def mini(d, cx, cy, s, state, p):
    """Tiny button icon for the 1-in-10 count. state: 'idle' | 'dead' | 'live'."""
    if p <= 0: return
    sc = s * back(p)
    col = {"idle": YEL, "dead": mix(YEL, RED, .65), "live": mix(YEL, GREEN, .7)}[state]
    rrect(d, cx - 55 * sc, cy - 80 * sc, cx + 55 * sc, cy + 80 * sc, 16 * sc, fill=col, outline=YEL_D, w=4 * sc)
    circ(d, cx, cy + 12 * sc, 30 * sc, fill=CHROME[0])
    if state == "dead": xmark(d, cx, cy + 12 * sc, 40 * sc, (120, 10, 20))
    if state == "live": check(d, cx, cy + 12 * sc, 46 * sc, (10, 80, 30))

BUILD = [(90, 120, 330), (215, 95, 470), (315, 130, 380), (450, 110, 560), (565, 140, 420), (710, 100, 500), (815, 150, 350), (970, 90, 440)]
def skyline(d, ybase, t, rise=1.0, dim=0.):
    for k, (x, w, h) in enumerate(BUILD):
        hh = h * rise
        col = mix((26, 30, 60), (14, 16, 34), dim)
        rrect(d, x - w / 2, ybase - hh, x + w / 2, ybase, 6, fill=col)
        if k in (1, 5) and rise > .9:  # generic rooftop water tanks
            rrect(d, x - 22, ybase - hh - 46, x + 22, ybase - hh - 8, 8, fill=col)
            line(d, [(x - 16, ybase - hh - 8), (x - 16, ybase - hh)], col, 5); line(d, [(x + 16, ybase - hh - 8), (x + 16, ybase - hh)], col, 5)
        for r in range(int(hh // 50)):
            for c in range(max(1, int(w // 34))):
                random.seed(k * 977 + r * 31 + c * 7 + int(t * 2.5))
                if random.random() < .45:
                    wx = x - w / 2 + 14 + c * 34; wy = ybase - hh + 18 + r * 50
                    rrect(d, wx, wy, wx + 16, wy + 22, 3, fill=mix(col, ACC, .55))
    rrect(d, 0, ybase, W, ybase + 14, 0, fill=(40, 46, 72))

def car(d, x, y, col, s=1.0):
    rrect(d, x - 80 * s, y - 34 * s, x + 80 * s, y + 20 * s, 16 * s, fill=col)
    rrect(d, x - 46 * s, y - 64 * s, x + 40 * s, y - 30 * s, 12 * s, fill=mix(col, WHITE, .25))
    for sd in (-1, 1): circ(d, x + sd * 50 * s, y + 22 * s, 18 * s, fill=DARK)

def walksig(d, cx, cy, s, state, t=0.):
    """Pedestrian signal head: 'hand' (orange, top) or 'walk' (white, bottom) or 'off'."""
    rrect(d, cx - 120 * s, cy - 230 * s, cx + 120 * s, cy + 230 * s, 24 * s, fill=(16, 16, 22), outline=(60, 64, 80), w=6 * s)
    for k, on in ((0, state == "hand"), (1, state == "walk")):
        py = cy - 112 * s + k * 224 * s
        rrect(d, cx - 96 * s, py - 96 * s, cx + 96 * s, py + 96 * s, 18 * s, fill=(28, 26, 30))
        if k == 0:
            col = ORANGE if on else (70, 44, 30)
            rrect(d, cx - 36 * s, py - 10 * s, cx + 30 * s, py + 62 * s, 14 * s, fill=col)
            for f in range(4): rrect(d, cx - 34 * s + f * 17 * s, py - 62 * s, cx - 22 * s + f * 17 * s, py, 6 * s, fill=col)
            rrect(d, cx + 26 * s, py + 2 * s, cx + 56 * s, py + 18 * s, 7 * s, fill=col)
        else:
            col = WHITE if on else (60, 60, 66)
            sw = math.sin(t * 10) if on else .3
            circ(d, cx, py - 58 * s, 16 * s, fill=col)
            line(d, [(cx, py - 40 * s), (cx - 4 * s, py + 14 * s)], col, 13 * s)
            line(d, [(cx - 4 * s, py + 14 * s), (cx - 4 * s - 28 * s * sw, py + 66 * s)], col, 12 * s)
            line(d, [(cx - 4 * s, py + 14 * s), (cx - 4 * s + 28 * s * sw, py + 66 * s)], col, 12 * s)
            line(d, [(cx, py - 26 * s), (cx + 30 * s * sw, py + 8 * s)], col, 10 * s)
            line(d, [(cx, py - 26 * s), (cx - 30 * s * sw, py + 8 * s)], col, 10 * s)

def clock(d, cx, cy, r, t, spin=1.0):
    circ(d, cx, cy, r + 10, fill=PANEL2); circ(d, cx, cy, r, fill=WHITE)
    for k in range(12):
        a = k * math.pi / 6
        line(d, [(cx + r * .82 * math.cos(a), cy + r * .82 * math.sin(a)), (cx + r * .95 * math.cos(a), cy + r * .95 * math.sin(a))], DARK, 6)
    a = -math.pi / 2 + t * 2.4 * spin
    line(d, [(cx, cy), (cx + r * .78 * math.cos(a), cy + r * .78 * math.sin(a))], RED, 9)
    circ(d, cx, cy, 12, fill=DARK)
    rrect(d, cx - 18, cy - r - 34, cx + 18, cy - r - 8, 6, fill=PANEL2)

def zebra(d, y0, y1, off=0.):
    rrect(d, 0, y0, W, y1, 0, fill=(36, 40, 58))
    for k in range(-1, 9):
        x = 40 + k * 130 + off % 130
        rrect(d, x, y0 + 18, x + 70, y1 - 18, 6, fill=(210, 214, 226))

def court(d):
    rrect(d, 90, 900, 990, 1180, 20, fill=(110, 66, 34))
    for k in range(6): line(d, [(120 + k * 150, 920), (120 + k * 150, 1160)], (90, 52, 26), 8)

def side_street(d, t, lt):
    # quiet street: one house, one tree, empty road, a moon
    circ(d, 860, 430, 54, fill=(230, 230, 210)); circ(d, 884, 414, 50, fill=mix(BG_TOP, (30, 20, 60), .3))
    rrect(d, 120, 760, 400, 960, 10, fill=(70, 62, 110))
    d.polygon([(P(100), P(770)), (P(260), P(640)), (P(420), P(770))], fill=(110, 60, 90))
    rrect(d, 230, 860, 290, 960, 6, fill=(40, 30, 60)); rrect(d, 150, 800, 210, 850, 6, fill=mix((70, 62, 110), ACC, .6))
    rrect(d, 470, 820, 500, 960, 6, fill=(90, 60, 40)); circ(d, 485, 790, 70, fill=(40, 110, 80)); circ(d, 450, 830, 50, fill=(40, 110, 80))
    rrect(d, 0, 960, W, 1160, 0, fill=(36, 40, 58))
    for k in range(6): rrect(d, 40 + k * 190, 1052, 140 + k * 190, 1066, 4, fill=(200, 190, 120))

RX, RY = 800, 1070  # Rocco home spot
BX, BY0 = 360, 400   # button box position in the hook scene

def mash_pressed(u):  # 16 presses per second, pressed at u=0
    return 1.0 if (u * 8) % 1 < .5 else 0.0

def hook_scene(d, t, presses, pressed, mood="suspicious", rmood="angry", arm=1.0):
    bc = xbutton(d, BX, BY0, 1.0, mood, t, pressed=pressed, wait_on=pressed > .5, look=(1, .3))
    raccoon(d, RX, RY, .95, rmood, t)
    px = bc[0] + 30 + (1 - arm) * 300; py = bc[1] + 4 * pressed + (1 - arm) * 260
    paw(d, RX - 60, RY + 30, px + 40 * (1 - pressed), py)
    rrect(d, 640, 520, 1000, 610, 24, fill=DARK, outline=ACC, w=5)
    label(d, f"PRESSES: {presses}", 820, 565, 44, ACC)

def lock(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 215 * sc, cy - 44 * sc, cx + 215 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 163 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "CITY CONFESSION", cx + 28 * sc, cy, 34 * sc, WHITE)

def microwave(d, cx, cy, s, t, mood="suspicious", pizza=0., leak=0.):
    rrect(d, cx - 300 * s + 14, cy - 190 * s + 16, cx + 300 * s + 14, cy + 190 * s + 16, 30 * s, fill=(6, 8, 18))
    rrect(d, cx - 300 * s, cy - 190 * s, cx + 300 * s, cy + 190 * s, 30 * s, fill=(210, 214, 226), outline=(150, 156, 170), w=8 * s)
    wx0, wy0, wx1, wy1 = cx - 270 * s, cy - 160 * s, cx + 110 * s, cy + 160 * s
    rrect(d, wx0, wy0, wx1, wy1, 18 * s, fill=(30, 24, 20))
    if pizza > 0:
        u = back(pizza); pcx, pcy = (wx0 + wx1) / 2, cy + 60 * s
        d.polygon([(P(pcx - 90 * s * u), P(pcy + 30 * s)), (P(pcx + 90 * s * u), P(pcy + 30 * s)), (P(pcx), P(pcy - 110 * s * u))], fill=(250, 200, 90))
        for k in range(3): circ(d, pcx - 30 * s + k * 30 * s, pcy - 10 * s - (k % 2) * 30 * s, 12 * s * u, fill=(200, 60, 50))
    for k in range(int(40 * s)):  # mesh dots
        for j in range(int(30 * s)):
            x = wx0 + 12 * s + k * 9.5; y = wy0 + 12 * s + j * 10.5
            if x < wx1 - 10 and y < wy1 - 10: circ(d, x, y, 1.6, fill=(70, 66, 60))
    if leak > 0:
        for k in range(4):
            yy = cy - 120 * s + k * 80 * s
            pts = [(wx0 + 40 * s + i * 10, yy + 16 * math.sin(i * .5 - t * 12)) for i in range(int(36 * leak * s))]
            if len(pts) > 1: line(d, pts, CYAN, 7)
    rrect(d, cx + 140 * s, cy - 160 * s, cx + 275 * s, cy + 160 * s, 14 * s, fill=(40, 46, 64))
    sface(d, cx + 207 * s, cy - 80 * s, .5 * s, mood, (0, 0), t)
    for k in range(3):
        for j in range(3): rrect(d, cx + 160 * s + j * 38 * s, cy + 10 * s + k * 38 * s, cx + 188 * s + j * 38 * s, cy + 36 * s + k * 38 * s, 5 * s, fill=(90, 98, 120))

# ---------------- scenes ----------------
HEAD = ["IS IT EVEN PLUGGED IN?", "ONE CITY CONFESSED", "MYTH COURT", "THE CHARGE", "EXHIBIT A: NEW YORK",
        "NEW YORK, 2014", "THE REST?", "DISCONNECTED", "DOWNTOWN = TIMER", "WALK COMES ANYWAY",
        "EXHIBIT B: SIDE STREET", "NO PRESS = NO WALK", "THE VERDICT", "PARTLY TRUE", "DOWNTOWN?",
        "OFTEN DECORATION", "SIDE STREET?", "PRESS IT.", "TOMORROW: INSIDE CAM", "CASE CRACKED",
        "SO GO AHEAD...", "IS IT EVEN PLUGGED IN?"]

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'DO CROSSWALK BUTTONS', 'ACTUALLY DO ANYTHING?'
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
    cx, cy = 540, 800
    if i == 0:
        hook_scene(d, t, 990 + min(10, int(lt / dur * 11)), mash_pressed(lt), "suspicious", "angry")
    elif i == 1:
        skyline(d, 1180, t, rise=ease(seg(lt, 0, .45)))
        raccoon(d, RX + 20, RY + 40, .85, "shock", t)
        if lt < dur - .5:
            sc = 1.6 * back(seg(lt, .35, .7)) + .06 * math.sin(lt * 14) * seg(lt, .7, .8)
            lock(d, cx, 620, sc)
        else:
            u = ease(seg(lt, dur - .5, dur)); lock(d, cx + (290 - cx) * u, 620 + (365 - 620) * u, 1.6 - .75 * u)
    elif i == 2:
        court(d)
        s = back(seg(lt, 0, .3)); stamp(d, "MYTH COURT", 540, 560, 120, ACC, s)
        g = 1.0 if lt < 1.35 else (1 - min(1, (lt - 1.35) / .07) if lt < 1.42 else 0)
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=g)
        if lt > 1.42: burst(d, 690, 900, 120 * back(seg(lt, 1.42, 1.6)), ACC, 10, lt)
    elif i == 3:
        court(d)
        xbutton(d, 250, 600, .55, "angry", t, pole=False)
        rrect(d, 120, 870, 380, 905, 8, fill=(140, 86, 44))  # the dock rail
        raccoon(d, 690, 930, 1.0, "judge", t, gavel=0)
        s = back(seg(lt, .05, .3))
        stamp(d, "FAKE BUTTONS?", 560, 470, 84, RED, s)
    elif i == 4:
        skyline(d, 1180, t)
        s = back(seg(lt, 0, .3))
        rrect(d, 540 - 260 * s, 560 - 70 * s, 540 + 260 * s, 560 + 70 * s, 18, fill=WHITE)
        if s > .6: label(d, "EXHIBIT A", 540, 560, 76, DARK)
        if lt > .35: label(d, "NEW YORK CITY", 540, 700, 70 * back(seg(lt, .35, .6)), ACC, 7)
        raccoon(d, RX + 30, RY + 50, .8, "neutral", t, glass=True)
    elif i == 5:
        s = back(seg(lt, 0, .3))
        rrect(d, 540 - 140 * s, 420 - 50 * s, 540 + 140 * s, 420 + 50 * s, 16, fill=PINK)
        if s > .6: label(d, "2014", 540, 420, 64, WHITE)
        for k in range(10):
            r_, c_ = divmod(k, 5); x = 150 + c_ * 195; y = 560 + r_ * 220
            p = seg(lt, .25 + k * .09, .45 + k * .09)
            state = "idle"
            if k != 6 and lt > 1.6 + k * .07: state = "dead"
            if k == 6 and lt > 2.5: state = "live"
            mini(d, x, y, 1.0, state, p)
        if lt > 2.7:
            sc = back(seg(lt, 2.7, 3.0))
            label(d, "FEWER THAN", 540, 1010, 56 * sc, WHITE, 6)
            label(d, "1 IN 10 WORKED", 540, 1090, 84 * sc, ACC, 8)
        raccoon(d, 930, 1170, .55, "shock" if lt > 1.6 else "neutral", t)
    elif i == 6:
        s = back(seg(lt, 0, .3))
        for k in range(9):
            x = 160 + (k % 3) * 120 + (k // 3) * 20; y = 520 + (k // 3) * 150
            mini(d, x + 330, y, .7, "dead", 1)
        xbutton(d, 290, 470, .75 * s, "suspicious", t, pole=False, look=(1, 0))
        label(d, "?", 840, 980, 180 * back(seg(lt, .1, .35)), ACC, 8)
    elif i == 7:
        # behind the box: the wire gets yanked out
        xbutton(d, 380, 420, .95, "closed" if lt > .3 else "shock", t, pole=True)
        u = ease(seg(lt, 0, .25)); sw = math.sin(lt * 9) * math.exp(-lt * 2.5) * 30
        line(d, [(540, 700), (620, 760), (680, 820)], (40, 40, 48), 14)  # cord from box
        plug_x, plug_y = 700 + 170 * u + sw, 840 + 220 * u + abs(sw) * .5
        rrect(d, 660, 800, 730, 880, 10, fill=(60, 64, 80))  # wall socket
        line(d, [(680, 820), (plug_x - 20, plug_y - 10)], (40, 40, 48), 14)
        rrect(d, plug_x - 30, plug_y - 30, plug_x + 30, plug_y + 30, 10, fill=(30, 30, 36))
        for sd in (-1, 1): line(d, [(plug_x + sd * 12, plug_y - 30), (plug_x + sd * 12, plug_y - 52)], (200, 200, 210), 7)
        if .02 < lt < .5:
            for k in range(7):
                random.seed(int(t * 20) * 5 + k)
                a = random.uniform(0, 2 * math.pi); r = random.uniform(30, 110)
                line(d, [(700, 830), (700 + r * math.cos(a), 830 + r * math.sin(a))], ACC, 6)
        if lt > .3:
            for k in range(3):
                zz = seg(lt, .3 + k * .25, .9 + k * .25)
                if zz > 0: label(d, "Z", 520 + k * 60 + 30 * zz, 500 - 120 * zz, (40 + k * 12) * (1 - zz * .3), CYAN, 4)
        label(d, "DISCONNECTED.", 540, 1150, 104 * back(seg(lt, .05, .3)), RED, 8)
    elif i == 8:
        for k in range(4):  # busy traffic
            x = (k * 300 + lt * 520) % 1400 - 160
            car(d, x, 1150, [RED, CYAN, ACC, GREEN][k], .9)
        clock(d, 300, 660, 170, lt)
        line(d, [(470, 660), (620, 660)], CYAN, 8); arrowhead(d, 640, 660, 0, 26, CYAN)
        walksig(d, 800, 700, .85, "walk" if lt > 1.2 else "hand", t)
        label(d, "TIMER", 300, 880, 50, CYAN, 5)
        if lt > 1.2: label(d, "WALK!", 800, 940, 64 * back(seg(lt, 1.2, 1.45)), WHITE, 6)
    elif i == 9:
        zebra(d, 1000, 1180)
        walksig(d, 270, 620, .85, "walk", t)
        xbutton(d, 700, 430, .6, "angry", t, pole=True, look=(-1, 0))
        rx = -80 + (W + 160) * seg(lt, 0, dur)
        raccoon(d, rx, 1000, .6, "happy", t)
        label(d, "PRESS OR NOT.", 700, 860, 58 * back(seg(lt, .3, .55)), ACC, 6)
    elif i == 10:
        side_street(d, t, lt)
        s = back(seg(lt, 0, .3))
        rrect(d, 540 - 230 * s, 470 - 60 * s, 540 + 230 * s, 470 + 60 * s, 16, fill=WHITE)
        if s > .6: label(d, "EXHIBIT B", 540, 470, 66, DARK)
        xbutton(d, 760, 620, .5, "happy", t, pole=True)
        walksig(d, 620, 660, .45, "hand", t)
        for k in range(3):  # crickets
            ph = (lt * 2.2 + k * .33) % 1
            label(d, "chirp", 130 + k * 120, 600 - 50 * ph - (k % 2) * 30, 34, mix(BG_TOP, GREEN, 1 - ph), 0)
    elif i == 11:
        side_street(d, t, lt)
        pr = 1.0 if .4 < lt < .7 else 0.0
        bc = xbutton(d, 760, 560, .55, "happy" if lt > .4 else "neutral", t, pressed=pr, wait_on=.4 < lt < 1.2, glow=seg(lt, .4, .6) * (1 - seg(lt, 1.2, 1.6)))
        walksig(d, 560, 640, .5, "walk" if lt > 1.2 else "hand", t)
        reach = ease(seg(lt, 0, .4)) * (1 - ease(seg(lt, .8, 1.1)))
        paw(d, 1080, 1000, 1080 + (bc[0] + 40 - 1080) * reach, 1000 + (bc[1] - 1000) * reach)
        label(d, "NO PRESS = NO WALK", 540, 1210, 62 * back(seg(lt, 1.2, 1.45)), ACC, 6)
        if lt > 1.8:
            burst(d, 560, 640, 260 * back(seg(lt, 1.8, 2.0)), mix((0, 0, 0), WHITE, .5), 12, lt)
            label(d, "WALK!", 300, 470, 90 * back(seg(lt, 1.8, 2.0)), WHITE, 7)
    elif i == 12:
        court(d)
        z = 1 + .15 * ease(seg(lt, 0, dur))
        raccoon(d, 540, 930, 1.05 * z, "judge", t, gavel=ease(seg(lt, 0, .4)))
        for k in range(3): circ(d, 380 + k * 160, 560, 14 + 6 * math.sin(lt * 20 + k), fill=ACC)
    elif i == 13:
        court(d)
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=0)
        stamp(d, "PARTLY TRUE", 540, 560, 116, ACC, back(seg(lt, 0, .22)))
    elif i == 14:
        skyline(d, 1180, t)
        xbutton(d, 540, 480, .7, "neutral", t, pole=False)
        label(d, "?", 840, 520, 150 * back(seg(lt, 0, .25)), ACC, 7)
    elif i == 15:
        skyline(d, 1180, t, dim=.5)
        xbutton(d, 540, 480, .7, "closed", t, pole=False, decor=seg(lt, 0, .3))
        label(d, "DECORATION", 540, 1000, 96 * back(seg(lt, .15, .4)), PINK, 8)
    elif i == 16:
        side_street(d, t, lt)
        xbutton(d, 760, 560, .55, "happy", t, pole=True)
        label(d, "?", 540, 560, 150 * back(seg(lt, 0, .25)), ACC, 7)
    elif i == 17:
        side_street(d, t, lt)
        xbutton(d, 760, 560, .55, "happy", t, pressed=1 if lt < .3 else 0, glow=1 - seg(lt, .2, .6))
        circ(d, 380, 620, 110 * back(seg(lt, 0, .25)), fill=GREEN)
        check(d, 380, 620, 120, DARK, seg(lt, .05, .3))
        label(d, "PRESS IT.", 540, 1190, 100 * back(seg(lt, 0, .25)), GREEN, 8)
    elif i == 18:
        s = back(seg(lt, 0, .3))
        rrect(d, 540 - 220 * s, 400 - 50 * s, 540 + 220 * s, 400 + 50 * s, 18, fill=CYAN)
        if s > .6: label(d, "TOMORROW", 540, 400, 60, DARK)
        microwave(d, 520, 700, .95 * back(seg(lt, .1, .4)), t, "suspicious" if lt < 2.0 else "shock", pizza=seg(lt, .7, 1.0), leak=seg(lt, 1.4, 2.0))
        if lt > 2.1:
            label(d, "THE GLASS", 540, 990, 70 * back(seg(lt, 2.1, 2.35)), WHITE, 6)
            label(d, "ISN'T THE SHIELD", 540, 1070, 70 * back(seg(lt, 2.25, 2.5)), ACC, 6)
        raccoon(d, 920, 1150, .55, "neutral" if lt < 2.0 else "shock", t, glass=True)
    elif i == 19:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 20:
        hook_scene(d, t, 989, 0.0, "suspicious", "neutral", arm=ease(seg(lt, .1, dur)) * .6)
    elif i == 21:
        arm = .6 + .4 * ease(seg(lt, 0, .25))
        pressed = mash_pressed(lt) if lt > .25 else 0.0
        if lt > dur - 1.0 / FPS * 1.5: pressed = 1.0
        hook_scene(d, t, 989 if lt < .25 else 990, pressed, "suspicious", "angry", arm=arm)

FLASH = {2, 7, 13, 17}
PUNCH = {0: 0.0, 2: .1, 3: .08, 4: .08, 5: .05, 6: .08, 7: .1, 9: .05, 10: .06, 11: .05, 13: .12, 14: .06, 15: .1, 16: .06, 17: .1, 18: .06, 19: .1}
SHAKE = [(2, 1.42, .35), (7, 0, .4), (13, 0, .4)]

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 2 <= i <= 3: lock(d, 290, 365, .85 + .04 * math.sin(t * 6))
    if i == 4 and lt < .6:
        u = ease(seg(lt, 0, .3)); lock(d, 290 + 250 * u, 365 + 30 * u, .85 + .25 * u, unlock=ease(seg(lt, .25, .5)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 0: z += .012 * (1 if (lt * 8) % 1 < .5 else 0)  # mash pulse
    if i == 21: z += .012 * (1 if lt > .25 and (lt * 8) % 1 < .5 else 0) + (.012 if lt > dur - 1.5 / FPS else 0)
    if i == 21 and lt > dur - 1.5 / FPS: z = 1.012 + .06 * 0  # match frame 0 pose
    if i == 11:
        for tk in (.4, 1.2, 1.8):
            if lt > tk: z += .045 * math.exp(-(lt - tk) * 10)
    if i == 5:
        for k in range(10):
            z += .012 * math.exp(-max(0, lt - (.25 + k * .09)) * 14) if lt > .25 + k * .09 else 0
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and ((i != 2 and lt < .1) or (i == 2 and 1.42 <= lt < 1.52)):
        k = (lt if i != 2 else lt - 1.42) / .1
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .5 * (1 - k))
    d = ImageDraw.Draw(img)
    _b = R.BOUNDS[i]; _lt = (f - _b[0]) / FPS; _dur = (_b[1] - _b[0]) / FPS
    if i == 0: house_box(d, f / FPS, 1.0)
    else:
        R.draw_header(d, HEAD[i], lt if i not in (0,) else 1.0)
        if i == R.N - 1: house_box(d, f / FPS, R.seg(_lt, _dur - .55, _dur - .25))
    R.draw_caption(d, t)
    return img

# ---------------- sound ----------------
SR = R.SR
def gavel():
    wood = R.tone(820, .12, .03) + R.onepole(R.noise(.12, .02), .5) * .6
    return np.pad(wood, (0, int(.5 * SR) - len(wood))) + R.sweep(110, 40, .5, .18) * .8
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
def click(): return (R.tone(3800, .03, .006) + R.onepole(R.noise(.03, .004), .6) * .5) * .8
def unplug():
    pop = R.sweep(600, 150, .12, .05)
    return np.concatenate([pop, np.zeros(int(.02 * SR))]) * .9
def spark():
    n = int(.45 * SR); rng = np.random.default_rng(7); x = rng.uniform(-1, 1, n)
    gate = (rng.uniform(0, 1, n // 400 + 1) > .55).repeat(400)[:n]
    return x * gate * np.exp(-np.arange(n) / SR / .2) * .6
def crickets():
    n = int(2.0 * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    for k in range(5):
        at = int((k * .42) * SR); m = int(.16 * SR); tt2 = np.arange(m) / SR
        burst_ = np.sin(2 * np.pi * 4300 * tt2) * (np.sin(2 * np.pi * 30 * tt2) > 0) * np.exp(-tt2 * 10)
        e = min(n, at + m); out[at:e] += burst_[:e - at]
    return out * .4
def walkchirp(): return np.concatenate([R.sweep(2600, 3400, .08, .05), np.zeros(int(.06 * SR)), R.sweep(2600, 3400, .08, .05)]) * .6
def bloop(): return R.sweep(400, 900, .12, .1) * .6

R.SFX.update({"gavel": gavel, "powerdown": powerdown, "boing": boing, "drumroll": drumroll, "jingle": jingle, "beep": beep,
              "click": click, "unplug": unplug, "spark": spark, "crickets": crickets, "walkchirp": walkchirp, "bloop": bloop})
R.GAIN.update({"gavel": .7, "powerdown": .35, "boing": .45, "drumroll": .55, "jingle": .45, "beep": .25, "click": .16,
               "unplug": .5, "spark": .3, "crickets": .22, "walkchirp": .2, "bloop": .35})
R.EVENTS.clear()
R.EVENTS.update({
    0: [(k * .125, "click") for k in range(0, 16, 2)],
    1: [(0, "whoosh"), (1.25, "pop")],
    2: [(0, "whoosh"), (1.42, "gavel")],
    3: [(0, "pop")],
    4: [(0, "whoosh"), (.3, "bloop")],
    5: [(0, "pop")] + [(.25 + k * .09, "tick") for k in range(10)] + [(2.5, "ding")],
    6: [(0, "pop")],
    7: [(0, "unplug"), (.02, "spark"), (.9, "powerdown")],
    8: [(k * .5, "tick") for k in range(4)] + [(1.2, "walkchirp")],
    9: [(0, "whoosh")],
    10: [(0, "pop"), (.2, "crickets")],
    11: [(.4, "click"), (1.2, "walkchirp")],
    12: [(.55, "drumroll")],
    13: [(-.1, "gavel")],
    14: [(0, "whoosh")],
    15: [(0, "boing")],
    16: [(0, "whoosh")],
    17: [(0, "ding")],
    18: [(0, "whoosh"), (.75, "beep"), (.9, "beep")],
    19: [(.1, "jingle")],
    20: [(0, "whoosh")],
    21: [(.25, "click"), (.5, "click"), (.75, "click")],
})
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
