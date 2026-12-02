"""Task-signature application use cases."""

from harpia.engine.requests import FinalizeTaskRequest, SignTaskRequest
from harpia.tasks.signing import TaskSignature
from harpia.tasks.signing import finalize_task as apply_finalization
from harpia.tasks.signing import sign_task as sign_metadata


def sign_task(request: SignTaskRequest) -> TaskSignature:
    """Sign task metadata without filesystem or model side effects."""
    return sign_metadata(request.draft)


def finalize_task(request: FinalizeTaskRequest) -> TaskSignature:
    """Finalize a signed task without changing its identity."""
    return apply_finalization(
        request.signature,
        result_summary=request.result_summary,
        verification_summary=request.verification_summary,
        status=request.status,
        replacement_task=request.replacement_task,
    )


# Explicit aliases keep the dispatcher terminology readable for callers.
sign_task_use_case = sign_task
finalize_task_use_case = finalize_task
