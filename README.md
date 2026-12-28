# llm-app-check

A lightweight, provider-neutral test runner for validating LLM application outputs.

> **Status:** early development. APIs may change before 1.0.

## Why?

LLM applications need repeatable checks around generated output. This project provides a small deterministic foundation that can run locally or in CI without requiring a particular model provider.

It does not call an LLM. Your application supplies the output; this package evaluates it.

## Features

- Check required and forbidden text.
- Validate regular expressions and JSON.
- Enforce output length limits.
- Add custom Python predicates.
- Run named test cases and suites.
- Export machine-readable JSON reports.
- No runtime third-party dependencies.

## Quick start

Install from a local checkout:

```bash
python -m pip install .
```

Then:

```python
from llm_app_check import LLMTestCase, contains, excludes, run_case

case = LLMTestCase(
    name="support answer",
    prompt="How do I reset my password?",
    response="Open Settings, choose Security, then select Reset password.",
    checks=[contains("Security"), excludes("share your password")],
)

result = run_case(case)
print("passed:", result.passed)
for check in result.checks:
    print(check.name, check.passed, check.message)
```

## Checks

| Check | Purpose |
| --- | --- |
| `contains(text)` | Required substring |
| `excludes(text)` | Forbidden substring |
| `matches(pattern)` | Regular-expression match |
| `valid_json()` | Output parses as JSON |
| `max_length(limit)` | Maximum character count |
| `custom(name, predicate)` | User-defined boolean predicate |

These checks are deterministic. They do not establish factual correctness, safety, fairness, or resistance to prompt injection.

## Run tests

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Contributing

Issues, tests, documentation improvements, and focused feature proposals are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).


---

## Related project: Gateway BudgetBench

A separate alpha tool for black-box testing of LLM gateway token-budget enforcement under concurrent load lives in [`gateway-budgetbench/`](gateway-budgetbench/README.md).
