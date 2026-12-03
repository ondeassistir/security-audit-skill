#!/usr/bin/env python3
"""Parent-owned: add post-wave-1 critic's accepted missing units to the ledger and assign wave-3 hunters."""
import json, sys
sys.argv = [sys.argv[0]]
RUN = "/home/user/security-audit-skill/audits/onde-server/run-1"
src = open(f"{RUN}/tools/gen_ledger.py").read().split("U = []")[0]
exec(src)
crit = json.load(open(f"{RUN}/critic/post-wave-2-result.json"))
mu = crit["missing_units"]
specs = [
 ("h16-wiki-migration-defaults", {"surface": "sql/wiki-migration/03_copy_tables.sh#pg_restore --no-owner --no-privileges", "boundary": "main project PostgREST anon/authenticated roles versus migrated public tables", "subsystem": "sql/wiki-migration", "attack_class": f"{DATA}#Migration default and ownership confusion"}, f"{AC}#Access control"),
]
L = json.load(open(f"{RUN}/coverage-ledger.json"))
ids = {u["coverage_id"] for u in L}
plan = {}
for (agent, refs, ordinary), m in zip(specs, mu):
    c = cid(refs)
    if c in ids: sys.exit(f"canonical ID collision {c}")
    L.append({"coverage_id": c, "canonical_refs": refs, "surface": m["surface"], "boundary": m["boundary"], "subsystem": m["subsystem"],
              "attack_class": refs["attack_class"].split("#")[1], "starting_paths": m["starting_paths"], "ordinary_attack_class_block": ordinary,
              "selected_companion_blocks": m["selected_companion_blocks"], "excluded_blocks": m["excluded_blocks"] + COMMON_EXCL,
              "prior_status": "none", "attempts": [], "wave": 1, "status": "in_progress", "agent_id": agent,
              "reviewed_paths": [], "local_checks": [], "result_fingerprints": [], "unresolved": [],
              "bookkeeping": {"origin": "post-wave-2 coverage critic", "critic_reason": m["reason"]}})
    plan[agent] = [c]
L.sort(key=lambda u: u["coverage_id"])
json.dump(L, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
json.dump(plan, open(f"{RUN}/tools/wave3-plan.json", "w"), indent=2)
print(json.dumps({a: v[0][:90] for a, v in plan.items()}, indent=1))
