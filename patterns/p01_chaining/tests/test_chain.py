import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
from shared.testing import mock_client, tool_response, text_response
from patterns.p01_chaining.chain import run_chain


def test_calls_three_llms_in_sequence():
    client = mock_client(
        tool_response("output_key_points", {"points": ["need CRM","need analytics"]}),
        tool_response("output_offerings", {"offerings": ["CRM Pro","Analytics Suite"]}),
        text_response("We recommend CRM Pro and Analytics Suite."),
    )
    result = run_chain("We discussed CRM and reporting.", client=client)
    assert result["key_points"] == ["need CRM","need analytics"]
    assert client.messages.create.call_count == 3


def test_feeds_output_to_next_step():
    client = mock_client(
        tool_response("output_key_points", {"points": ["real-time dashboards"]}),
        tool_response("output_offerings", {"offerings": ["Analytics Suite"]}),
        text_response("Analytics Suite covers dashboards."),
    )
    run_chain("We need real-time dashboards.", client=client)
    second_call = client.messages.create.call_args_list[1][1]["messages"]
    assert "real-time dashboards" in str(second_call)
