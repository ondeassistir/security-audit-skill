#!/usr/bin/env python3
"""Parent-owned Phase 4: write findings.json from the latest valid Phase 3 record per candidate fingerprint.
Usage: assemble_findings.py
- every candidate fingerprint must have a valid verifier record (verifiers/records/<vid>.json);
  otherwise it prints the missing ones and exits 2 (no partial findings.json is written),
- later verifiers (higher vid number) supersede earlier ones for the same fingerprint,
- Phase 5 replacements in verifiers/final/<fingerprint-slug>.json (if any) override Phase 3 records,
- output is sorted by fingerprint and validated with both validators."""
import glob, json, os, re, subprocess, sys

RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"
SKILL = "/home/user/security-audit-skill/skills/security-audit"

plan = json.load(open(f"{RUN}/verifiers/phase3-plan.json"))
cands = sorted({c["fingerprint"] for f in glob.glob(f"{RUN}/candidates/*.json") for c in json.load(open(f))})
latest = {}
for vid in sorted(plan, key=lambda v: int(v.split("-")[1])):
    p = f"{RUN}/verifiers/records/{vid}.json"
    if os.path.exists(p):
        latest[plan[vid]] = (vid, json.load(open(p)))
missing = [fp for fp in cands if fp not in latest]
if missing:
    print("MISSING Phase 3 records:", missing)
    sys.exit(2)
final = {}
for fp, (vid, rec) in latest.items():
    slug = re.sub(r"[^A-Za-z0-9]+", "-", fp).strip("-")[:120]
    rp = f"{RUN}/verifiers/final/{slug}.json"
    final[fp] = json.load(open(rp)) if os.path.exists(rp) else rec
out = [final[fp] for fp in sorted(final, key=lambda k: final[k]["fingerprint"])]
fps = [r["fingerprint"] for r in out]
assert len(fps) == len(set(fps)), "duplicate fingerprints"
json.dump(out, open(f"{RUN}/findings.json", "w"), indent=2, ensure_ascii=False)
open(f"{RUN}/findings.json", "a").write("\n")
from collections import Counter
print("records:", len(out), dict(Counter(r["verdict"] for r in out)))
print("confirmed severities:", dict(Counter(r["severity"]["overall_severity"] for r in out if r["verdict"] == "confirmed")))
rc = 0
for v, arg in (("validate-findings.cjs", "findings.json"), ("validate-coverage-ledger.cjs", "coverage-ledger.json")):
    r = subprocess.run(["node", f"{SKILL}/{v}", f"{RUN}/{arg}"], capture_output=True, text=True)
    print(v, r.returncode, (r.stdout + r.stderr).strip()[-1500:])
    rc |= r.returncode
sys.exit(rc)
