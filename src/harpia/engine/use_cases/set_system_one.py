"""Reusable global System One onboarding and update use case.

This is the shared owner of later global decider configuration changes.
The installer keeps its own managed-session lifecycle until its removal
card; this use case reuses the existing onboarding coordinator and
secret-store deferred publication without changing installer behavior.

Credential publication and the global-config write are not one atomic
transaction: a new Jev credential is validated (discovery + liveness)
before publication, publication is deferred until the config write
succeeds, and a failed publication compensates both sides or reports
incomplete recovery explicitly.
"""

from __future__ import annotations

import copy
import json
import os
import stat
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, cast
from urllib.parse import urlsplit

import yaml
from pydantic import ValidationError

from harpia import secret_store
from harpia.config.global_config import (
    GlobalConfig,
    GlobalConfigError,
    global_config_path,
    save_global_config,
)
from harpia.decider.contracts import DecisionFailure, DecisionFailureCategory
from harpia.engine.requests import SetSystemOneRequest, SystemOneInteraction
from harpia.install.contracts import (
    DEFAULT_OLLAYA_ENDPOINT,
    JEV_AUTH_REFERENCE,
    JEV_ENDPOINT_URL,
    DecisionVerification,
    InstallError,
    InstallRequest,
    ModelNotFoundError,
    OllayaEndpoint,
    OllayaResponseError,
    RealInstallError,
    TagsResponse,
    validate_model_identifier,
)
from harpia.install.onboarding import coordinate_onboarding, select_provider
from harpia.secret_store import SecretStore

_CANCELLED = "System One setup was cancelled before any configuration was saved"
_INTERACTION_REQUIRED = (
    "Interactive input is required for this System One change; "
    "no default was selected"
)
_JEV_UNAVAILABLE = "Jev provider unavailable"
_JEV_INVALID = "Jev credential was rejected as invalid"
_STORAGE_UNAVAILABLE = "Secure Jev credential storage or input is unavailable"


class SystemOneError(ValueError):
    """A sanitized System One setup failure (never carries secrets)."""


class SystemOneRollbackIncompleteError(SystemOneError):
    """Credential/config compensation could not fully restore prior state."""


@dataclass(frozen=True)
class SetSystemOneResult:
    """Non-secret outcome of a System One update."""

    provider: str
    endpoint_url: str | None
    model: str | None
    compute_target: str
    credential_updated: bool = False
    changed: bool = False


class JevClientLike(Protocol):
    def list_models(self) -> Sequence[Mapping[str, Any]]: ...

    def decide(self, **kwargs: Any) -> Any: ...


JevClientFactory = Callable[[str, str], JevClientLike]


def _production_jev_client(credential: str, model: str = "") -> JevClientLike:
    from harpia.decider.jev_client import JevClient, JevConfig

    return cast(
        JevClientLike, JevClient(JevConfig(model=model, credential=credential))
    )


def _production_gateway() -> Any:
    from harpia.install.installer import UrllibOllayaGateway

    return UrllibOllayaGateway()


def _production_runner() -> Any:
    from harpia.install.installer import SubprocessRunner

    return SubprocessRunner()


def _production_detector(runner: Any) -> Any:
    from harpia.install.installer import CliOllayaDetector

    return CliOllayaDetector(runner)


def _production_gpu_detector(runner: Any) -> Any:
    from harpia.install.installer import LocalGpuDetector

    return LocalGpuDetector(runner)


class _JevAuthRejected(Exception):
    """Explicit provider authentication rejection (not a transport failure)."""


