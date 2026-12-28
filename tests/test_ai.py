"""Checks what we send to Claude and how we read replies, using a pretend server. No key, no cost."""
import json

import anthropic
import httpx2
import pytest

from ai import AIError, write_query


def pretend(text='{"can_answer": true, "sql": "SELECT 1", "note": "n"}', stop="end_turn", status=200):
    sent = []

    def server(request):
        sent.append(json.loads(request.content))
        body = {"id": "m", "type": "message", "role": "assistant", "model": "claude-opus-5-6", "stop_reason": stop, "stop_sequence": None,
                "content": [{"type": "text", "text": text}], "usage": {"input_tokens": 1, "output_tokens": 1}}
        return httpx2.Response(status, json=body if status == 200 else {"type": "error", "error": {"type": "x", "message": "x"}})

    http = anthropic.DefaultHttpxClient(transport=httpx2.MockTransport(server))
    return anthropic.Anthropic(api_key="test", max_retries=0, http_client=http), sent


def test_sends_the_question_and_dictionary_and_reads_the_query():
    client, sent = pretend()
    assert write_query("What were costs?", client).sql == "SELECT 1"
    assert "What were costs?" in sent[0]["messages"][0]["content"]
    assert "Data dictionary" in sent[0]["system"]


@pytest.mark.parametrize("change", [{"stop": "refusal"}, {"stop": "max_tokens"}, {"text": '{"can_ans'}, {"status": 401}, {"status": 429}, {"status": 500}])
def test_problems_become_plain_messages(change):
    client, _ = pretend(**change)
    with pytest.raises(AIError):
        write_query("q", client)
