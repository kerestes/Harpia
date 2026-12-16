---
participant_id: reviewer-2
task_id: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
family_id: fam_ea8842589dfb460ab8c4eb1bddba6c3f
instance_id: inst_a763d60a7246407492d2cce234ea14d7
submission_sha256: db3c26fbba10c4d818df713b6c929463be23c37a26ed8e3849d3d2332f563d2e
findings:
- id: CORR001-R2-001
  level: Medium
  position: 0
  summary: load_global_config still follows a symlinked final configuration file
  cause: The corrective no-follow validation is implemented in save_global_config and the models use case's private _read_global, but load_global_config continues to read through Path.read_text without an lstat/O_NOFOLLOW regular-file check.
  impact: A caller using the shared global configuration loader can read configuration from an attacker-controlled symlink target, so the promised rejection of a symlinked final config is not consistent across the global-config read boundary. Installer finalization also reads the linked file before save_global_config later rejects it, rather than rejecting at the read boundary.
  potential_solution: Move the no-follow regular-file check into load_global_config (or a shared descriptor-based read helper used by every global read), while retaining normal ancestor symlink traversal. Ensure installer finalization invokes that guarded read before deriving timeout values, and add focused tests that direct load_global_config and finalization reject a symlinked final file without changing the target.
  references:
  - src/harpia/config/global_config.py:125
  - src/harpia/config/global_config.py:129
  - src/harpia/config/global_config.py:139
  - src/harpia/config/global_config.py:161
  - src/harpia/install/finalization.py:84
  system_one_review:
    status: no_suspicion_detected
    disposition: consistent
    triage: []
    alerts: []
    diagnostics: []
---
# Participant review findings

- Participant (declared): reviewer-2
- Task: HARPIA-CLI-MCP-ADAPTER-EVOLUTION-006-CORR-001
- Family: fam_ea8842589dfb460ab8c4eb1bddba6c3f
- Instance: inst_a763d60a7246407492d2cce234ea14d7
- Submission SHA-256: db3c26fbba10c4d818df713b6c929463be23c37a26ed8e3849d3d2332f563d2e

## Finding Medium — CORR001-R2-001

- Level: Medium
- Position: 0
- Summary: load_global_config still follows a symlinked final configuration file
- Cause: The corrective no-follow validation is implemented in save_global_config and the models use case's private _read_global, but load_global_config continues to read through Path.read_text without an lstat/O_NOFOLLOW regular-file check.
- Impact: A caller using the shared global configuration loader can read configuration from an attacker-controlled symlink target, so the promised rejection of a symlinked final config is not consistent across the global-config read boundary. Installer finalization also reads the linked file before save_global_config later rejects it, rather than rejecting at the read boundary.
- Evidence: src/harpia/config/global_config.py:125-133 reads config_path with Path.read_text, which follows a final symlink; lines 139-141 then validate the followed contents. The new save helper rejects non-regular final targets at lines 161-168, but that does not change load_global_config. src/harpia/install/finalization.py:84-88 calls load_global_config(config_path) before save_global_config.
- References:
  - src/harpia/config/global_config.py:125
  - src/harpia/config/global_config.py:129
  - src/harpia/config/global_config.py:139
  - src/harpia/config/global_config.py:161
  - src/harpia/install/finalization.py:84
- Violated criterion: A regular global config under a symlinked ancestor must remain readable/writable, while a symlinked final config must be rejected with no write-through; the corrective cycle must preserve this final-file safety boundary.
- Detail: The task explicitly distinguishes legitimate symlinked ancestors from a symlinked final configuration file. The new models CLI path does enforce the distinction through _read_global, and save_global_config refuses the final symlink before os.replace. However, load_global_config remains the shared public read owner and still performs Path.read_text on the caller/default path. For a final config symlink, this follows the link and validates the target, returning a successful GlobalConfig rather than rejecting the unsafe final path. The installer finalization path has the same ordering: config_path.exists/read_bytes and load_global_config follow a final link, and only the subsequent save call rejects it. This means the safety contract depends on which caller is used and is not preserved at the shared configuration read boundary. It also leaves a read-through of an arbitrary target even though the operation is supposed to reject that filesystem shape. The architect suite's passing result does not establish this because the recorded focused tests exercise the CLI's private no-follow reader and write rejection, not a direct symlink rejection assertion for load_global_config.
- Potential solution: Move the no-follow regular-file check into load_global_config (or a shared descriptor-based read helper used by every global read), while retaining normal ancestor symlink traversal. Ensure installer finalization invokes that guarded read before deriving timeout values, and add focused tests that direct load_global_config and finalization reject a symlinked final file without changing the target.

### System One evidence

- Status: no_suspicion_detected
- Disposition: consistent
- Triage: none
- Alerts:
  - none
- Diagnostics: none
- Model: jev-1.14.0
- Latency ms: 282.7248719986528
- Token usage: input: 2075; output: 269
- Timings: none
- Dimensions:
  - evidence_relation: choice=aligned; dominant_probability=0.91; margin=0.85; probabilities: aligned=0.91, inconsistent=0.02, insufficient=0.06, unclear=0.01
  - scope_relation: choice=within; dominant_probability=0.98; margin=0.97; probabilities: conflict=0.01, outside=0.01, unclear=0.0, within=0.98
  - reachability: choice=reachable; dominant_probability=0.75; margin=0.55; probabilities: evidence_missing=0.2, reachable=0.75, unclear=0.02, unreachable=0.03
  - solution_proportionality: choice=proportionate; dominant_probability=0.97; margin=0.94; probabilities: defensive_only=0.0, overengineering=0.0, proportionate=0.97, scope_expansion=0.03, unclear=0.0
  - criterion_relation: choice=aligned; dominant_probability=0.99; margin=0.98; probabilities: aligned=0.99, mismatch=0.01, missing=0.0, unclear=0.0
