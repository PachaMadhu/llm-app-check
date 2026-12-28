"""Command-line interface for fixture-backed test suites."""

import argparse
import sys

from .reporting import write_json_report
from .runner import run_suite
from .suite import load_suite


def main() -> None:
    parser = argparse.ArgumentParser(prog="llm-app-check")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="run a JSON fixture suite")
    run_parser.add_argument("suite", help="path to suite JSON")
    run_parser.add_argument("--report", help="optional JSON report destination")
    args = parser.parse_args()
    try:
        results = run_suite(load_suite(args.suite))
        for result in results:
            print(f"{'PASS' if result.passed else 'FAIL'} {result.name}")
            for check in result.checks:
                print(f"  {'✓' if check.passed else '✗'} {check.name}: {check.message}")
        if args.report:
            write_json_report(results, args.report)
            print(f"Report written to {args.report}")
        failed = sum(not result.passed for result in results)
        print(f"\n{len(results) - failed}/{len(results)} cases passed")
        if failed:
            raise SystemExit(1)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


if __name__ == "__main__":
    main()
