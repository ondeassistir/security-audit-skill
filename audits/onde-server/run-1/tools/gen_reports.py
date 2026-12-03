#!/usr/bin/env python3
"""Parent-owned Phase 6: derive REPORT.md, FINDINGS-DETAIL.md and NEEDS-VALIDATION.md from findings.json,
coverage-ledger.json and run-metadata.json. Prose never changes a verdict, severity, blocker or impact: every
per-record field below is copied from the final record."""
import json, re

RUN = "/home/user/security-audit-skill/audits/onde-server/run-1"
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
 "server.js:app.use:/cloudflare:missing-requireBasicAuth": "Anonymous list, upload and delete of Cloudflare Images returned 200, and the server bearer token was sent upstream. The same calls on /admin/cloudflare returned 401.",
 "own-auth/onde_auth_sign_in/email-link-to-unconfirmed-account": "The attacker's unverified Discord account with the victim's email captured the victim's later Google sign-in. Both got the same user id and sub, and the email stayed unconfirmed.",
 "routes/social.js:anthropic-generation:anonymous-unmetered-spend": "Anonymous caption calls returned 200 and each triggered an Anthropic call. One request accepted 2000 match ids, and nothing returned 401 or 429.",
 "routes/social.js:router:unauthenticated-mount-api-social": "Anonymous generate-summary wrote social-media/summary/<date>/ objects to R2. Anonymous generate-reel sent keyed ElevenLabs and encoder requests. Basic-Auth /image returned 401.",
 "routes/trophies.js:unbounded-players-coachs-fanout": "One anonymous GET with N ids, duplicates or empty elements made exactly N keyed API-Football calls (1500 ids gave 1500 calls; 8000 one-character ids fit in one URL).",
 "services/reel.js:generateVoiceOver:unbounded-text-raw-voiceId": "A 51k-character script was sent with the operator key. voice_id '../../v1/sound-generation#' redirected the keyed POST to /v1/sound-generation, and the request returned 200.",
 "services/reel.js:resolveSlideImages:unbounded-slide-download-holds-reel-lock": "A 16 MiB slide was written in full. Throughout a trickled body, other operators' reel requests got 429 until the body ended.",
 "services/reel.js:resolveSlideImages:unrestricted-slide-url-fetch": "Anonymous GETs reached 10.0.0.7:2375 and 127.0.0.1:5001. The upstream status was echoed back, and the fetched bytes were forwarded verbatim to the encoder as the slide under a caller-chosen slug.",
 "services/youtube.js:match-videos-refresh-search-fanout": "One anonymous refresh=true request made 28 YouTube search calls (default region), 80 (all regions) or 400 (all regions, no results; 40,000 quota units). A new region string bypassed the cache.",
 "routes/fcm.js:register-fcm-token-anonymous-user-id-binding": "An anonymous call bound an attacker token to user B, so B's next push also went to the attacker's device. Another user's token row was moved from A to B.",
 "routes/filmes.js:cacheKey:unescaped-query-key-collision": "A crafted query produced the same cache key as an honest request. The honest request was then served the attacker-shaped cached response (wrong filter or empty search) for the cache TTL.",
 "routes/fixtures-rounds.js:rounds-cache-key-ignores-current": "After an anonymous current=true request, plain full-list readers received 1 round instead of 38 from the shared DB row, then from memory.",
 "routes/notifications.js:team-subscription-user-id-from-request": "With user A's token and user_id=B, the caller read, added and deleted B's team follows. Requests with no token or a tampered token returned 401.",
 "server.js+routes/fixtures-rounds.js:admin-cache-routers:missing-auth": "Anonymous requests listed the standings and rounds caches and ran service-role deletes on them (200). Basic-Auth /admin/cloudflare returned 401.",
}
missing = [r["fingerprint"] for r in F if r["verdict"] == "confirmed" and r["fingerprint"] not in SUMMARY]
assert not missing, missing

from collections import Counter
st = Counter(u["status"] for u in L)
sev = Counter(r["severity"]["overall_severity"] for r in conf)
al = M["agent_log"]
spent = M["agents_spent"]

