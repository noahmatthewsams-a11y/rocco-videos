"""Episode 6 - POV: You're a suitcase (checked-bag sorting). Built from episode_example_claw.py:
reuses rocco_engine (background, captions, camera, encoding, audio mixer, Rocco) and replaces the
scenes, characters and sound cues.  Run:  python3 ep06_suitcase_pov.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, face, panel, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

TEAL = (38, 178, 170); TAGC = (246, 244, 236); ORANGE = (255, 140, 60)
RX, RY = 835, 1085  # Rocco's home spot (bottom-right, inside the safe zone)
BX, BY = 470, 965   # suitcase home spot on the belt


# ---------------- characters & props ----------------
def sface(d, cx, cy, s, mood, look=(0, 0), t=0.):
    """The channel's machine face (same style as rocco_engine.face), scaled."""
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
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)


def barcode(d, x0, y0, x1, y1, seed=7, jag=0.):
    rnd = random.Random(seed); x = x0
    k = 0
    while x < x1:
        w = rnd.choice([1, 1, 2, 3]) * (x1 - x0) / 70
        if k % 2 == 0:
            off = jag * 18 * math.sin(k * 1.7)
            rrect(d, x, y0 + off, min(x1, x + w), y1 + off * .6, 0, fill=(20, 20, 28))
        x += w; k += 1


