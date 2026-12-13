"""Episode 11 - Inside Cam: Why doesn't one dead bulb kill your Christmas lights?  Built from ep08_photo_unlock.py.
Reuses rocco_engine (background, captions, camera, encoding, audio mixer) and replaces the scenes,
props and sound cues.  Run: python3 episodes/ep11_christmas_lights.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

COLS = [RED, GREEN, ACC, CYAN, PINK]
WIRE = (24, 64, 44); SOCK = (30, 84, 56); GLASS_OFF = (78, 82, 100)
COAT = (122, 92, 72); COPPER = (255, 150, 60)

# ---------------- props ----------------
def pface(d, cx, cy, s, mood="neutral", t=0., look=(0, 0)):
    """Scaled version of the channel's machine face (same style as R.face), plus a 'dead' X-eye mood."""
    ex = 95 * s; ey = cy - 10 * s; er = 36 * s
    blink = (t % 3.1) < .1 and mood in ("neutral", "happy")
    if mood == "dead":
        for sd in (-1, 1):
            x0 = cx + sd * ex
            line(d, [(x0 - 26 * s, ey - 26 * s), (x0 + 26 * s, ey + 26 * s)], (40, 44, 60), 11 * s)
            line(d, [(x0 - 26 * s, ey + 26 * s), (x0 + 26 * s, ey - 26 * s)], (40, 44, 60), 11 * s)
        arc(d, cx, cy + 80 * s, 40 * s, 200, 340, (40, 44, 60), 9 * s)
        return
    if mood == "closed" or blink:
        for sd in (-1, 1): line(d, [(cx + sd * ex - 34 * s, ey + 6 * s), (cx + sd * ex + 34 * s, ey + 6 * s)], DARK, 10 * s)
    elif mood == "happy":
        for sd in (-1, 1): arc(d, cx + sd * ex, ey + 18 * s, 32 * s, 200, 340, DARK, 11 * s)
    else:
        for sd in (-1, 1):
            r = er * (1.25 if mood == "shock" else 1)
            circ(d, cx + sd * ex, ey, r, fill=WHITE, outline=DARK, w=4 * s)
            circ(d, cx + sd * ex + look[0] * 12 * s, ey + look[1] * 10 * s, r * .45, fill=DARK)
            if mood == "suspicious": rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * .15, 6 * s, fill=(60, 30, 20))
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=DARK)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], DARK, 9 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], DARK, 9 * s)

def bulb(d, x, y, s, col, on=1., mood=None, t=0., look=(0, 0), spark=0.):
    """Mini light hanging from its socket; (x, y) = top of the socket on the wire."""
    by = y + 34 * s + 40 * s   # body centre
    if on > .02:
        tw = 1 + .06 * math.sin(t * 5 + x * .02)
        circ(d, x, by + 6 * s, 64 * s * tw, fill=mix(BG_TOP, col, .22 * on))
        circ(d, x, by + 6 * s, 44 * s * tw, fill=mix(BG_TOP, col, .42 * on))
    body = mix(GLASS_OFF, col, on)
    d.ellipse([P(x - 22 * s), P(by - 40 * s), P(x + 22 * s), P(by + 40 * s)], fill=body)
    d.polygon([(P(x - 12 * s), P(by + 30 * s)), (P(x), P(by + 56 * s)), (P(x + 12 * s), P(by + 30 * s))], fill=body)
    d.ellipse([P(x - 13 * s), P(by - 30 * s), P(x - 5 * s), P(by + 6 * s)], fill=mix(body, WHITE, .55))
    rrect(d, x - 14 * s, y, x + 14 * s, y + 36 * s, 5 * s, fill=SOCK, outline=(16, 40, 28), w=2 * s)
    if mood: pface(d, x, by + 2 * s, s * .16, mood, t, look)
    if spark > 0:
        random.seed(int(t * 24))
        sx, sy = x, by - 22 * s
        for k in range(7):
            a = random.uniform(0, 2 * math.pi); r = random.uniform(10, 34) * s * spark
            line(d, [(sx, sy), (sx + r * math.cos(a), sy + r * math.sin(a))], WHITE if k % 2 else ACC, 3 * s)
        circ(d, sx, sy, 7 * s * spark, fill=WHITE)

