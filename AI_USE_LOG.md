# AI-use log

Required by the exam brief (section 6): which AI tools were used, for which
parts, the specs or prompts that mattered, and what was generated as-is versus
rewritten. Every member adds their own entries. Anything you cannot explain
line by line in the one-to-one is not credited, so only list work you have
reviewed.

Gemini inside the app is a **runtime component** (it chooses tools while the
system runs). It is not a coding tool and is described in the README, not here.

## Summary for the AI-use slide

| Tool | Used for | Generated components | Human-reviewed / rewritten |
|---|---|---|---|
| TODO (tool used for the initial build, Nov 2026) | TODO | TODO | TODO |
| Claude Opus 5.5 (Anthropic, claude.ai), 3 Dec 2026 | Review against the exam brief, tests, evaluation harness, integrity docs | see entry 2 | see entry 2 |
| Claude Opus 5.5 (Anthropic, claude.ai), 3 Dec 2026 | Web research and drafts for Blocks 1, 2, 3, 6; cost model | see entry 3 | see entry 3 |
| GitHub Copilot in VS Code, 5 Dec 2026 | Integrate the seven-patch series into the current project; adapt README metrics | see entry 4 | see entry 4 |

## Entries

### 1 · Initial build (commits `2ecb0a5`, `15ed784`, 15 Nov 2026) - TODO

Author of the commits: Nikhil Sanap. To be filled in by him:

- Tools and versions:
- Parts they were used for (backend, MCP server, agent, UI, metadata, tests):
- Prompts or specs that mattered:
- Generated as-is:
- Rewritten or written by hand:

### 2 · Review, tests and evaluation (3 Dec 2026)

- **Requested by:** Tanishq
- **Tool:** Claude Opus 5.5 (Anthropic), agentic session in claude.ai with a
  Linux sandbox. It cloned the repository, installed the pinned dependencies,
  ran the backend, the tests and the Streamlit app, and made the commits.
- **Spec that mattered:** "Study the whole project, test the Streamlit app and
  correct whatever needs to be corrected so the repository follows the module's
  exam brief (Emerging AI Showcase, seven blocks, deliverables, AI-tool rules)."
- **Generated:**
  - `tests/fake_gemini.py`, `tests/test_agent_safety.py`, `tests/test_app_ui.py`
  - `evaluation/test_cases.json`, `evaluation/evaluate.py`,
    `evaluation/results/retrieval_*` (produced by running the script)
  - `agent/gemini_agent.py`: refused unknown-tool calls are now logged and traced
  - `app.py`: tool-call display restored behind a sidebar toggle, caption restored
  - `requirements.lock.txt`: converted from UTF-16 to UTF-8, `pywin32` limited to Windows
  - README corrections, this log, `SOURCES.md`, `docs/contribution_map.md`,
    `docs/delivery_checklist.md`
- **Verified by running:** 16 tests pass against the running backend; the
  retrieval evaluation was run; the full agent evaluation was only run against a
  scripted stub to check that the harness works, and that stub output was not
  committed.
- **Not verified:** anything that needs a real Gemini key (no key was used in
  this session).
- **Human review:** TODO (Tanishq): what you read, what you changed, what you
  would defend in the one-to-one.

### 3 · Research and block drafts (3 Dec 2026)

- **Requested by:** Tanishq
- **Tool:** Claude Opus 5.5 (Anthropic), same session as entry 2, with web search.
- **Spec that mattered:** "Find a real-life business case this can connect to,
  prove the technology is emerging, and add the missing readiness/hype and
  AI Act material so every question in the brief is answered."
- **Generated:** `docs/block1_technology_application.md`,
  `docs/block2_maturity_hype.md`, `docs/block3_ai_task.md`,
  `docs/block6_business_case.md`, `docs/block6_ai_act_gdpr.md`,
  `docs/coverage_matrix.md`, `evaluation/cost_model.py`,
  `evaluation/results/cost_model_*.md`, `evaluation/timing_study.md`,
  `evaluation/timing_study_template.csv`, and sources S13-S28 in `SOURCES.md`.
- **Not checked:** paywalled Gartner reports; legal analysis has not been
  reviewed by a lawyer.
- **Human review:** TODO: each block owner reviews the draft and records edits.

### 4 · Patch-series integration (5 Dec 2026)

- **Requested by:** Himanshu
- **Tool:** GitHub Copilot in VS Code.
- **Spec that mattered:** integrate the seven patch files in `technova-patches/`
  into the current, locally modified project without discarding existing work.
- **Generated or adapted:** applied the lockfile, agent-safety, UI-observability,
  evaluation, cost-model, and coursework-document changes; manually merged the
  README, source list, contribution map, and AI-use log with the current
  project's 16-tool capabilities and latest retrieval result.
- **Verified:** see the current test/evaluation results in the README and
  `evaluation/results/`. No real-Gemini agent evaluation was run.
- **Human review:** TODO: review the merged documents, cited sources, and
  coursework claims before submission.
