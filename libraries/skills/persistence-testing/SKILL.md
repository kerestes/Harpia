---
name: persistence-testing
description: Verifies persistence behavior against the real storage semantics that matter, using isolated data and explicit limits on test doubles.
---

# Persistence Testing

Persistence tests should establish which storage guarantee is under test and
use an environment capable of proving it. An in-memory substitute can exercise
application decisions; it cannot prove SQL constraints, transaction behavior,
locking, migrations, or the database's query semantics.

## Match storage evidence to the claim

- Use application-level tests with a fake repository for decisions that do not
  depend on storage semantics. Keep the fake limited to the behavior the test
  needs.
- Use the actual database engine, or the project's supported disposable
  instance, when query translation, constraints, transaction boundaries,
  isolation, locking, or provider-specific behavior is material.
- Exercise the application/persistence boundary when the claim concerns
  mapping, generated queries, result ordering, pagination, or error
  translation.
- Verify schema migration behavior on an isolated database with both the
  pre-migration and post-migration states relevant to the change.
- A rollback assertion should observe persisted state after the real transaction
  boundary. A mocked transaction object cannot prove rollback.

## Isolate state and preserve safety

- Create test data with explicit ownership and cleanup. Prefer a database,
  schema, container, or temporary store dedicated to the test run.
- Never point automated tests at production, shared user data, or a sibling
  project's database. Do not use real personal data when synthetic records
  express the scenario.
- Reset state deterministically between tests; do not rely on execution order
  or cleanup performed by a different test.
- When tests run in parallel, isolate databases/schemas or use unique keys so
  tests cannot race over shared mutable records.
- Use representative boundary data for nullability, uniqueness, foreign keys,
  precision, ordering, and pagination when those constraints are relevant.

## Test integrity and concurrency

Test only the invariant being claimed. Use competing operations and a
reproducible schedule when testing locks, optimistic versions, or lost updates;
sequential calls do not prove concurrent safety. Test retries only where the
storage contract identifies a transient failure and the operation is safe to
repeat.

Migration, transaction, and concurrency design have specialized guidance in
`schema-migrations` and `transactions-and-concurrency`. This skill focuses on
constructing trustworthy persistence evidence, not prescribing a database or
test framework.

## Further reading

- [Martin Fowler: Integration Test](https://martinfowler.com/bliki/IntegrationTest.html)
- [Testcontainers](https://testcontainers.com/)
