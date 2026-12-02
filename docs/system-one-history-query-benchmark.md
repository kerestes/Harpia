# System One Historical Task Query Benchmark

## Status and scope

This document records an analysis-only benchmark for a proposed
`consultar_historico` capability and a normalized task metadata header. It does
not implement an MCP tool, change task governance, modify historical tasks, or
grant any agent authority.

The operator explicitly requested this documentation-only consolidation while
another corrective task was active. The scope of the override is limited to
recording the benchmark and recommendation under `docs/`.

Skipped stages:

- implementation agent;
- independent reviewers;
- optional application gates;
- context-reviewer handoff;
- application behavior verification;
- modification of `.harpia/tasks/current.md`;
- automatic correction or promotion.

The report is not evidence that any skipped stage passed.

## Objective

Evaluate whether historical task lookup should send complete task files to
Ollaya or should first send compact normalized metadata, while measuring:

- classification quality;
- input-token consumption;
- triage latency;
- context-limit failures;
- preservation of corrective-loop information.

The source repository was the sibling project:

```text
../Backend_Java/.opencode/tasks/passadas/
```

The corpus contained:

```text
517 task files
4,350,084 bytes
approximately 1,087,715 estimated tokens
```

The corpus-wide token estimate uses UTF-8 bytes divided by four. Ollaya
measurements below use the `usage.input_tokens` value returned by the API.

## Ollaya endpoints

The local endpoint was checked first:

```text
GET http://127.0.0.1:11435/api/tags
HTTP 200
{"models":[]}
```

The local `winnow:e4b` request returned:

```text
HTTP 404
model "winnow:e4b" not found, try pulling it first
```

The operator then authorized use of the GPU endpoint:

```text
POST http://100.84.71.9:11435/api/decide
model: winnow:e4b
HTTP 200
output_tokens: 0
```

All classification measurements in this report use the GPU endpoint. The
endpoint is an experimental external runtime, not a Harpia production
dependency.

## Benchmark design

The benchmark used five scenarios with ten manually labelled examples each:
five directly relevant tasks and five hard negatives. Relevance means that the
task's primary objective, scope, acceptance criteria, or result directly
addresses the scenario. An incidental mention in a skill list, non-goal,
backlog, or unrelated example does not count.

### Scenarios

1. Login rate limiting and authentication security boundaries.
2. Storage, quarantine, and upload lifecycle.
3. CNPJ and Radar establishment/branch eligibility.
4. PostgreSQL schema, migrations, ownership, SQL, and transaction boundaries.
5. Logging, correlation/MDC, ECS output, and secret/token redaction.

The labelled set is an exploratory oracle authored for this experiment. It is
not an independently annotated statistical benchmark.

## Prompt variants

### Concrete prompt

The concrete prompt names implementation signals rather than abstract
categories. For example, the login scenario names:

```text
POST /api/v1/auth/login
failed-password quota
IP or normalized identity bucket
HTTP 429
Retry-After
LoginRateLimiter
security.auth.rate_limit
```

It also tells the model to ignore generic mentions in non-goals, skills, or
unrelated examples.

### Loop-aware prompt

The loop-aware prompt additionally says to include corrective tasks when their
origin or repair target concerns the same concrete subject, while excluding
unrelated historical references.

The loop-aware wording did not improve the aggregate result in this small
benchmark. It was too restrictive in several scenarios, so corrective-loop
information should be represented explicitly in metadata instead of relying
only on prompt wording.

## Classification results

The table reports five scenarios combined. Errors are requests rejected before
classification because the task exceeded Ollaya's context window.

| Prompt and payload | Valid cases | Context errors | Accuracy on valid cases | Precision | Recall | F1 | Input tokens | Wall time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Concrete prompt + header | 50 | 0 | 0.840 | 0.905 | 0.760 | 0.826 | 49,174 | 16.9 s |
| Concrete prompt + full task | 42 | 8 | 0.738 | 0.667 | 0.842 | 0.744 | 166,458 | 72.2 s |
| Loop-aware prompt + header | 50 | 0 | 0.720 | 0.867 | 0.520 | 0.650 | 48,774 | 16.4 s |
| Loop-aware prompt + full task | 42 | 8 | 0.667 | 0.600 | 0.789 | 0.682 | 166,122 | 72.1 s |

The full-task accuracy and quality values exclude the eight context errors;
those failures must not be interpreted as negative classifications.

### Observed context failures

Representative responses were:

```text
prompt is 10123 tokens, and the model's context holds 8192
prompt is 29041 tokens, and the model's context holds 8192
HTTP 422
```

This makes unconditional full-task submission unsafe. A failed request must be
classified as `context_limit` or `human_review_required`, never as
`not_relevant`.

## Conditional expansion experiment

A hybrid policy was evaluated using the concrete prompt:

1. classify the normalized header;
2. expand to the full task only when
   `max(relevant_probability, not_relevant_probability) < 0.65`;
