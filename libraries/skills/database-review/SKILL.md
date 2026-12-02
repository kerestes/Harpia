---
name: database-review
description: Provides a repeatable persistence review procedure for approved data and schema changes.
---

# Database review

Use this procedure when a task changes persistence, schema, or stored data.

- Check the approved data model, ownership, constraints, migration path, and compatibility assumptions.
- Review integrity, transaction boundaries, concurrency, retention, and recovery evidence as applicable.
- Verify that technology and version claims come from an approved plan.
- Check tests for malformed, duplicate, partial, and failure cases relevant to the contract.
- Report data-loss and rollback risks without applying changes or selecting a technology.
- Keep the review read-only and separate from implementation decisions.
