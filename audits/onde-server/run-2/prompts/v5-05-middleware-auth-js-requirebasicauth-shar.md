You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the onde-server repository at /home/user/audit-src/onde-server (commit aeab46f). You did not hunt this candidate, did not perform its Phase 3 validation, and did not write this record. Check the structured record below against the current source with fresh eyes; do not rely on any hunter write-up.

# Phase 5 contract (verbatim from VALIDATION-AND-REPORTING.md)

### Phase 5: Verify the final records with fresh eyes

Launch one fresh `research` verifier per final `confirmed` and `needs_validation` record, in parallel. This verifier checks the structured record, not the hunter write-up, and remains inside source/local boundaries.

In a `quick` run, Phase 3 and Phase 5 merge: the Phase 3 verifier also performs these record checks and returns the final schema-shaped record, so each candidate gets one fresh independent reviewer instead of two. Every other profile keeps the two passes separate. Never skip independent review of a `confirmed` record in any profile.

For `confirmed`, require it to check:

1. Every repository-relative trace/evidence path, line, scope, and described operation.
2. Real entry interface and exact local input shape.
3. Every condition, parser/policy step, source-visible preventing layer, and observed local result.
4. Affected principal/resource and demonstrated impact.
5. Severity separation: realistic likelihood, demonstrated impact, overall no greater than impact.
6. Remediation strategy and any `code_changes`, including whether the fix enforces the invariant without merely moving trust.

For `needs_validation`, require it to check:

1. The source path is real and supports only the `claimed_root_cause` stated.
2. Every listed blocker is decisive and not already answerable locally.
3. The candidate names a boundary and a possible concrete result rather than a generic concern.
4. At least one validation-plan field is present and exact. `local` uses a bounded fixture; `deployment` asks an owner to observe a configuration, identity, route, policy, or runtime fact. Do not invent a plan for an inapplicable context, and never send audit traffic to a deployment.
5. The fingerprint matches prior/current records for the same root cause.

Each verifier returns exactly one JSON object: `{"decision":"verified","fingerprint":"..."}` or `{"decision":"replace","reason":"...","record":{...}}`, with no surrounding prose. A replacement record must match its `confirmed`, `needs_validation`, or `rejected` schema branch. Treat a malformed or prose-wrapped Phase 5 result the same way as in Phase 3: discard it without repairing it and re-run with a fresh verifier when the budget permits.

Do not apply a Phase 5 replacement as final when it promotes a record to a stronger verdict, including any promotion to `confirmed`, or materially changes the root cause, trace, execution input or observed result, demonstrated impact, or severity. Give that complete replacement to a new independent verifier that did not hunt, perform Phase 3 validation, or propose the Phase 5 replacement. The new verifier rechecks the current source and independently reproduces any decisive local result under the execution boundary, then returns `verified` or another replacement. Apply a material replacement only after this fresh verification. If another material replacement results, repeat with a fresh verifier. If budget or independence is unavailable, remove the disputed record from `findings.json`, keep its ledger unit as an unresolved candidate, and set `run_status: "incomplete"` with an exact `incomplete_reason`. Non-material wording or repository-line corrections may be applied directly when they do not change meaning or evidence.

After every applied replacement, rerun both validators and update linked ledger decisions. If a final verifier identifies a separate root cause, assign a new fingerprint and send it through independent candidate validation before inclusion. Set `run_status: "complete"` only when every ledger candidate has an independent final disposition and every retained record passes Phase 5.

Do not verify only `confirmed` records. A misleading `needs_validation` handoff wastes owner time and can preserve a false premise.

