"""Structural checks for the declarative technology catalog."""

from pathlib import Path

import yaml

from harpia.catalog.loader import normalize_alias

CATALOG_PATH = Path(__file__).parents[1] / "catalog" / "stacks" / "technologies.yml"


def _entries_by_namespace(catalog: dict[str, object]):
    backend = catalog["backend_languages"]
    assert isinstance(backend, list)
    yield "backend_languages", backend

    runtimes = [entry["runtime"] for entry in backend]
    yield "runtimes", runtimes
    frameworks = [framework for entry in backend for framework in entry["frameworks"]]
    yield "frameworks", frameworks

    frontend = catalog["frontend"]
    assert isinstance(frontend, dict)
    yield "rendering_modes", frontend["rendering_modes"]
    yield "frontend_technologies", frontend["technologies"]

    databases = catalog["databases"]
    assert isinstance(databases, dict)
    yield "data_models", databases["data_models"]
    yield "primary_databases", databases["primary"]
    yield "auxiliary_databases", databases["auxiliary"]


def test_catalog_aliases_are_present_and_unambiguous() -> None:
    """Aliases are declarative and cannot identify different entries in a kind."""
    with CATALOG_PATH.open(encoding="utf-8") as stream:
        catalog = yaml.safe_load(stream)

    required_aliases = {
        "java spring": "spring-boot",
        "spring": "spring-boot",
        "spring-boot": "spring-boot",
        "node": "nodejs",
        "nodejs": "nodejs",
        "node.js": "nodejs",
        "mongo": "mongodb",
        "mongodb": "mongodb",
    }
    observed: dict[str, str] = {}

    for namespace, entries in _entries_by_namespace(catalog):
        assert isinstance(entries, list)
        for entry in entries:
            assert isinstance(entry, dict)
            canonical_id = entry["id"]
            aliases = entry.get("aliases")
            assert isinstance(aliases, list), (
                f"{namespace}/{canonical_id} lacks aliases"
            )
            for alias in aliases:
                assert isinstance(alias, str)
                normalized = normalize_alias(alias)
                assert normalized
                key = f"{namespace}:{normalized}"
                previous = observed.get(key)
                assert previous is None or previous == canonical_id, (
                    f"{namespace}: alias {alias!r} maps to both "
                    f"{previous!r} and {canonical_id!r}"
                )
                observed[key] = canonical_id

    for alias, canonical_id in required_aliases.items():
        matches = [
            entry
            for namespace, entries in _entries_by_namespace(catalog)
            if namespace in {"runtimes", "frameworks", "primary_databases"}
            for entry in entries
            if entry["id"] == canonical_id
            and normalize_alias(alias)
            in {normalize_alias(item) for item in entry["aliases"]}
        ]
        assert matches, f"missing alias {alias!r} for {canonical_id!r}"
