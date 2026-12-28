# Gateway BudgetBench

Open-source black-box tests for LLM gateway token-budget enforcement under concurrent load.

**Alpha 0.1.0.** This measures usage reported by gateway responses; it is not a provider billing auditor or formal certification.

## Quick start

Python 3.10+.

```bash
python -m pip install -e ".[dev]"
budgetbench mock --port 9100
```

Configure a dedicated non-production gateway test key with an OpenAI-compatible upstream at `http://127.0.0.1:9100/v1`, then configure a token budget.

In another terminal:

```bash
budgetbench run --base-url http://127.0.0.1:4000/v1 --model budgetbench-mock --requests 30 --concurrency 10 --token-budget 100 --expected-tokens-per-success 20 --output reports/run.json
```

Concurrency sweep:

```bash
budgetbench sweep --base-url http://127.0.0.1:4000/v1 --model budgetbench-mock --requests 40 --concurrency 1 4 16 32 --token-budget 200
```

Add `--stream` to test SSE usage reporting.

## What it does
- Concurrent OpenAI-compatible chat requests.
- Streaming and non-streaming usage collection.
- Observed overspend measurement and JSON reports.
- Concurrency sweeps.
- Deterministic local mock provider; no paid API needed for local tests.
- Python standard library at runtime.

## Important limitations
Usage is read from gateway responses. Missing/inaccurate usage can undercount. It does not independently verify provider invoices, configure gateway policies, or prove datastore-failure behavior. A passing run only applies to the tested gateway version, configuration, and workload.

Use a dedicated test key and only load-test systems you own or are authorized to test. Review reports before sharing; never publish secrets or private prompts.

## Development
```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

MIT licensed.
