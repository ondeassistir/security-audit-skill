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

# Final record under review (verdict: needs_validation)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants",
  "title": "Wiki-to-main table copy drops privileges and relies on Wiki's per-table RLS, which may leave migrated public tables writable with the main anon key (unchanged at aeab46f)",
  "description": "03_copy_tables.sh --apply copies every table that 02_compare.sql marked MIGRATE and that is absent from main into main's public schema. For each batch it runs pg_dump -Fc --no-owner --no-privileges --section=<s> (line 66), then pg_restore --no-owner --no-privileges --single-transaction --exit-on-error into MAIN_DB_URL (line 67). Wiki's GRANT/REVOKE ACL entries are never restored. Each table is created by the connecting role and gets main's pg_default_acl for that role in schema public. The loop at line 55 runs pre-data for every batch first, then data, then post-data, and each batch commits on its own. ENABLE ROW LEVEL SECURITY and CREATE POLICY are post-data objects, so they reach main last and only for tables that had them in Wiki. No file in sql/wiki-migration issues REVOKE, GRANT, ALTER DEFAULT PRIVILEGES or ENABLE ROW LEVEL SECURITY; the only grep hit is a comment in 00_setup_link.sql:47. 04_verify.sql:47-55 decides PASS/FAIL on error, existence, partition-parent status, content identity and missing rows only. It never checks relrowsecurity, policies or ACLs. 05_cleanup.sql states that it does not touch any migrated table. The README (line 72) says the copy brings over 'schema, indexes, RLS, sequences, data' and does not mention that privileges are reset. Nothing else under sql/ later enables RLS or revokes privileges on match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos or the fixtures_league_* tables. The repo does do this for service-role-only tables elsewhere (sql/own-auth/01_own_auth.sql:35-36). Under Supabase's usual default privileges, any migrated table that had RLS off in Wiki becomes writable through main's PostgREST. That reaches anyone holding the public anon key or an own-auth role=authenticated token (services/own-auth.js:329-331). The service-role server serves those rows as trusted public data, for example anonymous GET /match-details (server.js:122-131, match_details.details and broadcasts.channels spread into the response), /transfers (routes/transfers.js:27) and getCachedVideos (services/youtube.js:520). This conflicts with the stated policy that writes are by service_role only (sql/fixtures-single-table/README.md:20). The end state depends on deployment facts that are not in the repository.",
  "claimed_root_cause": "The migration resets each copied table's privileges to main's default ACL (pg_dump/pg_restore --no-privileges at 03_copy_tables.sh:66-67). For RLS and policies it depends entirely on each Wiki table's own state, which arrives only in the final post-data pass. It never sets an explicit access state (ENABLE ROW LEVEL SECURITY plus REVOKE of writes from anon/authenticated) on the migrated public tables, and its verify and cleanup steps never check or repair RLS or grants. Wiki tables were only ever reached with the Wiki service key, so tables with RLS off there are plausible, and in main they would become anon-writable.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 55,
      "scope": "three-pass loop (--apply)",
      "description": "Runs pre-data for all MIGRATE batches, then data, then post-data, each batch committing separately. RLS enablement and policies come last and only where Wiki had them."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 66,
      "scope": "pg_dump per section/batch",
      "description": "--no-owner --no-privileges leaves Wiki's GRANT/REVOKE entries out of the archive."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "scope": "pg_restore into MAIN_DB_URL",
      "description": "--no-owner --no-privileges --single-transaction: tables are created by the restoring role in main public and take main's pg_default_acl, which on Supabase usually grants ALL to anon and authenticated. Nothing revokes it."
    },
    {
      "kind": "propagation",
      "file": "sql/wiki-migration/04_verify.sql",
      "line": 47,
      "scope": "verify_report result update (lines 47-55)",
      "description": "PASS/FAIL depends only on error, existence, partition parent, content identity and missing rows. relrowsecurity, policies and ACLs are never checked, so an anon-writable end state passes verification."
    },
    {
      "kind": "sink",
      "file": "server.js",
      "line": 122,
      "scope": "GET /match-details (anonymous)",
      "description": "The service-role client reads match_details.details (line 122) and broadcasts.channels (line 123) and returns them as stored to anonymous callers. If those tables are anon-writable, rows tampered with through PostgREST become public site and app content."
    }
  ],
  "evidence": [
    {
      "file": "sql/wiki-migration/03_copy_tables.sh",
      "line": 67,
      "description": "pg_restore --no-owner --no-privileges --single-transaction --exit-on-error -d \"$MAIN_DB_URL\". The matching pg_dump on line 66 also uses --no-privileges. No REVOKE, GRANT or ENABLE ROW LEVEL SECURITY appears anywhere in sql/wiki-migration."
    },
    {
      "file": "sql/wiki-migration/README.md",
      "line": 72,
      "description": "Says the copy brings over 'schema, indexes, RLS, sequences, data'. Privileges are not preserved, and RLS comes over only where Wiki had it."
    },
    {
      "file": "sql/wiki-migration/05_cleanup.sql",
      "line": 2,
      "description": "Cleanup 'Does not touch any migrated table'. It drops only wiki_fdw, wiki_srv and wiki_mig."
    },
    {
      "file": "sql/fixtures-single-table/README.md",
      "line": 20,
      "description": "Stated intended policy for data tables: RLS on, anon/authenticated may read, writes are service_role only."
    },
    {
      "file": "sql/own-auth/01_own_auth.sql",
      "line": 35,
      "description": "Calibration: elsewhere the repo explicitly pairs ENABLE ROW LEVEL SECURITY with 'revoke all ... from anon, authenticated' (line 36). The migration does neither."
    },
    {
      "file": "db.js",
      "line": 2,
      "description": "States that the Onde Wiki project was retired and its tables now live in main, which indicates the migration path was applied."
    },
    {
      "file": "services/own-auth.js",
      "line": 331,
      "description": "Every signed-in app user receives an access token with role 'authenticated', signed with the project JWT secret, which PostgREST accepts. This is in addition to the anon key shipped in the apps."
    },
    {
      "file": "routes/transfers.js",
      "line": 27,
      "description": "Anonymous /transfers reads transfers through the service-role client and serves the rows as stored."
    },
    {
      "file": "services/youtube.js",
      "line": 520,
      "description": "getCachedVideos reads match_youtube_videos through the service-role client and serves the cached videos as stored."
    }
  ],
  "blockers": [
    "Main project's pg_default_acl for the restoring role in schema public is a deployment fact not visible in the repository. Supabase's usual default grants ALL on tables to anon, authenticated and service_role.",
    "The relrowsecurity flag and policies of each Wiki table at dump time are not visible in source. If every copied table had RLS enabled with no permissive anon/authenticated write policy, the end state is safe.",
    "Which of match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the fixtures_league_* tables were actually MIGRATE (vs MERGE/SKIP) is decided at run time by wiki_mig.compare_report and to_regclass, and is not visible in source.",
    "Any later RLS or grant fixes applied through the Supabase dashboard or migrations outside this repository cannot be seen here.",
    "The approved sandbox (tools/sandbox.sh) runs only Node harnesses, so no approved isolated Postgres instance exists. A local pg_dump/pg_restore run would in any case confirm only generic default-ACL behaviour, not the decisive deployment state."
  ],
  "validation_plan": {
    "local": "In a disposable, network-isolated Postgres 16 cluster, create roles anon and authenticated. In the target database run 'alter default privileges for role <restoring role> in schema public grant all on tables to anon, authenticated'. In the source database create t_off (RLS disabled) and t_on (RLS enabled with a select-only policy for anon). Run the exact commands from 03_copy_tables.sh:66-67 for each section in order (pre-data, data, post-data). After each pass, record has_table_privilege('anon', t, 'INSERT') and pg_class.relrowsecurity. Expected: t_off ends with RLS off and anon INSERT true, and t_on gets RLS only after post-data.",
    "deployment": "Owner, read-only, on the main project: select c.relname, c.relrowsecurity, has_table_privilege('anon', c.oid, 'INSERT') ins, has_table_privilege('anon', c.oid, 'UPDATE') upd, has_table_privilege('anon', c.oid, 'DELETE') del, has_table_privilege('authenticated', c.oid, 'INSERT') auth_ins from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind in ('r','p') and (c.relname in ('match_details','broadcasts','transfers','team_statistics','teams_leagues_season','seasons','match_youtube_videos') or c.relname like 'fixtures\\_league\\_%') order by 2, 1. Then run select * from pg_policies where schemaname='public' and tablename in that set, and select pg_get_userbyid(defaclrole), defaclacl from pg_default_acl where defaclnamespace='public'::regnamespace. If wiki_mig.compare_report still exists, list its MIGRATE rows. Also check the Supabase Security Advisor lint 'RLS disabled in public'. Confirmed by any migrated table with relrowsecurity = false and an anon/authenticated write privilege, or with a permissive anon/authenticated write policy. No write test is needed."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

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
      },
      {
        "agent_id": "v3-19-sql-wiki-migration-03-copy-tables-sh-pg",
        "reviewed_paths": [
          "db.js",
          "routes/transfers.js",
          "server.js",
          "services/own-auth.js",
          "services/youtube.js",
          "sql/fixtures-single-table/README.md",
          "sql/own-auth/01_own_auth.sql",
          "sql/wiki-migration/03_copy_tables.sh",
          "sql/wiki-migration/04_verify.sql",
          "sql/wiki-migration/05_cleanup.sql",
          "sql/wiki-migration/README.md"
        ],
        "invariant": "Phase 3 independent verification of sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants",
        "method": "source",
        "result": "needs_validation: Main project's pg_default_acl for the restoring role in schema public is a deployment fact not visible in the repository. Supabase's usual default grants ALL on tables to anon, authenticated and service_role.; The relrowsecurity flag and policies of each Wiki table at dump time are not visible in source. If every copied table had RLS enabled with no permissive anon/authenticated write policy, the end state is safe.; Which of match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos and the fixtures_league_* tables were actually MIGRATE (vs MERGE/SKIP) is decided at run time by wiki_mig.compare_report and to_regclass, and is not visible in source.; Any later RLS or grant fixes applied through the Supabase dashboard or migrations outside this repository cannot be seen here.; The approved sandbox (tools/sandbox.sh) runs only Node harnesses, so no approved isolated Postgres instance exists. A local pg_dump/pg_restore run would in any case confirm only generic default-ACL behaviour, not the decisive deployment state.",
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

# Your agent identity and execution boundary

- verifier_id: `v5-20-sql-wiki-migration-03-copy-tables-sh-pg`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-20-sql-wiki-migration-03-copy-tables-sh-pg/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-20-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-20-sql-wiki-migration-03-copy-tables-sh-pg <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-20-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-20-sql-wiki-migration-03-copy-tables-sh-pg/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"sql/wiki-migration/03_copy_tables.sh:pg_restore:no-privileges-migrated-tables-inherit-main-anon-default-grants"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
