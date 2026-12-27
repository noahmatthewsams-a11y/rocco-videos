---
name: make-short
description: Runs the full pipeline for one "how niche things work" short video, from viral research to a finished narrated vertical video plus posting captions, with no work needed from the user. Use when the user says "make a short", "make a video about how X works", "make today's video", "run the whole pipeline", or "make me a Short/Reel/TikTok".
---

# Make a Short (full pipeline, hands-off)

Produce one finished 25–35 second vertical explainer video (main cut) about how a niche, everyday thing works, plus everything needed to post it. The user does nothing but upload: no recording, no editing, no approvals unless they ask to review. Use only free tools; never ask for paid software or API keys.

## Pipeline

Run these stages in order. Each has its own skill in this plugin; load it with the Skill tool before that stage.

1. **Research** → `viral-video-research`. Find outliers in the niche (or around the topic the user named) with real numbers. Keep it quick: 3 queries, top 10, transcripts for 3.
2. **Why it works** → `virality-analyzer`. Turn the outliers into a short blueprint (hook types, length, pacing, payoff placement).
3. **Idea** → `viral-idea-research`. Every idea must pass its interest gate and have an angle line ("everyone thinks… but actually…"); if the user named a topic, still find the angle. Otherwise pick the top-ranked idea that fits the blueprint.
4. **Script** → `hook-and-script`. Write 3 hooks, choose the best, and write the script to the blueprint. Write it for an AI voice: short sentences, numbers spelled the way they are said.
5. **Fact-check** → `fact-check`. Verify every claim. Fix or cut anything that fails. Never skip.
6. **Score** → `virality-analyzer` (score a draft). Below 50/70 or any slop-check failure, rewrite the weakest parts once, then continue.
7. **Voice** → `voiceover`. Generate narration with the channel voice (Kokoro `af_heart`, speed 1.1, pause 0.08), then snap captions to the real words with `align_words.py`.
8. **Video** → `explainer-video-production`. Build the 1080×1920 video timed to the narration with the Rocco engine. Optionally add 1–3 AI background plates with `open-generative-ai` (free local engine) where the code-drawn environment is thin.
9. **Retention QA** → run `retention_check.py` on the final video and fix every STATIC flag; run speech-to-text on the final mix and move any sound effect that hides a word; look at frame 1, one mid frame and the last frame (must match frame 1 for the loop). Never deliver a video with open flags.
10. **Post** → `publish-pack`. Titles, captions and hashtags for each platform.

## Channel bible and research
- Before stage 1, read `${CLAUDE_PLUGIN_ROOT}/skills/viral-idea-research/references/ai-viral-playbook.md` (what the biggest AI videos did and the 2026 data) and the channel bible `channel-bible.md` (in the channel's GitHub repo `noahmatthewsams-a11y/rocco-videos` when it's attached; otherwise the working folder). If it doesn't exist, create it from `${CLAUDE_PLUGIN_ROOT}/skills/make-short/references/channel-bible-template.md`, choose the animal host and catchphrase once, and tell the user what was chosen.
- After delivering, add the episode to the channel bible's log. When the user shares view counts, record them and update "What's working".

## Rules
- Pick the segment (format) at the idea stage and rotate segments; never post the same format 3 times in a row.
- Main cut 25–35 seconds with 60–90 spoken words; at least 2 sound-only moments; mascots in every video.
- Entertainment is required, not optional. Every video needs a cold open, an open loop teased in the first 5 seconds and paid off by name, at least 3 punch lines, a re-hook every 8–10 seconds, a reacting character, sound effects, a beat and punch zooms (see `hook-and-script` and `explainer-video-production`). If the script reads like a plain explanation, rewrite it before producing.
- Do not stop to ask questions. If something is ambiguous, take the most reasonable choice and note it in one line at the top of the result. Show the script for approval only if the user asked to review it.
- Originality: original topic research, a fact-checked script and diagrams built from scratch for each video. Never reuse another creator's script, footage or titles.
- Where it fits, prefer topics that use the creator's edge (a college soccer player): stadiums, equipment, officiating technology, training science, recruiting.
- If a tool is missing and cannot be installed (yt-dlp, a voice engine), fall back as each skill describes and say what was used.

## Deliver
The MP4, the segment used, the final script with sources, the retention map (cold open, open loop, re-hooks, payoff), the virality score, and the publish pack. Keep the final message short. Then offer to post it with `post-to-socials` (Buffer); never post without the user's approval.
