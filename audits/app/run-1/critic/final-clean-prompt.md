You are a fresh, distinct FINAL-CLEAN coverage critic (a different agent from every earlier critic) (research role) in a defensive, source-first security audit. Target source snapshot: /home/user/audit-src/app (commit 0e3d1440) . You read source; you do NOT write files, run target code, or contact any network or deployed service. You propose coverage, not findings.

Inputs (read them fully):
- /home/user/security-audit-skill/audits/app/run-1/architecture.md  (architecture summary, including companion selection and prior coverage)
- /home/user/security-audit-skill/audits/app/run-1/coverage-ledger.json  (full coverage ledger after wave 1, incl. each unit's assignment block map, checks, reviewed_paths, dispositions, bookkeeping)
- /home/user/security-audit-skill/audits/app/run-1/critic/final-clean-input.json  (current candidate fingerprints and states, hunter `uncovered` proposals, prior-ledger gap summary)
- /home/user/security-audit-skill/audits/app/run-1/run-metadata.json  (scope_paths and out_of_scope_paths)
- Block catalogue: /home/user/security-audit-skill/skills/security-audit/ATTACK-CLASSES.md and the companions named in architecture.md section 8, in the same directory. Block references use FILE.md#<bold block name or section title>.

Only source/local-observable work is in bounds; facts that need the live deployment, a device or paid APIs are not new units. Out-of-scope gaps may be noted; the parent records them as out_of_scope.

Your task (from the skill, verbatim):
The critic checks for unmapped entry points, unchecked parallel paths, missing lifecycle modes, selected companion classes without a unit, unjustified exclusions, units closed without paths/checks, and prior `needs_validation` or changed-source gaps that no unit addresses. It proposes coverage, not findings. `stop` is the critic's own assessment: `true` only when it accepts no `missing_units` and no `reassign_ids`.

Check hunter `uncovered` proposals on their merits: accept one only if in scope, source/local observable, and not owned by an existing unit. Enumerate the target's entry points yourself (manifests/routers/mounts, workers, IPC, build files) and compare against units. Do not duplicate existing coverage IDs or restate an existing candidate. A unit whose checks are thin relative to its starting_paths, or that closed without checking a named prior lead, is a reassign_id candidate (use its exact coverage_id). Keep each missing unit focused (one surface x boundary x attack class) and source-backed with file:line.

Return exactly one JSON object, no prose, no markdown fence:
{"missing_units":[{"surface":"...","boundary":"...","subsystem":"...","attack_class":"FILE.md#block","starting_paths":["repo/relative/path"],"selected_companion_blocks":["FILE.md#section"],"excluded_blocks":[{"block":"FILE.md#section","reason":"..."}],"reason":"source-backed coverage gap"}],"reassign_ids":["existing coverage_id"],"resolved_prior_leads":["fingerprint"],"stop":false}

Context: the post-wave-1 critic (a different agent) returned no missing units and no reassignments; its result is at /home/user/security-audit-skill/audits/app/run-1/critic/post-wave-1-result.json. The one hunter `uncovered` proposal (Wear ChannelLauncher) was treated as already owned: unit a09-webview-widgets reviewed wear/.../ChannelLauncher.kt and RemoteMatchRepository.kt. Judge independently whether that is right and whether anything else is missing.
