from __future__ import annotations

import typer

_DIAGNOSTIC_PHRASES = {
    "index_corrupt": (
        "the coordination index could not be read (it is corrupt or invalid)"
    ),
    "unsupported_schema_version": (
        "the coordination index uses an unsupported schema version"
    ),
    "index_write_failed": "the coordination index could not be written",
    "identity_family_mismatch": (
        "the index already records this instance under a different family"
    ),
    "edge_updated": (
        "the coordination index recorded a different parent instance; "
        "it was updated from the local identity"
    ),
    "locator_healed": (
        "the coordination index pointed at this instance's previous "
        "location; it was updated to the current location"
    ),
}


_CONFLICT_DIAGNOSTICS = ("identity_family_mismatch",)



def _echo_coordination_state(
    registered_message: str,
    coordination: str,
    diagnostic: str | None,
    *,
    retry_on_rerun: bool = False,
    locator_healed: bool = False,
    previous_derived_from_instance_id: str | None = None,
    new_derived_from_instance_id: str | None = None,
) -> None:
    if coordination == "registered":
        typer.echo(registered_message)
        if locator_healed or diagnostic == "locator_healed":
            phrase = _DIAGNOSTIC_PHRASES["locator_healed"]
            typer.echo(f"Coordination healing: {phrase} [locator_healed].")
        if diagnostic == "edge_updated":
            phrase = _DIAGNOSTIC_PHRASES["edge_updated"]
            typer.echo(
                f"Coordination healing: {phrase} "
                f"(parent {previous_derived_from_instance_id or 'none'} -> "
                f"{new_derived_from_instance_id or 'none'}) [edge_updated]."
            )
        return
    phrase = _DIAGNOSTIC_PHRASES.get(
        diagnostic or "", "coordination registration did not complete"
    )
    if coordination == "unavailable":
        next_step = (
            "repair or remove the coordination index; rerunning dev setup "
            "will retry coordination"
            if retry_on_rerun
            else "repair or remove the coordination index; this instance "
            "will not be registered automatically"
        )
    elif diagnostic == "index_write_failed":
        next_step = (
            "make the coordination index location writable; rerunning dev "
            "setup will retry coordination"
            if retry_on_rerun
            else "make the coordination index location writable; this "
            "instance will not be registered automatically"
        )
    elif diagnostic in _CONFLICT_DIAGNOSTICS:
        next_step = (
            "reconcile this instance with the coordination index manually; "
            "the instance will not be adopted automatically"
        )
    else:
        next_step = (
            "reconcile the instance copies manually; the instance will not "
            "be adopted automatically"
        )
    detail = f" [{diagnostic}]" if diagnostic else ""
    typer.echo(
        f"The local result is valid and usable; central coordination is "
        f"{coordination}: {phrase}{detail}. Next step: {next_step}."
    )

