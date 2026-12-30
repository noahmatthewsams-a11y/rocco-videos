"""Shared episode kit (since Ep. 14): the parts every episode used to copy and paste.
House question box, open-loop badge, faces, labels, camera, frame loop, common sound effects and the
render entry point. Scenes and props stay in each episode file. Needs sys.argv[1] = working folder."""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "plugin", "viral-video-maker", "skills", "explainer-video-production", "scripts"))
import numpy as np
from PIL import Image, ImageDraw
import rocco_engine as R
from rocco_engine import (stamp, P, ease, back, mix, seg, circ, line, label, arrowhead, arc, speedlines,
                          burst, check, xmark, W, H, FPS, S, ACC, CYAN, RED, GREEN, PINK, WHITE, MUTED, DARK, PANEL, PANEL2,
                          BG_TOP, FUR, FUR_D)
def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, w=0):
    if x1 - x0 >= 1 and y1 - y0 >= 1: R.rrect(d, x0, y0, x1, y1, max(0, r), fill=fill, outline=outline, w=w)   # safe for pop-in scales near 0
SR = R.SR; INK = (14, 14, 24); SHADOW = (6, 8, 18)

def raccoon(d, x, y, s=1.0, mood="neutral", t=0., gavel=None, glass=False):
    R.raccoon(d, x, y, s, mood, t + .4, gavel=gavel, glass=glass)   # shifted so he never blinks on frame 1
def poly(d, pts, fill): d.polygon([(P(x), P(y)) for x, y in pts], fill=fill)
def oval(d, x0, y0, x1, y1, fill=None, outline=None, w=0):
    if x1 > x0 and y1 > y0: d.ellipse([P(x0), P(y0), P(x1), P(y1)], fill=fill, outline=outline, width=P(w) if w else 0)
def rot(x, y, cx, cy, a):
    c, s = math.cos(a), math.sin(a); return cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c

def pill(d, txt, cx, cy, sz, sc=1., col=WHITE, bg=DARK, edge=CYAN, w=5):
    """Rounded tag with a label, scales in from the centre."""
    if sc <= .05: return
    hw = (d.textlength(txt, font=R.font(sz * S)) / S / 2 + sz * .6) * sc; hh = sz * .85 * sc
    rrect(d, cx - hw, cy - hh, cx + hw, cy + hh, hh * .5, fill=bg, outline=edge, w=w)
    label(d, txt, cx, cy, sz * sc, col)

def pop(lt, at, ln=.28): return back(seg(lt, at, at + ln))

def pface(d, cx, cy, s, mood="neutral", t=0., look=(0, 0), lid=(22, 30, 52)):
    """The channel's machine face (same style as rocco_engine.face), scaled."""
    ex = 95 * s; ey = cy - 10 * s; er = 36 * s
    blink = ((t + .4) % 3.1) < .1 and mood in ("neutral", "happy", "smug")
    if mood == "closed" or blink:
        for sd in (-1, 1): line(d, [(cx + sd * ex - 34 * s, ey + 6 * s), (cx + sd * ex + 34 * s, ey + 6 * s)], CYAN, 10 * s)
    elif mood == "happy":
        for sd in (-1, 1): arc(d, cx + sd * ex, ey + 18 * s, 32 * s, 200, 340, GREEN, 11 * s)
    else:
        for sd in (-1, 1):
            r = er * (1.25 if mood == "shock" else 1)
            circ(d, cx + sd * ex, ey, r, fill=WHITE)
            circ(d, cx + sd * ex + look[0] * 12 * s, ey + look[1] * 10 * s, r * .45, fill=DARK)
            if mood in ("suspicious", "smug"): rrect(d, cx + sd * ex - r - 4 * s, ey - r - 6 * s, cx + sd * ex + r + 4 * s, ey - r * .15, 6 * s, fill=lid)
            if mood == "angry": line(d, [(cx + sd * ex - sd * 44 * s, ey - 26 * s), (cx + sd * ex + sd * 40 * s, ey - 56 * s)], RED, 13 * s)
            if mood == "sad": line(d, [(cx + sd * ex - sd * 32 * s, ey - 60 * s), (cx + sd * ex + sd * 40 * s, ey - 40 * s)], CYAN, 9 * s)
    my = cy + 52 * s
    if mood == "happy": d.chord([P(cx - 60 * s), P(my - 40 * s), P(cx + 60 * s), P(my + 30 * s)], 0, 180, fill=GREEN)
    elif mood == "smug": arc(d, cx + 10 * s, my - 22 * s, 42 * s, 30, 150, CYAN, 9 * s)
    elif mood in ("sad", "angry"): arc(d, cx, my + 28 * s, 46 * s, 200, 340, RED if mood == "angry" else CYAN, 10 * s)
    elif mood == "shock": circ(d, cx, my, 22 * s, fill=DARK, outline=CYAN, w=6 * s)
    elif mood == "suspicious": line(d, [(cx - 40 * s, my + 4 * s), (cx + 40 * s, my - 6 * s)], CYAN, 9 * s)
    else: line(d, [(cx - 36 * s, my), (cx + 36 * s, my)], CYAN, 9 * s)

