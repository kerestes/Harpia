---
name: express
description: Express guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# Express

Express is an ordered HTTP middleware/router pipeline. It does not prescribe
application architecture, validation, authentication, or persistence. Inspect
the installed Express major, Node engine, lockfile, app/router registration,
error middleware, proxy topology, and existing HTTP tests before changing a
route. Keep request handling as an adapter to the project's application
operations. In TypeScript services, request/response/session types are
compile-time only: when the plan selects `typescript`, its definition skill
owns compiler guidance and this skill owns the Express pipeline and runtime
behavior; typed handlers still validate every untrusted value at runtime.

## Pipeline and routing

- Register request ID/logging, parsers, security/authentication, routers,
  not-found handling, and error middleware in deliberate order. Middleware may
  end the response, mutate request state, call `next()`, or forward an error;
  forgotten `next`/response paths can hang a request.
- The centralized error handler is error middleware using the four-argument
  form `(err, req, res, next)` and
  normally follows routes. If headers are already sent, delegate rather than
  attempting to write a second response.
- Use `Router` to give a route family its own prefix and middleware. Keep
  route-specific authorization close to the route but enforce resource
  ownership in the server-side operation that loads/changes the resource.
- Validate path, query, and body values before they enter application code.
  `req.query` and `req.params` are untrusted parser output; do not let callers
  choose SQL fragments, collection names, filesystem paths, redirect targets,
  or internal URLs.
- Return stable public errors/statuses. Do not expose stack traces, connection
  strings, tokens, or internal exception messages. Log structured context while
  excluding secrets and sensitive request bodies.

## Async behavior and request lifecycle

- Express 5 forwards rejected promises from async handlers and middleware to
  error handling. Express 4 does not provide the same automatic behavior;
  follow the installed major and established wrapper/error pattern.
- In Express 5, use `async` handlers directly when rejected errors should reach
  centralized error middleware. Do not both call `next(err)` and return a
  rejected Promise for the same failure.
- A request may disconnect or time out while work continues. Propagate
  cancellation when the underlying client supports it and ensure cleanup.
  Avoid detached promises and unbounded work started from a route.
- Parsers only populate body fields for configured content types. In Express 5,
  `req.body` can be `undefined` when no body parser ran. Do not silently assume
  an empty object or trust parsed content without schema validation.
- `express.urlencoded()` defaults `extended` to `false` in Express 5. Set it
  explicitly if nested form semantics are part of the contract.

## Deployment and security

- Set `trust proxy` only to match the real trusted proxy chain. Incorrect
  settings can let client-supplied forwarding headers influence IP, protocol,
  or host decisions.
- Set parser/body limits and upload limits from approved project policy;
  unbounded parsing can exhaust memory. Ensure proxy/server timeouts and
  application timeouts cooperate.
- Express 5 `express.static()` defaults `dotfiles` to `"ignore"`; hidden
  directories such as `/.well-known` may need a narrowly scoped explicit static
  mapping. Do not enable all dotfiles globally just to restore one challenge
  path.
- Use TLS at the approved edge, secure cookies, appropriate security headers,
  and CSRF/origin protections for browser-cookie mutations. CORS is not
  authentication or authorization.
- Set cache headers only when representation and authorization vary correctly.
  Do not publicly cache user-specific responses by accident.

## Express 5 migration and current status

Express 5 was made the npm `latest` line in March 2025; the Express site showed
5.3.0 on 2026-12-02. The official v5 migration guide documents removal and
behavior changes that affect real routes:

- rejected promises are forwarded to error handling;
- path wildcards must be named and optional segments use braces;
- `req.query` is a getter with a changed default parser;
- `req.body` can be `undefined`;
- several old response signatures and `req.param()` were removed;
- static dotfiles default to ignored, and route parameter behavior differs.

Treat that list as upgrade reconnaissance, not permission to migrate. Use the
installed major's versioned docs and test the route contract before and after
an upgrade. Express 5 requires Node.js 18 or later; the project's Node version
must also be supported by its dependency graph.

## Verification

Use HTTP integration tests for middleware order, parsing, route status/headers,
validation, auth errors, redirect behavior, and error sanitization. Include
malformed/oversized inputs and failure from async middleware when relevant.
Unit tests of a handler alone do not prove router order or deployed proxy
semantics. Run the existing suite against the project's actual lockfile and
Node version.

Version-matched reference starting points:

- [Express 5 migration guide](https://expressjs.com/en/guide/migrating-5.html)
- [Express release/support announcement](https://expressjs.com/en/blog/2025-03-31-v5-1-latest-release)
- [Express security best practices](https://expressjs.com/en/advanced/best-practice-security.html)
- [Express error handling](https://expressjs.com/en/guide/error-handling/)
