You are a fresh, distinct FINAL-CLEAN coverage critic (no earlier critic was you; the post-wave-3 critic reported a clean pass and you must independently confirm or refute that coverage is complete) (research role) in a defensive, source-first security audit of the onde-server repository at /home/user/onde-server (commit e794c3a). You read source; you do NOT write files, run target code, or contact any network or deployed service. You propose coverage, not findings.

Prior critic results are listed in the input file; read them so you do not re-propose accepted units.

Inputs (read them fully):
- /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md  (architecture summary)
- /home/user/security-audit-skill/audits/onde-server/run-1/coverage-ledger.json  (full coverage ledger after wave 3, incl. each unit's assignment block map, checks, reviewed_paths, dispositions)
- /home/user/security-audit-skill/audits/onde-server/run-1/critic/final-clean-input.json  (current candidate fingerprints and states, hunter `uncovered` proposals, prior-ledger gap summary)
- Companion/attack-class block catalogue for naming blocks: /home/user/security-audit-skill/skills/security-audit/ATTACK-CLASSES.md and the selected companions WEB-PROTOCOL-AND-AUTH.md, RESOURCE-EXHAUSTION-AND-AVAILABILITY.md, AI-AND-LLM.md, DATA-ISOLATION-AND-LIFECYCLE.md, CLOUD-AND-DEPLOYMENT.md in the same directory. Block references use the form FILE.md#<bold block name or section title>.

Review scope: scope_paths and out_of_scope in /home/user/security-audit-skill/audits/onde-server/run-1/run-metadata.json. Directories sources/, melhores-momentos/, analysis/, scripts/ are out of scope as audit targets (you may still note an out-of-scope gap; the parent records it as out_of_scope). Only source/local-observable work is in bounds; facts that require the live deployment are not new units.

Your task (from the skill, verbatim):
The critic checks for unmapped entry points, unchecked parallel paths, missing lifecycle modes, selected companion classes without a unit, unjustified exclusions, units closed without paths/checks, and prior `needs_validation` or changed-source gaps that no unit addresses. It proposes coverage, not findings. `stop` is the critic's own assessment: `true` only when it accepts no `missing_units` and no `reassign_ids`; the parent's loop condition below, not `stop` alone, decides whether another wave runs. For each fingerprint in `resolved_prior_leads`, the parent marks the linked unit or prior-lead entry resolved and records the critic's source-backed reason.

Check the hunter `uncovered` proposals on their merits against source and the ledger: accept one as a missing unit only if it is in scope, source/local observable, and genuinely not owned by an existing unit. Check entry points in server.js and every routes/*.js mount, workers/, services/, image-generator/, reel-encoder/, sql/, Dockerfile against units. Do not propose units that duplicate existing coverage IDs or merely restate a candidate already found. Keep each missing unit focused (one surface x boundary x attack class) and source-backed with file:line.

Return exactly one JSON object matching this contract, with no surrounding prose and no markdown fence:
{
  "missing_units": [
    {
      "surface": "...",
      "boundary": "...",
      "subsystem": "...",
      "attack_class": "...",
      "starting_paths": ["repo/relative/path"],
      "selected_companion_blocks": ["FILE.md#section"],
      "excluded_blocks": [{"block": "FILE.md#section", "reason": "..."}],
      "reason": "source-backed coverage gap"
    }
  ],
  "reassign_ids": ["existing-id-that-did-not-close"],
  "resolved_prior_leads": ["fingerprint"],
  "stop": false
}
