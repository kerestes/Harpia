"""Focused tests for the reusable System One set use case and CLI."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from harpia.adapters.cli.app import app
from harpia.decider.contracts import DecisionFailure, DecisionFailureCategory
from harpia.engine.requests import SetSystemOneRequest
from harpia.engine.use_cases.set_system_one import (
    SystemOneError,
    SystemOneRollbackIncompleteError,
    set_system_one,
)
from harpia.install.contracts import (
    DEFAULT_OLLAYA_ENDPOINT,
    DecisionVerification,
    ModelNotFoundError,
    TagsResponse,
)
from harpia.install.installer import GpuInfo

VALID_SECRET = "synthetic-valid-credential-123456"
OLD_SECRET = "synthetic-old-credential-1234567"
NEW_SECRET = "synthetic-new-credential-1234567"
BAD_SECRET = "synthetic-bad-credential-123456"
TRANSPORT_SECRET = "synthetic-transport-credential-1"


@pytest.mark.parametrize("secret", [NEW_SECRET, OLD_SECRET])
def test_deferred_secret_handle_repr_hides_credentials(secret: str) -> None:
    from harpia.secret_store import SecretCommit

    handle = SecretCommit(None, "jev", NEW_SECRET, OLD_SECRET, True)  # type: ignore[arg-type]
    assert secret not in repr(handle)


def write_config(path: Path, provider: str = "ollaya") -> Path:
    decider: dict[str, object] = {
        "provider": provider,
        "endpoint_url": None,
        "model": None,
        "connect_timeout_seconds": 7,
        "request_timeout_seconds": 31,
        "keep_alive": None,
        "compute_target": "unknown",
    }
    if provider == "ollaya":
        decider.update(
            endpoint_url=DEFAULT_OLLAYA_ENDPOINT,
            model="ollaya:old",
            compute_target="cpu",
        )
    elif provider == "jev":
        decider.update(
            endpoint_url="https://api.typesafe.ai",
            model="jev:old",
            auth_reference="jev",
            compute_target="remote",
        )
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(
            {
                "schema_version": 1,
                "decider": decider,
                "harness": {
                    "detected": ["OpenCode"],
                    "compatible": ["OpenCode"],
                    "registered": ["OpenCode"],
                    "model_preferences": ["preferred"],
                },
            }
        ),
        encoding="utf-8",
    )
    return path


def load_doc(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


class FakeInteraction:
    def __init__(
        self,
        *,
        choices: Sequence[str] = (),
        confirms: Sequence[bool] = (),
        texts: Sequence[str] = (),
        secrets: Sequence[str] = (),
    ) -> None:
        self._choices = iter(choices)
        self._confirms = iter(confirms)
        self._texts = iter(texts)
        self._secrets = iter(secrets)
        self.informed: list[str] = []
        self.confirm_messages: list[str] = []
        self.secret_prompts = 0
        self.choose_calls: list[tuple[str, tuple[str, ...]]] = []

    def choose(self, message: str, options: Sequence[str]) -> str:
        self.choose_calls.append((message, tuple(options)))
        try:
            value = next(self._choices)
        except StopIteration:
            raise AssertionError("Unscripted choice") from None
        assert value in options, (value, tuple(options))
        return value

    def confirm(self, message: str) -> bool:
        self.confirm_messages.append(message)
        try:
            return next(self._confirms)
        except StopIteration:
            raise AssertionError("Unscripted confirmation") from None

    def text(self, message: str, default: str | None = None) -> str:
        del message, default
        try:
            return next(self._texts)
        except StopIteration:
            raise AssertionError("Unscripted text") from None

    def inform(self, message: str) -> None:
        self.informed.append(message)

    def read_secret(self, prompt: str) -> str:
        del prompt
        self.secret_prompts += 1
        try:
            return next(self._secrets)
        except StopIteration:
            raise AssertionError("Unscripted secret") from None


@pytest.mark.parametrize("operation", ["choose", "confirm", "text", "read_secret"])
def test_interaction_fake_refuses_unscripted_answers(operation: str) -> None:
    interaction = FakeInteraction()
    with pytest.raises(AssertionError, match="Unscripted"):
        if operation == "choose":
            interaction.choose("select", ("one",))
        elif operation == "confirm":
            interaction.confirm("confirm")
        elif operation == "text":
            interaction.text("text")
        else:
            interaction.read_secret("secret")


class FakeSecretStore:
    """Honors Harpia's deferred-publication context like the real store."""

    def __init__(self, initial: dict[str, str] | None = None) -> None:
        self.values = dict(initial or {})
        self.events: list[str] = []
        self.lookups = 0
        self.fail_commit = False
        self.fail_rollback = False

    def lookup(self, reference: str) -> str | None:
        self.lookups += 1
        return self.values.get(reference)

    def has(self, reference: str) -> bool:
        return reference in self.values

    def store(
        self, reference: str, secret: str, *, confirm_replace: bool = False
    ) -> None:
        from harpia import secret_store

        existing = self.values.get(reference)
        if existing is not None and not confirm_replace:
            raise secret_store.CredentialAlreadyStoredError(
                "A credential is already stored; replacement requires confirmation."
            )
        deferred = secret_store._deferred_persistence.get()  # noqa: SLF001
        if deferred is not None:
            if deferred.commit is not None:
                raise secret_store.SecretStoreError("unavailable")
            store = self

            class Commit:
                def commit(self) -> None:
                    store.values[reference] = secret
                    store.events.append("commit")
                    if store.fail_commit:
                        raise RuntimeError("synthetic commit failure")

                def rollback(self) -> None:
                    if store.fail_rollback:
                        raise RuntimeError("synthetic rollback failure")
                    if existing is None:
                        store.values.pop(reference, None)
                    else:
                        store.values[reference] = existing
                    store.events.append("rollback")

            deferred.commit = Commit()  # type: ignore[assignment]
            self.events.append("defer")
            return
        self.values[reference] = secret
        self.events.append("store")


