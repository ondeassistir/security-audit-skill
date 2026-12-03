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
  "proposed_verdict": "needs_validation",
  "fingerprint": "sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants",
  "title": "Wiki-to-main table copy drops privileges and relies on Wiki RLS, which can leave served tables writable with the public anon key",
  "description": "03_copy_tables.sh copies every MIGRATE table into the main project's public schema with pg_dump/pg_restore --no-owner --no-privileges. Wiki's ACLs are dropped, so each restored table gets the main project's default privileges for the restoring role in public. Before any RLS clause is applied, all tables are created (pre-data) and filled (data), because ENABLE ROW LEVEL SECURITY and policies are post-data objects. Any table that had RLS off in Wiki stays off in main. Wiki was only ever accessed with its service key, and its partitions were created by hand-run SQL with no RLS. Main's anon key ships in the apps, and own-auth issues role=authenticated tokens. Under Supabase's usual default privileges (ALL on public tables to anon and authenticated), any internet user could then INSERT, UPDATE or DELETE match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the remaining fixtures_league_* partitions directly through PostgREST. The service-role server then serves those rows as trusted content on anonymous endpoints. That contradicts the repo's stated policy of writes by service_role only and no reach with the anon key. A transient version of the same exposure also existed for the whole data pass, even for tables whose RLS was enabled in Wiki. Nothing in the migration's verify or cleanup steps checks or repairs RLS or grants.",
  "claimed_root_cause": "The migration replaces Wiki's access state with main's default ACLs (--no-privileges) and depends on each source table's own RLS flag (applied only in the post-data pass). It never sets RLS or revokes anon/authenticated privileges on the migrated public tables, and 04_verify.sql checks only content.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 66,
      "scope": "pre-data/data/post-data batch loop",
      "description": "pg_dump of each MIGRATE table with --no-privileges, so Wiki GRANT/REVOKE entries are omitted from the archive."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "scope": "pg_restore into MAIN_DB_URL",
      "description": "pg_restore --no-owner --no-privileges creates the tables in main public as the connecting role. Main's pg_default_acl for that role in public decides the anon/authenticated privileges."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 55,
      "scope": "for section in pre-data data post-data",
      "description": "All tables are created and loaded before the post-data pass that carries ENABLE ROW LEVEL SECURITY and CREATE POLICY. A table with RLS off in Wiki never gets RLS."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/04_verify.sql",
      "line": 47,
      "scope": "verify_report result",
      "description": "Verification passes on content hash and existence only. relrowsecurity, policies and ACLs are never compared or fixed. 05_cleanup.sql also leaves them untouched."
    },
    {
      "kind": "sink",
      "file": "server.js",
      "line": 118,
      "scope": "GET /match-details",
      "description": "The service-role read of match_details.details and broadcasts.channels is returned verbatim to anonymous callers, so rows tampered with through PostgREST become public site and app content. The same applies to routes/transfers.js:27, routes/teams.js:225 and services/youtube.js:520."
    }
  ],
  "evidence": [
    {
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "description": "pg_restore --no-owner --no-privileges --single-transaction into main, with no follow-up REVOKE or ENABLE ROW LEVEL SECURITY anywhere in the script."
    },
    {
      "file": "sql/wiki-migration/README.md",
      "line": 72,
      "description": "States the copy brings over 'schema, indexes, RLS, sequences, data'. Privileges are not preserved, and RLS is carried only where Wiki had it."
    },
    {
      "file": "sql/fixtures-single-table/README.md",
      "line": 20,
      "description": "Intended policy for main fixtures data: 'RLS on, one policy: anon and authenticated may read; writes are service_role only'."
    },
    {
      "file": "docs/notifications.md",
      "line": 6,
      "description": "Project intent that main tables are not reachable with the public anon key."
    },
    {
      "file": "sources/onde-futebol/db.js",
      "line": 13,
      "description": "Legacy Wiki access used only SUPABASE_WIKI_SERVICE_KEY, so Wiki tables had no need for anon-scoped RLS."
    },
    {
      "file": "sources/onde-futebol/fixtures_fetcher.js",
      "line": 151,
      "description": "Wiki fixtures partitions were created by hand-run 'CREATE TABLE ... PARTITION OF fixtures' with no RLS statement."
    },
    {
      "file": "db.js",
      "line": 2,
      "description": "States the Wiki project was retired and its tables now live in main, so the migration has been applied."
    },
    {
      "file": "sql/fixtures-single-table/README.md",
      "line": 46,
      "description": "The migrated fixtures_league_* yearly tables still exist (fixtures_partitioned_old) until 04_drop_old_partitions.sql runs."
    }
  ],
  "blockers": [
    "Main project's pg_default_acl for the restoring role in schema public (Supabase's usual 'grant all on tables to anon, authenticated, service_role') is a deployment fact not visible in the repository.",
    "The relrowsecurity flag and policies of each Wiki MIGRATE table at dump time are not visible in source. If every copied table had RLS enabled with no permissive write policy for anon/authenticated, the end state is safe.",
    "Any post-migration REVOKE or ENABLE ROW LEVEL SECURITY applied through the dashboard or an MCP migration outside this repository would close the exposure and cannot be seen here.",
    "The parent sandbox runs only Node harnesses and has no Postgres server, so pg_dump section placement and default-ACL inheritance cannot be observed locally within the approved execution facility."
  ],
  "validation_plan": {
    "local": "In a disposable local Postgres 16 (no network) with roles anon and authenticated, run 'alter default privileges for role postgres in schema public grant all on tables to anon, authenticated' in the target DB. In the source DB create t_off (RLS disabled) and t_on (RLS enabled with a select-only policy). Run the same pg_dump -Fc --no-owner --no-privileges --section=<pre-data|data|post-data> -t and pg_restore --no-owner --no-privileges --single-transaction commands as 03_copy_tables.sh:66-67. After each pass, record has_table_privilege('anon', t, 'INSERT') and pg_class.relrowsecurity. Expect anon INSERT true on both after pre-data, RLS on t_on only after post-data, and t_off still RLS-off with anon INSERT true at the end.",
    "deployment": "The owner runs, read-only on the main project: select c.relname, c.relrowsecurity, has_table_privilege('anon', c.oid, 'INSERT') ins, has_table_privilege('anon', c.oid, 'UPDATE') upd, has_table_privilege('anon', c.oid, 'DELETE') del from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and (c.relname in ('match_details','broadcasts','transfers','team_statistics','teams_leagues_season','seasons','match_youtube_videos') or c.relname like 'fixtures\\_league\\_%') order by 2, 1; then select * from pg_policies where schemaname = 'public' and tablename in (the same list). Also check the Supabase Security Advisor 'RLS disabled in public' lint. Any row with relrowsecurity = false and an anon write privilege, or a permissive anon/authenticated write policy, confirms the finding."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them.

```json
[
  {
    "coverage_id": "sql%2Fwiki-migration%2F03_copy_tables.sh%23pg_restore%20--no-owner%20--no-privileges::main%20project%20PostgREST%20anon%2Fauthenticated%20roles%20versus%20migrated%20public%20tables::sql%2Fwiki-migration::DATA-ISOLATION-AND-LIFECYCLE.md%23Migration%20default%20and%20ownership%20confusion",
    "surface": "Tables that sql/wiki-migration/03_copy_tables.sh copies from the Onde Wiki project into the main Supabase public schema. Anonymous server endpoints read these tables: match_details and broadcasts (GET /match-details), transfers (/transfers), team_statistics and teams_leagues_season (/teams), seasons (/fixtures, /leagues/seasons), match_youtube_videos (services/youtube.js), and the fixtures_league_* partitions.",
    "boundary": "Main project's PostgREST anon/authenticated roles (the anon key ships in the apps; own-auth issues role=authenticated tokens) versus migrated public tables that the service-role server serves as trusted data. The boundary depends on the privilege and RLS state that the migration's pg_dump/pg_restore defaults leave behind.",
    "attack_class": "Migration default and ownership confusion",
    "checks": [
      {
        "agent_id": "h16-wiki-migration-defaults",
        "reviewed_paths": [
          "sql/wiki-migration/03_copy_tables.sh",
          "sql/wiki-migration/README.md"
        ],
        "invariant": "Copying Wiki tables into main public must keep (or deliberately set) an access state in which the main project's anon/authenticated PostgREST roles cannot write, and cannot read what they should not, in the migrated tables.",
        "method": "source",
        "result": "Every batch runs pg_dump and pg_restore with --no-owner --no-privileges (03_copy_tables.sh:66-67), so Wiki's GRANT/REVOKE entries are dropped. Tables are created by the restoring role in main public, so they get whatever default ACL main has for that role. The passes run pre-data for all tables, then data, then post-data (line 55), so ENABLE ROW LEVEL SECURITY and CREATE POLICY (post-data objects) only arrive after every table has been created and filled. Tables that had RLS off in Wiki stay that way. Nothing in the script sets RLS or REVOKEs anon/authenticated. The README (line 72) says the copy includes RLS, which covers policies only, not privileges.",
        "artifact": null
      },
      {
        "agent_id": "h16-wiki-migration-defaults",
        "reviewed_paths": [
          "sql/wiki-migration/00_setup_link.sql",
          "sql/wiki-migration/01_inventory.sql",
          "sql/wiki-migration/02_compare.sql",
          "sql/wiki-migration/03_merge.sql",
          "sql/wiki-migration/04_verify.sql",
          "sql/wiki-migration/05_cleanup.sql"
        ],
        "invariant": "The migration's inventory, verification and cleanup steps should detect or repair a privilege or RLS state that differs from what was intended.",
        "method": "source",
        "result": "01_inventory.sql and 02_compare.sql capture tables, columns, row counts and functions, but not relrowsecurity, policies or ACLs. 04_verify.sql:47-55 decides PASS/FAIL only on content hashes and whether a table exists. 05_cleanup.sql drops only wiki_fdw, wiki_srv and wiki_mig and never touches grants or RLS on migrated tables. The helpers (wiki_mig.merge_missing, the wiki_fdw foreign tables) are in non-public schemas that the default PostgREST exposure does not include, and cleanup removes them, so they are not a separate exposure.",
        "artifact": null
      },
      {
        "agent_id": "h16-wiki-migration-defaults",
        "reviewed_paths": [
          "sql/fixtures-single-table/README.md",
          "sql/fixtures-single-table/03_swap.sql",
          "sql/fixtures-single-table/04_drop_old_partitions.sql",
          "docs/notifications.md"
        ],
        "invariant": "Intended source-of-truth access policy for main-project data tables.",
        "method": "source",
        "result": "The repo states the intended policy as writes by service_role only and no reach with the public anon key: sql/fixtures-single-table/README.md:20 for the replacement fixtures table, and docs/notifications.md:6 for the notification tables. The 7,319 migrated fixtures_league_* yearly tables still exist under fixtures_partitioned_old (README.md:46-50, 04_drop_old_partitions.sql not yet run). Their per-partition RLS state comes from the Wiki copy, not from the policy on the new table.",
        "artifact": null
      },
      {
        "agent_id": "h16-wiki-migration-defaults",
        "reviewed_paths": [
          "sources/onde-futebol/db.js",
          "sources/onde-futebol/fixtures_fetcher.js"
        ],
        "invariant": "Did Wiki tables carry their own RLS/ACL protection that pg_dump would carry over?",
        "method": "source",
        "result": "All legacy Wiki access went through SUPABASE_WIKI_SERVICE_KEY (sources/onde-futebol/db.js:11-13, transfers_router.js:9-10), so Wiki tables never needed anon-scoped RLS. Partitions were created by hand-run 'CREATE TABLE ... PARTITION OF fixtures' SQL with no ENABLE ROW LEVEL SECURITY (sources/onde-futebol/fixtures_fetcher.js:150-158). This makes RLS-off Wiki tables plausible, but the actual Wiki catalog state is not visible in source.",
        "artifact": null
      },
      {
        "agent_id": "h16-wiki-migration-defaults",
        "reviewed_paths": [
          "db.js",
          "server.js",
          "routes/transfers.js",
          "routes/teams.js",
          "services/youtube.js"
        ],
        "invariant": "The server treats migrated rows as trusted data. Does any server layer re-check integrity or provenance before serving them?",
        "method": "source",
        "result": "db.js:2 says the Wiki tables now live in main (so the migration was applied) and uses only the service-role client. Anonymous GET /match-details (server.js:118-131) returns match_details.details spread into the response and broadcasts.channels verbatim. /transfers (routes/transfers.js:27), /teams/statistics (routes/teams.js:225) and services/youtube.js:520 (getCachedVideos) also serve rows as stored. No server-side validation would catch rows written directly through PostgREST.",
        "artifact": null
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

### DATA-ISOLATION-AND-LIFECYCLE.md

## Validation rules (apply before reporting ANY finding here)

1. Name attacker or lower-trust principal, protected data/state, affected owner/tenant, alternate copy or operation, and unauthorized disclosure or mutation.
2. Cite both intended source-of-truth policy and the path that omits or disagrees with it. Confirm another layer does not enforce the same tenant/lifecycle condition.
3. Use local dummy tenants and non-sensitive fixtures to prove cross-scope access or stale lifecycle behavior. Stop at the minimum observable record or operation.
4. If external cache, object storage, replicas, analytics, backup, or retention policy is required, classify `needs_validation` and state the owner-observed check.
5. Return `confirmed` only with complete lineage and concrete boundary impact. Return `needs_validation` with the exact unresolved storage, ACL, invalidation, retention, or restore fact.

# Prior records with the same fingerprint

None (first run).

# Your agent identity and execution boundary

- verifier_id: `v3-29-sql-wiki-migration-03-copy-tables-sh-pg`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-29-sql-wiki-migration-03-copy-tables-sh-pg/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v3-29-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v3-29-sql-wiki-migration-03-copy-tables-sh-pg <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-29-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-29-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The record must include "verdict" equal to the decision and keep the fingerprint `sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants` unless you establish a genuinely different root cause.
