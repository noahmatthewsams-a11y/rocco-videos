"""Episode 23 - Inside Cam: how a song-ID app (Shazam) knows a song in seconds.
Generic app (blue screen, round button); no Shazam logo, no real song or artist names.
Run: python3 episodes/ep23_song_id.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

APP = (20, 110, 240); APP_D = (12, 70, 170); HEAT = [(20, 24, 60), (60, 30, 120), (170, 50, 140), (250, 120, 70), (255, 220, 90)]
GX0, GY0, GX1, GY1, NC, NR = 140, 520, 940, 1100, 24, 14
CW, CH = (GX1 - GX0) / NC, (GY1 - GY0) / NR

def heat(v):
    v = max(0., min(.999, v)) * (len(HEAT) - 1); k = int(v); return mix(HEAT[k], HEAT[k + 1], v - k)
_rng = random.Random(23)
SPEC = [[max(0., .55 * math.exp(-((r - 4 - 3 * math.sin(c * .5)) ** 2) / 6) + .45 * math.exp(-((r - 10 + 2 * math.cos(c * .35)) ** 2) / 4) + _rng.uniform(-.15, .2)) for r in range(NR)] for c in range(NC)]
PEAKS = sorted({(c, max(range(NR), key=lambda r: SPEC[c][r] + (r % 7 == c % 5) * .3)) for c in range(0, NC, 2)} |
               {(c, sorted(range(NR), key=lambda r: -SPEC[c][r])[1]) for c in range(1, NC, 3)})
def cell(c, r): return GX0 + (c + .5) * CW, GY1 - (r + .5) * CH
PAIRS = [(PEAKS[k], PEAKS[k + 2]) for k in range(0, len(PEAKS) - 2, 3)]

def spectro(d, reveal=1., fade=0.):
    rrect(d, GX0 - 14, GY0 - 14, GX1 + 14, GY1 + 14, 14, fill=DARK)
    for c in range(int(NC * reveal)):
        for r in range(NR):
            x0 = GX0 + c * CW; y0 = GY1 - (r + 1) * CH
            rrect(d, x0, y0, x0 + CW - 2, y0 + CH - 2, 0, fill=mix(heat(SPEC[c][r]), DARK, fade))
    label(d, "TIME →", 540, GY1 + 50, 34, MUTED); label(d, "PITCH ↑", GX0 - 10, GY0 - 40, 34, MUTED, anchor="lm")

def stars(d, t, n=None, tw=0., col=WHITE, noise=0., shift=(0, 0)):
    for k, (c, r) in enumerate(PEAKS[:n]):
        x, y = cell(c, r); x += shift[0]; y += shift[1]
        rr = 11 + 5 * tw * math.sin(t * 7 + k)
        circ(d, x, y, rr, fill=col)
    if noise:
        rnd = random.Random(int(t * 10))
        for k in range(int(40 * noise)): circ(d, rnd.uniform(GX0, GX1), rnd.uniform(GY0, GY1), rnd.uniform(4, 9), fill=mix(MUTED, BG_TOP, .3))

def links(d, prog=1., col=CYAN, codes=False, lt=0.):
    for k, ((c1, r1), (c2, r2)) in enumerate(PAIRS[:max(0, int(len(PAIRS) * prog + .999))]):
        a, b = cell(c1, r1), cell(c2, r2); line(d, [a, b], col, 6)
        if codes and lt > .2 + k * .08:
            label(d, f"#{(c1 * 37 + r1 * 11 + c2 * 5) % 4096:03X}", (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 26, 26, ACC, 4)

def phone(d, x, y, s=1., mood="neutral", t=0., a=0., listen=0., look=(0, 0)):
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [(px + 10, py + 12) for px, py in [q(-110, -200), q(110, -200), q(110, 200), q(-110, 200)]], SHADOW)
    poly(d, [q(-110, -200), q(110, -200), q(110, 200), q(-110, 200)], (40, 44, 60)); poly(d, [q(-96, -180), q(96, -180), q(96, 180), q(-96, 180)], APP)
    cx, cy = q(0, 20); circ(d, cx, cy, (80 + 8 * listen * math.sin(t * 10)) * s, fill=WHITE); circ(d, cx, cy, 62 * s, fill=APP_D)
    if mood: pface(d, cx, cy + 4 * s, .36 * s, mood, t, look, lid=APP_D)

def speaker(d, x, y, s=1., t=0., on=1.):
    rrect(d, x - 90 * s, y - 150 * s, x + 90 * s, y + 150 * s, 20 * s, fill=(46, 40, 60), outline=(20, 18, 28), w=6)
    for k, rr in enumerate((60, 30)):
        cy = y + (50 if k == 0 else -80) * s; circ(d, x, cy, rr * s * (1 + .05 * on * math.sin(t * 20)), fill=DARK, outline=(90, 86, 110), w=6)
    for k in range(3):
        u = (t * 1.4 + k / 3) % 1
        if on: arc(d, x, y, (120 + 160 * u) * s, 150, 210, mix(CYAN, BG_TOP, u), 8)

def ear(d, x, y, s=1.):
    oval(d, x - 90 * s, y - 140 * s, x + 90 * s, y + 140 * s, fill=(236, 190, 160), outline=(180, 130, 100), w=8)
    arc(d, x + 6 * s, y - 10 * s, 52 * s, 190, 440, (180, 130, 100), 14 * s)

def eye(d, x, y, s=1., t=0.):
    oval(d, x - 200 * s, y - 110 * s, x + 200 * s, y + 110 * s, fill=WHITE, outline=DARK, w=8); circ(d, x, y, 88 * s, fill=APP); circ(d, x, y, 44 * s, fill=DARK)
    for k in range(5): rrect(d, x - 50 * s + k * 22 * s, y + 10 * s - (k % 3) * 18 * s, x - 38 * s + k * 22 * s, y + 40 * s, 2, fill=heat(.6 + .1 * k))

def fingerprint(d, x, y, s=1., col=CYAN, p=1.):
    for k in range(int(7 * p)): arc(d, x, y + 20 * s, (30 + k * 26) * s, 200 - k * 4, 340 + k * 4, col, 9 * s)
    line(d, [(x - 20 * s, y + 60 * s), (x + 20 * s, y + 60 * s)], col, 9 * s)

def cam_tag(d, t):
    """INSIDE CAM label + REC dot + timestamp (clearly a cartoon)."""
    rrect(d, 600, 430, 1010, 490, 12, fill=(0, 0, 0)); circ(d, 630, 460, 12, fill=RED if int(t * 2) % 2 else (90, 20, 30))
    label(d, f"INSIDE CAM  00:00:{int(t):02d}", 820, 460, 30, WHITE)
def scan_ov(img, t, lt, i):
    if 3 <= i <= 14:
        d = ImageDraw.Draw(img)
        for y in range(0, H, 6): d.line([(0, y), (W, y)], fill=(0, 0, 0), width=1)
    return K.zoom_beats(BEATS)(img, t, lt, i)
BEATS = {21: [1.0]}

# ---------------- hook ----------------
def hook_pose(d, t, found=0., rmood="neutral", pmood="suspicious", listen=1.):
    speaker(d, 260, 820, .9, t, 1)
    phone(d, 720, 860, .95, pmood, t, a=-.12, listen=listen)
    if found > 0:
        s = pop(found * .4, 0); rrect(d, 520 - 10, 520, 930, 640, 20, fill=WHITE, outline=GREEN, w=6)
        label(d, "SONG FOUND!", 720, 580, 48 * s, DARK)
    raccoon(d, 220, 1180, .5, rmood, t, glass=True)

HEAD = ["", "IT DOESN'T LISTEN", "IT LOOKS.", "INSIDE CAM", "ONE SOUND IT CAN'T MATCH", "STEP 1: A PICTURE OF SOUND", "STEP 2: LOUDEST DOTS",
        "STARS", "STEP 3: PAIRS -> CODES", "FINGERPRINTS", "MILLIONS OF SONGS", "MATCH?", "GOT IT.", "CROWD NOISE?", "STILL WORKS.",
        "THAT ONE SOUND", "YOU.", "HUMMING.", "THE EXACT RECORDING", "NO MATCH", "100 BILLION IDS", "TOMORROW", "CASE CRACKED", "NOW...", "HIT PLAY"]

def scene(i, d, lt, dur, t):
    if 3 <= i <= 14: cam_tag(d, t)
    if i == 0:   # frame 0: phone already listening to the speaker; "SONG FOUND!" lands at 1.6 s
        hook_pose(d, t, max(0, lt - 1.6) * 2.5 if lt > 1.6 else 0, "neutral" if lt < 1.6 else "shock", "suspicious" if lt < 1.6 else "happy")
        if lt > 1.6: burst(d, 720, 580, 120 * pop(lt, 1.6, .2), GREEN, 12, lt)
        label(d, f"0:0{min(3, int(lt * 1.6))}", 720, 1110, 50, WHITE, 6)
    elif i == 1: ear(d, 540, 820, 1.4 * pop(lt, 0, .25)); xmark(d, 540, 820, 200 * pop(lt, .3, .2))
    elif i == 2: eye(d, 540, 820, 1.5 * pop(lt, 0, .25), t)
    elif i == 3:   # into the phone
        spectro(d, .25 + .2 * lt, .7); phone(d, 540, 820, 1.3 - .5 * ease(seg(lt, 0, dur)), None, t)
    elif i == 4:
        circ(d, 540, 820, 230, fill=(30, 26, 50)); label(d, "?", 540, 820, 300 * pop(lt, .1), PINK, 10)
        raccoon(d, 880, 1160, .45, "suspicious", t, glass=True)
    elif i == 5: spectro(d, ease(seg(lt, .1, dur * .9)))
    elif i == 6: spectro(d, 1, ease(seg(lt, .2, dur))); stars(d, t, int(len(PEAKS) * ease(seg(lt, .4, dur))))
    elif i == 7:
        rrect(d, GX0 - 14, GY0 - 14, GX1 + 14, GY1 + 14, 14, fill=DARK); stars(d, t, None, 1)
        label(d, "CONSTELLATION", 540, GY1 + 50, 44 * pop(lt, .1), ACC, 6)
    elif i == 8:
        rrect(d, GX0 - 14, GY0 - 14, GX1 + 14, GY1 + 14, 14, fill=DARK); stars(d, t); links(d, ease(seg(lt, 0, 1.2)), CYAN, True, lt)
    elif i == 9:
        fingerprint(d, 540, 800, 1.6, CYAN, ease(seg(lt, 0, .6))); raccoon(d, 800, 1150, .6, "happy", t, glass=True)
    elif i == 10:   # hunting through the song library
        for k in range(9):
            y = 470 + ((k * 90 + lt * 900) % 810); s = 1
            rrect(d, 160, y, 920, y + 70, 14, fill=PANEL, outline=PANEL2, w=4); circ(d, 210, y + 35, 22, fill=(PINK, CYAN, ACC)[k % 3])
            for j in range(6): rrect(d, 270 + j * 100, y + 22, 340 + j * 100, y + 48, 6, fill=(60, 70, 110))
        label(d, "MILLIONS", 540, 1180, 60, ACC, 7)
    elif i in (11, 12):
        u = ease(seg(lt, 0, .5)) if i == 11 else 1
        for k, (yy, col) in enumerate(((680, CYAN), (900, ACC))):
            off = (1 - u) * (260 if k else -260)
            rrect(d, 140 + off, yy - 70, 940 + off, yy + 70, 16, fill=PANEL, outline=col, w=5)
            for j in range(6): label(d, ["#2A1", "#0F7", "#B3C", "#5E0", "#9D4", "#E21"][j], 210 + j * 130 + off, yy, 34, col)
        label(d, "YOUR CLIP", 540, 590, 32, CYAN); label(d, "SONG #48,213", 540, 1000, 32, ACC)
        if i == 12: check(d, 540, 790, 120 * pop(lt, 0, .2)); label(d, "MATCH!", 540, 1150, 100 * pop(lt, .05), GREEN, 8)
    elif i in (13, 14):
        rrect(d, GX0 - 14, GY0 - 14, GX1 + 14, GY1 + 14, 14, fill=DARK); stars(d, t, None, 0, WHITE, noise=1.0); links(d, 1, GREEN if i == 14 else CYAN)
        for k in range(5):
            u = (t * .6 + k / 5) % 1; label(d, ("BLAH", "CLINK", "HAHA", "WOO", "CHAT")[k], 200 + k * 170, 500 + 640 * u, 34, mix(MUTED, BG_TOP, u), 4)
        if i == 14: check(d, 860, 1060, 90 * pop(lt, 0, .2))
    elif i == 15:
        burst(d, 540, 760, 430 * ease(seg(lt, .2, .7)), mix((0, 0, 0), PINK, .6), 16, lt); raccoon(d, 860, 1150, .6, "suspicious", t, glass=True)
    elif i == 16:
        raccoon(d, 540, 900, 1.3 * pop(lt, 0, .25), "shock", t); label(d, "YOU.", 540, 560, 120 * pop(lt, .1), ACC, 8)
    elif i == 17:   # Rocco hums at the phone
        raccoon(d, 340, 920, 1.0, "happy", t); phone(d, 820, 900, .6, "suspicious", t, a=-.1, listen=1)
        for k in range(3):
            u = (lt * 1.1 + k / 3) % 1; label(d, "HMM", 480 + 260 * u, 760 - 80 * math.sin(u * 3), 44, PINK, 5)
    elif i == 18:   # recording vs hum: different constellations
        for k, (y0, col, lab) in enumerate(((540, CYAN, "THE RECORDING"), (860, PINK, "YOUR HUM"))):
            rrect(d, 140, y0, 940, y0 + 270, 16, fill=DARK, outline=col, w=5); label(d, lab, 540, y0 + 30, 32, col)
            rnd = random.Random(7 + k * 31)
            for j in range(18): circ(d, rnd.uniform(170, 910), rnd.uniform(y0 + 70, y0 + 250), 9, fill=col if k == 0 or lt > .3 else BG_TOP)
    elif i == 19:
        phone(d, 540, 860, 1.0, "sad", t); xmark(d, 540, 860, 160 * pop(lt, 0, .2)); label(d, "NO MATCH", 540, 1150, 80 * pop(lt, .1), RED, 7)
    elif i == 20:   # the counter rolls to 100,000,000,000
        v = int(1e11 * ease(seg(lt, 0, 1.6)) ** 3); label(d, f"{v:,}", 540, 760, 84, ACC, 8); label(d, "SONG IDS", 540, 870, 56, WHITE, 6)
        phone(d, 540, 1100, .4, "happy", t)
    elif i == 21:   # tomorrow: cone wheels on rails
        sway = 40 * math.sin(lt * 4)
        for sd in (-1, 1):
            poly(d, [(540 + sway + sd * 120, 700), (540 + sway + sd * 330, 640), (540 + sway + sd * 330, 1000), (540 + sway + sd * 120, 940)], STEEL_C)
        rrect(d, 300 + sway, 790, 780 + sway, 850, 10, fill=(120, 124, 140)); rrect(d, 100, 1000, 980, 1040, 6, fill=(150, 150, 160))
        raccoon(d, 880, 1180, .42, "shock" if lt > 1.0 else "suspicious", t, glass=True)
        label(d, "CONES?!", 540, 560, 80 * pop(lt, .3), ACC, 7)
    elif i == 22: cracked(d, lt, t)
    elif i == 23: hook_pose(d, t, 0, "happy", "happy")
    elif i == 24:
        e = lt > dur - .2; hook_pose(d, 0 if e else t, 0, "neutral", "suspicious")
        label(d, "0:00", 720, 1110, 50, WHITE, 6)
STEEL_C = (176, 184, 200)

def hum():
    n = int(.5 * SR); tt = np.arange(n) / SR; f = 220 + 30 * np.sin(2 * np.pi * 1.5 * tt)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 * np.minimum(1, tt / .05) * np.minimum(1, (.5 - tt) / .1)
def blips(): return np.concatenate([np.pad(R.tone(1200 + 200 * k, .04, .02) * .5, (0, int(.08 * SR) - int(.04 * SR))) for k in range(8)])
EV = {0: [(0, "whoosh"), (1.6, "ding")], 1: [(.3, "buzz")], 2: [(0, "pop")], 3: [(0, "static"), (.1, "whoosh")], 4: [(.1, "riser")], 5: [(.1, "blips")],
      6: [(.4, "pop")], 7: [(0, "ding")], 8: [(.2, "blips")], 9: [(0, "whoosh")], 10: [(0, "whoosh")], 11: [(0, "whoosh")], 12: [(0, "kaching")],
      13: [(0, "static")], 14: [(0, "ding")], 15: [(0, "riser")], 16: [(0, "pop")], 17: [(.5, "hum")], 18: [(0, "whoosh")], 19: [(0, "buzz")],
      20: [(k * .16, "tick") for k in range(10)], 21: [(0, "whoosh")], 22: [(.1, "jingle")], 23: [(0, "whoosh")], 24: [(.1, "whoosh")]}
K.setup(HEAD, scene, ("HOW DOES SHAZAM KNOW", "A SONG IN SECONDS?"), EV, flash={2, 12, 16}, punch={1: .08, 2: .1, 7: .08, 9: .1, 12: .14, 16: .14, 19: .12, 22: .1},
        shake=[(12, 0, .25), (19, 0, .25)], extra={0: [1.6, 2.2], 5: [.8, 1.6], 8: [.6, 1.4, 2.2], 10: [.6, 1.2], 20: [.8, 1.6]},
        badge=("ONE SOUND?", 4, 15, 1160, 560), overlay=scan_ov,
        sfx={"hum": hum, "blips": blips}, gain={"hum": .5, "blips": .3})
if __name__ == "__main__": K.main()
