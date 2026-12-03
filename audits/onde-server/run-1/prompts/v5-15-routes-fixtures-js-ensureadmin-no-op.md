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
  "fingerprint": "routes/fixtures.js:ensureAdmin:no-op",
  "title": "No-op ensureAdmin lets anonymous callers attempt service-role inserts and overwrites of rows in the matches table",
  "description": "routes/fixtures.js defines ensureAdmin as a pass-through (line 35), so POST /fixtures/add-match, POST /fixtures/refresh-match/:match_id and GET /fixtures/search-matches accept anonymous requests. server.js:145 mounts the fixtures router with no auth middleware, and only cors and express.json run before it. add-match takes a caller-chosen api_football_id, fetches that fixture from API-Football with the server key, and passes the result to supabase.from('matches').upsert() through the service-role client (db.js:8). refresh-match looks up an existing row by match_id, re-fetches its fixture, and calls supabase.from('matches').update(...).eq('match_id', ...). The caller chooses only the fixture id or the match_id. The data written comes from API-Football, not from the caller. transformFixture is an identity placeholder (line 36), so the object sent to PostgREST keeps API-Football's nested shape {fixture, league, teams, goals, score}. Every other source-visible reader and writer of matches uses flat columns: api_football_id, match_status, home_team, away_team, kickoff, league_id and league. Of the five nested keys, only `league` appears anywhere in the source as a matches column. Both handlers ignore the {error} returned by supabase and always answer 200 {success:true}, so a success response does not show that a row was written. Whether anonymous callers can actually create or overwrite matches rows depends on whether the deployed matches schema accepts these keys. If it does, the rows feed public listings and the push-notification and live-sync workers. search-matches by itself only repeats the anonymous API-Football proxying that GET /fixtures already offers, so it adds no new boundary crossing. The same no-op ensureAdmin is copied from the legacy baseline sources/onde-futebol/fixtures_router.js:47, so these routes were never protected.",
  "claimed_root_cause": "routes/fixtures.js:35 implements ensureAdmin as (req, res, next) => next(). The admin-only match routes at lines 447, 462 and 473 therefore run for anonymous callers and reach service-role update and upsert calls on the matches table (lines 457 and 480). The write payload is the unmodified API-Football fixture object, because transformFixture at line 36 is an identity function.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 145,
      "scope": "app.use('/fixtures', fixturesRouter)",
      "description": "The fixtures router is mounted for anonymous internet callers with no auth middleware. Only cors (line 59) and express.json (line 90) run before it."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures.js",
      "line": 35,
      "scope": "ensureAdmin",
      "description": "The placeholder middleware always calls next(), so the routes guarded by it perform no authentication or authorization check."
    },
    {
      "kind": "propagation",
      "file": "routes/fixtures.js",
      "line": 475,
      "scope": "router.post('/add-match')",
      "description": "The caller-chosen api_football_id from req.body is fetched from API-Football with the server x-apisports-key. transformFixture (identity) returns the nested upstream object unchanged."
    },
    {
      "kind": "sink",
      "file": "routes/fixtures.js",
      "line": 480,
      "scope": "supabase.from('matches').upsert(matchData)",
      "description": "The nested upstream fixture object is sent as an upsert to matches through the service-role client on behalf of an anonymous caller. The returned error is ignored and the handler always responds {success:true}."
    }
  ],
  "evidence": [
    {
      "file": "routes/fixtures.js",
      "line": 35,
      "description": "const ensureAdmin = (req, res, next) => next(); is a no-op guard on refresh-match (line 447), search-matches (line 462) and add-match (line 473)."
    },
    {
      "file": "routes/fixtures.js",
      "line": 36,
      "description": "const transformFixture = (fixture) => fixture; so the raw API-Football shape {fixture, league, teams, goals, score} is the write payload."
    },
    {
      "file": "routes/fixtures.js",
      "line": 457,
      "description": "refresh-match: await supabase.from('matches').update(updatedMatch).eq('match_id', match_id); the error is ignored and the response is always {success:true}."
    },
    {
      "file": "db.js",
      "line": 8,
      "description": "The shared supabase client is created with SUPABASE_SERVICE_KEY, so RLS does not restrict these writes."
    },
    {
      "file": "workers/live-sync.js",
      "line": 168,
      "description": "The live-sync worker upserts flat rows into matches with onConflict 'api_football_id', using columns such as match_status, live_events and league_round."
    },
    {
      "file": "routes/social.js",
      "line": 189,
      "description": "A reader selects the flat matches columns api_football_id, home_team, away_team, league, kickoff, match_status, league_round_translated, league_id and broadcasts. No source names fixture, teams, goals or score as matches columns."
    },
    {
      "file": "sources/onde-futebol/fixtures_router.js",
      "line": 47,
      "description": "The legacy baseline has the identical no-op ensureAdmin, so these routes were never protected in the predecessor either."
    }
  ],
  "blockers": [
    "The matches table DDL is not in the repository. Only sources/onde-futebol/database/migration_new_notification_events.sql:17 alters it, adding lineups_available_at. Source alone cannot show whether PostgREST accepts an upsert or update whose top-level keys are fixture, league, teams, goals and score. If any key is not a column, PostgREST rejects the whole request (PGRST204) and nothing is written. The upsert also has no match_id or onConflict, so required-column constraints cannot be determined from source.",
    "Local sandbox evidence cannot settle this. In agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt, anonymous POST /fixtures/add-match and POST /fixtures/refresh-match/1 reached matches.upsert and matches.update with the nested payload and returned 200 {success:true}. They returned the same 200 {success:true} when the stubbed client returned a PGRST204 unknown-column error. So the HTTP response does not show whether a row was written, and the stub applies no schema."
  ],
  "validation_plan": {
    "local": "With the owner's exported DDL for public.matches (columns, NOT NULL constraints, primary key), start a throwaway local Postgres plus PostgREST on a loopback-only network. Then send the exact recorded bodies from agents/v3-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-1.txt. First, POST /matches with Prefer: resolution=merge-duplicates and body {\"fixture\":{...},\"league\":{...},\"teams\":{...},\"goals\":{...},\"score\":{...}}. Second, PATCH /matches?match_id=eq.1 with the same body against a seeded dummy row. Record whether each is rejected (PGRST204 unknown column, or a NOT NULL violation) or applied, and if applied, which columns changed. Use only dummy rows and discard the database afterwards.",
    "deployment": "The owner checks the definition of public.matches (Supabase dashboard > Table editor > matches, or information_schema.columns) for columns named fixture, teams, goals or score, and for the type of league. They also check whether match_id has a default. If all five keys are columns and the required columns are satisfiable, anonymous callers can insert rows for arbitrary API-Football fixtures and overwrite those columns on existing rows. Without sending any requests, the owner can also review PostgREST/API logs for POST or PATCH on matches originating from the server around anonymous POST /fixtures/add-match or /fixtures/refresh-match calls, and see whether they returned 2xx or 4xx. Whatever the schema shows, the source fix is the same: replace ensureAdmin with the existing admin middleware (requireBasicAuth or the ops-admin check) and check the supabase {error} before responding."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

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
      },
      {
        "agent_id": "v3-31-server-js-routes-fixtures-rounds-js-admi",
        "reviewed_paths": [
          "db.js",
          "middleware/auth.js",
          "routes/fixtures-rounds.js",
          "routes/standings.js",
          "server.js",
          "sources/onde-futebol/server.js"
        ],
        "invariant": "Phase 3 independent verification of server.js+routes/fixtures-rounds.js:admin-cache-routers:missing-auth",
        "method": "source",
        "result": "confirmed: The control GET /admin/cloudflare/images returned 401 'Authentication required.' and recorded no calls. Every /admin/standings/* and /fixtures-rounds/admin/* request returned 200 with no credentials:\n- The cache endpoints returned the inventory rows.\n- DELETE /admin/standings/purge/all recorded standings_cache.delete().neq('league_id',-1).\n- DELETE /fixtures-rounds/admin/purge/all recorded rounds_cache.delete().neq('league_id',-1).\n- The targeted purges recorded delete().eq('league_id','39').eq('season','2024') on each table.\n- POST /admin/standings/refresh recorded a fetch to https://v3.football.api-sports.io/standings?league=39&season=2024 and a standings_cache upsert. The public GET /standings?ttl=0 recorded the same calls.\nSource: agents/v3-31-server-js-routes-fixtures-rounds-js-admi/artifacts/out/check-1.txt.",
        "artifact": null
      },
      {
        "agent_id": "v3-31-server-js-routes-fixtures-rounds-js-admi",
        "reviewed_paths": [
          "db.js",
          "middleware/auth.js",
          "routes/fixtures-rounds.js",
          "routes/standings.js",
          "server.js",
          "sources/onde-futebol/server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for server.js+routes/fixtures-rounds.js:admin-cache-routers:missing-auth",
        "method": "local",
        "result": "confirmed: The control GET /admin/cloudflare/images returned 401 'Authentication required.' and recorded no calls. Every /admin/standings/* and /fixtures-rounds/admin/* request returned 200 with no credentials:\n- The cache endpoints returned the inventory rows.\n- DELETE /admin/standings/purge/all recorded standings_cache.delete().neq('league_id',-1).\n- DELETE /fixtures-rounds/admin/purge/all recorded rounds_cache.delete().neq('league_id',-1).\n- The targeted purges recorded delete().eq('league_id','39').eq('season','2024') on each table.\n- POST /admin/standings/refresh recorded a fetch to https://v3.football.api-sports.io/standings?league=39&season=2024 and a standings_cache upsert. The public GET /standings?ttl=0 recorded the same calls.\nSource: agents/v3-31-server-js-routes-fixtures-rounds-js-admi/artifacts/out/check-1.txt.",
        "artifact": "agents/v3-31-server-js-routes-fixtures-rounds-js-admi/artifacts/out/check-1.txt"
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

- verifier_id: `v5-15-routes-fixtures-js-ensureadmin-no-op`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-15-routes-fixtures-js-ensureadmin-no-op/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-15-routes-fixtures-js-ensureadmin-no-op/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-15-routes-fixtures-js-ensureadmin-no-op <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-15-routes-fixtures-js-ensureadmin-no-op/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/fixtures.js:ensureAdmin:no-op"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
