# Coverage matrix: every question in the brief

Source: *Emerging AI Showcase* format (HTW Berlin, revised 10 Sept 2026) and
lecture section 7. Status: ✅ answered with evidence in the repo · 🟡 drafted,
needs team input or a run · ❌ missing.
Target: every block at level 2 or above for the team (2 = describes it
correctly, 3 = explains why with evidence and sources, 4 = own results,
trade-offs, limits).

## The three questions of the presentation

| Question | Where | Status |
|---|---|---|
| 1 How ready is the technology? (evidence, TRL, hype placement with basis, open uncertainties) | `docs/block2_maturity_hype.md` | 🟡 drafted with sources; owner reviews |
| 2 Does the business case hold? (who pays, value, cost, regulation) | `docs/block6_business_case.md`, `docs/block6_ai_act_gdpr.md`, `evaluation/cost_model.py` | 🟡 conditional go; needs the timing-study number |
| 3 What did you build, and what came out? (approach, implementation, measured outcomes, failures) | README, code, `tests/`, `evaluation/` | 🟡 build and tests done; agent evaluation not yet run |

## The seven blocks

| Block | Question in the brief | Where | Status | Expected level now |
|---|---|---|---|---|
| 1 | What is the technology? | `docs/block1...` | ✅ | 3 |
| 1 | Why emerging now (5 attributes)? | `docs/block1...` table | ✅ | 3 |
| 1 | Real application, named user | `docs/block1...` | 🟡 persona; a real-user interview would lift it | 2 |
| 2 | What exists today, how do you know? | `docs/block2...` | ✅ | 3 |
| 2 | TRL, life cycle, adoption curve, hype cycle, on what basis? | `docs/block2...` | ✅ (hype placement relies on public/secondary Gartner material, say so) | 3 |
| 2 | Open uncertainties | `docs/block2...` | ✅ | 3 |
| 3 | Which AI tasks, inputs and outputs? | `docs/block3_ai_task.md` | ✅ | 3 |
| 3 | Which is the hard one? | `docs/block3...` | ✅ | 3 |
| 3 | Which formulation was rejected? | `docs/block3...` | 🟡 team must confirm which ones were really discussed | 2 |
| 4 | Architecture, data, models, agents, protocols | README | ✅ | 3 |
| 4 | Training approach and why | README, `docs/block3...` (pretrained + tool-calling, no fine-tuning, no RAG) | ✅ | 3 |
| 4 | Which parts came from a coding agent? | `AI_USE_LOG.md` | 🟡 entry 1 (initial build) is TODO for Nikhil | 1 |
| 5 | What was tried, how measured (set, metric, baseline)? | `evaluation/` | 🟡 set and metrics ready; baseline = timing study (not run) | 2 |
| 5 | Results including failures | `evaluation/results/` | 🟡 retrieval only; **agent run missing** | 2 |
| 5 | Hallucination / calibration handling | refused-tool logging, answer checks, confirmation gate, `tests/test_agent_safety.py` | 🟡 mechanisms tested; rates need the agent run | 2 |
| 5 | Limits | README limitations | ✅ | 3 |
| 6 | Who pays, for which value? | `docs/block6_business_case.md` | ✅ | 3 |
| 6 | Cost to build and run | `evaluation/cost_model.py` | 🟡 build cost and time saving are assumptions | 2 |
| 6 | AI Act tier, provider or deployer | `docs/block6_ai_act_gdpr.md` | ✅ | 3 |
| 6 | Go or no-go, on which assumptions? | `docs/block6_business_case.md` | ✅ conditional go, break-even stated | 3 |
| 7 | Structure inside 20 minutes, every member presents | `docs/delivery_checklist.md` | 🟡 names and rehearsal | - |
| 7 | Sources on the slides | `SOURCES.md` | 🟡 slide numbers TODO | - |
| 7 | AI use declared on one slide | `AI_USE_LOG.md`, checklist §3 | 🟡 fill entry 1 | - |
| 7 | Questions answered honestly | checklist §4 | ✅ prepared | - |

## Deliverables (24 h before the block)

| Deliverable | Status |
|---|---|
| Slides as PDF | ❌ not in repo |
| Three-page report per student, named after the student | ❌ each student |
| Contribution map, one page | 🟡 `docs/contribution_map.md` |
| Repository with README, AI-use log, evaluation set and results | 🟡 agent results missing |
| Source list with reliability grade per source | ✅ `SOURCES.md` (add slide numbers) |

## The four things that move most blocks from 🟡 to ✅

1. Run `python -m evaluation.evaluate` with a key and commit the result (Block 5, and real tokens for Block 6).
2. Run the timing study and re-run the cost model with the measured saving (Blocks 5 and 6).
3. Nikhil fills AI-use log entry 1 (Blocks 4 and 7).
4. One 15-minute interview with a real clerk (Block 1).