def oface(d, x, y, r, mood="neutral", t=0., look=(0, 0), skin=WHITE):
    """Ink face for light-coloured object characters (ball, sweater, banana...). r = body radius."""
    ey = y - r * .12; er = r * .17
    blink = ((t + .4) % 2.9) < .09 and mood in ("neutral", "suspicious", "smug")
    for sd in (-1, 1):
        ex = x + sd * r * .34
        if mood == "happy" or blink: arc(d, ex, ey + er * .4, er * .9, 200, 340, DARK, max(2, r * .06))
        elif mood == "dead":
            q = er * .7; line(d, [(ex - q, ey - q), (ex + q, ey + q)], DARK, r * .06); line(d, [(ex + q, ey - q), (ex - q, ey + q)], DARK, r * .06)
        else:
            rr = er * (1.35 if mood == "shock" else 1)
            circ(d, ex, ey, rr, fill=WHITE, outline=DARK, w=max(2, r * .04))
            circ(d, ex + look[0] * rr * .35, ey + look[1] * rr * .3 + rr * .1, rr * .5, fill=DARK)
            if mood in ("suspicious", "smug"): rrect(d, ex - rr - 3, ey - rr - 4, ex + rr + 3, ey - rr * .1, 3, fill=skin)
            if mood == "angry": line(d, [(ex - sd * rr * 1.1, ey - rr * .75), (ex + sd * rr * 1.1, ey - rr * 1.6)], DARK, max(2, r * .06))
            if mood == "sad": line(d, [(ex - sd * rr * .9, ey - rr * 1.75), (ex + sd * rr * 1.2, ey - rr * 1.1)], DARK, max(2, r * .05))
    my = y + r * .38
    if mood == "shock": circ(d, x, my, r * .12, fill=DARK)
    elif mood == "happy": d.chord([P(x - r * .3), P(my - r * .22), P(x + r * .3), P(my + r * .22)], 0, 180, fill=DARK)
    elif mood in ("sad", "angry"): arc(d, x, my + r * .14, r * .2, 200, 340, DARK, max(2, r * .06))
    elif mood == "smug": arc(d, x + r * .05, my - r * .1, r * .2, 20, 150, DARK, max(2, r * .06))
    elif mood == "suspicious": line(d, [(x - r * .2, my + r * .02), (x + r * .2, my - r * .05)], DARK, max(2, r * .05))
    else: line(d, [(x - r * .18, my), (x + r * .18, my)], DARK, max(2, r * .05))

def paw(d, x0, y0, x1, y1, w=46):
    """Rocco's arm from (x0, y0) to a paw at (x1, y1)."""
    line(d, [(x0, y0), (x1, y1)], FUR, w); circ(d, x1, y1, w * .78, fill=FUR)
    a = math.atan2(y1 - y0, x1 - x0)
    for k in (-1, 0, 1): circ(d, x1 + w * .7 * math.cos(a + k * .6), y1 + w * .7 * math.sin(a + k * .6), w * .26, fill=FUR_D)

