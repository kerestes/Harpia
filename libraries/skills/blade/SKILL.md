---
name: blade
description: Blade guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Blade

Blade is Laravel's compiled view language. Templates should render an
authorized, purpose-built view model; keep database queries, authorization,
and business decisions in the application boundary. Inspect the installed
Laravel major and view conventions because Blade directives and component
behavior evolve with Laravel.

## Output and composition

- `{{ ... }}` is HTML-escaped. `{!! ... !!}` deliberately emits raw output and
  must not receive untrusted content. Escaping HTML does not validate URL
  schemes, JavaScript, CSS, or authorization.
- Use components for reusable pieces with explicit props, slots, and attribute
  forwarding. Avoid implicit view state that makes a component depend on
  unrelated caller variables.
- Use layouts and sections for page structure; use includes for simple partial
  rendering. Choose the simplest mechanism and pass the data the template needs
  explicitly.
- Use `@csrf` and the framework's method-spoofing conventions for forms.
  Server-side validation remains authoritative; a hidden field or disabled
  button is never access control.
- Route helpers should generate links from named routes and parameters. Verify
  user-controlled redirect destinations and generated URLs against the
  application's route contract.
- Avoid heavy PHP work in directives and view composers. Rendering should be
  predictable; repeated rendering must not duplicate writes, sends, or other
  effects.

## Security and rendered behavior

An HTML-safe value is not automatically safe in a JavaScript or URL context.
Treat `Htmlable`, custom directives, and `Js::from` as explicit context choices.
Do not pass whole ORM models when a narrow view model is sufficient; this
reduces accidental data disclosure and relation access.

Test validation errors, old input, empty states, escaping, conditional
visibility, and asset/route generation using the actual Blade environment.
Component tests should verify rendered output and interaction contracts rather
than snapshotting private compiler output.

## Laravel 13 notes (checked 2026-12-02)

Laravel 13's release notes describe expanded PHP attribute support and updated
controller/authorization and queue declarations. Blade remains presentation
syntax: these framework-level attributes do not make a Blade directive a
security boundary or authorize a rendered action. Use the Laravel 13 docs only
when the Composer lock resolves that major; verify any new directive or
component syntax against the matching framework.

Version-matched reference starting points:

- [Laravel Blade templates](https://laravel.com/docs/13.x/blade)
- [Laravel CSRF protection](https://laravel.com/docs/13.x/csrf)
- [Laravel 13 release notes](https://laravel.com/docs/13.x/releases)
