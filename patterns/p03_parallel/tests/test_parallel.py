import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
import pytest
from unittest.mock import AsyncMock, MagicMock
from patterns.p03_parallel.parallel import analyze_contract_async


def _r(input_data):
    b = MagicMock(); b.type="tool_use"; b.input=input_data
    r = MagicMock(); r.content=[b]; return r


@pytest.mark.asyncio
async def test_runs_three_calls_in_parallel():
    client = MagicMock()
    client.messages.create = AsyncMock(side_effect=[
        _r({"findings":"Payment: net 30"}),
        _r({"findings":"Party A delivers Dec 31"}),
        _r({"findings":"GDPR required"}),
    ])
    result = await analyze_contract_async("Contract text.", client=client)
    assert result["financials"] == "Payment: net 30"
    assert result["legal_obligations"] == "Party A delivers Dec 31"
    assert result["compliance_flags"] == "GDPR required"
    assert client.messages.create.call_count == 3


@pytest.mark.asyncio
async def test_response_shape():
    client = MagicMock()
    client.messages.create = AsyncMock(side_effect=[_r({"findings":"a"}),_r({"findings":"b"}),_r({"findings":"c"})])
    result = await analyze_contract_async("x", client=client)
    assert set(result.keys()) == {"financials","legal_obligations","compliance_flags","parallel_calls","elapsed_ms"}
