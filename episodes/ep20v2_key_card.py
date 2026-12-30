"""Episode 20 (v2 format) - Rocco gets locked out: your phone didn't kill your hotel key.
New format test (Dec 30): ~20 s, no question box, frame 1 is the story moment (Rocco locked out),
bold-claim hook, Rocco is the character the story happens to, one-word comment prompt at the end.
Props come from ep20_key_card.py. Run: python3 episodes/ep20v2_key_card.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *
from ep20_key_card import keycard, lock, phone, magnet, field_lines, CARD, STRIPE, MAG, STEEL, DOOR

WALLET = (150, 70, 50); WALLET_D = (100, 44, 30)

def big(d, txt, y, sz, col, s=1., stroke=9):
    if s > .05: label(d, txt, 540, y, sz * s, col, stroke)

def wallet_phone(d, x, y, s=1., mood="smug", t=0., opn=1., glow=0.):
    """Phone in a flip wallet case; the flap's round clasp is a magnet."""
    phone(d, x, y, s, mood, t)
    fx = x - 110 * s - 200 * s * opn
    rrect(d, fx, y - 200 * s, x - 110 * s + 10, y + 200 * s, 22 * s, fill=WALLET, outline=WALLET_D, w=6)
    for k in range(3): rrect(d, fx + 20 * s, y - 150 * s + k * 70 * s, x - 130 * s, y - 100 * s + k * 70 * s, 8 * s, fill=WALLET_D)
    cx, cy = fx + 18 * s, y
    if glow: circ(d, cx, cy, (46 + 14 * math.sin(t * 9)) * s * glow, fill=mix(MAG, BG_TOP, .4))
    circ(d, cx, cy, 30 * s, fill=MAG, outline=(120, 20, 30), w=5); circ(d, cx, cy, 12 * s, fill=STEEL)
    return cx, cy

LX, LY = 760, 820
def door_pose(d, t, lt=0., led=RED, rmood="angry", jab=0.):
    """Frame 1: Rocco jamming the card into the lock, red light."""
    rrect(d, 560, 430, 1000, 1270, 18, fill=DOOR, outline=(60, 36, 24), w=8)
    rrect(d, 600, 470, 960, 640, 10, outline=(70, 44, 30), w=6); label(d, "412", 780, 555, 70, ACC, 6)
    lock(d, LX, LY, 1.0, led, t)
    raccoon(d, 330, 1010, 1.15, rmood, t)
    px, py = 470 + 120 + 30 * jab, 900 - 70
    paw(d, 400, 1000, px, py, 44)
    keycard(d, px + 40, py - 60, .55, "dead", t, a=-.25)

def lock_buzz(d, lt):
    if int(lt * 8) % 2 == 0: burst(d, LX, LY - 95, 70, RED, 10, lt)

