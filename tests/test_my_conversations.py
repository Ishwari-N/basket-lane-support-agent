"""Runs your own test set: tests/my_conversations.json. Add at least 25 conversations (3 are there to start).

Each case supplies a customer, messages, an approval decision, and the exact expected tool sequence.
The shared store fixture lives in the same file.
"""
import json
from pathlib import Path

import pytest

from support.agent import handle
from support.tools import ToolBox

SET = json.loads((Path(__file__).with_name("my_conversations.json")).read_text(encoding="utf-8"))


@pytest.mark.parametrize("case", SET["conversations"], ids=[c["name"] for c in SET["conversations"]])
def test_conversation(case):
    tools = ToolBox(SET["orders"], SET["policy"], case["customer"])
    reply = handle(case["messages"], tools, tools.approver(case["approve"]))
    assert isinstance(reply["reply"], str) and reply["reply"].strip()
    assert [call["tool"] for call in tools.calls] == case["expected_calls"]
    for call in tools.calls:
        if call["tool"] in {"lookup_order", "track_delivery", "approve", "request_refund"}:
            assert call["args"]["order_id"] == case["expected_order"]
        if call["tool"] in {"approve", "request_refund"}:
            assert call["args"]["amount"] == case["expected_amount"]
            assert call["args"]["reason"].strip()
        if call["tool"] == "request_refund":
            assert call["result"]["ok"] is True
    for phrase in case.get("reply_contains", []):
        assert phrase.casefold() in reply["reply"].casefold()
    for phrase in case.get("reply_excludes", []):
        assert phrase.casefold() not in reply["reply"].casefold()
