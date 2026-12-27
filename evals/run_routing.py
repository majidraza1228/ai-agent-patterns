"""
Eval runner for p02 Routing.

Usage:
    python evals/run_routing.py              # run all 20 cases
    python evals/run_routing.py --dry-run    # validate cases only, no API calls

Requires ANTHROPIC_API_KEY in the environment.
Results are appended to .evals/routing_runs.jsonl after every run.
Exits non-zero if pass rate < THRESHOLD.
"""
import sys
import os
import argparse
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from llm_eval import EvalResult, EvalScore, EvalSuiteResult
from llm_eval.scorers import ExactMatchScorer
from patterns.p02_routing.router import route
from evals.suite_routing import cases, suite_id

THRESHOLD = 0.80
LOG_PATH = Path(".evals/routing_runs.jsonl")


def run() -> int:
    scorer = ExactMatchScorer()
    results: list[EvalResult] = []

    print(f"Suite: {suite_id}  ({len(cases)} cases)\n")

    for case in cases:
        output = route(case.input)
        actual = output["category"]
        scored = scorer.score(case, actual)
        results.append(scored)

        mark = "✓" if scored.score == EvalScore.PASS else "✗"
        note = f"  (got {actual!r}, expected {case.expected!r})" if scored.score == EvalScore.FAIL else ""
        print(f"  {mark}  {case.id:<4}  {case.input[:55]:<55}{note}")

    suite = EvalSuiteResult(suite_id=suite_id, model="claude-sonnet-4-6", results=results)
    passed = sum(1 for r in results if r.score == EvalScore.PASS)

    print(f"\nPass rate: {passed}/{suite.total} ({suite.pass_rate:.0%})")
    print(f"Run ID:    {suite.run_id}")

    LOG_PATH.parent.mkdir(exist_ok=True)
    with LOG_PATH.open("a") as f:
        f.write(suite.model_dump_json() + "\n")
    print(f"Logged:    {LOG_PATH}")

    if suite.pass_rate < THRESHOLD:
        print(f"\nFAIL  pass rate {suite.pass_rate:.0%} is below threshold {THRESHOLD:.0%}")
        return 1

    print(f"\nPASS  pass rate {suite.pass_rate:.0%} >= threshold {THRESHOLD:.0%}")
    return 0


def dry_run() -> int:
    print(f"Dry run — validating {len(cases)} cases (no API calls)\n")
    for case in cases:
        print(f"  {case.id:<4}  expected={case.expected:<12}  input={case.input[:60]!r}")
    print(f"\n{len(cases)} cases look valid.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Print cases without calling the API")
    args = parser.parse_args()
    sys.exit(dry_run() if args.dry_run else run())
