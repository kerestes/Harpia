---
name: harness-adapters
description: Converts Harpia's canonical agent and skill content into harness-specific configuration without coupling the core engine to a harness.
---

# Harness adapters

- Keep canonical agent and skill content in Harpia's libraries.
- Implement each harness adapter against that harness's documented file and
  configuration contract.
- Generate only the selected harness configuration.
- Preserve user-owned settings and preview conflicts before editing files.
- Do not claim support for a harness until its generated configuration is
  validated with a fixture or documented compatibility test.
- Keep project context under `.harpia/`; generate thin harness entrypoints that
  point to it.
