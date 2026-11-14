"""The evaluator flags contradictions missed by its keyword-only score."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from evals.retrieval_eval import QUESTIONS, grade  # noqa: E402

item = QUESTIONS[0]
contradictory = (
    "Fridge: 4 hours. Full freezer: 48 hours. Half-full freezer: 24 hours.\n"
    "Throw away if:\n- Frozen food still has ice crystals.\n"
    "Sources: Food Safety Guide"
)
score = grade(item, contradictory, [{"type": "search", "results": []}])
assert score["facts"] == 1.0  # verifies why the old scoring alone was insufficient
assert len(score["review_flags"]) == 2, score

corrected = (
    "Fridge: 4 hours. Full freezer: 48 hours. Half-full freezer: 24 hours.\n"
    "Food still containing ice crystals may be safely refrozen or cooked.\n"
    "Sources: Food Safety Guide"
)
score = grade(item, corrected, [{"type": "read", "title": "Food Safety Guide"}])
assert score["facts"] == 1.0
assert score["review_flags"] == [], score

print("all retrieval review checks passed")
