---
name: jsp
description: JSP guidance for the technology-specific design, compatibility, and failure boundaries of an approved project.
---

# JSP

Jakarta Pages (JSP) is a server-side template technology compiled into a
servlet. A JSP should render a response from an explicit request/view model;
controllers/application code own queries, authorization, and decisions.
Inspect the deployed servlet container, JSP/EL/JSTL versions, tag libraries,
view resolver, and packaging before using APIs from an online example.

## Author templates as views

- Prefer Expression Language (EL), JSTL, and approved custom tags over
  scriptlets. Scriptlets mix Java control flow with presentation, make
  escaping harder to audit, and couple templates to container compilation.
- Keep JSPs under protected view locations (for example, `WEB-INF`) so a
  browser cannot request a template source as a public file. Let the framework
  controller select the view.
- Give a view model explicit fields. EL property resolution and coercion can
  turn missing/null values into surprising output; test empty, absent, and
  invalid states rather than assuming a template expression fails loudly.
- Use context-specific output encoding. HTML text escaping is not sufficient
  for JavaScript, CSS, URL, or attribute contexts. Do not output raw user text
  or pass untrusted values to script/style blocks.
- Make data dependencies explicit. Request/session scopes are shared ambient
  state, not a substitute for a view-model contract. Keep includes and tag
  files narrowly scoped; do not use a template include to hide a database
  query.
- Build links and forms from the framework's URL/tag helpers when available.
  Preserve form field `name` attributes, server-side validation messages, and
  a correctly encoded context path.

## Tag libraries and container behavior

Tag library URIs and dependencies are resolved by the JSP container and
application packaging. A page may compile in an IDE but fail in deployment if
the taglib or Servlet/JSP API is absent or mismatched. Keep custom tags small
and deterministic; they should not silently perform writes or authorize access.

JSP templates may compile at first request or deployment depending on the
container. Compilation errors, generated servlet class errors, and tag-library
errors are operationally different; verify the deployment path, not only
source syntax. Follow error-handling conventions without returning compiler
details to users.

## Jakarta Pages 4.0 developments (checked 2026-12-02)

Jakarta Pages 4.0 is the Jakarta EE 11 release. Its specification removes
deprecated APIs and actions, including legacy `isThreadSafe`, `jsp:plugin`,
and APIs tied to the removed Servlet `SingleThreadModel`. The next 4.1 line was
shown as under development, so do not treat its draft behavior as a stable
contract.

The `javax.*` to `jakarta.*` transition is not a text-only rename: binary
compatibility, container support, tag libraries, descriptors, and transitive
dependencies must all align. Upgrade against the target container's supported
Jakarta EE generation and test JSP compilation and rendered output.

## Verification

Test view selection, HTML output/escaping, missing and empty model state,
forms/validation, link generation, and custom tag behavior through the selected
container or framework integration. A unit test of a helper cannot prove that
the JSP compiles or that the deployed tag library resolves. Avoid live writes
or security decisions from templates.

Version-matched reference starting points:

- [Jakarta Pages 4.0 specification](https://jakarta.ee/specifications/pages/4.0/)
- [Jakarta Tags specifications](https://jakarta.ee/specifications/tags/)
- [Jakarta Pages specification versions](https://jakarta.ee/specifications/pages/)
