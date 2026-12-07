#!/usr/bin/env python3
"""Parent-owned Phase 6: derive REPORT.md, FINDINGS-DETAIL.md and NEEDS-VALIDATION.md from findings.json,
coverage-ledger.json and run-metadata.json. Prose never changes a verdict, severity, blocker or impact: every
per-record field below is copied from the final record."""
import json, re

RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"
F = json.load(open(f"{RUN}/findings.json"))
L = json.load(open(f"{RUN}/coverage-ledger.json"))
M = json.load(open(f"{RUN}/run-metadata.json"))
SEV = {"critical": 0, "high": 1, "medium": 2, "low": 3, "informational": 4}
conf = sorted([r for r in F if r["verdict"] == "confirmed"], key=lambda r: (SEV[r["severity"]["overall_severity"]], r["fingerprint"]))
nv = sorted([r for r in F if r["verdict"] == "needs_validation"], key=lambda r: r["fingerprint"])
rej = [r for r in F if r["verdict"] == "rejected"]
fp_units = {}
for u in L:
    for fp in u.get("result_fingerprints") or []:
        fp_units.setdefault(fp, []).append(u)

def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")

def loc(t):
    return f"`{t['file']}:{t['line']}`"

def boundary(r):
    us = fp_units.get(r["fingerprint"], [])
    return "; ".join(sorted({u["boundary"] for u in us})) or "-"

def first_sentence(s, n=260):
    s = " ".join(str(s).split())
    s = re.sub(r"\(?agents/[A-Za-z0-9._/-]+\)?(\s+shows the following)?[.:]?\s*", "", s)
    s = re.sub(r"^(From\s*:?\s*|Source:\s*)", "", s).strip(" .:-")
    m = re.match(r"(.{40,%d}?[.;])\s" % n, s)
    return m.group(1) if m else (s[:n] + ("…" if len(s) > n else ""))

def anchor(r):
    return re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")

def trace_md(r):
    out = []
    for i, t in enumerate(r["trace"], 1):
        out.append(f"{i}. **{t['kind']}** {loc(t)} `{t['scope']}` — {t['description']}")
    return "\n".join(out)

def evidence_md(r):
    return "\n".join(f"- {loc(e)} — {e['description']}" for e in r["evidence"])

def conditions_md(r):
    return "\n".join(f"- **{c['kind']}** — {c['description']}" for c in r["conditions"])

def code_md(r):
    out = []
    for c in r["remediation"].get("code_changes") or []:
        lang = {"py": "python", "sql": "sql", "sh": "bash"}.get(c["file_name"].rsplit(".", 1)[-1], "js")
        out.append(f"`{c['file_name']}`:\n\n```{lang}\n{c['fixed_code']}\n```")
    return "\n\n".join(out)

# One-line table summaries, each restating the record's own observed_result (no new claims).
SUMMARY = {
 "routes/fcm.js:register-fcm-token-anonymous-user-id-binding": "With DEVICE_ROUTES_REQUIRE_AUTH unset, anonymous calls returned 201 and upserted the attacker's push token under the victim's user_id. With the flag set to true, the same calls returned 401 with no database call.",
 "routes/standings.js:publicRouter-GET-root:ttl0-forced-refresh-bypasses-admin-refresh": "With a warm cache, each anonymous ttl=0 request made one API-Football fetch and overwrote standings_cache. The admin refresh route returned 401 to the same caller.",
 "services/youtube.js:match-videos-anonymous-cache-miss-search-fanout": "One anonymous cache miss made 140 YouTube search calls (BR) or 380 (all 7 regions). Concurrent identical misses were not merged. After quotaExceeded, an empty result was cached for 24 hours.",
}
missing = [r["fingerprint"] for r in F if r["verdict"] == "confirmed" and r["fingerprint"] not in SUMMARY]
assert not missing, missing

from collections import Counter
st = Counter(u["status"] for u in L)
sev = Counter(r["severity"]["overall_severity"] for r in conf)
al = M["agent_log"]
spent = sum(al.values())

