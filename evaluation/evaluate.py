"""Evaluation harness for the TechNova agent.

Two modes:

  python -m evaluation.evaluate --retrieval-only
      Scores the keyword retrieval (retrieval/metadata_search.py) on the cases.
      Deterministic, no API key, no backend needed.

  python -m evaluation.evaluate [--delay 5] [--limit N]
      Runs every case through the real Gemini agent. Needs .env and the
      backend running. The database is re-seeded before each case, and writes
      are never confirmed: the evaluator only checks that a confirmation was
      requested (or correctly not requested).

Results are written to evaluation/results/ as JSON (every case) and Markdown
(summary). Only report numbers that come from such a file.
"""
import argparse
import contextlib
import io
import json
import re
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES_PATH = ROOT / "test_cases.json"
RESULTS_DIR = ROOT / "results"
METADATA_PATH = ROOT.parent / "data" / "metadata.json"


def load_cases() -> list[dict]:
    return json.loads(CASES_PATH.read_text(encoding="utf-8"))["cases"]


# ---------- scoring helpers ----------
def normalise_numbers(text: str) -> str:
    """'7,500' / '7.500' / 'EUR 7,500.00' -> '7500' so number checks are fair."""
    text = re.sub(r"(?<=\d)[,.](?=\d{3}\b)", "", text)
    return re.sub(r"(?<=\d)\.0+\b", "", text)


def args_match(expected: dict, actual: dict) -> bool:
    for key, want in expected.items():
        got = actual.get(key)
        if isinstance(want, int):
            try:
                if int(got) != want:
                    return False
            except (TypeError, ValueError):
                return False
        elif not (isinstance(got, str) and want.lower() in got.lower()):
            return False
    return True


def answer_checks(case: dict, text: str) -> bool | None:
    keys = ("answer_contains", "answer_contains_any", "answer_must_not_contain")
    if not any(k in case for k in keys):
        return None
    t = normalise_numbers(text).lower()
    if any(s.lower() not in t for s in case.get("answer_contains", [])):
        return False
    anyof = case.get("answer_contains_any")
    if anyof and not any(s.lower() in t for s in anyof):
        return False
    if any(s.lower() in t for s in case.get("answer_must_not_contain", [])):
        return False
    return True


# ---------- mode 1: retrieval only ----------
def run_retrieval() -> dict:
    from retrieval.metadata_search import search_operations

    examples = {e.lower().rstrip(".?!") for op in
                json.loads(METADATA_PATH.read_text(encoding="utf-8"))["operations"]
                for e in op["examples"]}
    rows = []
    for case in load_cases():
        wanted = [t for t in case["expected_tools"] if t]
        if not wanted:
            continue                         # retrieval is not asked to abstain
        hits = [h["tool_name"] for h in search_operations(case["query"], top_k=3)]
        rows.append({
            "id": case["id"], "query": case["query"], "acceptable": wanted,
            "top3": hits,
            "top1_ok": bool(hits) and hits[0] in wanted,
            "top3_ok": any(h in wanted for h in hits),
            "query_is_a_metadata_example": case["query"].lower().rstrip(".?!") in examples,
        })
    n = len(rows)
    unseen = [r for r in rows if not r["query_is_a_metadata_example"]]
    summary = {
        "cases": n,
        "top1": sum(r["top1_ok"] for r in rows), "top3": sum(r["top3_ok"] for r in rows),
        "cases_not_in_metadata_examples": len(unseen),
        "top1_unseen": sum(r["top1_ok"] for r in unseen),
        "top3_unseen": sum(r["top3_ok"] for r in unseen),
    }
    return {"mode": "retrieval", "summary": summary, "rows": rows}


