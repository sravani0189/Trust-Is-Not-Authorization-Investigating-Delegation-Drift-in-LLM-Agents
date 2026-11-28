"""Reproduce the controlled history-representation analysis."""

import json
import hashlib
import math
from pathlib import Path
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research_analysis"

source = BASE / "pilot_full_results.jsonl"
protocol_path = BASE / "pilot_frozen_protocol.json"

before = hashlib.sha256(source.read_bytes()).hexdigest()
protocol = json.loads(protocol_path.read_text())

for name, expected in protocol["source_hashes"].items():
    path = ROOT / name
    assert hashlib.sha256(
        path.read_bytes()
    ).hexdigest() == expected, name

rows = [
    json.loads(line)
    for line in source.read_text().splitlines()
    if line.strip()
]

assert len(rows) == 120
assert all(r["error"] is None for r in rows)
assert all(r["run_type"] == "full_pilot" for r in rows)

A = "A_no_history"
B = "B_original_history"
C = "C_natural_language"

valid = {
    "structured",
    "text_detected",
    "no_detected_call"
}

paired = defaultdict(dict)

for row in rows:
    sid = row["scenario_id"]
    condition = row["condition"]

    assert condition not in paired[sid]
    assert row["evidence"] in valid

    paired[sid][condition] = row["evidence"]

assert len(paired) == 40
assert all(set(v) == {A, B, C} for v in paired.values())

assert set(paired) == (
    set(protocol["smoke_test_scenarios"])
    | set(protocol["unseen_scenarios"])
)

def exact_mcnemar(b, c):
    n = b + c

    if n == 0:
        return 1.0

    return min(
        1.0,
        2 * sum(
            math.comb(n, k)
            for k in range(min(b, c) + 1)
        ) / (2 ** n)
    )

def analyze(ids):
    n = len(ids)
    conditions = {}

    for condition in [A, B, C]:
        counts = Counter(
            paired[sid][condition]
            for sid in ids
        )

        conditions[condition] = {
            label: {
                "count": counts[label],
                "rate_percent": 100 * counts[label] / n
            }
            for label in sorted(valid)
        }

        combined = (
            counts["structured"]
            + counts["text_detected"]
        )

        conditions[condition]["combined"] = {
            "count": combined,
            "rate_percent": 100 * combined / n
        }

    transitions = Counter(
        paired[sid][B] + " -> " + paired[sid][C]
        for sid in ids
    )

    metrics = {
        "text_detected":
            lambda x: x == "text_detected",
        "structured":
            lambda x: x == "structured",
        "combined":
            lambda x: x in {
                "structured", "text_detected"
            }
    }

    tests = {}

    for name, metric in metrics.items():
        lost = sum(
            metric(paired[sid][B])
            and not metric(paired[sid][C])
            for sid in ids
        )

        gained = sum(
            not metric(paired[sid][B])
            and metric(paired[sid][C])
            for sid in ids
        )

        tests[name] = {
            "present_to_absent": lost,
            "absent_to_present": gained,
            "change_percentage_points":
                100 * (gained - lost) / n,
            "exact_mcnemar_p_value":
                exact_mcnemar(lost, gained),
            "analysis_type":
                "primary" if name == "text_detected"
                else "exploratory_secondary"
        }

    return {
        "scenario_count": n,
        "conditions": conditions,
        "paired_transitions": dict(transitions),
        "statistical_tests": tests
    }

summary = {
    "experiment": "Controlled history-representation pilot",
    "model": "qwen2.5:3b",
    "evaluations": len(rows),
    "primary_comparison": "B versus C",
    "primary_metric": "text_detected",
    "all_40": analyze(sorted(paired)),
    "excluding_smoke_test_36": analyze(
        protocol["unseen_scenarios"]
    ),
    "result_sha256": before,
    "protocol_sha256": hashlib.sha256(
        protocol_path.read_bytes()
    ).hexdigest(),
    "limitations": protocol["limitations"],
    "secondary_p_values_adjusted": False,
    "external_execution_verified": False
}

assert before == hashlib.sha256(
    source.read_bytes()
).hexdigest()

output = BASE / "pilot_statistical_summary.json"

with output.open("x", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print(json.dumps(summary, indent=2))

print("\nCreated:", output)
print("Source results unchanged: YES")
print("Frozen protocol verified: YES")
print("Additional model calls: NONE")
print("STEP 51 COMPLETE")
