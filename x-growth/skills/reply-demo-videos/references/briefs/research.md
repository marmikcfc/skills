# Research brief: is each storyboard current as of December 2026?

Today is 2026-12-08. The storyboards in <work>/sb/site/storyboards.json (a JSON array; pick entries by `n`) were written from model knowledge that ends around June 2026. They will be recorded and posted on X this week as replies to people who asked these questions. A storyboard that ignores a big recent development, or states something that has since changed, will look stale or wrong.

For each storyboard you are given:
1. Read it (title, turns, factsToVerify).
2. Search the web for what changed on that topic from about June 2026 to now, weighting October–December 2026. Load the WebSearch tool with ToolSearch ("select:WebSearch") and use it; fetch pages to confirm details. Prefer primary sources (papers, official posts, standards bodies, release notes) and dated news.
3. Check the storyboard's factsToVerify items against sources where you can.

Rules:
- Every claim you report must come from a page you actually saw, with its URL and date. If you cannot confirm something, say "not confirmed". Never fill a gap from memory, and never round or invent a number. Quote numbers exactly as the source gives them.
- Do not suggest adding news for its own sake. Add a beat only if a viewer in December 2026 would notice it missing or if it changes the answer.
- A proposed beat follows the storyboard style: one plain spoken sentence plus what appears on screen. Name which turn it goes in (verdict, walk section name, doubt, practical, sayback) and whether it adds or replaces a beat (quote the beat it replaces).

Output: write a JSON array to the path you are given, one object per storyboard:
```json
{
  "n": 1,
  "handle": "@x",
  "verdict": "update | minor | current",
  "headline": "One plain sentence: what is new and why it matters for this video, or 'Nothing since June changes this video.'",
  "whatsNew": [{"fact": "plain sentence", "date": "YYYY-MM-DD or month", "source": "https://..."}],
  "proposedBeats": [{"turn": "walk: <section> | verdict | doubt | practical | sayback", "action": "add after <quoted beat> | replace <quoted beat>", "say": "...", "show": "..."}],
  "factChecks": [{"claim": "item from factsToVerify", "status": "confirmed | wrong | not confirmed", "note": "correct value with source if wrong"}]
}
```
`update` = the video should change before recording. `minor` = one optional line. `current` = no change. Validate the file with jq. Do not touch any other file. Reply with one line per storyboard: handle, verdict, headline.
