---
name: typescript
description: TypeScript guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# TypeScript

TypeScript is JavaScript with a compile-time type system: types are erased
at runtime and never validate data by themselves. First identify the
installed TypeScript version, the `tsconfig` chain (`extends`, `strict`
family flags, `target`/`lib`, `module`/`moduleResolution`, and options
such as `verbatimModuleSyntax` or `erasableSyntaxOnly` when set), how the
project builds (emitting `tsc`, a bundler, a framework compiler, or a
type-stripping runtime), and the declaration situation for dependencies
(`@types` alignment). Compiler options are behavior: the same source
type-checks differently under different configurations, and code written
against the newest defaults can fail an older project's configuration.

## Type system and strictness

- Treat strict-mode errors as contract signals. `any` disables checking
  everywhere it leaks, so untrusted values enter as `unknown` and are
  narrowed once at the boundary — by type guards, schemas, or
  discriminated checks — instead of being cast through `as` at each use.
  Assertion-heavy code converts compile-time safety into runtime surprise.
- Typing is structural, with known unsound corners: mutable arrays are
  covariant, so a `string[]` can flow where a read-only view was intended.
  Use `readonly` modifiers and `ReadonlyArray` deliberately where
  ownership or mutation matters, and prefer exhaustive switches over
  discriminated unions so a new variant fails compilation until handled.
- `satisfies` validates a value against a type without widening it; reach
  for it when literal fidelity matters, such as configuration objects.
  Branded primitive types (`string & { readonly __brand: unique symbol }`)
  can keep identifiers and units apart at compile time, but the brand is
  erased at runtime and enforces nothing there.
- Prefer union literal types with `const` objects in erasable contexts.
  Enums emit runtime code that type-stripping execution cannot represent
  (see below); in transform-based builds they remain a project-style
  decision, not a default.

## Modules, configuration, and runtime interop

- `module` and `moduleResolution` pairs (`bundler`, `node16`/`nodenext`,
  classic) decide extension requirements, package `exports` handling, and
  ESM/CJS interop. Mixing an ESM-assuming configuration with a CommonJS
  runtime surfaces as resolution errors at execution, not at authoring
  time in the editor. With `verbatimModuleSyntax`, types must be imported
  with `import type`, or the emitted JavaScript can reference modules
  that do not exist at runtime.
- Declaration files are contracts: keep `@types/<lib>` aligned with the
  runtime library's major version, and treat ambient `.d.ts` augmentation
  as public surface — a global declaration leaks into every consumer of
  the compilation.
- Framework compilers are not interchangeable with `tsc`. Angular adds
  strict template checking on top of the TypeScript configuration;
  React/Next.js projects mix TSX, `allowJs`, and bundler transpilation
  that may strip types without checking them. Know whether the project's
  build actually type-checks, or only transpiles, before claiming type
  safety.

## Stacks that use TypeScript

TypeScript is selected as the plan language when the project's source
language is TypeScript; the linked framework or frontend skill is
selected by its own entity, and the two compose.

- **Angular** application code is TypeScript in modern majors. When a
  plan selects `typescript` alongside `angular`, this skill owns compiler
  and configuration guidance and the `angular` skill owns framework
  behavior; strictTemplates and Angular-specific compiler checks remain
  Angular's domain.
- **React and Next.js** predominantly write TSX in new projects, with
  typed props, route, and data contracts; Next.js scaffolding is
  TypeScript-first. A JavaScript project stays a `javascript` selection;
  the frontend technology is chosen independently of the language.
- **Express and Node services** compile or bundle TypeScript to
  JavaScript for Node. Request, response, and handler types are
  compile-time only: runtime validation, authentication, and
  authorization at handlers are unchanged by typing.
- **Vue** single-file components use `lang="ts"` script blocks when the
  project adopts Vue with TypeScript; the same boundary rules apply.

In every stack, types do not replace runtime validation at API, user, or
third-party boundaries, and a type error suppressed with `any` or a
blanket assertion is a defect moved from compile time to production.

## TypeScript 6.0 developments (checked 2026-12-15)

Read this section as a bridge over training lag. A model's training may
predate the 5.8–6.0 lines, so constructs and flags described here can be
newer than training suggests, while patterns from training may rely on
defaults the installed version changed. The project's installed compiler
and configuration outrank recall.

- TypeScript 5.8 introduced `--erasableSyntaxOnly`, which errors on
  constructs that need transformation beyond erasure — enums, namespaces
  with runtime code, parameter properties — so the output is valid
  JavaScript without a transform. Projects executed by type-stripping
  runtimes live under the same constraint; match the style to the
  execution path and verify the installed version supports the flag.
- TypeScript 5.9 added support for the `import defer` syntax from the
  deferred module evaluation proposal. It is a niche feature: verify
  runtime and bundler support in the installed toolchain before using it.
- TypeScript 6.0 is the last release on the current JavaScript-based
  compiler codebase and a bridge to the planned native-speed 7.0 release.
  It modernizes defaults and deprecates older behavior, so an upgrade
  review should read its release notes rather than assuming `tsc`
  behavior is unchanged from 5.x.

## Verification

Use the project's declared type-check and build commands (`tsc --noEmit`
or the framework build that type-checks) and confirm the pipeline actually
checks types instead of only transpiling. Run the project's tests and
confirm they were discovered. Test runtime boundaries directly — typed
inputs are still untrusted at runtime — and treat new strictness or
deprecation diagnostics after an upgrade as review signals, not noise to
suppress globally.

Version-matched reference starting points:

- [TypeScript documentation](https://www.typescriptlang.org/docs/handbook/intro.html)
- [tsconfig reference](https://www.typescriptlang.org/tsconfig)
- [TypeScript 5.8 release notes](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-5-8.html)
- [TypeScript 6.0 release notes](https://www.typescriptlang.org/docs/handbook/release-notes/typescript-6-0.html)
- [TypeScript blog](https://devblogs.microsoft.com/typescript/)
