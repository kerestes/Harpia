---
name: backend-validation-and-errors
description: Separates backend decoding, input validation, domain invariants, and operational failures, then maps them safely at the owning boundary.
---

# Backend Validation and Errors

“Invalid request” and “operation failed” hide several different conditions.
Treating them alike leads to misplaced rules, misleading responses, retry bugs,
or leaked internals. Classify the failure by where it occurs and who owns its
meaning.

## Classify before handling

| Failure kind | Example | Natural owner |
|---|---|---|
| Decode or parse failure | Malformed JSON, invalid integer encoding, unsupported media type | Transport/parser boundary |
| Input validation | Missing required value, invalid format, out-of-range field | Input boundary, with authoritative server-side validation |
| Domain invariant | Duplicate operation, invalid state transition, unavailable business rule | Domain or application use case |
| Expected operational outcome | Resource absent, dependency timeout, concurrency conflict | Application/integration boundary, then transport mapping |
| Unexpected fault | Programming error, violated internal invariant, unknown failure | Exception boundary and operations/diagnostics |

These categories can have different public representations, but the choice is
owned by the actual API contract. Do not assume one status code or response
format across frameworks or projects.

## Put validation where its knowledge lives

- Check syntactic properties at the input boundary: type, format, required
  fields, and bounds that can be validated without loading domain state.
- Check cross-field and state-dependent rules in the application/domain owner
  that has the required facts. A UI or API validation annotation is not the
  only enforcement point for a rule that must hold for every entrypoint.
- Recheck authorization and resource ownership where the target resource and
  caller context are both known. A valid identifier is not proof of permission.
- Validate external data when it crosses into the system. A remote service's
  successful HTTP status does not guarantee its payload satisfies internal
  assumptions.
- Avoid duplicating one rule in multiple layers unless each check serves a
  distinct purpose, such as early feedback plus authoritative enforcement.

## Preserve useful failure meaning

- Represent expected business outcomes explicitly when the language or project
  convention supports a result type or typed error.
- Use exceptions for exceptional failures according to the runtime convention;
  do not use broad catch-and-continue logic that turns unknown faults into
  success-shaped values.
- Translate infrastructure-specific exceptions at the boundary that understands
  them. Preserve causal details internally without making database, framework,
  or vendor types part of a public contract.
- Retry only failures that may recover and only when repeating the operation is
  safe. Do not retry validation, authorization, or deterministic domain
  rejection as if it were a transient outage.
- Keep cancellation and timeout distinct from ordinary invalid input when the
  host and caller need to reason about incomplete work.

## Make public errors safe and useful

- Return only information clients need to correct input, choose an allowed
  action, or understand the operation's outcome.
- Never return stack traces, raw exception messages, SQL/vendor diagnostics,
  secrets, tokens, or internal topology to an untrusted caller.
- Do not reveal resource existence through error differences when the
  authorization contract intentionally conceals it.
- Log unexpected failures with correlation context and safe classification.
  Avoid logging credentials, full sensitive request bodies, or unescaped
  attacker-controlled values.
- Keep logs and client responses separate: diagnostic detail suitable for a
  protected log may still be unsafe or unstable as a public response.

## Check the failure behavior

For a changed path, test representative failures at the boundary that owns them:
malformed input, invalid values, domain rejection, missing/forbidden resource,
conflict, dependency failure, timeout/cancellation, and unexpected exception
handling as relevant. Assert both the caller-visible result and the absence of
unsafe detail. Avoid asserting incidental framework wording unless it is an
intentional contract.

## Further reading

- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
- [OWASP Error Handling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
