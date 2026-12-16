---
name: spring-boot
description: Spring Boot guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Spring Boot

Spring Boot supplies opinionated startup, dependency management, auto-
configuration, and operational integration around the Spring Framework. First
identify the Boot line and its dependency-management source (`spring-boot-
dependencies`, plugin/BOM, or a framework platform), plus Java release, build
plugin, starters, and overrides. Managed Spring Framework, Security, Jackson,
Hibernate, logging, and test versions form a compatibility set. Do not copy
configuration or code from a different Boot major because a property or class
name looks familiar.

## Understand the application context

- Treat auto-configuration as conditional defaults, not hidden application
  ownership. When a bean is absent or duplicated, inspect the condition
  evaluation report, classpath, properties, and user-defined beans before
  adding exclusions or another configuration class.
- For custom auto-configuration, define the
  `AutoConfiguration` registration and conditions explicitly; component
  scanning is not a substitute.
- Use component scanning for application components and explicit
  `@Configuration`/`@Bean` methods when wiring or lifecycle deserves a visible
  boundary. Keep scanning rooted narrowly; broad scans can accidentally
  register test fixtures, unrelated modules, or multiple implementations.
- Constructor injection makes required dependencies visible and allows normal
  object construction in tests. Avoid field injection and service-location via
  `ApplicationContext` unless a lifecycle/framework extension specifically
  requires it.
- Put externally configurable values in typed `@ConfigurationProperties`
  classes with validation. Separate required settings from defaults and
  distinguish missing, blank, and malformed values. Do not bind a secret into
  logs or expose the environment/configuration endpoint publicly.
- Profiles select configuration for an environment, not business behavior.
  Avoid accumulating mutually exclusive profile combinations; make the
  effective configuration testable and record production overrides outside
  source code.

## Web, persistence, and transactions

- Keep MVC/WebFlux controllers as transport translators. They bind and validate
  request data, invoke an application operation, and choose a response. Do not
  move authorization, domain rules, or multi-system orchestration into
  controllers or filters.
- Choose Servlet MVC versus WebFlux from the actual execution model and
  dependencies. A reactive controller calling blocking JDBC/JPA can block event
  loop threads; do not combine reactive types with blocking persistence without
  an explicit execution boundary.
- A `@Transactional` annotation is normally applied through a proxy. Self-
  invocation, private/final method constraints, and propagation settings can
  make an expected transaction ineffective. Place transactional behavior on
  an invoked Spring bean boundary and test rollback/commit behavior.
- Database transactions do not roll back HTTP, message, or email effects.
  Publish those effects after commit or use an explicitly designed outbox/job
  mechanism where required; retries must be idempotent.
- Keep bean scopes and lifecycle visible. A singleton bean is shared across
  requests; never store request-specific mutable state in it. Understand
  destruction callbacks and resource ownership for pools, clients, and
  scheduled tasks.

## Tests and production operation

- Use the narrowest Spring test slice that exercises the contract:
  `@WebMvcTest` for MVC translation/security filters, data slices for repository
  mapping, and a full application context only when configuration or
  integration wiring is itself under test.
- `@MockBean`/replacement mechanisms and context caching can mask missing
  wiring or make tests order-sensitive. Prefer a small real context for
  important integration boundaries and isolate external services.
- Assert HTTP status, headers, serialized body, validation errors, authorization,
  and transaction outcomes at the observable boundary.
- Actuator endpoints can expose sensitive operational data. Expose only
  approved endpoints and details, secure them independently, and distinguish
  liveness from dependency readiness.
- Use graceful shutdown and resource lifecycle facilities only after verifying
  deployment orchestration and timeout behavior. A health endpoint being green
  does not prove a background consumer or migration completed.

## Kotlin applications

This section applies to Kotlin plans only; Java plans follow the sections
above unchanged.

- Kotlin null safety ends at Java platform types. A Java API can declare a
  value the Kotlin type system presents as non-null while still returning
  `null`, so validate platform types and Java-interop values at every
  boundary instead of trusting the Kotlin type alone.
- Kotlin classes and methods are final by default. CGLIB proxies cannot
  subclass final classes, so transactional and other proxied boundaries
  need an `open` class or method; the Kotlin Spring plugin opens
  configuration classes so they can be proxied.
- Use `suspend` handler functions only when the project explicitly adopts
  Spring's coroutine support (and its dependencies) for dispatch; a
  suspend handler in a non-coroutine setup is not handled by the usual
  request pipeline.
- Data classes work as request/response DTOs, but Java bean introspection
  and Bean Validation see their accessors and nullability differently
  from Kotlin. Check validation annotations, default values, and
  deserialization against the actual Java-facing shape before relying on
  a Kotlin non-null type to reject missing or null fields.

## Recent release and compatibility notes

The official reference documentation inspected on 2026-12-02 showed Spring
Boot 4.2.0 as a current documentation line and also listed 4.1/4.0/3.5 lines.
That is a documentation/release observation, not a recommendation to upgrade.
Spring Boot 4 reorganizes framework integration and managed dependency lines;
use its migration guide and managed dependency table rather than carrying
forward a Boot 3 override. Preview JDK concurrency facilities and framework
integrations have independent maturity; a Boot release supporting a JDK does
not make every JDK preview API stable.

For any upgrade or new API, compare the project's exact Boot patch, managed
dependency versions, Java target, plugin, and migration notes. Check property
deprecations and test behavior before replacing an established setting.

Version-matched reference starting points:

- [Spring Boot 4.2 reference](https://docs.spring.io/spring-boot/reference/)
- [Spring Boot release wiki](https://github.com/spring-projects/spring-boot/wiki)
- [Spring Boot upgrade guidance](https://docs.spring.io/spring-boot/reference/upgrading/index.html)
- [Spring Boot managed dependency versions](https://docs.spring.io/spring-boot/appendix/dependency-versions/coordinates.html)
