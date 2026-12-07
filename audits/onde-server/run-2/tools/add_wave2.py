#!/usr/bin/env python3
"""Parent-owned: add post-wave-1 critic's accepted missing unit; assign wave-2 hunter."""
import json, sys, urllib.parse, unicodedata
RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"
def enc(s): return urllib.parse.quote(unicodedata.normalize("NFC", s).encode(), safe="-._~")
def cid(r): return "::".join(enc(r[k]) for k in ("surface", "boundary", "subsystem", "attack_class"))
crit = json.load(open(f"{RUN}/critic/post-wave-1-result.json"))
m = crit["missing_units"][0]
RES = "RESOURCE-EXHAUSTION-AND-AVAILABILITY.md"
refs = {"surface": "image-generator/app.py#POST /preview; POST /preview-summary",
        "boundary": "caller canvas_width/canvas_height to Pillow allocation in the sidecar",
        "subsystem": "image-generator+services/image-generator.js",
        "attack_class": f"{RES}#Decompression and representation amplification"}
L = json.load(open(f"{RUN}/coverage-ledger.json"))
c = cid(refs)
if c in {u["coverage_id"] for u in L}: sys.exit("canonical ID collision")
COMMON = [e for e in L[0]["excluded_blocks"] if not e["block"].startswith("CLIENT-SIDE")]
L.append({"coverage_id": c, "canonical_refs": refs, "surface": m["surface"], "boundary": m["boundary"], "subsystem": m["subsystem"],
  "attack_class": "Decompression and representation amplification", "starting_paths": m["starting_paths"],
  "ordinary_attack_class_block": "ATTACK-CLASSES.md#Resource and file handling",
  "selected_companion_blocks": m["selected_companion_blocks"], "excluded_blocks": m["excluded_blocks"] + COMMON,
  "prior_status": "prior_needs_validation", "attempts": [], "wave": 2, "status": "in_progress", "agent_id": "s12-sidecar-canvas",
  "reviewed_paths": [], "local_checks": [], "result_fingerprints": [], "unresolved": [],
  "prior_fingerprints": ["image-generator/app.py:preview:unbounded-canvas-size"], "prior_agent": None,
  "bookkeeping": {"origin": "post-wave-1 coverage critic", "critic_reason": m["reason"]}})
L.sort(key=lambda u: u["coverage_id"])
json.dump(L, open(f"{RUN}/coverage-ledger.json", "w"), indent=2, ensure_ascii=False)
json.dump({"s12-sidecar-canvas": [c]}, open(f"{RUN}/tools/wave2-plan.json", "w"), indent=2)
print(c)
