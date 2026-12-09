"""Episode 5 - Inside Cam: The glass isn't the shield (microwave door mesh).
Built from episode_example_claw.py. Reuses rocco_engine (background, captions, camera, encoding, audio mixer)
and replaces the scenes and sound cues.
Run: python3 episodes/ep05_microwave_mesh.py <dir> [stills]   (<dir> holds narration.wav + narration.timings.json)"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, face, check, xmark, font, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

WARM = (255, 150, 60); METAL = (150, 158, 176); METAL_D = (96, 104, 122); GLASS = (120, 190, 230)
CRUST = (196, 128, 60); CHEESE = (255, 206, 90); PEPP = (210, 60, 60)

# ---------------- props ----------------
def pizza(d, cx, cy, s=1.0, sx=1.0, hot=0.):
    """Leftover pizza slice standing on its crust edge, point down; sx = spin squash."""
    w = 120 * s * max(.12, abs(sx))
    ch = mix(CHEESE, WARM, hot)
    d.polygon([(P(cx - w), P(cy - 70 * s)), (P(cx + w), P(cy - 70 * s)), (P(cx), P(cy + 95 * s))], fill=ch)
    rrect(d, cx - w - 8 * s, cy - 92 * s, cx + w + 8 * s, cy - 62 * s, 14 * s, fill=CRUST)
    if abs(sx) > .3:
        for px, py in ((-.4, -.25), (.35, -.35), (0.05, .25)):
            circ(d, cx + px * w * 1.1, cy + py * 100 * s, 17 * s * abs(sx) ** .5, fill=PEPP)

def waves_in(d, x0, y0, x1, y1, t, amt=1.0, col=CYAN, n=3, amp=14, k=30., speed=8.):
    if amt <= 0: return
    c = mix((16, 22, 40), col, amt)
    for j in range(n):
        y = y0 + (y1 - y0) * (j + 1) / (n + 1)
        pts = [(x, y + amp * math.sin(x / k - t * speed + j * 1.7)) for x in np.linspace(x0, x1, 40)]
        line(d, pts, c, 5)
        arrowhead(d, pts[-1][0] + 6, pts[-1][1], 0, 16, c)

def mesh_dots(d, x0, y0, x1, y1, amt, step=26, r=4.5, base=(16, 22, 40), col=(70, 78, 98)):
    if amt <= 0: return
    c = mix(base, col, amt)
    yy = y0 + step / 2
    row = 0
    while yy < y1:
        xx = x0 + step / 2 + (step / 2 if row % 2 else 0)
        while xx < x1:
            circ(d, xx, yy, r, fill=c); xx += step
        yy += step; row += 1

OX, OY, OW, OH = 70, 450, 940, 520          # the oven
WIN = (OX + 36, OY + 44, OX + 600, OY + OH - 44)
def oven(d, t, mood="neutral", look=(0, 0), on=1.0, mesh=.35, spin=True, hot=0., pizza_on=True, glow=0., tint=None, light=1.0):
    x0, y0, w, h = OX, OY, OW, OH
    body = mix((206, 212, 224), tint, .35) if tint else (206, 212, 224)
    rrect(d, x0 + 16, y0 + 20, x0 + w + 16, y0 + h + 20, 40, fill=(6, 8, 18))
    rrect(d, x0, y0, x0 + w, y0 + h, 40, fill=body, outline=(150, 158, 176), w=7)
    wx0, wy0, wx1, wy1 = WIN
    inside = mix((16, 22, 40), (90, 70, 30), .55 * on * light)
    rrect(d, wx0 - 12, wy0 - 12, wx1 + 12, wy1 + 12, 26, fill=(120, 128, 146))
    rrect(d, wx0, wy0, wx1, wy1, 20, fill=inside, outline=mix((40, 50, 70), ACC, glow), w=6)
    cx = (wx0 + wx1) / 2
    d.ellipse([P(cx - 190), P(wy1 - 70), P(cx + 190), P(wy1 - 26)], fill=mix(inside, WHITE, .35))
    if pizza_on:
        pizza(d, cx, wy1 - 150, 1.0, math.cos(t * 2.2) if spin else 1.0, hot)
    if on > 0: waves_in(d, wx0 + 24, wy0 + 10, wx1 - 34, wy0 + 170, t, on * .9, CYAN, 2)
    mesh_dots(d, wx0 + 6, wy0 + 6, wx1 - 6, wy1 - 6, mesh, base=inside)
    line(d, [(wx0 + 30, wy0 + 30), (wx0 + 120, wy0 + 30)], mix(inside, WHITE, .4), 6)  # glass shine
    rrect(d, wx1 + 16, wy0 + 40, wx1 + 34, wy1 - 40, 9, fill=(150, 158, 176))   # handle
    px0, px1 = wx1 + 52, x0 + w - 26
    rrect(d, px0, y0 + 30, px1, y0 + 236, 26, fill=DARK, outline=PANEL2, w=4)
    face(d, (px0 + px1) / 2, y0 + 128, mood, look, t)
    for r_ in range(2):
        for c_ in range(3):
            bx = px0 + 22 + c_ * 92; by = y0 + 262 + r_ * 64
            rrect(d, bx, by, bx + 76, by + 46, 12, fill=(150, 158, 176))
    rrect(d, px0 + 22, y0 + 400, px1 - 22, y0 + 470, 16, fill=GREEN if on else (60, 120, 90))
    label(d, "START", (px0 + px1) / 2, y0 + 435, 34, DARK)
    return WIN

def molecule(d, x, y, s=1.0, heat=0.):
    col = mix((90, 170, 255), (255, 110, 60), heat)
    circ(d, x, y, 30 * s, fill=col)
    for sd in (-1, 1): circ(d, x + sd * 28 * s, y - 24 * s, 16 * s, fill=mix((235, 240, 250), (255, 200, 160), heat))
    circ(d, x - 9 * s, y - 2 * s, 4 * s, fill=DARK); circ(d, x + 9 * s, y - 2 * s, 4 * s, fill=DARK)

def suitcase(d, cx, cy, t, mood="happy"):
    rrect(d, cx - 70, cy - 230, cx + 70, cy - 170, 20, outline=(60, 60, 80), w=14)
    rrect(d, cx - 230, cy - 180, cx + 230, cy + 170, 40, fill=PINK, outline=(180, 50, 120), w=8)
    rrect(d, cx - 170, cy - 140, cx + 170, cy + 30, 26, fill=DARK, outline=PANEL2, w=4)
    face(d, cx, cy - 60, mood, (0, 0), t)
    for sd in (-1, 1): circ(d, cx + sd * 160, cy + 190, 26, fill=(40, 40, 50))
    rrect(d, cx + 120, cy + 60, cx + 210, cy + 140, 10, fill=WHITE)
    for k in range(6): line(d, [(cx + 130 + k * 13, cy + 72), (cx + 130 + k * 13, cy + 128)], DARK, 4 if k % 2 else 7)

def ruler(d, x0, y0, x1, prog, lab, cm=True):
    if prog <= 0: return
    xe = x0 + (x1 - x0) * prog
    rrect(d, x0, y0, xe, y0 + 70, 10, fill=ACC)
    n = 12 if cm else 0
    for k in range(n + 1):
        x = x0 + (x1 - x0) * k / n
        if x > xe: break
        line(d, [(x, y0), (x, y0 + (36 if k % 6 == 0 else 22))], DARK, 4)
    if prog > .95: label(d, lab, (x0 + x1) / 2, y0 + 120, 64 * back(seg(prog, .95, 1)), ACC, 6)

RX, RY = 870, 1110  # Rocco home spot (bottom-right, inside safe zone)

# ---------------- scenes ----------------
HEAD = ["GLASS ISN'T THE SHIELD", "NOT THE GLASS", "INSIDE CAM", "MIDNIGHT", "LEFTOVER PIZZA",
        "THE WAVES GO TO WORK", "JIGGLE = HEAT", "METAL WALLS: PING!", "BUT THE GLASS?", "WHO GUARDS THE WINDOW?",
        "THIS.", "THE METAL MESH", "WAVE: ~12 CM LONG", "THE HOLES?", "JUST MILLIMETERS", "TOO BIG.", "CAN'T FIT.",
        "LIGHT SLIPS THROUGH", "TOMORROW: SUITCASE POV", "CASE CRACKED", "SO NEXT TIME..."]
INSIDE = set(range(2, 18))

def hook_pose(d, t, mood="suspicious", rmood="neutral"):
    oven(d, t, mood, (-1, .3))
    raccoon(d, RX, RY, .85, rmood, t, glass=True)

def glass_tag(d, sc, x=380, y=1060):
    if sc <= .02: return
    rrect(d, x - 150 * sc, y - 46 * sc, x + 150 * sc, y + 46 * sc, 20, fill=(30, 6, 14), outline=RED, w=8)
    label(d, "GLASS?", x - 20 * sc, y, 54 * sc, WHITE)
    if sc > .8: xmark(d, x + 105 * sc, y, 50 * sc)

def mesh_panel(d, x0, y0, x1, y1, step=58, r=17, glow=0.):
    rrect(d, x0, y0, x1, y1, 24, fill=METAL, outline=mix(METAL_D, ACC, glow), w=10)
    yy = y0 + step * .7; row = 0
    while yy < y1 - step * .4:
        xx = x0 + step * .7 + (step / 2 if row % 2 else 0)
        while xx < x1 - step * .4:
            circ(d, xx, yy, r, fill=(14, 20, 36)); xx += step
        yy += step; row += 1

def big_wave(d, x0, y, length, amp, ph, col=CYAN, w=14, face_on=False, t=0., squash=1.0, mood="angry"):
    pts = [(x0 + length * u * squash, y + amp * math.sin(2 * math.pi * u + ph)) for u in np.linspace(0, 1, 60)]
    line(d, pts, col, w)
    if face_on:
        hx, hy = pts[-1]
        circ(d, hx, hy, 56, fill=col)
        for sd in (-1, 1):
            circ(d, hx + sd * 20, hy - 8, 12, fill=WHITE); circ(d, hx + sd * 20 + 3, hy - 6, 6, fill=DARK)
        if mood == "angry":
            for sd in (-1, 1): line(d, [(hx + sd * 34, hy - 30), (hx + sd * 8, hy - 20)], DARK, 6)
        elif mood == "shock": circ(d, hx, hy + 26, 10, fill=DARK)
        else: arc(d, hx, hy + 14, 14, 200, 340, DARK, 5)

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'WHAT KEEPS THE WAVES', 'INSIDE YOUR MICROWAVE?'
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
    wx0, wy0, wx1, wy1 = WIN
    if i == 0:
        hook_pose(d, t, "suspicious", "neutral" if lt < 1.5 else "shock")
        glass_tag(d, back(seg(lt, 1.45, 1.75)))
    elif i == 1:
        oven(d, t, "suspicious", (-1, 0))
        q = back(seg(lt, 0, .3))
        label(d, "?", (wx0 + wx1) / 2, wy0 + 190, 220 * q, ACC, 10)
        raccoon(d, RX, RY, .85, "shock", t, glass=True)
    elif i == 2:
        oven(d, t, "neutral", (0, 0), on=0, light=.3)
        stamp(d, "INSIDE CAM", 540, 1080, 96, RED, back(seg(lt, .05, .3)))
    elif i == 3:
        oven(d, t, "closed", (0, 0), on=0, light=.15, pizza_on=False)
        circ(d, 860, 1080, 70, fill=(240, 236, 210)); circ(d, 890, 1060, 62, fill=BG_TOP)  # moon
        s = back(seg(lt, 0, .3))
        rrect(d, 540 - 260 * s, 1030 - 80 * s, 540 + 260 * s, 1030 + 80 * s, 24, fill=DARK, outline=RED, w=8)
        if s > .5: label(d, "12:00 AM", 540, 1030, 100 * s, RED)
        for k in range(3): label(d, "z", 860 + k * 34, 560 - k * 40 - 20 * ((lt * 2 + k * .3) % 1), 40 + k * 10, CYAN, 4)
    elif i == 4:
        u = seg(lt, 0, .35)
        bounce = abs(math.sin(min(1, seg(lt, .35, .8)) * math.pi * 2)) * 30 * (1 - seg(lt, .35, .8))
        oven(d, t, "happy" if lt > .35 else "neutral", (0, 0), on=1 if lt > 1.05 else 0, light=1 if lt > 1.05 else .4, pizza_on=False,
             glow=seg(lt, 1.05, 1.2))
        py = wy0 - 200 + (wy1 - 150 - wy0 + 200) * ease(u) ** 2 - bounce
        pizza(d, (wx0 + wx1) / 2, py, 1.0, math.cos(t * 2.2) if lt > 1.05 else 1.0)
        if lt > 1.05:
            for k in range(3):
                p = seg(lt, 1.05 + k * .15, 1.2 + k * .15)
                if p > 0: label(d, "BEEP", 830, 1040 + k * 0 - 0, 60 * back(p) * (1 if int((lt - 1.05) / .15) == k else .0), GREEN, 6)
        raccoon(d, RX - 20, RY + 20, .8, "happy", t)
    elif i == 5:
        # close-up: pizza with water molecules, waves sweeping in
        rrect(d, 90, 430, 990, 1200, 30, fill=(40, 32, 22), outline=(120, 128, 146), w=8)
        pizza(d, 540, 820, 3.1, 1.0)
        sweep = 90 + 1000 * ease(seg(lt, 0, dur * .8))
        for k in range(3):
            ph = lt * 9 + k
            pts = [(x, 520 + k * 70 + 18 * math.sin(x / 40 - ph)) for x in np.linspace(100, min(980, sweep), 40)]
            if len(pts) > 1: line(d, pts, CYAN, 7)
        for k, (mx, my) in enumerate([(400, 640), (560, 700), (680, 620), (470, 820), (620, 860), (540, 980)]):
            a = 14 if mx < sweep else 0
            molecule(d, mx + a * math.sin(lt * 40 + k), my + a * math.cos(lt * 37 + k * 2), .9, 0)
        label(d, "WATER", 540, 1130, 48 * back(seg(lt, .3, .6)), (140, 200, 255), 5)
    elif i == 6:
        rrect(d, 90, 430, 990, 1200, 30, fill=(48, 30, 18), outline=(120, 128, 146), w=8)
        heat = ease(seg(lt, 0, .7))
        pizza(d, 540, 820, 3.1, 1.0, hot=heat * .8)
        for k, (mx, my) in enumerate([(400, 640), (560, 700), (680, 620), (470, 820), (620, 860), (540, 980)]):
            a = 22 + 6 * heat
            molecule(d, mx + a * math.sin(lt * 55 + k), my + a * math.cos(lt * 51 + k * 2), .9, heat)
        for k in range(4):  # steam
            x = 300 + k * 160; yb = 560 - ((lt * 200 + k * 50) % 160)
            pts = [(x + 18 * math.sin((yb - yy) / 25 + k), yy) for yy in np.linspace(yb, yb - 110, 12)]
            line(d, pts, mix((48, 30, 18), WHITE, .6 * heat), 8)
        s = back(seg(lt, .15, .4))
        label(d, "JIGGLE = HEAT", 540, 1110, 96 * s, WARM, 8)
    elif i == 7:
        # cross-section: metal box, wave packets bounce with PING
        bx0, by0, bx1, by1 = 120, 470, 960, 1150
        rrect(d, bx0, by0, bx1, by1, 30, fill=(28, 26, 30), outline=METAL, w=22)
        pizza(d, 540, 900, 1.3, 1.0, hot=.6)
        for k in range(3):
            sp = 640 + k * 90
            x = bx0 + 60 + abs(((lt * sp + k * 300) % (2 * (bx1 - bx0 - 120))) - (bx1 - bx0 - 120))
            y = by0 + 60 + abs(((lt * sp * .73 + k * 200) % (2 * (by1 - by0 - 120))) - (by1 - by0 - 120))
            circ(d, x, y, 26, fill=CYAN); circ(d, x, y, 44, outline=mix((28, 26, 30), CYAN, .5), w=5)
            for wall, near in ((bx0, x - bx0), (bx1, bx1 - x)):
                if near < 90: label(d, "PING", wall + (70 if wall == bx0 else -70), y - 60, 40, ACC, 5)
        label(d, "METAL", 540, by0 + 2, 40, WHITE, 6)
    elif i == 8:
        # side view: inside on the left, glass door, waves pass straight through toward Rocco
        rrect(d, 80, 470, 600, 1150, 30, fill=(40, 32, 22), outline=METAL, w=20)
        rrect(d, 588, 470, 640, 1150, 10, fill=mix(BG_TOP, GLASS, .45), outline=GLASS, w=5)
        line(d, [(600, 520), (600, 700)], WHITE, 5)
        label(d, "GLASS", 614, 430, 44, GLASS, 5)
        rrect(d, 170, 530, 510, 700, 24, fill=DARK, outline=PANEL2, w=4)
        face(d, 340, 610, "shock" if lt > .5 else "suspicious", (1, 0), t)
        for k in range(3):
            y0 = 800 + k * 110
            head = 140 + 880 * ease(seg(lt, k * .12, .9 + k * .12))
            pts = [(x, y0 + 22 * math.sin(x / 45 - lt * 10)) for x in np.linspace(140, head, 40)]
            if len(pts) > 1:
                line(d, pts, CYAN, 9); arrowhead(d, pts[-1][0] + 8, pts[-1][1], 0, 24, CYAN)
        raccoon(d, RX + 20, RY + 10, .75, "shock" if lt > .55 else "neutral", t)
    elif i == 9:
        oven(d, t, "suspicious", (1, .6), mesh=.35)
        raccoon(d, RX - 10, RY, .85, "neutral", t, glass=True)
        q = back(seg(lt, .1, .4))
        label(d, "?", 700, 900, 130 * q, ACC, 8)
        # magnifier sweeping across the window
        mx = wx0 + 120 + (wx1 - wx0 - 240) * (.5 + .5 * math.sin(lt * 3.2))
        circ(d, mx, wy0 + 200, 110, outline=(60, 60, 70), w=14)
    elif i == 10:
        oven(d, t, "shock", (0, 0), mesh=.5, glow=1)
        mx, my = (wx0 + wx1) / 2, wy0 + 200
        r = 230 * back(seg(lt, 0, .25))
        if r > 4:
            circ(d, mx, my, r + 16, fill=(60, 60, 70)); circ(d, mx, my, r, fill=(16, 22, 40))
            step = 52
            for gy in range(-5, 6):
                for gx in range(-5, 6):
                    x = mx + gx * step + (step / 2 if gy % 2 else 0); y = my + gy * step
                    if (x - mx) ** 2 + (y - my) ** 2 < (r - 22) ** 2: circ(d, x, y, 15, fill=(110, 118, 140))
            line(d, [(mx + r * .7, my + r * .7), (mx + r * 1.05, my + r * 1.05)], (140, 90, 50), 26)
        raccoon(d, RX, RY, .85, "shock", t, glass=True)
    elif i == 11:
        g = .5 + .5 * math.sin(lt * 10)
        mesh_panel(d, 120, 560, 960, 1180, glow=g)
        s = back(seg(lt, .1, .35))
        rrect(d, 540 - 260 * s, 1090 - 50 * s, 540 + 260 * s, 1090 + 50 * s, 24, fill=DARK, outline=ACC, w=6)
        if s > .5: label(d, "METAL MESH", 540, 1090, 64 * s, ACC)
    elif i == 12:
        prog = ease(seg(lt, 0, dur * .6))
        big_wave(d, 150, 700, 780 * prog, 120, -lt * 3, CYAN, 14)
        ruler(d, 150, 900, 930, ease(seg(lt, .3, dur * .7)), "~12 CM")
        raccoon(d, 150, 1110, .55, "shock", t)
    elif i in (13, 14):
        big_wave(d, 100, 780, 360, 110, -lt * 4, CYAN, 12)
        mesh_panel(d, 560, 480, 980, 1150, step=40, r=10)
        hx, hy = 770, 800
        if i == 13:
            r = 140 * back(seg(lt, 0, .3))
            circ(d, hx, hy, r + 12, fill=(60, 60, 70)); circ(d, hx, hy, r, fill=METAL)
            circ(d, hx, hy, r * .25, fill=(14, 20, 36))
            label(d, "?", hx + 140, hy - 170, 140 * back(seg(lt, .2, .45)), ACC, 8)
        else:
            circ(d, hx, hy, 152, fill=(60, 60, 70)); circ(d, hx, hy, 140, fill=METAL)
            pulse = 1 + .25 * abs(math.sin(lt * 12))
            circ(d, hx, hy, 35 * pulse, fill=(14, 20, 36), outline=ACC, w=5)
            rrect(d, hx - 60, hy + 70, hx + 60, hy + 100, 6, fill=ACC)
            for k in range(7): line(d, [(hx - 60 + k * 20, hy + 70), (hx - 60 + k * 20, hy + 85)], DARK, 3)
            label(d, "MILLIMETERS", 770, 1080, 64 * back(seg(lt, 0, .3)), ACC, 6)
        raccoon(d, 220, 1120, .55, "neutral" if i == 13 else "shock", t, glass=i == 13)
    elif i in (15, 16):
        mesh_panel(d, 640, 470, 760, 1160, step=34, r=8)
        if i == 15:
            u = ease(seg(lt, 0, .3))
            big_wave(d, 60, 800, 520 * u + 40, 130, -lt * 6, CYAN, 16, face_on=True, t=t, mood="angry" if lt < .3 else "shock")
            label(d, "TOO BIG.", 540, 1080, 130 * back(seg(lt, .2, .45)), RED, 9)
        else:
            sq = 1 - .25 * math.exp(-lt * 6)
            back_off = 200 * ease(seg(lt, .2, .7))
            big_wave(d, 60 - back_off, 800, 560 * sq, 130 * (2 - sq), -lt * 6, CYAN, 16, face_on=True, t=t, mood="sad")
            label(d, "CAN'T FIT.", 540, 1080, 130 * back(seg(lt, .05, .3)), RED, 9)
            if lt > .73:
                label(d, "BONK", 560, 560, 70 * back(seg(lt, .73, .95)), ACC, 7)
    elif i == 17:
        mesh_panel(d, 500, 470, 580, 1170, step=34, r=9)
        big_wave(d, 80, 640, 380 - 60 * abs(math.sin(lt * 4)), 120, -lt * 6, mix(CYAN, (40, 60, 90), .3), 12)
        cols = [(255, 90, 90), (255, 200, 60), (90, 230, 120), (80, 170, 255), (190, 120, 255)]
        for k in range(10):
            p = ((lt * .9 + k * .1) % 1)
            x = 120 + 700 * p; y = 900 + (k % 5) * 40 + (330 - (k % 5) * 40 - 900 + 1010) * 0
            y = 860 + (k % 5) * 38 - 80 * p
            pts = [(x + u * 70, y + 7 * math.sin(u * 30 + lt * 20)) for u in np.linspace(0, 1, 14)]
            line(d, pts, cols[k % 5], 5)
        raccoon(d, 860, 1090, .8, "happy", t, glass=True)
        label(d, "LIGHT: TINY", 300, 1110, 56 * back(seg(lt, .2, .45)), WHITE, 6)
    elif i == 18:
        u = ease(seg(lt, 0, .45))
        for k in range(9):  # belt rollers
            x = ((k * 130 - lt * 300) % 1170) - 50
            circ(d, x, 1080, 28, fill=(90, 96, 110)); circ(d, x, 1080, 8, fill=DARK)
        rrect(d, 40, 1040, 1040, 1056, 6, fill=(60, 66, 80))
        suitcase(d, 1300 - 760 * u, 830, t, "happy" if lt > .5 else "shock")
        raccoon(d, 180, 1110, .6, "happy", t)
    elif i == 19:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 20:
        hook_pose(d, t, "suspicious", "neutral")

FLASH = {2, 10, 15, 19}
PUNCH = {0: .07, 1: .05, 2: .1, 3: .08, 4: .06, 5: .07, 6: .08, 7: .05, 8: .06, 9: .05, 10: .12, 11: .08, 12: .05,
         13: .07, 14: .06, 15: .1, 16: .08, 17: .05, 18: .06, 19: .1}
SHAKE = [(0, 1.5, .35), (4, .3, .25), (15, .28, .4), (16, .73, .35)]

def lock(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 210 * sc, cy - 44 * sc, cx + 210 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 158 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "THE REAL SHIELD", cx + 28 * sc, cy, 34 * sc, WHITE)

# ---- Inside Cam overlay (static scanlines + grain, clearly a cartoon security cam) ----
_ov = None
def cam_overlay(img, t, lt, i):
    global _ov
    if _ov is None:
        rng = np.random.default_rng(4)
        mult = np.ones((H, 1, 1), np.float32); mult[(np.arange(H) % 6) < 2] = .86
        grain = rng.normal(0, 5, (H, W, 1)).astype(np.float32)
        _ov = (mult, grain)
    mult, grain = _ov
    a = np.asarray(img).astype(np.float32) * mult + grain
    band = int((t * 260) % (H + 200)) - 100
    b0, b1 = max(0, band), min(H, band + 60)
    if b1 > b0: a[b0:b1] *= 1.07
    if i == 2 and lt < .15:  # static burst as the cam switches on
        a = a * .4 + np.random.default_rng(int(lt * 100)).uniform(0, 160, (H, W, 1)).astype(np.float32)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for (x, y, sx, sy) in ((60, 330, 1, 1), (1020, 330, -1, 1), (60, 1250, 1, -1), (1020, 1250, -1, -1)):
        d.line([(x, y + sy * 60), (x, y), (x + sx * 60, y)], fill=WHITE, width=6)
    if (t % 1) < .6: d.ellipse([706, 349, 736, 379], fill=RED)
    d.text((750, 364), "REC  INSIDE CAM", font=font(30), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    secs = int(t)
    d.text((90, 1215), f"12:00:{secs:02d} AM  CAM-02", font=font(32), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return img

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 2 <= i <= 9: lock(d, 290, 365, .85 + .04 * math.sin(t * 6))
    if i == 1 and lt > dur - .5:
        u = ease(seg(lt, dur - .5, dur)); lock(d, 540 + (290 - 540) * u, 1060 + (365 - 1060) * u, 1.8 - .95 * u)
    elif i == 1 and lt > .25:
        lock(d, 540, 1060, 1.8 * back(seg(lt, .25, .5)))
    if i == 10:
        u = ease(seg(lt, 0, dur)); lock(d, 290 + 250 * u, 365 + 80 * u, .85 + .5 * u)
    if i == 11:
        lock(d, 540, 445, 1.35, unlock=ease(seg(lt, 0, .35)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 20: z = 1.1 - .1 * ease(seg(lt, 0, .7))
    if i == 0: z = max(z, 1 + .02 * math.sin(lt * 3))
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in INSIDE: img = cam_overlay(img, t, lt, i)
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
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def beep(): return R.tone(1000, .09, .04) * .6
def beeps(): return np.concatenate([np.pad(R.tone(1760, .1, .05), (0, int(.05 * SR))) for _ in range(3)]) * .6
def hum(dur=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    x = (np.sin(2 * np.pi * 120 * tt) + .5 * np.sin(2 * np.pi * 240 * tt) + .2 * np.sin(2 * np.pi * 360 * tt)) * (1 + .15 * np.sin(2 * np.pi * 4 * tt))
    fade = np.minimum(1, np.minimum(tt / .05, (dur - tt) / .1))
    return x * fade * .35
def static(): return R.onepole(R.noise(.3, .2), .6) * 1.2
def ping(): return (R.tone(2637, .35, .12) + .4 * R.tone(3951, .35, .08)) * .5
def sizzle():
    n = int(1.0 * SR); x = np.random.default_rng(7).uniform(-1, 1, n)
    x = x - R.onepole(x, .3)
    return x * np.minimum(1, np.arange(n) / (.15 * SR)) * np.exp(-np.arange(n) / SR / .7) * .4
def bonk(): return R.sweep(420, 110, .25, .1) * .9 + np.pad(R.noise(.04, .01) * .3, (0, int(.25 * SR) - int(.04 * SR)))
def boing():
    n = int(.5 * SR); tt = np.arange(n) / SR; f = 300 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * .7
def sparkle():
    out = np.zeros(int(1.2 * SR))
    for k, f in enumerate([2093, 2637, 3136, 3520, 4186, 3136, 3951]):
        x = R.tone(f, .3, .1); at = int(k * .13 * SR); out[at:at + len(x)] += x[:len(out) - at] * .5
    return out
def unlock():
    click = R.tone(3200, .05, .01)
    return np.concatenate([click, np.zeros(int(.06 * SR)), click * .8]) * .8
def rattle():
    n = int(1.2 * SR); out = np.zeros(n)
    for k in range(int(1.2 / .09)):
        at = int(k * .09 * SR); x = R.onepole(R.noise(.03, .008), .5); out[at:at + len(x)] += x[:n - at] * .5
    return out
R.SFX.update({"jingle": jingle, "beep": beep, "beeps": beeps, "hum": lambda: hum(2.8), "humlong": lambda: hum(3.4), "static": static,
              "ping": ping, "sizzle": sizzle, "bonk": bonk, "boing": boing, "sparkle": sparkle, "unlock": unlock, "rattle": rattle})
R.GAIN.update({"jingle": .45, "beep": .3, "beeps": .4, "hum": .18, "humlong": .16, "static": .25, "ping": .22, "sizzle": .2,
               "bonk": .6, "boing": .45, "sparkle": .25, "unlock": .5, "rattle": .2})
R.EVENTS.clear()
R.EVENTS.update({0: [(0, "hum"), (0, "whoosh")], 1: [(0, "tick")], 2: [(0, "static")], 3: [(0, "tick"), (.3, "tick")],
                 4: [(.3, "thud"), (1.08, "beeps"), (1.15, "hum")], 5: [(0, "whoosh"), (.2, "humlong")], 6: [(.3, "sizzle")],
                 7: [(.25, "ping"), (.85, "ping"), (1.45, "ping")], 8: [], 9: [(0, "tick"), (.35, "tick"), (.7, "riser")],
                 10: [(0, "pop")], 11: [(.05, "unlock"), (.92, "ding"), (.95, "boom")], 12: [(0, "whoosh")] + [(.4 + k * .12, "tick") for k in range(12)],
                 13: [(0, "pop")], 14: [(0, "tick"), (.25, "tick")], 15: [(.02, "whoosh"), (.3, "bonk")], 16: [(.73, "bonk"), (.85, "boing")],
                 17: [(0, "sparkle")], 18: [(0, "whoosh"), (.1, "rattle")], 19: [(.1, "jingle")], 20: [(0, "whoosh"), (.2, "hum")]})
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
