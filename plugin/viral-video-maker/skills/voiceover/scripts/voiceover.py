#!/usr/bin/env python3
"""Free AI voiceover for short videos, with caption timings.

Engines, all free and without API keys:
  kokoro  - open-source neural voices (Apache 2.0, OK for monetized videos). pip install kokoro soundfile
  edge    - Microsoft Edge online voices via edge-tts (drafts/testing only). pip install edge-tts
  espeak  - robotic last resort. apt/brew install espeak-ng

The script speaks the text one sentence at a time, joins the clips with a short
pause, and writes:
  <out>.wav             narration audio
  <out>.timings.json    start/end seconds for every sentence and word
  <out>.srt             captions in 3-word chunks, ready to burn in

Usage:
  python3 voiceover.py --text-file script.txt --out narration --engine auto \
      --voice af_heart --speed 1.1
  python3 voiceover.py --list-voices
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave

KOKORO_VOICES = {
    "af_heart": "US female, natural; channel voice (default, Kokoro grade A)",
    "am_michael": "US male, warm and confident",
    "am_adam": "US male, deeper",
    "am_fenrir": "US male, energetic",
    "af_heart": "US female, natural and friendly",
    "af_bella": "US female, upbeat",
    "af_nicole": "US female, soft",
    "bm_george": "UK male, documentary style",
    "bm_lewis": "UK male, calm",
    "bf_emma": "UK female, clear",
}
EDGE_VOICES = {
    "en-US-AndrewNeural": "US male, warm",
    "en-US-GuyNeural": "US male, newsy",
    "en-US-ChristopherNeural": "US male, deep",
    "en-US-AriaNeural": "US female, bright",
    "en-US-JennyNeural": "US female, friendly",
    "en-GB-RyanNeural": "UK male",
}
KOKORO_TO_EDGE = {"am": "en-US-AndrewNeural", "af": "en-US-AriaNeural",
                  "bm": "en-GB-RyanNeural", "bf": "en-US-JennyNeural"}
PAUSE_SEC = 0.12
SR = 24000


def split_sentences(text):
    text = re.sub(r"\s+", " ", text.strip())
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p for p in parts if p]


def ffmpeg_to_wav(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-ac", "1",
                    "-ar", str(SR), dst], check=True)


def wav_duration(path):
    with wave.open(path) as w:
        return w.getnframes() / float(w.getframerate())


def engine_available(name):
    try:
        if name == "kokoro":
            import kokoro  # noqa: F401
            import soundfile  # noqa: F401
            return True
        if name == "edge":
            import edge_tts  # noqa: F401
            return True
        if name == "espeak":
            return bool(shutil.which("espeak-ng") or shutil.which("espeak"))
    except ImportError:
        return False
    return False


class Kokoro:
    def __init__(self, voice, speed):
        from kokoro import KPipeline
        self.voice = voice if voice in KOKORO_VOICES or "_" in voice else "af_heart"
        lang = "b" if self.voice.startswith("b") else "a"
        self.pipe = KPipeline(lang_code=lang)
        self.speed = speed

    def say(self, sentence, path):
        import numpy as np
        import soundfile as sf
        chunks = [audio for _, _, audio in self.pipe(sentence, voice=self.voice, speed=self.speed)]
        audio = np.concatenate([np.asarray(c) for c in chunks]) if chunks else np.zeros(1)
        sf.write(path, audio, SR)


class Edge:
    def __init__(self, voice, speed):
        if voice not in EDGE_VOICES and not voice.endswith("Neural"):
            voice = KOKORO_TO_EDGE.get(voice[:2], "en-US-AndrewNeural")
        self.voice = voice
        pct = int(round((speed - 1.0) * 100))
        self.rate = f"{pct:+d}%"

    def say(self, sentence, path):
        import edge_tts
        mp3 = path + ".mp3"
        asyncio.run(edge_tts.Communicate(sentence, self.voice, rate=self.rate).save(mp3))
        ffmpeg_to_wav(mp3, path)
        os.remove(mp3)


class Espeak:
    def __init__(self, voice, speed):
        self.bin = shutil.which("espeak-ng") or shutil.which("espeak")
        self.wpm = str(int(165 * speed))

    def say(self, sentence, path):
        raw = path + ".raw.wav"
        subprocess.run([self.bin, "-s", self.wpm, "-w", raw, sentence], check=True)
        ffmpeg_to_wav(raw, path)
        os.remove(raw)


ENGINES = {"kokoro": Kokoro, "edge": Edge, "espeak": Espeak}


def pick_engine(requested):
    order = [requested] if requested != "auto" else ["kokoro", "edge", "espeak"]
    for name in order:
        if engine_available(name):
            return name
    sys.exit("No voice engine found. Install one: pip install kokoro soundfile "
             "(best), or pip install edge-tts, or install espeak-ng.")


def make_silence(path, seconds):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(b"\x00\x00" * int(SR * seconds))


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text-file")
    ap.add_argument("--text")
    ap.add_argument("--out", default="narration")
    ap.add_argument("--engine", default="auto", choices=["auto", "kokoro", "edge", "espeak"])
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=1.1, help="1.0 = normal; 1.1 suits Shorts")
    ap.add_argument("--words-per-caption", type=int, default=3)
    ap.add_argument("--list-voices", action="store_true")
    a = ap.parse_args()

    if a.list_voices:
        print("Kokoro (recommended, OK for monetized videos):")
        for k, v in KOKORO_VOICES.items():
            print(f"  {k:12s} {v}")
        print("Edge (drafts/testing only):")
        for k, v in EDGE_VOICES.items():
            print(f"  {k:24s} {v}")
        return

    text = a.text if a.text else open(a.text_file, encoding="utf-8").read()
    sentences = split_sentences(text)
    if not sentences:
        sys.exit("No text to speak.")

    name = pick_engine(a.engine)
    eng = ENGINES[name](a.voice, a.speed)
    print(f"engine: {name}", file=sys.stderr)

    tmp = tempfile.mkdtemp(prefix="vo_")
    gap = os.path.join(tmp, "gap.wav")
    make_silence(gap, PAUSE_SEC)
    files, timings, t = [], [], 0.0
    for i, s in enumerate(sentences):
        p = os.path.join(tmp, f"s{i:03d}.wav")
        eng.say(s, p)
        d = wav_duration(p)
        words = s.split()
        # spread words over the sentence in proportion to their length
        weights = [max(len(re.sub(r"\W", "", w)), 1) + 1 for w in words]
        total = float(sum(weights))
        wt, cur = [], t
        for w, wgt in zip(words, weights):
            dur = d * wgt / total
            wt.append({"word": w, "start": round(cur, 3), "end": round(cur + dur, 3)})
            cur += dur
        timings.append({"sentence": s, "start": round(t, 3), "end": round(t + d, 3), "words": wt})
        files += [p, gap]
        t += d + PAUSE_SEC

    listfile = os.path.join(tmp, "list.txt")
    with open(listfile, "w") as f:
        f.writelines(f"file '{p}'\n" for p in files[:-1])
    out_wav = a.out + ".wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
                    "-i", listfile, "-c", "copy", out_wav], check=True)

    with open(a.out + ".timings.json", "w") as f:
        json.dump({"engine": name, "voice": getattr(eng, "voice", a.voice),
                   "duration": round(t - PAUSE_SEC, 3), "sentences": timings}, f, indent=1)

    n, idx, lines = a.words_per_caption, 1, []
    for s in timings:
        ws = s["words"]
        for j in range(0, len(ws), n):
            grp = ws[j:j + n]
            lines.append(f"{idx}\n{srt_time(grp[0]['start'])} --> {srt_time(grp[-1]['end'])}\n"
                         f"{' '.join(w['word'] for w in grp)}\n")
            idx += 1
    with open(a.out + ".srt", "w") as f:
        f.write("\n".join(lines))

    shutil.rmtree(tmp, ignore_errors=True)
    print(json.dumps({"audio": out_wav, "srt": a.out + ".srt",
                      "timings": a.out + ".timings.json", "engine": name,
                      "seconds": round(t - PAUSE_SEC, 2)}))


if __name__ == "__main__":
    main()
