"""Business-case cost model (Block 6). Every input is listed in ASSUMPTIONS
with its source or marked as an assumption, so the result can be re-run when
an input is replaced by a measurement.

  python -m evaluation.cost_model
  python -m evaluation.cost_model --tokens-from evaluation/results/agent_X.json
  python -m evaluation.cost_model --time-saving 0.22   # from the timing study

Writes evaluation/results/cost_model_<date>.md
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

RESULTS_DIR = Path(__file__).resolve().parent / "results"

# value, source (S# = row in SOURCES.md, A = assumption to be replaced)
ASSUMPTIONS = {
    "staff_fte":            (10,    "A: inside-sales team of a mid-sized B2B distributor"),
    "hours_per_fte_year":   (1600,  "A: productive hours per full-time employee"),
    "share_order_status":   (0.14,  "S22: reported APQC figure; verify the exact 14% measure in the report before presenting"),
    "time_saving":          (0.30,  "A: share of that time the assistant saves; replace with the timing study result"),
    "labour_cost_eur_h":    (45.00, "S23: reported Destatis 2025 figure; verify the exact value in the official release before presenting"),
    "requests_per_fte_day": (40,    "A: assistant requests per clerk per day"),
    "workdays_year":        (220,   "A"),
    "input_tokens_req":     (6000,  "A: until the agent evaluation reports real token counts"),
    "output_tokens_req":    (400,   "A: until the agent evaluation reports real token counts"),
    "usd_per_m_input":      (0.30,  "S9: Gemini 3.5 Flash-Lite model card, input price per 1M tokens"),
    "usd_per_m_output":     (2.50,  "S9: Gemini 3.5 Flash-Lite model card, output price per 1M tokens"),
    "eur_per_usd":          (0.90,  "A: check the current rate"),
    "build_person_days":    (50,    "A: ERP API connection, sign-in and permissions, logging, tests, roll-out"),
    "day_rate_eur":         (700,   "A: internal or contractor developer day rate"),
    "maintenance_days_yr":  (10,    "A: updates when the model, MCP SDK or ERP changes"),
    "amortisation_years":   (3,     "A: horizon used for the go/no-go"),
}


def compute(p: dict) -> dict:
    hours_on_status = p["staff_fte"] * p["hours_per_fte_year"] * p["share_order_status"]
    hours_saved = hours_on_status * p["time_saving"]
    value = hours_saved * p["labour_cost_eur_h"]
    requests = p["staff_fte"] * p["requests_per_fte_day"] * p["workdays_year"]
    usd_req = (p["input_tokens_req"] * p["usd_per_m_input"]
               + p["output_tokens_req"] * p["usd_per_m_output"]) / 1e6
    api = requests * usd_req * p["eur_per_usd"]
    maintenance = p["maintenance_days_yr"] * p["day_rate_eur"]
    build = p["build_person_days"] * p["day_rate_eur"]
    net = value - api - maintenance
    yearly_build = build / p["amortisation_years"]
    # time saving at which value = run cost + build spread over the horizon
    value_per_saving_point = hours_on_status * p["labour_cost_eur_h"]
    breakeven_saving = (api + maintenance + yearly_build) / value_per_saving_point
    return {
        "hours_on_order_status": hours_on_status, "hours_saved": hours_saved,
        "value_eur": value, "requests": requests, "eur_per_request": usd_req * p["eur_per_usd"],
        "api_eur": api, "maintenance_eur": maintenance, "build_eur": build,
        "net_per_year_eur": net,
        "payback_years": build / net if net > 0 else float("inf"),
        "breakeven_time_saving": breakeven_saving,
        "go": net - yearly_build > 0,
    }


def markdown(p, r, rows, note) -> str:
    e = lambda x: f"€{x:,.0f}"
    out = [f"# Cost model ({datetime.now():%Y-%m-%d})", "",
           "Produced by `python -m evaluation.cost_model`. Inputs marked A are "
           "assumptions; S# refers to SOURCES.md.", ""]
    if note:
        out += [note, ""]
    out += ["## Inputs", "", "| Input | Value | Source |", "|---|---|---|"]
    out += [f"| {k} | {p[k]} | {ASSUMPTIONS[k][1]} |" for k in ASSUMPTIONS]
    out += ["", "## Result (base case)", "", "| Item | Value |", "|---|---|",
            f"| Hours per year spent on order-status requests | {r['hours_on_order_status']:,.0f} h |",
            f"| Hours saved per year | {r['hours_saved']:,.0f} h |",
            f"| Value of saved time per year | {e(r['value_eur'])} |",
            f"| Assistant requests per year | {r['requests']:,} |",
            f"| Model cost per request | €{r['eur_per_request']:.4f} |",
            f"| Model (API) cost per year | {e(r['api_eur'])} |",
            f"| Maintenance per year | {e(r['maintenance_eur'])} |",
            f"| One-off build cost | {e(r['build_eur'])} |",
            f"| Net benefit per year (before build) | {e(r['net_per_year_eur'])} |",
            f"| Payback | {r['payback_years']:.1f} years |",
            f"| Break-even time saving ({p['amortisation_years']}-year horizon) | {r['breakeven_time_saving']:.0%} |",
            f"| Go within {p['amortisation_years']} years? | {'yes' if r['go'] else 'no'} |",
            "", "## Sensitivity", "",
            "| Case | Net per year | Payback | Go? |", "|---|---|---|---|"]
    for label, rr in rows:
        out.append(f"| {label} | {e(rr['net_per_year_eur'])} | "
                   f"{rr['payback_years']:.1f} y | {'yes' if rr['go'] else 'no'} |")
    out += ["", "Reading: the model price is almost irrelevant; the decision "
            "rests on the time saving per clerk and the number of clerks. "
            "Replace `time_saving` with the timing-study result before "
            "presenting a go/no-go."]
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--tokens-from", type=Path,
                    help="agent evaluation JSON; uses its mean tokens per case")
    ap.add_argument("--time-saving", type=float)
    ap.add_argument("--staff", type=int)
    a = ap.parse_args(argv)

    p = {k: v for k, (v, _) in ASSUMPTIONS.items()}
    note = ""
    if a.tokens_from:
        s = json.loads(a.tokens_from.read_text(encoding="utf-8"))["summary"]
        p["input_tokens_req"] = round(s["prompt_tokens"] / s["cases"])
        p["output_tokens_req"] = round(s["output_tokens"] / s["cases"])
        ASSUMPTIONS["input_tokens_req"] = (p["input_tokens_req"], f"measured: {a.tokens_from.name}")
        ASSUMPTIONS["output_tokens_req"] = (p["output_tokens_req"], f"measured: {a.tokens_from.name}")
    if a.time_saving is not None:
        p["time_saving"] = a.time_saving
        ASSUMPTIONS["time_saving"] = (a.time_saving, "measured: timing study")
    if a.staff:
        p["staff_fte"] = a.staff

    base = compute(p)
    variants = [
        ("Time saving 10%", {"time_saving": 0.10}),
        ("Time saving 20%", {"time_saving": 0.20}),
        ("Time saving 40%", {"time_saving": 0.40}),
        ("5 clerks instead of 10", {"staff_fte": 5}),
        ("25 clerks instead of 10", {"staff_fte": 25}),
        ("Token use x10", {"input_tokens_req": p["input_tokens_req"] * 10,
                           "output_tokens_req": p["output_tokens_req"] * 10}),
        ("Build cost doubled", {"build_person_days": p["build_person_days"] * 2}),
    ]
    rows = [(label, compute({**p, **change})) for label, change in variants]

    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / f"cost_model_{datetime.now():%Y-%m-%d}.md"
    path.write_text(markdown(p, base, rows, note), encoding="utf-8")
    print(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
