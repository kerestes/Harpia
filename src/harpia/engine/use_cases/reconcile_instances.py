"""Reconcile one presented local instance's family with the index.

The presented local is resolved from the request directory, the
coordination index is loaded, and a family-scoped reconciliation
report is built: the presented set is the resolved local plus every
same-family indexed locator that still presents its identity. The
indexed evidence also preserves any cross-family indexed entry whose
instance ID matches a presented local, so a family mismatch reaches
the report with both family IDs intact; retained entries are those
touching the presented family or a presented instance ID, and other
families are neither reported (beyond that mismatch entry's indexed
metadata) nor healed. When applying, only ``moved`` locators and
divergent edges of presented instances are healed, through the
existing register/reconcile primitive. ``pending`` instances are
never auto-registered, ``stale`` entries are never deleted,
``duplicate`` entries are never rewritten, and family-mismatch
entries are never healed. The returned report reflects the post-heal
state when healing was applied; failed heal attempts are recorded on
the result with their typed outcome and diagnostic.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from harpia.config.coordination_index import (
    CoordinationFamily,
    CoordinationIndex,
    CoordinationIndexLoadResult,
    RegistrationDiagnostic,
    RegistrationOutcome,
    load_coordination_index,
    presented_identity_at,
    register_or_reconcile_local_instance,
)
from harpia.config.instance_reconciliation import (
    InstanceReconciliationEntry,
    InstanceReconciliationReport,
)
from harpia.config.instance_reconciliation import (
    reconcile_instances as build_reconciliation_report,
)
from harpia.config.paths import coordination_index_path
from harpia.config.project_origin import (
    LocalInstance,
    LocalInstanceInvalidError,
    LocalInstanceNotFoundError,
    resolve_local_instance,
)
from harpia.engine.requests import ReconcileInstancesRequest


class ReconcileInstancesError(ValueError):
    """Raised when no local instance can be presented for reconciliation."""


@dataclass(frozen=True)
class AppliedHealing:
    """One healing actually persisted by the register primitive."""

    family_id: str
    instance_id: str
    previous_locator: str | None
    new_locator: str | None
    previous_derived_from_instance_id: str | None
    new_derived_from_instance_id: str | None
    locator_healed: bool = False
    edge_healed: bool = False
    outcome: RegistrationOutcome | None = None


@dataclass(frozen=True)
class FailedHealing:
    """One heal attempt the register primitive did not persist."""

    instance_id: str
    family_id: str
    outcome: RegistrationOutcome
    diagnostic: RegistrationDiagnostic | None = None


@dataclass(frozen=True)
class ReconcileInstancesResult:
    """Post-heal (when applying) report plus the healings applied."""

    local: LocalInstance
    report: InstanceReconciliationReport
    applied_healings: tuple[AppliedHealing, ...] = ()
    failed_healings: tuple[FailedHealing, ...] = ()
    applied: bool = False


def _evidence_load_result(
    load_result: CoordinationIndexLoadResult, local: LocalInstance
) -> CoordinationIndexLoadResult:
    """Restrict an ``ok`` load to reportable indexed evidence.

    The presented local's family is included in full. Any other
    family contributes only the entries whose instance ID matches the
    presented local, preserving cross-family indexed identity for a
    family mismatch without reporting the rest of that family. Other
    load states pass through untouched.
    """

    if load_result.state != "ok":
        return load_result
    presented_family_id = local.identity.family_id
    presented_instance_id = local.identity.instance_id
    families: list[CoordinationFamily] = []
    for family in load_result.index.families:
        if family.family_id == presented_family_id:
            families.append(family)
            continue
        matching = [
            instance
            for instance in family.instances
            if instance.instance_id == presented_instance_id
        ]
        if matching:
            families.append(
                CoordinationFamily(
                    family_id=family.family_id,
                    family_name=family.family_name,
                    instances=matching,
                )
            )
    return CoordinationIndexLoadResult(
        state="ok",
        index=CoordinationIndex(schema_version=2, families=families),
        diagnostic=load_result.diagnostic,
    )


def _retain_report(
    report: InstanceReconciliationReport,
    local: LocalInstance,
    presented_instance_ids: set[str],
) -> InstanceReconciliationReport:
    """Keep only entries touching the presented family or presented IDs."""

    family_id = local.identity.family_id
    entries = tuple(
        entry
        for entry in report.entries
        if entry.family_id == family_id
        or entry.instance_id in presented_instance_ids
        or entry.indexed_family_id == family_id
        or family_id in entry.local_family_ids
    )
    if len(entries) == len(report.entries):
        return report
    retained_families = {entry.family_id for entry in entries}
    retained_ids = {entry.instance_id for entry in entries}
    return replace(
        report,
        entries=entries,
        families=tuple(
            family
            for family in report.families
            if family.family_id in retained_families
        ),
        anomalies=tuple(
            anomaly
            for anomaly in report.anomalies
            if anomaly.instance_id in retained_ids
        ),
    )


def _build_report(
    local: LocalInstance, load_result: CoordinationIndexLoadResult
) -> tuple[InstanceReconciliationReport, tuple[LocalInstance, ...]]:
    """Build the retained family report and its presented locals."""

    evidence_load = _evidence_load_result(load_result, local)
    presented = _presented_locals(local, evidence_load)
    report = build_reconciliation_report(evidence_load, presented)
    retained = _retain_report(
        report,
        local,
        {item.identity.instance_id for item in presented},
    )
    return retained, presented


def _presented_locals(
    local: LocalInstance, load_result: CoordinationIndexLoadResult
) -> tuple[LocalInstance, ...]:
    """Presented local plus evidence indexed locators still presenting."""

    presented = [local]
    seen = {(local.identity.instance_id, str(local.directory))}
    if load_result.state != "ok":
        return tuple(presented)
    for family in load_result.index.families:
        for instance in family.instances:
            resolved = presented_identity_at(
                instance.locator, instance.instance_id
            )
            if resolved is None:
                continue
            key = (resolved.identity.instance_id, str(resolved.directory))
            if key in seen:
                continue
            seen.add(key)
            presented.append(resolved)
    return tuple(presented)


def _healing_local(
    entry: InstanceReconciliationEntry,
    presented_by_key: dict[tuple[str, str], LocalInstance],
) -> LocalInstance | None:
    """Return the presented local that may heal ``entry``, if any."""

    if entry.category not in ("matched", "moved"):
        return None
    if entry.category != "moved" and entry.edge_status != "divergent":
        return None
    if entry.indexed_locator is None or entry.indexed_family_id is None:
        return None
    if entry.local_family_ids != (entry.indexed_family_id,):
        # Family mismatch (or mixed families): never heal.
        return None
    locators = list(entry.local_locators)
    if entry.category == "moved":
        locators = [
            locator
            for locator in locators
            if locator != entry.indexed_locator
        ] + [
            locator
            for locator in locators
            if locator == entry.indexed_locator
        ]
    for locator in locators:
        local = presented_by_key.get((entry.instance_id, locator))
        if local is not None:
            return local
    return None


def reconcile_instances(
    request: ReconcileInstancesRequest,
) -> ReconcileInstancesResult:
    """Reconcile the presented instance's family, optionally healing it."""

    try:
        local = resolve_local_instance(request.directory)
    except (LocalInstanceNotFoundError, LocalInstanceInvalidError) as exc:
        raise ReconcileInstancesError(str(exc)) from exc

    index_path = coordination_index_path()
    load_result = load_coordination_index(index_path)
    report, presented = _build_report(local, load_result)

    applied_healings: list[AppliedHealing] = []
    failed_healings: list[FailedHealing] = []
    final_report = report
    if request.apply and report.state == "ok":
        presented_by_key = {
            (item.identity.instance_id, str(item.directory)): item
            for item in presented
        }
        for entry in report.entries:
            candidate = _healing_local(entry, presented_by_key)
            if candidate is None:
                continue
            registration = register_or_reconcile_local_instance(
                index_path, candidate
            )
            if registration.outcome not in ("locator_healed", "edge_healed"):
                failed_healings.append(
                    FailedHealing(
                        instance_id=entry.instance_id,
                        family_id=entry.family_id,
                        outcome=registration.outcome,
                        diagnostic=registration.diagnostic,
                    )
                )
                continue
            previous_locator = entry.indexed_locator
            new_locator = str(candidate.directory)
            previous_derived = entry.indexed_derived_from_instance_id
            new_derived = candidate.identity.derived_from_instance_id
            applied_healings.append(
                AppliedHealing(
                    family_id=entry.family_id,
                    instance_id=entry.instance_id,
                    previous_locator=previous_locator,
                    new_locator=new_locator,
                    previous_derived_from_instance_id=previous_derived,
                    new_derived_from_instance_id=new_derived,
                    locator_healed=previous_locator != new_locator,
                    edge_healed=previous_derived != new_derived,
                    outcome=registration.outcome,
                )
            )
        if applied_healings or failed_healings:
            healed_load = load_coordination_index(index_path)
            final_report, _ = _build_report(local, healed_load)

    return ReconcileInstancesResult(
        local=local,
        report=final_report,
        applied_healings=tuple(applied_healings),
        failed_healings=tuple(failed_healings),
        applied=request.apply,
    )
