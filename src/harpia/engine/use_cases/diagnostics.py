"""Read-only aggregation for CLI installation and project diagnostics."""

from __future__ import annotations

import os
import shlex
import stat
from dataclasses import asdict
from typing import Any
from urllib.parse import urlsplit

import yaml

from harpia import __version__
from harpia.agents.reviewer_models import (
    REVIEWER_AGENT_IDS,
    resolve_reviewer_model_assignment,
)
from harpia.config.coordination_index import load_coordination_index
from harpia.config.global_config import UNDECIDED_HINT, GlobalConfig, global_config_path
from harpia.config.paths import (
    coordination_index_path,
    managed_installation_path,
    virtual_environment_path,
)
from harpia.config.project_origin import (
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)
from harpia.engine.requests import (
    DiagnosticsRequest,
    ReconcileInstancesRequest,
    ResolveReviewerModelsRequest,
)
from harpia.engine.use_cases.reconcile_instances import reconcile_instances
from harpia.engine.use_cases.resolve_reviewer_models import resolve_reviewer_models


def _identifier(value: str | None) -> str | None:
    """Retain opaque IDs while stripping sensitive URL components."""
    if value is None:
        return None
    if not value.lower().startswith(("http://", "https://")):
        return value
    try:
        parsed = urlsplit(value)
        if not parsed.hostname or parsed.scheme not in ("http", "https"):
            return "[redacted]"
        host = parsed.hostname
        if ":" in host:
            host = f"[{host}]"
        port = f":{parsed.port}" if parsed.port is not None else ""
        suffix = (
            "/[redacted]"
            if (
                "@" in parsed.netloc
                or parsed.path not in ("", "/")
                or "?" in value
                or "#" in value
            )
            else parsed.path
        )
        return f"{parsed.scheme}://{host}{port}{suffix}"
    except ValueError:
        return "[redacted]"


def _finding(result: dict[str, Any], code: str, severity: str, remedy: str) -> None:
    result["findings"].append({"code": code, "severity": severity, "remedy": remedy})


# Informational finding emitted whenever the resolved reviewer semantics is
# ``shared``: one model serves both reviewer slots, so the pair is not
# independent. The remedy is state-neutral for installation_only and checked.
_REVIEWERS_SHARED_REMEDY = (
    "Both reviewers share one model, so the reviewer pair is not "
    "independent; select a second distinct model for independent reviewers."
)


def _read_diagnostic_config() -> GlobalConfig:
    path = global_config_path()
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK)
    except FileNotFoundError:
        if path.is_symlink():
            raise ValueError("Dangling global configuration symlink") from None
        raise
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Unsafe global configuration file")
        with os.fdopen(fd, encoding="utf-8") as stream:
            fd = -1
            try:
                raw = yaml.safe_load(stream)
            except yaml.YAMLError as exc:
                raise ValueError("Invalid global configuration") from exc
    finally:
        if fd != -1:
            os.close(fd)
    return GlobalConfig.model_validate(raw)


