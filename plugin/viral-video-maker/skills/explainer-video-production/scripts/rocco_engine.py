"""Rocco engine: shared look, mascots, captions, camera, encoding and sound for every episode.
Import it from an episode script (see episode_example_claw.py); run directly only for the old vending-machine episode.
Retention-cut renderer: character machine, punch zooms, shake, flashes,
pop captions, open-loop badge, synthesized SFX + beat. 1080x1920 @30."""
import json, math, os, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
BASE = sys.argv[1]
TIM = json.load(open(f"{BASE}/narration.timings.json"))
SENTS = TIM["sentences"]; N = len(SENTS)
TOTAL = TIM["duration"] + 0.45
FONT = next((f for f in ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"] if os.path.exists(f)), None)
_fc = {}
def font(sz):
    sz = max(2, int(sz))
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]

BG_TOP = (36, 18, 72); BG_BOT = (8, 22, 44)
PANEL = (34, 46, 78); PANEL2 = (58, 76, 120); DARK = (9, 14, 28)
ACC = (255, 204, 51); CYAN = (64, 214, 255); RED = (255, 72, 88); GREEN = (52, 230, 140)
PINK = (255, 92, 170); WHITE = (248, 249, 252); MUTED = (160, 172, 205)
GOLD = ((240, 190, 60), (170, 120, 20)); SILVER = ((214, 220, 230), (120, 130, 148))
COPPER = ((222, 120, 64), (140, 68, 30)); NICKEL = ((178, 188, 200), (104, 114, 128))
BRASS = ((230, 204, 100), (150, 126, 46))

def P(v): return int(round(v * S))
def ease(x): x = max(0., min(1., x)); return x * x * (3 - 2 * x)
def back(x):
    x = max(0., min(1., x)); c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(a, b, t): t = max(0., min(1., t)); return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def seg(lt, a, b): return max(0., min(1., (lt - a) / max(1e-6, b - a)))

# ---------- primitives ----------
def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, w=0):
    d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], P(r), fill=fill, outline=outline, width=P(w) if w else 0)
def circ(d, cx, cy, r, fill=None, outline=None, w=0):
    if r <= 0: return
    d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=fill, outline=outline, width=P(w) if w else 0)
def line(d, pts, col, w): d.line([(P(x), P(y)) for x, y in pts], fill=col, width=max(1, P(w)), joint="curve")
def label(d, txt, cx, cy, sz, col=WHITE, stroke=0, sc=(0, 0, 0), anchor="mm"):
    if sz < 2: return
    d.text((P(cx), P(cy)), txt, font=font(sz * S), fill=col, anchor=anchor, stroke_width=P(stroke), stroke_fill=sc)
def arrowhead(d, x, y, ang, sz, col):
    pts = [(x + sz * math.cos(ang), y + sz * math.sin(ang)), (x + sz * math.cos(ang + 2.5), y + sz * math.sin(ang + 2.5)),
           (x + sz * math.cos(ang - 2.5), y + sz * math.sin(ang - 2.5))]
    d.polygon([(P(a), P(b)) for a, b in pts], fill=col)
def arc(d, cx, cy, r, a0, a1, col, w):
    d.arc([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], a0, a1, fill=col, width=P(w))

def coin(d, cx, cy, r, metal, txt=None, sx=1.0, glow=None):
    if r <= 1: return
    face, rim = metal; rx = max(4, r * abs(sx))
    if glow: d.ellipse([P(cx - rx - 18), P(cy - r - 18), P(cx + rx + 18), P(cy + r + 18)], fill=glow)
    d.ellipse([P(cx - rx), P(cy - r), P(cx + rx), P(cy + r)], fill=rim)
    ir, irx = r * .86, max(2, rx * .86)
    d.ellipse([P(cx - irx), P(cy - ir), P(cx + irx), P(cy + ir)], fill=face)
    d.ellipse([P(cx - irx * .8), P(cy - ir * .8), P(cx + irx * .8), P(cy + ir * .8)], outline=mix(face, rim, .45), width=P(max(2, r * .035)))
    # shine
    if abs(sx) > .5: arc(d, cx, cy, ir * .62, 200, 250, mix(face, WHITE, .7), max(3, r * .06))
    if txt and abs(sx) > .35: label(d, txt, cx, cy, r * .55, mix(rim, (60, 40, 10), .3))

def speedlines(d, cx, cy, r, ang, col=WHITE, n=4, ln=140):
    for k in range(n):
        off = (k - (n - 1) / 2) * r * .5
        x0 = cx - math.cos(ang) * (r + 20) - math.sin(ang) * off; y0 = cy - math.sin(ang) * (r + 20) + math.cos(ang) * off
        line(d, [(x0, y0), (x0 - math.cos(ang) * ln, y0 - math.sin(ang) * ln)], col, 8)

def swirls(d, cx, cy, r, t, speed=1.0, col=CYAN, n=3):
    for k in range(n):
        rr = r * (0.3 + 0.2 * k); a0 = (t * 220 * speed * (1 + k * .25) + k * 70) % 360
        arc(d, cx, cy, rr, a0, a0 + 250, col, max(4, r * .05))
        ang = math.radians(a0 + 250)
        arrowhead(d, cx + rr * math.cos(ang), cy + rr * math.sin(ang), ang + math.pi / 2, max(10, r * .1), col)

def burst(d, cx, cy, r, col, n=12, t=0.):
    for k in range(n):
        a = k * 2 * math.pi / n + t
        line(d, [(cx + r * .7 * math.cos(a), cy + r * .7 * math.sin(a)), (cx + r * math.cos(a), cy + r * math.sin(a))], col, 10)

