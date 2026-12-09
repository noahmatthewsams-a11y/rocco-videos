"""Episode 8 - Myth Court: Can a photo unlock your phone?  Built from episode_example_claw.py.
Reuses rocco_engine (background, captions, camera, encoding, audio mixer) and replaces the scenes,
props and sound cues.  Run: python3 episodes/ep08_photo_unlock.py <dir> [stills]"""
import math, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (raccoon, stamp, P, ease, back, mix, seg, rrect, circ, line, label, arrowhead, arc, speedlines,
                          burst, panel, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE,
                          MUTED, DARK, PANEL, PANEL2, BG_TOP)

IR = (255, 70, 110)  # "invisible" dots drawn as glowing pink-red

# ---------------- props ----------------
def pface(d, cx, cy, s, mood="neutral", t=0., look=(0, 0)):
    """Scaled version of the channel's machine face (same style as R.face)."""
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
            if mood == "suspicious": rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * .15, 6 * s, fill=(22, 30, 52))
            if mood == "angry": line(d, [(cx + sd * ex - sd * 46 * s, ey - 54 * s), (cx + sd * ex + sd * 34 * s, ey - 30 * s)], RED, 12 * s)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "angry": arc(d, cx, my + 28 * s, 46 * s, 200, 340, RED, 10 * s)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], CYAN, 9 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

def padlock(d, x, y, s, opn=0., col=ACC):
    lift = 22 * s * opn
    arc(d, x + 10 * s * opn, y - 8 * s - lift, 19 * s, 180, 360, col, 8 * s)
    line(d, [(x - 19 * s, y - 8 * s), (x - 19 * s, y + 2 * s)], col, 8 * s) if opn < .3 else None
    rrect(d, x - 28 * s, y - 6 * s, x + 28 * s, y + 34 * s, 8 * s, fill=col)
    circ(d, x, y + 12 * s, 6 * s, fill=DARK)

def phone(d, cx, cy, w, h, mood="neutral", t=0., look=(0, 0), opn=None, lockcol=ACC, proj=0., screen=None, fs=None, glow=None):
    """Generic smartphone mascot (no brand marks). opn: None = no lock icon, else 0 closed .. 1 open."""
    x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2
    if glow: rrect(d, x0 - 16, y0 - 16, x1 + 16, y1 + 16, w * .16 + 16, fill=glow)
    rrect(d, x0 + 12, y0 + 16, x1 + 12, y1 + 16, w * .16, fill=(6, 8, 18))
    rrect(d, x0, y0, x1, y1, w * .16, fill=(70, 82, 120), outline=(120, 136, 180), w=max(3, w * .018))
    rrect(d, x0 + w * .06, y0 + w * .06, x1 - w * .06, y1 - w * .06, w * .12, fill=screen or DARK)
    nx = cx; ny = y0 + w * .12
    rrect(d, nx - w * .17, ny - w * .035, nx + w * .17, ny + w * .035, w * .035, fill=(2, 4, 10))
    circ(d, nx + w * .09, ny, w * .02, fill=(60, 90, 160))
    if proj > 0:  # dot projector glow
        circ(d, nx - w * .09, ny, w * .03 * (1 + .4 * proj), fill=mix((40, 10, 20), IR, proj))
    if fs is None: fs = w / 400
    if mood: pface(d, cx, cy + h * .06, fs, mood, t, look)
    if opn is not None: padlock(d, cx, y0 + h * .2, w / 330, opn, lockcol)

def photo(d, cx, cy, s=1.0, t=0.):
    """A printed 'photo' of Inspector Rocco (paper card)."""
    rrect(d, cx - 118 * s + 10, cy - 145 * s + 14, cx + 118 * s + 10, cy + 145 * s + 14, 10 * s, fill=(6, 8, 18))
    rrect(d, cx - 118 * s, cy - 145 * s, cx + 118 * s, cy + 145 * s, 10 * s, fill=(246, 244, 236))
    rrect(d, cx - 102 * s, cy - 129 * s, cx + 102 * s, cy + 96 * s, 4 * s, fill=(150, 196, 230))
    raccoon(d, cx - 8 * s, cy + 8 * s, .52 * s, "happy", t)
    label(d, "PRINTED", cx, cy + 121 * s, 26 * s, (120, 116, 110))

