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
  "fingerprint": "sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants",
  "title": "Wiki-to-main table copy drops privileges and relies on Wiki's per-table RLS, which may leave migrated public tables writable with the main anon key (unchanged at aeab46f)",
  "description": "03_copy_tables.sh copies every MIGRATE table into the main project's public schema with pg_dump/pg_restore --no-owner --no-privileges (lines 66-67). Wiki's GRANT/REVOKE entries are therefore dropped, and each table gets main's pg_default_acl for the restoring role. Passes run pre-data, then data, then post-data across all batches (line 55), and each batch commits on its own. RLS and policies reach main only for tables that had them in Wiki, and only at the end. The migration never enables RLS or revokes anon/authenticated privileges. 04_verify.sql checks only content and existence, and 05_cleanup.sql leaves migrated tables untouched. Under Supabase's usual default privileges, any migrated table that had RLS off in Wiki is writable through main's PostgREST by anyone holding the public anon key or an own-auth role=authenticated token. The service-role server serves those rows as trusted public data: GET /match-details (match_details, broadcasts), /transfers, /teams (team_statistics, teams_leagues_season), seasons in /fixtures and /leagues, and match_youtube_videos in services/youtube.js. That conflicts with the repo's stated policy of writes by service_role only. The source of sql/wiki-migration is unchanged since run 1. The end state depends on deployment facts that are not in the repository.",
  "claimed_root_cause": "The migration resets privileges to main's defaults (--no-privileges) and carries RLS only where Wiki had it, without setting an explicit access state (ENABLE RLS plus REVOKE from anon/authenticated) or verifying one. Wiki tables were only ever reached with the Wiki service key, so RLS-off tables are plausible there and become anon-writable in main.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 55,
      "scope": "three-pass loop (--apply)",
      "description": "pre-data for all MIGRATE tables, then data, then post-data. Policies and RLS enablement come last and only where Wiki had them."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 66,
      "scope": "pg_dump",
      "description": "--no-owner --no-privileges leaves Wiki ACL entries out of the archive."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "scope": "pg_restore into MAIN_DB_URL",
      "description": "Tables are created by the restoring role in main public and take main's default ACL (on Supabase usually ALL to anon and authenticated)."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/04_verify.sql",
      "line": 47,
      "scope": "verify_report result",
      "description": "PASS/FAIL is based on existence and content only. relrowsecurity, policies and ACLs are never checked."
    },
    {
      "kind": "sink",
      "file": "server.js",
      "line": 122,
      "scope": "GET /match-details",
      "description": "The anonymous endpoint returns match_details.details and broadcasts.channels (line 123) as stored, through the service-role client, so tampered rows become public site/app content."
    }
  ],
  "evidence": [
    {
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "description": "pg_restore --no-owner --no-privileges --single-transaction --exit-on-error. No REVOKE, GRANT or ENABLE ROW LEVEL SECURITY anywhere in sql/wiki-migration."
    },
    {
      "file": "sql/wiki-migration/README.md",
      "line": 72,
      "description": "Claims the copy brings over 'schema, indexes, RLS, sequences, data'. Privileges are not preserved, and RLS comes over only where Wiki had it."
    },
    {
      "file": "sql/wiki-migration/05_cleanup.sql",
      "line": 2,
      "description": "Cleanup 'Does not touch any migrated table'. It drops only the FDW link and helper schemas."
    },
    {
      "file": "sql/fixtures-single-table/README.md",
      "line": 20,
      "description": "Stated intended policy for data tables: RLS on, anon/authenticated may read, writes are service_role only."
    },
    {
      "file": "db.js",
      "line": 2,
      "description": "States the Wiki tables now live in the main project, so the migration path was applied."
    },
    {
      "file": "services/own-auth.js",
      "line": 327,
      "description": "Every signed-in app user receives a role=authenticated token signed with the project JWT secret, in addition to the anon key shipped in the apps."
    }
  ],
  "blockers": [
    "Main project's pg_default_acl for the restoring role in schema public is a deployment fact. Supabase's usual default grants ALL on tables to anon, authenticated and service_role.",
    "The relrowsecurity flag and policies of each Wiki table at dump time, and which of match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the fixtures_league_* tables were actually MIGRATE (vs MERGE/SKIP), are decided at run time and are not visible in source.",
    "Any later dashboard fixes to RLS or grants on the migrated tables are not visible in the repository."
  ],
  "validation_plan": {
    "deployment": "Owner, read-only, on the main project: select c.relname, c.relrowsecurity, has_table_privilege('anon', c.oid, 'INSERT') ins, has_table_privilege('anon', c.oid, 'UPDATE') upd, has_table_privilege('anon', c.oid, 'DELETE') del, has_table_privilege('authenticated', c.oid, 'INSERT') auth_ins from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind in ('r','p') and (c.relname in ('match_details','broadcasts','transfers','team_statistics','teams_leagues_season','seasons','match_youtube_videos') or c.relname like 'fixtures\\_league\\_%'); then select * from pg_policies where schemaname='public' and tablename in that set; and select pg_get_userbyid(defaclrole), defaclacl from pg_default_acl where defaclnamespace='public'::regnamespace. Also check the Supabase Security Advisor 'RLS disabled in public' lint. Confirmed by any migrated table with relrowsecurity = false and an anon/authenticated write privilege, or with a permissive anon/authenticated write policy. No write test is needed."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them.

```json
[
  {
    "coverage_id": "sql%2Fwiki-migration%2F03_copy_tables.sh%23pg_restore%20--no-owner%20--no-privileges::main%20project%20PostgREST%20anon%2Fauthenticated%20roles%20versus%20migrated%20public%20tables::sql%2Fwiki-migration::DATA-ISOLATION-AND-LIFECYCLE.md%23Migration%20default%20and%20ownership%20confusion",
    "surface": "Tables that sql/wiki-migration/03_copy_tables.sh copies from the Onde Wiki project into the main Supabase public schema. Anonymous server endpoints read these tables: match_details and broadcasts (GET /match-details), transfers (/transfers), team_statistics and teams_leagues_season (/teams), seasons (/fixtures, /leagues/seasons), match_youtube_videos (services/youtube.js), and the fixtures_league_* partitions.",
    "boundary": "Main project's PostgREST anon/authenticated roles (the anon key ships in the apps; own-auth issues role=authenticated tokens) versus migrated public tables that the service-role server serves as trusted data. The boundary depends on the privilege and RLS state that the migration's pg_dump/pg_restore defaults leave behind.",
    "attack_class": "Migration default and ownership confusion",
    "checks": [
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "sql/wiki-migration/03_copy_tables.sh",
          "sql/wiki-migration/README.md",
          "sql/wiki-migration/04_verify.sql",
          "sql/wiki-migration/05_cleanup.sql"
        ],
        "invariant": "Copying Wiki tables into main public must leave anon/authenticated PostgREST roles unable to write them (RLS on with no permissive write policy, or privileges revoked), and the verification step must detect a different end state.",
        "method": "source",
        "result": "Unchanged since run 1 (empty git diff for sql/wiki-migration). pg_dump and pg_restore both use --no-owner --no-privileges (03_copy_tables.sh:66-67), so restored tables take main's default ACL for the restoring role. The passes run pre-data, then data, then post-data across all batches (line 55), so RLS and policies arrive last and only where Wiki had them. Nothing in the migration issues REVOKE, GRANT or ENABLE ROW LEVEL SECURITY. 04_verify.sql:47-55 checks only existence and content. 05_cleanup.sql:2-18 drops only the FDW and helper schemas. README.md:72 claims RLS is copied but does not mention that privileges are reset.",
        "artifact": null
      },
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "db.js",
          "server.js",
          "routes/transfers.js",
          "routes/teams.js",
          "services/youtube.js",
          "sql/fixtures-single-table/README.md",
          "services/own-auth.js"
        ],
        "invariant": "Does any server layer re-check migrated rows before serving them publicly, and who holds main-project anon/authenticated credentials?",
        "method": "source",
        "result": "db.js:2 says the Wiki tables now live in main and uses only the service-role client. Anonymous GET /match-details (server.js:122-131) spreads match_details.details and broadcasts.channels into the response. /transfers (routes/transfers.js:27), /teams (routes/teams.js:45, 225, 251) and services/youtube.js:498/520 serve rows as stored. The stated policy is writes by service_role only (sql/fixtures-single-table/README.md:20). The anon key ships in the apps, and own-auth issues role=authenticated tokens signed with the project secret (services/own-auth.js:327-331). No server-side integrity layer exists. The end state depends on main's default ACL and Wiki's per-table RLS flags, which are deployment facts.",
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

### DATA-ISOLATION-AND-LIFECYCLE.md

## Validation rules (apply before reporting ANY finding here)

1. Name attacker or lower-trust principal, protected data/state, affected owner/tenant, alternate copy or operation, and unauthorized disclosure or mutation.
2. Cite both intended source-of-truth policy and the path that omits or disagrees with it. Confirm another layer does not enforce the same tenant/lifecycle condition.
3. Use local dummy tenants and non-sensitive fixtures to prove cross-scope access or stale lifecycle behavior. Stop at the minimum observable record or operation.
4. If external cache, object storage, replicas, analytics, backup, or retention policy is required, classify `needs_validation` and state the owner-observed check.
5. Return `confirmed` only with complete lineage and concrete boundary impact. Return `needs_validation` with the exact unresolved storage, ACL, invalidation, retention, or restore fact.

# Prior records with the same fingerprint (run 1 at e794c3a; source has since changed, so this is input, not proof)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants",
  "title": "Wiki-to-main table copy drops privileges and relies on Wiki's per-table RLS, which may leave migrated public tables writable with the main anon key",
  "description": "03_copy_tables.sh copies every table that 02_compare.sql marked MIGRATE (absent from main) into the main project's public schema. Each batch uses pg_dump -Fc --no-owner --no-privileges --section=<s> followed by pg_restore --no-owner --no-privileges --single-transaction (lines 66-67). Wiki's GRANT/REVOKE entries are therefore never restored. Each table is created by the connecting role and gets main's pg_default_acl for that role in schema public. The script runs all pre-data batches, then all data batches, then all post-data batches (line 55), and each batch commits on its own. ENABLE ROW LEVEL SECURITY and CREATE POLICY are post-data objects, so RLS reaches main only for tables that had it in Wiki, and only after every table has been created and loaded. The script never enables RLS or revokes anon/authenticated privileges. 01_inventory.sql, 02_compare.sql and 04_verify.sql never compare relrowsecurity, policies or ACLs: 04_verify.sql:47-55 decides PASS/FAIL on content and existence only. 05_cleanup.sql removes only the wiki_fdw, wiki_srv and wiki_mig helpers. The README (line 72) says the copy carries 'schema, indexes, RLS, sequences, data'. That is true for policies, but privileges are reset to main's defaults. The source gives reason to think some Wiki tables had RLS off. All legacy Wiki access used the Wiki service key (sources/onde-futebol/db.js:13). Partitions were created with hand-run 'CREATE TABLE ... PARTITION OF fixtures' SQL containing no ENABLE ROW LEVEL SECURITY (sources/onde-futebol/fixtures_fetcher.js:151). Suppose main uses Supabase's usual default privileges (ALL on public tables to anon, authenticated and service_role). Then any copied table that had RLS off in Wiki is writable through main's PostgREST by anyone holding the public anon key or an own-auth role=authenticated token. Candidate tables are match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the 7,319 fixtures_league_* tables kept under fixtures_partitioned_old. Each is affected only if it was actually copied by this script rather than merged or skipped. The service-role server returns those rows as stored on anonymous endpoints: GET /match-details (server.js:118-131), /transfers, /teams/statistics fallback and getCachedVideos. Tampered rows would become public site and app content. That conflicts with the repo's stated policy: writes by service_role only (sql/fixtures-single-table/README.md:20), and no reach with the public anon key (docs/notifications.md:6). There is also a transient window between each table's pre-data commit and its post-data commit. In that window even tables that had RLS in Wiki are in main with default grants and no RLS. The end state depends on deployment facts that are not visible in the repository: main's default ACL, Wiki's per-table RLS flags at dump time, which tables were MIGRATE, and any later dashboard fixes.",
  "claimed_root_cause": "The migration resets each copied table's access control to main's default privileges (pg_dump/pg_restore --no-privileges at 03_copy_tables.sh:66-67). It depends entirely on each Wiki source table's own RLS flag and policies, which are applied only in the final post-data pass. It never enables RLS or revokes anon/authenticated privileges on the migrated public tables, and none of its inventory, verify or cleanup steps checks or repairs RLS or grants.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 66,
      "scope": "per-section, per-batch loop (--apply)",
      "description": "pg_dump of each batch of MIGRATE tables with --no-owner --no-privileges --section=<pre-data|data|post-data>, so Wiki's GRANT/REVOKE ACL entries are left out of the archive."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "scope": "pg_restore into MAIN_DB_URL",
      "description": "pg_restore --no-owner --no-privileges --single-transaction creates the tables in main public as the connecting role. Main's pg_default_acl for that role in public decides what anon and authenticated can do. Each batch commits on its own."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 55,
      "scope": "for section in pre-data data post-data",
      "description": "Every table is created (pre-data) and loaded (data) before any post-data batch carries ENABLE ROW LEVEL SECURITY or CREATE POLICY. A table with RLS off in Wiki never gets RLS in main, and the script contains no ALTER TABLE ... ENABLE ROW LEVEL SECURITY or REVOKE."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/04_verify.sql",
      "line": 47,
      "scope": "verify_report result update (lines 47-55)",
      "description": "PASS/FAIL is decided only on error, existence, partition-parent status, content identity and missing rows. relrowsecurity, policies and ACLs are never compared. 05_cleanup.sql drops only the wiki_fdw, wiki_srv and wiki_mig helpers and leaves migrated tables untouched."
    },
    {
      "kind": "sink",
      "file": "server.js",
      "line": 118,
      "scope": "GET /match-details (anonymous)",
      "description": "The service-role client reads match_details.details and broadcasts.channels and returns them verbatim to anonymous callers. If those tables are writable with the anon key, rows tampered with through PostgREST become public site and app content. The same pattern appears at routes/transfers.js:27, routes/teams.js:225 (team_statistics fallback) and services/youtube.js:520 (match_youtube_videos)."
    }
  ],
  "evidence": [
    {
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "description": "pg_restore --no-owner --no-privileges --single-transaction --exit-on-error into main. Line 66 is the matching pg_dump --no-owner --no-privileges. Neither the script nor any sibling migration file contains a REVOKE, GRANT or ENABLE ROW LEVEL SECURITY."
    },
    {
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 55,
      "description": "Passes run pre-data, then data, then post-data across all batches. Policies and RLS enablement (post-data) arrive last and only where Wiki had them."
    },
    {
      "file": "sql/wiki-migration/README.md",
      "line": 72,
      "description": "Says the copy brings over 'schema, indexes, RLS, sequences, data'. Privileges are not preserved, and RLS is carried only where Wiki had it."
    },
    {
      "file": "sql/wiki-migration/04_verify.sql",
      "line": 47,
      "description": "Verification is content and existence only. It has no RLS or ACL check."
    },
    {
      "file": "sql/wiki-migration/05_cleanup.sql",
      "line": 2,
      "description": "Cleanup states that it 'Does not touch any migrated table'. It drops only the FDW link and the helper schemas."
    },
    {
      "file": "sql/fixtures-single-table/README.md",
      "line": 20,
      "description": "Intended policy for main fixtures data: RLS on, anon and authenticated may read, writes are service_role only."
    },
    {
      "file": "sql/fixtures-single-table/README.md",
      "line": 47,
      "description": "fixtures_partitioned_old still holds the 7,319 migrated yearly tables until 04_drop_old_partitions.sql runs. Their RLS and ACL state comes from the Wiki copy."
    },
    {
      "file": "docs/notifications.md",
      "line": 6,
      "description": "Project intent that main tables are not reachable with the public anon key."
    },
    {
      "file": "sources/onde-futebol/db.js",
      "line": 13,
      "description": "Legacy Wiki access used only SUPABASE_WIKI_SERVICE_KEY, so Wiki tables never needed anon-scoped RLS to work."
    },
    {
      "file": "sources/onde-futebol/fixtures_fetcher.js",
      "line": 151,
      "description": "Wiki fixtures partitions were created by hand-run 'CREATE TABLE IF NOT EXISTS ... PARTITION OF fixtures' SQL with no ENABLE ROW LEVEL SECURITY. This makes RLS-off copied tables plausible but does not prove it."
    },
    {
      "file": "db.js",
      "line": 2,
      "description": "States that the Onde Wiki project was retired and its tables now live in main, which indicates the migration was applied."
    },
    {
      "file": "sql/own-auth/01_own_auth.sql",
      "line": 36,
      "description": "Calibration: elsewhere the repo explicitly pairs ENABLE ROW LEVEL SECURITY with 'revoke all ... from anon, authenticated' for service-role-only tables. The migration does neither."
    }
  ],
  "blockers": [
    "Main project's pg_default_acl for the restoring role in schema public is a deployment fact not visible in the repository. Supabase's usual setting grants ALL on tables to anon, authenticated and service_role.",
    "The relrowsecurity flag and policies of each Wiki table at dump time are not visible in source. If every copied table had RLS enabled with no permissive write policy for anon or authenticated, the end state is safe.",
    "Which of match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the fixtures_league_* tables were actually MIGRATE is decided by wiki_mig.compare_report and to_regclass at run time. Only those tables went through this path; MERGE and SKIP tables kept main's existing access state.",
    "Any later REVOKE or ENABLE ROW LEVEL SECURITY applied through the Supabase dashboard or an MCP migration outside this repository would close the exposure, and cannot be seen here.",
    "Postgres 16 server binaries exist on the host (/usr/lib/postgresql/16/bin), but the approved OS-enforced execution facility (tools/sandbox.sh) runs only Node harnesses. No approved sandboxed way exists to start a disposable Postgres and observe pg_dump section placement and default-ACL inheritance. Such a local check would only confirm generic pg_dump behaviour, not the decisive deployment state."
  ],
  "validation_plan": {
    "local": "In a disposable, network-isolated Postgres 16 cluster: create roles anon and authenticated. In the target database, run 'alter default privileges for role <restoring role> in schema public grant all on tables to anon, authenticated'. In the source database, create t_off (RLS disabled) and t_on (RLS enabled with a select-only policy for anon). Run the exact commands from 03_copy_tables.sh:66-67 for each section in order: pg_dump -Fc --no-owner --no-privileges --section=<pre-data|data|post-data> -t public.t_off -t public.t_on, then pg_restore --no-owner --no-privileges --single-transaction --exit-on-error. After each pass, record has_table_privilege('anon', t, 'INSERT') and pg_class.relrowsecurity. Expected: anon INSERT is true on both tables after pre-data, RLS is on t_on only after post-data, and t_off ends with RLS off and anon INSERT true. Then, as role anon with RLS on t_on, confirm that an INSERT into t_off succeeds and an INSERT into t_on fails.",
    "deployment": "Owner runs, read-only on the main project: select c.relname, c.relrowsecurity, has_table_privilege('anon', c.oid, 'INSERT') ins, has_table_privilege('anon', c.oid, 'UPDATE') upd, has_table_privilege('anon', c.oid, 'DELETE') del, has_table_privilege('authenticated', c.oid, 'INSERT') auth_ins from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind in ('r','p') and (c.relname in ('match_details','broadcasts','transfers','team_statistics','teams_leagues_season','seasons','match_youtube_videos') or c.relname like 'fixtures\\_league\\_%') order by 2, 1. Then run select * from pg_policies where schemaname = 'public' and tablename in (the same set), and select pg_get_userbyid(defaclrole), defaclacl from pg_default_acl where defaclnamespace = 'public'::regnamespace. If wiki_mig.compare_report still exists (05_cleanup.sql not yet run), list its MIGRATE rows. Also check the Supabase Security Advisor lint 'RLS disabled in public'. The finding is confirmed by any migrated table with relrowsecurity = false and an anon or authenticated write privilege, or with a permissive anon/authenticated write policy. No write test is needed."
  }
}
```

# Your agent identity and execution boundary

- verifier_id: `v3-19-sql-wiki-migration-03-copy-tables-sh-pg`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-19-sql-wiki-migration-03-copy-tables-sh-pg/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-19-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v3-19-sql-wiki-migration-03-copy-tables-sh-pg <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-19-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-19-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants` unless you establish a genuinely different root cause.
