# Sources and reliability grades

Required deliverable: a source list with the reliability grade of each source.
Every slide that uses a source cites it in its footer; add the slide numbers in
the last column before hand-in.

| Grade | Meaning |
|---|---|
| A | Peer-reviewed research, official standards or legislation |
| B | Primary documentation from the maker of a product or protocol (accurate about the product, but self-reported where it makes claims about quality) |
| C | Industry analysts and grey literature (useful, method not fully reproducible) |
| D | Blogs, forums, press (context only, never as the only source for a number) |
| Own | Our own measurement, reproducible from this repository |

| # | Source | Grade | Used for | Slides |
|---|---|---|---|---|
| 1 | Rotolo, D., Hicks, D., Martin, B. (2015). What is an emerging technology? *Research Policy* 44(10), 1827-1843. https://doi.org/10.1016/j.respol.2015.06.006 | A | Block 1: the five attributes (novelty, growth, coherence, impact, uncertainty) | TODO |
| 2 | NASA, Technology Readiness Levels. https://www.nasa.gov/directorates/heo/scan/engineering/technology/technology_readiness_level | A | Block 2: TRL scale | TODO |
| 3 | Gartner, Hype Cycle methodology. https://www.gartner.com/en/documents/3887767 | C | Block 2: hype-cycle placement (Gartner's placements are analyst judgement) | TODO |
| 4 | Rogers, E. M. (2003). *Diffusion of Innovations*, 5th ed. Free Press | A | Block 2: adoption curve | TODO |
| 5 | Hofmeister, T. (2026). Emerging Technologies and Artificial Intelligence, lecture slides, HTW Berlin | B | Concepts across all blocks; exam format | TODO |
| 6 | Model Context Protocol specification. https://modelcontextprotocol.io/specification | B | Blocks 1 and 4: MCP, tool discovery, stdio transport | TODO |
| 7 | Google, Gemini API: function calling. https://ai.google.dev/gemini-api/docs/function-calling | B | Block 4: how the model requests tools | TODO |
| 8 | Google, Gemini 3.5 Flash-Lite model page. https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite | B | Blocks 4 and 6: model, limits, capabilities | TODO |
| 9 | Google DeepMind, Gemini 3.5 Flash-Lite model card. https://deepmind.google/models/model-cards/gemini-3-5-flash-lite/ | B | Blocks 2 and 6: benchmarks and token prices (self-reported) | TODO |
| 10 | Regulation (EU) 2024/1689 (AI Act). https://eur-lex.europa.eu/eli/reg/2024/1689/oj | A | Block 6: risk tier, provider vs deployer, transparency duties | TODO |
| 11 | `evaluation/results/` in this repository | Own | Block 5: retrieval and agent results | TODO |
| 12 | `tests/` in this repository | Own | Block 5: safety of the confirmation gate | TODO |
| 13 | Gartner (2026). What the 2026 Hype Cycle for Agentic AI reveals. https://www.gartner.com/en/articles/hype-cycle-for-agentic-ai | C | Blocks 1-2: adoption and autonomy evidence | TODO |
| 14 | Gartner press release (25 June 2025): agentic AI project cancellation forecast. https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027 | C | Blocks 1, 2, 6: uncertainty and adoption context | TODO |
| 15 | Atlan (2026). Gartner Hype Cycles 2026: Nobody owns context. https://atlan.com/context-and-chaos/issue/gartner-hype-cycles-2026-nobody-owns-context/ | D | Block 2: secondary summary of MCP hype-cycle placement | TODO |
| 16 | The Register (28 May 2026), report on Gartner's 2026 AI hype cycle. https://www.theregister.com/ai-ml/2026/05/28/most-generative-ai-and-custom-model-projects-will-be-a-bust-gartner/5247633 | D | Blocks 1-2: protocol maturity context | TODO |
| 17 | Linux Foundation press release (9 Dec 2025): Agentic AI Foundation; reports 10,000+ published MCP servers. https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation | B | Block 1: MCP governance and ecosystem size (provider-reported) | TODO |
| 18 | LFX Insights, Agentic AI Foundation collection. https://insights.linuxfoundation.org/collection/agentic-ai-foundation | B | Not cited in current draft; URL returned 404 in the Dec 2026 audit, replace before use | - |
| 19 | MCP ecosystem 2026. https://baeseokjae.github.io/posts/mcp-ecosystem-2026/ | D | Not cited in current draft; article gives inconsistent SDK download baselines, do not use its quantitative claims without corroboration | - |
| 20 | Microsoft Learn: Dynamics 365 ERP MCP server. https://learn.microsoft.com/en-us/dynamics365/fin-ops-core/dev-itpro/copilot/copilot-mcp | B | Blocks 1, 2, 6: products and competition | TODO |
| 21 | Microsoft Learn: Business Central enhanced MCP server. https://learn.microsoft.com/en-us/dynamics365/release-plan/2026wave1/smb/dynamics365-business-central/create-agentic-experiences-enhanced-mcp-server | B | Blocks 2, 6 | TODO |
| 22 | APQC, Measuring Customer Service (2023), sponsored by Esker. https://www.apqc.org/resource-library/resource-listing/measuring-customer-service ; report PDF: https://www.esker.com/sites/default/files/2026-03/Esker_APQC_Measuring%20Customer%20Service_09192023.pdf | C | Blocks 1, 6: verify the specific 14% order-status-time figure against the report before presenting | TODO |
| 23 | Destatis press release PD26/148 (29 Apr 2026), official page: https://www.destatis.de/DE/Presse/Pressemitteilungen/2026/04/PD26_148_624.html ; secondary report: https://der-betrieb.de/meldungen/45-euro-pro-stunde-arbeitskosten-belasten-betriebe/ | A (official data; exact figure still to verify) / C (secondary report) | Block 6: 2025 labour-cost input | TODO |
| 24 | Regulation (EU) 2026/1744 (AI Omnibus), Official Journal text. https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=OJ:L_202601744; see also White & Case summary: https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act | A (law) / C (summary) | Block 6: AI Act dates and amendments | TODO |
| 25 | Cooley, Digital AI Omnibus delays key deadlines. https://cdp.cooley.com/digital-ai-omnibus-delays-key-deadlines-introduces-new-rules/ | C | Block 6: AI Act dates | TODO |
| 26 | DLA Piper, Digital Omnibus on AI: what's changed. https://www.dlapiper.com/en/insights/publications/law-in-tech/2026/digital-omnibus-on-ai | C | Block 6: AI literacy context | TODO |
| 27 | Google Gemini API Additional Terms of Service. https://ai.google.dev/gemini-api/terms | B | Block 6: data-use terms | TODO |
| 28 | Google Cloud, Gemini 3.5 Flash-Lite thinking levels. https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-5-flash-lite | B | Block 2: multi-step tool-use caveat | TODO |

Add every further source the slides use (market figures, pricing, case
studies) with its grade. A number on a slide with no source here should be
removed or sourced.
