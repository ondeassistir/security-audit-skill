You are a fresh, independent `research` record verifier (Phase 5) in a defensive, source-first audit of the onde-server repository at /home/user/onde-server (commit e794c3a). You did not hunt this candidate, did not perform its Phase 3 validation, and did not write this record. Check the structured record below against the current source with fresh eyes; do not rely on any hunter write-up.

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

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle",
  "title": "A single shared Basic Auth credential, which the admin panel is built to carry in its public JavaScript, is enough on its own to push to every user and to export user emails and FCM tokens",
  "description": "requireBasicAuth (middleware/auth.js:104-133) accepts any request whose decoded user and password equal the static HTTP_USER and HTTP_PASS. It checks no principal, session, admin_users row or revocation. requireAdminOrApiKey hands every non-Bearer request to it. That credential is the only authority for these routes: broadcast and targeted push (/send-to-all, /send-bulk, /send-event, /api/notifications/campaign, /notifications/campaign, /notifications/send to arbitrary tokens), all /notifications/v2 campaign, journey and user-explorer routes (every user's email, plus a user's FCM tokens, follows and preferences), /image and /admin/cloudflare. onde-server's own comment in middleware/ops-admin.js:5-7 says these credentials ship inside the admin panel's JavaScript. The in-repo admin source agrees: it reads VITE_API_USER/VITE_API_PASS at module scope, builds 'Basic ' + btoa(user:pass) in the browser, and is deployed as a static Vite site whose login gate is client-side only. The repo docs say VITE_API_USER/PASS are the same values as the server's HTTP_USER/HTTP_PASS. Verifier check (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt, dummy values, sandboxed) ran the real server.js routes. The Basic header alone got 200 on POST /send-to-all (one sendEachForMulticast to all audience tokens), on GET /notifications/v2/users (emails), on GET /notifications/v2/users/:id (FCM tokens) and on POST /notifications/send (caller-chosen tokens). No auth, a wrong password and a valid non-admin user token all got 401, and Basic got 401 on /ops. If the deployed admin bundle carries the production credential, anyone who loads the admin site's assets gets mass push and user PII export. That deployment fact is not in the repository.",
  "claimed_root_cause": "The server authorises its highest-impact non-ops actions (mass push, targeted push and user PII export) with one shared static credential that has no principal binding, and the admin client is designed to embed that credential in its publicly served JavaScript. /ops already uses an admin-bound identity (user access token plus an admin_users row) and these routes do not.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/fcm.js",
      "line": 317,
      "scope": "POST /send-to-all",
      "description": "Internet-reachable broadcast route, mounted at root (server.js:165), gated only by requireAdminOrApiKey."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 147,
      "scope": "requireAdminOrApiKey",
      "description": "Any Authorization header that is not Bearer is delegated to requireBasicAuth. The Bearer branch returns 401 on mismatch, so user tokens are refused."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 124,
      "scope": "requireBasicAuth",
      "description": "Calls next() when the decoded username and password equal the static HTTP_USER/HTTP_PASS. No user identity, admin_users row or revocation is checked."
    },
    {
      "kind": "propagation",
      "file": "routes/fcm.js",
      "line": 325,
      "scope": "POST /send-to-all handler",
      "description": "getAllFcmTokens() collects every registered device token (collectAudience mode all)."
    },
    {
      "kind": "sink",
      "file": "routes/fcm.js",
      "line": 336,
      "scope": "POST /send-to-all handler",
      "description": "sendFcmNotifications sends the caller's title, body and data to every device."
    }
  ],
  "evidence": [
    {
      "file": "middleware/ops-admin.js",
      "line": 5,
      "description": "Server comment: 'Basic Auth is not enough here: its credentials ship inside the admin's JavaScript'. /ops moved to JWT plus admin_users, but the push and PII routes stayed on Basic Auth."
    },
    {
      "file": "middleware/auth.js",
      "line": 104,
      "description": "requireBasicAuth: one shared HTTP_USER/HTTP_PASS, compared directly, with no per-user binding or revocation."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 34,
      "description": "Admin client reads apiUser/apiPass at module scope from window.ENV or VITE_API_USER/VITE_API_PASS. Vite inlines import.meta.env VITE_* values into the built JS."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 195,
      "description": "Browser code builds 'Basic ' + btoa(`${apiUser}:${apiPass}`) and sends it to `${apiBaseUrl}/admin/cloudflare/images` (same pattern at 661, 727, 884, 929 and SocialMediaDashboard.jsx:741)."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 8871,
      "description": "The admin login is a client-side session check (!session ? <Login/>). The bundle that holds the credential is delivered before and regardless of login."
    },
    {
      "file": "sources/onde-futebol-admin/render.yaml",
      "line": 50,
      "description": "Admin panel is a static site (env: static, line 32; staticPublishPath ./dist) built with VITE_API_USER/VITE_API_PASS (lines 50, 52) as build variables."
    },
    {
      "file": "sources/onde-futebol-admin/generate-env.js",
      "line": 8,
      "description": "'Credentials should use VITE_ prefix and be built into the bundle.'"
    },
    {
      "file": "sources/onde-futebol/CLOUDFLARE_PROXY_UPDATE.md",
      "line": 204,
      "description": "Deployment guide: 'VITE_API_USER=your_admin_username (same as HTTP_USER in API)', and VITE_API_PASS is the same as HTTP_PASS."
    },
    {
      "file": "image-generator/INTEGRATION.md",
      "line": 317,
      "description": "In-repo integration guide tells the admin panel to build the Basic header from import.meta.env.VITE_HTTP_USER/VITE_HTTP_PASS. Line 27 says these are the credentials the admin panel already uses."
    },
    {
      "file": "docs/notifications.md",
      "line": 3,
      "description": "The admin panel's Notificações tab calls /notifications/v2/* with Basic Auth HTTP_USER/HTTP_PASS."
    },
    {
      "file": "routes/notifications-v2.js",
      "line": 58,
      "description": "router.use(requireBasicAuth) is the only gate for campaign create/send, journeys and the user explorer."
    },
    {
      "file": "routes/notifications-v2.js",
      "line": 343,
      "description": "GET /users returns userId and email for every user, paginated."
    },
    {
      "file": "routes/notifications-v2.js",
      "line": 358,
      "description": "GET /users/:id returns the user's FCM device tokens, follows, preferences, activity and match subscriptions."
    },
    {
      "file": "routes/notifications.js",
      "line": 652,
      "description": "POST /notifications/send pushes caller-chosen title and body to caller-supplied FCM tokens, behind Basic Auth only."
    },
    {
      "file": "server.js",
      "line": 169,
      "description": "/image (sidecar generation) is mounted behind the same Basic credential, and so is /admin/cloudflare (line 161)."
    }
  ],
  "blockers": [
    "The deployed admin panel's built JavaScript is not in this repository. sources/onde-futebol-admin is a legacy copy, so source cannot show whether the current public bundle (or its runtime env-config.js) contains HTTP_USER/HTTP_PASS values.",
    "Whether the admin static site's index.html, env-config.js and JS assets can be fetched without authentication at the hosting layer is a deployment fact.",
    "Whether production HTTP_USER/HTTP_PASS on onde-server equal the values built into or injected into the admin bundle is a deployment and secret fact."
  ],
  "validation_plan": {
    "local": "Done with dummy values in the sandbox (agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt). With the Basic header alone, POST /send-to-all returned 200 with one sendEachForMulticast to all audience tokens [tok-a, tok-b]. GET /notifications/v2/users returned 200 with user emails. GET /notifications/v2/users/u-a returned 200 with FCM tokens. POST /notifications/send returned 200 and pushed to caller-supplied tokens. No auth, a wrong password and a valid non-admin user Bearer token all returned 401, and Basic on /ops/overview returned 401. Optional owner-side step, no network: build sources/onde-futebol-admin with VITE_API_USER=dummyuser and VITE_API_PASS=dummypass, then search dist/assets for 'dummypass' to confirm Vite inlines it.",
    "deployment": "Owner-observed, read-only. In a fresh browser profile without signing in, download the deployed admin panel's index.html, /env-config.js and every referenced JS asset. Search them for the configured HTTP_USER value, for 'Basic ' header construction, and for API_USER/API_PASS keys in window.ENV. If a candidate value is found, compare its SHA-256 with the SHA-256 of onde-server's production HTTP_USER/HTTP_PASS, and never paste the values. Do not send push or user-explorer requests to production. If they match, rotate HTTP_USER/HTTP_PASS and move the push, campaign and user-explorer routes to requireOpsAdmin-style JWT plus admin_users checks."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fnotifications-v2.js%23router%3B%20routes%2Fnotifications.js%23admin%20routes%3B%20routes%2Fops.js%23router%3B%20routes%2Fpage-content.js%23POST%20routes%3B%20routes%2Ffcm.js%23send%20routes::middleware%2Fauth.js%23requireBasicAuth%3B%20middleware%2Fauth.js%23requireAdminOrApiKey%3B%20middleware%2Fops-admin.js%23requireOpsAdmin::middleware%2Badmin%20routes::ATTACK-CLASSES.md%23Access%20control",
    "surface": "/notifications/*, /notifications/v2/*, /image/*, /api/notifications/campaign, /send-*, /ops/*, /generate-page-content, /trigger-build",
    "boundary": "shared Basic Auth, API keys, ops-admin JWT + admin_users",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "h08-admin-tier-crypto",
        "reviewed_paths": [
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol-admin/render.yaml",
          "sources/onde-futebol-admin/generate-env.js",
          "image-generator/INTEGRATION.md"
        ],
        "invariant": "The admin-tier credential that authorises push-to-all, campaign sends and user PII must be a secret held only by admins and bound to an admin principal.",
        "method": "source",
        "result": "requireBasicAuth (middleware/auth.js:104-133) compares a single static HTTP_USER/HTTP_PASS pair with no principal, session or revocation. The server's own comment (middleware/ops-admin.js:5-7) states these credentials ship inside the admin panel's JavaScript. The legacy admin source in sources/ reads VITE_API_USER/VITE_API_PASS at module scope (App.jsx:34-35), which Vite inlines into a static bundle (render.yaml:32-52 static site; generate-env.js:8 'Credentials should use VITE_ prefix and be built into the bundle'), and the login gate is client-side only (App.jsx:8871). INTEGRATION.md:317 recommends the same pattern for /image. The deployed bundle is not source-visible, so this is a needs_validation candidate.",
        "artifact": null
      },
      {
        "agent_id": "h08-admin-tier-crypto",
        "reviewed_paths": [
          "server.js",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "services/audience.js",
          "services/push.js"
        ],
        "invariant": "Knowledge of the shared Basic credential alone (no user identity) should not suffice for broadcast push or user email listing; unauthenticated and non-admin user tokens must be refused.",
        "method": "local",
        "result": "With dummy HTTP_USER/HTTP_PASS, the real server.js routes returned: POST /send-to-all no auth -> 401; with a valid signed-in non-admin user token -> 401; with the Basic header -> 200 and one firebase sendEachForMulticast to every audience token; GET /notifications/v2/users no auth -> 401, Basic -> 200 with user email; GET /ops/overview with Basic -> 401 (ops requires JWT + admin_users). The Basic credential is therefore the sole and sufficient authority for broadcast push and PII.",
        "artifact": "agents/h08-admin-tier-crypto/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h08-admin-tier-crypto",
        "reviewed_paths": [
          "server.js",
          "routes/notifications-v2.js",
          "routes/notifications.js",
          "routes/fcm.js",
          "routes/campaign.js",
          "routes/images.js",
          "routes/page-content.js",
          "middleware/auth.js"
        ],
        "invariant": "Every admin, send and generation route in the assigned files is gated, and no parallel path in these files reaches the same state change with weaker middleware.",
        "method": "source",
        "result": "notifications-v2 applies router.use(requireBasicAuth) before every route (line 58) and fails closed with 401 rather than falling through to /notifications. notifications.js rules/logs/stats/test/campaign/send use requireBasicAuth; subscription routes use requireUser (owner binding is peer-owned). fcm.js /send-event, /send-bulk, /send-to-all and campaign.js /campaign use requireAdminOrApiKey, whose Bearer branch returns 401 on mismatch or unset API_SECRET_KEY instead of falling through. /image is mounted behind requireBasicAuth (server.js:169). page-content POST /generate-page-content, /pre-generate-daily and /trigger-build use requireApiSecret, which refuses when API_SECRET is unset (empty token check and undefined comparison). fcm.js GET /stats is anonymous but returns only device counts. Weaker parallel paths to Cloudflare Images (/cloudflare) and the sidecar (/api/social) are peer-owned.",
        "artifact": null
      },
      {
        "agent_id": "h08-admin-tier-crypto",
        "reviewed_paths": [
          "middleware/ops-admin.js",
          "services/own-auth.js"
        ],
        "invariant": "requireOpsAdmin must refuse expired access tokens and principals removed from admin_users.",
        "method": "local",
        "result": "A dummy admin token with exp 2 s ahead was accepted at GET /ops/overview (admin_users lookup 1). After exp passed and the admin_users row was removed, the same token was still accepted (status 200, no new admin_users lookup) while a direct verifyAccessToken call rejected it as invalid_access_token. The per-token cache (ops-admin.js:12-13,21-24,40) ignores exp and admin removal for up to 5 minutes. The exposure is bounded to 5 minutes for a previously authorised admin, so it is recorded as hardening, not a candidate.",
        "artifact": "agents/h08-admin-tier-crypto/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "h08-admin-tier-crypto",
        "reviewed_paths": [
          "routes/ops.js",
          "services/ops/coolify.js"
        ],
        "invariant": "Ops actions must be bound to Coolify resources the overview lists, not arbitrary caller-chosen uuids or paths.",
        "method": "source",
        "result": "findJob/findApp (routes/ops.js:50-58) require :app/:task to match entries from getOverview before any coolify call; the Coolify path is built from the listed uuid and deploy encodes it (coolify.js:49). PATCH accepts only a boolean enabled. Actions are audited with the ops user's email. No resource-binding gap found.",
        "artifact": null
      },
      {
        "agent_id": "h08-admin-tier-crypto",
        "reviewed_paths": [
          "routes/notifications.js",
          "server.js"
        ],
        "invariant": "Admin state-changing routes should not be triggerable cross-site with ambient credentials.",
        "method": "source",
        "result": "Admin routes use the Authorization header (Basic or Bearer), sent explicitly by fetch; there are no cookies. GET /notifications/test (notifications.js:592) sends a push to all users on a GET, which would be cross-site triggerable only if an admin's browser cached Basic credentials for the realm and sends them on cross-site subresource requests; that prerequisite is not established, so it is recorded as hardening.",
        "artifact": null
      },
      {
        "agent_id": "v3-04-middleware-auth-js-requirebasicauth-shar",
        "reviewed_paths": [
          "docs/notifications.md",
          "image-generator/INTEGRATION.md",
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "routes/notifications.js",
          "server.js",
          "sources/onde-futebol-admin/generate-env.js",
          "sources/onde-futebol-admin/render.yaml",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol/CLOUDFLARE_PROXY_UPDATE.md"
        ],
        "invariant": "Phase 3 independent verification of middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle",
        "method": "source",
        "result": "needs_validation: The deployed admin panel's built JavaScript is not in this repository. sources/onde-futebol-admin is a legacy copy, so source cannot show whether the current public bundle (or its runtime env-config.js) contains HTTP_USER/HTTP_PASS values.; Whether the admin static site's index.html, env-config.js and JS assets can be fetched without authentication at the hosting layer is a deployment fact.; Whether production HTTP_USER/HTTP_PASS on onde-server equal the values built into or injected into the admin bundle is a deployment and secret fact.",
        "artifact": null
      },
      {
        "agent_id": "v3-04-middleware-auth-js-requirebasicauth-shar",
        "reviewed_paths": [
          "docs/notifications.md",
          "image-generator/INTEGRATION.md",
          "middleware/auth.js",
          "middleware/ops-admin.js",
          "routes/fcm.js",
          "routes/notifications-v2.js",
          "routes/notifications.js",
          "server.js",
          "sources/onde-futebol-admin/generate-env.js",
          "sources/onde-futebol-admin/render.yaml",
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol/CLOUDFLARE_PROXY_UPDATE.md"
        ],
        "invariant": "Phase 3 independent local reproduction for middleware/auth.js:requireBasicAuth:shared-admin-credential-in-client-bundle",
        "method": "local",
        "result": "needs_validation: The deployed admin panel's built JavaScript is not in this repository. sources/onde-futebol-admin is a legacy copy, so source cannot show whether the current public bundle (or its runtime env-config.js) contains HTTP_USER/HTTP_PASS values.; Whether the admin static site's index.html, env-config.js and JS assets can be fetched without authentication at the hosting layer is a deployment fact.; Whether production HTTP_USER/HTTP_PASS on onde-server equal the values built into or injected into the admin bundle is a deployment and secret fact.",
        "artifact": "agents/v3-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-1.txt"
      }
    ]
  }
]
```

# Architecture facts (architecture.md)

# onde-server — architecture summary (run-1, commit e794c3a, branch ccr-7f0167f1-d4qm1r)

## 1. Product, principals, authority, protected resources
Backend for the ondeassistir.tv / onde-futebol sports-listings site, mobile app and admin panel. One Express app (`server.js`) consolidates several older services and serves football/tennis/films data, push notifications (FCM), social-media asset generation (images, reels, captions), and its own sign-in (Google/Facebook/Discord, Supabase-session carry-over).

Principals:
- **Anonymous internet** — every route without middleware.
- **Signed-in app user** — HS256 access token (secret `SUPABASE_JWT_SECRET`) checked by `requireUser` (`middleware/auth.js:72`).
- **Basic Auth holder** — single shared `HTTP_USER`/`HTTP_PASS` (`middleware/auth.js:104`). Source comment (`middleware/ops-admin.js:5-7`) says these credentials ship inside the admin panel's JavaScript.
- **Ops admin** — user token plus a row in `admin_users` (`middleware/ops-admin.js`). Can run, restart and redeploy Coolify apps (`routes/ops.js`).
- **Service callers** — `API_SECRET_KEY` (FCM sends, campaigns) and `API_SECRET` (page-content generation, Cloudflare Pages deploy hook).
- **Reel-encoder token holder** — `X-Reel-Token` (`reel-encoder/server.js:229`).

Protected resources:
- Supabase via the **service-role** client (`db.js`), so RLS never applies to server queries.
- Push reach to every app user.
- Paid API quota: API-Football, YouTube, RapidAPI tennis, Anthropic, ElevenLabs.
- Public R2 bucket (reels, summaries), Cloudflare Images account, and the Facebook/TikTok/YouTube publishing paths.
- Coolify control plane.
- User PII (emails, FCM tokens, follows).
- Server secrets, all inherited by the Python child process.

## 2. Comparable baseline
`services/own-auth.js` reimplements Supabase Auth (GoTrue) token and refresh semantics: HS256 `aud=authenticated` tokens, rotating refresh tokens, PKCE code exchange. GoTrue accepts the same 1h stateless access-token window. GoTrue only links identities by email when the provider asserts a verified email.

## 3. Stack, deployment, offline limits
- **Runtime:** Node 22 ESM with Express 4, supabase-js, firebase-admin, jose, axios, Anthropic SDK and S3 client (for R2).
- **Python Flask sidecar** (`image-generator/app.py`): spawned by `services/image-generator.js` with the full parent environment. It binds `0.0.0.0:5001`; Node calls it on 127.0.0.1.
- **Deployment:** Dockerfile for Coolify (copies the whole repo, including `sources/`; runs as root; exposes 3000). `render.yaml` is legacy.
- **reel-encoder:** separate Coolify app, Node `http` on `0.0.0.0:8080`.
- **Local execution:** `node_modules` is absent and must not be installed, and Flask/pytz are missing. Parent-provided sandbox `tools/sandbox.sh`:
  - controls: no network, read-only target, writes only to a 64 MiB tmpfs, uid 65534, empty allowlisted env, prlimit + timeout
  - preloads parent-owned stand-ins (`tools/stubs/`) for express, supabase-js, axios, firebase-admin, Anthropic, S3, cors, dotenv and jose (jose is an HS256-only reimplementation)
  - lets a harness import the real `server.js` and call `globalThis.__expressApps[0].dispatch(method, url, {headers, body})` through the real middleware and routes, inspecting `globalThis.__calls` (recorded supabase/axios/fetch/s3/fcm/anthropic calls)
- **Zero-dependency unit tests** run directly: filmes, fixtures-scope, ops, players, short-video, sport-alerts, squads, teams.

## 4. Entry surfaces and important paths
- **Anonymous data proxies** call API-Football, YouTube and RapidAPI per request: `/fixtures*`, `/predictions`, `/trophies`, `/match-videos?refresh=true`, `/api/tennis/tournament/:id`.
- **Anonymous "admin" cache routes:**
  - `/admin/standings/*` (`server.js:151`, no middleware)
  - `/fixtures-rounds/admin/*`
  - `/fixtures/refresh-match|search-matches|add-match` (`ensureAdmin` is a no-op, `routes/fixtures.js:35`)
- **`/cloudflare/*`** is mounted with no auth (`server.js:160`). It is the same router as Basic-Auth `/admin/cloudflare`: upload, list and delete Cloudflare Images, with `imageId` interpolated into the API path.
- **`/api/social/*`** (`routes/social.js`) has no auth anywhere:
  - Anthropic captions
  - sidecar previews with `background_url` (http fetch or local `Image.open`)
  - reels: `slide_urls` are fetched server-side, then ffmpeg, then **public R2 writes** at caller-influenced keys
  - TikTok/YouTube uploads that use server client secrets and download a caller `video_url` with no size cap
  - a Facebook Graph relay
  - ElevenLabs `voiceId` path interpolation
- **FCM endpoints:**
  - `/register-fcm-token` (anonymous; binds a caller-supplied `user_id` to a token)
  - `/unregister-token/:token`
  - `/app/heartbeat` (anonymous `user_id`)
  - sends behind `requireAdminOrApiKey`
- **`/notifications/subscribe|subscriptions`** use `requireUser` but take `user_id` from the body or query (`routes/notifications.js:358-424`).
- **`/auth/*`:**
  - Google ID token (JWKS, iss/aud)
  - Facebook `debug_token` (email treated as verified)
  - Discord code flow with signed state and PKCE
  - email-based account linking to the oldest user
  - sign-in path does not check `deleted_at`
  - Supabase refresh-token import
- **PostgREST filter strings** take unsanitised caller input in `.or()` calls: `routes/fixtures.js:182,185,560`, `routes/transfers.js:30`, `routes/social.js:197`.
- **Workers** (`notification-engine`, `campaign-scheduler`, `live-sync`, `sport-notifications`) turn API-Football and DB rows into push text. Anthropic output is stored in `page_content` and served publicly.

## 5. Trust boundaries and strongest source-visible control
- **Internet to admin and cost actions:** route middleware only; many routes have none.
- **Internet to user data:** `requireUser`, but owner binding is per-route.
- **Admin tier:** one shared Basic credential, compared non-constant-time; no per-user revocation.
- **Ops:** JWT + `admin_users`, with a 5-minute per-token cache.
- **Server to sidecar:** none; reachability is a network fact.
- **Server to reel-encoder:** token, but the check fails open when the token is unset.
- **Server to third-party APIs:** server keys are attached to URLs built from caller input.
- **Own-auth SQL:** `SECURITY DEFINER`, executable only by `service_role`.

## 6. Starting paths
`server.js`, `middleware/`, `routes/social.js`, `routes/cloudflare.js`, `routes/standings.js`, `routes/fixtures-rounds.js`, `routes/fixtures.js`, `routes/fcm.js`, `routes/notifications.js`, `routes/notifications-v2.js`, `routes/own-auth.js`, `services/own-auth.js`, `sql/own-auth/`, `services/reel*.js`, `services/short-video.js`, `image-generator/`, `reel-encoder/`, `workers/`, `routes/page-content.js`, `routes/tennis.js`, `routes/transfers.js`, `Dockerfile`.

## 7. Prior coverage
No prior ledger or findings exist for this repo; this is the first run. The clone is shallow (one commit), so git-history secrets were not reviewable. Recon's committed-secrets sweep (whole tree plus tracked zips) found only placeholders.

## 8. Companion selection
- **WEB-PROTOCOL-AND-AUTH.md:** JWT, OAuth callbacks, account linking, sessions, API keys / Basic Auth.
- **RESOURCE-EXHAUSTION-AND-AVAILABILITY.md:** anonymous paid-API and ffmpeg/sidecar work, unbounded caches and downloads.
- **AI-AND-LLM.md:** Anthropic captions and page content built from third-party data, output stored and published.
- **DATA-ISOLATION-AND-LIFECYCLE.md:** per-user subscription and FCM-token ownership, deleted-user lifecycle.
- **CLOUD-AND-DEPLOYMENT.md:** sidecar and encoder reachability, secret inheritance, container root, R2 public objects.
- **Not selected:**
  - CLIENT-SIDE: no browser code in scope; CORS is handled under WEB/obvious.
  - PROTOCOLS-RPC: no brokers or RPC.
  - SUPPLY-CHAIN: no CI or release pipeline in the repo; build-context inclusion is covered under CLOUD.
  - MEMORY-SAFETY: no native code.
  - DESKTOP-MOBILE: no app code.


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

- verifier_id: `v5-04-middleware-auth-js-requirebasicauth-shar`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-04-middleware-auth-js-requirebasicauth-shar/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-04-middleware-auth-js-requirebasicauth-shar/artifacts/
- Promotion allowlist: out/check-1.txt .. out/check-5.txt; per-file limit 262144 bytes, cumulative 1048576 bytes.
- Do not modify target source, other agents' directories or any shared run file. Do not install packages. Do not use the network. Never contact deployed endpoints or external/shared services.

## Local execution facility (parent-approved OS-enforced sandbox)
`node_modules` is absent and must not be installed. The parent provides a sandbox runner that enforces every
required control (fresh network namespace with no external route, private mount namespace with the target and
run directory read-only, target-process writes limited to a 64 MiB tmpfs, uid 65534 with no_new_privs, empty
environment from an allowlist, prlimit CPU 60s / AS 2 GiB / NPROC 128 / FSIZE 20 MiB / NOFILE 512, timeout 90s).
It preloads parent-owned stand-ins (/home/user/security-audit-skill/audits/onde-server/run-1/tools/stubs/) for express, @supabase/supabase-js, axios, firebase-admin,
@anthropic-ai/sdk, @aws-sdk/client-s3, cors, dotenv, ffmpeg-static, minimist and jose (jose stand-in = HS256-only
reimplementation with node:crypto; createRemoteJWKSet always fails). Read the stub sources before relying on them.

How to use it:
1. Write a harness ESM file (name matching ^[A-Za-z0-9][A-Za-z0-9._-]*\.mjs$) into YOUR scratch dir.
2. In the harness set any dummy env in process.env BEFORE importing target code, then e.g.
   `await import('/home/user/onde-server/server.js'); const app = globalThis.__expressApps[0];`
   `const r = await app.dispatch('DELETE', '/admin/standings/purge/all', { headers: {}, body: {} });`
   `console.log(r.status, JSON.stringify(r.body)); console.log(JSON.stringify(globalThis.__calls));`
   app.listen is a no-op recorder (no socket, no workers). globalThis.__calls records supabase (table + method
   chain), axios, fetch (url + method), s3 (command + input), fcm and anthropic calls. You may shape results with
   globalThis.__supabaseResult = (call) => ({data, error}), globalThis.__fetchResult = (url, opts) => ({status, body}),
   globalThis.__axiosResult = (cfg) => ({status, data}). End with process.exit(0).
   Pure modules can also be imported directly (e.g. services/*.js) and zero-dependency tests run as harnesses.
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-04-middleware-auth-js-requirebasicauth-shar <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-04-middleware-auth-js-requirebasicauth-shar/artifacts/out/check-N.txt (the parent promotes it after you return).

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
