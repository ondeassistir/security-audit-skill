# onde-server run 2 — confirmed finding details

This file covers each confirmed record of medium severity or higher, copied from `findings.json`. All reproductions are bounded local sandbox runs that used dummy credentials, dummy principals and stubbed upstreams. None of them is guidance for live testing.

## Anonymous GET /standings?ttl=0 does the same forced API-Football refresh and standings_cache overwrite that was restricted to admins at /admin/standings/refresh

`routes/standings.js:publicRouter-GET-root:ttl0-forced-refresh-bypasses-admin-refresh` · **medium** · confidence high

Run-1 remediation put the standings refresh (POST /admin/standings/refresh) behind requireBasicAuth because it spends API-Football quota and overwrites the shared standings_cache row (server.js:155). The public GET /standings route, mounted with no middleware at server.js:154, still turns the anonymous query parameter ttl=0 into forceFresh=true and calls the same getCachedStandings(league, season, forceFresh). With forceFresh the function skips both the in-memory and the Supabase cache. It makes an API-Football request with the server's x-apisports-key and upserts the shared standings_cache row through the service-role client. Every anonymous ttl=0 request repeats this even when the cache is warm. routes/standings.js has no diff between e794c3a and aeab46f. The sibling /fixtures-rounds route dropped ttl=0 for this reason (routes/fixtures-rounds.js:79-80). No rate limiter applies to /standings in server.js or routes/standings.js.

**Root cause.** In publicRouter.get('/'), the forceFresh argument of getCachedStandings comes straight from the unauthenticated query string (`const forceFresh = ttl === '0'`, routes/standings.js:137). So the cache-bypassing refresh that adminRouter.post('/refresh') (line 189) performs behind requireBasicAuth can also be reached through a public route that checks no authority.

**Intended behavior.** Only admins can force an API-Football refresh and overwrite of standings_cache. Public GET /standings should serve from the memory cache, then from the Supabase cache within CACHE_TTL_MS, and fetch upstream only on a genuine cache miss, as /fixtures-rounds now does.

### Trace

1. **entrypoint** `server.js:154` `app.use('/standings', standingsRouter)` — The public standings router is mounted with no auth or rate-limit middleware. Its admin twin at line 155 is behind requireBasicAuth.
2. **propagation** `routes/standings.js:137` `publicRouter.get('/')` — forceFresh = ttl === '0', taken from the anonymous query string, then passed to getCachedStandings at line 138.
3. **propagation** `routes/standings.js:105` `getCachedStandings` — With forceFresh true, the memory-cache check (line 105) and the Supabase standings_cache read (line 110) are both skipped.
4. **propagation** `routes/standings.js:94` `fetchStandingsFromAPI` — An API-Football request is sent with the server's x-apisports-key header (API_FOOTBALL_KEY).
5. **sink** `routes/standings.js:121` `getCachedStandings` — The service-role upsert overwrites the shared standings_cache row for that league and season. This is the same effect as the admin-gated refresh at line 189.

### Evidence

- `routes/standings.js:189` — The admin refresh calls getCachedStandings(league, season, true), the same forced path the public route reaches with ttl=0.
- `server.js:155` — Only the /admin/standings mount received requireBasicAuth in the run-1 fix. Its comment says it 'writes the shared standings cache: admins only'.
- `routes/fixtures-rounds.js:79` — The sibling public route records that ttl=0 is no longer honoured because anyone could spend the API-Football quota with it. Standings was left unchanged.
- `routes/standings.js:110` — The Supabase-cache read is also guarded by !forceFresh, so a fresh database row does not stop the upstream call.

### Bounded local reproduction

- **Dummy principal:** Anonymous internet client with no credentials.
- **Native input:**
  - `GET /standings?league=71&season=2024&ttl=0`
