# Global configuration

`harpia install` will create the user's global configuration using the
platform-specific directory returned by `platformdirs`. The initial config is
an example with the local Ollaya endpoint and `winnow:e4b`; users can override
it for WSL or remote hosts. It uses schema version 1, with the decider compute
target and selected harness preferences in the same document. To explicitly
disable System One in global configuration, set `decider.provider: none` and
set both `decider.endpoint_url` and `decider.model` to `null`; these fields must
remain present. This records configuration only: runtime and MCP handling for
`none` is a follow-up and must be implemented before the installer offers this
choice.

Non-standard package installations can set
`HARPIA_DATA_DIR` to the installed `share/harpia` resource directory.

Installation must not overwrite an existing config. Configuration is
machine-local and must not be committed to a project. A pre-existing `harness.yml`
is preserved as unowned legacy content.
