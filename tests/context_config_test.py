"""The benchmark can use 8K without changing the app's default context."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import core  # noqa: E402

previous = os.environ.get("SURVIVAL_LLM_NUM_CTX")
try:
    os.environ.pop("SURVIVAL_LLM_NUM_CTX", None)
    assert core.context_tokens() == 32768
    os.environ["SURVIVAL_LLM_NUM_CTX"] = "8192"
    assert core.context_tokens() == 8192
    for invalid in ("", "zero", "512", "999999"):
        os.environ["SURVIVAL_LLM_NUM_CTX"] = invalid
        try:
            core.context_tokens()
        except ValueError:
            pass
        else:
            raise AssertionError(f"Invalid context accepted: {invalid!r}")
finally:
    if previous is None:
        os.environ.pop("SURVIVAL_LLM_NUM_CTX", None)
    else:
        os.environ["SURVIVAL_LLM_NUM_CTX"] = previous

print("all context config checks passed")
