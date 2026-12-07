#!/usr/bin/env python3
"""Parent-owned Phase 6: derive REPORT.md, FINDINGS-DETAIL.md and NEEDS-VALIDATION.md from findings.json,
coverage-ledger.json and run-metadata.json. Prose never changes a verdict, severity, blocker or impact: every
per-record field below is copied from the final record."""
import json, re

RUN = "/home/user/security-audit-skill/audits/app/run-1"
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
SUMMARY = {}  # no confirmed records in this source-only run
missing = [r["fingerprint"] for r in F if r["verdict"] == "confirmed" and r["fingerprint"] not in SUMMARY]
assert not missing, missing

from collections import Counter
st = Counter(u["status"] for u in L)
sev = Counter(r["severity"]["overall_severity"] for r in conf)
al = M["agent_log"]
spent = sum(al.values())

# ---------------- REPORT.md ----------------
R = []
R.append("# Onde Android app security audit — run 1\n")
R.append("## 1. Run scope and method\n")
R.append(f"""- **Target:** `ondeassistir/app` (phone/TV app, Wear module and build files), branch `{M['source_ref']['branch']}`, commit `{M['source_ref']['commit'][:12]}` (clean tree). {M['source_ref']['note']}
- **Profile:** `{M['profile']}` (full audit, six phases). **Prior runs:** none for this repository, so this is the first full audit. The backend findings live in `audits/onde-server/run-1` and `run-2`, and this run cross-references them.
- **In scope:** {'; '.join('`'+p+'`' for p in M['scope_paths'])}.
- **Out of scope (recorded as `out_of_scope` ledger units, not as covered):** {'; '.join(M['out_of_scope_paths'])}.
- **Execution boundary:** source review only. The container has no Android SDK, Gradle or Robolectric caches, and fetching them was not allowed, so no app code, unit test or build ran. No device, emulator, deployed endpoint, Supabase project or Firebase project was contacted. Every decisive runtime fact was therefore recorded as `needs_validation`, with a JVM unit test or device check that would settle it. That is why this run has no confirmed findings. It is not evidence that the leads are false.
- **Budget:** {M['budget']} agent invocations (accepted with "Standard, both"). **Spent:** {sum(M['agent_log'].values())}. That is {M['agent_log']['reconnaissance']} reconnaissance, {M['agent_log']['wave1_hunters']} hunters in one wave, 1 post-wave critic plus 1 distinct final-clean critic, {M['agent_log']['phase3_verifiers']} Phase 3 candidate verifiers and {M['agent_log']['phase5_verifiers']} Phase 5 record verifiers.
- **Run status:** `{M['run_status']}`.
""")
R.append("## 2. Security posture summary\n")
R.append("""The app's weak area is the **browser-to-app sign-in hand-off**. Supabase browser sign-in and password-reset links use the implicit flow without PKCE, and they return bearer access and refresh tokens to the unclaimed `ondeassistir://` custom scheme. Another installed app can register the same scheme and receive them. In the other direction, `NativeAuthCallback` adopts whatever session arrives on `ondeassistir://callback` without checking that this device started the flow. A web page or app can therefore sign the device into an attacker-controlled account (login CSRF).

The exported `MainActivity` copies caller extras into `PhoneActivity`. That lets another app set `EXTRA_RECOVERY` and open the password sheet that skips the current-password check, on whatever account is signed in.

Sign-out has two gaps. The device's FCM token stays bound to the signed-out user, so that user's pushes keep arriving. If the access token had already expired, the Supabase refresh token is never revoked.

Campaign push custom keys can overwrite the vetted link extra. The server's `validateContent` rejects dotted keys, which probably blocks this today, so treat it mainly as hardening.

Everything else that was checked held up: cleartext policy, the widget and FileProvider surfaces, Wear IPC, PostgREST filter building, WebView video players, local storage and build/supply chain.
""")
R.append("## 3. Confirmed findings\n")
if not conf:
    R.append("None. Nothing could be executed in this source-only run, so no lead could be shown to break a boundary. The six leads below are unconfirmed, not cleared.\n")
else:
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
R.append("## 6. Coverage summary\n")
R.append(f"""Ledger: **{len(L)} units**: **{st['candidate']} candidate** (produced at least one independently decided record), **{st['covered']} covered** (checked, no candidate), **{st.get('blocked',0)} blocked**, **{st.get('deferred',0)} deferred**, **{st['out_of_scope']} out of scope**. The units were seeded by reconnaissance and worked in one hunting wave of {M['agent_log']['wave1_hunters']} hunters.

- The post-wave-1 critic and the **distinct final-clean critic both returned a clean pass**: no missing units, no reassignments, `stop: true`. One hunter proposed a Wear `ChannelLauncher` unit, which was not added because an existing unit already owns it. Prompts and results are in `critic/`.
- All {len(F)} candidate fingerprints had a fresh Phase 3 verifier and a fresh Phase 5 record verifier. Phase 5 verified 5 records unchanged and made one non-material wording correction. Final records: {len(conf)} confirmed, {len(nv)} needs_validation, {len(rej)} rejected.
- Known limits: nothing could be executed (no SDK or build). Not observed: the Supabase Auth settings (flow type, redirect allow-list, session time-box and refresh-token rotation), Firebase project configuration, Play signing and App Links verification. Each blocker is named in NEEDS-VALIDATION.md.
""")
open(f"{RUN}/REPORT.md", "w").write("\n".join(R) + "\n")

# ---------------- FINDINGS-DETAIL.md ----------------
D = ["# Onde Android app run 1 — confirmed finding details\n",
     "This file covers each confirmed record of medium severity or higher, copied from `findings.json`. This run was source-only and has no confirmed records, so this file has no entries.\n"]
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
N = ["# Onde Android app run 1 — leads needing validation\n",
     "Each entry below is source-grounded, but the fact that would decide it lies outside the repository or could not be executed in this source-only run (no Android SDK). The entries have **no severity** and are **not confirmed vulnerabilities**. Deployment checks are read-only observations for the owner. None of them asks for audit traffic against production.\n"]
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
