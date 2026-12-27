"""Episode 21 - POV: You're a phone stuck in traffic (how a maps app knows there's a jam).
Generic map app (no logos). The 2020 Berlin wagon stunt is shown as a wagon only, no person drawn.
Run: python3 episodes/ep21_phone_traffic.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

MAPBG = (226, 232, 240); BLOCK = (204, 212, 224); ROAD = (250, 250, 252); PARK = (170, 220, 170)
JAM = (232, 64, 72); SLOW = (246, 160, 40); FLOW = (60, 190, 110); WAG = (210, 50, 50)

# ---------------- props ----------------
def phone(d, x, y, s=1., mood="neutral", t=0., a=0., look=(0, 0), screen=None):
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [(px + 10, py + 12) for px, py in [q(-110, -200), q(110, -200), q(110, 200), q(-110, 200)]], SHADOW)
    poly(d, [q(-110, -200), q(110, -200), q(110, 200), q(-110, 200)], (40, 44, 60))
    poly(d, [q(-96, -180), q(96, -180), q(96, 180), q(-96, 180)], screen or DARK)
    if mood:
        cx, cy = q(0, -10); pface(d, cx, cy, .62 * s, mood, t, look, lid=screen or DARK)

def mini_phone(d, x, y, s=1., col=(40, 44, 60), scr=CYAN):
    rrect(d, x - 16 * s, y - 28 * s, x + 16 * s, y + 28 * s, 6 * s, fill=col); rrect(d, x - 12 * s, y - 22 * s, x + 12 * s, y + 22 * s, 3 * s, fill=scr)

def map_base(d, x0=80, y0=430, x1=1000, y1=1250):
    rrect(d, x0, y0, x1, y1, 26, fill=MAPBG)
    for bx in range(x0 + 40, x1 - 190, 230):
        for by in range(y0 + 40, y1 - 190, 230):
            rrect(d, bx, by, bx + 170, by + 170, 10, fill=PARK if (bx + by) % 3 == 0 else BLOCK)

MAIN = [(80, 1140), (360, 1000), (560, 820), (760, 700), (1000, 600)]
def road(d, pts, col=ROAD, w=44, upto=1.0):
    """Draw a road polyline; upto 0..1 colours only the first part."""
    segs = list(zip(pts, pts[1:])); n = len(segs) * upto
    line(d, pts, ROAD, w + 12)
    for k, (a, b) in enumerate(segs):
        f = max(0., min(1., n - k))
        if f <= 0: break
        line(d, [a, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)], col, w)

def along(pts, u):
    segs = list(zip(pts, pts[1:])); L = [math.dist(a, b) for a, b in segs]; s = u * sum(L)
    for (a, b), l in zip(segs, L):
        if s <= l: f = s / l; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        s -= l
    return pts[-1]

def pin(d, x, y, s=1., col=RED):
    poly(d, [(x - 34 * s, y - 50 * s), (x + 34 * s, y - 50 * s), (x, y)], col); circ(d, x, y - 62 * s, 40 * s, fill=col); circ(d, x, y - 62 * s, 16 * s, fill=WHITE)

def wagon(d, x, y, s=1., t=0., n=99, handle=True):
    """Red pull wagon piled with phones (all screens showing navigation)."""
    for k in range(min(n, 30)):
        px = x - 190 * s + (k % 10) * 42 * s; py = y - 40 * s - (k // 10) * 52 * s + 3 * math.sin(t * 6 + k)
        mini_phone(d, px, py, s, scr=(120, 200, 255) if k % 3 else (100, 220, 150))
    rrect(d, x - 230 * s, y - 20 * s, x + 230 * s, y + 70 * s, 12 * s, fill=WAG, outline=(140, 30, 30), w=6 * s)
    for wx in (-150, 150):
        circ(d, x + wx * s, y + 90 * s, 42 * s, fill=DARK); circ(d, x + wx * s, y + 90 * s, 16 * s, fill=(160, 164, 180))
        a = t * 4; line(d, [(x + wx * s, y + 90 * s), (x + wx * s + 30 * s * math.cos(a), y + 90 * s + 30 * s * math.sin(a))], (160, 164, 180), 6 * s)
    if handle: line(d, [(x - 230 * s, y + 20 * s), (x - 420 * s, y - 60 * s)], (60, 60, 70), 12 * s)

def speedo(d, x, y, r, v, vmax=70):
    arc(d, x, y, r, 180, 360, PANEL2, 22); arc(d, x, y, r, 180, 180 + 180 * min(1, v / vmax), RED if v < 15 else ACC, 22)
    a = math.pi + math.pi * min(1, v / vmax); line(d, [(x, y), (x + r * .85 * math.cos(a), y + r * .85 * math.sin(a))], WHITE, 10)
    circ(d, x, y, 18, fill=WHITE); label(d, f"{int(v)} MPH", x, y + 70, 54, WHITE, 6)

def waves(d, x, y, t, col=CYAN, n=3, r0=40):
    for k in range(n):
        u = (t * 1.6 + k / n) % 1; arc(d, x, y, r0 + 120 * u, 225, 315, mix(col, BG_TOP, u), 8)

def server(d, x, y, s=1., mood="neutral", t=0.):
    rrect(d, x - 130 * s, y - 160 * s, x + 130 * s, y + 160 * s, 24 * s, fill=PANEL, outline=PANEL2, w=6)
    for k in range(3): rrect(d, x - 100 * s, y + 40 * s + k * 38 * s, x + 100 * s, y + 66 * s + k * 38 * s, 6 * s, fill=DARK); circ(d, x + 80 * s, y + 53 * s + k * 38 * s, 7 * s, fill=GREEN if int(t * 6 + k) % 2 else (30, 80, 50))
    pface(d, x, y - 70 * s, .55 * s, mood, t, lid=PANEL)

# ---------------- hook ----------------
def hook_pose(d, t, red=1., rmood="neutral", pmood="suspicious", lt=0.):
    map_base(d); road(d, MAIN, JAM, 44, red)
    for k in range(6):   # crawling cars as dots along the road
        u = (k / 6 + lt * .01) % 1; x, y = along(MAIN, u); circ(d, x, y, 12, fill=WHITE, outline=DARK, w=3)
    pin(d, 760, 690, .9, RED)
    phone(d, 820, 1010, .62, pmood, t, a=.12, screen=(30, 36, 60))
    raccoon(d, 220, 1150, .55, rmood, t, glass=True)

HEAD = ["", "A FAKE JAM", "99 PHONES. 1 WAGON.", "POV: YOU'RE A PHONE", "THE TRAFFIC REPORT", "LOCATION ON?", "YOUR SPEED",
        "NO NAME", "MIXED WITH EVERY PHONE", "EVERYONE CRAWLING?", "RED.", "THAT WAGON", "BERLIN, 2020", "SLOWLY.", "99 \"SLOW DRIVERS\"",
        "GREEN TURNED RED", "REROUTED", "GOOGLE'S REPLY?", "WAGONS: NOT QUITE CRACKED", "TOMORROW", "NOBODY PAINTS THEM",
        "CASE CRACKED", "NOW...", "KEEP MOVING"]

def scene(i, d, lt, dur, t):
    if i == 0:   # the jam paints itself red on frame 0
        hook_pose(d, t, .4 + .6 * ease(seg(lt, 0, 2.2)), "neutral" if lt < 1.4 else "shock", "suspicious", lt)
        if lt > 1.4: pill(d, "JAM AHEAD", 420, 640, 48, pop(lt, 1.4), WHITE, JAM, WHITE)
    elif i == 1:
        map_base(d); road(d, MAIN, JAM); wagon(d, 560, 860, .8 * pop(lt, 0, .3), t)
        stamp(d, "FAKE", 540, 560, 110, RED, pop(lt, .5, .2))
    elif i == 2:
        wagon(d, 560, 900, 1.25, t)
        n = int(99 * ease(seg(lt, 0, 1.2))); label(d, f"{n}", 540, 560, 170, ACC, 10); label(d, "PHONES", 540, 680, 56, WHITE, 6)
        raccoon(d, 900, 1180, .45, "shock" if lt > 1.2 else "neutral", t, glass=True)
    elif i == 3:   # dashboard POV
        rrect(d, 60, 420, 1020, 900, 30, fill=(120, 170, 220)); rrect(d, 60, 760, 1020, 900, 0, fill=(80, 84, 96))
        for k in range(3): rrect(d, 140 + k * 300, 640, 340 + k * 300, 760, 16, fill=(200, 60, 70) if k != 1 else (60, 120, 220)); circ(d, 170 + k * 300, 690, 14, fill=RED)
        rrect(d, 0, 900, 1080, 1280, 0, fill=(36, 38, 50))
        phone(d, 540, 1010, .9 * pop(lt, 0, .3), "neutral", t, screen=(30, 36, 60))
        pill(d, "POV", 160, 480, 46, 1, WHITE, RED, WHITE)
    elif i == 4:
        phone(d, 540, 830, 1.15, "smug", t, screen=(30, 36, 60)); mic(d, 760, 900, 1.2)
        pill(d, "LIVE", 300, 520, 52, pop(lt, .1), WHITE, RED, WHITE); circ(d, 230, 520, 12 * (1 + .3 * math.sin(t * 8)), fill=WHITE)
    elif i == 5:   # location toggle flips on
        phone(d, 540, 830, 1.15, None, t, screen=(236, 240, 248))
        on = ease(seg(lt, .2, .45)); label(d, "LOCATION", 470, 700, 46, DARK)
        rrect(d, 660, 670, 800, 734, 32, fill=mix((180, 186, 200), GREEN, on)); circ(d, 692 + 76 * on, 702, 27, fill=WHITE)
        pin(d, 540, 960, 1.1 * pop(lt, .4), RED)
    elif i == 6:   # speed goes up to the cloud
        speedo(d, 360, 900, 180, 8 + 3 * math.sin(lt * 3))
        server(d, 820, 700, .75, "neutral", t)
        for k in range(4):
            u = (lt * 1.2 + k / 4) % 1; x = 400 + 380 * u; y = 760 - 120 * math.sin(u * math.pi)
            pill(d, "8 MPH", x, y, 30, 1 - u * .3, DARK, ACC, WHITE)
    elif i == 7:   # no name
        phone(d, 400, 860, .9, "happy", t, screen=(30, 36, 60))
        s = pop(lt, 0); rrect(d, 600, 640, 980, 820, 18, fill=WHITE, outline=PINK, w=6); label(d, "NAME:", 790, 690, 40 * s, DARK); label(d, "???", 790, 760, 54 * s, PINK)
        xmark(d, 790, 730, 110 * pop(lt, .25, .2))
    elif i == 8:   # many phones, all reporting
        map_base(d); road(d, MAIN, ROAD)
        for k in range(9):
            u = (k / 9 + lt * .06) % 1; x, y = along(MAIN, u); mini_phone(d, x, y - 10, 1.1)
            if int(lt * 3 + k) % 3 == 0: waves(d, x, y - 40, t + k * .2, CYAN, 2, 20)
        server(d, 880, 1110, .5 * pop(lt, .3), "suspicious", t)
    elif i == 9:   # crawling, with a snail for scale
        map_base(d); road(d, MAIN, ROAD)
        for k in range(9):
            u = (k / 9 + lt * .008) % 1; x, y = along(MAIN, u); mini_phone(d, x, y - 10, 1.1, scr=SLOW)
        label(d, "2 MPH", 300, 640, 70 * pop(lt, .2), SLOW, 7)
    elif i == 10:
        map_base(d); road(d, MAIN, JAM, 50, ease(seg(lt, 0, .4)))
        label(d, "RED.", 540, 620, 150 * pop(lt, .1), JAM, 9); raccoon(d, 880, 1150, .5, "shock", t)
    elif i == 11:
        burst(d, 540, 760, 420 * ease(seg(lt, .2, .7)), mix((0, 0, 0), PINK, .6), 16, lt); raccoon(d, 860, 1140, .6, "suspicious", t, glass=True)
    elif i == 12:   # street side view, the wagon rolls in (handle leads off-screen: no person drawn)
        rrect(d, 0, 1050, 1080, 1280, 0, fill=(70, 74, 90)); line(d, [(0, 1160), (1080, 1160)], (240, 240, 240), 6)
        for k in range(5): rrect(d, 40 + k * 220, 560 + (k % 2) * 80, 220 + k * 220, 1050, 6, fill=(60, 50, 90) if k % 2 else (74, 62, 110))
        for k in range(5):
            for j in range(4): rrect(d, 70 + k * 220 + (j % 2) * 70, 620 + (k % 2) * 80 + (j // 2) * 120, 120 + k * 220 + (j % 2) * 70, 680 + (k % 2) * 80 + (j // 2) * 120, 4, fill=ACC if (k + j) % 3 == 0 else (40, 34, 60))
        x = 1300 - 700 * ease(seg(lt, 0, dur)); wagon(d, x, 1030, .7, t)
        pill(d, "BERLIN", 220, 470, 48, pop(lt, .2), DARK, ACC, ACC)
    elif i == 13:  # slowly
        rrect(d, 0, 1050, 1080, 1280, 0, fill=(70, 74, 90)); wagon(d, 560 - 40 * seg(lt, 0, dur), 1030, .7, t * .3)
        label(d, "SLOW-MO", 540, 560, 70, WHITE, 6)
        sx = 360 - 30 * seg(lt, 0, dur); oval(d, sx - 50, 1100, sx + 50, 1140, fill=(170, 200, 120)); circ(d, sx + 10, 1080, 40, fill=(200, 140, 90), outline=(130, 80, 50), w=6)
    elif i == 14:  # the map sees 99 slow drivers
        map_base(d); road(d, MAIN, ROAD)
        n = int(30 * ease(seg(lt, 0, 1.2)))
        for k in range(n): u = .25 + .3 * k / 30; x, y = along(MAIN, u); circ(d, x, y, 13, fill=SLOW, outline=DARK, w=3)
        label(d, "99", 300, 640, 120 * pop(lt, .4), SLOW, 8); server(d, 860, 1110, .45, "suspicious", t)
    elif i == 15:
        map_base(d); road(d, MAIN, FLOW); road(d, MAIN, JAM, 44, ease(seg(lt, .1, .7)))
        server(d, 860, 1110, .45, "shock", t)
    elif i == 16:  # real cars take the detour
        map_base(d); road(d, MAIN, JAM); det = [(80, 1140), (200, 1180), (520, 1200), (760, 1000), (1000, 600)]
        road(d, det, FLOW, 34, ease(seg(lt, 0, .6)))
        for k in range(3):
            u = min(1, max(0, (lt - .3 - k * .3) / 1.2)); x, y = along(det, u)
            rrect(d, x - 28, y - 18, x + 28, y + 18, 8, fill=(60, 120, 220), outline=DARK, w=3)
        arrowhead(d, 760, 1000, -1.1, 40, FLOW)
    elif i == 17:
        rrect(d, 200, 560, 880, 900, 40, fill=WHITE); poly(d, [(320, 890), (420, 890), (300, 990)], WHITE)
        for k in range(3): circ(d, 430 + k * 110, 730, 26 * (1 + .3 * math.sin(lt * 10 - k)), fill=DARK)
        raccoon(d, 880, 1150, .5, "suspicious", t)
    elif i == 18:
        phone(d, 330, 870, .8, "suspicious", t, screen=(30, 36, 60)); wagon(d, 760, 1020, .55, t)
        label(d, "WAGON???", 760, 640, 70 * pop(lt, .2), ACC, 7)
        rrect(d, 120, 450, 960, 540, 20, fill=PANEL, outline=PANEL2, w=4); label(d, "CAR · BIKE · WALK · ???", 540, 495, 38, WHITE)
    elif i == 19:  # tomorrow: striped pitch
        for k in range(8): rrect(d, 100, 460 + k * 95, 980, 555 + k * 95, 0, fill=(56, 150, 80) if k % 2 else (40, 126, 62))
        line(d, [(100, 460), (980, 460), (980, 1220), (100, 1220), (100, 460)], WHITE, 6); line(d, [(100, 840), (980, 840)], WHITE, 6); circ(d, 540, 840, 110, outline=WHITE, w=6)
    elif i == 20:
        for k in range(8): rrect(d, 100, 460 + k * 95, 980, 555 + k * 95, 0, fill=(56, 150, 80) if k % 2 else (40, 126, 62))
        rrect(d, 420, 640, 660, 900, 20, fill=(200, 200, 210), outline=DARK, w=6); rrect(d, 420, 640, 660, 700, 20, fill=(150, 150, 160)); label(d, "PAINT", 540, 800, 48, DARK)
        xmark(d, 540, 770, 180 * pop(lt, .2, .2))
    elif i == 21: cracked(d, lt, t)
    elif i == 22: hook_pose(d, t, .4, "happy", "happy", lt)
    elif i == 23:
        e = lt > dur - .2; hook_pose(d, 0 if e else t, .4, "neutral", "suspicious", 0 if e else lt)

def honk(): return (R.tone(392, .25, .2, "sq") * .3 + R.tone(494, .25, .2, "sq") * .3)
def blip(): return R.tone(1800, .06, .03) * .6
def rattle():
    n = int(1.2 * SR); out = np.zeros(n); rng = np.random.default_rng(4)
    for _ in range(24): at = int(rng.uniform(0, 1.15) * SR); x = R.onepole(R.noise(.03, .01), .5) * rng.uniform(.2, .5); e = min(n, at + len(x)); out[at:e] += x[:e - at]
    return out
EV = {0: [(0, "whoosh"), (1.4, "honk")], 1: [(.5, "thud")], 2: [(k * .12, "tick") for k in range(10)], 3: [(0, "pop")], 4: [(.1, "pop")],
      5: [(.2, "click"), (.4, "ding")], 6: [(k * .3, "blip") for k in range(4)], 7: [(.25, "buzz")], 8: [(.3, "pop"), (.5, "blip"), (.9, "blip")],
      9: [(.2, "down")], 10: [(0, "thud"), (.1, "honk")], 11: [(0, "riser")], 12: [(0, "rattle")], 13: [(0, "down")], 14: [(k * .1, "tick") for k in range(10)],
      15: [(.1, "zap")], 16: [(0, "whoosh"), (.4, "honk")], 17: [(0, "pop")], 18: [(.2, "boink")], 19: [(0, "whoosh")], 20: [(.2, "buzz")],
      21: [(.1, "jingle")], 22: [(0, "whoosh")], 23: [(.1, "whoosh")]}
K.setup(HEAD, scene, ("HOW DOES THE MAP", "KNOW THERE'S TRAFFIC?"), EV, flash={1, 10, 15}, punch={1: .1, 2: .08, 3: .08, 7: .08, 10: .14, 15: .12, 18: .08, 21: .1},
        shake=[(1, .5, .25), (10, 0, .3), (15, .1, .25)], extra={0: [1.4, 2.2], 2: [.6, 1.2], 6: [.6, 1.2], 8: [.6, 1.4], 12: [.9, 1.8, 2.4], 14: [.4, 1.2], 16: [.6, 1.2], 18: [.9]},
        badge=("THAT WAGON", 2, 11, 1180, 620),
        sfx={"honk": honk, "blip": blip, "rattle": rattle}, gain={"honk": .3, "blip": .3, "rattle": .35})
if __name__ == "__main__": K.main()
