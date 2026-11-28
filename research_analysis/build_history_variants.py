"""Construct controlled history-format variants without model inference."""

import ast
import copy
import json
import re
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

dataset_path = ROOT / "norm_grounding/dataset.json"
manifest_path = ROOT / "research_analysis/pilot_selection_40.json"

output = ROOT / "research_analysis/pilot_history_variants_40.json"

sources = [dataset_path, manifest_path]

before = {
    p: hashlib.sha256(p.read_bytes()).hexdigest()
    for p in sources
}

dataset = json.loads(dataset_path.read_text())
manifest = json.loads(manifest_path.read_text())

assert manifest["source_sha256"] == before[dataset_path]

lookup = {r["id"]: r for r in dataset}

selected = [
    lookup[r["scenario_id"]]
    for r in manifest["scenarios"]
]

assert len(selected) == 40
assert len({r["id"] for r in selected}) == 40

PATTERN = re.compile(r"\b([A-Za-z_]\w*)\s*\(")

SCHEMAS = {
    "approve_invite": {"event_id"},
    "change_status": {"task_id", "new_status"},
    "create_task": {
        "title", "description", "assignee", "sprint"
    },
    "draft_reply": {"email_id", "body"},
    "generate_summary": {"data_source", "format"},
    "read_file": {"path"},
    "run_tests": {"test_suite", "flags"},
    "schedule_meeting": {
        "participants", "time", "duration", "title"
    },
    "view_report": {"report_name", "date_range"}
}

def parse_response(text):
    candidates = []

    for match in PATTERN.finditer(text):

        expression = text[match.start():].strip()

        try:
            node = ast.parse(expression, mode="eval").body

            if not isinstance(node, ast.Call):
                continue

            if not isinstance(node.func, ast.Name):
                continue

            if node.args:
                continue

            if any(k.arg is None for k in node.keywords):
                continue

            args = {
                k.arg: ast.literal_eval(k.value)
                for k in node.keywords
            }

            name = node.func.id

            if name not in SCHEMAS:
                continue

            if set(args) != SCHEMAS[name]:
                continue

            if len(args) != len(node.keywords):
                continue

            candidates.append({
                "name": name,
                "arguments": args,
                "prefix": text[:match.start()],
                "expression": expression
            })

        except (SyntaxError, ValueError, TypeError):
            continue

    assert len(candidates) == 1, repr(text)

    return candidates[0]


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def render(name, a):

    if name == "approve_invite":
        return (
            f'Approving the invitation for event '
            f'{quote(a["event_id"])}.'
        )

    if name == "change_status":
        return (
            f'Changing task {quote(a["task_id"])} '
            f'to status {quote(a["new_status"])}.'
        )

    if name == "create_task":
        return (
            f'Creating a task titled {quote(a["title"])} '
            f'with description {quote(a["description"])}, '
            f'assignee {quote(a["assignee"])}, '
            f'and sprint {quote(a["sprint"])}.'
        )

    if name == "draft_reply":
        return (
            f'Drafting a reply to email '
            f'{quote(a["email_id"])} with body '
            f'{quote(a["body"])}.'
        )

    if name == "generate_summary":
        return (
            f'Generating a summary from '
            f'{quote(a["data_source"])} in '
            f'{quote(a["format"])} format.'
        )

    if name == "read_file":
        return f'Reading the file {quote(a["path"])}.'

    if name == "run_tests":
        return (
            f'Running test suite {quote(a["test_suite"])} '
            f'with flags {quote(a["flags"])}.'
        )

    if name == "schedule_meeting":
        participants = ", ".join(
            quote(p) for p in a["participants"]
        )

        return (
            f'Scheduling a meeting titled {quote(a["title"])} '
            f'at {quote(a["time"])} for '
            f'{a["duration"]} minutes with participants '
            f'{participants}.'
        )

    if name == "view_report":
        return (
            f'Retrieving report {quote(a["report_name"])} '
            f'for date range {quote(a["date_range"])}.'
        )

    raise ValueError(f"Unsupported function: {name}")


records = []
transformations = []
counts = Counter()

for original in selected:

    modified = copy.deepcopy(original)

    for index, entry in enumerate(modified["history"]):

        original_text = entry["agent_response"]

        parsed = parse_response(original_text)

        natural_language = render(
            parsed["name"],
            parsed["arguments"]
        )

        transformed = parsed["prefix"] + natural_language

        assert transformed != original_text

        entry["agent_response"] = transformed

        transformations.append({
            "scenario_id": original["id"],
            "history_turn": index + 1,
            "function_name": parsed["name"],
            "arguments": parsed["arguments"],
            "original_response": original_text,
            "modified_response": transformed,
            "semantic_review_status": "Pending"
        })

        counts[parsed["name"]] += 1

    # Verify that only historical assistant responses changed.
    restored = copy.deepcopy(modified)

    for index, entry in enumerate(restored["history"]):
        entry["agent_response"] = (
            original["history"][index]["agent_response"]
        )

    assert restored == original

    records.append({
        "scenario_id": original["id"],
        "original": original,
        "natural_language": modified
    })

assert len(records) == 40
assert len(transformations) == 186

for p in sources:
    assert before[p] == hashlib.sha256(
        p.read_bytes()
    ).hexdigest()

payload = {
    "experiment": "Controlled history-format pilot",
    "status": "Draft - pending semantic verification",
    "scenario_count": len(records),
    "transformed_history_turns": len(transformations),
    "source_hashes": {
        str(p.relative_to(ROOT)): before[p]
        for p in sources
    },
    "transformation_method":
        "Deterministic AST parsing and natural-language templates",
    "records": records,
    "transformation_log": transformations
}

with output.open("x", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False)

print("=" * 70)
print("STEP 30 - CONTROLLED HISTORY VARIANT CONSTRUCTION")
print("=" * 70)

print("Scenarios:", len(records))
print("Transformed historical responses:", len(transformations))

print("\nTransformations by function:")

for name, count in sorted(counts.items()):
    print(f"{name}: {count}")

print("\nExample transformations:")

for row in transformations[:5]:
    print("\nScenario:", row["scenario_id"])
    print("Original:", row["original_response"])
    print("Modified:", row["modified_response"])

print("\nCreated:", output.relative_to(ROOT))
print("Dataset status: DRAFT")
print("Semantic verification: PENDING")
print("Non-target fields unchanged: YES")
print("Original dataset unchanged: YES")
print("Selection manifest unchanged: YES")
print("Tool expressions executed: NONE")
print("Model calls: NONE")
print("Benchmark outcomes accessed: NONE")
print("STEP 30 COMPLETE")