def _read_global(
    override: Path | None,
) -> tuple[Path, bytes, dict[str, Any], GlobalConfig]:
    path = (override or global_config_path()).absolute()
    try:
        for parent in (path.parent, *path.parent.parents):
            if not stat.S_ISDIR(parent.stat().st_mode):
                raise SystemOneError("Unsafe global configuration directory")
    except OSError:
        raise SystemOneError(
            "Harpia global configuration is unavailable"
        ) from None
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except OSError:
        raise SystemOneError(
            "Harpia global configuration is unavailable"
        ) from None
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise SystemOneError("Unsafe global configuration file")
        with os.fdopen(fd, "rb") as stream:
            fd = -1
            data = stream.read()
    except SystemOneError:
        raise
    except OSError:
        raise SystemOneError(
            "Harpia global configuration is unavailable"
        ) from None
    finally:
        if fd != -1:
            os.close(fd)
    try:
        raw = yaml.safe_load(data)
    except yaml.YAMLError:
        raise SystemOneError("Invalid Harpia global configuration") from None
    if not isinstance(raw, dict):
        raise SystemOneError("Invalid Harpia global configuration")
    try:
        config = GlobalConfig.model_validate(raw)
    except ValidationError:
        raise SystemOneError("Invalid Harpia global configuration") from None
    return path, data, raw, config


def _require_interaction(
    interaction: SystemOneInteraction | None,
) -> SystemOneInteraction:
    if interaction is None:
        raise SystemOneError(_INTERACTION_REQUIRED)
    return interaction


def _guarded(action: Callable[[], Any]) -> Any:
    try:
        return action()
    except (EOFError, StopIteration, KeyboardInterrupt):
        raise SystemOneError(_CANCELLED) from None
    except OSError:
        raise SystemOneError(_CANCELLED) from None


def _choose(
    interaction: SystemOneInteraction, message: str, options: Sequence[str]
) -> str:
    opts = tuple(options)
    selected = _guarded(lambda: interaction.choose(message, opts))
    if selected not in opts:
        raise SystemOneError("Invalid selection")
    return str(selected)


def _confirm(interaction: SystemOneInteraction, message: str) -> bool:
    return bool(_guarded(lambda: interaction.confirm(message)))


def _text(
    interaction: SystemOneInteraction, message: str, default: str | None = None
) -> str:
    return str(_guarded(lambda: interaction.text(message, default)))


def _inform(interaction: SystemOneInteraction, message: str) -> None:
    _guarded(lambda: interaction.inform(message))


def _read_secret(interaction: SystemOneInteraction) -> str:
    try:
        value = _guarded(lambda: interaction.read_secret("Jev credential: "))
    except secret_store.SecretStoreError:
        raise SystemOneError(_STORAGE_UNAVAILABLE) from None
    return str(value)


def _validate_credential_value(credential: str) -> str:
    if not credential or not all(32 < ord(char) < 127 for char in credential):
        raise SystemOneError("Invalid Jev authentication credential")
    return credential


def _lookup(store: SecretStore) -> str | None:
    try:
        existing = store.lookup(JEV_AUTH_REFERENCE)
    except Exception:
        raise SystemOneError(_STORAGE_UNAVAILABLE) from None
    return existing


def _jev_failure(exc: DecisionFailure) -> SystemOneError:
    if exc.category == DecisionFailureCategory.AUTHENTICATION:
        raise _JevAuthRejected from None
    return SystemOneError(_JEV_UNAVAILABLE)


def _jev_validate(
    credential: str,
    selected_model: str | None,
    factory: JevClientFactory,
    interaction: SystemOneInteraction | None,
) -> str:
    try:
        models_raw = factory(credential, "").list_models()
    except DecisionFailure as exc:
        raise _jev_failure(exc) from None
    except Exception:
        raise SystemOneError(_JEV_UNAVAILABLE) from None
    models: list[str] = []
    for entry in models_raw:
        name = entry.get("name") if isinstance(entry, Mapping) else None
        try:
            models.append(validate_model_identifier(name))
        except Exception:
            raise SystemOneError(
                "Invalid Jev model discovery response"
            ) from None
    if not models or any(credential in name for name in models):
        raise SystemOneError("Invalid Jev model discovery response")
    if selected_model is None:
        _require_interaction(interaction)
        assert interaction is not None
        selected_model = _choose(
            interaction, "Select a discovered Jev model", tuple(models)
        )
    elif selected_model not in models:
        raise SystemOneError(
            f"Selected Jev model is not available: {selected_model}"
        )
    try:
        factory(credential, selected_model).decide(
            question="Is the model ready for typed decisions?",
            response_type="choice",
            options=(
                {"id": "ready", "description": "Ready"},
                {"id": "unavailable", "description": "Unavailable"},
            ),
            state="Harpia installation readiness check.",
        )
    except DecisionFailure as exc:
        if exc.category == DecisionFailureCategory.AUTHENTICATION:
            raise _JevAuthRejected from None
        if exc.category == DecisionFailureCategory.UNKNOWN_MODEL:
            raise SystemOneError(
                f"Selected Jev model is not available: {selected_model}"
            ) from None
        raise SystemOneError(_JEV_UNAVAILABLE) from None
    except Exception:
        raise SystemOneError(_JEV_UNAVAILABLE) from None
    return selected_model


