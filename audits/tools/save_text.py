#!/usr/bin/env python3
"""Save an agent's final text answer from its transcript to <out>. Prints only status."""
import json, sys
path, out = sys.argv[1], sys.argv[2]
text=None
for line in reversed(open(path).read().splitlines()):
    try: ev=json.loads(line)
    except Exception: continue
    m=ev.get("message")
    if ev.get("type")=="assistant" and isinstance(m,dict) and isinstance(m.get("content"),list):
        t="".join(x.get("text","") for x in m["content"] if x.get("type")=="text").strip()
        if t: text=t; break
if not text: sys.exit("no text")
open(out,"w").write(text+"\n"); print("saved",out,len(text))
