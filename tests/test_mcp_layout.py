import ast
from pathlib import Path

# Recorded exceptions to the 450-line adapter budget are recorded in
# .harpia/context/architecture.md (supporting facts in
# .harpia/context/current_state.md). The set is empty: no MCP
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


def test_mcp_has_no_placeholder_modules() -> None:
    for path in MCP_ROOT.rglob("*.py"):
        if path.name == "__init__.py":
            continue
        statements = ast.parse(path.read_text(encoding="utf-8")).body
        substantive = [
            node
            for node in statements
            if not isinstance(node, (ast.Import, ast.ImportFrom, ast.Pass))
            and not (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, (str, type(Ellipsis)))
            )
        ]
        assert substantive, f"Placeholder module: {path.relative_to(MCP_ROOT)}"


def test_interim_mcp_modules_are_absent() -> None:
    for name in ("schemas.py", "translator.py"):
        assert not (MCP_ROOT / name).exists(), name
