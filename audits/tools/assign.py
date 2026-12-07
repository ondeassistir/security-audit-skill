#!/usr/bin/env python3
"""Parent-owned: mark ledger units in_progress for a wave plan. Usage: assign.py <run-dir> <plan.json>"""
import json, sys
run, plan = sys.argv[1], json.load(open(sys.argv[2]))
L = json.load(open(f"{run}/coverage-ledger.json")); by = {u["coverage_id"]: u for u in L}
for agent, ids in plan.items():
    for i in ids:
        u = by[i]; assert u["status"] == "planned", (i, u["status"])
        u["status"] = "in_progress"; u["agent_id"] = agent
json.dump(L, open(f"{run}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
print("assigned", sum(len(v) for v in plan.values()), "units to", len(plan), "agents")
