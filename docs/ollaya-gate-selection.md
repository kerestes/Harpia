# Ollaya-Guided Optional Gate Selection

## Status

This document records an analysis-only design and experiment report. It does
not implement gate selection, launch agents, alter task governance, or promote
tasks.

The recommended design uses a structured task scope as the deterministic
authority and Ollaya as a bounded assistant for missing or conflicting scope.

## Operator override and skipped stages

The operator explicitly requested this documentation-only report while another
task was active in the repository. This override is limited to creating this
report under `docs/`.

Skipped stages:

- implementation agent;
- independent code reviewers;
- optional application gates;
- context-reviewer handoff;
- application behavior verification;
- modification of `.harpia/tasks/current.md`;
- automatic correction or promotion.

The report is not evidence that any skipped stage passed.

## Remote model and endpoint

The experiments used only the configured remote Ollaya instance:

```text
Endpoint: http://100.84.71.9:11435/api/decide
Model:    winnow:e4b
```

No local model was used. No agent, reviewer, gate, correction, or promotion
was launched by the experiments.

## Recommended architecture

The preferred flow is:

```text
pre-launch task
    ↓
structured scope declaration
    ↓
deterministic gate mapping
    ↓
Ollaya audit of missing or conflicting scope
    ↓
explicit operator confirmation
    ↓
optional gate launch
```

Ollaya must not be the authority that removes a declared gate. It may identify
an omitted scope, explain a conflict, or request clarification.

## Structured scope declaration

The task author should provide a small typed scope object:

```yaml
scope:
  testable: true
  http: true
  database: true
  mcp: false
  frontend: false
  catalog: false
  filesystem: false
  trust_boundary: true
  adversarial_input: true
  insufficient: false
```

Each positive field should include evidence:

```yaml
evidence:
  http:
    - "POST /api/v1/orders"
    - "JSON request validation"
  database:
    - "V12__create_orders.sql"
  trust_boundary:
    - "tenant authorization"
```

The declaration must be made before implementation and before optional gates
are launched. It is not a historical record of gates already selected.

## Gate mapping

The deterministic mapping is intentionally simple:

| Scope evidence | Gate |
|---|---|
| Observable behavior, tests, regressions, idempotency | `qa-regression-reviewer` |
| Secrets, authorization, permissions, paths, subprocesses, rollback | `security-reviewer` |
| MCP tools, schemas, adapters, transports, registration | `mcp-protocol-reviewer` |
| MCP interoperability, serialization, protocol conformance | `mcp-protocol-reviewer` |
| Declarative technology catalogs and templates | `system-design-reviewer` |
| Frontend visual, accessibility, responsive, or interaction behavior | `screen-design-reviewer` |
| Database schema, migrations, constraints, indexes, transactions | `dba-reviewer` |
| Public input, authentication abuse, uploads, rate limits, exploitation | `security-reviewer` |

Terms alone are insufficient. For example, a business-domain product catalog
does not imply `system-design-reviewer`, and an existing database query does
not imply `dba-reviewer`.

## Ollaya scope questions

The experiments found that indirect scope questions are safer than asking
Ollaya to choose an arbitrary combination of gates.

Questions should be typed as `choice` with:

```text
yes | no | unclear
```

### General scope questions

- Does the task require observable acceptance or regression verification?
- Does it change HTTP, API, network, or internet-facing behavior?
- Does it change database schema, migration, constraints, transactions, or
  persistence integrity?
- Does it change MCP tools, schemas, transports, registration, or
  interoperability?
- Does it change frontend visual design, accessibility, responsiveness, or
  interaction?
- Does it change declarative technology-catalog data or templates?
- Does it change runtime paths, configuration writes, subprocesses, launchers,
  or rollback?
- Does it change secrets, personal data, authentication, authorization,
  permissions, or trust boundaries?
- Does it expose public or untrusted input or require abuse testing?
- Is the task missing enough concrete information that scope cannot be safely
  classified?

### QA-specific questions

