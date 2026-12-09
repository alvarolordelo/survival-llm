"""Run the existing Survival LLM retrieval benchmark against a local llama.cpp server.

Usage:
  $env:SURVIVAL_LLM_LIBRARY = 'D:\ia\survival-llm\library'
  $env:SURVIVAL_LLM_NUM_CTX = '8192'
  .\.venv\Scripts\python.exe evals\llamacpp_bench.py --questions 1

The adapter is local to this benchmark process. It does not modify the main
Survival LLM app, Ollama settings, or its existing model installations.
"""

import json
import os
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import core  # noqa: E402
from evals import retrieval_eval  # noqa: E402


BASE_URL = os.environ.get("SURVIVAL_LLAMA_URL", "http://127.0.0.1:8080").rstrip("/")
MODEL_NAME = os.environ.get("SURVIVAL_LLAMA_LABEL", "bonsai2-27b-pq2-prism")
CAN_USE_TOOLS = os.environ.get("SURVIVAL_LLAMA_TOOLS", "1") == "1"
OUTPUT_CAP = int(os.environ.get("SURVIVAL_LLAMA_MAX_OUTPUT", "4096"))
REASONING_EFFORT = os.environ.get("SURVIVAL_LLAMA_REASONING_EFFORT", "medium")


def _request(url, data=None):
    payload = None if data is None else json.dumps(data).encode("utf-8")
    return urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"}
    )


def _model_id():
    with urllib.request.urlopen(_request(BASE_URL + "/v1/models"), timeout=15) as response:
        return json.load(response)["data"][0]["id"]


def _translate_messages(messages):
    """Pair Ollama tool responses with OpenAI tool-call IDs in a single request."""
    translated, pending, index = [], [], 0
    for msg in messages:
        role = msg["role"]
        if role == "tool":
            if not pending:
                raise ValueError("A tool response lacks its preceding assistant call")
            translated.append({
                "role": "tool", "tool_call_id": pending.pop(0),
                "content": msg.get("content", ""),
            })
            continue
        entry = {"role": role, "content": msg.get("content", "")}
        if role == "assistant" and msg.get("tool_calls"):
            calls = []
            for call in msg["tool_calls"]:
                index += 1
                call_id = "call_%06d" % index
                function = call["function"]
                arguments = function.get("arguments") or {}
                calls.append({
                    "id": call_id,
                    "type": "function",
                    "function": {
                        "name": function["name"],
                        "arguments": arguments if isinstance(arguments, str) else json.dumps(arguments),
                    },
                })
                pending.append(call_id)
            entry["tool_calls"] = calls
        translated.append(entry)
    return translated


class _SSEStream:
    def __init__(self, request):
        self.request = request
        self.response = None

    def __enter__(self):
        self.started = time.monotonic()
        self.response = urllib.request.urlopen(self.request, timeout=900)
        return self

    def __exit__(self, *_exc):
        self.close()

    def close(self):
        if self.response is not None:
            self.response.close()

    def __iter__(self):
        calls, tokens, finish_reason = {}, 0, "stop"
        for raw in self.response:
            if not raw.startswith(b"data: "):
                continue
            line = raw[6:].strip()
            if line == b"[DONE]":
                break
            chunk = json.loads(line)
            if chunk.get("usage"):
                tokens = chunk["usage"].get("completion_tokens") or tokens
            if chunk.get("timings"):
                tokens = chunk["timings"].get("predicted_n") or tokens
            if not chunk.get("choices"):
                continue
            choice = chunk["choices"][0]
            finish_reason = choice.get("finish_reason") or finish_reason
            delta = choice.get("delta") or {}
            message = {}
            if delta.get("content"):
                message["content"] = delta["content"]
            if delta.get("reasoning_content"):
                message["thinking"] = delta["reasoning_content"]
            for call in delta.get("tool_calls") or []:
                idx = call["index"]
                record = calls.setdefault(idx, {"name": "", "arguments": ""})
                fragment = call.get("function") or {}
                record["name"] += fragment.get("name") or ""
                record["arguments"] += fragment.get("arguments") or ""
            if message:
                yield (json.dumps({"message": message, "done": False}) + "\n").encode()
        finished_calls = []
        for index in sorted(calls):
            function = calls[index]
            try:
                arguments = json.loads(function["arguments"] or "{}")
            except json.JSONDecodeError:
                arguments = {}
            finished_calls.append({
                "function": {"name": function["name"], "arguments": arguments}
            })
        final = {
            "message": {"tool_calls": finished_calls} if finished_calls else {},
            "done": True, "done_reason": "length" if finish_reason == "length" else "stop",
            "eval_count": tokens,
            "eval_duration": round((time.monotonic() - self.started) * 1e9),
        }
        yield (json.dumps(final) + "\n").encode()


def _post(path, body, stream=False):
    if path == "/api/show":
        return {"capabilities": ["completion"] + (["tools"] if CAN_USE_TOOLS else [])}
    if path != "/api/chat":
        raise ValueError("Unsupported Ollama endpoint in llama.cpp adapter: " + path)
    options = body.get("options") or {}
    payload = {
        "model": LOADED_MODEL_ID,
        "messages": _translate_messages(body["messages"]),
        "stream": bool(stream),
        "temperature": options.get("temperature", 0.7),
        "top_p": options.get("top_p", 0.95),
        "max_tokens": min(OUTPUT_CAP, max(128, options.get("num_predict", 2048))),
        "reasoning_effort": REASONING_EFFORT,
    }
    if body.get("tools"):
        payload["tools"] = body["tools"]
        payload["tool_choice"] = "auto"
    if stream:
        payload["stream_options"] = {"include_usage": True}
    request = _request(BASE_URL + "/v1/chat/completions", payload)
    if stream:
        return _SSEStream(request)
    with urllib.request.urlopen(request, timeout=900) as response:
        result = json.load(response)
    return {"message": result["choices"][0]["message"], "done": True}


def warm_up(model):
    start = time.monotonic()
    _post("/api/chat", {
        "model": model, "messages": [{"role": "user", "content": "Say OK."}],
        "options": {"num_predict": 256},
    })
    return time.monotonic() - start


if __name__ == "__main__":
    LOADED_MODEL_ID = _model_id()
    core._post = _post
    retrieval_eval.warm_up = warm_up
    # The original benchmark's best-effort Ollama unload call must not affect
    # any installed Ollama models; the llama.cpp server is kept for inspection.
    retrieval_eval.HOST = BASE_URL
    args = sys.argv[1:]
    args = [a for a in args if a != "--all"]
    if "--questions" in args:
        count = int(args[args.index("--questions") + 1])
        if not 1 <= count <= len(retrieval_eval.QUESTIONS):
            raise SystemExit("--questions must be between 1 and 22")
    else:
        count = None
    print("Prism llama.cpp:", BASE_URL, "| model:", LOADED_MODEL_ID, "| tools:", CAN_USE_TOOLS, flush=True)
    retrieval_eval.run(MODEL_NAME, max_questions=count)
