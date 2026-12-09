---
name: voiceover
description: Generates the AI narration for a short video with free voices and no API keys, plus word timings and caption files for syncing on-screen captions. Use when the user says "add a voiceover", "narrate this", "make the voice", "change the voice", "list voices", or whenever a video in this plugin needs narration.
---

# Voiceover (free AI voices)

Produce the narration so the user never has to record anything. Use only free engines; never ask for API keys or paid voices.

## Engines (in order of preference)

1. **Kokoro** — open-source neural voices under Apache 2.0, so they are safe for monetized videos. Default and preferred.
2. **Edge-TTS** — Microsoft Edge's online voices through an unofficial free wrapper. Good quality, but it can break and its commercial-use status is unclear: use only for drafts, and say so when it is used.
3. **eSpeak NG** — robotic last resort. Label the result a draft.

## How to run

Use `${CLAUDE_PLUGIN_ROOT}/skills/voiceover/scripts/voiceover.py`:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/voiceover/scripts/voiceover.py \
  --text-file narration.txt --out narration --engine auto --voice af_heart --speed 1.1
```

- First check which engine is installed (`--engine auto` picks the best available). If none is, try `pip install kokoro soundfile` (add `--break-system-packages` if pip refuses); if installs are blocked, try `pip install edge-tts`; otherwise tell the user what to install and stop.
- If `pip install kokoro` fails to build (for example spacy on a new Python), use the same Kokoro voices through ONNX instead: `pip install kokoro-onnx soundfile`, then `python3 ${CLAUDE_PLUGIN_ROOT}/skills/voiceover/scripts/voiceover_onnx.py --text-file narration.txt --out narration --voice af_heart --speed 1.1 --pause 0.08`. It writes the same three files.
- For snappy, high-retention pacing use speed about 1.15–1.2 and a 0.07 s pause between sentences.
- Add `<<0.6>>` after a sentence in the narration file for a planned sound-only beat (that many extra seconds of silence).
- Then snap captions to the real spoken words: `pip install faster-whisper`, then `python3 ${CLAUDE_PLUGIN_ROOT}/skills/voiceover/scripts/align_words.py <dir>` (the folder holding `narration.wav` and `narration.timings.json`). It also prints a transcript: check it against the script to catch misread words.
- `--list-voices` prints the voice menu.
- Outputs: `narration.wav`, `narration.srt` (3-word caption chunks) and `narration.timings.json` (sentence and word start/end times). Hand the timings to `explainer-video-production` so captions and visual changes land on the words.
- Word timings are estimated within each sentence, so they are close but not frame-perfect. Keep caption chunks short (2–4 words) so small drift is invisible.

## Voice choices for virality

- **One channel voice.** Use the same voice on every video so viewers recognize the channel. Channel voice: **`af_heart` at speed 1.1, pause 0.08** (Kokoro's only A-grade voice; the male voices are rated C+ or lower). Change only when the user asks, and record the choice in the channel bible.
- **Speed 1.05–1.15.** Explainer shorts lose viewers when the voice drags; 1.1 is the default.
- **Write for the ear.** Before generating, make sure the script uses short sentences, spells out numbers the way they should be said ("twenty-nine", "1 in 10"), and avoids symbols and abbreviations the voice may misread.
- Listen check: after generating, report the duration. If the main cut runs over 35 seconds, tighten the script rather than speeding the voice past 1.2.

## Disclosure
A synthetic voice reading original, fact-checked scripts over simple diagrams does not need the platforms' realistic-AI label. If the voice imitates a real person, never do it: refuse voice cloning of real people.