def face(d, cx, cy, mood, look=(0, 0), t=0.):
    ex = 95; ey = cy - 10; er = 36
    blink = (t % 3.1) < .1 and mood in ("neutral", "happy")
    if mood == "closed" or blink:
        for s in (-1, 1): line(d, [(cx + s * ex - 34, ey + 6), (cx + s * ex + 34, ey + 6)], CYAN, 10)
    elif mood == "happy":
        for s in (-1, 1): arc(d, cx + s * ex, ey + 18, 32, 200, 340, GREEN, 11)
    else:
        for s in (-1, 1):
            r = er * (1.25 if mood == "shock" else 1)
            circ(d, cx + s * ex, ey, r, fill=WHITE)
            circ(d, cx + s * ex + look[0] * 12, ey + look[1] * 10, r * .45, fill=DARK)
            if mood == "suspicious": rrect(d, cx + s * ex - r - 4, ey - r - 6, cx + s * ex + r + 4, ey - r * .15, 6, fill=PANEL)
            if mood == "angry":
                line(d, [(cx + s * ex - s * 46, ey - 54), (cx + s * ex + s * 34, ey - 30)], RED, 12)
    my = cy + 52
    col = {"happy": GREEN, "angry": RED}.get(mood, CYAN)
    if mood == "happy": d.chord([P(cx - 60), P(my - 40), P(cx + 60), P(my + 30)], 0, 180, fill=GREEN)
    elif mood == "angry": arc(d, cx, my + 28, 46, 200, 340, RED, 10)
    elif mood == "shock": circ(d, cx, my, 22, fill=DARK, outline=CYAN, w=6)
    elif mood == "suspicious": line(d, [(cx - 40, my + 4), (cx + 40, my - 6)], col, 9)
    else: line(d, [(cx - 36, my), (cx + 36, my)], col, 9)

def machine(d, x0, y0, w, h, mood="neutral", look=(0, 0), t=0., glow=0., tint=None):
    body = mix(PANEL, tint, .35) if tint else PANEL
    rrect(d, x0 + 14, y0 + 18, x0 + w + 14, y0 + h + 18, 40, fill=(6, 8, 18))
    rrect(d, x0, y0, x0 + w, y0 + h, 40, fill=body, outline=mix(PANEL2, tint or PANEL2, .5), w=7)
    rrect(d, x0 + 28, y0 + 26, x0 + w - 28, y0 + 200, 26, fill=DARK, outline=PANEL2, w=4)
    face(d, x0 + w / 2, y0 + 105, mood, look, t)
    gx1 = x0 + w * .64; wy0 = y0 + 224
    rrect(d, x0 + 28, wy0, gx1, y0 + h - 150, 18, fill=(16, 24, 44))
    cols = [(255, 99, 132), (64, 214, 255), (255, 204, 51), (52, 230, 140), (180, 130, 255)]
    rows = 3; rh = (y0 + h - 150 - wy0 - 20) / rows
    for r in range(rows):
        yy = wy0 + 14 + r * rh
        line(d, [(x0 + 38, yy + rh - 14), (gx1 - 10, yy + rh - 14)], PANEL2, 5)
        for c in range(3):
            cw = (gx1 - x0 - 70) / 3; xx = x0 + 44 + c * cw
            rrect(d, xx, yy + 8, xx + cw - 16, yy + rh - 22, 10, fill=cols[(r + c) % 5])
    px0, px1 = gx1 + 18, x0 + w - 26; pcx = (px0 + px1) / 2; sy = wy0 + 70
    rrect(d, px0, sy - 55, px1, sy + 55, 16, fill=(20, 30, 54), outline=mix(PANEL2, ACC, glow), w=7)
    rrect(d, pcx - 9, sy - 36, pcx + 9, sy + 36, 6, fill=(2, 4, 10))
    for i in range(3): rrect(d, px0 + 6, sy + 95 + i * 62, px1 - 6, sy + 140 + i * 62, 10, fill=PANEL2)
    rrect(d, px0, y0 + h - 130, px1, y0 + h - 58, 14, fill=(4, 8, 18), outline=PANEL2, w=4)
    rrect(d, x0 + 38, y0 + h - 128, gx1 - 10, y0 + h - 48, 14, fill=(4, 8, 18))
    return (pcx, sy), (pcx, y0 + h - 94), ((x0 + 38 + gx1) / 2, y0 + h - 88)

def sig(x, kind):
    params = {"real": [(.18, .9, .06), (.42, -.6, .08), (.63, .75, .05), (.82, -.4, .07)],
              "fake": [(.25, .5, .1), (.5, .95, .05), (.7, -.8, .09), (.9, .3, .05)]}[kind]
    return sum(a * math.exp(-((x - c) / w) ** 2) for c, a, w in params) + .08 * math.sin(x * 40)
def wave(d, x0, y0, w, h, kind, prog, col, width=8, dashed=False):
    n = 160; pts = [(x0 + i / n * w, y0 + h / 2 - sig(i / n, kind) * h * .42) for i in range(int(n * max(0., min(1., prog))) + 1)]
    if len(pts) < 2: return
    if dashed:
        for i in range(0, len(pts) - 1, 4): line(d, pts[i:i + 3], col, width)
    else: line(d, pts, col, width)
def panel(d, x0, y0, x1, y1):
    rrect(d, x0, y0, x1, y1, 26, fill=DARK, outline=PANEL2, w=5)
    for i in range(1, 6): yy = y0 + (y1 - y0) * i / 6; line(d, [(x0 + 20, yy), (x1 - 20, yy)], (24, 34, 58), 2)
    for i in range(1, 9): xx = x0 + (x1 - x0) * i / 9; line(d, [(xx, y0 + 20), (xx, y1 - 20)], (24, 34, 58), 2)
def check(d, cx, cy, s, col=GREEN, p=1.0):
    a, b, c = (cx - s * .5, cy), (cx - s * .12, cy + s * .38), (cx + s * .55, cy - s * .42)
    pts = [a, (a[0] + (b[0] - a[0]) * min(1, p * 2), a[1] + (b[1] - a[1]) * min(1, p * 2))]
    if p > .5: pts = [a, b, (b[0] + (c[0] - b[0]) * (p - .5) * 2, b[1] + (c[1] - b[1]) * (p - .5) * 2)]
    line(d, pts, col, s * .17)
