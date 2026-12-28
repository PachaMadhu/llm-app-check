import pytest

from llm_app_check import contains, custom, excludes, matches, max_length, valid_json


@pytest.mark.parametrize(
    "check,response,expected",
    [
        (contains("hello"), "hello world", True),
        (contains("HELLO", case_sensitive=False), "hello", True),
        (excludes("secret"), "public answer", True),
        (excludes("secret"), "a secret", False),
        (matches(r"\d{3}"), "code 123", True),
        (valid_json(), '{"ok": true}', True),
        (valid_json(), "not json", False),
        (max_length(4), "four", True),
        (max_length(3), "four", False),
    ],
)
def test_builtin_checks(check, response, expected):
    assert check.predicate(response) is expected


def test_max_length_rejects_negative_limit():
    with pytest.raises(ValueError):
        max_length(-1)


def test_custom_check():
    assert custom("starts A", lambda value: value.startswith("A")).predicate("Answer")
    with pytest.raises(ValueError):
        custom(" ", bool)