def mini_phone(d, x, y, s, red=0.):
    col = mix((70, 82, 120), RED, red)
    rrect(d, x - 32 * s, y - 46 * s, x + 32 * s, y + 46 * s, 10 * s, fill=col)
    rrect(d, x - 26 * s, y - 40 * s, x + 26 * s, y + 40 * s, 8 * s, fill=mix(DARK, (60, 10, 20), red))
    padlock(d, x, y - 6 * s, .62 * s, red, mix(GREEN, ACC, red))

def bench(d):
    rrect(d, 90, 900, 990, 1180, 20, fill=(110, 66, 34))
    for k in range(6): line(d, [(120 + k * 150, 920), (120 + k * 150, 1160)], (90, 52, 26), 8)

def card(d, txt, s, x0=560, x1=950):
    rrect(d, x0, 315, x0 + (x1 - x0) * s, 400, 16, fill=WHITE)
    if s > .6: label(d, txt, (x0 + x1) / 2, 358, 50, DARK)

def sphere_mesh(d, cx, cy, R_, prog, col=IR, flat=False, lt=0.):
    """Dot grid projected on a face (3D bulge) or on flat paper (straight). prog 0..1 = sweep top->bottom."""
    lats = [math.radians(a) for a in range(-60, 61, 15)]
    lons = [math.radians(a) for a in range(-75, 76, 15)]
    def pt(la, lo):
        if flat:
            return cx + R_ * .95 * lo / math.radians(75), cy + R_ * .9 * la / math.radians(60)
        return cx + R_ * math.cos(la) * math.sin(lo), cy + R_ * math.sin(la) - .28 * R_ * math.cos(la) * math.cos(lo)
    shown = [la for k, la in enumerate(lats) if k / (len(lats) - 1) <= prog * 1.05]
    for la in shown:
        line(d, [pt(la, lo) for lo in lons], mix((40, 10, 30), col, .55), 3)
    if prog > .3:
        for lo in lons:
            pts = [pt(la, lo) for la in shown]
            if len(pts) > 1: line(d, pts, mix((40, 10, 30), col, .35), 2)
    for la in shown:
        for lo in lons:
            x, y = pt(la, lo)
            tw = .7 + .3 * math.sin(lt * 14 + x * .05 + y * .03)
            circ(d, x, y, 6 * tw, fill=col)

RX, RY = 800, 1060
PX, PY, PW, PH = 330, 700, 380, 640   # hero phone

# ---------------- scenes ----------------
HEAD = ["A PHOTO UNLOCKED IT", "YOURS MIGHT TOO", "MYTH COURT", "PHONES THAT SEE FLAT", "THE 2023 TEST",
        "PAPER FACE.", "UNLOCKED.", "PHONES THAT SEE DEPTH", "THOUSANDS OF DOTS", "A PHOTO?", "NO DEPTH",
        "DENIED.", "THE VERDICT", "PARTLY TRUE", "SO... YOURS?", "DEPENDS ON THE PHONE", "NEXT MONDAY'S CASE",
        "VOTE BELOW", "CASE CRACKED", "SMILE..."]

PH_X0, PH_X1, PH_Y = 870, 720, 600   # photo flight: frame-0 x -> resting x

def hook_pose(d, t, u, mood="suspicious", opn=0., rmood="happy"):
    """u = 0 is the frame-0 pose (photo mid-flight at the right)."""
    phone(d, PX, PY, PW, PH, mood, t, (1, 0), opn=opn, lockcol=RED if opn > .5 else ACC)
    x = PH_X0 + (PH_X1 - PH_X0) * u
    photo(d, x, PH_Y, .95, t)
    if u < .98: speedlines(d, x + 40, PH_Y, 110, math.pi, WHITE, 3, 120)
    raccoon(d, RX + 20, RY + 30, .85, rmood, t)

