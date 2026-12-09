---
name: hook-and-script
description: Writes the hook, 25–35 second narration script (plus optional 61–75 s extended cut), on-screen text and shot list for a "how niche things work" short video. Use when the user says "write a script", "write a hook", "script this idea", "make this punchier", or "give me hook options".
---

# Hook and Script

Write a script for the channel's AI narrator. Keep it conversational, specific and fast. Read `${CLAUDE_PLUGIN_ROOT}/skills/viral-idea-research/references/ai-viral-playbook.md` and the channel bible (`channel-bible.md` in the working folder; create it from `${CLAUDE_PLUGIN_ROOT}/skills/make-short/references/channel-bible-template.md` if missing) before writing.

## Find the angle before writing a word
Write the idea's angle line: "Everyone thinks ___, but actually ___, because ___." The whole script exists to deliver that "actually". Then list the 3 questions a curious viewer would ask in order (e.g. "Why did it drop?" → "Who decided?" → "How often do I win?"). The script answers them in that order, and each answer opens the next question (**curiosity stacking**); the open-loop tease from the start is answered last.

## Pick a format first
Every viral AI hit borrows a format people already know. Choose one segment from the channel bible and write to it:
- **Can It Pass?** (game-show test): an object faces a test; we see it pass or fail, then why.
- **Inside Cam** (security-cam parody, clearly animated): "what happens inside ___ when no one's looking".
- **POV: You're a ___** (first-person journey): follow the coin, letter, suitcase or water drop through the system.
- **Myth Court** (verdict): a common belief on trial; the mechanism is the evidence; the verdict is the payoff.
- **Satisfying Mode** (mechanical ASMR): 15–25 s, a few words at most, the mechanism's sounds carry it.
Do not use the same segment 3 videos in a row (YouTube demonetizes repetitive, template-like channels).

## Structure (main cut 25–35 seconds, about 60–90 spoken words)

Data from 2.4M TikToks: videos that talk the whole way through perform worst; 16–30 s performs best. Let visuals, character reactions and sound effects carry half the story. Leave at least 2 moments of 1–2 seconds with no narration (a sound effect, a reaction, a reveal).

| Time | Beat | Job |
| --- | --- | --- |
| 0–2 s | Cold open | Start mid-action on the most dramatic moment (the coin getting rejected, the thing breaking). The hook line makes the viewer the subject ("Your coin just failed a test you didn't know you were taking."). No intro, no "hey guys". |
| 2–5 s | Open loop | Tease the payoff without giving it away ("And America once engineered a coin to pass it."). This is the viewer's reason to stay to the end. |
| 5–27 s | Mechanism as a story | The hidden system in 2–3 steps, each tied to one visual and a character reaction, with a re-hook every 8–10 seconds. |
| 27–33 s | Payoff | Close the open loop out loud ("Now, that secret coin."), then deliver the most surprising fact. |
| Last 2 s | Loop | A last line that flows straight back into the first line, so replays feel seamless. |

## Hook rules
- Spoken hook under 12 words. On-screen hook text under 8 words, different wording from the spoken line.
- Write 3 hook options using different types from `references/hook-formulas.md`; recommend one. Default to the channel's house opener (topic question + instant surprising proof) unless another type is clearly stronger.
- Promise only what the video delivers. No clickbait the script can't pay off.

## Entertainment and retention rules (every script)
Information alone gets scrolled past. Every script must also be fun to watch:
- **Give it a personality.** Turn the main object into a character that reacts (a suspicious vending machine, a bored traffic light), or tie the mechanism to an everyday analogy ("like a bouncer at the door").
- **Write in punches.** Put at least 3 short punch lines of 1–4 words between normal sentences ("Too big? Too small? Bye.", "Match? Ka-ching.").
- **Re-hook every 8–10 seconds** with a turn: "But here's the weird part", "Now, that secret coin", or a question the viewer answers in their head.
- **One beat of humor or attitude every ~15 seconds:** a reaction, a sound-effect word, or a dry aside. Never at the cost of accuracy.
- **Make the open loop specific** enough to intrigue but not guessable, and pay it off by name.
- **Cut any sentence that only explains** without moving the story forward.
- **Mark sound effects and reaction text in the shot list** (for example: SFX buzzer · TEXT "NOPE.") so production can add them.
- **Mascots in every script.** Use the channel's recurring characters from the channel bible (the reacting machine and the animal host) and the catchphrase once.
- **Plant one honest debate:** a surprising true fact viewers will argue about in the comments ("wait, that's real?"), never a fake.
- **End with a series hook** when it fits: tease the next object or ask viewers to vote ("Next: parking meter or crosswalk button?"), kept to one short line before the loop.
- **Exactly one hard number** the viewer can repeat ("one player in eighteen"), from a source.
- **Show, don't narrate the picture.** Never describe what's on screen ("here you can see…"); say what the picture can't.
- **Boredom audit (do this on the final draft):** read each line and ask "could the viewer have predicted this line?" Cut or flip every predictable line. Then ask "what is new on screen during this line?"; every line needs a new visual, reaction or sound.
- **Sound-only beats:** mark them in the narration file with `<<0.6>>` after the sentence (seconds of silence); `voiceover` turns it into a real pause for a sound effect, drumroll or reaction.
- Main cut: 25–35 seconds at about 3 words per second. Extended cut (only when asked, or for TikTok once the account qualifies for Creator Rewards, which pays only for videos of 1 minute or more): add one more step and a bonus fact to reach 61–75 seconds.

## Writing rules
- One idea per sentence. Sentences under 15 words. Plain words a 12-year-old knows; explain any technical term in the same breath.
- Use concrete numbers and names, and mark each factual claim with [F1], [F2]… so `fact-check` can verify it.
- Write in the user's voice: confident, casual, like explaining it to a teammate. If a writing-style profile exists, match it.
- No filler phrases ("in today's video", "let's dive in", "fun fact").

## Output
1. Three hook options + recommendation.
2. Script as a table: time · narration · on-screen text · visual (what the diagram or shot shows).
3. Claim list: [F#] · claim · what a source must confirm.
4. Segment used, word count and estimated length at about 3 words per second.
5. The angle line and the 3 stacked questions.
6. Retention map: the cold-open action, the open-loop line, each re-hook with its timestamp, the punch lines, and the line that closes the loop.
