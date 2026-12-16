# Reply demo spec (one JSON file per demo)

Five short scripted Bysicle demos, each answering one person's reply to dax's "give me a topic" thread. They are recorded from the real app by the scenario runner, like the lattice demo (branch `lattice-demo` in ~/canvas-mac; read `git show lattice-demo:docs/demo-lattice-brief-2026-12-01.md`, `git show lattice-demo:docs/demo-lattice-narration-v7.md`, `git show lattice-demo:docs/demo/lattice/verdict.md`, `git show lattice-demo:scripts/scenarios/cases/demo/lattice.json`, and the skill at ~/.claude/skills/canvas-scripted-demo/SKILL.md sections "The engine", "The island DSL", "Routing pitfalls").

The source of truth for each demo is its storyboard in <work>/sb/site/storyboards.json (pick by `n`). Use the version named by `jev.final`: if it equals `structure` (or there is no `classic`), the top-level `turns`; if it is "classic" and a `classic` object exists, `classic.turns`. Apply `personal` (its tieIn beat; the opening question line is already recorded). Respect `factsToVerify` and `timely.factChecks`: never state a claim marked wrong; keep claims marked "not confirmed" out of spoken lines unless they are textbook-safe.

The person's lines are ALREADY RECORDED in the owner's voice. Their exact texts are in <work>/rp/lines.json (filter by `n`; ids like "n13-t1"). The scenario must use those texts verbatim, one `say` per line, in order.

Write <work>/demo/<key>.json:

```json
{
  "key": "reply-<handle without @, lowercase>",
  "n": 13, "handle": "@x", "title": "...",
  "terms": ["recognition terms: jargon and names"],
  "grounding": "All facts the voice model may need for off-script questions, plus 5–8 anticipated cross-questions with their answers. Plain sentences.",
  "steps": [
    {"id": "verdict", "criterion": "what Jev reads this turn as; say what it is AND what it is NOT, naming sibling steps",
     "line": "exact words Bysicle speaks (spoken numbers, short sentences). Empty for a q_ detour",
     "note": "only for q_ detours: one instruction to the voice model",
     "island": "<island name or null>", "walk": "<walk name or null>"}
  ],
  "islands": {"<name>": "<island markdown in the DSL from SKILL.md; one screen; first line '# Title'; include a [chip](#continue) where the storyboard offers one>"},
  "walks": {"<name>": [
     {"say": "one spoken sentence (the walk's narration, said as the frame draws)",
      "ops": [
        {"op": "node", "id": "a", "label": "text", "near": "<other id or null>", "side": "right|below|left|above", "tone": "neutral|good|warning|accent"},
        {"op": "edge", "from": "a", "to": "b", "label": "text or empty"},
        {"op": "note", "target": "a", "text": "short annotation"},
        {"op": "light", "target": "a"},
        {"op": "move", "id": "a", "near": "b", "side": "right"},
        {"op": "relabel", "id": "a", "label": "new text"},
        {"op": "remove", "id": "a"}
      ]}
  ]},
  "scenario": [
    {"lineId": "n13-t1", "say": "<verbatim text from lines.json>", "expectStep": "verdict"},
    {"click": "<island name>#<chip text>", "expectStep": "walk"}
  ]
}
```

Rules:
- One whiteboard picture per walk, built only from these ops (the app lays it out). Every spoken sentence changes exactly one thing. Show the move (move/relabel), not just light. Example first, small numbers, labels A, B or the real parts.
- Islands: verdict, doubt/practical, say-back ✓ ✓ ✗ as in the lattice islands. Keep each to one screen.
- A cut-in during the walk is its own step whose line answers on the same picture; then the walk continues with a step whose criterion is the person's go-on line.
- Every person line in lines.json for this n must appear exactly once in `scenario`, in order, each with the step it should trigger. If a storyboard turn's person line is a chip press ("Show me"), you may use `click` on the chip instead only if lines.json has no line for it.
- Add 2–4 `q_` detours for likely cross-questions (empty line, a note).
- Spoken lines: plain English, short sentences, Bysicle (not Bicycle) when naming the product, under 4 sentences per non-walk step. Target total length 3–4 minutes (60-second cut: ~1 minute).
- Validate with jq. Write only your file. Reply with: key, step count, walk frames count, island names, and any storyboard part you could not express with these ops.
