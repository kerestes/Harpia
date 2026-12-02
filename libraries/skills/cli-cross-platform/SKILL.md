---
name: cli-cross-platform
description: Builds a predictable Harpia CLI that behaves consistently on supported operating systems.
---

# Cross-platform CLI

- Use explicit command definitions; do not add a generic CLI manifest without an
  approved need.
- Convert CLI syntax into shared typed requests.
- Resolve paths with platform-aware configuration; do not assume shell syntax or
  path separators.
- Keep stdout for user-facing results and stderr for diagnostics.
- Make mutating actions explicit, preview conflicts, and avoid overwriting files
  not owned by Harpia.
- Test path handling and command behavior on supported operating systems.
