#!/usr/bin/env python3
"""Parent-owned: build Phase 3 candidate-verifier prompts (one fresh verifier per unique fingerprint).
Usage: gen_verifiers.py [fingerprint ...]   (default: every candidate not yet assigned a verifier)
Writes prompts/<vid>.md, creates agents/<vid>/{scratch,artifacts}, records the mapping in verifiers/phase3-plan.json.
A verifier receives only: the candidate, its linked unit checks + artifact paths, architecture facts,
the relevant companion validation-rule blocks, the promotion procedure block, the execution boundary,
the confirmed/needs_validation/rejected schema branches verbatim, and prior same-fingerprint records (none)."""
import glob, json, os, re, sys

SKILL = "/home/user/security-audit-skill/skills/security-audit"
RUN = "/home/user/security-audit-skill/audits/app/run-1"
sys.path.insert(0, f"{RUN}/tools")
from gen_prompts import SANDBOX_NOTE, section, read  # noqa: E402

V = read(f"{SKILL}/VALIDATION-AND-REPORTING.md")
blocks = re.findall(r"```text\n(.*?)\n```", V[V.index("#### Candidate-verifier prompt"):], re.S)
VPROMPT, PROMO = blocks[0], blocks[1]
schema = json.loads(read(f"{SKILL}/report-schema.json"))
BR = {b["properties"]["verdict"]["const"]: b for b in schema["items"]["oneOf"]}
ARCH = read(f"{RUN}/architecture.md")
HUNT = read(f"{SKILL}/HUNTING.md")
CORE_RULES = re.search(r"#### Core validation rules.*?```text\n(.*?)\n```", HUNT, re.S).group(1)
ledger = json.load(open(f"{RUN}/coverage-ledger.json"))
PRIOR = {}  # first run for this repository

cands = {}
for f in sorted(glob.glob(f"{RUN}/candidates/*.json")):
    for c in json.load(open(f)):
        cands.setdefault(c["fingerprint"], (os.path.basename(f)[:-5], c))

plan_path = f"{RUN}/verifiers/phase3-plan.json"
plan = json.load(open(plan_path)) if os.path.exists(plan_path) else {}
want = sys.argv[1:] or [fp for fp in sorted(cands) if fp not in plan.values()]

def slug(fp):
    s = re.sub(r"[^a-z0-9]+", "-", fp.lower()).strip("-")
    return s[:40].rstrip("-")

n = len(plan)
for fp in want:
    hunter, c = cands[fp]
    n += 1
    vid = f"v3-{n:02d}-{slug(fp)}"[:64].rstrip("-")
    units = [u for u in ledger if fp in (u.get("result_fingerprints") or [])]
    linked = [{"coverage_id": u["coverage_id"], "surface": u["surface"], "boundary": u["boundary"],
               "attack_class": u["attack_class"], "checks": u["local_checks"]} for u in units]
    comp_files = sorted({b.split("#")[0] for u in units for b in u["selected_companion_blocks"]})
    comp = "\n\n".join(f"### {f}\n\n" + section(read(f"{SKILL}/{f}"), "Validation rules") for f in comp_files)
    parts = [
        "You are a fresh, independent candidate verifier (Phase 3) in a defensive, source-first audit of the "
        "ondeassistir/app Android repository at /home/user/audit-src/app (commit 0e3d1440, source-only: no Android SDK or Gradle, nothing to execute). You did not hunt this candidate.",
        "# Candidate-verifier instructions (verbatim)\n\n```text\n" + VPROMPT + "\n```",
        "# Promotion procedure (verbatim)\n\n```text\n" + PROMO + "\n```",
        "# Candidate under review (hunter wording; proposed_verdict is the hunter's proposal)\n\n```json\n"
        + json.dumps(c, indent=2, ensure_ascii=False) + "\n```",
        "# Linked coverage-unit checks and artifact paths\n\nArtifact paths are relative to " + RUN
        + " and were promoted by trusted parent code; you may read them.\n\n```json\n"
        + json.dumps(linked, indent=2, ensure_ascii=False) + "\n```",
        "# Architecture facts (architecture.md)\n\n" + ARCH,
        "# Relevant validation rules\n\n## Core validation rules\n\n```text\n" + CORE_RULES + "\n```\n\n" + comp,
        "# Prior records with the same fingerprint (run 1 at e794c3a; source has since changed, so this is input, not proof)\n\n"
        + (("```json\n" + json.dumps(PRIOR[fp], indent=2, ensure_ascii=False) + "\n```") if fp in PRIOR else "None."),
        f"# Your agent identity and execution boundary\n\n- verifier_id: `{vid}`\n- scratch (only place you may write): "
        f"{RUN}/agents/{vid}/scratch/\n- artifacts (parent-owned, never write): {RUN}/agents/{vid}/artifacts/\n"
        "- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.\n"
        "- Do not modify target source, other agents' directories or any shared run file. Do not install packages. "
        "Do not use the network. Never contact deployed endpoints or external/shared services.\n\n"
        + SANDBOX_NOTE.replace("<your-agent-id>", vid)
        + "\nThere is no local execution for this target: artifact stays null and runtime facts become needs_validation blockers. If your record cites a local result you produced, name it in execution.instructions or observed_result as "
          f"agents/{vid}/artifacts/out/check-N.txt (the parent promotes it after you return).",
        "# Schema branches of report-schema.json (verbatim)\n\n"
        + "\n\n".join(f"### `{k}`\n\n```json\n" + json.dumps(BR[k], indent=2) + "\n```" for k in ("confirmed", "needs_validation", "rejected")),
        "Final answer: exactly one JSON object {\"decision\": ..., \"record\": {...}} with no surrounding prose and no "
        "markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include \"verdict\" equal to the decision and keep the fingerprint "
        f"`{fp}` unless you establish a genuinely different root cause.",
    ]
    os.makedirs(f"{RUN}/agents/{vid}/scratch", exist_ok=True)
    os.makedirs(f"{RUN}/agents/{vid}/artifacts", exist_ok=True)
    os.makedirs(f"{RUN}/prompts", exist_ok=True)
    open(f"{RUN}/prompts/{vid}.md", "w").write("\n\n".join(parts) + "\n")
    plan[vid] = fp
    print(vid, len(units), "units", sum(len(p) for p in parts), "chars")

os.makedirs(f"{RUN}/verifiers", exist_ok=True)
json.dump(plan, open(plan_path, "w"), indent=2)
