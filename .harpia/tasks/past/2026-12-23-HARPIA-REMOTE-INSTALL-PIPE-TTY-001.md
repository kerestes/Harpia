---
signature_version: 2
task_id: HARPIA-REMOTE-INSTALL-PIPE-TTY-001
kind: standard
status: promoted
date: '2026-12-23'
module: remote-install
objective: Allow the documented piped remote installer to obtain explicit authorization
  from an available controlling terminal.
scope_summary: Fix remote bootstrap terminal input and add regression tests for piped
  interactive and noninteractive execution, preserving verification and failure safety.
keywords:
- authorization
- bootstrap
- installer
- pipe
- terminal
origin_task: null
replacement_task: null
accepted_findings: []
result_summary: Corrected remote bootstrap interactive terminal input and isolated
  two no-terminal tests; operator accepted low interruption-test gap and authorized
  same-task correction with no corrective reviewer passes. Published v0.1.2 remains
  unchanged.
verification_summary: 'Architect post-correction full suite: uv run pytest -q, 2254
  passed, 2 FastMCP deprecation warnings, exit 0. Final context handoff reviewed and
  git diff --check passed. Actual suite under controlling terminal and live release
  remain unverified; informational RED provenance gap disclosed.'
source_path: null
---

## Objective and approved scope

Correct the remote bootstrap so the documented `curl ... | bash` interactive
flow can receive explicit authorization from an accessible controlling terminal.
Preserve safe refusal in its absence and existing release verification,
cleanup, and signal behavior.

## Permitted implementation files

- `remote-install.sh`
- `tests/test_remote_installation.py`

The architect owns this task record; the final context reviewer may update only
`.harpia/context/**` during the final handoff.

## Non-goals

- No release publication, tag creation, pushes, or claims that the existing
  immutable v0.1.2 bootstrap is corrected.
- No automatic authorization, noninteractive installation feature, installer
  redesign, or unrelated release changes. The README's fixed tag must be
  updated when a corrected release is published, outside this task.

## Acceptance criteria

1. With the script supplied through a pipe and an accessible controlling
   terminal, the real installer can display its authorization prompt and receive
   a user response from that terminal; acceptance and refusal remain explicit.
2. With no accessible controlling terminal, the installer receives EOF and
   fails safely without implicitly authorizing configuration writes.
3. Direct terminal execution continues to work; inaccessible terminal handling
   is clear and safe. Release validation, cleanup and interruption behavior
   remain intact.
4. Regression tests exercise a real controlling PTY with piped script input and
   the real installer prompt, along with no-terminal, refusal and direct-input
   cases. Test isolation must prevent real home-directory changes and network.

## Risks

Controlling-terminal ownership and background process groups can affect reads,
signals, and tests; a PTY attached only to stdout is not by itself a controlling
terminal. Avoid changing authorization semantics or treating EOF as approval.

## Implementation and review

- Implementer: `backend-developer`. The initially named `python-implementer`
  cannot edit the root-level `remote-install.sh` under its exposed harness
  profile and is not in the canonical registry; the available registered
  `backend-developer` is assigned before delegation instead.
- General reviewers: `reviewer`, `reviewer-2`; models resolved at launch.
- Optional gates: selected by `select_gates` from available registered roles.
- Final handoff: `context-reviewer` after operator disposition.
- Implementer perimeter: `uv run pytest -q tests/test_remote_installation.py`.
- Architect complete-suite hard gate: `uv run pytest -q`, exactly once after
  implementation evidence, unless later changes invalidate the result.
- Release publication and public-URL validation are not authorized here.

## Gate selection

`select_gates` returned `pending`, with no answers or suggested gates, for
instance `inst_60c124ebfa2345d1a9b3e7ba931c5da4`. Automatic launch is paused
until the operator supplies a manual gate selection. No implementer or review
was launched.

The operator manually selected `http-api-reviewer`, `qa-regression-reviewer`,
and `cli-reviewer` after the pending result. These are the only optional gates
authorized for this task; the selector did not suggest or approve them.

## Implementation evidence

The backend-developer reported RED then GREEN for the piped real-installer
case and two successful runs of `uv run pytest -q
tests/test_remote_installation.py` (24 passed each); exact RED parameter
identifier as reported differs from the current parameterized test identifiers.
The architect inspected the changes in the two permitted files. Live GitHub,
clean-machine operation and every signal/terminal-access failure mode remain
unverified. No release, tag, or commit was made.

## Architect verification

The first full-suite attempt, `/usr/bin/time -p uv run pytest -q`, was
terminated by the harness after 1 second (exit 143, SIGTERM), before producing
results, because the architect supplied an insufficient background timeout.
This is not a completed suite or a passing result. A replacement run of the
same command is authorized to obtain the required complete-suite evidence.

