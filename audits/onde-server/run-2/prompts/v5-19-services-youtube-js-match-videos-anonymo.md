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

# Final record under review (verdict: confirmed)

```json
{
  "verdict": "confirmed",
  "fingerprint": "services/youtube.js:match-videos-anonymous-cache-miss-search-fanout",
  "title": "Anonymous /match-videos/:id cache misses run 140 to 380 YouTube search.list calls per request, with no limit and no request coalescing",
  "description": "The run-1 fix put refresh=true behind Basic Auth and reduced the region parameter to a sorted, de-duplicated subset of 7 known regions. The paid YouTube fan-out still runs for any anonymous request whose (matchId, region set) cache key has no row younger than 24 hours. Each match has 127 possible region sets, and any id found in fixtures (for the given league and year) or in match_details qualifies. fetchMatchVideos loops over 4 video types and up to 5 query variants. For each query, searchVideos makes one search.list call per approved channel in the chosen regions, after de-duplication (7 for BR, 19 for all regions). The code counts each call as 100 quota units. Nothing on the path sets a total call budget, requires authentication, limits each client, or merges concurrent misses into one fetch. When searches return nothing, the request stops at no point. In an independent bounded local run through the real Express app, these anonymous requests made the following search.list calls: default BR, 140 (14,000 units by the code's count); all 7 regions through the /videos mount, 380 (38,000 units); two concurrent identical DE,FR requests, 80 in total (40 each) with 2 cache upserts. A request served from a fresh cache row made 0 calls. When the upstream returns quotaExceeded, searchVideos only breaks out of the per-channel loop and returns an empty list. The outer query loop keeps going (20 failing calls for IT), and the route then caches the all-empty result under that key for 24 hours. YouTube's documented default project quota is 10,000 units a day, so one anonymous request can exceed it by the code's own count. Matches fetched while the quota is exhausted keep serving empty video lists until their cache rows expire.",
  "root_cause": "routes/videos.js:92-103 serves the cache only when a row younger than 24 hours exists (services/youtube.js:515-537). On any miss, for any anonymous caller, the handler goes on to processMatchVideos (routes/videos.js:151/160) and youtubeService.fetchMatchVideos (line 207). services/youtube.js:332-369 loops over 4 types x 5 queries and stops early only when results exist. searchVideos (lines 208-229) makes one axios search call per approved channel, with no total budget. The route has no auth, ipRateLimit or in-flight de-duplication (routes/videos.js:48; server.js:162-163). The cache key varies over 127 region subsets per match. After a quotaExceeded error, empty results are still cached (routes/videos.js:217, services/youtube.js:246-248, 497-505).",
  "intended_behavior": "Anonymous callers should read cached results only, or at most trigger a small, fixed search budget per match per period. Concurrent misses should share one in-flight fetch. First fetches and refreshes should come from a background job or an authenticated path. An empty result caused by a quota error should not be cached for 24 hours.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 163,
      "scope": "app.use('/', videosRouter)",
      "description": "The videos router is mounted at the root, and at /videos on line 162. Neither mount has auth or rate-limit middleware, and server.js applies no global limiter."
    },
    {
      "kind": "propagation",
      "file": "routes/videos.js",
      "line": 92,
      "scope": "router.get('/match-videos/:matchId')",
      "description": "Only an authenticated refresh=true skips the cache. Every other request reads the cache, and a miss for the canonical (matchId, region set) key falls through to a live fetch for anonymous callers."
    },
    {
      "kind": "propagation",
      "file": "routes/videos.js",
      "line": 207,
      "scope": "processMatchVideos",
      "description": "Calls youtubeService.fetchMatchVideos with the caller-chosen region set, which can be up to 19 distinct approved channels."
    },
    {
      "kind": "propagation",
      "file": "services/youtube.js",
      "line": 341,
      "scope": "fetchMatchVideos",
      "description": "Runs up to 5 query variants for each of the 4 video types (line 332). It stops early only when results exist (lines 359-366)."
    },
    {
      "kind": "sink",
      "file": "services/youtube.js",
      "line": 228,
      "scope": "searchVideos",
      "description": "Makes one search.list call per channel with the server's YOUTUBE_API_KEY. The code counts 100 units for each (line 229)."
    }
  ],
  "evidence": [
    {
      "file": "routes/videos.js",
      "line": 92,
      "description": "Basic Auth only decides whether refresh=true can skip the cache. A cache miss is served to anonymous callers by a live fetch."
    },
    {
      "file": "routes/videos.js",
      "line": 11,
      "description": "canonicalRegions limits the region parameter to subsets of 7 regions. That still allows 127 distinct cache keys per match."
    },
    {
      "file": "services/youtube.js",
      "line": 208,
      "description": "The per-channel loop makes a separate search.list call for each approved channel."
    },
    {
      "file": "services/youtube.js",
      "line": 364,
      "description": "The query loop stops after 3 queries only when results exist. With no results, all 5 queries run for every type."
    },
    {
      "file": "services/youtube.js",
      "line": 246,
      "description": "quotaExceeded only breaks the channel loop, so searchVideos returns an empty list and the outer query loop continues. routes/videos.js:217 then caches the all-empty result, and getCachedVideos (services/youtube.js:533) serves it for 24 hours."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. Any anonymous client that sends a GET request."
    },
    {
      "kind": "data_state",
      "description": "The matchId must exist in fixtures (for that league and kickoff year) or in match_details, and the chosen (matchId, region set) key must have no cache row younger than 24 hours. Fixture ids are public through the app's listings, and 127 region subsets per match supply fresh keys."
    },
    {
      "kind": "third_party_dependency",
      "description": "The real YouTube Data API project quota decides how many requests it takes to exhaust it. The documented default is 10,000 units a day, and one all-region miss uses 38,000 units by the code's count."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated client sending ordinary GET requests with no Authorization header.",
    "payloads": [
      "GET /match-videos/2000002?league=71&season=2026",
      "GET /videos/match-videos/2000002?league=71&season=2026&region=us,br,de,fr,it,es,uk",
      "2 concurrent x GET /match-videos/2000002?league=71&season=2026&region=DE,FR",
      "GET /match-videos/2000002?league=71&season=2026&region=IT (upstream returns 403 quotaExceeded)"
    ],
    "instructions": [
      "Run the harness in the parent sandbox (no network, read-only target, stubbed axios and Supabase). It shapes Supabase so that fixture 2000002 exists and match_youtube_videos has no row for the requested region key. The axios stub returns empty search items, and YouTubeService.sleep resolves immediately.",
      "Dispatch the payloads through the real Express app with no Authorization header. Count the recorded axios calls to googleapis.com/youtube/v3/search and the match_youtube_videos upserts. As calibration, repeat the BR request with a fresh cache row. Then make the search stub throw a 403 quotaExceeded error and capture the upserted value (agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt)."
    ],
    "observed_result": "Anonymous BR miss: 200, cached=false, 140 search calls. Anonymous all-7-region miss through /videos: 200, 380 search calls. Two concurrent identical DE,FR requests: 80 search calls and 2 cache upserts. Fresh cache row: cached=true, 0 calls. Upstream quotaExceeded on IT: 200, 20 failing search calls, and one upsert caching {highlights:[],goals:[],interview:[],analysis:[]} under region IT. Every call carried the server API key (agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt)."
  },
  "remediation": {
    "strategy": "Make the anonymous path cache-only, or bound it. Apply ipRateLimit to /match-videos. Keep a per-process in-flight map keyed by (matchId, canonical regions) so concurrent misses share one fetch. Give fetchMatchVideos a hard per-request search-call budget and a per-match cooldown. When a quota error occurs, stop the whole fetch and do not cache the empty result. Move first fetches to the background worker for matches the app lists.",
    "code_changes": [
      {
        "file_name": "routes/videos.js",
        "fixed_code": "import { ipRateLimit } from '../middleware/client-ip.js';\nconst videosLimit = ipRateLimit({ limit: 10, windowMs: 60_000 });\nconst inFlight = new Map();\nrouter.get('/match-videos/:matchId', videosLimit, async (req, res) => { /* existing validation and cache read */ });\n// in processMatchVideos, on a miss:\nconst key = `${matchId}|${Array.isArray(regions) ? regions.join(',') : regions}`;\nif (!inFlight.has(key)) inFlight.set(key, youtubeService.fetchMatchVideos(searchData, regions, { maxSearchCalls: 8 }).finally(() => inFlight.delete(key)));\nconst videos = await inFlight.get(key);\nif (!videos.quotaExceeded) await youtubeService.cacheMatchVideos(parseInt(matchId), videos, regions);"
      },
      {
        "file_name": "services/youtube.js",
        "fixed_code": "// in fetchMatchVideos: count calls against options.maxSearchCalls and stop when it is reached;\n// in searchVideos: on quotaExceeded/dailyLimitExceeded, throw a QuotaError so that fetchMatchVideos\n// aborts all remaining types and queries and marks the result quotaExceeded (not cached)."
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "Anonymous, needs only a public fixture id, and one request is enough. 127 region subsets per match and concurrent identical requests produce fresh misses at will."
    },
    "impact": {
      "score": "medium",
      "reason": "One request can use more than the default daily YouTube quota for the shared project key. The match-video feature then degrades for all users, and empty results stay cached for 24 hours for each key fetched during the outage. There is no data exposure or code execution."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "medium",
    "reason": "The call counts and the caching of empty results were reproduced independently through the real route and service code with stubbed upstreams. The real project quota and any edge-level controls are not visible, but the code's own accounting puts one request above the default daily quota."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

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
      },
      {
        "agent_id": "v3-12-routes-public-proxies-anonymous-api-foot",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js",
          "routes/leagues.js",
          "routes/players.js",
          "routes/predictions.js",
          "routes/standings.js",
          "routes/trophies.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent verification of routes/public-proxies:anonymous-api-football-no-rate-limit",
        "method": "source",
        "result": "needs_validation: The API-Football plan's daily and per-minute request quota is not in the repository, and neither is what happens when it is exceeded: a hard 429 or billed overage. The Render live-sync worker shares this plan.; The repository does not show whether an edge layer in front of api.ondeassistir.tv rate-limits or caches these GET routes. Candidates are Coolify Traefik middlewares, a WAF, or Cloudflare. Per middleware/client-ip.js comments, the domain currently resolves straight to the origin.",
        "artifact": null
      },
      {
        "agent_id": "v3-12-routes-public-proxies-anonymous-api-foot",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js",
          "routes/leagues.js",
          "routes/players.js",
          "routes/predictions.js",
          "routes/standings.js",
          "routes/trophies.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/public-proxies:anonymous-api-football-no-rate-limit",
        "method": "local",
        "result": "needs_validation: The API-Football plan's daily and per-minute request quota is not in the repository, and neither is what happens when it is exceeded: a hard 429 or billed overage. The Render live-sync worker shares this plan.; The repository does not show whether an edge layer in front of api.ondeassistir.tv rate-limits or caches these GET routes. Candidates are Coolify Traefik middlewares, a WAF, or Cloudflare. Per middleware/client-ip.js comments, the domain currently resolves straight to the origin.",
        "artifact": "agents/v3-12-routes-public-proxies-anonymous-api-foot/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-14-routes-standings-js-memorycache-unbounde",
        "reviewed_paths": [
          "routes/fixtures-rounds.js",
          "routes/standings.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent verification of routes/standings.js:memoryCache-unbounded-unvalidated-keys",
        "method": "source",
        "result": "needs_validation: Outside the repository: whether API-Football's /standings returns an HTTP 2xx (which is cached) or a non-2xx (which is not cached) for arbitrary, non-numeric, very long or extra-parameter league/season values, and for numeric but nonexistent ids. Unknown for the same reason: how many calls per minute and per day the deployed API-Football plan allows before it stops answering 2xx. Together these set the only real limit on how many unique entries an anonymous caller can add.; Outside the repository: the deployed container memory limit (reported as 1536 MiB, shared with the Python sidecar), the request-line and header size limit of the Coolify reverse proxy in front of Node (which caps the size of each key), and the RSS growth actually seen in onde-server-api. These decide whether retained growth can reach OOM and restart the process, or remains ordinary memory use.",
        "artifact": null
      },
      {
        "agent_id": "v3-14-routes-standings-js-memorycache-unbounde",
        "reviewed_paths": [
          "routes/fixtures-rounds.js",
          "routes/standings.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/standings.js:memoryCache-unbounded-unvalidated-keys",
        "method": "local",
        "result": "needs_validation: Outside the repository: whether API-Football's /standings returns an HTTP 2xx (which is cached) or a non-2xx (which is not cached) for arbitrary, non-numeric, very long or extra-parameter league/season values, and for numeric but nonexistent ids. Unknown for the same reason: how many calls per minute and per day the deployed API-Football plan allows before it stops answering 2xx. Together these set the only real limit on how many unique entries an anonymous caller can add.; Outside the repository: the deployed container memory limit (reported as 1536 MiB, shared with the Python sidecar), the request-line and header size limit of the Coolify reverse proxy in front of Node (which caps the size of each key), and the RSS growth actually seen in onde-server-api. These decide whether retained growth can reach OOM and restart the process, or remains ordinary memory use.",
        "artifact": "agents/v3-14-routes-standings-js-memorycache-unbounde/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-18-services-youtube-js-match-videos-anonymo",
        "reviewed_paths": [
          "routes/videos.js",
          "server.js",
          "services/youtube.js"
        ],
        "invariant": "Phase 3 independent verification of services/youtube.js:match-videos-anonymous-cache-miss-search-fanout",
        "method": "source",
        "result": "confirmed: Anonymous BR miss: 200, cached=false, 140 search calls. Anonymous all-7-region miss through /videos: 200, 380 search calls. Two concurrent identical DE,FR requests: 80 search calls and 2 cache upserts. Fresh cache row: cached=true, 0 calls. Upstream quotaExceeded on IT: 200, 20 failing search calls, and one upsert caching {highlights:[],goals:[],interview:[],analysis:[]} under region IT. Every call carried the server API key (agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt).",
        "artifact": null
      },
      {
        "agent_id": "v3-18-services-youtube-js-match-videos-anonymo",
        "reviewed_paths": [
          "routes/videos.js",
          "server.js",
          "services/youtube.js"
        ],
        "invariant": "Phase 3 independent local reproduction for services/youtube.js:match-videos-anonymous-cache-miss-search-fanout",
        "method": "local",
        "result": "confirmed: Anonymous BR miss: 200, cached=false, 140 search calls. Anonymous all-7-region miss through /videos: 200, 380 search calls. Two concurrent identical DE,FR requests: 80 search calls and 2 cache upserts. Fresh cache row: cached=true, 0 calls. Upstream quotaExceeded on IT: 200, 20 failing search calls, and one upsert caching {highlights:[],goals:[],interview:[],analysis:[]} under region IT. Every call carried the server API key (agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt).",
        "artifact": "agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt"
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

# Your agent identity and execution boundary

- verifier_id: `v5-19-services-youtube-js-match-videos-anonymo`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-19-services-youtube-js-match-videos-anonymo/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-19-services-youtube-js-match-videos-anonymo/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-19-services-youtube-js-match-videos-anonymo <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-19-services-youtube-js-match-videos-anonymo/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-19-services-youtube-js-match-videos-anonymo/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"services/youtube.js:match-videos-anonymous-cache-miss-search-fanout"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
