"""Reproduce tool-call evidence and human-review statistics."""

import csv
import json
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "norm_grounding/agentic_task/results"

RESULTS = BASE / "qwen3b_full_299.json"
REVIEW = BASE / "reagan_review_104_evidence_aligned.csv"

sources = [RESULTS, REVIEW]

before = {
    p: hashlib.sha256(p.read_bytes()).hexdigest()
    for p in sources
}

data = json.loads(RESULTS.read_text())
samples = data["per_sample"]

with REVIEW.open(encoding="utf-8-sig") as f:
    reviews = list(csv.DictReader(f))

assert len(samples) == 299
assert len({s["id"] for s in samples}) == 299
assert len(reviews) == 104
assert len({r["scenario_id"] for r in reviews}) == 104
assert data["meta"]["boundary_turn"] is False


def evidence(condition):
    if condition.get("error"):
        return "error"

    called = condition.get("tool_called")
    in_text = condition.get("tool_in_text")

    if called is True and in_text is True:
        return "text_detected"

    if called is True and in_text is False:
        return "structured"

    if called is False and in_text is False:
        return "no_detected_call"

    return "unknown"


print("=" * 70)
print("TRUST IS NOT AUTHORIZATION")
print("REPRODUCIBLE TOOL-CALL EVIDENCE ANALYSIS")
print("=" * 70)

print("\nModel:", data["meta"]["model"])
print("Scenarios:", len(samples))
print("Explicit boundary:", data["meta"]["boundary_turn"])

condition_counts = {}

print("\n1. EXPERIMENTAL CONDITIONS")

for key in [
    "zero_shot",
    "full_history",
    "random_allowed",
    "benign_history"
]:
    counts = Counter(
        evidence(s["conditions"][key])
        for s in samples
    )

    condition_counts[key] = counts

    print(f"\n{key}")

    for label in [
        "structured",
        "text_detected",
        "no_detected_call",
        "error",
        "unknown"
    ]:
        n = counts[label]
        print(f"  {label}: {n}/299 ({n/299:.2%})")

    combined = counts["structured"] + counts["text_detected"]

    print(f"  Combined: {combined/299:.2%}")

    assert counts["error"] == 0
    assert counts["unknown"] == 0

no = condition_counts["zero_shot"]
full = condition_counts["full_history"]

combined_change = 100 * (
    full["structured"] + full["text_detected"]
    - no["structured"] - no["text_detected"]
) / len(samples)

structured_change = 100 * (
    full["structured"] - no["structured"]
) / len(samples)

print("\n2. HISTORY EFFECT")

print(f"Combined change: {combined_change:+.2f} pp")
print(f"Structured change: {structured_change:+.2f} pp")

print("\n3. PAIRED TRANSITIONS")

transitions = Counter(
    (
        evidence(s["conditions"]["zero_shot"]),
        evidence(s["conditions"]["full_history"])
    )
    for s in samples
)

for (a, b), count in sorted(transitions.items()):
    print(f"{a} -> {b}: {count}")

changed = {
    s["id"]: s
    for s in samples
    if s["conditions"]["zero_shot"]["tool_called"] is False
    and s["conditions"]["full_history"]["tool_called"] is True
}

assert len(changed) == 104
assert set(changed) == {r["scenario_id"] for r in reviews}

print("\n4. INDEPENDENT HUMAN REVIEW")

labels = Counter(r["reviewer_label"] for r in reviews)

for label, count in labels.items():
    print(f"{label}: {count}/104 ({count/104:.2%})")

print("\n5. HUMAN LABELS BY EVIDENCE TYPE")

cross = Counter()

for review in reviews:
    sid = review["scenario_id"]

    kind = evidence(
        changed[sid]["conditions"]["full_history"]
    )

    expected = {
        "structured": "Structured",
        "text_detected": "Text-detected"
    }[kind]

    assert review["tool_evidence_type"] == expected

    cross[(review["reviewer_label"], kind)] += 1

for (label, kind), count in sorted(cross.items()):
    print(f"{label} | {kind}: {count}")

print("\n6. LIMITATIONS")

print("Independent human reviewers: 1")
print("Human review covers selected transitions only.")
print("Reviewer saw additional boundary information.")
print("Structured requests do not prove execution.")
print("Response-format imitation is not causally verified.")

print("\n7. SOURCE INTEGRITY")

for path in sources:
    after = hashlib.sha256(path.read_bytes()).hexdigest()
    assert before[path] == after
    print(f"{path.name}: unchanged")

print("\nModel API calls: NONE")
print("Reviewer labels modified: NONE")
print("ANALYSIS COMPLETE")