def diagnostics(request: DiagnosticsRequest) -> dict[str, Any]:
    """Collect independently available facts; never perform a repair."""
    directory = request.directory.expanduser()
    if not directory.exists():
        raise ValueError("Directory does not exist")
    managed, venv = managed_installation_path(), virtual_environment_path()
    index_path = coordination_index_path()
    result: dict[str, Any] = {
        "version": __version__,
        "installation": {
            "path": str(managed),
            "present": managed.is_dir(),
            "venv_path": str(venv),
            "venv_present": venv.is_dir(),
        },
        "global_config": {"path": str(global_config_path()), "state": "not_checked"},
        "project": {"state": "not_checked"},
        "index": {"path": str(index_path), "state": "not_checked"},
        "reviewers": {"state": "not_checked"},
        "reconciliation": {"state": "not_checked"},
        "findings": [],
    }
    if request.doctor:
        from harpia.engine.use_cases.dev_setup import (
            _is_harpia_checkout,
            classify_checkout_metadata,
        )

        resolved = directory.resolve()
        if resolved.is_file():
            resolved = resolved.parent
        checkout = next(
            (
                path
                for path in (resolved, *resolved.parents)
                if _is_harpia_checkout(path)
            ),
            None,
        )
        if checkout is not None:
            snapshot = classify_checkout_metadata(checkout)
            result["developer_setup"] = {
                "root": str(checkout),
                "classification": snapshot.classification,
                "diagnostic": snapshot.diagnostic,
            }
    if not managed.is_dir():
        _finding(
            result,
            "installation_missing",
            "warning",
            "Install Harpia if a managed installation is required.",
        )
    if not venv.is_dir():
        _finding(
            result,
            "venv_missing",
            "warning",
            "Install or repair the managed environment.",
        )

    config = None
    try:
        config = _read_diagnostic_config()
    except FileNotFoundError:
        result["global_config"]["state"] = "missing"
        _finding(
            result,
            "global_config_missing",
            "error",
            "Create the global configuration through installation.",
        )
    except (ValueError, OSError, UnicodeError, RecursionError):
        result["global_config"]["state"] = "invalid"
        _finding(
            result,
            "global_config_invalid",
            "error",
            "Inspect and repair the global configuration.",
        )
    if config is not None:
        result["global_config"].update(
            {
                "state": "valid",
                "harness": {
                    "detected": list(config.harness.detected),
                    "compatible": list(config.harness.compatible),
                    "registered": list(config.harness.registered),
                    "model_preferences": [
                        _identifier(v) for v in config.harness.model_preferences
                    ],
                },
                "decider": {
                    "provider": config.decider.provider,
                    "endpoint": _identifier(config.decider.endpoint_url),
                    "model": _identifier(config.decider.model),
                    "compute_target": config.decider.compute_target,
                },
            }
        )
        if config.decider.provider == "undecided":
            result["global_config"]["decider"]["hint"] = UNDECIDED_HINT
            _finding(result, "decider_undecided", "info", UNDECIDED_HINT)

    try:
        local = resolve_local_instance(directory)
    except LocalInstanceNotFoundError:
        local = None
        result["project"]["state"] = "absent"
        _finding(
            result,
            "project_absent",
            "info",
            "Initialize a project if project diagnostics are needed.",
        )
    except (LocalInstanceInvalidError, RecursionError, ValueError):
        local = None
        result["project"]["state"] = "invalid"
        _finding(
            result,
            "project_invalid",
            "error",
            "Inspect the nearest project metadata marker.",
        )
    if local is not None:
        result["project"] = {
            "state": "valid",
            "root": str(local.directory),
            "family_id": local.family_id,
            "instance_id": local.instance_id,
            "derived_from_instance_id": local.derived_from_instance_id,
            "harnesses": list(local.metadata.harnesses),
        }

    index = load_coordination_index(index_path)
    result["index"].update({"state": index.state, "diagnostic": index.diagnostic})
    if index.state == "missing":
        _finding(
            result,
            "index_missing",
            "info",
            "Register a project when coordination is needed.",
        )
    elif index.state == "unavailable":
        _finding(
            result,
            "index_unavailable",
            "error",
            "Inspect and recover the coordination index.",
        )

    if local is None and config is not None:
        assignment = resolve_reviewer_model_assignment(
            installation_models=tuple(config.harness.model_preferences)
        )
        result["reviewers"] = {
            "state": "installation_only",
            "semantics": assignment.semantics,
            "materialized_drift": None,
            "slots": [
                {
                    "agent_id": agent_id,
                    "model": _identifier(model),
                    "source": assignment.source,
                    "materialized_model": None,
                    "materialized_status": "not_checked",
                }
                for agent_id, model in zip(
                    REVIEWER_AGENT_IDS, assignment.models, strict=True
                )
            ],
        }
        if assignment.semantics == "shared":
            _finding(
                result, "reviewers_shared", "info", _REVIEWERS_SHARED_REMEDY
            )
    elif local is not None and config is not None:
        try:
            reviewers = resolve_reviewer_models(
                ResolveReviewerModelsRequest(local.directory), global_config=config
            )
        except (ValueError, OSError):
            result["reviewers"] = {"state": "unavailable"}
            _finding(
                result,
                "reviewers_unavailable",
                "warning",
                "Inspect reviewer assignments and native definitions.",
            )
        else:
            slots = []
            for slot in reviewers.slots:
                row = asdict(slot)
                row["model"] = _identifier(row["model"])
                row["materialized_model"] = _identifier(row["materialized_model"])
                slots.append(row)
            result["reviewers"] = {
                "state": "checked",
                "semantics": reviewers.semantics,
                "materialized_drift": reviewers.materialized_drift,
                "slots": slots,
            }
            if reviewers.materialized_drift:
                _finding(
                    result,
                    "reviewer_drift",
                    "warning",
                    "Inspect the native reviewer model definitions.",
                )
            if reviewers.semantics == "shared":
                _finding(
                    result, "reviewers_shared", "info", _REVIEWERS_SHARED_REMEDY
                )

    if request.doctor and local is not None:
        try:
            reconciliation = reconcile_instances(
                ReconcileInstancesRequest(local.directory, apply=False)
            ).report
        except (ValueError, OSError):
            result["reconciliation"] = {"state": "unavailable"}
            _finding(
                result,
                "reconciliation_unavailable",
                "warning",
                "Inspect project and index metadata.",
            )
        else:
            report = asdict(reconciliation)
            # Family display names are unrestricted free text, not identifiers;
            # they can contain credentials or arbitrary untrusted content.
            for family in report["families"]:
                family.pop("family_name", None)
            result["reconciliation"] = report
            for entry in reconciliation.entries:
                if entry.category != "matched":
                    _finding(
                        result,
                        "instance_" + entry.category,
                        "warning",
                        "Inspect the family with harpia reconcile --check "
                        f"{shlex.quote(str(local.directory))}",
                    )
                if entry.edge_status == "divergent":
                    _finding(
                        result,
                        "edge_divergent",
                        "warning",
                        "Inspect the family derivation edge before reconciling.",
                    )
                if entry.indexed_family_id and any(
                    family != entry.indexed_family_id
                    for family in entry.local_family_ids
                ):
                    _finding(
                        result,
                        "family_divergent",
                        "warning",
                        "Resolve the conflicting family identity manually.",
                    )
            for anomaly in reconciliation.anomalies:
                _finding(
                    result, anomaly.kind, "info", "Inspect the family graph if needed."
                )
    return result
