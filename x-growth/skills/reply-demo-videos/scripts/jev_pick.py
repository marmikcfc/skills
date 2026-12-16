"""Ask Jev literal questions about each person and each written video version; code picks the format.

Usage: python3 -I jev_pick.py <storyboards.json> <profiles.json> <out.json>
Key comes from TYPESAFE_API_KEY in the environment. Version pinned below.
"""
import concurrent.futures, json, os, sys, urllib.request

URL = "https://api.typesafe.ai/v1/systemone"
MODEL = "jev-1.14.0"
KEY = os.environ["TYPESAFE_API_KEY"]

PERSON_Q = {
    "sincere_ask": {"type": "noul", "instructions": "Is the person's reply to the thread a sincere request to learn the topic they named?",
                    "criteria": {"true": "They want to learn it, even if phrased casually", "false": "A joke, a plug for their own product, a test of others, or not a request"}},
    "topic_expertise": {"type": "score", "instructions": "From their bio and recent posts, how much do they already know about the topic they asked about?",
                        "criteria": ["Nothing in their posts or bio relates to it", "They mention it in passing", "They work near it or have studied basics",
                                     "They work with it directly", "They build or teach it at an expert level"]},
    "uses_ai_tools": {"type": "noul", "instructions": "Do their recent posts describe using coding agents or AI tools in their own work?",
                      "criteria": {"true": "They describe using Cursor, Claude Code, Codex, ChatGPT or similar for their work", "false": "No such use is described"}},
    "named_pain": {"type": "choice", "instructions": "Which problem do their recent posts complain about most?",
                   "criteria": {"waiting_on_agents": "Waiting on slow agents or tools", "reviewing_output": "Checking or reviewing what an agent or tool produced",
                                "understanding_unfamiliar": "Understanding unfamiliar code, systems or papers", "keeping_up": "Keeping up with news and releases in their field",
                                "learning_fundamentals": "Learning the fundamentals of a subject", "none": "None of these is complained about"}},
    "tries_new_tools": {"type": "score", "instructions": "How often do their recent posts show them trying a new tool or product?",
                        "criteria": ["Never", "Once", "A few times", "Often; trying tools is a regular theme"]},
    "follows_topic_news": {"type": "noul", "instructions": "Do their recent posts react to news or releases in the topic they asked about?",
                           "criteria": {"true": "They comment on recent news, papers or releases in that topic", "false": "No such reaction"}},
}

VIDEO_Q = {
    "answers_ask": {"type": "score", "instructions": "How fully does this video answer the question the person asked in the thread?",
                    "criteria": ["It answers a different question", "It touches the question", "It answers part of it", "It answers most of it", "It answers exactly what they asked"]},
    "new_to_them": {"type": "score", "instructions": "Given their bio and recent posts, how much of this video's content would be new to them?",
                    "criteria": ["Almost all of it they clearly know", "A little would be new", "About half would be new", "Most would be new"]},
    "shows_what_they_want": {"type": "score", "instructions": "How clearly does the video show the tool doing something their posts say they want, wish existed, or lack?",
                             "criteria": ["Not at all", "Loosely related", "Related to a want they posted", "Directly shows a want they posted"]},
    "opening_names_them": {"type": "noul", "instructions": "Does the first thing said in the video name the person's own question, words or work?",
                           "criteria": {"true": "The opening line uses their question, their words or their work", "false": "The opening is generic"}},
}


def ask(state, questions):
    body = json.dumps({"model": MODEL, "state": state, "questions": questions}).encode()
    req = urllib.request.Request(URL, data=body, method="POST",
                                 headers={"Content-Type": "application/json", "Authorization": f"Bearer {KEY}"})
    for _ in range(2):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                root = json.loads(r.read())
                return root.get("answers", {}), root.get("model")
        except Exception as e:
            err = str(e)
    return {"error": err}, None


def posts_text(p):
    return [f"{x['date']}: {x['text'][:280]}" for x in (p or {}).get("posts", [])[:20]]


def video_text(v):
    lines = []
    for t in v.get("turns", []):
        lines.append(f"[{t.get('kind')}] Person: {t.get('person')}")
        lines += [f"  Bicycle: {b.get('say')} | Screen: {b.get('show')}" for b in t.get("beats", [])]
    return "\n".join(lines)[:6000]


def p_ge(ans, k):
    pr = (ans or {}).get("probabilities") or {}
    return sum(v for lvl, v in pr.items() if int(lvl) >= k)


def main(sb_path, prof_path, out_path):
    boards = json.load(open(sb_path))
    profiles = json.load(open(prof_path))
    jobs = []
    for d in boards:
        person = {"handle": d["handle"], "bio": d.get("bio", ""), "their_reply_in_thread": d["question"],
                  "recent_posts": posts_text(profiles.get(d["handle"]))}
        jobs.append((d["n"], "person", None, person, PERSON_Q))
        versions = {(d.get("structure") or "classic"): d}
        if d.get("classic"):
            versions["classic"] = {**d, **d["classic"]}
        for k, v in versions.items():
            jobs.append((d["n"], "video", k, {**person, "video_format": k, "video_storyboard": video_text(v)}, VIDEO_Q))
    out, served = {}, set()
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        futs = {pool.submit(ask, j[3], j[4]): j for j in jobs}
        for f in concurrent.futures.as_completed(futs):
            n, kind, fmt, _, _ = futs[f]
            ans, model = f.result()
            served.add(model)
            o = out.setdefault(n, {"person": None, "videos": {}})
            if kind == "person":
                o["person"] = ans
            else:
                o["videos"][fmt] = ans
    for n, o in out.items():
        o.update(decide(o))
    json.dump({"model": sorted(m for m in served if m), "results": out}, open(out_path, "w"), indent=1)


def decide(o):
    """Code decides from level probabilities. Bands are first guesses until outcomes calibrate them."""
    p = o["person"] or {}
    sincere = (p.get("sincere_ask") or {}).get("noul")
    exp = p.get("topic_expertise")
    pain = (p.get("named_pain") or {}).get("probabilities", {})
    ptype = "general"
    if p_ge(exp, 3) >= 0.7:
        ptype = "expert"
    elif ((p.get("uses_ai_tools") or {}).get("noul") or 0) >= 0.5 and sum(pain.get(k, 0) for k in ("waiting_on_agents", "reviewing_output", "understanding_unfamiliar")) >= 0.5:
        ptype = "builder_with_pain"
    elif ((p.get("follows_topic_news") or {}).get("noul") or 0) >= 0.7:
        ptype = "follows_news"
    elif 1 - p_ge(exp, 2) >= 0.7:
        ptype = "newcomer"
    scored = {}
    for fmt, a in o["videos"].items():
        if "error" in a:
            continue
        answers, new, want = p_ge(a.get("answers_ask"), 3), p_ge(a.get("new_to_them"), 2), p_ge(a.get("shows_what_they_want"), 2)
        scored[fmt] = {"P_answers_ge_most": round(answers, 2), "P_new_ge_half": round(new, 2), "P_shows_want": round(want, 2),
                       "opening_names_them": (a.get("opening_names_them") or {}).get("noul"),
                       "value": round(answers * new * (0.5 + 0.5 * want), 3)}
    pick = max(scored, key=lambda k: scored[k]["value"]) if scored else None
    flag = None if sincere is None or sincere >= 0.3 else "possibly not a sincere ask"
    return {"type": ptype, "sincere": sincere, "scores": scored, "pick": pick, "flag": flag}


if __name__ == "__main__":
    main(*sys.argv[1:4])