def xmark(d, cx, cy, s, col=RED):
    line(d, [(cx - s / 2, cy - s / 2), (cx + s / 2, cy + s / 2)], col, s * .18)
    line(d, [(cx + s / 2, cy - s / 2), (cx - s / 2, cy + s / 2)], col, s * .18)
def coils(d, cx, cy, gap, glow=0.):
    for side in (-1, 1):
        x = cx + side * gap
        circ(d, x, cy, 120 + 30 * glow, fill=mix((0, 0, 0), CYAN, .12 * glow)) if glow else None
        rrect(d, x - 70, cy - 190, x + 70, cy + 190, 20, fill=(60, 66, 80), outline=mix((90, 96, 110), CYAN, glow), w=6)
        for i in range(13):
            yy = cy - 165 + i * 27.5
            rrect(d, x - 82, yy, x + 82, yy + 16, 8, fill=COPPER[0] if i % 2 == 0 else COPPER[1])
        label(d, "ELECTROMAGNET", x, cy + 240, 30, MUTED)
def field(d, cx, cy, gap, t, strength=1.0):
    for k, h in enumerate([60, 130, 200, 260]):
        col = mix((20, 20, 40), CYAN, strength * (0.6 + .4 * math.sin(t * 9 + k)))
        for sgn in (-1, 1):
            pts = [(cx - gap + 75 + i / 40 * (2 * gap - 150), cy + sgn * h * math.sin(math.pi * i / 40) * .9) for i in range(41)]
            off = int((t * 45) % 8)
            for i in range(off, len(pts) - 1, 8): line(d, pts[i:i + 5], col, 8)
    line(d, [(cx - gap + 75, cy), (cx + gap - 75, cy)], mix((20, 20, 40), CYAN, strength), 9)
def lock_badge(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 190 * sc, cy - 44 * sc, cx + 190 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 138 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "SECRET COIN", cx + 30 * sc, cy, 36 * sc, WHITE)

# ---------- shared mascots (keep identical in every episode) ----------
FUR = (150, 156, 170); FUR_D = (92, 96, 110); MASK = (34, 34, 44); HAT = (255, 204, 51)
PLUSH = (255, 120, 170)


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


# ---------- scenes ----------
HEAD = ["YOUR COIN JUST FAILED A TEST", "THE COIN BUILT TO PASS IT", "THE TEST", "STEP 1: THE BOUNCER",
        "TOO BIG?", "TOO SMALL?", "BYE.", "STEP 2: ELECTROMAGNETS", "ZAP", "TINY SWIRLING CURRENTS",
        "EVERY METAL IS DIFFERENT", "THE COIN'S FINGERPRINT", "CHECKING...", "MATCH?", "KA-CHING!",
        "NO MATCH?", "SPAT BACK OUT", "THE SECRET COIN", "THE 2000 GOLDEN DOLLAR", "0% GOLD",
        "SAME FINGERPRINT", "IT WORKED RIGHT AWAY", "TO YOU...", "TO THE MACHINE...", "IT NEVER SEES YOUR COIN", "IT ONLY TESTS THE METAL"]
MX, MY, MW, MH = 110, 430, 580, 770

def hook(d, lt, t, rewind=None):
    """Scene 0 (and its mirror at the end, for the loop)."""
    if rewind is not None:  # end scene: coin flies back to the frame-0 pose
        u = ease(rewind)
        slot, _, _ = machine(d, MX, MY, MW, MH, "suspicious", (1, 0), t, glow=.6)
        cx, cy = 1000 - (1000 - 800) * u, 520 + (700 - 520) * u
        coin(d, cx, cy, 120, SILVER, "25¢"); speedlines(d, cx, cy, 120, math.pi, WHITE)
        return
    mood = "suspicious" if lt < .35 else ("shock" if lt < .6 else "angry")
    slot, tray, _ = machine(d, MX, MY, MW, MH, mood, (1, 0) if lt < .35 else (0, 0), t, glow=1 - seg(lt, .3, .6))
    if lt < .35:
        u = ease(seg(lt, 0, .35)); cx = 800 - (800 - slot[0]) * u; cy = 700 - (700 - slot[1]) * u
        coin(d, cx, cy, 120 * (1 - .4 * u), SILVER, "25¢"); speedlines(d, cx, cy, 120 * (1 - .4 * u), math.pi, WHITE)
    elif lt > .6:
        v = seg(lt, .6, 1.0); cx = tray[0] + 260 * ease(v); cy = tray[1] - 120 * math.sin(math.pi * min(1, v * 1.1)) + 40 * v
        coin(d, min(cx, 880), cy, 90, SILVER, "25¢")
        s = back(seg(lt, .65, .95))
        if s > 0:
            rrect(d, 540 - 330 * s, 820 - 90 * s, 540 + 330 * s, 820 + 90 * s, 22, fill=(30, 6, 14), outline=RED, w=12)
            label(d, "REJECTED", 540, 820, 100 * s, RED)

