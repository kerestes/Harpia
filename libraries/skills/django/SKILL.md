---
name: django
description: Django guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Django

Django is an integrated request, ORM, form, migration, template, and security
framework. Follow the project’s Django and Python versions, settings module,
database backend, installed apps, ASGI/WSGI entrypoint, and middleware ordering.
The request path is URL resolution → middleware → view → response; middleware
may transform both the request and response, and order is observable behavior.

## Views, forms, and authorization

- Keep views focused on HTTP translation and orchestration. Put reusable
  business rules in the existing application/domain owner rather than
  duplicating them in templates, signals, or model save hooks.
- Use forms or serializers as input validation boundaries. Form validation
  does not replace database constraints for invariants that must hold under
  concurrent writes.
- `Model.save()` does not automatically call `full_clean()`. Decide explicitly
  whether validation belongs in the form, application operation, model method,
  or database constraint, and make all paths preserve the same invariant.
- CSRF protection is required for cookie-authenticated mutations. Do not
  disable CSRF as a workaround for an API integration; use the approved
  authentication and request contract.
- Check object-level permissions after loading the resource when policy depends
  on its owner or state. A template-hidden button is not access control.
  Choose 403 versus 404 from the disclosure contract, not convenience.
- Keep request-specific values out of module globals and long-lived singletons.
  Middleware runs for many requests and can be sync or async depending on the
  deployed stack; do not block an async path with synchronous I/O without an
  explicit boundary.

## ORM query behavior and migrations

- QuerySets are lazy. Iterating, evaluating in a template, calling `len()`, or
  converting to `list()` can issue SQL. Avoid repeated evaluation and
  accidental N+1 access; choose `select_related` for appropriate single-valued
  relations and `prefetch_related` for collections only after understanding
  the actual access shape.
- `FETCH_PEERS` introduced in Django 6.1 can batch on-demand loading for peers
  from the same QuerySet; it may reduce common N+1 cases, while `FETCH_RAISE`
  can reveal accidental database access in performance-sensitive code. Verify
  version/backend support and query behavior before using it. It does not
  replace explicit query planning for every relationship.
- `transaction.atomic()` groups database changes, not remote API calls or
  messages. Keep transactions short, avoid network I/O inside them, and use
  after-commit/outbox patterns where an external effect must follow a committed
  change.
- Model and migration state must agree. Review generated migrations before
  applying them; constraints, data backfills, and deployment ordering can make
  a seemingly simple model change incompatible with old application versions.
- QuerySets may be re-evaluated. If a stable snapshot is required, materialize
  once deliberately; account for memory and ordering.

## Security and operations

Use Django's password/authentication primitives, signed-cookie/session
mechanisms, template autoescaping, and ORM parameterization as designed.
`mark_safe`, raw SQL, custom redirects, file uploads, and `extra()`/`RawSQL`
are explicit trust boundaries. Validate redirect destinations and uploaded
content. Keep `SECRET_KEY`, credentials, and debug diagnostics out of source
and user-visible errors.

Run deployment checks and verify `ALLOWED_HOSTS`, secure cookies, HTTPS proxy
settings, CSRF trusted origins, static/media handling, logging redaction, and
database connection lifecycle in the actual deployment environment.

## Django 6.1 developments (checked 2026-12-02)

Django 6.1 was released in August 2026. Its release notes document ORM fetch
modes, database-level `ForeignKey.on_delete` options, and the new `MAILERS`
configuration. The 6.1 notes also describe a move toward calendar versioning
and deprecations.

- Fetch modes can reduce unexpected per-instance queries or make them fail
  explicitly, but should be selected with query-count tests and an understanding
  of when data is fetched.
- Database-level delete actions execute in SQL and are more efficient for large
  graphs, but do not trigger the same Python delete signals as Django-managed
  cascades. Check signal use, backend support, and data semantics before
  switching.
- `MAILERS` supports multiple named mail backends. In 6.1, legacy `EMAIL_*`
  settings are deprecated but remain during transition; plan migration against
  the project version rather than replacing them blindly.
- Django 6.1 supports Python 3.12–3.15 (3.15 support begins in 6.1.3).
  Database minimums also changed, including PostgreSQL 15+, MySQL 8.4+, and
  SQLite 3.37+. These are release-specific facts, not Harpia stack pins.

Read each relevant version's backwards-incompatible, deprecation, and security
notes when upgrading. A current docs URL is not proof that an older project
supports a feature.

## Verification

Use the project's test runner and database configuration. Test generated SQL,
query counts when they are part of the change, transactions, CSRF, object
permissions, migrations, and rendered output at the proper boundary. SQLite
tests may not reproduce production database locking or constraint behavior.
Avoid depending on global settings mutation or test order.

Version-matched reference starting points:

- [Django 6.1 release notes](https://docs.djangoproject.com/en/6.1/releases/6.1/)
- [Django release notes and upgrade guidance](https://docs.djangoproject.com/en/6.1/releases/)
- [QuerySet API](https://docs.djangoproject.com/en/6.1/ref/models/querysets/)
- [Database transactions](https://docs.djangoproject.com/en/6.1/topics/db/transactions/)
- [Django security](https://docs.djangoproject.com/en/6.1/topics/security/)