def mic(d, x, y, s=1.0):
    line(d, [(x - 60 * s, y + 70 * s), (x - 100 * s, y - 5 * s)], (40, 40, 52), 14 * s)
    circ(d, x - 106 * s, y - 20 * s, 26 * s, fill=(70, 74, 90), outline=(20, 20, 28), w=4 * s)

def heart_pts(cx, cy, s, n=60, sx=1., a=0.):
    out = []
    for k in range(n):
        u = 2 * math.pi * k / n
        x = 16 * math.sin(u) ** 3; y = -(13 * math.cos(u) - 5 * math.cos(2 * u) - 2 * math.cos(3 * u) - math.cos(4 * u)) - 2
        px, py = x * s * sx, y * s
        out.append((cx + px * math.cos(a) - py * math.sin(a), cy + px * math.sin(a) + py * math.cos(a)))
    return out
def heart(d, cx, cy, s, col): poly(d, heart_pts(cx, cy, s / 17), col)

def cracked(d, lt, t):
    burst(d, 540, 760, 360, mix((0, 0, 0), ACC, .55), 16, lt)
    raccoon(d, 540, 800, 1.3, "happy", t, glass=True)
    label(d, "CASE CRACKED.", 540, 1100, 104 * back(seg(lt, 0, .25)), ACC, 8)

def court(d, lt, t, mood="judge", g=0.):
    """Myth Court bench with Rocco as the judge."""
    raccoon(d, 540, 860, 1.15, mood, t, gavel=g)
    rrect(d, 120, 960, 960, 1250, 16, fill=(104, 62, 34), outline=(70, 40, 20), w=8)
    rrect(d, 90, 930, 990, 985, 12, fill=(132, 82, 46))
    for k in range(5): rrect(d, 160 + k * 155, 1010, 290 + k * 155, 1220, 8, outline=(80, 46, 24), w=6)

for _s in R.SENTS:   # speech alignment sometimes collapses two words onto one moment: share the time out
    for _a, _b in zip(_s["words"], _s["words"][1:]):
        if _b["start"] - _a["start"] < .08: _b["start"] = _a["start"] + min(.14, (_b["end"] - _a["start"]) / 2); _a["end"] = _b["start"]

def caption_for(t):
    """Like the engine's, but in a gap between words the last spoken word stays lit."""
    for st in R.SENTS:
        ws = st["words"]
        for g in range(0, len(ws), 3):
            grp = ws[g:g + 3]; end = ws[g + 3]["start"] if g + 3 < len(ws) else st["end"] + .1
            if grp[0]["start"] - .03 <= t < end:
                cur = max([k for k, w in enumerate(grp) if w["start"] <= t] or [0])
                return [w["word"] for w in grp], cur, t - grp[cur]["start"], t - grp[0]["start"]
    return None, None, 0, 0

def draw_caption(d, t):
    """Engine caption with a minimum gap, so outlined words never touch when long words shrink the font."""
    words, cur, wt, gt = caption_for(t)
    if not words: return
    words = [w.upper() for w in words]; base = 92 * (0.9 + 0.1 * back(min(1, gt / .12)))
    while True:
        f = R.font(base); ws = [d.textlength(w, font=f) for w in words]; sp = max(46, d.textlength(" ", font=f) * 1.35)
        if sum(ws) + sp * (len(words) - 1) <= 900: break
        base -= 3
    x = 540 - (sum(ws) + sp * (len(words) - 1)) / 2
    for k, w in enumerate(words):
        fk = R.font(base * (1 + .08 * max(0, 1 - wt / .15))) if k == cur else f
        d.text((x + ws[k] / 2, 1340), w, font=fk, fill=ACC if k == cur else WHITE, anchor="mm", stroke_width=10, stroke_fill=(0, 0, 0)); x += ws[k] + sp

def draw_header(d, txt, lt):
    a = back(seg(lt, 0, .2))
    if a <= .08: return
    f = R.font(62)
    while d.textlength(txt, font=f) > 820 and f.size > 40: f = R.font(f.size - 4)
    hw = (d.textlength(txt, font=f) / 2 + 30) * a
    d.rounded_rectangle([540 - hw, 250 - 50 * min(1, a), 540 + hw, 250 + 50 * min(1, a)], 26, fill=ACC)
    d.text((540, 250), txt, font=R.font(f.size * min(1, a)), fill=INK, anchor="mm")