# ---------------- REPORT.md ----------------
R = []
R1 = {r["fingerprint"]: r for r in json.load(open(f"{RUN}/../run-1/findings.json"))}
F2 = {r["fingerprint"]: r for r in F}
R.append("# onde-server security audit — run 2 (re-audit)\n")
R.append("## 1. Run scope and method\n")
R.append(f"""- **Target:** `ondeassistir/onde-server`, branch `{M['source_ref']['branch']}`, commit `{M['source_ref']['commit'][:12]}` (clean tree). {M['source_ref']['note']}
- **Profile:** `{M['profile']}` (full audit, six phases). **Prior run:** `audits/onde-server/run-1` at `e794c3a`. That run's ledger and all 29 of its confirmed and needs_validation records were carried in as prior leads. Every one of them was re-checked against the new source by a run-2 unit; section 7 shows the result for each.
- **In scope:** {', '.join('`'+p+'`' for p in M['scope_paths'])}.
- **Out of scope (recorded as `out_of_scope` ledger units, not as covered):** {'; '.join(M['out_of_scope_paths'])}.
- **Execution boundary:** source review plus bounded local checks only. Target code ran only inside the parent-owned OS sandbox (`tools/sandbox.sh`): no network, read-only mounts, uid 65534, prlimit and timeout, with stand-ins for third-party SDKs. No deployed endpoint, Coolify or Render control plane, Supabase project or paid API was contacted. The Python sidecar and the SQL migrations could not run in the sandbox, so their behavior is source-traced only. Deployment facts that the repository does not show are listed as `needs_validation`, with owner-observed checks.
- **Budget:** {M['budget']} agent invocations. **Spent:** {spent}. That is {al['reconnaissance']} reconnaissance, {al['wave1_hunters']}+{al['wave2_hunters']} hunters over two waves, 2 post-wave critics plus 1 distinct final-clean critic, {al['phase3_verifiers']} Phase 3 candidate verifiers and {al['phase5_verifiers']} Phase 5 record verifiers.
- **Run status:** `{M['run_status']}`.
""")
R.append("## 2. Security posture summary\n")
R.append(POSTURE := """**The run-1 fixes hold.** All 14 confirmed findings from run 1 were re-checked against `aeab46f`, and 13 of them are closed. The open admin mounts (`/cloudflare`, `/api/social`, the standings and rounds cache admin routes) now require admin authority. The reel slide fetch is limited to the operator's own R2 prefix with size and time caps. Voice-over text and voice ids are bounded. Trophies fan-out is capped. Team subscriptions use the verified user. Own-auth's email link now requires a confirmed owner. The 14th, anonymous push-token binding, is still confirmed, because the new binding is switched off unless `DEVICE_ROUTES_REQUIRE_AUTH=true`. Turning that flag on closes it, and it also closes the related heartbeat lead.

**What is left is mainly paid-upstream spend on public read paths.** Closing `refresh=true` on `/match-videos` did not close the fan-out. Any anonymous cache miss still runs 140 to 380 YouTube searches, and there are 127 region sets per match to miss on. `GET /standings?ttl=0` gives anonymous callers the forced refresh that was made admin-only at `/admin/standings/refresh`. The API-Football and RapidAPI proxies still have no rate limit (needs validation).

**Most other open items hinge on deployment facts.** These include whether the image sidecar's port 5001 is reachable, whether the old `notifications_campaigns` write policies still exist, whether `HTTP_USER`/`HTTP_PASS` are still set, and whether a re-run of SQL 01 would undo the sign-in hardening. Each comes with a read-only owner check in NEEDS-VALIDATION.md.
""")
R.append("## 3. Confirmed findings\n")
R.append(f"{len(conf)} confirmed ({', '.join(f'{sev[k]} {k}' for k in sorted(sev, key=SEV.get))}). Severity reflects only the impact demonstrated locally.\n")
R.append("| # | Severity | Title | Affected boundary | Observed result (local) |\n|---|---|---|---|---|")
for i, r in enumerate(conf, 1):
    R.append(f"| C{i} | **{r['severity']['overall_severity']}** | {esc(r['title'])} | {esc(boundary(r))} | {esc(SUMMARY[r['fingerprint']])} |")
R.append("")
for i, r in enumerate(conf, 1):
    s = r["severity"]
    R.append(f"### C{i}. {r['title']}\n")
    R.append(f"- **Severity:** {s['overall_severity']} (likelihood {s['likelihood']['score']}, impact {s['impact']['score']}); confidence {r['confidence']['score']}. Fingerprint `{r['fingerprint']}`.")
    R.append(f"- **Source location:** entry {loc(r['trace'][0])} → sink {loc(r['trace'][-1])} (`{r['trace'][-1]['scope']}`).")
    R.append(f"- **Lower-trust principal:** {r['execution']['attacker_perspective']}")
    R.append(f"- **Root cause:** {r['root_cause']}")
    R.append(f"- **Bounded local reproduction:** " + " ".join(f"`{p}`" for p in r["execution"]["payloads"][:3]) + (" …" if len(r["execution"]["payloads"]) > 3 else ""))
    R.append(f"- **Conditions:** " + "; ".join(f"{c['kind']}: {c['description']}" for c in r["conditions"]))
    R.append(f"- **Actual result:** {r['execution']['observed_result']}")
    R.append(f"- **Impact:** {s['impact']['reason']}")
    R.append(f"- **Priority rationale:** {s['likelihood']['reason']}")
    R.append(f"- **Smallest source fix:** {r['remediation']['strategy']}")
    if r["severity"]["overall_severity"] in ("medium", "high", "critical"):
        R.append(f"- Full trace and reproduction: [FINDINGS-DETAIL.md](FINDINGS-DETAIL.md#{anchor(r)}).")
    R.append("")
