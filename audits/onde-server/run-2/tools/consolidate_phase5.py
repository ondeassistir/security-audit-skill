#!/usr/bin/env python3
"""Parent-owned Phase 5: apply one record-verifier result.
Usage: consolidate_phase5.py <vid> [--apply-material]
- extracts the final JSON from the agent transcript (verifiers/phase5-agent-ids.json) into results/<vid>.json,
- `verified` must be exactly {"decision","fingerprint"} with the planned fingerprint,
- `replace` must be exactly {"decision","reason","record"}; the record must pass validate-findings.cjs alone,
- a malformed result is moved to results/rejected/ (exit 2) — discard, never repair,
- a replacement is compared field by field with the current record; differences in verdict, root cause, trace
  chain (kind/file/scope), execution payloads/observed_result, impact or severity are MATERIAL: the record is
  parked in verifiers/pending/ for a fresh independent verifier (exit 3) unless --apply-material is given after
  that fresh verification (or --parent-nonmaterial after the parent reviewed the flagged text diff and found
  only line-number/wording corrections). Non-material replacements (wording, line numbers) go to verifiers/final/ directly,
- records the decision in linked ledger units (bookkeeping.phase5 plus a source check by the verifier)."""
import json, os, re, subprocess, sys

RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"
SKILL = "/home/user/security-audit-skill/skills/security-audit"
TASKS = "/tmp/claude-0/-home-user-security-audit-skill/f0efb7e6-c213-5fb2-9ffd-0d4a5b27b699/tasks"

def slug(fp):
    return re.sub(r"[^A-Za-z0-9]+", "-", fp).strip("-")[:120]

def malformed(vid, errs):
    print("MALFORMED — discard and re-run with a fresh verifier:", errs)
    os.makedirs(f"{RUN}/results/rejected", exist_ok=True)
    os.replace(f"{RUN}/results/{vid}.json", f"{RUN}/results/rejected/{vid}.json")
    sys.exit(2)

def material_diffs(old, new):
    d = []
    if old["verdict"] != new["verdict"]:
        d.append(f"verdict {old['verdict']} -> {new['verdict']}")
    for k in ("root_cause", "claimed_root_cause"):
        if old.get(k) != new.get(k) and (k in old or k in new):
            d.append(f"{k} changed")
    chain = lambda r: [(t["kind"], t["file"], t["scope"]) for t in r.get("trace", [])]
    if chain(old) != chain(new):
        d.append("trace chain (kind/file/scope) changed")
    oe, ne = old.get("execution") or {}, new.get("execution") or {}
    for k in ("payloads", "observed_result"):
        if oe.get(k) != ne.get(k):
            d.append(f"execution.{k} changed")
    os_, ns = old.get("severity") or {}, new.get("severity") or {}
    if os_.get("overall_severity") != ns.get("overall_severity"):
        d.append(f"overall_severity {os_.get('overall_severity')} -> {ns.get('overall_severity')}")
    for k in ("likelihood", "impact"):
        if (os_.get(k) or {}).get("score") != (ns.get(k) or {}).get("score"):
            d.append(f"{k}.score changed")
    return d