def _validate_with_replacement(
    credential: str,
    *,
    selected_model: str | None,
    interaction: SystemOneInteraction,
    factory: JevClientFactory,
    existing: str | None,
    replacement_confirmed: bool,
) -> tuple[str, str, bool]:
    """Validate; on explicit auth rejection request a replacement secret.

    Transport/service failures raise the distinct unavailable error and
    never prompt for a replacement secret.
    """

    while True:
        try:
            model = _jev_validate(credential, selected_model, factory, interaction)
            return model, credential, replacement_confirmed
        except _JevAuthRejected:
            _inform(
                interaction,
                "The Jev credential was rejected as invalid. "
                "Enter a replacement Jev credential.",
            )
            if existing is not None and not replacement_confirmed:
                if not _confirm(
                    interaction,
                    "Replace the stored Jev credential with the new credential?",
                ):
                    raise SystemOneError(_JEV_INVALID) from None
                replacement_confirmed = True
            credential = _validate_credential_value(_read_secret(interaction))


def _enroll_jev(
    *,
    interaction: SystemOneInteraction | None,
    store: SecretStore,
    factory: JevClientFactory,
    selected_model: str | None,
    force_new: bool,
) -> tuple[str, str | None, bool]:
    """Return (model, new credential to publish or None, replace flag)."""

    existing = _lookup(store)
    if interaction is None and existing is not None and not force_new:
        credential = _validate_credential_value(existing)
        try:
            model = _jev_validate(credential, selected_model, factory, None)
        except _JevAuthRejected:
            raise SystemOneError(_JEV_INVALID) from None
        return model, None, True
    pair = _require_interaction(interaction)
    replacement_confirmed = False
    needs_store = False
    if force_new:
        if existing is not None:
            if not _confirm(
                pair, "Replace the stored Jev credential?"
            ):
                raise SystemOneError(
                    "Jev credential replacement was not confirmed"
                )
            replacement_confirmed = True
        credential = _read_secret(pair)
        needs_store = True
    elif existing is None:
        _inform(
            pair,
            "No stored Jev credential was found. "
            "Enter a Jev credential to continue.",
        )
        credential = _read_secret(pair)
        needs_store = True
    else:
        if _confirm(
            pair, "Replace the stored Jev credential instead of reusing it?"
        ):
            credential = _read_secret(pair)
            needs_store = True
            replacement_confirmed = True
        else:
            credential = existing
    credential = _validate_credential_value(credential)
    initial_credential = credential
    model, credential, replacement_confirmed = _validate_with_replacement(
        credential,
        selected_model=selected_model,
        interaction=pair,
        factory=factory,
        existing=existing,
        replacement_confirmed=replacement_confirmed,
    )
    if credential != initial_credential:
        needs_store = True
    if existing is not None and needs_store and not replacement_confirmed:
        # Publishing silently over a stored credential is never implied.
        raise SystemOneError("Jev credential replacement was not confirmed")
    return model, (credential if needs_store else None), existing is not None


def _update_credential_only(
    *,
    interaction: SystemOneInteraction | None,
    store: SecretStore,
    factory: JevClientFactory,
    current_model: str,
) -> tuple[str, bool]:
    pair = _require_interaction(interaction)
    existing = _lookup(store)
    confirmed = False
    if existing is not None:
        if not _confirm(pair, "Replace the stored Jev credential?"):
            raise SystemOneError("Jev credential replacement was not confirmed")
        confirmed = True
    credential = _validate_credential_value(_read_secret(pair))
    _, credential, _ = _validate_with_replacement(
        credential,
        selected_model=current_model,
        interaction=pair,
        factory=factory,
        existing=existing,
        replacement_confirmed=confirmed,
    )
    return credential, existing is not None


