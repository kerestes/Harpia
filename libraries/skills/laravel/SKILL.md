---
name: laravel
description: Laravel guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Laravel

Laravel layers routing, middleware, service-container lifetimes, Eloquent,
validation, authorization, queues, and Blade over PHP. Inspect
`composer.lock`, `composer.json`, provider registration, routes, queue/cache
configuration, and deployment workers. The `laravel.com/docs` root follows a
current version; always switch to documentation for the project's installed
major. Keep the framework adapter separate from domain rules and preserve
existing application conventions.

## HTTP, validation, and authorization

- Keep controllers focused on HTTP mapping and orchestration. Use Form
  Requests or the project's existing validation boundary for decoding and
  validation; use policies/gates or the approved authorization owner for
  access decisions.
- Validate and authorize every mutation on the server. Route model binding
  locates a model; it does not prove that the caller may access it. Scope
  binding to a parent/tenant where the contract requires it.
- Use named routes and URL generation rather than assembling route strings.
  Redirect destinations derived from user input need an explicit allowlist or
  safe local-path policy.
- Resources/transformers define API representation. Avoid returning an ORM
  model with accidental hidden/appended fields or relationship serialization.
  Keep status, pagination, errors, and relationship inclusion compatible with
  consumers.

## Container, Eloquent, and transactions

- The service container's bindings determine lifecycle. Singleton services must
  not retain request-specific state; scoped/transient services should match
  worker and long-lived process semantics. A provider's `boot` phase is not a
  request hook.
- Eloquent relationship property access can run queries. Use explicit eager
  loading from observed access paths, constrain selected columns/relations,
  and test query counts where N+1 behavior matters. Do not eager-load every
  relation by default.
- Mass-assignment guards reduce accidental field writes but are not an
  authorization boundary. Use explicit input DTO/validated data and never
  accept server-controlled owner, status, or billing fields merely because
  `$fillable` permits them.
- Put transaction boundaries around database invariants. Queue, HTTP, email,
  and filesystem effects do not roll back with SQL. Use after-commit dispatch
  or an outbox where the consistency contract requires it.
- A job retry can repeat an effect. Use idempotency keys, unique job
  constraints, or deduplication at the effect owner; define failed-job,
  backoff, timeout, and poison-message behavior from approved requirements.

## Queues, cache, and operations

Queue selection, connection, retry, and timeout settings must match worker
supervision and downstream limits. Do not assume a queued operation is
exactly-once or that a successful dispatch means completed work. Use
transaction-aware dispatch when the committed data must exist before a job
starts.

Cache keys must include every representation-affecting dimension, such as
tenant, locale, and authorization when applicable. Define invalidation and
staleness behavior; a cache is not the source of truth unless approved as
such. Protect debug, queue, telescope, and health endpoints according to the
deployed environment; never expose secrets in exceptions or serialized models.

## Laravel 13 developments (checked 2026-12-02)

Laravel 13 was released in March 2026 and requires PHP 8.3. Its release notes
describe first-party AI SDK primitives, JSON:API resources, semantic/vector
search APIs, queue routing by job class, and expanded PHP attributes such as
controller middleware/authorization and job retry controls.

These are optional capabilities, not defaults to add to an existing project.
For AI SDK or vector search, verify provider, data handling, package and
database requirements, authorization, cost, and external-call boundaries.
JSON:API resources imply a specific response contract. Queue attributes still
need to fit the project's retry/idempotency and worker policy. Laravel 13's
minimum PHP requirement and support window are version-specific; inspect the
installed dependency graph before adopting any new API.

## Verification

Test route binding, validation, policy denial, tenant scoping, serialized
responses, transactions, queue dispatch/after-commit behavior, retries, and
cache variation at the relevant framework boundary. Use the project's test
tools and isolated database/queue fakes where they preserve the behavior under
test; a fake cannot prove database isolation or actual worker delivery. Verify
framework upgrade changes with its major-specific upgrade guide.

Version-matched reference starting points:

- [Laravel 13 release notes](https://laravel.com/docs/13.x/releases)
- [Laravel upgrade guides](https://laravel.com/docs/13.x/upgrade)
- [Laravel authorization](https://laravel.com/docs/13.x/authorization)
- [Laravel queues](https://laravel.com/docs/13.x/queues)
- [Laravel Eloquent relationships](https://laravel.com/docs/13.x/eloquent-relationships)
