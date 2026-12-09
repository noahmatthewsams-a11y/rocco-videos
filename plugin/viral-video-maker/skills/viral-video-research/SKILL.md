---
name: viral-video-research
description: Finds real viral videos in a niche with hard numbers (views, subscribers, outlier score, engagement, age) using free tools and no API keys, then pulls transcripts of the biggest outliers for analysis. Use when the user says "find viral videos", "what's blowing up in my niche", "find outliers", "research what's working", "show me the top Shorts on X", or before choosing a video topic.
---

# Viral Video Research (data, free)

Find which videos are actually overperforming, with numbers, so ideas come from evidence instead of guesses. Free tools only: yt-dlp and web search. Never ask for API keys.

## Why outliers, not top views
Raw views mostly measure channel size. An **outlier** is a video with far more views than its channel's subscriber count predicts (outlier score = views ÷ subscribers, with a 1,000-subscriber floor). Outliers reveal ideas viewers want, which a new channel can copy the *pattern* of.

## Step 1 — YouTube Shorts (hard numbers)

Run `${CLAUDE_PLUGIN_ROOT}/skills/viral-video-research/scripts/find_outliers.py`:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/viral-video-research/scripts/find_outliers.py \
  "how traffic lights work" "how things work explained" "why is it designed this way" \
  --per-query 30 --max-seconds 90 --top 15 --transcripts 3 --out research/$(date +%Y-%m-%d)
```

- Use 3–5 queries from different angles of the niche. Add `--recent --max-days 60` to focus on what is working now.
- If yt-dlp is missing, try `pip install yt-dlp` (add `--break-system-packages` if pip refuses). If installs are blocked or YouTube refuses requests, say so and go to Step 2 alone, labeling the report "web-sourced, unverified numbers".
- Outputs: `outliers.md` (ranked table), `outliers.json`, and transcripts of the top outliers in `transcripts/`.

## Step 2 — TikTok and Instagram (web search)
Those platforms block free bulk data. Use WebSearch and WebFetch for public signals: news and blog roundups of viral videos in the niche, public view counts on pages that show them, and Reddit threads where a video is being shared. Report only numbers seen on a page, with the link. For a specific TikTok link the user gives, yt-dlp can often read its views and caption: `yt-dlp -J --skip-download <url>`.

## Step 3 — Hand off
Pass the top 3–5 outliers (with transcripts) to `virality-analyzer` to work out *why* they spread, then to `viral-idea-research` to turn the patterns into ideas for this channel.

## Report format
1. Method line: queries, date pulled, how many videos checked.
2. The ranked table (title linked, channel, views, subscribers, outlier score, engagement %, age).
3. Three to five patterns visible across the outliers (topic type, hook style, length, title wording).

## Rules
- Never invent or round up numbers. If a field is missing, leave it blank.
- Study patterns; never copy another creator's script, footage or title word for word.