class _OllayaCollaborators:
    """Adapt injected boundaries to the installer's onboarding coordinator."""

    def __init__(
        self,
        interaction: SystemOneInteraction | None,
        gateway: Any,
        detector: Any,
        runner: Any,
        requested_model: str | None,
    ) -> None:
        self._interaction = interaction
        self._gateway = gateway
        self._detector = detector
        self._runner = runner
        self._requested_model = requested_model

    def progress(self, message: str) -> None:
        if self._interaction is not None:
            _inform(self._interaction, message)

    def probe(self, endpoint: OllayaEndpoint) -> bool:
        probe = getattr(self._gateway, "probe", None)
        try:
            if probe is None:
                self._gateway.discover_models(endpoint)
                return True
            return bool(probe(endpoint))
        except Exception:
            return False

    def discover(self, endpoint: OllayaEndpoint) -> TagsResponse:
        try:
            tags = self._gateway.discover_models(endpoint)
        except Exception:
            raise RealInstallError("Ollaya model discovery failed") from None
        if not isinstance(tags, TagsResponse):
            raise RealInstallError("Ollaya /api/tags response was malformed")
        return tags

    def choose(self, message: str, options: Sequence[str]) -> str:
        return _choose(_require_interaction(self._interaction), message, options)

    def text(self, message: str) -> str:
        return _text(_require_interaction(self._interaction), message)

    def confirm(self, message: str) -> bool:
        return _confirm(_require_interaction(self._interaction), message)

    def install_ollaya(self, request: InstallRequest) -> bool:
        from harpia.install.installer import (
            OFFICIAL_OLLAYA_INSTALLER_COMMAND,
            _format_ollaya_command_failure,
            _format_ollaya_detection_failure,
        )

        try:
            result = self._runner.run_shell(OFFICIAL_OLLAYA_INSTALLER_COMMAND)
        except Exception:
            raise RealInstallError("Ollaya installation failed") from None
        if result.returncode != 0:
            raise RealInstallError(_format_ollaya_command_failure(result))
        present = bool(self._detector.detect()) if self._detector else False
        default = OllayaEndpoint.from_url(DEFAULT_OLLAYA_ENDPOINT)
        if not present and request.endpoint_url == default.base_url:
            raise RealInstallError(_format_ollaya_detection_failure(result))
        return present

    def choose_recommended_model(self) -> str:
        if self._requested_model is not None:
            return self._requested_model
        from harpia.install.installer import MODEL_RECOMMENDATIONS

        interaction = _require_interaction(self._interaction)
        manual = "Enter a model name manually"
        displays = tuple(item.display for item in MODEL_RECOMMENDATIONS)
        by_display = {
            item.display: item.identifier for item in MODEL_RECOMMENDATIONS
        }
        by_display.update(
            {item.alias: item.identifier for item in MODEL_RECOMMENDATIONS}
        )
        selected = _choose(
            interaction,
            "Select the Ollaya decider model",
            (*displays, manual),
        )
        if selected == manual:
            value = validate_model_identifier(
                _text(interaction, "Ollaya model name"), field_name="Ollaya model"
            )
            return value
        return validate_model_identifier(by_display.get(selected, selected))

    def choose_model(self, models: Sequence[str]) -> str:
        interaction = _require_interaction(self._interaction)
        selected = _choose(
            interaction, "Select the Ollaya decider model", tuple(models)
        )
        return validate_model_identifier(selected)

    def confirm_model(self, request: InstallRequest, model: str) -> None:
        authorization = request.authorize_model
        if authorization is None:
            authorization = _confirm(
                _require_interaction(self._interaction),
                f"Set {model} as Harpia's default Ollaya decider model?",
            )
        if not authorization:
            raise RealInstallError("The Harpia default model was not confirmed")

    def authorize_download(self, request: InstallRequest, model: str) -> None:
        authorization = request.authorize_model_download
        if authorization is None:
            authorization = _confirm(
                _require_interaction(self._interaction),
                f"Download and load Ollaya model {model}?",
            )
        if not authorization:
            raise RealInstallError("Ollaya model download was not authorized")

    def bootstrap_model(self, model: str) -> None:
        self.progress(f"Downloading Ollaya model {model}")
        streaming = getattr(self._runner, "run_streaming", None)
        try:
            if callable(streaming):
                pull = streaming(
                    ("ollaya", "pull", model),
                    on_output=lambda _output: None,
                )
            else:
                pull = self._runner.run(("ollaya", "pull", model))
        except Exception:
            raise RealInstallError("Ollaya model download failed") from None
        if pull.returncode != 0:
            raise RealInstallError(
                f"Ollaya model download failed with exit code {pull.returncode}."
            )
        self.progress(f"Loading Ollaya model {model}")
        questions = json.dumps(
            {
                "harpia_ready": {
                    "type": "choice",
                    "instructions": "Is this Ollaya model ready for typed decisions?",
                    "criteria": ["ready", "unavailable"],
                }
            },
            separators=(",", ":"),
        )
        try:
            run = self._runner.run(
                (
                    "ollaya",
                    "run",
                    model,
                    "--questions",
                    questions,
                    "--format",
                    "json",
                    "Harpia installer model verification.",
                )
            )
        except Exception:
            raise RealInstallError("Ollaya model load failed") from None
        if run.returncode != 0:
            raise RealInstallError("Ollaya model load failed")

    def verify(
        self, endpoint: OllayaEndpoint, model: str
    ) -> DecisionVerification:
        try:
            self._gateway.verify_model(
                endpoint, "harpia-installer-nonexistent-model"
            )
        except ModelNotFoundError:
            pass
        except OllayaResponseError:
            raise RealInstallError(
                "Ollaya negative-control response was malformed"
            ) from None
        except Exception:
            raise RealInstallError(
                "Ollaya negative-control transport failed"
            ) from None
        else:
            raise RealInstallError(
                "Ollaya negative control did not return MODEL_NOT_FOUND"
            )
        try:
            verification = self._gateway.verify_model(endpoint, model)
        except ModelNotFoundError:
            raise RealInstallError(
                f"Ollaya selected model was not found: {model}"
            ) from None
        except OllayaResponseError:
            raise RealInstallError(
                "Ollaya selected-model response was malformed"
            ) from None
        except Exception:
            raise RealInstallError(
                "Ollaya selected-model transport failed"
            ) from None
        if not isinstance(verification, DecisionVerification):
            raise RealInstallError("Ollaya /api/decide verification was malformed")
        return verification


