"""Focused tests for the MCP controlled task-creation adapter."""

from __future__ import annotations

import hashlib
from pathlib import Path

import pytest
import yaml
from fastmcp import Client

import harpia.adapters.mcp.server as server
import harpia.engine.use_cases.sign_task as sign_use_case
from harpia.engine import dispatcher

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"


def _write_instance(root: Path) -> None:
    marker = root / ".harpia" / "project.yml"
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(
        f"""schema_version: 2
identity:
  family_id: {FAMILY_ID}
  family_name: Example
  instance_id: {INSTANCE_ID}
  created_at: "2026-01-01T12:00:00Z"
  derived_from_instance_id: null
project:
  name: Example
stack: {{id: null, catalog_version: null}}
harnesses: [Codex]
libraries: {{agents_version: null, skills_version: null}}
""",
        encoding="utf-8",
    )


def _args(root: Path, **overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "directory": str(root),
        "task_id": "TASK-1",
        "kind": "standard",
        "objective": "Build it",
        "scope_summary": "engine",
        "module": "engine",
    }
    values.update(overrides)
    return values


@pytest.fixture
def isolated_index(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    index = tmp_path / "coordination" / "index.yml"
    monkeypatch.setattr(sign_use_case, "coordination_index_path", lambda: index)
    return index


@pytest.mark.asyncio
async def test_sign_task_creates_current_md_with_only_header(
    tmp_path: Path, isolated_index: Path
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    async with Client(server.mcp) as client:
        result = await client.call_tool("sign_task", _args(root))

    target = root / ".harpia/tasks/current.md"
    content = target.read_text(encoding="utf-8")
    assert result.data["task_id"] == "TASK-1"
    assert result.data["header"] == content
    assert result.data["outcome"] == "created"
    assert result.data["path"] == str(target.resolve())
    assert result.data["resolved_root"] == str(root.resolve())
    assert result.data["family_id"] == FAMILY_ID
    assert result.data["instance_id"] == INSTANCE_ID
    assert result.data["header_sha256"] == hashlib.sha256(
        content.encode()
    ).hexdigest()
    assert result.data["coordination"] == "registered"
    assert result.data["coordination_diagnostic"] is None
    assert result.data["previous_task_id"] is None
    assert result.data["previous_header_sha256"] is None
    assert result.data["archived_path"] is None
    header = yaml.safe_load(content.split("---", 2)[1])
    assert header["signature_version"] == 2
    assert "corrective_loop_subject" not in header


@pytest.mark.asyncio
async def test_sign_task_refuses_written_task_without_overwrite_sanitized(
    tmp_path: Path, isolated_index: Path
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    predecessor = "---\ntask_id: OLD\n---\nSENTINEL_BODY\nline\nline\nline\n"
    target.write_text(predecessor, encoding="utf-8")
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("sign_task", _args(root))
    message = str(error.value)
    assert "SENTINEL_BODY" not in message
    assert str(tmp_path) not in message
    assert target.read_text(encoding="utf-8") == predecessor


@pytest.mark.asyncio
async def test_sign_task_sanitizes_invalid_input_and_dispatch_failure(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    isolated_index: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid sign_task arguments"):
            await client.call_tool(
                "sign_task",
                _args(root, task_id=""),
            )

    def fail(_: object) -> object:
        raise RuntimeError("secret")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Task signing is temporarily unavailable"
        ) as error:
            await client.call_tool("sign_task", _args(root))
    assert "secret" not in str(error.value)


@pytest.mark.asyncio
async def test_sign_task_rejects_relative_directory_before_dispatch(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    isolated_index: Path,
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    monkeypatch.chdir(tmp_path)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("sign_task", _args("project"))  # type: ignore[arg-type]
    assert str(error.value) == "Invalid sign_task arguments"
    assert str(tmp_path) not in str(error.value)
    assert not (root / ".harpia/tasks/current.md").exists()


@pytest.mark.asyncio
async def test_sign_task_rejects_string_overwrite_without_writes(
    tmp_path: Path, isolated_index: Path
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("sign_task", _args(root, overwrite="yes"))
    assert str(error.value) == "Invalid sign_task arguments"
    assert str(tmp_path) not in str(error.value)
    assert not (root / ".harpia/tasks/current.md").exists()


@pytest.mark.asyncio
async def test_sign_task_boolean_overwrite_true_still_works(
    tmp_path: Path, isolated_index: Path
) -> None:
    root = tmp_path / "project"
    _write_instance(root)
    target = root / ".harpia/tasks/current.md"
    target.parent.mkdir(parents=True)
    target.write_text(
        "---\ntask_id: OLD\n---\nSENTINEL_BODY\nline\nline\nline\n",
        encoding="utf-8",
    )
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "sign_task", _args(root, overwrite=True)
        )
    assert result.data["outcome"] == "overwritten"
    assert "task_id: TASK-1" in target.read_text(encoding="utf-8")


@pytest.mark.asyncio
async def test_mcp_tool_descriptions_disclose_scope() -> None:
    async with Client(server.mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}

    decide = tools["decide_stack"]
    assert "Project-independent" in (decide.description or "")
    assert "decide_stack" in tools
    decide_params = decide.input_schema["properties"]
    assert set(decide_params) == {"description"}

    for name in (
        "sign_task",
        "select_gates",
        "implement_stack",
        "harpia_review_findings",
    ):
        assert "Instance-bound" in (tools[name].description or ""), name

    sign = tools["sign_task"]
    sign_description = sign.description or ""
    assert "overwrite" in sign_description
    assert "declared" in sign_description
    assert "not" in sign_description and "authenticated" in sign_description
    assert "never" in sign_description and "body" in sign_description
    sign_params = sign.input_schema["properties"]
    assert "directory" in sign_params
    assert "overwrite" in sign_params
    assert "body" not in sign_params
