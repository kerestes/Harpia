---
name: symfony
description: Symfony guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Symfony

Symfony composes applications through a compiled dependency injection
container, HttpKernel request lifecycle, bundles, and explicit configuration.
Inspect `composer.lock`, Symfony/PHP versions, bundle registration, environment
configuration, and the container compilation/build path. The current docs
branch may describe APIs unavailable to an older project.

## Container and application boundaries

- Services are shared by default in common configurations. A shared service
  must not retain request-specific mutable state. Use an explicit scope/lifecycle
  only when supported by the installed version and worker environment.
- Constructor injection makes required dependencies visible. Use aliases and
  autowiring deliberately; when a service is missing or unexpectedly shared,
  inspect debug container output, service visibility, aliases, tags, and
  compiler passes before adding duplicate registrations.
- Keep controllers as HTTP adapters. Use the existing application/domain
  service for decisions, validators for input constraints, and voters/policies
  for resource authorization. A voter should make the access decision, not
  perform hidden mutation.
- Use events/subscribers for genuinely cross-cutting reactions. Ordinary
  business orchestration spread over event listeners can hide ordering and
  failure semantics.
- An event subscriber should declare its event-to-method mapping clearly;
  prefer a direct call for ordinary control flow that must be obvious.
- Keep configuration per environment and secrets external. Do not rely on
  `.env` development values in production or expose debug/container inspection
  endpoints in a public deployment.

## HTTP, forms, persistence, and async work

- HttpFoundation request/response objects define the transport boundary.
  Validate headers, route/query/body input, and file uploads before use; return
  stable status/error contracts and never serialize internal entities by
  accident.
- Symfony Forms can provide CSRF integration when configured. API endpoints
  have different authentication, input, and error semantics and need their own
  explicit contract.
- Doctrine entity lifecycle callbacks and listeners should not become hidden
  application workflows. Keep transaction ownership and domain invariants
  explicit; external effects do not roll back with a database transaction.
- Messenger handlers may be delivered more than once. Define idempotency,
  retries, delay, failure transport, and transaction/dispatch ordering. Do not
  add asynchronous delivery simply to avoid a slow request without an
  approved behavior change.
- A long-running worker can retain service state between messages. Reset
  request/message-specific data and avoid singleton fields that accumulate
  tenant or user context.

## Recent Symfony release status

The Symfony release page inspected on 2026-12-02 listed Symfony 8.2 as newly
released in November 2026 and Symfony 7.4 as the current LTS line; Symfony
8.1 had PHP 8.4 as its minimum and a shorter support window. These facts change
with patch releases. Select neither line by default: inspect Composer constraints,
PHP runtime, and support policy. Review deprecations across each intermediate
major/minor before upgrading, and run deprecation detection in the project's
test environment.

## Verification

Use the project's console checks, container lint/compilation, PHPUnit setup,
and integration tests. Cover service wiring, environment configuration,
validation, CSRF/auth, voter decisions, transaction outcomes, and repeated
message handling where relevant. A unit test that manually constructs a
service does not prove that the production container can autowire it.

Version-matched reference starting points:

- [Symfony documentation](https://symfony.com/doc/current/)
- [Symfony releases and support](https://symfony.com/releases)
- [Symfony deprecations](https://symfony.com/doc/current/reference/deprecations.html)
- [Symfony service container](https://symfony.com/doc/current/service_container.html)