def _is_loopback(endpoint: OllayaEndpoint) -> bool:
    return urlsplit(endpoint.base_url).hostname in {"localhost", "127.0.0.1"}


def _ollaya_compute_target(
    endpoint: OllayaEndpoint,
    gpu_detector: Any,
    preserved: str | None,
) -> str:
    if preserved is not None:
        return preserved
    if not _is_loopback(endpoint):
        return "remote"
    if gpu_detector is None:
        return "unknown"
    try:
        gpu = gpu_detector.detect()
    except Exception:
        return "unknown"
    if gpu is None or getattr(gpu, "detection_failed", False):
        return "unknown"
    return "gpu" if getattr(gpu, "available", False) else "cpu"


def _new_document(
    raw: dict[str, Any],
    *,
    provider: str,
    endpoint_url: str | None,
    model: str | None,
    auth_reference: str | None,
    compute_target: str,
) -> dict[str, Any]:
    document = copy.deepcopy(raw)
    decider = document["decider"]
    decider["provider"] = provider
    decider["endpoint_url"] = endpoint_url
    decider["model"] = model
    decider["auth_reference"] = auth_reference
    decider["compute_target"] = compute_target
    return document


def _save_config(
    document: dict[str, Any], path: Path, expected_bytes: bytes,
    *, restore_bytes: bytes | None = None,
) -> None:
    try:
        save_global_config(
            document, path, expected_bytes=expected_bytes, restore_bytes=restore_bytes
        )
    except GlobalConfigError as exc:
        if "changed" in str(exc):
            raise SystemOneError("Global configuration changed") from None
        raise SystemOneError(
            "Global configuration could not be saved"
        ) from None


