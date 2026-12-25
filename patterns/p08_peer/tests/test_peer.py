import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
from shared.testing import mock_client, tool_response
from patterns.p08_peer.peer import debate, AGENTS


def _op(text): return tool_response("state_opinion",{"opinion":text})
def _syn(): return tool_response("synthesize",{"recommendation":"Go with caution","key_risks":["regulatory"]})
def _client(rounds=1): return mock_client(*[_op(f"op-{i}") for i in range(rounds*len(AGENTS))], _syn())


def test_one_round_calls_all_agents_plus_synthesis():
    client = _client(rounds=1)
    result = debate("Expand to Europe?", rounds=1, client=client)
    assert client.messages.create.call_count == len(AGENTS)+1
    assert result["total_llm_calls"] == len(AGENTS)+1


def test_two_rounds_builds_debate_log():
    client = _client(rounds=2)
    result = debate("Expand?", rounds=2, client=client)
    assert len(result["debate"]) == 2


def test_response_shape():
    client = _client(rounds=1)
    result = debate("q", rounds=1, client=client)
    assert set(result.keys()) == {"question","rounds","debate","recommendation","key_risks","total_llm_calls"}


def test_peer_context_in_round_2():
    client = _client(rounds=2)
    debate("Market expansion?", rounds=2, client=client)
    round2_call = client.messages.create.call_args_list[len(AGENTS)][1]
    assert "op-" in str(round2_call["messages"]).lower()
