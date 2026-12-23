"""System One provider selection and credential/model onboarding."""

from __future__ import annotations

from collections.abc import Sequence
from contextlib import nullcontext
from typing import Protocol, cast

from harpia.secret_store import SecretCommit

from .contracts import (
    DEFAULT_OLLAYA_ENDPOINT,
    JEV_AUTH_REFERENCE,
    DecisionVerification,
    InstallRequest,
    OllayaEndpoint,
    RealInstallError,
    TagsResponse,
    validate_model_identifier,
)
from .terminal_progress import safe_print


class EnrollmentPrompt(Protocol):
    def choose(self, message: str, options: Sequence[str]) -> str: ...
    def confirm(self, message: str) -> bool: ...


def select_provider(provider: str | None, prompt: EnrollmentPrompt) -> str:
    choices = {
        "Install without System One (no decider)": "none",
        "Use Ollaya": "ollaya",
        "Use Jev": "jev",
    }
    if provider is None:
        selected = prompt.choose("Choose a System One provider", tuple(choices))
        if selected not in choices:
            raise RealInstallError("Invalid provider selection")
        return choices[selected]
    if provider not in choices.values():
        raise RealInstallError("Unsupported installer provider")
    return provider


def _validate_jev_model(prompt: EnrollmentPrompt, credential: str) -> str:
    from harpia.decider.contracts import DecisionFailure, DecisionFailureCategory

    try:
        from harpia.decider.jev_client import JevClient, JevConfig
    except ImportError:
        raise RealInstallError("Jev provider dependencies are unavailable") from None

    try:
        discovery = JevClient(JevConfig(model="", credential=credential))
        models = tuple(
            validate_model_identifier(m["name"]) for m in discovery.list_models()
        )
        if not models or any(credential in name for name in models):
            raise RealInstallError("Invalid Jev model discovery response")
        selected = prompt.choose("Select a discovered Jev model", models)
        if selected not in models:
            raise RealInstallError("Invalid Jev model selection")
        client = JevClient(JevConfig(model=selected, credential=credential))
        client.decide(
            question="Is the model ready for typed decisions?",
            response_type="choice",
            options=(
                {"id": "ready", "description": "Ready"},
                {"id": "unavailable", "description": "Unavailable"},
            ),
            state="Harpia installation readiness check.",
        )
        return selected
    except DecisionFailure as exc:
        if exc.category == DecisionFailureCategory.AUTHENTICATION:
            raise RealInstallError("Jev authentication failed") from None
        raise RealInstallError("Jev provider unavailable or invalid response") from None


def _enroll_jev(
    prompt: EnrollmentPrompt, *, defer: bool
) -> tuple[str, SecretCommit | None]:
    """Enroll Jev while optionally retaining a deferred publication handle."""
    from harpia import secret_store

    try:
        store = secret_store.create_secret_store()
        credential = store.lookup(JEV_AUTH_REFERENCE)
        replace = credential is not None and prompt.confirm(
            "Replace the stored Jev credential instead of reusing it?"
        )
        needs_store = credential is None or replace
        if needs_store:
            credential = secret_store.read_secret_input("Jev credential: ")
        if not credential or not all(32 < ord(char) < 127 for char in credential):
            raise RealInstallError("Invalid Jev authentication credential")
        selected = _validate_jev_model(prompt, credential)
        context = (
            secret_store.defer_secret_persistence()
            if defer
            else nullcontext(None)
        )
        with context as persistence:
            if needs_store:
                store.store(JEV_AUTH_REFERENCE, credential, confirm_replace=replace)
            commit = getattr(persistence, "commit", None)
        return selected, cast(SecretCommit | None, commit)
    except secret_store.CredentialAlreadyStoredError:
        raise RealInstallError("Credential replacement requires confirmation") from None
    except secret_store.SecretStoreError:
        raise RealInstallError(
            "Secure Jev credential storage or input is unavailable"
        ) from None


def enroll_jev(prompt: EnrollmentPrompt) -> str:
    """Validate a credential and publish it immediately for legacy callers."""

    selected, _ = _enroll_jev(prompt, defer=False)
    return selected


def enroll_jev_deferred(prompt: EnrollmentPrompt) -> tuple[str, SecretCommit | None]:
    """Validate a credential and retain its publication for lifecycle commit."""

    return _enroll_jev(prompt, defer=True)


class OnboardingCollaborators(Protocol):
    """Typed installer operations needed by the onboarding coordinator."""

    def progress(self, message: str) -> None: ...
    def probe(self, endpoint: OllayaEndpoint) -> bool: ...
    def discover(self, endpoint: OllayaEndpoint) -> TagsResponse: ...
    def choose(self, message: str, options: Sequence[str]) -> str: ...
    def text(self, message: str) -> str: ...
    def confirm(self, message: str) -> bool: ...
    def install_ollaya(self, request: InstallRequest) -> bool: ...
    def choose_recommended_model(self) -> str: ...
    def choose_model(self, models: Sequence[str]) -> str: ...
    def confirm_model(self, request: InstallRequest, model: str) -> None: ...
    def authorize_download(self, request: InstallRequest, model: str) -> None: ...
    def bootstrap_model(self, model: str) -> None: ...
    def verify(self, endpoint: OllayaEndpoint, model: str) -> DecisionVerification: ...


