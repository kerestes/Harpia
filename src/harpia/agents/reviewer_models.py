"""Single shared reviewer-model resolution and materialized-drift reporting.

This module is the one resolution logic used by native materialization and
by the live engine/MCP resolver. Precedence is positional and single-source:
the 1st selected model goes to ``reviewer`` and the 2nd to ``reviewer-2``.
Project declarations (already harness-filtered by the caller) win outright;
installation preferences apply only when the project declares none, and are
sliced to at most two there. One selected model is shared by both reviewers;
no selected model yields explicit ``none`` semantics for both slots.

Model identifiers are deliberately not re-validated or normalized here:
live inputs arrive through the existing config validators (non-empty, no
whitespace/control), and raw materialization callers keep their established
opaque-string rendering (including YAML quoting). Case is preserved exactly
as declared. No model catalog is consulted.
"""

from __future__ import annotations

import stat
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

REVIEWER_AGENT_IDS = ("reviewer", "reviewer-2")

ReviewerModelSource = Literal["project", "installation", "none"]
ReviewerModelSemantics = Literal["distinct", "shared", "none"]
MaterializedStatus = Literal[
    "matched", "drifted", "model_absent", "absent", "unparseable"
]

_HARNESS_DIRECTORIES: dict[str, tuple[str, str]] = {
    "OpenCode": (".opencode", ".md"),
    "Codex": (".codex", ".toml"),
    "Claude Code": (".claude", ".md"),
}


@dataclass(frozen=True)
class ReviewerModelResolution:
    """Ordered reviewer pair assignment from the single shared resolver."""

    models: tuple[str | None, str | None]
    source: ReviewerModelSource
    semantics: ReviewerModelSemantics

    @property
    def reviewer_model(self) -> str | None:
        return self.models[0]

    @property
    def reviewer_2_model(self) -> str | None:
        return self.models[1]

    @property
    def by_agent_id(self) -> dict[str, str | None]:
        return dict(zip(REVIEWER_AGENT_IDS, self.models, strict=True))


def resolve_reviewer_model_assignment(
    project_models: tuple[str, ...] = (),
    installation_models: tuple[str, ...] = (),
) -> ReviewerModelResolution:
    """Resolve the reviewer pair from harness-filtered project models first.

    If the project declares any model, resolution stops there (no per-slot
    mixing with installation preferences). Otherwise installation models are
    sliced to at most two. More than two project models keep the established
    ``ValueError`` semantics of the materialization/init path.
    """
    if project_models:
        selected: tuple[str, ...] = tuple(project_models)
        source: ReviewerModelSource = "project"
        if len(selected) > 2:
            raise ValueError("Reviewer model resolution supports at most two models.")
    elif installation_models:
        selected = tuple(installation_models)[:2]
        source = "installation"
    else:
        return ReviewerModelResolution((None, None), "none", "none")
    if len(selected) == 1:
        models: tuple[str | None, str | None] = (selected[0], selected[0])
        semantics: ReviewerModelSemantics = "shared"
    else:
        models = (selected[0], selected[1])
        semantics = "shared" if models[0] == models[1] else "distinct"
    return ReviewerModelResolution(models, source, semantics)


@dataclass(frozen=True)
class MaterializedReviewerModel:
    """Parseable-or-not native evidence for one reviewer slot."""

    agent_id: str
    model: str | None
    status: MaterializedStatus


def native_reviewer_path(root: Path, harness: str, agent_id: str) -> Path:
    """Return the native reviewer definition path for ``harness`` under ``root``."""
    try:
        directory, suffix = _HARNESS_DIRECTORIES[harness]
    except KeyError as exc:
        raise ValueError(f"Unsupported selected harness: {harness}") from exc
    return root / directory / "agents" / f"{agent_id}{suffix}"


def _parse_native_model(path: Path, harness: str) -> str | None:
    """Return the declared model in a parseable native file, else raise."""
    if harness == "Codex":
        with path.open("rb") as stream:
            data = tomllib.load(stream)
        if not isinstance(data, dict):
            raise ValueError("native reviewer definition is not a table")
        model = data.get("model")
    else:
        text = path.read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            raise ValueError("native reviewer definition has no front matter")
        _start, raw, _body = text.split("---", 2)
        data = yaml.safe_load(raw)
        if not isinstance(data, dict):
            raise ValueError("native reviewer front matter is not a mapping")
        model = data.get("model")
    if model is not None and not isinstance(model, str):
        raise ValueError("native reviewer model is not a string")
    return model


def _has_symlink_parent(root: Path, path: Path) -> bool:
    """True when any native-directory component under ``root`` is a symlink."""
    current = root
    for part in path.relative_to(root).parts[:-1]:
        current = current / part
        try:
            mode = current.lstat().st_mode
        except OSError:
            return False
        if stat.S_ISLNK(mode):
            return True
    return False


def assess_materialized_models(
    root: Path,
    harness: str,
    resolved_models: tuple[str | None, str | None],
) -> tuple[MaterializedReviewerModel, ...]:
    """Compare native reviewer files under ``root`` against live resolution.

    Each slot is reported exactly: ``matched`` (parseable file agrees with
    the live model, including both absent), ``drifted`` (parseable file
    declares a model that disagrees with the live model), ``model_absent``
    (parseable file declares no model while a live model exists — decoupled
    evidence, not drift), ``absent`` (no native file), or ``unparseable``
    (present but unreadable, non-regular, symlinked, or malformed). Absent
    and unparseable evidence is reported as such and never assumed to match.
    """
    assessed: list[MaterializedReviewerModel] = []
    for agent_id, live_model in zip(REVIEWER_AGENT_IDS, resolved_models, strict=True):
        path = native_reviewer_path(root, harness, agent_id)
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            assessed.append(MaterializedReviewerModel(agent_id, None, "absent"))
            continue
        except OSError:
            assessed.append(MaterializedReviewerModel(agent_id, None, "unparseable"))
            continue
        if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
            assessed.append(MaterializedReviewerModel(agent_id, None, "unparseable"))
            continue
        if _has_symlink_parent(root, path):
            assessed.append(MaterializedReviewerModel(agent_id, None, "unparseable"))
            continue
        try:
            materialized_model = _parse_native_model(path, harness)
        except (
            OSError,
            UnicodeDecodeError,
            ValueError,
            yaml.YAMLError,
            RecursionError,
        ):
            # tomllib.TOMLDecodeError is a ValueError subclass.
            assessed.append(MaterializedReviewerModel(agent_id, None, "unparseable"))
            continue
        if materialized_model == live_model:
            status: MaterializedStatus = "matched"
        elif materialized_model is None:
            # Parseable file with no model field while a live model exists:
            # decoupled evidence, never drift. A future provider-setting
            # change stays config-only; runtime resolution picks it up.
            status = "model_absent"
        else:
            status = "drifted"
        assessed.append(MaterializedReviewerModel(agent_id, materialized_model, status))
    return tuple(assessed)


__all__ = [
    "REVIEWER_AGENT_IDS",
    "MaterializedReviewerModel",
    "MaterializedStatus",
    "ReviewerModelResolution",
    "ReviewerModelSemantics",
    "ReviewerModelSource",
    "assess_materialized_models",
    "native_reviewer_path",
    "resolve_reviewer_model_assignment",
]
