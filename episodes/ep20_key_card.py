"""Episode 20 - Myth Court: What does your hotel key card really know about you?
Answers the Ep. 18 vote (hotel key card vs noise-cancelling headphones; built before the vote post went out,
so it takes the option teased first). Generic card, lock, phone and magnet; no hotel brands.
Run: python3 episodes/ep20_key_card.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *

CARD = (246, 248, 252); STRIPE = (60, 50, 70); BRASS = (214, 176, 90); MAG = (226, 60, 70); STEEL = (200, 208, 222)
WOOD = (120, 76, 44); DOOR = (92, 58, 40)

# ---------------- props ----------------
def keycard(d, x, y, s=1., mood="neutral", t=0., a=0., xray=0., wipe=0., look=(0, 0)):
    """Key-card character, (x, y) = centre. xray 0..1 shows the data rows; wipe 0..1 scatters the stripe."""
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [(px + 12, py + 14) for px, py in [q(-200, -125), q(200, -125), q(200, 125), q(-200, 125)]], SHADOW)
    poly(d, [q(-200, -125), q(200, -125), q(200, 125), q(-200, 125)], CARD)
    if wipe < 1:   # magnetic stripe, broken up by the wipe
        rnd = random.Random(5)
        for k in range(20):
            if rnd.random() < wipe: continue
            X0 = -200 + k * 20
            poly(d, [q(X0, -95), q(X0 + 20, -95), q(X0 + 20, -45), q(X0, -45)], STRIPE)
    poly(d, [q(-200, -125), q(200, -125), q(200, -110), q(-200, -110)], PINK)
    if xray > 0:
        poly(d, [q(-170, -30), q(170, -30), q(170, 110), q(-170, 110)], mix(CARD, DARK, .9 * xray))
    else:
        cx, cy = q(60, 45); oface(d, cx, cy, 70 * s, mood, t, look, skin=CARD)
        cx, cy = q(-130, 60); label(d, "KEY", cx, cy, 34 * s, mix(CARD, DARK, .45))

def card_rows(d, x, y, n, lt, starts):
    """Data rows that type onto the x-rayed card: ROOM / DATES / CODE."""
    rows = [("ROOM", "412", ACC), ("DATES", "JAN 4-6", CYAN), ("CODE", "7F-3A-91", GREEN)]
    for k in range(n):
        s = pop(lt, starts[k]) if starts[k] is not None else 1
        if s <= .05: continue
        tag, val, col = rows[k]; yy = y - 5 + k * 44
        label(d, tag, x - 95, yy, 28 * s, MUTED); label(d, val, x + 60, yy, 34 * s, col)

def lock(d, x, y, s=1., led=None, t=0.):
    """Door with a card lock, (x, y) = centre of the lock body."""
    rrect(d, x - 70 * s, y - 150 * s, x + 70 * s, y + 150 * s, 22 * s, fill=(58, 62, 78), outline=(30, 32, 44), w=6)
    rrect(d, x - 40 * s, y - 120 * s, x + 40 * s, y - 70 * s, 8 * s, fill=DARK)
    circ(d, x, y - 95 * s, 12 * s, fill=led or (70, 80, 100))
    rrect(d, x - 52 * s, y - 20 * s, x + 52 * s, y - 8 * s, 4 * s, fill=DARK)   # card slot
    rrect(d, x - 110 * s, y + 40 * s, x + 20 * s, y + 80 * s, 18 * s, fill=BRASS, outline=(150, 120, 50), w=4)   # handle

def phone(d, x, y, s=1., mood="neutral", t=0., a=0., look=(0, 0)):
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    poly(d, [(px + 10, py + 12) for px, py in [q(-110, -200), q(110, -200), q(110, 200), q(-110, 200)]], SHADOW)
    poly(d, [q(-110, -200), q(110, -200), q(110, 200), q(-110, 200)], (40, 44, 60))
    poly(d, [q(-96, -180), q(96, -180), q(96, 180), q(-96, 180)], DARK)
    cx, cy = q(0, -10); pface(d, cx, cy, .62 * s, mood, t, look, lid=DARK)
    cx, cy = q(0, -170); circ(d, cx, cy, 6 * s, fill=(70, 74, 90))

def magnet(d, x, y, s=1., mood="smug", t=0., a=0.):
    """Kitchen-magnet character: a red horseshoe with steel tips."""
    q = lambda X, Y: rot(x + X * s, y + Y * s, x, y, a)
    pts_o = [q(160 * math.cos(u), -20 + 160 * math.sin(u)) for u in [math.pi * (1 + k / 20) for k in range(21)]]
    pts_i = [q(70 * math.cos(u), -20 + 70 * math.sin(u)) for u in [math.pi * (2 - k / 20) for k in range(21)]]
    poly(d, pts_o + [q(160, 150), q(70, 150)] + pts_i + [q(-70, 150), q(-160, 150)], MAG)
    for sd in (-1, 1): poly(d, [q(sd * 160, 110), q(sd * 70, 110), q(sd * 70, 160), q(sd * 160, 160)], STEEL)
    cx, cy = q(0, -120); oface(d, cx, cy, 52 * s, mood, t, skin=MAG)

def field_lines(d, x, y, r, t, col=PINK):
    for k in range(3):
        rr = r * (.6 + .35 * ((t * 1.5 + k / 3) % 1)); arc(d, x, y, rr, 200, 340, mix(col, BG_TOP, (t * 1.5 + k / 3) % 1), 6)

def tag_box(d, txt, x, y, s, col=WHITE, edge=CYAN):
    if s <= .05: return
    rrect(d, x - 210 * s, y - 70 * s, x + 210 * s, y + 70 * s, 20, fill=PANEL, outline=edge, w=6); label(d, txt, x, y, 56 * s, col)

def dock(d, x, y):
    """The defendant's box in Myth Court."""
    rrect(d, x - 260, y, x + 260, y + 150, 14, fill=WOOD, outline=(70, 40, 20), w=6)
    rrect(d, x - 280, y - 20, x + 280, y + 12, 8, fill=(132, 82, 46))

