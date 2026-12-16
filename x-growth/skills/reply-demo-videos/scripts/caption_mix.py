"""Shows the person's typed lines as captions: freeze the frame at each `say`, show the line, then run on.

Usage: python3 -I caption_mix.py <run dir> <out.mp4> [voice dir]
Reads <run dir>/run.mp4 and steps.vtt. With a voice dir, the n-th line plays <voice dir>/<run key>-<n>.wav
over a held frame instead of a caption. Needs ffmpeg and Pillow.
"""
import os, re, subprocess, sys, tempfile, textwrap
from PIL import Image, ImageDraw, ImageFont

run, out = sys.argv[1], sys.argv[2]
voices = sys.argv[3] if len(sys.argv) > 3 else None
key = os.path.basename(os.path.normpath(run))
W, H = 1920, 1160
FONT = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 40)
LABEL = ImageFont.truetype("/System/Library/Fonts/SFNS.ttf", 26)


def stamp(t):
    h, m, s = t.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def says(vtt):
    cues = re.findall(r"(\d\d:\d\d:\d\d\.\d+) --> [^\n]+\n(Step \d+: say \"(.*)\", wait)", open(vtt).read())
    return [(stamp(a), text) for a, _, text in cues]


def seconds(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())


def card(text, path):
    lines = textwrap.wrap(text, 70)
    h = 70 + 52 * len(lines)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, y0 = 260, 120
    d.rounded_rectangle([x0, y0, W - x0, y0 + h], 22, fill=(20, 24, 31, 235), outline=(126, 162, 255, 255), width=3)
    d.text((x0 + 36, y0 + 20), "YOU", font=LABEL, fill=(126, 162, 255, 255))
    for i, line in enumerate(lines):
        d.text((x0 + 36, y0 + 56 + 52 * i), line, font=FONT, fill=(236, 240, 246, 255))
    img.save(path)


def main():
    work = tempfile.TemporaryDirectory()  # removed when the script exits
    tmp = work.name
    cues = says(os.path.join(run, "steps.vtt"))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                         os.path.join(run, "run.mp4")]).strip())
    cuts = [0.0] + [t for t, _ in cues] + [dur]
    parts = []
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        seg = os.path.join(tmp, f"s{i:02d}.mp4")
        if i == 0:
            vf, af, extra = "fps=30,scale=1920:1160", "anull", []
        else:
            text = cues[i - 1][1]
            clip = voices and os.path.join(voices, f"{key}-{i}.wav")
            clip = clip if clip and os.path.exists(clip) else None
            hold = seconds(clip) + 0.4 if clip else max(2.5, min(6.0, len(text) / 16))
            vf = f"[0:v]fps=30,scale=1920:1160,tpad=start_mode=clone:start_duration={hold}"
            af = f"adelay={int(hold * 1000)}:all=1"
            if clip:
                # A voiced line plays over the held frame; no caption.
                extra = ["-i", clip]
                vf += f";[0:a]{af}[o];[1:a]aresample=48000,adelay=150:all=1[c];[o][c]amix=inputs=2:duration=first:normalize=0"
                af = None
            else:
                png = os.path.join(tmp, f"c{i:02d}.png")
                card(text, png)
                extra = ["-i", png]
                vf += f"[v];[v][1:v]overlay=0:0:enable='lt(t,{hold + 2.5})'"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", os.path.join(run, "run.mp4"), *extra]
        cmd += (["-filter_complex", vf] if extra else ["-vf", vf]) + (["-af", af] if af else [])
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", seg]
        subprocess.run(cmd, check=True)
        parts.append(seg)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], check=True)


main()