# ---------------- configuration filled in by setup() ----------------
C = dict(flash=set(), punch={}, shake=[], extra={}, badge=None, overlay=None, q=("", ""))
def house_box(d, t, p):
    """Topic question in a big yellow box with orbiting question marks; drawn on the final-size frame."""
    a = 1.0 if p >= 1 else back(max(0., p))
    if a <= .03: return
    fq = R.font(84); L1, L2 = C["q"]
    for k in range(4):
        ang = t * 1.6 + k * math.pi / 2
        d.text((540 + 480 * math.cos(ang), 240 + 95 * math.sin(ang)), "?", font=fq, fill=(PINK, CYAN, GREEN, WHITE)[k], anchor="mm", stroke_width=6, stroke_fill=INK)
    f = R.font(58)
    while max(d.textlength(L1, font=f), d.textlength(L2, font=f)) > 820 and f.size > 40: f = R.font(f.size - 4)
    hw, hh = 450 * a, 82 * a
    d.rounded_rectangle([540 - hw, 240 - hh, 540 + hw, 240 + hh], 30, fill=ACC, outline=INK, width=5)
    if a > .6:
        d.text((540, 205), L1, font=f, fill=INK, anchor="mm"); d.text((540, 277), L2, font=f, fill=INK, anchor="mm")

def badge(d, cx, cy, sc, txt, unlock=0.):
    """Open-loop lock badge."""
    if sc <= .02: return
    hw = d.textlength(txt, font=R.font(36 * S)) / S / 2 + 62
    rrect(d, cx - hw * sc, cy - 44 * sc, cx + hw * sc, cy + 44 * sc, 44 * sc, fill=(60, 20, 80), outline=PINK, w=5 * sc)
    lx = cx - (hw - 52) * sc
    arc(d, lx, cy - 10 * sc - 18 * sc * unlock, 16 * sc, 180, 360, ACC, 6 * sc)
    rrect(d, lx - 22 * sc, cy - 8 * sc, lx + 22 * sc, cy + 24 * sc, 6 * sc, fill=ACC)
    label(d, txt, cx + 28 * sc, cy, 36 * sc, WHITE)

def frame(f, i):
    t = f / FPS; b = R.BOUNDS[i]; lt = t - b[0] / FPS; dur = (b[1] - b[0]) / FPS; last = R.N - 1
    bg = C["bg"](i, t) if C.get("bg") else None   # optional per-scene background (e.g. an AI plate), 2x size
    img = bg.copy() if bg is not None else R.background().copy(); d = ImageDraw.Draw(img)
    for k in range(14):
        random.seed(k * 13)
        x = (random.uniform(0, W) + t * random.uniform(-15, 15)) % W; y = (random.uniform(0, H) - t * random.uniform(10, 40)) % H
        circ(d, x, y, random.uniform(3, 7), fill=mix(BG_TOP, CYAN if k % 2 else PINK, .35))
    C["scene"](i, d, lt, dur, t)
    if C["badge"]:  # txt, tease scene, payoff scene, tease y, payoff y
        txt, a, z_, ty, py = C["badge"]; bx = 110 + (d.textlength(txt, font=R.font(36 * S)) / S / 2 + 62) * .85 - 20; by = 365
        if a < i < z_: badge(d, bx, by, .85 + .03 * math.sin(t * 6), txt)
        if i == a and lt > .3:
            s = pop(lt, .3); u = ease(seg(lt, dur - .4, dur))
            badge(d, 540 + (bx - 540) * u, ty + (by - ty) * u, 1.6 * s * (1 - u) + .85 * u, txt)
        if i == z_:
            u = ease(seg(lt, 0, .4)); badge(d, bx + (540 - bx) * u, by + (py - by) * u, .85 + 1.15 * u, txt, unlock=ease(seg(lt, .4, .65)))
    img = img.reduce(S)
    z = 1 + (C["punch"].get(i, .05) if i != last else .03) * math.exp(-lt * 9); sx = sy = 0
    for e in C["extra"].get(i, []):
        if lt > e: z += .045 * math.exp(-(lt - e) * 9)
    for si, st, ln in C["shake"]:
        if si == i and st <= lt < st + ln:
            k = 1 - (lt - st) / ln; sx = 22 * k * math.sin(lt * 90); sy = 16 * k * math.cos(lt * 77)
    if sx or sy: z = max(z, 1 + 2.4 * max(abs(sx) / W, abs(sy) / H) + .01)
    if z > 1.001 or sx or sy:
        cw, ch = W / z, H / z
        img = img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2 - sx, H / 2 - ch / 2 - sy, W / 2 + cw / 2 - sx, H / 2 + ch / 2 - sy), Image.BILINEAR)
    if C["overlay"]: img = C["overlay"](img, t, lt, i)
    if i in C["flash"] and lt < .1: img = Image.blend(img, Image.new("RGB", (W, H), (255, 255, 255)), .5 * (1 - lt / .1))
    d = ImageDraw.Draw(img)
    if i == 0:
        if C.get("house", True): house_box(d, t, 1.0)
    else:
        if C["head"][i]: draw_header(d, C["head"][i], lt)
        if i == last and C.get("house", True): house_box(d, 0, seg(lt, dur - .55, dur - .25))
    draw_caption(d, t)
    return img

