import argparse
import json
import os
import sys

from budgetbench.mock_provider import serve
from budgetbench.runner import run_benchmark, run_sweep, write_report


def _target(parser):
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--api-key", default=os.getenv("BUDGETBENCH_API_KEY", ""))
    parser.add_argument("--model", default="budgetbench-mock")


def _print(report):
    print(json.dumps(report.to_dict()["summary"], indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="budgetbench")
    sub = parser.add_subparsers(dest="command", required=True)
    mock = sub.add_parser("mock")
    mock.add_argument("--host", default="127.0.0.1")
    mock.add_argument("--port", type=int, default=9100)
    mock.add_argument("--input-tokens", type=int, default=10)
    mock.add_argument("--output-tokens", type=int, default=10)
    mock.add_argument("--delay-ms", type=int, default=0)
    run = sub.add_parser("run")
    _target(run)
    run.add_argument("--requests", type=int, default=20)
    run.add_argument("--concurrency", type=int, default=5)
    run.add_argument("--token-budget", type=int, required=True)
    run.add_argument("--expected-tokens-per-success", type=int, default=20)
    run.add_argument("--stream", action="store_true")
    run.add_argument("--timeout", type=float, default=30)
    run.add_argument("--output", default="reports/report.json")
    sweep = sub.add_parser("sweep")
    _target(sweep)
    sweep.add_argument("--requests", type=int, default=40)
    sweep.add_argument("--concurrency", type=int, nargs="+", default=[1, 4, 16])
    sweep.add_argument("--token-budget", type=int, required=True)
    sweep.add_argument("--expected-tokens-per-success", type=int, default=20)
    sweep.add_argument("--stream", action="store_true")
    sweep.add_argument("--timeout", type=float, default=30)
    sweep.add_argument("--output-dir", default="reports")
    args = parser.parse_args(argv)
    if args.command == "mock":
        serve(args.host, args.port, args.input_tokens, args.output_tokens, args.delay_ms)
        return 0
    if args.command == "run":
        report = run_benchmark(
            base_url=args.base_url, api_key=args.api_key, model=args.model,
            requests=args.requests, concurrency=args.concurrency, token_budget=args.token_budget,
            expected_tokens_per_success=args.expected_tokens_per_success,
            stream=args.stream, timeout=args.timeout,
        )
        write_report(report, args.output)
        _print(report)
        return 0 if report.passed else 2
    reports = run_sweep(
        base_url=args.base_url, api_key=args.api_key, model=args.model, requests=args.requests,
        concurrencies=tuple(args.concurrency), token_budget=args.token_budget,
        expected_tokens_per_success=args.expected_tokens_per_success,
        stream=args.stream, timeout=args.timeout,
    )
    passed = True
    for report in reports:
        write_report(report, f"{args.output_dir}/concurrency-{report.concurrency}.json")
        _print(report)
        passed = passed and report.passed
    return 0 if passed else 2


if __name__ == "__main__":
    sys.exit(main())
