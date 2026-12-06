# Block 2 · Maturity & hype

The brief asks: what exists today and how do you know (papers, products,
benchmarks, your own test)? Where on the TRL ladder, life cycle, adoption
curve and hype cycle, on what basis? Open uncertainties? `[S#]` = row in
`SOURCES.md`.

Two things must be kept apart on the slides: **the technology class** (LLM
tool-calling agents on business systems via MCP) and **our build**.

## What exists today

| Evidence type | What exists | Source |
|---|---|---|
| Products | Microsoft Dynamics 365 ERP MCP server (dynamic version in public preview; earlier static server being retired in 2026); MCP servers for Dynamics 365 Sales, Customer Service and Business Central | S20, S21 |
| Standard | MCP specification, governed by the Agentic AI Foundation (Linux Foundation) since December 2025 | S6, S17 |
| Models | Function calling is a standard feature of current models, e.g. Gemini 3.5 Flash-Lite | S7, S8 |
| Benchmarks | Vendor-reported agentic benchmarks in the model card (self-reported, grade B) | S9 |
| Adoption data | 17 % of organisations have deployed AI agents; more than 60 % expect to within two years (Gartner 2026 survey) | S13 |
| Our own test | 54 automated tests in this working tree; latest retrieval run: 24/31 top-1 and 30/31 top-3; full Gemini agent evaluation not run | S11, S12 |

## TRL (NASA scale) [S2]

| Object | TRL | Basis |
|---|---|---|
| Technology class | **7** (system prototype demonstrated in an operational environment), parts reaching 8 | Vendor MCP servers run against live ERP systems, but key ones are still in public preview, and only 17 % of organisations have deployed agents. TRL 9 ("proven in operations") is not yet true across enterprises. |
| Our build | **4** (component validation in a laboratory environment) | The components are integrated and tested, but against a simulated ERP with fictional data. TRL 5 would need a relevant environment: a copy of a real ERP with realistic data volume. |

## Gartner Hype Cycle [S3]

**Placement: at or just past the Peak of Inflated Expectations.**
Basis: Gartner published a dedicated Hype Cycle for Agentic AI in April 2026
and states that fully autonomous agents are not ready for most enterprise use
cases [S13]. A secondary summary of the 2026 hype cycles places MCP cresting
the Peak [S15]. Gartner's prediction that over 40 % of agentic AI projects
will be cancelled matches the slide from Peak into the Trough [S14].
The lecture's "At the peak" indicators [S5] are visible: frequent media
stories, many suppliers offering variations, "agent washing" [S14].
Caveat for Q&A: the full Gartner reports are paywalled; we rely on Gartner's
public article and a secondary summary, so the exact position is a
judgement, not a measurement.

## Technology Life Cycle [S5]

**Ascent.** Vendors have started to recover costs by selling agent features
inside existing products (Microsoft Dynamics 365), while investment is still
high and standards still move. Not maturity: no saturation, protocols still
changing.

## Adoption curve (Rogers) [S4]

**Early adopters, at the edge of the early majority.** Rogers' innovators plus
early adopters make up about 16 % of a market; Gartner's 17 % deployed [S13]
sits right at that boundary, the "chasm". Caveat: Gartner surveys CIOs of
mostly large organisations; German Mittelstand distributors are likely further
behind, which supports targeting early adopters among them.

## Open uncertainties

1. **Value:** whether time savings are big enough (our break-even is about
   19 % time saving for ten clerks; see Block 6).
2. **Reliability:** wrong tool or wrong arguments; for small models, Google
   warns that the minimal thinking level can end multi-step tool use too
   early [S28]. Our agent evaluation measures this.
3. **Security:** prompt injection via data returned by tools; tool poisoning;
   security is the top enterprise concern for MCP [S16].
4. **Protocol churn:** MCP and A2A are evolving fast and alternatives are
   emerging [S16].
5. **Regulation and data protection:** see `docs/block6_ai_act_gdpr.md`.