3. fall back to the header result when the full request exceeds context.

Results:

| Policy | Full-task attempts | Context errors | Accuracy | Precision | Recall | F1 | Input tokens | Wall time |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Header only | 0 | 0 | 0.840 | 0.905 | 0.760 | 0.826 | 49,174 | 16.9 s |
| Conditional expansion at 0.65 | 9 | 3 | 0.880 | 0.913 | 0.840 | **0.875** | 58,145 | 20.7 s |
| Full task for every case | 50 attempted | 8 | 0.738* | 0.667* | 0.842* | 0.744* | 166,458* | 72.2 s* |

The asterisk means that the full-task figures use only the 42 successful
classifications. The hybrid policy reduced measured input tokens by about 65%
against the successful full-task requests and reduced wall time by about 71%.
It used only nine full-task attempts for fifty examples.

Per-scenario F1 for the hybrid policy was:

| Scenario | Full expansions | Context errors | F1 |
|---|---:|---:|---:|
| Login rate limiting | 3 | 0 | 0.75 |
| Storage quarantine/upload | 1 | 0 | 1.00 |
| CNPJ/Radar | 0 | 0 | 0.91 |
| Migration/schema/PostgreSQL | 3 | 2 | 0.80 |
| Logging/correlation/secrets | 2 | 1 | 0.89 |

The threshold is exploratory evidence, not an approved Harpia contract. It
should be recalibrated with a larger independently labelled dataset.

## Recommended design

### Normalized metadata header

The header normalizer should produce an in-memory representation with at least:

```text
task_id
status
type
date
module
objective
scope_summary
keywords
origin_task
replacement_task
corrective_loop_subject
accepted_findings
result_summary
verification_summary
source_path
```

`origin_task`, `replacement_task`, and `corrective_loop_subject` are important:
they preserve historical relationships that a title-only or first-lines-only
header can lose.

Historical files should not be rewritten automatically merely to add this
header. The first implementation should derive it read-only. Future task
templates may emit the same fields natively after a separate decision.

### `consultar_historico(question, terms)`

Recommended flow:

```text
question + terms
    -> normalize case, accents, and hyphenation
    -> local grep/index over historical task paths
    -> deterministic candidate ranking using concrete term groups
    -> normalized-header classification
    -> conditional full-task expansion for low-confidence candidates
    -> return ranked metadata and classification evidence
```

The function should:

- search locally before calling Ollaya;
- use concrete term groups rather than a universal 50% raw-term threshold;
- keep synonyms within a group and require evidence across relevant groups;
- rank title, objective, scope, status, and corrective-origin matches higher;
- send headers by default;
- expand complete tasks only under the confidence rule and context budget;
- return the source path and task identity with every result;
- preserve Ollaya probabilities, latency, token usage, and failure reason;
- distinguish `context_limit`, `model_error`, and `not_relevant`;
- abstain when evidence remains ambiguous.

## Proposed result shape

```json
{
  "query": "What history covered login rate limiting?",
  "candidates": [
    {
      "task_id": "TASK-RL-LOGIN",
      "source_path": ".opencode/tasks/passadas/...",
      "classification": "relevant",
      "probabilities": {
        "relevant": 0.91,
        "not_relevant": 0.09
      },
      "expanded_to_full_text": true,
      "metadata": {
        "status": "blocked",
        "origin_task": null,
        "corrective_loop_subject": "login rate limiting"
      }
    }
  ],
  "diagnostics": {
    "candidate_count": 15,
    "header_requests": 15,
    "full_requests": 2,
    "context_limit_failures": 0
  }
}
```

This result is advisory. It must not create tasks, correct findings, bypass
review, promote work, or alter historical files.

## Final recommendation

Do not choose between “header only” and “full task always.” Implement the
conditional hybrid:

```text
header first
    -> concrete prompt
    -> expand only when confidence < 0.65
    -> enforce context budget
    -> fallback and abstain on context failure
```

This is the only tested option that improved classification quality over the
header-only baseline while retaining a substantial reduction in token
consumption and triage latency.

## Verification evidence

Temporary benchmark artifacts were kept outside the repository:

```text
/tmp/opencode/ollaya_history_benchmark.py
/tmp/opencode/prompt_variants_history_benchmark.py
/tmp/opencode/ollaya-history-benchmark.jsonl
/tmp/opencode/prompt-variants-history.jsonl
```

Commands and results:

```text
python3 -m py_compile ... -> exit 0
200 benchmark records written
POST http://100.84.71.9:11435/api/decide -> HTTP 200
```

No application file or `.harpia/tasks/current.md` was changed for this
analysis.

## Limitations

- The labelled set is small and manually authored.
- The GPU endpoint is outside the local repository runtime.
- The benchmark measured one model and one context limit.
- The task corpus uses inconsistent historical formats; normalized metadata was
  simulated through prompt/header extraction rather than introduced into the
  repository.
- No production MCP adapter or application behavior was implemented or
  verified.
