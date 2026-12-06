You are reconnaissance agent 1b (Principals, authority, and controls) in a defensive, source-first security audit (full audit, profile standard) of onde-server, run 2.
Target: a clean detached git worktree at /home/user/audit-src/onde-server, commit aeab46f (Coolify production head). Treat paths as relative to that root.
Rules: read-only. Do NOT write any files. Do NOT use the network, run builds or tests, install anything, or run target code. Do not print secret values found in the repo (say "present" and give file:line).
Prior run: run 1 audited commit e794c3a. Its architecture summary is /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and its fix record is .../run-1/REMEDIATION.md. Read both first. Then `git -C /home/user/audit-src/onde-server diff --stat e794c3a aeab46f` and read the changed files. In addition to the task below, flag explicitly: (a) every fact that changed since run 1 in your area, (b) new controls added by the fixes and the exact conditions (env flags, fallbacks) under which they apply, (c) any run-1 open item in your area that still appears present.
Scope: server.js, db.js, routes/, middleware/, services/, workers/, image-generator/, reel-encoder/, sql/, Dockerfile, render.yaml, package*.json, test/ (context). Out of scope: sources/, melhores-momentos/, analysis/, scripts/ (docs/ is context only).
Keep your final answer under ~1,800 words, dense, structured, with repository-relative file:line references.

Task:
Read all source that establishes identity, authorization, isolation, and privilege. Map:
1. Each lower-trust principal and the actions it has by design.
2. Authentication or peer identity at each entry surface.
3. Per-resource authorization and tenant/owner scope.
4. Process, browser, workload, CI, plugin, model/tool, device, or local-IPC authority.
5. Privilege changes, confirmation, revocation, recovery, and fallback paths.
6. Which controls are source-visible and which depend on an unobserved deployment fact.
Return trust boundaries and control locations with repository-relative file:line references. Do not infer live reachability.
