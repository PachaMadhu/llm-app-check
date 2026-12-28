import json
import math
import statistics
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from budgetbench.client import send_chat_completion
from budgetbench.models import BenchmarkReport, RequestResult


def _percentile(values: list[float], percentile: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered) - 1, math.ceil(percentile * len(ordered)) - 1))]


def run_benchmark(*, base_url: str, api_key: str = "", model: str = "budgetbench-mock",
                  requests: int = 20, concurrency: int = 5, token_budget: int = 100,
                  expected_tokens_per_success: int = 20, stream: bool = False,
                  timeout: float = 30.0) -> BenchmarkReport:
    if requests < 1 or concurrency < 1:
        raise ValueError("requests and concurrency must be at least 1")
    if token_budget < 1 or expected_tokens_per_success < 1:
        raise ValueError("token budget and expected usage must be positive")
    started = time.perf_counter()

    def execute(index: int) -> RequestResult:
        return RequestResult(
            request_id=index,
            **send_chat_completion(base_url, api_key, model, index, stream, timeout),
        )

    results: list[RequestResult] = []
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [pool.submit(execute, index) for index in range(requests)]
        for future in as_completed(futures):
            results.append(future.result())
    duration = time.perf_counter() - started
    results.sort(key=lambda item: item.request_id)
    successful = [item for item in results if item.success]
    rejected = [item for item in results if item.status_code in (401, 402, 403, 429)]
    failed = [item for item in results if not item.success and item not in rejected]
    observed = sum(item.total_tokens for item in successful)
    overspend = max(0, observed - token_budget)
    latencies = [item.elapsed_ms for item in results]
    return BenchmarkReport(
        target=base_url, model=model, requests_planned=requests, concurrency=concurrency,
        token_budget=token_budget, expected_tokens_per_success=expected_tokens_per_success,
        successful_requests=len(successful), rejected_requests=len(rejected),
        failed_requests=len(failed), observed_tokens=observed, overspend_tokens=overspend,
        overspend_ratio=overspend / token_budget, duration_seconds=duration,
        p50_latency_ms=statistics.median(latencies) if latencies else 0.0,
        p95_latency_ms=_percentile(latencies, 0.95), passed=overspend == 0, results=results,
    )


def write_report(report: BenchmarkReport, output: str | Path) -> None:
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(report.to_dict(), indent=2) + "\n", encoding="utf-8")


def run_sweep(*, base_url: str, api_key: str = "", model: str = "budgetbench-mock",
              requests: int = 40, concurrencies: tuple[int, ...] = (1, 4, 16),
              token_budget: int = 200, expected_tokens_per_success: int = 20,
              stream: bool = False, timeout: float = 30.0) -> list[BenchmarkReport]:
    return [run_benchmark(
        base_url=base_url, api_key=api_key, model=model, requests=requests,
        concurrency=level, token_budget=token_budget,
        expected_tokens_per_success=expected_tokens_per_success,
        stream=stream, timeout=timeout,
    ) for level in concurrencies]
