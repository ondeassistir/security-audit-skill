#!/usr/bin/env python3
"""Parent-owned: build Phase 5 record-verifier prompts (one fresh `research` verifier per final confirmed /
needs_validation record in findings.json).
Usage: gen_phase5.py [fingerprint ...]   (default: every confirmed/needs_validation record not yet planned)
Writes prompts/<vid>.md, creates agents/<vid>/{scratch,artifacts}, records vid->fingerprint in verifiers/phase5-plan.json.
A record verifier receives only: the structured final record, the verbatim Phase 5 checklist, linked unit checks and
artifact paths, architecture facts, the relevant validation rules, the execution boundary, and the schema branches."""
import json, os, re, sys

SKILL = "/home/user/security-audit-skill/skills/security-audit"
RUN = "/home/user/security-audit-skill/audits/app/run-1"
sys.path.insert(0, f"{RUN}/tools")
from gen_prompts import SANDBOX_NOTE, section, read  # noqa: E402

V = read(f"{SKILL}/VALIDATION-AND-REPORTING.md")
P5 = V[V.index("### Phase 5: Verify the final records with fresh eyes"):V.index("### Phase 6:")].rstrip()
schema = json.loads(read(f"{SKILL}/report-schema.json"))
BR = {b["properties"]["verdict"]["const"]: b for b in schema["items"]["oneOf"]}
ARCH = read(f"{RUN}/architecture.md")
HUNT = read(f"{SKILL}/HUNTING.md")
CORE_RULES = re.search(r"#### Core validation rules.*?```text\n(.*?)\n```", HUNT, re.S).group(1)
ledger = json.load(open(f"{RUN}/coverage-ledger.json"))
findings = {r["fingerprint"]: r for r in json.load(open(f"{RUN}/findings.json"))}

PENDING = "--pending" in sys.argv
if PENDING:
    sys.argv.remove("--pending")
    for f in os.listdir(f"{RUN}/verifiers/pending"):
        pend = json.load(open(f"{RUN}/verifiers/pending/{f}"))
        findings[pend["record"]["fingerprint"]] = dict(pend["record"], _pending=pend)
plan_path = f"{RUN}/verifiers/phase5-plan.json"
plan = json.load(open(plan_path)) if os.path.exists(plan_path) else {}
want = sys.argv[1:] or [fp for fp in sorted(findings)
                        if findings[fp]["verdict"] in ("confirmed", "needs_validation") and fp not in plan.values()]

def slug(fp):
    return re.sub(r"[^a-z0-9]+", "-", fp.lower()).strip("-")[:40].rstrip("-")

n = len(plan)
for fp in want:
    rec = dict(findings[fp])
    pend = rec.pop("_pending", None)
    n += 1
    vid = f"v5-{n:02d}-{slug(fp)}"[:64].rstrip("-")
    units = [u for u in ledger if fp in (u.get("result_fingerprints") or [])]
    linked = [{"coverage_id": u["coverage_id"], "surface": u["surface"], "boundary": u["boundary"],
               "attack_class": u["attack_class"], "checks": u["local_checks"]} for u in units]
    comp_files = sorted({b.split("#")[0] for u in units for b in u["selected_companion_blocks"]})
    comp = "\n\n".join(f"### {f}\n\n" + section(read(f"{SKILL}/{f}"), "Validation rules") for f in comp_files)
    parts = [
        "You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the "
        "ondeassistir/app Android repository at /home/user/audit-src/app (commit 0e3d1440; source-only, no Android SDK or Gradle, nothing executes). You did not hunt this candidate, did not "
        "perform its Phase 3 validation, and did not write this record. Check the structured record below against the "
        "current source with fresh eyes; do not rely on any hunter write-up.",
        "# Phase 5 contract (verbatim from VALIDATION-AND-REPORTING.md)\n\n" + P5,
        (("# This is a proposed MATERIAL replacement\n\nAn earlier Phase 5 verifier (" + pend["from"] + ") proposed the record below "
          "as a material replacement. Reason given: " + pend["reason"] + "\n\nFlagged material changes: " + "; ".join(pend["material"])
          + "\n\nYou are the new independent verifier the contract requires: recheck the current source and independently "
          "reproduce any decisive local result it cites (write your own harness in your scratch; you may read the proposer's "
          "harness and artifact but must not rely on them). Return verified only if the replacement is correct as written.")
         if pend else "Prior state: this is the final Phase 4 record."),
        f"# Final record under review (verdict: {rec['verdict']})\n\n```json\n"
        + json.dumps(rec, indent=2, ensure_ascii=False) + "\n```",
        "# Linked coverage-unit checks and artifact paths\n\nArtifact paths are relative to " + RUN
        + " and were promoted by trusted parent code; you may read them and the harness sources in the named agents' "
        "scratch directories, but you must not write there.\n\n```json\n"
        + json.dumps(linked, indent=2, ensure_ascii=False) + "\n```",
        "# Architecture facts (architecture.md)\n\n" + ARCH,
        "# Relevant validation rules\n\n## Core validation rules\n\n```text\n" + CORE_RULES + "\n```\n\n" + comp,
        f"# Your agent identity and execution boundary\n\n- verifier_id: `{vid}`\n- scratch (only place you may write): "
        f"{RUN}/agents/{vid}/scratch/\n- artifacts (parent-owned, never write): {RUN}/agents/{vid}/artifacts/\n"
        "- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.\n"
        "- Do not modify target source, other agents' directories or any shared run file. Do not install packages. "
        "Do not use the network. Never contact deployed endpoints or external/shared services.\n\n"
        + SANDBOX_NOTE.replace("<your-agent-id>", vid)
        + "\nIf a replacement record cites a local result you produced, name it as "
          f"agents/{vid}/artifacts/out/check-N.txt (the parent promotes it after you return).",
        "# Schema branches of report-schema.json (verbatim) — a replacement record must match one exactly\n\n"
        + "\n\n".join(f"### `{k}`\n\n```json\n" + json.dumps(BR[k], indent=2) + "\n```" for k in ("confirmed", "needs_validation", "rejected")),
        "Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either "
        f"{{\"decision\":\"verified\",\"fingerprint\":\"{fp}\"}} when every required check passes, or "
        "{\"decision\":\"replace\",\"reason\":\"...\",\"record\":{...}} with a complete corrected record. In the reason, "
        "state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, "
        "demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a "
        "single chain: first entry kind entrypoint, last kind sink, every other entry propagation.",
    ]
    os.makedirs(f"{RUN}/agents/{vid}/scratch", exist_ok=True)
    os.makedirs(f"{RUN}/agents/{vid}/artifacts", exist_ok=True)
    open(f"{RUN}/prompts/{vid}.md", "w").write("\n\n".join(parts) + "\n")
    plan[vid] = fp
    print(vid, rec["verdict"], sum(len(p) for p in parts), "chars")

json.dump(plan, open(plan_path, "w"), indent=2)
