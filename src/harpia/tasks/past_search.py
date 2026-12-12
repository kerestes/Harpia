"""Read-only keyword scan of strict version-2 past-task archives.

This module is the read owner for ``search_past_tasks``.  It scans only the
direct ``.md`` children of the resolved instance's
``.harpia/tasks/past/`` in name order, in pure Python (no shell/grep).  The
non-recursion excludes ``past/findings/`` by construction.  Only archives
whose strict version-2 header parses (``TaskHeader`` plus
``validate_task_header_metadata``, imported unchanged) are eligible;
symlinked, non-regular, unreadable, BOM-prefixed, legacy, or malformed
``.md`` files are skipped and counted.  An existing but unsafe ``past``
chain (a symlinked or non-directory component) fails closed with a
sanitized ``SearchPastTasksError``; an absent ``past/`` is an explicit
empty scan.  Bodies are used only for local keyword presence/counting and
never leave this scan result as body text.
"""

from __future__ import annotations

import stat
from dataclasses import dataclass
from functools import cmp_to_key
from pathlib import Path
from typing import Literal

import yaml
from pydantic import ValidationError

from harpia.tasks.gate_selection import TaskHeader
from harpia.tasks.signing import validate_task_header_metadata

MatchTier = Literal["header_keywords", "header", "body"]

_TIER_RANK: dict[str, int] = {"header_keywords": 0, "header": 1, "body": 2}
_UNSAFE_CHAIN_MESSAGE = "Past-task archive directory is unsafe"
_UNAVAILABLE_MESSAGE = "Past-task archive is unavailable"


class SearchPastTasksError(ValueError):
    """Past-task search cannot proceed, or its inputs are invalid."""


@dataclass(frozen=True)
class PastTaskMatch:
    """One eligible archive matching at least one normalized keyword."""

    task_id: str
    date: str
    status: str
    module: str
    objective: str
    scope_summary: str
    keywords: tuple[str, ...]
    result_summary: str | None
    verification_summary: str | None
    archive_path: Path
    match_tier: MatchTier
    matched_keywords: tuple[str, ...]
    total_occurrences: int


@dataclass(frozen=True)
class PastSearchScan:
    """Deterministic scan outcome for one resolved instance."""

    candidates: tuple[PastTaskMatch, ...]
    keyword_match_counts: dict[str, int]
    scanned_count: int
    skipped_count: int


def _past_directory(root: Path) -> Path | None:
    """Return the ``past/`` directory, ``None`` when absent, else fail closed."""

    current = root
    for part in (".harpia", "tasks", "past"):
        current = current / part
        try:
            mode = current.lstat().st_mode
        except FileNotFoundError:
            return None
        except OSError as exc:
            raise SearchPastTasksError(_UNSAFE_CHAIN_MESSAGE) from exc
        if stat.S_ISLNK(mode) or not stat.S_ISDIR(mode):
            raise SearchPastTasksError(_UNSAFE_CHAIN_MESSAGE)
    return current


def _byte_lines(raw: bytes) -> list[bytes]:
    lines: list[bytes] = []
    start = 0
    while start < len(raw):
        index = raw.find(b"\n", start)
        if index == -1:
            lines.append(raw[start:])
            break
        lines.append(raw[start : index + 1])
        start = index + 1
    return lines


def _parse_header(raw: bytes) -> tuple[TaskHeader, str] | None:
    """Parse the strict version-2 header, or return ``None`` when ineligible."""

    if raw.startswith(b"\xef\xbb\xbf"):
        return None
    lines = _byte_lines(raw)
    if not lines or lines[0].rstrip(b"\r\n") != b"---":
        return None
    closing = next(
        (
            index
            for index, line in enumerate(lines[1:], 1)
            if line.rstrip(b"\r\n") == b"---"
        ),
        None,
    )
    if closing is None:
        return None
    header_bytes = b"".join(lines[: closing + 1])
    try:
        header_text = header_bytes.decode("utf-8")
        metadata: object = yaml.safe_load(
            b"".join(lines[1:closing]).decode("utf-8")
        )
        validated = TaskHeader.model_validate(metadata)
        validate_task_header_metadata(metadata, header_text)
    except (
        UnicodeError,
        yaml.YAMLError,
        ValidationError,
        ValueError,
        TypeError,
        RecursionError,
    ):
        return None
    return validated, header_text


