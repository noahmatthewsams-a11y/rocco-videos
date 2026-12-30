---
name: weekly-batch
description: Makes a full week of Inspector Rocco shorts (5 videos by default) with the viral-video-maker pipeline and queues them in Buffer for Monday–Friday, ready for one approval. Use when the user says "make this week's videos", "weekly batch", "schedule 5 posts this week", "run the weekly", or when the weekly scheduled task fires.
---

# Weekly batch: 5 shorts, Monday–Friday

Produce a week of videos with this plugin and line them up in Buffer. Every video must go through the full `make-short` pipeline; never skip research, fact-check, scoring or the slop check to save time.

## 0. Load the channel state
- The channel bible and finished videos live in the user's **public GitHub repo** recorded in the bible (`noahmatthewsams-a11y/rocco-videos`; files `channel-bible.md` and `videos/`). Attach it with `add_repo` (access `push`) and clone it. If the repo or GitHub connection is missing, continue making the videos but tell the user, in the final message, to connect GitHub in claude.ai settings and create the empty public repo; videos can't reach Buffer without a public link.
- If no bible exists yet, create it from `${CLAUDE_PLUGIN_ROOT}/skills/make-short/references/channel-bible-template.md`, keeping these channel facts: host **Inspector Rocco** (gray cartoon raccoon, yellow hard hat), catchphrase "Case cracked.", series tag #RoccoInvestigates, voice Kokoro `af_heart` at speed 1.1 (pause 0.08).
- Read the bible's episode log, viewer votes and "What's working" before planning.

## 0.5 Check what's working (required, before planning anything)
Noah's standing instruction (Dec 30): check the videos to see what's working before making more, and stop making boring content.
1. Pull every sent post with Buffer `list_posts` (`status: ["sent"]`, `includeMetrics: true`, `first: 100`, page through all of them) and save the raw result to a JSON file.
2. Add any newly posted episode to `episodes/episode_meta.json` (category, format, short title), then run `python3 tools/scoreboard.py <that json>`. It rewrites `episodes/scoreboard.md`: every episode ranked by views, with watch % (average watched / length), shares, comments and a WINNER / average / dud verdict, plus averages by category and by format.
3. Read it and write 3 lines at the top of the week's plan: what won, what flopped, what changes this week because of it. Copy what the winners share (topic category, hook style, format); drop categories and formats whose episodes were duds. Commit the updated scoreboard.
4. Also look at what's trending right now (`viral-video-research` / `viral-idea-research`), and prefer topics where a trend overlaps a winning category.

## The "would a scroller stop?" rule (overrides the house opener and any older rule)
- Never pick a topic just because it's a neat fact about an everyday object. Pick it only if frame 1 can show something ridiculous, surprising or funny happening to Rocco, and the spoken hook is a bold claim (under 10 words), not a question like "Ever wondered how…".
- Format v2 (see the bible): no yellow question box, 15–25 s, 40–60 words, Rocco is the character the story happens to, big kinetic words, a cut about every second, end on a one-word comment prompt (yes/no). Brain rot energy is fine; facts stay true and checked.
- If an idea can't pass this rule, drop it, even if it's in the idea bank.

## 1. Plan the week (5 episodes unless the user says otherwise)
- Episode 1 of the week answers last week's viewer vote (the bible records it). If there were no votes, pick the option that was teased.
- Pick the other 4 with `viral-idea-research` (and `viral-video-research` if it works); every pick must pass the interest gate with a strong angle line. Use `idea-bank.md` leads when research is thin. No two episodes in the week about the same kind of thing. Rotate segments so no segment appears 3 times in a row across the log; include at least 3 different segments in the week.
- Each episode teases the next one, and Friday's episode asks for a vote between two options for next Monday.
- Default slots (America/New_York): Monday–Friday at 6:30 PM. Use the bible's slots if it has different ones. Build `dueAt` from Buffer `get_account` `currentTime`; never schedule in the past. If the batch runs midweek, fill only the remaining weekdays.

## 2. Make each video
Run `make-short` end to end for each episode, one at a time. Keep scripts 25–35 s, mascots in every video, real fact-checked sources, and the speech-to-text check on the final mix. Copy the previous episode's script (the plugin's `explainer-video-production/scripts/episode_example_claw.py` the first time), keep `rocco_engine.py` for Rocco and the shared look, and redraw the scenes for the new topic; never reuse the same scenes. Every video must pass `retention_check.py` with no flags before it goes to Buffer.

## 3. Host and stage in Buffer
- Commit each MP4 to the repo's `videos/` folder with a clear name (e.g. `ep03-crosswalk-button.mp4`), push, and build the commit-pinned raw URL `https://raw.githubusercontent.com/<owner>/<repo>/<commit-sha>/videos/<file>` (see `post-to-socials`). Also commit the episode's render script and narration to `episodes/` so next week starts from it.
- `upload_asset` each video (organization from `get_account`; poll `list_assets` until ready).
- For every connected channel (`list_channels`: TikTok, Instagram, plus YouTube if the user adds it), create the post with `post-to-socials`' platform settings and the episode's slot as `dueAt`.
- **Approval:** if the user is in the conversation and has said "yes" to this week's batch after seeing it, use `mode: "customScheduled"`. Otherwise (scheduled runs, or no answer yet) create every post with `saveToDraft: true` and the planned `dueAt`, then ask for approval. Buffer's free plan allows 10 scheduled posts per channel at a time, so a week of 5 fits only if last week's posts have gone out; check `list_posts` first.

## 4. Report and wait for one approval
Send the user one message (and, in a scheduled run, a push notification if available) containing: the 5 videos (send each MP4), and a table of day · time · segment · title · hook. Then ask: "Approve all 5?" The user can approve in chat ("approve", "approve except Wednesday") or tap Schedule on the drafts in the Buffer app. On approval in chat, convert each draft with `create_post` using its `draftId`, `mode: "customScheduled"` and the same `dueAt`, then verify with `get_post`.

## 5. Update the bible
Log all 5 episodes (date, segment, topic, Buffer post IDs) in the bible's episode log, record the new vote question, commit and push the bible. When the user later asks how the week did, pull metrics (`get_aggregated_post_metrics` or `list_posts` with `includeMetrics`) and update "What's working".
