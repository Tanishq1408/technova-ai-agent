# Block 3 · The AI task

The brief asks: which AI tasks does the system actually perform, with which
inputs and outputs? Which of them is the hard one, and which formulation was
rejected? Code references point to where each task happens.

## Tasks the system performs

| # | AI task | Input | Output | Where |
|---|---|---|---|---|
| 1 | Tool selection (intent classification over 16 tools + "no tool") | user text, tool descriptions | tool name or none | Gemini, `agent/gemini_agent.py::_generate` |
| 2 | Argument extraction (slot filling) | user text, tool schema | typed arguments, e.g. `{"status": "Pending", "country": "Germany"}` from "German customers" | Gemini; checked by `coerce_args`, `normalize_order_status`, backend validation |
| 3 | Abstention: ask back or refuse | user text with missing or unsupported information | clarification question, no tool call | Gemini, guided by `SYSTEM_PROMPT` rules 3 and 4 |
| 4 | Grounded answer generation | tool results (JSON) | short answer in plain language | Gemini, after the tool round trip |
| - | Tool pre-selection (not AI: keyword scoring) | user text, `metadata.json` | top-3 tools | `retrieval/metadata_search.py`, optional |

Steps that are deliberately **not** AI: executing tools, validating IDs and
statuses, the confirmation gate, the verification re-read. They are ordinary
code, so they are deterministic and testable (`tests/test_agent_safety.py`).

## The hard one

**Task 3 together with task 2 for writes: knowing when not to act.** Picking a
read tool for a clear question is easy. Hard is recognising that "Mark it as
delivered" or "Update the customer" lacks the order or the change, and that
"Set order 5001 to Shipped" uses a status that does not exist, and then
asking instead of guessing. A wrong guess on a read gives a wrong answer; a
wrong guess on a write changes business data. That is why writes are also
protected in code: the model's decision is previewed, validated and
confirmed by a human.

Evaluation cases for it: C01-C03 (clarify), E01-E03 (not found, invalid),
U01 and U03 (unsupported), W01-W10 (writes).

## Formulations considered and rejected

Team: keep only the ones you actually discussed, and say so honestly.

| Alternative | Why rejected |
|---|---|
| Text-to-SQL: the model writes SQL against the database | No safe way to restrict writes; SQL injection risk; the model would need the schema of a real ERP, which is huge and changes |
| RAG over documents | The data is structured and changes every minute; it lives in the ERP, not in documents. Retrieval is only used to narrow the tool list |
| Fine-tuned intent classifier | Needs labelled data per company and retraining for every new tool; a pretrained model with tool descriptions works without training |
| Fully autonomous agent (writes without confirmation) | Wrong writes are costly and hard to undo; Gartner says fully autonomous agents are not ready for most enterprise use cases [S13] |
| Customer-facing chatbot | Needs identity verification and puts unchecked answers in front of customers; internal use first |
