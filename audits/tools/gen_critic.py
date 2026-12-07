#!/usr/bin/env python3
"""Parent-owned: build critic input JSON and prompt for a run.
Usage: gen_critic.py <run-dir> <label> <kind:post-wave|final-clean> <wave-n>"""
import json, sys, glob, os
run, label, kind, wave = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
meta = json.load(open(f"{run}/run-metadata.json"))
cands = []
for f in sorted(glob.glob(f"{run}/candidates/*.json")):
    for c in json.load(open(f)):
        cands.append({"fingerprint": c["fingerprint"], "proposed_verdict": c["proposed_verdict"],
                      "state": "unvalidated_candidate", "hunter": os.path.basename(f)[:-5], "title": c["title"]})
unc = []
for f in sorted(glob.glob(f"{run}/uncovered/*.json")):
    for u in json.load(open(f)):
        u = dict(u); u["proposed_by"] = os.path.basename(f)[:-5]; unc.append(u)
gap = meta.get("prior_ledger_gap_summary") or meta.get("prior_run", {}).get("gap_summary") or \
      "See architecture.md section 7 (Prior coverage)."
os.makedirs(f"{run}/critic", exist_ok=True)
inp = f"{run}/critic/{label}-input.json"
json.dump({"candidates": cands, "hunter_uncovered_proposals": unc, "prior_ledger_gap_summary": gap},
          open(inp, "w"), indent=2, ensure_ascii=False)
t = meta.get("target"); target = t if isinstance(t, str) else (t or {}).get("path", meta.get("target_path", ""))
ref = meta.get("source_ref", {}); target = f"{target} (commit {ref.get('commit','?')})" if isinstance(ref, dict) else target
role = ("a fresh post-wave coverage critic" if kind == "post-wave"
        else "a fresh, distinct FINAL-CLEAN coverage critic (a different agent from every earlier critic)")
SK = "/home/user/security-audit-skill/skills/security-audit"
prompt = f"""You are {role} (research role) in a defensive, source-first security audit. Target source snapshot: {target} . You read source; you do NOT write files, run target code, or contact any network or deployed service. You propose coverage, not findings.

Inputs (read them fully):
- {run}/architecture.md  (architecture summary, including companion selection and prior coverage)
- {run}/coverage-ledger.json  (full coverage ledger after wave {wave}, incl. each unit's assignment block map, checks, reviewed_paths, dispositions, bookkeeping)
- {inp}  (current candidate fingerprints and states, hunter `uncovered` proposals, prior-ledger gap summary)
- {run}/run-metadata.json  (scope_paths and out_of_scope_paths)
- Block catalogue: {SK}/ATTACK-CLASSES.md and the companions named in architecture.md section 8, in the same directory. Block references use FILE.md#<bold block name or section title>.

Only source/local-observable work is in bounds; facts that need the live deployment, a device or paid APIs are not new units. Out-of-scope gaps may be noted; the parent records them as out_of_scope.

Your task (from the skill, verbatim):
The critic checks for unmapped entry points, unchecked parallel paths, missing lifecycle modes, selected companion classes without a unit, unjustified exclusions, units closed without paths/checks, and prior `needs_validation` or changed-source gaps that no unit addresses. It proposes coverage, not findings. `stop` is the critic's own assessment: `true` only when it accepts no `missing_units` and no `reassign_ids`.

Check hunter `uncovered` proposals on their merits: accept one only if in scope, source/local observable, and not owned by an existing unit. Enumerate the target's entry points yourself (manifests/routers/mounts, workers, IPC, build files) and compare against units. Do not duplicate existing coverage IDs or restate an existing candidate. A unit whose checks are thin relative to its starting_paths, or that closed without checking a named prior lead, is a reassign_id candidate (use its exact coverage_id). Keep each missing unit focused (one surface x boundary x attack class) and source-backed with file:line.

Return exactly one JSON object, no prose, no markdown fence:
{{"missing_units":[{{"surface":"...","boundary":"...","subsystem":"...","attack_class":"FILE.md#block","starting_paths":["repo/relative/path"],"selected_companion_blocks":["FILE.md#section"],"excluded_blocks":[{{"block":"FILE.md#section","reason":"..."}}],"reason":"source-backed coverage gap"}}],"reassign_ids":["existing coverage_id"],"resolved_prior_leads":["fingerprint"],"stop":false}}
"""
open(f"{run}/critic/{label}-prompt.md", "w").write(prompt)
print(f"{label}: {len(cands)} candidates, {len(unc)} uncovered -> {run}/critic/{label}-prompt.md")
