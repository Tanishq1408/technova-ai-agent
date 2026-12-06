# TechNova Enterprise AI Agent

A natural-language assistant for a fictional company (TechNova GmbH). Employees
ask questions or request changes in plain English. A Gemini-powered agent picks
the right tool, calls it through the Model Context Protocol (MCP), and reads or
updates a simulated enterprise system (FastAPI + SQLite).

All business data is fictional. Built as a university project.

## Architecture

```mermaid
flowchart LR
    U[User] --> S[Streamlit chat UI]
    S --> A[Gemini agent<br/>function calling]
    A --> C[MCP client]
    C --> M[MCP server<br/>16 tools]
    M --> F[FastAPI enterprise API]
    F --> D[(SQLite database)]
    R[metadata.json +<br/>keyword retrieval] -.optional tool selection.-> A
```

| Component | Role |
|---|---|
| Streamlit (`app.py`) | Chat UI, tool-call details behind a sidebar toggle, confirm/cancel buttons for writes |
| Gemini agent (`agent/`) | Understands the request, chooses a tool, extracts parameters, writes the answer. It only decides; our code executes. |
| MCP client (`tools/mcp_client.py`) | Discovers the tools and calls them |
| MCP server (`tools/mcp_server.py`) | Exposes 16 enterprise operations as tools with schemas. Holds no data; calls the backend. |
| FastAPI backend (`backend/`) | The simulated enterprise software (REST API, Swagger at `/docs`) |
| SQLite (`data/enterprise.db`) | Customers, orders, products, invoices |
| Metadata (`data/metadata.json`, `retrieval/`) | Describes what the system can do. Keyword search can narrow the tools offered to Gemini (sidebar switch). |

## Safety design

- Write operations (`update_order_status`, `update_order_amount`,
  `update_customer_status`, `update_invoice_payment_status`,
  `update_invoice_customer`, `update_product_price`, and
  `update_product_stock`) are marked `write` in `metadata.json`.
- The agent never executes a write itself. It previews the change, then waits.
  Only the UI's Confirm button calls `confirm_pending()`.
- The code raises an error if a write is attempted without confirmation, so the
  model cannot bypass it.
- Requests for unknown tools are refused, logged, and included in the tool-call
  trace as `purpose = refused`.
- After a confirmed write, the affected record is read again to verify the change.
- Invoices can be marked Paid when currently Unpaid; Paid invoices cannot be
  reverted to Unpaid.
- Statuses, IDs, prices, amounts, and stock inputs are validated by the agent,
  MCP server, or API as appropriate; database constraints also enforce allowed
  statuses, foreign keys, and non-negative stock.
- Tool calls are logged in `logs/tool_calls.log` and `logs/agent.log`.

## Setup

Developed and tested on Windows with Python 3.14.2. `requirements.txt` lists
direct dependencies; `requirements.lock.txt` contains pinned dependencies and
installs `pywin32` on Windows only.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create a `.env` file (see `.env.example`):

```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=your_model_name_here
```