def jagged_rect(cx, cy, w, h, amt, seed=3):
    rnd = random.Random(seed); pts = []
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    for c in range(4):
        (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
        for k in range(9):
            u = k / 9; x = ax + (bx - ax) * u; y = ay + (by - ay) * u
            nx, ny = (by - ay), -(bx - ax); ln = math.hypot(nx, ny) or 1
            j = rnd.uniform(-1, 1) * amt
            pts.append((cx + x + nx / ln * j, cy + y + ny / ln * j))
    return pts


def tag_big(d, cx, cy, sc=1., crumple=0., t=0.):
    """Close-up of the bag tag (generic, no airline marks)."""
    w, h = 360 * sc, 500 * sc
    pts = jagged_rect(cx, cy, w * (1 - .12 * crumple), h * (1 - .08 * crumple), 34 * sc * crumple)
    d.polygon([(P(x + 10), P(y + 14)) for x, y in pts], fill=(6, 8, 18))
    d.polygon([(P(x), P(y)) for x, y in pts], fill=mix(TAGC, (200, 196, 186), crumple * .5))
    circ(d, cx, cy - h / 2 + 55 * sc, 20 * sc, fill=(30, 30, 50), outline=(170, 170, 170), w=4 * sc)
    rrect(d, cx - w / 2 + 26 * sc, cy - h / 2 + 105 * sc, cx + w / 2 - 26 * sc, cy - h / 2 + 150 * sc, 8 * sc, fill=ORANGE)
    barcode(d, cx - w / 2 + 50 * sc, cy - 40 * sc, cx + w / 2 - 50 * sc, cy + 160 * sc, 11, crumple)
    if crumple > .05:
        rnd = random.Random(5)
        for k in range(5):
            x0 = cx + rnd.uniform(-w / 2, w / 2) * .8; y0 = cy + rnd.uniform(-h / 2, h / 2) * .8
            ang = rnd.uniform(0, math.pi); ln = rnd.uniform(.4, .8) * w * crumple
            line(d, [(x0 - ln * math.cos(ang) / 2, y0 - ln * math.sin(ang) / 2), (x0, y0 + 10 * sc), (x0 + ln * math.cos(ang) / 2, y0 + ln * math.sin(ang) / 2)],
                 (150, 146, 140), 6 * sc)


def suitcase(d, x, y, s=1., mood="neutral", t=0., crumple=0., look=(0, 0), body=TEAL, swing=True):
    """The suitcase character. (x, y) = body center. Returns the tag center."""
    w, h = 300 * s, 330 * s
    d.ellipse([P(x - w * .58), P(y + h / 2 - 6 * s), P(x + w * .58), P(y + h / 2 + 34 * s)], fill=(8, 10, 20))
    for sd in (-1, 1): circ(d, x + sd * w * .32, y + h / 2 + 8 * s, 22 * s, fill=(28, 28, 38))
    rrect(d, x - 62 * s, y - h / 2 - 72 * s, x + 62 * s, y - h / 2 + 12 * s, 22 * s, outline=(34, 52, 62), w=15 * s)
    rrect(d, x - w / 2, y - h / 2, x + w / 2, y + h / 2, 46 * s, fill=body, outline=mix(body, DARK, .45), w=6 * s)
    rrect(d, x - 118 * s, y - h / 2 + 28 * s, x + 118 * s, y - h / 2 + 178 * s, 28 * s, fill=DARK, outline=mix(body, DARK, .3), w=4 * s)
    sface(d, x, y - h / 2 + 100 * s, .8 * s, mood, look, t)
    for yy in (y + 40 * s, y + 95 * s):
        rrect(d, x - w / 2 + 26 * s, yy, x + w / 2 - 26 * s, yy + 16 * s, 8 * s, fill=mix(body, DARK, .3))
    sw = 8 * s * math.sin(t * 5) if swing else 0
    tx, ty = x + w / 2 + 18 * s + sw, y - h / 2 + 96 * s
    line(d, [(x + 48 * s, y - h / 2 - 50 * s), (tx, ty - 60 * s)], (220, 220, 220), 4 * s)
    if crumple > .05:
        pts = jagged_rect(tx, ty, 84 * s * (1 - .15 * crumple), 120 * s * (1 - .1 * crumple), 10 * s * crumple, 9)
        d.polygon([(P(a), P(b)) for a, b in pts], fill=mix(TAGC, (190, 186, 176), .5))
        barcode(d, tx - 28 * s, ty - 10 * s, tx + 28 * s, ty + 40 * s, 11, crumple * .5)
        line(d, [(tx - 40 * s, ty - 30 * s), (tx + 5 * s, ty), (tx + 38 * s, ty - 20 * s)], (150, 146, 140), 4 * s)
    else:
        rrect(d, tx - 42 * s, ty - 60 * s, tx + 42 * s, ty + 60 * s, 10 * s, fill=TAGC)
        rrect(d, tx - 34 * s, ty - 40 * s, tx + 34 * s, ty - 26 * s, 4 * s, fill=ORANGE)
        barcode(d, tx - 30 * s, ty - 10 * s, tx + 30 * s, ty + 42 * s, 11)
    return tx, ty


BELT_PH = [0.]
def belt(d, t, vx=470, y0=500, y1=1250, w0=150, w1=660, phase=None, shade=0.):
    """Perspective conveyor rushing toward the camera (POV)."""
    ph = t * 2.2 if phase is None else phase
    bx = 470
    xl0, xr0 = vx - w0 / 2, vx + w0 / 2; xl1, xr1 = bx - w1 / 2, bx + w1 / 2
    # tunnel mouth at the far end
    rrect(d, vx - 125, y0 - 95, vx + 125, y0 + 12, 34, fill=(10, 12, 24), outline=(90, 100, 130), w=6)
    for sd, (a0, a1) in ((-1, (xl0, xl1)), (1, (xr0, xr1))):
        d.polygon([(P(a0), P(y0)), (P(a0 + sd * 34), P(y0)), (P(a1 + sd * 100), P(y1)), (P(a1), P(y1))], fill=mix((70, 78, 104), DARK, shade))
    d.polygon([(P(xl0), P(y0)), (P(xr0), P(y0)), (P(xr1), P(y1)), (P(xl1), P(y1))], fill=mix((34, 40, 58), DARK, shade))
    n = 14
    for k in range(n):
        u = ((k + ph) / n) % 1; f = u ** 2.1
        y = y0 + (y1 - y0) * f; xl = xl0 + (xl1 - xl0) * f; xr = xr0 + (xr1 - xr0) * f
        line(d, [(xl, y), (xr, y)], mix((58, 66, 92), (128, 138, 170), f), 2 + 11 * f)
    # rushing side streaks
    for k in range(6):
        u = ((k / 6) + t * 1.4) % 1; f = u ** 2
        for sd in (-1, 1):
            x = bx + sd * (w0 / 2 + 60 + (w1 / 2 + 180 - w0 / 2 - 60) * f)
            y = y0 + (y1 - y0) * f
            line(d, [(x, y), (x + sd * 30 * f, y + 60 * f + 10)], mix(BG_TOP, CYAN, .5), 4 + 6 * f)


def arch(d):
    """Scanner arch behind the suitcase; returns the scanner head positions."""
    col = (84, 94, 126)
    rrect(d, 196, 560, 764, 612, 16, fill=col, outline=(130, 140, 180), w=5)
    rrect(d, 196, 560, 240, 1190, 14, fill=col, outline=(130, 140, 180), w=5)
    rrect(d, 720, 560, 764, 1190, 14, fill=col, outline=(130, 140, 180), w=5)
    heads = [(262, 610), (372, 612), (470, 612), (568, 612), (680, 610), (238, 800), (722, 800), (238, 1000)]
    for hx, hy in heads:
        rrect(d, hx - 24, hy - 4, hx + 24, hy + 30, 8, fill=DARK, outline=(140, 150, 190), w=3)
    label(d, "AUTO TAG READER", 480, 586, 30, WHITE)
    return heads


def lasers(d, heads, tag, t, col=(255, 60, 80), flicker=False):
    for k, (hx, hy) in enumerate(heads):
        if flicker and (int(t * 16) + k) % 3 == 0: continue
        jx = 18 * math.sin(t * 17 + k * 1.3); jy = 14 * math.cos(t * 13 + k)
        line(d, [(hx, hy + 18), (tag[0] + jx, tag[1] + jy)], col, 4)
        circ(d, hx, hy + 18, 8, fill=col)


def mini_case(d, x, y, sc, col):
    rrect(d, x - 15 * sc, y - 38 * sc, x + 15 * sc, y - 24 * sc, 6 * sc, outline=(30, 40, 50), w=5 * sc)
    rrect(d, x - 28 * sc, y - 28 * sc, x + 28 * sc, y + 28 * sc, 10 * sc, fill=col)
    line(d, [(x - 20 * sc, y + 8 * sc), (x + 20 * sc, y + 8 * sc)], mix(col, DARK, .35), 4 * sc)


def big_arrow(d, cx, cy, sc, direction, col=ACC):
    if sc <= .02: return
    dx = direction
    pts = [(cx - dx * 130 * sc, cy - 34 * sc), (cx + dx * 10 * sc, cy - 34 * sc), (cx + dx * 10 * sc, cy - 80 * sc),
           (cx + dx * 130 * sc, cy), (cx + dx * 10 * sc, cy + 80 * sc), (cx + dx * 10 * sc, cy + 34 * sc), (cx - dx * 130 * sc, cy + 34 * sc)]
    d.polygon([(P(x + 8), P(y + 10)) for x, y in pts], fill=(6, 8, 18))
    d.polygon([(P(x), P(y)) for x, y in pts], fill=col)


def diverter(d, side, u):
    """Striped paddle swinging out from the belt edge. side=+1 pivot on the right (pushes left)."""
    px, py = (790 if side > 0 else 150), 1010
    a = math.radians(180 + 40 * u) if side > 0 else math.radians(-40 * u)
    ex, ey = px + 300 * math.cos(a), py + 300 * math.sin(a)
    line(d, [(px, py), (ex, ey)], (20, 20, 20), 34)
    for k in range(5):
        f0, f1 = k / 5, (k + .5) / 5
        line(d, [(px + (ex - px) * f0, py + (ey - py) * f0), (px + (ex - px) * f1, py + (ey - py) * f1)], ACC, 26)
    circ(d, px, py, 24, fill=(90, 96, 120))


def drivers_seat(d, x, y, sc):
    rrect(d, x - 50 * sc, y - 120 * sc, x + 40 * sc, y + 10 * sc, 20 * sc, fill=(150, 40, 60))
    rrect(d, x - 60 * sc, y, x + 80 * sc, y + 50 * sc, 16 * sc, fill=(170, 50, 72))
    line(d, [(x + 70 * sc, y + 50 * sc), (x + 90 * sc, y + 130 * sc)], (60, 60, 70), 12 * sc)
    line(d, [(x + 100 * sc, y - 10 * sc), (x + 120 * sc, y + 40 * sc)], (60, 60, 70), 10 * sc)
    circ(d, x + 112 * sc, y - 34 * sc, 48 * sc, outline=(40, 40, 50), w=12 * sc)
    line(d, [(x + 112 * sc, y - 34 * sc), (x + 112 * sc, y + 10 * sc)], (40, 40, 50), 8 * sc)


def clock(d, cx, cy, r, t, speed=8.):
    circ(d, cx + 8, cy + 10, r, fill=(6, 8, 18))
    circ(d, cx, cy, r, fill=WHITE, outline=RED, w=12)
    for k in range(12):
        a = k * math.pi / 6
        line(d, [(cx + r * .78 * math.cos(a), cy + r * .78 * math.sin(a)), (cx + r * .9 * math.cos(a), cy + r * .9 * math.sin(a))], DARK, 6)
    a1 = t * speed; a2 = t * speed / 12
    line(d, [(cx, cy), (cx + r * .75 * math.cos(a1), cy + r * .75 * math.sin(a1))], DARK, 8)
    line(d, [(cx, cy), (cx + r * .5 * math.cos(a2), cy + r * .5 * math.sin(a2))], DARK, 12)
    circ(d, cx, cy, 12, fill=RED)


def soccer(d, cx, cy, r, t, mood="suspicious"):
    circ(d, cx + 10, cy + 14, r, fill=(6, 8, 18))
    circ(d, cx, cy, r, fill=WHITE, outline=(40, 40, 50), w=6)
    rot = t * .8
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        px, py = cx + r * .78 * math.cos(a), cy + r * .78 * math.sin(a)
        pts = [(px + r * .2 * math.cos(a + j * 2 * math.pi / 5), py + r * .2 * math.sin(a + j * 2 * math.pi / 5)) for j in range(5)]
        d.polygon([(P(x), P(y)) for x, y in pts], fill=(40, 40, 52))
    sface(d, cx, cy + 4, r / 260, mood, (0, 0), t)


def camera_icon(d, x, y, sc, aim):
    a = math.atan2(aim[1] - y, aim[0] - x)
    rrect(d, x - 34 * sc, y - 22 * sc, x + 34 * sc, y + 22 * sc, 8 * sc, fill=(50, 56, 80), outline=(150, 160, 200), w=3 * sc)
    circ(d, x + 30 * sc * math.cos(a), y + 30 * sc * math.sin(a), 16 * sc, fill=DARK, outline=CYAN, w=4 * sc)
    circ(d, x - 22 * sc, y - 12 * sc, 5 * sc, fill=RED)


def xray_case(d, lt, dur, reveal):
    panel(d, 120, 460, 960, 1130)
    label(d, "X-RAY", 150, 500, 34, CYAN, anchor="lm")
    x0, y0, x1, y1 = 250, 600, 830, 1060
    rrect(d, 490, 540, 590, 610, 20, outline=CYAN, w=7)
    rrect(d, x0, y0, x1, y1, 50, outline=CYAN, w=8)
    bar = x0 + (x1 - x0) * reveal
    O = (255, 170, 70); G = (120, 255, 170); B = (110, 170, 255)
    if bar > 330:  # socks
        for k, ox in enumerate((300, 380)):
            pts = [(ox, 650), (ox + 50, 650), (ox + 50, 840), (ox + 110, 840), (ox + 110, 900), (ox, 900)]
            d.polygon([(P(x), P(y + k * 20)) for x, y in pts], fill=mix(DARK, O, .6), outline=O)
    if bar > 560:  # toothbrush
        rrect(d, 520, 660, 548, 960, 12, fill=mix(DARK, B, .6), outline=B, w=3)
        for k in range(6): line(d, [(512, 668 + k * 12), (556, 668 + k * 12)], WHITE, 4)
    if bar > 760:  # rubber duck
        d.ellipse([P(610), P(860), P(790), P(990)], fill=mix(DARK, G, .55), outline=G, width=P(4))
        circ(d, 740, 820, 52, fill=mix(DARK, G, .55), outline=G, w=4)
        d.polygon([(P(785), P(815)), (P(830), P(830)), (P(785), P(845))], fill=ACC)
        circ(d, 752, 808, 8, fill=WHITE)
    if reveal < 1:
        line(d, [(bar, y0 - 20), (bar, y1 + 20)], CYAN, 8)
        circ(d, bar, y0 - 20, 10, fill=CYAN)


def hook_pose(d, t, u, mood="shock", phase=None):
    """Frame-0 composition: suitcase landing on the belt. u=0 is the frame-0 pose (mid-drop)."""
    belt(d, t, phase=phase)
    y = BY - 75 * (1 - u)
    tag = suitcase(d, BX, y, 1.0, mood, t)
    if u < .95: speedlines(d, BX, y - 200, 120, -math.pi / 2, WHITE, 4, 120)
    raccoon(d, RX, RY, .72, "shock" if mood == "shock" else "neutral", t)
    return tag


# ---------------- scenes ----------------
HEAD = ["POV: YOU'RE A SUITCASE", "POV: NOBODY'S DRIVING", "ONE WRINKLE...", "YOUR LICENSE PLATE", "EVERY ANGLE",
        "THE COMPUTER STEERS", "LEFT", "LEFT", "RIGHT", "SECURITY SCAN", "CLEAR?", "KEEP ROLLING",
        "NOW, THAT WRINKLE", "CRUMPLED TAG?", "CAN'T READ YOU", "OFF TO A HUMAN", "DELAY",
        "ONE AIRLINE. ONE AIRPORT.", "KEEP THAT TAG FLAT", "TOMORROW", "CASE CRACKED", "NEXT BAG UP..."]


# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'WHERE DOES YOUR', 'SUITCASE GO?'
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
        hook_pose(d, t, ease(seg(lt, 0, .25)))
        s = back(seg(lt, .06, .3))
        if s > .02: label(d, "POV", 470, 600, 230 * s, ACC, 12)
    elif i == 1:
        belt(d, t)
        drivers_seat(d, 160, 800, 1.0)
        s = back(seg(lt, .7, 1.0))
        if s > .02:
            label(d, "?", 215, 600, 150 * s, WHITE, 8)
            rrect(d, 60, 960, 330, 1020, 14, fill=DARK, outline=RED, w=4)
            label(d, "DRIVER: NONE", 195, 990, 30, RED)
        look = (-1, 0) if (lt % 1.2) < .6 else (1, 0)
        suitcase(d, BX + 20, BY, 1.0, "suspicious", t, look=look)
        raccoon(d, RX, RY, .72, "neutral", t)
    elif i == 2:
        belt(d, t)
        tag = suitcase(d, BX, BY, 1.0, "shock" if lt > .9 else "suspicious", t, crumple=.25 * seg(lt, .8, 1.3))
        circ(d, tag[0], tag[1], 90 + 8 * math.sin(lt * 10), outline=CYAN, w=7)
        s = back(seg(lt, .3, .7))
        if s > .02:
            ix, iy, ir = 270, 680, 170 * s
            line(d, [(tag[0] - 60, tag[1] - 40), (ix + ir * .7, iy + ir * .5)], CYAN, 6)
            circ(d, ix, iy, ir + 10, fill=CYAN); circ(d, ix, iy, ir, fill=(14, 20, 40))
            if s > .8: tag_big(d, ix, iy + 10, .5, crumple=.35 * seg(lt, .8, 1.4), t=t)
            if lt > 1.4: label(d, "!", ix + 140, iy - 120, 120 * back(seg(lt, 1.4, 1.65)), RED, 8)
        raccoon(d, RX, RY, .72, "shock" if lt > 1.4 else "neutral", t)
    elif i == 3:
        s = back(seg(lt, 0, .3))
        cx, cy = 500, 760
        rrect(d, cx - 255 * s, cy - 300 * s, cx + 255 * s, cy + 300 * s, 36, outline=(70, 110, 200), w=18)
        for sx_, sy_ in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            circ(d, cx + sx_ * 220 * s, cy + sy_ * 265 * s, 12 * s, fill=(200, 210, 230))
        if s > .3: tag_big(d, cx, cy, .9 * s, t=t)
        p = back(seg(lt, .35, .6))
        if p > .02: label(d, "LICENSE PLATE", cx, 1120, 64 * p, ACC, 7)
        # scanning shine across the barcode
        sx = cx - 160 + 320 * ((lt * 1.2) % 1)
        line(d, [(sx, cy - 50), (sx, cy + 175)], (255, 255, 255), 6)
        raccoon(d, RX + 15, RY, .7, "neutral", t, glass=True)
    elif i == 4:
        belt(d, t, shade=.2)
        heads = arch(d)
        happy = lt > 1.75
        tag = suitcase(d, BX, BY, 1.0, "happy" if happy else "suspicious", t, look=(0, -1))
        if not happy: lasers(d, heads[:3 + min(5, int(lt / .25))], tag, t)
        else:
            lasers(d, heads, tag, t, col=GREEN)
            s = back(seg(lt, 1.75, 1.95))
            label(d, "BEEP", 480, 720, 140 * s, GREEN, 9)
            circ(d, tag[0], tag[1], 54 * s, fill=GREEN); check(d, tag[0], tag[1], 56, DARK, seg(lt, 1.8, 2.0))
        raccoon(d, RX + 20, RY + 10, .66, "happy" if happy else "neutral", t)
    elif i == 5:
        rrect(d, 230, 480, 850, 920, 30, fill=PANEL, outline=PANEL2, w=8)
        rrect(d, 258, 506, 822, 892, 22, fill=DARK)
        on = ease(seg(lt, 0, .2))
        if on > .5: face(d, 540, 610, "happy" if lt > .7 else "neutral", (0, 0), t)
        nodes = [(300, 830), (420, 830), (520, 770), (520, 870), (640, 740), (640, 800), (760, 770)]
        for a, b in [(0, 1), (1, 2), (1, 3), (2, 4), (2, 5), (4, 6)]:
            line(d, [nodes[a], nodes[b]], mix(PANEL2, CYAN, on * .6), 7)
        path = [nodes[0], nodes[1], nodes[2], nodes[4], nodes[6]]
        u = (lt * 1.1) % 1 * (len(path) - 1); k = min(len(path) - 2, int(u)); f = u - k
        px = path[k][0] + (path[k + 1][0] - path[k][0]) * f; py = path[k][1] + (path[k + 1][1] - path[k][1]) * f
        circ(d, px, py, 16, fill=ACC)
        rrect(d, 505, 920, 575, 985, 8, fill=PANEL2); rrect(d, 420, 985, 660, 1012, 12, fill=PANEL2)
        suitcase(d, 215, 1110, .45, "suspicious", t, look=(1, -1), swing=False)
        raccoon(d, RX, RY, .7, "neutral", t)
    elif i in (6, 7, 8):
        dirn = -1 if i < 8 else 1
        u = ease(seg(lt, 0, .3))
        belt(d, t * (1.6 if i == 8 and lt > .55 else 1), vx=470 + dirn * 250 * u)
        diverter(d, -dirn, u)
        rattle = 6 * math.sin(lt * 60) if (i == 8 and lt > .55) else 0
        suitcase(d, BX + dirn * 70 * u + rattle, BY + 35, .95, "shock" if i == 8 else "suspicious", t, look=(dirn, 0))
        big_arrow(d, 470 + dirn * 130, 560, back(seg(lt, 0, .2)), dirn)
        word = "RIGHT!" if i == 8 else "LEFT!"
        label(d, word, 470 - dirn * 40, 700, 120 * back(seg(lt, .03, .22)), WHITE, 9)
        raccoon(d, RX + 15, RY + 20, .62, "shock" if i == 8 else "happy", t)
    elif i == 9:
        rrect(d, 170, 470, 910, 1080, 34, fill=(70, 80, 110), outline=(120, 130, 170), w=8)
        circ(d, 540, 470, 22, fill=ACC if (int(lt * 6) % 2) else (120, 90, 20))
        label(d, "SECURITY SCAN", 540, 545, 52, WHITE)
        rrect(d, 280, 600, 800, 1080, 24, fill=(12, 14, 26))
        u = ease(seg(lt, 0, dur))
        sc = 1.0 - .45 * u
        suitcase(d, 540, 1005 - 120 * u, sc, "suspicious", t, swing=False)
        for k in range(9):  # curtain strips
            x = 290 + k * 57
            rrect(d, x, 610, x + 50, 610 + 230 * (1 - .4 * u * (k % 2)), 6, fill=(30, 36, 60))
        sy = 640 + ((lt * 600) % 420)
        line(d, [(290, sy), (790, sy)], CYAN, 6)
        raccoon(d, RX + 25, RY + 15, .62, "neutral", t)
    elif i == 10:
        xray_case(d, lt, dur, ease(seg(lt, 0, dur * .9)))
        raccoon(d, RX + 25, RY + 20, .6, "neutral", t, glass=True)
    elif i == 11:
        xray_case(d, lt, dur, 1.0)
        stamp(d, "CLEAR", 540, 820, 130, GREEN, back(seg(lt, 0, .22)))
        raccoon(d, RX + 25, RY + 20, .6, "happy", t)
    elif i == 12:
        tag_big(d, 540, 800, .85, crumple=.18, t=t)
        circ(d, 540, 800, 300, outline=mix(BG_TOP, CYAN, .7), w=8)
        burst(d, 540, 520, 300 * seg(lt, .3, .8), mix((0, 0, 0), PINK, .6), 14, lt)
        raccoon(d, RX + 20, RY + 10, .66, "neutral", t, glass=True)
    elif i == 13:
        c = ease(seg(lt, 0, .45))
        tag_big(d, 600, 760, .85, crumple=.18 + .82 * c, t=t)
        suitcase(d, 220, 1110, .5, "shock", t, crumple=c, swing=False)
        if lt > .3: label(d, "CRUNCH", 600, 1100, 100 * back(seg(lt, .3, .5)), RED, 8)
    elif i == 14:
        belt(d, t, shade=.25)
        heads = arch(d)
        tag = suitcase(d, BX, BY, 1.0, "shock", t, crumple=1.0)
        lasers(d, heads, tag, t, col=RED, flicker=True)
        s = back(seg(lt, .1, .3))
        if s > .02: xmark(d, tag[0], tag[1], 110 * s)
        if lt > .35: label(d, "CAN'T READ", 480, 720, 110 * back(seg(lt, .35, .55)), RED, 9)
        raccoon(d, RX + 20, RY + 10, .66, "angry", t)
    elif i in (15, 16):
        # side belt to the manual-read desk
        rrect(d, 40, 1060, 760, 1150, 16, fill=(34, 40, 58), outline=(90, 100, 130), w=5)
        ph = (t * 3) % 1
        for k in range(12):
            x = 40 + ((k + ph) / 12) * 720
            line(d, [(x, 1066), (x, 1144)], (110, 120, 150), 6)
        u = ease(seg(lt, 0, dur * .8)) if i == 15 else 1
        cx = 180 + 330 * u
        suitcase(d, cx, 940, .7, "shock" if i == 15 else "closed", t, crumple=1.0, swing=False)
        raccoon(d, 830, 950, .72, "neutral", t, glass=(i == 16))
        rrect(d, 700, 1030, 960, 1170, 14, fill=(110, 66, 34), outline=(80, 46, 22), w=5)
        rrect(d, 650, 650, 950, 715, 14, fill=DARK, outline=ACC, w=5)
        label(d, "MANUAL READ", 800, 683, 34, ACC)
        if i == 15:
            a = seg(lt, 0, .6)
            for k in range(3):
                x = 220 + k * 130 + 40 * a
                arrowhead(d, x, 820, 0, 34, mix(BG_TOP, ACC, .9 - .25 * k))
        else:
            clock(d, 300, 600, 120, t, 14)
            label(d, "DELAY", 330, 820, 120 * back(seg(lt, 0, .22)), RED, 9)
            if lt > .2: label(d, "z", 590, 790 - 20 * math.sin(lt * 6), 60, WHITE, 5)
    elif i == 17:
        label(d, "ATLANTA  ·  BUSY DAY", 440, 470, 40, MUTED)
        cols, rows = 8, 6
        prog = ease(seg(lt, 0, dur * .8)); n = int(prog * cols * rows + .001)
        pal = [TEAL, PINK, ACC, CYAN, GREEN, (180, 130, 255), ORANGE]
        for k in range(cols * rows):
            r_, c_ = divmod(k, cols)
            if k >= n: break
            x = 130 + c_ * 74; y = 560 + r_ * 76
            p = seg(lt, k / (cols * rows) * dur * .8, k / (cols * rows) * dur * .8 + .15)
            mini_case(d, x, y, back(p), pal[(k * 3) % 7])
        val = int(100000 * ease(seg(lt, .1, dur - .35)))
        txt = f"{val:,}" + ("+" if val >= 100000 else "")
        pop = 1 + .25 * math.exp(-(lt - (dur - .35)) * 10) if lt > dur - .35 else 1
        label(d, txt, 430, 1080, 118 * pop, ACC if val >= 100000 else WHITE, 8)
        label(d, "BAGS", 430, 1175, 52, WHITE, 6)
        raccoon(d, RX + 20, RY - 20, .62, "shock" if lt > dur * .5 else "neutral", t)
    elif i == 18:
        c = 1 - ease(seg(lt, .1, .8))
        tag_big(d, 480, 760, .8, crumple=c, t=t)
        y = 520 + 500 * ease(seg(lt, .1, .8))
        iron = [(330, y), (630, y), (660, y + 70), (300, y + 70)]
        d.polygon([(P(x), P(yy)) for x, yy in iron], fill=(200, 210, 230), outline=(90, 100, 130))
        rrect(d, 400, y - 60, 560, y, 20, outline=(90, 100, 130), w=14)
        if lt > .8:
            s = back(seg(lt, .8, 1.0))
            for k in range(6):
                a = k * math.pi / 3 + lt * 2
                circ(d, 480 + 230 * math.cos(a), 760 + 280 * math.sin(a), 12 * s, fill=ACC)
            circ(d, 660, 1000, 60 * s, fill=GREEN); check(d, 660, 1000, 64, DARK, seg(lt, .85, 1.05))
        raccoon(d, RX + 20, RY + 10, .66, "happy", t)
    elif i == 19:
        rrect(d, 120, 450, 960, 1160, 34, fill=(24, 30, 56), outline=ACC, w=6)
        bx_ = 540 + 30 * math.sin(lt * 2.5)
        soccer(d, bx_, 830, 120, t, "suspicious")
        for k in range(7):
            a = math.radians(205 + k * 21.7)
            x, y = 540 + 330 * math.cos(a), 840 + 300 * math.sin(a)
            p = seg(lt, k * .12, k * .12 + .2)
            if p <= 0: continue
            if (int(lt * 10) + k) % 2: line(d, [(x, y), (bx_, 830)], mix((24, 30, 56), CYAN, .5), 3)
            camera_icon(d, x, y, back(p), (bx_, 830))
        label(d, "CAN A BALL FOOL", 540, 1010, 52, WHITE, 5)
        label(d, "7 CAMERAS?", 540, 1085, 74 * back(seg(lt, .9, 1.15)), ACC, 7)
    elif i == 20:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 21:
        # loop: next bag drops onto the belt and lands in the frame-0 pose
        frac = (R.TOTAL * 2.2) % 1 / 14
        ph = t * 2.2 - frac * 14 * seg(lt, 0, dur) / 14 * 14
        ph = t * 2.2 - ((R.TOTAL * 2.2) % (1)) * seg(lt, 0, dur)
        v = ease(seg(lt, 0, dur))
        belt(d, t, phase=ph)
        y = BY - 75 - 520 * (1 - v)
        suitcase(d, BX, y, 1.0, "shock" if v > .6 else "happy", t)
        speedlines(d, BX, y - 200, 120, -math.pi / 2, WHITE, 4, 120)
        raccoon(d, RX, RY, .72, "shock" if v > .6 else "happy", t)


FLASH = {4, 11, 14, 20}
PUNCH = {0: .1, 1: .04, 2: .05, 3: .07, 4: .05, 5: .05, 6: .08, 7: .08, 8: .1, 9: .05, 10: .05, 11: .1, 12: .08, 13: .1,
         14: .1, 15: .05, 16: .1, 17: .04, 18: .06, 19: .06, 20: .1}
SHAKE = [(0, .24, .35), (8, .55, .4), (13, .05, .4), (14, .1, .35), (16, 0, .3)]
FLASH_AT = {4: 1.75}


def lock(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 185 * sc, cy - 44 * sc, cx + 185 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 133 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "THE WRINKLE", cx + 28 * sc, cy, 36 * sc, WHITE)


def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 3 <= i <= 11: lock(d, 290, 365, .85 + .04 * math.sin(t * 6))
    if i == 2 and lt > dur - .55:
        u = ease(seg(lt, dur - .55, dur)); lock(d, 540 + (290 - 540) * u, 640 + (365 - 640) * u, 1.6 - .75 * u)
    if i == 12:
        u = ease(seg(lt, 0, .45)); lock(d, 290 + 250 * u, 365 + 105 * u, .85 + .45 * u, unlock=ease(seg(lt, .3, .6)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i in FLASH_AT and lt >= FLASH_AT[i]: z += .06 * math.exp(-(lt - FLASH_AT[i]) * 9)
    if i == 21: z = 1 + .03 * ease(seg(lt, dur - .5, dur)) * 0
    if i == 17:
        k = int(lt / .25); z += .012 * math.exp(-(lt - k * .25) * 14)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    fl = None
    if i in FLASH and i not in FLASH_AT and lt < .1: fl = .5 * (1 - lt / .1)
    if i in FLASH_AT and 0 <= lt - FLASH_AT[i] < .1: fl = .45 * (1 - (lt - FLASH_AT[i]) / .1)
    if fl: img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), fl)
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
def boing():
    n = int(.5 * SR); tt = np.arange(n) / SR; f = 300 + 120 * np.sin(2 * np.pi * 9 * tt) * np.exp(-tt * 4)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5) * .7
