from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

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
    assert data["mcp"]["servers"]["harpia"] == {
        "type": "local",
        "command": [str(tmp_path / "bin" / "harpia-mcp")],
        "protocol": "2026-07-28",
    }
    assert result.owned
    assert result.definition == {
        "type": "local",
        "command": [str(tmp_path / "bin" / "harpia-mcp")],
        "protocol": "2026-07-28",
    }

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


def test_opencode_definition_uses_default_negotiation() -> None:
    from harpia.adapters.harness.opencode import OpenCodeAdapter

    assert OpenCodeAdapter(home=Path("/tmp/isolated")).definition(
        McpServerDefinition("harpia", ("harpia-mcp",))
    ) == {
        "type": "local",
        "command": ["harpia-mcp"],
        "protocol": "2026-07-28",
    }


def test_opencode_registration_preserves_fields_without_unneeded_protocol_pin(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    expected_command = [str(tmp_path / "bin" / "harpia-mcp")]
    existing_entry = {
        "type": "local",
        "command": expected_command,
        "environment": {"TOKEN": "keep"},
        "cwd": "/srv/keep",
        "timeout": 12000,
        "enabled": False,
        "custom": {"nested": [1, 2]},
    }
    target.write_text(
        json.dumps(
            {
                "theme": "dark",
                "mcp": {
                    "servers": {
                        "harpia": existing_entry,
                        "other": {"type": "local", "command": ["other"]},
                    }
                },
                "setting": ["unrelated"],
            }
        ),
        encoding="utf-8",
    )

    adapter = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    )
    result = adapter.register(McpServerDefinition("harpia", tuple(expected_command)))

    assert result.status == "completed"
    actual = json.loads(target.read_text(encoding="utf-8"))
    assert actual["mcp"]["servers"]["harpia"] == {
        **existing_entry,
        "protocol": "2026-07-28",
    }
    assert actual["mcp"]["servers"]["other"] == {
        "type": "local",
        "command": ["other"],
    }
    assert actual["setting"] == ["unrelated"]


def test_opencode_cli_success_is_not_enough_without_matching_protocol_postcondition(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    marker = "PRIVATE_CONFIGURATION_CONTENT"

    def cli_without_entry(*args, **kwargs):
        return SimpleNamespace(returncode=0, stdout=marker, stderr="")

    result = OpenCodeAdapter(home=home, command_runner=cli_without_entry).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status != "completed"
    assert "postcondition" in result.message.lower()
    assert marker not in result.message


def test_opencode_command_failure_retains_bounded_sanitized_diagnostic(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")
    marker = "PRIVATE_STDERR_CONTENT"

    def fail_command(*args, **kwargs):
        return SimpleNamespace(returncode=1, stdout="", stderr=marker)

    result = OpenCodeAdapter(home=home, command_runner=fail_command).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "failed"
    assert "command failure" in result.message.lower()
    assert marker in result.message


def test_opencode_configuration_read_failure_has_distinct_category(
    tmp_path: Path,
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text("not-json", encoding="utf-8")

    result = OpenCodeAdapter(home=home).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert result.status == "preserved"
    assert "configuration-read failure" in result.message.lower()


def test_opencode_cli_wrong_command_is_not_reported_as_registered(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {"type": "local", "command": ["wrong-command"]}
                    }
                }
            }
        ),
        encoding="utf-8",
    )

    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status != "completed"
    document = json.loads(target.read_text(encoding="utf-8"))
    assert document["mcp"]["servers"]["harpia"]["command"] == ["wrong-command"]


