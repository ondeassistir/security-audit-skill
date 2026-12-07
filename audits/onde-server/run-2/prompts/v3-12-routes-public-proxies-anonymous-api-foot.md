You are a fresh, independent candidate verifier (Phase 3) in a defensive, source-first audit of the onde-server repository at /home/user/audit-src/onde-server (commit aeab46f). You did not hunt this candidate.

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
  "proposed_verdict": "needs_validation",
  "fingerprint": "routes/public-proxies:anonymous-api-football-no-rate-limit",
  "title": "Anonymous API-Football proxy routes still make uncached calls with the server key on every request, with no per-client limit except /trophies",
  "description": "Run-1 N13 is still open. These public routes call API-Football with API_FOOTBALL_KEY on every request, with no auth, cache or per-client limit: /fixtures?id= (5 calls per request), /fixtures/{rounds,events,lineups,players,statistics,predictions,odds}, /predictions?fixture=, /leagues?id= (for a league in the table), and the players leaderboards when no stored rows exist. GET /standings?ttl=0 still skips both caches, forcing a fresh call and a shared standings_cache upsert each time. Invented numeric league/season pairs on /fixtures-rounds each cost one call and write one persistent rounds_cache row. /trophies is now capped at 20 ids and 30 requests a minute per client address, but that still allows 600 upstream calls a minute per address, with no cache. Locally: 10 /fixtures?id= requests made 50 upstream calls, 10 /standings?ttl=0 requests made 10 calls and 10 upserts, and /trophies allowed 600 calls before the first 429. Whether this exhausts or overbills the API-Football plan, which the Render live-sync worker also uses, depends on plan limits and any edge control, and neither is in the repository.",
  "claimed_root_cause": "The public routers call fetch or axios directly with process.env.API_FOOTBALL_KEY: routes/fixtures.js:20-33 fetchFromApi (used at 58-63 and in the sub-routes), routes/predictions.js:35, routes/standings.js:94 (forced by ttl === '0' at line 137), routes/fixtures-rounds.js:19, routes/leagues.js:153 and routes/players.js:359. server.js:148-160 mounts them without any limiter. The only limiter in use is ipRateLimit on /trophies (routes/trophies.js:33), and its per-client budget still multiplies by 20 ids per request.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 149,
      "scope": "app.use('/fixtures', fixturesRouter)",
      "description": "Mounted with no auth or limiter. /predictions (148), /fixtures-rounds (152), /leagues (153), /standings (154), /players (156) and /trophies (160) are mounted the same way."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures.js",
      "line": 58,
      "scope": "router.get('/') id branch",
      "description": "Five parallel fetchFromApi calls per anonymous ?id= request, with no cache."
    },
    {
      "kind": "propagation",
      "file": "routes/standings.js",
      "line": 137,
      "scope": "publicRouter.get('/')",
      "description": "ttl=0 sets forceFresh, which skips the memory and DB caches."
    },
    {
      "kind": "sink",
      "file": "routes/fixtures.js",
      "line": 28,
      "scope": "fetchFromApi",
      "description": "fetch to v3.football.api-sports.io with x-apisports-key = API_FOOTBALL_KEY."
    }
  ],
  "evidence": [
    {
      "file": "routes/standings.js",
      "line": 121,
      "description": "Each forced fetch upserts the shared standings_cache row for the caller-chosen league/season."
    },
    {
      "file": "routes/trophies.js",
      "line": 33,
      "description": "30 requests a minute per clientIp x MAX_IDS 20 (line 32) = 600 upstream calls a minute per address."
    },
    {
      "file": "routes/predictions.js",
      "line": 35,
      "description": "axios.get to /predictions with the server key on every request, with no cache."
    },
    {
      "file": "middleware/auth.js",
      "line": 223,
      "description": "The generic rateLimit middleware is still defined and still mounted nowhere."
    }
  ],
  "blockers": [
    "The API-Football plan's daily and per-minute quota, and whether going over it gives a hard 429 or billed overage, are not in the repository.",
    "Whether any edge layer (Coolify Traefik middleware, WAF) rate-limits or caches these GET routes on api.ondeassistir.tv is not visible. Render's workers share the same key per the remediation log, but that is unobserved here."
  ],
  "validation_plan": {
    "local": "Re-run agents/s05-paid-proxies-limiter/artifacts/out/check-2.txt style dispatch: N anonymous requests per route through the real server.js with stubbed fetch, counting api-sports.io calls (observed 5 per /fixtures?id=, 1 per other route, 600 per minute per address on /trophies).",
    "deployment": "Owner reads the API-Football dashboard for the plan's daily and per-minute limits and overage policy, and checks the Coolify Traefik labels/middlewares on onde-server-api for any rateLimit or cache on /fixtures, /predictions, /standings, /leagues, /players and /trophies."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them.

```json
[
  {
    "coverage_id": "routes%2Ffixtures.js%23GET%20%2F%3B%20routes%2Fpredictions.js%23GET%20%2F%3B%20routes%2Fvideos.js%23GET%20%2Fmatch-videos%2F%3AmatchId%3B%20routes%2Fstandings.js%23GET%20%2F%3B%20routes%2Ffixtures-rounds.js%23GET%20%2F%3B%20routes%2Ftrophies.js%23GET%20%2F::absence%20of%20rate%20limiting%20and%20cache%20bounds::routes%20%28public%20data%20proxies%29::RESOURCE-EXHAUSTION-AND-AVAILABILITY.md%23Pre-authentication%20work%20imbalance",
    "surface": "anonymous data proxies and in-memory caches",
    "boundary": "per-request paid upstream calls and unbounded caches",
    "attack_class": "Resource exhaustion",
    "checks": [
      {
        "agent_id": "s05-paid-proxies-limiter",
        "reviewed_paths": [
          "routes/videos.js",
          "services/youtube.js",
          "server.js"
        ],
        "invariant": "An anonymous /match-videos request must not start an uncapped run of paid YouTube search.list calls. The prior refresh=true fan-out (C9) must be closed, and no other anonymous path may reach the same fan-out.",
        "method": "local",
        "result": "The refresh=true path now needs Basic Auth (routes/videos.js:92) and regions are limited to a canonical allowlist. Any cache miss still runs the full fan-out with no authentication: a new (matchId, region-set) key, an entry older than 24 hours, or several concurrent identical requests. When search returns nothing, the default BR request made 140 search.list calls (quota_used=14000). One request for all 7 regions made 380 calls. Three concurrent identical anonymous US,UK requests made 480 calls (160 each) and 3 cache upserts, so concurrent requests are not merged into one fetch. An anonymous refresh=true for an uncached region still made 20 calls. Every call carried the server YOUTUBE_API_KEY.",
        "artifact": "agents/s05-paid-proxies-limiter/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s05-paid-proxies-limiter",
        "reviewed_paths": [
          "routes/fixtures.js",
          "routes/predictions.js",
          "routes/standings.js",
          "routes/fixtures-rounds.js",
          "routes/trophies.js",
          "middleware/client-ip.js",
          "server.js"
        ],
        "invariant": "Anonymous API-Football proxy routes must be bounded per client or served from a cache the caller cannot bypass. The /trophies cap (prior C5) must hold.",
        "method": "local",
        "result": "There is still no per-client limit. Ten anonymous /fixtures?id=1 requests made 50 upstream calls. Ten requests each to /predictions, /fixtures/odds and /fixtures/events made 10 calls per route. /standings?ttl=0 made 10 calls and 10 standings_cache upserts for 10 requests. Without ttl it made 0 calls, so the cache works only when the caller does not opt out. Ten /fixtures-rounds requests with invented numeric league ids made 10 persistent rounds_cache upserts. /trophies is now capped: one client got 30x200 then 429 for 20 ids per request, which is still 600 upstream calls a minute per client address, and 21 ids returns 400 with no calls.",
        "artifact": "agents/s05-paid-proxies-limiter/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "s05-paid-proxies-limiter",
        "reviewed_paths": [
          "routes/standings.js"
        ],
        "invariant": "The in-memory standings cache must have a bound on key cardinality or an eviction path for unvalidated league/season keys.",
        "method": "local",
        "result": "Each anonymous /standings request with a distinct 4 KB league value added a memoryCache entry that is never evicted. Retained heap after GC grew by 8.2 MiB after 2000 requests and by 16.5 MiB after 4000, about 4.3 KB per request and linear. memoryCache (routes/standings.js:16) has no size limit, and its TTL is checked only on read.",
        "artifact": "agents/s05-paid-proxies-limiter/artifacts/out/check-5.txt"
      },
      {
        "agent_id": "s05-paid-proxies-limiter",
        "reviewed_paths": [
          "routes/fixtures-rounds.js"
        ],
        "invariant": "A current=true answer must not replace the shared rounds_cache row (prior confirmed C-record rounds-cache-key-ignores-current), and anonymous callers must not force a fresh fetch.",
        "method": "source",
        "result": "Closed. getCachedRounds reads and upserts rounds_cache only when current is false (routes/fixtures-rounds.js:41-66). current=true answers stay in memory only, with a 10-minute TTL. ttl=0 is no longer read (lines 79-92), league and season must be numeric (line 84), and the memory map is capped at 2000 keys (lines 71-76). What remains: any invented numeric league/season pair costs one API-Football call and writes one persistent rounds_cache row. This is included in the anonymous API-Football candidate.",
        "artifact": null
      },
      {
        "agent_id": "s05-paid-proxies-limiter",
        "reviewed_paths": [
          "routes/leagues.js",
          "routes/players.js"
        ],
        "invariant": "Other public API-Football fallbacks are bounded.",
        "method": "source",
        "result": "GET /leagues?id= makes one API-Football call per request for any league that exists in the leagues table (routes/leagues.js:150-153). The players leaderboards fall back to a live call when no stored rows exist for a league/season (routes/players.js:359). Neither has a cache or limiter. Both are variants of the anonymous API-Football candidate.",
        "artifact": null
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

### RESOURCE-EXHAUSTION-AND-AVAILABILITY.md

## Validation rules (apply before reporting ANY finding here)

1. Name untrusted input, requester work, service amplification or retained resource, shared blast radius, and recovery. Missing limits without concrete shared impact are hardening.
2. Confirm no source-visible upstream, parser, queue, tenant, or framework bound prevents the path. Unknown deployed controls require `needs_validation`.
3. For superlinear behavior, establish the accepted complexity and bounded local growth. For leaks, show repeatable retention after cleanup should occur. For fatal paths, identify process/supervisor isolation.
4. Prioritize by low requester work, unauthenticated reachability, cross-tenant scope, persistence, and poor recovery; do not validate with availability impact.
5. Return `confirmed` only with safe local proof and meaningful shared effect. Return `needs_validation` with the exact upstream limit, topology, quota, or recovery observation an owner must check.

# Prior records with the same fingerprint (run 1 at e794c3a; source has since changed, so this is input, not proof)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "routes/public-proxies:anonymous-api-football-no-rate-limit",
  "title": "Anonymous API-Football proxy routes make uncached calls with the server key on every request, with no per-client limit",
  "description": "Several routes that need no authentication call API-Football with the server's API_FOOTBALL_KEY on every request. There is no response cache and no per-client limit in front of them. GET /fixtures?id=N makes 5 upstream calls per request (fixtures, events, lineups, statistics, players). Each of these makes 1 upstream call per request: GET /fixtures?team=&last|next=, GET /fixtures/{rounds,events,lineups,players,statistics,predictions,odds}, GET /predictions?fixture= and GET /leagues?id= (when the league exists in the leagues table). GET /standings and GET /fixtures-rounds normally use a memory cache and a DB cache, but any caller can send ttl=0 to skip both and force a fresh upstream call. League or season strings the server has not seen before also miss the cache. Player leaderboards for league and season pairs with no stored rows fall back to a live call. The repository defines a rateLimit middleware, but nothing mounts it, and Express sets no global limiter. The 400 ms throttle in services/api-football.js only covers the live-sync worker, which uses the same key. Sustained anonymous traffic can therefore spend the API-Football quota that the live-sync worker also depends on. Whether that actually exhausts the quota depends on the plan's limits and on any edge rate limit or cache, and neither is in the repository.",
  "claimed_root_cause": "The public data-proxy routes call fetch or axios directly with process.env.API_FOOTBALL_KEY. They have no response cache (or one that a caller-controlled ttl=0 bypasses) and no per-client rate limit. The only generic limiter, rateLimit in middleware/auth.js:158, is never mounted on any route or app.use. The throttle in services/api-football.js applies only to its own callers (workers/live-sync.js), not to the routes, so route traffic and the worker draw on the same key's quota with no source-visible budget between them.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 145,
      "scope": "app.use('/fixtures', fixturesRouter)",
      "description": "The fixtures router is mounted with no auth or rate-limit middleware. /predictions (line 144), /fixtures-rounds (148), /leagues (149) and /standings (150) are mounted the same way. The only global middleware is cors and express.json (lines 59 and 90)."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures.js",
      "line": 54,
      "scope": "router.get('/') id branch",
      "description": "When id is set and ids is not, five fetchFromApi calls run in parallel for every request (lines 56-62). The results are not cached."
    },
    {
      "kind": "propagation",
      "file": "routes/standings.js",
      "line": 137,
      "scope": "publicRouter.get('/')",
      "description": "forceFresh = ttl === '0' comes straight from the anonymous query string. getCachedStandings (lines 100-122) then skips the memory and standings_cache lookups and calls fetchStandingsFromAPI every time. routes/fixtures-rounds.js:69 does the same for rounds."
    },
    {
      "kind": "sink",
      "file": "routes/fixtures.js",
      "line": 27,
      "scope": "fetchFromApi",
      "description": "Calls fetch to https://v3.football.api-sports.io with the header x-apisports-key: API_FOOTBALL_KEY (line 16). Each anonymous request triggers one paid upstream call per invocation."
    }
  ],
  "evidence": [
    {
      "file": "middleware/auth.js",
      "line": 158,
      "description": "rateLimit (100 requests per minute per req.ip) is defined, but no route or app.use mounts it. The only other limiters are local to routes/own-auth.js (sign-in) and the heartbeat in routes/fcm.js."
    },
    {
      "file": "routes/predictions.js",
      "line": 35,
      "description": "axios.get to API-Football /predictions with the server key on every anonymous request. There is no cache."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 69,
      "description": "A caller-supplied ttl=0 sets forceFresh and skips both the memory cache and the rounds_cache table before the upstream fetch."
    },
    {
      "file": "routes/leagues.js",
      "line": 153,
      "description": "For an existing league id, fetch to API-Football /leagues?id= runs on every request with no cache."
    },
    {
      "file": "routes/players.js",
      "line": 359,
      "description": "When the leaderboard table has no rows for the caller's league and season, the route makes a live API-Football call each time."
    },
    {
      "file": "workers/live-sync.js",
      "line": 119,
      "description": "The live-sync worker calls API-Football through services/api-football.js with the same key and backs off on 429. Route traffic that exhausts the quota therefore also degrades match syncing."
    },
    {
      "file": "routes/standings.js",
      "line": 105,
      "description": "The memory and DB cache checks are skipped when forceFresh is true, so ttl=0 always reaches the upstream fetch at line 94."
    }
  ],
  "blockers": [
    "The API-Football plan's daily and per-minute request quota, and what happens when it is exceeded (hard 429 or paid overage), are not in the repository. Whether anonymous traffic can exhaust the quota shared with workers/live-sync.js cannot be decided from source.",
    "Whether an edge layer in front of the Coolify deployment (Cloudflare, WAF, or Traefik middleware) rate-limits or caches GET /fixtures, /predictions, /standings, /fixtures-rounds and /leagues is not visible in source. Such a layer would bound or remove the shared impact."
  ],
  "validation_plan": {
    "local": "Observed in the sandbox through the real server.js routing (agents/v3-18-routes-public-proxies-anonymous-api-foot/artifacts/out/check-1.txt). 120 sequential anonymous GET /predictions?fixture=1 requests from one IP all returned 200 and made 120 axios calls carrying x-apisports-key. GET /fixtures?id=1 made 5 upstream calls per request (10 for 2 requests). Each of /fixtures?team=33&last=5, /fixtures/events, /fixtures/odds and /leagues?id=39 made 1 upstream call per request. Plain /standings made 1 call across 3 requests (cached), but /standings?...&ttl=0 and /fixtures-rounds?...&ttl=0 made 1 call per request (3 for 3). Nothing more can be decided locally.",
    "deployment": "The owner checks the API-Football dashboard for the plan's daily and per-minute limits, the overage policy, and recent usage split by caller if available. The owner also checks the Cloudflare and Coolify Traefik configuration for any per-IP rate limit or cache rule on /fixtures, /predictions, /standings, /fixtures-rounds, /leagues and /players. The live service does not need to be probed. If neither layer bounds anonymous request volume, the fix is to mount a per-IP limiter on these routers, ignore ttl=0 for unauthenticated callers, and add short TTL caches keyed on validated integer ids."
  }
}
```

# Your agent identity and execution boundary

- verifier_id: `v3-12-routes-public-proxies-anonymous-api-foot`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-12-routes-public-proxies-anonymous-api-foot/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-12-routes-public-proxies-anonymous-api-foot/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v3-12-routes-public-proxies-anonymous-api-foot <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-12-routes-public-proxies-anonymous-api-foot/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-12-routes-public-proxies-anonymous-api-foot/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `routes/public-proxies:anonymous-api-football-no-rate-limit` unless you establish a genuinely different root cause.
