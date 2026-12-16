# Formats and the Jev format pick

## Structures

P marks a push turn. Every other turn is pull.

| Format | Turns | When |
|---|---|---|
| classic | verdict → walk (P) → cut-in → doubt or practical → say-back | the default; 3–4 min |
| guess | bet → guess → walk (P) → cut-in → say-back | a surprising answer |
| expert | challenge → answer (P) → pushback → hold or concede → scorecard | the person already knows the field |
| failure | broken → trace backwards (P) → cut-in → fix → say-back | a "why does X break" ask |
| sidebyside | which → lanes (P) → split → when to use → say-back | an "A vs B" ask |
| news | dated headline → meaning → walk (P) → this week → say-back | a topic with news from this month |
| markup | verdict → walk (P) → mark → on the mark → say-back | a picture the person can mark up |
| handoff | verdict → dispatch (agent chip) → walk (P) → result → say-back | the ask needs an agent run |
| short | verdict → walk (P), 3 sections, about 8 beats | about 1 min |
| **hybrid** | see SKILL.md | the chosen default |

**Variants**
- light-<format>: keep that format, and add the hybrid's predict-pause and board say-back.
- light-expert: keep the expert format, and add only the predict-pause.
- Keep a few classic videos as controls, so the formats can be compared.

**Briefs:** `briefs/restructure.md` rewrites a storyboard into a new structure. `briefs/hybrid-spec.md` writes the demo files.

## Jev pick (`scripts/jev_pick.py`)

**Call**
- `POST https://api.typesafe.ai/v1/systemone`, model `jev-1.14.0`.
- The key is `TYPESAFE_API_KEY`.
- 8 threads; 2 tries per call.
- Read the `bicycle-jev` skill before you change a question or a cut-off.

**State sent**
- The thread prompt.
- The person's handle, bio and reply.
- Up to 20 recent posts.
- For the video questions, also the format and the storyboard text (at most 6000 chars).

**Person questions**

| Question | Type | Asks |
|---|---|---|
| `sincere_ask` | noul | Is the reply a real ask? A bare topic name counts as sincere. |
| `topic_expertise` | score, 5 levels | How much the person already knows the topic. |
| `uses_ai_tools` | noul | Does the person use AI tools in their work? |
| `named_pain` | choice | waiting_on_agents, reviewing_output, understanding_unfamiliar, keeping_up, learning_fundamentals, none |
| `tries_new_tools` | score, 4 levels | How often the person tries new tools. |
| `follows_topic_news` | noul | Does the person follow news on the topic? |

**Video questions** (asked once for each written version)

| Question | Type |
|---|---|
| `answers_ask` | score, 5 levels |
| `new_to_them` | score, 4 levels |
| `shows_what_they_want` | score, 4 levels |
| `opening_names_them` | noul |

**How the code decides**
- Jev judges the facts. The code makes the decision. Read the probability of each level, never the mean.
- `p_ge(q, k)` = the probability that the answer is at level k or higher.
- Person type, checked in this order:
  1. expert if `p_ge(expertise, 3) ≥ 0.7`;
  2. else builder_with_pain if `uses_ai ≥ 0.5` and P(pain is waiting, reviewing or understanding) ≥ 0.5;
  3. else follows_news if ≥ 0.7;
  4. else newcomer if `1 − p_ge(expertise, 2) ≥ 0.7`;
  5. else general.
- Value of a version = `p_ge(answers, 3) × p_ge(new, 2) × (0.5 + 0.5 · p_ge(want, 2))`. Pick the version with the highest value.
- If Jev's pick beats the planned format by less than 0.05, keep the planned format. This way every format still gets tested.
- Flag "possibly not a sincere ask" when `sincere_ask < 0.3`.
- If bare-topic replies score low on `sincere_ask`, fix the question wording, not the cut-off.

**Next step (not built yet):** learn which format is best for each person type from post analytics: completion, replies, clicks and installs.
