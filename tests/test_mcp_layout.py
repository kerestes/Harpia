from pathlib import Path

# Recorded exceptions to the 450-line adapter budget are maintained in
# .harpia/context/cli_mcp_adapter_evolution.md. The set is empty: no MCP
# adapter module may exceed the budget.
EXCEPTIONS: dict[str, int] = {}

MCP_ROOT = (
    Path(__file__).resolve().parents[1] / "src" / "harpia" / "adapters" / "mcp"
)
MAX_LINES = 450


def test_mcp_modules_within_line_budget() -> None:
    modules = sorted(
        path
        for path in MCP_ROOT.rglob("*.py")
        if "__pycache__" not in path.parts
    )
    assert modules

    failures: list[str] = []
    for module in modules:
        relative = str(module.relative_to(MCP_ROOT))
        lines = len(module.read_text(encoding="utf-8").splitlines())
        limit = EXCEPTIONS.get(relative, MAX_LINES)
        if lines > limit:
            failures.append(f"{relative}: {lines} lines > {limit}")

    assert not failures, "\n".join(failures)
