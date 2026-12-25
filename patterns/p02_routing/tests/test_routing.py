import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
import pytest
from shared.testing import mock_client, tool_response
from patterns.p02_routing.router import route, CATEGORIES


@pytest.mark.parametrize("category", CATEGORIES)
def test_routes_to_correct_handler(category):
    client = mock_client(tool_response("classify",{"category":category,"confidence":"high"}))
    result = route("Test message", client=client)
    assert result["category"] == category
    assert isinstance(result["response"], str)


def test_only_one_llm_call():
    client = mock_client(tool_response("classify",{"category":"shipping","confidence":"high"}))
    route("Where is my package?", client=client)
    assert client.messages.create.call_count == 1


def test_includes_confidence():
    client = mock_client(tool_response("classify",{"category":"billing","confidence":"medium"}))
    assert route("Why charged twice?", client=client)["confidence"] == "medium"
