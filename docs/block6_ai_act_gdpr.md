# Block 6 · AI Act tier, provider or deployer, data protection

Status of the law as of December 2026: the AI Act (Regulation (EU) 2024/1689)
[S10] as amended by the AI Omnibus (Regulation (EU) 2026/1744), in force since
27 July 2026 [S24, S25]. Not legal advice; the Block 6 owner should check the
article texts before presenting.

## 1 · Is it an AI system?

Yes. It infers from input (a user request) how to generate outputs
(tool choices and answers) with a machine-learning model (Art. 3(1)).

## 2 · Risk tier

| Check | Result |
|---|---|
| Prohibited practice (Art. 5) | No |
| High-risk via a regulated product (Art. 6(1), Annex I) | No, not a safety component of a product |
| High-risk via a listed area (Art. 6(2), Annex III: biometrics, critical infrastructure, education, employment, essential services incl. credit scoring of natural persons, law enforcement, migration, justice, elections) | No. Looking up and updating B2B orders, stock and invoices is not in these areas |
| Transparency duties (Art. 50) | Art. 50(1): people must be informed they interact with an AI system unless that is obvious from the context. For internal staff using a tool labelled "AI assistant" it is obvious; we still label it in the UI |
| Result | **Minimal / limited risk.** No high-risk obligations. The postponed high-risk dates (2 December 2027 for Annex III) do not apply to us [S24] |

**When the tier would change (state this in Q&A):** if the assistant were
used to assess or monitor the clerks' performance (employment, Annex III), or
to decide whether a private customer gets credit (creditworthiness of natural
persons). The design must not drift into these uses.

## 3 · Provider or deployer

| Actor | Role | Main duties |
|---|---|---|
| Google | Provider of the general-purpose AI model (Gemini) | GPAI model obligations (Art. 53), applying since August 2025 [S24] |
| Whoever builds the assistant and puts it into service under its own name | **Provider of the AI system** (Art. 3(3)) | Art. 50 transparency by design; Art. 4 AI literacy |
| The distributor that uses it | **Deployer** (Art. 3(4)) | Art. 4 AI literacy; use as intended |

If the distributor builds it in-house, it is both provider and deployer. If an
integration partner sells it, the partner is provider and the distributor
deployer. Our team, as builders, would be the provider.

**Art. 4 AI literacy after the Omnibus:** providers and deployers must take
measures to *support* sufficient AI literacy of staff using the system; they
no longer have to guarantee a specific level for each person [S26]. Practical
measure: a short training on what the assistant can and cannot do and why
Confirm matters.

## 4 · Data protection (GDPR), the bigger practical issue

- ERP data includes contact persons at customer companies, i.e. personal data.
- **The Gemini free tier is not usable for real data.** Google's terms say
  that on unpaid services it uses submitted content and responses to improve
  its products, and human reviewers may read them; on paid services (billing
  account) Google does not use prompts or responses to improve its products
  [S27]. Production therefore needs a paid tier, a data-processing agreement
  (Art. 28 GDPR) and a decision on data location.
- Minimise data sent to the model: tool results should contain only the
  fields the answer needs.
- Our prototype uses only fictional data, so none of this blocks the demo.

## 5 · Answer for the slide (one line)

Minimal-risk AI system under the AI Act (no Annex III use), Art. 50
transparency and Art. 4 AI-literacy measures; we are provider of the system,
Google of the model; the real constraint is GDPR: paid API tier with a
processing agreement before any real data.
