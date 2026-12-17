"""Focused tests for the MCP promote_task adapter."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastmcp import Client

import harpia.adapters.mcp.server as server
from harpia.engine import dispatcher

FAMILY_ID = "fam_0123456789abcdef0123456789abcdef"
INSTANCE_ID = "inst_0123456789abcdef0123456789abcdef"

HEADER = """---
signature_version: 2
task_id: TASK-1
kind: standard
status: active
date: '2026-12-05'
module: archive
objective: Archive the completed task
scope_summary: Promotion of the signed task and findings
keywords: [archive]
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: null
verification_summary: null
source_path: null
---
# Body sentinel.
"""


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


def _setup(root: Path) -> None:
    _write_instance(root)
    current = root / ".harpia/tasks/current.md"
    current.parent.mkdir(parents=True, exist_ok=True)
    current.write_text(HEADER, encoding="utf-8")
    bundle = root / ".harpia/tasks/findings/TASK-1"
    bundle.mkdir(parents=True)
    (bundle / "reviewer.md").write_text("report\n", encoding="utf-8")


def _args(root: Path, **overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "directory": str(root),
        "status": "promoted",
        "result_summary": "Archived the task.",
        "verification_summary": "Focused tests passed.",
    }
    values.update(overrides)
    return values


def _payload(result: object) -> dict[str, object]:
    return json.loads(result.content[0].text)  # type: ignore[attr-defined]


def _tree(root: Path) -> dict[str, bytes]:
    return {
        str(path.relative_to(root)): path.read_bytes()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_symlink()
    }


@pytest.mark.asyncio
async def test_mcp_promote_task_archives_with_closed_schema(tmp_path: Path) -> None:
    root = tmp_path / "project"
    _setup(root)
    async with Client(server.mcp) as client:
        tools = {tool.name: tool for tool in await client.list_tools()}
        result = await client.call_tool("promote_task", _args(root))

    tool = tools["promote_task"]
    description = tool.description or ""
    assert "Instance-bound" in description
    assert "validates no participants" in description
    assert "never approves" in description
    assert set(tool.input_schema["properties"]) == {
        "directory",
        "status",
        "result_summary",
        "verification_summary",
        "replacement_task",
        "task_id",
    }
    schema = tool.output_schema
    assert schema["additionalProperties"] is False
    assert set(schema["properties"]) == {
        "outcome",
        "task_id",
        "family_id",
        "instance_id",
        "resolved_root",
        "archived_task_path",
        "findings_bundle_path",
        "header_sha256",
        "archived_task_sha256",
        "status",
        "archive_date",
        "participants",
    }
    archived = root / ".harpia/tasks/past/2026-12-05-TASK-1.md"
    assert _payload(result)["outcome"] == "created"
    assert _payload(result)["task_id"] == "TASK-1"
    assert _payload(result)["family_id"] == FAMILY_ID
    assert _payload(result)["instance_id"] == INSTANCE_ID
    assert _payload(result)["resolved_root"] == str(root.resolve())
    assert _payload(result)["archived_task_path"] == str(archived.resolve())
    assert _payload(result)["findings_bundle_path"] == str(
        (root / ".harpia/tasks/past/findings/TASK-1").resolve()
    )
    assert _payload(result)["status"] == "promoted"
    assert _payload(result)["archive_date"] == "2026-12-05"
    assert _payload(result)["participants"] == ["reviewer"]
    assert len(_payload(result)["header_sha256"]) == 64
    assert len(_payload(result)["archived_task_sha256"]) == 64
    assert archived.is_file()
    assert not (root / ".harpia/tasks/current.md").exists()


@pytest.mark.asyncio
async def test_mcp_promote_task_lookup_after_success_returns_receipt(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _setup(root)
    async with Client(server.mcp) as client:
        first = await client.call_tool("promote_task", _args(root))
        before = _tree(root)
        second = await client.call_tool(
            "promote_task", _args(root, task_id="TASK-1")
        )

    assert _payload(first)["outcome"] == "created"
    assert _payload(second)["outcome"] == "identical"
    assert _payload(second)["archived_task_path"] == _payload(first)[
        "archived_task_path"
    ]
    assert _payload(second)["header_sha256"] == _payload(first)["header_sha256"]
    assert _tree(root) == before


@pytest.mark.asyncio
async def test_mcp_promote_task_rejects_deprecated_without_replacement_sanitized(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _setup(root)
    current = root / ".harpia/tasks/current.md"
    original = current.read_bytes()
    async with Client(server.mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool(
                "promote_task", _args(root, status="deprecated")
            )

    message = str(error.value)
    assert "Body sentinel" not in message
    assert str(tmp_path) not in message
    assert current.read_bytes() == original
    assert not (root / ".harpia/tasks/past").exists()


@pytest.mark.asyncio
async def test_mcp_promote_task_rejects_invalid_status_and_lookup(
    tmp_path: Path,
) -> None:
    root = tmp_path / "project"
    _setup(root)
    async with Client(server.mcp) as client:
        with pytest.raises(Exception, match="Invalid promote_task arguments"):
            await client.call_tool("promote_task", _args(root, status="active"))
        with pytest.raises(Exception, match="Invalid promote_task arguments"):
            await client.call_tool(
                "promote_task", _args(root, task_id="../evil")
            )

    assert (root / ".harpia/tasks/current.md").is_file()
    assert not (root / ".harpia/tasks/past").exists()


@pytest.mark.asyncio
async def test_mcp_promote_task_sanitizes_dispatch_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "project"
    _setup(root)

    def fail(_: object) -> object:
        raise RuntimeError("secret-token-value")

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    async with Client(server.mcp) as client:
        with pytest.raises(
            Exception, match="Task promotion is temporarily unavailable"
        ) as error:
            await client.call_tool("promote_task", _args(root))

    assert "secret-token-value" not in str(error.value)
    assert (root / ".harpia/tasks/current.md").is_file()
