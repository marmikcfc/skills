# Storyboard brief: Bicycle demo replies to dax's "give me a topic" thread

## Context
dax (@thdxr) asked on X: "give me a topic you don't know much about but are interested in learning about right now". 600+ people replied. We will reply to 40 of them with a short screen recording of Bicycle answering their exact question. Bicycle is a Mac app: the person talks, Bicycle answers by voice and draws on a board, either an **island** (a card: rows, chips, bars, small tables, ✓/✗ marks) or the **whiteboard** (grids, arrows, boxes, plots, things that move).

## The proven pattern: the lattice (cryptography) demo
Source: branch `lattice-demo` in ~/canvas-mac, files docs/demo-lattice-brief-2026-12-01.md and docs/demo-lattice-narration-v7.md (read them, `git show lattice-demo:<path>`). Six turns, about 6½ minutes:

1. **Verdict (pull).** The person asks the blunt version: "Did Claude just break encryption?" Bicycle says two sentences: the short answer, then "it only makes sense once you see the puzzle. Want to see it?" Island: the verdict in one line + one chip, "Show me the puzzle".
2. **The walk (push).** Person: "Yes, show me." Bicycle takes the floor. One picture on the whiteboard that evolves from start to end, told in 4–5 named sections (hook → the tiny example → how it is used → the twist → the payoff). Every spoken sentence changes exactly one thing on the picture. Example first: small numbers, arrows A and B, a red point near (5, 5). Show the move (things travel, rotate, snap), not just highlights. Each section fades its own labels at its end; the base picture stays.
3. **Cut-in (pull, mid-walk).** The person interrupts: "Wait, why does sliding make symmetry?" Bicycle answers in 1–2 sentences on the same picture (lights the relevant part), then resumes the walk where it stopped.
4. **Doubt (pull).** "So is ML-KEM broken?" Island answering the doubt with two dials, digit bars, ✓ rows.
5. **Practical (pull).** "What's the practical impact? Should we change anything?" Island rows ("You: nothing changes / Teams: keep switching"), sometimes followed by a tiny whiteboard walk.
6. **Say-back (pull).** The person summarises in their own words and gets one thing wrong on purpose. Island: ✓ ✓ ✗, and the ✗ expands into the correction.

**Push vs pull**: pull = the person leads, each turn is one question, Bicycle gives a short spoken answer and maybe an island. Push = the person asks to be shown, and Bicycle delivers the whole explanation as one continuous walk while the person watches (they can still cut in). The demo opens in pull, earns the push with an offer chip, then returns to pull for follow-ups. The say-back proves understanding and shows Bicycle correcting, not just agreeing.

## Rules for every storyboard
- Target length 3–4 minutes (these are X replies; dax's own replies are ~5 min agent-made videos, ours must be tighter and visibly interactive). Use 5 turns: verdict, walk, cut-in, one doubt-or-practical turn, say-back. Add a 6th only if the topic clearly needs it.
- Turn 1 is the replier's own question, in their words or close to it. Mirror their framing (e.g. @kr0der's Tesla vs LLM comparison).
- Spoken lines are plain English, short sentences, one idea each. Voice ≤ 3–4 sentences per turn except the walk. No flourishes, no aphorisms.
- Example first, then the idea. Labels: A, B, C; Alice and Bob; or the two real parts ("client", "server"). Values that get compared: small unsorted numbers like 5 2 4 6 1 3.
- Exchanges between parties go on an island; anything drawn, moved or marked up goes on the whiteboard. One picture per walk.
- Accuracy: do not invent numbers. Any specific figure (speeds, sizes, dates, percentages) must be well established; list every one in `factsToVerify`. Prefer qualitative claims or toy numbers labelled "toy example".
- The say-back mistake must be a real common misconception about the topic.
- Reply text (the X post): ≤ 240 characters, plain, first person (Marmik, the founder), says it was answered live in Bicycle by voice, no hashtags, no emoji, no hype words ("insane", "game-changer"). Addresses the person's question, not dax.

## Output
Write a JSON array (one object per target, in the order given) to the output path you are given. Schema:

```json
{
  "handle": "@x",
  "title": "Video title, ≤ 60 chars, a question or plain statement",
  "length": "~3½ min",
  "angle": "One sentence: why this framing for this person (use their bio/question).",
  "tinyExample": "The one concrete example the walk is built on.",
  "picture": "One sentence: the single whiteboard picture and how it evolves.",
  "turns": [
    {
      "kind": "verdict | walk | cutin | doubt | practical | sayback",
      "mode": "pull | push",
      "person": "What the person says, verbatim.",
      "board": "island | whiteboard | island + whiteboard",
      "beats": [
        { "section": "only for walk beats: section name", "say": "One spoken sentence.", "show": "What appears or moves as it is said." }
      ]
    }
  ],
  "reply": "The X reply text.",
  "factsToVerify": ["each specific claim/number to check before recording"],
  "risk": "One line: what could go wrong or feel off for this person, or 'none'."
}
```
The walk should have 4–5 sections and roughly 12–18 beats. Other turns 1–3 beats. Output valid JSON only in the file (check with `jq . file`). Do not touch the repo; write only the output file.
