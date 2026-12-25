import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),"../../.."))
import pytest
from shared.testing import mock_client, tool_response
from patterns.p04_eval_opt.refine import refine

_DRAFT = {"title":"T","description":"D","acceptance_criteria":["AC1"]}
_PASS  = {"clarity":4,"actionability":4,"testability":4,"reasoning":"good"}
_FAIL  = {"clarity":2,"actionability":2,"testability":2,"reasoning":"vague"}


def test_single_pass_returns_iterations_1():
    client = mock_client(tool_response("output_task",_DRAFT), tool_response("output_scores",_PASS))
    r = refine("Add dark mode", client=client)
    assert r["iterations"] == 1 and r["passed"] is True and client.messages.create.call_count == 2


def test_failed_eval_triggers_retry():
    client = mock_client(
        tool_response("output_task",_DRAFT), tool_response("output_scores",_FAIL),
        tool_response("output_task",_DRAFT), tool_response("output_scores",_PASS))
    r = refine("vague task", max_iterations=3, client=client)
    assert r["iterations"] == 2 and r["passed"] is True


def test_tollbooth_cap_returns_passed_false():
    client = mock_client(
        tool_response("output_task",_DRAFT), tool_response("output_scores",_FAIL),
        tool_response("output_task",_DRAFT), tool_response("output_scores",_FAIL))
    r = refine("bad task", max_iterations=2, client=client)
    assert r["iterations"] == 2 and r["passed"] is False


def test_response_shape():
    client = mock_client(tool_response("output_task",_DRAFT), tool_response("output_scores",_PASS))
    r = refine("x", client=client)
    assert set(r.keys()) == {"title","description","acceptance_criteria","scores","iterations","passed"}
    assert set(r["scores"].keys()) == {"clarity","actionability","testability"}


def test_validation_max_iterations_range():
    from fastapi.testclient import TestClient
    from patterns.p04_eval_opt.app import app
    tc = TestClient(app)
    assert tc.post("/refine", json={"raw_description":"x","max_iterations":0}).status_code == 422
    assert tc.post("/refine", json={"raw_description":"x","max_iterations":6}).status_code == 422

def test_validation_missing_description():
    from fastapi.testclient import TestClient
    from patterns.p04_eval_opt.app import app
    tc = TestClient(app)
    assert tc.post("/refine", json={}).status_code == 422
