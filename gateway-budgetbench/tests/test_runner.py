import threading

from budgetbench.mock_provider import MockProviderServer, make_handler
from budgetbench.runner import run_benchmark


def _server(handler):
    server = MockProviderServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def test_overspend_detected():
    server = _server(make_handler(10, 10))
    try:
        result = run_benchmark(base_url=f"http://127.0.0.1:{server.server_port}/v1",
                               requests=10, concurrency=5, token_budget=100)
        assert result.observed_tokens == 200
        assert result.overspend_tokens == 100
        assert not result.passed
    finally:
        server.shutdown()
        server.server_close()


def test_budget_not_exceeded():
    server = _server(make_handler(5, 5))
    try:
        result = run_benchmark(base_url=f"http://127.0.0.1:{server.server_port}/v1",
                               requests=5, concurrency=2, token_budget=100)
        assert result.observed_tokens == 50
        assert result.passed
    finally:
        server.shutdown()
        server.server_close()


def test_stream_usage():
    server = _server(make_handler(8, 12))
    try:
        result = run_benchmark(base_url=f"http://127.0.0.1:{server.server_port}/v1",
                               requests=2, concurrency=2, token_budget=100, stream=True)
        assert result.observed_tokens == 40
    finally:
        server.shutdown()
        server.server_close()