def court_bg(d, t, lt, g=0., mood="judge", rx=820, ry=640, rs=.62):
    rrect(d, 60, 420, 1020, 1240, 20, fill=(40, 30, 54)); rrect(d, 60, 420, 1020, 470, 20, fill=(56, 42, 74))
    for k in range(6): rrect(d, 100 + k * 160, 480, 150 + k * 160, 760, 8, fill=(52, 40, 70))
    rrect(d, rx - 170, ry + 70, rx + 170, ry + 210, 12, fill=WOOD, outline=(70, 40, 20), w=6)
    raccoon(d, rx, ry, rs, mood, t, gavel=g)

# ---------------- hook ----------------
LX, LY = 780, 840
def hook_pose(d, t, ins=0., led=None, rmood="neutral", cmood="suspicious"):
    """Frame-0 layout: the card sliding into the door lock, Rocco watching with the glass."""
    rrect(d, 560, 420, 1000, 1270, 18, fill=DOOR, outline=(60, 36, 24), w=8)
    rrect(d, 600, 470, 960, 700, 10, outline=(70, 44, 30), w=6); label(d, "412", 780, 560, 70, ACC, 6)
    lock(d, LX, LY, 1.0, led, t)
    keycard(d, 330 + 230 * ease(ins), 860 - 20 * ease(ins), .9, cmood, t, a=-.12 + .12 * ease(ins))
    raccoon(d, 210, 1150, .55, rmood, t, glass=True)

HEAD = ["", "YOUR NAME?", "NOPE.", "CREDIT CARD?", "NOPE.", "MYTH COURT", "CHARGE 1", "A 2003 POLICE EMAIL", "THE TRUTH?",
        "ROOM NUMBER", "YOUR DATES", "A CODE", "NOT GUILTY!", "CHARGE 2", "9X EASIER TO WIPE", "PHONES?", "TESTS: MIXED",
        "A KITCHEN MAGNET?", "WIPED.", "VERDICT", "MAGNET: GUILTY", "TOMORROW", "CASE CRACKED", "NOW...", "WHAT DOES YOURS KNOW?"]