def zoom_beats(beats, amt=.12):
    """Overlay for setup(overlay=...): a strong punch-in at extra moments inside long scenes, {scene: [seconds]}.
    Use where retention_check.py flags a STATIC stretch and the scene has no other big change (since Ep. 20)."""
    def ov(img, t, lt, i):
        z = 1.
        for e in beats.get(i, []):
            if lt > e: z += amt * math.exp(-(lt - e) * 8)
        if z < 1.002: return img
        cw, ch = W / z, H / z
        return img.transform((W, H), Image.EXTENT, (W / 2 - cw / 2, H / 2 - ch / 2, W / 2 + cw / 2, H / 2 + ch / 2), Image.BILINEAR)
    return ov

def big(d, txt, y, sz, col, s=1., stroke=9, wob=0., t=0.):
    """v2 format: big kinetic word(s) instead of header pills. wob > 0 makes it shake."""
    if s > .05: label(d, txt, 540 + wob * 8 * math.sin(t * 47), y + wob * 6 * math.cos(t * 39), sz * s, col, stroke)

def yes_no(d, lt, prompt="COMMENT"):
    """v2 format closer: pulsing YES / NO buttons pointing to the comments."""
    for k, (x, txt, col) in enumerate(((300, "YES", GREEN), (780, "NO", RED))):
        s = pop(lt, k * .2) * (1 + .06 * math.sin(lt * 10 + k * 3))
        if s > .05: rrect(d, x - 190 * s, 760 - 120 * s, x + 190 * s, 760 + 120 * s, 40, fill=mix(PANEL, col, .35), outline=col, w=10); label(d, txt, x, 760, 110 * s, WHITE, 8)
    for k in range(2): arrowhead(d, 300 + k * 480, 1000 + 24 * math.sin(lt * 12 + k), math.pi / 2, 60, ACC)
    label(d, prompt, 540, 1120, 70, ACC, 7)

# ---------------- common sounds ----------------
def _jingle():
    notes = [523, 659, 784, 1047]
    return np.concatenate([R.tone(f, .14 if j < 3 else .5, .12 if j < 3 else .3) + .3 * R.tone(f * 2, .14 if j < 3 else .5, .08) for j, f in enumerate(notes)]) * .5
def _fanfare():
    notes = [392, 523, 659, 784]
    return np.concatenate([R.tone(f, .1, .08, "sq") * .25 + R.tone(f, .1, .1) * .5 for f in notes[:3]] + [R.tone(notes[3], .45, .25, "sq") * .25 + R.tone(notes[3], .45, .3) * .5])
def _gavel():
    wood = R.tone(820, .12, .03) + R.onepole(R.noise(.12, .02), .5) * .6
    return np.pad(wood, (0, int(.5 * SR) - len(wood))) + R.sweep(110, 40, .5, .18) * .8
