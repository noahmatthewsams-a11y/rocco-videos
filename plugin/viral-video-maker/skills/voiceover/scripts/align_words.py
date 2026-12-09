"""Snap estimated word timings to real ones with faster-whisper (base.en)."""
import json, re, sys, difflib, subprocess, soundfile as sf
from faster_whisper import WhisperModel
base = sys.argv[1]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{base}/narration.wav", "-ar", "16000", "-ac", "1", f"{base}/n16.wav"], check=True)
a, _ = sf.read(f"{base}/n16.wav", dtype="float32")
segs = list(WhisperModel("base.en", device="cpu", compute_type="int8").transcribe(a, word_timestamps=True)[0])
print("TRANSCRIPT:", " ".join(s.text.strip() for s in segs))
W = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
T = json.load(open(f"{base}/narration.timings.json"))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
sw = [w for s in T["sentences"] for w in s["words"]]
sm = difflib.SequenceMatcher(None, [norm(w["word"]) for w in sw], [norm(w[0]) for w in W], autojunk=False)
hit = 0
for b in sm.get_matching_blocks():
    for k in range(b.size):
        sw[b.a + k].update(start=round(W[b.b + k][1], 3), end=round(W[b.b + k][2], 3), ok=1); hit += 1
for s in T["sentences"]:
    ws = s["words"]
    for i, w in enumerate(ws):
        if not w.get("ok"):
            prev = ws[i - 1]["end"] if i else s["start"]
            nxt = next((x["start"] for x in ws[i + 1:] if x.get("ok")), s["end"])
            w["start"] = round(prev, 3); w["end"] = round(max(prev + .05, min(nxt, prev + .5)), 3)
    for w in ws:
        w.pop("ok", None)
        # keep every word inside its own sentence (whisper can stretch a word across a pause)
        w["start"] = round(min(max(w["start"], s["start"]), s["end"] - .05), 3)
        w["end"] = round(min(max(w["end"], w["start"] + .05), s["end"] + .05), 3)
json.dump(T, open(f"{base}/narration.timings.json", "w"), indent=1)
print(f"aligned {hit}/{len(sw)} words")