def scene(i, d, lt, dur, t):
    cx, cy = 540, 800
    if i == 0: hook(d, lt, t)
    elif i == 1:
        for k in range(3):  # spotlight rings
            circ(d, cx, cy - 20, 330 - k * 60, fill=mix((30, 16, 60), ACC, .06 + .05 * k))
        s = back(seg(lt, 0, .45)); spin = math.cos(lt * 5)
        coin(d, cx, cy - 20, 230 * s, ((70, 60, 40), (40, 34, 22)), None, sx=spin)
        if s > .5 and abs(spin) > .4: label(d, "?", cx, cy - 20, 220 * s, ACC, 8)
        burst(d, cx, cy - 20, 330, mix((0, 0, 0), ACC, .5), 14, lt * .6)
    elif i == 2:
        s = back(seg(lt, 0, .3))
        rrect(d, cx - 300 * s, cy - 260 * s, cx + 300 * s, cy + 260 * s, 30, fill=WHITE)
        rrect(d, cx - 90 * s, cy - 290 * s, cx + 90 * s, cy - 230 * s, 14, fill=PANEL2)
        for k, txt in enumerate(["1  SIZE", "2  METAL"]):
            p = seg(lt, .15 + k * .2, .35 + k * .2)
            if p > 0:
                label(d, txt, cx - 220 * s, cy - 80 * s + k * 160 * s, 80 * s * back(p), DARK, anchor="lm")
    elif 3 <= i <= 6:
        machine(d, MX, MY, MW, MH, "suspicious" if i < 6 else "angry", (1, .2), t)
        rx, ry = 780, 720
        if i == 3:
            for a in range(0, 360, 20): arc(d, rx, ry, 120, a + lt * 60, a + 10 + lt * 60, WHITE, 8)
            u = ease(seg(lt, .2, 1.3)); coin(d, rx + 400 * (1 - u), ry, 116, SILVER, "25¢")
            if lt > 1.3: check(d, rx + 80, ry + 140, 90, p=seg(lt, 1.3, 1.6))
            label(d, "SIZE CHECK", rx, ry - 175, 34, MUTED)
        elif i in (4, 5):
            for a in range(0, 360, 20): arc(d, rx, ry, 120, a, a + 10, WHITE, 8)
            r = 160 if i == 4 else 55; s = back(seg(lt, 0, .3))
            coin(d, rx, ry, r * s, NICKEL if i == 4 else COPPER)
            if lt > .25: xmark(d, rx + 90, ry - 150, 80)
        else:
            u = ease(seg(lt, 0, .45))
            coin(d, rx + 300 * u, ry - 500 * u, 175, NICKEL); coin(d, rx + 250 * u, ry + 300 * u ** 2, 55, COPPER)
            label(d, "BYE.", 540, 1110, 150 * back(seg(lt, 0, .25)), ACC, 8)
    elif i in (7, 8):
        g = ease(seg(lt, 0, .3)) if i == 8 else 0
        coils(d, cx, cy, 300, glow=g)
        if i == 8:
            field(d, cx, cy, 300, t, g)
            for k in range(5):  # sparks
                random.seed(int(t * 15) * 7 + k)
                x, y = cx + random.uniform(-200, 200), cy + random.uniform(-220, 220)
                line(d, [(x, y), (x + random.uniform(-30, 30), y + random.uniform(-30, 30))], ACC, 6)
        y = 330 + (cy - 330) * ease(seg(lt, 0, dur * .6)) if i == 7 else cy
        coin(d, cx, y, 105, SILVER, "25¢")
        if i == 7: speedlines(d, cx, y, 105, math.pi / 2, MUTED, 3, 90)
    elif i == 9:
        field(d, cx, cy, 440, t, .4)
        s = back(seg(lt, 0, .35)); coin(d, cx, cy, 280 * s, SILVER, glow=mix((0, 0, 0), CYAN, .25))
        if s > .9: swirls(d, cx, cy, 280, lt, 1.6, CYAN, 3)
    elif i == 10:
        for k, (m, nm, sp) in enumerate([(COPPER, "COPPER", 2.2), (NICKEL, "NICKEL", .8), (BRASS, "BRASS", 1.4)]):
            s = back(seg(lt, k * .22, k * .22 + .3)); x = 210 + k * 330
            if s <= 0: continue
            coin(d, x, cy - 40, 135 * s, m)
            if s > .9: swirls(d, x, cy - 40, 135, lt, sp, WHITE, 2 + (k % 2))
            label(d, nm, x, cy + 150, 46, m[0])
    elif i == 11:
        # fingerprint made of swirl arcs, morphing into a signal
        for k in range(9):
            r = 40 + k * 28; a0 = 200 + 15 * math.sin(k + lt * 3)
            arc(d, cx, cy - 60, r, a0, a0 + 290 - k * 6, mix(CYAN, PINK, k / 9), 12)
        panel(d, 140, 1000, 940, 1180)
        wave(d, 160, 1005, 760, 170, "real", ease(seg(lt, .2, dur)), CYAN, 9)
    elif i == 12:
        panel(d, 110, 470, 970, 1040)
        wave(d, 140, 520, 800, 470, "real", 1, GREEN, 10, dashed=True)
        sx = 140 + 800 * ease(seg(lt, 0, dur))
        line(d, [(sx, 490), (sx, 1020)], ACC, 6)
        wave(d, 140, 520, 800, 470, "real", ease(seg(lt, 0, dur)), CYAN, 8)
        label(d, "- - REAL COIN", 130, 1085, 38, GREEN, anchor="lm"); label(d, "YOUR COIN", 950, 1085, 38, CYAN, anchor="rm")
    elif i in (13, 15):
        panel(d, 110, 470, 970, 1040)
        wave(d, 140, 520, 800, 470, "real", 1, GREEN, 10, dashed=True)
        wave(d, 140, 520, 800, 470, "real" if i == 13 else "fake", 1, CYAN if i == 13 else RED, 8)
        label(d, "?", 880, 560, 130 * back(seg(lt, 0, .25)), WHITE, 6)
    elif i == 14:
        _, _, bin_ = machine(d, MX, MY, MW, MH, "happy", (0, 0), t, tint=GREEN)
        snack_y = 560 + (bin_[1] - 560) * ease(seg(lt, 0, .45)) ** 2
        rrect(d, bin_[0] - 60, snack_y - 40, bin_[0] + 60, snack_y + 40, 12, fill=PINK)
        s = back(seg(lt, 0, .25)); burst(d, 800, 560, 170 * s, ACC, 12, lt * 2)
        label(d, "KA-CHING!", 540, 1080, 130 * s, GREEN, 8)
    elif i == 16:
        slot, tray, _ = machine(d, MX, MY, MW, MH, "angry", (0, 0), t, tint=RED)
        v = seg(lt, 0, .7); x = tray[0] + 330 * ease(v); y = tray[1] - 200 * math.sin(math.pi * v)
        coin(d, min(x, 900), y, 85, NICKEL); speedlines(d, min(x, 900), y, 85, 0, WHITE, 3, 110)
        label(d, "NOPE.", 540, 1080, 140 * back(seg(lt, .05, .3)), RED, 8)
    elif i == 17:
        u = ease(seg(lt, 0, .5))
        bx, by = 250 + (cx - 250) * u, 365 + (cy - 365) * u
        burst(d, cx, cy, 420 * seg(lt, .4, 1.0), mix((0, 0, 0), PINK, .6), 16, lt)
        lock_badge(d, bx, by, 1 + 1.4 * u, unlock=seg(lt, .5, .8))
    elif i == 18:
        for k in range(3): circ(d, cx, cy - 40, 340 - k * 60, fill=mix((30, 16, 60), ACC, .08 + .06 * k))
        s = back(seg(lt, 0, .4)); spin = math.cos(min(1, lt / 1.6) * math.pi * 4)
        coin(d, cx, cy - 40, 250 * s, GOLD, "$1", sx=spin if lt < 1.6 else 1)
        if lt > .6: label(d, "2000", cx, cy + 300, 130 * back(seg(lt, .6, .9)), ACC, 8)
        burst(d, cx, cy - 40, 360, mix((0, 0, 0), ACC, .5), 14, lt * .5)
    elif i == 19:
        x0, x1, y0 = 100, 540, 470
        y = y0
        for k, (nm, col, h) in enumerate([("MANGANESE BRASS", BRASS[0], 70), ("COPPER CORE", COPPER[0], 210), ("MANGANESE BRASS", BRASS[0], 70)]):
            u = ease(seg(lt, k * .12, k * .12 + .3))
            if u > 0:
                rrect(d, x0 - 500 * (1 - u), y, x1 - 500 * (1 - u), y + h, 14, fill=col)
                if u > .9: label(d, nm, 565, y + h / 2, 32, col, anchor="lm")
            y += h + 12
        if lt > .35:
            s = back(seg(lt, .35, .6))
            label(d, "0% GOLD", cx, 1030, 150 * s, ACC, 9)
    elif i == 20:
        u = ease(seg(lt, dur * .3, dur * .7))
        coin(d, 280, 560, 150, SILVER, "$1"); coin(d, 800, 560, 150, GOLD, "$1")
        label(d, "OLD", 280, 755, 42, SILVER[0]); label(d, "NEW", 800, 755, 42, GOLD[0])
        panel(d, 110, 820, 970, 1160)
        for side, col in ((-1, SILVER[0]), (1, ACC)):
            wave(d, 330 + side * 210 * (1 - u), 840, 420, 300, "real", 1, col, 11 if side < 0 else 6)
        if u >= 1: check(d, 900, 880, 70, p=seg(lt, dur * .7, dur * .85))
    elif i == 21:
        for r in range(3):
            for c in range(4):
                k = r * 4 + c; x = 150 + c * 260; y = 480 + r * 235
                p = seg(lt, k * .1, k * .1 + .25)
                rrect(d, x - 88, y - 100, x + 88, y + 100, 18, fill=mix(PANEL, GREEN, .3 * p), outline=PANEL2, w=4)
                rrect(d, x - 72, y - 86, x + 72, y - 30, 10, fill=DARK)
                if p > 0: face(d, x, y - 70, "happy", t=t) if False else (arc(d, x - 30, y - 52, 12, 200, 340, GREEN, 6), arc(d, x + 30, y - 52, 12, 200, 340, GREEN, 6))
                rrect(d, x - 72, y - 18, x + 72, y + 84, 10, fill=(16, 24, 44))
                if p > 0: circ(d, x + 50, y + 70, 40 * back(p), fill=GREEN); check(d, x + 50, y + 70, 40, (10, 40, 20), p)
    elif i == 22:
        d.chord([P(cx - 150), P(420), P(cx + 150), P(620)], 0, 360, fill=WHITE)
        circ(d, cx + 20 * math.sin(lt * 3), 520, 55, fill=(40, 90, 200)); circ(d, cx + 20 * math.sin(lt * 3), 520, 25, fill=DARK)
        coin(d, 270, 880, 175, SILVER, "$1"); coin(d, 810, 880, 175, GOLD, "$1")
        label(d, "≠", cx, 880, 170 * back(seg(lt, .2, .5)), RED, 6)
    elif i == 23:
        machine(d, 280, 380, 520, 300 + 0, "neutral", (0, 0), t) if False else None
        rrect(d, cx - 190, 410, cx + 190, 620, 30, fill=PANEL, outline=CYAN, w=6); face(d, cx, 515, "neutral", (0, 0), t)
        for x, m in ((270, SILVER), (810, GOLD)):
            u = ease(seg(lt, 0, .6))
            coin(d, x, 880, 175, (mix(m[0], (130, 136, 150), u), mix(m[1], (80, 86, 100), u)), "$1")
            panel(d, x - 200, 1090, x + 200, 1200) if False else None
        label(d, "=", cx, 880, 170 * back(seg(lt, .3, .6)), GREEN, 6)
        label(d, "SAME COIN", cx, 1110, 70 * back(seg(lt, .5, .8)), GREEN, 6)
    elif i == 24:
        machine(d, MX, MY, MW, MH, "closed", (0, 0), t)
        rrect(d, MX + 20, MY + 80, MX + MW - 20, MY + 135, 12, fill=(20, 20, 26))  # blindfold
        coin(d, 830, 700, 110, SILVER, "25¢")
        label(d, "?", 830, 520, 90, WHITE, 6)
    elif i == 25:
        hook(d, lt, t, rewind=seg(lt, 0, dur + .45))

