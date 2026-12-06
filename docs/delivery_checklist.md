# Block 7 · Delivery & integrity checklist

Block 7 in the brief: clear structure inside twenty minutes, every member
presents, sources on the slides, AI use declared on one slide, questions from
the room answered honestly. The talk is not scored, but every block must reach
level 2, and gaps become one-to-one questions.

## 1 · Twenty-minute run sheet (fill in names)

| Min | Part | Must show | Presenter |
|---|---|---|---|
| 0:00-1:00 | Opening | Technology, application, named user, the three questions | |
| 1:00-3:30 | Block 1 · Technology & application | MCP + LLM tool-calling agents; why emerging now (Rotolo's five attributes); named user and the task they actually have | |
| 3:30-6:30 | Block 2 · Maturity & hype | TRL with evidence, life cycle, adoption curve, hype cycle, each with its basis; open uncertainties | |
| 6:30-8:30 | Block 3 · The AI task | Inputs/outputs; the hard task (request -> right tool + right arguments, or ask back); rejected formulation | |
| 8:30-11:30 | Block 4 · Method & build | Architecture diagram; pretrained model with tool-calling (no fine-tuning); what the coding agents produced | |
| 11:30-15:00 | Block 5 · Evidence + demo | Evaluation set, metric, baseline, results incl. failures; confirmation gate; limits | |
| 15:00-18:30 | Block 6 · Business case & law | Who pays, value, build/run cost (token counts from the eval run), AI Act tier, provider/deployer, go/no-go | |
| 18:30-19:30 | AI-use slide + sources | One slide, see section 3 | |
| 19:30-20:00 | Buffer | | |

Rehearse with a timer at least twice. Every member speaks.

## 2 · Before the deadline (24 h before the block)

- [ ] Slides as PDF, every factual slide with a source footer that matches `SOURCES.md`
- [ ] One three-page report per student, PDF, named after the student
- [ ] Contribution map filled in (`docs/contribution_map.md`, one page)
- [ ] Repository: README, `AI_USE_LOG.md` (all entries filled), evaluation set and results
- [ ] Full agent evaluation run: `python -m evaluation.evaluate`, result file committed
- [ ] Every number on a slide comes from a file in the repo or a graded source
- [ ] Demo backup: screen recording of the main flows, in case of a Gemini rate limit or no network
- [ ] `python -m data.seed_data` run right before the live demo

## 3 · AI-use slide (draft, fill from `AI_USE_LOG.md`)

> **AI use in this project**
> Runtime: Gemini 3.5 Flash-Lite chooses tools through MCP; our code executes, and writes need a human click.
> Coding agents: [tool] for [parts]; Claude Opus 5.5 for tests, the evaluation harness and the review against the brief.
> Generated: [list]. Human-reviewed and rewritten: [list].
> Full log: `AI_USE_LOG.md` in the repository.

## 4 · Honest answers to likely questions

| Question | Honest answer from the repository |
|---|---|
| Is this a real application? | TechNova and its data are fictional. Name the user and task explicitly (for example a sales-operations clerk who answers order and invoice questions), plus a measurable outcome. The brief says a demo that answers questions about itself is not an application. |
| How accurate is the agent? | Only what the latest `evaluation/results/agent_*` file says. If it was not run, say so. |
| How good is the tool retrieval? | Latest local result: 24/31 top-1, 30/31 top-3 on the scored cases in our 35-case set; 8 of the 31 are metadata examples. Small set written by us. |
| Can the model change data without asking? | No. Writes are intercepted in code, previewed, executed only after Confirm, then re-read. Covered by `tests/test_agent_safety.py`. |
| What does the model do that is hard? | Turning free text into the right tool and arguments, and recognising when information is missing and it must ask back. |
| Fine-tuning or RAG? | Neither. A pretrained model with function calling. The metadata keyword search only narrows which tools are offered. |
| Why MCP for 16 tools? | A standard way to describe and discover tools, so other clients can reuse them. Cost: each call starts a server process (about 2 s). |
| What failed? | Use the failed-cases table of the evaluation run, and the limitations in the README. |
| What did the coding agents write? | Point to `AI_USE_LOG.md`; the person asked must be able to explain the file. |
| AI Act? | The Block 6 owner settles this with article references: Google is the provider of the general-purpose model; whoever puts this assistant into service under its own name is the provider of the AI system, and the company using it is the deployer. |

If you do not know an answer, say so and say how you would find out. That is
what the block asks for.