- **Instructions:**
  1. In the parent sandbox with stubs and a dummy API_FOOTBALL_KEY, import server.js. Shape the Supabase stub so that standings_cache.maybeSingle returns a row with updated_at = now (a warm database cache).
  2. Dispatch anonymous GET /standings?league=71&season=2024 twice. Expect it to be served from the database cache and then from the memory cache, with no fetch.
  3. Dispatch anonymous GET /standings?league=71&season=2024&ttl=0 twice with no Authorization header and record globalThis.__calls for each request.
  4. For comparison, dispatch an anonymous POST /admin/standings/refresh with {league:71, season:2024}.
  5. Output: agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt

**Observed output.** With a warm cache, the anonymous requests without ttl made no fetch: the first did one standings_cache select, the second made zero calls. Each of the two anonymous ttl=0 requests returned 200 with the upstream body. Despite the warm cache, each recorded one fetch GET https://v3.football.api-sports.io/standings?league=71&season=2024 and one standings_cache.upsert. The anonymous POST /admin/standings/refresh returned 401 with zero calls (agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt). Quota exhaustion was not tested.

**Invariant this proves.** Only admins can force an API-Football refresh and overwrite of standings_cache. Public GET /standings should serve from the memory cache, then from the Supabase cache within CACHE_TTL_MS, and fetch upstream only on a genuine cache miss, as /fixtures-rounds now does.

### Conditions and containment

- **authentication_level** — None: any internet caller.
- **system_configuration** — API_FOOTBALL_KEY is set (fetchStandingsFromAPI throws without it, and standings cannot work without it). No rate limiter is attached to /standings in server.js or routes/standings.js. Any limiter at the edge or reverse proxy cannot be seen from source.

### Remediation and regression

Stop honouring ttl (or any other caller-controlled force flag) on the public route, matching /fixtures-rounds, and leave forced refresh to the admin-gated POST /admin/standings/refresh. Separate hardening: validating league and season as numbers also stops arbitrary values reaching the upstream URL and the cache key. Regression test: an anonymous GET /standings?...&ttl=0 with a warm cache must make no fetch and no upsert.

`routes/standings.js`:

```js
publicRouter.get('/', async (req, res) => {
  const { league, season, team } = req.query; // ttl is intentionally ignored on the public route
  if (!league || !season) {
    return res.status(400).json({ error: 'league and season required' });
  }
  if (!/^\d{1,6}$/.test(String(league)) || !/^\d{4}$/.test(String(season))) {
    return res.status(400).json({ error: 'league and season must be numbers' });
  }

  try {
    const payload = await getCachedStandings(league, season); // never forceFresh from a public request
    // ...rest of the handler unchanged...

```

**Severity rationale.** Likelihood high: One unauthenticated GET with a simple query flag. No auth, no rate limit and no cache stands in the way in source. Impact medium: Each request spends one API-Football call on the server's key and rewrites a shared standings_cache row. Repeating the request can drain the paid quota that other features share. This is the operation the owner deliberately restricted to admins. The cache is overwritten with real upstream data, not data the attacker chooses, and quota exhaustion was not observed.

## Anonymous /match-videos/:id cache misses run 140 to 380 YouTube search.list calls per request, with no limit and no request coalescing

`services/youtube.js:match-videos-anonymous-cache-miss-search-fanout` · **medium** · confidence medium