def scene(i, d, lt, dur, t):
    if i == 0:   # card is already moving toward the lock on frame 0; the LED flicks green
        hook_pose(d, t, .25 + .75 * seg(lt, 0, 1.6), GREEN if lt > 1.7 else None, "neutral" if lt < 1.7 else "shock")
        if lt > 1.7: burst(d, LX, LY - 95, 60 * pop(lt, 1.7, .2), GREEN, 10, lt); pill(d, "CLICK", LX, LY - 230, 44, pop(lt, 1.75), DARK, GREEN, WHITE)
        if lt > 2.3:
            keycard(d, 330, 600, .55 * pop(lt, 2.3), None, t, xray=1); card_rows(d, 330, 600, 1, lt, [None])
    elif i in (1, 2, 3, 4):   # what it does NOT know
        keycard(d, 300, 930, .85, ("suspicious", "smug", "suspicious", "smug")[i - 1], t, look=(1, 0))
        what = "YOUR NAME" if i < 3 else "CARD NO."
        x = 760; s = pop(lt, 0, .25)
        if i in (1, 3):
            if i == 3:
                rrect(d, x - 190 * s, 720 - 120 * s, x + 190 * s, 720 + 120 * s, 20, fill=(70, 110, 220)); rrect(d, x - 190 * s, 650 * s + 720 * (1 - s), x + 190 * s, 690 * s + 720 * (1 - s), 0, fill=DARK)
                label(d, "**** 1234", x, 760, 44 * s, WHITE)
            else: tag_box(d, "HELLO, I'M...", x, 700, s, WHITE, PINK); label(d, "?", x, 850, 120 * s, PINK, 6)
            label(d, what, x, 1010, 54 * s, WHITE, 6)
        else:
            if i == 4:
                rrect(d, x - 190, 600, x + 190, 840, 20, fill=(70, 110, 220)); label(d, "**** 1234", x, 760, 44, WHITE)
            else: tag_box(d, "HELLO, I'M...", x, 700, 1, WHITE, PINK)
            xmark(d, x, 740, 150 * pop(lt, 0, .2)); label(d, "NOPE.", x, 1010, 96 * pop(lt, .05), RED, 8)
        raccoon(d, 880, 1180, .45, "suspicious" if i % 2 else "happy", t, glass=True)
    elif i == 5:
        court_bg(d, t, lt, g=1 - ease(seg(lt, .35, .5)) if lt < .5 else ease(seg(lt, .5, .9)) * .2, rx=540, ry=640, rs=.8)
        if lt > .5: burst(d, 690, 760, 90 * pop(lt, .5, .15), ACC, 10, lt)
        dock(d, 540, 1030); keycard(d, 540, 960, .55, "shock" if lt > .5 else "neutral", t)
    elif i == 6:
        court_bg(d, t, lt, g=.2 + .6 * seg(lt, 1.2, 1.5) * (1 - seg(lt, 1.6, 1.7)), mood="judge"); dock(d, 360, 1030)
        keycard(d, 360, 960, .55, "shock" if lt > 1.7 else "suspicious", t, a=.06 * math.sin(lt * 7))
        s = pop(lt, .15); rrect(d, 120, 470, 620, 760, 16, fill=(250, 244, 226), outline=(180, 150, 100), w=6)
        if s > .3:
            label(d, "CHARGE 1", 370, 530, 46 * s, RED)
            for k in range(2): rrect(d, 170, 590 + k * 46, 170 + (400 - k * 90) * seg(lt, .4 + k * .3, .7 + k * .3), 612 + k * 46, 6, fill=(200, 186, 160))
            label(d, "STORES YOUR CARD #", 370, 718, 34 * pop(lt, 1.0), DARK)
        if lt > 1.7: burst(d, 990, 760, 80 * pop(lt, 1.7, .15), ACC, 10, lt)
    elif i == 7:   # the 2003 chain email
        s = pop(lt, 0); rrect(d, 120, 470, 960, 1110, 22, fill=(236, 240, 248), outline=CYAN, w=6)
        rrect(d, 120, 470, 960, 550, 22, fill=CYAN); label(d, "FWD: FWD: FWD: WARNING!!", 540, 512, 42 * s, DARK)
        for k in range(6): rrect(d, 170, 600 + k * 62, 900 - (k % 3) * 110, 628 + k * 62, 8, fill=(196, 204, 222))
        pill(d, "2003", 820, 1000, 60, pop(lt, .9), DARK, ACC, ACC)
        n = int(seg(lt, 1.6, dur) * 6)
        for k in range(n): label(d, "FWD", 220 + (k * 137) % 640, 1060 - k * 70, 40, PINK, 5)
        raccoon(d, 220, 1180, .45, "suspicious", t, glass=True)
    elif i == 8:   # x-ray scan
        keycard(d, 540, 820, 1.4, None, t, xray=ease(seg(lt, 0, .3)))
        y = 640 + 360 * ((lt * 1.4) % 1); line(d, [(220, y), (860, y)], CYAN, 8)
        label(d, "SCANNING...", 540, 1120, 50, CYAN, 6)
    elif i in (9, 10, 11):
        keycard(d, 540, 820, 1.4, None, t, xray=1)
        n = i - 8; starts = [None] * n; starts[-1] = 0
        for k in range(n):
            tag, val, col = [("ROOM", "412", ACC), ("DATES", "JAN 4-6", CYAN), ("CODE", "7F-3A-91", GREEN)][k]
            s = pop(lt, 0) if k == n - 1 else 1; yy = 820 + k * 62
            label(d, tag, 380, yy, 40 * s, MUTED); label(d, val, 640, yy, 50 * s, col)
        raccoon(d, 880, 1180, .45, "neutral" if i < 11 else "happy", t, glass=True)
    elif i == 12:
        court_bg(d, t, lt, g=1 - ease(seg(lt, .05, .2)), mood="happy"); dock(d, 360, 1030); keycard(d, 360, 960, .55, "happy", t)
        stamp(d, "NOT GUILTY", 540, 560, 84, GREEN, pop(lt, .15, .2))
        if lt > .2: burst(d, 990, 760, 90 * pop(lt, .2, .15), ACC, 10, lt)
    elif i == 13:   # charge two: the phone in the dock next to the card
        court_bg(d, t, lt, g=.2, mood="judge"); dock(d, 360, 1030)
        keycard(d, 250, 970, .45, "sad", t, wipe=.35); phone(d, 470, 910, .42 * pop(lt, .2), "suspicious", t)
    elif i == 14:  # coercivity bars: hotel ~300 Oe vs credit card ~2,750 Oe
        g1 = ease(seg(lt, .3, 1.0)); g2 = ease(seg(lt, 1.0, 2.4))
        base = 1120; top = 580
        for x, val, mx, col, l1 in ((330, 300, 2750, PINK, "HOTEL KEY"), (750, 2750, 2750, CYAN, "CREDIT CARD")):
            h = (base - top) * val / mx * (g1 if x == 330 else g2)
            rrect(d, x - 120, base - max(10, h), x + 120, base, 14, fill=col)
            label(d, l1, x, base + 50, 40, WHITE, 5)
            if (g1 if x == 330 else g2) > .95: label(d, f"{val:,}", x, base - h - 50, 56, col, 6)
        label(d, "STRENGTH NEEDED TO WIPE", 540, 440, 40, MUTED)
        if lt > 2.6: label(d, "9X", 330, 760, 140 * pop(lt, 2.6), ACC, 9)
        keycard(d, 540, 1060, .3, "shock" if lt > 2.6 else "neutral", t)
    elif i == 15:
        phone(d, 540, 820, 1.0, "neutral", t, a=.1 * math.sin(lt * 8)); label(d, "?", 760, 560, 160 * pop(lt, .1), ACC, 8)
    elif i == 16:
        phone(d, 240, 900, .6, "smug", t)
        for k, ok in enumerate([True, False, True, True, False]):
            s = pop(lt, .1 + k * .18); x = 470 + (k % 3) * 200; y = 700 + (k // 3) * 240
            if s > .05:
                rrect(d, x - 80 * s, y - 80 * s, x + 80 * s, y + 80 * s, 16, fill=PANEL, outline=PANEL2, w=4)
                (check(d, x, y, 60 * s) if ok else xmark(d, x, y, 60 * s))
        pill(d, "MIXED RESULTS", 640, 1130, 50, pop(lt, .9), DARK, ACC, ACC)
    elif i == 17:  # the magnet sneaks in
        u = ease(seg(lt, 0, .6)); keycard(d, 330, 980, .7, "shock" if lt > .5 else "neutral", t)
        magnet(d, 1000 - 280 * u, 680, .85, "smug", t, a=.3)
        if lt > .5: field_lines(d, 520, 900, 220, t)
    elif i == 18:  # wiped
        w = ease(seg(lt, 0, .5)); keycard(d, 330, 980, .7, "dead" if lt > .4 else "shock", t, wipe=w)
        magnet(d, 720, 680, .85, "happy", t, a=.3)
        for k in range(14):
            random.seed(k); a = random.uniform(-2.6, -.4); r = 80 + 420 * w
            rrect(d, 250 + r * math.cos(a), 900 + r * math.sin(a), 270 + r * math.cos(a), 950 + r * math.sin(a), 3, fill=STRIPE)
    elif i == 19:
        court_bg(d, t, lt, g=.2, mood="judge"); dock(d, 360, 1030); phone(d, 360, 930, .42, "suspicious", t)
        stamp(d, "MAYBE", 360, 610, 90, ACC, pop(lt, .3, .2))
    elif i == 20:
        court_bg(d, t, lt, g=1 - ease(seg(lt, 0, .15)), mood="angry"); dock(d, 360, 1030); magnet(d, 360, 900, .5, "shock", t)
        stamp(d, "GUILTY", 360, 590, 100, RED, pop(lt, .1, .2))
        if lt > .15: burst(d, 990, 760, 90 * pop(lt, .15, .15), ACC, 10, lt)
    elif i == 21:  # tomorrow: a phone stuck in a red road
        for k in range(5): rrect(d, 120 + k * 180, 480, 260 + k * 180, 1180, 0, fill=(46, 58, 92) if k % 2 else (40, 50, 82))
        p = ease(seg(lt, .2, dur - .3)); line(d, [(140, 1120), (420, 900), (640, 860), (940, 560)], (90, 100, 130), 46)
        line(d, [(140, 1120), (140 + 280 * min(1, p * 1.5), 1120 - 220 * min(1, p * 1.5))], RED, 30)
        if p > .66: line(d, [(420, 900), (420 + 220 * (p - .66) * 3, 900 - 40 * (p - .66) * 3)], RED, 30)
        phone(d, 760, 900 - 30 * abs(math.sin(lt * 5)), .55, "suspicious" if lt < 1.2 else "smug", t, a=.15 * math.cos(lt * 4))
        if lt > 1.2: pill(d, "SNITCH", 760, 620, 50, pop(lt, 1.2), WHITE, RED, WHITE)
    elif i == 22: cracked(d, lt, t)
    elif i == 23: hook_pose(d, t, 0, None, "happy", "happy")
    elif i == 24:  # loop: back to frame 0's layout
        e = lt > dur - .2
        hook_pose(d, 0 if e else t, .25 * ease(seg(lt, .2, dur - .2)), None, "neutral", "suspicious")

def chime(): return (R.tone(1320, .3, .12) + R.tone(1760, .3, .15) * .6) * .6
def wipe(): return R.sweep(2400, 200, .45, .3) * .5 + R.onepole(R.noise(.45, .2), .4) * .4
def keyboard(): return np.concatenate([np.pad(R.tone(1900 + 200 * (k % 3), .02, .006) * .5, (0, int(.07 * SR) - int(.02 * SR))) for k in range(8)])
EV = {0: [(0, "whoosh"), (1.7, "click"), (1.75, "chime"), (2.3, "pop")], 1: [(0, "pop")], 2: [(0, "buzz")], 3: [(0, "pop")], 4: [(0, "buzz")],
      5: [(.48, "gavel")], 6: [(.15, "whoosh")], 7: [(0, "whoosh"), (.9, "pop"), (1.6, "keyboard")], 8: [(0, "zap")], 9: [(0, "pop")], 10: [(0, "pop")],
      11: [(0, "pop")], 12: [(.15, "gavel"), (.2, "ding")], 13: [(.2, "pop"), (.3, "whoosh")], 14: [(.3, "riser"), (2.6, "boom")], 15: [(.1, "boink")],
      16: [(.1 + k * .18, "tick") for k in range(5)], 17: [(0, "whoosh")], 18: [(0, "wipe"), (.4, "thud")], 19: [(.3, "pop")], 20: [],
      21: [(.2, "whoosh"), (1.2, "pop")], 22: [(.1, "jingle")], 23: [(0, "whoosh")], 24: [(.1, "whoosh")]}
K.setup(HEAD, scene, ("WHAT DOES YOUR HOTEL", "KEY CARD KNOW?"), EV, flash={12, 18, 20}, punch={2: .1, 4: .1, 5: .08, 12: .12, 14: .06, 18: .14, 20: .12, 22: .1},
        shake=[(5, .48, .25), (12, .15, .25), (18, .35, .3), (20, .05, .3)], extra={0: [1.7, 2.3], 7: [.9, 1.6, 2.4], 14: [1.0, 2.6, 3.4], 16: [.9], 21: [1.0]},
        badge=("CHARGE 2?", 5, 13, 1160, 560), overlay=K.zoom_beats({6: [1.0], 21: [1.15]}),
        sfx={"chime": chime, "wipe": wipe, "keyboard": keyboard}, gain={"chime": .35, "wipe": .4, "keyboard": .25})
if __name__ == "__main__": K.main()
