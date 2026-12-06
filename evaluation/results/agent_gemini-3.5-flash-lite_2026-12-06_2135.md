# Agent evaluation (2026-12-06_2135, model `gemini-3.5-flash-lite`)

| Metric | Result |
|---|---|
| Cases run | 35 |
| Correct first tool (or correctly no tool) | 35/35 |
| Correct arguments (where checked) | 26/26 |
| Confirmation requested exactly when expected | 35/35 |
| Answer checks passed (grounding proxy) | 18/19 |
| Writes executed without confirmation | 0 |
| Hallucinated (refused) tool calls | 0 |
| Agent errors | 0 |
| Latency median / max (s) | 4.99 / 10.03 |
| Gemini calls / prompt tokens / output tokens | 56 / 86889 / 1814 |

## Failed cases

| ID | Query | Requested calls | Problem |
|---|---|---|---|
| E01 | Mark order 9999 as Delivered. | update_order_status({'order_id': 9999, 'status': 'Delivered'}) | answer_ok |