The run-1 fix put refresh=true behind Basic Auth and reduced the region parameter to a sorted, de-duplicated subset of 7 known regions. The paid YouTube fan-out still runs for any anonymous request whose (matchId, region set) cache key has no row younger than 24 hours. Each match has 127 possible region sets, and any id found in fixtures (for the given league and year) or in match_details qualifies. fetchMatchVideos loops over 4 video types and up to 5 query variants. For each query, searchVideos makes one search.list call per approved channel in the chosen regions, after de-duplication (7 for BR, 19 for all regions). The code counts each call as 100 quota units. Nothing on the path sets a total call budget, requires authentication, limits each client, or merges concurrent misses into one fetch. When searches return nothing, the request stops at no point. In an independent bounded local run through the real Express app, these anonymous requests made the following search.list calls: default BR, 140 (14,000 units by the code's count); all 7 regions through the /videos mount, 380 (38,000 units); two concurrent identical DE,FR requests, 80 in total (40 each) with 2 cache upserts. A request served from a fresh cache row made 0 calls. When the upstream returns quotaExceeded, searchVideos only breaks out of the per-channel loop and returns an empty list. The outer query loop keeps going (20 failing calls for IT), and the route then caches the all-empty result under that key for 24 hours. YouTube's documented default project quota is 10,000 units a day, so one anonymous request can exceed it by the code's own count. Matches fetched while the quota is exhausted keep serving empty video lists until their cache rows expire.

**Root cause.** routes/videos.js:92-103 serves the cache only when a row younger than 24 hours exists (services/youtube.js:515-537). On any miss, for any anonymous caller, the handler goes on to processMatchVideos (routes/videos.js:151/160) and youtubeService.fetchMatchVideos (line 207). services/youtube.js:332-369 loops over 4 types x 5 queries and stops early only when results exist. searchVideos (lines 208-229) makes one axios search call per approved channel, with no total budget. The route has no auth, ipRateLimit or in-flight de-duplication (routes/videos.js:48; server.js:162-163). The cache key varies over 127 region subsets per match. After a quotaExceeded error, empty results are still cached (routes/videos.js:217, services/youtube.js:246-248, 497-505).

**Intended behavior.** Anonymous callers should read cached results only, or at most trigger a small, fixed search budget per match per period. Concurrent misses should share one in-flight fetch. First fetches and refreshes should come from a background job or an authenticated path. An empty result caused by a quota error should not be cached for 24 hours.

### Trace

1. **entrypoint** `server.js:163` `app.use('/', videosRouter)` — The videos router is mounted at the root, and at /videos on line 162. Neither mount has auth or rate-limit middleware, and server.js applies no global limiter.
2. **propagation** `routes/videos.js:92` `router.get('/match-videos/:matchId')` — Only an authenticated refresh=true skips the cache. Every other request reads the cache, and a miss for the canonical (matchId, region set) key falls through to a live fetch for anonymous callers.
3. **propagation** `routes/videos.js:207` `processMatchVideos` — Calls youtubeService.fetchMatchVideos with the caller-chosen region set, which can be up to 19 distinct approved channels.
4. **propagation** `services/youtube.js:341` `fetchMatchVideos` — Runs up to 5 query variants for each of the 4 video types (line 332). It stops early only when results exist (lines 359-366).
5. **sink** `services/youtube.js:228` `searchVideos` — Makes one search.list call per channel with the server's YOUTUBE_API_KEY. The code counts 100 units for each (line 229).

### Evidence

- `routes/videos.js:92` — Basic Auth only decides whether refresh=true can skip the cache. A cache miss is served to anonymous callers by a live fetch.
- `routes/videos.js:11` — canonicalRegions limits the region parameter to subsets of 7 regions. That still allows 127 distinct cache keys per match.
- `services/youtube.js:208` — The per-channel loop makes a separate search.list call for each approved channel.
- `services/youtube.js:364` — The query loop stops after 3 queries only when results exist. With no results, all 5 queries run for every type.
- `services/youtube.js:246` — quotaExceeded only breaks the channel loop, so searchVideos returns an empty list and the outer query loop continues. routes/videos.js:217 then caches the all-empty result, and getCachedVideos (services/youtube.js:533) serves it for 24 hours.

### Bounded local reproduction

- **Dummy principal:** Unauthenticated client sending ordinary GET requests with no Authorization header.
- **Native input:**
  - `GET /match-videos/2000002?league=71&season=2026`
  - `GET /videos/match-videos/2000002?league=71&season=2026&region=us,br,de,fr,it,es,uk`
  - `2 concurrent x GET /match-videos/2000002?league=71&season=2026&region=DE,FR`
  - `GET /match-videos/2000002?league=71&season=2026&region=IT (upstream returns 403 quotaExceeded)`
- **Instructions:**
  1. Run the harness in the parent sandbox (no network, read-only target, stubbed axios and Supabase). It shapes Supabase so that fixture 2000002 exists and match_youtube_videos has no row for the requested region key. The axios stub returns empty search items, and YouTubeService.sleep resolves immediately.
  2. Dispatch the payloads through the real Express app with no Authorization header. Count the recorded axios calls to googleapis.com/youtube/v3/search and the match_youtube_videos upserts. As calibration, repeat the BR request with a fresh cache row. Then make the search stub throw a 403 quotaExceeded error and capture the upserted value (agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt).

**Observed output.** Anonymous BR miss: 200, cached=false, 140 search calls. Anonymous all-7-region miss through /videos: 200, 380 search calls. Two concurrent identical DE,FR requests: 80 search calls and 2 cache upserts. Fresh cache row: cached=true, 0 calls. Upstream quotaExceeded on IT: 200, 20 failing search calls, and one upsert caching {highlights:[],goals:[],interview:[],analysis:[]} under region IT. Every call carried the server API key (agents/v3-18-services-youtube-js-match-videos-anonymo/artifacts/out/check-1.txt).

**Invariant this proves.** Anonymous callers should read cached results only, or at most trigger a small, fixed search budget per match per period. Concurrent misses should share one in-flight fetch. First fetches and refreshes should come from a background job or an authenticated path. An empty result caused by a quota error should not be cached for 24 hours.

### Conditions and containment

- **authentication_level** — None. Any anonymous client that sends a GET request.
- **data_state** — The matchId must exist in fixtures (for that league and kickoff year) or in match_details, and the chosen (matchId, region set) key must have no cache row younger than 24 hours. Fixture ids are public through the app's listings, and 127 region subsets per match supply fresh keys.
- **third_party_dependency** — The real YouTube Data API project quota decides how many requests it takes to exhaust it. The documented default is 10,000 units a day, and one all-region miss uses 38,000 units by the code's count.

### Remediation and regression

Make the anonymous path cache-only, or bound it. Apply ipRateLimit to /match-videos. Keep a per-process in-flight map keyed by (matchId, canonical regions) so concurrent misses share one fetch. Give fetchMatchVideos a hard per-request search-call budget and a per-match cooldown. When a quota error occurs, stop the whole fetch and do not cache the empty result. Move first fetches to the background worker for matches the app lists.

`routes/videos.js`:

```js
import { ipRateLimit } from '../middleware/client-ip.js';
const videosLimit = ipRateLimit({ limit: 10, windowMs: 60_000 });
const inFlight = new Map();
router.get('/match-videos/:matchId', videosLimit, async (req, res) => { /* existing validation and cache read */ });
// in processMatchVideos, on a miss:
const key = `${matchId}|${Array.isArray(regions) ? regions.join(',') : regions}`;
if (!inFlight.has(key)) inFlight.set(key, youtubeService.fetchMatchVideos(searchData, regions, { maxSearchCalls: 8 }).finally(() => inFlight.delete(key)));
const videos = await inFlight.get(key);
if (!videos.quotaExceeded) await youtubeService.cacheMatchVideos(parseInt(matchId), videos, regions);
```

`services/youtube.js`:

```js
// in fetchMatchVideos: count calls against options.maxSearchCalls and stop when it is reached;
// in searchVideos: on quotaExceeded/dailyLimitExceeded, throw a QuotaError so that fetchMatchVideos
// aborts all remaining types and queries and marks the result quotaExceeded (not cached).
```

**Severity rationale.** Likelihood high: Anonymous, needs only a public fixture id, and one request is enough. 127 region subsets per match and concurrent identical requests produce fresh misses at will. Impact medium: One request can use more than the default daily YouTube quota for the shared project key. The match-video feature then degrades for all users, and empty results stay cached for 24 hours for each key fetched during the outage. There is no data exposure or code execution.