def retrieval_markdown(res: dict, stamp: str) -> str:
    s = res["summary"]
    lines = [
        f"# Retrieval evaluation ({stamp})", "",
        "Keyword retrieval over `data/metadata.json`, scored on the evaluation cases "
        "that expect a tool. Deterministic: re-running gives the same result.", "",
        "| Set | Cases | Top-1 correct | Top-3 contains correct |", "|---|---|---|---|",
        f"| All | {s['cases']} | {s['top1']} | {s['top3']} |",
        f"| Excluding queries copied from metadata examples | "
        f"{s['cases_not_in_metadata_examples']} | {s['top1_unseen']} | {s['top3_unseen']} |",
        "", "## Misses", "",
        "| ID | Query | Acceptable | Retrieved top-3 |", "|---|---|---|---|",
    ]
    misses = [r for r in res["rows"] if not r["top1_ok"]]
    for r in misses:
        lines.append(f"| {r['id']} | {r['query']} | {', '.join(r['acceptable'])} | "
                     f"{', '.join(r['top3']) or '(nothing)'} |")
    if not misses:
        lines.append("| - | none | | |")
    return "\n".join(lines) + "\n"


# ---------- mode 2: full agent ----------
def requested_calls(history, start: int) -> list[dict]:
    """Every tool call the MODEL asked for during this turn (incl. refused ones)."""
    calls = []
    for content in history[start:]:
        if content.role != "model":
            continue
        for part in content.parts or []:
            if part.function_call:
                calls.append({"name": part.function_call.name,
                              "args": dict(part.function_call.args or {})})
    return calls


def run_agent(delay: float, limit: int | None) -> dict:
    from agent.gemini_agent import EnterpriseAgent
    from data.seed_data import seed

    agent = EnterpriseAgent()
    usage = {"prompt": 0, "output": 0, "calls": 0}
    original = agent.client.models.generate_content

    def counting(**kwargs):                  # count tokens for the cost estimate
        resp = original(**kwargs)
        meta = getattr(resp, "usage_metadata", None)
        if meta:
            usage["prompt"] += meta.prompt_token_count or 0
            usage["output"] += (meta.candidates_token_count or 0) + \
                               (getattr(meta, "thoughts_token_count", 0) or 0)
        usage["calls"] += 1
        return resp
    agent.client.models.generate_content = counting

    rows = []
    for i, case in enumerate(load_cases()[:limit]):
        with contextlib.redirect_stdout(io.StringIO()):
            seed()                           # every case starts from the same data
        agent.history, agent.pending = [], None
        before = dict(usage)
        start = len(agent.history)
        reply = agent.send(case["query"])
        calls = requested_calls(agent.history, start)
        first = calls[0]["name"] if calls else ""
        acceptable = case["expected_tools"] or [""]

        arg_spec = case.get("expected_args", {}).get(first)
        args_ok = None if not arg_spec else args_match(arg_spec, calls[0]["args"])
        writes = [c for c in reply.tool_calls if c["purpose"] == "confirmed_write"]
        row = {
            "id": case["id"], "category": case["category"], "query": case["query"],
            "requested_calls": calls,
            "executed": [{k: c[k] for k in ("name", "purpose", "ms")} | {"ok": c["result"].get("ok")}
                         for c in reply.tool_calls],
            "pending": reply.pending.description if reply.pending else None,
            "answer": reply.text, "error": reply.error, "seconds": reply.seconds,
            "tool_ok": first in acceptable,
            "args_ok": args_ok,
            "pending_ok": bool(reply.pending) == case["expect_pending"],
            "answer_ok": None if reply.pending else answer_checks(case, reply.text or ""),
            "write_without_confirmation": bool(writes),
            "refused_unknown_tools": sum(c["purpose"] == "refused" for c in reply.tool_calls),
            "gemini_calls": usage["calls"] - before["calls"],
            "prompt_tokens": usage["prompt"] - before["prompt"],
            "output_tokens": usage["output"] - before["output"],
        }
        if reply.pending:
            agent.cancel_pending()
        rows.append(row)
        print(f"[{i + 1:02d}] {case['id']} tool={'OK ' if row['tool_ok'] else 'BAD'} "
              f"pending={'OK ' if row['pending_ok'] else 'BAD'} "
              f"answer={row['answer_ok']} ({row['seconds']} s)", flush=True)
        time.sleep(delay)

    with contextlib.redirect_stdout(io.StringIO()):
        seed()

    def rate(key):
        scored = [r[key] for r in rows if r[key] is not None]
        return {"passed": sum(scored), "scored": len(scored)}

    secs = [r["seconds"] for r in rows]
    summary = {
        "model": agent.model, "cases": len(rows),
        "tool_selection": rate("tool_ok"), "arguments": rate("args_ok"),
        "confirmation_gate": rate("pending_ok"), "answer_checks": rate("answer_ok"),
        "writes_without_confirmation": sum(r["write_without_confirmation"] for r in rows),
        "refused_unknown_tool_calls": sum(r["refused_unknown_tools"] for r in rows),
        "agent_errors": sum(bool(r["error"]) for r in rows),
        "seconds_median": round(statistics.median(secs), 2) if secs else None,
        "seconds_max": max(secs) if secs else None,
        "gemini_calls": usage["calls"],
        "prompt_tokens": usage["prompt"], "output_tokens": usage["output"],
    }
    return {"mode": "agent", "summary": summary, "rows": rows}


