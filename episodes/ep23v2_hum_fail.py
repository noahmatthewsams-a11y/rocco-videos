"""Episode 23 (v2 format) - Shazam can't hear you hum (how song ID works).
Generic blue song-ID app, no logo. Props come from ep23_song_id.py. Run: python3 episodes/ep23v2_hum_fail.py <dir> [stills]"""
import rocco_kit as K
from rocco_kit import *
from ep23_song_id import phone, spectro, stars, links, fingerprint, ear, eye, PEAKS, GX0, GY0, GX1, GY1

HEAD = [""] * 15

def hum_pose(d, t, lt=0., notes=True, pmood="suspicious", rmood="happy"):
    raccoon(d, 330, 1000, 1.15, rmood, t)
    phone(d, 800, 860, .85, pmood, t, a=-.1, listen=1)
    if notes:
        for k in range(3):
            u = (lt * 1.1 + k / 3) % 1; label(d, "HMM", 470 + 240 * u, 780 - 90 * math.sin(u * 3), 48, PINK, 5)

def no_result(d, s):
    if s > .05: rrect(d, 620, 520 - 50 * s, 980, 520 + 50 * s, 20, fill=WHITE, outline=RED, w=6); label(d, "NO RESULT", 800, 520, 44 * s, RED)

def scene(i, d, lt, dur, t):
    if i == 0:   # frame 1: Rocco humming into the phone, the app already failing
        hum_pose(d, t, lt, True, "suspicious" if lt < .9 else "sad"); no_result(d, pop(lt, .9))
        big(d, "SHAZAM VS. HUMMING", 360, 84, ACC, 1, wob=.4, t=t)
    elif i == 1:
        hum_pose(d, t, lt, False, "neutral", "neutral"); big(d, "WATCH.", 400, 130, WHITE, pop(lt, 0))
    elif i == 2:   # the hum (sound-only beat after the words)
        hum_pose(d, t, lt, lt > .7, "suspicious", "happy"); big(d, "*HUMMING*", 400, 110, PINK, pop(lt, .7), wob=.5, t=t)
    elif i == 3:
        hum_pose(d, t, lt, False, "sad", "shock"); no_result(d, pop(lt, 0)); big(d, "NOTHING.", 400, 140, RED, pop(lt, 0))
    elif i == 4: ear(d, 540, 840, 1.4 * pop(lt, 0, .25)); xmark(d, 540, 840, 200 * pop(lt, .4, .2)); big(d, "IT DOESN'T LISTEN", 400, 84, WHITE, pop(lt, 0))
    elif i == 5: eye(d, 540, 840, 1.6 * pop(lt, 0, .25), t); big(d, "IT LOOKS.", 400, 130, CYAN, pop(lt, 0))
    elif i == 6:   # heat map -> stars
        f = ease(seg(lt, .6, dur)); spectro(d, min(1, ease(seg(lt, 0, .6)) + .01), f); stars(d, t, int(len(PEAKS) * f))
        big(d, "A STAR MAP", 420, 110, ACC, pop(lt, .6))
    elif i == 7:
        rrect(d, GX0 - 14, GY0 - 14, GX1 + 14, GY1 + 14, 14, fill=DARK); stars(d, t); links(d, ease(seg(lt, 0, 1.0)), CYAN)
        if lt > 1.0: fingerprint(d, 860, 1150, .7, ACC, ease(seg(lt, 1.0, 1.4)))
        big(d, "= FINGERPRINT", 420, 100, WHITE, pop(lt, .3))
    elif i == 8:
        fingerprint(d, 360, 820, 1.2, CYAN); fingerprint(d, 720, 820, 1.2 * (1 - .3 * (1 - ease(seg(lt, 0, .4)))), ACC)
        check(d, 540, 1080, 110 * pop(lt, .4, .2)); big(d, "MATCH!", 420, 140, GREEN, pop(lt, .4))
    elif i == 9:   # loud party: still works
        for k in range(24):
            random.seed(k); x = random.uniform(80, 1000); y = 450 + ((lt * random.uniform(200, 500) + random.uniform(0, 800)) % 850)
            rrect(d, x - 10, y - 6, x + 10, y + 6, 3, fill=(PINK, CYAN, ACC, GREEN)[k % 4])
        rrect(d, GX0 - 14, GY0 - 14, GX1 + 14, GY1 + 14, 14, fill=DARK); stars(d, t, None, 1, WHITE, noise=1.0); links(d, 1, GREEN)
        big(d, "LOUD PARTY? STILL WORKS", 410, 72, WHITE, pop(lt, 0))
    elif i == 10:
        hum_pose(d, t, lt, True, "suspicious", "happy"); big(d, "YOUR HUM?", 400, 120, PINK, pop(lt, 0))
    elif i == 11:   # different fingerprint
        fingerprint(d, 360, 820, 1.2, CYAN)
        for k in range(5): arc(d, 720 + 20 * math.sin(k * 2), 840 - 10 * k, 40 + 30 * k, 160 + k * 25, 300 + k * 17, PINK, 10)
        xmark(d, 540, 1080, 120 * pop(lt, .3, .2)); big(d, "NO MATCH", 420, 130, RED, pop(lt, .1))
    elif i == 12:
        phone(d, 540, 840, 1.1, "sad", t); big(d, "EVER FAILED YOU?", 400, 96, ACC, pop(lt, 0))
    elif i == 13: yes_no(d, lt)
    elif i == 14:
        if lt < dur - .45: cracked(d, lt, t)
        else:
            e = lt > dur - .15; hum_pose(d, 0 if e else t, 0, True, "suspicious"); big(d, "SHAZAM VS. HUMMING", 360, 84, ACC, 1)

def hum():
    n = int(.55 * SR); tt = np.arange(n) / SR; f = 220 + 40 * np.sin(2 * np.pi * 2.2 * tt)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * .45 * np.minimum(1, tt / .04) * np.minimum(1, (.55 - tt) / .1)
def sadtrom():
    return np.concatenate([R.sweep(f, f * .94, .1, .3) * .4 for f in (392, 370, 349)] + [R.sweep(330, 300, .2, .2) * .4])
EV = {0: [], 1: [(0, "pop")], 2: [(.75, "hum")], 3: [(.48, "sadtrom")], 4: [(.4, "buzz")], 5: [(0, "pop")], 6: [(.6, "ding")], 7: [(1.0, "pop")],
      8: [(.45, "kaching")], 9: [], 10: [], 11: [(.9, "buzz")], 12: [], 13: [(0, "pop"), (.2, "pop")], 14: [(.05, "jingle")]}
K.setup(HEAD, scene, ("", ""), EV, house=False, flash={3, 8}, punch={1: .1, 3: .14, 5: .1, 8: .14, 11: .12, 13: .1, 14: .1},
        shake=[(3, 0, .3), (11, .3, .25)], extra={6: [.6, 1.6], 7: [1.0], 9: [.6]}, overlay=K.zoom_beats({0: [.9]}),
        sfx={"hum": hum, "sadtrom": sadtrom}, gain={"hum": .5, "sadtrom": .35})
if __name__ == "__main__": K.main()
