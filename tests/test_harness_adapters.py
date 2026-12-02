from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from harpia.adapters.harness import (
    ClaudeCodeAdapter,
    CodexAdapter,
    McpServerDefinition,
    OpenCodeAdapter,
    RegistrationOwnership,
    registration_digest,
)


def server(tmp_path: Path) -> McpServerDefinition:
    return McpServerDefinition("harpia", (str(tmp_path / "bin" / "harpia-mcp"),))


def test_adapters_translate_one_stdio_definition_and_preserve_other_servers(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/tool")
    home = tmp_path / "home"
    (home / ".config" / "opencode").mkdir(parents=True)
    (home / ".config" / "opencode" / "opencode.json").write_text(
        json.dumps(
            {
                "theme": "dark",
                "mcp": {"servers": {"other": {"type": "local", "command": ["other"]}}},
            }
        ),
        encoding="utf-8",
    )
    def run_opencode(args, *, env, capture_output, text, check):
        assert args == [
            "opencode",
            "mcp",
            "add",
            "harpia",
            "--global",
            "--",
            str(tmp_path / "bin" / "harpia-mcp"),
        ]
        document = json.loads(
            (home / ".config" / "opencode" / "opencode.json").read_text()
        )
        document.setdefault("mcp", {}).setdefault("servers", {})["harpia"] = {
            "type": "local",
            "command": [str(tmp_path / "bin" / "harpia-mcp")],
        }
        (home / ".config" / "opencode" / "opencode.json").write_text(
            json.dumps(document), encoding="utf-8"
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    opencode = OpenCodeAdapter(home=home, command_runner=run_opencode)
    result = opencode.register(server(tmp_path))
    assert result.status == "completed"
    data = json.loads(opencode.target.read_text())
    assert data["theme"] == "dark"
    assert data["mcp"]["servers"]["other"] == {"type": "local", "command": ["other"]}
    assert data["mcp"]["servers"]["harpia"]["type"] == "local"

    (home / ".codex").mkdir(parents=True)
    codex = CodexAdapter(home=home)
    assert codex.register(server(tmp_path)).status == "completed"
    assert "[mcp_servers.harpia]" in codex.target.read_text()

    claude = ClaudeCodeAdapter(home=home)
    assert claude.register(server(tmp_path)).status == "completed"
    assert (
        json.loads(claude.target.read_text())["mcpServers"]["harpia"]["type"] == "stdio"
    )


def test_opencode_cli_registration_accepts_jsonc_and_preserves_unrelated_settings(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    target.write_text(
        (
            "{\n"
            "  // OpenCode permits comments.\n"
            '  "theme": "dark",\n'
            '  "mcp": {\n'
            '    "servers": {\n'
            '      "other": {"type": "local", "command": ["other"]},\n'
            "    },\n"
            "  },\n"
            "}\n"
        ),
        encoding="utf-8",
    )
    calls: list[list[str]] = []

    def run_opencode(args, *, env, capture_output, text, check):
        calls.append(args)
        document = {
            "theme": "dark",
            "mcp": {
                "servers": {
                    "other": {"type": "local", "command": ["other"]},
                    "harpia": {
                        "type": "local",
                        "command": ["harpia-mcp"],
                    },
                }
            },
        }
        target.write_text(json.dumps(document), encoding="utf-8")
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    adapter = OpenCodeAdapter(home=home, command_runner=run_opencode)
    result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))
    assert result.status == "completed"
    assert calls == [
        ["opencode", "mcp", "add", "harpia", "--global", "--", "harpia-mcp"]
    ]
    document = json.loads(target.read_text(encoding="utf-8"))
    assert document["theme"] == "dark"
    assert document["mcp"]["servers"]["other"] == {
        "type": "local",
        "command": ["other"],
    }



def test_reserved_entry_is_replaced_and_idempotent(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/tool")
    home = tmp_path / "home"
    adapter = ClaudeCodeAdapter(home=home)
    adapter.target.parent.mkdir(parents=True)
    adapter.target.write_text(
        json.dumps(
            {
                "mcpServers": {
                    "harpia": {"type": "stdio", "command": "other", "args": []}
                }
            }
        ),
        encoding="utf-8",
    )
    item = server(tmp_path)
    assert adapter.register(item).status == "completed"
    assert (
        adapter.definition(item)
        == json.loads(adapter.target.read_text())["mcpServers"]["harpia"]
    )
    adapter.target.write_text(
        json.dumps({"mcpServers": {"harpia": adapter.definition(item)}}),
        encoding="utf-8",
    )
    assert adapter.register(item).status == "completed"


def test_registration_ownership_digest_is_stable(tmp_path: Path) -> None:
    item = server(tmp_path)
    definition = ClaudeCodeAdapter(home=tmp_path).definition(item)
    ownership = RegistrationOwnership.from_definition(
        harness="Claude Code", scope="user", name="harpia", definition=definition
    )
    assert ownership.sha256 == registration_digest(definition)
    assert len(ownership.sha256) == 64


def test_uninstall_removes_modified_reserved_registration_only(
    tmp_path: Path, monkeypatch
) -> None:
    home = tmp_path / "home"
    monkeypatch.setenv("HOME", str(home))
    adapter = ClaudeCodeAdapter(home=home)
    adapter.target.parent.mkdir(parents=True)
    adapter.target.write_text(
        json.dumps(
            {
                "settings": {"keep": True},
                "mcpServers": {"other": {"keep": True}, "harpia": {"modified": True}},
            }
        ),
        encoding="utf-8",
    )

    from harpia.install.uninstaller import apply_uninstall, build_uninstall_plan

    root = tmp_path / "managed"
    root.mkdir()
    plan = build_uninstall_plan(root)
    assert len(plan.registration_removable) == 1
    outcome = apply_uninstall(root, authorized=True)
    assert outcome.applied
    data = json.loads(adapter.target.read_text())
    assert data["settings"] == {"keep": True}
    assert data["mcpServers"] == {"other": {"keep": True}}
