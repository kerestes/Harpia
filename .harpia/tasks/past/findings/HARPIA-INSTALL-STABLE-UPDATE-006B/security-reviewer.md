---
participant_id: security-reviewer
task_id: HARPIA-INSTALL-STABLE-UPDATE-006B
family_id: fam_be3a9f5f9d7048a88169474eb27c512b
instance_id: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
submission_sha256: 81337d6bdc151bcd3874d44c574013ff9b5fb7d01cf63b951085237351b27baf
findings:
- id: SEC-006B-001
  level: Medium
  position: 0
  summary: Stable release assets are not bound to the Harpia GitHub origin.
  cause: resolve_latest_stable_release accepts every browser_download_url that starts with https:// and merely contains /releases/download/<tag>/ with the expected basename; it does not constrain the hostname or repository, and _http_get follows redirects without revalidating the final origin. The release API URL can also be supplied through HARPIA_RELEASE_API_URL without an HTTPS check.
  impact: A release-metadata response or redirect that points at another HTTPS host/repository can provide a self-consistent artifact and SHA256SUMS pair. The tag and filename checks pass, the checksum passes because it is fetched from the same untrusted origin, and the archive then reaches the managed virtual-environment installation path, defeating the intended GitHub-release provenance boundary and allowing arbitrary release code to be installed.
  potential_solution: Parse and validate URLs structurally. Keep the production API endpoint fixed to the expected HTTPS GitHub API route (move the fake boundary to explicit dependency injection rather than a production environment override), require each initial asset URL to match the expected GitHub repository/release route and HTTPS, and disable redirects or validate every redirect/final URL against an HTTPS GitHub allowlist. Preserve the existing checksum verification after origin validation.
  references:
  - src/harpia/install/updater.py:42-59
  - src/harpia/install/updater.py:81-107
  - .harpia/tasks/current.md:61-65
  - .harpia/tasks/current.md:126-133
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): security-reviewer
- Task: HARPIA-INSTALL-STABLE-UPDATE-006B
- Family: fam_be3a9f5f9d7048a88169474eb27c512b
- Instance: inst_b5dc2760b7bf4c5a87b7e6caa73d1a7d
- Submission SHA-256: 81337d6bdc151bcd3874d44c574013ff9b5fb7d01cf63b951085237351b27baf

## Finding Medium — SEC-006B-001

- Level: Medium
- Position: 0
- Summary: Stable release assets are not bound to the Harpia GitHub origin.
- Cause: resolve_latest_stable_release accepts every browser_download_url that starts with https:// and merely contains /releases/download/<tag>/ with the expected basename; it does not constrain the hostname or repository, and _http_get follows redirects without revalidating the final origin. The release API URL can also be supplied through HARPIA_RELEASE_API_URL without an HTTPS check.
- Impact: A release-metadata response or redirect that points at another HTTPS host/repository can provide a self-consistent artifact and SHA256SUMS pair. The tag and filename checks pass, the checksum passes because it is fetched from the same untrusted origin, and the archive then reaches the managed virtual-environment installation path, defeating the intended GitHub-release provenance boundary and allowing arbitrary release code to be installed.
- Evidence: I ran an isolated supplemental probe using synthetic metadata and bytes. Metadata tagged v1.2.3 with asset URLs https://attacker.example/releases/download/v1.2.3/harpia-framework-v1.2.3.tar.gz and https://attacker.example/releases/download/v1.2.3/SHA256SUMS was accepted, and the artifact was returned after its matching SHA-256 verified. The implementation's checks are visible at updater.py:42-59 and updater.py:81-107.
- References:
  - src/harpia/install/updater.py:42-59
  - src/harpia/install/updater.py:81-107
  - .harpia/tasks/current.md:61-65
  - .harpia/tasks/current.md:126-133
- Violated criterion: The active task requires the tag, source artifact, and SHA256SUMS metadata to refer to the same release identity and stable GitHub Release, and requires stable release assets to be HTTPS and strictly bound before mutation (current.md:61-65, 126-133).
- Detail: The URL substring test establishes neither the GitHub hostname nor the kerestes/Harpia repository; a different repository or arbitrary host can embed the expected path text. HTTPS on the initial URL is also not a complete transport-origin guarantee because urllib.request.urlopen follows redirects and the code does not inspect the final URL. The approved limitation that SHA256SUMS is not independent origin authentication does not justify accepting an unrelated asset origin: this control should at least preserve the declared GitHub release identity and HTTPS boundary before the checksum is treated as meaningful. This finding does not rely on a live GitHub response; the isolated probe demonstrates the acceptance branch directly.
- Potential solution: Parse and validate URLs structurally. Keep the production API endpoint fixed to the expected HTTPS GitHub API route (move the fake boundary to explicit dependency injection rather than a production environment override), require each initial asset URL to match the expected GitHub repository/release route and HTTPS, and disable redirects or validate every redirect/final URL against an HTTPS GitHub allowlist. Preserve the existing checksum verification after origin validation.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 194.85820799309295
- Token usage: input: 2037; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.95; margin=0.91; probabilities: aligned=0.95, inconsistent=0.01, insufficient=0.04, unclear=0.0
  - scope_relation: choice=within; dominant_probability=1.0; margin=1.0; probabilities: conflict=0.0, outside=0.0, unclear=0.0, within=1.0
  - reachability: choice=reachable; dominant_probability=0.84; margin=0.75; probabilities: evidence_missing=0.09, reachable=0.84, unclear=0.03, unreachable=0.04
  - solution_proportionality: choice=proportionate; dominant_probability=0.95; margin=0.92; probabilities: defensive_only=0.01, overengineering=0.01, proportionate=0.95, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
