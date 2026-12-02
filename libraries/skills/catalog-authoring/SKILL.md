---
name: catalog-authoring
description: Defines reviewable, validated stack manifests and their supported project conventions.
---

# Catalog authoring

- Add a stack only after its support scope and conventions are approved.
- Use the typed catalog model and validate every manifest at load time.
- Record language, runtime, framework, database, and required project structure
  explicitly when those facts are approved.
- Point to templates by repository-relative paths; reject paths escaping the
  catalog or template root.
- Declare generated context facts and verification commands.
- Do not execute code from YAML or treat a manifest as an authorization policy.
- Update tests and catalog documentation with schema changes.
