#!/usr/bin/env python3
"""Parent-owned: add post-wave-1 critic's accepted missing units to the ledger and assign wave-2 hunters."""
import json, sys
sys.argv = [sys.argv[0]]
RUN = "/home/user/security-audit-skill/audits/onde-server/run-1"
src = open(f"{RUN}/tools/gen_ledger.py").read().split("U = []")[0]
exec(src)
crit = json.load(open(f"{RUN}/critic/post-wave-1-result.json"))
mu = crit["missing_units"]
specs = [  # (agent, canonical refs, ordinary block) in critic order
 ("h12-tennis-spend", {"surface": "routes/tennis.js#GET /tournament/:id", "boundary": "server.js#app.use('/api/tennis', tennisRouter)", "subsystem": "routes/tennis.js", "attack_class": f"{RES}#Pre-authentication work imbalance"}, f"{AC}#Resource and file handling"),
 ("h13-download-bounds", {"surface": "services/reel.js#resolveSlideImages; image-generator/soccer_image_generator.py#_open_template", "boundary": "caller-chosen remote resource size to Node and sidecar memory", "subsystem": "services/reel.js+image-generator", "attack_class": f"{RES}#Unbounded buffering and cardinality"}, f"{AC}#Resource and file handling"),
 ("h14-auth-limiter", {"surface": "routes/own-auth.js#clientKey", "boundary": "cf-connecting-ip and X-Forwarded-For header trust", "subsystem": "routes/own-auth.js", "attack_class": f"{WEB}#Host and forwarded-header trust"}, f"{AC}#Access control"),
 ("h15-deleted-lifecycle", {"surface": "services/audience.js#tokensForUsers; workers/sport-notifications.js; routes/notifications-v2.js#users", "boundary": "auth.users.deleted_at lifecycle to derived rows", "subsystem": "services/audience.js+workers+routes/notifications-v2.js", "attack_class": f"{DATA}#Stale authorization and derived copy use"}, f"{AC}#Feature abuse and data leakage"),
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
              "bookkeeping": {"origin": "post-wave-1 coverage critic", "critic_reason": m["reason"]}})
    plan[agent] = [c]
L.sort(key=lambda u: u["coverage_id"])
json.dump(L, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
json.dump(plan, open(f"{RUN}/tools/wave2-plan.json", "w"), indent=2)
print(json.dumps({a: v[0][:90] for a, v in plan.items()}, indent=1))
