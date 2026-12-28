from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class RequestResult:
    request_id: int
    status_code: int | None
    success: bool
    input_tokens: int
    output_tokens: int
    total_tokens: int
    elapsed_ms: float
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BenchmarkReport:
    target: str
    model: str
    requests_planned: int
    concurrency: int
    token_budget: int
    expected_tokens_per_success: int
    successful_requests: int
    rejected_requests: int
    failed_requests: int
    observed_tokens: int
    overspend_tokens: int
    overspend_ratio: float
    duration_seconds: float
    p50_latency_ms: float
    p95_latency_ms: float
    passed: bool
    results: list[RequestResult]

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0",
            "tool": "gateway-budgetbench",
            "target": self.target,
            "model": self.model,
            "summary": {
                key: value for key, value in {
                    "requests_planned": self.requests_planned,
                    "concurrency": self.concurrency,
                    "token_budget": self.token_budget,
                    "expected_tokens_per_success": self.expected_tokens_per_success,
                    "successful_requests": self.successful_requests,
                    "rejected_requests": self.rejected_requests,
                    "failed_requests": self.failed_requests,
                    "observed_tokens": self.observed_tokens,
                    "overspend_tokens": self.overspend_tokens,
                    "overspend_ratio": round(self.overspend_ratio, 6),
                    "duration_seconds": round(self.duration_seconds, 4),
                    "p50_latency_ms": round(self.p50_latency_ms, 3),
                    "p95_latency_ms": round(self.p95_latency_ms, 3),
                    "passed": self.passed,
                }.items()
            },
            "requests": [item.to_dict() for item in self.results],
        }