def main(vid, apply_material, parent_nonmaterial=False):
    plan = json.load(open(f"{RUN}/verifiers/phase5-plan.json"))
    fp = plan[vid]
    aid = json.load(open(f"{RUN}/verifiers/phase5-agent-ids.json"))[vid]
    if not os.path.exists(f"{RUN}/results/{vid}.json"):
        p = subprocess.run(["python3", "-I", f"{RUN}/tools/extract_result.py", f"{TASKS}/{aid}.output", vid],
                           capture_output=True, text=True)
        print(p.stdout.strip(), p.stderr.strip())
        if p.returncode != 0:
            sys.exit(2)
    res = json.load(open(f"{RUN}/results/{vid}.json"))
    findings = {r["fingerprint"]: r for r in json.load(open(f"{RUN}/findings.json"))}
    cur = findings[fp]
    dec = res.get("decision")
    applied = None
    if dec == "verified":
        if set(res) != {"decision", "fingerprint"} or res["fingerprint"] != fp:
            malformed(vid, [f"verified shape/fingerprint: keys {sorted(res)} fp {res.get('fingerprint')}"])
        applied = "verified"
    elif dec == "replace":
        if set(res) != {"decision", "reason", "record"} or not isinstance(res.get("record"), dict):
            malformed(vid, [f"replace keys {sorted(res)}"])
        rec = res["record"]
        for n in range(1, 6):
            rel = f"out/check-{n}.txt"
            if os.path.lexists(f"{RUN}/agents/{vid}/scratch/{rel}") and not os.path.exists(f"{RUN}/agents/{vid}/artifacts/{rel}"):
                p = subprocess.run(["python3", "-I", f"{RUN}/tools/promote.py", vid, rel], capture_output=True, text=True)
                print(p.stdout.strip(), p.stderr.strip())
        tmp = f"{RUN}/verifiers/.schema-check.json"
        json.dump([rec], open(tmp, "w"))
        v = subprocess.run(["node", f"{SKILL}/validate-findings.cjs", tmp], capture_output=True, text=True)
        os.remove(tmp)
        if v.returncode != 0:
            malformed(vid, ["schema: " + (v.stdout + v.stderr).strip()[-800:]])
        if rec.get("fingerprint") != fp:
            print(f"NOTE: replacement changes fingerprint {fp} -> {rec.get('fingerprint')} (new root cause: needs candidate validation)")
        diffs = material_diffs(cur, rec)
        if diffs and parent_nonmaterial:
            print("PARENT REVIEW: flagged diffs are line-number/wording corrections only:", diffs)
            diffs = []
        print("reason:", res["reason"][:600])
        if diffs and not apply_material:
            os.makedirs(f"{RUN}/verifiers/pending", exist_ok=True)
            json.dump({"from": vid, "reason": res["reason"], "record": rec, "material": diffs},
                      open(f"{RUN}/verifiers/pending/{slug(fp)}.json", "w"), indent=2, ensure_ascii=False)
            print("MATERIAL replacement parked for fresh verification:", diffs)
            applied = "pending_material"
        else:
            os.makedirs(f"{RUN}/verifiers/final", exist_ok=True)
            json.dump(rec, open(f"{RUN}/verifiers/final/{slug(fp)}.json", "w"), indent=2, ensure_ascii=False)
            applied = "replaced_material_verified" if diffs else "replaced_nonmaterial"
            print("APPLIED", applied, diffs)
    else:
        malformed(vid, [f"decision {dec!r}"])
    L = json.load(open(f"{RUN}/coverage-ledger.json"))
    rec_now = res.get("record") or cur
    paths = sorted({t["file"] for t in rec_now.get("trace", [])} | {e["file"] for e in rec_now.get("evidence", [])})
    for u in L:
        if fp not in (u.get("result_fingerprints") or []):
            continue
        u["local_checks"] = [c for c in u["local_checks"] if c["agent_id"] != vid]
        u["local_checks"].append({"agent_id": vid, "reviewed_paths": paths,
                                  "invariant": f"Phase 5 independent record verification of {fp}", "method": "source",
                                  "result": f"{dec}: {applied}. " + (res.get("reason") or "record checks passed")[:3500],
                                  "artifact": None})
        u["reviewed_paths"] = sorted({p for c in u["local_checks"] for p in c["reviewed_paths"]})
        u.setdefault("bookkeeping", {}).setdefault("phase5", {})[fp] = {"verifier": vid, "decision": dec, "applied": applied}
    json.dump(L, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
    print(f"{vid}: {dec} -> {applied}")
    sys.exit(3 if applied == "pending_material" else 0)

if __name__ == "__main__":
    main(sys.argv[1], "--apply-material" in sys.argv[2:], "--parent-nonmaterial" in sys.argv[2:])
