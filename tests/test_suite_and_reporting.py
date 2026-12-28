import json

import pytest

from llm_app_check.reporting import results_to_dict, write_json_report
from llm_app_check.runner import run_suite
from llm_app_check.suite import load_suite


def test_load_suite_and_write_report(tmp_path):
    suite = tmp_path / "suite.json"
    suite.write_text(
        json.dumps(
            {
                "cases": [
                    {
                        "name": "json response",
                        "prompt": "return json",
                        "response": '{"ok": true}',
                        "tags": ["smoke"],
                        "checks": [
                            {"type": "valid_json"},
                            {"type": "contains", "value": "ok"},
                        ],
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    results = run_suite(load_suite(suite))
    assert results[0].passed
    report = tmp_path / "out" / "report.json"
    write_json_report(results, report)
    data = json.loads(report.read_text(encoding="utf-8"))
    assert data["summary"] == {"total": 1, "passed": 1, "failed": 0}


def test_unknown_check_type_is_rejected(tmp_path):
    suite = tmp_path / "suite.json"
    suite.write_text(
        '{"cases":[{"name":"x","prompt":"","response":"","checks":[{"type":"magic"}]}]}'
    )
    with pytest.raises(ValueError, match="unsupported"):
        load_suite(suite)


def test_results_summary():
    from llm_app_check import LLMTestCase, contains

    data = results_to_dict(
        run_suite(
            [
                LLMTestCase("pass", "", "yes", [contains("yes")]),
                LLMTestCase("fail", "", "no", [contains("yes")]),
            ]
        )
    )
    assert data["summary"]["failed"] == 1