class FakeJevClient:
    """Discovery/liveness keyed by synthetic credentials."""

    MODELS = ("jev:old", "jev:new")

    def __init__(self, credential: str, model: str = "") -> None:
        del model
        self._credential = credential

    def _check_auth(self) -> None:
        if self._credential == TRANSPORT_SECRET:
            raise DecisionFailure(
                DecisionFailureCategory.TRANSPORT, "synthetic transport failure"
            )
        if self._credential not in {VALID_SECRET, OLD_SECRET, NEW_SECRET}:
            raise DecisionFailure(
                DecisionFailureCategory.AUTHENTICATION, "synthetic auth failure"
            )

    def list_models(self) -> list[dict[str, str]]:
        self._check_auth()
        return [{"name": name} for name in self.MODELS]

    def decide(self, **kwargs: object) -> object:
        del kwargs
        self._check_auth()
        return object()


def jev_factory(credential: str, model: str = "") -> FakeJevClient:
    return FakeJevClient(credential, model)


class FakeGateway:
    def __init__(
        self, models: Sequence[str] = ("ollaya:old", "ollaya:new")
    ) -> None:
        self.models = tuple(models)
        self.available: set[str] = {DEFAULT_OLLAYA_ENDPOINT}
        self.verified: list[str] = []
        self.probes: list[str] = []
        self.installed = False
        self.bootstrapped: list[str] = []

    def probe(self, endpoint) -> bool:  # type: ignore[no-untyped-def]
        self.probes.append(endpoint.base_url)
        return endpoint.base_url in self.available

    def discover_models(self, endpoint) -> TagsResponse:  # type: ignore[no-untyped-def]
        del endpoint
        return TagsResponse(models=self.models)

    def verify_model(self, endpoint, model: str) -> DecisionVerification:  # type: ignore[no-untyped-def]
        del endpoint
        if model == "harpia-installer-nonexistent-model":
            raise ModelNotFoundError("MODEL_NOT_FOUND")
        if model not in self.models:
            raise ModelNotFoundError("MODEL_NOT_FOUND")
        self.verified.append(model)
        return DecisionVerification(
            answer_type="choice",
            answer="ready",
            probabilities={"ready": 1.0},
            total_duration=1,
            eval_duration=1,
        )


class FakeDetector:
    def __init__(self, present: bool = True) -> None:
        self.present = present

    def detect(self) -> bool:
        return self.present


class FakeGpu:
    def detect(self) -> GpuInfo:
        return GpuInfo(False, "test cpu")


class FakeRunner:
    def __init__(self, gateway: FakeGateway) -> None:
        self.gateway = gateway
        self.calls: list[tuple[str, ...]] = []
        self.shell: list[str] = []

    def run(self, args: Sequence[str], **kwargs: object):
        del kwargs
        self.calls.append(tuple(args))
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    def run_shell(self, command: str):
        self.shell.append(command)
        self.gateway.installed = True
        self.gateway.available.add(DEFAULT_OLLAYA_ENDPOINT)
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    def run_streaming(self, args: Sequence[str], *, on_output, **kwargs: object):  # type: ignore[no-untyped-def]
        del kwargs
        self.calls.append(tuple(args))
        self.gateway.bootstrapped.append(args[-1])
        if args[-1] not in self.gateway.models:
            self.gateway.models = (*self.gateway.models, args[-1])
        on_output("downloaded\n")
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()


