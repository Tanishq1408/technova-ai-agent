# Contribution map (one page, handed in with the deliverables)

The brief: member, what they worked on, which files, which slides. It records
what actually happened. The one-to-one deep-dive question is drawn from it,
and report criterion A checks it against the repository history.

| Member | What they worked on (blocks) | Files | Slides |
|---|---|---|---|
| Nikhil Sanap | TODO | Git history: all files of the initial build (`2ecb0a5`, `15ed784`) | TODO |
| Tanishq | Block 1 (technology, five emerging attributes, named user); Block 6 business case (payer, cost model, break-even, go/no-go); Streamlit UI; agent-safety and UI tests; evaluation harness; graded source list. Produced as a patch series with Claude (AI-use log entries 2–3), integrated by Himanshu in commit 04529d7 (entry 4); own commit 15343e8 | `docs/block1_technology_application.md`, `docs/block6_business_case.md`, `evaluation/cost_model.py`, `evaluation/timing_study.md`, `evaluation/evaluate.py`, `evaluation/test_cases.json`, `app.py`, `tests/test_agent_safety.py`, `tests/test_app_ui.py`, `tests/fake_gemini.py`, `SOURCES.md` | Opening (slides 1–2), Block 1 (slides [3–5]), Block 6 business case (slides [__–__]) |
| TODO | TODO | TODO | TODO |
| TODO | TODO | TODO | TODO |
| TODO | TODO | TODO | TODO |

Block drafts in `docs/block*.md` and `evaluation/cost_model.py` were drafted
with an AI assistant at Tanishq's request. Credit them to the member who
reviews, edits, and presents each block, and only if that member can explain
the material.

## Check against the repository history

Run `git shortlog -sn --all` before hand-in. As of 3 Dec 2026 the history
shows commits from two people only. Members whose work (slides, business
case, maturity analysis, evaluation runs) is not in the repository should add
it, for example under `docs/`, committed under their own name, so that the map
and the history agree.
