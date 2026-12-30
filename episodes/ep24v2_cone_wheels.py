"""Episode 24 (v2 format) - Trains steer themselves. With cones. Asks the vote for Mon Jan 11.
Props come from ep24_train_wheels.py. Run: python3 episodes/ep24v2_cone_wheels.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *
from ep24_train_wheels import curve, car_on_curve, rails_front, wheelset, wheel_char, train_side, vote, RL, RR, RY, STEEL, STEEL_D, RAIL

HEAD = [""] * 17

def ride_pose(d, t, lt=0., rmood="happy", speed=1.):
    """Rocco surfing on the roof of a speeding train."""
    for k in range(7):
        y = 520 + k * 90; x = (1200 - (lt * 1400 * speed + k * 260)) % 1400 - 200
        line(d, [(x, y), (x + 160, y)], mix(WHITE, BG_TOP, .55), 8)
    rrect(d, 0, 1100, 1080, 1130, 0, fill=RAIL)
    for k in range(9): rrect(d, (k * 140 - lt * 600 * speed) % 1260 - 120, 1130, (k * 140 - lt * 600 * speed) % 1260 - 60, 1160, 4, fill=(110, 76, 50))
    train_side(d, 540, 1000, 1.25, t)
    raccoon(d, 540, 640 - 10 * abs(math.sin(lt * 8)), .9, rmood, t)

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 1: Rocco train-surfing, no steering wheel anywhere
        ride_pose(d, t, lt, "happy"); big(d, "NO STEERING WHEEL", 360, 86, ACC, 1, wob=.5, t=t)
    elif i == 1:
        ride_pose(d, t, lt, "shock"); big(d, "CONES?!", 380, 150, PINK, pop(lt, 0), wob=1, t=t)
    elif i == 2:
        train_side(d, 540, 900, 1.0, t); s = ease(seg(lt, 0, .4)); circ(d, 650, 970, 130 * s, outline=WHITE, w=12)
        big(d, "LOOK.", 420, 130, WHITE, pop(lt, 0))
    elif i == 3:
        rails_front(d); wheelset(d, 0, False, t, None, ACC, ACC)
        for x, sd in ((RL, -1), (RR, 1)): arrowhead(d, x - sd * 10, RY - 70, math.pi / 2, 30 * pop(lt, .3), ACC)
        big(d, "CONES.", 430, 140, ACC, pop(lt, 0)); label(d, "(SLOPE EXAGGERATED)", 540, 1140, 32, MUTED)
    elif i == 4:
        rrect(d, 260, 840, 820, 880, 14, fill=STEEL_D)
        wheel_char(d, 270, 860, 170, "shock", t, t * 2); wheel_char(d, 810, 860, 170, "shock", t, t * 2)
        rrect(d, 490, 800 - 30 * pop(lt, .2), 590, 900 - 30 * pop(lt, .2), 14, fill=ACC); arc(d, 540, 790, 36, 180, 360, ACC, 12)
        big(d, "LOCKED TOGETHER", 420, 90, WHITE, pop(lt, 0))
    elif i == 5:
        for x in (300, 780): wheel_char(d, x, 840, 160, "neutral", t, lt * 8)
        rrect(d, 300, 830, 780, 850, 8, fill=STEEL_D); big(d, "SAME SPIN", 420, 120, CYAN, pop(lt, 0))
    elif i == 6:   # CURVE!
        curve(d); car_on_curve(d, .1 + .2 * seg(lt, 0, dur), s=1.2)
        raccoon(d, 820, 1150, .6, "shock", t); big(d, "CURVE!", 420, 160, RED, pop(lt, 0, .15), wob=1, t=t)
    elif i == 7:
        rails_front(d); dx = 34 * ease(seg(lt, .1, .7)); wheelset(d, dx, False, t)
        line(d, [(620, 600), (880 + dx, 600)], ACC, 14); arrowhead(d, 900 + dx, 600, 0, 60, ACC); big(d, "SLIDES OUT", 430, 110, WHITE, pop(lt, 0))
    elif i in (8, 9):
        rails_front(d); wheelset(d, 34, True, t)
        circ(d, RR, RY - 40, 36, outline=ACC, w=8); label(d, "FAT", RR + 130, 900, 60, ACC, 6)
        if i == 9: circ(d, RL, RY - 20, 36 * pop(lt, 0), outline=CYAN, w=8); label(d, "THIN", RL - 130, 900, 60 * pop(lt, 0), CYAN, 6)
        big(d, "OUTER = FAT" if i == 8 else "INNER = THIN", 430, 110, ACC if i == 8 else CYAN, pop(lt, 0))
    elif i == 10:
        u = ease(seg(lt, 0, dur * .9))
        for y, r, col in ((640, 120, ACC), (1000, 90, CYAN)):
            line(d, [(100, y + r), (1000, y + r)], RAIL, 8); x = 140 + r + 2 * math.pi * r * u * .95
            wheel_char(d, x, y, r, "happy", t, u * 2 * math.pi, look=(1, 0)); line(d, [(140 + r, y + r + 20), (x, y + r + 20)], col, 10)
        big(d, "BIGGER = FARTHER", 420, 96, WHITE, pop(lt, 0))
    elif i == 11:
        curve(d); car_on_curve(d, ease(seg(lt, 0, dur)) * .9 + .05, s=1.2); check(d, 300, 620, 90 * pop(lt, .3, .2))
        big(d, "IT TURNS ITSELF", 420, 96, GREEN, pop(lt, 0))
    elif i == 12:
        ride_pose(d, t, lt, "shock", .5); big(d, "THAT SQUEAL?", 380, 110, PINK, pop(lt, 0), wob=.8, t=t)
    elif i == 13:
        rails_front(d); wheelset(d, 52 + 3 * math.sin(lt * 40), False, t)
        for k in range(8): random.seed(k + int(lt * 12)); a = random.uniform(-.6, .6); r = random.uniform(30, 120); line(d, [(RR - 8, RY + 20), (RR - 8 + r * math.cos(a), RY + 20 + r * math.sin(a))], ACC, 5)
        big(d, "FLANGES SAVE YOU", 430, 90, ACC, pop(lt, 0))
    elif i in (14, 15):
        vote(d, lt, 0 if i == 14 else 2.2)
        if i == 15: [arrowhead(d, 220 + k * 640, 1060 + 24 * math.sin(lt * 12 + k), math.pi / 2, 60 * pop(lt, 0), ACC) for k in range(2)]
        big(d, "MONDAY'S CASE" if i == 14 else "VOTE BELOW", 380, 100, WHITE, pop(lt, 0))
    elif i == 16:
        if lt < dur - .45: cracked(d, lt, t)
        else:
            e = lt > dur - .15; ride_pose(d, 0 if e else t, 0, "happy"); big(d, "NO STEERING WHEEL", 360, 86, ACC, 1)

def clack(): a = R.onepole(R.noise(.05, .015), .6); return np.concatenate([a, np.zeros(int(.12 * SR)), a * .8])
def squeal():
    n = int(.25 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (3100 + 140 * np.sin(2 * np.pi * 9 * tt)) * tt) * .25 * np.minimum(1, tt / .05) * np.minimum(1, (.25 - tt) / .08)
EV = {0: [(0, "clack"), (.9, "clack")], 1: [(0, "boink")], 2: [(0, "whoosh")], 3: [(.3, "ding")], 4: [(.2, "clunk")], 5: [(0, "tick"), (.3, "tick")],
      6: [(.35, "vboom")], 7: [(.1, "whoosh")], 8: [(0, "pop")], 9: [(0, "pop")], 10: [(0, "whoosh")], 11: [(.3, "ding")], 12: [(.55, "squeal")],
      13: [], 14: [(.1, "pop"), (.45, "pop")], 15: [(0, "pop")], 16: [(.05, "jingle")]}
K.setup(HEAD, scene, ("", ""), EV, house=False, flash={6}, punch={1: .12, 3: .12, 6: .16, 8: .1, 9: .1, 11: .1, 12: .12, 14: .08, 16: .1},
        shake=[(6, .3, .35), (13, 0, .5)], extra={10: [.6], 14: [.6, 1.2]}, overlay=K.zoom_beats({0: [.8]}),
        sfx={"clack": clack, "squeal": squeal}, gain={"clack": .3, "squeal": .22})
if __name__ == "__main__": K.main()
