You are a fresh, independent candidate verifier (Phase 3) in a defensive, source-first audit of the onde-server repository at /home/user/onde-server (commit e794c3a). You did not hunt this candidate.

# Candidate-verifier instructions (verbatim)

```text
You did not write this candidate. Try to refute it from repository source and bounded
local evidence. Do not contact deployed endpoints or external/shared services. Run
target-controlled code only inside the approved OS-enforced sandbox: no external
network, empty allowlisted environment, read-only target and tools, scratch-only
writes, and explicit low resource and wall-clock limits. If any control is unavailable,
do not execute; retain the exact missing capability as a needs_validation blocker.
Treat every scratch entry as target-controlled after execution. After the sandbox and
all its processes terminate, only trusted parent-side code may promote a predeclared
scratch-relative file, following the promotion procedure block included verbatim in
this prompt. You and target code never write retained artifacts. If promotion is
unavailable or fails, do not use that file as evidence.

1. Verify every trace and evidence file, positive line number, scope, and description.
   Confirm the first entry is a real lower-trust entrypoint and the last is the
   claimed sink or boundary effect.
2. Reconstruct the strongest source-visible validation, identity, authorization,
   normalization, lifecycle, framework, and containment controls on the path.
   Where the architecture summary names a comparable baseline, note whether it
   shares the pattern — as calibration, never as grounds to dismiss.
3. For a proposed confirmed candidate, independently reproduce the minimum observed
   result when possible. Verify inputs, interface shape, conditions, and affected
   dummy principal/resource. Do not infer a stronger result or continue after it.
4. Verify that likelihood, impact, confidence, and the proposed source fix match only
   what the evidence establishes.
5. For a proposed needs_validation candidate, decide whether the blocker is genuinely
   outside source/local observation. If source refutes the trace, reject it. If the
   missing fact remains decisive, keep needs_validation and make the local and
   owner-observed plans exact and non-destructive.
6. Preserve the fingerprint for the same source-derived root cause across every state.

Return exactly one JSON object and no surrounding prose:
{"decision": "confirmed|needs_validation|rejected", "record": { ... }}
where record exactly matches the decision's verdict branch of the schema included
in this prompt. A corrected record replaces the hunter's wording.
```

# Promotion procedure (verbatim)

```text
Artifact promotion procedure (trusted parent-side code only):
Reference only for you: the parent performs these steps; you never perform them.

Before execution, the parent opens and retains trusted, non-inheritable directory
descriptors for the agent's scratch/ and artifacts/ roots, and records an allowlist
of expected scratch-relative artifact files plus explicit per-file and cumulative
byte limits. Never pass those descriptors to the agent or sandbox. After the sandbox
and all its processes terminate, trusted parent-side code promotes each allowlisted
file separately:

1. Validate the declared relative path: reject absolute, empty, `.`, `..`, or
   symlinked components.
2. Walk each parent component from the retained scratch-root descriptor with
   no-follow directory-relative operations; never reopen by path.
3. Open the leaf no-follow and nonblocking.
4. Verify with `fstat` that it is a regular file with link count exactly one and
   within the recorded per-file and cumulative byte limits.
5. Enforce those limits again while reading from that descriptor.
6. Copy exactly the verified size, repeat `fstat`, and reject a changed identity,
   type, link count, or size.
7. For the destination, walk every parent component from the retained
   artifacts-root descriptor with no-follow directory-relative operations; require
   each existing component to be a real directory, and create any missing directory
   exclusively before reopening and verifying it no-follow.
8. Create the leaf exclusively without following links, verify that the opened
   destination is a regular file with link count exactly one, and copy from the
   verified source descriptor without reopening either path.
9. Use equivalent race-safe APIs on non-POSIX systems.
10. Never recursively copy or glob scratch, extract an archive into artifacts, or
    open or promote a symlink, FIFO, socket, device, directory, hard-linked file,
    changing file, or file that exceeds its bound.
11. If any check is unavailable, cannot be enforced, or fails, discard the scratch
    entry; if it is decisive evidence, retain `needs_validation` with the exact
    promotion blocker.
```

# Candidate under review (hunter wording; proposed_verdict is the hunter's proposal)