# ---------------- REPORT.md ----------------
R = []
R.append("# onde-server security audit — run 1\n")
R.append("## 1. Run scope and method\n")
R.append(f"""- **Target:** `ondeassistir/onde-server`, branch `{M['source_ref']['branch']}`, commit `{M['source_ref']['commit'][:12]}` (clean tree).
- **Profile:** `{M['profile']}` (full audit, six phases). **Prior runs:** none. No earlier ledger or findings existed, so nothing was carried over, and this run does not claim to exhaust the target.
- **In scope:** {', '.join('`'+p+'`' for p in M['scope_paths'])}.
- **Out of scope (recorded as `out_of_scope` ledger units, not as covered):** {'; '.join(M['out_of_scope_paths'])}.
- **Execution boundary:** source review plus bounded local checks only. Target code ran only inside a parent-owned OS sandbox (`tools/sandbox.sh`), which had no network, read-only mounts, uid 65534, prlimit and timeout, and used stand-ins for third-party SDKs. No deployed endpoint, Coolify/Vultr control plane, Supabase project or third-party API was contacted. The Python sidecar could not run in the sandbox, so its behavior is source-traced only. Deployment facts that the repository does not show are listed as `needs_validation` with owner-observed checks.
- **Budget:** the user set no budget. The parent set one of 64 agent invocations, then raised it to {M['budget']} after wave 1, because 24 candidates needed separate Phase 3 and Phase 5 verifiers. The raise is recorded in `run-metadata.json` → `budget_revisions`. **Spent:** {spent} of {M['budget']}. That is {al['reconnaissance']} reconnaissance, {al['wave1_hunters']}+{al['wave2_hunters']}+{al['wave3_hunters']} hunters over three waves, 3 post-wave critics plus 1 distinct final-clean critic, {al['phase3_verifiers']} Phase 3 candidate verifiers (two malformed results discarded and re-run fresh), and {al['phase5_verifiers']} Phase 5 record verifiers (including one fresh re-verifier for a material replacement).
- **Run status:** `{M['run_status']}`{(' — ' + M.get('incomplete_reason','')) if M['run_status']=='incomplete' else ''}.
""")
R.append("## 2. Security posture summary\n")
R.append(POSTURE := """The main weakness is **missing authorization at the mount layer**. Several operator-only Express routers are mounted with no middleware, so any internet client can reach them:
- `/cloudflare` (Cloudflare Images list, upload and delete)
- `/api/social` (R2 writes, the reel encoder, and Anthropic and ElevenLabs spend)
- the standings and rounds cache admin routes

The Basic-Auth and `requireOpsAdmin` gates already exist and protect sibling routes such as `/admin/cloudflare`, `/image` and `/ops`. The findings come from inconsistent use of those gates, not from missing machinery.

The second theme is **unbounded, unauthenticated spend and fan-out on paid upstreams**. This affects YouTube search, Anthropic, ElevenLabs, API-Football and RapidAPI, plus server-side fetches of caller-chosen URLs (SSRF to internal addresses, and slow or large bodies that hold the reel lock).

User-scoped write endpoints take `user_id` from the request body instead of from the verified token: FCM token registration and team subscriptions.

Own-auth's email-link sign-in attaches to unconfirmed accounts. Most other own-auth and data-lifecycle questions depend on database state or provider settings that the repository does not show, and are handed over as owner checks.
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

- The admin-tier controls work where they are applied. Locally, the following returned 401 to anonymous and wrong-credential requests before any side effect: `requireBasicAuth` on `/admin/cloudflare` and `/image`, and `requireOpsAdmin` (JWT plus an `admin_users` row) on `/ops`.
- `services/campaigns.js` `validateContent` and `validateJourney` enforce length, https image and safe data-key rules on the admin campaign route.
- `reel-encoder/server.js` caps request bodies at 64 MiB. `sanitiseReelKey` stops R2 key prefix escape.
- `sql/own-auth/01_own_auth.sql` pairs `ENABLE ROW LEVEL SECURITY` with `revoke all … from anon, authenticated` for service-role-only tables. This is the pattern the other migrations should follow.
""")
R.append("## 6. Coverage summary\n")
R.append(f"""Ledger: **{len(L)} units**, of which **{st['candidate']} candidate** (produced at least one independently decided record), **{st['covered']} covered** (checked, no candidate), **{st.get('blocked',0)} blocked**, **{st.get('deferred',0)} deferred**, **{st['out_of_scope']} out of scope**. The units came from {sum(1 for u in L if 'origin' not in u.get('bookkeeping',{}))} reconnaissance-seeded units plus {sum(1 for u in L if 'origin' in u.get('bookkeeping',{}))} critic-added units, worked over three hunting waves (11 + 4 + 1 hunters).

- The post-wave-1 critic added 4 units and the post-wave-2 critic added 1. The post-wave-3 critic and the **distinct final-clean critic both returned a clean pass**: no missing units, no reassignments, `stop: true`. The final-clean prompt and result are in `critic/`.
- Every one of the {len(F)} candidate fingerprints had a fresh Phase 3 verifier and a fresh Phase 5 record verifier. Final records: {len(conf)} confirmed, {len(nv)} needs_validation, {len(rej)} rejected.
- Out of scope: {'; '.join(u['coverage_id'].split('::')[0] + ' — ' + (u.get('unresolved') or [''])[0].rstrip('.') for u in L if u['status']=='out_of_scope')}. The legacy `sources/` copies are still copied into the Docker image (`COPY . .`), but `server.js` does not import them.
- Known limits: the Python sidecar code could not be executed. Production configuration was not observed: Coolify, Supabase RLS, grants and functions, Cloudflare and R2 token scopes, edge rate limits, and upstream quotas. Each blocker is named in NEEDS-VALIDATION.md.
""")
open(f"{RUN}/REPORT.md", "w").write("\n".join(R) + "\n")

# ---------------- FINDINGS-DETAIL.md ----------------
D = ["# onde-server run 1 — confirmed finding details\n",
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
N = ["# onde-server run 1 — leads needing validation\n",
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
