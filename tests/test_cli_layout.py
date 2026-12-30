import ast
from pathlib import Path

# Recorded exceptions to the 450-line adapter budget are recorded in
# .harpia/context/architecture.md (supporting facts in
# .harpia/context/current_state.md). The set is empty: no CLI
# adapter module may exceed the budget.
EXCEPTIONS: dict[str, int] = {}

CLI_ROOT = (
    Path(__file__).resolve().parents[1] / "src" / "harpia" / "adapters" / "cli"
)
MAX_LINES = 450


def test_cli_modules_within_line_budget() -> None:
    modules = sorted(
        path
        for path in CLI_ROOT.rglob("*.py")
        if "__pycache__" not in path.parts
    )
    assert modules

    failures: list[str] = []
    for module in modules:
        relative = str(module.relative_to(CLI_ROOT))
        lines = len(module.read_text(encoding="utf-8").splitlines())
        limit = EXCEPTIONS.get(relative, MAX_LINES)
        if lines > limit:
            failures.append(f"{relative}: {lines} lines > {limit}")

    assert not failures, "\n".join(failures)


def test_cli_has_no_placeholder_modules() -> None:
    for path in CLI_ROOT.rglob("*.py"):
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
        assert substantive, f"Placeholder module: {path.relative_to(CLI_ROOT)}"


def test_interim_cli_modules_are_absent() -> None:
    for name in ("interactions.py", "presenters.py"):
        assert not (CLI_ROOT / name).exists(), name
