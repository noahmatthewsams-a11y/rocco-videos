---
name: fact-check
description: Verifies every factual claim in a short-video script against reliable sources before the video is produced, and fixes or cuts what fails. Use when the user says "fact-check this", "is this true", "check my script", "verify these facts", or before producing any explainer video.
---

# Fact-Check

One wrong fact in an explainer gets pointed out in the comments and costs the channel trust. Check every claim before production.

## Process

1. List every factual claim in the script (use the [F#] tags if present; tag any untagged claim). Numbers, dates, how a mechanism works, "always/never/most" statements and named companies all count.
2. For each claim, search the web and open (WebFetch) the page you rely on. A search snippet alone is not enough.
3. Prefer, in order: official or manufacturer documentation, government or standards bodies, peer-reviewed or university sources, major news outlets, then established explainer sites. Avoid forums and content farms as the only source.
4. Rate each claim:
   - **Verified** — a reliable source states it.
   - **Needs softening** — true in some places or cases; rewrite with a qualifier ("in many US cities", "most modern machines").
   - **Unverified or false** — cut it or replace it with a verified fact.
5. Watch for overgeneralizing: a fact true for one city, league, country or model must not be stated as universal.

## Output

Table: claim · rating · source link · fix (if any). Then the corrected script with changes marked. Keep the source list with the final script so it can go in the video description.

## Rules
- Never mark a claim verified from memory alone.
- If a claim cannot be checked with the tools available, say so and flag it rather than guessing.