def wire_pt(u, xa, ya, xb, yb, sag):
    return xa + (xb - xa) * u, ya + (yb - ya) * u + sag * 4 * u * (1 - u)

def lights(d, t, ya=430, sag=120, s=1.3, n=9, on=None, bob=0., skip=None, hero=None):
    """Drooping string across the frame. on: per-bulb brightness (list or float). skip: index left for the hero."""
    pts = [wire_pt(u / 40, -60, ya, W + 60, ya, sag) for u in range(41)]
    line(d, pts, WIRE, 8)
    pos = []
    for k in range(n):
        u = (k + .5) / n; x, y = wire_pt(u, -60, ya, W + 60, ya, sag)
        pos.append((x, y))
        if k == skip: continue
        o = on[k] if isinstance(on, (list, tuple)) else (1. if on is None else on)
        yy = y + bob * 10 * math.sin(t * 9 + k * 1.3)
        bulb(d, x, yy, s, COLS[k % 5], o, None, t)
    return pos

def badge(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 200 * sc, cy - 44 * sc, cx + 200 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 148 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "SECRET WIRE", cx + 28 * sc, cy, 36 * sc, WHITE)

# ---- x-ray bulb (pointing up, base at the bottom) ----
XC, XB = 540, 1110          # centre x, base top y
PL, PR, PT, SH = 450, 630, 560, 860   # post x left/right, post top y, shunt y
def xray_glass(d, lit=0., col=ACC):
    if lit > 0: circ(d, XC, 700, 330, fill=mix(BG_TOP, col, .18 * lit))
    d.ellipse([P(XC - 230), P(380), P(XC + 230), P(1000)], outline=CYAN, width=P(6))
    d.polygon([(P(XC - 150), P(940)), (P(XC + 150), P(940)), (P(XC + 110), P(XB)), (P(XC - 110), P(XB))], outline=CYAN, fill=None)
    line(d, [(XC - 150, 940), (XC - 110, XB)], CYAN, 6); line(d, [(XC + 150, 940), (XC + 110, XB)], CYAN, 6)
    rrect(d, XC - 120, XB, XC + 120, XB + 120, 14, fill=SOCK, outline=(16, 40, 28), w=4)
    for k in range(3): line(d, [(XC - 110, XB + 30 + k * 30), (XC + 110, XB + 30 + k * 30)], (16, 40, 28), 4)

def posts(d):
    for x in (PL, PR): line(d, [(x, XB + 60), (x, PT)], (200, 206, 220), 12)

def filament(d, broken=0., glow=1.):
    col = mix((90, 70, 50), (255, 230, 120), glow)
    pts = [(PL + (PR - PL) * k / 16, PT - 10 + (18 if k % 2 else -18)) for k in range(17)]
    if broken <= 0:
        if glow > .1: line(d, pts, mix(BG_TOP, ACC, .5 * glow), 22)
        line(d, pts, col, 8)
    else:
        g = 26 * broken
        line(d, [p for p in pts if p[0] < XC - g / 2] + [(XC - g / 2, PT - 10 - 20 * broken)], col, 8)
        line(d, [(XC + g / 2, PT - 10 + 24 * broken)] + [p for p in pts if p[0] > XC + g / 2], col, 8)

def shunt(d, burn=0., t=0., hi=0.):
    """Coated wire wrapped between the posts. burn 0 = dull coating, 1 = bare copper carrying current."""
    col = mix(COAT, COPPER, burn)
    pts = [(PL + (PR - PL) * k / 60, SH + 22 * math.sin(k * .9)) for k in range(61)]
    if hi > 0: line(d, pts, mix(BG_TOP, CYAN, .7 * hi), 34)
    if burn > .5: line(d, pts, mix(BG_TOP, COPPER, .5), 30)
    line(d, pts, (60, 40, 30), 18)
    line(d, pts, col, 12)

