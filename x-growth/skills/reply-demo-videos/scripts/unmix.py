"""Rebuilds <run dir>/run.mp4 from v3/<key>/final.mp4 by cutting out the held frames caption_mix.py inserted.

Usage: python3 -I unmix.py <run dir> <final.mp4> <voice dir>
"""
import os, re, subprocess, sys, tempfile

run, final, voices = sys.argv[1:4]
key = os.path.basename(os.path.normpath(run))


def stamp(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).strip())


cues = re.findall(r"(\d\d:\d\d:\d\d\.\d+) --> [^\n]+\n(Step \d+: say \"(.*)\", wait)", open(f"{run}/steps.vtt").read())
cues = [(stamp(a), text) for a, _, text in cues]
total = seconds(final)
holds = []
for i, (_, text) in enumerate(cues, start=1):
    clip = f"{voices}/{key}-{i}.wav"
    holds.append(seconds(clip) + 0.4 if os.path.exists(clip) else max(2.5, min(6.0, len(text) / 16)))
# The source ran to total minus every hold; segment i of the source is [cuts[i], cuts[i+1]].
cuts = [0.0] + [t for t, _ in cues] + [total - sum(holds)]
work = tempfile.TemporaryDirectory()  # removed when the script exits
tmp, parts, at = work.name, [], 0.0
for i in range(len(cuts) - 1):
    hold = holds[i - 1] if i else 0.0
    length = cuts[i + 1] - cuts[i]
    p = f"{tmp}/s{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at + hold}", "-t", f"{length}", "-i", final,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30",
                    "-c:a", "aac", "-ar", "48000", p], check=True)
    parts.append(p)
    at += hold + length
open(f"{tmp}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{tmp}/list.txt", "-c", "copy",
                f"{run}/run.mp4"], check=True)
print(key, f"{seconds(run + '/run.mp4'):.1f}s from {total:.1f}s")