Google AI Studio offers free-tier keys for individual testing, but Google may
use unpaid-service prompts and responses to improve its products, and human
reviewers may process them. Do not send sensitive, confidential, or personal
data on the unpaid tier. Google's Gemini API terms also require Paid Services
when making an API client available to users in the EEA, Switzerland, or UK.
For a shared demo in those regions, use a project with an active billing
account and check the current [Gemini API terms](https://aistudio.google.com/docs/terms).
The model used during development was `gemini-3.5-flash-lite`; model names and
availability change, so check the models your key can access.

## Run

Terminal 1 (backend):

```powershell
python -m data.seed_data
uvicorn backend.api_server:app --reload
```

Terminal 2 (chat UI):

```powershell
streamlit run app.py
```

Open http://localhost:8501. The API documentation is at http://127.0.0.1:8000/docs.

`python -m data.seed_data` resets the data. Run it before starting the backend
and after any demo that changed business data.

## Example requests

| Request | Expected behaviour |
|---|---|
| Find customer 1025. | `get_customer`, returns ABC Technologies GmbH |
| Show all pending orders from German customers. | `search_orders`, orders 5001 and 5003 |
| Which products have less than 10 units in stock? | `search_products`, Server and Webcam |
| Show all unpaid invoices. | `search_unpaid_invoices`, invoices 7001 and 7003 |
| Mark order 5001 as Delivered. | Preview, confirmation required, then update and verification |
| Change order 5002 amount from EUR 800 to EUR 1200. | Preview, confirmation required, then update and verification |
| Change Keyboard price from EUR 75 to EUR 80. | Preview, confirmation required, then update and verification |
| Update Server stock from 5 to 10. | Preview, confirmation required, then update and verification |
| Mark invoice 7001 as Paid. | Preview, confirmation required, then update and verification |
| Reassign invoice 7003 to customer 1028. | Preview, confirmation required, then update and verification |
| Update the customer. | Clarification question, no tool call |
| Mark order 9999 as Delivered. | "Not found" message, no confirmation offered |

## Tests

Start the backend first (see Run), then:

```powershell
python -m pytest tests -v
```

| File | What it checks | Needs |
|---|---|---|
| `tests/test_metadata.py` | Metadata matches live MCP tool names and schemas; registered writes are identified | MCP server |
| `tests/test_mcp_tools.py` | Read tools execute successfully | Backend and seeded DB |
| `tests/test_agent_safety.py` | Confirmation gate, cancel/rejection behavior, one write per turn, refused tools, and post-write verification | Backend and seeded DB |
| `tests/test_app_ui.py` | Tool-call display and UI confirmation/cancel flows | Backend and seeded DB |
| `tests/test_api_consistency.py` and focused write tests | Error formats, filtering, and API updates/validation | TestClient with temporary DBs |

`test_agent_safety.py` and `test_app_ui.py` use a scripted Gemini stand-in;
they test our agent/UI logic, not Gemini's own decisions. They call the seed
routine, which resets the project database before and after the tests.

## Evaluation

`evaluation/test_cases.json` contains 35 cases covering lookups, searches,
writes, clarification, errors, and unsupported requests.

```powershell
python -m evaluation.evaluate --retrieval-only
python -m evaluation.evaluate --delay 5
```

The first command deterministically scores metadata retrieval without Gemini
or a running backend. Latest run: 24/31 correct first tool and 30/31 with the
correct tool in the top three; result: `evaluation/results/retrieval_2026-12-06_1451.md`.
The second command runs the full agent evaluation and needs a Gemini key and a
running backend. It has not been run with a real Gemini model, so no agent
accuracy figures are claimed. Evaluation runs reseed the database.

## Exam Documents

| Block | Draft or evidence |
|---|---|
| 1 Technology and application | `docs/block1_technology_application.md` |
| 2 Maturity and hype | `docs/block2_maturity_hype.md` |
| 3 AI task | `docs/block3_ai_task.md` |
| 4 Method and build | This README and the code |
| 5 Evidence | `evaluation/`, `tests/`, `evaluation/timing_study.md` |
| 6 Business case and law | `docs/block6_business_case.md`, `docs/block6_ai_act_gdpr.md` |
| 7 Delivery and integrity | `docs/delivery_checklist.md`, `docs/contribution_map.md`, `SOURCES.md` |

`docs/coverage_matrix.md` maps exam questions to these documents and identifies
items still needing team input.

## Project structure

```
agent/         gemini_agent.py, confirmation.py, cli.py
tools/         mcp_server.py, mcp_client.py
retrieval/     metadata_search.py
data/          metadata.json, seed_data.py, enterprise.db (generated)
backend/       api_server.py, database.py, models.py, routes/
evaluation/    test_cases.json, evaluate.py, cost_model.py, timing study, results/
tests/         test_metadata.py, test_mcp_tools.py, safety/UI/API tests
docs/          block drafts, coverage matrix, contribution map, checklist
AI_USE_LOG.md  AI tools and generated work
SOURCES.md     sources with reliability grades
app.py         Streamlit UI
```

## Limitations

- Each MCP call starts a fresh server process (about 2 s per call). This is
  simple and robust but slower than a persistent connection.
- Order amounts, order statuses, customer statuses, invoice customer assignments and payment statuses, product prices, and stock levels can be changed.
- Metadata keyword retrieval is simple. With 16 tools, sending all tools to
  Gemini works fine; retrieval matters when the tool count grows.
- Gemini's free tier has rate limits, and model names change over time.
- The agent depends on an internet connection for the Gemini API.
- Products Keyboard and Webcam were added to the seed data beyond the project brief.
- The evaluation cases use the project's own fictional data; they measure
  behavior against this design, not generalization to real enterprise data.

## Licences and attribution

Written for this project; no code was copied from other repositories. AI
coding-tool use is recorded in `AI_USE_LOG.md`; that log and the contribution
map still contain items for the team to complete and verify.
Uses open-source libraries (FastAPI, Uvicorn, MCP Python SDK, Streamlit, httpx,
pydantic, python-dotenv, google-genai) under their own licences.