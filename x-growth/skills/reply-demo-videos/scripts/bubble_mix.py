"""Mixes a recorded reply demo with the owner's talking clips.

Usage: python3 -I bubble_mix.py <run dir> <clips dir> <voice dir> <out.mp4> <intro|bubble|loom> <extra clip> [intro clip] [joined]
Line n plays over a held frame. "bubble": clip_n.mp4 talks in a round corner bubble, which loops
the extra (silent listening) clip while Bysicle speaks. "loom": "bubble", opened by the intro clip
talking in the bubble over the board's first frame; "joined" means the intro clip also says line 1. "intro": the extra clip plays full-screen first,
then every line is <voice dir>/<run key>-<n>.wav with no picture. Bubble takes cross-fade.
Needs ffmpeg and Pillow.
"""
import os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw

run, clips, voices, out, mode = sys.argv[1:6]
extra = sys.argv[6]
opener = sys.argv[7] if mode == "loom" else None
bubbled = mode in ("bubble", "loom")
joined = sys.argv[8:9] == ["joined"]
key = os.path.basename(os.path.normpath(run))
W, H, B, M, F = 1920, 1160, 300, 40, 0.35
BX, BY = W - B - M, H - B - M - 60
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
       "-r", "30", "-c:a", "aac", "-ar", "48000", "-ac", "2"]


def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", path]).strip())


def says(vtt):
    stamp = lambda t: sum(float(x) * m for x, m in zip(t.split(":"), (3600, 60, 1)))
    return [stamp(a) for a in re.findall(r"(\d\d:\d\d:\d\d\.\d+) --> [^\n]+\nStep \d+: say ", open(vtt).read())]


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


def bubble_track(tmp, pieces, path):
    """One silent B×B round track: the pieces back to back, each joined by a cross-fade."""
    mask = Image.new("L", (B, B), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, B - 1, B - 1], fill=255)
    ring = Image.new("RGBA", (B, B), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([2, 2, B - 3, B - 3], outline=(126, 162, 255, 255), width=6)
    mask.save(f"{tmp}/mask.png"); ring.save(f"{tmp}/ring.png")
    args, chains = [], []
    for i, (src, start, dur, loop) in enumerate(pieces):
        length = dur + (F if i < len(pieces) - 1 else 0)
        args += (["-stream_loop", "-1"] if loop else []) + ["-ss", f"{start}", "-i", src]
        chains.append(f"[{i}:v]crop='min(iw,ih)':'min(iw,ih)',scale={B}:{B},fps=30,format=yuv420p,"
                      f"tpad=stop_mode=clone:stop_duration={length},trim=0:{length},setpts=PTS-STARTPTS[s{i}]")
    last, at = "s0", 0.0
    for i in range(1, len(pieces)):
        at += pieces[i - 1][2]
        chains.append(f"[{last}][s{i}]xfade=transition=fade:duration={F}:offset={at:.3f}[x{i}]")
        last = f"x{i}"
    n = len(pieces)
    args += ["-loop", "1", "-i", f"{tmp}/mask.png", "-loop", "1", "-i", f"{tmp}/ring.png"]
    chains.append(f"[{n}:v]format=gray[m];[{n + 1}:v]format=rgba[r];[{last}]format=rgba[b0];"
                  f"[b0][m]alphamerge[b1];[b1][r]overlay=shortest=1[v]")
    ffmpeg(*args, "-filter_complex", ";".join(chains), "-map", "[v]", "-t", f"{at + pieces[-1][2]:.3f}",
           "-c:v", "qtrle", path)


def main():
    work = tempfile.TemporaryDirectory()  # removed when the script exits
    tmp = work.name
    video = os.path.join(run, "run.mp4")
    cues = says(os.path.join(run, "steps.vtt"))
    bounds = cues + [seconds(video)]
    loop = seconds(extra)
    parts, pieces = [], []

    def add(p, *piece):
        parts.append(p)
        if bubbled:
            pieces.append((piece[0], piece[1], seconds(p), piece[2]))

    def board(a, b):
        p = f"{tmp}/p{len(parts):02d}.mp4"
        ffmpeg("-ss", f"{a}", "-to", f"{b}", "-i", video, "-vf", f"fps=30,scale={W}:{H}", *ENC, p)
        add(p, extra, a % loop, True)

    def still(t, sound, d):
        """The board frame at t held for d seconds over `sound`."""
        p = f"{tmp}/p{len(parts):02d}.mp4"
        ffmpeg("-ss", f"{t}", "-t", "0.04", "-i", video, "-i", sound, "-filter_complex",
               f"[0:v]fps=30,scale={W}:{H},tpad=stop_mode=clone:stop_duration={d}[v];[1:a]apad,atrim=0:{d}[a]",
               "-map", "[v]", "-map", "[a]", "-t", f"{d}", *ENC, p)
        return p

    def hold(t, n):
        clip, wav = f"{clips}/clip_{n}.mp4", f"{voices}/{key}-{n}.wav"
        sound = clip if bubbled else wav
        add(still(t, sound, seconds(sound) + 0.3), clip, 0, False)

    if mode == "intro":
        p = f"{tmp}/p00.mp4"
        ffmpeg("-i", extra, "-vf",
               f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x14181f,fps=30", *ENC, p)
        parts.append(p)
    elif mode == "loom":
        add(still(0, opener, seconds(opener) + 0.3), opener, 0, False)
    if not joined:
        board(0, bounds[0])
    for n, t in enumerate(cues, start=1):
        if not (joined and n == 1):
            hold(t, n)
        board(t, bounds[n])
    lst = f"{tmp}/list.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    if not bubbled:
        ffmpeg("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
        return
    ffmpeg("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", f"{tmp}/board.mp4")
    bubble_track(tmp, pieces, f"{tmp}/bubble.mov")
    ffmpeg("-i", f"{tmp}/board.mp4", "-i", f"{tmp}/bubble.mov", "-filter_complex",
           f"[0:v][1:v]overlay={BX}:{BY}:eof_action=pass[v]", "-map", "[v]", "-map", "0:a", *ENC, out)


main()
