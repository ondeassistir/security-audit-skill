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
  "fingerprint": "routes/fcm.js:app-heartbeat-anonymous-user-id",
  "title": "Anonymous /app/heartbeat passes a caller-chosen user_id and fcm_token to notif_touch_activity when DEVICE_ROUTES_REQUIRE_AUTH is unset",
  "description": "server.js:169 mounts fcmRouter at '/'. POST /app/heartbeat (routes/fcm.js:380) is guarded only by bindDeviceUser. When the Authorization header does not start with the exact string 'Bearer ', bindDeviceUser calls next() unless DEVICE_ROUTES_REQUIRE_AUTH === 'true' (middleware/auth.js:169-174). A lowercase 'bearer' header takes the same tokenless path. On that path the body's user_id is never bound to an authenticated subject. The handler then calls the service-role RPC notif_touch_activity with p_user_id=<caller-chosen user_id> and p_fcm_token=<caller-chosen token>. The route comment (routes/fcm.js:374-378) and docs/notifications.md (lines 64-67 and 114-122) say this RPC feeds app_user_activity.last_seen_at. That value drives the require_heartbeat filter of the 'inactive' journeys and the inactivity audience segments. An anonymous caller who knows a victim's user UUID could therefore mark the victim as recently active, or as a heartbeat user, which changes which lifecycle pushes the victim gets. Depending on the RPC body, the call might also bind or move the caller's token onto the victim. A local sandbox run of the real server.js reproduced the route side with DEVICE_ROUTES_REQUIRE_AUTH unset. An anonymous call and a lowercase 'bearer' call both returned 200 and invoked notif_touch_activity with the victim's p_user_id and a caller-chosen p_fcm_token. Because heartbeatAllowed keys on the caller-chosen id, 20 anonymous calls for the victim's id made the victim's next heartbeat return 429 for that minute. With the flag set to 'true', calls naming a user_id without a valid Bearer token returned 401 with no DB call. Token-only signed-out heartbeats were still accepted, as designed. A valid Bearer token naming another user is rejected with 403 (s07 check A3). The RPC body is not in this repository, so what it writes for the database is unverified.",
  "claimed_root_cause": "bindDeviceUser (middleware/auth.js:168-174) lets any request without an exact 'Bearer ' prefix through unless DEVICE_ROUTES_REQUIRE_AUTH === 'true'. On that tokenless path the body user_id stays unbound to an authenticated subject. The heartbeat handler (routes/fcm.js:381-394) passes it, with a caller-chosen fcm_token, to the service-role RPC notif_touch_activity. The per-identity limiter heartbeatAllowed (routes/fcm.js:21-30, called at 385) keys on the same caller-chosen value.",
  "trace": [
    {
      "kind": "entrypoint",
      "file": "routes/fcm.js",
      "line": 380,
      "scope": "router.post('/app/heartbeat', bindDeviceUser, ...), fcmRouter mounted at '/' (server.js:169)",
      "description": "Public route reachable by any internet caller. Its only guard is bindDeviceUser."
    },
    {
      "kind": "propagation",
      "file": "middleware/auth.js",
      "line": 170,
      "scope": "bindDeviceUser tokenless branch",
      "description": "A header without the exact 'Bearer ' prefix (absent, or lowercase 'bearer') reaches next() unless DEVICE_ROUTES_REQUIRE_AUTH === 'true'. req.body.user_id is not bound to a subject on this path."
    },
    {
      "kind": "propagation",
      "file": "routes/fcm.js",
      "line": 381,
      "scope": "heartbeat handler body destructuring",
      "description": "user_id, fcm_token, device_type and app_version are taken from req.body. Line 385 rate-limits on String(user_id || fcm_token), a value the caller chooses."
    },
    {
      "kind": "sink",
      "file": "routes/fcm.js",
      "line": 389,
      "scope": "supabase.rpc('notif_touch_activity', {p_user_id, p_platform, p_app_version, p_fcm_token})",
      "description": "The service-role client runs the activity-recording RPC with the caller's user_id and token. The RPC's writes are defined outside this repository."
    }
  ],
  "evidence": [
    {
      "file": "routes/fcm.js",
      "line": 390,
      "description": "p_user_id is String(user_id).slice(0, 100). The caller's value is only truncated, with no subject binding on the tokenless path."
    },
    {
      "file": "routes/fcm.js",
      "line": 393,
      "description": "p_fcm_token is the caller-chosen token, passed together with the caller-chosen user id."
    },
    {
      "file": "routes/fcm.js",
      "line": 376,
      "description": "The route comment says it feeds app_user_activity.last_seen_at, which the 'not opened for N days' journeys use."
    },
    {
      "file": "middleware/auth.js",
      "line": 154,
      "description": "anonymousDeviceCallAllowed allows a tokenless call only for a heartbeat without user_id. The flag therefore closes the victim-naming path, but it is off unless explicitly set to 'true'."
    },
    {
      "file": "middleware/auth.js",
      "line": 169,
      "description": "Only the exact 'Bearer ' prefix enters token verification. Any other header, including lowercase 'bearer', takes the tokenless path."
    },
    {
      "file": "routes/fcm.js",
      "line": 21,
      "description": "heartbeatAllowed keys on the caller-supplied id. Locally, 20 anonymous calls for the victim's id made the victim's next heartbeat return 429 for that minute."
    },
    {
      "file": "docs/notifications.md",
      "line": 64,
      "description": "require_heartbeat (default on): inactive journeys consider only users whose app has called POST /app/heartbeat at least once."
    },
    {
      "file": "docs/notifications.md",
      "line": 118,
      "description": "Docs: a token-only call counts as an open for the token's user, and ids that match no known user or device are ignored. Whether a user_id plus token pair rebinds the token is not stated."
    },
    {
      "file": "routes/notifications-v2.js",
      "line": 368,
      "description": "The admin user view reads app_user_activity by user_id, so this is product state used by admin tooling."
    }
  ],
  "blockers": [
    "The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (app_user_activity last_seen_at/first_seen or a heartbeat marker), whether it ignores unknown ids, and whether a call with both p_user_id and p_fcm_token inserts, binds or moves that token's user_fcm_tokens.user_id.",
    "How notif_audience_page and the inactive-journey selection read app_user_activity (require_heartbeat, inactiveForDays, activeWithinDays) is not source-visible here. The downstream push-targeting effect therefore cannot be traced end to end.",
    "The deployed value of DEVICE_ROUTES_REQUIRE_AUTH on the Coolify and Render services has not been observed. With it set to 'true', the victim-naming path returns 401. Render also runs an older partial port (c9de73e) that may lack bindDeviceUser entirely.",
    "The route side is reproduced locally in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt (H1-H7), pending parent promotion. The database effect cannot be observed without the external migration."
  ],
  "validation_plan": {
    "local": "Apply onde-futebol-admin database/migrations/20261105_notifications_v2.sql to a disposable local Postgres. Seed dummy users A (attacker) and B (victim). Seed user_fcm_tokens rows ('token-A' owned by A, 'token-B' owned by B). Set B's app_user_activity.last_seen_at 30 days back, or leave B with no row. As service_role, call notif_touch_activity(p_user_id => B, p_platform => null, p_app_version => null, p_fcm_token => null) and check whether B's last_seen_at or heartbeat marker changes. Then call it with p_user_id => B and p_fcm_token => 'token-A', and check whether user_fcm_tokens.user_id for 'token-A' changes to B or a new row appears. Also call it with a random unknown UUID and confirm that no row is created. Run notif_audience_page with {mode:'segment', inactiveForDays:14} and the inactive-journey candidate query before and after, and check whether B drops out or becomes eligible. Route-side behaviour is already shown in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt.",
    "deployment": "Read-only owner checks. Confirm the value of DEVICE_ROUTES_REQUIRE_AUTH in the Coolify and Render service settings, and which commit Render runs. In the Supabase SQL editor run SELECT pg_get_functiondef('public.notif_touch_activity'::regproc), and also for notif_audience_page and the journey selection function. Confirm which tables and columns they write and read for p_user_id and p_fcm_token, and whether user_fcm_tokens.user_id can change. Do not send heartbeats to the deployed endpoint."
  }
}
```

# Linked coverage-unit checks and artifact paths

Artifact paths are relative to /home/user/security-audit-skill/audits/onde-server/run-2 and were promoted by trusted parent code; you may read them and the harness sources in the named agents' scratch directories, but you must not write there.

```json
[
  {
    "coverage_id": "routes%2Ffcm.js%23token%20and%20heartbeat%20routes%3B%20routes%2Fnotifications.js%23subscription%20routes::middleware%2Fauth.js%23requireUser%20and%20req.user.id%20binding::routes%2Ffcm.js%2Broutes%2Fnotifications.js::DATA-ISOLATION-AND-LIFECYCLE.md%23Missing%20tenant%20or%20owner%20enforcement",
    "surface": "/register-fcm-token, /unregister-token/:token, /app/heartbeat, /notifications/subscribe|subscriptions|match-subscribe",
    "boundary": "user_id ownership binding of tokens and subscriptions",
    "attack_class": "Access control",
    "checks": [
      {
        "agent_id": "s07-device-user-scope",
        "reviewed_paths": [
          "routes/fcm.js",
          "middleware/auth.js",
          "server.js"
        ],
        "invariant": "POST /register-fcm-token must bind the upserted user_fcm_tokens row to the authenticated caller, not to a body user_id, in the default configuration",
        "method": "local",
        "result": "With DEVICE_ROUTES_REQUIRE_AUTH unset, an anonymous POST /register-fcm-token with body user_id=<victim> returned 201, and the supabase upsert on user_fcm_tokens carried user_id=<victim> and the attacker's fcm_token (onConflict fcm_token). The same happened with a lowercase 'bearer' scheme (A6), because bindDeviceUser only recognises 'Bearer ' and otherwise takes the tokenless path. A Bearer token naming a different user_id was rejected with 403 (A3). An anonymous heartbeat naming the victim's user_id reached rpc notif_touch_activity with p_user_id=<victim> and p_fcm_token=<attacker token> (A2).",
        "artifact": "agents/s07-device-user-scope/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "s07-device-user-scope",
        "reviewed_paths": [
          "routes/fcm.js",
          "middleware/auth.js"
        ],
        "invariant": "With DEVICE_ROUTES_REQUIRE_AUTH=true the tokenless paths are closed except the signed-out heartbeat that has no user_id",
        "method": "local",
        "result": "With the flag set to true, A1, A2 and A6 returned 401 with no DB call. A5 (heartbeat with fcm_token only) was still accepted as designed. A signed-in caller could still upsert a known FCM token that belongs to someone else under its own user_id (A4, onConflict fcm_token moves ownership), and anonymous DELETE /unregister-token/:token still deleted by token value (C1). Both need knowledge of the victim's FCM registration token and are recorded as hardening.",
        "artifact": "agents/s07-device-user-scope/artifacts/out/check-2.txt"
      },
      {
        "agent_id": "s07-device-user-scope",
        "reviewed_paths": [
          "routes/notifications.js",
          "middleware/auth.js",
          "services/own-auth.js"
        ],
        "invariant": "Run-1 confirmed routes/notifications.js:team-subscription-user-id-from-request: the team-subscription routes must use req.user.id and reject a foreign user_id",
        "method": "local",
        "result": "Fixed at aeab46f. ownUserId (routes/notifications.js:355-361) returns 403 when a foreign user_id is supplied, and otherwise uses req.user.id (the token's sub claim, which verifyAccessToken requires). Locally, B1 and B2 with an attacker token naming the victim returned 403 with no DB call. B3 deleted only for the attacker's own id. B4 without a token returned 401. The match-subscribe routes (472-558) also use only req.user.id.",
        "artifact": "agents/s07-device-user-scope/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-10-routes-fcm-js-app-heartbeat-anonymous-us",
        "reviewed_paths": [
          "docs/notifications.md",
          "middleware/auth.js",
          "routes/fcm.js",
          "routes/notifications-v2.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fcm.js:app-heartbeat-anonymous-user-id",
        "method": "source",
        "result": "needs_validation: The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (app_user_activity last_seen_at/first_seen or a heartbeat marker), whether it ignores unknown ids, and whether a call with both p_user_id and p_fcm_token inserts, binds or moves that token's user_fcm_tokens.user_id.; How notif_audience_page and the inactive-journey selection read app_user_activity (require_heartbeat, inactiveForDays, activeWithinDays) is not source-visible here. The downstream push-targeting effect therefore cannot be traced end to end.; The deployed value of DEVICE_ROUTES_REQUIRE_AUTH on the Coolify and Render services has not been observed. With it set to 'true', the victim-naming path returns 401. Render also runs an older partial port (c9de73e) that may lack bindDeviceUser entirely.; The route side is reproduced locally in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt (H1-H7), pending parent promotion. The database effect cannot be observed without the external migration.",
        "artifact": null
      },
      {
        "agent_id": "v3-10-routes-fcm-js-app-heartbeat-anonymous-us",
        "reviewed_paths": [
          "docs/notifications.md",
          "middleware/auth.js",
          "routes/fcm.js",
          "routes/notifications-v2.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:app-heartbeat-anonymous-user-id",
        "method": "local",
        "result": "needs_validation: The definition of notif_touch_activity is not in this repository. It lives in onde-futebol-admin database/migrations/20261105_notifications_v2.sql. Unknown: what it writes for p_user_id (app_user_activity last_seen_at/first_seen or a heartbeat marker), whether it ignores unknown ids, and whether a call with both p_user_id and p_fcm_token inserts, binds or moves that token's user_fcm_tokens.user_id.; How notif_audience_page and the inactive-journey selection read app_user_activity (require_heartbeat, inactiveForDays, activeWithinDays) is not source-visible here. The downstream push-targeting effect therefore cannot be traced end to end.; The deployed value of DEVICE_ROUTES_REQUIRE_AUTH on the Coolify and Render services has not been observed. With it set to 'true', the victim-naming path returns 401. Render also runs an older partial port (c9de73e) that may lack bindDeviceUser entirely.; The route side is reproduced locally in agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt (H1-H7), pending parent promotion. The database effect cannot be observed without the external migration.",
        "artifact": "agents/v3-10-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-11-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent verification of routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "source",
        "result": "confirmed: Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1.",
        "artifact": null
      },
      {
        "agent_id": "v3-11-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "local",
        "result": "confirmed: Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1.",
        "artifact": "agents/v3-11-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-1.txt"
      },
      {
        "agent_id": "v3-11-routes-fcm-js-register-fcm-token-anonymo",
        "reviewed_paths": [
          "middleware/auth.js",
          "routes/fcm.js",
          "services/audience.js"
        ],
        "invariant": "Phase 3 independent local reproduction for routes/fcm.js:register-fcm-token-anonymous-user-id-binding",
        "method": "local",
        "result": "confirmed: Flag unset (check-1.txt): T1 and T2 each returned 201 'Token registered successfully'. Each made a single supabase upsert on user_fcm_tokens with user_id=11111111-1111-4111-8111-111111111111 (the victim), fcm_token=attacker-device-token-dummy and onConflict fcm_token. T3 returned 403 with no DB call. T4 upserted under the attacker's own id. Flag=true (check-2.txt): T1 and T2 returned 401 with no DB call; T3 returned 403; T4 returned 201 under the attacker's id. The env flag is the only thing standing between an anonymous request and the victim-owned upsert. Downstream push delivery was not re-run here; the recipient selection by user_id is shown in source (services/audience.js:272-275) and was observed in run 1.",
        "artifact": "agents/v3-11-routes-fcm-js-register-fcm-token-anonymo/artifacts/out/check-2.txt"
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

- verifier_id: `v5-11-routes-fcm-js-app-heartbeat-anonymous-us`
- scratch (only place you may write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-11-routes-fcm-js-app-heartbeat-anonymous-us/scratch/
- artifacts (parent-owned, never write): /home/user/security-audit-skill/audits/onde-server/run-2/agents/v5-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/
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
3. Run: `/home/user/security-audit-skill/audits/onde-server/run-2/tools/sandbox.sh v5-11-routes-fcm-js-app-heartbeat-anonymous-us <harness.mjs> <output-name> [NAME=value ...]`
   Output (stdout+stderr, capped 256 KiB) lands in scratch/out/<output-name>.txt. Use output names check-1 .. check-5 only.
4. Report a local check with artifact "agents/v5-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-N.txt". The parent promotes it after you
   return; if promotion fails the parent treats it as a needs_validation promotion blocker.
Stub notes for run 2: the S3 stand-in also exports HeadBucketCommand; loopback is DOWN in the sandbox network namespace, so no socket tests (use in-process dispatch). Python sidecar code cannot run (Flask/pytz missing); for it use source review or a pure-function harness only if
it needs nothing missing (python3 + Pillow + requests exist on the host but are NOT exposed through this runner — do
not run Python target code outside the runner). Never run target code outside sandbox.sh.

If a replacement record cites a local result you produced, name it as agents/v5-11-routes-fcm-js-app-heartbeat-anonymous-us/artifacts/out/check-N.txt (the parent promotes it after you return).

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

Final answer: exactly one JSON object with no surrounding prose and no markdown fence — either {"decision":"verified","fingerprint":"routes/fcm.js:app-heartbeat-anonymous-user-id"} when every required check passes, or {"decision":"replace","reason":"...","record":{...}} with a complete corrected record. In the reason, state whether the change is material (verdict promotion, root cause, trace, execution input or observed result, demonstrated impact, or severity) or only non-material wording/line corrections. A replacement trace must be a single chain: first entry kind entrypoint, last kind sink, every other entry propagation.
