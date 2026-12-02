# Global configuration

`harpia install` will create the user's global configuration using the
platform-specific directory returned by `platformdirs`. The initial config is
an example with the local Ollaya endpoint and `winnow:e4b`; users can override
it for WSL or remote hosts. It uses schema version 1 and the Ollaya-only `decider.provider: ollaya` marker, with the decider compute
target and selected harness preferences in the same document. Non-standard
package installations can set
`HARPIA_DATA_DIR` to the installed `share/harpia` resource directory.

Installation must not overwrite an existing config. Configuration is
machine-local and must not be committed to a project. A pre-existing `harness.yml`
is preserved as unowned legacy content.
