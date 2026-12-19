"""Shared project harness selection and deferred System One handling."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol, cast

from harpia.config.global_config import UNDECIDED_HINT, GlobalConfig, HarnessName
from harpia.engine.requests import SetSystemOneRequest, SystemOneInteraction
from harpia.engine.use_cases.set_system_one import SystemOneError, set_system_one


class HarnessSelectionInteraction(Protocol):
    def choose_harness(self, harnesses: tuple[HarnessName, ...]) -> HarnessName: ...

    def inform(self, message: str) -> None: ...

    def confirm_system_one(self, message: str) -> bool: ...


@dataclass(frozen=True)
class HarnessSelection:
    """The selected operational harness and the global status snapshot."""

    harness: HarnessName
    registered: tuple[HarnessName, ...]
    detected: tuple[HarnessName, ...]
    compatible: tuple[HarnessName, ...]


class HarnessSelectionError(ValueError):
    """Raised when no safe project harness can be selected."""


def _status_values(
    global_config: GlobalConfig,
) -> tuple[tuple[HarnessName, ...], tuple[HarnessName, ...], tuple[HarnessName, ...]]:
    settings = global_config.harness
    return (
        tuple(settings.detected),
        tuple(settings.compatible),
        tuple(settings.registered),
    )


def select_registered_harness(
    global_config: GlobalConfig,
    interaction: HarnessSelectionInteraction | None = None,
    *,
    non_interactive: bool = False,
) -> HarnessSelection:
    """Select only from registered harnesses without refreshing registration."""

    detected, compatible, registered = _status_values(global_config)
    non_operational = tuple(item for item in detected if item not in registered)
    non_operational += tuple(
        item
        for item in compatible
        if item not in registered and item not in non_operational
    )
    if non_operational and interaction is not None:
        interaction.inform(
            "Detected/compatible harnesses not registered (informational only): "
            + ", ".join(non_operational)
        )
    if not registered:
        detected_text = ", ".join(detected) or "none"
        compatible_text = ", ".join(compatible) or "none"
        raise HarnessSelectionError(
            "No registered harness is available; no project files were written. "
            f"Detected: {detected_text}. Compatible: {compatible_text}. "
            "Detected or compatible harnesses are non-operational until registered."
        )
    if len(registered) == 1:
        return HarnessSelection(registered[0], registered, detected, compatible)
    if non_interactive or interaction is None:
        raise HarnessSelectionError(
            "Multiple registered harnesses are available; an interactive harness "
            "selection is required and no project files were written."
        )
    choose = getattr(interaction, "choose_harness", None)
    if not callable(choose):
        raise HarnessSelectionError(
            "Multiple registered harnesses are available, but no harness "
            "selection interaction was provided; no project files were written."
        )
    try:
        selected = choose(registered)
    except (EOFError, StopIteration) as exc:
        raise HarnessSelectionError(
            "Harness selection was cancelled; no project files were written."
        ) from exc
    except (ValueError, TypeError) as exc:
        raise HarnessSelectionError(
            "Invalid harness selection; choose one of the registered harnesses. "
            "No project files were written."
        ) from exc
    if selected not in registered:
        raise HarnessSelectionError(
            "Invalid harness selection; choose one of the registered harnesses. "
            "No project files were written."
        )
    return HarnessSelection(selected, registered, detected, compatible)


def selected_project_harness(harnesses: list[str] | tuple[str, ...]) -> str:
    """Return the one harness persisted for a project."""

    if len(harnesses) == 1:
        return harnesses[0]
    raise ValueError("Project configuration must select exactly one harness")


def configure_undecided_system_one(
    global_config: GlobalConfig,
    global_config_path: Path | None,
    interaction: object,
) -> None:
    """Delegate an undecided provider choice to the shared System One use case."""

    decider = getattr(global_config, "decider", None)
    if decider is None or getattr(decider, "provider", None) != "undecided":
        return
    confirm = getattr(interaction, "confirm_system_one", None)
    if not callable(confirm):
        raise HarnessSelectionError(
            "System One is undecided; interactive configuration is required "
            "before initialization."
        )
    try:
        configure = bool(confirm("System One is undecided. Configure a provider now?"))
    except (EOFError, StopIteration, KeyboardInterrupt) as exc:
        raise HarnessSelectionError(
            "System One setup was cancelled; no project files were written."
        ) from exc
    except Exception as exc:
        raise HarnessSelectionError(
            "System One setup failed; no project files were written."
        ) from exc
    system_interaction: SystemOneInteraction | None
    factory = getattr(interaction, "system_one_interaction", None)
    if callable(factory):
        system_interaction = cast(SystemOneInteraction, factory())
    elif all(
        callable(getattr(interaction, name, None))
        for name in ("choose", "confirm", "text", "inform", "read_secret")
    ):
        system_interaction = cast(SystemOneInteraction, interaction)
    else:
        system_interaction = None
    try:
        set_system_one(
            SetSystemOneRequest(
                provider=None if configure else "none",
                interaction=system_interaction,
                global_config_path=global_config_path,
            )
        )
    except SystemOneError as exc:
        if "cancelled" in str(exc).casefold():
            raise HarnessSelectionError(
                "System One setup was cancelled; no project files were written."
            ) from exc
        raise HarnessSelectionError(
            "System One setup failed; no project files were written."
        ) from exc
    except (EOFError, StopIteration, KeyboardInterrupt) as exc:
        raise HarnessSelectionError(
            "System One setup was cancelled; no project files were written."
        ) from exc
    except Exception as exc:
        raise HarnessSelectionError(
            "System One setup failed; no project files were written."
        ) from exc
    if not configure:
        inform = getattr(interaction, "inform", None)
        if callable(inform):
            inform(UNDECIDED_HINT)


__all__ = [
    "HarnessSelection",
    "HarnessSelectionError",
    "configure_undecided_system_one",
    "selected_project_harness",
    "select_registered_harness",
]
