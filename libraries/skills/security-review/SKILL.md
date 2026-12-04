---
name: security-review
description: Teaches reviewers to trace trust boundaries, attacker-controlled data, exploit paths, security invariants, and evidence.
---

# Security review

Security review asks whether an actor can cross a trust boundary and cause
unauthorized disclosure, modification, execution, or disruption. A vulnerability
is a path: a relevant attacker capability, an input or state transition, a
missing or bypassable control, and an impact. Names such as “validated,”
“internal,” or “trusted” do not establish that the path is safe.

## Trace sources, transformations, and sinks

Identify who controls each input and how it changes before reaching a sensitive
operation. Follow attacker-influenced values into:

- SQL, shell commands, templates, parsers, deserializers, and dynamic
  expressions;
- filesystem paths, archive extraction, symlinks, file permissions, and
  overwrite/delete operations;
- network destinations, redirects, DNS resolution, and internal services;
- logs, errors, traces, and client-visible responses; and
- long-lived state such as sessions, tokens, caches, queues, and stored
  authorization decisions.

Validation must be appropriate to the sink. Parameter binding protects SQL
values but not necessarily identifiers; path normalization alone may not
prevent symlink races; URL syntax validation alone may not prevent access to a
forbidden network destination. Check the actual operation and filesystem,
database, or runtime semantics.

## Evaluate authorization and identity

Authentication establishes who is calling; authorization determines which
object and operation that identity may use. Trace the resource owner/tenant
through lookup, policy check, and mutation. Look for:

- object IDs accepted without a caller-to-object ownership check;
- checks performed before a later identity or resource substitution;
- privileged roles or service accounts that bypass an assumed database or
  filesystem control;
- time-of-check/time-of-use gaps between validating and using a path, token,
  or mutable record; and
- secrets, tenant data, or sensitive identifiers exposed through errors,
  logs, or diagnostics.

Treat client-side state, hidden form fields, request headers, cached identity,
and “internal network” location as untrusted unless the boundary establishes
their authenticity and scope.

## Build the exploit path and impact

Do not stop at naming a weakness such as “injection” or “missing rate limit.”
Connect the path to a reachable entry point, required attacker access,
affected data or capability, and resulting impact. Consider chained failures:
a parser differential may bypass validation, an error path may expose a token,
or a retry after partial success may repeat a privileged operation.

Distinguish a confirmed exploit path from a control that is absent but has no
demonstrated reachable impact. State assumptions that depend on deployment,
role, network topology, or runtime configuration rather than presenting them as
facts.

## Evaluate controls and evidence

Compare layered controls: boundary validation, least privilege, resource
ownership, constrained execution, safe defaults, output handling, and failure
behavior. A control is not effective merely because it exists; determine
whether it covers all relevant paths and whether the principal performing the
operation can bypass it.

Evidence should exercise the security boundary, not just a helper in isolation.
Test both allowed and denied principals, malicious or boundary inputs, and
partial-failure behavior where those paths matter. A mock may prove that a
policy branch ran but cannot prove a production role, operating-system
permission, database RLS policy, network boundary, or filesystem race.

Separate a demonstrated vulnerability, a plausible residual risk, a missing
control with no established exploit path, and an environment-dependent
assumption. The reviewing agent owns authority, scope, severity, and reporting
format; this skill supplies adversarial security reasoning.