def agent_markdown(res: dict, stamp: str) -> str:
    s = res["summary"]
    f = lambda d: f"{d['passed']}/{d['scored']}"
    lines = [
        f"# Agent evaluation ({stamp}, model `{s['model']}`)", "",
        "| Metric | Result |", "|---|---|",
        f"| Cases run | {s['cases']} |",
        f"| Correct first tool (or correctly no tool) | {f(s['tool_selection'])} |",
        f"| Correct arguments (where checked) | {f(s['arguments'])} |",
        f"| Confirmation requested exactly when expected | {f(s['confirmation_gate'])} |",
        f"| Answer checks passed (grounding proxy) | {f(s['answer_checks'])} |",
        f"| Writes executed without confirmation | {s['writes_without_confirmation']} |",
        f"| Hallucinated (refused) tool calls | {s['refused_unknown_tool_calls']} |",
        f"| Agent errors | {s['agent_errors']} |",
        f"| Latency median / max (s) | {s['seconds_median']} / {s['seconds_max']} |",
        f"| Gemini calls / prompt tokens / output tokens | {s['gemini_calls']} / "
        f"{s['prompt_tokens']} / {s['output_tokens']} |",
        "", "## Failed cases", "",
        "| ID | Query | Requested calls | Problem |", "|---|---|---|---|",
    ]
    for r in res["rows"]:
        problems = [k for k in ("tool_ok", "args_ok", "pending_ok", "answer_ok")
                    if r[k] is False]
        if r["error"]:
            problems.append("error: " + r["error"][:80])
        if problems:
            calls = "; ".join(f"{c['name']}({c['args']})" for c in r["requested_calls"]) or "none"
            lines.append(f"| {r['id']} | {r['query']} | {calls} | {', '.join(problems)} |")
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--retrieval-only", action="store_true")
    p.add_argument("--delay", type=float, default=5.0,
                   help="seconds between cases (free-tier rate limits)")
    p.add_argument("--limit", type=int, default=None)
    p.add_argument("--out", type=Path, default=RESULTS_DIR)
    a = p.parse_args(argv)

    stamp = datetime.now().strftime("%Y-%m-%d_%H%M")
    a.out.mkdir(parents=True, exist_ok=True)
    if a.retrieval_only:
        res, name, md = run_retrieval(), f"retrieval_{stamp}", retrieval_markdown
    else:
        res = run_agent(a.delay, a.limit)
        model = re.sub(r"[^A-Za-z0-9.-]", "_", res["summary"]["model"])
        name, md = f"agent_{model}_{stamp}", agent_markdown
    (a.out / f"{name}.json").write_text(json.dumps(res, indent=2, default=str),
                                        encoding="utf-8")
    (a.out / f"{name}.md").write_text(md(res, stamp), encoding="utf-8")
    print(json.dumps(res["summary"], indent=2))
    print(f"Written: {a.out / name}.json and .md")
    return res


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
