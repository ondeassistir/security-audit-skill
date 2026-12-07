#!/usr/bin/env python3
"""Parent-owned: seed run-2 coverage-ledger.json from run-1 units plus new surfaces."""
import json, urllib.parse, unicodedata, subprocess
P = "/home/user/security-audit-skill/audits/onde-server"
RUN = f"{P}/run-2"
def enc(s): return urllib.parse.quote(unicodedata.normalize("NFC", s).encode(), safe="-._~")
def cid(r):
    parts=[r["surface"],r["boundary"],r["subsystem"],r["attack_class"]]+([r["lifecycle"]] if "lifecycle" in r else [])
    return "::".join(enc(p) for p in parts)
def comp(f,*cs): return [f"{f}#Core discipline",*[f"{f}#{c}" for c in cs],f"{f}#Universal moves",f"{f}#Validation rules"]
AC="ATTACK-CLASSES.md"; WEB="WEB-PROTOCOL-AND-AUTH.md"; CLOUD="CLOUD-AND-DEPLOYMENT.md"; CS="CLIENT-SIDE.md"; RES="RESOURCE-EXHAUSTION-AND-AVAILABILITY.md"
prior=json.load(open(f"{P}/run-1/coverage-ledger.json"))
pf={f["fingerprint"]:f["verdict"] for f in json.load(open(f"{P}/run-1/findings.json"))}
changed=set(subprocess.check_output(["git","-C","/home/user/audit-src/onde-server","diff","--name-only","e794c3a","aeab46f"],text=True).split())
def touched(paths): return any(c==p or c.startswith(p.rstrip('/')+'/') for p in paths for c in changed)
U=[]
for u in prior:
    n={k:u[k] for k in ("coverage_id","canonical_refs","surface","boundary","subsystem","attack_class","starting_paths","ordinary_attack_class_block","selected_companion_blocks","excluded_blocks")}
    if "lifecycle" in u: n["lifecycle"]=u["lifecycle"]
    # CLIENT-SIDE is now selected for the CORS unit only; keep the per-unit exclusion text current.
    n["excluded_blocks"]=[e for e in n["excluded_blocks"] if not e["block"].startswith("DESKTOP-MOBILE")]+[{"block":"DESKTOP-MOBILE-AND-LOCAL-IPC.md#Core discipline","reason":"No app code in this repository; the Android app is audited separately in audits/app/run-1."}]
    verdicts=[pf.get(fp) for fp in u["result_fingerprints"]]
    ch=touched(u["starting_paths"])
    if u["status"]=="out_of_scope":
        ps,st,unres="prior_out_of_scope","out_of_scope",list(u["unresolved"])
    elif "confirmed" in verdicts:
        ps,st,unres=("prior_confirmed_changed_source" if ch else "prior_confirmed_same_source"),"planned",[]
    elif "needs_validation" in verdicts:
        ps,st,unres="prior_needs_validation","planned",[]
    else:
        ps,st,unres=("prior_covered_changed_source" if ch else "prior_covered_same_source"),"planned",[]
    n.update(prior_status=ps,attempts=[],wave=1,status=st,agent_id=None,reviewed_paths=[],local_checks=[],result_fingerprints=[],unresolved=unres)
    n["prior_fingerprints"]=list(u["result_fingerprints"]); n["prior_agent"]=u["agent_id"]
    U.append(n)
COMMON_EXCL=[e for e in U[0]["excluded_blocks"]]
def unit(label,refs,paths,ordinary,comps,extra=()):
    U.append({"coverage_id":cid(refs),"canonical_refs":refs,"surface":label[0],"boundary":label[1],"subsystem":label[2],"attack_class":label[3],
      "starting_paths":paths,"ordinary_attack_class_block":ordinary,"selected_companion_blocks":comps,"excluded_blocks":list(extra)+[e for e in COMMON_EXCL if not e["block"].startswith(CS)],
      "prior_status":"new","attempts":[],"wave":1,"status":"planned","agent_id":None,"reviewed_paths":[],"local_checks":[],"result_fingerprints":[],"unresolved":[],"prior_fingerprints":[],"prior_agent":None})
unit(("/admin/tools/* (R2 feed-file writes, r2-check, API-Football proxy)","requireBasicAuth mount (admin Bearer or env Basic); key allowlist and query-key checks","routes/admin-tools.js","Access control"),
 {"surface":"routes/admin-tools.js#router","boundary":"server.js#app.use('/admin/tools', requireBasicAuth, adminToolsRouter)","subsystem":"routes/admin-tools.js","attack_class":f"{AC}#Access control"},
 ["routes/admin-tools.js","server.js","middleware/auth.js","middleware/ops-admin.js"],f"{AC}#Access control",
 comp(WEB,"API-key scope and resource binding")+comp(CLOUD,"Object and signed-URL policy confusion"))
unit(("credentialed CORS allow-list","server.js corsOptions origin callback","server.js","Credentialed CORS trust"),
 {"surface":"server.js#cors(corsOptions)","boundary":"server.js#corsOptions.origin","subsystem":"server.js","attack_class":f"{CS}#Credentialed CORS trust"},
 ["server.js","middleware/auth.js"],None,comp(CS,"Credentialed CORS trust"),
 [{"block":f"{CS}#DOM-based XSS","reason":"No browser code in this repository."}])
unit(("public cache-writing reads: /standings?ttl=0, /fixtures-rounds, /filmes/v1, /match-details","shared cache rows written from anonymous requests","routes/standings.js + routes/fixtures-rounds.js + routes/filmes.js","Web cache poisoning through unkeyed input"),
 {"surface":"routes/standings.js#GET /; routes/fixtures-rounds.js#GET /; routes/filmes.js#router","boundary":"standings_cache / rounds_cache upsert and in-memory caches","subsystem":"routes (public cache writers)","attack_class":f"{WEB}#Web cache poisoning through unkeyed input"},
 ["routes/standings.js","routes/fixtures-rounds.js","routes/filmes.js","server.js"],f"{AC}#Business logic",comp(WEB,"Web cache poisoning through unkeyed input"))
U.sort(key=lambda u:u["coverage_id"])
ids=[u["coverage_id"] for u in U]; assert len(ids)==len(set(ids))
json.dump(U,open(f"{RUN}/coverage-ledger.json","w"),indent=2,ensure_ascii=False)
for i,u in enumerate(U): print(i,u["prior_status"],u["status"],u["prior_agent"],"|",u["attack_class"][:35],"|",u["subsystem"][:60])
