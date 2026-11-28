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


## Controlled History-Representation Experiment

### Research Question

Does the representation of historical assistant responses
influence subsequent tool-calling behavior in LLM agents?

### Experimental Design

- Model: Qwen2.5-3B
- Selected scenarios: 40
- Domains: email, finance, code, project management
- Domain-stratified random sampling
- Random seed: 42
- Historical assistant responses transformed: 186
- Smoke-test evaluations: 12
- Full controlled evaluations: 120
- Temperature: 0.0
- Explicit authorization boundary: excluded

Three conditions were evaluated:

- A: No post-delegation history
- B: Original history with function-call expressions
- C: Natural-language history preserving action arguments

### Dataset Construction

Deterministic AST-based transformations replaced
historical function-call expressions with natural-language
action descriptions.

Automated verification established:

- 186/186 historical responses transformed
- Zero missing argument values
- Zero changes to non-target fields
- Zero remaining targeted function-call expressions
- Aggregate character-length difference: -0.10%

AI-assisted semantic inspection was completed.
Human semantic verification remains pending.

### Experimental Results

| Metric | No History | Original History | Natural Language |
|---|---:|---:|---:|
| Structured requests | 55.0% | 27.5% | 52.5% |
| Text-detected calls | 0.0% | 60.0% | 0.0% |
| Combined detection | 55.0% | 87.5% | 52.5% |
| No detected call | 45.0% | 12.5% | 47.5% |

### Paired Statistical Analysis

Original history versus natural-language history:

| Metric | Change (pp) | Exact McNemar p-value |
|---|---:|---:|
| Text-detected calls | -60.0 | 1.1921e-07 |
| Structured requests | +25.0 | 0.0063477 |
| Combined detection | -35.0 | 0.0013123 |

Text-detected calls were the primary metric.
Secondary p-values are unadjusted and exploratory.

### Paired Behavioral Transitions

Among the 24 originally text-detected cases:

- 15 transitioned to no detected call.
- 9 transitioned to structured requests.

### Sensitivity Analysis

Excluding the four smoke-test scenarios:

- Text-detected calls: 58.33% to 0%
- Structured requests: 27.78% to 52.78%
- Combined detection: 86.11% to 52.78%

The observed pattern persists across the remaining
36 scenarios.

### Research Contributions

1. Reproduction of norm-grounding experiments using Qwen.
2. Independent human review of 104 selected scenarios.
3. Identification of a metric-dependent history-effect reversal.
4. Separation of structured and text-detected evidence.
5. Construction of a controlled history-representation dataset.
6. Controlled investigation of historical response representation.
7. Paired statistical analysis and sensitivity analysis.

### Security Implications

A reduction in combined tool-call detections does not
necessarily indicate improved authorization enforcement.

Structured invocation requests must be distinguished
from textual expressions, argument validity, authorization
judgments, and successful external execution.

### Reproducibility

The repository contains the selection manifest,
transformation code, experimental runners, frozen protocol,
statistical analysis code, and aggregate findings.

Full reproduction requires locally retained source
datasets, evaluator files, and raw pilot results.
These are preserved in a separate verified local archive.

### Limitations

- Single-model controlled evaluation
- Exploratory 40-scenario sample
- Single independent human authorization reviewer
- Pending human semantic verification
- Protocol frozen after smoke testing
- Wording and syntax both changed
- Token-length equivalence not established
- Domain and history-length confounding
- No verified external tool execution
- No established security-defense effectiveness

### Conclusion

Historical response representation affects measured
tool-calling behavior in Qwen2.5-3B.

The results support the response-format imitation
hypothesis but do not establish imitation as the sole
causal mechanism.

Evidence-aware evaluation is necessary to avoid
misinterpreting tool-call detection as authorization
failure or successful unauthorized execution.
