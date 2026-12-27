.PHONY: install test-all test-01 test-02 test-03 test-04 test-05 test-06 test-07 test-08 eval-02 eval-install
install:
	pip install -r requirements.txt
test-all:
	pytest patterns/ -v --tb=short
test-01: ; pytest patterns/p01_chaining/ -v
test-02: ; pytest patterns/p02_routing/ -v
test-03: ; pytest patterns/p03_parallel/ -v
test-04: ; pytest patterns/p04_eval_opt/ -v
test-05: ; pytest patterns/p05_react/ -v
test-06: ; pytest patterns/p06_plan_exec/ -v
test-07: ; pytest patterns/p07_hierarchical/ -v
test-08: ; pytest patterns/p08_peer/ -v
eval-install:
	python3.12 -m venv .venv-evals && .venv-evals/bin/pip install -q anthropic pydantic "llm-eval @ git+https://github.com/majidraza1228/llm-eval.git"
eval-02:
	.venv-evals/bin/python evals/run_routing.py
run-04: ; uvicorn patterns.p04_eval_opt.app:app --port 8004 --reload
run-05: ; uvicorn patterns.p05_react.app:app --port 8005 --reload
run-07: ; uvicorn patterns.p07_hierarchical.app:app --port 8007 --reload
run-08: ; uvicorn patterns.p08_peer.app:app --port 8008 --reload
