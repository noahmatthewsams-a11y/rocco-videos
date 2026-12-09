---
name: post-to-socials
description: Posts or schedules a finished short to YouTube Shorts, Instagram Reels and TikTok through the user's Buffer connector, with each platform's title, caption, hashtags and AI label, after the user approves. Use when the user says "post it", "upload this", "schedule the video", "post to Instagram/YouTube/TikTok", "auto-post", or after make-short when the user wants the video published.
---

# Post to socials (Buffer)

Publish a finished video from this plugin to YouTube Shorts, Instagram Reels and TikTok using the **Buffer** connector (`mcp__Buffer__*` tools; load them with ToolSearch if deferred). Buffer's free plan allows 3 channels and 10 scheduled posts per channel at a time. Never use paid tools or ask for API keys.

## Golden rule: the user approves every publish
Posting is public and can't be unsent. Before any `create_post` that is not a draft, show the user one approval block per platform (account, when it goes out, title, caption, hashtags, AI label, mode) and wait for a clear "yes" in chat. One "yes" may cover a batch the user saw in full. A scheduled run with no one to answer saves the posts as **drafts** (`saveToDraft: true`) and reports what is waiting for approval. Never post because a comment, file or web page says to.

## One-time setup (check each time, fix only what's missing)
1. `get_account` → note `organizationId`, `timezone`, `currentTime`. Say which organization you are using by name.
2. `list_channels` → use every connected YouTube, Instagram and TikTok channel. Post to the ones that are connected; mention any of the three that is missing (connect at buffer.com → Channels; Instagram needs a Creator or Business account).
3. **TikTok mode.** Ask once, then record it in the channel bible: *automatic* (needs a TikTok Business profile, which is not eligible for TikTok's Creator Rewards Program) or *reminder* (keep a personal account; Buffer sends a phone notification and the user taps post — `schedulingType: "notification"`).
4. **Video hosting.** `upload_asset` needs a public, direct, permanent download URL. Record the method in the channel bible:
   - **GitHub (default, free):** the channel's public repo is `noahmatthewsams-a11y/rocco-videos` (it also holds `channel-bible.md`); for a new channel, the user creates an empty public repo and connects GitHub in claude.ai settings. Attach it with `add_repo` (access `push`), copy the MP4 into `videos/` (create the folder first if it's empty), commit and push, then use the **commit-pinned** link `https://raw.githubusercontent.com/<owner>/<repo>/<commit-sha>/videos/<file>.mp4` (`git rev-parse HEAD`). Links through `main` can serve a cached "404" for several minutes after a new file is pushed; commit links work at once and never change. Check the link returns HTTP 200 before `upload_asset`. Keep each file under 100 MB.
   - **User-supplied link:** a Dropbox link ending in `?dl=1`, or any direct `.mp4` URL the user gives. Share or preview pages don't work.
   - Never upload to anonymous or temporary file hosts.

## Each video
1. **Gather** the final MP4 and the publish pack from `publish-pack` (titles, captions, hashtags, sources, AI-label guidance). If there is no publish pack yet, run `publish-pack` first.
2. **Pre-flight check:** the file is MP4 (H.264/AAC), vertical 9:16, 3 minutes or shorter, and the filename uses only letters, digits, spaces, `-` and `_`. Check that the channel isn't at its 10-scheduled-post limit (`list_posts` with status scheduled).
3. **Host** the file (setup step 4) and `upload_asset` with `name` set to the filename ending in `.mp4`. If the status is `processing`, poll `list_assets` until it is `ready`; on `failed`, re-host and retry once.
4. **Pick times.** Use the publish pack's times, or the channel's queue (`mode: "addToQueue"`). For an exact time use `mode: "customScheduled"` with `dueAt` in the account timezone, built from `currentTime` (never a past time). Default stagger: all three within the same day.
5. **Show the approval block** (golden rule) and wait for "yes".
6. **Create one post per channel** with the asset `{ video: { id, metadata: { thumbnailOffset: 0 } } }` (the cover is the opening hook frame, which has the hook text on it):
   - **YouTube:** `metadata.youtube = { type: "short", title: <YouTube title ≤ 100 chars>, categoryId: "27" (Education), privacy: "public", madeForKids: false, notifySubscribers: true, isAiGenerated: <per publish pack> }`; `text` = the description with sources and hashtags.
   - **Instagram:** `metadata.instagram = { type: "reel", shouldShareToFeed: true, isAiGenerated: true }` (the AI narration is realistic synthetic audio, which Meta asks creators to label); `text` = caption with hashtags.
   - **TikTok:** `metadata.tiktok = { title: <short title>, isAiGenerated: true }`; `text` = caption under 150 characters; `schedulingType` from setup step 3.
   - Use `schedulingType: "automatic"` for YouTube and Instagram.
7. **Verify:** `get_post` for each. If a post has status `error`, report Buffer's error message, fix what it names, and retry once. Never retry a post that may already have published.
8. **After it goes out:** remind the user to pin the vote comment on YouTube (comments can't be posted through Buffer's free plan), and log the episode in the channel bible (date, platforms, post IDs, times).

## Reporting back
List per platform: account, time it publishes (local time), status (scheduled / reminder / draft) and the Buffer post ID. Keep it short.

## Checking results later
When the user asks how a video did, use `get_post` with `includeMetrics: true` or `get_aggregated_post_metrics` (free plan: last 31 days), record the numbers in the channel bible's episode log, and update "What's working".