Prior state: this is the final Phase 4 record.

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle",
  "title": "Shared HTTP Basic admin credential still grants full admin authority whenever HTTP_USER/HTTP_PASS are set",
  "description": "requireBasicAuth sends any Bearer header to requireOpsAdmin, which binds the token to a person in admin_users. It still accepts one shared HTTP_USER/HTTP_PASS Basic pair whenever both variables are set. That pair is not tied to admin_users and passes every requireBasicAuth and requireAdminOrApiKey route: all of /notifications/v2/* (the user explorer with every user's email, and /users/:id with raw FCM device tokens, follows, preferences and activity; campaign and journey sends), the notifications.js admin routes (including /notifications/send to tokens the caller chooses), /send-event, /send-bulk, /send-to-all, /api/notifications/campaign, /image, /admin/tools, /cloudflare, /admin/cloudflare, /admin/standings and the fixtures admin routes. Only /ops refuses Basic. The owner's comment (middleware/auth.js:108-111) says this pair used to ship in the admin's public JavaScript bundle. The in-repo legacy admin source (sources/onde-futebol-admin/src/App.jsx:34-35) does read VITE_API_USER/VITE_API_PASS into client code. render.yaml still declares HTTP_USER/HTTP_PASS for the Render service. The verifier ran the real server.js routes in the sandbox with dummy values (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt). With the pair unset, Basic returned 401. With HTTP_USER=dummyuser and HTTP_PASS=dummypass, the Basic header alone returned 200 on POST /send-to-all, which made one sendEachForMulticast to every audience token [tok-a, tok-b]. It also returned 200 on GET /notifications/v2/users (dummy email) and on GET /notifications/v2/users/u-a (FCM token tok-a), with no admin_users lookup. No auth and a wrong password returned 401, and Basic on /ops/overview returned 401. The owner reports the pair was removed from both servers, but this audit has not observed that. If it is still set on either deployment with the leaked value or any value an outsider holds, that person has full non-ops admin authority: push to every device and export user PII.",
  "claimed_root_cause": "hasValidBasicAuth (middleware/auth.js:135-141) accepts a static shared credential from the environment as full admin authority, with no principal, admin_users binding, expiry or revocation. The only thing that turns it off is the deployment leaving HTTP_USER or HTTP_PASS unset. The credential is reported to have been exposed in a public client bundle, and source cannot show whether it has been removed or rotated.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/notifications-v2.js",
      "line": 58,
      "scope": "router.use(requireBasicAuth)",
      "description": "Every internet-reachable /notifications/v2/* route, including the user explorer and campaign or journey sends, is gated only by requireBasicAuth."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 120,
      "scope": "requireBasicAuth",
      "description": "A header starting with 'Basic ' that passes hasValidBasicAuth calls next() directly. Only the Bearer branch (line 116-118) reaches requireOpsAdmin and its admin_users check."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 139,
      "scope": "hasValidBasicAuth",
      "description": "Returns true whenever HTTP_USER and HTTP_PASS are both set and the decoded user:pass matches them (constant-time). There is no per-person identity, flag or expiry."
    },
    {
      "kind": "sink",
      "file": "routes/notifications-v2.js",
      "line": 384,
      "scope": "GET /users/:id",
      "description": "Returns each device's raw fcm_token for any user id, alongside email, follows, preferences and activity (the user explorer at line 324 lists every user's email)."
    }
  ],
  "evidence": [
    {
      "file": "middleware/auth.js",
      "line": 108,
      "description": "Owner comment: Basic with HTTP_USER/HTTP_PASS 'still works while both are set'. The pair 'used to ship inside the admin's public JavaScript bundle'. Unset or rotate it to stop Basic."
    },
    {
      "file": "middleware/auth.js",
      "line": 139,
      "description": "The gate depends only on the two environment variables. Source has no feature flag, expiry or admin_users binding for Basic."
    },
    {
      "file": "middleware/auth.js",
      "line": 212,
      "description": "requireAdminOrApiKey falls through to requireBasicAuth for any header that is not the service key, so Basic also reaches /send-event, /send-bulk, /send-to-all (routes/fcm.js:242,283,317) and /api/notifications/campaign (routes/campaign.js:138)."
    },
    {
      "file": "routes/fcm.js",
      "line": 336,
      "description": "/send-to-all sends the caller's title, body and data to every registered device token collected by getAllFcmTokens."
    },
    {
      "file": "middleware/ops-admin.js",
      "line": 5,
      "description": "Server comment: Basic Auth is not enough for /ops because 'its credentials ship inside the admin's JavaScript'. The push and PII routes still accept it."
    },
    {
      "file": "render.yaml",
      "line": 38,
      "description": "The Render service definition still declares HTTP_USER and HTTP_PASS (lines 38, 40) as deployment variables."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 34,
      "description": "The legacy in-repo admin client reads API_USER/VITE_API_USER and API_PASS/VITE_API_PASS into browser code at module scope (lines 34-35). Vite inlines these into the built bundle."
    },
    {
      "file": "routes/notifications-v2.js",
      "line": 324,
      "description": "GET /users returns userId and email for every user, paginated (line 344-345)."
    }
  ],
  "blockers": [
    "Whether HTTP_USER and HTTP_PASS are both still set on any running onde-server instance (the Coolify deployment, and the older Render port c9de73e, whose render.yaml still declares both) is a deployment fact. The owner reports they were removed, but this audit has not observed that.",
    "Whether any set HTTP_USER/HTTP_PASS values equal the values that shipped in a past or current public admin bundle (that is, whether the credential was rotated) is a secret and deployment fact. The deployed admin bundle is not in this repository."
  ],
  "validation_plan": {
    "local": "Done in the sandbox with dummy values (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt). With HTTP_USER/HTTP_PASS unset, Basic returned 401 on /notifications/v2/users and /send-to-all. With dummy values set, Basic alone returned 200 on POST /send-to-all (sendEachForMulticast to [tok-a, tok-b]), on GET /notifications/v2/users (dummy email) and on GET /notifications/v2/users/u-a (FCM token tok-a), with zero admin_users lookups. No auth and a wrong password returned 401, and Basic on /ops/overview returned 401. Source fix: remove the Basic branch from requireBasicAuth (or gate it behind an explicit, default-off, time-boxed flag), drop HTTP_USER/HTTP_PASS from render.yaml and the env docs, and add a regression test that Basic returns 401 on /notifications/v2/users and /send-to-all even with both variables set.",
    "deployment": "Owner-observed and read-only. In the Coolify and Render dashboards, list the environment variable names (never print the values) for every running onde-server service, including the Render c9de73e port and any old Render services that HANDOFF.md says were consolidated. Confirm HTTP_USER and HTTP_PASS are absent. If either is present, rotate or unset it, then confirm the current admin build sends only Bearer tokens: in a fresh browser profile, search the deployed admin's index.html, env-config.js and JS assets for 'Basic ' header construction and API_USER/API_PASS keys. Compare any candidate value only by SHA-256, and send no push or user-explorer requests to production."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fnotifications-v2.js%23router%3B%20routes%2Fnotifications.js%23admin%20routes%3B%20routes%2Fops.js%23router%3B%20routes%2Fpage-content.js%23POST%20routes%3B%20routes%2Ffcm.js%23send%20routes::middleware%2Fauth.js%23requireBasicAuth%3B%20middleware%2Fauth.js%23requireAdminOrApiKey%3B%20middleware%2Fops-admin.js%23requireOpsAdmin::middleware%2Badmin%20routes::ATTACK-CLASSES.md%23Access%20control",
    "surface": "/notifications/*, /notifications/v2/*, /image/*, /api/notifications/campaign, /send-*, /ops/*, /generate-page-content, /trigger-build",
    "boundary": "shared Basic Auth, API keys, ops-admin JWT + admin_users",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "s09-admin-tier-cors",
        "reviewed_paths": [
          "server.js",
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "routes/notifications-v2.js",
          "routes/notifications.js",
          "routes/ops.js",
          "routes/page-content.js",
          "routes/fcm.js",
          "routes/campaign.js",
          "routes/images.js",
          "services/ops/coolify.js",
          "services/own-auth.js"
        ],
        "invariant": "Every admin and cost route has a mount or route gate. The gate needs a per-person admin identity (a valid HS256 token plus an admin_users row) or a scoped service key. No weaker parallel path may exist.",
        "method": "source",
        "result": "Every route is gated. notifications-v2 uses router.use(requireBasicAuth) at line 58. The notifications.js admin routes (rules, logs, stats, test, campaign, send) each use requireBasicAuth. /image and /admin/standings are gated at the server.js mount. /ops uses requireOpsAdmin only, so Basic is refused there. /send-event, /send-bulk, /send-to-all and /api/notifications/campaign use requireAdminOrApiKey: the service key is compared in constant time, and any other Bearer goes to requireOpsAdmin. The page-content POSTs use requireApiSecret, which fails closed when API_SECRET is unset because the token must be non-empty. Ops :app and :task must be uuids listed in the overview before a Coolify call is made. requireOpsAdmin checks claims.sub against admin_users after verifyAccessToken, which enforces HS256, aud and role=authenticated. One gap remains: requireBasicAuth (auth.js:120, hasValidBasicAuth at auth.js:139) still accepts one shared HTTP_USER/HTTP_PASS pair whenever both are set. That pair gives full admin (user email and FCM-token export, push to everyone) with no admin_users binding. The run-1 root cause is now conditional on the environment, not fixed in source.",
        "artifact": null
      },
      {
        "agent_id": "s09-admin-tier-cors",
        "reviewed_paths": [
          "server.js",
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "routes/notifications-v2.js",
          "routes/fcm.js",
          "routes/page-content.js"
        ],
        "invariant": "A Bearer token without admin rights, a missing credential or a wrong Basic credential is refused on admin routes. Basic works only when HTTP_USER and HTTP_PASS are both set.",
        "method": "local",
        "result": "With HTTP_USER/HTTP_PASS unset, Basic, no auth and the service key on a Basic-only route all returned 401. A non-admin Bearer returned 403 on both /notifications/v2/users and /send-to-all. An admin Bearer returned 200. With dummy HTTP_USER/HTTP_PASS set, Basic returned 200 on /notifications/v2/users and /notifications/v2/users/u1 and the dummy email came back. A wrong password returned 401, and Basic on /ops/overview returned 401. The 401 carries 'WWW-Authenticate: Bearer, Basic realm=\"Restricted\"'.",
        "artifact": "agents/s09-admin-tier-cors/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-04-middleware-auth-js-requirebasicauth-shar",
        "reviewed_paths": [
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "render.yaml",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "sources/onde-futebol-admin/src/App.jsx"
        ],
        "invariant": "Phase 3 independent verification of middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle",
        "method": "source",
        "result": "needs_validation: Whether HTTP_USER and HTTP_PASS are both still set on any running onde-server instance (the Coolify deployment, and the older Render port c9de73e, whose render.yaml still declares both) is a deployment fact. The owner reports they were removed, but this audit has not observed that.; Whether any set HTTP_USER/HTTP_PASS values equal the values that shipped in a past or current public admin bundle (that is, whether the credential was rotated) is a secret and deployment fact. The deployed admin bundle is not in this repository.",
        "artifact": null
      },
      {
        "agent_id": "v3-04-middleware-auth-js-requirebasicauth-shar",
        "reviewed_paths": [
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "render.yaml",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "sources/onde-futebol-admin/src/App.jsx"
        ],
        "invariant": "Phase 3 independent local reproduction for middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle",
        "method": "local",
        "result": "needs_validation: Whether HTTP_USER and HTTP_PASS are both still set on any running onde-server instance (the Coolify deployment, and the older Render port c9de73e, whose render.yaml still declares both) is a deployment fact. The owner reports they were removed, but this audit has not observed that.; Whether any set HTTP_USER/HTTP_PASS values equal the values that shipped in a past or current public admin bundle (that is, whether the credential was rotated) is a secret and deployment fact. The deployed admin bundle is not in this repository.",
        "artifact": "agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt"
      }
    ]
  }
]
```

# Architecture facts (architecture.md)

# onde-server: architecture summary (run 2, commit aeab46f, branch claude/merge-vultr-coolify-into-production)

## 1. Product, principals, authority, protected resources
Backend for ondeassistir.tv: sports/films data, FCM push, social-media asset generation, its own GoTrue-compatible sign-in, and an ops dashboard. One Express app (`server.js`). Run 1 audited `e794c3a`; seven commits since then (21 files, +771/−120) applied the run-1 fixes, added `/admin/tools`, a client-IP helper and a device-route token binding.

Principals:
- **Anonymous internet:** every route without middleware.
- **Signed-in user:** HS256 token (`aud`/`role` = `authenticated`, no `iss` check, no revocation lookup) via `requireUser` (`middleware/auth.js:74-100`).
- **Admin:** a user token plus an `admin_users` row via `requireOpsAdmin` (5-min per-token cache, `middleware/ops-admin.js`). `requireBasicAuth` now routes any `Bearer` header there and still accepts Basic **when `HTTP_USER` and `HTTP_PASS` are both set** (deployment says they are removed).
- **Service keys:** `API_SECRET_KEY` (`requireAdminOrApiKey`, constant-time, non-matching Bearer falls through to admin check); `API_SECRET` (`requireApiSecret`, plain `!==`).
- **Reel-encoder token holder** (`X-Reel-Token`, fails open when unset).

Protected resources: Supabase via the service-role client (RLS never applies), push reach, paid quota (API-Football, YouTube, RapidAPI tennis, Anthropic, ElevenLabs), public R2 objects and feed files, Cloudflare Images, publishing accounts, Coolify control plane, user PII and FCM tokens, server secrets (inherited by the Python sidecar).

## 2. Comparable baseline
`services/own-auth.js` reimplements Supabase Auth (GoTrue). GoTrue links identities by email only when the provider asserts verification; SQL 03 now matches that and also requires the existing account to be confirmed. Facebook emails are still treated as verified whenever present.

## 3. Stack, deployment, offline limits
- Node 22 ESM, Express 4; Python Flask sidecar on `0.0.0.0:5001`; separate reel-encoder on `0.0.0.0:8080`.
- Coolify Dockerfile (root, `COPY . .`), workers off there (`DISABLE_WORKERS=true`); Render runs an older partial port (`c9de73e`) with workers, not audited separately.
- Local execution: `node_modules` absent. Parent sandbox `tools/sandbox.sh` (no network, loopback down, read-only target, 64 MiB tmpfs, uid 65534, allowlisted env, prlimit/timeout) with stubs; harnesses import `server.js` and call `globalThis.__expressApps[0].dispatch(...)`. Stub caveats: body-size limits not enforced; fetch responses have no body stream unless shaped.

## 4. Entry surfaces and important paths
- **Anonymous data proxies:** `/fixtures*` (5 upstream calls for `?id=`), `/predictions`, `/leagues`, `/players`, `/trophies` (now capped and rate-limited), `/match-videos` (uncached first fetch still anonymous), `/api/tennis/tournament/:id`, **public `/standings?ttl=0`** (forced fetch plus shared `standings_cache` upsert, unvalidated `league`/`season` into the URL).
- **PostgREST `.or()` filters** with raw `team`/`status` (`routes/fixtures.js:184,187,562`, `routes/transfers.js:30`).
- **FCM device routes** (mounted at `/`): `/register-fcm-token` and `/app/heartbeat` via `bindDeviceUser` (tokenless accepted unless `DEVICE_ROUTES_REQUIRE_AUTH=true`; signed-out heartbeat always allowed); upsert keyed on `fcm_token`; anonymous `DELETE /unregister-token/:token` and `/stats`.
- **`/auth/*`:** Google/Facebook/Discord, refresh with Supabase carry-over, logout, `PUT /user`, Discord state with PKCE challenge from caller; limiter on `clientIp`.
- **Admin-gated:** `/api/social/*` (except template-backgrounds GET), `/cloudflare`, `/admin/*`, `/admin/tools` (R2 feed-file writes, API-Football proxy), `/notifications*`, `/ops/*`, FCM sends with caller `data`, page-content generation.
- **Internal:** sidecar (`background_url` fetch or local path open, unbounded canvas), encoder (raw `apiFootballId` as R2 key).
- **Workers/scheduler:** campaign scheduler runs regardless of `DISABLE_WORKERS`; stored campaign rows sent as stored.

## 5. Trust boundaries and strongest control
- Internet → admin/cost actions: mount-level gates (new); env-conditional Basic fallback.
- Internet → user data: `requireUser`; owner binding per route (team subscriptions now token-bound).
- Device routes: optional token binding behind a flag.
- Rate-limit keys: last `X-Forwarded-For` hop; correct only behind exactly one appending proxy.
- Server → sidecar/encoder: network placement; encoder token optional.
- CORS with credentials for fixed origins, `*.onde-admin.pages.dev`, `*.lovable.app`, `*.lovableproject.com`.

## 6. Starting paths
`server.js`, `middleware/{auth,ops-admin,client-ip}.js`, `routes/{admin-tools,fcm,notifications,own-auth,standings,fixtures,fixtures-rounds,transfers,videos,trophies,tennis,social,cloudflare,page-content,campaign}.js`, `services/{own-auth,reel,reel-compose,short-video,image-generator,campaigns}.js`, `sql/own-auth/`, `image-generator/`, `reel-encoder/`, `workers/`, `Dockerfile`.

## 7. Prior coverage (run 1, `audits/onde-server/run-1`)
Run 1: 14 confirmed, 15 needs_validation, 0 rejected. Source changed for every confirmed record (fixes), so none is carried as same-source; each area becomes a `prior_confirmed_changed_source` revalidation unit where hunters must check the fix and its bypasses. Prior needs_validation records (N1–N15) are priority input, not suppression keys: N5, N7, N8, N13, N14, N15 and the sidecar caps are unchanged in source. Prior out-of-scope units (`sources/`, `melhores-momentos/`, `scripts/`) stay out of scope. New surfaces: `/admin/tools`, `client-ip`, `bindDeviceUser`, new CORS origins, SQL 03/02 ordering.

## 8. Companion selection
- **WEB-PROTOCOL-AND-AUTH.md:** JWT claim binding, OAuth callback binding, account linking, session invalidation, API-key/Basic scope, forwarded-header trust.
- **RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:** anonymous paid-API work, unbounded downloads and caches.
- **AI-AND-LLM.md:** Anthropic output stored and served publicly.
- **DATA-ISOLATION-AND-LIFECYCLE.md:** FCM token ownership, deleted-user lifecycle, migration defaults.
- **CLOUD-AND-DEPLOYMENT.md:** sidecar/encoder reachability, secret inheritance, container root, R2 object policy.
- **CLIENT-SIDE.md (Credentialed CORS trust only):** the server's credentialed CORS allow-list now includes wildcard third-party hosting patterns.
- **Not selected:** PROTOCOLS-RPC (no brokers), SUPPLY-CHAIN (no CI or release pipeline; build context under CLOUD), MEMORY-SAFETY (no native code), DESKTOP-MOBILE (no app code; audited separately in `audits/app/run-1`).


# Relevant validation rules

## Core validation rules

```text
## Candidate gate

1. A candidate needs a complete repository-relative source trace and evidence for the
   claimed root cause, including the strongest source-visible control.
2. A proposed confirmed record needs a bounded local observed result, meaningful impact
   across a stated boundary, complete conditions, and no visible preventing layer.
3. Do not strengthen a crash into code execution, ordinary work into shared availability,
   or a same-principal action into privilege gain.
4. If a required fact is not source-visible or locally observable, use
   needs_validation. Name exact blockers; do not give it severity or speculative completion.
5. A missing best practice with no affected principal/resource is excluded or hardening,
   not a finding. A candidate disproved by source is not needs_validation.
6. Use the same source-derived fingerprint for the same root cause in every state.
   It must match `^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$` and must not include a line,
   wave, agent, severity, or verdict.
7. Return an empty candidate array when nothing survives these gates.
```

### WEB-PROTOCOL-AND-AUTH.md

## Validation rules (apply before reporting ANY finding here)

1. Apply a source-visibility gate. Proxy chains, edge cache keys, IdP policy, certificate trust, browser cookie behavior, secrets, and deployed auth modes may be outside the repository. Record a precise `needs_validation` candidate instead of asserting missing infrastructure behavior.
2. For framing and cache findings, name both components and the divergent parse/key. Confirm cross-request, cross-user, or private-response impact with bounded local fixtures.
3. For token, MFA, passkey, account-link, recovery, API-key, and mTLS findings, cite the verification line and missing principal/session/resource/origin/audience/action/assurance binding. Prove the server accepts the invalid transition or credential.
4. For CSRF, name the ambient credential, state-changing route, accepted cross-site request shape, browser cookie policy, and missing effective check. Read-only actions and routes requiring a non-ambient bearer token do not qualify.
5. Verify framework and library defaults. If version or configuration is unknown, use `needs_validation`; do not turn an unverified critical claim into a lower-severity confirmed finding.
6. Return `confirmed` only with a complete source trace and observable unauthorized identity, state, or disclosure. For `needs_validation`, name the missing fact and safe local or owner-observed check that resolves it.

# Your agent identity and execution boundary

- verifier_id: `v5-05-middleware-auth-js-requirebasicauth-shar`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-05-middleware-auth-js-requirebasicauth-shar/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-05-middleware-auth-js-requirebasicauth-shar/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution facility (parent-approved OS-enforced sandbox)
`node_modules` is absent and must not be installed. The parent provides a sandbox runner that enforces every
required control (fresh network namespace with no external route, private mount namespace with the target and
run directory read-only, target-process writes limited to a 64 MiB tmpfs, uid 65534 with no_new_privs, empty
environment from an allowlist, prlimit CPU 60s / AS 2 GiB / NPROC 128 / FSIZE 20 MiB / NOFILE 512, timeout 90s).
It preloads parent-owned stand-ins (/home/user/security-audit-skill/audits/onde-server/run-2/tools/stubs/) for express, @supabase/supabase-js, axios, firebase-admin,
@anthropic-ai/sdk, @aws-sdk/client-s3, cors, dotenv, ffmpeg-static, minimist and jose (jose stand-in = HS256-only
reimplementation with node:crypto; createRemoteJWKSet always fails). Read the stub sources before relying on them.

How to use it:
1. Write a harness ESM file (name matching ^[A-Za-z0-9][A-Za-z0-9._-]*\.mjs$) into YOUR scratch dir.
2. In the harness set any dummy env in process.env BEFORE importing target code, then e.g.
   `await import('/home/user/audit-src/onde-server/server.js'); const app = globalThis.__expressApps[0];`
   `const r = await app.dispatch('DELETE', '/admin/standings/purge/all', { headers: {}, body: {} });`
   `console.log(r.status, JSON.stringify(r.body)); console.log(JSON.stringify(globalThis.__calls));`
   app.listen is a no-op recorder (no socket, no workers). globalThis.__calls records supabase (table + method
   chain), axios, fetch (url + method), s3 (command + input), fcm and anthropic calls. You may shape results with
   globalThis.__supabaseResult = (call) => ({data, error}), globalThis.__fetchResult = (url, opts) => ({status, body}),
   globalThis.__axiosResult = (cfg) => ({status, data}). End with process.exit(0).
   Pure modules can also be imported directly (e.g. services/*.js) and zero-dependency tests run as harnesses.
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-05-middleware-auth-js-requirebasicauth-shar <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-05-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-05-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-N.txt (the parent promotes it after you return).

# Schema branches of report-schema.json (verbatim) — a replacement record must match one exactly

### `confirmed`

```json
{
  "type": "object",
  "description": "A source-grounded vulnerability that was independently demonstrated.",
  "properties": {
    "verdict": {
      "type": "string",
      "const": "confirmed"
    },
    "fingerprint": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$",
      "description": "A stable source-derived identifier that does not change between validation states."
    },
    "title": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "root_cause": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "intended_behavior": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "trace": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "entrypoint",
              "propagation",
              "sink"
            ]
          },
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "scope": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "file",
          "line",
          "scope",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "evidence": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "file",
          "line",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "conditions": {
      "type": "array",
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "authentication_level",
              "authorization_role",
              "user_interaction",
              "system_configuration",
              "network_routing",
              "environmental_dependency",
              "data_state",
              "timing_dependency",
              "third_party_dependency"
            ]
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "execution": {
      "type": "object",
      "description": "Target-neutral reproduction in the target's native interface.",
      "properties": {
        "attacker_perspective": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        },
        "payloads": {
          "type": "array",
          "minItems": 1,
          "uniqueItems": true,
          "items": {
            "type": "string"
          }
        },
        "instructions": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "observed_result": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        }
      },
      "required": [
        "attacker_perspective",
        "payloads",
        "instructions",
        "observed_result"
      ],
      "additionalProperties": false
    },
    "remediation": {
      "type": "object",
      "properties": {
        "strategy": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        },
        "code_changes": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "file_name": {
                "type": "string",
                "minLength": 1
              },
              "fixed_code": {
                "type": "string"
              }
            },
            "required": [
              "file_name",
              "fixed_code"
            ],
            "additionalProperties": false
          }
        }
      },
      "required": [
        "strategy"
      ],
      "additionalProperties": false
    },
    "severity": {
      "type": "object",
      "properties": {
        "likelihood": {
          "type": "object",
          "properties": {
            "score": {
              "type": "string",
              "enum": [
                "informational",
                "low",
                "medium",
                "high",
                "critical"
              ]
            },
            "reason": {
              "type": "string",
              "minLength": 1,
              "visibleContent": true
            }
          },
          "required": [
            "score",
            "reason"
          ],
          "additionalProperties": false
        },
        "impact": {
          "type": "object",
          "properties": {
            "score": {
              "type": "string",
              "enum": [
                "informational",
                "low",
                "medium",
                "high",
                "critical"
              ]
            },
            "reason": {
              "type": "string",
              "minLength": 1,
              "visibleContent": true
            }
          },
          "required": [
            "score",
            "reason"
          ],
          "additionalProperties": false
        },
        "overall_severity": {
          "type": "string",
          "enum": [
            "informational",
            "low",
            "medium",
            "high",
            "critical"
          ]
        }
      },
      "required": [
        "likelihood",
        "impact",
        "overall_severity"
      ],
      "additionalProperties": false
    },
    "confidence": {
      "type": "object",
      "properties": {
        "score": {
          "type": "string",
          "enum": [
            "low",
            "medium",
            "high"
          ]
        },
        "reason": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        }
      },
      "required": [
        "score",
        "reason"
      ],
      "additionalProperties": false
    }
  },
  "required": [
    "verdict",
    "fingerprint",
    "title",
    "description",
    "root_cause",
    "intended_behavior",
    "trace",
    "evidence",
    "conditions",
    "execution",
    "remediation",
    "severity",
    "confidence"
  ],
  "additionalProperties": false
}
```

### `needs_validation`

```json
{
  "type": "object",
  "description": "A source-grounded candidate whose decisive validation is blocked.",
  "properties": {
    "verdict": {
      "type": "string",
      "const": "needs_validation"
    },
    "fingerprint": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$"
    },
    "title": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "claimed_root_cause": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "trace": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "entrypoint",
              "propagation",
              "sink"
            ]
          },
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "scope": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "file",
          "line",
          "scope",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "evidence": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "file",
          "line",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "blockers": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "string",
        "minLength": 1,
        "visibleContent": true
      }
    },
    "validation_plan": {
      "type": "object",
      "properties": {
        "local": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        },
        "deployment": {
          "type": "string",
          "minLength": 1,
          "visibleContent": true
        }
      },
      "additionalProperties": false
    }
  },
  "required": [
    "verdict",
    "fingerprint",
    "title",
    "description",
    "claimed_root_cause",
    "trace",
    "evidence",
    "blockers",
    "validation_plan"
  ],
  "additionalProperties": false
}
```

### `rejected`

```json
{
  "type": "object",
  "description": "A source-grounded candidate refuted during validation.",
  "properties": {
    "verdict": {
      "type": "string",
      "const": "rejected"
    },
    "fingerprint": {
      "type": "string",
      "minLength": 1,
      "pattern": "^[A-Za-z0-9][A-Za-z0-9._:/@+-]*$"
    },
    "title": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "description": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "claimed_root_cause": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    },
    "trace": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "kind": {
            "type": "string",
            "enum": [
              "entrypoint",
              "propagation",
              "sink"
            ]
          },
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "scope": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "kind",
          "file",
          "line",
          "scope",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "evidence": {
      "type": "array",
      "minItems": 1,
      "uniqueItems": true,
      "items": {
        "type": "object",
        "properties": {
          "file": {
            "type": "string",
            "minLength": 1
          },
          "line": {
            "type": "integer",
            "minimum": 1
          },
          "description": {
            "type": "string",
            "minLength": 1,
            "visibleContent": true
          }
        },
        "required": [
          "file",
          "line",
          "description"
        ],
        "additionalProperties": false
      }
    },
    "reason": {
      "type": "string",
      "minLength": 1,
      "visibleContent": true
    }
  },
  "required": [
    "verdict",
    "fingerprint",
    "title",
    "description",
    "claimed_root_cause",
    "trace",
    "evidence",
    "reason"
  ],
  "additionalProperties": false
}
```

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
