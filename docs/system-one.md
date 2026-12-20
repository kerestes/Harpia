# System One: local decision support

Harpia separates agent responsibilities from model identities. A project may
use different models for implementation, architecture, and independent
review. The preferred review arrangement uses different model families when
the environment makes that possible.

```text
Approved task
      |
      v
Implementation model
      |
      v
Verified changes
      |
      +-------------------+
      v                   v
Independent model A   Independent model B
      \                   /
       +-----------------+
               v
     Consolidated engineering evidence
```

System One is the bounded decision-support side of Harpia's hybrid design.
It handles small, structured questions that do not require a large model to
perform the entire engineering task. Current and developing uses include:

- catalog-backed technology discovery;
- project and context classification;
- optional gate recommendation;
- review-of-reviews and finding analysis;
- identification of missing evidence or possible scope expansion.

System Two agents handle work that requires deeper contextual reasoning,
including architecture, implementation, test design, independent review,
and the consolidation of engineering evidence.

## Current execution model

Fresh installation starts with `decider.provider: undecided`. This is a safe
pending state: endpoint, model, and authentication reference are null and no
provider client or credential lookup is performed. Configure the provider later
with `harpia systemone set`.

System One can use the configured Ollaya-compatible service or the
authenticated Jev/TypeSafe service. It can also be explicitly disabled with
`decider.provider: none`; disabled mode does not construct an HTTP client
or look up credentials, while unrelated MCP tools remain usable. Jev
credentials are resolved only through Harpia's protected local secret file
at `<platformdirs user data path>/harpia/secrets/jev` (separate from the
disposable managed installation root). Harpia does not silently switch
providers or fall back from one provider to another. The directory is
protected with mode `0700` and the credential file with mode `0600`;
unsafe, symlinked, non-regular, or incorrectly owned paths fail closed. The
file is read once per MCP process for the first Jev-backed decision request
and is reread after a process restart. There is no keyring migration,
environment fallback, or secret-management CLI.

Provider clients make at most three total attempts. They retry connection
or pre-transmission failures and HTTP 408, 429, and 5xx responses, honor a
valid `Retry-After` value up to five seconds per wait, and use
0.5-second/1-second fallback waits. Read timeouts and semantic,
authentication, validation, model, malformed-response, and state failures
are terminal. Retries can increase provider cost and latency, so
diagnostics remain sanitized and do not include credentials or response
bodies. Ollaya retains the configured request timeout (120 seconds in the
template); newly generated Jev configuration uses 30 seconds for requests
and 5 seconds for connection establishment.

Jev model discovery may return an alias while a response reports the
effective model. That behavior is preserved. The finding-review confidence
policy stays provider-neutral; current Jev and Ollaya calibration evidence
is not assumed to be equivalent.

System One may recommend or classify. It must not silently dismiss
findings, authorize implementation, approve architectural changes, or
promote tasks.

During interactive `harpia init` or `harpia dev setup`, an undecided state asks
whether to configure System One. A refusal explicitly selects `none` and
displays the `harpia systemone set` hint; it is not an implicit provider
fallback. Project-local model declarations are collected separately, while
global model preferences remain suggestions or fallback for reviewer
materialization.