- Does the task define acceptance behavior that requires verification?
- Could existing behavior regress?
- Are fresh tests or verification evidence required?
- Does the task define failure, retry, rollback, concurrency, or idempotency
  behavior?

### Security-specific questions

- Does implementation change authentication, authorization, or permissions?
- Does it handle secrets, tokens, credentials, or personal data?
- Does untrusted input reach a security-sensitive behavior?
- Does it change runtime paths, subprocesses, rollback, deletion, or
  configuration?

### MCP-specific questions

- Does the task explicitly implement or change an MCP tool or server?
- Does it change an MCP schema or typed tool contract?
- Does it change MCP stdio, HTTP, JSON-RPC, or transport framing?
- Does it change MCP registration, serialization, or interoperability?

### DBA-specific questions

- Does the task create or change a schema, table, column, or DDL?
- Does it create or change a migration?
- Does it change constraints, indexes, foreign keys, or schema invariants?
- Does it require transaction, locking, concurrency, or isolation behavior?

### Pentest-specific questions

- Does the task expose a public or authenticated HTTP/API attack surface?
- Does it process attacker-controlled input?
- Does it change authentication, authorization, or privilege behavior?
- Does it require adversarial, abuse, or penetration-style testing?

## Aggregation policy tested

The reduced indirect scorer used four QA questions and five questions for the
other gates. A gate was a candidate only after multiple affirmative signals,
not after one keyword or one positive answer.

The tested conservative policy included these distinctions:

- QA requires repeated behavioral or verification evidence.
- DBA requires direct schema, migration, or constraint evidence.
- MCP requires explicit MCP implementation evidence.
- MCP review requires protocol or interoperability evidence.
- Pentest requires an external or adversarial boundary.
- Security requires a concrete trust or unsafe-effect boundary.

The broader lexical overlay was not adopted. It increased false positives by
turning words such as “HTTP”, “database”, “permission”, or “catalog” into gates
without confirming that the task changed that boundary.

## Experiment summary

Across the experiments:

- direct open gate-set selection often selected too many gates or `all`;
- broad overlays increased recall but produced excessive false positives;
- indirect hierarchical classification reduced token usage;
- real task history caused materially more errors than short synthetic tasks;
- QA and Security had the most frequent omissions;
- MCP and Pentest could be selected from incidental wording;
- DBA was frequently confused with use of an existing persistence layer;
- a structured scope declaration with deterministic mapping was the most
  predictable design.

The strongest controlled hierarchical benchmark reached approximately:

```text
precision: 0.958
recall:    0.836
```

Other real-task holdouts were materially lower, including approximately
`0.591` precision and `0.684` recall. These differences are why the model
recommendation must remain advisory.

## Proposed result shape

The implementation should return a recommendation with evidence, not a launch
command:

```json
{
  "status": "recommendation",
  "gates": ["qa", "security"],
  "scope_evidence": {
    "http": true,
    "database": false,
    "trust_boundary": true
  },
  "unclear_scopes": [],
  "requires_operator_confirmation": true
}
```

For incomplete or conflicting scope:

```json
{
  "status": "insufficient_scope",
  "gates": [],
  "requires_operator_confirmation": true
}
```

`none` must not silently mean that the task was sufficiently analyzed.

## Safety rules

The eventual implementation must enforce these rules outside Ollaya:

1. The independent reviewer pair remains fixed:
   - `reviewer`;
   - `reviewer-2`.
2. Ollaya cannot select, bypass, launch, correct, or promote agents.
3. Explicit operator-selected gates are preserved.
4. Unknown, incomplete, malformed, conflicting, or truncated responses require
   operator confirmation.
5. Security-sensitive boundaries cannot be silently declined.
6. Probabilities remain evidence; no unapproved confidence threshold is
   treated as a project contract.
7. Gate launch requires a separate explicit operator confirmation.

## Final recommendation

Use structured scope declarations as the primary mechanism, deterministic gate
mapping as the authority, and Ollaya as an advisory scope auditor. This removes
the largest token and reliability burden from the model while retaining its
ability to identify missing or conflicting scope.

The experiments do not justify automatic gate launching without operator
confirmation.
