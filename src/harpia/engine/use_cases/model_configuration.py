"""CLI model configuration over the shared reviewer resolution."""

from __future__ import annotations

import os
import stat
from pathlib import Path
from typing import Any, cast

import yaml
from pydantic import ValidationError

from harpia.agents.reviewer_models import (
    REVIEWER_AGENT_IDS,
    assess_materialized_models,
    resolve_reviewer_model_assignment,
)
from harpia.config.global_config import (
    UNDECIDED_HINT,
    GlobalConfig,
    HarnessName,
    HarnessSettings,
    global_config_path,
    save_global_config,
)
from harpia.config.project_config import AgentModelDeclaration, ProjectConfig
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)
from harpia.engine.requests import ChangeModelsRequest, ShowModelsRequest
from harpia.scaffolding.writer import (
    ProjectFile,
    ProjectWriteError,
    ProjectWritePlan,
    write_project_files,
)


class ModelRollbackIncompleteError(RuntimeError):
    """Report only the bounded local configuration recovery target."""

    def __init__(self, recovery_paths: tuple[str, ...]) -> None:
        self.recovery_paths = recovery_paths
        super().__init__("Model configuration rollback incomplete")


def _read_global() -> tuple[Path, bytes, dict[str, Any], GlobalConfig]:
    path = global_config_path().absolute()
    for parent in (path.parent, *path.parent.parents):
        if not stat.S_ISDIR(parent.stat().st_mode):
            raise ValueError("Unsafe global configuration directory")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Unsafe global configuration file")
        with os.fdopen(fd, "rb") as stream:
            fd = -1
            data = stream.read()
    finally:
        if fd != -1:
            os.close(fd)
    try:
        raw = yaml.safe_load(data)
    except yaml.YAMLError as exc:
        raise ValueError("Invalid global configuration") from exc
    # Validate exactly the snapshot being changed, not a second file read.
    config = GlobalConfig.model_validate(raw)
    return path, data, raw, config


def _selected_local_harness(instance: LocalInstance) -> str | None:
    """Return the project's single selected harness, if it declares one.

    Agent model declarations are only valid when the project selects exactly
    one harness (see ``ProjectConfig``), so a project with agents always has
    that harness; a project with none has no harness-specific declaration to
    filter or assess.
    """
    harnesses = instance.metadata.harnesses
    if len(harnesses) == 1:
        return harnesses[0]
    return None


def show_models(request: ShowModelsRequest) -> dict[str, Any]:
    _, _, _, config = _read_global()
    try:
        instance = resolve_local_instance(request.directory)
    except LocalInstanceNotFoundError:
        instance = None
    if instance is None:
        assignment = resolve_reviewer_model_assignment(
            installation_models=tuple(config.harness.model_preferences)
        )
        reviewers = [
            {"agent_id": agent, "model": model, "source": assignment.source,
             "materialized_model": None, "materialized_status": "unavailable"}
            for agent, model in zip(
                ("reviewer", "reviewer-2"), assignment.models, strict=True
            )
        ]
        semantics, drift = assignment.semantics, False
    else:
        harness = _selected_local_harness(instance)
        project_models = (
            tuple(
                declaration.model
                for declaration in instance.metadata.agents
                if declaration.agent == harness
            )
            if harness is not None
            else ()
        )
        try:
            assignment = resolve_reviewer_model_assignment(
                project_models, tuple(config.harness.model_preferences)
            )
        except ValueError as exc:
            raise ValueError("Unable to resolve reviewer models") from exc
        if harness is not None:
            materialized = assess_materialized_models(
                instance.directory, harness, assignment.models
            )
            reviewers = [
                {"agent_id": slot.agent_id, "model": model,
                 "source": assignment.source,
                 "materialized_model": slot.model,
                 "materialized_status": slot.status}
                for slot, model in zip(
                    materialized, assignment.models, strict=True
                )
            ]
            drift = any(slot.status == "drifted" for slot in materialized)
        else:
            reviewers = [
                {"agent_id": agent, "model": model, "source": assignment.source,
                 "materialized_model": None, "materialized_status": "unavailable"}
                for agent, model in zip(
                    REVIEWER_AGENT_IDS, assignment.models, strict=True
                )
            ]
            drift = False
        semantics = assignment.semantics
    output: dict[str, Any] = {
        "harness": {
            "detected": list(config.harness.detected),
            "compatible": list(config.harness.compatible),
            "registered": list(config.harness.registered),
        },
        "semantics": semantics,
        "materialized_drift": drift,
        "reviewers": reviewers,
        "decider": {"provider": config.decider.provider,
                    "endpoint": config.decider.endpoint_url,
                    "model": config.decider.model},
    }
    if config.decider.provider == "undecided":
        output["decider"]["hint"] = UNDECIDED_HINT
    if request.raw:
        output["global"] = list(config.harness.model_preferences)
        output["local"] = (
            [item.model_dump(mode="json") for item in instance.metadata.agents]
            if instance else None
        )
    return output


def change_models(request: ChangeModelsRequest) -> dict[str, Any]:
    if len(request.models) > 2:
        raise ValueError("Reviewer model resolution supports at most two models.")
    path, original, document, config = _read_global()
    try:
        HarnessSettings(
            detected=list(config.harness.detected),
            compatible=list(config.harness.compatible),
            registered=list(config.harness.registered),
            model_preferences=list(request.models),
        )
    except ValidationError as exc:
        raise ValueError("model preferences must be non-empty identifiers") from exc
    if request.scope == "global":
        before = document["harness"]["model_preferences"]
        document["harness"]["model_preferences"] = list(request.models)
        if not request.dry_run and before != list(request.models):
            save_global_config(document, path, expected_bytes=original)
    elif request.scope == "local":
        instance = resolve_local_instance(request.directory, no_follow_metadata=True)
        if instance.metadata_bytes is None:
            raise ValueError("Project configuration snapshot unavailable")
        raw = yaml.safe_load(instance.metadata_bytes)
        before = raw.get("agents", [])
        harness = _selected_local_harness(instance)
        if request.models and harness is None:
            raise ValueError("Project configuration selects no single harness")
        declarations = [
            AgentModelDeclaration(
                agent=cast(HarnessName, harness), model=model
            ).model_dump()
            for model in request.models
        ]
        raw["agents"] = declarations
        ProjectConfig.model_validate(raw)
        if not request.dry_run and before != declarations:
            replacement = yaml.safe_dump(raw, sort_keys=False)
            try:
                write_project_files(ProjectWritePlan(instance.directory, (
                    ProjectFile(
                        Path(".harpia/project.yml"), replacement,
                        replace_existing=True, expected_bytes=instance.metadata_bytes,
                    ),
                )))
            except ProjectWriteError as exc:
                if exc.recovery_paths:
                    target = instance.directory / ".harpia" / "project.yml"
                    paths = (
                        (".harpia/project.yml",)
                        if target in exc.recovery_paths else ()
                    )
                    raise ModelRollbackIncompleteError(paths) from None
                raise
    else:
        raise ValueError("Exactly one scope is required")
    after = list(request.models) if request.scope == "global" else declarations
    return {
        "scope": request.scope,
        "before": before,
        "after": after,
        "dry_run": request.dry_run,
    }