R.append("## 4. NEEDS VALIDATION\n")
R.append(f"{len(nv)} source-grounded leads whose decisive fact is outside the repository or cannot run in the sandbox. **These are not confirmed vulnerabilities and have no severity.** Full plans are in [NEEDS-VALIDATION.md](NEEDS-VALIDATION.md).\n")
R.append("| # | Title | Repository trace | Exact blocker | Bounded local next step | Owner-observed deployment check |\n|---|---|---|---|---|---|")
for i, r in enumerate(nv, 1):
    vp = r["validation_plan"]
    R.append(f"| N{i} | {esc(r['title'])} | {loc(r['trace'][0])} → {loc(r['trace'][-1])} | {esc(first_sentence(r['blockers'][0], 220))} | {esc(first_sentence(vp.get('local') or 'n/a (no applicable local context)', 200))} | {esc(first_sentence(vp.get('deployment') or 'n/a', 200))} |")
R.append("")
R.append("## 5. Hardening notes and positive source patterns\n")
R.append("These notes come from hunters' `hardening` lists kept in ledger bookkeeping. They are **not findings**: none of them is a demonstrated boundary violation on its own.\n")
seen = set()
for u in L:
    hs = [h for h in (u.get("bookkeeping", {}).get("hardening") or []) if h not in seen]
    if not hs:
        continue
    R.append(f"**{u['surface'].split('#')[0][:80]}** ({u['attack_class']})\n")
    for h in hs:
        seen.add(h)
        R.append(f"- {h}")
    R.append("")
R.append("""**Positive source patterns seen during validation**

- The run-1 admin gates are applied at the mount layer. Locally, `/cloudflare`, `/api/social` (except the two template-background GETs) and the admin cache routers returned 401 to anonymous callers before any side effect.
- `bindDeviceUser` rejects a valid Bearer token that names another user (403). The team-subscription routes take the user from the verified token.
- `/auth` rate limiting keys on the socket address, not on `cf-connecting-ip` or a caller-chosen `X-Forwarded-For`.
- `sql/own-auth/03_sign_in_hardening.sql` and `02` refuse deleted accounts and link emails only to confirmed owners.
""")
R.append("## 6. Coverage summary\n")
R.append(f"""Ledger: **{len(L)} units**: **{st['candidate']} candidate** (produced at least one independently decided record), **{st['covered']} covered** (checked, no candidate), **{st.get('blocked',0)} blocked**, **{st.get('deferred',0)} deferred**, **{st['out_of_scope']} out of scope**. Reconnaissance seeded 26 units and the post-wave-1 critic added 1 (the sidecar canvas size). They were worked over two hunting waves ({al['wave1_hunters']} + {al['wave2_hunters']} hunters).

- The post-wave-2 critic and the **distinct final-clean critic both returned a clean pass**: no missing units, no reassignments, `stop: true`. Both listed every run-1 lead as resolved by a run-2 unit. Prompts and results are in `critic/`.
- All {len(F)} candidate fingerprints had a fresh Phase 3 verifier and a fresh Phase 5 record verifier. Phase 5 verified 14 records unchanged and made 6 non-material wording or line corrections. Final records: {len(conf)} confirmed, {len(nv)} needs_validation, {len(rej)} rejected.
- Known limits: the Python sidecar and the SQL could not run. Not observed: the deployed configuration (Coolify and Render env, Supabase RLS, grants and functions, Docker networking, edge rate limits, upstream quotas). Render runs an older partial port (`c9de73e`) that was not audited on its own. Each blocker is named in NEEDS-VALIDATION.md.
""")
R.append("## 7. Changes since run 1\n")
R.append("Each run-1 confirmed or needs_validation record, and where it stands at `aeab46f`. \"Fixed in source\" means a run-2 unit re-checked it, from source or with a local check, and found the fix in place. It does not prove the fix is deployed.\n")
R.append("| Run-1 record | Run-1 verdict | Run-2 status |\n|---|---|---|")
SUPERSEDED = {"services/youtube.js:match-videos-refresh-search-fanout": "Fixed (refresh=true is now admin-only), but the same fan-out is still reachable on any anonymous cache miss: see the new confirmed YouTube finding."}
for fp, r in sorted(R1.items(), key=lambda kv: (kv[1]["verdict"] != "confirmed", SEV.get((kv[1].get("severity") or {}).get("overall_severity"), 9), kv[0])):
    v1 = r["verdict"] + (f" ({r['severity']['overall_severity']})" if r["verdict"] == "confirmed" else "")
    if fp in SUPERSEDED:
        v2 = SUPERSEDED[fp]
    elif fp in F2:
        v2 = "Still " + F2[fp]["verdict"].replace("_", " ") + (f" ({F2[fp]['severity']['overall_severity']})" if F2[fp]["verdict"] == "confirmed" else "")
    else:
        v2 = "Fixed in source"
    R.append(f"| {esc(r['title'])} | {v1} | {esc(v2)} |")