def test_opencode_jsonc_cleanup_preserves_string_values_and_unrelated_entries(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    semantic_text = 'quoted "text",},] and backslash \\'
    payload = json.dumps(
        {
            "text": semantic_text,
            "nested": ["comma,}", "comma,]"],
            "mcp": {
                "servers": {
                    "harpia": {
                        "type": "local",
                        "command": ["harpia-mcp"],
                        "cwd": "/keep",
                    },
                    "other": {"type": "local", "command": ["other"]},
                }
            },
        }
    )
    payload = payload.replace('"cwd": "/keep"', '"cwd": "/keep",')
    target.write_text(
        "// Comment delimiters ,} ,] are ignored\n" + payload,
        encoding="utf-8",
    )
    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status == "completed"
    from harpia.adapters.harness.opencode import _jsonc_file_data

    document, error = _jsonc_file_data(target)
    assert error is None
    assert document is not None
    assert document["text"] == semantic_text
    assert document["nested"] == ["comma,}", "comma,]"]
    assert document["mcp"]["servers"]["harpia"]["cwd"] == "/keep"
    assert document["mcp"]["servers"]["harpia"]["protocol"] == "2026-07-28"
    assert document["mcp"]["servers"]["other"] == {
        "type": "local",
        "command": ["other"],
    }


def test_opencode_registration_keeps_matching_entry_without_write_boundary_probe(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    original = {"mcp": {"servers": {}}, "theme": "original"}
    target.write_text(json.dumps(original), encoding="utf-8")
    adapter = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: (
            target.write_text(
                json.dumps(
                    {
                        **original,
                        "mcp": {
                            "servers": {
                                "harpia": {
                                    "type": "local",
                                    "command": ["harpia-mcp"],
                                }
                            }
                        },
                    }
                ),
                encoding="utf-8",
            )
            and SimpleNamespace(returncode=0, stdout="", stderr="")
        ),
    )
    read_layers = adapter._read_layers
    calls = 0

    def concurrent_read(name):
        nonlocal calls
        calls += 1
        if calls == 3:
            changed = json.loads(target.read_text(encoding="utf-8"))
            changed["theme"] = "concurrent edit"
            target.write_text(json.dumps(changed), encoding="utf-8")
        return read_layers(name)

    adapter._read_layers = concurrent_read  # type: ignore[method-assign]
    result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status == "completed"
    assert json.loads(target.read_text(encoding="utf-8"))["theme"] == "concurrent edit"
    document = json.loads(target.read_text(encoding="utf-8"))
    assert document["mcp"]["servers"]["harpia"]["protocol"] == "2026-07-28"


def test_opencode_registration_is_idempotent_for_matching_entry_without_protocol_pin(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": ["harpia-mcp"],
                            "environment": {"KEEP": "value"},
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    original = target.read_bytes()
    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status == "completed"
    stored = json.loads(target.read_text(encoding="utf-8"))
    expected = json.loads(original.decode("utf-8"))
    expected["mcp"]["servers"]["harpia"]["protocol"] = "2026-07-28"
    assert stored == expected


def test_opencode_registration_result_is_canonical_when_preserving_entry_options(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    existing = {
        "type": "local",
        "command": ["harpia-mcp"],
        "environment": {"KEEP": "yes"},
        "cwd": "/keep",
        "timeout": 3000,
    }
    target.write_text(
        json.dumps({"mcp": {"servers": {"harpia": existing}}}),
        encoding="utf-8",
    )
    adapter = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    )

    result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))
    stored = json.loads(target.read_text(encoding="utf-8"))["mcp"]["servers"]["harpia"]

    assert result.status == "completed"
    assert result.owned
    assert stored == {**existing, "protocol": "2026-07-28"}
    assert result.definition == {
        "type": "local",
        "command": ["harpia-mcp"],
        "protocol": "2026-07-28",
    }
    assert "KEEP" not in json.dumps(result.definition)


def test_opencode_unterminated_jsonc_block_comment_fails_before_cli_rewrite(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    contents = '{"mcp":{"servers":{}}} /* unterminated ,} ] "quoted\\\\'
    target.write_text(contents, encoding="utf-8")
    calls: list[bool] = []
    adapter = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: (
            calls.append(True) or SimpleNamespace(returncode=0, stdout="", stderr="")
        ),
    )

    result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status != "completed"
    assert calls == []
    assert target.read_text(encoding="utf-8") == contents


