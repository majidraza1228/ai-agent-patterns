import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
from unittest.mock import MagicMock
from patterns.p05_react.react import investigate


def _tb(name, args, tid="toolu_01"):
    b=MagicMock(); b.type="tool_use"; b.name=name; b.id=tid; b.input=args; return b

def _end(text):
    b=MagicMock(); b.type="text"; b.text=text
    r=MagicMock(); r.content=[b]; r.stop_reason="end_turn"; return r

def _tool_r(*blocks):
    r=MagicMock(); r.content=list(blocks); r.stop_reason="tool_use"; return r


def test_single_tool_call_then_diagnosis():
    client = MagicMock()
    client.messages.create.side_effect = [
        _tool_r(_tb("get_logs", {"service":"api"})),
        _end("Root cause: DB overload."),
    ]
    result = investigate("API is slow", client=client)
    assert len(result["steps"]) == 1
    assert "timeout" in result["steps"][0]["observation"]
    assert result["escalated"] is False


def test_escalates_when_max_steps_hit():
    client = MagicMock()
    client.messages.create.return_value = _tool_r(_tb("check_metrics",{"service":"api"}))
    result = investigate("mystery", max_steps=2, client=client)
    assert result["escalated"] is True and len(result["steps"]) == 2


def test_response_shape():
    client = MagicMock()
    client.messages.create.return_value = _end("All clear.")
    result = investigate("alert", client=client)
    assert {"steps","diagnosis","escalated"} == set(result.keys())