def _match(
    entry: Path,
    raw: bytes,
    keywords: tuple[str, ...],
    needles: tuple[bytes, ...],
) -> tuple[PastTaskMatch | None, bool]:
    """Match one archive, returning ``(match, eligible)``."""

    parsed = _parse_header(raw)
    if parsed is None:
        return None, False
    header, header_text = parsed
    # Presence phase on lowered bytes: cheap ASCII folding for speed.  Exact
    # Unicode counting below applies only to files passing this phase, so a
    # rare all-caps accented term can be missed here (disclosed v1 limit).
    lowered = raw.lower()
    if not any(needle in lowered for needle in needles):
        return None, True
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        # The header already decoded strictly; a non-UTF-8 body must not
        # hide one archive behind a wholesale failure.  Replacement
        # characters cannot create a keyword occurrence.
        text = raw.decode("utf-8", errors="replace")
    folded = text.casefold()
    counts = {keyword: folded.count(keyword) for keyword in keywords}
    matched = tuple(keyword for keyword in keywords if counts[keyword] > 0)
    if not matched:
        return None, True
    header_folded = header_text.casefold()
    if any(
        keyword in entry_text.casefold()
        for entry_text in header.keywords
        for keyword in matched
    ):
        tier: MatchTier = "header_keywords"
    elif any(keyword in header_folded for keyword in matched):
        tier = "header"
    else:
        tier = "body"
    try:
        archive_path = entry.resolve()
    except (OSError, RuntimeError):
        archive_path = entry.absolute()
    return PastTaskMatch(
        task_id=header.task_id,
        date=header.date,
        status=header.status,
        module=header.module,
        objective=header.objective,
        scope_summary=header.scope_summary,
        keywords=tuple(header.keywords),
        result_summary=header.result_summary,
        verification_summary=header.verification_summary,
        archive_path=archive_path,
        match_tier=tier,
        matched_keywords=matched,
        total_occurrences=sum(counts.values()),
    ), True


def compare_evaluation_order(left: PastTaskMatch, right: PastTaskMatch) -> int:
    """Deterministic order: tier asc, distinct keywords desc, occurrences
    desc, header date desc, task_id asc, archive path asc."""

    tier_delta = _TIER_RANK[left.match_tier] - _TIER_RANK[right.match_tier]
    if tier_delta:
        return tier_delta
    distinct_delta = len(right.matched_keywords) - len(left.matched_keywords)
    if distinct_delta:
        return distinct_delta
    total_delta = right.total_occurrences - left.total_occurrences
    if total_delta:
        return total_delta
    if left.date != right.date:
        return -1 if left.date > right.date else 1
    if left.task_id != right.task_id:
        return -1 if left.task_id < right.task_id else 1
    left_path = str(left.archive_path)
    right_path = str(right.archive_path)
    if left_path != right_path:
        return -1 if left_path < right_path else 1
    return 0


def evaluation_order(candidates: list[PastTaskMatch]) -> list[PastTaskMatch]:
    return sorted(candidates, key=cmp_to_key(compare_evaluation_order))


def scan_past_tasks(root: Path, keywords: tuple[str, ...]) -> PastSearchScan:
    """Scan direct ``past/*.md`` children for already-normalized keywords.

    ``scanned_count`` counts every direct ``.md`` child considered;
    ``skipped_count`` counts those ineligible (symlink, non-regular,
    unreadable, or strict-v2 header failure).  Eligible files matching no
    keyword are scanned but produce no candidate.
    """

    counts: dict[str, int] = {keyword: 0 for keyword in keywords}
    past_dir = _past_directory(root)
    if past_dir is None:
        return PastSearchScan((), counts, 0, 0)
    try:
        entries = sorted(past_dir.iterdir(), key=lambda path: path.name)
    except OSError as exc:
        raise SearchPastTasksError(_UNAVAILABLE_MESSAGE) from exc
    needles = tuple(keyword.casefold().encode("utf-8").lower() for keyword in keywords)
    scanned = 0
    skipped = 0
    candidates: list[PastTaskMatch] = []
    for entry in entries:
        if entry.suffix != ".md":
            continue
        scanned += 1
        try:
            mode = entry.lstat().st_mode
        except OSError:
            skipped += 1
            continue
        if stat.S_ISLNK(mode) or not stat.S_ISREG(mode):
            skipped += 1
            continue
        try:
            raw = entry.read_bytes()
        except OSError:
            skipped += 1
            continue
        match, eligible = _match(entry, raw, keywords, needles)
        if not eligible:
            skipped += 1
            continue
        if match is None:
            continue
        candidates.append(match)
        for keyword in match.matched_keywords:
            counts[keyword] += 1
    return PastSearchScan(
        tuple(evaluation_order(candidates)), counts, scanned, skipped
    )
