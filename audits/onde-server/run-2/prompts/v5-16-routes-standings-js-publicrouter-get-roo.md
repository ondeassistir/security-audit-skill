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
  "fingerprint": "routes/standings.js:publicRouter-GET-root:ttl0-forced-refresh-bypasses-admin-refresh",
  "title": "Anonymous GET /standings?ttl=0 does the same forced API-Football refresh and standings_cache overwrite that was restricted to admins at /admin/standings/refresh",
  "description": "Run-1 remediation put the standings refresh (POST /admin/standings/refresh) behind requireBasicAuth because it spends API-Football quota and overwrites the shared standings_cache row (server.js:155). The public GET /standings route, mounted with no middleware at server.js:154, still turns the anonymous query parameter ttl=0 into forceFresh=true and calls the same getCachedStandings(league, season, forceFresh). With forceFresh the function skips both the in-memory and the Supabase cache. It makes an API-Football request with the server's x-apisports-key and upserts the shared standings_cache row through the service-role client. Every anonymous ttl=0 request repeats this even when the cache is warm. routes/standings.js has no diff between e794c3a and aeab46f. The sibling /fixtures-rounds route dropped ttl=0 for this reason (routes/fixtures-rounds.js:79-80). No rate limiter applies to /standings in server.js or routes/standings.js.",
  "root_cause": "In publicRouter.get('/'), the forceFresh argument of getCachedStandings comes straight from the unauthenticated query string (`const forceFresh = ttl === '0'`, routes/standings.js:137). So the cache-bypassing refresh that adminRouter.post('/refresh') (line 189) performs behind requireBasicAuth can also be reached through a public route that checks no authority.",
  "intended_behavior": "Only admins can force an API-Football refresh and overwrite of standings_cache. Public GET /standings should serve from the memory cache, then from the Supabase cache within CACHE_TTL_MS, and fetch upstream only on a genuine cache miss, as /fixtures-rounds now does.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "server.js",
      "line": 154,
      "scope": "app.use('/standings', standingsRouter)",
      "description": "The public standings router is mounted with no auth or rate-limit middleware. Its admin twin at line 155 is behind requireBasicAuth."
    },
    {
      "kind": "propagation",
      "file": "routes/standings.js",
      "line": 137,
      "scope": "publicRouter.get('/')",
      "description": "forceFresh = ttl === '0', taken from the anonymous query string, then passed to getCachedStandings at line 138."
    },
    {
      "kind": "propagation",
      "file": "routes/standings.js",
      "line": 105,
      "scope": "getCachedStandings",
      "description": "With forceFresh true, the memory-cache check (line 105) and the Supabase standings_cache read (line 110) are both skipped."
    },
    {
      "kind": "propagation",
      "file": "routes/standings.js",
      "line": 94,
      "scope": "fetchStandingsFromAPI",
      "description": "An API-Football request is sent with the server's x-apisports-key header (API_FOOTBALL_KEY)."
    },
    {
      "kind": "sink",
      "file": "routes/standings.js",
      "line": 121,
      "scope": "getCachedStandings",
      "description": "The service-role upsert overwrites the shared standings_cache row for that league and season. This is the same effect as the admin-gated refresh at line 189."
    }
  ],
  "evidence": [
    {
      "file": "routes/standings.js",
      "line": 189,
      "description": "The admin refresh calls getCachedStandings(league, season, true), the same forced path the public route reaches with ttl=0."
    },
    {
      "file": "server.js",
      "line": 155,
      "description": "Only the /admin/standings mount received requireBasicAuth in the run-1 fix. Its comment says it 'writes the shared standings cache: admins only'."
    },
    {
      "file": "routes/fixtures-rounds.js",
      "line": 79,
      "description": "The sibling public route records that ttl=0 is no longer honoured because anyone could spend the API-Football quota with it. Standings was left unchanged."
    },
    {
      "file": "routes/standings.js",
      "line": 110,
      "description": "The Supabase-cache read is also guarded by !forceFresh, so a fresh database row does not stop the upstream call."
    }
  ],
  "conditions": [
    {
      "kind": "authentication_level",
      "description": "None: any internet caller."
    },
    {
      "kind": "system_configuration",
      "description": "API_FOOTBALL_KEY is set (fetchStandingsFromAPI throws without it, and standings cannot work without it). No rate limiter is attached to /standings in server.js or routes/standings.js. Any limiter at the edge or reverse proxy cannot be seen from source."
    }
  ],
  "execution": {
    "attacker_perspective": "Anonymous internet client with no credentials.",
    "payloads": [
      "GET /standings?league=71&season=2024&ttl=0"
    ],
    "instructions": [
      "In the parent sandbox with stubs and a dummy API_FOOTBALL_KEY, import server.js. Shape the Supabase stub so that standings_cache.maybeSingle returns a row with updated_at = now (a warm database cache).",
      "Dispatch anonymous GET /standings?league=71&season=2024 twice. Expect it to be served from the database cache and then from the memory cache, with no fetch.",
      "Dispatch anonymous GET /standings?league=71&season=2024&ttl=0 twice with no Authorization header and record globalThis.__calls for each request.",
      "For comparison, dispatch an anonymous POST /admin/standings/refresh with {league:71, season:2024}.",
      "Output: agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt"
    ],
    "observed_result": "With a warm cache, the anonymous requests without ttl made no fetch: the first did one standings_cache select, the second made zero calls. Each of the two anonymous ttl=0 requests returned 200 with the upstream body. Despite the warm cache, each recorded one fetch GET https://v3.football.api-sports.io/standings?league=71&season=2024 and one standings_cache.upsert. The anonymous POST /admin/standings/refresh returned 401 with zero calls (agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt). Quota exhaustion was not tested."
  },
  "remediation": {
    "strategy": "Stop honouring ttl (or any other caller-controlled force flag) on the public route, matching /fixtures-rounds, and leave forced refresh to the admin-gated POST /admin/standings/refresh. Separate hardening: validating league and season as numbers also stops arbitrary values reaching the upstream URL and the cache key. Regression test: an anonymous GET /standings?...&ttl=0 with a warm cache must make no fetch and no upsert.",
    "code_changes": [
      {
        "file_name": "routes/standings.js",
        "fixed_code": "publicRouter.get('/', async (req, res) => {\n  const { league, season, team } = req.query; // ttl is intentionally ignored on the public route\n  if (!league || !season) {\n    return res.status(400).json({ error: 'league and season required' });\n  }\n  if (!/^\\d{1,6}$/.test(String(league)) || !/^\\d{4}$/.test(String(season))) {\n    return res.status(400).json({ error: 'league and season must be numbers' });\n  }\n\n  try {\n    const payload = await getCachedStandings(league, season); // never forceFresh from a public request\n    // ...rest of the handler unchanged...\n"
      }
    ]
  },
  "severity": {
    "likelihood": {
      "score": "high",
      "reason": "One unauthenticated GET with a simple query flag. No auth, no rate limit and no cache stands in the way in source."
    },
    "impact": {
      "score": "medium",
      "reason": "Each request spends one API-Football call on the server's key and rewrites a shared standings_cache row. Repeating the request can drain the paid quota that other features share. This is the operation the owner deliberately restricted to admins. The cache is overwritten with real upstream data, not data the attacker chooses, and quota exhaustion was not observed."
    },
    "overall_severity": "medium"
  },
  "confidence": {
    "score": "high",
    "reason": "The whole trace sits in two files with no intervening control. An independent sandbox dispatch with a warm cache showed a forced fetch and upsert on every anonymous ttl=0 request, while the admin twin returned 401."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Fstandings.js%23adminRouter%3B%20routes%2Ffixtures-rounds.js%23%2Fadmin%3B%20routes%2Ffixtures.js%23ensureAdmin%20routes::routes%2Ffixtures.js%23ensureAdmin::routes%2Fstandings.js%2Broutes%2Ffixtures-rounds.js%2Broutes%2Ffixtures.js::ATTACK-CLASSES.md%23Access%20control",
    "surface": "/admin/standings/*, /fixtures-rounds/admin/*, /fixtures/refresh-match|search-matches|add-match",
    "boundary": "missing admin middleware and no-op ensureAdmin",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "s04-admin-mounts",
        "reviewed_paths": [
          "server.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js"
        ],
        "invariant": "The admin cache routers and the ensureAdmin routes require admin authority. Revalidates run-1 server.js+routes/fixtures-rounds.js:admin-cache-routers:missing-auth and routes/fixtures.js:ensureAdmin:no-op.",
        "method": "source",
        "result": "server.js:155 mounts /admin/standings behind requireBasicAuth. routes/fixtures-rounds.js:147 mounts /admin behind requireBasicAuth. routes/fixtures.js:38 now sets ensureAdmin = requireBasicAuth, and it is applied at lines 449, 464 and 475. These routes are the only writers of matches, rounds_cache and standings_cache deletes in routes/ (grep). Both run-1 root causes are closed.",
        "artifact": null
      },
      {
        "agent_id": "s04-admin-mounts",
        "reviewed_paths": [
          "server.js",
          "routes/standings.js",
          "routes/fixtures-rounds.js",
          "routes/fixtures.js"
        ],
        "invariant": "Anonymous callers and non-admin users are refused on /admin/standings/*, /fixtures-rounds/admin/* (including mixed case) and /fixtures/refresh-match, search-matches and add-match.",
        "method": "local",
        "result": "Every anonymous request returned 401 with zero supabase, axios or fetch calls (check-1). A non-admin user token got 403 with no calls (check-2).",
        "artifact": "agents/s04-admin-mounts/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s04-admin-mounts",
        "reviewed_paths": [
          "routes/standings.js",
          "server.js"
        ],
        "invariant": "No weaker parallel path produces the same state change as the admin-gated POST /admin/standings/refresh, which forces an API-Football fetch and overwrites the shared standings_cache row.",
        "method": "local",
        "result": "This invariant fails. Public GET /standings?ttl=0 (routes/standings.js:137-138) calls the same getCachedStandings(league, season, true) as the admin refresh at line 189. It skips the memory and Supabase caches, makes a paid API-Football fetch and upserts standings_cache. In check-1, two consecutive anonymous ttl=0 requests each made a fresh fetch and an upsert, even though the cache was already warm. The sibling fixtures-rounds route dropped ttl=0 for exactly this reason (routes/fixtures-rounds.js:79).",
        "artifact": "agents/s04-admin-mounts/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-15-routes-standings-js-publicrouter-get-roo",
        "reviewed_paths": [
          "routes/fixtures-rounds.js",
          "routes/standings.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent verification of routes/standings.js:publicRouter-GET-root:ttl0-forced-refresh-bypasses-admin-refresh",
        "method": "source",
        "result": "confirmed: With a warm cache, the anonymous requests without ttl made no fetch: the first did one standings_cache select, the second made zero calls. Each of the two anonymous ttl=0 requests returned 200 with the upstream body. Despite the warm cache, each recorded one fetch GET https://v3.football.api-sports.io/standings?league=71&season=2024 and one standings_cache.upsert. The anonymous POST /admin/standings/refresh returned 401 with zero calls (agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt). Quota exhaustion was not tested.",
        "artifact": null
      },
      {
        "agent_id": "v3-15-routes-standings-js-publicrouter-get-roo",
        "reviewed_paths": [
          "routes/fixtures-rounds.js",
          "routes/standings.js",
          "server.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/standings.js:publicRouter-GET-root:ttl0-forced-refresh-bypasses-admin-refresh",
        "method": "local",
        "result": "confirmed: With a warm cache, the anonymous requests without ttl made no fetch: the first did one standings_cache select, the second made zero calls. Each of the two anonymous ttl=0 requests returned 200 with the upstream body. Despite the warm cache, each recorded one fetch GET https://v3.football.api-sports.io/standings?league=71&season=2024 and one standings_cache.upsert. The anonymous POST /admin/standings/refresh returned 401 with zero calls (agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt). Quota exhaustion was not tested.",
        "artifact": "agents/v3-15-routes-standings-js-publicrouter-get-roo/artifacts/out/check-1.txt"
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



# Your agent identity and execution boundary

- verifier_id: `v5-16-routes-standings-js-publicrouter-get-roo`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-16-routes-standings-js-publicrouter-get-roo/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-16-routes-standings-js-publicrouter-get-roo/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-16-routes-standings-js-publicrouter-get-roo <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-16-routes-standings-js-publicrouter-get-roo/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-16-routes-standings-js-publicrouter-get-roo/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/standings.js:publicRouter-GET-root:ttl0-forced-refresh-bypasses-admin-refresh"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
