"""Load fixture-backed suites from JSON files."""

import json
from pathlib import Path
from typing import Any

from .assertions import contains, excludes, matches, max_length, valid_json
from .models import LLMTestCase

SUPPORTED_CHECKS = {"contains", "excludes", "matches", "max_length", "valid_json"}


def load_suite(path: str | Path) -> list[LLMTestCase]:
    """Load cases from a JSON suite definition."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
        raise ValueError("suite must be an object containing a 'cases' array")
    cases = []
    for index, item in enumerate(data["cases"]):
        if not isinstance(item, dict):
            raise ValueError(f"case at index {index} must be an object")
        for required in ("name", "prompt", "response"):
            if not isinstance(item.get(required), str):
                raise ValueError(f"case at index {index} requires string field {required!r}")
        specs = item.get("checks", [])
        if not isinstance(specs, list):
            raise ValueError(f"checks in case {index} must be an array")
        cases.append(
            LLMTestCase(
                item["name"],
                item["prompt"],
                item["response"],
                [_build_check(spec, index) for spec in specs],
                item.get("tags", []),
            )
        )
    return cases


def _build_check(spec: Any, case_index: int):
    if not isinstance(spec, dict) or not isinstance(spec.get("type"), str):
        raise ValueError(f"check in case {case_index} must be an object with a type")
    kind = spec["type"]
    if kind not in SUPPORTED_CHECKS:
        raise ValueError(f"unsupported check type {kind!r} in case {case_index}")
    if kind in {"contains", "excludes", "matches"}:
        value = spec.get("value")
        if not isinstance(value, str):
            raise ValueError(f"{kind} check requires a string value")
        return {"contains": contains, "excludes": excludes, "matches": matches}[kind](value)
    if kind == "max_length":
        value = spec.get("value")
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError("max_length check requires an integer value")
        return max_length(value)
    return valid_json()
