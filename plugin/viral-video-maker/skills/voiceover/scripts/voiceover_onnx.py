"""Kokoro (ONNX) narration with sentence/word timings and SRT, matching the
voiceover skill's output format: <out>.wav, <out>.timings.json, <out>.srt.
Use when `pip install kokoro` fails (e.g. spacy will not build on new Python):
  pip install kokoro-onnx soundfile --break-system-packages
Model files (Apache 2.0) download once from GitHub into --models."""
import argparse, json, os, re, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

ap = argparse.ArgumentParser()
ap.add_argument("--text-file", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--voice", default="am_michael")
ap.add_argument("--speed", type=float, default=1.1)
ap.add_argument("--models", default=os.path.expanduser("~/.cache/kokoro-onnx"))
ap.add_argument("--pause", type=float, default=0.12)
a = ap.parse_args()

os.makedirs(a.models, exist_ok=True)
for fn in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
    if not os.path.exists(f"{a.models}/{fn}"):
        subprocess.run(["curl", "-sSL", "-o", f"{a.models}/{fn}",
                        f"https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/{fn}"], check=True)
k = Kokoro(f"{a.models}/kokoro-v1.0.onnx", f"{a.models}/voices-v1.0.bin")
text = re.sub(r"\s+", " ", open(a.text_file).read().strip())
raw = [s for s in re.split(r"(?<=[.!?])\s+(?!<<)|(?<=>>)\s+", text) if s]
sents, extra = [], []
for r in raw:
    m = re.search(r"\s*<<([0-9.]+)>>\s*$", r)  # "<<0.6>>" after a sentence = extra silence
    extra.append(float(m.group(1)) if m else 0.0)
    sents.append(re.sub(r"\s*<<[0-9.]+>>\s*$", "", r))
PAUSE = a.pause
chunks, timings, t = [], [], 0.0
for si, s in enumerate(sents):
    audio, sr = k.create(s, voice=a.voice, speed=a.speed, lang="en-us")
    audio = np.asarray(audio, dtype=np.float32)
    # trim leading/trailing silence
    nz = np.where(np.abs(audio) > 0.01)[0]
    if len(nz):
        audio = audio[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.06 * sr)]
    dur = len(audio) / sr
    words = s.split()
    weights = [len(re.sub(r"[^\w]", "", w)) + 1.5 for w in words]
    tot = sum(weights); wt = []; c = t
    for w, wgt in zip(words, weights):
        d = dur * wgt / tot
        wt.append({"word": w, "start": round(c, 3), "end": round(c + d, 3)}); c += d
    timings.append({"text": s, "start": round(t, 3), "end": round(t + dur, 3), "words": wt})
    chunks += [audio, np.zeros(int((PAUSE + extra[si]) * sr), dtype=np.float32)]
    t += dur + PAUSE + extra[si]
full = np.concatenate(chunks)
sf.write(f"{a.out}.wav", full, sr)
json.dump({"voice": a.voice, "speed": a.speed, "duration": round(len(full) / sr, 3),
           "sentences": timings}, open(f"{a.out}.timings.json", "w"), indent=1)

def ts(x):
    h, m = int(x // 3600), int(x % 3600 // 60); s = x % 60
    return f"{h:02}:{m:02}:{int(s):02},{int(round((s - int(s)) * 1000)):03}"
n, lines = 1, []
for st in timings:
    ws = st["words"]
    for i in range(0, len(ws), 3):
        g = ws[i:i + 3]
        lines.append(f"{n}\n{ts(g[0]['start'])} --> {ts(g[-1]['end'])}\n{' '.join(w['word'] for w in g)}\n")
        n += 1
open(f"{a.out}.srt", "w").write("\n".join(lines))
print(f"duration {len(full)/sr:.2f}s, {len(sents)} sentences")
