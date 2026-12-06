You are reconnaissance agent 1a (Product, stack, and local operation) in a defensive, source-first security audit (full audit, profile standard) of onde-server, run 2.
Target: a clean detached git worktree at /home/user/audit-src/onde-server, commit aeab46f (Coolify production head). Treat paths as relative to that root.
Rules: read-only. Do NOT write any files. Do NOT use the network, run builds or tests, install anything, or run target code. Do not print secret values found in the repo (say "present" and give file:line).
Prior run: run 1 audited commit e794c3a. Its architecture summary is /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and its fix record is .../run-1/REMEDIATION.md. Read both first. Then `git -C /home/user/audit-src/onde-server diff --stat e794c3a aeab46f` and read the changed files. In addition to the task below, flag explicitly: (a) every fact that changed since run 1 in your area, (b) new controls added by the fixes and the exact conditions (env flags, fallbacks) under which they apply, (c) any run-1 open item in your area that still appears present.
Scope: server.js, db.js, routes/, middleware/, services/, workers/, image-generator/, reel-encoder/, sql/, Dockerfile, render.yaml, package*.json, test/ (context). Out of scope: sources/, melhores-momentos/, analysis/, scripts/ (docs/ is context only).
Keep your final answer under ~1,800 words, dense, structured, with repository-relative file:line references.

Task:
Read the target at /home/user/audit-src/onde-server. Do not use network access. Return:
1. Product type, users, operators, and ordinary trust-sensitive actions.
2. Languages, frameworks, build system, runtimes, and locally visible deployment models.
3. Repository-relative entry points and subsystem boundaries.
4. Exact build and test commands that could run offline with local dependencies, their expected write locations, and the target-controlled inputs they process. Do not run them during reconnaissance.
5. Comparable software or protocol visible from local documentation and dependencies. If no useful comparison is source-grounded, say so.
6. Missing local toolchains or runtime facts that limit bounded execution.
Return only source facts with repository-relative file:line references.