FLASH = {6, 8, 14, 16, 17, 19}
PUNCH = {0: .1, 1: .06, 2: .08, 4: .06, 5: .06, 6: .1, 8: .08, 10: .05, 13: .06, 14: .1, 15: .06, 16: .1, 17: .1, 18: .06, 19: .1, 21: .05, 22: .05, 23: .06}
SHAKE = [(0, .62, .4), (6, 0, .3), (8, 0, .5), (16, .05, .45), (19, .35, .3)]

def bounds():
    st = [s["start"] for s in SENTS]; st[0] = 0.0
    en = st[1:] + [TOTAL]
    return [(round(a * FPS), round(b * FPS)) for a, b in zip(st, en)]
BOUNDS = bounds()

_bg = None
def background():
    global _bg
    if _bg is None:
        g = np.linspace(0, 1, H * S)[:, None, None]
        top, bot = np.array(BG_TOP), np.array(BG_BOT)
        arr = (top * (1 - g) + bot * g).repeat(W * S, axis=1)
        yy, xx = np.mgrid[0:H * S, 0:W * S]
        spot = np.exp(-(((xx - W * S / 2) / (W * S * .55)) ** 2 + ((yy - 800 * S) / (H * S * .3)) ** 2))
        arr = arr + spot[..., None] * np.array([40, 30, 70])
        _bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return _bg

