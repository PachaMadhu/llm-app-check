import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any


class MockProviderServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_handler(input_tokens: int = 10, output_tokens: int = 10, delay_ms: int = 0):
    class Handler(BaseHTTPRequestHandler):
        server_version = "BudgetBenchMock/0.1"

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send(self, status: int, payload: dict[str, Any]) -> None:
            encoded = json.dumps(payload).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self) -> None:
            self._send(200, {"status": "ok"}) if self.path == "/health" else self._send(404, {})

        def do_POST(self) -> None:
            if self.path.rstrip("/") != "/v1/chat/completions":
                self._send(404, {"error": "not found"})
                return
            try:
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))) or b"{}")
            except json.JSONDecodeError:
                self._send(400, {"error": "invalid JSON"})
                return
            if delay_ms:
                time.sleep(delay_ms / 1000)
            usage = {"prompt_tokens": input_tokens, "completion_tokens": output_tokens,
                     "total_tokens": input_tokens + output_tokens}
            model = body.get("model", "budgetbench-mock")
            if body.get("stream"):
                chunks = [
                    {"id": "mock", "object": "chat.completion.chunk", "model": model,
                     "choices": [{"index": 0, "delta": {"content": "mock"}, "finish_reason": None}]},
                    {"id": "mock", "object": "chat.completion.chunk", "model": model,
                     "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}], "usage": usage},
                ]
                data = "".join("data: " + json.dumps(c) + "\n\n" for c in chunks)
                encoded = (data + "data: [DONE]\n\n").encode()
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Content-Length", str(len(encoded)))
                self.end_headers()
                self.wfile.write(encoded)
            else:
                self._send(200, {
                    "id": "mock", "object": "chat.completion", "model": model,
                    "choices": [{"index": 0, "message": {"role": "assistant", "content": "mock"},
                                 "finish_reason": "stop"}],
                    "usage": usage,
                })
    return Handler


def serve(host: str = "127.0.0.1", port: int = 9100, input_tokens: int = 10,
          output_tokens: int = 10, delay_ms: int = 0) -> None:
    server = MockProviderServer((host, port), make_handler(input_tokens, output_tokens, delay_ms))
    print(f"Mock provider: http://{host}:{port}/v1", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