def _choose_existing_endpoint(
    collaborators: OnboardingCollaborators,
    *,
    local_available: bool,
    recheck_local_on_selection: bool = True,
) -> tuple[OllayaEndpoint | None, TagsResponse | None, bool]:
    """Repeat source selection until an existing endpoint or setup is chosen."""

    local = OllayaEndpoint.from_url(DEFAULT_OLLAYA_ENDPOINT)
    while True:
        if local_available:
            options = ("Use local Ollaya", "Enter another URL")
            message = "Choose another Ollaya source"
        else:
            options = ("Set up local Ollaya", "Enter another URL")
            message = "Local Ollaya is unavailable. Choose a setup source"
        choice = collaborators.choose(message, options)
        if choice == "Set up local Ollaya":
            return None, None, True
        if choice == "Use local Ollaya":
            if local_available and (
                not recheck_local_on_selection or collaborators.probe(local)
            ):
                return local, collaborators.discover(local), False
            safe_print(f"Ollaya endpoint is unavailable: {local.base_url}", flush=True)
            local_available = False
            continue
        alternate = OllayaEndpoint.from_url(
            collaborators.text("Existing Ollaya endpoint (IPv4 address or full URL)")
        )
        if collaborators.probe(alternate):
            return alternate, collaborators.discover(alternate), False
        safe_print(f"Ollaya endpoint is unavailable: {alternate.base_url}", flush=True)


def coordinate_onboarding(
    collaborators: OnboardingCollaborators,
    request: InstallRequest,
    detector_present: bool,
) -> tuple[OllayaEndpoint | None, str | None, DecisionVerification | None]:
    """Complete Ollaya-first onboarding before managed files are changed."""

    provider = select_provider(request.provider, collaborators)
    if provider == "none":
        return None, None, None
    if provider != "ollaya":
        raise RealInstallError("Ollaya onboarding requires the Ollaya provider")
    local = OllayaEndpoint.from_url(DEFAULT_OLLAYA_ENDPOINT)
    endpoint: OllayaEndpoint | None = None
    tags: TagsResponse | None = None
    setup_selected = False
    local_available = False

    if request.endpoint_url is None:
        collaborators.progress(
            f"Probing local Ollaya endpoint {DEFAULT_OLLAYA_ENDPOINT}"
        )
        local_available = collaborators.probe(local)
        endpoint, tags, setup_selected = _choose_existing_endpoint(
            collaborators,
            local_available=local_available,
            recheck_local_on_selection=False,
        )
    else:
        configured = OllayaEndpoint.from_url(request.endpoint_url)
        if configured.base_url == local.base_url:
            if detector_present and collaborators.probe(local):
                endpoint, tags = local, collaborators.discover(local)
            else:
                setup_selected = True
        elif collaborators.probe(configured):
            endpoint, tags = configured, collaborators.discover(configured)
        else:
            safe_print(
                f"Ollaya endpoint is unavailable: {configured.base_url}", flush=True
            )
            local_available = collaborators.probe(local)
            endpoint, tags, setup_selected = _choose_existing_endpoint(
                collaborators, local_available=local_available
            )

    if endpoint is None and setup_selected:
        if not detector_present:
            if request.authorize_ollaya_install is None:
                authorization = collaborators.confirm(
                    "Ollaya is unavailable locally. Authorize the official "
                    "Ollaya installer?"
                )
            else:
                authorization = request.authorize_ollaya_install
            if not authorization:
                raise RealInstallError("Ollaya installation was not authorized")
            detector_present = collaborators.install_ollaya(request)
            if detector_present and collaborators.probe(local):
                endpoint, tags = local, collaborators.discover(local)

        if endpoint is None and detector_present:
            selected = collaborators.choose_recommended_model()
            collaborators.confirm_model(request, selected)
            collaborators.authorize_download(request, selected)
            collaborators.bootstrap_model(selected)
            if collaborators.probe(local):
                endpoint, tags = local, collaborators.discover(local)
            if (
                endpoint is not None
                and tags is not None
                and selected not in tags.models
            ):
                raise RealInstallError(
                    f"Ollaya did not report bootstrapped model: {selected}"
                )
            if endpoint is not None and tags is not None:
                return endpoint, selected, collaborators.verify(endpoint, selected)

        if endpoint is None:
            # Bootstrap may not have made a local endpoint available; retain the
            # alternate endpoint path and its retry behavior.
            endpoint, tags, _setup_selected = _choose_existing_endpoint(
                collaborators, local_available=False
            )

    if endpoint is None or tags is None:
        raise RealInstallError("No local Ollaya decider is available")

    if tags.models:
        if request.decider_model is not None:
            model = validate_model_identifier(request.decider_model)
            if model not in tags.models:
                raise RealInstallError(
                    f"Selected Ollaya model is not available: {model}"
                )
            if request.authorize_model is False:
                raise RealInstallError("The Harpia default model was not confirmed")
        else:
            model = collaborators.choose_model(tags.models)
            collaborators.confirm_model(request, model)
    else:
        if endpoint.base_url != local.base_url:
            raise RealInstallError(
                "The alternate Ollaya endpoint has no existing model; "
                "remote model installation is not supported"
            )
        model = collaborators.choose_recommended_model()
        collaborators.confirm_model(request, model)
        collaborators.authorize_download(request, model)
        collaborators.bootstrap_model(model)
        if collaborators.probe(endpoint):
            tags = collaborators.discover(endpoint)
        if model not in tags.models:
            raise RealInstallError(f"Ollaya did not report bootstrapped model: {model}")
    return endpoint, model, collaborators.verify(endpoint, model)
