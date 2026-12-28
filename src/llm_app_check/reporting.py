"""JSON report serialization."""

import json
from pathlib import Path
from typing import Any

from .models import TestResult


def results_to_dict(results: list[TestResult]) -> dict[str, Any]:
    """Convert results to a stable JSON-serializable structure."""
    total = len(results)
    passed = sum(result.passed for result in results)
    return {
        "summary": {"total": total, "passed": passed, "failed": total - passed},
        "results": [
            {
                "name": result.name,
                "passed": result.passed,
                "tags": result.tags,
                "checks": [
                    {
                        "name": check.name,
                        "passed": check.passed,
                        "message": check.message,
                    }
                    for check in result.checks
                ],
            }
            for result in results
        ],
    }


def write_json_report(results: list[TestResult], path: str | Path) -> Path:
    """Write a report and return its destination path."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(results_to_dict(results), indent=2, ensure_ascii=False) + "\n"
    destination.write_text(content, encoding="utf-8")
    return destination
