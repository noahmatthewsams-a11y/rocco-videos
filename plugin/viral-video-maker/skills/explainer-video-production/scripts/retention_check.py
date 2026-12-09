"""Retention check for a finished short.

Measures, second by second, whether something is happening:
  - visual change between frames (sampled at 10 fps, 108x192 grayscale)
  - audio level (to find dead silence)
  - caption coverage (from narration.timings.json, optional)
and flags stretches where a viewer has nothing new to look at or hear.

Usage: python3 retention_check.py final.mp4 [narration.timings.json]
"""
import json, subprocess, sys
import numpy as np

path = sys.argv[1]
tim = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
FPS, W, H = 10, 108, 192

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={FPS},scale={W}:{H},format=gray",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
# ignore the caption band (y 1260-1420) and title band (y 190-310): text changing is not picture changing
mask = np.ones((H, W), bool); mask[126:142, :] = False; mask[19:31, :] = False
diff = np.abs(np.diff(fr, axis=0))[:, mask].mean(axis=1)      # picture change per 0.1 s
dur = len(fr) / FPS

a = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                   capture_output=True, check=True).stdout
au = np.frombuffer(a, np.float32)
win = 400  # 50 ms
rms = np.sqrt(np.convolve(au ** 2, np.ones(win) / win, mode="same"))[::win]
db = 20 * np.log10(rms + 1e-6)

EVENT = 2.0      # mean abs diff that counts as a visible change (cut, pop, big move)
MOTION = 0.6     # smaller continuous motion (wobble, slide)
problems = []

# 1) visual dead stretches: no EVENT for > 2.0 s and little motion
last_event = 0.0
events = [i / FPS for i, d in enumerate(diff) if d >= EVENT]
for t0, t1 in zip([0.0] + events, events + [dur]):
    if t1 - t0 > 2.0:
        seg = diff[int(t0 * FPS):int(t1 * FPS)]
        moving = (seg >= MOTION).mean() if len(seg) else 0
        if moving < 0.5:
            problems.append(("STATIC", t0, t1, f"no visible change for {t1 - t0:.1f}s (motion {moving:.0%} of frames)"))

# 2) silence: < -45 dB for > 0.8 s
q = db < -45
run = None
for i, s in enumerate(list(q) + [False]):
    t = i * 0.05
    if s and run is None: run = t
    if not s and run is not None:
        if t - run > 0.8: problems.append(("SILENT", run, t, f"silence {t - run:.1f}s"))
        run = None

# 3) caption gaps while someone is talking would be caught by timings; flag long no-caption spans
if tim:
    spans = sorted((w["start"], w["end"]) for s in tim["sentences"] for w in s["words"])
    prev = 0.0
    for s0, s1 in spans:
        if s0 - prev > 1.5:
            problems.append(("NO-CAPTION", prev, s0, f"no caption for {s0 - prev:.1f}s (ok if a planned sound-only beat)"))
        prev = max(prev, s1)

# summary
ev_per_10 = len(events) / dur * 10
print(f"duration {dur:.1f}s · visible changes {len(events)} ({ev_per_10:.1f} per 10 s) · "
      f"median change {np.median(diff):.2f} · first-second change {diff[:FPS].max():.1f}")
for i in range(0, int(np.ceil(dur)), 1):
    seg = diff[i * FPS:(i + 1) * FPS]
    bar = "#" * int(min(40, seg.max() * 2)) if len(seg) else ""
    print(f"{i:>3}s {seg.max() if len(seg) else 0:5.1f} {bar}")
if problems:
    print("\nFLAGS")
    for kind, t0, t1, msg in sorted(problems, key=lambda p: p[1]):
        print(f"  {kind:<10} {t0:5.1f}-{t1:5.1f}s  {msg}")
else:
    print("\nNo dead stretches found.")
print("\nTargets: a visible change at least every 2 s (≥5 per 10 s), motion in the first second, "
      "no unplanned silence over 0.8 s.")
