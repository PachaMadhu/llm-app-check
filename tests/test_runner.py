from llm_app_check import LLMTestCase, contains, custom, excludes, run_case, run_suite


def test_run_case_passes_all_checks():
    case = LLMTestCase("ok", "prompt", "hello world", [contains("hello"), excludes("secret")])
    result = run_case(case)
    assert result.passed
    assert len(result.checks) == 2


def test_run_case_fails_when_one_check_fails():
    assert not run_case(LLMTestCase("bad", "prompt", "hello", [contains("missing")])).passed


def test_predicate_exception_is_reported():
    case = LLMTestCase("exception", "prompt", "text", [custom("broken", lambda _: 1 / 0)])
    result = run_case(case)
    assert not result.passed
    assert "ZeroDivisionError" in result.checks[0].message


def test_empty_check_list_passes():
    assert run_case(LLMTestCase("empty", "prompt", "response")).passed


def test_run_suite_preserves_order():
    cases = [LLMTestCase("first", "", ""), LLMTestCase("second", "", "")]
    assert [result.name for result in run_suite(cases)] == ["first", "second"]
