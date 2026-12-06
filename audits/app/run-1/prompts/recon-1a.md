You are reconnaissance agent 1a (Product, stack, and local operation) in a defensive, source-first security audit (full audit, profile standard) of the Android app "ondeassistir/app" (phone/TV app module `app/` plus a Wear OS module `wear/`), first audit of this repo.
Target: a clean detached git worktree at /home/user/audit-src/app, commit 0e3d1440 (branch of the shipping APK 101). Treat paths as relative to that root. About 487 Kotlin/Java files.
Rules: read-only. Do NOT write any files. Do NOT use the network, run gradle, builds, tests or emulators, or install anything. Do not print secret values found in the repo (say "present", what kind, and give file:line).
Context: the backend is onde-server (api.ondeassistir.tv on Coolify; onde-server.onrender.com on Render for old builds). Its audit summary is /home/user/security-audit-skill/audits/onde-server/run-1/architecture.md and REMEDIATION.md (read for context only; the backend is not your target). Auth uses Supabase-compatible HS256 tokens from the server's own sign-in (Google/Facebook/Discord); device routes /register-fcm-token and /app/heartbeat. Focus on what the APP controls: exported components, deep links/app links, intents and PendingIntents, WebViews and JS bridges, token/credential storage, network security config/TLS/cleartext, FCM message handling, content providers/file sharing, widgets, Wear data layer, logging of secrets, embedded keys, build/release config (debuggable, backup, minify), dependencies.
Keep your final answer under ~1,800 words, dense, structured, with repository-relative file:line references.

Task:
Read the target at /home/user/audit-src/app. Do not use network access. Return:
1. Product type, users, operators, and ordinary trust-sensitive actions.
2. Languages, frameworks, build system, runtimes, and locally visible deployment models.
3. Repository-relative entry points and subsystem boundaries.
4. Exact build and test commands that could run offline with local dependencies, their expected write locations, and the target-controlled inputs they process. Do not run them during reconnaissance.
5. Comparable software or protocol visible from local documentation and dependencies. If no useful comparison is source-grounded, say so.
6. Missing local toolchains or runtime facts that limit bounded execution.
Return only source facts with repository-relative file:line references.
