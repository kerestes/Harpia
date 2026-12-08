from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from harpia.config import paths
from harpia.install import (
    DecisionVerification,
    DryRunPlan,
    DryRunRequest,
    InstallerFlow,
    OllayaEndpoint,
    TagsResponse,
    contracts,
    flow,
    managed_installation_path,
    virtual_environment_path,
)


def test_managed_paths_use_platformdirs_canonical_location(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected = Path("/platform/config/harpia")
    monkeypatch.setitem(
        sys.modules,
        "platformdirs",
        type(
            "Platformdirs",
            (),
            {"user_config_path": lambda *args, **kwargs: expected},
        ),
    )

    assert paths.managed_installation_path() == expected
    assert paths.virtual_environment_path() == expected / ".venv"


def test_secret_path_uses_platformdirs_user_data_location(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    expected = Path("/platform/data/harpia")
    monkeypatch.setitem(
        sys.modules,
        "platformdirs",
        type(
            "Platformdirs",
            (),
            {
                "user_config_path": lambda *args, **kwargs: Path(
                    "/platform/config/harpia"
                ),
                "user_data_path": lambda *args, **kwargs: expected,
            },
        ),
    )

    assert paths.user_data_path() == expected
    assert paths.secret_directory_path() == expected / "secrets"


def test_managed_paths_keep_dependency_light_fallback(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setitem(sys.modules, "platformdirs", None)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))

    assert paths.managed_installation_path() == tmp_path / "xdg" / "harpia"
    assert paths.virtual_environment_path() == tmp_path / "xdg" / "harpia" / ".venv"


def test_secret_path_keep_dependency_light_data_fallback(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setitem(sys.modules, "platformdirs", None)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg-data"))

    assert paths.secret_directory_path() == tmp_path / "xdg-data" / "harpia" / "secrets"


def test_managed_path_fallback_defaults_to_user_config(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setitem(sys.modules, "platformdirs", None)
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)

    assert paths.managed_installation_path() == tmp_path / ".config" / "harpia"


def test_path_and_contract_imports_do_not_load_flow_or_platformdirs() -> None:
    code = """
import sys
import harpia.config.paths
import harpia.install.contracts
assert 'harpia.install.flow' not in sys.modules
assert 'platformdirs' not in sys.modules
"""
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stderr


def test_config_and_engine_sources_do_not_import_install_flow() -> None:
    root = Path(__file__).parents[1] / "src" / "harpia"
    offenders = []
    for directory in (root / "config", root / "engine"):
        for source in directory.rglob("*.py"):
            if "harpia.install.flow" in source.read_text(encoding="utf-8"):
                offenders.append(source.relative_to(root))
    assert offenders == []


def test_shared_contract_symbols_have_compatibility_reexports() -> None:
    for name in (
        "InstallError",
        "ModelPreferenceError",
        "UnsupportedHarnessError",
        "SUPPORTED_HARNESSES",
        "MAX_MODEL_PREFERENCES",
        "OllayaEndpoint",
        "TagsResponse",
        "DecisionVerification",
        "OllayaGateway",
        "validate_model_identifier",
        "validate_model_preferences",
        "validate_harness",
    ):
        assert getattr(flow, name) is getattr(contracts, name)
    assert flow.InstallerFlow is InstallerFlow
    assert flow.DryRunRequest is DryRunRequest
    assert flow.DryRunPlan is DryRunPlan
    assert managed_installation_path is paths.managed_installation_path
    assert virtual_environment_path is paths.virtual_environment_path
    assert OllayaEndpoint is contracts.OllayaEndpoint
    assert TagsResponse is contracts.TagsResponse
    assert DecisionVerification is contracts.DecisionVerification


def test_contract_parsing_is_pure(monkeypatch: pytest.MonkeyPatch) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("contract parsing must not perform I/O")

    monkeypatch.setattr("socket.create_connection", forbidden, raising=False)
    endpoint = contracts.OllayaEndpoint.from_url("https://ollaya.example.test")
    tags = contracts.TagsResponse.from_payload({"models": [{"name": "winnow:e4b"}]})
    decision = contracts.DecisionVerification.from_payload(
        {
            "answer": {"type": "choice", "value": "ready"},
            "probabilities": {"ready": 1.0},
            "total_duration": 1,
            "eval_duration": 1,
        }
    )

    assert endpoint.tags_url == "https://ollaya.example.test/api/tags"
    assert tags.models == ("winnow:e4b",)
    assert decision.answer == "ready"


@pytest.mark.parametrize(
    ("entered", "expected"),
    [
        ("100.84.71.9", "http://100.84.71.9:11435"),
        ("100.84.71.9:8080", "http://100.84.71.9:8080"),
        ("https://ollaya.example.test:8443/path/", "https://ollaya.example.test:8443/path"),
    ],
)
def test_ollaya_endpoint_normalizes_ipv4_and_preserves_url_behavior(
    entered: str, expected: str
) -> None:
    assert OllayaEndpoint.from_url(entered).base_url == expected


@pytest.mark.parametrize(
    "entered",
    [
        "localhost",
        "100.84.71",
        "999.84.71.9",
        "100.84.71.9:abc",
        "100.84.71.9:70000",
        "2001:db8::1",
        "http://[2001:db8::1]:11435",
        "https://[::1]/api",
    ],
)
def test_ollaya_endpoint_rejects_invalid_bare_inputs_and_ipv6(entered: str) -> None:
    with pytest.raises(contracts.InstallError):
        OllayaEndpoint.from_url(entered)


@pytest.mark.parametrize(
    "entered",
    ["http://2001:db8::1", "http://2001:db8::1:8080"],
)
def test_ollaya_endpoint_rejects_unbracketed_ipv6_url_authority(entered: str) -> None:
    with pytest.raises(contracts.InstallError):
        OllayaEndpoint.from_url(entered)


def test_ollaya_endpoint_rejects_unicode_decimal_bare_port() -> None:
    with pytest.raises(contracts.InstallError):
        OllayaEndpoint.from_url("100.84.71.9:١١٤٣٥")


def test_ollaya_endpoint_unsupported_scheme_uses_absolute_url_diagnostic() -> None:
    with pytest.raises(contracts.InstallError, match="absolute http or https URL"):
        OllayaEndpoint.from_url("ftp://host:21")