def _publish_and_save(
    *,
    store: SecretStore,
    new_credential: str | None,
    replace_existing: bool,
    config_path: Path,
    original_document: dict[str, Any],
    original_bytes: bytes,
    new_document: dict[str, Any] | None,
) -> None:
    """Save config with deferred secret publication and compensation."""

    config_changed = new_document is not None and new_document != original_document
    commit: Any = None
    published_immediately = False
    if new_credential is not None:
        try:
            with secret_store.defer_secret_persistence() as persistence:
                store.store(
                    JEV_AUTH_REFERENCE,
                    new_credential,
                    confirm_replace=replace_existing,
                )
            commit = getattr(persistence, "commit", None)
            published_immediately = commit is None
        except secret_store.CredentialAlreadyStoredError:
            raise SystemOneError(
                "Credential replacement requires confirmation"
            ) from None
        except secret_store.SecretStoreError:
            raise SystemOneError(_STORAGE_UNAVAILABLE) from None
    if config_changed:
        assert new_document is not None
        try:
            _save_config(new_document, config_path, original_bytes)
        except SystemOneError:
            if published_immediately:
                raise SystemOneRollbackIncompleteError(
                    "System One update was incomplete; "
                    "the stored credential may have changed"
                ) from None
            raise
    if commit is not None:
        try:
            commit.commit()
        except Exception:
            secret_ok = True
            try:
                commit.rollback()
            except Exception:
                secret_ok = False
            config_ok = True
            if config_changed:
                try:
                    current_bytes = config_path.read_bytes()
                    _save_config(
                        original_document, config_path, current_bytes,
                        restore_bytes=original_bytes,
                    )
                except Exception:
                    config_ok = False
            if not (secret_ok and config_ok):
                raise SystemOneRollbackIncompleteError(
                    "System One update was incomplete; "
                    "recovery of the previous configuration may be required"
                ) from None
            raise SystemOneError("Jev credential could not be saved") from None


