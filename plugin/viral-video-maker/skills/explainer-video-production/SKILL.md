---
name: explainer-video-production
description: Produces the finished 1080x1920 vertical explainer video from a fact-checked script, with animated diagrams, on-screen text, burned-in captions and pacing tuned for Shorts, Reels and TikTok, using free tools only. Use when the user says "make the video", "render it", "animate this", "produce the short", or "turn this script into a video".
---

# Explainer Video Production (free tools)

Build the video from the fact-checked script. Never require paid software, paid AI video generators or API keys.

## Choose the tool

Use the first option that is available, in this order:

1. **A built-in video-making skill** in the current Claude session (for example one listed as `video-making`). Load it and follow its instructions, passing this skill's specs below.
2. **Remotion** (free for individuals) when working in a code environment with Node. If the `remotion-best-practices` skill is installed, load it first. If not, tell the user once that `npx skills add remotion-dev/skills` adds it for free, then continue.
3. **Fallback:** Python with ffmpeg plus Pillow or matplotlib to draw frames and assemble them. Check what is installed before starting; do not install paid tools.

## Video spec

- 1080×1920, 30 fps, MP4 (H.264, AAC). Main cut 25–35 seconds; optional extended cut 61–75 seconds.
- Keep text and key visuals inside the safe zone: about 150 px clear at top, 400 px at bottom, 120 px on the right (platform buttons and captions sit there).
- First frame shows the object the hook is about, mid-action, with the on-screen hook text. No logo intro, title card or fade-in; the first motion starts within 0.3 seconds.
- A visual change every 1–1.5 seconds: a new diagram step, punch zoom, reaction, highlight, arrow or label.
- Burned-in captions, 2–4 words at a time, large bold sans-serif with a dark outline, centered in the lower-middle area, timed to the narration.
- Diagrams: simple flat shapes, 2–3 colors plus one highlight color, thick arrows, short labels. Build them in code so they are original.
- End on a frame that matches the first frame's layout, so the video loops.

## Research-backed rules (see `${CLAUDE_PLUGIN_ROOT}/skills/viral-idea-research/references/ai-viral-playbook.md`)
- **Stay animated, never fake-real.** In 2026 TikTok data, animation/cartoon had the best like rate (8.4%) and share rate of any visual type, while realistic AI footage had the lowest like rate. Keep the channel's flat, original animation style. Never imitate real footage of real events or real people.
- **Mascot consistency.** Draw the machine character and the animal host exactly as the channel bible describes, with the same visual anchor every time. Recognizable recurring characters are what every viral AI hit has in common.
- **Borrow the segment's format visually:** a game-show title card for Can It Pass?, a fake timestamp + "INSIDE CAM" label + grain/scanlines for Inside Cam (clearly a cartoon), a first-person frame for POV, a gavel + verdict stamp for Myth Court.
- **Show the impossible view:** cutaways, x-ray, slow motion inside the mechanism.
- **Satisfying sound moments:** at least 2 moments where narration stops and the mechanism's sound plays (clicks, rolls, the ka-ching). In Satisfying Mode, the sound design is the video.
- **Signature sign-off:** the same 1-second original jingle and mascot pose at the loop point every video.
- **Cuts:** render the main cut (25–35 s). Render a 61–75 s extended cut only when the script includes one.

## Entertainment and retention layer (required on every video)
- **Reacting character.** Give the main object a simple face (eyes and mouth) that reacts with suspicious, shocked, happy, angry or closed-eyes expressions on the matching lines. Keep the same face style across videos as the channel's mascot look.
- **Open-loop badge.** Once the script teases the payoff, keep a small badge naming it (for example a lock icon with "SECRET COIN") in the top-left of the safe zone until the payoff scene, then animate it to the center and unlock it.
- **Camera energy.** Punch-in zoom of 5–10% that eases out in 0.2–0.3 seconds on each new beat; a short screen shake on impacts; a 2–3 frame white flash only on big moments (never on frame 1). Zoom in enough during a shake that the frame edges never show.
- **Kinetic reaction words.** Big words that scale in with overshoot on punch lines (BYE., KA-CHING!, NOPE., 0% GOLD).
- **Pop captions.** Highlight the word being spoken with a small scale pop, and leave enough spacing that the enlarged word never touches its neighbors. Time captions to real word timings from `voiceover`'s `align_words.py` rather than estimates.
- **Sound design.** Original sound effects synthesized in code (whoosh, pop, thud, ding, buzzer, riser before the payoff, boom on the reveal) on every scene change and impact, plus a light original beat about 17 dB under the voice. Place effects before or after a spoken word, never on top of it.
- **Living background.** A gradient with a soft spotlight and slowly drifting particles instead of a flat color.
- **Check before delivering:** run speech-to-text on the final mix and move any effect that hides a word; look at frame 1, a shake frame and the last frame.

**Tools in `scripts/`** (Pillow + numpy + ffmpeg, all free):
- `rocco_engine.py`: the shared engine (background, pop captions, camera punch/shake, flashes, scene encoding, synthesized sound effects and beat) plus the mascots: `raccoon()` (Inspector Rocco), `plush()`, `meter()`, `stamp()`. Always draw Rocco with this function so he looks identical in every episode; never redraw him by hand.
- `episode_example_claw.py`: a complete episode (Myth Court Ep. 2). For a new episode copy it next to the engine, then replace `HEAD`, `scene()`, the camera tables and the `EVENTS` sound cues. Run `python3 <episode>.py <dir> stills` to draw check frames, then `python3 <episode>.py <dir>` to render. `<dir>` holds `narration.wav` and `narration.timings.json`.
- **Audio:** always finish with `R.build_audio_v2()` then `R.mux_final_v2()` (as the example does): polished voice chain (48 kHz soxr resample, de-mud, presence boost, de-ess, compression), an original warm music bed that ducks under the voice, softened sound effects with a small room, stereo, −14 LUFS with peaks at −2 dB. Check with `ffmpeg -i final.mp4 -af ebur128=peak=true -f null -`.
- `retention_check.py`: **required before delivery.** `python3 retention_check.py <dir>/final.mp4 <dir>/narration.timings.json` prints a second-by-second picture-change bar and flags STATIC stretches (no visible change for over 2 s, captions excluded), SILENT gaps and long caption gaps. Fix every STATIC flag (add a beat: punch zoom, x-ray inset, counter, reaction, pop-in) and re-render until it reports no dead stretches. Planned sound-only beats may show as caption gaps; that's fine.

- **Optional AI background plates** (`open-generative-ai` skill, free local path only unless the user agrees to pay): an establishing environment (stadium, street, store) generated with `scripts/sd_plate.py`, graded to the palette, blurred and drifted slowly behind the code-drawn scene. Never for Rocco, the machine character, people, logos or anything presented as real. Log each plate's prompt in the weekly plan.

## Audio

- Narration comes from the `voiceover` skill: use its `narration.wav` as the audio track, its `.srt` for burned-in captions, and its `.timings.json` to time each diagram step to the sentence that describes it. The user does not record anything.
- If `voiceover` has not run yet, run it first. Make the video length match the narration plus about 0.5 seconds at the end.
- Music: a light beat synthesized in code (or royalty-free only), about 17 dB under the voice. Never add copyrighted songs to the file. Normalize the final mix to about -14 LUFS for social platforms.

## Do not use
- Copyrighted footage, broadcast clips, team or brand logos, or real people's likenesses.
- Realistic AI footage that could be mistaken for real events without disclosure (see `publish-pack`).

## Output
The MP4 file with narration and captions, a still of the first frame (for checking the hook), and a note of anything optional left (for example: add a trending sound in-app).
