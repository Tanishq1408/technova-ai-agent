# Block 1 · Technology & application

The brief asks: what is the technology, why is it emerging now (novelty,
growth, coherence, impact, uncertainty), what is the real application, who is
the named user? `[S#]` = row in `SOURCES.md`. Draft for the Block 1 owner to
review and present.

## The technology

**LLM tool-calling agents connected to business systems through the Model
Context Protocol (MCP).** A language model reads a request in plain language,
chooses one of the operations a business system exposes, fills in its
parameters, and our code executes it. MCP is the open standard that describes
those operations (tools) so that any compatible model or client can discover
and call them [S6, S7].

Not the technology: "a chatbot". The model does not answer from its own
knowledge; it only decides which tool to call, and the answer comes from the
system's data.

## Why it is emerging: Rotolo et al. (2015) [S1]

| Attribute | Evidence | Source |
|---|---|---|
| Radical novelty | Before: integrations are fixed menus, forms and hard-coded API calls chosen by a programmer at design time. Now: the model selects the API call at run time from free text, through a protocol that is the same for every system. Same purpose (get data out of the ERP), different basic principle. MCP was introduced in November 2024. | S6, S17 |
| Relatively fast growth | At the Agentic AI Foundation launch in December 2025, the Linux Foundation reported more than 10,000 published MCP servers [S17]. Gartner's 2026 survey found 17 % of organizations had deployed AI agents and more than 60 % expected to within two years [S13]. This indicates ecosystem activity and adoption intent; it is not a measured adoption rate for German distributors. | S17, S13 |
| Coherence | Shared vocabulary (MCP, tools, resources, A2A, "agentic AI"); a dedicated foundation (Agentic AI Foundation under the Linux Foundation, December 2025, founded by Anthropic, Block and OpenAI, supported by Google, Microsoft, AWS); a dedicated Gartner Hype Cycle for Agentic AI (April 2026). | S17, S13 |
| Prominent impact | ERP vendors change how they expose their systems: Microsoft ships MCP servers for Dynamics 365 ERP, Sales, Customer Service and Business Central. Gartner expects agentic AI in 33 % of enterprise software applications by 2028, up from under 1 % in 2024. | S20, S21, S14 |
| Uncertainty and ambiguity | Gartner predicts more than 40 % of agentic AI projects will be cancelled by the end of 2027 (cost, unclear value, weak risk controls) and calls much of the market "agent washing". Agent communication protocols are rated the least mature item on Gartner's 2026 AI hype cycle, with alternatives to MCP still emerging. Security is the top enterprise concern. | S14, S16 |

Conclusion for the slide: all five attributes are met with evidence; the
uncertainty attribute is the strongest, which is also why the business case
has a conditional go (Block 6).

## The real application

**Named user:** an inside-sales clerk ("Innendienst") at a mid-sized German
B2B distributor of IT hardware. Persona for the slides: *Lena, inside sales,
one of ten clerks*. This is a role persona, not a real person. A
15-minute interview with one real inside-sales or customer-service clerk
(any company) would turn it into evidence; record the interview in `docs/`.

**The task Lena actually has:** customers phone or e-mail asking "where is my
order?", "do you have 10 webcams in stock?", "which invoices are still open?".
She answers by clicking through several ERP screens, and may update supported
business records such as order status or amount, product stock or price, customer
status, and invoice payment status or customer assignment. The cost model uses a reported APQC/Esker figure of 14 % for
order-status inquiries [S22]. The cited PDF did not expose that exact measure
in this audit, so verify the figure and denominator before presenting it as a
benchmark.

**What the assistant changes:** Lena types the question once; the assistant
calls the right ERP operation(s) and answers with the data. Every supported
write is previewed and needs her explicit click on Confirm.

**Measurable outcome:** seconds per inquiry and error rate, assistant versus
current screens (see `evaluation/timing_study.md`), converted to hours and
euros in `evaluation/cost_model.py`.

**Why internal first, not a customer chatbot:** an employee checks every
answer before it reaches a customer, writes need a human click, and no
customer identity check is needed. A customer-facing version is a later step
with different risks (see Block 6).

## Honest limits

TechNova and its data are fictional and tiny (4 customers, 5 orders). The
build shows the mechanism works; it does not show it works on a real ERP with
thousands of records, permissions and messy data.
