# Contributing

Thanks for helping improve llm-app-check.

## Development setup

Use Python 3.10 or newer:

```bash
python -m venv .venv
python -m pip install -e ".[dev]"
pytest
ruff check .
```

## Pull requests

- Keep changes focused and explain the problem they solve.
- Add or update tests for behavior changes.
- Update documentation when public behavior changes.
- Avoid runtime dependencies without a clear need.
- Never commit API keys, tokens, private prompts, or customer data.

For substantial changes, open an issue first to discuss the approach.
