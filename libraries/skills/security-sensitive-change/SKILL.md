---
name: security-sensitive-change
description: Implements security-sensitive behavior by translating trust-boundary risks into concrete controls, failure behavior, and boundary-level verification.
---

# Security-Sensitive Change

A security-sensitive implementation changes how a principal, input, or
component can access data or cause an effect. Security is a property of the
whole path from an entry point to a protected resource, not a property of a
single validator, middleware, or test.

This skill focuses on implementing controls. `security-review` provides
adversarial assessment of exploit paths and evidence; it complements rather
than replaces implementation guidance.

## Model the boundary being changed

Describe the security-relevant facts in the design:

- **Assets:** data, operations, credentials, or availability that need
  protection.
- **Principals:** users, services, workers, administrators, and unauthenticated
  callers with different identities and authority.
- **Trust boundaries:** where data or authority crosses a client, process,
  tenant, network, storage system, or privilege boundary.
- **Entry points and sinks:** routes, messages, files, callbacks, parsers, and
  the sensitive operations they can reach.
- **Security invariants:** which principal may perform which operation on which
  resource, under what state and conditions.
- **Failure assumptions:** what happens when identity, policy, a dependency, or
  a security control is unavailable or malformed.

“Internal,” “validated,” and “trusted” are not controls by themselves. Identify
what authenticates the principal, constrains its authority, and binds the
authorized resource to the operation.

## Apply controls at the owner

### Identity and authorization

- Authenticate callers at the boundary that receives them; do not confuse
  network location or a client-supplied identifier with identity.
- Authorize every sensitive operation at the server-side owner of that
  operation. Check both action permission and resource/tenant ownership.
- Apply authorization to reads as well as writes. Avoid object-level lookup
  paths that disclose whether another tenant's resource exists.
- Use least privilege for service accounts, database roles, filesystem access,
  and downstream credentials.
- Keep authorization decisions close enough to the effect that identity or
  resource substitution cannot occur after the check.

### Input, parsing, and execution

- Treat request fields, headers, filenames, URLs, job payloads, imported
  documents, and upstream responses as untrusted until validated for their
  specific use.
- Validate type, length, format, range, encoding, and allowed values before
  they influence a sensitive operation.
- Use parameterized database APIs for values; allowlist identifiers where
  parameterization does not apply.
- Avoid shell construction from untrusted input. Prefer argument arrays or
  safe library APIs and constrain executable choices and arguments.
- For files and archives, constrain destinations to an owned root, reject
  traversal and unsafe symlinks, and validate file type and size. Path
  normalization alone does not prevent symlink races.
- For outbound network requests, constrain destinations and redirects according
  to the threat model; URL syntax validation alone does not prevent SSRF.
- Use output encoding appropriate to the destination context. Do not treat
  HTML, SQL, shell, logs, and terminal output as interchangeable sinks.

### Secrets and sensitive data

- Obtain secrets through the established environment or secret-manager
  boundary; do not hardcode, commit, display, or place them in job payloads
  unnecessarily.
- Minimize collection, copying, retention, and logging of sensitive data.
- Sanitize client-facing errors while retaining only safe diagnostic context
  for operations.
- Ensure logs, metrics, traces, and audit events do not expose credentials,
  tokens, raw sensitive payloads, or high-cardinality personal identifiers.
- Define rotation and revocation behavior when the changed credential or trust
  relationship requires it.

### State, replay, and failure

- Define behavior for duplicate, replayed, stale, reordered, and concurrently
  submitted operations.
- Make privilege-changing and externally visible effects idempotent or
  otherwise replay-safe when retries or redelivery are possible.
- Fail closed when authorization or a required security decision cannot be
  established. Do not turn dependency failure into permissive defaults.
- Preserve security properties during partial failure, retries, rollback, and
  recovery. A local rollback cannot undo a completed external effect.
- Avoid time-of-check/time-of-use gaps for mutable identities, files, policy,
  and resource ownership.

## Test the security property

Derive tests from the invariant and attack path, not from a checklist alone.
For each relevant control, test:

- an authorized principal can perform the intended operation;
- an unauthenticated principal is rejected where authentication is required;
- an authenticated but unauthorized principal is denied;
- access to another user's or tenant's resource is denied;
- malformed, oversized, boundary, and hostile inputs are handled safely;
- the protected effect did not happen on denial or validation failure;
- sensitive values do not appear in client responses or diagnostic output;
- retries, replay, partial failure, and concurrent requests preserve the
  security invariant;
- the actual adapter, storage, filesystem, or network boundary enforces the
  property when that is the claim.

A unit test of a policy helper does not establish production authorization.
Mocks do not prove database row-level security, operating-system permissions,
network filtering, token validation configuration, or race resistance. Label
the boundary and environment each test actually exercises.

## Security implementation pitfalls

- Performing an authorization check on one resource and applying the effect to
  a later-resolved or client-substituted resource.
- Relying on hidden UI controls, opaque IDs, CORS, or private network
  placement as authorization.
- Validating syntax but not the value's use at its destination.
- Catching an authorization or policy error and continuing with a permissive
  default.
- Returning success-shaped output after a denied or partially failed operation.
- Logging a full request or exception that contains credentials or sensitive
  data.
- Declaring a change secure because a scanner or a small set of negative tests
  reported no finding.

## Related skills

- `security-review` traces attacker-controlled data, exploit paths, controls,
  and evidence.
- `backend-validation-and-errors` separates invalid input, domain rejection,
  and operational failure.
- `api-service-development` covers service-level API boundaries.
- `queue-processing` covers duplicate delivery, retry, and durable job
  effects.