# ---------------- house opener (channel standard since Ep. 3) ----------------
QL1, QL2 = 'CAN A PRINTED PHOTO', 'UNLOCK A PHONE?'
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
        u = ease(seg(lt, 0, .55)); opn = ease(seg(lt, .65, .95))
        hook_pose(d, t, u, "suspicious" if lt < .65 else "shock", opn, "happy" if lt < .65 else "shock")
        if lt > .7:
            s = back(seg(lt, .7, 1.0))
            rrect(d, PX - 170 * s, 1080 - 50 * s, PX + 170 * s, 1080 + 50 * s, 20, fill=(30, 6, 14), outline=RED, w=10)
            label(d, "UNLOCKED", PX, 1080, 62 * s, RED)
    elif i == 1:
        phone(d, cx, 650, 380, 600, "suspicious" if lt < .5 else "shock", t, (math.sin(lt * 6), 0), opn=0)
        for k in range(3):
            yy = 470 + k * 120 + 10 * math.sin(lt * 7 + k)
            label(d, "?", 140 + k * 15, yy, 90 * back(seg(lt, k * .12, k * .12 + .3)), ACC, 6)
            label(d, "?", 940 - k * 15, yy + 60, 90 * back(seg(lt, .2 + k * .12, .2 + k * .12 + .3)), ACC, 6)
    elif i == 2:
        bench(d)
        stamp(d, "MYTH COURT", 540, 560, 120, ACC, back(seg(lt, 0, .3)))
        g = 1.0 if lt < 1.3 else 1 - ease(seg(lt, 1.3, 1.4))
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=g)
    elif i == 3:
        card(d, "EXHIBIT A", back(seg(lt, 0, .3)))
        rocx, rocy = RX, RY
        phone(d, 300, 780, 320, 560, None, t, screen=(18, 26, 46))
        # camera sight lines to Rocco
        p = ease(seg(lt, .2, .7))
        for k, oy in enumerate((-60, 0, 60)):
            x1 = 300 + 26 + (rocx - 300 - 26) * p; y1 = 540 + (rocy - 120 + oy - 540) * p
            line(d, [(326, 540), (x1, y1)], mix(BG_TOP, CYAN, .6), 4)
        # flat copy on the screen
        s = back(seg(lt, .6, .9))
        if s > .05:
            rrect(d, 300 - 110 * s, 720 - 130 * s, 300 + 110 * s, 720 + 130 * s, 8, fill=(150, 196, 230))
            if s > .7: raccoon(d, 300 - 6, 740, .5 * s, "neutral", t)
            label(d, "2D", 300, 940, 90 * back(seg(lt, .9, 1.2)), CYAN, 6)
        raccoon(d, rocx, rocy, .95, "neutral", t, glass=True)
    elif i == 4:
        rows, cols = 6, 8
        reds = [3, 6, 9, 12, 14, 17, 20, 22, 25, 27, 30, 32, 35, 37, 40, 42, 44, 46, 47]
        step = 2.9 / 19
        nred = 0
        for k in range(48):
            r_, c_ = divmod(k, cols); x = 150 + c_ * 111; y = 470 + r_ * 110
            p = seg(lt, k * .02, k * .02 + .2)
            if p <= 0: continue
            red = 0.
            if k in reds:
                j = reds.index(k); rp = seg(lt, 1.3 + j * step, 1.3 + j * step + .12); red = rp
                if rp > .5: nred += 1
            mini_phone(d, x, y, back(p) * .95, red)
        if lt > 1.2:
            label(d, f"UNLOCKED: {nred} OF 48", 540, 1150, 66 * (1 + .2 * math.exp(-((lt - 1.3) % step) * 14) if nred < 19 else 1), RED if nred else WHITE, 6)
        if lt > 4.3: stamp(d, "19 OF 48", 540, 745, 110, RED, back(seg(lt, 4.3, 4.6)))
    elif i == 5:
        s = back(seg(lt, 0, .3))
        photo(d, 540, 720, 1.5 * s, t)
        label(d, "PAPER FACE.", 540, 1150, 120 * back(seg(lt, .15, .4)), WHITE, 8)
        raccoon(d, RX + 60, RY + 40, .7, "shock", t) if False else None
    elif i == 6:
        phone(d, 400, 720, 400, 660, "shock", t, opn=ease(seg(lt, 0, .3)), lockcol=RED, glow=mix(BG_TOP, RED, .35))
        photo(d, 800, 600, .8, t)
        s = back(seg(lt, .05, .3))
        label(d, "UNLOCKED.", 540, 1150, 130 * s, RED, 8)
        if lt > .6:  # alarm flashes in the sound-only beat
            if int(lt * 8) % 2 == 0: circ(d, 400, 330 + 60, 0)
            for k in range(2):
                a = (lt * 8 + k) % 2
                arc(d, 400, 720, 360 + 40 * a, 200, 340, mix(BG_TOP, RED, 1 - a / 2), 8)
    elif i == 7:
        card(d, "EXHIBIT B", back(seg(lt, 0, .3)))
        pr = ease(seg(lt, .3, .8))
        phone(d, 300, 780, 320, 560, "happy", t, proj=pr, fs=.7)
        if pr > 0:
            random.seed(int(t * 20))
            for k in range(26):
                a = random.uniform(-.55, .55) + math.radians(18); dist = random.uniform(80, 520) * pr
                x = 271 + dist * math.cos(a); y = 547 + dist * math.sin(a)
                circ(d, x, y, 5, fill=IR)
        label(d, "DOT PROJECTOR", 300, 1110, 46 * back(seg(lt, .8, 1.1)), IR, 5)
        if lt > 1.4:  # mid-scene beat: scan sweep + "INVISIBLE" tag (keeps the picture moving)
            for k in range(3):
                a = (lt - 1.4) * 1.6 - k * .33
                if 0 < a < 1:
                    arc(d, 271, 547, 90 + 520 * a, -12, 48, mix(BG_TOP, IR, 1 - a), 7)
            u = back(seg(lt, 1.5, 1.8))
            rrect(d, 300 - 170 * u, 1185 - 40 * u, 300 + 170 * u, 1185 + 40 * u, 20, fill=(40, 10, 30), outline=IR, w=5)
            label(d, "INVISIBLE", 300, 1185, 48 * u, WHITE)
        raccoon(d, RX, RY, .95, "shock" if lt > .9 else "neutral", t)
    elif i == 8:
        z = 1 + .06 * ease(seg(lt, 0, dur))
        raccoon(d, 540, 960, 1.55 * z, "closed" if False else "neutral", t)
        hy = 960 - 80 * 1.55 * z
        sphere_mesh(d, 540, hy, 128 * z, ease(seg(lt, .1, 2.0)), IR, lt=lt)
        # little phone projecting from top-left
        phone(d, 160, 520, 150, 260, None, t, proj=1)
        for k in range(5):
            line(d, [(147, 410), (540 - 120 + k * 60, hy - 120 + 40 * (k % 2))], mix(BG_TOP, IR, .35), 3)
        if lt > 2.0:
            s = back(seg(lt, 2.0, 2.3))
            rrect(d, 540 - 160 * s, 1190 - 48 * s, 540 + 160 * s, 1190 + 48 * s, 24, fill=(40, 10, 30), outline=IR, w=6)
            label(d, "3D MAP", 540, 1190, 64 * s, WHITE)
    elif i in (9, 10, 11):
        photo(d, 560, 760, 1.45, t)
        phone(d, 160, 540, 150, 260, None, t, proj=1)
        if i == 9:
            for k in range(5):
                p = ease(seg(lt, 0, .5))
                line(d, [(147, 430), (147 + (420 + k * 60 - 147) * p, 430 + (560 + 40 * k - 430) * p)], mix(BG_TOP, IR, .4), 3)
            label(d, "?", 880, 520, 130 * back(seg(lt, .1, .35)), WHITE, 6)
        else:
            sphere_mesh(d, 552, 720, 160, 1, IR, flat=True, lt=lt)
        if i == 10:
            # depth ruler reads 0
            rrect(d, 840, 470, 900, 1000, 12, fill=DARK, outline=PANEL2, w=4)
            for k in range(8): line(d, [(840, 500 + k * 64), (870, 500 + k * 64)], MUTED, 4)
            yy = 980 - 0 * ease(seg(lt, 0, .3)); line(d, [(830, yy), (910, yy)], RED, 8)
            label(d, "DEPTH: 0", 560, 1150, 84 * back(seg(lt, .05, .3)), RED, 6)
        if i == 11:
            stamp(d, "DENIED.", 560, 760, 130, RED, back(seg(lt, 0, .2)))
            raccoon(d, RX + 50, RY + 40, .75, "happy", t)
    elif i == 12:
        z = 1 + .15 * ease(seg(lt, 0, dur))
        bench(d)
        g = ease(seg(lt, 0, .5)) if lt < 1.36 else 1 - ease(seg(lt, 1.36, 1.44))
        raccoon(d, 540, 930, 1.05 * z, "judge", t, gavel=g)
        for k in range(3): circ(d, 380 + k * 160, 520, 14 + 6 * math.sin(lt * 20 + k), fill=ACC)
    elif i == 13:
        bench(d)
        raccoon(d, 540, 930, 1.05, "judge", t, gavel=0)
        stamp(d, "PARTLY TRUE", 540, 560, 112, ACC, back(seg(lt, 0, .22)))
    elif i == 14:
        burst(d, 540, 760, 420 * seg(lt, .3, .8), mix((0, 0, 0), PINK, .6), 16, lt)
        phone(d, 540, 820, 300, 500, "shock", t, opn=None, fs=.7) if False else None
        raccoon(d, RX + 40, RY + 40, .8, "shock", t, glass=True)
    elif i == 15:
        for k, (x, nm, opn, col, mood) in enumerate([(290, "FLAT CAMERA", 1., RED, "shock"), (790, "DOT PROJECTOR", 0., GREEN, "happy")]):
            s = back(seg(lt, k * .15, k * .15 + .3))
            if s <= .02: continue
            phone(d, x, 700 + 12 * math.sin(lt * 7 + k * 2), 300 * s, 500 * s, mood, t, opn=opn, lockcol=col, proj=float(k), fs=.65 * s)
            label(d, nm, x, 1030, 44 * s, col, 5)
        label(d, "?", 540, 640, 120 * back(seg(lt, .3, .55)) * (1 + .06 * math.sin(lt * 12)), ACC, 7)
    elif i in (16, 17):
        s = back(seg(lt, 0, .3)) if i == 16 else 1
        for k, (x, txt, col) in enumerate([(295, "ELEVATOR\nBUTTON", ACC), (785, "SELF-CHECKOUT\nSCALE", CYAN)]):
            yy = 690 + 18 * math.sin(lt * 8 + k * 3)
            hot = (int((lt + (1.5 if i == 17 else 0)) / .5) % 2) == k
            sc_ = s * (1.08 if hot else .96)
            rrect(d, x - 175 * sc_, yy - 230 * sc_, x + 175 * sc_, yy + 230 * sc_, 26, fill=mix(PANEL, col, .25 if hot else 0), outline=col if hot else PANEL2, w=9 if hot else 5)
            if s > .7:
                if k == 0:  # elevator panel: open <|> and close >|< buttons
                    rrect(d, x - 75, yy - 175, x + 75, yy + 5, 20, fill=(60, 60, 70))
                    for j, sy in enumerate((-125, -45)):
                        circ(d, x, yy + sy, 34, fill=ACC if j else (200, 200, 210))
                        sgn = 1 if j else -1
                        d.polygon([(P(x - 6 - 4), P(yy + sy)), (P(x - 6 - 4 - 16 * sgn), P(yy + sy - 13)), (P(x - 6 - 4 - 16 * sgn), P(yy + sy + 13))], fill=DARK)
                        d.polygon([(P(x + 10), P(yy + sy)), (P(x + 10 + 16 * sgn), P(yy + sy - 13)), (P(x + 10 + 16 * sgn), P(yy + sy + 13))], fill=DARK)
                else:  # checkout scale with a bag on it
                    rrect(d, x - 110, yy - 20, x + 110, yy + 5, 8, fill=(180, 186, 200))
                    rrect(d, x - 20, yy + 5, x + 20, yy + 30, 4, fill=(120, 126, 140))
                    rrect(d, x - 60, yy - 140, x + 60, yy - 22, 10, fill=(240, 236, 226))
                    arc(d, x, yy - 140, 30, 180, 360, (200, 196, 186), 8)
                    rrect(d, x + 50, yy - 205, x + 120, yy - 160, 8, fill=DARK, outline=CYAN, w=3)
                    label(d, "?.??", x + 85, yy - 182, 22, CYAN)
                for j, part in enumerate(txt.split("\n")):
                    label(d, part, x, yy + 75 + j * 54, 36 if len(part) > 9 else 44, col)
        label(d, "VS", 540, 690, 90 * s, WHITE, 7)
        if i == 17:
            for k in range(3):
                yy = 1000 + ((lt * 260 + k * 60) % 180)
                arrowhead(d, 540, yy, math.pi / 2, 40, mix(BG_TOP, ACC, 1 - (yy - 1000) / 180))
    elif i == 18:
        burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
        raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
        label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)
    elif i == 19:
        # loop: photo flies back in from off-screen to its frame-0 position, phone suspicious & locked
        u = ease(seg(lt, 0, dur - .25))
        phone(d, PX, PY, PW, PH, "suspicious" if lt > dur - .9 else "happy", t, (1, 0), opn=0)
        x = 1250 + (PH_X0 - 1250) * u
        photo(d, x, PH_Y, .95, t)
        speedlines(d, x + 40, PH_Y, 110, math.pi, WHITE, 3, 120)
        raccoon(d, RX + 20, RY + 30, .85, "happy", t)

