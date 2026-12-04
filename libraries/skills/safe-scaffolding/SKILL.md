---
name: safe-scaffolding
description: Plans and applies bounded generated-file changes with deterministic previews, path containment, conflict handling, overwrite protection, and recoverable writes.
---

# Safe Scaffolding

Scaffolding materializes a known set of generated files into a target
directory. It is not a general license to edit a project or replace files that
the generator does not own. A safe scaffolder separates the description of
intended writes from their application and can explain exactly what happened
when a write fails.

This skill concerns generated-file plans and writes. It does not prescribe a
project architecture, select a technology stack, or decide which content a
generator should create.

## Represent the plan explicitly

A write plan should identify:

- The canonical target root.
- The exact relative path and intended content or source for each generated
  file.
- Whether each target is new, already generated and owned, preserved, or
  eligible for explicit replacement.
- Any required transformations and the source/version from which generated
  content came.
- The expected postcondition for each file.

Make plans deterministic: the same inputs and template versions should produce
the same target list and content. Reject duplicate target paths and conflicting
operations in one plan. Keep planning pure where possible so a preview does
not create directories or files.

## Validate paths before writing

- Resolve the root to a known directory and treat it as the containment
  boundary.
- Reject absolute targets outside the root, `..` traversal, root-as-file
  targets, duplicate targets, and invalid path types.
- Inspect lexical path components for symlinks before canonical resolution
  hides their original route. Reject symlinked parents unless the design has a
  deliberate, proven safe policy for them.
- Verify existing parents are directories and replacement targets are the
  expected regular-file type. Do not follow a symlink where a regular generated
  file is expected.
- Revalidate relevant assumptions at the write boundary. A preview is not a
  guarantee that the filesystem remains unchanged until application.
- Treat concurrent filesystem changes as a distinct risk. Path validation
  followed by a later write can have a time-of-check/time-of-use race; use
  descriptor-relative/no-follow operations or an appropriate atomic primitive
  when the threat model requires that guarantee.

## Classify conflicts and preserve ownership

For each planned target, distinguish:

- **Absent:** safe to create if the path remains absent at the write boundary.
- **Identical generated content:** report as already satisfied when content
  and ownership can be established.
- **Owned but modified:** preserve by default; replacement requires a
  deliberate policy and recoverable prior content.
- **Unowned existing file:** preserve by default. Do not infer ownership from a
  matching filename alone.
- **Unsafe target:** symlink, special file, path escape, duplicate, or
  incompatible parent; reject rather than attempting best-effort writes.

Show exact paths and the operation proposed for each conflict. A broad
overwrite flag should not silently expand the target set beyond the preview.
Ownership records, if used, must themselves be trustworthy and should not
claim files merely because they exist at expected paths.

## Apply writes with bounded recovery

- Create only planned files and necessary parent directories. Do not clean,
  recursively delete, or rewrite neighboring content.
- Prefer same-filesystem temporary files and atomic replacement where supported.
  For new files, use a no-overwrite creation primitive so a file that appears
  after planning is not silently replaced.
- Preserve the previous bytes and relevant metadata before replacing an
  existing file when rollback is promised.
- Record each created file and directory immediately after creation so partial
  application can be recovered.
- On failure, roll back only paths created by that attempt and restore only
  files it replaced. Never remove a path that has since changed type or is no
  longer demonstrably owned by the write attempt.
- Return the exact created, replaced, preserved, and recovery paths. If rollback
  itself fails, report those failures; do not claim a clean rollback.
- Define behavior for interruption or process crash. In-memory rollback cannot
  recover from every abrupt termination; use a durable journal or staged
  directory/promotion protocol only when the required guarantee justifies it.

Do not describe a series of filesystem operations as atomic unless the
implementation has a mechanism that provides that guarantee for the complete
set.

## Preview and reporting

A useful preview identifies additions, replacements, preserved conflicts,
content sources, and any action that requires user confirmation. It should be
generated from the same plan that application consumes to avoid preview/write
drift.

After application, report the actual outcome: files created, files replaced,
files preserved, paths rolled back, and paths needing manual recovery. Keep
diagnostics free of secret content and avoid dumping entire generated files
when paths and status are sufficient.

## Test scaffolding safety

Use isolated temporary roots. Test:

- root containment, traversal, absolute paths, duplicate targets, and root
  target rejection;
- symlinked parents, symlink targets, special files, and non-directory parents;
- preservation of unrelated and unowned files;
- exact replacement behavior and restoration of previous bytes/metadata;
- a target appearing between planning and writing;
- failure at each write stage, including parent creation and partial file
  application;
- rollback failures and deterministic recovery-path reporting;
- preview and application using the same target classification;
- repeated application and deterministic plan output.

Tests involving symlinks, permissions, atomic replacement, or filesystem
semantics should be run on each supported platform where those guarantees
differ. A fake filesystem cannot establish operating-system behavior.

## Related skills

- `cli-application-development` covers user-facing preview, confirmation, and
  command output.
- `cli-cross-platform` covers supported platform path behavior.
- `security-sensitive-change` and `security-review` cover filesystem trust
  boundaries and path attacks.
- `verification` covers the scope and limits of filesystem test evidence.
