#!/usr/bin/env python3
"""Parent-owned: extract an agent's final JSON object from its transcript into results/<name>.json.
Usage: extract_result.py <transcript-path> <name>. Prints only a short status, never the content.
A result that is not exactly one JSON object (no surrounding prose) is rejected, per the skill."""
import json, sys, os
RUN = "/home/user/security-audit-skill/audits/onde-server/run-1"
path, name = sys.argv[1], sys.argv[2]
text = None
for line in reversed(open(path).read().splitlines()):
    try:
        ev = json.loads(line)
    except Exception:
        continue
    m = ev.get("message")
    if ev.get("type") == "assistant" and isinstance(m, dict) and isinstance(m.get("content"), list):
        t = "".join(x.get("text", "") for x in m["content"] if x.get("type") == "text").strip()
        if t:
            text = t; break
if text is None:
    sys.exit("no final text")
s = text
if s.startswith("```"):
    print("WARN: fenced result (stripping fence)")
    s = s.split("\n", 1)[1].rsplit("```", 1)[0].strip()
try:
    obj = json.loads(s)
except Exception as e:
    os.makedirs(f"{RUN}/results/rejected", exist_ok=True)
    open(f"{RUN}/results/rejected/{name}.txt", "w").write(text)
    sys.exit(f"MALFORMED (not a single JSON object): {e}")
os.makedirs(f"{RUN}/results", exist_ok=True)
json.dump(obj, open(f"{RUN}/results/{name}.json", "w"), indent=2, ensure_ascii=False)
print(f"saved results/{name}.json ({len(s)} chars)")
