"""Built-in deterministic output checks."""

import json
import re
from collections.abc import Callable

from .models import Check


def contains(text: str, *, case_sensitive: bool = True) -> Check:
    """Require a substring in the response."""

    def predicate(response: str) -> bool:
        return text in response if case_sensitive else text.casefold() in response.casefold()

    return Check("contains", predicate, f"must contain {text!r}")


def excludes(text: str, *, case_sensitive: bool = True) -> Check:
    """Require that a substring is absent from the response."""

    def predicate(response: str) -> bool:
        if case_sensitive:
            return text not in response
        return text.casefold() not in response.casefold()

    return Check("excludes", predicate, f"must not contain {text!r}")


def matches(pattern: str, *, flags: int = 0) -> Check:
    """Require a regular-expression match."""
    compiled = re.compile(pattern, flags)
    return Check(
        "matches",
        lambda response: compiled.search(response) is not None,
        f"must match regex {pattern!r}",
    )


def valid_json() -> Check:
    """Require the response to be valid JSON."""

    def predicate(response: str) -> bool:
        try:
            json.loads(response)
            return True
        except (json.JSONDecodeError, TypeError):
            return False

    return Check("valid_json", predicate, "must be valid JSON")


def max_length(limit: int) -> Check:
    """Require response length to be at most limit characters."""
    if limit < 0:
        raise ValueError("limit must be non-negative")
    return Check(
        "max_length",
        lambda response: len(response) <= limit,
        f"must be at most {limit} characters",
    )


def custom(
    name: str, predicate: Callable[[str], bool], description: str = ""
) -> Check:
    """Wrap a user-defined predicate as a check."""
    if not name.strip():
        raise ValueError("custom check name cannot be empty")
    return Check(name, predicate, description or f"custom check: {name}")