Replacement full-suite run: `/usr/bin/time -p uv run pytest -q`, exit 0,
2254 passed, 2 FastMCP deprecation warnings, pytest duration 893.02 seconds
(real 894.03 seconds). Application and test files are frozen pending reviews;
any subsequent change invalidates this evidence.

## Review launch

Live `resolve_reviewer_models` returned `none` semantics: both reviewer slots
have source `none` and requested model `none`; both native files are reported
drifted (materialized `openai/gpt-5.6-luna` and `mimo/mimo-v2.6-pro`,
respectively). Both reviewers are launched with the harness default, model
attestation unavailable. No cross-family diversity is claimed. Optional gates
were not assigned explicit models.

`http-api-reviewer` reported the gate not applicable to this terminal-input
diff, with no applicable findings and no participant batch/receipt (empty
batches are rejected); it ran `git diff --check`, not the test suite.
`cli-reviewer` reported no confirmed findings and no participant batch/receipt
(empty batches rejected). It ran `git diff --check` and did not rerun tests;
it notes the published v0.1.2 bootstrap is unchanged and live-release,
clean-machine, and all signal/terminal-access cases are not verified.
`reviewer` reported no confirmed deviations and no participant batch/receipt
because empty batches are rejected. `qa-regression-reviewer` submitted one
finding with outcome `created` and status `human_review_required`; details
will be consolidated after independent reviews complete.

`reviewer-2` submitted two findings with outcome `created` and status
`human_review_required`. `resume_findings` returned only reviewer-2 and QA;
other participants reported no findings and no participant receipts.
Consolidated order: High R2-PIPE-TTY-001 (no-terminal tests inherit TTY and
may fail/hang), Low QA-TTY-SIGNAL-001 (controlling-PTY interruption test gap),
Informational R2-PIPE-TTY-002 (RED identifier provenance gap). All await
operator disposition. The reviewer probe for the High finding was synthetic;
actual pytest under a controlling terminal was not run.

Advisory `harpia_review_findings`: the initial call returned
`human_review_required` / `finding_malformed` for all three because content
was not supplied under the advisory schema's `content` field; no assessment
resulted. A corrected retry returned `human_review_required` for every
finding, with `decider_unavailable`, no alerts or triage tags. These results
are advisory only and do not alter severities or determine disposition.

## Operator disposition

The operator requested a correction of High `R2-PIPE-TTY-001` by the
architect personally, explicitly accepted Low `QA-TTY-SIGNAL-001` as an
unresolved residual, and authorized subsequent promotion. Informational
`R2-PIPE-TTY-002` remains disclosed; no explicit acceptance was declared.
The replacement corrective task is
`HARPIA-REMOTE-INSTALL-PIPE-TTY-001-CORR-001`. Final context handoff and
deprecated receipt are required before the replacement task is created.

## Operator continuation override

The operator superseded the corrective-cycle instruction: continue this same
task via append, do not archive or open a replacement task, and have the
architect personally correct High `R2-PIPE-TTY-001`. Skip implementer and
all further reviewer/gate launches, including corrective independent review.
Run only the complete suite after the change; the operator requested the
context reviewer only immediately before promotion. The earlier pre-correction
context-reviewer handoff was cancelled and produced no report. The initial
focused TDD loop for this correction and separate focused reruns are skipped
under this override. Low `QA-TTY-SIGNAL-001` remains accepted and unresolved;
Informational `R2-PIPE-TTY-002` remains disclosed.

Architect correction: the two no-terminal helper invocations now start a new
session, and the fixture that reads input has a five-second bounded wait.
Other helper callers, including the direct-terminal case, are unchanged.
Only the full suite will be run as explicitly directed; a separate run of the
real tests from a controlling terminal is not authorized by that instruction,
so that environment-specific verification remains a limitation. The prior
2254-pass full-suite result is invalidated by this test change.

Post-correction architect full-suite hard gate: `/usr/bin/time -p uv run pytest
-q`, exit 0, 2254 passed, 2 FastMCP deprecation warnings, pytest duration
873.77 seconds (real 875.30 seconds). No focused rerun, independent corrective
review, or controlling-terminal execution of the real suite was performed
under the operator override. The correction addresses the identified cause;
the environment-specific result remains unverified. Files are frozen.

## Final context handoff

The context reviewer updated `.harpia/context/current_state.md` and
`.harpia/context/decisions.md` based on the working tree and recorded evidence.
The architect reviewed both diffs and ran `git diff --check` successfully.
The context accurately distinguishes the working-tree fix from the unchanged
published v0.1.2 bootstrap, records the accepted Low risk and the unverified
controlling-terminal test execution, and claims no promotion or release.
