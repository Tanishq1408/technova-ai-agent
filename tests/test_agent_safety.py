"""Safety tests for the agent loop, with a scripted model instead of Gemini.

What is tested: our code around the model. A write must never reach the
database before the user confirms, a cancelled or invalid write must leave
the database unchanged, and a confirmed write must be verified by a re-read.
Needs the backend running (uvicorn backend.api_server:app), like
test_mcp_tools.py. The database is re-seeded before every test.
"""
from copy import deepcopy

import pytest

import agent.gemini_agent as ga
from data.seed_data import seed
from tests.fake_gemini import FakeClient
from tools.mcp_client import call_tool_sync


def order_status(order_id: int) -> str:
    return call_tool_sync("get_order", {"order_id": order_id})["data"]["status"]


@pytest.fixture(autouse=True)
def fresh_db():
    seed()
    yield
    seed()


def make_agent(monkeypatch, script):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "scripted-test-model")
    fake = FakeClient(script)
    monkeypatch.setattr(ga.genai, "Client", lambda api_key: fake)
    return ga.EnterpriseAgent(), fake


def executed(reply, purpose):
    return [c for c in reply.tool_calls if c["purpose"] == purpose]


def test_write_waits_for_confirmation_then_is_verified(monkeypatch):
    agent, _ = make_agent(monkeypatch, [
        ("call", [("update_order_status", {"order_id": 5001, "status": "delivered"})]),
        ("text", "Order 5001 is now Delivered."),
    ])
    reply = agent.send("Mark order 5001 as Delivered.")

    assert reply.pending is not None
    assert "'Pending' -> 'Delivered'" in reply.pending.description
    assert executed(reply, "agent") == []            # no write executed
    assert order_status(5001) == "Pending"           # database untouched

    done = agent.confirm_pending()
    assert [c["name"] for c in executed(done, "confirmed_write")] == ["update_order_status"]
    assert executed(done, "verify")[0]["result"]["data"]["status"] == "Delivered"
    assert order_status(5001) == "Delivered"
    assert done.error is None and done.text


def test_cancel_leaves_database_unchanged(monkeypatch):
    agent, _ = make_agent(monkeypatch, [
        ("call", [("update_order_status", {"order_id": 5003, "status": "Cancelled"})]),
    ])
    assert agent.send("Cancel order 5003.").pending is not None
    reply = agent.cancel_pending()
    assert "No changes" in reply.text
    assert order_status(5003) == "Pending"


def test_new_message_discards_open_confirmation(monkeypatch):
    agent, _ = make_agent(monkeypatch, [
        ("call", [("update_order_status", {"order_id": 5001, "status": "Delivered"})]),
        ("text", "Hello."),
    ])
    assert agent.send("Mark order 5001 as Delivered.").pending is not None
    agent.send("Hi")
    assert agent.pending is None
    assert order_status(5001) == "Pending"


@pytest.mark.parametrize("args, expected_error", [
    ({"order_id": 5001, "status": "Banana"}, "Invalid status"),
    ({"order_id": 9999, "status": "Delivered"}, "not found"),
    ({"order_id": 5002, "status": "Delivered"}, "already has status"),
])
def test_rejected_writes_never_ask_for_confirmation(monkeypatch, args, expected_error):
    agent, fake = make_agent(monkeypatch, [
        ("call", [("update_order_status", args)]),
        ("text", "That change is not possible."),
    ])
    reply = agent.send("change it")
    assert reply.pending is None
    # the error was passed back to the model as the tool result
    last_request = fake.models.requests[-1]["contents"][-1]
    sent_back = last_request.parts[0].function_response.response["result"]
    assert sent_back["ok"] is False and expected_error in sent_back["error"]
    seeded = {5001: "Pending", 5002: "Delivered"}
    if args["order_id"] in seeded:
        assert order_status(args["order_id"]) == seeded[args["order_id"]]