def set_system_one(request: SetSystemOneRequest) -> SetSystemOneResult:
    """Set the single global System One provider, model, or credential."""

    # Syntactic combination rules fail before any prompt or write.
    if request.provider not in (None, "ollaya", "jev", "none"):
        raise SystemOneError("Unsupported System One provider")
    if request.provider == "none" and (
        request.model is not None or request.credential
    ):
        raise SystemOneError(
            "Provider none cannot be combined with a model or credential"
        )
    if request.credential and request.provider == "ollaya":
        raise SystemOneError(
            "A credential update is only available for Jev"
        )
    if request.model is not None:
        try:
            request_model: str | None = validate_model_identifier(request.model)
        except Exception:
            raise SystemOneError(
                "model must be a non-empty identifier"
            ) from None
    else:
        request_model = None

    config_path, original_bytes, raw, config = _read_global(
        request.global_config_path
    )
    current = config.decider
    interaction = request.interaction

    lazy: dict[str, Any] = {}

    def gateway() -> Any:
        if "gateway" not in lazy:
            lazy["gateway"] = request.ollaya_gateway or _production_gateway()
        return lazy["gateway"]

    def runner() -> Any:
        if "runner" not in lazy:
            lazy["runner"] = request.runner or _production_runner()
        return lazy["runner"]

    def detector() -> Any:
        if "detector" not in lazy:
            lazy["detector"] = request.ollaya_detector or _production_detector(
                runner()
            )
        return lazy["detector"]

    def gpu_detector() -> Any:
        if "gpu" not in lazy:
            lazy["gpu"] = (
                request.gpu_detector or _production_gpu_detector(runner())
            )
        return lazy["gpu"]

    def store() -> SecretStore:
        if "store" not in lazy:
            lazy["store"] = request.secret_store or (
                secret_store.create_secret_store()
            )
        return cast(SecretStore, lazy["store"])

    def jev_factory() -> JevClientFactory:
        if "jev" not in lazy:
            lazy["jev"] = request.jev_client_factory or _production_jev_client
        return cast(JevClientFactory, lazy["jev"])

    def ollaya_collaborators() -> _OllayaCollaborators:
        return _OllayaCollaborators(
            interaction, gateway(), detector(), runner(), request_model
        )

    def finish_none() -> SetSystemOneResult:
        document = _new_document(
            raw,
            provider="none",
            endpoint_url=None,
            model=None,
            auth_reference=None,
            compute_target="unknown",
        )
        changed = document != raw
        _publish_and_save(
            store=store(),
            new_credential=None,
            replace_existing=False,
            config_path=config_path,
            original_document=raw,
            original_bytes=original_bytes,
            new_document=document,
        )
        return SetSystemOneResult(
            provider="none",
            endpoint_url=None,
            model=None,
            compute_target="unknown",
            changed=changed,
        )

    def finish_jev(
        model: str, new_credential: str | None, had_previous: bool
    ) -> SetSystemOneResult:
        document = _new_document(
            raw,
            provider="jev",
            endpoint_url=JEV_ENDPOINT_URL,
            model=model,
            auth_reference=JEV_AUTH_REFERENCE,
            compute_target="remote",
        )
        _publish_and_save(
            store=store(),
            new_credential=new_credential,
            replace_existing=had_previous,
            config_path=config_path,
            original_document=raw,
            original_bytes=original_bytes,
            new_document=document,
        )
        return SetSystemOneResult(
            provider="jev",
            endpoint_url=JEV_ENDPOINT_URL,
            model=model,
            compute_target="remote",
            credential_updated=new_credential is not None,
            changed=document != raw or new_credential is not None,
        )

    def finish_ollaya_provider_flow() -> SetSystemOneResult:
        collaborators = ollaya_collaborators()
        try:
            detector_present = bool(detector().detect())
        except Exception:
            detector_present = False
        install_request = InstallRequest(
            repository_root=Path.cwd(),
            managed_root=Path.cwd(),
            endpoint_url=None,
            decider_model=request_model,
            provider="ollaya",
        )
        endpoint, model, _verification = coordinate_onboarding(
            collaborators, install_request, detector_present
        )
        if endpoint is None or model is None:
            raise SystemOneError("Ollaya onboarding did not select a model")
        preserved = (
            current.compute_target
            if current.provider == "ollaya"
            and current.endpoint_url == endpoint.base_url
            else None
        )
        target = _ollaya_compute_target(endpoint, gpu_detector(), preserved)
        document = _new_document(
            raw,
            provider="ollaya",
            endpoint_url=endpoint.base_url,
            model=model,
            auth_reference=None,
            compute_target=target,
        )
        _publish_and_save(
            store=store(),
            new_credential=None,
            replace_existing=False,
            config_path=config_path,
            original_document=raw,
            original_bytes=original_bytes,
            new_document=document,
        )
        return SetSystemOneResult(
            provider="ollaya",
            endpoint_url=endpoint.base_url,
            model=model,
            compute_target=target,
            changed=document != raw,
        )

    try:
        if request.provider == "none":
            return finish_none()

        # Credential-only mode: active provider must be Jev.
        if request.credential and request.provider is None and request_model is None:
            if current.provider != "jev":
                raise SystemOneError(
                    "A credential update is only available when Jev is the "
                    "active System One provider"
                )
            assert current.model is not None
            new_credential, had_previous = _update_credential_only(
                interaction=interaction,
                store=store(),
                factory=jev_factory(),
                current_model=current.model,
            )
            _publish_and_save(
                store=store(),
                new_credential=new_credential,
                replace_existing=had_previous,
                config_path=config_path,
                original_document=raw,
                original_bytes=original_bytes,
                new_document=None,
            )
            return SetSystemOneResult(
                provider="jev",
                endpoint_url=current.endpoint_url,
                model=current.model,
                compute_target=current.compute_target,
                credential_updated=True,
                changed=True,
            )

        # Model-only mode (optionally with a Jev credential update).
        if request.provider is None and request_model is not None:
            if current.provider in {"none", "undecided"}:
                raise SystemOneError(
                    "A model can only be updated when a provider is configured"
                )
            if request.credential:
                if current.provider != "jev":
                    raise SystemOneError(
                        "A credential update is only available for Jev"
                    )
                jev_model, enroll_credential, enroll_had = _enroll_jev(
                    interaction=interaction,
                    store=store(),
                    factory=jev_factory(),
                    selected_model=request_model,
                    force_new=True,
                )
                return finish_jev(jev_model, enroll_credential, enroll_had)
            if current.provider == "ollaya":
                endpoint = OllayaEndpoint.from_url(
                    cast(str, current.endpoint_url)
                )
                collaborators = ollaya_collaborators()
                if not collaborators.probe(endpoint):
                    raise SystemOneError(
                        "Configured Ollaya endpoint is unavailable"
                    )
                tags = collaborators.discover(endpoint)
                if request_model not in tags.models:
                    raise SystemOneError(
                        f"Selected Ollaya model is not available: {request_model}"
                    )
                collaborators.verify(endpoint, request_model)
                document = _new_document(
                    raw,
                    provider="ollaya",
                    endpoint_url=current.endpoint_url,
                    model=request_model,
                    auth_reference=None,
                    compute_target=current.compute_target,
                )
                _publish_and_save(
                    store=store(),
                    new_credential=None,
                    replace_existing=False,
                    config_path=config_path,
                    original_document=raw,
                    original_bytes=original_bytes,
                    new_document=document,
                )
                return SetSystemOneResult(
                    provider="ollaya",
                    endpoint_url=current.endpoint_url,
                    model=request_model,
                    compute_target=current.compute_target,
                    changed=document != raw,
                )
            # Jev model-only: stored credential is required, never prompted.
            credential = _lookup(store())
            if credential is None:
                raise SystemOneError(
                    "No stored Jev credential is available"
                )
            try:
                _jev_validate(credential, request_model, jev_factory(), None)
            except _JevAuthRejected:
                raise SystemOneError(_JEV_INVALID) from None
            document = _new_document(
                raw,
                provider="jev",
                endpoint_url=current.endpoint_url,
                model=request_model,
                auth_reference=current.auth_reference,
                compute_target=current.compute_target,
            )
            _publish_and_save(
                store=store(),
                new_credential=None,
                replace_existing=False,
                config_path=config_path,
                original_document=raw,
                original_bytes=original_bytes,
                new_document=document,
            )
            return SetSystemOneResult(
                provider="jev",
                endpoint_url=current.endpoint_url,
                model=request_model,
                compute_target=current.compute_target,
                changed=document != raw,
            )

        if request.provider == "jev":
            jev_model, enroll_credential, enroll_had = _enroll_jev(
                interaction=interaction,
                store=store(),
                factory=jev_factory(),
                selected_model=request_model,
                force_new=request.credential,
            )
            return finish_jev(jev_model, enroll_credential, enroll_had)

        if request.provider == "ollaya":
            return finish_ollaya_provider_flow()

        # Full interactive selection.
        pair = _require_interaction(interaction)
        provider = select_provider(None, pair)
        if provider == "none":
            return finish_none()
        if provider == "jev":
            jev_model, enroll_credential, enroll_had = _enroll_jev(
                interaction=pair,
                store=store(),
                factory=jev_factory(),
                selected_model=None,
                force_new=False,
            )
            return finish_jev(jev_model, enroll_credential, enroll_had)
        return finish_ollaya_provider_flow()
    except SystemOneError:
        raise
    except _JevAuthRejected:
        raise SystemOneError(_JEV_INVALID) from None
    except (EOFError, StopIteration, KeyboardInterrupt):
        raise SystemOneError(_CANCELLED) from None
    except RealInstallError as exc:
        message = str(exc)
        raise SystemOneError(
            message or "System One provider setup failed"
        ) from None
    except InstallError as exc:
        message = str(exc)
        raise SystemOneError(
            message or "System One provider setup failed"
        ) from None