def rattle():
    n = int(.45 * SR); out = np.zeros(n)
    for k in range(14):
        at = int(k * .032 * SR); x = R.tone(1800 + 300 * (k % 3), .03, .008) + R.onepole(R.noise(.03, .006), .6) * .5
        e = min(n, at + len(x)); out[at:e] += x[:e - at] * (1 - k / 18)
    return out
def hum():
    n = int(.9 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * 120 * tt) * .5 + np.sin(2 * np.pi * 240 * tt) * .3) * np.minimum(1, tt / .08) * np.minimum(1, (.9 - tt) / .2) * .6
def crumple():
    n = int(.35 * SR); out = np.zeros(n); rnd = np.random.default_rng(4)
    for k in range(9):
        at = int(rnd.uniform(0, .3) * SR); x = R.onepole(R.noise(.04, .01), .8)
        e = min(n, at + len(x)); out[at:e] += x[:e - at] * rnd.uniform(.4, 1)
    return out
def scanbeep(): return (R.tone(2600, .12, .05) + R.tone(3900, .12, .03) * .4) * .6
R.SFX.update({"jingle": jingle, "beep": beep, "boing": boing, "rattle": rattle, "hum": hum, "crumple": crumple, "scanbeep": scanbeep})
R.GAIN.update({"jingle": .45, "beep": .25, "boing": .4, "rattle": .35, "hum": .22, "crumple": .45, "scanbeep": .35})
R.EVENTS.clear()
R.EVENTS.update({0: [], 1: [(.7, "pop")], 2: [(.3, "pop"), (2.62, "whoosh")], 3: [(0, "pop")],
                 4: [(0, "zap"), (1.8, "scanbeep"), (1.95, "ding")], 5: [(0, "pop")],
                 6: [(0, "whoosh")], 7: [(0, "whoosh")], 8: [(0, "whoosh"), (.56, "rattle")],
                 9: [(0, "hum")], 10: [(0, "tick"), (.25, "tick")], 11: [(0, "ding")], 12: [(0, "pop"), (.35, "boom")],
                 13: [(0, "crumple")], 14: [(0, "buzz")], 15: [(0, "whoosh")], 16: [(0, "boing")],
                 17: [(k * .2, "tick") for k in range(21)] + [(4.34, "kaching")], 18: [(0, "whoosh"), (.85, "ding")],
                 19: [(0, "whoosh")] + [(k * .12, "pop") for k in range(7)], 20: [(.1, "jingle")], 21: [(0, "whoosh")]})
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
