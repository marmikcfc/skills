"""Writes one scenario case per reply demo JSON, and the rd_<step> events, into the worktree."""
import json, glob, os, sys
DEMO = sys.argv[1] if len(sys.argv) > 1 else "<work>/demo"
LINES = "<work>/rp/lines.json"
WT = os.path.expanduser("~/canvas-wt-replies/scripts/scenarios")
lines = {l["id"]: l for l in json.load(open(LINES))}
os.makedirs(f"{WT}/cases/replies", exist_ok=True)
events = json.load(open(f"{WT}/events/demo.json"))
for path in sorted(glob.glob(f"{DEMO}/reply-*.json")):
    demo = json.load(open(path))
    steps = {s["id"]: s for s in demo["steps"]}
    def done(step):
        s = steps.get(step, {})
        if s.get("island") or s.get("walk"):
            events[f"rd_{step}"] = f"demo lattice sequence ended step={step}$"
            return f"rd_{step}"
        return "reply_ended"
    out = []
    for turn in demo["scenario"]:
        step = turn.get("expectStep")
        line = lines.get(turn.get("lineId") or "", {})
        say = "Go on." if line.get("silent") else (line.get("text") or turn.get("say") or "")
        if turn.get("click"):
            # A button press posts the page's @ToAssistant: continue_conversation with the label.
            island, label = turn["click"].split("#", 1)
            out.append({"click": f"{island}#continue_conversation:{label}", "note": f"click -> {step}", "wait": done(step),
                        "limit_s": 240, "continue_on_timeout": True})
        elif say:
            out.append({"say": say, "note": f"{turn.get('lineId')} -> {step}", "wait": done(step),
                        "limit_s": 240, "continue_on_timeout": True})
        else:
            out.append({"note": f"plays on its own -> {step}", "wait": done(step), "limit_s": 240,
                        "continue_on_timeout": True})
        if turn.get("then"):
            out.append({"note": f"hands on -> {turn['then']}", "wait": done(turn["then"]), "limit_s": 240,
                        "continue_on_timeout": True})
    out.append({"note": "tail", "wait": "idle", "limit_s": 6, "continue_on_timeout": True})
    case = {"id": demo["key"], "pack": "demo", "input": "text",
            "description": f"Reply demo {demo['key']} (CANVAS_DEMO_SCRIPT=reply, CANVAS_DEMO_REPLY={path})",
            "steps": out}
    json.dump(case, open(f"{WT}/cases/replies/{demo['key']}.json", "w"), indent=2)
    print(demo["key"], len(out))
json.dump(events, open(f"{WT}/events/demo.json", "w"), indent=2)
