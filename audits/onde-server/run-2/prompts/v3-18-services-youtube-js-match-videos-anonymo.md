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
  "proposed_verdict": "confirmed",
  "fingerprint": "services/youtube.js:match-videos-anonymous-cache-miss-search-fanout",
  "title": "Anonymous /match-videos/:id cache misses still run 140 to 380 YouTube search.list calls per request, with no limit and no request coalescing",
  "description": "The run-1 fix (C9) moved refresh=true behind Basic Auth and canonicalised the region list. The fan-out itself still runs for any anonymous request whose (matchId, sorted region set) key has no cache row younger than 24 hours. With 7 allowed regions there are 127 region sets per match, and any fixture id in fixtures or match_details qualifies. fetchMatchVideos loops over 4 video types and up to 5 query variants, and makes one search.list call (100 quota units in the code's own accounting) for every approved channel in the chosen regions. There is no total budget, no auth, no per-client limit, and no single-flight for concurrent misses. The 200 ms and 500 ms sleeps make each fetch take more than a minute, so concurrent identical requests each repeat the full set. In a bounded local check, one anonymous all-region request on a match with no results made 380 search calls (38,000 units). The default BR request made 140. Three concurrent identical requests made 480. YouTube's default project quota is 10,000 units a day, so a single request can use it up. Once the quota is exhausted, searchVideos swallows quotaExceeded and returns an empty list, and that empty list is cached for 24 hours for every match fetched during the outage. The match-video feature degrades for all users until the quota resets and the cache rows expire. The owner's remediation log says 'about 20 searches' for this first fetch, which understates the source-visible worst case.",
  "root_cause": "routes/videos.js:92-103 serves the cache only when a fresh row exists. Otherwise, for any anonymous caller, it goes to processMatchVideos (lines 151 and 160) and youtubeService.fetchMatchVideos (line 207). services/youtube.js:332-369 loops over 4 types x up to 5 queries, and searchVideos (lines 208-229) makes one axios search call per approved channel, with no total call budget. No auth middleware, rate limiter or in-flight dedupe sits on the route (server.js:162-163), and the cache key multiplies by 127 region subsets per match.",
  "intended_behavior": "Anonymous callers should only read cached video results, or trigger at most a small, fixed search budget per match per period. Concurrent misses should share one in-flight fetch. Refreshes should come from a background job or an authenticated admin path. Quota errors should not be cached as empty results for 24 hours.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 163,
      "scope": "app.use('/', videosRouter)",
      "description": "The videos router is mounted at the root and at /videos (line 162) with no auth or rate-limit middleware."
    },
    {
      "kind": "propagation",
      "file": "routes/videos.js",
      "line": 92,
      "scope": "router.get('/match-videos/:matchId')",
      "description": "The cache is consulted, but a miss for the (matchId, region set) key falls through for anonymous callers. refresh=true without Basic credentials also reads the cache first and then fetches on a miss."
    },
    {
      "kind": "propagation",
      "file": "routes/videos.js",
      "line": 207,
      "scope": "processMatchVideos",
      "description": "Calls youtubeService.fetchMatchVideos with the caller-chosen region set (up to 19 distinct channels)."
    },
    {
      "kind": "propagation",
      "file": "services/youtube.js",
      "line": 332,
      "scope": "fetchMatchVideos",
      "description": "Loops over 4 types and up to 5 query variants (line 341). With no results, it never stops early."
    },
    {
      "kind": "sink",
      "file": "services/youtube.js",
      "line": 228,
      "scope": "searchVideos",
      "description": "One search.list call per channel with the server YOUTUBE_API_KEY (quotaUsed += 100 at line 229)."
    }
  ],
  "evidence": [
    {
      "file": "routes/videos.js",
      "line": 92,
      "description": "Only refresh=true requires Basic Auth. A cache miss is served to anonymous callers by a live fetch."
    },
    {
      "file": "services/youtube.js",
      "line": 208,
      "description": "The per-channel loop makes a separate search.list call for each approved channel."
    },
    {
      "file": "services/youtube.js",
      "line": 363,
      "description": "The query loop stops early only after 3 queries when results exist. With no results all 5 queries run per type."
    },
    {
      "file": "services/youtube.js",
      "line": 246,
      "description": "quotaExceeded breaks the channel loop and returns an empty list. cacheMatchVideos (routes/videos.js:217) then stores it for 24 hours (services/youtube.js:533)."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. Any anonymous internet client."
    },
    {
      "kind": "data_state",
      "description": "The matchId must exist in fixtures (for the given league and season year) or in match_details. Fixture ids are public through the app's own /fixtures listings."
    },
    {
      "kind": "third_party_dependency",
      "description": "The project-level YouTube Data API daily quota decides how many such requests exhaust it. The default is 10,000 units, and one worst-case request uses 38,000."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated client sending ordinary GET requests.",
    "payloads": [
      "GET /match-videos/1000001?league=39&season=2026",
      "GET /match-videos/1000001?league=39&season=2026&region=BR,DE,ES,FR,IT,UK,US",
      "3 concurrent x GET /match-videos/1000001?league=39&season=2026&region=US,UK"
    ],
    "instructions": [
      "In the parent sandbox (no network, stubbed axios, fetch and Supabase), import server.js and shape Supabase so the match exists and match_youtube_videos has no cached row. The axios stub returns empty search items. YouTubeService.sleep is replaced with an immediate resolve.",
      "Dispatch the payload requests through the real Express app with no Authorization header and count recorded axios calls to googleapis.com/youtube/v3/search."
    ],
    "observed_result": "BR default: 200, quota_used=14000, 140 search.list calls. All 7 regions: 380 search.list calls in one request. Three concurrent identical US,UK requests: 480 calls and 3 cache upserts. Anonymous refresh=true on an uncached FR set: 20 calls. All calls carried the server key (agents/s05-paid-proxies-limiter/artifacts/out/check-1.txt)."
  },
  "remediation": {
    "strategy": "Make the anonymous path cache-only, or bound it. Apply a per-client ipRateLimit to /match-videos. Keep a per-process in-flight map keyed by (matchId, regions) so concurrent misses share one fetch. Give fetchMatchVideos a hard per-request search budget (for example, at most 8 search calls) and a per-match daily cooldown. Do not cache an empty result produced by a quota error. Move first fetches to the background worker for matches the app lists.",
    "code_changes": [
      {
        "file_name": "routes/videos.js",
        "fixed_code": "import { ipRateLimit } from '../middleware/client-ip.js';\nconst videosLimit = ipRateLimit({ limit: 10, windowMs: 60_000 });\nconst inFlight = new Map();\nrouter.get('/match-videos/:matchId', videosLimit, async (req, res) => { /* ...existing validation and cache read... */\n  // on a miss:\n  const key = `${matchId}|${Array.isArray(regions) ? regions.join(',') : regions}`;\n  if (!inFlight.has(key)) inFlight.set(key, youtubeService.fetchMatchVideos(searchData, regions, { maxSearchCalls: 8 }).finally(() => inFlight.delete(key)));\n  const videos = await inFlight.get(key);\n  /* ... */ });"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "Anonymous, needs only a public fixture id, and one request is enough. 127 region sets per match and concurrent requests supply fresh misses at will."
    },
    "impact": {
      "score": "medium",
      "reason": "It can exhaust the shared YouTube Data API quota for the day. The match-video feature then degrades for every user, and empty results stay cached for 24 hours. There is no data exposure or code execution."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "medium",
    "reason": "The fan-out counts were observed through the real route and service code with stubbed upstreams. The real project quota is not visible, but the code's own accounting puts one request above the default daily quota."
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

None.

# Your agent identity and execution boundary

- verifier_id: `v3-18-services-youtube-js-match-videos-anonymo`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-18-services-youtube-js-match-videos-anonymo/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v3-18-services-youtube-js-match-videos-anonymo <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `services/youtube.js:match-videos-anonymous-cache-miss-search-fanout` unless you establish a genuinely different root cause.