FLASH = {2, 6, 11, 13, 18}
PUNCH = {0: .08, 1: .05, 3: .05, 5: .1, 6: .12, 7: .05, 9: .06, 10: .06, 11: .12, 13: .12, 14: .08, 15: .06, 16: .06, 17: .05, 18: .1}
SHAKE = [(0, .68, .4), (2, 1.36, .35), (6, 0, .45), (11, 0, .4), (13, 0, .35)]

def badge(d, cx, cy, sc, unlock=0.):
    if sc <= .02: return
    rrect(d, cx - 185 * sc, cy - 44 * sc, cx + 185 * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - 133 * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, "YOUR PHONE?", cx + 28 * sc, cy, 36 * sc, WHITE)

BX, BY = 270, 365

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS
    img = R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    scene(i, d, lt, dur, t)
    if 2 <= i <= 13: badge(d, BX, BY, .85 + .04 * math.sin(t * 6))
    if i == 1 and lt > .45:
        s = back(seg(lt, .45, .7)); u = ease(seg(lt, dur - .45, dur))
        badge(d, 540 + (BX - 540) * u, 1070 + (BY - 1070) * u, (1.7 * s) * (1 - u) + .85 * u)
    if i == 14:
        u = ease(seg(lt, 0, .45))
        badge(d, BX + (540 - BX) * u, BY + (720 - BY) * u, .85 + 1.25 * u, unlock=ease(seg(lt, .4, .65)))
    img = img.reduce(S)
    z = 1 + PUNCH.get(i, .03) * math.exp(-lt * 9); sx = sy = 0
    if i == 19: z = 1 + .03 * math.exp(-lt * 9)
    if i == 4:
        step = 2.9 / 19; k = int((lt - 1.3) / step)
        if 0 <= k < 19: z += .022 * math.exp(-(lt - 1.3 - k * step) * 14)
        if lt > 4.3: z += .08 * math.exp(-(lt - 4.3) * 9)
    if i == 8 and lt > 2.0: z += .06 * math.exp(-(lt - 2.0) * 9)
    if i == 7 and lt > 1.5: z += .06 * math.exp(-(lt - 1.5) * 9)
    for si, st, ln in SHAKE:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if i in FLASH and lt < .1 and not (i == 2):
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .5 * (1 - lt / .1))
    if i == 2 and 1.36 <= lt < 1.46:
        img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .45 * (1 - (lt - 1.36) / .1))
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
def gavel():
    wood = R.tone(820, .12, .03) + R.onepole(R.noise(.12, .02), .5) * .6
    return np.pad(wood, (0, int(.5 * SR) - len(wood))) + R.sweep(110, 40, .5, .18) * .8
