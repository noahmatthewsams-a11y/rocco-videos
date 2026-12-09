---
name: virality-analyzer
description: Breaks down why a short video went viral (hook, pacing, retention tricks, payoff, emotion, shareability) from its transcript and stats, and turns the findings into a reusable blueprint; also scores this channel's own scripts or videos for viral potential before posting. Use when the user says "why did this go viral", "analyze this video", "break down this Short", "what makes these work", "score my script", or "will this go viral".
---

# Virality Analyzer

Work out *why* a video spread and turn it into rules this channel can reuse. Works on outliers from `viral-video-research`, on a link the user gives, or on this channel's own drafts.

## Inputs
- Transcript (from `viral-video-research`, or for a link: `yt-dlp --skip-download --write-auto-subs --sub-langs "en.*" --sub-format vtt <url>`).
- Stats if available: views, subscribers, outlier score, likes, comments, length, age.
- If neither transcript nor captions exist, use the title, description and any public write-ups; say the analysis is partial.

## Break down each video

| Lever | What to identify |
| --- | --- |
| Hook (0–3 s) | Exact opening words; hook type (question, myth flip, hidden thing, big number, "look closer"); what is on screen |
| Curiosity gap | The question opened, and when it is answered (later = stronger hold) |
| Pacing | Words per second (words ÷ length), number of beats, longest stretch without a new idea |
| Retention devices | Re-hooks ("but here's the weird part"), lists, countdowns, visual changes, open loops |
| Payoff | The surprising fact at the end and whether it pays off the hook's promise |
| Loop | Whether the last line flows back into the first |
| Emotion | The main feeling: surprise, "I use this every day", outrage, satisfaction, nostalgia |
| Shareability | Why someone would send it: "tag someone who…", testable in real life, settles an argument |
| Comment bait | What people will argue about or add in the comments |
| Character | A named, recurring character with a visual anchor (every mega AI hit has one) |
| Format | A familiar format borrowed (security cam, vlog, POV, game show, court) |
| Talk ratio | Share of runtime with narration; hits leave room for sound and reaction |
| Series | Episode/segment framing, cliffhanger or viewer vote that brings people back |
| Angle | A clear "everyone thinks… but actually…" with stakes (money, fairness, safety, being tricked) |

## Combine into a blueprint
Across the videos, list what repeats: the winning hook types, best length range, words per second, where the payoff lands, and topic traits. Write it as 5–8 short rules ("Open on the object, not on text", "Answer the hook between 70% and 90% of the runtime").

## Score a draft (before posting)
Score this channel's script or video 1–5 on each lever above, using the blueprint and `${CLAUDE_PLUGIN_ROOT}/skills/viral-idea-research/references/ai-viral-playbook.md`. Give a total out of 70, the two weakest levers, and one concrete rewrite for each (for example, a stronger hook line). Below 50: rewrite before producing. For a finished video, also run `${CLAUDE_PLUGIN_ROOT}/skills/explainer-video-production/scripts/retention_check.py` and include its flags in the score.

Also run the **slop check** and fix any "yes" before producing: Does this look like the last video with words swapped? Is any emotion manufactured (distress, fake danger)? Does anything imitate a real person, real footage or a copyrighted character? Is it generic AI filler rather than something only animation can show?

## Rules
- Tie every claim about "why" to something in the transcript or stats; mark guesses as guesses.
- A score predicts odds, not results. Never promise a video will go viral.
- Use patterns only; never reuse another creator's lines.
