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

# Final record under review (verdict: confirmed)

```json
{
  "verdict": "confirmed",
  "fingerprint": "services/youtube.js:match-videos-refresh-search-fanout",
  "title": "Anonymous /match-videos/:id?refresh=true forces 28 to 400 uncached YouTube search.list calls per request",
  "description": "The public GET /match-videos/:matchId route is mounted at both /videos and the root, with no auth and no rate limiter. Any caller can send refresh=true to skip the 24-hour cache and can choose the region list. YouTubeService.fetchMatchVideos then makes one search.list call for each approved channel in the chosen regions, for each query variant (up to 5) and for each of the 4 video types. The code counts each call at 100 YouTube quota units. The default region (BR) makes 28 search calls (2,800 units). All regions together make 80 calls over 20 distinct channels (8,000 units) when results come back, and 400 calls (40,000 units) when nothing matches. 40,000 units is four times YouTube's default daily project quota of 10,000 units. Each call carries the server's YOUTUBE_API_KEY. The match id must exist in fixtures or in match_details. The cache can also be bypassed without refresh=true: any new region string, such as an extra unknown code, misses the cache key and runs the full fan-out.",
  "root_cause": "routes/videos.js:72 skips getCachedVideos whenever the caller sends refresh=true. Regions come from the caller's region string (lines 41 and 61-63) and are not checked against an allowlist, and the raw string also serves as the cache key (services/youtube.js:517, 502). services/youtube.js:332-369 loops over 4 types and up to 5 queries, and searchVideos (lines 208-229) makes one axios search call per approved channel. No auth middleware, rate limiter (middleware/auth.js rateLimit is never mounted), per-match refresh cooldown or per-request search budget sits on this path.",
  "intended_behavior": "Anonymous callers should only be able to read cached video results. Refreshes should come from a background job or an authenticated admin path, with a per-match cooldown. Region input should be limited to known codes in a canonical form, and each refresh should have a small, fixed search budget.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 159,
      "scope": "app.use('/', videosRouter)",
      "description": "The videos router is mounted at the root (and at /videos on line 158) with no auth or rate-limit middleware. The only global middleware is cors, which lets requests with no Origin through, and express.json."
    },
    {
      "kind": "propagation",
      "file": "routes/videos.js",
      "line": 72,
      "scope": "router.get('/match-videos/:matchId')",
      "description": "refresh=true skips the getCachedVideos lookup. The caller's region string (default 'BR', line 41) is split on commas into the region list (lines 61-63)."
    },
    {
      "kind": "propagation",
      "file": "routes/videos.js",
      "line": 187,
      "scope": "processMatchVideos",
      "description": "Once the match is found in fixtures (or in match_details as a fallback), calls youtubeService.fetchMatchVideos with the caller-chosen regions."
    },
    {
      "kind": "propagation",
      "file": "services/youtube.js",
      "line": 341,
      "scope": "YouTubeService.fetchMatchVideos",
      "description": "For each of the 4 VIDEO_KEYWORDS types, runs up to 5 query variants and calls searchVideos with every approved channel. It stops early only at 5 or more videos, or after 3 queries once some videos exist."
    },
    {
      "kind": "sink",
      "file": "services/youtube.js",
      "line": 228,
      "scope": "YouTubeService.searchVideos",
      "description": "Makes one axios GET to https://www.googleapis.com/youtube/v3/search per approved channel, with key set to the server's YOUTUBE_API_KEY, and adds 100 to quotaUsed (line 229)."
    }
  ],
  "evidence": [
    {
      "file": "services/youtube.js",
      "line": 303,
      "description": "getApprovedChannels (lines 108-126) returns the deduplicated union of channels for the requested regions: 7 for BR and 20 distinct across all 8 regions."
    },
    {
      "file": "services/youtube.js",
      "line": 363,
      "description": "The \"Don't burn quota\" stop only applies after 3 queries and only when some videos were found. With no results, all 5 queries run for every type."
    },
    {
      "file": "services/youtube.js",
      "line": 502,
      "description": "The cache upsert keys rows on the caller's raw region string. getCachedVideos (line 517) reads with the same raw string and a 24-hour TTL (line 533), so a new region string misses the cache even without refresh=true."
    },
    {
      "file": "routes/videos.js",
      "line": 212,
      "description": "The response includes quota_used. It is a running total kept for the life of the process on the singleton service, not a per-request figure, so every response also reveals the server's total YouTube spend since startup."
    },
    {
      "file": "middleware/auth.js",
      "line": 158,
      "description": "A rateLimit middleware is defined here, but no route or app.use mounts it, so nothing source-visible limits anonymous calls to this route."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. Any anonymous client that sends no Origin header, or an allowed one, reaches the route."
    },
    {
      "kind": "data_state",
      "description": "The matchId must exist in fixtures (for the given league and a year season) or in match_details. Unknown ids return 404 with no YouTube calls."
    },
    {
      "kind": "third_party_dependency",
      "description": "The real-world effect depends on the YouTube Data API quota of the Google Cloud project behind YOUTUBE_API_KEY (10,000 units per day by default). Whether other features, such as the separate melhores-momentos app, share that key or project is a deployment fact. Any edge rate limiter in front of the service is not in the repository."
    }
  ],
  "execution": {
    "attacker_perspective": "An anonymous client sends one GET to the public match-videos endpoint for any existing match id, with refresh=true and optionally every region code.",
    "payloads": [
      "GET /match-videos/555?league=39&season=2024&refresh=true",
      "GET /videos/match-videos/555?league=39&season=2024&refresh=true",
      "GET /match-videos/555?league=39&season=2024&refresh=true&region=BR,US,UK,ES,IT,DE,FR,GLOBAL",
      "GET /match-videos/555?league=39&season=2024&region=BR,US,UK,ES,IT,DE,FR,GLOBAL,q1"
    ],
    "instructions": [
      "In the parent sandbox (tools/sandbox.sh: no network, read-only target, uid 65534, empty env plus a dummy YOUTUBE_API_KEY), import the real server.js and dispatch each payload through globalThis.__expressApps[0].dispatch with no headers. Harness-only change: setTimeout delays of 100 ms or more are cut to 0.",
      "Supabase stand-in returns one fixture row (external_id 555, league 39, kickoff 2024-03-02), two team names and a league name. match_youtube_videos returns a fresh row (fetched_at now) only for a chosen region key; other keys get PGRST116.",
      "The axios stand-in returns one item per search (results case) or zero items (no-results case). Count the recorded calls to https://www.googleapis.com/youtube/v3/search and check each one's key param. Output: agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt"
    ],
    "observed_result": "agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt: Control without refresh and with a fresh BR cache row: 200 cached, 0 YouTube calls. With refresh=true and the same fresh cache row: 28 search calls over 7 channels plus 4 videos calls, at both /match-videos and /videos/match-videos. All regions with results: 80 search calls over 20 distinct channels. All regions with no results: 400 search calls (40,000 units at the code's 100 units per call). Without refresh, a new region key (all regions plus 'q1') missed the cache and made 80 search calls. The match_details fallback with a non-year season made 28 calls. An unknown match returned 404 with 0 calls. Every search call carried the server key, and each refresh upserted a cache row keyed by the raw region string."
  },
  "remediation": {
    "strategy": "Do not let anonymous requests trigger refreshes. Serve the cache only, and refresh from the background job or an authenticated admin path with a per-match cooldown (for example, skip if fetched_at is under 1 hour old). Canonicalise regions against the known code set: uppercase, deduplicate, sort, and allow at most 2. Then build both the channel list and the cache key from that canonical list, so new strings cannot miss the cache. Cap total searches per refresh, for example one query per type and a fixed channel limit. Stop returning the process-wide quota_used in responses. Regression tests: an anonymous refresh=true makes 0 YouTube calls; region=BR,q1 is rejected or uses the BR cache key; at most N search calls per refresh.",
    "code_changes": [
      {
        "file_name": "routes/videos.js",
        "fixed_code": "const ALLOWED_REGIONS = new Set(['BR','US','UK','ES','IT','DE','FR','GLOBAL']);\nconst regionList = [...new Set(String(region).split(',').map(r => r.trim().toUpperCase()))].sort();\nif (!regionList.length || regionList.length > 2 || !regionList.every(r => ALLOWED_REGIONS.has(r))) {\n  return res.status(400).json({ error: 'region must be 1-2 known codes' });\n}\nconst regions = regionList.length === 1 ? regionList[0] : regionList;\n// Anonymous callers never bypass the cache; refreshes run in the background worker or an authenticated admin route.\nconst cachedVideos = await youtubeService.getCachedVideos(parseInt(matchId, 10), regions);\nif (cachedVideos) { /* return cached as before */ }\nreturn res.status(404).json({ error: 'videos not yet available' });"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "A single anonymous GET with a public match id and refresh=true is enough. No secret or special header is needed, and no source-visible rate limit applies."
    },
    "impact": {
      "score": "medium",
      "reason": "One all-regions no-result request spends 40,000 units, and a default request spends 2,800, of the server's shared YouTube quota. Under a default-sized quota, one or a few requests stop YouTube video lookups for every user until the daily reset. The effect is limited to availability and spend; there is no data exposure."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "The call counts were reproduced independently through the real server.js routing and services/youtube.js code, including a cache-hit control and the cache bypass without refresh. They match the code's own accounting. Only the deployed quota size and any edge controls outside the repository are external."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Ffixtures.js%23GET%20%2F%3B%20routes%2Fpredictions.js%23GET%20%2F%3B%20routes%2Fvideos.js%23GET%20%2Fmatch-videos%2F%3AmatchId%3B%20routes%2Fstandings.js%23GET%20%2F%3B%20routes%2Ffixtures-rounds.js%23GET%20%2F%3B%20routes%2Ftrophies.js%23GET%20%2F::absence%20of%20rate%20limiting%20and%20cache%20bounds::routes%20%28public%20data%20proxies%29::RESOURCE-EXHAUSTION-AND-AVAILABILITY.md%23Pre-authentication%20work%20imbalance",
    "surface": "anonymous data proxies and in-memory caches",
    "boundary": "per-request paid upstream calls and unbounded caches",
    "attack_class": "Resource exhaustion",
    "checks": [
      {
        "agent_id": "h05-public-proxies",
        "reviewed_paths": [
          "server.js",
          "routes/trophies.js",
          "routes/fixtures.js",
          "routes/predictions.js",
          "routes/standings.js"
        ],
        "invariant": "One anonymous request must not cause an unbounded number of paid API-Football calls, and anonymous paid proxies need some per-client bound",
        "method": "local",
        "result": "In the sandbox, through the real server.js routing: GET /trophies?players=1-2-...-N made exactly N API-Football /trophies calls (N=10, 500 and 2000; a 2000-id URL was 8910 bytes). 1000 copies of the same id made 1000 calls, with no dedupe. GET /fixtures?id=1 made 5 upstream calls per request, repeated each time with no cache. 150 sequential GET /predictions?fixture=1 from one IP all returned 200 and made 150 upstream calls, so no limiter is mounted. standings?ttl=0 made one upstream call each time, bypassing the cache.",
        "artifact": "agents/h05-public-proxies/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h05-public-proxies",
        "reviewed_paths": [
          "routes/videos.js",
          "services/youtube.js"
        ],
        "invariant": "Anonymous callers must not be able to force uncached, high-cost YouTube Data API work",
        "method": "local",
        "result": "GET /match-videos/1?league=39&season=2024&refresh=true skipped the cache and made 28 search.list calls (7 BR channels x 4 types) when results were found. Adding region=BR,US,UK,ES,IT,DE,FR,GLOBAL raised this to 80 search calls over 20 channels (8000 units at the code's own 100 units per call; the response reported quota_used). When no results were found it made 400 search calls (40000 units) in one anonymous request. Every call carried the server YouTube key. Each arbitrary region string is upserted as a new cache-row key.",
        "artifact": "agents/h05-public-proxies/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "h05-public-proxies",
        "reviewed_paths": [
          "routes/fixtures-rounds.js"
        ],
        "invariant": "The shared rounds cache row for a league and season must hold only the full rounds list that later readers expect",
        "method": "local",
        "result": "An anonymous GET /fixtures-rounds?league=39&season=2025&current=true&ttl=0 fetched the current round only and upserted rounds_cache with {league_id, season, payload, updated_at} and no current column. A later plain GET /fixtures-rounds?league=39&season=2025 read the database row by league and season only, returned 1 round instead of 38, and then served it from the memory cache with no upstream call. The rounds_cache table was emulated with a (league_id, season) unique key; the real key is not in the repository.",
        "artifact": "agents/h05-public-proxies/artifacts/out/check-3.txt"
      },
      {
        "agent_id": "h05-public-proxies",
        "reviewed_paths": [
          "middleware/auth.js",
          "server.js",
          "services/api-football.js",
          "workers/live-sync.js",
          "routes/leagues.js",
          "routes/players.js",
          "routes/fixtures-rounds.js",
          "routes/standings.js"
        ],
        "invariant": "There is a source-visible rate limit, cache or quota guard between anonymous requests and the shared API-Football key, and the in-memory caches are bounded",
        "method": "source",
        "result": "middleware/auth.js:158 defines rateLimit, but no route or app.use mounts it; a grep finds no other caller. The 400 ms throttle in services/api-football.js applies only to callers of that module (workers/live-sync.js), not to the routes, which call fetch or axios directly with the same API_FOOTBALL_KEY. The route traffic therefore shares the daily quota with the live-sync worker (workers/live-sync.js:7,36,119). The standings and rounds memoryCache objects (routes/standings.js:16, routes/fixtures-rounds.js:9) take keys from arbitrary caller strings and are never evicted, but an entry is added only after a successful upstream response, so their growth is limited by upstream calls (hardening). Also uncached per request: /leagues?id= (routes/leagues.js:150-153), the leaderboard fallback for untracked league and season pairs (routes/players.js:359), and /fixtures/{rounds,events,lineups,players,statistics,predictions,odds} (routes/fixtures.js:216-445).",
        "artifact": null
      },
      {
        "agent_id": "v3-14-routes-fixtures-rounds-js-rounds-cache-k",
        "reviewed_paths": [
          "HANDOFF.md",
          "routes/fixtures-rounds.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fixtures-rounds.js:rounds-cache-key-ignores-current",
        "method": "source",
        "result": "confirmed: check-1, unique schema: after GET ?league=140&season=2025&current=true, a plain GET ?league=140&season=2025 returned 1 round ('Regular Season - 30') instead of 38, from the DB row with no upstream call. A repeat was served from memory. With league 39 pre-seeded with 38 rounds, current=true&ttl=0 overwrote the row to 1 round, and the next plain GET returned 1 round with no upstream call. check-2, surrogate schema: current=true&ttl=0 alone added a second row, and the full-list read fell through to a correct 38-round fetch. After the anonymous DELETE /fixtures-rounds/admin/purge (200 {purged:true}) and current=true&ttl=0, the only row held 1 round. The next plain GET returned 1 round from the DB and the repeat was served from memory.",
        "artifact": null
      },
      {
        "agent_id": "v3-14-routes-fixtures-rounds-js-rounds-cache-k",
        "reviewed_paths": [
          "HANDOFF.md",
          "routes/fixtures-rounds.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fixtures-rounds.js:rounds-cache-key-ignores-current",
        "method": "local",
        "result": "confirmed: check-1, unique schema: after GET ?league=140&season=2025&current=true, a plain GET ?league=140&season=2025 returned 1 round ('Regular Season - 30') instead of 38, from the DB row with no upstream call. A repeat was served from memory. With league 39 pre-seeded with 38 rounds, current=true&ttl=0 overwrote the row to 1 round, and the next plain GET returned 1 round with no upstream call. check-2, surrogate schema: current=true&ttl=0 alone added a second row, and the full-list read fell through to a correct 38-round fetch. After the anonymous DELETE /fixtures-rounds/admin/purge (200 {purged:true}) and current=true&ttl=0, the only row held 1 round. The next plain GET returned 1 round from the DB and the repeat was served from memory.",
        "artifact": "agents/v3-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-14-routes-fixtures-rounds-js-rounds-cache-k",
        "reviewed_paths": [
          "HANDOFF.md",
          "routes/fixtures-rounds.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fixtures-rounds.js:rounds-cache-key-ignores-current",
        "method": "local",
        "result": "confirmed: check-1, unique schema: after GET ?league=140&season=2025&current=true, a plain GET ?league=140&season=2025 returned 1 round ('Regular Season - 30') instead of 38, from the DB row with no upstream call. A repeat was served from memory. With league 39 pre-seeded with 38 rounds, current=true&ttl=0 overwrote the row to 1 round, and the next plain GET returned 1 round with no upstream call. check-2, surrogate schema: current=true&ttl=0 alone added a second row, and the full-list read fell through to a correct 38-round fetch. After the anonymous DELETE /fixtures-rounds/admin/purge (200 {purged:true}) and current=true&ttl=0, the only row held 1 round. The next plain GET returned 1 round from the DB and the repeat was served from memory.",
        "artifact": "agents/v3-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "v3-22-routes-trophies-js-unbounded-players-coa",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/trophies.js",
          "server.js",
          "services/api-football.js",
          "workers/live-sync.js"
        ],
        "invariant": "Phase 3 independent verification of routes/trophies.js:unbounded-players-coachs-fanout",
        "method": "source",
        "result": "confirmed: Through the real router with no credentials, every request returned 200. players with 5 ids made 5 API-Football /trophies calls. players with 1500 ids (6410-byte URL) made 1500. coachs with 300 ids made 300. 3000 copies of the same id made 3000, so there is no dedupe. 49 hyphens (50 empty elements) made 50. Every call carried the server key header (dummy-apf-key). A single player=1 request made 1 call. Output: agents/v3-22-routes-trophies-js-unbounded-players-coa/artifacts/out/check-1.txt. This matches the hunter's independent result (N=10/500/2000 gave exactly N calls).",
        "artifact": null
      },
      {
        "agent_id": "v3-22-routes-trophies-js-unbounded-players-coa",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/trophies.js",
          "server.js",
          "services/api-football.js",
          "workers/live-sync.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/trophies.js:unbounded-players-coachs-fanout",
        "method": "local",
        "result": "confirmed: Through the real router with no credentials, every request returned 200. players with 5 ids made 5 API-Football /trophies calls. players with 1500 ids (6410-byte URL) made 1500. coachs with 300 ids made 300. 3000 copies of the same id made 3000, so there is no dedupe. 49 hyphens (50 empty elements) made 50. Every call carried the server key header (dummy-apf-key). A single player=1 request made 1 call. Output: agents/v3-22-routes-trophies-js-unbounded-players-coa/artifacts/out/check-1.txt. This matches the hunter's independent result (N=10/500/2000 gave exactly N calls).",
        "artifact": "agents/v3-22-routes-trophies-js-unbounded-players-coa/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-18-routes-public-proxies-anonymous-api-foot",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js",
          "routes/leagues.js",
          "routes/players.js",
          "routes/predictions.js",
          "routes/standings.js",
          "server.js",
          "workers/live-sync.js"
        ],
        "invariant": "Phase 3 independent verification of routes/public-proxies:anonymous-api-football-no-rate-limit",
        "method": "source",
        "result": "needs_validation: The API-Football plan's daily and per-minute request quota, and what happens when it is exceeded (hard 429 or paid overage), are not in the repository. Whether anonymous traffic can exhaust the quota shared with workers/live-sync.js cannot be decided from source.; Whether an edge layer in front of the Coolify deployment (Cloudflare, WAF, or Traefik middleware) rate-limits or caches GET /fixtures, /predictions, /standings, /fixtures-rounds and /leagues is not visible in source. Such a layer would bound or remove the shared impact.",
        "artifact": null
      },
      {
        "agent_id": "v3-18-routes-public-proxies-anonymous-api-foot",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js",
          "routes/leagues.js",
          "routes/players.js",
          "routes/predictions.js",
          "routes/standings.js",
          "server.js",
          "workers/live-sync.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/public-proxies:anonymous-api-football-no-rate-limit",
        "method": "local",
        "result": "needs_validation: The API-Football plan's daily and per-minute request quota, and what happens when it is exceeded (hard 429 or paid overage), are not in the repository. Whether anonymous traffic can exhaust the quota shared with workers/live-sync.js cannot be decided from source.; Whether an edge layer in front of the Coolify deployment (Cloudflare, WAF, or Traefik middleware) rate-limits or caches GET /fixtures, /predictions, /standings, /fixtures-rounds and /leagues is not visible in source. Such a layer would bound or remove the shared impact.",
        "artifact": "agents/v3-18-routes-public-proxies-anonymous-api-foot/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-28-services-youtube-js-match-videos-refresh",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/videos.js",
          "server.js",
          "services/youtube.js"
        ],
        "invariant": "Phase 3 independent verification of services/youtube.js:match-videos-refresh-search-fanout",
        "method": "source",
        "result": "confirmed: agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt: Control without refresh and with a fresh BR cache row: 200 cached, 0 YouTube calls. With refresh=true and the same fresh cache row: 28 search calls over 7 channels plus 4 videos calls, at both /match-videos and /videos/match-videos. All regions with results: 80 search calls over 20 distinct channels. All regions with no results: 400 search calls (40,000 units at the code's 100 units per call). Without refresh, a new region key (all regions plus 'q1') missed the cache and made 80 search calls. The match_details fallback with a non-year season made 28 calls. An unknown match returned 404 with 0 calls. Every search call carried the server key, and each refresh upserted a cache row keyed by the raw region string.",
        "artifact": null
      },
      {
        "agent_id": "v3-28-services-youtube-js-match-videos-refresh",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/videos.js",
          "server.js",
          "services/youtube.js"
        ],
        "invariant": "Phase 3 independent local reproduction for services/youtube.js:match-videos-refresh-search-fanout",
        "method": "local",
        "result": "confirmed: agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt: Control without refresh and with a fresh BR cache row: 200 cached, 0 YouTube calls. With refresh=true and the same fresh cache row: 28 search calls over 7 channels plus 4 videos calls, at both /match-videos and /videos/match-videos. All regions with results: 80 search calls over 20 distinct channels. All regions with no results: 400 search calls (40,000 units at the code's 100 units per call). Without refresh, a new region key (all regions plus 'q1') missed the cache and made 80 search calls. The match_details fallback with a non-year season made 28 calls. An unknown match returned 404 with 0 calls. Every search call carried the server key, and each refresh upserted a cache row keyed by the raw region string.",
        "artifact": "agents/v3-28-services-youtube-js-match-videos-refresh/artifacts/out/check-1.txt"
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

- verifier_id: `v5-28-services-youtube-js-match-videos-refresh`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-28-services-youtube-js-match-videos-refresh/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-28-services-youtube-js-match-videos-refresh/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-28-services-youtube-js-match-videos-refresh <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-28-services-youtube-js-match-videos-refresh/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-28-services-youtube-js-match-videos-refresh/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"services/youtube.js:match-videos-refresh-search-fanout"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