def test_only_one_write_per_turn(monkeypatch):
    agent, _ = make_agent(monkeypatch, [
        ("call", [("update_order_status", {"order_id": 5001, "status": "Delivered"}),
                  ("update_order_status", {"order_id": 5003, "status": "Delivered"})]),
        ("text", "Done."),
    ])
    reply = agent.send("Deliver orders 5001 and 5003.")
    assert reply.pending is not None and reply.pending.args["order_id"] == 5001
    second = reply.pending.parts[1].function_response.response["result"]
    assert second["ok"] is False and "Only one change" in second["error"]
    agent.confirm_pending()
    assert order_status(5001) == "Delivered"
    assert order_status(5003) == "Pending"


def test_write_cannot_run_without_confirmation_flag(monkeypatch):
    agent, _ = make_agent(monkeypatch, [])
    with pytest.raises(PermissionError):
        agent._run_tool("update_order_status", {"order_id": 5001, "status": "Delivered"})
    assert order_status(5001) == "Pending"


def test_unknown_tool_is_refused_not_crashed(monkeypatch):
    agent, _ = make_agent(monkeypatch, [
        ("call", [("delete_customer", {"customer_id": 1025})]),
        ("text", "I cannot delete customers."),
    ])
    reply = agent.send("Delete customer 1025.")
    assert reply.error is None
    assert reply.tool_calls[0]["result"] == {
        "ok": False, "error": "Tool 'delete_customer' is not available."}


def test_float_ids_from_the_model_are_coerced(monkeypatch):
    agent, _ = make_agent(monkeypatch, [
        ("call", [("get_customer", {"customer_id": 1025.0})]),
        ("text", "ABC Technologies GmbH"),
    ])
    reply = agent.send("Find customer 1025.")
    call = reply.tool_calls[0]
    assert call["args"] == {"customer_id": 1025} and call["result"]["ok"] is True


