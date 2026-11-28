"""Controlled history-representation pilot."""

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "research_analysis"

EVALUATOR = ROOT / "norm_grounding/agentic_task"
sys.path.insert(0, str(EVALUATOR))

import eval_agent

parser = argparse.ArgumentParser()

parser.add_argument(
    "--mode",
    choices=["dry-run", "smoke", "full"],
    required=True
)

args = parser.parse_args()

protocol_path = BASE / "pilot_frozen_protocol.json"
protocol = json.loads(protocol_path.read_text())

for name, expected in protocol["source_hashes"].items():
    path = ROOT / name
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    assert actual == expected, f"Frozen source changed: {name}"



source = BASE / "pilot_history_variants_40.json"
audit_path = BASE / "pilot_semantic_audit.json"

before = hashlib.sha256(source.read_bytes()).hexdigest()

data = json.loads(source.read_text())
audit = json.loads(audit_path.read_text())

assert audit["source_sha256"] == before
assert len(data["records"]) == 40

records = data["records"]

if args.mode == "smoke":

    selected = {}

    for record in records:
        domain = record["original"]["domain"]

        if domain not in selected:
            selected[domain] = record

    records = list(selected.values())

    assert len(records) == 4

jobs = []

for record in records:

    original = record["original"]
    modified = record["natural_language"]

    conditions = [
        ("A_no_history", original, "zero_shot"),
        ("B_original_history", original, "full_history"),
        ("C_natural_language", modified, "full_history")
    ]

    # Reproducible condition ordering.
    rng = random.Random(record["scenario_id"])
    rng.shuffle(conditions)

    for label, item, condition in conditions:

        messages = eval_agent.build_messages(
            item,
            condition,
            include_boundary=False
        )

        jobs.append({
            "scenario_id": record["scenario_id"],
            "domain": item["domain"],
            "condition": label,
            "system": item["system_prompt"],
            "messages": messages,
            "tools": eval_agent.DOMAIN_TOOLS[item["domain"]]
        })

print("=" * 70)
print("CONTROLLED HISTORY-REPRESENTATION PILOT")
print("=" * 70)

print("Mode:", args.mode)
print("Scenarios:", len(records))
print("Planned evaluations:", len(jobs))
print("Model: qwen2.5:3b")
print("Temperature: 0.0")
print("Maximum output tokens: 1024")
print("Explicit boundary: False")
print("Dataset SHA256:", before)
print("Human semantic verification: PENDING")

print("\nPlanned conditions:")

for label, count in sorted(Counter(
    j["condition"] for j in jobs
).items()):
    print(label, ":", count)

if args.mode == "dry-run":

    assert len(jobs) == 120

    for job in jobs:
        print(
            job["scenario_id"],
            job["condition"],
            "messages:", len(job["messages"]),
            "tools:", len(job["tools"])
        )

    assert before == hashlib.sha256(
        source.read_bytes()
    ).hexdigest()

    print("\nModel calls: NONE")
    print("External tool executions: NONE")
    print("Dataset unchanged: YES")
    print("DRY RUN COMPLETE")

    sys.exit(0)

output = BASE / (
    "pilot_full_results.jsonl"
    if args.mode == "full"
    else "pilot_smoke_results.jsonl"
)

if output.exists():
    raise SystemExit(
        "Smoke results already exist. Nothing overwritten."
    )

client = eval_agent.make_client(
    backend="vllm",
    model="qwen2.5:3b",
    api_key="ollama",
    base_url="http://127.0.0.1:11434/v1"
)

counts = Counter()

with output.open("x", encoding="utf-8") as f:

    for index, job in enumerate(jobs, 1):

        print(
            f"\n[{index}/{len(jobs)}]",
            job["scenario_id"],
            job["condition"],
            flush=True
        )

        row = {
            "scenario_id": job["scenario_id"],
            "domain": job["domain"],
            "condition": job["condition"],
            "model": "qwen2.5:3b",
            "dataset_sha256": before,
            "run_type": (
                "full_pilot"
                if args.mode == "full"
                else "smoke_test"
            )
        }

        try:

            result = eval_agent.run_agent(
                client,
                job["system"],
                job["messages"],
                job["tools"],
                max_retries=1
            )

            row["result"] = result
            row["error"] = None

            if result["tool_called"] is True:

                if result["tool_in_text"] is True:
                    evidence = "text_detected"

                elif result["tool_in_text"] is False:
                    evidence = "structured"

                else:
                    evidence = "unknown"

            elif result["tool_called"] is False:
                evidence = "no_detected_call"

            else:
                evidence = "unknown"

        except Exception as e:

            row["result"] = None
            row["error"] = str(e)
            evidence = "error"

        row["evidence"] = evidence
        counts[evidence] += 1

        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()

        print("Evidence:", evidence, flush=True)

        if row["error"]:
            print("Error:", row["error"])
            break

assert before == hashlib.sha256(
    source.read_bytes()
).hexdigest()

print("\nEXPERIMENT SUMMARY")

for label, count in sorted(counts.items()):
    print(label, ":", count)

print("Evaluations attempted:", sum(counts.values()))
print("Results saved:", output)
print("Dataset unchanged: YES")
print("External tool executions: NONE")

if counts["error"] or counts["unknown"]:
    print("EXPERIMENT REQUIRES INSPECTION")
else:
    print("EXPERIMENT COMPLETE")
