"""Bounded native materialization of the canonical independent reviewers."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from harpia.config.resources import resource_root
from harpia.scaffolding.writer import ProjectFile, ProjectWriteTransaction
from harpia.skills.materialization import (
    SkillMaterialization,
    materialize_skill_plan,
    plan_skill_materialization,
)

from .planning import ResolvedAgentPlan


@dataclass(frozen=True)
class ReviewerMaterialization:
    files: tuple[ProjectFile, ...]
    preserved: tuple[Path, ...]


def _reviewer_source(identifier: str) -> tuple[dict[str, str], str]:
    path = resource_root() / "libraries" / "agents" / f"{identifier}.md"
    try:
        source = path.read_text(encoding="utf-8")
        frontmatter, body = source.split("---", 2)[1:]
        metadata = yaml.safe_load(frontmatter)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        raise ValueError(f"Invalid or unavailable reviewer resource: {path}") from exc
    if not isinstance(metadata, dict) or metadata.get("id") != identifier:
        raise ValueError(f"Reviewer resource identifier must be {identifier!r}.")
    return metadata, body.lstrip()


def _toml_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _yaml_string(value: str) -> str:
    """Serialize an identifier as a YAML scalar while preserving its type."""
    serialized = yaml.safe_dump(value, default_flow_style=True, sort_keys=False).strip()
    return serialized.removesuffix("\n...")


def plan_reviewer_materialization(
    root: Path,
    harness: str,
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
    *,
    replace_targets: tuple[Path, ...] = (),
) -> ReviewerMaterialization:
    """Build a root-contained, no-overwrite native reviewer plan."""
    root = root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    models = project_models or installation_models
    if len(models) > 2:
        raise ValueError("Reviewer materialization supports at most two models.")
    generated: list[ProjectFile] = []
    for index, identifier in enumerate(("reviewer", "reviewer-2")):
        metadata, body = _reviewer_source(identifier)
        model = (
            models[index] if index < len(models) else (models[0] if models else None)
        )
        if harness == "OpenCode":
            path = root / ".opencode" / "agents" / f"{identifier}.md"
            lines = ["---", f"description: {metadata['description']}", "mode: subagent"]
            if model:
                lines.append(f"model: {_yaml_string(model)}")
            text = "\n".join(lines) + "\n---\n" + body
        elif harness == "Codex":
            path = root / ".codex" / "agents" / f"{identifier}.toml"
            fields = [
                f'name = "{identifier}"',
                f'description = "{_toml_string(metadata["description"])}"',
            ]
            if model:
                fields.append(f'model = "{_toml_string(model)}"')
            fields.append(f'developer_instructions = "{_toml_string(body)}"')
            text = "\n".join(fields) + "\n"
        elif harness == "Claude Code":
            path = root / ".claude" / "agents" / f"{identifier}.md"
            lines = [
                "---",
                f"name: {identifier}",
                f"description: {metadata['description']}",
            ]
            if model:
                lines.append(f"model: {_yaml_string(model)}")
            text = "\n".join(lines) + "\n---\n" + body
        else:
            raise ValueError(f"Unsupported selected harness: {harness}")
        if path.exists() or path.is_symlink():
            if path in replace_targets:
                generated.append(ProjectFile(path, text, replace_existing=True))
            continue
        generated.append(ProjectFile(path, text))
    suffix = ".toml" if harness == "Codex" else ".md"
    directory = {
        "OpenCode": ".opencode",
        "Codex": ".codex",
        "Claude Code": ".claude",
    }[harness]
    preserved = tuple(
        path
        for identifier in ("reviewer", "reviewer-2")
        for path in (root / directory / "agents" / f"{identifier}{suffix}",)
        if (path.exists() or path.is_symlink()) and path not in replace_targets
    )
    return ReviewerMaterialization(tuple(generated), preserved)


def plan_adopter_materialization(
    root: Path, harness: str, *, replace_targets: tuple[Path, ...] = ()
) -> ReviewerMaterialization:
    """Plan the selectable, inert adopter placeholder for one native harness."""
    root = root.expanduser().resolve()
    body = _agent_source_body("adopter")
    description = (
        "Inert placeholder for future repository adoption; adoption is not implemented."
    )
    if harness == "OpenCode":
        path = root / ".opencode/agents/adopter.md"
        native = f"---\ndescription: {description}\nmode: subagent\n---\n"
    elif harness == "Codex":
        path = root / ".codex/agents/adopter.toml"
        native = (
            'name = "adopter"\n'
            f'description = "{description}"\n'
            f'developer_instructions = "{_toml_string(body)}"\n'
        )
    elif harness == "Claude Code":
        path = root / ".claude/agents/adopter.md"
        native = f"---\nname: adopter\ndescription: {description}\n---\n"
    else:
        raise ValueError(f"Unsupported selected harness: {harness}")
    text = native if harness == "Codex" else native + body
    exists = path.exists() or path.is_symlink()
    if exists and path not in replace_targets:
        return ReviewerMaterialization((), (path,))
    return ReviewerMaterialization(
        (ProjectFile(path, text, replace_existing=exists),), ()
    )


def _agent_source_body(identifier: str) -> str:
    path = resource_root() / "libraries" / "agents" / f"{identifier}.md"
    source = path.read_text(encoding="utf-8")
    return source.split("---", 2)[2].lstrip()


def plan_agent_skill_materialization(
    root: Path, harness: str, agent_plan: ResolvedAgentPlan
) -> SkillMaterialization:
    """Materialize exactly the skills in one resolved agent plan."""
    if not isinstance(agent_plan, ResolvedAgentPlan):
        raise ValueError("Agent skill materialization requires a resolved agent plan")
    return plan_skill_materialization(root, harness, agent_plan.skill_plan)


def materialize_agent_skills(
    root: Path,
    harness: str,
    agent_plan: ResolvedAgentPlan,
    *,
    preview: bool = False,
) -> tuple[SkillMaterialization, ProjectWriteTransaction | None]:
    """Apply one agent's resolved skills through the bounded project writer."""
    if not isinstance(agent_plan, ResolvedAgentPlan):
        raise ValueError("Agent skill materialization requires a resolved agent plan")
    return materialize_skill_plan(root, harness, agent_plan.skill_plan, preview=preview)


__all__ = [
    "ReviewerMaterialization",
    "materialize_agent_skills",
    "plan_agent_skill_materialization",
    "plan_reviewer_materialization",
    "plan_adopter_materialization",
]
