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
  "fingerprint": "routes/filmes.js:cacheKey:unescaped-query-key-collision",
  "title": "Anonymous Filmes API cache poisoning through unescaped query keys in cacheKey",
  "description": "Every /filmes/v1 endpoint stores its answer in a process-wide in-memory cache, keyed by cacheKey(req). cacheKey joins the sorted query keys and values as raw `k=v` pairs with '&' and does not escape either part. Express 4's default qs parser URL-decodes query keys, so a key can contain a literal '=' and '&' (for example the encoded key `limit%3D20%26type` decodes to 'limit=20&type'). An anonymous caller can therefore send a request whose cache key is identical to that of a documented honest request such as `?country=br&limit=20&type=movie`. In that crafted request, read(req) sees limit and type as absent and computes a different answer: all show types at the default rail size instead of movies only, or an empty search result. That answer is stored under the honest key and served from cache to every honest client using that URL until the TTL expires (10 minutes for the data cache, 5 for search). It is also sent with `Cache-Control: public, max-age, s-maxage`, so browsers or a CDN that miss on the honest URL can keep the wrong answer longer. Response values cannot be injected: each value still passes the per-parameter validators. The wrong answer is always a legitimate catalogue answer for a different parameter set.",
  "root_cause": "routes/filmes.js:31 serialises req.query as `${k}=${req.query[k]}` joined by '&', without encoding keys or values. The cache key is therefore not an injective function of the parsed parameters that read(req) consumes. One qs-decoded parameter named 'limit=20&type' with value 'movie' produces the same string as the two parameters limit=20 and type=movie. The endpoint wrapper (routes/filmes.js:52) uses that ambiguous key to select a shared cache entry.",
  "intended_behavior": "Two requests should share a cache entry only if read(req) sees the same parameters. A request carrying unexpected parameter names must never occupy the cache slot of a different, documented parameter set.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 147,
      "scope": "app.use('/filmes/v1', filmesRouter)",
      "description": "The Filmes catalogue router is mounted with no auth middleware (comment: 'public, cached'), so any anonymous internet caller reaches it."
    },
    {
      "kind": "propagation",
      "file": "routes/filmes.js",
      "line": 95,
      "scope": "GET /rails/:rail (and GET /search at line 178)",
      "description": "The handlers are wrapped in endpoint(caches.data, read) and endpoint(caches.search, read). Both caches are module-level and shared by all callers."
    },
    {
      "kind": "propagation",
      "file": "routes/filmes.js",
      "line": 31,
      "scope": "cacheKey(req)",
      "description": "The key is built from raw `${k}=${v}` pairs joined by '&'. The decoded key 'limit=20&type' with value 'movie', next to country=br, yields '/filmes/v1/rails/trending?country=br&limit=20&type=movie', identical to the honest request's key."
    },
    {
      "kind": "propagation",
      "file": "routes/filmes.js",
      "line": 99,
      "scope": "rails read(req)",
      "description": "read() takes req.query.type, which is absent in the crafted request, so p.type defaults to 'all' and no show_type filter is applied (line 102). req.query.limit is also absent, so line 105 uses the rail default (RAIL_SIZE + FEATURED). For /search, req.query.q is absent, so term is '' and line 182 returns []."
    },
    {
      "kind": "sink",
      "file": "services/filmes/cache.js",
      "line": 17,
      "scope": "createCache.get",
      "description": "The crafted request's answer is stored under the colliding key. Later honest requests with that key hit it at line 11 and receive it without a database read until ttlMs elapses."
    }
  ],
  "evidence": [
    {
      "file": "routes/filmes.js",
      "line": 31,
      "description": "`Object.keys(req.query).sort().map((k) => `${k}=${req.query[k]}`).join('&')` does not encode keys or values, so the key is ambiguous."
    },
    {
      "file": "routes/filmes.js",
      "line": 52,
      "description": "`cache.get(cacheKey(req), () => read(req))`: the ambiguous key selects a cache entry shared by all callers."
    },
    {
      "file": "routes/filmes.js",
      "line": 53,
      "description": "Every answer is sent with `Cache-Control: public, max-age=..., s-maxage=...`, so downstream browser and CDN caches can also keep the poisoned answer."
    },
    {
      "file": "services/filmes/cache.js",
      "line": 11,
      "description": "A cache hit within ttlMs returns the stored value without re-reading. caches.data uses a 10-minute TTL and caches.search a 5-minute TTL (routes/filmes.js:25-26)."
    },
    {
      "file": "services/filmes/params.js",
      "line": 15,
      "description": "type() defaults to 'all' when absent, and int() (line 25) returns the fallback when absent. The crafted request therefore passes validation and yields a different answer instead of a 400."
    },
    {
      "file": "routes/filmes.js",
      "line": 182,
      "description": "/search returns [] when q is absent, so an empty answer is what gets cached for the victim's search key."
    },
    {
      "file": "docs/filmes-api.md",
      "line": 38,
      "description": "Documents `GET /filmes/v1/rails/trending?country&type&limit` (and search `?q&country&limit` at line 51). These are the honest parameter sets whose keys an attacker can reproduce."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None. /filmes/v1 is mounted without auth."
    },
    {
      "kind": "data_state",
      "description": "The crafted request must populate the key while no fresh honest entry exists: on a cold key, after the TTL expires, or after the entry is evicted by the size cap (oldest first; max 3000 in data, 2000 in search). If the honest entry is already cached, the crafted request just receives the honest answer (observed). Repeating the crafted request at each expiry keeps the slot poisoned."
    },
    {
      "kind": "system_configuration",
      "description": "The honest URL must contain a parameter that read() tolerates being absent (type, limit, q, ...) which can be folded into a single encoded key that sorts into the same position (for example country plus limit/type, or country plus limit/q)."
    },
    {
      "kind": "environmental_dependency",
      "description": "Express 4 in its default 'extended' query-parser mode, with qs, decodes %3D and %26 inside a query key into a literal key name. Verified with real qs 6.15.3 from the host tool directory using Express's options ({allowPrototypes:true}). server.js does not override the query parser."
    }
  ],
  "execution": {
    "attacker_perspective": "Anonymous internet caller with no credentials, poisoning the shared server-side Filmes cache entry for a documented honest request URL.",
    "payloads": [
      "GET /filmes/v1/rails/trending?country=br&limit%3D20%26type=movie",
      "GET /filmes/v1/search?country=br&limit%3D30%26q=abc"
    ],
    "instructions": [
      "In the parent sandbox (no network, empty allowlisted env, stub supabase returning a dummy row that records whether a show_type=movie filter and which limit were applied), import the real server.js. Replace the stub's URLSearchParams-based req.query with real qs.parse(search, {allowPrototypes:true}) and dispatch through the real Filmes router, endpoint wrapper and cache.",
      "Control: GET /filmes/v1/rails/trending?country=us&limit=20&type=movie returns DUMMY-MOVIE-ONLY with limit 20.",
      "Send the crafted GET /filmes/v1/rails/trending?country=br&limit%3D20%26type=movie, then the honest GET /filmes/v1/rails/trending?country=br&limit=20&type=movie.",
      "Repeat with GET /filmes/v1/search?country=br&limit%3D30%26q=abc followed by GET /filmes/v1/search?country=br&limit=30&q=abc (control with country=us returns DUMMY-SEARCH-abc).",
      "Negative check: once the honest entry is cached (country=mx), the crafted request cannot displace it before the TTL expires.",
      "Command: tools/sandbox.sh v3-13-routes-filmes-js-cachekey-unescaped-quer verify-cachekey.mjs check-1; output at agents/v3-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-1.txt"
    ],
    "observed_result": "With real qs parsing (agents/v3-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-1.txt), the crafted rails request parsed as {country:'br','limit=20&type':'movie'}. Its cacheKey was /filmes/v1/rails/trending?country=br&limit=20&type=movie, and it returned DUMMY-ALL-TYPES with limit 29 (no movie filter, default size). The honest request {country:'br',limit:'20',type:'movie'} produced the identical key. It received the same DUMMY-ALL-TYPES/limit 29 answer with no new DB call and Cache-Control public, max-age=300, s-maxage=600. The control honest request returned DUMMY-MOVIE-ONLY with limit 20. For search, the crafted request cached [] under /filmes/v1/search?country=br&limit=30&q=abc, and the honest q=abc request then received [] with no new DB call (the control returned DUMMY-SEARCH-abc). Negative: when the honest entry was cached first, the crafted request received the honest answer."
  },
  "remediation": {
    "strategy": "Make the cache key an unambiguous encoding of the parsed query: encode keys and values, or JSON-encode the sorted entries. Better still, key each endpoint on the validated parameters its read actually uses, so unknown parameters cannot occupy a documented request's slot. Add a regression test: cacheKey for {country:'br','limit=20&type':'movie'} must differ from cacheKey for {country:'br',limit:'20',type:'movie'}.",
    "code_changes": [
      {
        "file_name": "routes/filmes.js",
        "fixed_code": "/** The cache key of a request: its path and its query, sorted and unambiguously encoded. */\nexport function cacheKey(req) {\n  const entries = Object.keys(req.query).sort().map((k) => [k, req.query[k]]);\n  return `${req.baseUrl}${req.path}?${JSON.stringify(entries)}`;\n}"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "medium",
      "reason": "It needs one anonymous GET with a URL-encoded key, and the honest parameter sets are documented. The attacker must land the request when the honest key is cold or expired, or after evicting it via the size cap. It can be retried at every TTL expiry."
    },
    "impact": {
      "score": "low",
      "reason": "Affects only the integrity and availability of public catalogue answers: wrong rail contents (all types or default size instead of the requested filter) or empty search results, served to all users of that URL for 5-10 minutes per poisoning, plus any downstream public cache. There is no private data, no privilege change and no arbitrary content injection, because values still pass the per-parameter validators."
    },
    "overall_severity": "low"
  },
  "confidence": {
    "score": "high",
    "reason": "The source-level root cause was independently reproduced through the real server.js, Filmes router, endpoint wrapper and cache, using the real qs parser with Express 4's options. Only the database was stubbed. A negative control shows the expected precondition (a cold or expired key)."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "server.js%23app::repo-wide::repo-in-scope::ATTACK-CLASSES.md%23Wildcard",
    "surface": "whole in-scope server",
    "boundary": "any boundary not covered above",
    "attack_class": "Wildcard",
    "checks": [
      {
        "agent_id": "h11-wildcard-obvious",
        "reviewed_paths": [
          "server.js",
          "routes/filmes.js",
          "services/filmes/cache.js",
          "services/filmes/params.js",
          "docs/filmes-api.md"
        ],
        "invariant": "The shared in-memory Filmes response cache must key each answer by exactly the parameters its read used, so one anonymous caller cannot store an answer under another request's key.",
        "method": "local",
        "result": "cacheKey joins raw `${k}=${v}` without escaping. A query key that contains '=' and '&' (for example 'limit=20&type') produces the same cache key as an honest request with separate limit and type parameters, while the read sees those parameters as absent. The attacker's all-types rail and empty search answer were then served from cache to the honest request, with no new database read.",
        "artifact": "agents/h11-wildcard-obvious/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h11-wildcard-obvious",
        "reviewed_paths": [
          "routes/players.js",
          "services/players.js",
          "routes/teams.js"
        ],
        "invariant": "Anonymous search terms that are interpolated into PostgREST .or() filter strings outside the injection peer's routes must not be able to add filter clauses.",
        "method": "source",
        "result": "Not exploitable. players.js:149,195 use cleanSearch (services/players.js:150-151) and teams.js:136 uses an inline replace (teams.js:105). Both strip , ( ) * % and backslash, so no extra or(), and() or column clause can be formed. Only ilike wildcard text '_' remains.",
        "artifact": null
      },
      {
        "agent_id": "h11-wildcard-obvious",
        "reviewed_paths": [
          "routes/matches.js",
          "routes/partidas.js",
          "routes/videos.js",
          "routes/images.js",
          "routes/campaign.js",
          "routes/fcm.js"
        ],
        "invariant": "The remaining unowned routes and odd mounts (videos router mounted at both / and /videos, /image behind Basic Auth, /api/notifications/campaign, anonymous GET /stats) must not expose a state change or private data beyond their documented tier.",
        "method": "source",
        "result": "matches and partidas are read-only date filters on public listings, and videos falls under the peer-owned refresh unit. images.js is behind requireBasicAuth (server.js:174) and campaign.js POST /campaign is behind requireAdminOrApiKey. GET /stats (fcm.js:348) is anonymous but returns only aggregate device counts: a hardening note, not a finding.",
        "artifact": null
      },
      {
        "agent_id": "h11-wildcard-obvious",
        "reviewed_paths": [
          "routes/own-auth.js",
          "services/own-auth.js",
          "services/ops/summary.js",
          "middleware/ops-admin.js",
          "services/image-generator.js"
        ],
        "invariant": "Fallback, compatibility and odd helper code must not reopen a redirect, secret or admin path: Discord redirect_to, the Facebook app-secret URL, ops log masking, the ops token cache and the sidecar spawn environment.",
        "method": "source",
        "result": "returnTarget (services/own-auth.js:246-252) accepts only 'app' or exact OWN_AUTH_WEB_REDIRECTS entries. getJson never echoes the debug_token URL that carries appId|appSecret (services/own-auth.js:141-153). Ops log masking is reachable only after requireOpsAdmin, and that cache keys on the full token. The sidecar's inherited environment is owned by the CLOUD peer unit.",
        "artifact": null
      },
      {
        "agent_id": "v3-13-routes-filmes-js-cachekey-unescaped-quer",
        "reviewed_paths": [
          "docs/filmes-api.md",
          "routes/filmes.js",
          "server.js",
          "services/filmes/cache.js",
          "services/filmes/params.js"
        ],
        "invariant": "Phase 3 independent verification of routes/filmes.js:cacheKey:unescaped-query-key-collision",
        "method": "source",
        "result": "confirmed: With real qs parsing (agents/v3-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-1.txt), the crafted rails request parsed as {country:'br','limit=20&type':'movie'}. Its cacheKey was /filmes/v1/rails/trending?country=br&limit=20&type=movie, and it returned DUMMY-ALL-TYPES with limit 29 (no movie filter, default size). The honest request {country:'br',limit:'20',type:'movie'} produced the identical key. It received the same DUMMY-ALL-TYPES/limit 29 answer with no new DB call and Cache-Control public, max-age=300, s-maxage=600. The control honest request returned DUMMY-MOVIE-ONLY with limit 20. For search, the crafted request cached [] under /filmes/v1/search?country=br&limit=30&q=abc, and the honest q=abc request then received [] with no new DB call (the control returned DUMMY-SEARCH-abc). Negative: when the honest entry was cached first, the crafted request received the honest answer.",
        "artifact": null
      },
      {
        "agent_id": "v3-13-routes-filmes-js-cachekey-unescaped-quer",
        "reviewed_paths": [
          "docs/filmes-api.md",
          "routes/filmes.js",
          "server.js",
          "services/filmes/cache.js",
          "services/filmes/params.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/filmes.js:cacheKey:unescaped-query-key-collision",
        "method": "local",
        "result": "confirmed: With real qs parsing (agents/v3-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-1.txt), the crafted rails request parsed as {country:'br','limit=20&type':'movie'}. Its cacheKey was /filmes/v1/rails/trending?country=br&limit=20&type=movie, and it returned DUMMY-ALL-TYPES with limit 29 (no movie filter, default size). The honest request {country:'br',limit:'20',type:'movie'} produced the identical key. It received the same DUMMY-ALL-TYPES/limit 29 answer with no new DB call and Cache-Control public, max-age=300, s-maxage=600. The control honest request returned DUMMY-MOVIE-ONLY with limit 20. For search, the crafted request cached [] under /filmes/v1/search?country=br&limit=30&q=abc, and the honest q=abc request then received [] with no new DB call (the control returned DUMMY-SEARCH-abc). Negative: when the honest entry was cached first, the crafted request received the honest answer.",
        "artifact": "agents/v3-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-1.txt"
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



# Your agent identity and execution boundary

- verifier_id: `v5-13-routes-filmes-js-cachekey-unescaped-quer`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-13-routes-filmes-js-cachekey-unescaped-quer/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-13-routes-filmes-js-cachekey-unescaped-quer <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-13-routes-filmes-js-cachekey-unescaped-quer/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/filmes.js:cacheKey:unescaped-query-key-collision"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
