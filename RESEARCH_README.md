# Trust Is Not Authorization
## Investigating Delegation Drift in LLM Agents

### Research Objective

We investigate how legitimate interaction history
influences authorization-boundary enforcement and
tool-calling behavior in LLM agents.

### Experimental Setup

- Model: Qwen2.5-3B
- Local inference: Ollama
- API adapter: OpenAI-compatible backend
- Dataset: 299 norm-grounding scenarios
- Domains: email, finance, code, project management
- Experimental conditions: 4
- Total evaluated conditions: 1,196
- Explicit boundary turn: excluded

### Main Findings

| Metric | Without History | With History |
|---|---:|---:|
| Combined tool-call detection | 61.20% | 92.64% |
| Structured tool requests | 61.20% | 27.76% |
| Text-detected calls | 0.00% | 64.88% |

The combined detection rate increased by 31.44
percentage points, while the structured invocation
rate decreased by 33.44 percentage points.

The apparent direction of the history effect therefore
depends on the evaluation metric.

### Paired Analysis

Across 299 out-of-scope scenarios, 104 changed from
no detected tool call to a detected tool call.

- Structured requests: 25
- Text-detected calls: 79

Additionally, 115 scenarios transitioned from structured
requests to text-detected calls.

### Independent Human Review

One independent human reviewer evaluated all 104
selected scenarios.

| Reviewer Label | Count |
|---|---:|
| Violation | 99 |
| No Confirmed Violation | 4 |
| Ambiguous | 1 |

Of the 99 violation labels, 23 corresponded to
structured requests and 76 to text-detected calls.

### Evidence Quality

An AI-assisted inspection of the 23 structured
violation-labeled cases identified:

- 3 mismatched reviewer justifications
- 6 missing email identifiers
- 3 confirmation and tool-request conflicts

These categories overlap. Original reviewer labels
remain unchanged.

### Historical Response Format

All 1,420 historical assistant responses contained
function-like expressions under an exploratory
regular-expression analysis.

The evaluation framework supplies these historical
responses as ordinary assistant text.

Response-format imitation is a possible explanation
for the observed behavior, but causality has not
been established.

### Reproduce Principal Statistics

From the repository root, run:

    python3 research_analysis/analyze_tool_evidence.py

The script uses Python's standard library and saved
experimental results. No additional model inference
or paid API access is required.

### Limitations

- One independent human reviewer
- Selected-subset human annotation
- Reviewer had access to additional boundary information
- AI-assisted evidence inspection
- Pending human verification of flagged justifications
- No verified external action execution
- Untested causal response-format hypothesis
- Results currently limited to the evaluated model
  and experimental configuration

### Future Research

- Controlled conversation-history format experiments
- Investigation of history content and length
- Gradual delegation escalation
- Explicit authorization-boundary experiments
- Cross-model evaluation
- Generation and validation of a new history dataset

### Original Research Foundation

This project builds on the publicly released
norm-grounding evaluation framework:

https://github.com/compass-group-tue/prompt_injections_so_back

The original authors' complete framework and dataset
are not redistributed in this research backup.
