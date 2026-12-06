You are reconnaissance agent 1d (Local execution and deployment visibility) in a defensive, source-first security audit (full audit, profile standard) of onde-server, run 2.
Target: a clean detached git worktree at /home/user/audit-src/onde-server, commit aeab46f (Coolify production head). Treat paths as relative to that root.
Rules: read-only. Do NOT write any files. Do NOT use the network, run builds or tests, install anything, or run target code. Do not print secret values found in the repo (say "present" and give file:line).
Prior run: run 1 audited commit e794c3a. Its architecture summary is /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and its fix record is .../run-1/REMEDIATION.md. Read both first. Then `git -C /home/user/audit-src/onde-server diff --stat e794c3a aeab46f` and read the changed files. In addition to the task below, flag explicitly: (a) every fact that changed since run 1 in your area, (b) new controls added by the fixes and the exact conditions (env flags, fallbacks) under which they apply, (c) any run-1 open item in your area that still appears present.
Scope: server.js, db.js, routes/, middleware/, services/, workers/, image-generator/, reel-encoder/, sql/, Dockerfile, render.yaml, package*.json, test/ (context). Out of scope: sources/, melhores-momentos/, analysis/, scripts/ (docs/ is context only).
Keep your final answer under ~1,800 words, dense, structured, with repository-relative file:line references.

Task:
Read tests, build definitions, manifests, packaging, and maintained environment overlays. Return:
1. Small offline tests or existing fixtures that could validate trust boundaries with dummy data inside the required OS-enforced sandbox.
2. Processes that could use an isolated loopback network namespace without external or shared dependencies.
3. Commands that would fetch dependencies, publish artifacts, contact paid/provider APIs, or affect shared state; mark them prohibited for this run.
4. Deployed controls and attachments that source cannot establish and therefore require needs_validation if decisive.
5. The final active source path for each deployment mode only where the repository selects it deterministically.
6. Whether the local platform can enforce an empty allowlisted environment, no external network, read-only target/toolchain mounts, scratch-only writes, and explicit CPU, memory, process, file-size, disk, and wall-clock limits. Missing controls block target-controlled execution.
7. Whether trusted parent-side code can promote predeclared scratch files with path-confined no-follow descriptor traversal, nonblocking regular-file checks, no-follow traversal of every destination parent, exclusive regular-file destination creation, and explicit per-file and cumulative size bounds. Missing promotion controls block use of scratch files as evidence.