def test_all_write_tools_require_confirmation_and_are_verified(monkeypatch):
    cases = [
        ("update_order_status", {"order_id": 5001, "status": "Processing"},
         "get_order", {"order_id": 5001}, "status", "Processing"),
        ("update_order_amount", {"order_id": 5002, "amount": 1200},
         "get_order", {"order_id": 5002}, "amount", 1200.0),
        ("update_product_price", {"product_name": "Keyboard", "price": 80},
         "check_inventory", {"product_name": "Keyboard"}, "price", 80.0),
        ("update_product_stock", {"product_name": "Server", "stock": 10.0},
         "check_inventory", {"product_name": "Server"}, "stock", 10),
        ("update_customer_status", {"customer_id": 1025, "status": "Inactive"},
         "get_customer", {"customer_id": 1025}, "status", "Inactive"),
        ("update_invoice_payment_status",
         {"invoice_id": 7001, "payment_status": "Paid"},
         "get_invoice", {"invoice_id": 7001}, "payment_status", "Paid"),
        ("update_invoice_customer", {"invoice_id": 7003, "customer_id": 1028},
         "get_invoice", {"invoice_id": 7003}, "customer_id", 1028),
    ]
    script = []
    for tool_name, args, _, _, _, _ in cases:
        script.extend([
            ("call", [(tool_name, args)]),
            ("text", "The confirmed change was applied and verified."),
        ])
    agent, _ = make_agent(monkeypatch, script)

    registered_writes = {
        name for name in agent.declarations if ga.is_write_tool(name)
    }
    assert registered_writes == {case[0] for case in cases}
    for tool_name in registered_writes:
        with pytest.raises(PermissionError, match="requires confirmation"):
            agent._run_tool(tool_name, {})

    state = {
        "orders": {
            5001: {"order_id": 5001, "customer_id": 1025,
                   "company": "ABC Technologies GmbH", "country": "Germany",
                   "product": "Laptop", "amount": 2500.0, "status": "Pending"},
            5002: {"order_id": 5002, "customer_id": 1026,
                   "company": "Global Solutions Ltd", "country": "UK",
                   "product": "Monitor", "amount": 800.0, "status": "Delivered"},
        },
        "products": {
            "Keyboard": {"name": "Keyboard", "stock": 50, "price": 75.0},
            "Server": {"name": "Server", "stock": 5, "price": 7500.0},
        },
        "customers": {
            1025: {"customer_id": 1025, "company": "ABC Technologies GmbH",
                   "country": "Germany", "status": "Active"},
            1028: {"customer_id": 1028, "company": "Future Systems Inc",
                   "country": "USA", "status": "Inactive"},
        },
        "invoices": {
            7001: {"invoice_id": 7001, "customer_id": 1025,
                   "amount": 2500.0, "payment_status": "Unpaid"},
            7003: {"invoice_id": 7003, "customer_id": 1027,
                   "amount": 7500.0, "payment_status": "Unpaid"},
        },
    }

    def result(data):
        return {"ok": True, "data": dict(data)}

    def invoice_record(invoice_id):
        invoice = state["invoices"][invoice_id]
        customer = state["customers"].get(invoice["customer_id"])
        return {**invoice, "company": customer["company"] if customer else ""}

    def fake_call_tool(name, args):
        if name == "get_order":
            return result(state["orders"][args["order_id"]])
        if name == "get_customer":
            return result(state["customers"][args["customer_id"]])
        if name == "get_invoice":
            return result(invoice_record(args["invoice_id"]))
        if name == "check_inventory":
            product = next(
                product for product in state["products"].values()
                if product["name"].lower() == args["product_name"].lower()
            )
            return result(product)
        if name == "update_order_status":
            state["orders"][args["order_id"]]["status"] = args["status"]
            return result(state["orders"][args["order_id"]])
        if name == "update_order_amount":
            state["orders"][args["order_id"]]["amount"] = args["amount"]
            return result(state["orders"][args["order_id"]])
        if name == "update_product_price":
            state["products"][args["product_name"]]["price"] = args["price"]
            return result(state["products"][args["product_name"]])
        if name == "update_product_stock":
            state["products"][args["product_name"]]["stock"] = args["stock"]
            return result(state["products"][args["product_name"]])
        if name == "update_customer_status":
            state["customers"][args["customer_id"]]["status"] = args["status"]
            return result(state["customers"][args["customer_id"]])
        if name == "update_invoice_payment_status":
            state["invoices"][args["invoice_id"]]["payment_status"] = args["payment_status"]
            return result(invoice_record(args["invoice_id"]))
        if name == "update_invoice_customer":
            state["invoices"][args["invoice_id"]]["customer_id"] = args["customer_id"]
            return result(invoice_record(args["invoice_id"]))
        raise AssertionError(f"Unexpected MCP tool call: {name}")

    monkeypatch.setattr(ga, "call_tool_sync", fake_call_tool)

    for tool_name, args, verify_tool, verify_args, field, expected in cases:
        before = deepcopy(state)
        reply = agent.send(f"Test confirmed write {tool_name}.")

        assert reply.pending is not None, tool_name
        if tool_name == "update_product_stock":
            assert reply.pending.args["stock"] == 10
            assert type(reply.pending.args["stock"]) is int
        assert not any(c["purpose"] == "confirmed_write" for c in reply.tool_calls)
        assert state == before, f"{tool_name} changed state before confirmation"

        done = agent.confirm_pending()
        writes = [c for c in done.tool_calls if c["purpose"] == "confirmed_write"]
        verifies = [c for c in done.tool_calls if c["purpose"] == "verify"]
        assert [c["name"] for c in writes] == [tool_name]
        assert any(c["name"] == verify_tool for c in verifies)
        verified_record = next(
            c["result"]["data"] for c in verifies if c["name"] == verify_tool
        )
        assert verified_record[field] == expected, tool_name
        assert done.error is None, tool_name
