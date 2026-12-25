import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
from shared.testing import mock_client, tool_response
from patterns.p06_plan_exec.plan_execute import plan_and_execute

_PLAN = {"steps":["Write tests","Implement","Review"]}
_DONE = {"outcome":"Completed","status":"done"}


def test_planning_runs_first():
    client = mock_client(
        tool_response("create_plan",_PLAN),
        tool_response("execute_step",_DONE),
        tool_response("execute_step",_DONE),
        tool_response("execute_step",_DONE),
    )
    result = plan_and_execute("Add dark mode", client=client)
    assert result["plan"] == _PLAN["steps"]
    assert "create_plan" in str(client.messages.create.call_args_list[0])


def test_executes_all_planned_steps():
    client = mock_client(
        tool_response("create_plan",_PLAN),
        tool_response("execute_step",_DONE),
        tool_response("execute_step",_DONE),
        tool_response("execute_step",_DONE),
    )
    result = plan_and_execute("Add dark mode", client=client)
    assert len(result["execution"]) == 3 and client.messages.create.call_count == 4


def test_partial_when_step_blocked():
    client = mock_client(
        tool_response("create_plan",{"steps":["A","B"]}),
        tool_response("execute_step",_DONE),
        tool_response("execute_step",{"outcome":"Blocked","status":"blocked"}),
    )
    assert plan_and_execute("x", client=client)["overall_status"] == "partial"