def caption_for(t):
    for st in SENTS:
        ws = st["words"]
        for g in range(0, len(ws), 3):
            grp = ws[g:g + 3]
            end = ws[g + 3]["start"] if g + 3 < len(ws) else st["end"] + .1
            if grp[0]["start"] - .03 <= t < end:
                cur = next((k for k, w in enumerate(grp) if w["start"] <= t < w["end"]), len(grp) - 1)
                return [w["word"] for w in grp], cur, t - grp[cur]["start"], t - grp[0]["start"]
    return None, None, 0, 0

def draw_caption(d, t):
    words, cur, wt, gt = caption_for(t)
    if not words: return
    words = [w.upper() for w in words]; base = 92 * (0.9 + 0.1 * back(min(1, gt / .12)))
    f = font(base)
    def widths(fn): return [d.textlength(w, font=fn) for w in words], d.textlength(" ", font=fn)
    ws, sp = widths(f); sp *= 1.35
    while sum(ws) + sp * (len(words) - 1) > 860: base -= 4; f = font(base); ws, sp = widths(f); sp *= 1.35
    x = 540 - (sum(ws) + sp * (len(words) - 1)) / 2; y = 1340
    for k, w in enumerate(words):
        if k == cur:
            bump = 1 + .08 * max(0, 1 - wt / .15); fk = font(base * bump)
            d.text((x + ws[k] / 2, y), w, font=fk, fill=ACC, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        else:
            d.text((x + ws[k] / 2, y), w, font=f, fill=WHITE, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0))
        x += ws[k] + sp

def draw_header(d, txt, lt):
    a = back(seg(lt, 0, .2)); f = font(62)
    while d.textlength(txt, font=f) > 820 and f.size > 40: f = font(f.size - 4)
    tw = d.textlength(txt, font=f) * a; y = 250
    if a <= .05: return
    d.rounded_rectangle([540 - tw / 2 - 30, y - 50, 540 + tw / 2 + 30, y + 50], 26, fill=ACC)
    if a > .6: d.text((540, y), txt, font=f, fill=(14, 14, 24), anchor="mm")

def frame(f, i):
    t = f / FPS; b = BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):  # drifting particles
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 2 <= i <= 16: lock_badge(d, 250, 365, .9 + .05 * math.sin(t * 6))
    if i == 1 and lt > dur - .5:
        u = ease(seg(lt, dur - .5, dur)); lock_badge(d, 540 + (250 - 540) * u, 780 + (365 - 780) * u, 2.2 - 1.3 * u)
    img = img.reduce(S)
    # camera: punch zoom + shake
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9)
    sx = sy = 0
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and lt < .1:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .55 * (1 - lt / .1))
    d = ImageDraw.Draw(img)
    draw_header(d, HEAD[i], lt if i else 1.0)
    draw_caption(d, t)
    return img

def render_scene(i):
    f0, f1 = BOUNDS[i]; tmp = f"{BASE}/scenes/s{i:02d}.part.mp4"; out = f"{BASE}/scenes/s{i:02d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-f", "mp4", tmp], stdin=subprocess.PIPE)
    for f in range(f0, f1): p.stdin.write(frame(f, i).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

# ---------- audio: original synthesized SFX + beat ----------
SR = 48000
def env(n, a=.005, r=.2):
    t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / r)
def tone(f, dur, r=.2, kind="sine"):
    n = int(dur * SR); t = np.arange(n) / SR
    w = np.sin(2 * np.pi * f * t) if kind == "sine" else np.sign(np.sin(2 * np.pi * f * t))
    return w * env(n, .003, r)
def noise(dur, r=.1): n = int(dur * SR); return np.random.default_rng(1).uniform(-1, 1, n) * env(n, .002, r)
def onepole(x, a):
    y = np.empty_like(x); acc = 0.
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y
def sweep(f0, f1, dur, r=1.):
    n = int(dur * SR); f = np.linspace(f0, f1, n); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.minimum(1, np.arange(n) / (.01 * SR)) * np.exp(-np.arange(n) / SR / r)
