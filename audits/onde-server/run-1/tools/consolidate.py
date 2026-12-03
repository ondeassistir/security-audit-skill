#!/usr/bin/env python3
"""Parent-owned: apply one hunter structured result to the ledger.
Usage: consolidate.py <agent-id>   (reads results/<agent-id>.json)
- validates unit results against assignment, promotes referenced local artifacts,
- updates only the assigned ledger units, stores hardening in bookkeeping,
- appends candidates to candidates/<agent-id>.json and uncovered to uncovered/<agent-id>.json.
"""
import json, os, re, subprocess, sys

RUN = "/home/user/security-audit-skill/audits/onde-server/run-1"
AID = re.compile(r"^[a-z0-9][a-z0-9_-]{0,63}$")
FP = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$")

def main(agent):
    res = json.load(open(f"{RUN}/results/{agent}.json"))
    L = json.load(open(f"{RUN}/coverage-ledger.json"))
    byid = {u["coverage_id"]: u for u in L}
    assigned = {u["coverage_id"] for u in L if u.get("agent_id") == agent and u["status"] == "in_progress"}
    seen = set(); errs = []
    cand_fps = {c.get("fingerprint") for c in res.get("candidates", [])}
    for ur in res["units"]:
        cidv = ur["coverage_id"]
        if cidv not in assigned or cidv in seen:
            errs.append(f"unassigned/duplicate unit {cidv[:60]}"); continue
        seen.add(cidv)
        u = byid[cidv]
        checks = ur.get("checks", [])
        for c in checks:
            if c.get("method") == "source" and "artifact" not in c:
                c["artifact"] = None  # non-material normalisation of an omitted null
        ok = True
        for c in checks:
            if not AID.match(c.get("agent_id", "")) or c["agent_id"] != agent:
                errs.append("bad check agent_id"); ok = False
            if c.get("method") == "source" and c.get("artifact") is not None:
                errs.append("source check with artifact"); ok = False
            if c.get("method") == "local":
                art = c.get("artifact") or ""
                pref = f"agents/{agent}/artifacts/"
                rel = art[len(pref):] if art.startswith(pref) else None
                if not rel or not re.fullmatch(r"out/check-[1-5]\.txt", rel):
                    errs.append(f"local artifact not allowlisted: {art}"); ok = False
                elif not os.path.isfile(f"{RUN}/{art}"):
                    p = subprocess.run(["python3", "-I", f"{RUN}/tools/promote.py", agent, rel], capture_output=True, text=True)
                    print(p.stdout.strip())
                    if p.returncode != 0:
                        errs.append(f"promotion failed {rel}"); ok = False
        disp = ur.get("disposition")
        paths = sorted({p for c in checks for p in c.get("reviewed_paths", [])})
        fps = ur.get("candidate_fingerprints", [])
        unresolved = ur.get("unresolved", [])
        if disp not in ("covered", "candidate", "blocked") or not checks or not paths:
            ok = False; errs.append(f"bad disposition/evidence {disp}")
        if disp == "candidate" and (not fps or any(not FP.match(f) or f not in cand_fps for f in fps)):
            ok = False; errs.append(f"candidate fingerprints not in candidates: {fps}")
        if disp == "covered" and (fps or unresolved):
            ok = False; errs.append("covered with fps/unresolved")
        if disp == "blocked" and (fps or not unresolved):
            ok = False; errs.append("blocked shape")
        if not ok:
            print("UNIT LEFT PLANNED:", cidv[:80]); u.update(status="planned", agent_id=None, reviewed_paths=[], local_checks=[], result_fingerprints=[], unresolved=[]); continue
        u.update(status=disp, reviewed_paths=paths, local_checks=checks, result_fingerprints=fps if disp == "candidate" else [], unresolved=unresolved)
        u.setdefault("bookkeeping", {})["hardening"] = res.get("hardening", [])
    for cidv in assigned - seen:
        errs.append(f"missing unit {cidv[:60]}")
        byid[cidv].update(status="planned", agent_id=None)
    json.dump(L, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
    os.makedirs(f"{RUN}/candidates", exist_ok=True); os.makedirs(f"{RUN}/uncovered", exist_ok=True)
    json.dump(res.get("candidates", []), open(f"{RUN}/candidates/{agent}.json", "w"), indent=2, ensure_ascii=False)
    json.dump(res.get("uncovered", []), open(f"{RUN}/uncovered/{agent}.json", "w"), indent=2, ensure_ascii=False)
    print("errors:", errs or "none")
    for c in res.get("candidates", []):
        print(f"  {c.get('proposed_verdict'):17} {c.get('severity', {}).get('overall_severity', '-'):8} {c.get('fingerprint')}")
    print("uncovered:", len(res.get("uncovered", [])), "hardening:", len(res.get("hardening", [])))
    v = subprocess.run(["node", "/home/user/security-audit-skill/skills/security-audit/validate-coverage-ledger.cjs", f"{RUN}/coverage-ledger.json"], capture_output=True, text=True)
    print(v.stdout.strip()[-2000:], v.stderr.strip()[-500:])

if __name__ == "__main__":
    main(sys.argv[1])
