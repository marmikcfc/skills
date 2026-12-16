"""Records reply demos one at a time: up to 2 takes, owner-voice mix, prune, one TSV row per video.

usage: batch.py <demo json>...
"""
import json, os, re, shutil, subprocess, sys

HOME = os.path.expanduser("~")
RUNS = f"{HOME}/bysicle-demos/replies/runs-v3"
V3 = f"{HOME}/bysicle-demos/replies/v3"
CASES = f"{HOME}/canvas-wt-replies/scripts/scenarios/cases/replies"
PY = f"{HOME}/.pyenv/versions/3.10.13/bin/python3"
VOICES = f"{HOME}/voice-weight-lab/outputs/bicycle-replies-v2-2026-12-08"
ROWS = f"{V3}/results.tsv"


def sh(cmd, **kw):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, **kw)


def restore_audio():
    if sh("SwitchAudioSource -c").stdout.strip() != "MacBook Air Speakers":
        sh('SwitchAudioSource -s "MacBook Air Speakers"')


def free_kb():
    return int(sh("df -k ~ | tail -1").stdout.split()[3])


def duration(path):
    out = sh(f'ffprobe -v error -show_entries format=duration -of csv=p=0 "{path}"').stdout.strip()
    return float(out) if out else 0.0


def check(key):
    expected = [s["note"].split("-> ")[1] for s in json.load(open(f"{CASES}/{key}.json"))["steps"]
                if "-> " in s.get("note", "")]
    log = open(f"{RUNS}/{key}/app.log", errors="replace").read()
    played = re.findall(r"^\[demo\] step=(\S+) .*outcome=played", log, re.M)
    # A step "plays on its own" through `then`; the player logs it as a demo script step.
    started = re.findall(r"demo script step=(\S+) ", log)
    seen = played + [s for s in started if s not in played]
    it = iter(started)
    in_order = all(any(s == e for s in it) for e in expected)
    missing = [e for e in expected if e not in seen]
    skipped = sorted(set(re.findall(r"^\[demo\] step=\S+ .*outcome=(fragment_silent|below\S*|no_jev|repeat_skipped) text=\"([^\"]*)\"", log, re.M)))
    frames = len(re.findall(r"layout walk=\S+ frame=", log))
    overlaps = len(re.findall(r"layout walk=\S+ frame=\S+ overlaps=[1-9]", log))
    return expected, started, missing, in_order, skipped, frames, overlaps


def main():
    os.makedirs(V3, exist_ok=True)
    for demo in sys.argv[1:]:
        if os.path.exists(f"{V3}/PAUSE"):
            print("PAUSE found, stopping"); break
        demo = os.path.abspath(demo)
        key = json.load(open(demo))["key"]
        result = None
        for take in (1, 2):
            if free_kb() < 1_258_291:
                print("LOW DISK, stopping"); restore_audio(); return
            shutil.rmtree(f"{RUNS}/{key}", ignore_errors=True)
            run = sh(f"cd ~/canvas-wt-replies && CANVAS_DEMO_SCRIPT=reply CANVAS_DEMO_REPLY={demo} "
                     f"scripts/scenarios/run.sh scripts/scenarios/cases/replies/{key}.json --out {RUNS}")
            restore_audio()
            status = (run.stdout.strip().splitlines() or ["?"])[-2:]
            result = check(key)
            print(key, "take", take, "missing", result[2], "order", result[3], status[0], flush=True)
            if not result[2] and result[3]:
                break
            if os.path.exists(f"{V3}/PAUSE"):
                break
        expected, started, missing, in_order, skipped, frames, overlaps = result
        os.makedirs(f"{V3}/{key}", exist_ok=True)
        final = f"{V3}/{key}/final.mp4"
        mix = sh(f'{PY} -I {HOME}/bysicle-demos/replies/caption_mix.py "{RUNS}/{key}" "{final}" "{VOICES}"')
        length = duration(final)
        if length > 30:
            for name in os.listdir(f"{RUNS}/{key}"):
                path = f"{RUNS}/{key}/{name}"
                if name in ("app.log", "steps.vtt") or (name == "run.mp4" and key == "reply-cjayls-hybrid"):
                    continue
                shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
        with open(ROWS, "a") as rows:
            rows.write("\t".join([key, str(take), f"{length:.0f}", f"{len(expected) - len(missing)}/{len(expected)}",
                                  "yes" if in_order else "no", ",".join(missing) or "-", f"{overlaps}/{frames}",
                                  " | ".join(f"{o}: {t}" for o, t in skipped) or "-",
                                  "mix-error: " + mix.stderr.strip()[-200:] if mix.returncode else "-"]) + "\n")
        print(key, "final", f"{length:.0f}s", flush=True)
    restore_audio()


main()
