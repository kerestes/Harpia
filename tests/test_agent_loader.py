from pathlib import Path

from harpia.agents.loader import AgentLoader


def test_installed_resource_root_lookup_uses_explicit_data_directory(
    tmp_path: Path,
) -> None:
    agents = tmp_path / "libraries/agents"
    agents.mkdir(parents=True)
    (agents / "registry.yml").write_text(
        """schema_version: 1
agents:
  - id: installed-agent
    source: installed-agent.md
    exposure: delegated
    role: backend-developer
    permission_profile: implementation
    skills: []
""",
        encoding="utf-8",
    )
    (agents / "installed-agent.md").write_text(
        """---
id: installed-agent
description: Installed agent.
exposure: delegated
role: backend-developer
permission_profile: implementation
skills: []
---

# Installed agent
""",
        encoding="utf-8",
    )

    loaded = AgentLoader(tmp_path).load("installed-agent")
    assert loaded.source == agents / "installed-agent.md"