SFX = {
    "whoosh": lambda: onepole(noise(.35, .12), .25) * 1.6,
    "pop": lambda: sweep(900, 300, .09, .04) * .8,
    "thud": lambda: sweep(140, 45, .35, .12) + np.pad(noise(.05, .01) * .3, (0, int(.35 * SR) - int(.05 * SR))),
    "buzz": lambda: onepole(tone(98, .55, .5, "sq") * .5 + tone(104, .55, .5, "sq") * .5, .2) * .7,
    "ding": lambda: (tone(1568, 1.0, .35) + .5 * tone(3136, 1.0, .2) + .3 * tone(2349, 1.0, .25)) * .5,
    "kaching": lambda: np.concatenate([noise(.08, .03) * .5, (tone(2093, 1.0, .4) + .6 * tone(3136, 1.0, .3) + .4 * tone(4186, 1.0, .2)) * .5]),
    "zap": lambda: onepole(np.sign(np.sin(2 * np.pi * np.cumsum(np.linspace(80, 400, int(.5 * SR))) / SR)) * env(int(.5 * SR), .005, .25), .4) * .5,
    "riser": lambda: (sweep(200, 1400, 1.1, 10) * np.linspace(0, 1, int(1.1 * SR)) ** 2) * .5,
    "tick": lambda: tone(2400, .05, .015) * .6,
    "boom": lambda: sweep(90, 35, .9, .4) * 1.2,
}
EVENTS = {0: [(.0, "whoosh"), (.33, "thud"), (.6, "buzz")], 1: [(.0, "riser")], 2: [(0, "pop"), (.2, "tick"), (.4, "tick")],
          3: [(.2, "whoosh"), (1.3, "ding")], 4: [(0, "pop")], 5: [(0, "pop")], 6: [(0, "whoosh"), (0, "thud")],
          7: [(0, "whoosh")], 8: [(0, "zap")], 9: [(0, "whoosh")], 10: [(0, "pop"), (.22, "pop"), (.44, "pop")],
          11: [(0, "whoosh")], 12: [(0, "tick"), (.4, "tick"), (.8, "tick"), (1.2, "tick")], 13: [(0, "pop")], 14: [(.6, "kaching")],
          15: [(0, "pop")], 16: [(0, "whoosh"), (1.05, "buzz")], 17: [(0, "riser"), (.9, "boom")], 18: [(0, "whoosh"), (.6, "ding")],
          19: [(.35, "boom")], 20: [(0, "whoosh"), (2.6, "ding")], 21: [(k * .1, "pop") for k in range(12)], 22: [(0, "pop")],
          23: [(.3, "ding")], 24: [(0, "whoosh")], 25: [(0, "whoosh")]}
GAIN = {"whoosh": .35, "pop": .4, "thud": .7, "buzz": .45, "ding": .35, "kaching": .55, "zap": .16, "riser": .35, "tick": .3, "boom": .6}

