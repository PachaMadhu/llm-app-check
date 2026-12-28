"""Execution engine for individual cases and suites."""

from collections.abc import Iterable

from .models import CheckResult, LLMTestCase, TestResult


def run_case(case: LLMTestCase) -> TestResult:
    """Run all checks; predicate errors become failed checks."""
    results: list[CheckResult] = []
    for check in case.checks:
        try:
            passed = bool(check.predicate(case.response))
            message = "passed" if passed else (check.description or "check failed")
        except Exception as exc:
            passed = False
            message = f"check raised {type(exc).__name__}: {exc}"
        results.append(CheckResult(check.name, passed, message))
    return TestResult(case.name, all(item.passed for item in results), results, list(case.tags))


def run_suite(cases: Iterable[LLMTestCase]) -> list[TestResult]:
    """Run cases in order and return one result per case."""
    return [run_case(case) for case in cases]