def call(
    tmp_path: Path, provider: str = "ollaya", **kwargs: object
) -> tuple[Path, FakeGateway, FakeSecretStore]:
    config = write_config(tmp_path / "config.yml", provider)
    gateway = FakeGateway()
    store = FakeSecretStore()
    kwargs.setdefault("global_config_path", config)
    kwargs.setdefault("ollaya_gateway", gateway)
    kwargs.setdefault("secret_store", store)
    kwargs.setdefault("jev_client_factory", jev_factory)
    kwargs.setdefault("ollaya_detector", FakeDetector())
    kwargs.setdefault("runner", FakeRunner(gateway))
    kwargs.setdefault("gpu_detector", FakeGpu())
    result = set_system_one(SetSystemOneRequest(**kwargs))  # type: ignore[arg-type]
    assert result is not None
    return config, gateway, store


def test_none_writes_explicit_none_without_interaction(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "jev")
    store = FakeSecretStore({"jev": OLD_SECRET})
    set_system_one(
        SetSystemOneRequest(
            provider="none",
            global_config_path=config,
            interaction=None,
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    doc = load_doc(config)
    assert doc["decider"]["provider"] == "none"
    assert doc["decider"]["endpoint_url"] is None
    assert doc["decider"]["model"] is None
    assert doc["decider"].get("auth_reference") is None
    assert doc["decider"]["compute_target"] == "unknown"
    assert doc["schema_version"] == 1
    assert doc["harness"] == {
        "detected": ["OpenCode"],
        "compatible": ["OpenCode"],
        "registered": ["OpenCode"],
        "model_preferences": ["preferred"],
    }
    assert store.lookups == 0


def test_none_with_model_or_credential_is_invalid(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml")
    before = config.read_bytes()
    for kwargs in (
        {"provider": "none", "model": "ollaya:new"},
        {"provider": "none", "credential": True},
    ):
        with pytest.raises(SystemOneError):
            set_system_one(
                SetSystemOneRequest(global_config_path=config, **kwargs)  # type: ignore[arg-type]
            )
        assert config.read_bytes() == before


def test_model_only_ollaya_preserves_unrelated_fields(tmp_path: Path) -> None:
    config, gateway, _ = call(
        tmp_path, model="ollaya:new", interaction=None
    )
    doc = load_doc(config)
    assert doc["decider"]["model"] == "ollaya:new"
    assert doc["decider"]["endpoint_url"] == DEFAULT_OLLAYA_ENDPOINT
    assert doc["decider"]["connect_timeout_seconds"] == 7
    assert doc["decider"]["request_timeout_seconds"] == 31
    assert doc["harness"]["model_preferences"] == ["preferred"]
    assert gateway.verified == ["ollaya:new"]


def test_model_only_unknown_model_fails_without_writes(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml")
    before = config.read_bytes()
    with pytest.raises(SystemOneError):
        set_system_one(
            SetSystemOneRequest(
                global_config_path=config,
                model="ollaya:missing",
                ollaya_gateway=FakeGateway(),
            )
        )
    assert config.read_bytes() == before


@pytest.mark.parametrize("provider", ["none", "undecided"])
def test_model_only_fails_for_none_and_undecided(
    tmp_path: Path, provider: str
) -> None:
    config = write_config(tmp_path / "config.yml", provider)
    before = config.read_bytes()
    with pytest.raises(SystemOneError):
        set_system_one(
            SetSystemOneRequest(
                global_config_path=config,
                model="ollaya:new",
                ollaya_gateway=FakeGateway(),
            )
        )
    assert config.read_bytes() == before


def test_model_only_jev_uses_stored_credential(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "jev")
    store = FakeSecretStore({"jev": OLD_SECRET})
    set_system_one(
        SetSystemOneRequest(
            global_config_path=config,
            model="jev:new",
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    doc = load_doc(config)
    assert doc["decider"]["model"] == "jev:new"
    assert doc["decider"]["auth_reference"] == "jev"
    assert doc["decider"]["endpoint_url"] == "https://api.typesafe.ai"
    assert store.values == {"jev": OLD_SECRET}


def test_explicit_jev_model_reuses_valid_stored_credential_without_interaction(
    tmp_path: Path,
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    store = FakeSecretStore({"jev": OLD_SECRET})
    result = set_system_one(
        SetSystemOneRequest(
            provider="jev",
            model="jev:new",
            global_config_path=config,
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    assert result.model == "jev:new"
    assert load_doc(config)["decider"]["model"] == "jev:new"
    assert store.values == {"jev": OLD_SECRET}


def test_explicit_jev_invalid_stored_credential_does_not_replace_without_consent(
    tmp_path: Path,
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    before = config.read_bytes()
    store = FakeSecretStore({"jev": BAD_SECRET})
    with pytest.raises(SystemOneError, match="credential was rejected"):
        set_system_one(
            SetSystemOneRequest(
                provider="jev", model="jev:new", global_config_path=config,
                secret_store=store, jev_client_factory=jev_factory,
            )
        )
    assert config.read_bytes() == before
    assert store.values == {"jev": BAD_SECRET}


def test_jev_selection_without_stored_credential_requests_it(
    tmp_path: Path,
) -> None:
    config = write_config(tmp_path / "config.yml")
    store = FakeSecretStore()
    interaction = FakeInteraction(choices=("jev:old",), secrets=(VALID_SECRET,))
    set_system_one(
        SetSystemOneRequest(
            provider="jev",
            global_config_path=config,
            interaction=interaction,
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    assert any("No stored Jev credential" in m for m in interaction.informed)
    assert interaction.secret_prompts == 1
    assert store.values == {"jev": VALID_SECRET}
    doc = load_doc(config)
    assert doc["decider"]["provider"] == "jev"
    assert doc["decider"]["model"] == "jev:old"
    assert doc["decider"]["compute_target"] == "remote"
    assert VALID_SECRET not in config.read_text()


def test_jev_invalid_stored_credential_requests_replacement(
    tmp_path: Path,
) -> None:
    config = write_config(tmp_path / "config.yml")
    store = FakeSecretStore({"jev": BAD_SECRET})
    interaction = FakeInteraction(
        choices=("jev:old",), confirms=(False, True), secrets=(NEW_SECRET,)
    )
    set_system_one(
        SetSystemOneRequest(
            provider="jev",
            global_config_path=config,
            interaction=interaction,
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    assert any("invalid" in m.lower() for m in interaction.informed)
    assert store.values == {"jev": NEW_SECRET}
    assert load_doc(config)["decider"]["provider"] == "jev"


def test_jev_transport_failure_is_not_labeled_invalid(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml")
    before = config.read_bytes()
    store = FakeSecretStore({"jev": TRANSPORT_SECRET})
    interaction = FakeInteraction(confirms=(False,), secrets=(NEW_SECRET,))
    with pytest.raises(SystemOneError) as failure:
        set_system_one(
            SetSystemOneRequest(
                provider="jev",
                global_config_path=config,
                interaction=interaction,
                secret_store=store,
                jev_client_factory=jev_factory,
            )
        )
    assert "invalid" not in str(failure.value).lower()
    assert not any("invalid" in m.lower() for m in interaction.informed)
    assert interaction.secret_prompts == 0
    assert store.values == {"jev": TRANSPORT_SECRET}
    assert config.read_bytes() == before


def test_credential_alone_updates_jev_secret_only(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "jev")
    before = config.read_bytes()
    store = FakeSecretStore({"jev": OLD_SECRET})
    interaction = FakeInteraction(confirms=(True,), secrets=(NEW_SECRET,))
    result = set_system_one(
        SetSystemOneRequest(
            credential=True,
            global_config_path=config,
            interaction=interaction,
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    assert result.credential_updated is True
    assert store.values == {"jev": NEW_SECRET}
    assert config.read_bytes() == before
    assert NEW_SECRET not in config.read_text()


def test_credential_alone_failure_preserves_old_secret(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "jev")
    before = config.read_bytes()
    store = FakeSecretStore({"jev": OLD_SECRET})

    class EOFInteraction(FakeInteraction):
        def read_secret(self, prompt: str) -> str:
            self.secret_prompts += 1
            raise EOFError

    # First secret is bad (auth rejected); replacement prompt is cancelled.
    interaction = EOFInteraction(confirms=(True, True), secrets=(BAD_SECRET,))
    calls = {"n": 0}

    def flaky_read(prompt: str) -> str:
        calls["n"] += 1
        if calls["n"] == 1:
            return BAD_SECRET
        raise EOFError

    interaction.read_secret = flaky_read  # type: ignore[method-assign]
    with pytest.raises(SystemOneError):
        set_system_one(
            SetSystemOneRequest(
                credential=True,
                global_config_path=config,
                interaction=interaction,
                secret_store=store,
                jev_client_factory=jev_factory,
            )
        )
    assert store.values == {"jev": OLD_SECRET}
    assert config.read_bytes() == before


@pytest.mark.parametrize("failure", ["config", "commit", "rollback"])
def test_jev_deferred_publication_failure_recovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, failure: str
) -> None:
    from harpia.engine.use_cases import set_system_one as module

    config = write_config(tmp_path / "config.yml", "ollaya")
    config.write_text("# preserve original formatting\n" + config.read_text())
    before_doc = load_doc(config)
    before_bytes = config.read_bytes()
    store = FakeSecretStore({"jev": OLD_SECRET})
    store.fail_commit = failure != "config"
    store.fail_rollback = failure == "rollback"
    if failure == "config":
        def fail_save(*args: object, **kwargs: object) -> None:
            raise SystemOneError("Global configuration could not be saved")

        monkeypatch.setattr(module, "_save_config", fail_save)
    error = (
        SystemOneRollbackIncompleteError if failure == "rollback" else SystemOneError
    )
    with pytest.raises(error) as caught:
        set_system_one(
            SetSystemOneRequest(
                provider="jev",
                model="jev:new",
                credential=True,
                global_config_path=config,
                interaction=FakeInteraction(confirms=(True,), secrets=(NEW_SECRET,)),
                secret_store=store,
                jev_client_factory=jev_factory,
            )
        )
    assert NEW_SECRET not in str(caught.value)
    assert OLD_SECRET not in str(caught.value)
    assert load_doc(config) == before_doc
    assert config.read_bytes() == before_bytes
    if failure == "config":
        assert store.events == ["defer"]
    elif failure == "commit":
        assert store.events == ["defer", "commit", "rollback"]
    else:
        assert "incomplete" in str(caught.value).lower()
        assert store.events == ["defer", "commit"]
    assert store.values == {"jev": NEW_SECRET if failure == "rollback" else OLD_SECRET}


def test_cli_incomplete_rollback_prints_recovery_without_secrets(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise SystemOneRollbackIncompleteError(NEW_SECRET)

    monkeypatch.setattr("harpia.adapters.cli.commands.system_one.dispatch", fail)
    result = CliRunner().invoke(app, ["systemone", "set", "--provider", "none"])
    assert result.exit_code == 1
    assert "recovery" in result.output.lower()
    assert NEW_SECRET not in result.output


def test_jev_config_restore_failure_reports_incomplete_recovery(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from harpia.engine.use_cases import set_system_one as module

    config = write_config(tmp_path / "config.yml", "ollaya")
    store = FakeSecretStore({"jev": OLD_SECRET})
    store.fail_commit = True
    save = module._save_config

    def fail_restore(*args: object, **kwargs: object) -> None:
        if kwargs.get("restore_bytes") is not None:
            raise SystemOneError("synthetic restore failure")
        save(*args, **kwargs)

    monkeypatch.setattr(module, "_save_config", fail_restore)
    with pytest.raises(SystemOneRollbackIncompleteError, match="incomplete") as caught:
        set_system_one(
            SetSystemOneRequest(
                provider="jev", model="jev:new", credential=True,
                global_config_path=config, secret_store=store,
                jev_client_factory=jev_factory,
                interaction=FakeInteraction(confirms=(True,), secrets=(NEW_SECRET,)),
            )
        )
    assert store.values == {"jev": OLD_SECRET}
    assert load_doc(config)["decider"]["provider"] == "jev"
    assert OLD_SECRET not in str(caught.value)
    assert NEW_SECRET not in str(caught.value)


def test_credential_rejected_for_other_providers(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "ollaya")
    before = config.read_bytes()
    for kwargs in ({"credential": True}, {"provider": "ollaya", "credential": True}):
        with pytest.raises(SystemOneError):
            set_system_one(
                SetSystemOneRequest(
                    global_config_path=config,
                    interaction=FakeInteraction(secrets=(NEW_SECRET,)),
                    secret_store=FakeSecretStore(),
                    jev_client_factory=jev_factory,
                    **kwargs,  # type: ignore[arg-type]
                )
            )
        assert config.read_bytes() == before


def test_ollaya_full_flow_uses_local_endpoint(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    gateway = FakeGateway()
    interaction = FakeInteraction(
        choices=("Use Ollaya", "Use local Ollaya", "ollaya:new"),
        confirms=(True,),
    )
    set_system_one(
        SetSystemOneRequest(
            global_config_path=config,
            interaction=interaction,
            ollaya_gateway=gateway,
            ollaya_detector=FakeDetector(),
            runner=FakeRunner(gateway),
            gpu_detector=FakeGpu(),
        )
    )
    doc = load_doc(config)
    assert doc["decider"]["provider"] == "ollaya"
    assert doc["decider"]["model"] == "ollaya:new"
    assert doc["decider"]["endpoint_url"] == DEFAULT_OLLAYA_ENDPOINT
    assert doc["decider"]["compute_target"] == "cpu"
    assert gateway.verified == ["ollaya:new"]


@pytest.mark.parametrize("fresh_install", [False, True])
def test_explicit_ollaya_model_is_not_substituted(
    tmp_path: Path, fresh_install: bool
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    before = config.read_bytes()
    gateway = FakeGateway(models=())
    class Runner(FakeRunner):
        def run_shell(self, command: str):  # type: ignore[no-untyped-def]
            result = super().run_shell(command)
            if fresh_install:
                self.gateway.available.clear()
            return result

        def run_streaming(self, args: Sequence[str], *, on_output, **kwargs: object):  # type: ignore[no-untyped-def]
            result = super().run_streaming(args, on_output=on_output, **kwargs)
            self.gateway.available.add(DEFAULT_OLLAYA_ENDPOINT)
            return result

    runner = Runner(gateway)
    if fresh_install:
        gateway.available.clear()

    class Detector:
        def detect(self) -> bool:
            return not fresh_install or bool(runner.shell)

    interaction = FakeInteraction(
        choices=("Set up local Ollaya" if fresh_install else "Use local Ollaya",),
        confirms=(True, True, True) if fresh_install else (True, True),
    )
    result = set_system_one(
        SetSystemOneRequest(
            provider="ollaya", model="requested:model", global_config_path=config,
            interaction=interaction, ollaya_gateway=gateway,
            ollaya_detector=Detector(), runner=runner, gpu_detector=FakeGpu(),
        )
    )
    assert config.read_bytes() != before
    assert result.model == "requested:model"
    assert load_doc(config)["decider"]["model"] == "requested:model"
    assert gateway.bootstrapped == ["requested:model"]
    assert gateway.verified == ["requested:model"]
    assert len(interaction.choose_calls) == 1
    assert len(interaction.confirm_messages) == (3 if fresh_install else 2)
    if fresh_install:
        assert runner.shell


def test_ollaya_unavailable_local_requires_install_authorization(
    tmp_path: Path,
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    gateway = FakeGateway(models=("existing:model",))
    gateway.available = set()
    runner = FakeRunner(gateway)

    class ShellDetector:
        def detect(self) -> bool:
            return bool(runner.shell)

    interaction = FakeInteraction(
        choices=(
            "Use Ollaya",
            "Set up local Ollaya",
            "existing:model",
        ),
        confirms=(True, True),
    )
    set_system_one(
        SetSystemOneRequest(
            global_config_path=config,
            interaction=interaction,
            ollaya_gateway=gateway,
            ollaya_detector=ShellDetector(),
            runner=runner,
            gpu_detector=FakeGpu(),
        )
    )
    assert runner.shell, "explicit authorization must run the installer"
    assert load_doc(config)["decider"]["provider"] == "ollaya"


@pytest.mark.parametrize("denied", ["install", "model", "download"])
def test_ollaya_denied_authorization_prevents_unauthorized_effects(
    tmp_path: Path, denied: str
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    before = config.read_bytes()
    gateway = FakeGateway(models=())
    runner = FakeRunner(gateway)
    if denied == "install":
        gateway.available.clear()
        choices = ("Set up local Ollaya",)
        confirms = (False,)
    else:
        choices = ("Use local Ollaya",)
        confirms = (False,) if denied == "model" else (True, False)
    interaction = FakeInteraction(choices=choices, confirms=confirms)
    with pytest.raises(SystemOneError, match="not authorized|not confirmed"):
        set_system_one(
            SetSystemOneRequest(
                provider="ollaya",
                model="requested:model",
                global_config_path=config,
                interaction=interaction,
                ollaya_gateway=gateway,
                ollaya_detector=FakeDetector(present=denied != "install"),
                runner=runner,
                gpu_detector=FakeGpu(),
            )
        )
    assert config.read_bytes() == before
    assert not runner.shell
    assert not runner.calls
    assert len(interaction.confirm_messages) == len(confirms)


def test_ollaya_missing_model_after_download_preserves_config(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    before = config.read_bytes()
    gateway = FakeGateway(models=())

    class FailedDownloadRunner(FakeRunner):
        def run_streaming(self, args: Sequence[str], *, on_output, **kwargs: object):  # type: ignore[no-untyped-def]
            self.calls.append(tuple(args))
            return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    runner = FailedDownloadRunner(gateway)
    with pytest.raises(SystemOneError, match="did not report bootstrapped model"):
        set_system_one(
            SetSystemOneRequest(
                provider="ollaya", model="requested:model", global_config_path=config,
                interaction=FakeInteraction(
                    choices=("Use local Ollaya",), confirms=(True, True)
                ),
                ollaya_gateway=gateway, ollaya_detector=FakeDetector(),
                runner=runner, gpu_detector=FakeGpu(),
            )
        )
    assert config.read_bytes() == before
    assert ("ollaya", "pull", "requested:model") in runner.calls


@pytest.mark.parametrize("provider", ["ollaya", "jev"])
def test_explicit_provider_missing_model_preserves_config(
    tmp_path: Path, provider: str
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    before = config.read_bytes()
    gateway = FakeGateway()
    store = FakeSecretStore({"jev": OLD_SECRET})
    with pytest.raises(SystemOneError, match="not available"):
        set_system_one(
            SetSystemOneRequest(
                provider=provider,  # type: ignore[arg-type]
                model="missing:model",
                global_config_path=config,
                interaction=FakeInteraction(
                    choices=("Use local Ollaya",) if provider == "ollaya" else (),
                    confirms=(False,) if provider == "jev" else (),
                ),
                ollaya_gateway=gateway,
                ollaya_detector=FakeDetector(),
                runner=FakeRunner(gateway),
                secret_store=store,
                jev_client_factory=jev_factory,
            )
        )
    assert config.read_bytes() == before
    assert store.values == {"jev": OLD_SECRET}


def test_model_only_unavailable_ollaya_preserves_config(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml")
    before = config.read_bytes()
    gateway = FakeGateway()
    gateway.available.clear()
    with pytest.raises(SystemOneError, match="unavailable"):
        set_system_one(SetSystemOneRequest(
            model="ollaya:new", global_config_path=config, ollaya_gateway=gateway,
            ollaya_detector=FakeDetector(), runner=FakeRunner(gateway),
        ))
    assert config.read_bytes() == before


def test_model_only_jev_rejects_bad_stored_credential_without_prompt(
    tmp_path: Path,
) -> None:
    config = write_config(tmp_path / "config.yml", "jev")
    before = config.read_bytes()
    store = FakeSecretStore({"jev": BAD_SECRET})
    with pytest.raises(SystemOneError, match="credential was rejected"):
        set_system_one(SetSystemOneRequest(
            model="jev:new", global_config_path=config, secret_store=store,
            jev_client_factory=jev_factory,
        ))
    assert config.read_bytes() == before
    assert store.values == {"jev": BAD_SECRET}


@pytest.mark.parametrize("mode", ["none", "model"])
def test_repeat_success_is_idempotent(tmp_path: Path, mode: str) -> None:
    config = write_config(tmp_path / "config.yml")
    gateway = FakeGateway()
    request = SetSystemOneRequest(
        provider="none" if mode == "none" else None,
        model="ollaya:new" if mode == "model" else None,
        global_config_path=config,
        ollaya_gateway=gateway,
        ollaya_detector=FakeDetector(),
        runner=FakeRunner(gateway),
        secret_store=FakeSecretStore(),
    )
    assert set_system_one(request).changed
    before = config.read_bytes()
    assert not set_system_one(request).changed
    assert config.read_bytes() == before


def test_missing_interaction_fails_without_writes(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml")
    before = config.read_bytes()
    gateway = FakeGateway()
    for kwargs in ({}, {"provider": "ollaya"}, {"provider": "jev", "model": "jev:new"}):
        with pytest.raises(SystemOneError):
            set_system_one(
                SetSystemOneRequest(
                    global_config_path=config,
                    interaction=None,
                    ollaya_gateway=gateway,
                    secret_store=FakeSecretStore(),
                    jev_client_factory=jev_factory,
                    **kwargs,  # type: ignore[arg-type]
                )
            )
        assert config.read_bytes() == before


def test_switching_away_from_jev_keeps_credential(tmp_path: Path) -> None:
    config = write_config(tmp_path / "config.yml", "jev")
    store = FakeSecretStore({"jev": OLD_SECRET})
    set_system_one(
        SetSystemOneRequest(
            provider="none",
            global_config_path=config,
            secret_store=store,
            jev_client_factory=jev_factory,
        )
    )
    assert store.values == {"jev": OLD_SECRET}
    assert load_doc(config)["decider"]["provider"] == "none"


def test_cli_systemone_set_none_and_invalid_combo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("HOME", unicode_home(tmp_path))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    config = write_config(tmp_path / "config" / "harpia" / "config.yml")
    runner = CliRunner()
    result = runner.invoke(app, ["systemone", "set", "--provider", "none"])
    assert result.exit_code == 0, result.output
    assert "restart" in result.output.lower()
    assert load_doc(config)["decider"]["provider"] == "none"
    before = config.read_bytes()
    bad = runner.invoke(
        app, ["systemone", "set", "--provider", "none", "--model", "x:y"]
    )
    assert bad.exit_code != 0
    assert config.read_bytes() == before


def test_cli_rejects_unknown_provider(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["systemone", "set", "--provider", "bogus"])
    assert result.exit_code == 2


@pytest.mark.parametrize(
    "args",
    [
        ["--provider", "none", "--model", "x"],
        ["--provider", "none", "--credential"],
        ["--provider", "ollaya", "--credential"],
        ["--model", ""],
        ["--provider", "ollaya", "--provider", "none"],
        ["--model", "one", "--model", "two"],
        ["--provider", "none", "--provider", "none"],
    ],
)
def test_cli_invalid_usage_exits_two_without_dispatch(
    args: list[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def forbidden(*args: object, **kwargs: object) -> None:
        raise AssertionError("invalid input reached dispatch")

    monkeypatch.setattr("harpia.adapters.cli.commands.system_one.dispatch", forbidden)
    result = CliRunner().invoke(app, ["systemone", "set", *args])
    assert result.exit_code == 2, result.output


def test_cli_invalid_provider_does_not_echo_input() -> None:
    result = CliRunner().invoke(
        app, ["systemone", "set", "--provider", "synthetic-secret-canary"]
    )
    assert result.exit_code == 2
    assert "synthetic-secret-canary" not in result.output


def test_cli_operational_error_exits_one(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise SystemOneError("Provider unavailable")

    monkeypatch.setattr("harpia.adapters.cli.commands.system_one.dispatch", fail)
    result = CliRunner().invoke(app, ["systemone", "set", "--provider", "none"])
    assert result.exit_code == 1
    assert "unavailable" in result.output


def test_cli_model_failure_does_not_echo_user_input(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(request: SetSystemOneRequest) -> None:
        raise SystemOneError(f"Selected model is not available: {request.model}")

    monkeypatch.setattr("harpia.adapters.cli.commands.system_one.dispatch", fail)
    result = CliRunner().invoke(
        app, ["systemone", "set", "--model", "synthetic-secret-canary"]
    )
    assert result.exit_code == 1
    assert "synthetic-secret-canary" not in result.output


def test_cli_closed_input_reports_cancellation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    before = config.read_bytes()
    from harpia.adapters.cli.commands import system_one

    original_dispatch = system_one.dispatch

    def dispatch_isolated(request: SetSystemOneRequest) -> object:
        from dataclasses import replace

        return original_dispatch(replace(request, global_config_path=config))

    monkeypatch.setattr(system_one, "dispatch", dispatch_isolated)
    result = CliRunner().invoke(app, ["systemone", "set"], input="")
    assert result.exit_code == 1
    assert "cancel" in result.output.lower()
    assert config.read_bytes() == before


def test_cli_invalid_selection_gives_safe_range_without_echo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = write_config(tmp_path / "config.yml", "none")
    from harpia.adapters.cli.commands import system_one

    original_dispatch = system_one.dispatch

    def dispatch_isolated(request: SetSystemOneRequest) -> object:
        from dataclasses import replace

        return original_dispatch(replace(request, global_config_path=config))

    monkeypatch.setattr(system_one, "dispatch", dispatch_isolated)
    result = CliRunner().invoke(app, ["systemone", "set"], input="canary-secret\n")
    assert result.exit_code == 1
    assert "1-3" in result.output
    # CliRunner echoes terminal input; only the diagnostic must not reproduce it.
    assert "canary-secret" not in result.stderr


def unicode_home(tmp_path: Path) -> str:
    home = tmp_path / "home"
    home.mkdir(exist_ok=True)
    return str(home)