new = [fp for fp in F2 if fp not in R1]
nc = sum(1 for fp in new if F2[fp]["verdict"] == "confirmed")
R.append(f"\n**New in run 2:** {len(new)} records, {nc} of them confirmed. All are listed in sections 3 and 4.\n")
open(f"{RUN}/REPORT.md", "w").write("\n".join(R) + "\n")

# ---------------- FINDINGS-DETAIL.md ----------------
D = ["# onde-server run 2 — confirmed finding details\n",
     "This file covers each confirmed record of medium severity or higher, copied from `findings.json`. All reproductions are bounded local sandbox runs that used dummy credentials, dummy principals and stubbed upstreams. None of them is guidance for live testing.\n"]
for r in conf:
    if r["severity"]["overall_severity"] not in ("medium", "high", "critical"):
        continue
    e = r["execution"]
    D.append(f"## {r['title']}\n")
    D.append(f"`{r['fingerprint']}` · **{r['severity']['overall_severity']}** · confidence {r['confidence']['score']}\n")
    D.append(r["description"] + "\n")
    D.append(f"**Root cause.** {r['root_cause']}\n\n**Intended behavior.** {r['intended_behavior']}\n")
    D.append("### Trace\n\n" + trace_md(r) + "\n\n### Evidence\n\n" + evidence_md(r) + "\n")
    D.append(f"### Bounded local reproduction\n\n- **Dummy principal:** {e['attacker_perspective']}\n- **Native input:**\n" + "\n".join(f"  - `{p}`" for p in e["payloads"]) + "\n- **Instructions:**\n" + "\n".join(f"  {i}. {x}" for i, x in enumerate(e["instructions"], 1)) + "\n")
    D.append(f"**Observed output.** {e['observed_result']}\n\n**Invariant this proves.** {r['intended_behavior']}\n")
    D.append("### Conditions and containment\n\n" + conditions_md(r) + "\n")
    D.append(f"### Remediation and regression\n\n{r['remediation']['strategy']}\n\n{code_md(r)}\n")
    D.append(f"**Severity rationale.** Likelihood {r['severity']['likelihood']['score']}: {r['severity']['likelihood']['reason']} Impact {r['severity']['impact']['score']}: {r['severity']['impact']['reason']}\n")
open(f"{RUN}/FINDINGS-DETAIL.md", "w").write("\n".join(D) + "\n")

# ---------------- NEEDS-VALIDATION.md ----------------
N = ["# onde-server run 2 — leads needing validation\n",
     "Each entry below is source-grounded, but the fact that would decide it lies outside the repository or could not run in the audit sandbox. The entries have **no severity** and are **not confirmed vulnerabilities**. Deployment checks are read-only observations for the owner. None of them asks for audit traffic against production.\n"]
for i, r in enumerate(nv, 1):
    vp = r["validation_plan"]
    N.append(f"## N{i}. {r['title']}\n")
    N.append(f"`{r['fingerprint']}` · affected boundary: {boundary(r)}\n")
    N.append(r["description"] + "\n")
    N.append(f"**Claimed root cause.** {r['claimed_root_cause']}\n")
    N.append("### Source trace\n\n" + trace_md(r) + "\n\n### Verified evidence\n\n" + evidence_md(r) + "\n")
    N.append("### Exact blockers\n\n" + "\n".join(f"- {b}" for b in r["blockers"]) + "\n")
    if vp.get("local"):
        N.append(f"### Bounded local resolution\n\n{vp['local']}\n")
    if vp.get("deployment"):
        N.append(f"### Owner-observed deployment check\n\n{vp['deployment']}\n")
open(f"{RUN}/NEEDS-VALIDATION.md", "w").write("\n".join(N) + "\n")
print("REPORT.md", "FINDINGS-DETAIL.md", "NEEDS-VALIDATION.md", len(conf), len(nv), len(rej))
