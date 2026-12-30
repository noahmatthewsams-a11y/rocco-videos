"""Episode 22 (v2 format) - Stadium grass is lying to you (how pitch stripes work, soccer edge).
Props come from ep22_pitch_stripes.py. Run: python3 episodes/ep22v2_lying_grass.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *
from ep22_pitch_stripes import pitch_persp, pitch_top, mower, side_lane, eye, rulebook, LIGHT, DARKG, SOIL, MOWER

HEAD = [""] * 17

def glare_pose(d, t, flip=0., rmood="suspicious"):
    pitch_persp(d, flip, glint=1, t=t)
    raccoon(d, 300, 1080, 1.2, rmood, t, glass=True)

def blades(d, dirn, col, t, glint=False):
    for k in range(10):
        x = 420 + k * 56; line(d, [(x, 1120), (x + dirn * 90, 1000)], col, 14)
        if glint and (k + int(t * 6)) % 3 == 0: burst(d, x + 60, 1030, 26, WHITE, 6, t)
    rrect(d, 340, 1120, 1000, 1170, 0, fill=SOIL)

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 1: Rocco glaring at the striped pitch
        glare_pose(d, t, 0, "suspicious" if lt < 1.0 else "angry")
        big(d, "THE GRASS IS LYING", 380, 84, ACC, 1, wob=.5, t=t)
    elif i == 1:
        glare_pose(d, t, 0, "neutral"); paw(d, 360, 1080, 560, 900, 44); big(d, "WATCH.", 400, 130, WHITE, pop(lt, 0))
    elif i == 2:   # Rocco marches to the far end
        u = ease(seg(lt, 0, dur)); pitch_persp(d, 0)
        raccoon(d, 540 + 30 * math.sin(lt * 12), 1150 - 470 * u, 1.0 - .7 * u, "neutral", t, glass=True)
        big(d, "WALK TO THE OTHER END", 400, 76, WHITE, pop(lt, 0))
    elif i == 3:   # FLIPPED
        pitch_persp(d, 1); raccoon(d, 540, 680, .3, "shock", t)
        big(d, "FLIPPED.", 420, 160, ACC, pop(lt, 0, .15), wob=1, t=t)
    elif i == 4:
        for k, (dx, col) in enumerate(((-1, DARKG), (1, LIGHT))):
            x = 360 + k * 360; line(d, [(x, 1120), (x + dx * 140, 760)], col, 46 * pop(lt, k * .15)); circ(d, x, 1120, 30, fill=SOIL)
        big(d, "SAME GRASS", 430, 110, WHITE, pop(lt, 0)); label(d, "=", 540, 940, 140 * pop(lt, .3), WHITE, 8)
    elif i == 5:
        pitch_persp(d, 1); rrect(d, 400, 600, 680, 900, 24, fill=(210, 214, 226), outline=DARK, w=6); label(d, "PAINT", 540, 790, 52, DARK)
        xmark(d, 540, 760, 220 * pop(lt, .05, .2)); big(d, "0% PAINT", 420, 130, ACC, pop(lt, 0))
    elif i == 6:   # roller goes one way, then back
        half = dur / 2
        if lt < half:
            x = -150 + 1300 * seg(lt, 0, half); side_lane(d, 1020, 1, prog=x - 150, t=t); mower(d, x, 900, .8, "happy", t, 1)
        else:
            x = 1230 - 1300 * seg(lt, half, dur); side_lane(d, 820, 1, t=t); side_lane(d, 1120, -1, prog=x + 150, t=t); mower(d, x, 1000, .65, "smug", t, -1)
        big(d, "HEAVY ROLLER", 430, 100, WHITE, 1)
    elif i in (7, 8):
        eye(d, 180, 760, 1.2); blades(d, -1, DARKG, t)
        if i == 8: big(d, "DARK.", 870, 170, DARKG, pop(lt, 0), 10)
        else: big(d, "TOWARD YOU?", 430, 100, WHITE, pop(lt, 0))
    elif i in (9, 10):
        eye(d, 180, 760, 1.2); circ(d, 920, 520, 60, fill=ACC); blades(d, 1, LIGHT, t, glint=(i == 10))
        if i == 10: big(d, "LIGHT.", 870, 170, LIGHT, pop(lt, 0), 10)
        else: big(d, "AWAY?", 430, 120, WHITE, pop(lt, 0))
    elif i == 11:
        rulebook(d, 540, 840, .9, ease(seg(lt, .4, .7))); big(d, "THERE ARE RULES", 400, 90, ACC, pop(lt, 0))
    elif i == 12:
        pitch_top(d, "across", prog=ease(seg(lt, 0, dur * .9))); big(d, "STRAIGHT LINES", 380, 96, WHITE, pop(lt, 0))
    elif i == 13:
        pitch_top(d, "circles"); xmark(d, 540, 840, 240 * pop(lt, .05, .2)); big(d, "NO CIRCLES", 380, 110, RED, pop(lt, 0))
    elif i == 14:   # Rocco riding a mower across the pitch
        pitch_persp(d, 0); x = 1300 - 1000 * ease(seg(lt, 0, dur))
        mower(d, x, 1000, .9, "happy", t, -1); raccoon(d, x + 10, 800, .7, "happy", t)
        big(d, "COULD YOU MOW THIS?", 400, 80, ACC, pop(lt, 0))
    elif i == 15: yes_no(d, lt)
    elif i == 16:
        if lt < dur - .45: cracked(d, lt, t)
        else:
            e = lt > dur - .15; glare_pose(d, 0 if e else t, 0, "suspicious"); big(d, "THE GRASS IS LYING", 380, 84, ACC, 1)

def mow():
    n = int(1.6 * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * 52 * tt)) * .3 + np.sin(2 * np.pi * 104 * tt) * .3
    return R.onepole(x, .15) * np.minimum(1, tt / .1) * np.minimum(1, (1.6 - tt) / .3)
def swish(): return R.onepole(R.noise(.25, .1), .35) * 1.2
EV = {0: [], 1: [(0, "pop")], 2: [(k * .25, "tick") for k in range(5)], 3: [(.45, "vboom")], 4: [(0, "pop"), (.15, "pop")], 5: [(.05, "buzz")],
      6: [(0, "mow")], 7: [(0, "swish")], 8: [(0, "pop")], 9: [(0, "swish")], 10: [(.2, "ding")], 11: [(0, "thud")], 12: [(0, "whoosh")],
      13: [(.6, "buzz")], 14: [(0, "mow")], 15: [(0, "pop"), (.2, "pop")], 16: [(.05, "jingle")]}
K.setup(HEAD, scene, ("", ""), EV, house=False, flash={3}, punch={1: .1, 3: .16, 5: .1, 8: .12, 10: .12, 13: .12, 15: .1, 16: .1},
        shake=[(3, .05, .35), (13, 0, .25)], extra={6: [1.4], 12: [.6]}, overlay=K.zoom_beats({0: [1.0], 6: [.7, 2.1]}),
        sfx={"mow": mow, "swish": swish}, gain={"mow": .18, "swish": .3})
if __name__ == "__main__": K.main()
