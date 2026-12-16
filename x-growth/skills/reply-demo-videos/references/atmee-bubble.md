# Atmee bubble clips and the Loom mix

## Clips

**Tool and inputs**
- Use `generate_clip`, with the owner's photo and an audio file for each line. Do not use an avatar, because V2 avatars need the Pro plan.
- Photo: `~/bysicle-demos/replies/me/portrait.jpg`. It is front-facing, 1440×960.
- Size: 480×480 for every production clip. The bubble is only 300 px, so a larger size only costs more.

**Upload**
1. Call `create_upload` with `kind=portrait` (`image/jpeg`) or `kind=voice` (`audio/wav`).
2. Send the file: `curl -fsS -X PUT -H 'Content-Type: …' --data-binary @file '<signed url>'`.
3. Pass the file to `generate_clip` as `upload:<id>`.
4. Upload the photo once and use it again. Upload it again after about 50 minutes.

**Audio**
- An audio file must be at least 10 s long. Add silence to short lines.
- Steps: trim the silence at both ends, resample to 24 kHz mono, then pad.
  `silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,aresample=24000`
  then `adelay=150|150,apad=whole_dur=10.5`.

**durationSeconds**
- Opener: ceil(audio + 0.3).
- Any other line: ceil(audio + 0.45).
- The limit is 15.

**Opener (the intro and line 1 together)**
1. Join the two audio files with 0.25 s of silence between them.
2. If the result is 14.6 s or shorter, make one clip (`-p1`).
3. If it is longer, make the intro `-p1` and line 1 `-p2`.
4. If line 1 alone is longer than 14.6 s, cut it at the silence nearest its middle (`silencedetect=n=-40dB:d=0.2`).
5. Cut a later line that is longer than 14.6 s the same way, into `-l<n>-a` and `-l<n>-b`.

**Prompt for every production clip**
"The person talks to the camera in a calm, friendly way. Eyes stay steady on the camera with minimal blinking. Small natural head movement, no hand gestures."

**Listening loop** (make it once: 15 s, 480×480, no audio)
"Close-up webcam shot, steady camera. The person is silent and listening attentively to someone off screen, mouth closed the whole time. They blink naturally, give two small slow nods, tilt the head slightly, and keep a faint friendly smile. Calm, natural, no talking."

**Rules for each call**
1. Get the owner's approval first.
2. Pass `confirm: true` and a new lowercase UUID as `requestId`.
3. Write `pending.json` before the call. Delete it when the clip is saved.
4. On 409 `request_in_progress` or 429: wait about 30 s, then retry with the same `requestId`, or call `get_clip`.
5. On `moderation_flagged`: retry once with a new id and seed 1.
6. On `insufficient_credits`: stop and tell the owner.

**Running many clips**
- The account makes only one clip at a time, about 30 s apart. More workers do not make it faster.
- Give each worker about 15 clips and its own scratch folder. Each reply contains a large image that fills the worker's context.

## Prices

The price is in credits per clip, by clip length.

| Size | ≤5 s | ≤10 s | ≤15 s |
|---|---|---|---|
| 480² | 0.1 | 0.3 | 0.5 |
| 720² | 0.5 | 1.0 | 1.5 |
| 1280×720 | 0.8 | 1.4 | 2.0 |

- The proven run made 225 clips for about 59 credits, about 1.5 per video.
- Starter is $9/month for 60 credits. Top-ups are $10 for 50 credits or $25 for 140.

## Mix (`scripts/bubble_mix.py`, mode `loom`)

**Picture**
- Frame: 1920×1160, the size of the recorded app window.
- Bubble: 300 px circle at x 1580, y 760 (bottom right).
- Ring: 6 px wide, colour RGB (126,162,255).

**Each clip in the bubble**
- Filters: `crop='min(iw,ih)':'min(iw,ih)',scale=300:300,fps=30`, cut to the length it needs.
- Next clip: a 0.35 s cross-fade (`xfade`).
- Shape: a round mask applied with `alphamerge`.
- Placed on the frame with `overlay=1580:760:eof_action=pass`.

**Timeline**
1. Cut the board video at each `Step N: say` cue in `steps.vtt`.
2. Hold the board frame while each owner line plays. The hold is the clip length + 0.3 s.
3. While Bicycle talks, the bubble loops the listening clip.
4. The opener clip plays first, over the board's first frame. With `joined`, line 1 does not play again.

**Encoding:** `libx264 veryfast crf 20 yuv420p 30fps, aac 48k stereo`.

**Running it**
- Use `scripts/run_loom_all.sh`. It rebuilds a missing `run.mp4` with `unmix.py`. Then it runs `loom_all.sh` for 2 videos at a time.
- One video takes 1–2 min.
