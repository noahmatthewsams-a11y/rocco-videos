"""Episode 21 (v2 format) - This raccoon just faked a traffic jam (how maps know there's traffic).
Rocco re-enacts the 2020 Berlin 99-phone wagon stunt (the real artist is credited in words, never drawn).
Props come from ep21_phone_traffic.py. Run: python3 episodes/ep21v2_fake_jam.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *
from ep21_phone_traffic import map_base, road, MAIN, along, wagon, phone, mini_phone, server, pin, JAM, FLOW, SLOW, ROAD

ASPH = (60, 64, 80)
def street(d, t):
    rrect(d, 0, 900, 1080, 1280, 0, fill=ASPH)
    for k in range(6): rrect(d, (k * 220 - t * 60) % 1300 - 160, 1080, (k * 220 - t * 60) % 1300 - 40, 1096, 4, fill=(230, 230, 236))
    for k in range(5): rrect(d, 40 + k * 220, 520 + (k % 2) * 80, 220 + k * 220, 900, 6, fill=(60, 50, 90) if k % 2 else (74, 62, 110))

def pull_pose(d, t, step=1., rmood="smug", x=560):
    """Rocco dragging the wagon of phones down an empty street."""
    street(d, t * step)
    wagon(d, x + 160, 1040, .75, t * step)
    rx = x - 230; bob = 12 * abs(math.sin(t * 6)) * step
    raccoon(d, rx, 960 - bob, .95, rmood, t)
    paw(d, rx + 50, 980 - bob, x - 150, 1000, 40)

HEAD = [""] * 16

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 1: mid-stride, the map inset already going red
        pull_pose(d, t, 1, "smug")
        rrect(d, 660, 440, 1010, 700, 20, fill=(226, 232, 240), outline=WHITE, w=6)
        p = .3 + .7 * ease(seg(lt, 0, 1.6)); line(d, [(690, 670), (800, 590), (990, 470)], (250, 250, 252), 30)
        line(d, [(690, 670), (690 + 110 * min(1, p * 2), 670 - 80 * min(1, p * 2))], JAM, 22)
        if p > .5: line(d, [(800, 590), (800 + 190 * (p - .5) * 2, 590 - 120 * (p - .5) * 2)], JAM, 22)
        big(d, "FAKE TRAFFIC JAM", 360, 90, RED, 1, wob=.6, t=t)
    elif i == 1:   # 99 phones
        wagon(d, 560, 980, 1.3, t)
        big(d, f"{int(99 * ease(seg(lt, 0, .9)))}", 520, 200, ACC, 1, 10); big(d, "PHONES", 680, 80, WHITE, pop(lt, .2))
    elif i == 2:
        pull_pose(d, t, 1, "happy"); big(d, "1 WAGON", 420, 120, WHITE, pop(lt, 0))
    elif i == 3:   # zero cars: empty street, tumbleweed
        street(d, 0); x = -100 + 1300 * seg(lt, 0, dur); y = 1040 - 40 * abs(math.sin(lt * 9))
        circ(d, x, y, 60, outline=(170, 130, 80), w=8); circ(d, x, y, 34, outline=(170, 130, 80), w=6)
        big(d, "0 CARS", 420, 140, ACC, pop(lt, 0))
    elif i == 4:   # every phone reports its speed
        server(d, 820, 620, .8, "neutral", t)
        for k in range(5):
            x = 160 + k * 130; mini_phone(d, x, 1080, 2.0)
            u = (lt * 1.1 + k / 5) % 1; pill(d, "2 MPH", x + (820 - x) * u, 1000 - 380 * u, 28, 1 - .4 * u, DARK, ACC, WHITE)
        big(d, "SPEED REPORTS", 430, 84, CYAN, pop(lt, .1))
    elif i == 5:   # 99 crawling dots
        map_base(d); road(d, MAIN, ROAD)
        for k in range(24): u = .2 + .4 * k / 24 + lt * .01; x, y = along(MAIN, u); circ(d, x, y, 13, fill=SLOW, outline=DARK, w=3)
        big(d, "CRAWLING...", 380, 100, SLOW, pop(lt, .1))
    elif i == 6:   # maps panics
        if int(lt * 8) % 2: rrect(d, 0, 300, 1080, 1290, 0, fill=(90, 20, 40))
        server(d, 540, 820, 1.3, "shock", t); big(d, "PANIC", 420, 150, RED, 1, wob=1, t=t)
    elif i == 7:
        map_base(d); road(d, MAIN, JAM, 56, ease(seg(lt, 0, .3))); big(d, "RED!", 420, 190, JAM, pop(lt, 0, .15), 10)
    elif i == 8:   # real drivers incoming
        map_base(d); road(d, MAIN, JAM)
        for k in range(3): x, y = along(MAIN, .05 + .08 * k + .1 * seg(lt, 0, dur)); rrect(d, x - 30, y - 20, x + 30, y + 20, 8, fill=(60, 120, 220), outline=DARK, w=3)
        big(d, "REAL DRIVERS?", 380, 96, WHITE, pop(lt, .05))
    elif i == 9:
        map_base(d); road(d, MAIN, JAM); det = [(80, 1140), (200, 1180), (520, 1200), (760, 1000), (1000, 600)]; road(d, det, FLOW, 34, ease(seg(lt, 0, .4)))
        for k in range(3):
            u = min(1, max(0, (lt - k * .15) / .7)); x, y = along(det, u); rrect(d, x - 30, y - 20, x + 30, y + 20, 8, fill=(60, 120, 220), outline=DARK, w=3)
        big(d, "REROUTED", 380, 120, FLOW, pop(lt, 0))
    elif i == 10:   # a real artist did this
        street(d, t * .5); wagon(d, 600, 1040, .75, t)
        pill(d, "BERLIN · 2020", 540, 600, 60, pop(lt, .1), DARK, ACC, ACC)
        big(d, "THIS REALLY HAPPENED", 420, 76, WHITE, pop(lt, .3))
        raccoon(d, 180, 1150, .5, "shock", t)
    elif i == 11:
        rrect(d, 200, 600, 880, 900, 40, fill=WHITE); poly(d, [(320, 890), (420, 890), (300, 990)], WHITE)
        for k in range(3): circ(d, 430 + k * 110, 750, 26 * (1 + .3 * math.sin(lt * 10 - k)), fill=DARK)
        big(d, "GOOGLE'S REPLY?", 420, 90, WHITE, pop(lt, 0))
    elif i == 12:   # not quite cracked wagons
        server(d, 330, 840, .9, "suspicious", t); wagon(d, 780, 1000, .6, t)
        rrect(d, 120, 480, 960, 570, 20, fill=PANEL, outline=PANEL2, w=4); label(d, "CAR · BIKE · WALK · WAGON??", 540, 525, 40, WHITE)
        big(d, "WAGON???", 1180, 110, ACC, pop(lt, .4), wob=.5, t=t)
    elif i == 13:
        pull_pose(d, t, .4, "smug"); big(d, "WOULD YOU?", 420, 120, ACC, pop(lt, 0))
    elif i == 14: yes_no(d, lt)
    elif i == 15:
        if lt < dur - .45: cracked(d, lt, t)
        else:
            e = lt > dur - .15; pull_pose(d, 0 if e else t, 1, "smug")
            rrect(d, 660, 440, 1010, 700, 20, fill=(226, 232, 240), outline=WHITE, w=6); line(d, [(690, 670), (800, 590), (990, 470)], (250, 250, 252), 30)
            line(d, [(690, 670), (690 + 66, 670 - 48)], JAM, 22); big(d, "FAKE TRAFFIC JAM", 360, 90, RED, 1)

def rattle():
    n = int(1.6 * SR); out = np.zeros(n); rng = np.random.default_rng(4)
    for _ in range(30): at = int(rng.uniform(0, 1.55) * SR); x = R.onepole(R.noise(.03, .01), .5) * rng.uniform(.2, .5); e = min(n, at + len(x)); out[at:e] += x[:e - at]
    return out
def honk(): return (R.tone(392, .25, .2, "sq") * .3 + R.tone(494, .25, .2, "sq") * .3)
def alarm(): return np.concatenate([R.tone(880, .12, .1, "sq") * .3, R.tone(660, .12, .1, "sq") * .3] * 3)
def cricket(): return np.concatenate([np.pad(R.tone(4200, .05, .02) * .4, (0, int(.12 * SR) - int(.05 * SR))) for _ in range(4)])
EV = {0: [(0, "rattle")], 1: [(k * .09, "tick") for k in range(10)], 2: [(0, "pop")], 3: [(.2, "cricket")], 4: [(.2, "blip")], 5: [],
      6: [(0, "alarm")], 7: [(.42, "vboom")], 8: [(.1, "honk")], 9: [(0, "whoosh")], 10: [(0, "scratch")], 11: [(0, "pop")], 12: [(.4, "boink")],
      13: [], 14: [(0, "pop"), (.2, "pop")], 15: [(.05, "jingle")]}
def blip(): return R.tone(1800, .06, .03) * .6
K.setup(HEAD, scene, ("", ""), EV, house=False, flash={7, 10}, punch={1: .1, 3: .1, 6: .12, 7: .16, 9: .1, 10: .12, 12: .1, 14: .1, 15: .1},
        shake=[(6, 0, .6), (7, 0, .3)], extra={4: [1.0, 2.0], 5: [.6], 13: [.5]}, overlay=K.zoom_beats({4: [1.5]}),
        sfx={"rattle": rattle, "honk": honk, "alarm": alarm, "cricket": cricket, "blip": blip},
        gain={"rattle": .3, "honk": .3, "alarm": .22, "cricket": .25, "blip": .3})
if __name__ == "__main__": K.main()
