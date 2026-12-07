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
  "fingerprint": "onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
  "title": "Campaign scheduler sends any stored campaign or journey row to its audience without re-checking content or author (unchanged at aeab46f)",
  "description": "workers/campaign-scheduler.js claims due notifications_campaigns rows through notif_claim_due_campaigns, scoped to this server's SERVER_LABEL or a NULL server_scope. It passes each row to executeCampaign, which sends the stored title, body, link, image and extra data with the server's Firebase credentials to the row's audience. A legacy row with target_type 'all' and no audience resolves to every registered device. runJourneys does the same for enabled notification_journeys rows. Content validation (validateContent) and authorship exist only on the Basic-Auth admin route (routes/notifications-v2.js -> buildCampaignRow/validateJourney). The scheduler starts regardless of DISABLE_WORKERS (server.js:199-202), so it also runs on the Coolify deployment. None of these files changed between e794c3a and aeab46f. A sandboxed check at aeab46f confirms that unvalidated scheduled, journey and legacy old-panel rows are all delivered and marked 'sent'. The repository ships the admin panel's original migration, which lets any auth.role()='authenticated' session INSERT and UPDATE notifications_campaigns. Every app user holds such a token: own-auth signs it with the project JWT secret, with role 'authenticated'. If that policy is still deployed, any signed-in app user could insert a due row and the server would push attacker-chosen text and links (javascript:, intent:) to every device. docs/notifications.md:6 claims the v2 migration (not in this repository) removed anon reach, but it does not say whether the authenticated write policies were dropped.",
  "claimed_root_cause": "Push content and authorship are enforced only at one writer, the Basic-Auth admin route. The privileged consumer (schedulerTick -> runDueCampaigns -> executeCampaign; runJourneys -> runJourney) treats every row in notifications_campaigns or notification_journeys as validated and written by an admin. Any principal that can write those tables directly through PostgREST gets unvalidated content delivered to the whole audience under the server's FCM identity.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "workers/campaign-scheduler.js",
      "line": 89,
      "scope": "runDueCampaigns",
      "description": "rpc notif_claim_due_campaigns claims due rows with server_scope SERVER_LABEL or NULL. Content and author are whatever the table holds."
    },
    {
      "kind": "propagation",
      "file": "workers/campaign-scheduler.js",
      "line": 121,
      "scope": "runDueCampaigns",
      "description": "Each claimed row is passed to executeCampaign unchanged. The only check is lateness."
    },
    {
      "kind": "propagation",
      "file": "services/campaigns.js",
      "line": 266,
      "scope": "executeCampaign",
      "description": "campaignAudience normalises the stored audience, or maps legacy target_type 'all' to {mode:'all'}. campaignPushData (line 267) builds data from the stored title/body/link_url/image_url/data. validateContent is never called."
    },
    {
      "kind": "propagation",
      "file": "services/push.js",
      "line": 289,
      "scope": "deliverToAudience",
      "description": "Pages through every token of the audience (notif_audience_page or the user_fcm_tokens fallback)."
    },
    {
      "kind": "sink",
      "file": "services/push.js",
      "line": 182,
      "scope": "sendMessageToTokens",
      "description": "admin.messaging().sendEachForMulticast sends the stored content to every device with the server's Firebase credentials."
    }
  ],
  "evidence": [
    {
      "file": "services/campaigns.js",
      "line": 104,
      "description": "validateContent runs only inside buildCampaignRow. Only the requireBasicAuth admin router calls it (routes/notifications-v2.js:58, 492, 508)."
    },
    {
      "file": "services/campaigns.js",
      "line": 245,
      "description": "executeCampaign trusts the stored row. Apart from the kickoff/dead-match checks, it has no validateContent, created_by or server_scope check."
    },
    {
      "file": "services/campaigns.js",
      "line": 461,
      "description": "runJourney builds journeyPushData from the stored journey row without validateJourney and delivers it at line 478. runJourneys selects every enabled journey row with NULL or matching server_scope (workers/campaign-scheduler.js:128-132)."
    },
    {
      "file": "server.js",
      "line": 202,
      "description": "startCampaignScheduler() runs regardless of DISABLE_WORKERS, so the Coolify deployment (DISABLE_WORKERS=true) still runs it unless NOTIFICATION_SCHEDULER_ENABLED=false."
    },
    {
      "file": "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
      "line": 43,
      "description": "The bundled original policies let any auth.role() = 'authenticated' session INSERT (lines 43-47) and UPDATE (49-53) notifications_campaigns."
    },
    {
      "file": "services/own-auth.js",
      "line": 327,
      "description": "signAccessToken issues every signed-in app user an HS256 token with aud/role 'authenticated' signed with SUPABASE_JWT_SECRET, which PostgREST accepts as the authenticated role."
    },
    {
      "file": "services/campaigns.js",
      "line": 51,
      "description": "Even on the validated path, isUrlLike accepts any parseable scheme (javascript:, intent:), so the link is never limited to https or the app scheme."
    }
  ],
  "blockers": [
    "The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration allows 'authenticated' INSERT/UPDATE. Whether onde-futebol-admin's 20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, is only observable in the owner's database.",
    "The body of notif_claim_due_campaigns (which statuses and scheduled_at condition it claims, and whether it claims NULL-scope or NULL-audience legacy rows) is not in this repository. Only the comment at workers/campaign-scheduler.js:11-13 documents it."
  ],
  "validation_plan": {
    "local": "Done in the parent sandbox at aeab46f: agents/s10-workers-migration/artifacts/out/check-1.txt runs schedulerTick, runJourney and executeCampaign on rows that validateContent rejects, including a legacy old-panel row, and records FCM sends to all dummy tokens and status 'sent'. Regression after a fix: the same harness must show validation errors, the row marked failed, and zero FCM calls.",
    "deployment": "Owner, read-only, in the Supabase SQL editor: (1) select tablename, policyname, roles, cmd, qual, with_check from pg_policies where tablename in ('notifications_campaigns','notification_journeys'); (2) select table_name, grantee, privilege_type from information_schema.role_table_grants where grantee in ('anon','authenticated') and table_name in ('notifications_campaigns','notification_journeys'); (3) select pg_get_functiondef('public.notif_claim_due_campaigns'::regproc). Confirmed if any policy plus grant lets anon or authenticated INSERT or UPDATE either table and the claim function picks up scheduled, due, NULL-scope rows. Disproved if only service_role can write both tables. Do not write rows in production."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them.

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

# Prior records with the same fingerprint (run 1 at e794c3a; source has since changed, so this is input, not proof)

```json
{
  "verdict": "needs_validation",
  "fingerprint": "onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
  "title": "Campaign scheduler pushes any stored campaign or journey row to its audience without re-checking the content or who wrote it",
  "description": "workers/campaign-scheduler.js claims due notifications_campaigns rows through notif_claim_due_campaigns, limited to rows whose server_scope is this server's SERVER_LABEL or NULL. It passes each claimed row to executeCampaign, which pushes the stored title, body, link, image and extra data with the server's Firebase credentials to the row's audience. A legacy row with target_type 'all' or audience {mode:'all'} goes to every registered device. Content validation (validateContent: title of at most 120 characters, https-only image, link must parse, safe data keys) and any authorship control exist only in the Basic-Auth admin route (routes/notifications-v2.js -> buildCampaignRow). The executor re-applies only audience normalization and the FCM payload build. runJourney does the same for notification_journeys rows, which runJourneys selects directly from the table. Two bounded local checks confirm this. In the hunter's check, schedulerTick claimed an invalid row and executeCampaign and runJourney sent it unchanged. In this verifier's check, agents/v3-30-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt, the real executeCampaign took a row shaped exactly like the old admin panel's direct browser insert: title, body, target_type 'all', target_data {}, an arbitrary created_by, no audience and no server_scope, with a 150-character title, http image and intent:// link that validateContent rejects. It resolved the audience as {mode:'all'}, sent the content to all three dummy tokens through sendEachForMulticast, and patched the row to 'sent'. The repository also ships the admin panel's original table migration (sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql). That migration grants INSERT, UPDATE and DELETE on notifications_campaigns to any session where auth.role() = 'authenticated', and the bundled panel inserts scheduled rows from the browser. Ordinary app users receive role 'authenticated' tokens, from own-auth now and from Supabase Auth before it. If that policy is still deployed, any signed-in app user could insert a due row with NULL server_scope and the server would act as a confused deputy, pushing attacker-chosen text and links to every device. docs/notifications.md:6 says the v2 migration (database/migrations/20261105_notifications_v2.sql in onde-futebol-admin, not in this repository) made the notification tables unreachable with the public anon key. Whether that migration also dropped the 'authenticated' write policies is the decisive fact, and it is not visible in this repository's source.",
  "claimed_root_cause": "Push content and authorship are checked only at one writer, the Basic-Auth admin REST route (buildCampaignRow/validateJourney). The privileged consumer (campaign scheduler -> executeCampaign, runJourneys -> runJourney) treats every row in notifications_campaigns or notification_journeys as validated and written by an admin. Any principal that can write those tables directly can therefore get unvalidated content delivered to the whole audience under the server's FCM identity. The repository's bundled admin migration shows such principals existed: every 'authenticated' session had INSERT/UPDATE.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "workers/campaign-scheduler.js",
      "line": 89,
      "scope": "runDueCampaigns",
      "description": "notif_claim_due_campaigns claims due rows scoped to SERVER_LABEL or NULL server_scope (comment at lines 11-13). Each row's content and author are whatever is stored in notifications_campaigns, which a direct table writer controls."
    },
    {
      "kind": "propagation",
      "file": "workers/campaign-scheduler.js",
      "line": 121,
      "scope": "runDueCampaigns",
      "description": "Each claimed row goes straight to executeCampaign. The only check is the lateness check at line 109; there is no content validation and no author check."
    },
    {
      "kind": "propagation",
      "file": "services/campaigns.js",
      "line": 266,
      "scope": "executeCampaign",
      "description": "campaignAudience only normalizes the stored audience, or maps legacy target_type 'all' to {mode:'all'} via legacyTargetToAudience. campaignPushData (line 267) builds the data map from the stored title/body/link_url/image_url/data. validateContent is not called."
    },
    {
      "kind": "propagation",
      "file": "services/push.js",
      "line": 289,
      "scope": "deliverToAudience",
      "description": "Walks every token page of the audience via audiencePages/notif_audience_page and sends each page."
    },
    {
      "kind": "sink",
      "file": "services/push.js",
      "line": 182,
      "scope": "sendMessageToTokens",
      "description": "admin.messaging().sendEachForMulticast sends the stored content to every device in the audience, in batches, using the server's Firebase credentials."
    }
  ],
  "evidence": [
    {
      "file": "services/campaigns.js",
      "line": 104,
      "description": "validateContent runs only inside buildCampaignRow. Only the admin route calls buildCampaignRow (routes/notifications-v2.js:492 POST /campaigns and :508 PATCH /campaigns/:id)."
    },
    {
      "file": "services/campaigns.js",
      "line": 245,
      "description": "executeCampaign trusts the stored row. Its only checks are the DEAD_MATCH and kickoff-passed checks for kickoff-relative campaigns; it has no validateContent, no created_by check and no server_scope check."
    },
    {
      "file": "services/campaigns.js",
      "line": 462,
      "description": "runJourney builds journeyPushData from the stored journey row without validateJourney, then delivers via deliverToAudience (line 478)."
    },
    {
      "file": "services/audience.js",
      "line": 56,
      "description": "normalizeAudience returns {mode:'all'} for mode 'all', and missing or non-object input defaults to 'all' (line 53). legacyTargetToAudience (line 97) maps target_type 'all' to {mode:'all'}, so a legacy-shaped row with no audience column reaches every device."
    },
    {
      "file": "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
      "line": 44,
      "description": "Tracked copy of the admin panel's original migration: RLS policies let any auth.role() = 'authenticated' session INSERT (line 44), UPDATE (line 50) and DELETE (line 56) notifications_campaigns. It is not known whether these policies remain in production."
    },
    {
      "file": "sources/onde-futebol-admin/src/NotificationsDashboard.jsx",
      "line": 451,
      "description": "The bundled old admin panel inserts status 'scheduled' campaign rows directly from the browser with the anon-key Supabase client and the user's session, relying on those 'authenticated' policies."
    },
    {
      "file": "docs/notifications.md",
      "line": 6,
      "description": "Strongest source-visible control, stated but not shown: 'The notification tables are no longer reachable with the public anon key' after the v2 migration, whose SQL is not in this repository. The wording does not say whether 'authenticated' write policies were dropped."
    },
    {
      "file": "services/own-auth.js",
      "line": 330,
      "description": "Every signed-in app user receives an HS256 token with aud/role 'authenticated'. docs/own-auth.md:9-10 states that PostgREST and RLS accept it, so any surviving 'authenticated' write policy can be used by ordinary app users."
    },
    {
      "file": "workers/campaign-scheduler.js",
      "line": 7,
      "description": "Comment and lines 76-84 confirm that the old panel wrote these rows, status changes included, from the browser, and that the scheduler still handles rows written that way."
    },
    {
      "file": "services/campaigns.js",
      "line": 51,
      "description": "Even on the validated path, isUrlLike accepts any parseable scheme (javascript:, intent:, file:), so link_url is not limited to https or app deep links."
    }
  ],
  "blockers": [
    "The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration grants 'authenticated' INSERT/UPDATE/DELETE. Whether onde-futebol-admin database/migrations/20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked against the owner's database or that repository.",
    "The body of notif_claim_due_campaigns (which statuses, scheduled_at condition and server_scope values it claims, and whether it accepts legacy rows with a NULL audience) is not in this repository. The NULL-scope claim is documented only by the comment at workers/campaign-scheduler.js:11-13.",
    "Impact only, not the trust gap: whether the mobile app opens data.url/data.link with non-https schemes depends on app code that is not in this repository."
  ],
  "validation_plan": {
    "local": "Already done in the parent sandbox. The hunter's check (agents/h10-workers-chains/artifacts/out/check-1.txt) ran schedulerTick and runJourney. This verifier's check (agents/v3-30-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt) sent a legacy old-panel-shaped row (target_type 'all', no audience or server_scope, content that validateContent rejects) through the real executeCampaign to all dummy tokens and saw it marked 'sent'. Regression after a fix: the same harnesses must show validateContent/validateJourney errors, the row marked failed, and zero FCM calls.",
    "deployment": "Owner, read-only, in the Supabase SQL editor. (1) select tablename, policyname, roles, cmd, qual, with_check from pg_policies where tablename in ('notifications_campaigns','notification_journeys'). (2) select table_name, grantee, privilege_type from information_schema.role_table_grants where grantee in ('anon','authenticated') and table_name in ('notifications_campaigns','notification_journeys'). (3) select pg_get_functiondef('public.notif_claim_due_campaigns'::regproc). Confirmed if any policy lets anon or authenticated INSERT or UPDATE either table (for example the original 'Authenticated users can create campaigns' / 'can update campaigns' policies still exist), together with table privileges, and the claim function selects status 'scheduled' rows with scheduled_at <= now() and NULL server_scope. Disproved if only service_role can write both tables. Do not insert or update rows in production."
  }
}
```

# Your agent identity and execution boundary

- verifier_id: `v3-05-onde-server-services-campaigns-js-execut`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-05-onde-server-services-campaigns-js-execut/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v3-05-onde-server-services-campaigns-js-execut <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If your record cites a local result you produced, name it in execution.instructions or observed_result as agents/v3-05-onde-server-services-campaigns-js-execut/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object {"decision": ..., "record": {...}} with no surrounding prose and no markdown fence. The trace must be a single chain: the first entry kind entrypoint, the last kind sink, every other entry propagation (validate-findings.cjs enforces this). The record must include "verdict" equal to the decision and keep the fingerprint `onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation` unless you establish a genuinely different root cause.