def drumroll():
    n = int(.85 * SR); out = np.zeros(n); k = 0
    while k * SR / 26 < n:
        at = int(k * SR / 26); x = R.onepole(R.noise(.04, .012), .7); e = min(n, at + len(x))
        out[at:e] += x[:e - at] * (.3 + .7 * k / 22); k += 1
    return out
def jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def unlock():
    c1 = R.tone(2600, .04, .01) + R.onepole(R.noise(.04, .006), .6) * .5
    out = np.zeros(int(.25 * SR)); out[:len(c1)] += c1; at = int(.11 * SR); out[at:at + len(c1)] += c1 * 1.2
    return out
def alarm():
    seg_ = np.concatenate([R.tone(880, .12, .5, "sq") * .5, R.tone(660, .12, .5, "sq") * .5])
    return R.onepole(np.concatenate([seg_, seg_]), .3) * .8
def shutter():
    a = R.onepole(R.noise(.03, .008), .7); b = R.onepole(R.noise(.05, .015), .5) * .8
    out = np.zeros(int(.2 * SR)); out[:len(a)] += a; at = int(.08 * SR); out[at:at + len(b)] += b
    return out
def scan():
    n = int(1.6 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * (1800 + 600 * np.sin(2 * np.pi * 3 * tt)) * tt) * .25 + R.onepole(np.random.default_rng(3).uniform(-1, 1, n), .05) * .5) * np.minimum(1, tt / .2) * np.minimum(1, (1.6 - tt) / .3)
