"""Typed data models used by the test runner."""
from collections.abc import Callable
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Check:
    """A named predicate applied to a model response."""
    name: str
    predicate: Callable[[str], bool]
    description: str = ""


@dataclass
class LLMTestCase:
    """One prompt/response pair and the checks expected to pass."""
    name: str
    prompt: str
    response: str
    checks: list[Check] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)


@dataclass
class CheckResult:
    name: str
    passed: bool
    message: str


@dataclass
class TestResult:
    name: str
    passed: bool
    checks: list[CheckResult] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
