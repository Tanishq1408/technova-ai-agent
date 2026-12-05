"""A scripted stand-in for the Gemini client, used only in tests.

It lets us test OUR code (confirmation gate, preview, verification, error
handling) deterministically and without an API key. It does not test Gemini's
own tool selection; that is what evaluation/evaluate.py is for.

Each scripted step is either
  ("call", [(tool_name, args), ...])  -> model requests these tool calls
  ("text", "some answer")             -> model answers in text
"""
from google.genai import types


def _response(step) -> types.GenerateContentResponse:
    kind, payload = step
    if kind == "call":
        parts = [types.Part(function_call=types.FunctionCall(name=n, args=a))
                 for n, a in payload]
    else:
        parts = [types.Part.from_text(text=payload)]
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(role="model", parts=parts))])


class _Models:
    def __init__(self, script):
        self.script = list(script)
        self.requests = []          # what the agent sent, for inspection

    def generate_content(self, model, contents, config):
        self.requests.append({"contents": list(contents), "config": config})
        if not self.script:
            raise AssertionError("Fake Gemini ran out of scripted steps")
        return _response(self.script.pop(0))


class FakeClient:
    def __init__(self, script):
        self.models = _Models(script)
