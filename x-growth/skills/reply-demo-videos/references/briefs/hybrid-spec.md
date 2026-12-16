# v2 demo files: hybrid push/pull, typed lines shown as captions

The owner approved the hybrid format. The reference is the finished, recorded file
<work>/demo/v2/reply-cjayls.json — copy its shape. Base schema and op rules: <work>/demo/SPEC.md (including "Extensions"). Content source per video: the existing v1 demo file <work>/demo/reply-<handle lowercase>.json (its walks, islands, grounding, facts and fact fixes are already checked — reuse them) and the storyboard in <work>/sb/site/storyboards.json (pick by n; `personal` for the opening detail).

Write <work>/demo/v2/reply-<handle lowercase>.json (same key as v1). The plan per video is in <work>/demo/v2/plan.tsv (n, handle, plan).

## The learner
The person's lines are typed and shown on screen as a "YOU" caption; no audio. The learner is Marmik, who asked the replier's question. The opening line quotes their question and may include their public work detail from `personal.openingLine` (drop the "@x asks:" prefix). Set `"lineId": null` and put the text in `say`.

## Plans
- **hybrid-rewrite**: 7 turns as in the reference: (1) hook + bet (pull): question → one-line gist → a bet with 2 chips where the intuitive answer is wrong; (2) guess (pull): the learner picks the intuitive wrong one → "Let's check." starts the walk; (3) walk (push, ≤ 8 frames); (4) one predict-pause (pull): the walk's last frame asks a question whose answer is the key insight; the learner answers right; Bysicle confirms in one frame; (5) walk continues (push, ≤ 7 frames, the material they could not derive); (6) say-back on the board (pull): the learner says it back in 3–4 claims with one real misconception last; Bysicle draws each claim as a node (one frame per claim, each frame's `say` echoes the claim), then lights the wrong one with a note "your last one" and asks a narrow question; the learner answers and Bysicle relabels it with ✓ ("That's it. You fixed it yourself."); (7) close (push, island): one exercise + "I'll ask you about <the fixed idea> next time".
- **light-<format>** (guess, markup, failure, sidebyside, news, handoff): keep that format's opening and its own walks from v1, and add the two hybrid pieces: one predict-pause inside the walk, and the say-back on the board as in (6) with the close (7). Guess-first already has the bet; markup keeps its mark turn as the predict moment if it fits.
- **light-expert**: keep challenge → answer → pushback → hold/concede → scorecard; add one predict-pause where Bysicle asks the expert to predict something before showing it. No say-back.
- **classic-control**: keep v1's Classic content, but use the classic version of the storyboard (`classic.turns` where it exists) and turn every person line into a full sentence (see rules). No new pieces.
- **short-keep**: v1 content unchanged except person lines made full sentences.

## Rules learned from the recorded runs
- Every person line is a full sentence of at least 6 words. "Waiting on memory?" was ignored as a fragment and stalled the run; "I think it is mostly waiting on memory." worked. No "Go.", "Okay.", "Show me." lines: use chips (`click`) or auto-continue (wait-only entries / `then`).
- Auto-continue after a step uses a wait-only scenario entry `{"note": "...", "expectStep": "<step>"}`.
- Bet chips: put the intuitive (wrong) answer SECOND, so the styled first chip is not the pre-selected wrong one; both chips point to `#continue`.
- At most 9 nodes visible at once; remove a section's nodes before adding many. Put the say-back's claim nodes in a single column (each `near` the previous, `side: "below"`).
- Every frame has a non-empty `say`. Bysicle (not Bicycle) when the product is named. Spoken numbers spelled out in `line`/`say`.
- Never state a claim the v1 file or the storyboard's fact checks dropped as wrong or unconfirmed.
- Target 2½–3½ minutes (short-keep ~1 minute).

Validate each file with jq and replay the walks to check every op's ids exist when it runs. Do not touch any repository. Reply with one line per file: key, plan, steps, frames, anything you could not express.
