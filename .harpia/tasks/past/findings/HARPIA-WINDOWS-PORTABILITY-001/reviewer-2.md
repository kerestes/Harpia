---
participant_id: reviewer-2
task_id: HARPIA-WINDOWS-PORTABILITY-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_13811393e0c642e9a1f1fd8b7a3120b3
submission_sha256: af4380509b56d223f95db6c34c956c48d130af0ce307f22a4f41916c643f863f
findings:
- id: REV2-001
  level: Medium
  position: 0
  summary: Identified permissions/policy boundary has source references and handoff but no relevant test references, while directly relevant tests exist in the repository.
  cause: The permissions sub-boundary (temporary workspace bounds and POSIX system-root policy) is folded into the paths row of the Card 001 baseline table. That row's inspected-test column cites only path-selection tests from tests/test_install_paths.py, and no permission-policy test is cited anywhere in the deliverable, although tests/test_agent_permissions.py exercises exactly the cited policy code.
  impact: Acceptance criterion 1 requires source and relevant test references for each identified security boundary; that element is unmet for the permissions/policy boundary. The actionable handoff to cards 002 and 006 omits pointers to existing observed policy-test evidence, so downstream cards may treat workspace and system-root policy behavior as untested or must rediscover its test evidence from scratch.
  potential_solution: In the permissions handoff row (windows_portability.md line 109) or the Permissions evidence row (line 71), cite the existing permission-policy tests as inspected test evidence with their limits, for example tests/test_agent_permissions.py::test_feasibility_tester_can_use_only_bounded_workspace_and_future_tasks for the temporary-workspace policy at permissions/models.py:126 and tests/test_agent_permissions.py::test_harness_unsupported_path_enforcement_is_degraded_and_not_claimed for the semantic-not-ACL enforcement claim, stating as elsewhere that these are examples and not comprehensive coverage. No code change is required.
  references:
  - .harpia/context/windows_portability.md:71
  - .harpia/context/windows_portability.md:109
  - tests/test_agent_permissions.py:345
  - tests/test_agent_permissions.py:159
  - tests/test_agent_permissions.py:176
  - src/harpia/permissions/models.py:126
  - src/harpia/permissions/resolver.py:902
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - finding_budget_exceeded
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-WINDOWS-PORTABILITY-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_13811393e0c642e9a1f1fd8b7a3120b3
- Submission SHA-256: af4380509b56d223f95db6c34c956c48d130af0ce307f22a4f41916c643f863f

## Finding Medium — REV2-001

- Level: Medium
- Position: 0
- Summary: Identified permissions/policy boundary has source references and handoff but no relevant test references, while directly relevant tests exist in the repository.
- Cause: The permissions sub-boundary (temporary workspace bounds and POSIX system-root policy) is folded into the paths row of the Card 001 baseline table. That row's inspected-test column cites only path-selection tests from tests/test_install_paths.py, and no permission-policy test is cited anywhere in the deliverable, although tests/test_agent_permissions.py exercises exactly the cited policy code.
- Impact: Acceptance criterion 1 requires source and relevant test references for each identified security boundary; that element is unmet for the permissions/policy boundary. The actionable handoff to cards 002 and 006 omits pointers to existing observed policy-test evidence, so downstream cards may treat workspace and system-root policy behavior as untested or must rediscover its test evidence from scratch.
- Evidence: windows_portability.md line 71 identifies a distinct Permissions area citing permissions/models.py:126 and permissions/resolver.py:902 with no test references; line 109 hands off system-root policy to card 006 while citing only test_managed_paths_use_platformdirs_canonical_location and test_managed_path_fallback_defaults_to_user_config and conceding they prove no policy enforcement by an external harness. By contrast tests/test_agent_permissions.py:345 test_feasibility_tester_can_use_only_bounded_workspace_and_future_tasks exercises the /tmp workspace validator at permissions/models.py:126, and tests/test_agent_permissions.py:159 and :176 cover the semantic-not-ACL harness enforcement claim made at line 71; none of these appear in the inventory's test reference list.
- References:
  - .harpia/context/windows_portability.md:71
  - .harpia/context/windows_portability.md:109
  - tests/test_agent_permissions.py:345
  - tests/test_agent_permissions.py:159
  - tests/test_agent_permissions.py:176
  - src/harpia/permissions/models.py:126
  - src/harpia/permissions/resolver.py:902
- Violated criterion: Acceptance criterion 1: each identified lifecycle, filesystem, security, harness and runtime boundary has source and relevant test references, consumers, current guarantees and limitations, proposed platform boundary, and unresolved decisions or explicit none identified.
- Detail: I mapped every area of the deliverable's Evidence inventory to a Card 001 baseline row and checked each row's required elements. Startup maps to the runtime row citing tests/test_install_terminal_progress.py; secure files to the writer and safe-read rows citing tests/test_project_writer.py and tests/test_project_config.py; secrets and logs to rows citing tests/test_secret_store.py and tests/test_logging.py; processes and Git to the row citing tests/test_worktree_engine.py and tests/test_install_onboarding.py; lifecycle and release to rows citing tests/test_install_simplified.py, tests/test_install_update_stable.py, tests/test_uninstaller.py and tests/test_remote_installation.py; harnesses to the row citing tests/test_harness_adapters.py and tests/test_harness_reconcile.py; resources to the row citing tests/test_installed_artifact_provenance.py; terminal to the row citing tests/test_cli_presentation.py. Only the Permissions area, identified at line 71 as its own boundary with its own source citations and an unresolved handoff at line 109 (system-root policy, temporary workspace, path aliases), has no relevant test reference anywhere in the document. The two tests cited in that row cover platformdirs-based path selection and the Linux-shaped fallback only; the row itself states they prove no policy enforcement, which is exactly the permission-policy evidence element. Repository inspection shows the missing evidence exists: tests/test_agent_permissions.py contains test_feasibility_tester_can_use_only_bounded_workspace_and_future_tasks at line 345 exercising the bounded-descendants-of-/tmp validator of permissions/models.py:126, and tests at lines 159 and 176 covering the claim that harness permissions are semantic and not proven OS ACLs. The deliverable's own convention (line 88) is that test references identify examples and their observed assertions; for the permissions boundary not even one example is identified. This is a citation-completeness gap in an evidence inventory, not a behavioral defect: no factual claim in the row is wrong and the row does disclose its test limits, which is why the level is Medium rather than High.
- Potential solution: In the permissions handoff row (windows_portability.md line 109) or the Permissions evidence row (line 71), cite the existing permission-policy tests as inspected test evidence with their limits, for example tests/test_agent_permissions.py::test_feasibility_tester_can_use_only_bounded_workspace_and_future_tasks for the temporary-workspace policy at permissions/models.py:126 and tests/test_agent_permissions.py::test_harness_unsupported_path_enforcement_is_degraded_and_not_claimed for the semantic-not-ACL enforcement claim, stating as elsewhere that these are examples and not comprehensive coverage. No code change is required.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: finding_budget_exceeded
- Model: none
- Latency ms: none
- Token usage: none
- Timings: none
- Dimensions:
  - none
