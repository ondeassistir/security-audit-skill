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
  "fingerprint": "routes/tennis.js:tournament-proxy:anonymous-uncached-rapidapi-spend",
  "title": "Anonymous /api/tennis/tournament/:id spends the operator's RapidAPI tennis quota once per request, with no auth, cache or rate limit",
  "description": "GET /api/tennis/tournament/:id is mounted at server.js:168 with no route middleware. On every request routes/tennis.js makes one upstream fetch to the RapidAPI tennis host and attaches the server-held TENNIS_API_KEY (or the VITE_TENNIS_API_KEY fallback). The only in-repo caller is the admin panel's tournament-import form, which sends no credentials. The route has no cache, no id validation and no per-client limit. The shared rateLimit middleware exists in middleware/auth.js but is never mounted. Global middleware does not gate the route either: cors accepts any request without an Origin header, and express.json only parses bodies. As a result, every anonymous scripted request costs the operator one RapidAPI call. Because the decoded :id is put straight into the upstream path, the caller can also choose other paths on the same host (the path-injection aspect is owned by a peer finding). I reproduced this locally in the sandbox through the real router (agents/v3-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt). 120 identical anonymous requests from one IP returned 120x 200 and made 120 upstream calls. 30 distinct ids made 30 more. A non-numeric id was forwarded too. All 151 calls carried the server key, and no 429 was returned. The source does not show the real-world effect. If the plan has a hard cap, attackers can use up the quota and break admin tournament imports until it resets. If it allows paid overage, they can run up the operator's RapidAPI bill. Either outcome needs the key to be set in the current Coolify deployment and no edge rate limit in front of the route.",
  "claimed_root_cause": "routes/tennis.js:16-55 calls fetch on every request to https://<TENNIS_API_HOST>/api/tennis/tournament/${id} with x-rapidapi-key = TENNIS_API_KEY. There is no auth check, no cache lookup, and no id format check before the paid call. server.js:168 mounts the router with no auth or rate-limit middleware. middleware/auth.js:158 defines rateLimit, but nothing in the repo mounts it.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 168,
      "scope": "app.use('/api/tennis', tennisRouter)",
      "description": "Tennis router mounted with no auth or rate-limit middleware. The only global middleware are cors (server.js:59, which accepts requests without an Origin header) and express.json (server.js:90). Neither authenticates or limits."
    },
    {
      "kind": "propagation",
      "file": "routes/tennis.js",
      "line": 17,
      "scope": "router.get('/tournament/:id')",
      "description": "id is read from the decoded path parameter with no format, numeric or length check. A non-numeric id was forwarded upstream in local check-1."
    },
    {
      "kind": "propagation",
      "file": "routes/tennis.js",
      "line": 33,
      "scope": "router.get('/tournament/:id')",
      "description": "The upstream URL is built from the configured tennis host and the caller's id. There is no cache lookup or deduplication before it."
    },
    {
      "kind": "sink",
      "file": "routes/tennis.js",
      "line": 36,
      "scope": "router.get('/tournament/:id')",
      "description": "fetch to the RapidAPI tennis host with x-rapidapi-key set to the server key (line 39). This is one billed upstream call per anonymous request, and the upstream body is relayed to the caller at line 55."
    }
  ],
  "evidence": [
    {
      "file": "routes/tennis.js",
      "line": 19,
      "description": "The server-held TENNIS_API_KEY (falling back to VITE_TENNIS_API_KEY) is read on every request and attached to the proxied call. If neither is set, the route returns 500 without calling upstream (line 25)."
    },
    {
      "file": "middleware/auth.js",
      "line": 158,
      "description": "rateLimit middleware (100 requests/min per user or IP) is defined, but server.js, routes/ and services/ never mount it. The tennis route therefore has no source-visible per-client limit."
    },
    {
      "file": "server.js",
      "line": 59,
      "description": "Global cors middleware returns callback(null, true) when there is no Origin header, so scripted non-browser clients reach the route unrestricted."
    },
    {
      "file": "sources/onde-futebol-admin/src/App.jsx",
      "line": 6276,
      "description": "The only in-repo caller is the admin panel's tournament-import form. It builds /api/tennis/tournament/${tournamentId} and sends a plain GET with no credentials, so the paid proxy serves an admin feature but anyone can call it."
    },
    {
      "file": ".env.example",
      "line": 46,
      "description": "TENNIS_API_KEY is part of the server's documented configuration. legacy render.yaml:56 also provisions it, but the current Coolify deployment's environment is not visible in source."
    }
  ],
  "blockers": [
    "The RapidAPI tennis plan's request quota (daily or monthly), and whether calls beyond it are blocked (hard cap) or billed as per-request overage, are not in the repository. This fact decides whether the impact is operator spend or denial of the admin tournament-import feature.",
    "Whether TENNIS_API_KEY (or VITE_TENNIS_API_KEY) is actually set in the current Coolify deployment is not visible: render.yaml is legacy, and without the key the route returns 500 with no upstream call.",
    "Whether an edge layer in front of the Coolify deployment (Cloudflare, or Traefik middleware) applies a per-IP rate limit, bot rule or cache to /api/tennis/* is not visible in source."
  ],
  "validation_plan": {
    "local": "Already observed in agents/v3-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt. Setup: sandbox, real server.js router, dummy TENNIS_API_KEY, recording fetch stub, no network. 120 identical anonymous GET /api/tennis/tournament/2363 requests from one IP with no headers returned 120x 200 and made 120 upstream fetches to https://tennisapi1.p.rapidapi.com/api/tennis/tournament/2363. 30 distinct ids made 30 more. GET /api/tennis/tournament/abc returned 200 and made 1 upstream fetch. All 151 calls carried the server x-rapidapi-key, and no 429 was returned. Regression test after the fix, using the same harness: an anonymous request returns 401/403 with zero upstream fetches; a non-numeric id returns 400 with zero upstream fetches; repeated identical ids make at most one upstream fetch within the cache TTL; requests over the per-client limit return 429 with no upstream fetch.",
    "deployment": "All checks are read-only and done by the owner; nobody probes the live service. (1) In the Coolify app settings, confirm whether TENNIS_API_KEY or VITE_TENNIS_API_KEY is set for onde-server. (2) In the RapidAPI developer dashboard for the tennis app, record the plan's quota, whether overage is billed or hard-blocked, current usage, and any unexplained request volume to /api/tennis/tournament/* in the analytics. (3) In the Cloudflare and Coolify/Traefik configuration, check for any rate-limit, WAF or cache rule covering /api/tennis/*. If the key is set and no edge limit exists, the impact is operator spend under an overage plan, or loss of admin imports until reset under a hard-capped plan."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Ftennis.js%23GET%20%2Ftournament%2F%3Aid::server.js%23app.use%28%27%2Fapi%2Ftennis%27%2C%20tennisRouter%29::routes%2Ftennis.js::RESOURCE-EXHAUSTION-AND-AVAILABILITY.md%23Pre-authentication%20work%20imbalance",
    "surface": "GET /api/tennis/tournament/:id (anonymous RapidAPI tennis proxy)",
    "boundary": "anonymous internet request versus operator-paid RapidAPI tennis quota (TENNIS_API_KEY), with no cache, rate limit or auth",
    "attack_class": "Pre-authentication work imbalance",
    "checks": [
      {
        "agent_id": "h12-tennis-spend",
        "reviewed_paths": [
          "routes/tennis.js",
          "server.js",
          "middleware/auth.js"
        ],
        "invariant": "An anonymous request must not cause an operator-paid RapidAPI tennis call unless it passes an auth, cache, or per-client rate gate first",
        "method": "source",
        "result": "server.js:168 mounts tennisRouter at /api/tennis with no middleware. The global middleware (server.js:59-90) is only cors, which allows any request without an Origin header, and express.json. routes/tennis.js:16-55 makes one fetch to https://<TENNIS_API_HOST>/api/tennis/tournament/${id} on every request, with x-rapidapi-key = TENNIS_API_KEY (lines 19, 33, 36-41). There is no cache, no id validation, no timeout, and no auth. middleware/auth.js:158 defines rateLimit, but nothing in server.js, routes/ or services/ mounts it. Only this route uses TENNIS_API_KEY, so the quota's only consumer is this anonymous proxy.",
        "artifact": null
      },
      {
        "agent_id": "h12-tennis-spend",
        "reviewed_paths": [
          "sources/onde-futebol-admin/src/App.jsx",
          "sources/onde-futebol-admin/server/notificationServer.js",
          "render.yaml",
          ".env.example"
        ],
        "invariant": "Who legitimately calls this route and what the quota protects",
        "method": "source",
        "result": "The only in-repo caller is the admin panel's tournament-import form (sources/onde-futebol-admin/src/App.jsx:6276-6282). It sends a plain GET with no credentials. The legacy notificationServer.js:431 had the same unauthenticated route. render.yaml:56-59 and .env.example:45-47 show TENNIS_API_KEY is provisioned in deployment. So an admin-only import feature is reachable by anyone and spends the operator's RapidAPI key.",
        "artifact": null
      },
      {
        "agent_id": "h12-tennis-spend",
        "reviewed_paths": [
          "routes/tennis.js",
          "server.js"
        ],
        "invariant": "Repeated or distinct anonymous requests are not deduplicated, cached, or limited before the paid upstream call",
        "method": "local",
        "result": "I imported the real server.js and dispatched requests through the real router in the parent sandbox with a dummy TENNIS_API_KEY and the recording fetch stub (no network), all from one client IP and with no headers. 100 identical requests to /api/tennis/tournament/2363 returned 100x 200 and made 100 upstream fetches. 50 distinct ids made 50 upstream fetches. Every call carried the server x-rapidapi-key. No 429 was returned. An encoded-slash id produced https://tennisapi1.p.rapidapi.com/api/tennis/tournament/1/../../search/x, so the spend can target any endpoint on the same host (path injection itself is peer-owned).",
        "artifact": "agents/h12-tennis-spend/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-21-routes-tennis-js-tournament-proxy-anonym",
        "reviewed_paths": [
          ".env.example",
          "middleware/auth.js",
          "routes/tennis.js",
          "server.js",
          "sources/onde-futebol-admin/src/App.jsx"
        ],
        "invariant": "Phase 3 independent verification of routes/tennis.js:tournament-proxy:anonymous-uncached-rapidapi-spend",
        "method": "source",
        "result": "needs_validation: The RapidAPI tennis plan's request quota (daily or monthly), and whether calls beyond it are blocked (hard cap) or billed as per-request overage, are not in the repository. This fact decides whether the impact is operator spend or denial of the admin tournament-import feature.; Whether TENNIS_API_KEY (or VITE_TENNIS_API_KEY) is actually set in the current Coolify deployment is not visible: render.yaml is legacy, and without the key the route returns 500 with no upstream call.; Whether an edge layer in front of the Coolify deployment (Cloudflare, or Traefik middleware) applies a per-IP rate limit, bot rule or cache to /api/tennis/* is not visible in source.",
        "artifact": null
      },
      {
        "agent_id": "v3-21-routes-tennis-js-tournament-proxy-anonym",
        "reviewed_paths": [
          ".env.example",
          "middleware/auth.js",
          "routes/tennis.js",
          "server.js",
          "sources/onde-futebol-admin/src/App.jsx"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/tennis.js:tournament-proxy:anonymous-uncached-rapidapi-spend",
        "method": "local",
        "result": "needs_validation: The RapidAPI tennis plan's request quota (daily or monthly), and whether calls beyond it are blocked (hard cap) or billed as per-request overage, are not in the repository. This fact decides whether the impact is operator spend or denial of the admin tournament-import feature.; Whether TENNIS_API_KEY (or VITE_TENNIS_API_KEY) is actually set in the current Coolify deployment is not visible: render.yaml is legacy, and without the key the route returns 500 with no upstream call.; Whether an edge layer in front of the Coolify deployment (Cloudflare, or Traefik middleware) applies a per-IP rate limit, bot rule or cache to /api/tennis/* is not visible in source.",
        "artifact": "agents/v3-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-1.txt"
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

### RESOURCE-EXHAUSTION-AND-AVAILABILITY.md

## Validation rules (apply before reporting ANY finding here)

1. Name untrusted input, requester work, service amplification or retained resource, shared blast radius, and recovery. Missing limits without concrete shared impact are hardening.
2. Confirm no source-visible upstream, parser, queue, tenant, or framework bound prevents the path. Unknown deployed controls require `needs_validation`.
3. For superlinear behavior, establish the accepted complexity and bounded local growth. For leaks, show repeatable retention after cleanup should occur. For fatal paths, identify process/supervisor isolation.
4. Prioritize by low requester work, unauthenticated reachability, cross-tenant scope, persistence, and poor recovery; do not validate with availability impact.
5. Return `confirmed` only with safe local proof and meaningful shared effect. Return `needs_validation` with the exact upstream limit, topology, quota, or recovery observation an owner must check.

# Your agent identity and execution boundary

- verifier_id: `v5-21-routes-tennis-js-tournament-proxy-anonym`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-21-routes-tennis-js-tournament-proxy-anonym/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-21-routes-tennis-js-tournament-proxy-anonym/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-21-routes-tennis-js-tournament-proxy-anonym <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-21-routes-tennis-js-tournament-proxy-anonym/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/tennis.js:tournament-proxy:anonymous-uncached-rapidapi-spend"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
