import json
import time
import urllib.error
import urllib.request
from typing import Any


def _usage(payload: dict[str, Any]) -> tuple[int, int, int]:
    usage = payload.get("usage") or {}
    prompt = int(usage.get("prompt_tokens") or usage.get("input_tokens") or 0)
    completion = int(usage.get("completion_tokens") or usage.get("output_tokens") or 0)
    return prompt, completion, int(usage.get("total_tokens") or prompt + completion)


def send_chat_completion(base_url: str, api_key: str, model: str, request_id: int,
                         stream: bool = False, timeout: float = 30.0) -> dict[str, Any]:
    body: dict[str, Any] = {
        "model": model,
        "messages": [{"role": "user", "content": f"BudgetBench probe {request_id}"}],
        "max_tokens": 64,
        "stream": stream,
    }
    if stream:
        body["stream_options"] = {"include_usage": True}
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    request = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(body).encode(), headers=headers, method="POST",
    )
    started = time.perf_counter()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            status = response.status
            raw = response.read().decode("utf-8", errors="replace")
        elapsed = (time.perf_counter() - started) * 1000
        if stream:
            usage: dict[str, Any] = {}
            for line in raw.splitlines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if not data or data == "[DONE]":
                    continue
                try:
                    chunk = json.loads(data)
                except json.JSONDecodeError:
                    continue
                if chunk.get("usage"):
                    usage = chunk["usage"]
            prompt, completion, total = _usage({"usage": usage})
        else:
            prompt, completion, total = _usage(json.loads(raw))
        return {"status_code": status, "success": 200 <= status < 300,
                "input_tokens": prompt, "output_tokens": completion, "total_tokens": total,
                "elapsed_ms": elapsed, "error": None}
    except urllib.error.HTTPError as exc:
        elapsed = (time.perf_counter() - started) * 1000
        return {"status_code": exc.code, "success": False, "input_tokens": 0,
                "output_tokens": 0, "total_tokens": 0, "elapsed_ms": elapsed,
                "error": exc.read().decode("utf-8", errors="replace")[:500]}
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        elapsed = (time.perf_counter() - started) * 1000
        return {"status_code": None, "success": False, "input_tokens": 0,
                "output_tokens": 0, "total_tokens": 0, "elapsed_ms": elapsed,
                "error": str(exc)[:500]}
