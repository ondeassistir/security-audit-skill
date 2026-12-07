#!/usr/bin/env python3
"""Parent-owned: assemble verbatim hunter prompts from skill files + ledger."""
import json, re, sys, os

SKILL = "/home/user/security-audit-skill/skills/security-audit"
RUN = "/home/user/security-audit-skill/audits/app/run-1"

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

SANDBOX_NOTE = """## Local execution: not available this run
No Android SDK, Gradle caches or Robolectric jars exist on this machine, and fetching them is prohibited. Do not run gradle,
gradlew, java, kotlinc, adb, emulators, or any target code; do not use the network. This is a source-only review.
Every check you report must use method "source" with artifact null (you may read the committed release AABs under app/release/
as zip listings with unzip -l / unzip -p into memory only, which is not target execution; still report them as method "source").
Where a decisive fact needs a running device, the server, Supabase RLS state, Remote Config values, Firebase/Play settings, or
assetlinks.json, record needs_validation with the exact blocker instead of guessing.
"""

def build(agent, unit_ids, peers):
    units = [byid[i] for i in unit_ids]
    parts = []
    parts.append("You are a security hunter in a defensive, source-first audit of the Android app repository ondeassistir/app at /home/user/audit-src/app (commit 0e3d1440, branch of the shipping APK 101). Source paths are relative to that root. "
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
    parts.append("# Context\n\nThe app's backend is onde-server (audited separately; see /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and REMEDIATION.md for context only). "
        "Server-side behaviour (route auth, DEVICE_ROUTES_REQUIRE_AUTH, RLS policies actually applied, GoTrue redirect allowlist, Firebase send-credential custody) is an unobserved deployment fact from this repo: never assume it as proof either way; if decisive, use needs_validation. "
        "An app-side finding must stand on what the app itself does with lower-trust input (another app, a web page, a push, a paired watch, a network attacker where cleartext is used, or data from the backend).")
    parts.append("# Exclusions and peers\n\nCarried same-source prior confirmed exclusions: none (first run for this repository).\n\nPeer-owned current coverage IDs (do not duplicate; report cross-boundary leads under `uncovered` only if no peer unit covers them):\n" + "\n".join(f"- {p}" for p in peers))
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