HEAD = [""] * 15

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 1: locked out, red light, Rocco furious
        door_pose(d, t, lt, RED, "angry", jab=abs(math.sin(lt * 9)) * (lt < 1.2)); lock_buzz(d, lt)
        big(d, "LOCKED OUT.", 380, 104, RED, 1)
    elif i == 1:   # he blames the phone
        raccoon(d, 330, 1000, 1.1, "angry", t)
        paw(d, 420, 980, 560, 880, 44)
        phone(d, 790, 840, .95, "shock", t, a=.08 * math.sin(lt * 12))
        big(d, "YOU DID THIS.", 380, 92, WHITE, pop(lt, .05))
    elif i == 2:   # weak stripe: the stripe wobbles and flakes
        keycard(d, 540, 820, 1.9, "sad", t, a=.05 * math.sin(lt * 10), wipe=.15 * seg(lt, 0, dur))
        big(d, "WEAK STRIPE", 430, 96, ACC, pop(lt, .1))
    elif i == 3:   # 9x bars
        g1 = ease(seg(lt, .1, .6)); g2 = ease(seg(lt, .5, 1.8)); base, top = 1150, 560
        for x, val, col, l1, g in ((330, 300, PINK, "HOTEL KEY", g1), (750, 2750, CYAN, "CREDIT CARD", g2)):
            h = (base - top) * val / 2750 * g; rrect(d, x - 130, base - max(10, h), x + 130, base, 16, fill=col); label(d, l1, x, base + 50, 42, WHITE, 5)
        big(d, "9X EASIER", 430, 110, ACC, pop(lt, 1.9))
        raccoon(d, 330, 880, .55, "shock" if lt > 1.9 else "neutral", t)
    elif i in (4, 5):   # phone on the test bench
        rrect(d, 120, 1060, 960, 1110, 10, fill=(70, 74, 96))
        phone(d, 400, 860, .8, "neutral" if i == 4 else "smug", t); keycard(d, 720, 980, .5, "neutral", t)
        if i == 4: big(d, "LAB TEST", 430, 96, WHITE, pop(lt, 0))
        else:
            for k, ok in enumerate([True, False, True, True]):
                s = pop(lt, k * .1); x = 240 + k * 200
                if s > .05: (check(d, x, 580, 60 * s) if ok else xmark(d, x, 580, 60 * s))
            big(d, "MIXED.", 430, 120, ACC, pop(lt, .15))
    elif i == 6:   # spotlight hunt for the real killer
        raccoon(d, 540, 1000, 1.0, "suspicious", t, glass=True)
        a = math.sin(lt * 3); sx = 540 + 320 * a
        poly(d, [(540, 300), (sx - 160, 1180), (sx + 160, 1180)], mix(BG_TOP, ACC, .18))
        big(d, "THE REAL KILLER?", 430, 88, WHITE, pop(lt, .05))
    elif i == 7:   # the wallet flips open: magnet clasp
        cx, cy = wallet_phone(d, 640, 840, 1.0, "smug", t, ease(seg(lt, 0, .3)), glow=1)
        field_lines(d, cx, cy, 180, t, MAG)
        big(d, "A MAGNET.", 430, 110, MAG, pop(lt, .1))
    elif i == 8:   # the card goes in right next to it
        cx, cy = wallet_phone(d, 640, 840, 1.0, "smug", t, 1, glow=1)
        u = ease(seg(lt, .2, dur - .2)); keycard(d, 560 - 140 * u, 1150 - 300 * u, .5, "shock", t, a=-.2)
        raccoon(d, 200, 1170, .55, "neutral", t)
        pill(d, "PHONE WALLET CLASP", 540, 430, 50, pop(lt, .1), WHITE, MAG, WHITE)
    elif i == 9:   # SNAP: the stripe is wiped
        w = ease(seg(lt, 0, .5)); cx, cy = wallet_phone(d, 640, 840, 1.0, "happy", t, 1 - ease(seg(lt, 0, .12)))
        keycard(d, 420, 850, .6, "dead", t, a=-.2, wipe=w)
        for k in range(16):
            random.seed(k); a = random.uniform(-3.1, 0); r = 60 + 520 * w
            rrect(d, 420 + r * math.cos(a), 820 + r * math.sin(a), 442 + r * math.cos(a), 870 + r * math.sin(a), 3, fill=STRIPE)
        big(d, "SNAP.", 430, 150, WHITE, pop(lt, 0, .15))
    elif i == 10:   # never held your credit card
        rrect(d, 300, 640, 780, 940, 24, fill=(70, 110, 220)); rrect(d, 300, 700, 780, 750, 0, fill=DARK); label(d, "**** 1234", 540, 860, 56, WHITE)
        xmark(d, 540, 790, 220 * pop(lt, .3, .2))
        big(d, "NEVER ON IT", 430, 100, WHITE, pop(lt, .1))
    elif i == 11:   # what is on it
        keycard(d, 540, 820, 1.7, None, t, xray=1)
        for k, (tag, val, col) in enumerate((("ROOM", "412", ACC), ("DATES", "JAN 4-6", CYAN))):
            s = pop(lt, .1 + k * .5); yy = 830 + k * 80
            label(d, tag, 370, yy, 50 * s, MUTED); label(d, val, 650, yy, 64 * s, col)
        big(d, "THAT'S IT.", 430, 100, GREEN, pop(lt, 1.3))
    elif i == 12:   # locked out before?
        door_pose(d, t, lt, RED, "sad"); big(d, "LOCKED OUT BEFORE?", 380, 80, WHITE, pop(lt, 0))
    elif i == 13:   # YES / NO
        for k, (x, txt, col) in enumerate(((300, "YES", GREEN), (780, "NO", RED))):
            s = pop(lt, k * .2) * (1 + .06 * math.sin(lt * 10 + k * 3))
            if s > .05: rrect(d, x - 190 * s, 760 - 120 * s, x + 190 * s, 760 + 120 * s, 40, fill=mix(PANEL, col, .35), outline=col, w=10); label(d, txt, x, 760, 110 * s, WHITE, 8)
        for k in range(2): arrowhead(d, 300 + k * 480, 1000 + 24 * math.sin(lt * 12 + k), math.pi / 2, 60, ACC)
        big(d, "COMMENT", 1120, 70, ACC, 1, 7)
    elif i == 14:   # Case cracked, then cut back to frame 1 for the loop
        if lt < dur - .45: cracked(d, lt, t)
        else:
            e = lt > dur - .15; door_pose(d, 0 if e else t, 0, RED, "angry", 0); big(d, "LOCKED OUT.", 380, 104, RED, 1)

def bzzt(): return R.onepole(R.tone(110, .35, .3, "sq") * .5 + R.tone(117, .35, .3, "sq") * .5, .25) * .8
def snap(): return R.onepole(R.noise(.06, .02), .7) * 1.2 + np.pad(R.sweep(1600, 300, .05, .02), (0, int(.06 * SR) - int(.05 * SR)))
def wipe(): return R.sweep(2400, 200, .45, .3) * .5 + R.onepole(R.noise(.45, .2), .4) * .4
EV = {0: [(0, "bzzt"), (.9, "bzzt")], 1: [(0, "whoosh")], 2: [(0, "pop")], 3: [(.1, "riser"), (1.9, "thud")], 4: [(0, "click")], 5: [(0, "pop")],
      6: [], 7: [(0, "whoosh")], 8: [(.2, "whoosh")], 9: [(0, "snap"), (.12, "wipe"), (.5, "thud")], 10: [],
      11: [(.1, "pop"), (.6, "pop")], 12: [], 13: [(0, "pop"), (.2, "pop")], 14: [(.05, "jingle")]}
K.setup(HEAD, scene, ("", ""), EV, house=False, flash={9}, punch={0: .0, 1: .1, 3: .06, 5: .1, 7: .12, 9: .16, 10: .1, 13: .1, 14: .1},
        shake=[(0, 0, .35), (0, .9, .3), (9, 0, .35), (12, 0, .25)], extra={3: [1.9], 8: [.6], 11: [.6, 1.3]},
        overlay=K.zoom_beats({2: [.7], 6: [.5]}),
        sfx={"bzzt": bzzt, "snap": snap, "wipe": wipe}, gain={"bzzt": .22, "snap": .55, "wipe": .4})
if __name__ == "__main__": K.main()
