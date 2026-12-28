"""Checks what we send to each AI and how we read replies, using a pretend server. No key, no cost."""
import json

import anthropic
import httpx2
import pytest
from google import genai
from google.genai import types

import ai

GOOD = '{"can_answer": true, "sql": "SELECT 1", "note": "n"}'
BAD_KEY = "API key not valid. Please pass a valid API key."


def pretend(monkeypatch, provider, text=GOOD, stop=None, status=200, message="x", offline=False):
    """Points one AI at a pretend server, and returns the list of requests it receives."""
    sent = []

    def server(request):
        sent.append(json.loads(request.content))
        if offline:
            raise httpx2.ConnectError("offline")
        if status != 200:
            return httpx2.Response(status, json={"type": "error", "error": {"type": "x", "message": message}})
        if provider == "gemini":
            return httpx2.Response(200, json={"id": "i", "model": "m", "status": stop or "completed", "steps": [{"type": "model_output", "content": [{"type": "text", "text": text}]}]})
        return httpx2.Response(200, json={"id": "m", "type": "message", "role": "assistant", "model": "m", "stop_reason": stop or "end_turn", "stop_sequence": None,
                                          "content": [{"type": "text", "text": text}], "usage": {"input_tokens": 1, "output_tokens": 1}})

    transport = httpx2.MockTransport(server)
    if provider == "gemini":
        client = genai.Client(api_key="test", http_options=types.HttpOptions(client_args={"transport": transport}, retry_options=types.HttpRetryOptions(attempts=1)))
        monkeypatch.setattr(genai, "Client", lambda: client)
    else:
        client = anthropic.Anthropic(api_key="test", max_retries=0, http_client=anthropic.DefaultHttpxClient(transport=transport))
        monkeypatch.setattr(anthropic, "Anthropic", lambda: client)
    monkeypatch.setattr(ai, "PROVIDER", provider)
    return sent


@pytest.mark.parametrize("provider", ["gemini", "claude"])
def test_the_switch_sends_the_question_and_dictionary_and_reads_the_query(monkeypatch, provider):
    sent = pretend(monkeypatch, provider)
    assert ai.write_query("What were costs?").sql == "SELECT 1"
    assert sent[0]["model"] == ai.MODELS[provider]
    assert "What were costs?" in json.dumps(sent[0]) and "Data dictionary" in json.dumps(sent[0])


@pytest.mark.parametrize("provider, change, words", [
    ("gemini", {"status": 400, "message": BAD_KEY}, "did not accept your key"),
    ("gemini", {"status": 403}, "did not accept your key"),
    ("gemini", {"status": 429}, "free limit"),
    ("gemini", {"status": 500}, "500"),
    ("gemini", {"offline": True}, "Could not reach"),
    ("gemini", {"stop": "incomplete"}, "no complete answer"),
    ("gemini", {"text": '{"can_ans'}, "garbled"),
    ("claude", {"status": 401}, "Not signed in"),
    ("claude", {"status": 429}, "Too many requests"),
    ("claude", {"status": 500}, "error (500)"),
    ("claude", {"offline": True}, "Could not reach"),
    ("claude", {"stop": "refusal"}, "declined"),
    ("claude", {"stop": "max_tokens"}, "cut short"),
    ("claude", {"text": '{"can_ans'}, "garbled"),
])
def test_problems_become_plain_messages(monkeypatch, provider, change, words):
    pretend(monkeypatch, provider, **change)
    with pytest.raises(ai.AIError) as e:
        ai.write_query("q")
    assert words in str(e.value)


def test_a_missing_gemini_key_says_so(monkeypatch):
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(ai, "PROVIDER", "gemini")
    with pytest.raises(ai.AIError, match="No Gemini key"):
        ai.write_query("q")
