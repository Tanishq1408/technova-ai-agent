"""Streamlit UI test (streamlit.testing AppTest) with the scripted model.

Checks the user-visible flow: a write shows the confirmation box and changes
nothing; Confirm changes the order; Cancel does not. Needs the backend running.
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import agent.gemini_agent as ga
from data.seed_data import seed
from tests.fake_gemini import FakeClient
from tools.mcp_client import call_tool_sync

APP = str(Path(__file__).resolve().parent.parent / "app.py")
WRITE = ("call", [("update_order_status", {"order_id": 5001, "status": "Delivered"})])


def status_5001():
    return call_tool_sync("get_order", {"order_id": 5001})["data"]["status"]


@pytest.fixture
def app(monkeypatch):
    def start(script):
        seed()
        monkeypatch.setenv("GEMINI_API_KEY", "test-key")
        monkeypatch.setenv("GEMINI_MODEL", "scripted-test-model")
        fake = FakeClient(script)
        monkeypatch.setattr(ga.genai, "Client", lambda api_key: fake)
        at = AppTest.from_file(APP, default_timeout=60).run()
        assert not at.exception and not at.error
        return at
    yield start
    seed()


def test_read_question_shows_answer_and_tool_call(app):
    at = app([("call", [("get_customer", {"customer_id": 1025})]),
              ("text", "Customer 1025 is ABC Technologies GmbH.")])
    at.chat_input[0].set_value("Find customer 1025.").run()
    assert "ABC Technologies GmbH" in at.chat_message[-1].markdown[0].value
    assert any("get_customer" in e.label for e in at.expander)


def test_confirm_button_executes_write(app):
    at = app([WRITE, ("text", "Order 5001 is now Delivered.")])
    at.chat_input[0].set_value("Mark order 5001 as Delivered.").run()
    assert "Confirmation required" in at.warning[0].value
    assert at.chat_input[0].disabled
    assert status_5001() == "Pending"

    next(b for b in at.button if "Confirm" in b.label).click().run()
    assert status_5001() == "Delivered"
    assert not at.warning


def test_cancel_button_changes_nothing(app):
    at = app([WRITE])
    at.chat_input[0].set_value("Mark order 5001 as Delivered.").run()
    next(b for b in at.button if "Cancel" in b.label).click().run()
    assert status_5001() == "Pending"
    assert "No changes" in at.chat_message[-1].markdown[0].value
