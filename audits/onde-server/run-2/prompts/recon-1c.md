You are reconnaissance agent 1c (Entry surfaces, copies, and sinks) in a defensive, source-first security audit (full audit, profile standard) of onde-server, run 2.
Target: a clean detached git worktree at /home/user/audit-src/onde-server, commit aeab46f (Coolify production head). Treat paths as relative to that root.
Rules: read-only. Do NOT write any files. Do NOT use the network, run builds or tests, install anything, or run target code. Do not print secret values found in the repo (say "present" and give file:line).
Prior run: run 1 audited commit e794c3a. Its architecture summary is /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and its fix record is .../run-1/REMEDIATION.md. Read both first. Then `git -C /home/user/audit-src/onde-server diff --stat e794c3a aeab46f` and read the changed files. In addition to the task below, flag explicitly: (a) every fact that changed since run 1 in your area, (b) new controls added by the fixes and the exact conditions (env flags, fallbacks) under which they apply, (c) any run-1 open item in your area that still appears present.
Scope: server.js, db.js, routes/, middleware/, services/, workers/, image-generator/, reel-encoder/, sql/, Dockerfile, render.yaml, package*.json, test/ (context). Out of scope: sources/, melhores-momentos/, analysis/, scripts/ (docs/ is context only).
Keep your final answer under ~1,800 words, dense, structured, with repository-relative file:line references.

Task:
Inventory every source-visible place external or lower-trust input enters:
- HTTP/browser, RPC/message/protocol, files/archive/document, CLI/env/config, plugins/dependencies/CI, cloud events/IAM selectors, model context/tool arguments, mobile/deep-link/webview, and local IPC.
For each surface, follow major transformations, stored or derived copies, and security-relevant sinks. Record source-visible limits and parallel paths to the same effect.
Return repository-relative paths and line numbers. Be complete, but do not execute or send inputs.