def dots(d, path, t, speed=.5, n=10, col=ACC, r=11, stop=None):
    """Current dots along a polyline; stop = fraction where they pile up (a gap)."""
    L = [0.]
    for a, b in zip(path, path[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    for k in range(n):
        u = (t * speed + k / n) % 1
        if stop is not None: u = min(u, stop - .012 * (k % 4))
        dist = u * L[-1]
        j = max(0, min(len(path) - 2, next((i for i in range(len(L) - 1) if L[i + 1] >= dist), len(L) - 2)))
        f = (dist - L[j]) / max(1e-6, L[j + 1] - L[j])
        x = path[j][0] + (path[j + 1][0] - path[j][0]) * f; y = path[j][1] + (path[j + 1][1] - path[j][1]) * f
        circ(d, x, y, r, fill=col)

FIL_PATH = [(PL, XB + 60), (PL, PT), (PR, PT), (PR, XB + 60)]
SH_PATH = [(PL, XB + 60), (PL, SH), (PR, SH), (PR, XB + 60)]

def perim(u, x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0; L = 2 * (w + h); d_ = (u % 1) * L
    if d_ < w: return x0 + d_, y0
    d_ -= w
    if d_ < h: return x1, y0 + d_
    d_ -= h
    if d_ < w: return x1 - d_, y1
    return x0, y1 - (d_ - w)

LX0, LY0, LX1, LY1 = 170, 500, 910, 1120
def loop_diagram(d, t, lt, on=1., pop=1., cut=None, flow=True):
    line(d, [(LX0, LY0), (LX1, LY0), (LX1, LY1), (LX0, LY1), (LX0, LY0)], WIRE if (min(on) if isinstance(on, (list, tuple)) else on) < .5 else (40, 110, 70), 10)
    # plug at bottom centre
    rrect(d, 500, LY1 + 10, 580, LY1 + 90, 12, fill=(200, 206, 220))
    for x in (522, 558): line(d, [(x, LY1 + 90), (x, LY1 + 130)], (200, 206, 220), 10)
    for k in range(50):
        if k / 50 > pop * 1.02: break
        x, y = perim((k + .5) / 50, LX0, LY0, LX1, LY1)
        tw = 1 + .15 * math.sin(t * 6 + k)
        o = on if not isinstance(on, (list, tuple)) else on[k]
        col = COLS[k % 5]
        if o > .05: circ(d, x, y, 22 * tw, fill=mix(BG_TOP, col, .4 * o))
        circ(d, x, y, 12, fill=mix(GLASS_OFF, col, o))
    if flow:
        for k in range(18):
            u = (t * .12 + k / 18) % 1
            x, y = perim(u, LX0, LY0, LX1, LY1); circ(d, x, y, 7, fill=WHITE)
    if cut is not None:
        cx_, cy_ = LX1, 760
        rrect(d, cx_ - 30, cy_ - 40 * cut, cx_ + 30, cy_ + 40 * cut, 6, fill=BG_TOP)
        if cut > .5: xmark(d, cx_, cy_, 50 * back(min(1, (cut - .5) * 2)))

# ---------------- scenes ----------------
HEAD = ["ONE BULB JUST DIED", "BURNED OUT", "THE REST?", "STILL GLOWING", "INSIDE CAM", "50 BULBS, 1 PATH",
        "BREAK IT ANYWHERE", "SO WHY STILL ON?", "THE SECRET WIRE", "HIDDEN AROUND THE POSTS", "FILAMENT DIES",
        "ZAP.", "BRIDGE BUILT", "PULL A BULB OUT?", "NO BRIDGE", "DARK.", "TOMORROW: SNOWY PITCH",
        "CASE CRACKED", "NOW...", "WHICH BULB IS NEXT?"]
INSIDE = set(range(4, 16))
HX, HY, HS = 540, 552, 3.9      # hero bulb: socket top on the wire, scale
RX, RY = 870, 1130

def hero_pose(d, t, on=1., mood="shock", spark=0., look=(0, 0), others=1., bob=0., rmood="neutral", rx=RX):
    lights(d, t, on=others, skip=4, bob=bob)
    bulb(d, HX, HY, HS, ACC, on, mood, t, look, spark)
    raccoon(d, rx, RY, .72, rmood, t, glass=True)

def scene(i, d, lt, dur, t):
    if i == 0:
        # frame 0: hero mid-pop (spark), flickers, then dies at the end of the question
        fl = 1. if lt < 2.55 else (.2 if int(lt * 14) % 2 else .9)
        if lt > 3.0: fl = max(0., 1 - (lt - 3.0) / .3)
        sp = max(.0, 1 - lt / .6) + (.8 if 2.55 < lt < 3.0 and int(lt * 20) % 2 else 0)
        global HX
        HX = 540 + 26 * math.sin(lt * 3.2) * min(1, lt / .4)
        hero_pose(d, t, fl, "shock" if lt < .9 or lt > 2.5 else "suspicious", sp, (math.sin(lt * 3), 0), bob=1.,
                  rmood="shock" if lt > 2.6 else "neutral")
        HX = 540
        if 1.1 < lt < 2.5: label(d, "!", RX - 10, RY - 240 - 10 * math.sin(lt * 9), 110 * back(seg(lt, 1.1, 1.35)), ACC, 7)
        if lt > 1.8:
            for k in range(3):
                a_ = (lt * 1.4 + k / 3) % 1
                circ(d, 540, 860, 150 + 160 * a_, outline=mix(BG_TOP, ACC, 1 - a_), w=6)
    elif i == 1:
        hero_pose(d, t, 0., "dead", 0., rmood="sad")
        for k in range(4):  # smoke puffs rising from the dead bulb
            a = (lt * .9 + k * .25) % 1
            circ(d, HX + 40 * math.sin(k * 2 + lt * 3), HY + 120 - 220 * a, 26 * (1 - a) + 10, fill=mix(BG_TOP, (150, 150, 170), .6 * (1 - a)))
        stamp(d, "BURNED OUT", 540, 1120, 70, MUTED, back(seg(lt, .25, .5)))
    elif i == 2:
        hero_pose(d, t, 0., "dead", rmood="neutral", bob=.0)
        for k, (x, y) in enumerate(lights(d, t, skip=4) if False else []): pass
        for k in range(9):
            if k == 4: continue
            u = (k + .5) / 9; x, y = wire_pt(u, -60, 430, W + 60, 430, 120)
            label(d, "?", x, y + 210, 70 * back(seg(lt, .04 * k, .04 * k + .25)), WHITE, 6)
    elif i == 3:
        hero_pose(d, t, 0., "dead", others=1., bob=1., rmood="happy")
        for k in range(9):
            if k == 4: continue
            u = (k + .5) / 9; x, y = wire_pt(u, -60, 430, W + 60, 430, 120)
            check(d, x, y + 220, 30 * back(seg(lt, .05 * k, .05 * k + .25)))
        label(d, "STILL GLOWING.", 540, 1110, 84 * back(seg(lt, .1, .35)), GREEN, 7)
    elif i == 4:
        lights(d, t, ya=520, sag=90, skip=4)
        bulb(d, 540, 625, 2.6, ACC, 0., "dead", t)
        # Rocco walks in with his magnifying glass
        x = 1150 + (RX - 1150) * ease(seg(lt, .2, 1.0))
        raccoon(d, x, RY - 20 + 8 * abs(math.sin(lt * 9)) * (lt < 1.0), .8, "suspicious" if False else "neutral", t, glass=True)
        if lt > 1.6:
            for k in range(3):
                a = (lt * 1.5 + k / 3) % 1
                circ(d, 540, 760, 60 + 140 * a, outline=mix(BG_TOP, CYAN, 1 - a), w=5)
    elif i == 5:
        pop = ease(seg(lt, 0, 1.2))
        loop_diagram(d, t, lt, on=1., pop=pop)
        n = min(50, int(50 * pop + .5))
        label(d, f"{n}", 540, 760, 170 * (1 + .1 * math.sin(lt * 20) * (pop < 1)), ACC, 8)
        label(d, "BULBS", 540, 880, 60, WHITE, 5)
        if lt > 1.3: stamp(d, "1 PATH", 540, 1010, 70, CYAN, back(seg(lt, 1.3, 1.55)))
    elif i == 6:
        cut = ease(seg(lt, .15, .35))
        wave = [1 - ease(seg(lt, .35 + .006 * abs(k - 18), .45 + .006 * abs(k - 18))) for k in range(50)]
        loop_diagram(d, t, lt, on=wave, cut=cut, flow=lt < .35)
        if lt > .3:
            random.seed(int(t * 20))
            for k in range(6):
                a = random.uniform(0, 6.28); line(d, [(LX1, 760), (LX1 + 60 * math.cos(a), 760 + 60 * math.sin(a))], ACC, 4) if lt < .7 else None
        if lt > .9: stamp(d, "ALL DARK", 540, 800, 80, RED, back(seg(lt, .9, 1.15)))
        if lt > 1.5: raccoon(d, 540, 1010 + 30 * (1 - back(seg(lt, 1.5, 1.8))), .6, "shock", t)
    elif i == 7:
        z = 1 + .05 * ease(seg(lt, 0, dur))
        lights(d, t, ya=500, sag=110, skip=4, bob=.6)
        bulb(d, 540, 610, 2.6 * z, ACC, 0., "dead", t)
        raccoon(d, RX, RY - 10, .8, "shock", t, glass=True)
        for k in range(3):
            label(d, "?", 160 + k * 70, 1000 - 40 * k + 14 * math.sin(lt * 8 + k), 90 * back(seg(lt, .1 + .12 * k, .4 + .12 * k)), ACC, 6)
        if lt > 1.2:  # sound-only beat: magnifier sweep over the dead bulb
            a = seg(lt, 1.2, dur)
            circ(d, 380 + 320 * a, 800, 90, outline=WHITE, w=10)
            line(d, [(380 + 320 * a + 62, 862), (380 + 320 * a + 120, 920)], (140, 90, 50), 16)
    elif i in (8, 9, 10, 11, 12):
        lit = 1. if i in (8, 9) else (1 - ease(seg(lt, .25, .45)) if i == 10 else (ease(seg(lt, 0, .3)) if i == 12 else 0.))
        xray_glass(d, lit)
        posts(d)
        if i in (8, 9):
            filament(d, 0., 1.)
            shunt(d, 0., t, hi=(.5 + .5 * math.sin(lt * 10)) if i == 9 and lt > .9 else 0)
            dots(d, FIL_PATH, t, .45, 12)
            if i == 9:
                s = back(seg(lt, .9, 1.2))
                if s > .05:
                    rrect(d, 700, 1000 - 46 * s, 1010, 1000 + 46 * s, 22, fill=(40, 20, 12), outline=COPPER, w=5)
                    label(d, "COATED WIRE", 855, 1000, 38 * s, WHITE)
                    line(d, [(700, 970), (640, SH + 20)], COPPER, 6); arrowhead(d, 640, SH + 20, math.atan2(SH + 20 - 970, 640 - 700), 26, COPPER)
                if lt > 1.8:
                    s2 = back(seg(lt, 1.8, 2.05))
                    rrect(d, 70, 1000 - 46 * s2, 380, 1000 + 46 * s2, 22, fill=(40, 10, 20), outline=RED, w=5)
                    label(d, "BLOCKS POWER", 225, 1000, 36 * s2, WHITE)
        if i == 10:
            br = ease(seg(lt, .25, .4))
            filament(d, max(.01, br), 1 - br)
            if .2 < lt < .6:
                random.seed(int(t * 30))
                for k in range(8):
                    a = random.uniform(0, 6.28); line(d, [(XC, PT - 10), (XC + 50 * math.cos(a), PT - 10 + 50 * math.sin(a))], WHITE, 4)
            burn = ease(seg(lt, 1.6, 2.4))
            shunt(d, burn * .6, t)
            dots(d, FIL_PATH, t, .45, 12, stop=.47 if lt > .4 else None) if lt < 1.0 else None
            # voltage meter climbs
            v = ease(seg(lt, .5, 1.6))
            rrect(d, 880, 560, 960, 1000, 16, fill=DARK, outline=PANEL2, w=4)
            rrect(d, 890, 990 - 420 * v, 950, 990, 10, fill=mix(ACC, RED, v))
            label(d, "VOLTS", 920, 1040, 34, WHITE, 4)
            if lt > 1.6:  # sizzle on the coating
                random.seed(int(t * 25))
                for k in range(10):
                    x = random.uniform(PL, PR); circ(d, x, SH + random.uniform(-30, 30), random.uniform(4, 10), fill=random.choice([ACC, WHITE, COPPER]))
        if i == 11:
            filament(d, 1., 0.)
            shunt(d, 1., t)
            pts = [(PL, SH)] + [(PL + (PR - PL) * k / 6, SH + (-50 if k % 2 else 50)) for k in range(1, 6)] + [(PR, SH)]
            line(d, pts, WHITE, 14); line(d, pts, CYAN, 6)
            label(d, "ZAP.", 870, 640, 120 * back(seg(lt, 0, .2)), CYAN, 8)
        if i == 12:
            filament(d, 1., 0.)
            shunt(d, 1., t)
            dots(d, SH_PATH, t, .5, 12, GREEN)
            s = back(seg(lt, .05, .3))
            stamp(d, "BRIDGE BUILT", 540, 470, 60, GREEN, s)
            if lt > .7:
                for k in range(5):  # the little string relights underneath (sound-only beat)
                    x = 160 + k * 190; o = ease(seg(lt, .72 + k * .07, .82 + k * .07))
                    circ(d, x, 1200, 34 * o + 2, fill=mix(BG_TOP, COLS[k], .4 * o)); circ(d, x, 1200, 16, fill=mix(GLASS_OFF, COLS[k], o))
                line(d, [(60, 1200), (1020, 1200)], WIRE, 6)
    elif i == 13:
        # the bulb is pulled out of its socket
        u = ease(seg(lt, .1, .55))
        rrect(d, XC - 120, XB, XC + 120, XB + 120, 14, fill=SOCK, outline=(16, 40, 28), w=4)
        circ(d, XC - 50, XB + 20, 14, fill=(200, 206, 220)); circ(d, XC + 50, XB + 20, 14, fill=(200, 206, 220))
        dy = -230 * u
        d.ellipse([P(XC - 160), P(560 + dy), P(XC + 160), P(990 + dy)], outline=CYAN, width=P(6))
        rrect(d, XC - 90, 990 + dy, XC + 90, 1080 + dy, 12, fill=mix(SOCK, CYAN, .3))
        if 0 < u < 1: speedlines(d, XC, 800 + dy, 200, -math.pi / 2, WHITE, 4, 160)
        raccoon(d, 220, RY - 10, .75, "shock" if lt > .4 else "suspicious", t, glass=True)
        if lt > .55: label(d, "POP!", 860, 700, 90 * back(seg(lt, .55, .8)), ACC, 7)
    elif i == 14:
        rrect(d, 240, 640, 840, 1050, 40, fill=SOCK, outline=(16, 40, 28), w=6)
        rrect(d, 330, 700, 750, 990, 30, fill=DARK)
        line(d, [(80, 845), (380, 845)], (200, 206, 220), 14); line(d, [(700, 845), (1000, 845)], (200, 206, 220), 14)
        circ(d, 390, 845, 24, fill=(200, 206, 220)); circ(d, 690, 845, 24, fill=(200, 206, 220))
        dots(d, [(80, 845), (390, 845), (690, 845)], t, .6, 10, ACC, 12, stop=.43)
        xmark(d, 540, 845, 70 * back(seg(lt, .05, .3)))
        label(d, "GAP", 540, 960, 54 * back(seg(lt, .3, .55)), RED, 5)
    elif i == 15:
        sweep_ = [1 - ease(seg(lt, k * .04, k * .04 + .12)) for k in range(9)]
        lights(d, t, ya=520, sag=90, on=sweep_)
        raccoon(d, 540, 1120, .85, "shock" if lt < .6 else "closed" if (lt % .5) < .08 else "neutral", t, glass=True)
        label(d, "DARK.", 540, 760, 140 * back(seg(lt, .1, .3)), (130, 136, 160), 8)
    elif i == 16:
        # tease: snowy goal
        d.polygon([(P(0), P(1080)), (P(W), P(1040)), (P(W), P(1250)), (P(0), P(1250))], fill=(232, 238, 250))
        line(d, [(220, 1060), (220, 720), (860, 720), (860, 1046)], WHITE, 18)
        for k in range(1, 8): line(d, [(220 + k * 80, 726), (220 + k * 80 - 30 * (k < 4) + 30 * (k > 4), 1050)], (190, 200, 220), 3)
        for k in range(1, 5): line(d, [(226, 720 + k * 70), (854, 720 + k * 70)], (190, 200, 220), 3)
        bx = 540 + 200 * math.sin(lt * 2); circ(d, bx, 1010, 40, fill=WHITE, outline=DARK, w=4)
        circ(d, bx, 1010, 12, fill=DARK)
        random.seed(5)
        for k in range(40):
            x = (random.uniform(0, W) + 30 * math.sin(lt * 2 + k)) % W; y = (random.uniform(0, H) + lt * random.uniform(80, 160)) % 1300 + 300
            circ(d, x, y, random.uniform(4, 9), fill=WHITE)
        raccoon(d, 880, 1110, .6, "happy", t)
        label(d, "?", 540, 600, 110 * back(seg(lt, .4, .7)) * (1 + .06 * math.sin(lt * 10)), ACC, 7)
    elif i == 17:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        lights(d, t, ya=430, sag=120, bob=1.)
        raccoon(d, 540, 860, 1.25, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1150, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 18:
        # a fresh hero bulb clicks in and lights up
        on = ease(seg(lt, .1, .3))
        hero_pose(d, t, on, "happy" if on > .5 else "closed", rmood="happy")
    elif i == 19:
        # loop: hero gets suspicious, then the spark of frame 0 starts again
        sp = ease(seg(lt, dur - .35, dur))
        hero_pose(d, t, 1., "suspicious" if lt < dur - .35 else "shock", sp, (math.sin(lt * 4), 0))

FLASH = {6, 11, 15, 17}
PUNCH = {0: .06, 1: .08, 2: .05, 3: .08, 4: .1, 5: .06, 6: .1, 7: .05, 8: .08, 9: .05, 10: .05, 11: .12, 12: .1,
         13: .06, 14: .08, 15: .1, 16: .08, 17: .1, 18: .05, 19: .03}
SHAKE = [(0, 2.95, .35), (6, .3, .35), (11, 0, .45), (13, .5, .3)]

BX, BY = 270, 365

# ---- Inside Cam overlay (static scanlines + grain, clearly a cartoon security cam) ----
_ov = None
def cam_overlay(img, t, lt, i, dark=0.):
    global _ov
    if _ov is None:
        rng = np.random.default_rng(4)
        mult = np.ones((H, 1, 1), np.float32); mult[(np.arange(H) % 6) < 2] = .86
        grain = rng.normal(0, 5, (H, W, 1)).astype(np.float32)
        _ov = (mult, grain)
    mult, grain = _ov
    a = np.asarray(img).astype(np.float32) * mult * (1 - .35 * dark) + grain
    band = int((t * 260) % (H + 200)) - 100
    b0, b1 = max(0, band), min(H, band + 60)
    if b1 > b0: a[b0:b1] *= 1.07
    if i == 4 and lt < .15:  # static burst as the cam switches on
        a = a * .4 + np.random.default_rng(int(lt * 100)).uniform(0, 160, (H, W, 1)).astype(np.float32)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for (x, y, sx, sy) in ((60, 330, 1, 1), (1020, 330, -1, 1), (60, 1250, 1, -1), (1020, 1250, -1, -1)):
        d.line([(x, y + sy * 60), (x, y), (x + sx * 60, y)], fill=WHITE, width=6)
    if (t % 1) < .6: d.ellipse([706, 349, 736, 379], fill=RED)
    d.text((750, 364), "REC  INSIDE CAM", font=R.font(30), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    secs = int(t)
    d.text((90, 1215), f"12-23  11:59:{secs:02d} PM  CAM-03", font=R.font(32), fill=WHITE, anchor="lm", stroke_width=3, stroke_fill=(0, 0, 0))
    return img

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = "WHY DOESN'T ONE DEAD BULB", "KILL THE LIGHTS?"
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

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 5 <= i <= 7: badge(d, BX, BY, .85 + .04 * math.sin(t * 6))
    if i == 4 and lt > .9:
        s = back(seg(lt, .9, 1.2)); u = ease(seg(lt, dur - .5, dur))
        badge(d, 540 + (BX - 540) * u, 1050 + (BY - 1050) * u, (1.6 * s) * (1 - u) + .85 * u)
    if i == 8:
        u = ease(seg(lt, 0, .45))
        badge(d, BX + (540 - BX) * u, BY + (450 - BY) * u, .85 + .5 * u, unlock=ease(seg(lt, .45, .7)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 0: z = max(z, 1 + .02 * math.sin(lt * 3))
    if i == 7 and lt > 1.2: z += .04 * math.exp(-(lt - 1.2) * 9)
    if i == 9: z += .07 * ease(seg(lt, 0, dur)) + .06 * math.exp(-max(0, lt - .9) * 9) * (lt > .9) + .05 * math.exp(-max(0, lt - 1.8) * 9) * (lt > 1.8)
    if i == 5 and lt > 1.3: z += .06 * math.exp(-(lt - 1.3) * 9)
    if i == 10 and lt > .25: z += .06 * math.exp(-(lt - .25) * 9)
    if i == 10 and lt > 1.6: z += .03 * abs(math.sin(lt * 30)) * .5
    if i == 4 and lt > .9: z += .05 * math.exp(-(lt - .9) * 9)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in INSIDE: img = cam_overlay(img, t, lt, i, dark=ease(seg(lt, 0, .3)) if i == 15 else 0.)
    if i in FLASH and lt < .1:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255) if i != 15 else (0, 0, 0)), .5 * (1 - lt / .1))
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
def spark():
    out = np.zeros(int(.35 * SR)); rng = np.random.default_rng(7)
    for k in range(9):
        at = int(rng.uniform(0, .28) * SR); x = R.onepole(R.noise(.025, .006), .8) * rng.uniform(.4, 1)
        out[at:at + len(x)] += x
    return out
def snap():
    out = R.onepole(R.noise(.04, .01), .7) * .8
    c = R.tone(3200, .03, .008); out[:len(c)] += c
    return out
def powerdown():
    return R.sweep(420, 40, .5, .3) * .8
def static():
    return R.onepole(np.random.default_rng(2).uniform(-1, 1, int(.2 * SR)), .6) * R.env(int(.2 * SR), .002, .12)
def hum():
    n = int(.9 * SR); tt = np.arange(n) / SR
    return (np.sign(np.sin(2 * np.pi * 120 * tt)) * .3 + np.sin(2 * np.pi * 240 * tt) * .3) * np.minimum(1, tt / .1) * np.minimum(1, (.9 - tt) / .3)
def click():
    return R.tone(1800, .03, .01) * .8
def chime():
    return (R.tone(1319, .6, .25) + .6 * R.tone(1976, .6, .2)) * .5
R.SFX.update({"jingle": jingle, "spark": spark, "snap": snap, "powerdown": powerdown, "static": static, "hum": hum,
              "click": click, "chime": chime})
R.GAIN.update({"jingle": .45, "spark": .3, "snap": .45, "powerdown": .5, "static": .3, "hum": .12, "click": .35, "chime": .3,
               "tick": .2, "zap": .22})
R.EVENTS.clear()
R.EVENTS.update({0: [(0, "spark"), (3.29, "snap")], 1: [(0, "pop")], 2: [(0, "whoosh")], 3: [(0, "pop"), (.25, "pop")],
                 4: [(0, "static"), (.9, "pop")], 5: [(0, "whoosh")] + [(k * .1, "tick") for k in range(12)] + [(1.3, "pop")],
                 6: [(.2, "snap"), (.35, "powerdown"), (.9, "thud")], 7: [(0, "pop")] + [(1.25 + k * .09, "tick") for k in range(5)],
                 8: [(0, "whoosh"), (.5, "click")], 9: [(0, "pop"), (1.0, "hum")], 10: [(.25, "snap"), (1.0, "riser")],
                 11: [(0, "zap"), (0, "thud")], 12: [(0, "pop"), (.78, "chime")], 13: [(.1, "whoosh"), (.5, "pop")],
                 14: [(0, "thud")], 15: [(0, "powerdown"), (.6, "click")], 16: [(0, "whoosh"), (.4, "pop")],
                 17: [(.1, "jingle")], 18: [(.08, "click")], 19: [(0, "whoosh")]})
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
    with Pool(1) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    R.mux_final_v2()
    print("done")
