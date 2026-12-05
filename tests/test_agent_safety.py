"""Safety tests for the agent loop, with a scripted model instead of Gemini.

What is tested: our code around the model. A write must never reach the
database before the user confirms, a cancelled or invalid write must leave
the database unchanged, and a confirmed write must be verified by a re-read.
Needs the backend running (uvicorn backend.api_server:app), like
test_mcp_tools.py. The database is re-seeded before every test.
"""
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
