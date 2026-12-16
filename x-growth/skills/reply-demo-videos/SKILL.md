---
name: reply-demo-videos
description: Use when making a batch of personalised Bicycle (Bysicle) demo videos as replies to people on X, one per person, answering the topic they asked about, with the owner's cloned voice and an Atmee talking-head bubble like a Loom share. Triggers - "make reply videos for these people", "demo video for each replier", "personalised demo videos from this sheet", "Loom-style video with my face and voice", "add my Atmee bubble to the demos".
---

# Reply demo videos

One short screen recording per person. Bicycle answers the exact question the person posted. The owner asks the questions in his own cloned voice, and his face talks in a round bubble in the corner, so the video looks like a Loom share made for that person.

The proven run: 40 videos for repliers to one X thread, 2026-12-08 to 12-10. Finals were 1.5–6 min, most 3–4 min, about 1.5 Atmee credits and a few cents of GPU per video.

## Pipeline

Each step has a gate. Do not start a paid or long step before the owner approves the step before it.

| # | Step | Tool | Output |
|---|---|---|---|
| 1 | Pick targets | Google Sheets MCP (Drive connector fails on sheets: `/reload-plugins`, then Sheets) | ranked list, 20 + 20 |
| 2 | Storyboard each one | 4 writer subagents, 10 people each, brief `references/briefs/pattern.md` | `storyboards.json` |
| 3 | Review page | Artifact with `{db:{}}`, one doc per storyboard: approve / change / skip | owner notes |
| 4 | Freshness check | researcher subagents, brief `references/briefs/research.md` | stale facts fixed |
| 5 | Pull X profiles | treg `anyapi.x.user.posts.timeline`, 20 posts each (~$0.0003/person) | `profiles.json` |
| 6 | Pick the format | `scripts/jev_pick.py` (see `references/formats-and-jev.md`) | `jev.final` per storyboard |
| 7 | Personalise | writer subagents, brief `references/briefs/personal.md` | opening line + reply text |
| 8 | Write demo files | writers, brief `references/briefs/hybrid-spec.md` (+ `demo-spec.md`) | one demo JSON per person |
| 9 | Voice the person's lines | RunPod + Qwen3-TTS, `references/owner-voice-runpod.md` | `<key>-<n>.wav`, `intro-<key>.wav` |
| 10 | Record the app | `canvas-scripted-demo` skill, `scripts/make_cases.py`, `scripts/record_batch.py` | `v3/<key>/final.mp4` |
| 11 | Atmee clips | `generate_clip`, `references/atmee-bubble.md` | opener + one clip per line |
| 12 | Loom mix | `scripts/run_loom_all.sh` → `loom_all.sh` → `bubble_mix.py` | `v3/<key>/final-loom.mp4` |
| 13 | Share | X reply text from step 7; optional public board link | posted replies |

Record all demos (step 10) before any Atmee spend (step 11). Atmee is the last layer.

## The format: hybrid push/pull

Pull = the person asks, Bicycle answers short. Push = Bicycle walks one evolving whiteboard picture. The chosen shape, 7 turns, 2½–3½ min:

1. Hook and a bet with 2 chips (the intuitive wrong answer second).
2. The person guesses wrong. "Let's check."
3. Walk, at most 8 frames.
4. One predict-pause. The person gets the key idea right.
5. Walk continues, at most 7 frames.
6. Say-back on the board: 3–4 claim nodes in one column, the last one a real misconception. Bicycle lights it, asks a narrow question, the person fixes it.
7. Close on an island: one exercise and "I'll ask you about X next time".

Other formats (guess, expert, failure, side-by-side, news, markup, handoff, short) and the Jev pick are in `references/formats-and-jev.md`. A pure Socratic tutor was tried and rejected as too slow for a reply.

## Owner rulings

- **Names.** Say the name from the person's X display name, spelled for speech ("C-J-S"), never a handle read aloud.
- **Voice.** Only the person's lines are in the owner's voice. Bicycle keeps its own voice. No caption cards for the person's lines.
- **Intro.** Each video opens with the owner in the bubble: "Hey {name}. I asked bicycle, a voice in, U-I out, A-D-E, {topic}. Here's the session." Then his first question.
- **Intro and first line are one Atmee clip.** Separate clips never line up and give a visible jump. If the pair is over 14.6 s, use two clips (intro, then line 1). Never crop a wide clip into the bubble: the face size changes.
- **Bubble while Bicycle talks.** A still photo looks wrong. Loop a 15 s silent "listening" clip.
- **Blink less.** Every prompt asks for steady eyes and minimal blinking.
- **Recording look.** The app's record button shows red with a timer during the run.
- **Whiteboard.** No overlaps; at most 9 nodes on screen. Check every video, not one.
- **Personal details.** Only public posts about their work from the last ~3 months. Never family, health, location, politics, money, or follower counts.
- **Reply text.** ≤240 chars, first person, no hashtags, emoji or hype.
- **Ask before every paid call** (Atmee, GPU). State the credits first.
- **All of them.** Run the whole list, not a sample. Parallelise writers; run recordings one at a time.
- **Do not commit demo code** to the app repo. Never build in the owner's test checkout.

## Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Person's line ignored, run stalls | line is a fragment ("Waiting on memory?") | every person line is a full sentence of 6+ words; no "Go." / "Okay." lines, use chips |
| Island click never fires | wrong click form | send `"<island>#continue_conversation:<label>"` |
| Run is 7–9 min | the router misread "go on" / "say it back" | demo-only routing to the next step and to the say-back step |
| Dead air, 20-min take | network dropped during live TTS / Jev | recordings need steady internet; re-record that video |
| Disk full mid-batch | temp folders leaked from mixing | scripts use `TemporaryDirectory()`; recorder stops under 1.2 GB free |
| Stage directions spoken | "(pauses)" left in a line | strip them before TTS; mark pure directions `silent: true` |
| Atmee worker loses context after ~8 clips | each reply carries a ~10k-token base64 poster | give each worker ~15 clips and its own scratch folder |
| Atmee 409 / 429 | one generation at a time per account | wait ~30 s, retry with the same `requestId` |
| RunPod `SUPPLY_CONSTRAINT` | GPU sold out | try the fallback list in order |

## Files

- `scripts/` — the scripts from the proven run. Paths at the top of each script point to `~/bysicle-demos/replies`, `~/canvas-wt-replies` and `~/voice-weight-lab`; change them for a new campaign.
- `references/briefs/` — the exact briefs given to writer and researcher subagents. `<work>` is the campaign folder.
- `references/owner-voice-runpod.md` — voice model, patch, pod setup, costs.
- `references/atmee-bubble.md` — clip rules, prompts, prices, compositing.
- `references/formats-and-jev.md` — the nine structures and the Jev format pick.

Related skills: `canvas-scripted-demo` (recording), `bicycle-jev` (Jev rules), `make-video` (Atmee clips), `marmiks-voice` (reply text).
