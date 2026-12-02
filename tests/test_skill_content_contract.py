"""Content-focused contracts for catalog-linked technology skills."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_SKILLS = {"dotnet", "cpython", "nodejs", "php-runtime"}
# These exact procedure fragments were shared by the old stack-skill boilerplate.
# A skill may use a concise workflow when its subject requires it, but the
# former universal copy-and-substitute guidance must not return.
LEGACY_SHARED_TEMPLATE_FRAGMENTS = (
    "read the active task, approved architecture, and project conventions.",
    "keep the technology boundary compatible with the approved architecture.",
    "implement the smallest approved change, then run the repository's existing "
    "deterministic testing and failure-handling procedure.",
)

# Terms encode the distinct remit of each catalog-linked skill. They are semantic
# anchors, not length requirements or a required section template.
DISTINCTIVE_TERMS = {
    "java": {"jdk", "jvm", "exceptions", "generics"},
    "spring-boot": {"configurationproperties", "autoconfiguration", "actuator"},
    "jsp": {"expression language", "jstl", "escaping"},
    "csharp": {"nullable", "task", "disposable"},
    "aspnet-core-mvc": {"model binding", "antiforgery", "middleware"},
    "razor": {"encoding", "tag helper", "view component"},
    "python": {"typing", "iterator", "context manager"},
    "django": {"orm", "queryset", "csrf"},
    "django-templates": {"autoescape", "include", "template inheritance"},
    "javascript": {"promise", "event loop", "module"},
    "express": {"middleware", "router", "error handler"},
    "php": {"composer", "strict_types", "psr"},
    "symfony": {"dependency injection", "service container", "event subscriber"},
    "twig": {"autoescape", "sandbox", "macro"},
    "laravel": {"service container", "eloquent", "queue"},
    "blade": {"escaped", "component", "slot"},
    "server-rendered": {"html", "request", "progressive enhancement"},
    "client-rendered": {"hydration", "loading", "network"},
    "hybrid": {"serialization", "hydration", "cache"},
    "vanilla-web": {"semantic html", "dom", "progressive enhancement"},
    "react": {"hooks", "key", "effect"},
    "nextjs": {"app router", "server component", "cache"},
    "relational-data-modeling": {"normalization", "foreign key", "constraint"},
    "document-data-modeling": {"embedding", "reference", "atomicity"},
    "postgresql": {"mvcc", "explain", "row level security"},
    "sqlite": {"wal", "busy", "foreign key"},
    "mongodb": {"document", "index", "transaction"},
    "mysql": {"innodb", "isolation", "sql mode"},
    "redis": {"ttl", "atomic", "persistence"},
}


def test_catalog_skill_content_is_specific_and_not_placeholder_template() -> None:
    catalog = yaml.safe_load((ROOT / "catalog/stacks/technologies.yml").read_text())
    ids: set[str] = set()
    technologies = catalog["backend_languages"]
    for language in technologies:
        ids.update(language.get("skill_references", []))
        for framework in language["frameworks"]:
            ids.update(framework.get("skill_references", []))
            if framework.get("server_rendering"):
                ids.update(framework["server_rendering"].get("renderer_references", []))
    for section in (
        catalog["frontend"]["rendering_modes"],
        catalog["frontend"]["technologies"],
        catalog["databases"]["data_models"],
        catalog["databases"]["primary"],
        catalog["databases"]["auxiliary"],
    ):
        for item in section:
            ids.update(item.get("skill_references", []))

    registry = yaml.safe_load((ROOT / "libraries/skills/registry.yml").read_text())
    registered = {entry["id"]: entry for entry in registry["skills"]}
    assert ids == set(DISTINCTIVE_TERMS)
    assert not ids & RUNTIME_SKILLS
    fingerprints = {}
    for skill_id in sorted(ids):
        body = (ROOT / "libraries/skills" / skill_id / "SKILL.md").read_text().lower()
        assert registered[skill_id]["source"] == f"{skill_id}/SKILL.md"
        assert all(term in body for term in DISTINCTIVE_TERMS[skill_id]), skill_id
        assert not any(
            fragment in body for fragment in LEGACY_SHARED_TEMPLATE_FRAGMENTS
        ), skill_id
        normalized = re.sub(r"\s+", " ", body)
        fingerprints[skill_id] = normalized
    assert len(set(fingerprints.values())) == len(fingerprints)
