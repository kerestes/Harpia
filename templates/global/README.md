# Global configuration

`harpia install` will create the user's global configuration using the
platform-specific directory returned by `platformdirs`. The initial config is
an example with the local Ollaya endpoint and `winnow:e4b`; users can override
it for WSL or remote hosts. It uses schema version 1, with the decider compute
target and selected harness preferences in the same document. To explicitly
disable System One in global configuration, set `decider.provider: none` and
set both `decider.endpoint_url` and `decider.model` to `null`; these fields must
remain present. This records configuration only: disabled mode makes no
provider request and does not access Jev credentials.

Provider clients make at most three total attempts for connection or
pre-transmission failures and HTTP 408, 429, and 5xx responses. Valid
`Retry-After` values are capped at five seconds per wait; otherwise waits are
0.5 seconds and then 1 second. Read timeouts and semantic failures are not
retried. Ollaya keeps its configured request timeout (120 seconds in this
template); newly generated Jev configuration uses a 30-second request timeout
and a 5-second connection timeout. Finding-review thresholds remain
provider-neutral because cross-provider calibration has not been verified.

Non-standard package installations can set
`HARPIA_DATA_DIR` to the installed `share/harpia` resource directory.

Installation must not overwrite an existing config. Configuration is
machine-local and must not be committed to a project. A pre-existing `harness.yml`
is preserved as unowned legacy content.
