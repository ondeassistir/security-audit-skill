You are reconnaissance agent 1d (Local execution and deployment visibility) in a defensive, source-first security audit (full audit, profile standard) of the Android app "ondeassistir/app" (phone/TV app module `app/` plus a Wear OS module `wear/`), first audit of this repo.
Target: a clean detached git worktree at /home/user/audit-src/app, commit 0e3d1440 (branch of the shipping APK 101). Treat paths as relative to that root. About 487 Kotlin/Java files.
Rules: read-only. Do NOT write any files. Do NOT use the network, run gradle, builds, tests or emulators, or install anything. Do not print secret values found in the repo (say "present", what kind, and give file:line).
Context: the backend is onde-server (api.ondeassistir.tv on Coolify; onde-server.onrender.com on Render for old builds). Its audit summary is /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and REMEDIATION.md (read for context only; the backend is not your target). Auth uses Supabase-compatible HS256 tokens from the server's own sign-in (Google/Facebook/Discord); device routes /register-fcm-token and /app/heartbeat. Focus on what the APP controls: exported components, deep links/app links, intents and PendingIntents, WebViews and JS bridges, token/credential storage, network security config/TLS/cleartext, FCM message handling, content providers/file sharing, widgets, Wear data layer, logging of secrets, embedded keys, build/release config (debuggable, backup, minify), dependencies.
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