def _drum(dur=.6):
    n = int(dur * SR); out = np.zeros(n); k = 0
    while k * SR / 28 < n:
        at = int(k * SR / 28); x = R.onepole(R.noise(.04, .012), .7); e = min(n, at + len(x)); out[at:e] += x[:e - at] * (.3 + .7 * k / (28 * dur)); k += 1
    return out
def _click():
    a = R.tone(3200, .03, .008) + R.onepole(R.noise(.03, .006), .6) * .6
    return np.concatenate([a, np.zeros(int(.02 * SR)), R.tone(1800, .04, .01) * .5])
def _static():
    n = int(.3 * SR); return np.random.default_rng(3).uniform(-1, 1, n) * np.linspace(1, 0, n) * .5
def _scratch():
    n = int(.35 * SR); tt = np.arange(n) / SR; f = 600 - 1400 * np.sin(np.pi * tt / .35)
    return R.onepole(np.sin(2 * np.pi * np.cumsum(np.abs(f) + 80) / SR) * .5 + R.noise(.35, .3)[:n] * .3, .3) * np.minimum(1, (0.35 - tt) / .05)
def _vboom(): return R.sweep(70, 38, 1.0, .5) * 1.3 + np.pad(R.onepole(R.noise(.08, .03), .3) * .4, (0, int(1.0 * SR) - int(.08 * SR)))
R.SFX.update({"scratch": _scratch, "vboom": _vboom, "jingle": _jingle, "fanfare": _fanfare, "gavel": _gavel, "drum": _drum, "click": _click, "static": _static,
              "beep": lambda: R.tone(1400, .12, .08) * .6, "boink": lambda: R.sweep(300, 900, .18, .1) * .7,
              "down": lambda: R.sweep(700, 90, .35, .3) * .6, "clunk": lambda: R.sweep(200, 80, .12, .05)})
R.GAIN.update({"scratch": .35, "vboom": .55, "jingle": .42, "fanfare": .4, "gavel": .65, "drum": .5, "click": .4, "static": .2, "beep": .3, "boink": .32,
               "down": .35, "clunk": .45, "tick": .2, "pop": .32})

def setup(head, scene, q, events, flash=(), punch=None, shake=(), extra=None, badge=None, overlay=None, sfx=None, gain=None, bg=None, house=True):
    """house=False drops the yellow question box on frame 0 and at the loop (the v2 format, since Ep. 20 v2)."""
    C.update(house=house, head=head, scene=scene, q=q, bg=bg, flash=set(flash), punch=punch or {}, shake=list(shake), extra=extra or {}, badge=badge, overlay=overlay)
    R.SFX.update(sfx or {}); R.GAIN.update(gain or {}); R.EVENTS.clear(); R.EVENTS.update(events); R.HEAD = head; R.frame = frame

def main():
    """python3 epNN.py <dir> | <dir> stills [ids] [phase] | <dir> audio"""
    BASE, N = R.BASE, R.N
    assert len(C["head"]) == N, (len(C["head"]), N)
    os.makedirs(f"{BASE}/scenes", exist_ok=True); os.makedirs(f"{BASE}/stills", exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[2] == "stills":
        ids = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 and sys.argv[3] != "all" else range(N)
        ph = float(sys.argv[4]) if len(sys.argv) > 4 else None
        for i in ids:
            f0, f1 = R.BOUNDS[i]; q = ph if ph is not None else (0 if i == 0 else .75)
            frame(min(f1 - 1, f0 + int((f1 - f0) * q)), i).save(f"{BASE}/stills/s{i:02d}.jpg", quality=85)
        return
    R.build_audio_v2()
    if len(sys.argv) > 2 and sys.argv[2] == "audio": R.mux_final_v2(); return
    from multiprocessing import Pool
    with Pool(2) as pool: list(pool.imap_unordered(R.render_scene, range(N)))
    with open(f"{BASE}/scenes/list.txt", "w") as fh:
        for i in range(N): fh.write(f"file 's{i:02d}.mp4'\n")
    R.mux_final_v2(); print("done")
