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
  "fingerprint": "routes/fixtures-rounds.js:rounds-cache-key-ignores-current",
  "title": "Anonymous current=true request replaces the shared rounds_cache row for a league/season with only the current round",
  "description": "GET /fixtures-rounds is public. getCachedRounds keys its in-memory cache by league, season and current. The shared Supabase rounds_cache row, however, is read and written by league_id and season only. A request with current=true writes the one-round response into that league/season row. Two paths do this: a single request with ttl=0, or any request for a league/season that has no row yet. Later full-list requests that miss the memory cache read that row. That happens for a new memory key, on another instance, or after a restart or deploy. They get the current round instead of the whole list and keep it in memory for one year, with no upstream call. The other branch of the tested schema is a surrogate primary key with no unique (league_id, season) constraint. There the upsert adds a second row, and maybeSingle errors and falls through to a fresh fetch. An attacker can still get the same result: first call the anonymous DELETE /fixtures-rounds/admin/purge, which removes both the DB rows and the `<league>_<season>_all` memory entry, then send current=true&ttl=0. The reverse also holds: a current=true reader with no memory entry gets the full-list row. The impact is integrity of shared, publicly served rounds data. It lasts until someone refetches without current (ttl=0) or purges, which anyone can do.",
  "root_cause": "getCachedRounds builds the memory key from current (routes/fixtures-rounds.js:26), but the DB cache lookup filters only league_id and season (lines 36-41). The upsert (lines 53-58) stores the payload fetched with current (line 50 -> line 16) under that same league/season identity, with no current column and no check that current is unset. A DB hit is accepted with no freshness or shape check and is pinned in memory for ONE_YEAR_MS (lines 43-45).",
  "intended_behavior": "The shared rounds_cache row for a league/season should hold only the full rounds list that full-list readers expect. Responses fetched with current should either be cached under a key that includes current or not be written to the shared row. Cache reads should not mix the two variants.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 148,
      "scope": "app.use('/fixtures-rounds', fixturesRoundsRouter)",
      "description": "The router is mounted with no authentication or rate-limit middleware, so anonymous internet callers can reach it."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures-rounds.js",
      "line": 65,
      "scope": "router.get('/')",
      "description": "league, season, current and ttl come straight from the anonymous query string. ttl === '0' sets forceFresh (line 69), which skips both cache reads."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures-rounds.js",
      "line": 50,
      "scope": "getCachedRounds",
      "description": "fetchRoundsFromAPI forwards current to API-Football (line 16), so the payload contains only the current round."
    },
    {
      "kind": "sink",
      "file": "routes/fixtures-rounds.js",
      "line": 53,
      "scope": "getCachedRounds",
      "description": "Upserts rounds_cache {league_id, season, payload, updated_at} with no current column. This is the same row that full-list readers select by league_id and season at lines 36-41."
    }
  ],
  "evidence": [
    {
      "file": "routes/fixtures-rounds.js",
      "line": 26,
      "description": "The memory key includes current (`${league}_${season}_${current || 'all'}`), so a full-list reader misses the attacker's memory entry and falls through to the DB row."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 39,
      "description": "The DB lookup filters only on league_id (line 39) and season (line 40), with maybeSingle and no current filter."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 43,
      "description": "Any DB row is returned with no TTL or shape check and pinned in memory under the full-list key for ONE_YEAR_MS (lines 44-45, 30)."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 81,
      "description": "DELETE /fixtures-rounds/admin/purge is reachable anonymously (no middleware at line 124 or server.js:148). It deletes the league/season rows and the _all memory entry (lines 86-87), so an attacker can force the next current=true write to be the only row whatever the table's key."
    },
    {
      "file": "HANDOFF.md",
      "line": 58,
      "description": "The repository's handoff notes record full-list usage `GET /fixtures-rounds?league=71&season=2025` (no current). That is the reader that gets the wrong payload."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. Anonymous HTTP GET (plus an anonymous DELETE to /fixtures-rounds/admin/purge when the table has no unique (league_id, season) key)."
    },
    {
      "kind": "system_configuration",
      "description": "The deployed rounds_cache table must accept the upsert as written (league_id, season, payload, updated_at). That holds if the table has a unique or primary key on (league_id, season) (overwrite), or a surrogate key (insert after an anonymous purge). The real DDL is not in the repository. If upserts always fail, the DB cache never stores anything and this path does nothing."
    },
    {
      "kind": "data_state",
      "description": "The victim instance has no warm memory entry for `<league>_<season>_all`. Examples: a league/season not yet requested on that instance, another instance, a process restart or deploy, or an entry cleared by the anonymous purge."
    },
    {
      "kind": "third_party_dependency",
      "description": "API-Football returns a successful response for the current=true request (the server key is used)."
    }
  ],
  "execution": {
    "attacker_perspective": "Unauthenticated internet client with no credentials, sending ordinary HTTP requests to the public API.",
    "payloads": [
      "GET /fixtures-rounds?league=39&season=2025&current=true&ttl=0",
      "GET /fixtures-rounds?league=140&season=2025&current=true",
      "DELETE /fixtures-rounds/admin/purge?league=61&season=2025"
    ],
    "instructions": [
      "The local harness ran the real server.js routing in the parent sandbox, with API-Football stubbed: current=true returns ['Regular Season - 30'], otherwise 38 rounds. rounds_cache was emulated in memory under two schemas.",
      "Unique (league_id, season) schema, agents/v3-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/out/check-1.txt: (a) cold league 140 with current=true and no ttl, then a plain full-list GET; (b) league 39 pre-seeded with the full 38-round row, then current=true&ttl=0, then a plain full-list GET.",
      "Surrogate-id schema with no unique key, agents/v3-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/out/check-2.txt: league 61 pre-seeded with a full row, then current=true&ttl=0 (adds a second row; the full-list read errors and refetches correctly), then anonymous DELETE /fixtures-rounds/admin/purge?league=61&season=2025, then current=true&ttl=0, then a plain full-list GET twice.",
      "Owner check, non-destructive, on a staging copy only: \\d rounds_cache to see the key, then repeat the sequence on a test league/season, and fix it with GET ?ttl=0 without current."
    ],
    "observed_result": "check-1, unique schema: after GET ?league=140&season=2025&current=true, a plain GET ?league=140&season=2025 returned 1 round ('Regular Season - 30') instead of 38, from the DB row with no upstream call. A repeat was served from memory. With league 39 pre-seeded with 38 rounds, current=true&ttl=0 overwrote the row to 1 round, and the next plain GET returned 1 round with no upstream call. check-2, surrogate schema: current=true&ttl=0 alone added a second row, and the full-list read fell through to a correct 38-round fetch. After the anonymous DELETE /fixtures-rounds/admin/purge (200 {purged:true}) and current=true&ttl=0, the only row held 1 round. The next plain GET returned 1 round from the DB and the repeat was served from memory."
  },
  "remediation": {
    "strategy": "Keep current-scoped responses out of the shared full-list row: skip the DB cache when current is set, or give rounds_cache a current dimension and use it in both the select and the upsert with an explicit onConflict. Separately, put authentication on /fixtures-rounds/admin/*.",
    "code_changes": [
      {
        "file_name": "routes/fixtures-rounds.js",
        "fixed_code": "async function getCachedRounds(league, season, current, forceFresh = false) {\n  const variant = current ? String(current) : 'all';\n  const key = `${league}_${season}_${variant}`;\n  const now = Date.now();\n  if (!forceFresh && memoryCache[key] && (now - memoryCache[key].ts < ONE_YEAR_MS)) {\n    return memoryCache[key].payload;\n  }\n  // Only the full rounds list is shared through the DB cache.\n  if (!forceFresh && variant === 'all') {\n    const { data } = await supabase\n      .from('rounds_cache')\n      .select('*')\n      .eq('league_id', league)\n      .eq('season', season)\n      .maybeSingle();\n    if (data) {\n      memoryCache[key] = { payload: data.payload, ts: now };\n      return data.payload;\n    }\n  }\n  const payload = await fetchRoundsFromAPI(league, season, current);\n  memoryCache[key] = { payload, ts: now };\n  if (variant === 'all') {\n    await supabase.from('rounds_cache').upsert({\n      league_id: league,\n      season,\n      payload,\n      updated_at: new Date().toISOString(),\n    }, { onConflict: 'league_id,season' });\n  }\n  return payload;\n}\n\n// and: router.use('/admin', requireBasicAuth, adminRouter);"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "medium",
      "reason": "One anonymous GET is enough, and no auth or limiter is present. Even normal client use of current=true on a cold league/season triggers it. Serving the wrong payload needs a memory-cache miss on the reading instance, which a restart, deploy, new instance or the anonymous purge provides."
    },
    "impact": {
      "score": "low",
      "reason": "Integrity of public, non-sensitive fixture-round listings for every reader of the affected league/season. It persists across restarts in the shared DB row and is pinned in memory for a year, but recovery is a single ttl=0 refetch without current, or a purge. No confidentiality, auth or cross-user data exposure."
    },
    "overall_severity": "low"
  },
  "confidence": {
    "score": "high",
    "reason": "Source shows the key mismatch directly. Bounded local runs through the real routing reproduced the wrong list under both a unique (league_id, season) schema and a surrogate-key schema (via the anonymous purge). The only unverified fact is the deployed table DDL, and the result holds whenever the upsert works at all."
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

- verifier_id: `v5-14-routes-fixtures-rounds-js-rounds-cache-k`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-14-routes-fixtures-rounds-js-rounds-cache-k/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-14-routes-fixtures-rounds-js-rounds-cache-k <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-14-routes-fixtures-rounds-js-rounds-cache-k/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/fixtures-rounds.js:rounds-cache-key-ignores-current"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
