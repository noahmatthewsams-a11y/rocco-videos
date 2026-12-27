# Viral Video Maker

Make viral "how niche things work" short videos for YouTube Shorts, Instagram Reels and TikTok, fully hands-off, using free tools only. No paid apps, no API keys, no recording.

## Skills

| Skill | What it does |
| --- | --- |
| make-short | Runs everything for one video: research → analysis → idea → script → fact-check → score → voice → video → captions |
| viral-video-research | Finds real viral outliers (views far above channel size) with yt-dlp, with numbers and transcripts |
| virality-analyzer | Breaks down why videos went viral into a blueprint, and scores your script before posting |
| viral-idea-research | Turns viral patterns into ranked ideas with hooks |
| hook-and-script | Picks a series format and writes 3 hook options and a 25–35 second story-driven script |
| fact-check | Verifies every claim against real sources |
| voiceover | Free AI narration (Kokoro voices, safe for monetized videos) with caption timings |
| explainer-video-production | Builds the 1080x1920 video with the shared Rocco engine (mascots, pop captions, camera energy, synthesized sound) and checks it second by second for dead spots |
| publish-pack | Titles, captions, hashtags and a pre-post checklist for each platform |
| weekly-batch | Makes 5 videos a week with the full pipeline and lines them up in Buffer for Monday–Friday, ready for one approval |
| post-to-socials | Posts or schedules the video to YouTube Shorts, Instagram Reels and TikTok through Buffer (free plan), after your approval |
| open-generative-ai | AI images, clips and lip sync with Open Generative AI: free local sd.cpp background plates graded to the channel palette, or paid Muapi.ai cloud models only with your OK |

## Research it's built on
`skills/viral-idea-research/references/ai-viral-playbook.md` summarizes what the biggest viral AI videos (Italian brainrot, AI cat dramas, Fruit Love Island, the Ring-cam bunnies, AI ASMR, Bigfoot vlogs) did, the 2025–2026 data on AI video performance, and YouTube/TikTok/Instagram rules. `skills/make-short/references/channel-bible-template.md` keeps the mascots, voice and series consistent across videos.

## Try it
- "Make a short about how traffic lights know you're there"
- "Find viral outliers in how-things-work Shorts"
- "Why did this video go viral? <link>"

## Free tools it uses (installed on first run if missing)
- yt-dlp (`pip install yt-dlp`) for research
- Kokoro (`pip install kokoro soundfile`) for voices; edge-tts or eSpeak NG as fallbacks
- ffmpeg for audio and video
- stable-diffusion.cpp (`pip install stable-diffusion-cpp-python`) and the free SD 1.5 model for optional AI background plates
