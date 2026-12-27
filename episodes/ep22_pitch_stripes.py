"""Episode 22 - Can It Pass? The paint test: how stadium grass gets its stripes (soccer edge).
Generic pitch, no club or competition logos; UEFA's mowing guideline is stated in words only.
Run: python3 episodes/ep22_pitch_stripes.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

LIGHT = (92, 196, 110); DARKG = (40, 124, 64); MID = (64, 160, 86); SOIL = (90, 62, 40)
MOWER = (236, 120, 40); MOWER_D = (170, 80, 24); STEEL = (190, 198, 214); LINEW = (240, 244, 248)

# ---------------- pitch views ----------------
H0, Y1 = 640, 1250
def xl(y): return 330 - 300 * (y - H0) / (Y1 - H0)
def xr(y): return 750 + 300 * (y - H0) / (Y1 - H0)
def pitch_persp(d, flip=0., n=8, glint=0., t=0.):
    """Stripes across the pitch seen from one end; flip 0..1 swaps light and dark (seen from the other end)."""
    for k in range(n):
        ya = H0 + (Y1 - H0) * (k / n) ** 1.3; yb = H0 + (Y1 - H0) * ((k + 1) / n) ** 1.3
        a, b = (LIGHT, DARKG) if k % 2 == 0 else (DARKG, LIGHT)
        poly(d, [(xl(ya), ya), (xr(ya), ya), (xr(yb), yb), (xl(yb), yb)], mix(a, b, flip))
        if glint and (k % 2 == 0) == (flip < .5):
            for j in range(3):
                gx = xl(ya) + (xr(ya) - xl(ya)) * ((t * .3 + j / 3 + k * .17) % 1); circ(d, gx, (ya + yb) / 2, 5, fill=mix(WHITE, LIGHT, .3))
    line(d, [(xl(H0), H0), (xl(Y1), Y1)], LINEW, 6); line(d, [(xr(H0), H0), (xr(Y1), Y1)], LINEW, 6); line(d, [(xl(H0), H0), (xr(H0), H0)], LINEW, 5)
    rrect(d, 470, H0 - 50, 610, H0, 4, outline=WHITE, w=6)   # far goal

PX0, PX1, PY0, PY1 = 281, 799, 440, 1240     # top-down pitch, 68 m x 105 m, goals top and bottom
PPM = (PY1 - PY0) / 105
def bands():
    w = [5.5] * 4 + [52.5 / 5 - 22 / 5] * 0 + [(52.5 - 22) / 5] * 5
    w = w + w[::-1]; y = PY0; out = []
    for m in w: out.append((y, y + m * PPM)); y += m * PPM
    return out
def pitch_top(d, pattern="across", hl=0, t=0., prog=1.):
    rrect(d, PX0 - 30, PY0 - 30, PX1 + 30, PY1 + 30, 10, fill=MID)
    if pattern == "across":
        for k, (ya, yb) in enumerate(bands()):
            if (ya - PY0) / (PY1 - PY0) > prog: rrect(d, PX0, ya, PX1, yb, 0, fill=MID); continue
            rrect(d, PX0, ya, PX1, yb, 0, fill=LIGHT if k % 2 == 0 else DARKG)
        for k in range(hl):
            ya, yb = bands()[k]; rrect(d, PX0 - 6, ya, PX1 + 6, yb, 0, outline=ACC, w=6)
    elif pattern == "circles":
        for r in range(9, 0, -1): circ(d, 540, 840, r * 46, fill=LIGHT if r % 2 else DARKG)
        rrect(d, PX0 - 30, PY0 - 30, PX1 + 30, PY0, 0, fill=BG_TOP)   # trim to the pitch
    elif pattern == "diag":
        for k in range(-12, 12):
            x0 = 540 + k * 70; poly(d, [(x0 - 400, PY1), (x0 - 330, PY1), (x0 + 470, PY0), (x0 + 400, PY0)], LIGHT if k % 2 else DARKG)
    # markings
    line(d, [(PX0, PY0), (PX1, PY0), (PX1, PY1), (PX0, PY1), (PX0, PY0)], LINEW, 5); line(d, [(PX0, 840), (PX1, 840)], LINEW, 5)
    circ(d, 540, 840, 9.15 * PPM, outline=LINEW, w=5)
    for y0, sg in ((PY0, 1), (PY1, -1)):
        x0, x1 = 540 - 20.16 * PPM, 540 + 20.16 * PPM; line(d, [(x0, y0), (x0, y0 + sg * 16.5 * PPM), (x1, y0 + sg * 16.5 * PPM), (x1, y0)], LINEW, 4)
        x0, x1 = 540 - 9.16 * PPM, 540 + 9.16 * PPM; line(d, [(x0, y0), (x0, y0 + sg * 5.5 * PPM), (x1, y0 + sg * 5.5 * PPM), (x1, y0)], LINEW, 4)

def side_lane(d, y, dirs, prog=None, t=0.):
    """Side-view strip of grass blades; dirs = +1 bent right, -1 bent left, 0 upright. prog = x where the roller is."""
    rrect(d, 60, y, 1020, y + 70, 0, fill=SOIL)
    for k in range(40):
        x = 80 + k * 24; dirn = dirs if prog is None else (dirs if (x < prog if dirs > 0 else x > prog) else 0)
        tip = (x + 34 * dirn, y - 60 + 22 * abs(dirn))
        line(d, [(x, y + 4), tip], LIGHT if dirn > 0 else (DARKG if dirn < 0 else MID), 10)

def mower(d, x, y, s=1., mood="neutral", t=0., face_dir=1):
    """Pitch-mower character (side view), roller at the back."""
    bx = x - face_dir * 150 * s
    circ(d, bx, y + 40 * s, 62 * s, fill=STEEL, outline=(110, 118, 134), w=6)   # heavy roller
    line(d, [(bx + 50 * s * math.cos(t * 9), y + 40 * s + 50 * s * math.sin(t * 9)), (bx, y + 40 * s)], (110, 118, 134), 6)
    rrect(d, x - 140 * s, y - 120 * s, x + 140 * s, y + 40 * s, 30 * s, fill=MOWER, outline=MOWER_D, w=6)
    rrect(d, x - 100 * s, y - 100 * s, x + 100 * s, y + 10 * s, 20 * s, fill=DARK); pface(d, x, y - 48 * s, .5 * s, mood, t, (face_dir, 0), lid=DARK)
    circ(d, x + face_dir * 100 * s, y + 60 * s, 34 * s, fill=DARK)
    line(d, [(x - face_dir * 120 * s, y - 110 * s), (x - face_dir * 220 * s, y - 230 * s)], (60, 60, 70), 12 * s)

def eye(d, x, y, s=1.):
    oval(d, x - 70 * s, y - 40 * s, x + 70 * s, y + 40 * s, fill=WHITE, outline=DARK, w=5); circ(d, x + 20 * s, y, 26 * s, fill=CYAN); circ(d, x + 22 * s, y, 13 * s, fill=DARK)

def gameshow(d, lt, t):
    for k in range(14):
        a = k / 14 * 2 * math.pi; circ(d, 540 + 400 * math.cos(a), 760 + 260 * math.sin(a), 16, fill=ACC if (k + int(t * 8)) % 2 else PINK)
    s = pop(lt, 0, .3); label(d, "CAN IT", 540, 690, 110 * s, WHITE, 8); label(d, "PASS?", 540, 830, 150 * s, ACC, 9)

def rulebook(d, x, y, s=1., opn=0.):
    if opn < .5:
        rrect(d, x - 170 * s, y - 220 * s, x + 170 * s, y + 220 * s, 18 * s, fill=(30, 60, 140), outline=(16, 30, 80), w=6)
        rrect(d, x - 150 * s, y - 200 * s, x - 120 * s, y + 200 * s, 6 * s, fill=(20, 40, 100))
        label(d, "PITCH", x + 10 * s, y - 60 * s, 52 * s, WHITE); label(d, "RULES", x + 10 * s, y + 10 * s, 52 * s, ACC)
    else:
        for sd in (-1, 1):
            rrect(d, x + (sd - 1) * 190 * s + 10 * s * (sd > 0), y - 220 * s, x + (sd + 1) * 190 * s - 10 * s * (sd < 0), y + 220 * s, 14 * s, fill=(250, 244, 226), outline=(180, 150, 100), w=5)
            for k in range(6): rrect(d, x + sd * 40 * s + (sd < 0) * -300 * s, y - 160 * s + k * 52 * s, x + sd * 40 * s + (sd > 0) * 300 * s, y - 140 * s + k * 52 * s, 5 * s, fill=(200, 186, 160))

# ---------------- hook ----------------
def hook_pose(d, t, flip=0., rmood="neutral", mmood="smug", lt=0.):
    pitch_persp(d, flip, glint=1, t=t)
    mower(d, 760, 760, .5, mmood, t, -1)
    raccoon(d, 220, 1130, .55, rmood, t, glass=True)

HEAD = ["", "ZERO PAINT", "WALK TO THE OTHER END...", "THE PAINT TEST", "THE SECRET RULE BOOK", "TEST 1: THE ROLLER", "NEXT LANE",
        "TEST 2: THE LIGHT", "DARK", "BENT AWAY?", "LIGHT", "SAME GRASS", "FAIL!", "NOT PAINT", "THAT RULE BOOK", "STRAIGHT ACROSS",
        "NO CIRCLES", "NO DIAGONALS", "THE FIRST 4 BANDS", "5.5 M. EXACTLY.", "TOMORROW", "CASE CRACKED", "NOW...", "WALK TO THE OTHER END"]

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 0: the striped pitch; at 1.4 s the view spins and the stripes swap (the proof)
        f = ease(seg(lt, 1.4, 2.0)); hook_pose(d, t, f, "neutral" if lt < 1.6 else "shock", "smug", lt)
        if lt > 1.4: pill(d, "SAME GRASS?!", 540, 560, 52, pop(lt, 1.6), DARK, ACC, ACC)
        if 1.3 < lt < 2.1: arc(d, 540, 900, 200, 200, 200 + 300 * seg(lt, 1.3, 2.0), WHITE, 14)
    elif i == 1:
        pitch_persp(d, 1); s = pop(lt, 0)
        rrect(d, 400, 600, 680, 900, 24, fill=(210, 214, 226), outline=DARK, w=6); rrect(d, 400, 600, 680, 670, 24, fill=(160, 166, 182)); label(d, "PAINT", 540, 790, 52, DARK)
        xmark(d, 540, 760, 200 * pop(lt, .1, .2)); label(d, "0%", 840, 620, 110 * s, ACC, 8)
    elif i == 2:   # Rocco walks to the far end; the stripes swap as he turns round
        u = ease(seg(lt, 0, dur * .75)); pitch_persp(d, ease(seg(lt, dur * .55, dur * .8)))
        y = 1150 - 470 * u; raccoon(d, 540 + 40 * math.sin(lt * 10) * (u < 1), y, .55 - .3 * u, "neutral" if u < 1 else "shock", t, glass=True)
        if u >= 1: pill(d, "SWAPPED!", 540, 560, 56, pop(lt, dur * .8), DARK, ACC, ACC)
    elif i == 3: gameshow(d, lt, t); raccoon(d, 880, 1170, .5, "happy", t)
    elif i == 4: rulebook(d, 540, 820, 1.0 * pop(lt, 0, .3)); raccoon(d, 850, 1160, .5, "suspicious", t, glass=True)
    elif i == 5:   # side view: the roller lays the blades down the way it travels
        x = 1200 - 900 * ease(seg(lt, 0, dur)) if False else -150 + 1200 * seg(lt, 0, dur)
        side_lane(d, 1020, 1, prog=x - 150, t=t); mower(d, x, 900, .8, "happy", t, 1)
        pill(d, "HEAVY ROLLER", 540, 560, 50, pop(lt, .4), DARK, STEEL, WHITE)
        if lt > .5: arrowhead(d, min(980, x + 200), 760, 0, 40, ACC)
    elif i == 6:
        x = 1230 - 1200 * seg(lt, 0, dur)
        side_lane(d, 820, 1, t=t); side_lane(d, 1120, -1, prog=x + 150, t=t); mower(d, x, 1000, .65, "neutral", t, -1)
        label(d, "LANE 1", 160, 760, 38, WHITE, 5); label(d, "LANE 2", 160, 1200 - 140, 38, WHITE, 5)
    elif i in (7, 8):   # bent toward the viewer = dark
        eye(d, 180, 760, 1.2)
        for k in range(10):
            x = 420 + k * 56; line(d, [(x, 1120), (x - 90, 1000)], DARKG, 14)
        rrect(d, 340, 1120, 1000, 1170, 0, fill=SOIL)
        arrowhead(d, 320, 900, math.pi * .82, 50, WHITE)
        if i == 8:
            label(d, "DARK", 680, 760, 130 * pop(lt, 0), DARKG, 9); line(d, [(260, 790), (420, 1000)], (110, 110, 130), 6)
        else: pill(d, "TOWARD YOU", 700, 600, 50, pop(lt, .1), WHITE, PANEL, CYAN)
        raccoon(d, 900, 1180, .4, "suspicious", t)
    elif i in (9, 10):   # bent away = light, sunlight glints off the flat side
        eye(d, 180, 760, 1.2)
        for k in range(10):
            x = 420 + k * 56; line(d, [(x, 1120), (x + 90, 1000)], LIGHT, 14)
            if i == 10 and (k + int(t * 6)) % 3 == 0: burst(d, x + 60, 1030, 26, WHITE, 6, t)
        rrect(d, 340, 1120, 1000, 1170, 0, fill=SOIL); circ(d, 920, 520, 60, fill=ACC)
        if i == 10:
            label(d, "LIGHT", 680, 760, 130 * pop(lt, 0), LIGHT, 9); line(d, [(900, 560), (700, 1020), (260, 780)], ACC, 6)
        else: pill(d, "AWAY FROM YOU", 640, 640, 50, pop(lt, .1), WHITE, PANEL, CYAN)
    elif i == 11:   # same blade, two angles
        for k, (dx, col) in enumerate(((-1, DARKG), (1, LIGHT))):
            x = 360 + k * 360; line(d, [(x, 1120), (x + dx * 140, 760)], col, 46 * pop(lt, k * .2)); circ(d, x, 1120, 30, fill=SOIL)
        label(d, "=", 540, 940, 140 * pop(lt, .4), WHITE, 8)
    elif i == 12:
        gameshow(d, 9, t); xmark(d, 540, 760, 260 * pop(lt, 0, .2)); label(d, "FAIL!", 540, 1080, 120 * pop(lt, .05), RED, 9)
    elif i == 13:
        pitch_persp(d, 0); stamp(d, "NOT PAINT", 540, 820, 100, ACC, pop(lt, 0, .2)); raccoon(d, 880, 1170, .45, "happy", t, glass=True)
    elif i == 14:
        rulebook(d, 540, 820, 1.0, ease(seg(lt, .4, .7))); raccoon(d, 880, 1180, .45, "shock" if lt > .7 else "neutral", t, glass=True)
    elif i == 15:   # mowing straight across, band by band
        p = ease(seg(lt, 0, dur * .85)); pitch_top(d, "across", prog=p)
        y = PY0 + (PY1 - PY0) * p; x = PX0 + (PX1 - PX0) * ((lt * 2.2) % 1)
        rrect(d, x - 30, y - 22, x + 30, y + 22, 8, fill=MOWER, outline=DARK, w=3)
        arrowhead(d, PX1 + 70, 640, 0, 40, ACC); arrowhead(d, PX0 - 70, 640, math.pi, 40, ACC)
        raccoon(d, 940, 1180, .38, "neutral", t)
    elif i == 16:
        pitch_top(d, "circles"); xmark(d, 540, 840, 220 * pop(lt, .1, .2))
    elif i == 17:
        pitch_top(d, "diag"); xmark(d, 540, 840, 220 * pop(lt, .1, .2))
    elif i == 18:
        pitch_top(d, "across", hl=min(4, int(lt / .25) + 1)); raccoon(d, 950, 1180, .38, "suspicious", t, glass=True)
    elif i == 19:
        pitch_top(d, "across", hl=4)
        ya, yb = bands()[0]; s = pop(lt, 0)
        line(d, [(880, ya + 4), (880, yb - 4)], ACC, 6); arrowhead(d, 880, ya + 2, -math.pi / 2, 20, ACC); arrowhead(d, 880, yb - 2, math.pi / 2, 20, ACC)
        pill(d, "5.5 M", 880, 560, 54, s, DARK, ACC, ACC); line(d, [(880, 590), (880, ya)], ACC, 4)
        if lt > .6: pill(d, "x4", 200, 520, 50, pop(lt, .6), WHITE, PINK, WHITE)
    elif i == 20:   # tomorrow: a phone hearing a song
        rrect(d, 380, 520, 700, 1120, 40, fill=(40, 44, 60)); rrect(d, 400, 550, 680, 1090, 28, fill=(20, 110, 240))
        circ(d, 540, 820, 110 * (1 + .06 * math.sin(t * 9)), fill=WHITE); circ(d, 540, 820, 70, fill=(20, 110, 240))
        for k in range(4):
            u = (lt * .8 + k / 4) % 1; nx, ny = 220 + k * 40 + 60 * u, 1060 - 500 * u; c = (PINK, CYAN, ACC, GREEN)[k]
            oval(d, nx - 24, ny - 16, nx + 24, ny + 16, fill=c); line(d, [(nx + 20, ny), (nx + 20, ny - 80)], c, 8); line(d, [(nx + 20, ny - 80), (nx + 50, ny - 60)], c, 8)
    elif i == 21: cracked(d, lt, t)
    elif i == 22: hook_pose(d, t, 0, "happy", "happy", lt)
    elif i == 23:
        e = lt > dur - .2; hook_pose(d, 0 if e else t, 0, "neutral", "smug", lt)

def mow():
    n = int(1.6 * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * 52 * tt)) * .3 + np.sin(2 * np.pi * 104 * tt) * .3
    return R.onepole(x, .15) * np.minimum(1, tt / .1) * np.minimum(1, (1.6 - tt) / .3)
def swish(): return R.onepole(R.noise(.25, .1), .35) * 1.2
EV = {0: [(0, "mow"), (1.4, "whoosh"), (1.6, "pop")], 1: [(.1, "buzz")], 2: [(0, "tick"), (.3, "tick"), (.6, "tick"), (.9, "tick"), (1.5, "boink")],
      3: [(0, "fanfare")], 4: [(0, "thud")], 5: [(0, "mow")], 6: [(0, "mow")], 7: [(0, "swish")], 8: [(0, "pop")], 9: [(0, "swish")], 10: [(0, "ding")],
      11: [(0, "pop"), (.2, "pop")], 12: [(0, "buzz")], 13: [(0, "thud")], 14: [(0, "riser")], 15: [(0, "mow")], 16: [(.1, "buzz")], 17: [(.1, "buzz")],
      18: [(k * .25, "tick") for k in range(4)], 19: [(0, "ding")], 20: [(0, "whoosh")], 21: [(.1, "jingle")], 22: [(0, "whoosh")], 23: [(.1, "whoosh")]}
K.setup(HEAD, scene, ("HOW DOES STADIUM GRASS", "GET ITS STRIPES?"), EV, flash={2, 12, 13}, punch={1: .1, 3: .08, 8: .1, 10: .1, 12: .14, 13: .12, 16: .1, 17: .1, 19: .1, 21: .1},
        shake=[(12, 0, .3), (13, 0, .25)], extra={0: [1.4, 2.0], 2: [.8, 1.6], 5: [.4, 1.2, 2.4], 6: [.6], 15: [.8, 1.6, 2.4], 18: [.25, .5, .75], 19: [.6]},
        badge=("RULE BOOK", 4, 14, 1160, 560),
        sfx={"mow": mow, "swish": swish}, gain={"mow": .22, "swish": .3})
if __name__ == "__main__": K.main()