def beat(total):
    n = int(total * SR); out = np.zeros(n); bpm = 104; spb = 60 / bpm
    kick = sweep(120, 42, .28, .12); hat = onepole(noise(.05, .015), .9) - onepole(noise(.05, .015), .1)
    clap = onepole(noise(.15, .05), .5)
    bassline = [55, 55, 65.4, 49]
    b = 0
    while b * spb < total:
        i0 = int(b * spb * SR)
        def put(x, at, g):
            if at >= n: return
            e = min(n, at + len(x)); out[at:e] += x[:e - at] * g
        put(kick, i0, .9) if b % 2 == 0 else put(clap, i0, .35)
        put(hat, i0 + int(spb / 2 * SR), .25)
        f = bassline[(b // 4) % 4]; put(tone(f, spb * .9, .25) * .9 + tone(f * 2, spb * .9, .15) * .2, i0, .5)
        b += 1
    return out

def build_audio():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/narration.wav", "-ar", str(SR), "-ac", "1", "-f", "f32le", f"{BASE}/voice.f32"], check=True)
    v = np.fromfile(f"{BASE}/voice.f32", dtype=np.float32).astype(np.float64)
    n = int(TOTAL * SR); mixd = np.zeros(n); mixd[:min(n, len(v))] += v[:n]
    vr = np.sqrt(np.mean(v ** 2))
    bt = beat(TOTAL); bt *= (vr * 10 ** (-17 / 20)) / (np.sqrt(np.mean(bt ** 2)) + 1e-9)
    mixd += bt[:n]
    cache = {}
    for i, evs in EVENTS.items():
        t0 = BOUNDS[i][0] / FPS
        for dt, name in evs:
            x = cache.setdefault(name, SFX[name]()); at = int((t0 + dt) * SR); e = min(n, at + len(x))
            if at < n: mixd[at:e] += x[:e - at] * GAIN[name] * vr / .1
    mixd /= max(1e-9, np.max(np.abs(mixd))) / .9
    mixd.astype(np.float32).tofile(f"{BASE}/mix.f32")

if __name__ == "__main__":
    os.makedirs(f"{BASE}/scenes", exist_ok=True); os.makedirs(f"{BASE}/stills", exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        ids = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(N)
        for i in ids:
            f0, f1 = BOUNDS[i]; f = f0 if i == 0 else min(f1 - 1, f0 + int((f1 - f0) * .6))
            frame(f, i).save(f"{BASE}/stills/s{i:02d}.jpg", quality=85)
        sys.exit()
    build_audio()
    if len(sys.argv) > 2 and sys.argv[2] == "audio":
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"{BASE}/final.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{BASE}/mix.f32",
                        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", f"{BASE}/final_remix.mp4"], check=True)
        os.replace(f"{BASE}/final_remix.mp4", f"{BASE}/final.mp4"); sys.exit()
    with Pool(2) as pool: list(pool.imap_unordered(render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{BASE}/scenes/list.txt",
                    "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", f"{BASE}/mix.f32", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", f"{BASE}/final.mp4"], check=True)
    print("done")


# ---------- audio v2: polished voice, ducked music bed, softened SFX with room, stereo ----------
def build_audio_v2(music_db=-19, duck=0.7, reverb_wet=0.16):
    """Voice: soxr resample to 48 kHz, high-pass, de-mud, presence boost, de-ess, gentle compression.
    Music: original warm bed (pads, bass, soft kick, shaker, pluck) in A minor, ducked under the voice.
    SFX: the EVENTS cues, with a soft room reverb. Output: stereo float32 at BASE/mix_stereo.f32."""
    from scipy.signal import lfilter, butter, fftconvolve
    chain = ("aresample=48000:resampler=soxr,highpass=f=75,equalizer=f=220:t=q:w=1.2:g=-2.5,"
             "equalizer=f=3000:t=q:w=1.0:g=3,equalizer=f=6000:t=q:w=1.4:g=1.5,deesser=i=0.35,"
             "acompressor=threshold=0.12:ratio=3:attack=5:release=90:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{BASE}/narration.wav", "-af", chain, "-ac", "1",
                    "-f", "f32le", f"{BASE}/voice_fx.f32"], check=True)
    v = np.fromfile(f"{BASE}/voice_fx.f32", dtype=np.float32).astype(np.float64)
    n = int(TOTAL * SR); voice = np.zeros(n); voice[:min(n, len(v))] = v[:n]
    vr = np.sqrt(np.mean(voice[voice != 0] ** 2)) + 1e-9
    # voice envelope for ducking (fast attack, slow release)
    env = np.abs(voice); a_att, a_rel = 1 - np.exp(-1 / (0.01 * SR)), 1 - np.exp(-1 / (0.35 * SR))
    e = np.zeros(n); acc = 0.
    step = 240  # compute on 5 ms blocks for speed
    blk = env[: n // step * step].reshape(-1, step).max(axis=1)
    eb = np.zeros_like(blk)
    for k, x in enumerate(blk):
        acc += (x - acc) * (0.6 if x > acc else 0.02); eb[k] = acc
    e[: len(eb) * step] = np.repeat(eb, step); e /= (e.max() + 1e-9)
    duck_gain = 1 - duck * np.clip(e * 2.2, 0, 1)

    def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
    def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), "high"); return lfilter(b, a, x)
    t_all = np.arange(n) / SR
    bpm = 96; beat = 60 / bpm; bar = 4 * beat
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]  # Am F C G (MIDI)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    L = np.zeros(n); Rr = np.zeros(n)
    rng = np.random.default_rng(7)
    b_idx = 0; tb = 0.
    while tb < TOTAL:
        root, chord = prog[b_idx % 4]; i0 = int(tb * SR); i1 = min(n, int((tb + bar) * SR)); seg_t = np.arange(i1 - i0) / SR
        envp = np.minimum(1, seg_t / 0.25) * np.minimum(1, (bar - seg_t) / 0.3)
        for m in chord:
            f = hz(m + 12)
            for det, ch in ((-0.004, L), (0.004, Rr)):
                ph = 2 * np.pi * f * (1 + det) * seg_t
                ch[i0:i1] += (2 * ((ph / (2 * np.pi)) % 1) - 1) * envp * 0.05
        bass = np.sin(2 * np.pi * hz(root - 12) * seg_t) * np.minimum(1, seg_t / .02) * np.exp(-seg_t * 1.2) * 0.35
        L[i0:i1] += bass; Rr[i0:i1] += bass
        for q in range(8):  # pluck arpeggio, alternating pan
            ts = tb + q * beat / 2; j0 = int(ts * SR); j1 = min(n, j0 + int(0.4 * SR))
            if j0 >= n: break
            st = np.arange(j1 - j0) / SR; note = chord[q % 3] + 24
            pl = np.sin(2 * np.pi * hz(note) * st) * np.exp(-st * 9) * 0.06
            (L if q % 2 == 0 else Rr)[j0:j1] += pl; (Rr if q % 2 == 0 else L)[j0:j1] += pl * 0.5
        for q in range(4):  # soft kick on 1 and 3, shaker on 8ths
            ts = tb + q * beat; j0 = int(ts * SR)
            if j0 >= n: break
            if q % 2 == 0:
                j1 = min(n, j0 + int(0.3 * SR)); st = np.arange(j1 - j0) / SR
                k_ = np.sin(2 * np.pi * (50 + 60 * np.exp(-st * 30)) * st) * np.exp(-st * 10) * 0.5
                L[j0:j1] += k_; Rr[j0:j1] += k_
            for h in (0, .5):
                h0 = int((ts + h * beat) * SR); h1 = min(n, h0 + int(0.06 * SR))
                if h0 >= n: break
                sh = rng.uniform(-1, 1, h1 - h0) * np.exp(-np.arange(h1 - h0) / SR * 60) * 0.05
                Rr[h0:h1] += sh; L[h0:h1] += sh * 0.6
        tb += bar; b_idx += 1
    L = lp(L, 5000); Rr = lp(Rr, 5000)
    mus_rms = np.sqrt(np.mean((L ** 2 + Rr ** 2) / 2)) + 1e-9
    g = vr * 10 ** (music_db / 20) / mus_rms
    L *= g * duck_gain; Rr *= g * duck_gain
    # SFX bus (softened buzz) with a small room
    sfx = np.zeros(n); cache = {}
    soft = {"buzz": lambda: (np.sin(2 * np.pi * np.cumsum(np.linspace(330, 220, int(.45 * SR))) / SR)
                             * np.exp(-np.arange(int(.45 * SR)) / SR * 4) * .6)}
    for i, evs in EVENTS.items():
        if i >= len(BOUNDS): continue
        t0 = BOUNDS[i][0] / FPS
        for dt, name in evs:
            x = cache.setdefault(name, (soft.get(name) or SFX[name])())
            at = int((t0 + dt) * SR); e_ = min(n, at + len(x))
            if at < n: sfx[at:e_] += x[:e_ - at] * GAIN[name] * vr / .1 * 0.8
    sfx = hp(lp(sfx, 9000), 60)
    ir_n = int(0.5 * SR); ir = rng.normal(0, 1, ir_n) * np.exp(-np.arange(ir_n) / SR * 9); ir = lp(ir, 4000); ir /= np.sqrt(np.sum(ir ** 2))
    wet = fftconvolve(sfx, ir)[:n] * reverb_wet
    sL = sfx + wet * 1.0; sR = sfx + np.roll(wet, int(0.011 * SR))
    outL = voice + L + sL; outR = voice + Rr + sR
    peak = max(np.max(np.abs(outL)), np.max(np.abs(outR)), 1e-9)
    outL = np.tanh(outL / peak * 1.1) * .9; outR = np.tanh(outR / peak * 1.1) * .9
    np.stack([outL, outR], axis=1).astype(np.float32).tofile(f"{BASE}/mix_stereo.f32")

def mux_final_v2(out_name="final.mp4"):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{BASE}/scenes/list.txt",
                    "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", f"{BASE}/mix_stereo.f32", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
                    "-af", "loudnorm=I=-14:TP=-2:LRA=9,alimiter=limit=0.79:level=false",
                    "-t", f"{TOTAL:.3f}", "-movflags", "+faststart", f"{BASE}/{out_name}"], check=True)
