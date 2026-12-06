#!/usr/bin/env python3
"""Parent-owned: apply one Phase 3 verifier result (results/<vid>.json).
Usage: consolidate_verifier.py <vid>
- requires exactly {"decision","record"} with record.verdict == decision and a matching schema branch (checked later by
  validate-findings.cjs on the assembled findings.json; here we check shape and fingerprint),
- promotes any allowlisted out/check-N.txt the verifier left in scratch (trusted promote.py),
- appends a verifier check to every linked ledger unit and records the decision in unit bookkeeping,
- stores the record in verifiers/records/<vid>.json."""
import json, os, re, subprocess, sys

RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"
FP = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$")

def main(vid):
    plan = json.load(open(f"{RUN}/verifiers/phase3-plan.json"))
    fp = plan[vid]
    res = json.load(open(f"{RUN}/results/{vid}.json"))
    errs = []
    if set(res) != {"decision", "record"}:
        errs.append(f"top-level keys {sorted(res)}")
    dec, rec = res.get("decision"), res.get("record") or {}
    if dec not in ("confirmed", "needs_validation", "rejected") or rec.get("verdict") != dec:
        errs.append(f"decision/verdict mismatch {dec} {rec.get('verdict')}")
    if not FP.match(rec.get("fingerprint", "")):
        errs.append("bad fingerprint")
    if not errs:
        tmp = f"{RUN}/verifiers/.schema-check.json"
        os.makedirs(f"{RUN}/verifiers", exist_ok=True)
        json.dump([rec], open(tmp, "w"))
        v = subprocess.run(["node", "/home/user/security-audit-skill/skills/security-audit/validate-findings.cjs", tmp],
                           capture_output=True, text=True)
        os.remove(tmp)
        if v.returncode != 0:
            errs.append("schema: " + (v.stdout + v.stderr).strip()[-800:])
    if errs:
        print("MALFORMED — discard and re-run with a fresh verifier:", errs)
        os.makedirs(f"{RUN}/results/rejected", exist_ok=True)
        os.replace(f"{RUN}/results/{vid}.json", f"{RUN}/results/rejected/{vid}.json")
        sys.exit(2)
    if rec["fingerprint"] != fp:
        print(f"NOTE: fingerprint changed {fp} -> {rec['fingerprint']} (needs parent review)")
    promoted = []
    sdir = f"{RUN}/agents/{vid}/scratch/out"
    for n in range(1, 6):
        rel = f"out/check-{n}.txt"
        if os.path.lexists(f"{RUN}/agents/{vid}/scratch/{rel}") and not os.path.exists(f"{RUN}/agents/{vid}/artifacts/{rel}"):
            p = subprocess.run(["python3", "-I", f"{RUN}/tools/promote.py", vid, rel], capture_output=True, text=True)
            print(p.stdout.strip(), p.stderr.strip())
            if p.returncode == 0:
                promoted.append(f"agents/{vid}/artifacts/{rel}")
        elif os.path.exists(f"{RUN}/agents/{vid}/artifacts/{rel}"):
            promoted.append(f"agents/{vid}/artifacts/{rel}")
    blob = json.dumps(rec)
    cited = [a for a in promoted if a in blob]
    L = json.load(open(f"{RUN}/coverage-ledger.json"))
    paths = sorted({t["file"] for t in rec.get("trace", [])} | {e["file"] for e in rec.get("evidence", [])})
    summary = rec.get("reason") or (rec.get("execution") or {}).get("observed_result") or "; ".join(rec.get("blockers", []))
    linked = 0
    for u in L:
        if fp not in (u.get("result_fingerprints") or []):
            continue
        linked += 1
        u["local_checks"] = [c for c in u["local_checks"] if c["agent_id"] != vid]
        checks = [{"agent_id": vid, "reviewed_paths": paths, "invariant": f"Phase 3 independent verification of {fp}",
                   "method": "source", "result": f"{dec}: {summary}"[:4000], "artifact": None}]
        for a in cited:
            checks.append({"agent_id": vid, "reviewed_paths": paths, "invariant": f"Phase 3 independent local reproduction for {fp}",
                           "method": "local", "result": f"{dec}: {summary}"[:4000], "artifact": a})
        u["local_checks"] += checks
        u["reviewed_paths"] = sorted({p for c in u["local_checks"] for p in c["reviewed_paths"]})
        u.setdefault("bookkeeping", {}).setdefault("phase3", {})[fp] = {"verifier": vid, "decision": dec,
                                                                       "record_fingerprint": rec["fingerprint"]}
    json.dump(L, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
    os.makedirs(f"{RUN}/verifiers/records", exist_ok=True)
    json.dump(rec, open(f"{RUN}/verifiers/records/{vid}.json", "w"), indent=2, ensure_ascii=False)
    sev = (rec.get("severity") or {}).get("overall_severity", "-")
    print(f"{vid}: {dec} {sev} {rec['fingerprint']} linked_units={linked} promoted={promoted} cited={cited}")
    v = subprocess.run(["node", "/home/user/security-audit-skill/skills/security-audit/validate-coverage-ledger.cjs",
                        f"{RUN}/coverage-ledger.json"], capture_output=True, text=True)
    print(v.stdout.strip()[-1500:], v.stderr.strip()[-500:])

if __name__ == "__main__":
    main(sys.argv[1])
