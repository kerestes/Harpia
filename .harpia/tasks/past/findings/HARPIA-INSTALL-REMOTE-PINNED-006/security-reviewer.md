---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-REMOTE-PINNED-006
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: ea504eab45c246e57de37a1de8f8f9c839c668d2fdbb57a9309dae36357ec4f4
findings:
- id: SEC-INSTALL-REMOTE-006-001
  level: Medium
  position: 0
  summary: Release publisher executes a mutable GitHub Action reference
  cause: The privileged release workflow uses actions/checkout@v4 rather than an immutable commit SHA, while the workflow grants contents:write.
  impact: If the referenced action tag is retagged or the upstream action is compromised, arbitrary action code can run in the release job with the GitHub token and publish or alter release assets. The bootstrap's checksum cannot distinguish such a publisher-side compromise because it trusts the resulting GitHub release metadata and manifest.
  potential_solution: 'Pin actions/checkout to a reviewed full commit SHA and update it deliberately. Scope the write token to the smallest release step or a protected release environment, set persist-credentials: false unless checkout credentials are required, and enforce protected/immutable v* tags and release approval outside the workflow where repository policy permits.'
  references:
  - .github/workflows/release.yml:8-15
  - .github/workflows/release.yml:29-41
  - remote-install.sh:4-6
  - .harpia/tasks/current.md:163-168
  system_one_review:
    status: human_review_required
    disposition: human_review_required
    triage: []
    alerts: []
    diagnostics:
    - review_context_unavailable
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-REMOTE-PINNED-006
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: ea504eab45c246e57de37a1de8f8f9c839c668d2fdbb57a9309dae36357ec4f4

## Finding Medium — SEC-INSTALL-REMOTE-006-001

- Level: Medium
- Position: 0
- Summary: Release publisher executes a mutable GitHub Action reference
- Cause: The privileged release workflow uses actions/checkout@v4 rather than an immutable commit SHA, while the workflow grants contents:write.
- Impact: If the referenced action tag is retagged or the upstream action is compromised, arbitrary action code can run in the release job with the GitHub token and publish or alter release assets. The bootstrap's checksum cannot distinguish such a publisher-side compromise because it trusts the resulting GitHub release metadata and manifest.
- Evidence: The release job declares workflow-wide contents:write and invokes actions/checkout@v4 by mutable tag. This job then builds and publishes the artifact and SHA256SUMS using the GitHub token. No immutable action digest or release-environment approval is present in the changed workflow.
- References:
  - .github/workflows/release.yml:8-15
  - .github/workflows/release.yml:29-41
  - remote-install.sh:4-6
  - .harpia/tasks/current.md:163-168
- Violated criterion: Task security scope: release workflow permissions and supply-chain assumptions; this weakens the release publication trust boundary underpinning acceptance criteria 1 and 106.
- Detail: The bootstrap correctly binds the artifact and checksum to one latest-release response, but that only protects against transport corruption and does not independently authenticate the publisher. The release workflow is therefore the upstream trust anchor. Its only action dependency is referenced as actions/checkout@v4, so the exact code executed is mutable at run time. Because the same job has contents:write and creates the release from the checked-out tag, a compromised or retagged action can modify the release or obtain the publishing token. This is a supply-chain control gap in the new privileged release path, not a claim that actions/checkout is currently compromised.
- Potential solution: Pin actions/checkout to a reviewed full commit SHA and update it deliberately. Scope the write token to the smallest release step or a protected release environment, set persist-credentials: false unless checkout credentials are required, and enforce protected/immutable v* tags and release approval outside the workflow where repository policy permits.

### System One evidence

- Status: human_review_required
- Disposition: human_review_required
- Triage: none
- Alerts:
  - none
- Diagnostics: review_context_unavailable
- Model: jev-1.14.0
- Latency ms: 179.9616739990597
- Token usage: input: 1776; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.83; margin=0.69; probabilities: aligned=0.83, inconsistent=0.01, insufficient=0.14, unclear=0.02
  - scope_relation: choice=within; dominant_probability=0.86; margin=0.73; probabilities: conflict=0.01, outside=0.13, unclear=0.0, within=0.86
  - reachability: choice=reachable; dominant_probability=0.67; margin=0.41; probabilities: evidence_missing=0.26, reachable=0.67, unclear=0.04, unreachable=0.03
  - solution_proportionality: choice=scope_expansion; dominant_probability=0.52; margin=0.08; probabilities: defensive_only=0.02, overengineering=0.02, proportionate=0.44, scope_expansion=0.52, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.72; margin=0.56; probabilities: aligned=0.72, mismatch=0.16, missing=0.11, unclear=0.01
