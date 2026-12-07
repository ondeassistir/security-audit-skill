#!/usr/bin/env python3
"""Parent-owned: assemble verbatim hunter prompts from skill files + ledger."""
import json, re, sys, os

SKILL = "/home/user/security-audit-skill/skills/security-audit"
RUN = "/home/user/security-audit-skill/audits/onde-server/run-2"

def read(p): return open(p, encoding="utf-8").read()

def fenced_after(text, heading):
    i = text.index(heading)
    m = re.search(r"```(?:text|json)?\n(.*?)\n```", text[i:], re.S)
    return m.group(1)

def section(text, title):
    """'## <title>...' section up to next '## ' heading."""
    m = re.search(r"^## " + re.escape(title) + r".*?$(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not m: raise KeyError(title)
    return m.group(0).rstrip()

def bold_block(text, name):
    m = re.search(r"^\*\*" + re.escape(name) + r"\*\*.*?(?=^\*\*[^*\n]+\*\*|^## |^#### |\Z)", text, re.S | re.M)
    if not m: raise KeyError(name)
    return m.group(0).rstrip()

def block(ref):
    f, name = ref.split("#", 1)
    t = read(f"{SKILL}/{f}")
    if name in ("Core discipline", "Universal moves", "Validation rules"):
        return section(t, name)
    return bold_block(t, name)

hunting = read(f"{SKILL}/HUNTING.md")
METHOD = fenced_after(hunting, "#### Core hunting method")
PROMO = fenced_after(hunting, "#### Promotion procedure")
RULES = fenced_after(hunting, "#### Core validation rules")
RESULT = fenced_after(hunting, "## Structured hunter result")
res_i = hunting.index("## Structured hunter result")
RESULT_RULES = hunting[res_i:hunting.index("## Parent consolidation")].split("```", 2)[2].strip()
schema = json.loads(read(f"{SKILL}/report-schema.json"))
BR = {b["properties"]["verdict"]["const"]: b for b in schema["items"]["oneOf"]}
ARCH = read(f"{RUN}/architecture.md")
ledger = json.load(open(f"{RUN}/coverage-ledger.json"))
byid = {u["coverage_id"]: u for u in ledger}

SANDBOX_NOTE = f"""## Local execution facility (parent-approved OS-enforced sandbox)
`node_modules` is absent and must not be installed. The parent provides a sandbox runner that enforces every
required control (fresh network namespace with no external route, private mount namespace with the target and
run directory read-only, target-process writes limited to a 64 MiB tmpfs, uid 65534 with no_new_privs, empty
environment from an allowlist, prlimit CPU 60s / AS 2 GiB / NPROC 128 / FSIZE 20 MiB / NOFILE 512, timeout 90s).
It preloads parent-owned stand-ins ({RUN}/tools/stubs/) for express, @supabase/supabase-js, axios, firebase-admin,
@anthropic-ai/sdk, @aws-sdk/client-s3, cors, dotenv, ffmpeg-static, minimist and jose (jose stand-in = HS256-only
reimplementation with node:crypto; createRemoteJWKSet always fails). Read the stub sources before relying on them.

How to use it:
1. Write a harness ESM file (name matching ^[A-Za-z0-9][A-Za-z0-9._-]*\\.mjs$) into YOUR scratch dir.
2. In the harness set any dummy env in process.env BEFORE importing target code, then e.g.
   `await import('/home/user/audit-src/onde-server/server.js'); const app = globalThis.__expressApps[0];`
   `const r = await app.dispatch('DELETE', '/admin/standings/purge/all', {{ headers: {{}}, body: {{}} }});`
   `console.log(r.status, JSON.stringify(r.body)); console.log(JSON.stringify(globalThis.__calls));`
   app.listen is a no-op recorder (no socket, no workers). globalThis.__calls records supabase (table + method
   chain), axios, fetch (url + method), s3 (command + input), fcm and anthropic calls. You may shape results with
   globalThis.__supabaseResult = (call) => ({{data, error}}), globalThis.__fetchResult = (url, opts) => ({{status, body}}),
   globalThis.__axiosResult = (cfg) => ({{status, data}}). End with process.exit(0).
   Pure modules can also be imported directly (e.g. services/*.js) and zero-dependency tests run as harnesses.
3. Run: `{RUN}/tools/sandbox.sh <your-agent-id> <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/<your-agent-id>/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.
"""

def build(agent, unit_ids, peers):
    units = [byid[i] for i in unit_ids]
    parts = []
    parts.append("You are a security hunter in a defensive, source-first audit of the onde-server repository at /home/user/audit-src/onde-server (commit aeab46f). "
                 "Your goal is to find source-grounded security invariant failures in your assigned coverage units, and you must return exactly one JSON object matching the structured-result contract at the end of this prompt.")
    parts.append("# architecture.md (verbatim)\n\n" + ARCH)
    amap = []
    for u in units:
        amap.append({k: u[k] for k in ["coverage_id", "surface", "boundary", "subsystem", "attack_class", "starting_paths", "ordinary_attack_class_block", "selected_companion_blocks", "excluded_blocks"]})
    parts.append("# Assigned coverage units and assignment block maps (from coverage-ledger.json)\n\n```json\n" + json.dumps(amap, indent=2, ensure_ascii=False) + "\n```")
    seen = []
    for u in units:
        for ref in ([u["ordinary_attack_class_block"]] if u["ordinary_attack_class_block"] else []) + u["selected_companion_blocks"]:
            if ref not in seen: seen.append(ref)
    parts.append("# Selected attack-class blocks (verbatim)\n\n" + "\n\n".join(f"### {r}\n\n{block(r)}" for r in seen))
    excl = []
    for u in units:
        for e in u["excluded_blocks"]:
            if e not in excl: excl.append(e)
    parts.append("# Excluded blocks\n\n" + "\n".join(f"- {e['block']}: {e['reason']}" for e in excl))
    parts.append("# Core hunting method\n\n```text\n" + METHOD + "\n```\n\n```text\n" + PROMO + "\n```")
    parts.append("# Core validation rules\n\n```text\n" + RULES + "\n```")
    PF = {f["fingerprint"]: f for f in json.load(open("/home/user/security-audit-skill/audits/onde-server/run-1/findings.json"))}
    prior_lines = []
    for u in units:
        for fp in u.get("prior_fingerprints", []):
            f = PF.get(fp)
            if not f: continue
            bl = "; ".join(b.get("reason", b.get("blocker", "")) if isinstance(b, dict) else str(b) for b in f.get("blockers", []))[:400]
            prior_lines.append(f"- [{f['verdict']}] `{fp}`: {f['title']}" + (f"\n  - run-1 blocker: {bl}" if bl else ""))
    parts.append("# Prior run (run 1 at e794c3a) and revalidation duty\n\n"
        "Run 1 produced the records below in your units. Fixes landed in commits 57cb70e..aeab46f; some of these records' source changed and some did not (check with git -C /home/user/audit-src/onde-server diff e794c3a aeab46f -- <path>). "
        "None is carried as same-source confirmed, so none is excluded from your hunt. For each: (1) check whether the fix in current source actually closes the root cause, "
        "including bypasses, alternate routes to the same sink, env-conditional fallbacks and the exact conditions under which the new control applies; "
        "(2) if the root cause still holds at aeab46f, report it again as a current candidate with current file:line evidence (same fingerprint string is fine if the root cause is the same); "
        "(3) if it is closed, record the source check that shows it in local_checks/reviewed_paths and do not report it. Prior needs_validation records are priority input, not proof.\n"
        "Deployment claims from the owner's remediation log (audits/onde-server/run-1/REMEDIATION.md) are unobserved deployment facts: Basic Auth vars reportedly removed on both servers; DEVICE_ROUTES_REQUIRE_AUTH not yet set; TRUST_CF_CONNECTING_IP not set; R2_PUBLIC_BASE_URL unset; Coolify runs DISABLE_WORKERS=true; Render runs an older partial port. Never assume them as proof; if decisive, use needs_validation.\n\n"
        + ("\n".join(prior_lines) if prior_lines else "- (no run-1 records in these units; new surface)"))
    parts.append("# Exclusions and peers\n\nCarried same-source prior confirmed exclusions: none (every prior confirmed record's source changed).\n\nPeer-owned current coverage IDs (do not duplicate; report cross-boundary leads under `uncovered` only if no peer unit covers them):\n" + "\n".join(f"- {p}" for p in peers))
    parts.append(f"# Your agent identity, paths and result contract\n\n- agent_id: `{agent}`\n- scratch (only place you may write): {RUN}/agents/{agent}/scratch/\n- artifacts (parent-owned, never write): {RUN}/agents/{agent}/artifacts/\n- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.\n- Do not modify target source, other agents' directories, or any shared run file. Do not install packages. Do not use the network.\n\n"
                 + SANDBOX_NOTE + "\n## Structured hunter result\n\n```json\n" + RESULT + "\n```\n\n" + RESULT_RULES
                 + "\n\n### `confirmed` branch of report-schema.json (verbatim)\n\n```json\n" + json.dumps(BR["confirmed"], indent=2)
                 + "\n```\n\n### `needs_validation` branch of report-schema.json (verbatim)\n\n```json\n" + json.dumps(BR["needs_validation"], indent=2) + "\n```\n\n"
                 + "Final answer: exactly one JSON object, no surrounding prose, no markdown fence.")
    return "\n\n".join(parts) + "\n"

if __name__ == "__main__":
    plan = json.load(open(sys.argv[1]))  # {agent: [coverage_ids]}
    allids = [i for ids in plan.values() for i in ids]
    for agent, ids in plan.items():
        d = f"{RUN}/agents/{agent}"
        os.makedirs(f"{d}/scratch", exist_ok=True); os.makedirs(f"{d}/artifacts", exist_ok=True)
        os.makedirs(f"{RUN}/prompts", exist_ok=True)
        peers = sorted(u["coverage_id"] for u in ledger if u["coverage_id"] not in ids and u["status"] != "out_of_scope")
        p = build(agent, ids, peers)
        import glob
        fps = sorted({c["fingerprint"] for f in glob.glob(f"{RUN}/candidates/*.json") for c in json.load(open(f))})
        if fps:
            p = p.replace("# Your agent identity, paths and result contract",
                          "# Root causes already proposed by earlier hunters (do not re-propose; report only distinct root causes)\n\n"
                          + "\n".join(f"- {x}" for x in fps) + "\n\n# Your agent identity, paths and result contract", 1)
        open(f"{RUN}/prompts/{agent}.md", "w").write(p)
        print(agent, len(p), "chars")
