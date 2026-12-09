---
name: viral-idea-research
description: Finds what is going viral in "how things work" and explainer short videos right now and turns it into ranked video ideas with hooks, using free web search only. Use when the user says "find viral ideas", "what's trending", "give me video ideas", "what should I post", "research my niche", or "why did this video go viral".
---

# Viral Idea Research (free, web-search only)

Find proven patterns in viral explainer shorts and turn them into ideas the user can make. Use WebSearch and WebFetch only. Do not use or suggest paid scraping tools or API keys.

## Process

1. **Scope.** Start from the user's niche. Default niche: "how niche, everyday things work" (hidden mechanisms in ordinary objects, systems, businesses and sports). Note any personal edge the user has.
2. **Start from data when available.** If `viral-video-research` and `virality-analyzer` already ran this session, build ideas from their outliers and blueprint first, then use the searches below to fill gaps. If not, and the user wants a thorough answer, run them.
3. **Search for current examples.** Run 4–8 varied searches, sent together, for example:
   - `"how does" viral short [topic area] [current month/year]`
   - `explainer TikTok million views [topic area]`
   - `"you've never noticed" OR "the reason why" viral video`
   - news or Reddit threads asking "how does X actually work"
   Fetch the most useful pages. Prefer recent results (last 30–60 days).
4. **Break down what worked.** For each strong example, note: topic, hook wording or type, length, visual style, and why it spread (curiosity gap, "I use this every day", a surprising number, a myth busted). Use `references/viral-patterns.md` and `references/ai-viral-playbook.md` (research on the biggest AI video hits and the 2026 data behind them) to classify.
5. **Generate ideas.** Produce ideas that reuse proven *patterns*, never copied scripts. A good idea:
   - is about something the viewer has seen or used but never thought about
   - has one hidden mechanism that can be shown in a simple diagram
   - can be told as a mini-story with a conflict (something fails, breaks, gets rejected, or seems impossible) in 25–35 seconds
   - shows a view a camera can't get (inside, x-ray, slow motion, the object's point of view)
   - has a sound worth hearing (clicks, whirs, a satisfying mechanism)
   - ends on a surprising true fact people will want to argue about or share
   Assign each idea a recurring segment from the channel bible (Can It Pass?, Inside Cam, POV: You're a ___, Myth Court, Satisfying Mode) and a role for the mascots.
6. **Interest gate (an idea must pass before it can be ranked).** Kill any idea that fails 2 or more:
   - **Lived it:** most viewers have personally used, seen or been annoyed by it.
   - **Belief gap:** there is a common belief or assumption the truth contradicts or complicates.
   - **Stakes:** it touches money, fairness, safety, being tricked, or "I've been doing it wrong".
   - **Hidden actor:** someone or something is quietly deciding things (a setting, a sensor, a company rule).
   - **One-diagram reveal:** the mechanism fits one picture that only animation can show.
   - **Verifiable:** a manual, patent, government or manufacturer source can confirm it.
   - **Text-a-friend:** a viewer would send it to someone with "wait, did you know this?"
   Topics are cheap; angles win. For every surviving idea write its **angle** in one line: "Everyone thinks ___, but actually ___, because ___." If you can't fill that line with something surprising, the idea is a fact, not a video. Drop it.
7. **Rank.** Score each idea 1–5 on: curiosity, relatability, story/conflict, visual potential (impossible view), sound potential, debate potential, series fit (can it become a recurring segment or a viewer vote), ease of verifying facts, and fit with the user's edge. Sort by total. Also check `${CLAUDE_PLUGIN_ROOT}/skills/viral-idea-research/references/idea-bank.md` for ready leads (each still needs fact-checking) and add strong unused finds to it. Avoid two episodes in a row about the same kind of thing (two arcade machines, two traffic topics). Prefer topics where a cute or funny character can carry the story: animal-focused videos get far more views than object- or person-focused ones in 2026 data.

## Output

A short table: rank · topic · angle ("everyone thinks… but actually…") · segment · hook (first spoken line) · gate checks passed · score. Default to 10 ideas, or 5 when called from `make-short`. Follow with 1–2 sentences on patterns that are working right now, and list the pages used as sources.

## Honesty

Exact view counts and retention data sit behind platform logins and paid tools. Report only numbers found on public pages, with their source. Never invent view counts or claim a trend is current without a source.
