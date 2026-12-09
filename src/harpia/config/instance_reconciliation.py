"""Pure reconciliation report for the instance derivation graph.

``reconcile_instances`` compares presented local instances (already
resolved through ``resolve_local_instance``) with a loaded coordination
index and returns a deterministic, read-only report. It performs no
writes and consults no Git state. The only filesystem access is
resolving presented locals' inputs and verifying indexed locators
through the same ``resolve_local_instance`` semantics used by the
coordination index: an indexed locator presents its identity only when
resolution lands exactly on that locator with the indexed instance ID,
so a locator whose nearest marker is invalid counts as not presenting
and never climbs to a valid ancestor. A verified live indexed locator
counts as local evidence for its node (so a node can be ``matched``
through its indexed locator alone, and a presented copy elsewhere is
``duplicate``); when several live folders evidence one node, family
views and cycle detection use the first folder in sorted locator
order as the node's effective local identity.

Category precedence is ``duplicate > moved > stale`` (then ``matched``,
then ``pending``). Edge divergence is reported separately from the
category. When the index load state is ``missing`` or ``unavailable``
the indexed data is not trusted at all: no ``stale`` (or ``moved`` /
``matched``) entries are claimed, presented locals are ``pending``
unless the same instance was presented from multiple live folders
(``duplicate``), and the report carries the load state and diagnostic.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from .coordination_index import (
    CoordinationFamily,
    CoordinationIndexLoadResult,
    CoordinationInstance,
    LoadDiagnostic,
    LoadState,
    presented_identity_at,
)
from .project_origin import LocalInstance

InstanceCategory = Literal["matched", "moved", "stale", "duplicate", "pending"]
EdgeStatus = Literal["matched", "divergent", "not_indexed"]
AnomalyKind = Literal["orphan_edge", "cycle"]

__all__ = [
    "AnomalyKind",
    "EdgeStatus",
    "InstanceCategory",
    "InstanceFamilyView",
    "InstanceReconciliationAnomaly",
    "InstanceReconciliationEntry",
    "InstanceReconciliationReport",
    "reconcile_instances",
]


@dataclass(frozen=True, slots=True)
class InstanceReconciliationEntry:
    """Reconciliation outcome for one instance node.

    ``family_id`` is the effective family: the first sorted local
    evidence's family for nodes with local evidence, otherwise the
    indexed family. The indexed and local families are also carried
    separately so a family mismatch is visible rather than silently
    absorbed. ``local_locators`` lists every live local folder for
    the instance (explicitly presented locals plus a verified live
    indexed locator), sorted; ``local_derived_from_instance_ids`` is
    aligned with it. ``edge_status`` is ``not_indexed`` when there is
    no indexed entry to compare, and also for ``stale`` nodes, which
    have no live local edge to compare against the indexed edge.
    """

    family_id: str
    instance_id: str
    category: InstanceCategory
    edge_status: EdgeStatus
    indexed_locator: str | None = None
    local_locators: tuple[str, ...] = ()
    indexed_derived_from_instance_id: str | None = None
    local_derived_from_instance_ids: tuple[str | None, ...] = ()
    indexed_family_id: str | None = None
    local_family_ids: tuple[str, ...] = ()

    @property
    def presented_locators(self) -> tuple[str, ...]:
        """Alias for ``local_locators`` (the presented live folders)."""

        return self.local_locators

    @property
    def local_locator(self) -> str | None:
        """First (sorted) local locator, or ``None`` when there is none."""

        return self.local_locators[0] if self.local_locators else None

    @property
    def local_derived_from_instance_id(self) -> str | None:
        """Derived-from of the first local locator.

        ``None`` means that local is a root when ``local_locators`` is
        non-empty; with no local evidence it means "unknown".
        """

        if not self.local_derived_from_instance_ids:
            return None
        return self.local_derived_from_instance_ids[0]

    @property
    def has_local_evidence(self) -> bool:
        return bool(self.local_locators)


@dataclass(frozen=True, slots=True)
class InstanceFamilyView:
    """Graph view of one family derived from the reported nodes.

    Roots are nodes whose effective parent is ``None`` or absent from
    the family. ``children`` is the parent -> children adjacency in
    deterministic order; parents without children are omitted.
    """

    family_id: str
    family_name: str
    instance_ids: tuple[str, ...]
    root_instance_ids: tuple[str, ...]
    children: tuple[tuple[str, tuple[str, ...]], ...] = ()

    @property
    def children_by_parent(self) -> dict[str, tuple[str, ...]]:
        return dict(self.children)


@dataclass(frozen=True, slots=True)
class InstanceReconciliationAnomaly:
    """An informational graph anomaly; never a failure of the report.

    For ``orphan_edge``, ``instance_id`` is the child and
    ``parent_instance_id`` the absent parent. For ``cycle``,
    ``cycle_instance_ids`` carries the sorted member instance IDs and
    ``instance_id`` is the smallest member.
    """

    kind: AnomalyKind
    family_id: str
    instance_id: str
    parent_instance_id: str | None = None
    cycle_instance_ids: tuple[str, ...] = ()

    @property
    def member_instance_ids(self) -> tuple[str, ...]:
        return self.cycle_instance_ids


@dataclass(frozen=True, slots=True)
class InstanceReconciliationReport:
    """Deterministic reconciliation result for one load + presented set."""

    state: LoadState
    diagnostic: LoadDiagnostic | None
    entries: tuple[InstanceReconciliationEntry, ...]
    families: tuple[InstanceFamilyView, ...]
    anomalies: tuple[InstanceReconciliationAnomaly, ...]

    @property
    def family_views(self) -> tuple[InstanceFamilyView, ...]:
        return self.families

    def find_entry(self, instance_id: str) -> InstanceReconciliationEntry | None:
        for entry in self.entries:
            if entry.instance_id == instance_id:
                return entry
        return None


def _canonical_locator(locator: str) -> str:
    try:
        return str(Path(locator).resolve(strict=False))
    except (OSError, RuntimeError):
        return locator


@dataclass(frozen=True, slots=True)
class _Node:
    entry: InstanceReconciliationEntry
    effective_parent: str | None
    family_name_candidate: str


def reconcile_instances(
    load_result: CoordinationIndexLoadResult,
    presented_locals: Iterable[LocalInstance] = (),
) -> InstanceReconciliationReport:
    """Build a pure reconciliation report; never raises on presented data.

    ``presented_locals`` are ``LocalInstance`` objects already resolved
    via ``resolve_local_instance``. Indexed locators are verified by
    resolving them the same way (see ``presented_identity_at``).
    """

    index_ok = load_result.state == "ok"
    indexed_by_instance: dict[
        str, tuple[CoordinationFamily, CoordinationInstance]
    ] = {}
    if index_ok:
        for family in load_result.index.families:
            for instance in family.instances:
                indexed_by_instance.setdefault(instance.instance_id, (family, instance))

    explicit_by_instance: dict[str, dict[str, tuple[str, LocalInstance]]] = {}
    ordered_presented = sorted(
        presented_locals,
        key=lambda local: (
            str(local.directory),
            local.identity.family_id,
            local.identity.instance_id,
            local.identity.derived_from_instance_id or "",
            local.identity.created_at,
            local.identity.family_name,
        ),
    )
    for local in ordered_presented:
        display_locator = str(local.directory)
        canonical = _canonical_locator(display_locator)
        by_canonical = explicit_by_instance.setdefault(
            local.identity.instance_id, {}
        )
        by_canonical.setdefault(canonical, (display_locator, local))

    nodes: list[_Node] = []
    all_instance_ids = sorted(set(indexed_by_instance) | set(explicit_by_instance))
    for instance_id in all_instance_ids:
        indexed_pair = indexed_by_instance.get(instance_id)
        indexed_family = indexed_pair[0] if indexed_pair else None
        indexed_entry = indexed_pair[1] if indexed_pair else None

        explicit = explicit_by_instance.get(instance_id, {})
        implicit_local: LocalInstance | None = None
        if indexed_entry is not None:
            implicit_local = presented_identity_at(
                indexed_entry.locator, indexed_entry.instance_id
            )

        evidence_by_canonical: dict[str, tuple[str, LocalInstance]] = dict(explicit)
        if implicit_local is not None:
            implicit_display = str(implicit_local.directory)
            evidence_by_canonical.setdefault(
                _canonical_locator(implicit_display),
                (implicit_display, implicit_local),
            )
        evidence = sorted(
            evidence_by_canonical.values(), key=lambda item: item[0]
        )
        local_locators = tuple(display for display, _ in evidence)
        local_derived_ids = tuple(
            local.identity.derived_from_instance_id for _, local in evidence
        )
        local_family_ids = tuple(
            sorted({local.identity.family_id for _, local in evidence})
        )

        indexed_locator = indexed_entry.locator if indexed_entry else None
        indexed_canonical = (
            _canonical_locator(indexed_locator) if indexed_locator else None
        )
        explicit_canonicals = set(explicit)
        duplicate_presented = len(explicit_canonicals) > 1
        duplicate_indexed_live = (
            indexed_entry is not None
            and implicit_local is not None
            and any(
                canonical != indexed_canonical for canonical in explicit_canonicals
            )
        )
        family_mismatch = indexed_family is not None and any(
            local.identity.family_id != indexed_family.family_id
            for _, local in evidence
        )

        if evidence:
            effective_family_id = evidence[0][1].identity.family_id
            family_name_candidate = evidence[0][1].identity.family_name
            effective_parent = evidence[0][1].identity.derived_from_instance_id
        elif indexed_family is not None and indexed_entry is not None:
            effective_family_id = indexed_family.family_id
            family_name_candidate = indexed_family.family_name
            effective_parent = indexed_entry.derived_from_instance_id
        else:  # pragma: no cover - instance IDs come from one of the two sources
            continue

        if duplicate_presented or duplicate_indexed_live:
            category: InstanceCategory = "duplicate"
        elif not index_ok or indexed_entry is None or family_mismatch:
            category = "pending"
        elif (
            explicit
            and implicit_local is None
            and all(
                canonical != indexed_canonical for canonical in explicit_canonicals
            )
        ):
            category = "moved"
        elif not explicit and implicit_local is None:
            category = "stale"
        elif evidence:
            category = "matched"
        else:  # pragma: no cover - covered by the branches above
            category = "pending"

        if indexed_entry is None or not evidence:
            # No indexed edge to compare, or (for stale nodes) no local
            # edge available to compare against the indexed edge.
            edge_status: EdgeStatus = "not_indexed"
        elif any(
            derived != indexed_entry.derived_from_instance_id
            for derived in local_derived_ids
        ):
            edge_status = "divergent"
        else:
            edge_status = "matched"

        entry = InstanceReconciliationEntry(
            family_id=effective_family_id,
            instance_id=instance_id,
            category=category,
            edge_status=edge_status,
            indexed_locator=indexed_locator,
            local_locators=local_locators,
            indexed_derived_from_instance_id=(
                indexed_entry.derived_from_instance_id if indexed_entry else None
            ),
            local_derived_from_instance_ids=local_derived_ids,
            indexed_family_id=indexed_family.family_id if indexed_family else None,
            local_family_ids=local_family_ids,
        )
        nodes.append(
            _Node(
                entry=entry,
                effective_parent=effective_parent,
                family_name_candidate=family_name_candidate,
            )
        )

    entries = tuple(
        sorted(
            (node.entry for node in nodes),
            key=lambda entry: (entry.family_id, entry.instance_id),
        )
    )
    families = _build_family_views(nodes)
    anomalies = _build_anomalies(nodes)
    return InstanceReconciliationReport(
        state=load_result.state,
        diagnostic=load_result.diagnostic,
        entries=entries,
        families=families,
        anomalies=anomalies,
    )


def _build_family_views(nodes: list[_Node]) -> tuple[InstanceFamilyView, ...]:
    by_family: dict[str, list[_Node]] = {}
    for node in nodes:
        by_family.setdefault(node.entry.family_id, []).append(node)

    views: list[InstanceFamilyView] = []
    for family_id in sorted(by_family):
        members = sorted(by_family[family_id], key=lambda node: node.entry.instance_id)
        member_ids = {node.entry.instance_id for node in members}
        roots = tuple(
            node.entry.instance_id
            for node in members
            if node.effective_parent is None
            or node.effective_parent not in member_ids
        )
        children_map: dict[str, list[str]] = {}
        for node in members:
            parent = node.effective_parent
            if parent is not None and parent in member_ids:
                children_map.setdefault(parent, []).append(node.entry.instance_id)
        children = tuple(
            (parent, tuple(sorted(children_map[parent])))
            for parent in sorted(children_map)
        )
        family_name = members[0].family_name_candidate if members else family_id
        views.append(
            InstanceFamilyView(
                family_id=family_id,
                family_name=family_name,
                instance_ids=tuple(node.entry.instance_id for node in members),
                root_instance_ids=roots,
                children=children,
            )
        )
    return tuple(views)


def _build_anomalies(nodes: list[_Node]) -> tuple[InstanceReconciliationAnomaly, ...]:
    by_instance = {node.entry.instance_id: node for node in nodes}
    anomalies: list[InstanceReconciliationAnomaly] = []

    for node in nodes:
        parent = node.effective_parent
        if parent is None:
            continue
        parent_node = by_instance.get(parent)
        if parent_node is None or parent_node.entry.family_id != node.entry.family_id:
            anomalies.append(
                InstanceReconciliationAnomaly(
                    kind="orphan_edge",
                    family_id=node.entry.family_id,
                    instance_id=node.entry.instance_id,
                    parent_instance_id=parent,
                )
            )

    parent_by_instance = {
        node.entry.instance_id: node.effective_parent for node in nodes
    }
    cycles: set[tuple[str, ...]] = set()
    for start in sorted(parent_by_instance):
        path: list[str] = []
        index_in_path: dict[str, int] = {}
        current: str | None = start
        while current is not None and current in parent_by_instance:
            if current in index_in_path:
                cycles.add(tuple(sorted(path[index_in_path[current] :])))
                break
            index_in_path[current] = len(path)
            path.append(current)
            current = parent_by_instance[current]

    for cycle in sorted(cycles):
        first_member = by_instance[cycle[0]]
        anomalies.append(
            InstanceReconciliationAnomaly(
                kind="cycle",
                family_id=first_member.entry.family_id,
                instance_id=cycle[0],
                cycle_instance_ids=cycle,
            )
        )

    anomalies.sort(
        key=lambda anomaly: (
            anomaly.family_id,
            anomaly.kind,
            anomaly.instance_id,
            anomaly.parent_instance_id or "",
            anomaly.cycle_instance_ids,
        )
    )
    return tuple(anomalies)
