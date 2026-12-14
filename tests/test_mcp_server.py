import pytest
from fastmcp import Client

from harpia import __version__
from harpia.adapters.mcp.server import mcp
from harpia.adapters.mcp.status_catalog import get_status
from harpia.engine import dispatcher


def test_status_tool_reports_scaffold_state() -> None:
    assert get_status() == {
        "name": "harpia",
        "version": __version__,
        "status": "scaffold",
    }


@pytest.mark.asyncio
async def test_mcp_resume_findings_rejects_relative_directory(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.chdir(tmp_path)
    async with Client(mcp) as client:
        with pytest.raises(Exception) as error:
            await client.call_tool("resume_findings", {"directory": "project"})
    assert str(error.value) == "Invalid resume_findings arguments"
    assert str(tmp_path) not in str(error.value)


@pytest.mark.asyncio
async def test_mcp_status_tool_is_callable_over_in_memory_transport() -> None:
    async with Client(mcp) as client:
        result = await client.call_tool("harpia_status", {})

    assert result.data == {
        "name": "harpia",
        "version": __version__,
        "status": "scaffold",
    }


@pytest.mark.asyncio
async def test_mcp_operations_log_generic_events_without_input_or_response(
    tmp_path, monkeypatch, capsys
):
    import logging

    import harpia.adapters.mcp.server as server
    from harpia.logging import configure_logging

    monkeypatch.setenv("HARPIA_LOG_LEVEL", "INFO")
    configure_logging(managed_root=tmp_path)
    marker = "PRIVATE_MARKER_92831"
    def fail(_: object) -> object:
        raise RuntimeError(marker)

    monkeypatch.setattr(dispatcher, "dispatch", fail)
    from fastmcp.exceptions import ToolError

    with pytest.raises(ToolError):
        async with Client(server.mcp) as client:
            await client.call_tool(
                "check_stack_compatibility",
                {"category": "language", "name": marker},
            )
    logger = logging.getLogger("harpia")
    for handler in logger.handlers:
        handler.flush()
    log_text = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    captured = capsys.readouterr()
    stderr = captured.err
    assert "check_stack_compatibility started" in log_text
    assert "check_stack_compatibility failed" in log_text
    assert marker not in log_text
    assert marker not in stderr
    assert marker not in captured.out


@pytest.mark.asyncio
async def test_mcp_success_log_excludes_input_and_keeps_stdout_clean(
    tmp_path, monkeypatch, capsys
):
    import logging
    from types import SimpleNamespace

    import harpia.adapters.mcp.server as server
    from harpia.logging import configure_logging

    configure_logging(managed_root=tmp_path)
    marker = "PRIVATE_SUCCESS_MARKER_123"
    monkeypatch.setattr(
        dispatcher,
        "dispatch",
        lambda request: SimpleNamespace(
            category=request.category,
            name=marker,
            supported=False,
            canonical_id=None,
            reason=None,
        ),
    )
    async with Client(server.mcp) as client:
        result = await client.call_tool(
            "check_stack_compatibility", {"category": "language", "name": marker}
        )
    assert vars(result.data)["name"] == marker
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    log_text = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    captured = capsys.readouterr()
    assert "check_stack_compatibility completed" in log_text
    assert marker not in log_text
    assert marker not in captured.err
    assert captured.out == ""


def test_mcp_start_and_tool_events_include_safe_process_ids(tmp_path, monkeypatch):
    import logging

    import harpia.adapters.mcp.server as server
    from harpia.logging import configure_logging

    logger = configure_logging(managed_root=tmp_path)
    monkeypatch.setattr("harpia.logging.configure_logging", lambda: logger)
    monkeypatch.setattr(server.mcp, "run", lambda **kwargs: None)
    server.main()
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    text = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    assert "Starting Harpia MCP server" in text
    assert "pid=" in text and "ppid=" in text and "parent=" in text


@pytest.mark.asyncio
async def test_mcp_tool_lifecycle_has_pid_and_no_configuration_write_events(
    tmp_path, monkeypatch
):
    import logging

    from harpia.logging import configure_logging

    configure_logging(managed_root=tmp_path)
    async with Client(mcp) as client:
        await client.call_tool("harpia_status", {})
    for handler in logging.getLogger("harpia").handlers:
        handler.flush()
    text = (tmp_path / "runtime" / "logs" / "harpia.log").read_text()
    assert "harpia_status started pid=" in text
    assert "harpia_status completed pid=" in text
    assert "config mutation" not in text