def test_opencode_duplicate_json_object_keys_fail_closed_without_rewrite(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    duplicate_documents = (
        '{"theme":"first","theme":"second"}',
        '{"mcp":{"servers":{"harpia":{"type":"local","command":["harpia-mcp"]},'
        '"harpia":{"type":"local","command":["other"]}}}}',
    )

    def make_runner(record: list[bool]):
        def run_cli(*args, **kwargs):
            record.append(True)
            return SimpleNamespace(returncode=0, stdout="", stderr="")

        return run_cli

    for index, contents in enumerate(duplicate_documents):
        home = tmp_path / f"home-{index}"
        target = home / ".config" / "opencode" / "opencode.jsonc"
        target.parent.mkdir(parents=True)
        target.write_text(contents, encoding="utf-8")
        calls: list[bool] = []
        adapter = OpenCodeAdapter(home=home, command_runner=make_runner(calls))

        result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))

        assert result.status != "completed"
        assert calls == []
        assert target.read_text(encoding="utf-8") == contents


def test_opencode_block_comment_escaped_text_and_json_strings_are_preserved(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    preserved = 'escaped quote: " and slash: \\ plus ,} and ,]'
    document = {
        "text": preserved,
        "mcp": {"servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}},
    }
    target.write_text(
        '/* block comment has ,} ,] and escaped quote " plus slash \\\\ */\n'
        + json.dumps(document),
        encoding="utf-8",
    )
    adapter = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    )

    result = adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status == "completed"
    from harpia.adapters.harness.opencode import _jsonc_file_data

    parsed, error = _jsonc_file_data(target)
    assert error is None
    assert parsed is not None
    assert parsed["text"] == preserved
    assert parsed["mcp"]["servers"]["harpia"]["protocol"] == "2026-07-28"


def test_opencode_conflicting_entries_across_global_layers_fail_closed(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    config_dir = home / ".config" / "opencode"
    config_dir.mkdir(parents=True)
    json_path = config_dir / "opencode.json"
    jsonc_path = config_dir / "opencode.jsonc"
    json_path.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {
                            "type": "local",
                            "command": ["harpia-mcp"],
                        }
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    jsonc_path.write_text(
        json.dumps(
            {"mcp": {"servers": {"harpia": {"type": "local", "command": ["other"]}}}}
        ),
        encoding="utf-8",
    )
    original_json = json_path.read_bytes()
    original_jsonc = jsonc_path.read_bytes()

    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status == "preserved"
    assert json_path.read_bytes() == original_json
    assert jsonc_path.read_bytes() == original_jsonc


def test_opencode_unsafe_post_cli_path_fails_without_following_symlink(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    external = tmp_path / "external.json"
    external_contents = json.dumps(
        {"mcp": {"servers": {"harpia": {"command": ["untouched"]}}}}
    )
    external.write_text(external_contents, encoding="utf-8")
    target.write_text('{"mcp":{"servers":{}}}', encoding="utf-8")

    def replace_target_with_symlink(*args, **kwargs):
        target.unlink()
        target.symlink_to(external)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    result = OpenCodeAdapter(
        home=home, command_runner=replace_target_with_symlink
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status != "completed"
    assert target.is_symlink()
    assert external.read_text(encoding="utf-8") == external_contents


@pytest.mark.parametrize(
    "malformed",
    [
        '{"a":1/*c*/2}',
        '{"a":tru/*c*/e}',
        '{"a":nul/*c*/l}',
        '{"a":1//c\n2}',
    ],
)
def test_opencode_jsonc_comment_removal_cannot_fuse_tokens(
    tmp_path: Path, monkeypatch, malformed: str
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    target.write_text(malformed, encoding="utf-8")
    original = target.read_bytes()
    calls: list[bool] = []

    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: (
            calls.append(True) or SimpleNamespace(returncode=0, stdout="", stderr="")
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    assert result.status != "completed"
    assert calls == []
    assert target.read_bytes() == original


def test_opencode_registration_preserves_configuration_without_unneeded_protocol_pin(
    tmp_path: Path, monkeypatch
) -> None:

    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    target.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {"harpia": {"type": "local", "command": ["harpia-mcp"]}}
                },
                "theme": "before",
            }
        ),
        encoding="utf-8",
    )
    original_read_bytes = Path.read_bytes
    boundary_reads = 0

    def edit_at_final_pre_replace_check(path):
        nonlocal boundary_reads
        if path == target:
            boundary_reads += 1
            # The first two reads bracket parsed-layer revalidation. Inject the
            # edit at the guarded writer's final pre-replacement read.
            if boundary_reads == 3:
                changed = json.loads(target.read_text(encoding="utf-8"))
                changed["theme"] = "concurrent edit"
                target.write_text(json.dumps(changed), encoding="utf-8")
        return original_read_bytes(path)

    monkeypatch.setattr(Path, "read_bytes", edit_at_final_pre_replace_check)
    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: SimpleNamespace(
            returncode=0, stdout="", stderr=""
        ),
    ).register(McpServerDefinition("harpia", ("harpia-mcp",)))

    latest = json.loads(target.read_text(encoding="utf-8"))
    assert boundary_reads == 3
    assert result.status != "completed"
    assert latest["theme"] == "concurrent edit"


def test_opencode_previously_owned_conflicting_layers_fail_without_changes(
    tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    home = tmp_path / "home"
    config_dir = home / ".config" / "opencode"
    config_dir.mkdir(parents=True)
    json_path = config_dir / "opencode.json"
    jsonc_path = config_dir / "opencode.jsonc"
    json_path.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {"type": "local", "command": ["/old/harpia-mcp"]}
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    jsonc_path.write_text(
        json.dumps(
            {
                "mcp": {
                    "servers": {
                        "harpia": {"type": "local", "command": ["/other/harpia-mcp"]}
                    }
                }
            }
        ),
        encoding="utf-8",
    )
    before = (json_path.read_bytes(), jsonc_path.read_bytes())
    calls: list[bool] = []

    result = OpenCodeAdapter(
        home=home,
        command_runner=lambda *args, **kwargs: (
            calls.append(True) or SimpleNamespace(returncode=0, stdout="", stderr="")
        ),
    ).register(
        McpServerDefinition("harpia", ("/new/harpia-mcp",)), previously_owned=True
    )

    assert result.status == "failed"
    assert calls == []
    assert (json_path.read_bytes(), jsonc_path.read_bytes()) == before


def test_opencode_unreadable_post_cli_configuration_is_non_success(
    tmp_path: Path, monkeypatch
) -> None:
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.json"
    target.parent.mkdir(parents=True)
    cli_ran = False

    def cli(*args, **kwargs):
        nonlocal cli_ran
        cli_ran = True
        target.write_text(
            json.dumps(
                {
                    "mcp": {
                        "servers": {
                            "harpia": {"type": "local", "command": ["harpia-mcp"]}
                        }
                    }
                }
            ),
            encoding="utf-8",
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    original_read_text = Path.read_text

    def unreadable_after_cli(path, *args, **kwargs):
        if cli_ran and path == target:
            raise OSError("injected unreadable postcondition")
        return original_read_text(path, *args, **kwargs)

    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")
    monkeypatch.setattr(Path, "read_text", unreadable_after_cli)
    result = OpenCodeAdapter(home=home, command_runner=cli).register(
        McpServerDefinition("harpia", ("harpia-mcp",))
    )

    assert cli_ran
    assert result.status != "completed"
    assert "configuration-read failure" in result.message.lower()


def test_active_and_archived_opencode_task_signatures_are_valid_yaml(
    tmp_path: Path,
) -> None:
    import re
    import textwrap

    import yaml

    active_task = textwrap.dedent(
        """\
        ## Signature metadata

        ```yaml
        signature_version: 2
        task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-003
        kind: corrective
        status: active
        replacement_task: null
        ```
        """
    )
    archived_task = textwrap.dedent(
        """\
        ## Signature metadata

        ```yaml
        signature_version: 2
        task_id: HARPIA-OPENCODE-PROTOCOL-001-CORR-002
        kind: corrective
        status: deprecated
        replacement_task: .harpia/tasks/current.md
        ```

        ## Deviation report

        ### Medium

        Finding retained in archive.

        ### Low

        Finding retained in archive.
        """
    )
    active_path = tmp_path / "current.md"
    archived_path = tmp_path / "past" / "archived.md"
    archived_path.parent.mkdir()
    active_path.write_text(active_task, encoding="utf-8")
    archived_path.write_text(archived_task, encoding="utf-8")

    signatures = []
    for path in (active_path, archived_path):
        task_text = path.read_text(encoding="utf-8")
        match = re.search(
            r"## Signature metadata\s+```yaml\s+(.*?)\s+```", task_text, re.S
        )
        assert match is not None
        signatures.append(yaml.safe_load(match.group(1)))

    active_signature, archived_signature = signatures
    assert active_signature["task_id"].startswith("HARPIA-OPENCODE-PROTOCOL-001")
    assert active_signature["status"] == "active"
    assert archived_signature["task_id"].startswith("HARPIA-OPENCODE-PROTOCOL-001")
    assert archived_signature["status"] == "deprecated"
    assert archived_signature["replacement_task"] == ".harpia/tasks/current.md"
    assert "### Medium" in archived_task and "### Low" in archived_task


def test_opencode_stale_migration_preserves_edit_at_guarded_write(
    tmp_path: Path, monkeypatch
) -> None:
    import harpia.adapters.harness.opencode as opencode_module

    monkeypatch.setattr("shutil.which", lambda _: None)
    home = tmp_path / "home"
    target = home / ".config" / "opencode" / "opencode.jsonc"
    target.parent.mkdir(parents=True)
    old_command = str(tmp_path / "old" / "bin" / "harpia-mcp")
    target.write_text(
        json.dumps(
            {
                "theme": "before",
                "mcp": {
                    "servers": {"harpia": {"type": "local", "command": [old_command]}}
                },
            }
        ),
        encoding="utf-8",
    )
    original_write = opencode_module.write_json
    injected = False

    def edit_at_migration_write(path, document, **kwargs):
        nonlocal injected
        if path == target and not injected:
            injected = True
            changed = json.loads(target.read_text(encoding="utf-8"))
            changed["theme"] = "concurrent edit"
            target.write_text(json.dumps(changed), encoding="utf-8")
        return original_write(path, document, **kwargs)

    monkeypatch.setattr(opencode_module, "write_json", edit_at_migration_write)
    result = OpenCodeAdapter(home=home).register(
        McpServerDefinition("harpia", (str(tmp_path / "new" / "bin" / "harpia-mcp"),)),
        previously_owned=True,
    )

    latest = json.loads(target.read_text(encoding="utf-8"))
    assert injected
    assert result.status != "completed"
    assert latest["theme"] == "concurrent edit"
    assert latest["mcp"]["servers"]["harpia"]["command"] == [old_command]


def test_opencode_write_events_include_pid_target_and_no_config_contents(
    tmp_path: Path, monkeypatch
) -> None:
    import logging

    from harpia.logging import configure_logging

    configure_logging(managed_root=tmp_path / "logs")
    home = tmp_path / "home"
    monkeypatch.setattr("shutil.which", lambda _: "/usr/bin/opencode")

    def run_opencode(args, **kwargs):
        target = home / ".config" / "opencode" / "opencode.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(
                {
                    "mcp": {
                        "servers": {
                            "harpia": {"type": "local", "command": ["harpia-mcp"]}
                        }
                    }
                }
            )
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    adapter = OpenCodeAdapter(home=home, command_runner=run_opencode)
    adapter.register(McpServerDefinition("harpia", ("harpia-mcp",)))
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    text = (tmp_path / "logs" / "runtime" / "logs" / "harpia.log").read_text()
    assert "OpenCode config mutation started" in text
    assert "operation=delegated-registration" in text
    assert "target=opencode.json" in text and "pid=" in text
    assert "OpenCode config mutation completed" in text
    assert "harpia-mcp" not in text
