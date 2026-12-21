"""Extract explicitly authored objectives from a task body."""

import os
import re
import stat
from pathlib import Path

import yaml

from harpia.tasks.gate_selection import TaskHeader
from harpia.tasks.signing import validate_task_header_metadata

_HEADING = re.compile(r"^#{1,2}\s")
_OBJECTIVE = re.compile(r"- (OBJ-[0-9]{3}):\s*(\S.*)")


def read_current_objectives(root: Path) -> tuple[str, tuple[tuple[str, str], ...]]:
    """Read one no-follow task snapshot and validate its signed header."""
    descriptors: list[int] = []
    try:
        fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
        descriptors.append(fd)
        for component in (".harpia", "tasks"):
            fd = os.open(
                component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                dir_fd=fd,
            )
            descriptors.append(fd)
        fd = os.open(
            "current.md", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
            dir_fd=fd,
        )
        descriptors.append(fd)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("invalid current task")
        with os.fdopen(os.dup(fd), "r", encoding="utf-8") as source:
            lines = source.readlines()
        if not lines or lines[0].rstrip("\r\n") != "---":
            raise ValueError("invalid current task")
        closing = next(
            i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"
        )
        header = "".join(lines[:closing + 1])
        metadata = yaml.safe_load("".join(lines[1:closing]))
        TaskHeader.model_validate(metadata)
        validate_task_header_metadata(metadata, header)
        return (
            metadata["task_id"],
            extract_plan_objectives("".join(lines[closing + 1:])),
        )
    except (
        OSError,
        UnicodeError,
        yaml.YAMLError,
        ValueError,
        StopIteration,
        TypeError,
    ):
        raise ValueError("invalid current task") from None
    finally:
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def extract_plan_objectives(body: str) -> tuple[tuple[str, str], ...]:
    lines = body.splitlines()
    headings = [i for i, line in enumerate(lines) if line == "## Plan objectives"]
    if not headings:
        return ()
    if len(headings) != 1:
        raise ValueError("duplicate objective section")
    objectives = []
    seen = set()
    for line in lines[headings[0] + 1:]:
        if _HEADING.match(line):
            break
        if not line.strip():
            continue
        match = _OBJECTIVE.fullmatch(line)
        if not match or match[1] in seen:
            raise ValueError("invalid objective")
        seen.add(match[1])
        objectives.append((match[1], match[2].strip()))
    return tuple(objectives)
