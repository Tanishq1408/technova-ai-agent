# Block 6 · Business case

The brief asks: who pays, for which value? What does it cost to build and to
run? Go or no-go, and on which assumptions does that rest? (Law:
`docs/block6_ai_act_gdpr.md`.) All figures come from
`evaluation/results/cost_model_*.md`, produced by `python -m evaluation.cost_model`.

## The problem is real

- The cost model uses a reported APQC/Esker figure of 14 % for order-status
  inquiries [S22]. The exact measure and denominator need checking in the
  report before presenting this as a verified benchmark.
- Large vendors are building exactly this pattern: Microsoft exposes Dynamics
  365 ERP functions to agents through MCP [S20, S21]. That shows demand, and
  it also shows competition (see "Who should not buy this").

## Who pays, for which value

| | |
|---|---|
| **Customer** | A mid-sized German B2B distributor (example: IT hardware, ten inside-sales clerks) whose ERP has an API but no vendor-supplied agent |
| **Payer** | The distributor, from the sales-operations budget |
| **Value** | Clerk time saved on lookups (main), fewer lookup errors, faster answers to customers (secondary, not monetised) |
| **Seller (option)** | An ERP integration partner that builds the MCP server once per ERP product and sells it to many distributors. Then the partner is the AI Act provider and the distributor the deployer |

## Cost and value (base case, assumptions marked A in the cost model)

| Item | Value | Basis |
|---|---|---|
| Hours on order-status requests per year | 2,240 h | 10 clerks × 1,600 h × 14 % (provisional APQC/Esker figure; verify) [S22] |
| Hours saved | 672 h | 30 % time saving (A, to be measured) |
| Value of saved time | €30,240 / year | €45 per hour (reported Destatis 2025 figure; verify against the official release) [S23] |
| Model cost | €0.0025 per request, about €222 / year | 88,000 requests, token use estimated (A), Gemini 3.5 Flash-Lite prices [S9] |
| Maintenance | €7,000 / year | 10 days × €700 (A) |
| Build | €35,000 one-off | 50 days × €700 (A): real ERP API, sign-in and permissions, audit log, tests, roll-out |
| Net benefit | €23,018 / year | |
| Payback | 1.5 years | |
| **Break-even time saving** | **19 %** | over a 3-year horizon |

## Sensitivity

| Case | Payback | Go? |
|---|---|---|
| Time saving 10 % | 12.2 y | no |
| Time saving 20 % | 2.7 y | yes |
| 5 clerks | 4.4 y | no |
| 25 clerks | 0.5 y | yes |
| Token use × 10 | 1.7 y | yes |
| Build cost doubled | 3.0 y | no |

**Reading:** the model price does not decide anything; even ten times the
tokens barely moves the result. The decision rests on (1) the time saved per
lookup and (2) the number of clerks.

## Go / no-go

**Conditional go for a pilot, not for a roll-out.** Go if all of these hold:

1. The timing study shows a time saving of at least 19 % (re-run
   `python -m evaluation.cost_model --time-saving <x>`).
2. The agent evaluation shows correct tool and arguments on reads in at least
   95 % of cases, and zero writes without confirmation.
3. The distributor has at least about 10 clerks doing lookups, and its ERP has
   an API.
4. A paid Gemini tier (or another provider) with a data-processing agreement
   is used (see the AI Act/GDPR document).

**No-go** if the ERP has no API, if the vendor already ships an agent (buy
instead), or if the measured saving is below break-even.

## Who should not buy this

Companies on Dynamics 365 or other ERPs whose vendor already offers MCP
servers or built-in agents [S20, S21]: buying is cheaper than building. The
niche is the Mittelstand on custom or older ERPs, best served by an
integration partner who reuses one MCP server across customers. A
customer self-service portal is the main alternative for the customer-facing
part of the problem.

## Risks to the case

- Gartner expects over 40 % of agentic AI projects to be cancelled by 2027
  because of cost and unclear value [S14]. Our answer: a narrow task, a
  measured break-even and a pilot gate.
- Hidden costs: permissions per user, ERP data quality, staff training (AI
  literacy, AI Act Art. 4).
- Lock-in: model and protocol change quickly; MCP keeps the tool layer
  replaceable, the model can be swapped.
