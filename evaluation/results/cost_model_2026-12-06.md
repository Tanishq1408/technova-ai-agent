# Cost model (2026-12-06)

Produced by `python -m evaluation.cost_model`. Inputs marked A are assumptions; S# refers to SOURCES.md.

## Inputs

| Input | Value | Source |
|---|---|---|
| staff_fte | 10 | A: inside-sales team of a mid-sized B2B distributor |
| hours_per_fte_year | 1600 | A: productive hours per full-time employee |
| share_order_status | 0.14 | S22: reported APQC figure; verify the exact 14% measure in the report before presenting |
| time_saving | 0.3 | A: share of that time the assistant saves; replace with the timing study result |
| labour_cost_eur_h | 45.0 | S23: reported Destatis 2025 figure; verify the exact value in the official release before presenting |
| requests_per_fte_day | 40 | A: assistant requests per clerk per day |
| workdays_year | 220 | A |
| input_tokens_req | 6000 | A: until the agent evaluation reports real token counts |
| output_tokens_req | 400 | A: until the agent evaluation reports real token counts |
| usd_per_m_input | 0.3 | S9: Gemini 3.5 Flash-Lite model card, input price per 1M tokens |
| usd_per_m_output | 2.5 | S9: Gemini 3.5 Flash-Lite model card, output price per 1M tokens |
| eur_per_usd | 0.9 | A: check the current rate |
| build_person_days | 50 | A: ERP API connection, sign-in and permissions, logging, tests, roll-out |
| day_rate_eur | 700 | A: internal or contractor developer day rate |
| maintenance_days_yr | 10 | A: updates when the model, MCP SDK or ERP changes |
| amortisation_years | 3 | A: horizon used for the go/no-go |

## Result (base case)

| Item | Value |
|---|---|
| Hours per year spent on order-status requests | 2,240 h |
| Hours saved per year | 672 h |
| Value of saved time per year | €30,240 |
| Assistant requests per year | 88,000 |
| Model cost per request | €0.0025 |
| Model (API) cost per year | €222 |
| Maintenance per year | €7,000 |
| One-off build cost | €35,000 |
| Net benefit per year (before build) | €23,018 |
| Payback | 1.5 years |
| Break-even time saving (3-year horizon) | 19% |
| Go within 3 years? | yes |

## Sensitivity

| Case | Net per year | Payback | Go? |
|---|---|---|---|
| Time saving 10% | €2,858 | 12.2 y | no |
| Time saving 20% | €12,938 | 2.7 y | yes |
| Time saving 40% | €33,098 | 1.1 y | yes |
| 5 clerks instead of 10 | €8,009 | 4.4 y | no |
| 25 clerks instead of 10 | €68,046 | 0.5 y | yes |
| Token use x10 | €21,022 | 1.7 y | yes |
| Build cost doubled | €23,018 | 3.0 y | no |

Reading: the model price is almost irrelevant; the decision rests on the time saving per clerk and the number of clerks. Replace `time_saving` with the timing-study result before presenting a go/no-go.
