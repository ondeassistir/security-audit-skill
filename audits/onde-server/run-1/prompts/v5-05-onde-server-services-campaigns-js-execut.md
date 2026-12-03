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

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-1 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "workers%2Fnotification-engine.js%3B%20workers%2Fcampaign-scheduler.js%3B%20workers%2Flive-sync.js%3B%20workers%2Fsport-notifications.js%3B%20routes%2Fpage-content.js::services%2Fcampaigns.js%20validation%3B%20services%2Fpush.js%20audience%20resolution::workers%2Bpage-content::ATTACK-CLASSES.md%23Chained%20vulnerabilities%20and%20trust%20boundaries",
    "surface": "background workers and stored AI page content",
    "boundary": "third-party and stored data turned into pushes, campaigns and public content",
    "attack_class": "Chained vulnerabilities and trust boundaries",
    "checks": [
      {
        "agent_id": "h10-workers-chains",
        "reviewed_paths": [
          "services/campaigns.js",
          "workers/campaign-scheduler.js",
          "services/push.js",
          "services/audience.js",
          "routes/notifications-v2.js",
          "docs/notifications.md",
          "services/own-auth.js"
        ],
        "invariant": "A stored notifications_campaigns / notification_journeys row must satisfy validateContent (title<=120, https image, safe data keys, link scheme) and come from an authorized author before the scheduler pushes it to every device; the consumer must not rely on the writer having used buildCampaignRow/validateJourney.",
        "method": "local",
        "result": "Sandboxed harness: validateContent rejects the dummy content (title 200 chars, http image, data key 'bad key!'), yet schedulerTick claimed the same stored row (server_scope null, audience {mode:'all'}), executeCampaign sent it via sendEachForMulticast to both dummy tokens with title length 200, url/link 'javascript:void(0)', imageUrl http, data key 'bad key!', and patched status 'sent'. runJourney likewise sent an unvalidated journey row. Validation happens only in the admin route path (buildCampaignRow/validateJourney); the scheduler/executor re-applies none of it. Who besides the Basic-Auth admin API can write these tables (RLS/grants for anon/authenticated, which own-auth tokens satisfy) is not in this repository.",
        "artifact": "agents/h10-workers-chains/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "h10-workers-chains",
        "reviewed_paths": [
          "routes/page-content.js",
          "workers/live-sync.js"
        ],
        "invariant": "Model context for stored public page content must not be writable by a lower-trust principal, and generation (paid Anthropic calls, durable page_content writes) must require authority.",
        "method": "source",
        "result": "POST /generate-page-content and /pre-generate-daily are behind requireApiSecret (peer-owned middleware unit). Prompt context is built only from matches (written by live-sync from API-Football), teams_map_full, channels_index and leagues; no route in this repository lets an anonymous or app-user principal write those tables, so no attacker-controlled indirect-injection source reaches the model here. GET /page-content, /bulk and /recent are intentionally public reads of public content with bounded limit and eq() filters. Final HTML rendering happens in the Astro site outside this repository. No boundary failure source-visible beyond the shared table-write prerequisite recorded in the candidate/uncovered entry.",
        "artifact": null
      },
      {
        "agent_id": "h10-workers-chains",
        "reviewed_paths": [
          "workers/notification-engine.js",
          "services/notification.js",
          "routes/fixtures.js",
          "routes/notifications.js",
          "routes/campaign.js"
        ],
        "invariant": "Live-match push text and audience must derive only from provider data and owner-bound subscriptions, not from caller-chosen content or another user's identity.",
        "method": "source",
        "result": "Push titles/bodies are built from matches rows (live-sync, API-Football) and fixed templates; audience is automation_rules target (Basic-Auth admin) plus user_followed_teams and user_match_subscriptions. The anonymous /fixtures/add-match and /refresh-match only let the caller choose an api_football_id passed as an axios param; the stored row is the provider response (transformFixture is identity), so caller-controlled text does not reach matches through them (peer-owned ensureAdmin unit). /notifications/match-subscribe binds req.user.id; /notifications/subscribe takes user_id from the body, letting a signed-in user enrol another user into team pushes (peer-owned DATA-ISOLATION unit for routes/notifications.js subscription routes). /api/notifications/campaign requires Basic Auth or API_SECRET_KEY (same principal as its sends). No additional chain owned by this unit.",
        "artifact": null
      },
      {
        "agent_id": "h10-workers-chains",
        "reviewed_paths": [
          "workers/sport-notifications.js",
          "services/sport-alerts.js"
        ],
        "invariant": "Sport alerts must go once per event only to followers of the event's teams/drivers who did not opt out, with bounded collapse keys and encoded deep-link paths.",
        "method": "source",
        "result": "Claim-before-send via sport_notification_events upsert with ignoreDuplicates gives at-most-once; empty team lists return no users; KINDS gate restricts kinds; user_notification_preferences opt-outs are removed; deep-link ids are encodeURIComponent'd; collapseKey caps APNs id at 64 bytes. Inputs are pipeline tables (nba/nfl/f1/volleybr) not written by any route in this repository. No boundary failure found.",
        "artifact": null
      },
      {
        "agent_id": "v3-30-onde-server-services-campaigns-js-execut",
        "reviewed_paths": [
          "docs/notifications.md",
          "services/audience.js",
          "services/campaigns.js",
          "services/own-auth.js",
          "services/push.js",
          "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
          "sources/onde-futebol-admin/src/NotificationsDashboard.jsx",
          "workers/campaign-scheduler.js"
        ],
        "invariant": "Phase 3 independent verification of onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
        "method": "source",
        "result": "needs_validation: The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration grants 'authenticated' INSERT/UPDATE/DELETE. Whether onde-futebol-admin database/migrations/20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked against the owner's database or that repository.; The body of notif_claim_due_campaigns (which statuses, scheduled_at condition and server_scope values it claims, and whether it accepts legacy rows with a NULL audience) is not in this repository. The NULL-scope claim is documented only by the comment at workers/campaign-scheduler.js:11-13.; Impact only, not the trust gap: whether the mobile app opens data.url/data.link with non-https schemes depends on app code that is not in this repository.",
        "artifact": null
      },
      {
        "agent_id": "v3-30-onde-server-services-campaigns-js-execut",
        "reviewed_paths": [
          "docs/notifications.md",
          "services/audience.js",
          "services/campaigns.js",
          "services/own-auth.js",
          "services/push.js",
          "sources/onde-futebol-admin/database/migrations/create_notifications_campaigns.sql",
          "sources/onde-futebol-admin/src/NotificationsDashboard.jsx",
          "workers/campaign-scheduler.js"
        ],
        "invariant": "Phase 3 independent local reproduction for onde-server:services/campaigns.js:executeCampaign:stored-campaign-row-sent-without-revalidation",
        "method": "local",
        "result": "needs_validation: The deployed RLS policies and table grants for public.notifications_campaigns and public.notification_journeys (anon and authenticated roles) are not in this repository. The bundled original migration grants 'authenticated' INSERT/UPDATE/DELETE. Whether onde-futebol-admin database/migrations/20261105_notifications_v2.sql dropped those policies, and what it set for notification_journeys, can only be checked against the owner's database or that repository.; The body of notif_claim_due_campaigns (which statuses, scheduled_at condition and server_scope values it claims, and whether it accepts legacy rows with a NULL audience) is not in this repository. The NULL-scope claim is documented only by the comment at workers/campaign-scheduler.js:11-13.; Impact only, not the trust gap: whether the mobile app opens data.url/data.link with non-https schemes depends on app code that is not in this repository.",
        "artifact": "agents/v3-30-onde-server-services-campaigns-js-execut/artifacts/out/check-1.txt"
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

### AI-AND-LLM.md

## Validation rules (apply before reporting ANY finding here)

1. Name the crossed boundary and observable result: attacker, affected principal or shared resource, execution identity, target, and unauthorized or unrequested action or disclosure.
2. For confused-deputy authority claims, prove the tool lacks requester-and-resource authorization and that the attacker cannot perform the same action normally. For action-binding claims, instead prove attacker-controlled content caused an action under the affected principal's authority that the principal did not intentionally request or approve. Valid generic authorization does not establish that intent.
3. For memory or retrieval claims, cite both the attacker-controlled write and the later cross-principal read or privileged decision. A shared record without a reachable consumer is not enough.
4. For action binding, establish the intentional request or normalized approved object, if any, and compare it with the object the handler uses. Confirm a locally observable unrequested action, mutation, duplicate, or authority change without extending the test into harmful execution. For schema disagreement, compare the normalized validated object with the handler's object.
5. For MCP identity claims, verify the authenticated connection, request correlation, tool namespace, and effective credential. Mark `needs_validation` if external server identity or deployment routing is required.
6. Return `confirmed` findings only with a complete source trace and meaningful result. Return `needs_validation` for a specific unresolved boundary fact and state the bounded local or owner-observed check needed to resolve it.

# Your agent identity and execution boundary

- verifier_id: `v5-05-onde-server-services-campaigns-js-execut`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-05-onde-server-services-campaigns-js-execut/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-1/agents/v5-05-onde-server-services-campaigns-js-execut/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-1/tools/sandbox.sh v5-05-onde-server-services-campaigns-js-execut <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-05-onde-server-services-campaigns-js-execut/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-05-onde-server-services-campaigns-js-execut/artifacts/out/check-N.txt (the parent promotes it after you return).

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