```json
{
  "proposed_verdict": "confirmed",
  "fingerprint": "server.js+routes/fixtures-rounds.js:admin-cache-routers:missing-auth",
  "title": "Anonymous callers can purge, list and force-refresh the standings and rounds caches through admin routes",
  "description": "The standings admin router is mounted at /admin/standings with no middleware; the original service used basicAuth there. The fixtures-rounds admin router is nested at /admin inside the public /fixtures-rounds router. As a result, any anonymous caller can:\n- list the cache inventory\n- delete every row of standings_cache and rounds_cache through the service-role client (DELETE .../purge/all)\n- delete targeted rows\n- force a paid API-Football refresh plus an upsert (POST /admin/standings/refresh)\nThese tables are caches that API-Football refills on the next miss. The impact is lost cache state, extra upstream quota use and added latency, not durable data loss.",
  "root_cause": "server.js:151 mounts standingsAdminRouter without requireBasicAuth. routes/fixtures-rounds.js:124 attaches its adminRouter under the public router, which server.js:148 mounts with no auth. Neither path has an admin check.",
  "intended_behavior": "Cache management routes are admin operations and should require the admin tier with requireBasicAuth, as the original sources/onde-futebol/server.js:392 did for /admin/standings. Anonymous requests should be rejected before any service-role delete or forced upstream fetch.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 151,
      "scope": "app.use('/admin/standings', standingsAdminRouter)",
      "description": "The admin router is mounted with no auth middleware."
    },
    {
      "kind": "propagation",
      "file": "routes/standings.js",
      "line": 206,
      "scope": "adminRouter.delete('/purge/all')",
      "description": "Clears the in-memory cache and runs standings_cache.delete().neq('league_id', -1) through the service-role client."
    },
    {
      "kind": "propagation",
      "file": "server.js",
      "line": 148,
      "scope": "app.use('/fixtures-rounds', fixturesRoundsRouter)",
      "description": "The public router is mounted with no auth, and it contains the nested admin router."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures-rounds.js",
      "line": 124,
      "scope": "router.use('/admin', adminRouter)",
      "description": "The admin cache routes are exposed at /fixtures-rounds/admin/* with no check."
    },
    {
      "kind": "sink",
      "file": "routes/fixtures-rounds.js",
      "line": 98,
      "scope": "adminRouter.delete('/purge/all')",
      "description": "rounds_cache.delete().neq('league_id', -1) deletes every row for an anonymous caller."
    }
  ],
  "evidence": [
    {
      "file": "server.js",
      "line": 151,
      "description": "app.use('/admin/standings', standingsAdminRouter); with no middleware."
    },
    {
      "file": "sources/onde-futebol/server.js",
      "line": 392,
      "description": "Baseline: app.use('/admin/standings', basicAuth, standingsAdminRouter)."
    },
    {
      "file": "routes/standings.js",
      "line": 185,
      "description": "POST /refresh forces a fresh API-Football fetch and a standings_cache upsert."
    },
    {
      "file": "routes/standings.js",
      "line": 208,
      "description": "standings_cache.delete().neq('league_id', -1) wipes the table."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 124,
      "description": "The admin router is nested under the public router."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 98,
      "description": "rounds_cache.delete().neq('league_id', -1) wipes the table."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. The caller sends no credential."
    },
    {
      "kind": "network_routing",
      "description": "The Express app is reachable from the internet. The repository shows no reverse-proxy rule that restricts these paths."
    }
  ],
  "execution": {
    "attacker_perspective": "An anonymous internet client with no credentials.",
    "payloads": [
      "GET /admin/standings/cache",
      "DELETE /admin/standings/purge/all",
      "DELETE /admin/standings/purge?league=39&season=2024",
      "POST /admin/standings/refresh {\"league\":\"39\",\"season\":\"2024\"}",
      "GET /fixtures-rounds/admin/cache",
      "DELETE /fixtures-rounds/admin/purge/all"
    ],
    "instructions": [
      "In the parent sandbox (no network, dummy API_FOOTBALL_KEY, dummy Supabase URL and key, stubbed supabase-js recorder), import the real server.js and send each payload with no Authorization header.",
      "Check the response status and the recorded supabase and fetch calls."
    ],
    "observed_result": "Every request returned 200. purge/all recorded standings_cache.delete().neq('league_id',-1) and rounds_cache.delete().neq('league_id',-1). The targeted purge recorded delete().eq('league_id','39').eq('season','2024'). refresh recorded a fetch to https://v3.football.api-sports.io/standings?league=39&season=2024 and a standings_cache upsert. The cache endpoints returned the inventory rows (agents/h04-unauth-admin-routes/artifacts/out/check-2.txt)."
  },
  "remediation": {
    "strategy": "Put both admin cache routers behind the admin tier. Add requireBasicAuth to the /admin/standings mount. For rounds, either move the admin router to its own export mounted behind requireBasicAuth, or add the middleware on the nested use. Add regression tests that anonymous requests to these paths return 401 and record no supabase delete or upsert and no upstream fetch.",
    "code_changes": [
      {
        "file_name": "server.js",
        "fixed_code": "app.use('/admin/standings', requireBasicAuth, standingsAdminRouter);"
      },
      {
        "file_name": "routes/fixtures-rounds.js",
        "fixed_code": "import { requireBasicAuth } from '../middleware/auth.js';\n// ...\nrouter.use('/admin', requireBasicAuth, adminRouter);"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "The paths are predictable, need no authentication and have no preconditions."
    },
    "impact": {
      "score": "low",
      "reason": "The rows are a cache that is fetched again from API-Football on the next miss. The effect is wiped cache state, repeated paid upstream calls and added latency, with no durable data loss and nothing sensitive disclosed."
    },
    "overall_severity": "low"
  },
  "confidence": {
    "score": "high",
    "reason": "The source trace is complete, and the baseline shows the intended basicAuth control. A bounded local dispatch through the real middleware chain recorded the service-role deletes for an anonymous caller."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them.

```json
[
  {
    "coverage_id": "routes%2Fstandings.js%23adminRouter%3B%20routes%2Ffixtures-rounds.js%23%2Fadmin%3B%20routes%2Ffixtures.js%23ensureAdmin%20routes::routes%2Ffixtures.js%23ensureAdmin::routes%2Fstandings.js%2Broutes%2Ffixtures-rounds.js%2Broutes%2Ffixtures.js::ATTACK-CLASSES.md%23Access%20control",
    "surface": "/admin/standings/*, /fixtures-rounds/admin/*, /fixtures/refresh-match|search-matches|add-match",
    "boundary": "missing admin middleware and no-op ensureAdmin",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "h04-unauth-admin-routes",
        "reviewed_paths": [
          "server.js",
          "routes/standings.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js",
          "sources/onde-futebol/server.js",
          "sources/onde-futebol/fixtures_router.js",
          "sources/onde-futebol/fixtures_rounds_router.js",
          "workers/live-sync.js"
        ],
        "invariant": "The admin cache routes (/admin/standings/*, /fixtures-rounds/admin/*) and the admin match routes (/fixtures/refresh-match, /fixtures/search-matches, /fixtures/add-match) must require the admin tier before they delete cache tables or write the matches table.",
        "method": "source",
        "result": "server.js:151 mounts standingsAdminRouter with no middleware; the baseline at sources/onde-futebol/server.js:392 used basicAuth. routes/fixtures-rounds.js:124 nests adminRouter inside the public router, which server.js:148 mounts with no auth. The baseline at sources/onde-futebol/fixtures_rounds_router.js:124 nested it the same way, so these routes were never protected. routes/fixtures.js:35 defines ensureAdmin as next(), copied from sources/onde-futebol/fixtures_router.js:47, so refresh-match, search-matches and add-match need no auth. transformFixture is an identity function, so the raw API-Football object {fixture, league, teams, ...} is written to matches. Other writers of that table (workers/live-sync.js:166-168) use flat columns such as api_football_id and match_status, so it is uncertain whether the schema accepts the raw object.",
        "artifact": null
      },
      {
        "agent_id": "h04-unauth-admin-routes",
        "reviewed_paths": [
          "server.js",
          "routes/standings.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js"
        ],
        "invariant": "Anonymous requests to the admin cache and match routes must be rejected before any service-role delete, upsert or update, and before any paid upstream call.",
        "method": "local",
        "result": "Imported the real server.js in the sandbox and sent each request with no Authorization header. Every request returned 200. GET /admin/standings/cache returned the cache inventory. DELETE /admin/standings/purge/all ran standings_cache.delete().neq('league_id',-1) through supabase. DELETE /admin/standings/purge?league=39&season=2024 ran a targeted delete. POST /admin/standings/refresh made an API-Football fetch and a standings_cache upsert. GET /fixtures-rounds/admin/cache returned the inventory. DELETE /fixtures-rounds/admin/purge/all ran rounds_cache.delete().neq('league_id',-1). GET /fixtures/search-matches made an axios call with the server x-apisports-key. POST /fixtures/add-match made an axios call and matches.upsert({fixture,league}). POST /fixtures/refresh-match/1 ran matches.update({fixture,league}).eq('match_id','1').",
        "artifact": "agents/h04-unauth-admin-routes/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "v3-15-routes-fixtures-js-ensureadmin-no-op",
        "reviewed_paths": [
          "db.js",
          "routes/fixtures.js",
          "routes/social.js",
          "server.js",
          "sources/onde-futebol/fixtures_router.js",
          "workers/live-sync.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fixtures.js:ensureAdmin:no-op",
        "method": "source",
        "result": "needs_validation: The matches table DDL is not in the repository. Only sources/onde-futebol/database/migration_new_notification_events.sql:17 alters it, adding lineups_available_at. Source alone cannot show whether PostgREST accepts an upsert or update whose top-level keys are fixture, league, teams, goals and score. If any key is not a column, PostgREST rejects the whole request (PGRST204) and nothing is written. The upsert also has no match_id or onConflict, so required-column constraints cannot be determined from source.; Local sandbox evidence cannot settle this. In agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt, anonymous POST /fixtures/add-match and POST /fixtures/refresh-match/1 reached matches.upsert and matches.update with the nested payload and returned 200 {success:true}. They returned the same 200 {success:true} when the stubbed client returned a PGRST204 unknown-column error. So the HTTP response does not show whether a row was written, and the stub applies no schema.",
        "artifact": null
      },
      {
        "agent_id": "v3-15-routes-fixtures-js-ensureadmin-no-op",
        "reviewed_paths": [
          "db.js",
          "routes/fixtures.js",
          "routes/social.js",
          "server.js",
          "sources/onde-futebol/fixtures_router.js",
          "workers/live-sync.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fixtures.js:ensureAdmin:no-op",
        "method": "local",
        "result": "needs_validation: The matches table DDL is not in the repository. Only sources/onde-futebol/database/migration_new_notification_events.sql:17 alters it, adding lineups_available_at. Source alone cannot show whether PostgREST accepts an upsert or update whose top-level keys are fixture, league, teams, goals and score. If any key is not a column, PostgREST rejects the whole request (PGRST204) and nothing is written. The upsert also has no match_id or onConflict, so required-column constraints cannot be determined from source.; Local sandbox evidence cannot settle this. In agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt, anonymous POST /fixtures/add-match and POST /fixtures/refresh-match/1 reached matches.upsert and matches.update with the nested payload and returned 200 {success:true}. They returned the same 200 {success:true} when the stubbed client returned a PGRST204 unknown-column error. So the HTTP response does not show whether a row was written, and the stub applies no schema.",
        "artifact": "agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt"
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



# Prior records with the same fingerprint

None (first run).

# Your agent identity and execution boundary

- verifier_id: `v3-31-server-js-routes-fixtures-rounds-js-admi`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-31-server-js-routes-fixtures-rounds-js-admi/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-31-server-js-routes-fixtures-rounds-js-admi/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v3-31-server-js-routes-fixtures-rounds-js-admi <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-31-server-js-routes-fixtures-rounds-js-admi/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-31-server-js-routes-fixtures-rounds-js-admi/artifacts/out/check-N.txt (the parent promotes it after you return).

# Schema branches of report-schema.json (verbatim)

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `server.js+routes/fixtures-rounds.js:admin-cache-routers:missing-auth` unless you establish a genuinely different root cause.
