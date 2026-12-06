# Contribution map (one page, handed in with the deliverables)

The brief: member, what they worked on, which files, which slides. It records
what actually happened. The one-to-one deep-dive question is drawn from it,
and report criterion A checks it against the repository history.

| Member | What they worked on (blocks) | Files | Slides |
|---|---|---|---|
| Nikhil Sanap | TODO | Git history: all files of the initial build (`2ecb0a5`, `15ed784`) | TODO |
| Tanishq | Block 1 (technology, five emerging attributes, named user); Block 6 business case (payer, cost model, break-even, go/no-go); Streamlit UI; agent-safety and UI tests; evaluation harness; graded source list. Produced as a patch series with Claude (AI-use log entries 2-3), integrated by Himanshu in commit 04529d7 (entry 4); own commit 15343e8 | `docs/block1_technology_application.md`, `docs/block6_business_case.md`, `evaluation/cost_model.py`, `evaluation/timing_study.md`, `evaluation/evaluate.py`, `evaluation/test_cases.json`, `app.py`, `tests/test_agent_safety.py`, `tests/test_app_ui.py`, `tests/fake_gemini.py`, `SOURCES.md` | Opening (slides 1-2), Block 1 (slides 3-5), Block 6 business case (slides TODO) |
| Himanshu Singh Somvanshi | Blocks 4-7: requested and checked the AI-assisted patch integration; directed and tested customer-status, invoice, order-amount, product-price and stock updates; expanded confirmation/verification tests for all seven writes and MCP read coverage; reviewed retrieval and cost-model outputs. | `requirements.lock.txt`, `agent/`, `backend/`, `tools/`, `data/metadata.json`, `app.py`, `tests/`, `retrieval/`, `evaluation/`, `README.md`, `AI_USE_LOG.md`, `SOURCES.md`, `docs/` | Block 3 (The AI task) and slides (6-8) |
| TODO | TODO | TODO | TODO |
| TODO | TODO | TODO | TODO |

Block drafts in `docs/block*.md` and `evaluation/cost_model.py` were drafted
with an AI assistant at Tanishq's request. Credit them to the member who
reviews, edits, and presents each block, and only if that member can explain
the material.

## Check against the repository history

The current `git shortlog -sn --all` shows these author identities: Himanshu
Singh (7 commits), HimanshuSomvanshi (5), Himanshu Singh Somvanshi (2), NIKHIL
(2), and Tanishq1408 (2). The three Himanshu identities use the same email
address, so confirm whether they represent one contributor and normalize the
Git author name if needed. Commit counts alone do not establish who did the
work; team members must confirm the contribution rows and add work that is not
yet represented in the repository.