def beep(): return R.tone(1000, .09, .04) * .6
R.SFX.update({"gavel": gavel, "drumroll": drumroll, "jingle": jingle, "unlock": unlock, "alarm": alarm,
              "shutter": shutter, "scan": scan, "beep": beep})
R.GAIN.update({"gavel": .7, "drumroll": .55, "jingle": .45, "unlock": .5, "alarm": .4, "shutter": .5, "scan": .18, "beep": .3})
R.EVENTS.clear()
_step = 2.9 / 19
R.EVENTS.update({0: [(0, "whoosh"), (.62, "unlock")], 1: [(.45, "pop"), (1.0, "whoosh")], 2: [(0, "pop"), (1.38, "gavel")],
                 3: [(0, "whoosh"), (.6, "pop")], 4: [(k * .1, "tick") for k in range(10)] + [(1.3 + j * _step, "beep") for j in range(19)] + [(4.3, "thud")],
                 5: [(0, "pop")], 6: [(0, "unlock"), (.68, "alarm")], 7: [(0, "whoosh"), (.3, "scan")], 8: [(0, "scan"), (2.0, "pop")],
                 9: [(0, "whoosh")], 10: [(0, "tick")], 11: [(0, "thud"), (.62, "buzz")], 12: [(.6, "drumroll"), (1.38, "gavel")],
                 13: [(.05, "ding")], 14: [(0, "riser"), (.62, "ding")], 15: [(0, "pop"), (.15, "pop")], 16: [(0, "whoosh")] + [(k * .5, "pop") for k in range(1, 6)],
                 17: [(0, "pop")], 18: [(.1, "jingle")], 19: [(0, "whoosh"), (1.38, "shutter")]})
R.GAIN.update({"tick": .2})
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
