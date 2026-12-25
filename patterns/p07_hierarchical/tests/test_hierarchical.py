import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
from shared.testing import mock_client, tool_response
from patterns.p07_hierarchical.hierarchical import hierarchical_research


def test_runs_three_sub_agents():
    client = mock_client(
        tool_response("output",{"result":"Research: fact A"}),
        tool_response("output",{"result":"Analysis: conclusion C"}),
        tool_response("output",{"result":"Critique: solid"}),
    )
    result = hierarchical_research("What drives SaaS churn?", client=client)
    assert client.messages.create.call_count == 3 and result["sub_agents_used"] == 3


def test_context_isolation_research_feeds_analysis():
    client = mock_client(
        tool_response("output",{"result":"Key finding: price sensitivity"}),
        tool_response("output",{"result":"Conclusion"}),
        tool_response("output",{"result":"Critique done"}),
    )
    hierarchical_research("Why churn?", client=client)
    second_call = client.messages.create.call_args_list[1][1]
    assert "price sensitivity" in str(second_call["messages"])


def test_response_shape():
    client = mock_client(
        tool_response("output",{"result":"r"}),
        tool_response("output",{"result":"a"}),
        tool_response("output",{"result":"c"}),
    )
    result = hierarchical_research("q", client=client)
    assert set(result.keys()) == {"question","research","analysis","critique","sub_agents_used"}
