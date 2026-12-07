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
  "fingerprint": "onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
  "title": "Campaign scheduler sends any stored campaign or journey row to its audience without re-checking content or author (unchanged at aeab46f)",
  "description": "workers/campaign-scheduler.js claims due notifications_campaigns rows through the RPC notif_claim_due_campaigns. The claim is limited to rows whose server_scope is this server's SERVER_LABEL or NULL. Each claimed row goes to executeCampaign, which sends the stored title, body, link_url, image_url and data to the row's audience through sendEachForMulticast, using the server's Firebase credentials. A legacy old-panel row with target_type 'all' and no audience column resolves to {mode:'all'}, which is every registered device. runJourneys does the same for every enabled notification_journeys row with a NULL or matching server_scope. runJourney builds the payload from the stored row without validateJourney. Content validation (validateContent: title at most 120 characters, https-only image, parseable link, safe data keys) runs only in buildCampaignRow and validateJourney. Only the /notifications/v2 router calls them, behind requireBasicAuth. The consumer checks no authorship (created_by) and no content. server.js:202 starts the scheduler regardless of DISABLE_WORKERS, so it also runs on the Coolify deployment unless NOTIFICATION_SCHEDULER_ENABLED=false. None of these files changed between e794c3a and aeab46f; only server.js changed, outside this path. I ran my own sandboxed check at aeab46f (agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt), with the scheduler at its production default (enabled). One schedulerTick claimed a row shaped like the old admin panel's browser insert: target_type 'all', target_data {}, an arbitrary created_by, no audience and no server_scope. Its 130-character title, http:// image and javascript: link are all rejected by validateContent. The tick resolved the audience as {mode:'all'}, sent the unchanged content to both dummy tokens in one sendEachForMulticast call (data.url = data.link = 'javascript:alert(1)'), and patched the row to status 'sent'. The hunter's check (agents/s10-workers-migration/artifacts/out/check-1.txt) shows the same for an audience-'all' scheduled row and for runJourney. The repository ships the admin panel's original migration (sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql:44-59). It lets any auth.role() = 'authenticated' session INSERT, UPDATE and DELETE notifications_campaigns. own-auth signs every app user's access token with SUPABASE_JWT_SECRET and role 'authenticated' (services/own-auth.js:327). If those policies and the matching table grants still exist, any signed-in app user could insert a due row through PostgREST. The server would then push the attacker's text and links (javascript:, intent:) to every device. docs/notifications.md:6 says only that the v2 migration, which is not in this repository, made the tables unreachable with the anon key. It does not say whether the authenticated write policies were dropped. That deployment fact decides whether this is exploitable.",
  "claimed_root_cause": "Push content and authorship are enforced at only one writer, the Basic-Auth admin route (buildCampaignRow/validateJourney). The privileged consumer (schedulerTick -> runDueCampaigns -> executeCampaign; runJourneys -> runJourney) treats every row in notifications_campaigns or notification_journeys as validated and written by an admin. Any principal that can write those tables directly through PostgREST gets unvalidated content delivered to the row's audience, up to every device, under the server's FCM identity.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "workers/campaign-scheduler.js",
      "line": 89,
      "scope": "runDueCampaigns",
      "description": "supabase.rpc('notif_claim_due_campaigns', {p_claimed_by, p_scope: SERVER_LABEL, p_limit: 3}) claims due rows whose server_scope is SERVER_LABEL or NULL (comment at lines 11-13). Content and author are whatever any table writer stored."
    },
    {
      "kind": "propagation",
      "file": "workers/campaign-scheduler.js",
      "line": 121,
      "scope": "runDueCampaigns",
      "description": "Each claimed row is passed unchanged to executeCampaign. The only check is lateness (lines 108-119); there is no content or created_by check."
    },
    {
      "kind": "propagation",
      "file": "services/campaigns.js",
      "line": 266,
      "scope": "executeCampaign",
      "description": "campaignAudience normalises the stored audience or maps legacy target_type 'all' to {mode:'all'}. campaignPushData (line 267) builds the data map from the stored title/body/link_url/image_url/data. validateContent is never called."
    },
    {
      "kind": "propagation",
      "file": "services/push.js",
      "line": 289,
      "scope": "deliverToAudience",
      "description": "Pages through every token of the audience via audiencePages (the notif_audience_page RPC or the user_fcm_tokens fallback) and sends each page."
    },
    {
      "kind": "sink",
      "file": "services/push.js",
      "line": 182,
      "scope": "sendMessageToTokens",
      "description": "admin.messaging().sendEachForMulticast sends the stored content to every device in the batch with the server's Firebase credentials."
    }
  ],
  "evidence": [
    {
      "file": "services/campaigns.js",
      "line": 104,
      "description": "validateContent runs only inside buildCampaignRow; validateJourney (line 382) is the journey equivalent. Only routes/notifications-v2.js calls them (lines 492, 508, 654, 662), and that router sits behind router.use(requireBasicAuth) at line 58."
    },
    {
      "file": "services/campaigns.js",
      "line": 245,
      "description": "executeCampaign trusts the stored row. Its only checks are the DEAD_MATCH and kickoff-passed checks for kickoff-relative campaigns (lines 250-263). It has no validateContent, created_by or server_scope check."
    },
    {
      "file": "services/campaigns.js",
      "line": 462,
      "description": "runJourney builds journeyPushData from the stored journey row without validateJourney and delivers it at line 478. runJourneys selects every enabled journey with a NULL or matching server_scope (workers/campaign-scheduler.js:128-132)."
    },
    {
      "file": "server.js",
      "line": 202,
      "description": "startCampaignScheduler() is called outside the DISABLE_WORKERS block (lines 192-198). The Coolify deployment (DISABLE_WORKERS=true) therefore runs it unless NOTIFICATION_SCHEDULER_ENABLED=false."
    },
    {
      "file": "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
      "line": 44,
      "description": "The bundled original policies let any auth.role() = 'authenticated' session INSERT (lines 44-47), UPDATE (50-53) and DELETE (56-59) notifications_campaigns. Whether they are still deployed is not visible in this repository."
    },
    {
      "file": "services/own-auth.js",
      "line": 327,
      "description": "signAccessToken gives every signed-in app user an HS256 token with aud and role 'authenticated'. It is signed with the project JWT secret 'so RLS and PostgREST treat it as theirs', so any surviving 'authenticated' write policy is usable by ordinary app users."
    },
    {
      "file": "docs/notifications.md",
      "line": 6,
      "description": "Strongest source-visible control, stated but not shown: 'The notification tables are no longer reachable with the public anon key' after the v2 migration, whose SQL is not in this repository. It does not say whether the 'authenticated' write policies were dropped."
    },
    {
      "file": "services/campaigns.js",
      "line": 51,
      "description": "Even on the validated path, isUrlLike accepts any parseable scheme (javascript:, intent:), so link_url is not limited to https or the app's deep-link scheme."
    }
  ],
  "blockers": [
    "The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration allows 'authenticated' INSERT/UPDATE/DELETE on notifications_campaigns. Whether onde-futebol-admin's 20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked in the owner's database or that repository.",
    "The body of notif_claim_due_campaigns is not in this repository: which statuses and scheduled_at condition it claims, and whether it claims rows with a NULL server_scope or a NULL audience. Only the comment at workers/campaign-scheduler.js:11-13 documents it."
  ],
  "validation_plan": {
    "local": "Done in the parent sandbox at aeab46f. agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt runs schedulerTick with the scheduler at its production default and a stubbed claim that returns one legacy old-panel row (target_type 'all', no audience or server_scope, arbitrary created_by, 130-character title, http image, javascript: link). The row went to both dummy tokens through sendEachForMulticast with the content unchanged and was patched 'sent'. agents/s10-workers-migration/artifacts/out/check-1.txt covers an audience-'all' row and runJourney. Regression after a fix: the same harnesses must show validateContent/validateJourney errors, the row marked failed and zero FCM calls.",
    "deployment": "Owner, read-only, in the Supabase SQL editor: (1) select tablename, policyname, roles, cmd, qual, with_check from pg_policies where tablename in ('notifications_campaigns','notification_journeys'); (2) select table_name, grantee, privilege_type from information_schema.role_table_grants where grantee in ('anon','authenticated') and table_name in ('notifications_campaigns','notification_journeys'); (3) select pg_get_functiondef('public.notif_claim_due_campaigns'::regproc). Confirmed if a policy plus a table grant lets anon or authenticated INSERT or UPDATE either table (for example 'Authenticated users can create campaigns' still exists) and the claim function picks up due 'scheduled' rows with a NULL server_scope. Disproved if only service_role can write both tables. Do not insert or update rows in production."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "workers%2Fnotification-engine.js%3B%20workers%2Fcampaign-scheduler.js%3B%20workers%2Flive-sync.js%3B%20workers%2Fsport-notifications.js%3B%20routes%2Fpage-content.js::services%2Fcampaigns.js%20validation%3B%20services%2Fpush.js%20audience%20resolution::workers%2Bpage-content::ATTACK-CLASSES.md%23Chained%20vulnerabilities%20and%20trust%20boundaries",
    "surface": "background workers and stored AI page content",
    "boundary": "third-party and stored data turned into pushes, campaigns and public content",
    "attack_class": "Chained vulnerabilities and trust boundaries",
    "checks": [
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "workers/campaign-scheduler.js",
          "services/campaigns.js",
          "services/push.js",
          "services/audience.js"
        ],
        "invariant": "A stored notifications_campaigns or notification_journeys row must pass validateContent (title <= 120, https image, link scheme, safe data keys) and come from an authorised writer before the scheduler sends it to its audience with the server's FCM identity.",
        "method": "local",
        "result": "Sandboxed harness at aeab46f. validateContent rejects the dummy content (200-char title, http image, data key 'bad key!'). schedulerTick still claimed the same row through notif_claim_due_campaigns (server_scope null, audience all), and executeCampaign sent it through sendEachForMulticast to both dummy tokens with a 200-char title, url 'javascript:void(0)' and the bad data key, then patched the row 'sent'. runJourney sent unvalidated journey content in the same way. A legacy old-panel-shaped row (target_type 'all', no audience, no server_scope, arbitrary created_by, 150-char title, intent:// link) resolved to {mode:'all'}, went to all dummy tokens, and was marked 'sent'.",
        "artifact": "agents/s10-workers-migration/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "services/campaigns.js",
          "workers/campaign-scheduler.js",
          "routes/notifications-v2.js",
          "server.js"
        ],
        "invariant": "Revalidation of the run-1 record: did commits e794c3a..aeab46f add consumer-side validation, an authorship check or a server-side restriction on who can write the campaign/journey tables?",
        "method": "source",
        "result": "git diff e794c3a aeab46f is empty for services/campaigns.js, services/push.js, services/audience.js, workers/*, routes/notifications-v2.js and routes/page-content.js. validateContent still runs only in buildCampaignRow (services/campaigns.js:104) and validateJourney (382), which only the requireBasicAuth admin router calls (routes/notifications-v2.js:58, 492, 508, 654, 662). executeCampaign (services/campaigns.js:245-313) and runJourney (456-498) still trust the stored row. server.js:199-202 still starts the scheduler regardless of DISABLE_WORKERS, so the Coolify deployment is in scope. The repository has no new SQL for these tables. Root cause unchanged.",
        "artifact": null
      },
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "services/own-auth.js",
          "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
          "docs/notifications.md"
        ],
        "invariant": "Which lower-trust principals hold a PostgREST role that the bundled table policies would let write notifications_campaigns.",
        "method": "source",
        "result": "signAccessToken (services/own-auth.js:327-331) signs every app user's access token with the project SUPABASE_JWT_SECRET, with aud/role 'authenticated' ('so RLS and PostgREST treat it as theirs'). The bundled admin migration (create_notifications_campaigns.sql:43-53) allows INSERT and UPDATE for auth.role() = 'authenticated'. docs/notifications.md:6 says anon reach was removed by a migration that is not in this repository. Whether the authenticated write policies still exist is a deployment fact.",
        "artifact": null
      },
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "routes/page-content.js"
        ],
        "invariant": "Model context for stored public page content must not be writable by a lower-trust principal, and generation must be gated.",
        "method": "source",
        "result": "POST /generate-page-content, /pre-generate-daily and /trigger-build require requireApiSecret (routes/page-content.js:450, 479, 535). Prompt context comes only from matches, channels_index, teams_map_full and leagues (lines 89-180). None of these is a wiki-migrated table, and no in-repo route lets an anonymous or app-user principal write them. The public GET routes (338-444) return stored JSON and render no HTML in this repository. No cross-principal boundary failure.",
        "artifact": null
      },
      {
        "agent_id": "s10-workers-migration",
        "reviewed_paths": [
          "workers/notification-engine.js",
          "workers/live-sync.js",
          "workers/sport-notifications.js",
          "services/sport-alerts.js"
        ],
        "invariant": "Live and sport push text and audience must derive from provider/pipeline data and owner-bound subscriptions, not from attacker-writable or migrated tables.",
        "method": "source",
        "result": "Unchanged since run 1. Workers read matches, automation_rules, channels_index, teams_map_full, standings, match_lineups, nba/nfl/volleybr tables, user_* subscription tables and user_fcm_tokens. None of the wiki-migrated tables (match_details, broadcasts, transfers, team_statistics, teams_leagues_season, seasons, match_youtube_videos) is read by these workers. youtube-worker is not started (server.js:194). sport-alerts keeps claim-before-send dedupe and opt-out filtering. No new boundary failure.",
        "artifact": null
      },
      {
        "agent_id": "v3-05-onde-server-services-campaigns-js-execut",
        "reviewed_paths": [
          "docs/notifications.md",
          "server.js",
          "services/campaigns.js",
          "services/own-auth.js",
          "services/push.js",
          "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
          "workers/campaign-scheduler.js"
        ],
        "invariant": "Phase 3 independent verification of onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
        "method": "source",
        "result": "needs_validation: The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration allows 'authenticated' INSERT/UPDATE/DELETE on notifications_campaigns. Whether onde-futebol-admin's 20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked in the owner's database or that repository.; The body of notif_claim_due_campaigns is not in this repository: which statuses and scheduled_at condition it claims, and whether it claims rows with a NULL server_scope or a NULL audience. Only the comment at workers/campaign-scheduler.js:11-13 documents it.",
        "artifact": null
      },
      {
        "agent_id": "v3-05-onde-server-services-campaigns-js-execut",
        "reviewed_paths": [
          "docs/notifications.md",
          "server.js",
          "services/campaigns.js",
          "services/own-auth.js",
          "services/push.js",
          "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
          "workers/campaign-scheduler.js"
        ],
        "invariant": "Phase 3 independent local reproduction for onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
        "method": "local",
        "result": "needs_validation: The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration allows 'authenticated' INSERT/UPDATE/DELETE on notifications_campaigns. Whether onde-futebol-admin's 20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked in the owner's database or that repository.; The body of notif_claim_due_campaigns is not in this repository: which statuses and scheduled_at condition it claims, and whether it claims rows with a NULL server_scope or a NULL audience. Only the comment at workers/campaign-scheduler.js:11-13 documents it.",
        "artifact": "agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt"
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

### AI-AND-LLM.md

## Validation rules (apply before reporting ANY finding here)

1. Name the crossed boundary and observable result: attacker, affected principal or shared resource, execution identity, target, and unauthorized or unrequested action or disclosure.
2. For confused-deputy authority claims, prove the tool lacks requester-and-resource authorization and that the attacker cannot perform the same action normally. For action-binding claims, instead prove attacker-controlled content caused an action under the affected principal's authority that the principal did not intentionally request or approve. Valid generic authorization does not establish that intent.
3. For memory or retrieval claims, cite both the attacker-controlled write and the later cross-principal read or privileged decision. A shared record without a reachable consumer is not enough.
4. For action binding, establish the intentional request or normalized approved object, if any, and compare it with the object the handler uses. Confirm a locally observable unrequested action, mutation, duplicate, or authority change without extending the test into harmful execution. For schema disagreement, compare the normalized validated object with the handler's object.
5. For MCP identity claims, verify the authenticated connection, request correlation, tool namespace, and effective credential. Mark `needs_validation` if external server identity or deployment routing is required.
6. Return `confirmed` findings only with a complete source trace and meaningful result. Return `needs_validation` for a specific unresolved boundary fact and state the bounded local or owner-observed check needed to resolve it.

# Your agent identity and execution boundary

- verifier_id: `v5-06-onde-server-services-campaigns-js-execut`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-06-onde-server-services-campaigns-js-execut/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-06-onde-server-services-campaigns-js-execut/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-06-onde-server-services-campaigns-js-execut <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-06-onde-server-services-campaigns-js-execut/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-06-onde-server-services-campaigns-js-execut/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
